"""HTTP certification for exact-case Founder IAM projection reconciliation.

TITLE: WILSY Founder IAM Projection HTTP Certification
VERSION: v1.0.0-FOUNDER-IAM-PROJECTION-HTTP-CERT
AUTHORITY: Test-only authenticated context and mocked canonical source.
EPITOME: Prove strict Founder, tenant, evidence digest and command admission
for the separately authorized, one-time historical IAM projection repair.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_founder_owner_iam_projection_http.py
COLLABORATION / OWNERSHIP: WILSY EOS authorization.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-FOUNDER-IAM-PROJECTION-HTTP-CERT certifies exact HTTP gates.
COMPLIANCE: POPIA section 19; SOC 2 CC7.2; ISO 27001.
SECURITY / PRIVACY POSTURE: Synthetic session; no live credentials or documents.
TENANT BOUNDARY: Exact WILSY principal and canonical tenant.
AUTHORITY BOUNDARY: Mocked HTTP success is never live IAM issuance truth.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from unittest.mock import Mock

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from tools.eos.api import tenant_router as http
from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.auth.founder_owner_iam_projection_reconciliation import (
    RESOLUTION_SHA256, RESOLUTION_CERT_SHA256, GOVERNANCE_CERT_SHA256,
)
from tools.eos.auth.identity import SovereignIdentity
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_authorization import (
    TenantAuthorizationDecision, TenantAuthorizationReason,
)
from tools.eos.auth.tenant_ownership_signed_provider import FOUNDER_PRINCIPAL
from tools.eos.auth.tenant_ownership_trust_root_registry import SOLO_FOUNDER_TENANT

PATH = f"/api/tenants/{SOLO_FOUNDER_TENANT}/ownership/founder-iam-reconcile"
VALID_BODY = {
    "confirmation": "RECONCILE_EXISTING_WILSY_FOUNDER_IAM",
    "resolution_sha256": RESOLUTION_SHA256,
    "resolution_certificate_sha256": RESOLUTION_CERT_SHA256,
    "governance_certificate_sha256": GOVERNANCE_CERT_SHA256,
}


def context(principal: str = FOUNDER_PRINCIPAL) -> TenantAuthorizationContext:
    """Return synthetic, correctly scoped Owner business role without IAM Owner."""
    return TenantAuthorizationContext(
        SovereignIdentity(
            identity_id=principal, tenant_id=SOLO_FOUNDER_TENANT,
            username=None, email=None, auth_method="JWT",
            status=PrincipalStatus.ACTIVE, principal_scope="GLOBAL",
            workspace_id="WILSY_HEADQUARTERS",
            session_reference="synthetic-session",
            membership_revision=0, capacity_revision=0,
        ),
        SOLO_FOUNDER_TENANT,
        TenantAuthorizationDecision(
            True, TenantAuthorizationReason.AUTHORIZED,
            "tenant_owner", "ENTERPRISE_ADMIN",
        ),
    )


@pytest.fixture
def client(monkeypatch):
    """Use actual FastAPI schemas and auth boundary with no persistence."""
    app = FastAPI()
    app.include_router(http.tenant_router)
    app.dependency_overrides[http._PROFILE_READ_AUTHORIZATION] = lambda: context()
    operation = Mock(return_value={
        "status": "ACTIVE",
        "tenant_id": SOLO_FOUNDER_TENANT,
        "principal_id": FOUNDER_PRINCIPAL,
        "role_id": "TENANT_OWNER",
        "owner_evidence_admitted": False,
    })
    monkeypatch.setattr(http, "_founder_iam_projection_operation", operation)
    with TestClient(app) as transport:
        yield transport, app, operation


def test_explicit_reconciliation_and_readback_share_exact_auth_gate(client):
    """Accept request without an already existing TENANT_OWNER assignment."""
    transport, _, operation = client
    response = transport.post(PATH, json=VALID_BODY)
    assert response.status_code == 200
    assert response.json()["status"] == "ACTIVE"
    assert response.json()["owner_evidence_admitted"] is False
    assert operation.call_count == 1
    assert operation.call_args.kwargs["execute"] is True

    read = transport.get(PATH)
    assert read.status_code == 200
    assert read.json()["role_id"] == "TENANT_OWNER"
    assert operation.call_count == 2
    assert operation.call_args.kwargs["execute"] is False


@pytest.mark.parametrize("body", [
    {**VALID_BODY, "role_id": "TENANT_OWNER"},
    {**VALID_BODY, "principal_id": FOUNDER_PRINCIPAL},
    {**VALID_BODY, "verified": True},
    {**VALID_BODY, "resolution_sha256": "0" * 64},
    {**VALID_BODY, "confirmation": "APPROVE"},
    {key: value for key, value in VALID_BODY.items() if key != "confirmation"},
])
def test_caller_cannot_substitute_scope_authority_or_evidence(client, body):
    transport, _, operation = client
    assert transport.post(PATH, json=body).status_code == 422
    operation.assert_not_called()


def test_another_tenant_or_principal_denied_before_operation(client):
    transport, app, operation = client
    assert transport.post(
        PATH.replace(SOLO_FOUNDER_TENANT, "OTHER-TENANT"), json=VALID_BODY,
    ).status_code == 403
    operation.assert_not_called()
    app.dependency_overrides[http._PROFILE_READ_AUTHORIZATION] = lambda: context("other-principal")
    assert transport.post(PATH, json=VALID_BODY).status_code == 403
    operation.assert_not_called()


# ARTIFACT: tests/unit/test_founder_owner_iam_projection_http.py
# VERSION: v1.0.0-FOUNDER-IAM-PROJECTION-HTTP-CERT
# AUTHORITY BOUNDARY: Synthetic context only; no live IAM grant.
# TENANT POSTURE: Exact verified Owner business capacity, WILSY only.
# FAIL-CLOSED POSTURE: Role substitution, wrong principal, forged body deny.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
