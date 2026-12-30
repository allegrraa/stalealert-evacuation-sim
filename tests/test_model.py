"""Checks on complete simulation runs."""

import networkx as nx
import pytest

from stalealert import EvacuationModel, SimulationConfig
from stalealert.environment import get_exits


def test_everyone_evacuates_and_finishes_at_an_exit():
    model = EvacuationModel()
    metrics = model.run()
    assert metrics.n_evacuated == metrics.n_occupants == 20
    assert all(person.node in get_exits(model.graph) for person in model.agents)


def test_occupants_move_at_most_one_edge_per_step():
    model = EvacuationModel()
    while model.running:
        before = {person: person.node for person in model.agents}
        model.step()
        for person, old_node in before.items():
            stayed = person.node == old_node
            assert stayed or model.graph.has_edge(old_node, person.node)


def test_individual_exposure_never_decreases():
    model = EvacuationModel()
    while model.running:
        before = {person: person.exposure for person in model.agents}
        model.step()
        assert all(p.exposure >= old for p, old in before.items())


def test_same_seed_gives_identical_runs():
    first, second = EvacuationModel(), EvacuationModel()
    assert first.run() == second.run()
    first_history = first.datacollector.get_model_vars_dataframe()
    second_history = second.datacollector.get_model_vars_dataframe()
    assert first_history.equals(second_history)


def test_different_seeds_change_starting_positions():
    def starts(seed: int) -> list[str]:
        model = EvacuationModel(SimulationConfig(seed=seed))
        return [person.node for person in model.agents]

    assert starts(1) != starts(2)


def test_metrics_match_hand_calculation():
    # room -> exit_a is the only route, and the only possible start is the room.
    # The one step spent in the room, at the hazard, adds exposure 1.0.
    graph = nx.Graph()
    graph.add_node("room", kind="room")
    graph.add_node("exit_a", kind="exit")
    graph.add_edge("room", "exit_a", weight=2)
    config = SimulationConfig(n_occupants=3, hazard_node="room")
    metrics = EvacuationModel(config, graph).run()
    assert metrics.mean_evacuation_time == 1
    assert metrics.total_exposure == pytest.approx(3.0)


def test_exposure_equals_sum_of_rates_along_the_route():
    model = EvacuationModel()
    model.run()
    for person in model.agents:
        expected = sum(model.exposure_rates[node] for node in person.route[:-1])
        assert person.exposure == pytest.approx(expected)
        assert person.evacuation_step == len(person.route) - 1


def test_max_steps_stops_an_unfinished_run():
    model = EvacuationModel(SimulationConfig(max_steps=1))
    metrics = model.run()
    assert model.steps == 1
    assert metrics.n_evacuated < metrics.n_occupants


def test_invalid_config_is_rejected():
    with pytest.raises(ValueError):
        SimulationConfig(n_occupants=0)
