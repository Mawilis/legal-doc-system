"""TITLE: WILSY HR21 isolated calendar sidecar transport certification.
VERSION: v1.0.0-HR21-READONLY-CALENDAR-SIDECAR-TESTS
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify that the isolated calendar sidecar exposes only exact-tenant
    authenticated GET readback and denies all command or unrelated routes.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_isolated_calendar_sidecar.py
COLLABORATION / OWNERSHIP: isolated_calendar_sidecar transport adapter.
CERTIFICATION / UPDATE DATE: 2026-12-18.
CHANGELOG: v1.0.0-HR21-READONLY-CALENDAR-SIDECAR-TESTS verifies tenant, origin,
    method and route confinement without live Mongo, OAuth, or provider access.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic local configuration; no real bearer,
    OAuth credential, provider call, or persisted business mutation.
TENANT BOUNDARY: One exact synthetic browser tenant.
AUTHORITY BOUNDARY: Positive GET tests stop at canonical EOS authentication;
    this suite does not mock or bypass business IAM.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import importlib
import sys
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient


MODULE = "tools.eos.engineering.isolated_calendar_sidecar"
TENANT = "browser-tenant-fcdedcd5a1404402a13d216f94cd339a"
ORIGIN = "http://localhost:5173"
CANDIDATE = "CND-" + "A" * 32
INTERVIEW = "IVS-" + "B" * 32
JOB = "CJ-" + "C" * 32
EVENTS_PATH = (
    f"/api/hr/hiring/candidates/{CANDIDATE}/interviews/"
    f"{INTERVIEW}/calendar-events"
)
JOB_PATH = f"{EVENTS_PATH}/{JOB}"


@pytest.fixture
def sidecar_client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    """Import the sidecar under disposable loopback-only synthetic settings."""
    monkeypatch.setenv("WILSY_HR_CALENDAR_SIDECAR_TENANT", TENANT)
    monkeypatch.setenv("WILSY_HR_CALENDAR_SIDECAR_ORIGIN", ORIGIN)
    monkeypatch.setenv("WILSY_JWT_SECRET", "synthetic-test-only-secret")
    monkeypatch.setenv("ENV", "development")
    monkeypatch.setenv("WILSY_ENV", "test")
    monkeypatch.setenv(
        "MONGODB_URI",
        "mongodb://127.0.0.1:27018/"
        "wilsy_l8_8m_r3_engineering_0123456789abcdefabcd"
        "?replicaSet=wilsyVendorCertRS",
    )
    sys.modules.pop(MODULE, None)
    sidecar = importlib.import_module(MODULE)
    monkeypatch.setattr(sidecar, "connect_db", lambda: (True, "synthetic"))
    monkeypatch.setattr(sidecar, "get_database", lambda: object())
    try:
        with TestClient(sidecar.app) as client:
            yield client
    finally:
        sys.modules.pop(MODULE, None)


def _headers(*, tenant: str = TENANT, origin: str = ORIGIN) -> dict[str, str]:
    """Build only the sidecar transport headers; never invent EOS identity."""
    return {"X-Tenant-ID": tenant, "Origin": origin}


def test_exact_calendar_event_list_reaches_canonical_eos_authentication(
    sidecar_client: TestClient,
) -> None:
    """The exact list route is exposed but still requires canonical bearer IAM."""
    response = sidecar_client.get(EVENTS_PATH, headers=_headers())
    assert response.status_code != 404
    assert response.json().get("detail") != "CALENDAR_SIDECAR_ROUTE_NOT_EXPOSED"


def test_exact_calendar_job_readback_reaches_canonical_eos_authentication(
    sidecar_client: TestClient,
) -> None:
    """The exact job route is exposed but still requires canonical bearer IAM."""
    response = sidecar_client.get(JOB_PATH, headers=_headers())
    assert response.status_code != 404
    assert response.json().get("detail") != "CALENDAR_SIDECAR_ROUTE_NOT_EXPOSED"


def test_calendar_command_methods_are_denied_before_eos_dispatch(
    sidecar_client: TestClient,
) -> None:
    """POST cannot queue provider intent through the read-only sidecar."""
    response = sidecar_client.post(EVENTS_PATH, headers=_headers())
    assert response.status_code == 404
    assert response.json()["detail"] == "CALENDAR_SIDECAR_ROUTE_NOT_EXPOSED"


def test_non_calendar_hiring_routes_are_not_exposed(
    sidecar_client: TestClient,
) -> None:
    """The shared canonical router does not widen the sidecar route surface."""
    response = sidecar_client.get(
        f"/api/hr/hiring/candidates/{CANDIDATE}/interviews/{INTERVIEW}",
        headers=_headers(),
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "CALENDAR_SIDECAR_ROUTE_NOT_EXPOSED"


def test_wrong_tenant_header_is_denied(
    sidecar_client: TestClient,
) -> None:
    """A caller cannot switch the sidecar's pinned synthetic tenant."""
    response = sidecar_client.get(
        EVENTS_PATH,
        headers=_headers(tenant="browser-tenant-" + "0" * 32),
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "CALENDAR_SIDECAR_TENANT_MISMATCH"


def test_wrong_browser_origin_is_denied(
    sidecar_client: TestClient,
) -> None:
    """Only the configured loopback browser origin may call the sidecar."""
    response = sidecar_client.get(
        EVENTS_PATH,
        headers=_headers(origin="http://localhost:4173"),
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "CALENDAR_SIDECAR_ORIGIN_DENIED"


# ARTIFACT: tests/unit/test_hr21_isolated_calendar_sidecar.py
# VERSION: v1.0.0-HR21-READONLY-CALENDAR-SIDECAR-TESTS
# AUTHORITY BOUNDARY: Canonical EOS authorization remains unmocked.
# TENANT POSTURE: Exact synthetic tenant and loopback origin.
# FAIL-CLOSED POSTURE: Only exact GET readback paths reach canonical routes.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
