"""Quiz routes. Questions are rebuilt from a signed token, so nothing about answers is stored."""

import secrets
import time
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import quiz
from .algorithms_api import get_algorithm, run_algorithm
from .auth_api import current_user
from .db import get_db
from .models import QuizAttempt, User

router = APIRouter(prefix="/api/quiz")


class StartRequest(BaseModel):
    algorithm: str
    input: Any = None


class AnswerRequest(BaseModel):
    token: str
    choice: int


@router.post("/start")
def start(body: StartRequest, request: Request) -> dict[str, Any]:
    algorithm = get_algorithm(body.algorithm)
    params = algorithm.default_input if body.input is None else body.input
    steps = run_algorithm(algorithm, params)
    nonce = secrets.token_hex(8)
    question = quiz.generate(steps, nonce)
    if question is None:
        raise HTTPException(422, "That run is too short for a quiz. Try a bigger input.")
    token = quiz.sign({"algorithm": algorithm.id, "input": params, "nonce": nonce, "exp": time.time() + quiz.TOKEN_LIFETIME},
                      request.app.state.settings.secret_key)
    return {
        "token": token, "algorithm": algorithm.id, "kind": algorithm.kind, "type": question.type,
        "prompt": question.prompt, "choices": question.choices,
        # Only the steps up to the question are sent, never the answer.
        "steps": steps[: question.step_index + 1],
    }


@router.post("/answer")
def answer(body: AnswerRequest, request: Request, db: Session = Depends(get_db),
           user: User | None = Depends(current_user)) -> dict[str, Any]:
    payload = quiz.verify(body.token, request.app.state.settings.secret_key)
    if payload is None:
        raise HTTPException(400, "This question is not valid any more. Start a new one.")
    algorithm = get_algorithm(payload["algorithm"])
    steps = run_algorithm(algorithm, payload["input"])
    question = quiz.generate(steps, payload["nonce"])
    if question is None or not 0 <= body.choice < len(question.choices):
        raise HTTPException(422, "That is not one of the choices.")
    correct = body.choice == question.answer
    if user is not None:
        db.add(QuizAttempt(user_id=user.id, algorithm=algorithm.id, question_type=question.type,
                           correct=correct, nonce=payload["nonce"]))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            raise HTTPException(409, "You already answered this question.") from None
    return {
        "correct": correct, "answer": question.answer, "explanation": question.explanation,
        "next_step": steps[question.step_index + 1], "recorded": user is not None,
    }
