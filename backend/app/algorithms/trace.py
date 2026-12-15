"""Records the steps of an algorithm.

A step is a dict the browser can draw without knowing the algorithm:
  kind   which renderer to use (array, linear, hash, tree, heap, graph)
  data   the whole state after this step
  focus  ids of the elements this step is about (indices, node ids, ...)
  marks  named groups of ids (compare, swap, sorted, visited, ...)
  note   one plain sentence explaining the step
Every run gives the same steps for the same input, which quizzes rely on.
"""

import copy
from collections.abc import Iterable
from typing import Any

MAX_STEPS = 5000


class TraceTooLong(Exception):
    """The input would make the trace longer than we are willing to send."""


class Recorder:
    def __init__(self, kind: str, max_steps: int = MAX_STEPS):
        self.kind = kind
        self.max_steps = max_steps
        self.steps: list[dict[str, Any]] = []

    def add(self, data: Any, note: str, focus: Iterable[Any] = (), **marks: Iterable[Any]) -> None:
        if len(self.steps) >= self.max_steps:
            raise TraceTooLong(f"This input needs more than {self.max_steps} steps. Try less data.")
        self.steps.append({
            "kind": self.kind,
            "data": copy.deepcopy(data),
            "focus": list(focus),
            "marks": {name: list(ids) for name, ids in marks.items() if list(ids)},
            "note": note,
        })
