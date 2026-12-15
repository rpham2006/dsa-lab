"""Searching algorithms."""

from .trace import Recorder


def linear_search(values: list[int], target: int, rec: Recorder) -> None:
    a = list(values)
    rec.add(a, f"Start. Linear search checks each item in order, looking for {target}.")
    for i, value in enumerate(a):
        rec.add(a, f"Check position {i}: is {value} equal to {target}?", focus=[i], compare=[i])
        if value == target:
            rec.add(a, f"Found {target} at position {i}.", focus=[i], found=[i])
            return
    rec.add(a, f"{target} is not in the list.")


def binary_search(values: list[int], target: int, rec: Recorder) -> None:
    a = sorted(values)
    if a == list(values):
        start = f"Start. Binary search halves the search range each time, looking for {target}."
    else:
        start = f"Start. Binary search needs sorted data, so the list was sorted first. Looking for {target}."
    rec.add(a, start)
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        rec.add(a, f"Check the middle of positions {lo} to {hi}: {a[mid]} at position {mid}.", focus=[mid],
                compare=[mid], range=range(lo, hi + 1))
        if a[mid] == target:
            rec.add(a, f"Found {target} at position {mid}.", focus=[mid], found=[mid])
            return
        if a[mid] < target:
            lo = mid + 1
            rec.add(a, f"{a[mid]} is too small, so look right of position {mid}.", focus=[mid],
                    range=range(lo, hi + 1))
        else:
            hi = mid - 1
            rec.add(a, f"{a[mid]} is too big, so look left of position {mid}.", focus=[mid],
                    range=range(lo, hi + 1))
    rec.add(a, f"The range is empty, so {target} is not in the list.")
