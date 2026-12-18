"""TITLE: WILSY HR21 canonical calendar forwarder certification.
VERSION: v1.1.0-HR21-CANONICAL-FORWARDER-TESTS
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify exact-route read-only forwarding, bearer/tenant pass-through,
    response fidelity and fail-closed isolation without Mongo or live EOS.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_isolated_calendar_sidecar.py
COLLABORATION / OWNERSHIP: isolated_calendar_sidecar transport adapter.
CERTIFICATION / UPDATE DATE: 2026-12-18.
CHANGELOG: v1.1.0-HR21-CANONICAL-FORWARDER-TESTS replaces Mongo/router startup
    assumptions with deterministic HTTPX transport tests against canonical EOS.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic tenant, origin and bearer only; no live
    Mongo, provider, invitation, OAuth or business mutation.
TENANT BOUNDARY: Exact synthetic tenant and local browser origin.
AUTHORITY BOUNDARY: Tests verify forwarding only; canonical EOS remains the
    unmocked production authentication and authorization authority.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import importlib
import sys
from collections.abc import Iterator

import httpx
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
def forwarder_client(
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[tuple[TestClient, list[httpx.Request]]]:
    """Import under synthetic scope and intercept all canonical EOS HTTP calls."""
    monkeypatch.setenv("WILSY_HR_CALENDAR_SIDECAR_TENANT", TENANT)
    monkeypatch.setenv("WILSY_HR_CALENDAR_SIDECAR_ORIGIN", ORIGIN)
    sys.modules.pop(MODULE, None)
    sidecar = importlib.import_module(MODULE)
    captured: list[httpx.Request] = []

    def eos_handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(
            200,
            json={"source": "canonical-eos", "items": []},
            headers={"ETag": '"eos-revision-7"', "X-Request-ID": "synthetic-request"},
        )

    def client_factory() -> httpx.AsyncClient:
        return httpx.AsyncClient(
            base_url="http://127.0.0.1:9095",
            transport=httpx.MockTransport(eos_handler),
            follow_redirects=False,
            trust_env=False,
        )

    monkeypatch.setattr(sidecar, "_create_eos_client", client_factory)
    try:
        with TestClient(sidecar.app) as client:
            yield client, captured
    finally:
        sys.modules.pop(MODULE, None)


def _headers(
    *,
    tenant: str = TENANT,
    origin: str = ORIGIN,
    authorization: str = "Bearer synthetic-eos-session",
) -> dict[str, str]:
    """Build synthetic transport context; the sidecar does not mint identity."""
    return {
        "X-Tenant-ID": tenant,
        "Origin": origin,
        "Authorization": authorization,
        "Accept": "application/json",
    }


def test_exact_calendar_event_list_forwards_to_canonical_eos(
    forwarder_client: tuple[TestClient, list[httpx.Request]],
) -> None:
    client, captured = forwarder_client
    response = client.get(EVENTS_PATH, headers=_headers())
    assert response.status_code == 200
    assert response.json() == {"source": "canonical-eos", "items": []}
    assert len(captured) == 1
    assert captured[0].method == "GET"
    assert str(captured[0].url) == f"http://127.0.0.1:9095{EVENTS_PATH}"


def test_exact_calendar_job_readback_forwards_to_canonical_eos(
    forwarder_client: tuple[TestClient, list[httpx.Request]],
) -> None:
    client, captured = forwarder_client
    response = client.get(JOB_PATH, headers=_headers())
    assert response.status_code == 200
    assert len(captured) == 1
    assert captured[0].url.path == JOB_PATH


def test_bearer_tenant_and_query_are_forwarded_without_cookie_or_extra_headers(
    forwarder_client: tuple[TestClient, list[httpx.Request]],
) -> None:
    client, captured = forwarder_client
    response = client.get(
        EVENTS_PATH,
        params={"limit": "20", "offset": "0"},
        headers=_headers(),
    )
    assert response.status_code == 200
    forwarded = captured[0]
    assert forwarded.headers["authorization"] == "Bearer synthetic-eos-session"
    assert forwarded.headers["x-tenant-id"] == TENANT
    assert forwarded.url.query == b"limit=20&offset=0"
    assert "cookie" not in forwarded.headers
    assert "origin" not in forwarded.headers
    assert "host" not in forwarded.headers or forwarded.headers["host"] == "127.0.0.1:9095"


def test_canonical_response_status_body_and_safe_headers_are_preserved(
    forwarder_client: tuple[TestClient, list[httpx.Request]],
) -> None:
    client, _ = forwarder_client
    response = client.get(EVENTS_PATH, headers=_headers())
    assert response.status_code == 200
    assert response.headers["etag"] == '"eos-revision-7"'
    assert response.headers["x-request-id"] == "synthetic-request"


def test_calendar_command_methods_are_denied_without_eos_dispatch(
    forwarder_client: tuple[TestClient, list[httpx.Request]],
) -> None:
    client, captured = forwarder_client
    response = client.post(EVENTS_PATH, headers=_headers())
    assert response.status_code == 404
    assert response.json()["detail"] == "CALENDAR_SIDECAR_ROUTE_NOT_EXPOSED"
    assert captured == []


def test_non_calendar_hiring_routes_are_not_exposed(
    forwarder_client: tuple[TestClient, list[httpx.Request]],
) -> None:
    client, captured = forwarder_client
    response = client.get(
        f"/api/hr/hiring/candidates/{CANDIDATE}/interviews/{INTERVIEW}",
        headers=_headers(),
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "CALENDAR_SIDECAR_ROUTE_NOT_EXPOSED"
    assert captured == []


def test_wrong_tenant_header_is_denied_without_eos_dispatch(
    forwarder_client: tuple[TestClient, list[httpx.Request]],
) -> None:
    client, captured = forwarder_client
    response = client.get(
        EVENTS_PATH,
        headers=_headers(tenant="browser-tenant-" + "0" * 32),
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "CALENDAR_SIDECAR_TENANT_MISMATCH"
    assert captured == []


def test_wrong_browser_origin_is_denied_without_eos_dispatch(
    forwarder_client: tuple[TestClient, list[httpx.Request]],
) -> None:
    client, captured = forwarder_client
    response = client.get(EVENTS_PATH, headers=_headers(origin="http://localhost:4173"))
    assert response.status_code == 403
    assert response.json()["detail"] == "CALENDAR_SIDECAR_ORIGIN_DENIED"
    assert captured == []


def test_canonical_eos_authentication_failure_is_not_rewritten_as_success(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("WILSY_HR_CALENDAR_SIDECAR_TENANT", TENANT)
    monkeypatch.setenv("WILSY_HR_CALENDAR_SIDECAR_ORIGIN", ORIGIN)
    sys.modules.pop(MODULE, None)
    sidecar = importlib.import_module(MODULE)

    def denied_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"detail": "Not authenticated"})

    monkeypatch.setattr(
        sidecar,
        "_create_eos_client",
        lambda: httpx.AsyncClient(
            base_url="http://127.0.0.1:9095",
            transport=httpx.MockTransport(denied_handler),
            trust_env=False,
        ),
    )
    try:
        with TestClient(sidecar.app) as client:
            response = client.get(EVENTS_PATH, headers=_headers())
        assert response.status_code == 401
        assert response.json() == {"detail": "Not authenticated"}
    finally:
        sys.modules.pop(MODULE, None)


# ARTIFACT: tests/unit/test_hr21_isolated_calendar_sidecar.py
# VERSION: v1.1.0-HR21-CANONICAL-FORWARDER-TESTS
# AUTHORITY BOUNDARY: Canonical EOS authenticates and authorizes forwarded requests.
# TENANT POSTURE: Exact synthetic tenant and loopback browser origin.
# FAIL-CLOSED POSTURE: Denied routes never reach canonical EOS; no database access.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
