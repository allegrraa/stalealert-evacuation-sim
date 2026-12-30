"""The Mesa model: creates the world and advances time."""

import mesa
import networkx as nx

from stalealert.agents import Occupant
from stalealert.config import SimulationConfig
from stalealert.environment import build_building, compute_exposure_rates, get_exits
from stalealert.metrics import RunMetrics, count_evacuated, summarize, total_exposure


class EvacuationModel(mesa.Model):
    """Occupants leave a fictional building containing one fixed hazard."""

    def __init__(
        self, config: SimulationConfig | None = None, graph: nx.Graph | None = None
    ) -> None:
        self.config = config if config is not None else SimulationConfig()
        super().__init__(rng=self.config.seed)  # seeds self.random

        self.graph = graph if graph is not None else build_building()
        self.exposure_rates = compute_exposure_rates(
            self.graph,
            self.config.hazard_node,
            self.config.hazard_radius,
            self.config.max_exposure_rate,
        )
        self._create_occupants()

        self.datacollector = mesa.DataCollector(
            model_reporters={
                "evacuated": lambda m: count_evacuated(m.agents),
                "total_exposure": lambda m: total_exposure(m.agents),
            }
        )
        self.datacollector.collect(self)  # row 0: before anyone moves

    def _create_occupants(self) -> None:
        """Place each occupant at a random non-exit node."""
        exits = get_exits(self.graph)
        starts = [node for node in self.graph if node not in exits]
        for _ in range(self.config.n_occupants):
            Occupant(self, start=self.random.choice(starts))

    def step(self) -> None:
        """Advance one step. Mesa adds 1 to self.steps before this runs."""
        # Occupants do not affect each other yet, so their order is irrelevant.
        # Once congestion exists, order will matter and needs a deliberate rule.
        self.agents.do("step")
        self.datacollector.collect(self)
        self.running = count_evacuated(self.agents) < self.config.n_occupants

    def run(self) -> RunMetrics:
        """Step until everyone is out or max_steps is reached."""
        while self.running and self.steps < self.config.max_steps:
            self.step()
        return summarize(self.agents)
