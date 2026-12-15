"""Graph algorithms: BFS, DFS, Dijkstra and topological sort."""

from typing import Any

from .inputs import Graph
from .trace import Recorder


def view(graph: Graph, weighted: bool = False, **aux: Any) -> dict[str, Any]:
    return {"nodes": graph.nodes, "edges": graph.edges, "directed": graph.directed, "weighted": weighted, "aux": aux}


def by_order(graph: Graph, names) -> list[str]:
    return sorted(names, key=lambda n: graph.index[n])


def bfs(graph: Graph, rec: Recorder) -> None:
    start = graph.start
    seen, queue, order = {start}, [start], [start]

    def show(note: str, current: list[str], edge: str | None = None) -> None:
        rec.add(view(graph, queue=queue, order=order), note, focus=current, current=current,
                visited=by_order(graph, seen), frontier=queue, **{"edge-active": [edge] if edge else []})

    show(f"Start at {start}. Mark it as seen and put it in the queue.", [start])
    while queue:
        node = queue.pop(0)
        show(f"Take {node} from the front of the queue.", [node])
        for neighbour in graph.neighbours(node):
            edge = graph.edge_id[(node, neighbour)]
            if neighbour in seen:
                show(f"{neighbour} was already seen, so skip it.", [node], edge)
            else:
                seen.add(neighbour)
                queue.append(neighbour)
                order.append(neighbour)
                show(f"{neighbour} is new: mark it and add it to the back of the queue.", [node], edge)
    show(f"The queue is empty. BFS visited: {', '.join(order)}.", [])


def dfs(graph: Graph, rec: Recorder) -> None:
    seen: set[str] = set()
    path: list[str] = []
    order: list[str] = []

    def show(note: str, current: list[str], edge: str | None = None) -> None:
        rec.add(view(graph, path=path, order=order), note, focus=current, current=current,
                visited=by_order(graph, seen), frontier=path, **{"edge-active": [edge] if edge else []})

    def visit(node: str) -> None:
        seen.add(node)
        order.append(node)
        path.append(node)
        show(f"Visit {node}.", [node])
        for neighbour in graph.neighbours(node):
            edge = graph.edge_id[(node, neighbour)]
            if neighbour in seen:
                show(f"{neighbour} was already visited, so skip it.", [node], edge)
            else:
                show(f"Go deeper: from {node} to the unvisited {neighbour}.", [node], edge)
                visit(neighbour)
                show(f"Back at {node}. Try its next neighbour.", [node])
        path.pop()

    visit(graph.start)
    show(f"Done. DFS visited: {', '.join(order)}.", [])


def dijkstra(graph: Graph, rec: Recorder) -> None:
    start = graph.start
    distance: dict[str, int | None] = {name: None for name in graph.nodes}
    distance[start] = 0
    done: set[str] = set()

    def show(note: str, current: list[str], edge: str | None = None) -> None:
        reached = [n for n in graph.nodes if distance[n] is not None and n not in done]
        rec.add(view(graph, weighted=True, distances=dict(distance)), note, focus=current, current=current,
                visited=by_order(graph, done), frontier=reached, **{"edge-active": [edge] if edge else []})

    show(f"Start: the distance to {start} is 0. Every other node is unknown (∞).", [start])
    while True:
        candidates = [n for n in graph.nodes if n not in done and distance[n] is not None]
        if not candidates:
            break
        node = min(candidates, key=lambda n: (distance[n], graph.index[n]))
        done.add(node)
        show(f"Pick {node}: it is the closest node not finished yet (distance {distance[node]}).", [node])
        for neighbour, weight in graph.adjacency[node]:
            if neighbour in done:
                continue
            edge = graph.edge_id[(node, neighbour)]
            cost = distance[node] + weight
            if distance[neighbour] is None or cost < distance[neighbour]:
                distance[neighbour] = cost
                show(f"Going to {neighbour} through {node} costs {cost}. That is better, so update it.", [node], edge)
            else:
                show(f"Going to {neighbour} through {node} costs {cost}, which is no better than {distance[neighbour]}.", [node], edge)
    show("Done. These are the shortest distances. Nodes still showing ∞ cannot be reached.", [])


def topological_sort(graph: Graph, rec: Recorder) -> None:
    incoming = {name: 0 for name in graph.nodes}
    for edge in graph.edges:
        incoming[edge["to"]] += 1
    ready = [n for n in graph.nodes if incoming[n] == 0]
    order: list[str] = []

    def show(note: str, current: list[str], edge: str | None = None, **marks: list[str]) -> None:
        rec.add(view(graph, incoming=dict(incoming), order=order), note, focus=current, current=current,
                visited=order, frontier=ready, **{"edge-active": [edge] if edge else []}, **marks)

    show("Count the arrows pointing into each node. Nodes with none can go first.", [])
    while ready:
        node = ready.pop(0)
        order.append(node)
        show(f"Take {node} next. Nothing is still waiting on it to come first.", [node])
        for neighbour in graph.neighbours(node):
            incoming[neighbour] -= 1
            edge = graph.edge_id[(node, neighbour)]
            if incoming[neighbour] == 0:
                ready.append(neighbour)
                ready.sort(key=lambda n: graph.index[n])
                show(f"Remove the arrow {node} to {neighbour}. {neighbour} has none left, so it is ready.", [node], edge)
            else:
                show(f"Remove the arrow {node} to {neighbour}. {neighbour} still has {incoming[neighbour]} waiting.", [node], edge)
    if len(order) < len(graph.nodes):
        stuck = [n for n in graph.nodes if n not in order]
        show("Nodes are left over, so the graph has a cycle and no valid order exists.", [], cycle=stuck)
    else:
        show(f"Done. A valid order is: {', '.join(order)}.", [])
