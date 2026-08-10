"""Self-contained fake plant, so this repo runs and tests without needing
`modbus-ot-bridge` or `plant-data-historian` cloned alongside it. The
tank physics and bang-bang pump control here are intentionally a small,
simplified duplicate of `modbus-ot-bridge/soft_plc/process_model.py` --
this repo is meant to be reviewable on its own, so it doesn't reach across
repo boundaries for its default behaviour. The real cross-repo wiring
(same dashboard, real Modbus data) lives in `docs/real_integration.md`
and `RealBridgeSource` below.
"""

from __future__ import annotations

from .data_source import PlantEvent, PlantStatus


class SimulatedSource:
    def __init__(
        self,
        level_pct: float = 50.0,
        low_setpoint: float = 15.0,
        high_setpoint: float = 85.0,
        fill_rate: float = 8.0,
        drain_rate: float = 3.0,
    ) -> None:
        self.level_pct = level_pct
        self.low_setpoint = low_setpoint
        self.high_setpoint = high_setpoint
        self.fill_rate = fill_rate
        self.drain_rate = drain_rate
        self._pump_on = False
        self._events: list[PlantEvent] = []
        self._tick = 0

    def step(self, dt_s: float = 1.0) -> None:
        low = self.level_pct <= self.low_setpoint
        high = self.level_pct >= self.high_setpoint

        was_pump_on = self._pump_on
        if low:
            self._pump_on = True
        if high:
            self._pump_on = False

        delta = (self.fill_rate if self._pump_on else 0.0) * dt_s - self.drain_rate * dt_s
        self.level_pct = max(0.0, min(100.0, self.level_pct + delta))
        self._tick += 1
        ts = f"t+{self._tick}s"

        if self._pump_on and not was_pump_on:
            self._events.append(PlantEvent(ts=ts, kind="pump_started", level_pct=self.level_pct))
        elif not self._pump_on and was_pump_on:
            self._events.append(PlantEvent(ts=ts, kind="pump_stopped", level_pct=self.level_pct))

    def read_status(self) -> PlantStatus:
        return PlantStatus(
            level_pct=self.level_pct,
            pump_run=self._pump_on,
            high_alarm=self.level_pct >= self.high_setpoint,
        )

    def recent_events(self, limit: int = 10) -> list[PlantEvent]:
        return list(reversed(self._events[-limit:]))
