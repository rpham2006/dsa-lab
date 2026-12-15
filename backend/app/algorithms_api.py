"""Routes that list algorithms and run them."""

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from .algorithms.inputs import InputError
from .algorithms.registry import ALGORITHMS, Algorithm
from .algorithms.trace import TraceTooLong

router = APIRouter(prefix="/api/algorithms")


class RunRequest(BaseModel):
    input: Any = None


def get_algorithm(algorithm_id: str) -> Algorithm:
    algorithm = ALGORITHMS.get(algorithm_id)
    if algorithm is None:
        raise HTTPException(404, "Unknown algorithm")
    return algorithm


def run_algorithm(algorithm: Algorithm, params: Any) -> list[dict[str, Any]]:
    """Run with the default input when none is given. Bad input becomes a 422."""
    try:
        return algorithm.run(algorithm.default_input if params is None else params)
    except (InputError, TraceTooLong) as error:
        raise HTTPException(422, str(error)) from error


@router.get("")
def list_algorithms() -> list[dict[str, Any]]:
    return [algorithm.info() for algorithm in ALGORITHMS.values()]


@router.post("/{algorithm_id}/run")
def run(algorithm_id: str, body: RunRequest) -> dict[str, Any]:
    algorithm = get_algorithm(algorithm_id)
    return {"algorithm": algorithm.id, "kind": algorithm.kind, "steps": run_algorithm(algorithm, body.input)}
