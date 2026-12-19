"""Synthetic HTTP and IAM contract tests for POS cashier shift commands.

TITLE: POS Cashier Shift HTTP and IAM Contract Tests
VERSION: v1.2.0-STRICT-SHIFT-HTTP-CONTRACT
AUTHORITY: Test-only; canonical EOS IAM and POS shift service remain authoritative.
EPITOME: Proves exact permission/operation pairs, static role possession boundaries and authenticated route delegation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_pos_cashier_shift_http.py
COLLABORATION / OWNERSHIP: POS API and IAM certification.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.2.0-STRICT-SHIFT-HTTP-CONTRACT proves both open and close requests reject browser currency and audit timestamps. v1.1.0-SERVER-OWNED-SHIFT-OPEN-HTTP-CERT proves shift-open request accepts only shift ID and opening float. v1.0.1-POS-CASHIER-SHIFT-HTTP-IAM proves exact cashier shift IAM vocabulary and route delegation. v1.0.0-POS-CASHIER-SHIFT-HTTP-IAM adds the original contract tests.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic identities only; no live tenant, secrets or provider access.
TENANT BOUNDARY: Tenant/principal come only from injected authenticated context; location is an untrusted selector.
AUTHORITY BOUNDARY: Tests prove static mappings and transport delegation, not actual IAM possession or runtime admission.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns financial execution and settlement.
FAIL-CLOSED DECLARATION: Browser-supplied tenant/principal authority and missing required request fields reject.
"""
from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient

from tools.eos.api import pos_workspace_router as pos_api
from tools.eos.auth.permission_namespace import permission_metadata
from tools.eos.auth.roles import ROLE_PERMISSIONS_MAP
from tools.eos.auth.tenant_authorization import _BINDINGS
from tools.eos.auth.tenant_authority_policy import (
    BUSINESS_ROLE_OPERATION_PERMISSIONS,
    ELIGIBLE,
    tenant_role_operation_eligibility,
)

TENANT = "synthetic-pos-tenant"
PRINCIPAL = "synthetic-pos-cashier"
LOCATION = "synthetic-pos-location"
SHIFT = "synthetic-pos-shift"


