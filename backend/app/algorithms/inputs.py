"""Checks user input before an algorithm runs. Errors are plain sentences."""

from typing import Any

MAX_ITEMS = 50
VALUE_LIMIT = 999


class InputError(ValueError):
    """The input is not something we can run."""


def parse_int(value: Any, name: str, low: int = -VALUE_LIMIT, high: int = VALUE_LIMIT) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise InputError(f"{name} must be a whole number.")
    if not low <= value <= high:
        raise InputError(f"{name} must be between {low} and {high}.")
    return value


def parse_params(params: Any) -> dict[str, Any]:
    if not isinstance(params, dict):
        raise InputError("Input must be an object.")
    return params


def parse_values(params: Any, max_items: int = MAX_ITEMS) -> list[int]:
    values = parse_params(params).get("values")
    if not isinstance(values, list) or not 1 <= len(values) <= max_items:
        raise InputError(f"values must be a list of 1 to {max_items} whole numbers.")
    return [parse_int(v, "Each value") for v in values]


def parse_target(params: Any) -> int:
    return parse_int(parse_params(params).get("target"), "target")


MAX_OPS = 30


def parse_ops(params: Any, allowed: dict[str, bool]) -> list[tuple[str, int | None]]:
    """A list of operations like {"op": "push", "value": 3}. `allowed` maps name -> takes a value."""
    ops = parse_params(params).get("ops")
    if not isinstance(ops, list) or not 1 <= len(ops) <= MAX_OPS:
        raise InputError(f"ops must be a list of 1 to {MAX_OPS} operations.")
    parsed: list[tuple[str, int | None]] = []
    for entry in ops:
        name = entry.get("op") if isinstance(entry, dict) else None
        if name not in allowed:
            raise InputError(f"Each operation must be one of: {', '.join(allowed)}.")
        parsed.append((name, parse_int(entry.get("value"), f"The value for {name}") if allowed[name] else None))
    return parsed
