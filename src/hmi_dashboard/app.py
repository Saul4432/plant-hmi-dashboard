"""The HMI itself: one page, auto-refreshing via a small JS poll loop
against a JSON API -- deliberately the simplest thing that behaves like a
real operator screen (level gauge, pump/alarm state, recent event log),
not a client-side framework. A real SCADA/HMI package (Ignition,
WinCC) does the same job with more polish; the point here is the
data flow and the operator-facing decisions (what needs to be visible
in one glance, what turns red), not JS tooling.
"""

from __future__ import annotations

from dataclasses import asdict

from flask import Flask, jsonify, render_template

from .data_source import PlantDataSource


def create_app(data_source: PlantDataSource) -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/status")
    def api_status():
        status = data_source.read_status()
        return jsonify(asdict(status))

    @app.get("/api/events")
    def api_events():
        events = data_source.recent_events(limit=10)
        return jsonify([asdict(e) for e in events])

    return app
