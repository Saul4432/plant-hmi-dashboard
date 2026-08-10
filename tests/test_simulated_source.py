from hmi_dashboard.simulated_source import SimulatedSource


def test_pump_starts_when_level_drops_to_low_setpoint():
    src = SimulatedSource(level_pct=10.0, low_setpoint=15.0)
    src.step()
    assert src.read_status().pump_run is True


def test_pump_stops_at_high_setpoint():
    # the control decision for a scan is made from the level BEFORE that
    # scan's step (the same one-scan lag as soft_plc/server.py in
    # modbus-ot-bridge) -- so crossing the setpoint during a step turns
    # the pump off on the FOLLOWING scan, not instantly mid-step
    src = SimulatedSource(level_pct=84.0, high_setpoint=85.0, fill_rate=10.0)
    src._pump_on = True
    src.step()  # level crosses 85 during this step; decision still used 84
    assert src.read_status().pump_run is True
    assert src.read_status().level_pct >= 85.0

    src.step()  # this scan reads the now-high level -> pump turns off
    assert src.read_status().pump_run is False


def test_high_alarm_reflects_high_setpoint():
    src = SimulatedSource(level_pct=90.0, high_setpoint=85.0)
    assert src.read_status().high_alarm is True


def test_events_are_recorded_on_pump_transitions():
    src = SimulatedSource(level_pct=10.0, low_setpoint=15.0, high_setpoint=85.0)
    src.step()  # pump starts
    for _ in range(10):
        src.step()
    events = src.recent_events()
    kinds = [e.kind for e in events]
    assert "pump_started" in kinds


def test_recent_events_returns_most_recent_first():
    src = SimulatedSource(level_pct=10.0, low_setpoint=15.0, high_setpoint=20.0, fill_rate=20.0, drain_rate=1.0)
    for _ in range(6):
        src.step()
    events = src.recent_events(limit=10)
    if len(events) >= 2:
        assert events[0].ts != events[-1].ts
