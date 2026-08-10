"""The seam that makes this dashboard reusable against ANY plant data
source: a plain Protocol, not a concrete dependency. In this repo it's
satisfied by `SimulatedSource` (self-contained, no external services) so
the project runs and tests on its own. In the full pipeline it's
satisfied by a real adapter over `modbus-ot-bridge` + `plant-data-historian`
(see `docs/real_integration.md`) -- same HTML/JS, same tests, only the
data source object changes. This is dependency inversion applied for a
concrete, honest reason: an HMI screen should not care whether the reading
underneath it came from a simulator or a real PLC.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class PlantStatus:
    level_pct: float
    pump_run: bool
    high_alarm: bool


@dataclass
class PlantEvent:
    ts: str
    kind: str
    level_pct: float


class PlantDataSource(Protocol):
    def read_status(self) -> PlantStatus: ...
    def recent_events(self, limit: int = 10) -> list[PlantEvent]: ...
