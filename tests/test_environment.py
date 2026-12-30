"""Checks on the building graph and the exposure field."""

import networkx as nx
import pytest

from stalealert.environment import build_building, compute_exposure_rates, get_exits


def test_building_has_two_exits_reachable_from_every_node():
    graph = build_building()
    exits = get_exits(graph)
    assert exits == ["exit_east", "exit_west"]
    assert 8 <= graph.number_of_nodes() <= 12
    assert all(nx.has_path(graph, node, e) for node in graph for e in exits)


def test_all_edge_weights_are_positive():
    weights = [w for _, _, w in build_building().edges(data="weight")]
    assert all(w > 0 for w in weights)


def test_exposure_rates_match_hand_calculation():
    rates = compute_exposure_rates(build_building(), "lab", radius=10, max_rate=1)
    assert rates["lab"] == pytest.approx(1.0)  # distance 0
    assert rates["hall_center"] == pytest.approx(0.6)  # distance 4
    assert rates["hall_east"] == pytest.approx(0.1)  # distance 9
    assert rates["exit_west"] == 0.0  # distance 15, beyond the radius


def test_unknown_hazard_node_is_rejected():
    with pytest.raises(ValueError, match="Unknown hazard"):
        compute_exposure_rates(build_building(), "nowhere", radius=10, max_rate=1)
