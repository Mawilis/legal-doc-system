"""TITLE: WILSY-only Founder assessment compensating-control HTTP certification.
VERSION: v1.4.0-HR21-FASTAPI-137-ASGI-ADMISSION-CERT
AUTHORITY: WILSY OS Core Governance.
EPITOME: Verify a source-backed institutional Founder and Owner IAM are
required for a deliberate assessment decision, without paying-tenant bypass.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_founder_interview_plan_http.py
COLLABORATION / OWNERSHIP: Canonical assessment router, Owner IAM, Founder custody.
CERTIFICATION / UPDATE DATE: 2026-12-02.
CHANGELOG: v1.4.0-HR21-FASTAPI-137-ASGI-ADMISSION-CERT validates FastAPI 0.137 nested router registration through the supported OpenAPI composition and unauthenticated ASGI admission, not flat app.routes.
HISTORICAL CHANGELOG: v1.3.0-HR21-FRESH-ASGI-ROUTE-CERT certifies the actual Uvicorn server-first import in a clean Python process rather than false circular-import registration failures in reused pytest state.
HISTORICAL CHANGELOG: v1.2.2-HR21-ASGI-ROUTE-FAILURE-EVIDENCE captures non-sensitive registered route templates when exact Founder ASGI mounting fails, without exposing caller data.
HISTORICAL CHANGELOG: v1.2.1-HR21-ASGI-ROUTER-PREFIX-CERT checks internal hiring router path retains its /hr/hiring prefix before server /api mounting.
HISTORICAL CHANGELOG: v1.2.0-HR21-FOUNDER-ASGI-ROUTE-CERT proves the Founder POST endpoint is mounted by EOS server composition, not merely defined in an unmounted module.
HISTORICAL CHANGELOG: v1.1.0-HR21-FOUNDER-CANONICAL-AUTHORITY-BINDINGS proves Founder operation is present in both canonical permission vocabulary and operation binding, while customer tenant stays denied.
HISTORICAL CHANGELOG: v1.0.0-HR21-FOUNDER-DECISION-BOUNDARIES certifies exact tenant,
unique current Founder source, acknowledged risk and independent customer IAM.
COMPLIANCE: AGENTS.md; POPIA section 19; NIST SP 800-171 AC-5; COSO.
SECURITY / PRIVACY POSTURE: Synthetic role records, no private identity or API.
TENANT BOUNDARY: Canonical Wilsy tenant only.
AUTHORITY BOUNDARY: No implicit Owner role assignment or candidate decision.
FINANCIAL AUTHORITY BOUNDARY: No offer or monetary authority.
"""
from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from tools.eos.api import interview_assessment_plan_router as route
from tools.eos.auth.roles import ROLE_PERMISSIONS_MAP
from tools.eos.auth.tenant_authorization import _BINDINGS
from tools.eos.auth.permission_namespace import permission_metadata, PermissionDisposition
from tools.eos.auth.tenant_authority_policy import ELIGIBILITY, ELIGIBLE, DENY


TENANT = "WILSYTENANT-4CD2FZ4O"
FOUNDER = "synthetic-founder-principal"
PLAN = "IAP-" + "A" * 32
REFERENCE = "WILSY-INSTITUTIONAL-FOUNDER-DESIGNATION-20261120"


def context(tenant=TENANT, principal=FOUNDER):
    return SimpleNamespace(tenant_id=tenant,
                           identity=SimpleNamespace(identity_id=principal))


def action(**changes):
    return route.FounderPlanAction(
        expected_revision=2, action="APPROVE",
        reason_code="Reviewed criteria and accepted Founder self-review risk",
        reviewed_evidence=True, accepts_self_review_risk=True, **changes,
    )


class Cursor:
    def __init__(self, rows):
        self.rows = rows

    def limit(self, number):
        return self.rows[:number]


class Designations:
    def __init__(self, rows):
        self.rows = rows

    def find(self, predicate, projection, session):
        assert session is not None
        assert predicate == {
            "tenant_id": TENANT, "designation": "Founder",
            "business_role": "tenant_owner", "state": "ACTIVE",
            "grants_permissions": False,
        }
        assert projection == {"principal_id": 1, "decision": 1}
        return Cursor(self.rows)


class FakePlans:
    def __init__(self):
        self.commands = []

    def get(self, *, tenant_id, plan_id, session):
        assert tenant_id == TENANT and plan_id == PLAN
        return {"requisition_id": "REQ-SYNTHETIC", "revision": 2,
                "status": "SUBMITTED"}

    def transition(self, **kwargs):
        self.commands.append(kwargs)
        return {"status": "APPROVED", "revision": 3,
                "decision_control_mode": "FOUNDER_COMPENSATING_CONTROL"}


class FakeRequisitions:
    def get(self, *, tenant_id, requisition_id, session):
        assert tenant_id == TENANT and requisition_id == "REQ-SYNTHETIC"
        return SimpleNamespace(status=route.RequisitionStatus.APPROVED)


