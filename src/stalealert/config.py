"""All adjustable simulation settings, kept in one place."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SimulationConfig:
    """Settings for one run. Frozen, so a run cannot change its own settings.

    The default numbers are illustrative. They are not calibrated to real data.
    """

    n_occupants: int = 20
    hazard_node: str = "lab"
    hazard_radius: float = 10.0  # graph distance at which exposure reaches zero
    max_exposure_rate: float = 1.0  # exposure per step at the hazard itself
    seed: int = 42
    max_steps: int = 100  # safety stop so a run can never loop forever

    def __post_init__(self) -> None:
        if self.n_occupants < 1:
            raise ValueError("n_occupants must be at least 1")
        if self.hazard_radius <= 0:
            raise ValueError("hazard_radius must be positive")
        if self.max_exposure_rate < 0:
            raise ValueError("max_exposure_rate cannot be negative")
        if self.max_steps < 1:
            raise ValueError("max_steps must be at least 1")
