"""Outcome measurements. These functions only read occupants."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from statistics import mean
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from stalealert.agents import Occupant


@dataclass(frozen=True)
class RunMetrics:
    """Summary of a run. Times are in steps; exposure is in abstract units."""

    n_occupants: int
    n_evacuated: int
    mean_evacuation_time: float | None  # evacuees only; None if there are none
    max_evacuation_time: int | None
    total_exposure: float
    mean_exposure: float
    max_exposure: float


def count_evacuated(occupants: Iterable[Occupant]) -> int:
    return sum(occupant.evacuated for occupant in occupants)


def total_exposure(occupants: Iterable[Occupant]) -> float:
    return sum(occupant.exposure for occupant in occupants)


def summarize(occupants: Iterable[Occupant]) -> RunMetrics:
    """Summarize all occupants. Expects at least one."""
    people = list(occupants)
    exposures = [p.exposure for p in people]
    times = [p.evacuation_step for p in people if p.evacuation_step is not None]
    return RunMetrics(
        n_occupants=len(people),
        n_evacuated=len(times),
        mean_evacuation_time=mean(times) if times else None,
        max_evacuation_time=max(times) if times else None,
        total_exposure=sum(exposures),
        mean_exposure=mean(exposures),
        max_exposure=max(exposures),
    )
