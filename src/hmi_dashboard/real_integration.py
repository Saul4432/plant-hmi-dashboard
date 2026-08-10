"""Adapter that satisfies the same `PlantDataSource` protocol using the
REAL stack: `modbus-ot-bridge`'s `PlcModbusClient` for live status, and
`plant-data-historian`'s queries for recent events. Imports are done
lazily inside `__init__`, on purpose: this repo must be installable and
testable on its own (see `simulated_source.py`), and should not force
pymodbus/sqlite wiring on anyone just reviewing the dashboard UI. Wiring
instructions and a worked example are in `docs/real_integration.md`.
"""

from __future__ import annotations

from .data_source import PlantEvent, PlantStatus


class RealBridgeSource:
    def __init__(self, plc_host: str = "127.0.0.1", plc_port: int = 15020, historian_conn=None) -> None:
        try:
            from bridge.modbus_client import PlcModbusClient  # type: ignore
        except ImportError as exc:  # pragma: no cover - exercised only with siblings cloned
            raise ImportError(
                "RealBridgeSource needs modbus-ot-bridge cloned as a sibling repo "
                "with its src/ on PYTHONPATH. See docs/real_integration.md."
            ) from exc

        self._client = PlcModbusClient(host=plc_host, port=plc_port)
        self._client.connect()
        self._historian_conn = historian_conn

    def read_status(self) -> PlantStatus:
        snap = self._client.read_snapshot()
        return PlantStatus(level_pct=snap.level_pct, pump_run=snap.pump_run, high_alarm=snap.high_alarm)

    def recent_events(self, limit: int = 10) -> list[PlantEvent]:
        if self._historian_conn is None:
            return []

        rows = self._historian_conn.execute(
            "SELECT ts, kind, level_pct FROM plc_event ORDER BY ts DESC LIMIT ?", (limit,)
        ).fetchall()
        return [PlantEvent(ts=r["ts"], kind=r["kind"], level_pct=r["level_pct"]) for r in rows]

    def close(self) -> None:
        self._client.close()
