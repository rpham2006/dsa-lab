"""Binary search tree and min-heap."""

from typing import Any

from .trace import Recorder

Ops = list[tuple[str, int | None]]


def snapshot(nodes: dict[int, dict[str, Any]], root: int | None) -> dict[str, Any]:
    return {"root": root, "nodes": [{"id": i, **nodes[i]} for i in sorted(nodes)]}


def binary_search_tree(ops: Ops, rec: Recorder) -> None:
    nodes: dict[int, dict[str, Any]] = {}
    root: int | None = None
    next_id = 0
    rec.add(snapshot(nodes, root), "Start with an empty tree. Smaller values go left, bigger values go right.")

    def show(note: str, focus: tuple[int, ...] | list[int] = (), **marks: list[int]) -> None:
        rec.add(snapshot(nodes, root), note, focus=focus, **marks)

    def search(value: int) -> tuple[int | None, int | None]:
        """Walk down from the root. Returns (node holding value or None, its parent)."""
        parent, current = None, root
        while current is not None:
            node = nodes[current]
            if value == node["value"]:
                return current, parent
            show(f"{value} {'<' if value < node['value'] else '>'} {node['value']}, so go {'left' if value < node['value'] else 'right'}.",
                 [current], visit=[current])
            parent, current = current, node["left" if value < node["value"] else "right"]
        return None, parent

    def replace_child(parent: int | None, old: int, new: int | None) -> None:
        nonlocal root
        if parent is None:
            root = new
        else:
            nodes[parent]["left" if nodes[parent]["left"] == old else "right"] = new

    for op, value in ops:
        found, parent = search(value)
        if op == "find":
            show(f"Found {value}." if found is not None else f"Fell off the tree: {value} is not here.",
                 [found] if found is not None else [], **({"found": [found]} if found is not None else {}))
        elif op == "insert":
            if found is not None:
                show(f"{value} is already in the tree, so nothing changes.", [found], found=[found])
                continue
            nodes[next_id] = {"value": value, "left": None, "right": None}
            if parent is None:
                root = next_id
            else:
                nodes[parent]["left" if value < nodes[parent]["value"] else "right"] = next_id
            show(f"Insert {value} here, as a new leaf.", [next_id], new=[next_id])
            next_id += 1
        elif found is None:  # delete a value that is not there
            show(f"{value} is not in the tree, so there is nothing to delete.")
        else:  # delete
            node = nodes[found]
            show(f"Found {value}. Now remove it.", [found], found=[found])
            if node["left"] is not None and node["right"] is not None:
                successor, successor_parent = node["right"], found
                while nodes[successor]["left"] is not None:
                    show(f"Look for the smallest value in the right subtree: at {nodes[successor]['value']}, keep going left.",
                         [successor], visit=[successor])
                    successor_parent, successor = successor, nodes[successor]["left"]
                show(f"Two children: {value} is replaced by the next bigger value, {nodes[successor]['value']}.",
                     [successor], visit=[successor])
                node["value"] = nodes[successor]["value"]
                replace_child(successor_parent, successor, nodes[successor]["right"])
                del nodes[successor]
                show(f"Moved {node['value']} up and removed its old spot.", [found], new=[found])
            else:
                child = node["left"] if node["left"] is not None else node["right"]
                replace_child(parent, found, child)
                del nodes[found]
                show(f"Removed {value}." if child is None else f"Removed {value}; its only child takes its place.",
                     [child] if child is not None else [])


def min_heap(ops: Ops, rec: Recorder) -> None:
    heap: list[int] = []
    rec.add(heap, "Start with an empty min-heap. Every parent is no bigger than its children, so the smallest is at the top.")
    for op, value in ops:
        if op == "insert":
            heap.append(value)
            i = len(heap) - 1
            rec.add(heap, f"Add {value} at the end of the array.", focus=[i], new=[i])
            while i > 0:
                parent = (i - 1) // 2
                rec.add(heap, f"Compare {heap[i]} with its parent {heap[parent]}.", focus=[i, parent], compare=[i, parent])
                if heap[parent] <= heap[i]:
                    break
                heap[parent], heap[i] = heap[i], heap[parent]
                rec.add(heap, f"{heap[parent]} is smaller, so it moves up.", focus=[parent, i], swap=[parent, i])
                i = parent
        elif not heap:
            rec.add(heap, "The heap is empty, so there is nothing to remove.")
        else:  # extract_min
            smallest = heap[0]
            rec.add(heap, f"The smallest item is at the top: {smallest}. Take it out.", focus=[0], min=[0])
            last = heap.pop()
            if heap:
                heap[0] = last
                rec.add(heap, f"Move the last item, {last}, to the top.", focus=[0], new=[0])
            else:
                rec.add(heap, f"Removed {smallest}. The heap is empty now.")
            i = 0
            while heap:
                left, right = 2 * i + 1, 2 * i + 2
                child = left
                if right < len(heap) and heap[right] < heap[left]:
                    child = right
                if left >= len(heap):
                    break
                rec.add(heap, f"Compare {heap[i]} with its smaller child {heap[child]}.", focus=[i, child], compare=[i, child])
                if heap[i] <= heap[child]:
                    break
                heap[i], heap[child] = heap[child], heap[i]
                rec.add(heap, f"{heap[i]} is smaller, so it moves up.", focus=[i, child], swap=[i, child])
                i = child
