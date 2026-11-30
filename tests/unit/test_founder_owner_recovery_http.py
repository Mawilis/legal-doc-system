"""TITLE: WILSY EOS Founder Recovery HTTP Certificate
VERSION: v1.0.0
AUTHORITY: Test-only FastAPI transport and exact admission boundary assertions.
EPITOME: Prove routes cannot widen scope, grant from caller fields, replay after
uncertainty or conflate command admission with independently verified evidence.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_founder_owner_recovery_http.py
COLLABORATION / OWNERSHIP: Tenant router; canonical coordinator and runtime composer.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0 adds strict schema, scope, unavailable authority and reconciliation tests.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic context/source results; no bearer or live data.
TENANT BOUNDARY: Canonical constants exercised without actual authentication grants.
AUTHORITY BOUNDARY: HTTP test doubles are never proof of authenticated browser acceptance.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import Mock

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from tools.eos.api import tenant_router as http
from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.auth.founder_legacy_owner_recovery import FounderOwnerRecoveryResult, TENANT
from tools.eos.auth.founder_owner_recovery_transaction import (
    COMMAND_ID, FounderOwnerRecoveryTransaction, FounderOwnerRecoveryReadbackRequired,
)
from tools.eos.auth.identity import SovereignIdentity
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_authorization import TenantAuthorizationDecision, TenantAuthorizationReason
from tools.eos.auth.tenant_ownership_signed_provider import FOUNDER_PRINCIPAL
from tools.eos.auth.tenant_ownership_verifier import TenantOwnershipVerificationError

PATH = f"/api/tenants/{TENANT}/ownership/founder-recovery"


def context(principal=FOUNDER_PRINCIPAL):
    return TenantAuthorizationContext(
        SovereignIdentity(identity_id=principal, tenant_id=TENANT, username=None, email=None,
            auth_method="JWT", status=PrincipalStatus.ACTIVE, principal_scope="GLOBAL",
            workspace_id="WILSY_HEADQUARTERS", session_reference="synthetic-session",
            membership_revision=0, capacity_revision=0), TENANT,
        TenantAuthorizationDecision(True, TenantAuthorizationReason.AUTHORIZED,
                                    "tenant_owner", "ENTERPRISE_ADMIN"))


@pytest.fixture
def client(monkeypatch):
    app = FastAPI()
    app.include_router(http.tenant_router)
    app.dependency_overrides[http._PROFILE_READ_AUTHORIZATION] = lambda: context()
    result = FounderOwnerRecoveryResult(TENANT, FOUNDER_PRINCIPAL, 1, "test-evidence", "TENANT_OWNER", 0)
    service = SimpleNamespace(validate_actor=FounderOwnerRecoveryTransaction.validate_actor,
                              execute=Mock(return_value=result), reconcile=Mock(return_value=result))
    builder = Mock(return_value=service)
    monkeypatch.setattr(http, "build_founder_owner_recovery", builder)
    with TestClient(app) as transport:
        yield transport, app, builder, service


def test_recovery_and_readback_use_separate_execution_modes(client):
    transport, _, builder, service = client
    response = transport.post(PATH, json={"governance_reference": COMMAND_ID})
    assert response.status_code == 200
    assert response.json()["status"] == "ACTIVE"
    assert response.json()["role_id"] == "TENANT_OWNER"
    builder.assert_called_with(for_execution=True)
    service.execute.assert_called_once()
    response = transport.get(PATH)
    assert response.status_code == 200
    builder.assert_called_with(for_execution=False)
    service.execute.assert_called_once()
    service.reconcile.assert_called_once()


def test_scope_mismatch_denies_before_runtime_or_provider(client):
    transport, _, builder, _ = client
    response = transport.post(PATH.replace(TENANT, "other-tenant"),
                              json={"governance_reference": COMMAND_ID})
    assert response.status_code == 403
    builder.assert_not_called()


def test_another_principal_cannot_use_the_case(client):
    transport, app, builder, _ = client
    app.dependency_overrides[http._PROFILE_READ_AUTHORIZATION] = lambda: context("unrelated-principal")
    response = transport.post(PATH, json={"governance_reference": COMMAND_ID})
    assert response.status_code == 403
    builder.assert_not_called()


@pytest.mark.parametrize("body", [
    {"governance_reference": "another-case"},
    {"governance_reference": COMMAND_ID, "role_id": "TENANT_OWNER"},
    {"governance_reference": COMMAND_ID, "verified": True},
    {"governance_reference": COMMAND_ID, "principal_id": FOUNDER_PRINCIPAL},
])
def test_caller_cannot_supply_authority_or_another_case(client, body):
    transport, _, builder, _ = client
    assert transport.post(PATH, json=body).status_code == 422
    builder.assert_not_called()


def test_absent_verifier_returns_structured_unavailable_without_execution(client):
    transport, _, builder, service = client
    builder.side_effect = TenantOwnershipVerificationError("OWNERSHIP_PROVIDER_CONFIGURATION_INVALID")
    response = transport.post(PATH, json={"governance_reference": COMMAND_ID})
    assert response.status_code == 503
    assert response.json()["detail"]["error"] == "OWNERSHIP_PROVIDER_CONFIGURATION_INVALID"
    service.execute.assert_not_called()


def test_uncertain_postcommit_readback_returns_202_and_does_not_replay(client):
    transport, _, _, service = client
    service.execute.side_effect = FounderOwnerRecoveryReadbackRequired("OWNER_POST_COMMIT_READBACK_REQUIRED")
    response = transport.post(PATH, json={"governance_reference": COMMAND_ID})
    assert response.status_code == 202
    assert response.json()["status"] == "RECONCILIATION_REQUIRED"
    assert "role_id" not in response.json()
    assert transport.get(PATH).json()["status"] == "ACTIVE"
    service.execute.assert_called_once()


def test_absent_case_readback_never_asserts_active_or_submits_command(client):
    transport, _, _, service = client
    service.reconcile.return_value = None
    response = transport.get(PATH)
    assert response.json() == {"status": "NOT_RECOVERED", "command_reference": COMMAND_ID}
    service.execute.assert_not_called()


# ARTIFACT: tests/unit/test_founder_owner_recovery_http.py
# VERSION: v1.0.0
# AUTHORITY BOUNDARY: Synthetic transport certification only; no browser/authentication or grant claim.
# TENANT POSTURE: Other tenant/principal/case and caller authority fields denied.
# FAIL-CLOSED POSTURE: Provider absence and unknown readback remain explicit; no automatic replay.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
