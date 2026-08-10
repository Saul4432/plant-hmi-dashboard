import pytest

from hmi_dashboard.app import create_app
from hmi_dashboard.data_source import PlantEvent, PlantStatus


class FakeSource:
    def __init__(self, status: PlantStatus, events: list[PlantEvent]):
        self._status = status
        self._events = events

    def read_status(self) -> PlantStatus:
        return self._status

    def recent_events(self, limit: int = 10) -> list[PlantEvent]:
        return self._events[:limit]


@pytest.fixture
def client_normal():
    source = FakeSource(
        status=PlantStatus(level_pct=42.5, pump_run=True, high_alarm=False),
        events=[PlantEvent(ts="t+1s", kind="pump_started", level_pct=15.0)],
    )
    app = create_app(source)
    app.testing = True
    return app.test_client()


@pytest.fixture
def client_alarm():
    source = FakeSource(
        status=PlantStatus(level_pct=91.0, pump_run=False, high_alarm=True),
        events=[],
    )
    app = create_app(source)
    app.testing = True
    return app.test_client()


def test_index_page_loads(client_normal):
    resp = client_normal.get("/")
    assert resp.status_code == 200
    assert b"Panel de planta" in resp.data


def test_api_status_returns_the_source_data(client_normal):
    resp = client_normal.get("/api/status")
    body = resp.get_json()
    assert body["level_pct"] == 42.5
    assert body["pump_run"] is True
    assert body["high_alarm"] is False


def test_api_status_reflects_alarm_state(client_alarm):
    body = client_alarm.get("/api/status").get_json()
    assert body["high_alarm"] is True
    assert body["pump_run"] is False


def test_api_events_returns_a_json_list(client_normal):
    body = client_normal.get("/api/events").get_json()
    assert isinstance(body, list)
    assert body[0]["kind"] == "pump_started"


def test_api_events_respects_no_events(client_alarm):
    body = client_alarm.get("/api/events").get_json()
    assert body == []
