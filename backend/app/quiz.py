"""Predict-the-step quiz questions.

A question is rebuilt from (algorithm, input, nonce) every time, so the server stores no answers.
The same nonce always gives the same question, because every choice comes from random.Random(seed)
and the algorithms never depend on Python's per-process hash seed.
"""

import base64
import hashlib
import hmac
import json
import random
import time
from dataclasses import dataclass
from typing import Any

ARRAY_LIKE = {"array", "list", "stack", "queue", "heap"}
SHAPE_NAMES = {"array": "array", "list": "linked list", "stack": "stack (bottom first)",
               "queue": "queue (front first)", "heap": "heap array"}
TOKEN_LIFETIME = 3600  # seconds


@dataclass
class Question:
    type: str
    step_index: int
    prompt: str
    choices: list[str]
    answer: int
    explanation: str


def candidates(step: dict[str, Any]) -> list[tuple[Any, str]]:
    """Things on screen the learner could point at: (id, how to say it)."""
    kind, data = step["kind"], step["data"]
    if kind in ARRAY_LIKE:
        return [(i, f"Position {i} (holds {value})") for i, value in enumerate(data)]
    if kind == "hash":
        return [(bucket, f"Bucket {bucket}") for bucket in range(len(data))]
    if kind == "tree":
        return [(node["id"], f"The node holding {node['value']}") for node in data["nodes"]]
    return [(name, f"Node {name}") for name in data["nodes"]]  # graph


def pointable(steps: list[dict[str, Any]], i: int) -> tuple[list[Any], list[tuple[Any, str]]]:
    """For the step after i: which of its focus items already exist on screen at step i, and the rest."""
    on_screen = candidates(steps[i])
    ids = {item for item, _ in on_screen}
    focus = steps[i + 1]["focus"]
    return [f for f in focus if f in ids], [c for c in on_screen if c[0] not in focus]


def eligible(steps: list[dict[str, Any]], qtype: str, i: int, strict: bool) -> bool:
    if qtype == "next_focus":
        correct, others = pointable(steps, i)
        if not correct or not others:
            return False
        return not strict or set(steps[i + 1]["focus"]) != set(steps[i]["focus"])
    return steps[i]["kind"] in ARRAY_LIKE and steps[i + 1]["data"] != steps[i]["data"]


def show(values: list[Any]) -> str:
    return "[" + ", ".join(str(v) for v in values) + "]"


def pointing_question(steps: list[dict[str, Any]], i: int, rng: random.Random) -> Question:
    correct_ids, others = pointable(steps, i)
    on_screen = dict(candidates(steps[i]))
    right = rng.choice(correct_ids)
    options = [(right, on_screen[right])] + rng.sample(others, min(3, len(others)))
    rng.shuffle(options)
    return Question("next_focus", i, "Which one does the next step involve?", [label for _, label in options],
                    [item for item, _ in options].index(right), steps[i + 1]["note"])


def outcome_question(steps: list[dict[str, Any]], i: int, rng: random.Random) -> Question:
    answer, before = steps[i + 1]["data"], steps[i]["data"]
    wrong: list[list[Any]] = [before]  # "nothing changes" is the classic wrong answer
    for _ in range(12):
        copy = list(answer)
        if len(copy) >= 2:
            a, b = rng.sample(range(len(copy)), 2)
            copy[a], copy[b] = copy[b], copy[a]
        else:
            copy.append(rng.randint(1, 9))
        if copy != answer and copy not in wrong:
            wrong.append(copy)
    options = [answer] + wrong[1:3] + wrong[:1]
    options = [options[0], *{show(o): o for o in options[1:]}.values()]
    rng.shuffle(options)
    shape = SHAPE_NAMES[steps[i]["kind"]]
    return Question("after_next", i, f"What will the {shape} look like after the next step?",
                    [show(o) for o in options], options.index(answer), steps[i + 1]["note"])


def generate(steps: list[dict[str, Any]], seed: str) -> Question | None:
    """Pick a step and a question type, then build the question. None if the run is too short for one."""
    rng = random.Random(seed)
    for strict in (True, False):
        pool = [(qtype, i) for i in range(len(steps) - 1) for qtype in ("next_focus", "after_next")
                if eligible(steps, qtype, i, strict)]
        if pool:
            qtype, i = rng.choice(pool)
            build = pointing_question if qtype == "next_focus" else outcome_question
            return build(steps, i, rng)
    return None


def sign(payload: dict[str, Any], key: str) -> str:
    body = base64.urlsafe_b64encode(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).decode()
    mac = hmac.new(key.encode(), body.encode(), hashlib.sha256).hexdigest()
    return f"{body}.{mac}"


def verify(token: str, key: str, now: float | None = None) -> dict[str, Any] | None:
    """The payload if the token is genuine and not expired, otherwise None."""
    body, _, mac = token.partition(".")
    expected = hmac.new(key.encode(), body.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(mac, expected):
        return None
    try:
        payload = json.loads(base64.urlsafe_b64decode(body.encode()))
    except ValueError:
        return None
    if not isinstance(payload, dict) or payload.get("exp", 0) < (time.time() if now is None else now):
        return None
    return payload
