"""Linked list, stack and queue. Each takes a list of (operation, value) and a Recorder."""

from .trace import Recorder

Ops = list[tuple[str, int | None]]


def linked_list(ops: Ops, rec: Recorder) -> None:
    items: list[int] = []
    rec.add(items, "Start with an empty linked list. Each box points to the next one.")
    for op, value in ops:
        if op == "insert_head":
            items.insert(0, value)
            rec.add(items, f"Insert {value} at the head. The new box points to the old head.", focus=[0], new=[0])
        elif op == "insert_tail":
            for i in range(len(items)):
                rec.add(items, f"Walk along the list to reach the tail: at position {i}.", focus=[i], visit=[i])
            items.append(value)
            rec.add(items, f"Insert {value} at the tail.", focus=[len(items) - 1], new=[len(items) - 1])
        elif op == "find":
            walk(items, value, rec)
        else:  # delete
            index = walk(items, value, rec)
            if index is not None:
                del items[index]
                rec.add(items, f"Unlink {value}: its neighbours now point at each other.",
                        focus=[index - 1] if index > 0 else [])


def walk(items: list[int], value: int, rec: Recorder) -> int | None:
    """Visit boxes from the head until `value` is found. Returns its position, or None."""
    for i, item in enumerate(items):
        rec.add(items, f"Look for {value}: position {i} holds {item}.", focus=[i], visit=[i])
        if item == value:
            rec.add(items, f"Found {value} at position {i}.", focus=[i], found=[i])
            return i
    rec.add(items, f"{value} is not in the list.")
    return None


def stack(ops: Ops, rec: Recorder) -> None:
    items: list[int] = []
    rec.add(items, "Start with an empty stack. Items go on and come off the top (last in, first out).")
    for op, value in ops:
        if op == "push":
            items.append(value)
            rec.add(items, f"Push {value} onto the top.", focus=[len(items) - 1], new=[len(items) - 1])
        elif not items:
            rec.add(items, f"The stack is empty, so there is nothing to {op}.")
        elif op == "peek":
            rec.add(items, f"Peek: the top is {items[-1]}. It stays on the stack.", focus=[len(items) - 1],
                    top=[len(items) - 1])
        else:  # pop
            rec.add(items, f"Pop: the top item is {items[-1]}.", focus=[len(items) - 1], top=[len(items) - 1])
            removed = items.pop()
            rec.add(items, f"Removed {removed} from the top.", focus=[len(items) - 1] if items else [])


def queue(ops: Ops, rec: Recorder) -> None:
    items: list[int] = []
    rec.add(items, "Start with an empty queue. Items join at the back and leave from the front (first in, first out).")
    for op, value in ops:
        if op == "enqueue":
            items.append(value)
            rec.add(items, f"Enqueue {value} at the back.", focus=[len(items) - 1], new=[len(items) - 1])
        elif not items:
            rec.add(items, f"The queue is empty, so there is nothing to {op}.")
        elif op == "peek":
            rec.add(items, f"Peek: the front is {items[0]}. It stays in the queue.", focus=[0], front=[0])
        else:  # dequeue
            rec.add(items, f"Dequeue: the front item is {items[0]}.", focus=[0], front=[0])
            removed = items.pop(0)
            rec.add(items, f"Removed {removed} from the front.", focus=[0] if items else [])
