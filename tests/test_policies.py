"""Checks on route choice."""

import networkx as nx
import pytest

from stalealert.environment import build_building, get_exits
from stalealert.policies import shortest_path_to_nearest_exit


def test_every_route_follows_real_edges_to_an_exit():
    graph = build_building()
    for start in graph:
        route = shortest_path_to_nearest_exit(graph, start)
        assert route[0] == start
        assert route[-1] in get_exits(graph)
        assert nx.is_path(graph, route)


def test_route_uses_weighted_distance():
    # From hall_center: east is 6 + 4 = 10, west is 7 + 4 = 11.
    route = shortest_path_to_nearest_exit(build_building(), "hall_center")
    assert route == ["hall_center", "hall_east", "exit_east"]


def test_tied_exits_are_broken_alphabetically():
    graph = nx.Graph()
    graph.add_node("room", kind="room")
    graph.add_node("exit_b", kind="exit")
    graph.add_node("exit_a", kind="exit")
    graph.add_edge("room", "exit_b", weight=1)
    graph.add_edge("room", "exit_a", weight=1)
    assert shortest_path_to_nearest_exit(graph, "room") == ["room", "exit_a"]


def test_unreachable_exit_raises_an_error():
    graph = nx.Graph()
    graph.add_node("room", kind="room")
    graph.add_node("exit_a", kind="exit")
    with pytest.raises(ValueError, match="No exit is reachable"):
        shortest_path_to_nearest_exit(graph, "room")