def test_founder_endpoint_is_mounted_in_fresh_eos_asgi_process():
    """Import EOS exactly as Uvicorn does, not after pytest's router fixtures.

    Importing the assessment router first in an in-process test can leave
    circular import snapshots with zero interview routes. A fresh interpreter
    imports server first, matching the real application entrypoint.
    """
    import subprocess
    import sys

    script = """
from tools.eos.api.server import app
from fastapi.testclient import TestClient
path=('/api/hr/hiring/requisitions/{requisition_id}/'
      'interview-plans/{plan_id}/founder-decision')
spec=app.openapi().get('paths', {})
assert 'post' in spec.get(path, {}), {
    'founder_in_openapi':path in spec,
    'plan_path_count':len([p for p in spec if 'interview-plans' in p]),
}
# The request has deliberately invalid credentials. It must be admitted to
# an existing route's authentication boundary, not a missing FastAPI route.
client=TestClient(app,raise_server_exceptions=False)
response=client.post(
    '/api/hr/hiring/requisitions/REQ-SYNTHETIC/interview-plans/IAP-SYNTHETIC/founder-decision',
    json={'expected_revision':2,'action':'APPROVE',
          'reason_code':'Specific synthetic control risk accepted',
          'reviewed_evidence':True,'accepts_self_review_risk':True},
    headers={'Idempotency-Key':'synthetic-test'},
)
assert response.status_code != 404, 'FOUNDER_ROUTE_NOT_MOUNTED'
"""
    result = subprocess.run(
        [sys.executable, "-c", script], capture_output=True, text=True,
        timeout=40, check=False,
    )
    assert result.returncode == 0, result.stderr[-1800:]


def test_founder_permission_is_separate_from_customer_checker():
    assert route._FOUNDER.permission_id == "hr:interview_plan:founder_decide"
    assert route._FOUNDER.platform_employer_permission_id == (
        "platform_employer:interview_plan:founder_decide")
    assert "platform_employer:interview_plan:founder_decide" in (
        ROLE_PERMISSIONS_MAP["TENANT_OWNER"])
    assert "platform_employer:interview_plan:founder_decide" not in (
        ROLE_PERMISSIONS_MAP["HR_DIRECTOR"])
    assert "hr:interview_plan:founder_decide" not in ROLE_PERMISSIONS_MAP["TENANT_OWNER"]
    operation = "platform_employer_interview_plan_founder_decide"
    assert ELIGIBILITY["tenant_owner"][operation] == ELIGIBLE
    assert ELIGIBILITY["tenant_hr_director"][operation] == ELIGIBLE
    assert ELIGIBILITY["tenant_hr_manager"][operation] == DENY
    assert ELIGIBILITY["tenant_owner"]["hr_interview_plan_founder_decide"] == DENY
    assert _BINDINGS[operation] == "platform_employer:interview_plan:founder_decide"
    assert permission_metadata("platform_employer:interview_plan:founder_decide").disposition == PermissionDisposition.CANONICAL
    assert permission_metadata("hr:interview_plan:founder_decide").disposition == PermissionDisposition.CANONICAL


def test_explicit_founder_command_checks_unique_source_and_replays_eos(monkeypatch):
    plans = FakePlans()
    monkeypatch.setattr(route, "get_database", lambda: {
        route.FOUNDER_DESIGNATIONS: Designations([{
            "principal_id": FOUNDER, "decision": REFERENCE,
        }])
    })
    monkeypatch.setattr(route, "_transaction",
        lambda command, *, mutate: command(
            plans, FakeRequisitions(), object()))
    result = asyncio.run(route.decide_interview_plan_as_wilsy_founder(
        "REQ-SYNTHETIC", PLAN, action(), "synthetic-idempotency", context()))
    assert result["decision_control_mode"] == "FOUNDER_COMPENSATING_CONTROL"
    assert len(plans.commands) == 1
    command = plans.commands[0]
    assert command["founder_compensating_control"] is True
    assert command["control_risk_acknowledged"] is True
    assert command["founder_designation_ref"] == REFERENCE
    assert command["expected_revision"] == 2
    assert command["actor_principal_id"] == FOUNDER


def test_foreign_tenant_never_enters_founder_transaction(monkeypatch):
    monkeypatch.setattr(route, "_transaction",
        lambda *args, **kwargs: pytest.fail("Foreign tenant executed transaction"))
    with pytest.raises(HTTPException) as denied:
        asyncio.run(route.decide_interview_plan_as_wilsy_founder(
            "REQ-SYNTHETIC", PLAN, action(), "key", context("CUSTOMER-TENANT")))
    assert denied.value.status_code == 403


@pytest.mark.parametrize("rows", [
    [], [{"principal_id": "other", "decision": REFERENCE}],
    [{"principal_id": FOUNDER, "decision": REFERENCE},
     {"principal_id": "other", "decision": REFERENCE}],
])
def test_missing_foreign_or_multiple_founders_fail_closed(monkeypatch, rows):
    plans = FakePlans()
    monkeypatch.setattr(route, "get_database", lambda: {
        route.FOUNDER_DESIGNATIONS: Designations(rows),
    })
    monkeypatch.setattr(route, "_transaction",
        lambda command, *, mutate: command(
            plans, FakeRequisitions(), object()))
    with pytest.raises(HTTPException) as denied:
        asyncio.run(route.decide_interview_plan_as_wilsy_founder(
            "REQ-SYNTHETIC", PLAN, action(), "key", context()))
    assert denied.value.status_code == 403
    assert plans.commands == []


def test_acknowledgement_and_evidence_are_mandatory():
    for key in ("reviewed_evidence", "accepts_self_review_risk"):
        data = {"expected_revision": 2, "action": "APPROVE",
                "reason_code": "Specific evidence and control risk accepted",
                "reviewed_evidence": True, "accepts_self_review_risk": True}
        data[key] = False
        with pytest.raises(ValidationError):
            route.FounderPlanAction(**data)


# ARTIFACT: tests/unit/test_hr21_founder_interview_plan_http.py
# VERSION: v1.4.0-HR21-FASTAPI-137-ASGI-ADMISSION-CERT
# AUTHORITY BOUNDARY: Source-level proof; live identity unproven until browser.
# TENANT POSTURE: No paying-tenant Founder decision.
# FAIL-CLOSED POSTURE: No business decision without current Founder and Owner IAM.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
