"""The list of algorithms the site offers, and how to run each one."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from . import graphs, hashing, linear, searching, sorting, trees
from .inputs import Graph, parse_graph, parse_ops, parse_target, parse_values
from .trace import Recorder


@dataclass(frozen=True)
class Algorithm:
    id: str
    name: str
    topic: str
    kind: str
    input_kind: str
    description: str
    time: str
    space: str
    default_input: dict[str, Any]
    run: Callable[[Any], list[dict[str, Any]]]
    ops: dict[str, bool] | None = None  # operation name -> takes a value (structures only)
    graph: dict[str, Any] | None = None  # what the graph editor should offer (graphs only)

    def info(self) -> dict[str, Any]:
        return {
            "id": self.id, "name": self.name, "topic": self.topic, "kind": self.kind,
            "input_kind": self.input_kind, "description": self.description,
            "time": self.time, "space": self.space, "default_input": self.default_input, "ops": self.ops, "graph": self.graph,
        }


def sort_runner(trace: Callable[[list[int], Recorder], None]) -> Callable[[Any], list[dict[str, Any]]]:
    def run(params: Any) -> list[dict[str, Any]]:
        rec = Recorder("array")
        trace(parse_values(params), rec)
        return rec.steps
    return run


def search_runner(trace: Callable[[list[int], int, Recorder], None]) -> Callable[[Any], list[dict[str, Any]]]:
    def run(params: Any) -> list[dict[str, Any]]:
        rec = Recorder("array")
        trace(parse_values(params), parse_target(params), rec)
        return rec.steps
    return run


def ops_runner(kind: str, allowed: dict[str, bool],
               trace: Callable[[list[tuple[str, int | None]], Recorder], None]) -> Callable[[Any], list[dict[str, Any]]]:
    def run(params: Any) -> list[dict[str, Any]]:
        rec = Recorder(kind)
        trace(parse_ops(params, allowed), rec)
        return rec.steps
    return run


def graph_algorithm(id: str, name: str, description: str, time: str, trace: Callable[[Graph, Recorder], None],
                    default_input: dict[str, Any], weighted: bool = False, directed: bool | None = None) -> Algorithm:
    needs_start = trace is not graphs.topological_sort

    def run(params: Any) -> list[dict[str, Any]]:
        rec = Recorder("graph")
        trace(parse_graph(params, directed=directed, needs_start=needs_start), rec)
        return rec.steps

    options = {"weighted": weighted, "directed": "choose" if directed is None else "always", "needs_start": needs_start}
    return Algorithm(id, name, "Graphs", "graph", "graph", description, time, "O(V)", default_input, run, graph=options)


def structure(id: str, name: str, kind: str, description: str, time: str, space: str,
              allowed: dict[str, bool], default_ops: list[dict[str, Any]], trace: Callable) -> Algorithm:
    return Algorithm(id, name, "Data structures", kind, "ops", description, time, space,
                     {"ops": default_ops}, ops_runner(kind, allowed, trace), allowed)


def v(op: str, value: int) -> dict[str, Any]:
    return {"op": op, "value": value}


UNSORTED = {"values": [5, 2, 9, 1, 7, 3]}
SORTED = {"values": [1, 3, 5, 7, 9, 11, 13], "target": 9}

ALGORITHMS: dict[str, Algorithm] = {a.id: a for a in [
    Algorithm("bubble-sort", "Bubble sort", "Sorting", "array", "array",
              "Compare neighbours and swap them when they are out of order. The biggest items bubble to the end.",
              "O(n²)", "O(1)", UNSORTED, sort_runner(sorting.bubble_sort)),
    Algorithm("insertion-sort", "Insertion sort", "Sorting", "array", "array",
              "Grow a sorted part on the left by sliding each new item back to where it belongs.",
              "O(n²)", "O(1)", UNSORTED, sort_runner(sorting.insertion_sort)),
    Algorithm("selection-sort", "Selection sort", "Sorting", "array", "array",
              "Find the smallest item in the rest of the list and swap it to the front.",
              "O(n²)", "O(1)", UNSORTED, sort_runner(sorting.selection_sort)),
    Algorithm("merge-sort", "Merge sort", "Sorting", "array", "array",
              "Split the list in half, sort each half, then merge the two sorted halves.",
              "O(n log n)", "O(n)", UNSORTED, sort_runner(sorting.merge_sort)),
    Algorithm("quick-sort", "Quick sort", "Sorting", "array", "array",
              "Pick a pivot, put smaller items before it and bigger after it, then sort each side.",
              "O(n log n) on average, O(n²) worst", "O(log n)", UNSORTED, sort_runner(sorting.quick_sort)),
    Algorithm("linear-search", "Linear search", "Searching", "array", "search",
              "Check each item in order until you find the one you want.",
              "O(n)", "O(1)", {"values": [4, 8, 15, 16, 23, 42], "target": 23}, search_runner(searching.linear_search)),
    Algorithm("binary-search", "Binary search", "Searching", "array", "search",
              "On sorted data, look at the middle and throw away the half that cannot hold the answer.",
              "O(log n)", "O(1)", SORTED, search_runner(searching.binary_search)),
    structure("linked-list", "Linked list", "list",
              "A chain of boxes where each box points to the next. Easy to insert, but you must walk to find anything.",
              "Insert at head O(1); find or delete O(n)", "O(n)",
              {"insert_head": True, "insert_tail": True, "find": True, "delete": True},
              [v("insert_tail", 4), v("insert_tail", 9), v("insert_head", 1), {"op": "find", "value": 9}, {"op": "delete", "value": 4}],
              linear.linked_list),
    structure("stack", "Stack", "stack",
              "Last in, first out, like a pile of plates. You only touch the top.",
              "Push, pop and peek are O(1)", "O(n)",
              {"push": True, "pop": False, "peek": False},
              [v("push", 3), v("push", 8), v("push", 5), {"op": "peek"}, {"op": "pop"}, {"op": "pop"}],
              linear.stack),
    structure("queue", "Queue", "queue",
              "First in, first out, like a line at a shop. Join at the back, leave from the front.",
              "Enqueue, dequeue and peek are O(1)", "O(n)",
              {"enqueue": True, "dequeue": False, "peek": False},
              [v("enqueue", 3), v("enqueue", 8), v("enqueue", 5), {"op": "peek"}, {"op": "dequeue"}, {"op": "dequeue"}],
              linear.queue),
    structure("hash-table", "Hash table", "hash",
              "Turn a value into a bucket number so you can jump straight to where it lives. Clashes share a chain.",
              "Insert, find and delete are O(1) on average, O(n) worst", "O(n)",
              {"insert": True, "find": True, "delete": True},
              [v("insert", 10), v("insert", 17), v("insert", 3), v("insert", 24), {"op": "find", "value": 17}, {"op": "delete", "value": 3}],
              hashing.hash_table),
    structure("binary-search-tree", "Binary search tree", "tree",
              "Each node has smaller values on its left and bigger values on its right, so searching halves the work.",
              "O(log n) when balanced, O(n) worst", "O(n)",
              {"insert": True, "find": True, "delete": True},
              [v("insert", 50), v("insert", 30), v("insert", 70), v("insert", 20), v("insert", 40), {"op": "find", "value": 40}, {"op": "delete", "value": 30}],
              trees.binary_search_tree),
    structure("min-heap", "Min-heap", "heap",
              "A tree stored in an array where every parent is no bigger than its children, so the smallest is always on top.",
              "Insert and remove-smallest are O(log n)", "O(n)",
              {"insert": True, "extract_min": False},
              [v("insert", 7), v("insert", 3), v("insert", 9), v("insert", 1), {"op": "extract_min"}],
              trees.min_heap),
    graph_algorithm("bfs", "Breadth-first search",
                    "Explore a graph level by level, visiting all the neighbours of a node before going further out.",
                    "O(V + E)", graphs.bfs, {"nodes": list("ABCDEF"), "start": "A",
                    "edges": [["A", "B"], ["A", "C"], ["B", "D"], ["C", "D"], ["C", "E"], ["D", "F"]], "directed": False}),
    graph_algorithm("dfs", "Depth-first search",
                    "Follow one path as deep as it goes, then back up and try the next branch.",
                    "O(V + E)", graphs.dfs, {"nodes": list("ABCDEF"), "start": "A",
                    "edges": [["A", "B"], ["A", "C"], ["B", "D"], ["C", "D"], ["C", "E"], ["D", "F"]], "directed": False}),
    graph_algorithm("dijkstra", "Dijkstra's shortest path",
                    "Find the cheapest route from one node to every other node, always finishing the closest node next.",
                    "O(V²) here; O((V + E) log V) with a heap", graphs.dijkstra,
                    {"nodes": list("ABCDEF"), "start": "A", "directed": False,
                     "edges": [["A", "B", 4], ["A", "C", 2], ["B", "C", 1], ["B", "D", 5], ["C", "D", 8],
                               ["C", "E", 10], ["D", "E", 2], ["D", "F", 6], ["E", "F", 3]]}, weighted=True),
    graph_algorithm("topological-sort", "Topological sort",
                    "Put the nodes of a directed graph in an order where every arrow points forwards, like course prerequisites.",
                    "O(V + E)", graphs.topological_sort,
                    {"nodes": list("ABCDEF"), "directed": True,
                     "edges": [["A", "C"], ["B", "C"], ["C", "D"], ["B", "E"], ["D", "F"], ["E", "F"]]}, directed=True),
]}
