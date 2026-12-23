"""TITLE: WILSY HR21 calendar worker canonical EOS lifecycle wiring.
VERSION: v1.0.0-HR21-CANONICAL-SERVER-LIFECYCLE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify explicit opt-in, source/config preflight and orderly shutdown.
SECURITY / PRIVACY POSTURE: Synthetic Mongo and worker dependencies; no AWS/provider calls.
TENANT BOUNDARY: Worker source retains exact-tenant checks.
AUTHORITY BOUNDARY: Lifecycle wiring does not grant tenant IAM or provider consent.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
import asyncio
from types import SimpleNamespace

import pytest

from tools.eos.api import server as server_module


def _lifecycle(app, name):
    matches = [callback for callback in app.router.on_startup + app.router.on_shutdown
               if callback.__name__ == name]
    assert len(matches) == 1
    return matches[0]


@pytest.mark.asyncio
async def test_calendar_worker_is_inert_without_explicit_opt_in(monkeypatch):
    app = server_module.WilsyAPIServer().get_app()
    monkeypatch.delenv("WILSY_HR21_CALENDAR_WORKER_ENABLED", raising=False)
    await _lifecycle(app, "start_hr21_calendar_worker")()
    assert app.state.hr21_calendar_worker_enabled is False
    assert app.state.hr21_calendar_worker_status == "DISABLED"
    assert not hasattr(app.state, "hr21_calendar_worker_task")


@pytest.mark.asyncio
async def test_calendar_worker_requires_canonical_mongo_and_dedicated_runtime_configuration(monkeypatch):
    app = server_module.WilsyAPIServer().get_app()
    monkeypatch.setenv("WILSY_HR21_CALENDAR_WORKER_ENABLED", "true")
    monkeypatch.setenv("WILSY_HR21_CALENDAR_WORKER_ROLE_ARN",
                       "arn:aws:iam::123456789012:role/WilsyCalendarEventWorker")
    monkeypatch.setenv("WILSY_HR21_CALENDAR_KMS_KEY_ID", "alias/hr21-calendar")
    monkeypatch.setenv("AWS_REGION", "af-south-1")
    monkeypatch.setattr(server_module, "get_database", lambda: None)
    monkeypatch.setattr(server_module, "get_client", lambda: None)
    await _lifecycle(app, "start_hr21_calendar_worker")()
    assert app.state.hr21_calendar_worker_enabled is False
    assert app.state.hr21_calendar_worker_status == "SOURCE_UNAVAILABLE"


@pytest.mark.asyncio
async def test_calendar_worker_arms_only_with_exact_runtime_bindings_and_drains_on_shutdown(monkeypatch):
    app = server_module.WilsyAPIServer().get_app()
    client = object()
    database = SimpleNamespace(client=client)
    started = []

    async def fake_worker(**kwargs):
        started.append(kwargs)

    monkeypatch.setenv("WILSY_HR21_CALENDAR_WORKER_ENABLED", "true")
    monkeypatch.setenv("WILSY_HR21_CALENDAR_WORKER_ROLE_ARN",
                       "arn:aws:iam::123456789012:role/WilsyCalendarEventWorker")
    monkeypatch.setenv("WILSY_HR21_CALENDAR_KMS_KEY_ID", "alias/hr21-calendar")
    monkeypatch.setenv("AWS_REGION", "af-south-1")
    monkeypatch.setattr(server_module, "get_database", lambda: database)
    monkeypatch.setattr(server_module, "get_client", lambda: client)
    monkeypatch.setattr(server_module, "run_interview_calendar_worker_service", fake_worker)

    await _lifecycle(app, "start_hr21_calendar_worker")()
    assert app.state.hr21_calendar_worker_enabled is True
    assert app.state.hr21_calendar_worker_status == "ARMED"
    await asyncio.sleep(0)
    assert len(started) == 1
    assert started[0]["database"] is database
    assert started[0]["mongo_client"] is client
    assert started[0]["worker_id"] == "wilsy-eos-hr21-calendar-worker"

    await _lifecycle(app, "stop_hr21_calendar_worker")()
    assert started[0]["stop_event"].is_set()
    assert app.state.hr21_calendar_worker_enabled is False
    assert app.state.hr21_calendar_worker_status == "STOPPED"


def test_calendar_worker_shutdown_is_registered_before_canonical_database_disconnect():
    app = server_module.WilsyAPIServer().get_app()
    shutdown_names = [callback.__name__ for callback in app.router.on_shutdown]
    assert shutdown_names.index("stop_hr21_calendar_worker") < shutdown_names.index("stop_database")
    startup_names = [callback.__name__ for callback in app.router.on_startup]
    assert startup_names.index("start_database") < startup_names.index("start_hr21_calendar_worker")
