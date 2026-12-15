"""Checks user input before an algorithm runs. Errors are plain sentences."""

import re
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


MAX_NODES = 12
MAX_EDGES = 30
MAX_WEIGHT = 99


class Graph:
    """A checked graph. Neighbours are listed in the order the nodes were declared, so runs repeat exactly."""

    def __init__(self, nodes: list[str], edges: list[tuple[str, str, int]], directed: bool, start: str | None):
        self.nodes = nodes
        self.directed = directed
        self.start = start
        self.index = {name: i for i, name in enumerate(nodes)}
        self.edges = [{"from": u, "to": v, "weight": w} for u, v, w in edges]
        self.edge_id: dict[tuple[str, str], str] = {}
        adjacency: dict[str, list[tuple[str, int]]] = {name: [] for name in nodes}
        for u, v, w in edges:
            self.edge_id[(u, v)] = f"{u}-{v}"
            adjacency[u].append((v, w))
            if not directed:
                self.edge_id[(v, u)] = f"{u}-{v}"
                adjacency[v].append((u, w))
        self.adjacency = {name: sorted(pairs, key=lambda p: self.index[p[0]]) for name, pairs in adjacency.items()}

    def neighbours(self, node: str) -> list[str]:
        return [v for v, _ in self.adjacency[node]]


def parse_graph(params: Any, directed: bool | None = None, needs_start: bool = True) -> Graph:
    """`directed` forces the direction (topological sort); None lets the input choose."""
    params = parse_params(params)
    nodes = params.get("nodes")
    if not isinstance(nodes, list) or not 1 <= len(nodes) <= MAX_NODES:
        raise InputError(f"nodes must be a list of 1 to {MAX_NODES} names.")
    for name in nodes:
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9]{1,6}", name):
            raise InputError("Each node name must be 1 to 6 letters or digits.")
    if len(set(nodes)) != len(nodes):
        raise InputError("Node names must be different from each other.")
    raw_edges = params.get("edges")
    if not isinstance(raw_edges, list) or len(raw_edges) > MAX_EDGES:
        raise InputError(f"edges must be a list of up to {MAX_EDGES} edges.")
    if directed is None:
        directed = params.get("directed", False)
        if not isinstance(directed, bool):
            raise InputError("directed must be true or false.")
    edges: list[tuple[str, str, int]] = []
    seen: set[tuple[str, str]] = set()
    for raw in raw_edges:
        if not isinstance(raw, list) or len(raw) not in (2, 3):
            raise InputError("Each edge must look like [from, to] or [from, to, weight].")
        u, v = raw[0], raw[1]
        if u not in nodes or v not in nodes:
            raise InputError("Every edge must join two nodes from the node list.")
        if u == v:
            raise InputError("An edge cannot join a node to itself.")
        weight = parse_int(raw[2], "An edge weight", 1, MAX_WEIGHT) if len(raw) == 3 else 1
        key = (u, v) if directed else tuple(sorted((u, v)))
        if key in seen:
            raise InputError(f"The edge {u}-{v} is listed twice.")
        seen.add(key)
        edges.append((u, v, weight))
    start = None
    if needs_start:
        start = params.get("start")
        if start not in nodes:
            raise InputError("start must be one of the nodes.")
    return Graph(nodes, edges, directed, start)
