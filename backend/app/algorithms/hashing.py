"""Hash table with separate chaining."""

from .trace import Recorder

BUCKETS = 7


def bucket_of(value: int) -> int:
    """The hash function. Python's % never gives a negative answer, and it is the same on every run."""
    return value % BUCKETS


def hash_table(ops: list[tuple[str, int | None]], rec: Recorder) -> None:
    table: list[list[int]] = [[] for _ in range(BUCKETS)]
    rec.add(table, f"Start with {BUCKETS} empty buckets. A value goes in bucket (value mod {BUCKETS}); clashes share a chain.")
    for op, value in ops:
        b = bucket_of(value)
        rec.add(table, f"{value} mod {BUCKETS} = {b}, so go to bucket {b}.", focus=[b], hash=[b])
        present = value in table[b]
        if op == "find":
            rec.add(table, f"{value} is in bucket {b}." if present else f"{value} is not in bucket {b}, so it is not in the table.",
                    focus=[b], **({"found": [b]} if present else {}))
        elif op == "insert":
            if present:
                rec.add(table, f"{value} is already in bucket {b}, so nothing changes.", focus=[b], found=[b])
            else:
                note = f"Bucket {b} already holds {table[b]}, so {value} joins the chain." if table[b] else f"Bucket {b} is empty, so {value} goes in."
                table[b].append(value)
                rec.add(table, note, focus=[b], new=[b])
        elif present:  # delete
            table[b].remove(value)
            rec.add(table, f"Removed {value} from bucket {b}.", focus=[b], removed=[b])
        else:
            rec.add(table, f"{value} is not in bucket {b}, so there is nothing to delete.", focus=[b])