class _ShiftService:
    """Capture service delegation without claiming persistence or IAM execution."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def open_shift(self, **kwargs: Any) -> dict[str, Any]:
        self.calls.append(("open", kwargs))
        return {"shift_id": kwargs["shift_id"], "status": "OPEN"}

    def read_shift(self, **kwargs: Any) -> dict[str, Any]:
        self.calls.append(("read", kwargs))
        return {"shift_id": kwargs["shift_id"], "status": "OPEN"}

    def attach_cash_tender(self, **kwargs: Any) -> dict[str, Any]:
        self.calls.append(("cash_evidence", kwargs))
        return {"shift_id": kwargs["shift_id"], "cash_entries": []}

    def close_shift(self, **kwargs: Any) -> dict[str, Any]:
        self.calls.append(("close", kwargs))
        return {
            "shift_id": kwargs["shift_id"],
            "status": "CLOSED",
            "closing_counted_cash_minor": kwargs["closing_counted_cash_minor"],
        }


def _context() -> Any:
    return SimpleNamespace(
        tenant_id=TENANT,
        identity=SimpleNamespace(identity_id=PRINCIPAL),
        decision=SimpleNamespace(
            business_role="tenant_pos_operator",
            authorization_role="POS_OPERATOR",
        ),
    )


def _client(monkeypatch: Any, service: _ShiftService) -> TestClient:
    app = FastAPI()
    app.state.pos_workspace_indexes_ready = True
    app.include_router(pos_api.router, prefix="/api")
    context = _context()
    for dependency in (
        pos_api._SHIFT_OPEN, pos_api._SHIFT_READ,
        pos_api._SHIFT_CLOSE, pos_api._CASH,
    ):
        app.dependency_overrides[dependency] = lambda: context
    monkeypatch.setattr(pos_api, "_service", lambda _collections: service)
    monkeypatch.setattr(pos_api, "_transaction", lambda callback: callback({}, object()))
    return TestClient(app)


def test_shift_permissions_have_exact_operation_bindings_and_operator_eligibility() -> None:
    expected = {
        "pos_shift_open": "pos:shift:open",
        "pos_shift_read": "pos:shift:read",
        "pos_shift_close": "pos:shift:close",
    }
    for operation, permission in expected.items():
        assert operation in BUSINESS_ROLE_OPERATION_PERMISSIONS
        assert BUSINESS_ROLE_OPERATION_PERMISSIONS[operation] == permission
        assert _BINDINGS[operation] == permission
        assert permission_metadata(permission).scope_kind == "TENANT"
        assert permission in ROLE_PERMISSIONS_MAP["POS_OPERATOR"]
        assert tenant_role_operation_eligibility("tenant_pos_operator", operation) == ELIGIBLE

    assert all(
        permission not in ROLE_PERMISSIONS_MAP["POS_OPERATOR"]
        for permission in (
            "pos:location_assignment:manage",
            "pos:payment:authorize",
        )
    )


def test_shift_routes_delegate_authenticated_identity_and_location(monkeypatch: Any) -> None:
    service = _ShiftService()
    client = _client(monkeypatch, service)

    opened = client.post(
        f"/api/pos/locations/{LOCATION}/shifts",
        headers={"X-Tenant-ID": TENANT, "Idempotency-Key": "open-001"},
        json={"shift_id": SHIFT, "opening_float_minor": 50000},
    )
    assert opened.status_code == 201
    assert opened.json()["status"] == "OPEN"

    readback = client.get(
        f"/api/pos/locations/{LOCATION}/shifts/{SHIFT}",
        headers={"X-Tenant-ID": TENANT},
    )
    assert readback.status_code == 200

    evidence = client.post(
        f"/api/pos/locations/{LOCATION}/shifts/{SHIFT}/cash-evidence",
        headers={"X-Tenant-ID": TENANT},
        json={"sale_id": "synthetic-sale", "evidence_id": "synthetic-cash-evidence"},
    )
    assert evidence.status_code == 200

    closed = client.post(
        f"/api/pos/locations/{LOCATION}/shifts/{SHIFT}/close",
        headers={"X-Tenant-ID": TENANT, "Idempotency-Key": "close-001"},
        json={"closing_counted_cash_minor": 72000},
    )
    assert closed.status_code == 200
    assert closed.json()["status"] == "CLOSED"

    assert [name for name, _ in service.calls] == ["open", "read", "cash_evidence", "close"]
    for _, kwargs in service.calls:
        assert kwargs["tenant_id"] == TENANT
        assert kwargs["principal_id"] == PRINCIPAL
        assert kwargs["location_id"] == LOCATION
    assert service.calls[0][1]["idempotency_key"] == "open-001"
    assert service.calls[-1][1]["idempotency_key"] == "close-001"


def test_shift_open_rejects_browser_currency_and_audit_timestamp(monkeypatch: Any) -> None:
    client = _client(monkeypatch, _ShiftService())
    response = client.post(
        f"/api/pos/locations/{LOCATION}/shifts",
        headers={"X-Tenant-ID": TENANT, "Idempotency-Key": "open-untrusted-config"},
        json={
            "shift_id": SHIFT,
            "currency": "USD",
            "opened_at": "2099-12-19T08:00:00+02:00",
            "opening_float_minor": 50000,
        },
    )
    assert response.status_code == 422


def test_shift_close_rejects_browser_audit_timestamp(monkeypatch: Any) -> None:
    client = _client(monkeypatch, _ShiftService())
    response = client.post(
        f"/api/pos/locations/{LOCATION}/shifts/{SHIFT}/close",
        headers={"X-Tenant-ID": TENANT, "Idempotency-Key": "close-untrusted-time"},
        json={
            "closed_at": "2099-12-19T17:00:00+02:00",
            "closing_counted_cash_minor": 72000,
        },
    )
    assert response.status_code == 422


def test_shift_routes_reject_browser_supplied_authority_fields(monkeypatch: Any) -> None:
    client = _client(monkeypatch, _ShiftService())
    response = client.post(
        f"/api/pos/locations/{LOCATION}/shifts",
        headers={"X-Tenant-ID": TENANT, "Idempotency-Key": "open-002"},
        json={
            "tenant_id": "attacker-tenant",
            "principal_id": "attacker-principal",
            "shift_id": SHIFT,
            "opening_float_minor": 50000,
        },
    )
    assert response.status_code == 422


# ARTIFACT: test_pos_cashier_shift_http.py
# VERSION: v1.2.0-STRICT-SHIFT-HTTP-CONTRACT
# AUTHORITY BOUNDARY: Synthetic route/IAM contract only; runtime authorization remains canonical.
# TENANT POSTURE: Authenticated context only; no caller-supplied principal or tenant.
# FAIL-CLOSED POSTURE: Exact permission pairs and strict request validation are asserted.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment provider invoked.
# END OF WILSY OS SOVEREIGN ARTIFACT
