"""Checks on complete simulation runs."""

import networkx as nx
import pytest

from stalealert import EvacuationModel, SimulationConfig
from stalealert.agents import Occupant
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


@pytest.mark.parametrize("seed", [0, 7, 42])
def test_same_seed_gives_identical_runs(seed):
    def run_and_record(seed: int) -> tuple:
        model = EvacuationModel(SimulationConfig(seed=seed))
        starts = [person.node for person in model.agents]
        metrics = model.run()
        # Compare each person, not only totals: different runs can share a total.
        people = [(p.route, p.exposure, p.evacuation_step) for p in model.agents]
        history = model.datacollector.get_model_vars_dataframe().to_dict("list")
        return starts, metrics, people, history

    assert run_and_record(seed) == run_and_record(seed)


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


def test_lab_occupant_matches_hand_trace():
    # Worked out by hand from the edge table and rate = 1 - distance / 10.
    # Do not update these numbers by copying the model's output.
    #
    # Route: lab -4- library -5- hall_east -4- exit_east, length 13.
    # Alternatives are longer: 14 to exit_east through hall_center, and
    # 15 to exit_west.
    #
    # Distance from the hazard (lab): lab 0, library 4, hall_east 9.
    # Exposure rate:                  lab 1.0, library 0.6, hall_east 0.1.
    config = SimulationConfig(
        n_occupants=1, hazard_node="lab", hazard_radius=10, max_exposure_rate=1
    )
    model = EvacuationModel(config)
    person = Occupant(model, start="lab")
    assert person.route == ["lab", "library", "hall_east", "exit_east"]
    assert person.exposure == 0

    # (node after the step, cumulative exposure after the step, evacuated?)
    expected = [
        ("library", 1.0, False),  # spent the step in lab
        ("hall_east", 1.6, False),  # spent the step in library
        ("exit_east", 1.7, True),  # spent the step in hall_east
    ]
    for node, exposure, evacuated in expected:
        model.step()
        assert person.node == node
        assert person.exposure == pytest.approx(exposure)
        assert person.evacuated is evacuated
    assert person.evacuation_step == 3


def test_run_waits_for_occupants_added_after_setup():
    model = EvacuationModel(SimulationConfig(n_occupants=1))
    for _ in range(3):
        Occupant(model, start="lab")
    metrics = model.run()
    assert metrics.n_evacuated == metrics.n_occupants == 4


def test_occupant_starting_at_an_exit_is_already_out():
    model = EvacuationModel(SimulationConfig(n_occupants=1))
    person = Occupant(model, start="exit_west")
    model.run()
    assert person.node == "exit_west"
    assert person.evacuation_step == 0
    assert person.exposure == 0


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
