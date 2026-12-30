"""Route choice.

Week 1 has one rule: walk the shortest path to the nearest exit, ignoring the
hazard. The guidance policies in docs/research_spec.md are not implemented yet.
"""

import networkx as nx

from stalealert.environment import get_exits


def shortest_path_to_nearest_exit(graph: nx.Graph, start: str) -> list[str]:
    """Return the nodes from `start` to the closest exit, both ends included.

    Ties between exits go to the alphabetically first exit, so the result
    never depends on chance.
    """
    distances, paths = nx.single_source_dijkstra(graph, start)
    reachable = [node for node in get_exits(graph) if node in distances]
    if not reachable:
        raise ValueError(f"No exit is reachable from {start!r}")
    nearest = min(reachable, key=lambda node: (distances[node], node))
    return paths[nearest]
