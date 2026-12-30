"""The occupants of the building."""

from __future__ import annotations

from typing import TYPE_CHECKING

import mesa

from stalealert.policies import shortest_path_to_nearest_exit

if TYPE_CHECKING:  # avoids a circular import; only needed for type hints
    from stalealert.model import EvacuationModel


class Occupant(mesa.Agent):
    """One simulated person following a fixed route to an exit."""

    model: EvacuationModel

    def __init__(self, model: EvacuationModel, start: str) -> None:
        super().__init__(model)
        self.node = start
        self.route = shortest_path_to_nearest_exit(model.graph, start)
        self.route_index = 0  # where we are along self.route
        self.exposure = 0.0
        self.evacuation_step: int | None = None  # None means still inside
        if start == self.route[-1]:  # already at an exit, so already out
            self.evacuation_step = model.steps

    @property
    def evacuated(self) -> bool:
        return self.evacuation_step is not None

    def step(self) -> None:
        """Spend one step at the current node, then move one edge."""
        if self.evacuated:
            return
        self.accumulate_exposure()
        self.move()

    def accumulate_exposure(self) -> None:
        self.exposure += self.model.exposure_rates[self.node]

    def move(self) -> None:
        self.route_index += 1
        self.node = self.route[self.route_index]
        if self.node == self.route[-1]:
            self.evacuation_step = self.model.steps
