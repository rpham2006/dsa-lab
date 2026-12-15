"""Progress: which algorithms a user has watched, and how their quizzes went.

Every route takes the user from the session cookie (require_user). No route reads a user id
from the request, so one user can never ask for another user's data.
"""

from typing import Any

from fastapi import APIRouter, Depends, Response
from sqlalchemy import case, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .algorithms.registry import ALGORITHMS
from .algorithms_api import get_algorithm
from .auth_api import require_user
from .db import get_db
from .models import QuizAttempt, User, Viewed

router = APIRouter(prefix="/api/progress")

MASTERED_CORRECT = 3
MASTERED_ACCURACY = 0.7
WEAK_ATTEMPTS = 3
WEAK_ACCURACY = 0.6
RECENT = 10


def accuracy(correct: int, attempts: int) -> float | None:
    return round(correct / attempts, 3) if attempts else None


@router.post("/viewed/{algorithm_id}", status_code=204)
def mark_viewed(algorithm_id: str, db: Session = Depends(get_db), user: User = Depends(require_user)) -> Response:
    get_algorithm(algorithm_id)  # 404 for unknown ids
    if db.scalar(select(Viewed).where(Viewed.user_id == user.id, Viewed.algorithm == algorithm_id)) is None:
        db.add(Viewed(user_id=user.id, algorithm=algorithm_id))
        try:
            db.commit()
        except IntegrityError:  # two tabs finished at the same moment; the row exists, which is all we wanted
            db.rollback()
    return Response(status_code=204)


@router.get("")
def progress(db: Session = Depends(get_db), user: User = Depends(require_user)) -> dict[str, Any]:
    viewed = set(db.scalars(select(Viewed.algorithm).where(Viewed.user_id == user.id)))
    totals = {
        row.algorithm: (row.attempts, int(row.correct or 0))
        for row in db.execute(
            select(QuizAttempt.algorithm, func.count().label("attempts"),
                   func.sum(case((QuizAttempt.correct, 1), else_=0)).label("correct"))
            .where(QuizAttempt.user_id == user.id).group_by(QuizAttempt.algorithm))
    }
    rows = []
    for algorithm in ALGORITHMS.values():
        attempts, correct = totals.get(algorithm.id, (0, 0))
        rate = accuracy(correct, attempts)
        rows.append({
            "id": algorithm.id, "name": algorithm.name, "topic": algorithm.topic,
            "viewed": algorithm.id in viewed, "attempts": attempts, "correct": correct, "accuracy": rate,
            "mastered": correct >= MASTERED_CORRECT and rate is not None and rate >= MASTERED_ACCURACY,
        })
    attempts_total = sum(r["attempts"] for r in rows)
    correct_total = sum(r["correct"] for r in rows)
    weak = sorted((r for r in rows if r["attempts"] >= WEAK_ATTEMPTS and r["accuracy"] < WEAK_ACCURACY),
                  key=lambda r: (r["accuracy"], r["id"]))
    recent = db.scalars(select(QuizAttempt).where(QuizAttempt.user_id == user.id)
                        .order_by(QuizAttempt.id.desc()).limit(RECENT))
    return {
        "algorithms": rows,
        "totals": {
            "algorithms": len(rows), "viewed": sum(r["viewed"] for r in rows),
            "mastered": sum(r["mastered"] for r in rows), "attempts": attempts_total,
            "correct": correct_total, "accuracy": accuracy(correct_total, attempts_total),
        },
        "weak_spots": [r["id"] for r in weak],
        "recent": [{"algorithm": a.algorithm, "name": ALGORITHMS[a.algorithm].name, "correct": a.correct,
                    "when": a.created_at.isoformat()} for a in recent],
    }
