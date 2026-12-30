"""The fictional building and the hazard's exposure field.

Nodes are rooms, hallways, or exits. Edge weights are abstract distances.
"""

import networkx as nx

# node name -> (kind, (x, y) drawing position)
NODES: dict[str, tuple[str, tuple[float, float]]] = {
    "exit_west": ("exit", (0, 1)),
    "exit_east": ("exit", (8, 1)),
    "hall_west": ("hall", (2, 1)),
    "hall_center": ("hall", (4, 1)),
    "hall_east": ("hall", (6, 1)),
    "office_a": ("room", (2, 2)),
    "office_b": ("room", (4, 2)),
    "lab": ("room", (4, 0)),
    "library": ("room", (6, 0)),
    "storage": ("room", (6, 2)),
}

# (node, node, distance)
EDGES: list[tuple[str, str, float]] = [
    ("exit_west", "hall_west", 4),
    ("hall_west", "hall_center", 7),
    ("hall_center", "hall_east", 6),
    ("hall_east", "exit_east", 4),
    ("office_a", "hall_west", 3),
    ("office_b", "hall_center", 3),
    ("office_a", "office_b", 5),
    ("lab", "hall_center", 4),
    ("lab", "library", 4),
    ("library", "hall_east", 5),
    ("storage", "hall_east", 2),
]


def build_building() -> nx.Graph:
    """Create the 10-node fictional building."""
    graph = nx.Graph()
    for name, (kind, position) in NODES.items():
        graph.add_node(name, kind=kind, pos=position)
    graph.add_weighted_edges_from(EDGES)
    return graph


def get_exits(graph: nx.Graph) -> list[str]:
    """Return exit names in alphabetical order."""
    return sorted(n for n, kind in graph.nodes(data="kind") if kind == "exit")


def compute_exposure_rates(
    graph: nx.Graph, hazard_node: str, radius: float, max_rate: float
) -> dict[str, float]:
    """Return the exposure gained per step at every node.

    The rate falls in a straight line from max_rate at the hazard to zero at
    `radius`, using weighted shortest-path distance:

        rate = max_rate * max(0, 1 - distance / radius)
    """
    if hazard_node not in graph:
        raise ValueError(f"Unknown hazard node: {hazard_node!r}")
    distances = nx.single_source_dijkstra_path_length(graph, hazard_node)
    # A node with no path to the hazard is infinitely far away, so its rate is 0.
    return {
        node: max_rate * max(0.0, 1 - distances.get(node, float("inf")) / radius)
        for node in graph
    }
