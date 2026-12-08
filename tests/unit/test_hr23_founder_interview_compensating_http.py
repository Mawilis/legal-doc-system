"""TITLE: WILSY HR23 Founder interview compensating review HTTP contract.
VERSION: v1.1.3-SYNC-INTERVIEW-ROUTER-TEST-CERT
AUTHORITY: Python EOS canonical interviewer decision IAM and Founder designation.
EPITOME: Prevent generic Director/tenant exceptions and preserve source command.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr23_founder_interview_compensating_http.py
COLLABORATION / OWNERSHIP: HR interview assessment plan router and registry.
CERTIFICATION / UPDATE DATE: 2026-12-07.
CHANGELOG: v1.1.3-SYNC-INTERVIEW-ROUTER-TEST-CERT updates five direct-call assertions and certifies ten worker-thread-dispatched synchronous Mongo HTTP handlers, retaining principal, designation, and transaction denial evidence.
HISTORICAL CHANGELOG: v1.1.2-SOVEREIGN-FOUNDER-TEST-SEAL aligns test header and end seal and adds the required finance boundary.
HISTORICAL CHANGELOG: v1.1.0-FOUNDER-EXECUTIVE-HTTP-CERT tests exact tenant/Owner denial,
explicit exceptional acknowledgment, designated identity read and source command.
COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: Only synthetic references and principals.
TENANT BOUNDARY: No generic tenant Founder override.
AUTHORITY BOUNDARY: Independent authorization guard is a FastAPI dependency,
and durable designation is transaction-verified before registry mutation.
FINANCIAL AUTHORITY BOUNDARY: Test has no financial decision, execution, or settlement authority.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from __future__ import annotations

import inspect
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from tools.eos.api import interview_assessment_plan_router as target
from tools.eos.saas.domain.headcount_requisition import WILSY_COMPANY_TENANT_ID



@pytest.mark.parametrize(
    "endpoint",
    [
        target.read_interview_plan_basis,
        target.prepare_interview_plan,
        target.list_pending_interview_plan_decisions,
        target.list_interview_plans,
        target.read_interview_plan,
        target.submit_interview_plan,
        target.decide_interview_plan,
        target.list_founder_interview_plan_decisions,
        target.read_founder_interview_plan,
        target.founder_decide_interview_plan,
    ],
)
def test_sync_mongo_plan_endpoint_is_not_event_loop_blocking(endpoint) -> None:
    """FastAPI must dispatch blocking PyMongo plan routes in its worker pool."""
    assert not inspect.iscoroutinefunction(endpoint)


def ctx(tenant: str, role: str = "tenant_owner"):
    """Create a synthetic already-admitted dependency result."""
    return SimpleNamespace(
        tenant_id=tenant,
        decision=SimpleNamespace(business_role=role),
        identity=SimpleNamespace(identity_id="principal-test"),
    )


def payload(**overrides):
    """Construct explicit bounded exceptional decision body."""
    return target.FounderPlanDecision(**{
        "expected_revision": 2, "action": "APPROVE",
        "reason_code": "Documented canonical Founder compensating interview review.",
        "founder_override_acknowledged": True,
        **overrides,
    })


def invoke(body, context):
    """Call the endpoint directly; the separate FastAPI IAM dependency is tested structurally."""
    return target.founder_decide_interview_plan(
        "REQ-50EE73038BA5026E13BC5F40",
        "IAP-" + ("A" * 32), body, "test-idempotency", context,
    )


def test_exception_body_cannot_omit_ack_or_decision_reason():
    """Never permit silent Owner override by reusing normal checker body."""
    with pytest.raises(ValidationError):
        target.FounderPlanDecision(
            expected_revision=2, action="APPROVE",
            reason_code="Documented Founder exception review.",
        )
    with pytest.raises(ValidationError):
        payload(founder_override_acknowledged=False)
    with pytest.raises(ValidationError):
        payload(reason_code="too short")


def test_foreign_tenant_and_hr_director_cannot_invoke_founder_endpoint():
    """Every tenant other than the canonical company and HR capacities fail before IO."""
    for context in (ctx("tenant-paying-customer"),ctx(WILSY_COMPANY_TENANT_ID, "tenant_hr_director")):
        with pytest.raises(HTTPException) as failure:
            invoke(payload(), context)
        assert failure.value.status_code == 403
        assert failure.value.detail == "INTERVIEW_PLAN_FOUNDER_DECISION_NOT_AUTHORIZED"


def test_founder_designation_is_verified_within_source_transaction(monkeypatch):
    """Verify distinct Owner Founder designation and the exact revisioned source command."""
    observed = []
    class Plans:
        def get(self, *, tenant_id, plan_id, session):
            observed.append("read-plan")
            return {"requisition_id":"REQ-50EE73038BA5026E13BC5F40",
                    "created_by_principal_id":"principal-test"}
        def transition(self, **kwargs):
            observed.append(("transition", kwargs))
            return {"plan_id": kwargs["plan_id"],"status":"APPROVED"}
    def check_designation(*,principal_id,session):
        observed.append(("designation",principal_id,session))
    def check_requisition(requisitions,*,tenant,requisition_id,tx):
        observed.append(("role",tenant,requisition_id,tx))
    monkeypatch.setattr(target,"_require_canonical_founder_designation",check_designation)
    monkeypatch.setattr(target,"_approved",check_requisition)
    monkeypatch.setattr(target,"_transaction",lambda fn,*,mutate: fn(Plans(),object(),object()))
    result=invoke(payload(),ctx(WILSY_COMPANY_TENANT_ID))
    assert result["status"]=="APPROVED"
    assert observed[0][0]=="designation"
    assert observed[1][0]=="role"
    assert observed[2]=="read-plan"
    assert observed[3][1]["founder_compensating_review"] is True
    assert observed[3][1]["expected_revision"]==2
    assert observed[3][1]["actor_principal_id"]=="principal-test"


def test_same_endpoint_refuses_unrelated_role_maker(monkeypatch):
    """A Founder compensating review is not applicable to a plan by another maker."""
    class Plans:
        def get(self,**kwargs):
            return {"requisition_id":"REQ-50EE73038BA5026E13BC5F40",
                    "created_by_principal_id":"someone-else"}
        def transition(self,**kwargs):
            raise AssertionError("should never mutate")
    monkeypatch.setattr(target,"_require_canonical_founder_designation",lambda **kwargs:None)
    monkeypatch.setattr(target,"_approved",lambda *args,**kwargs:None)
    monkeypatch.setattr(target,"_transaction",lambda fn,*,mutate:fn(Plans(),object(),object()))
    with pytest.raises(HTTPException) as error:
        invoke(payload(),ctx(WILSY_COMPANY_TENANT_ID))
    assert error.value.status_code==409



def test_founder_queue_uses_existing_executive_governance_iam_not_hr_checker():
    """Separate Founder dependency and ordinary HR Director decision law."""
    from fastapi.routing import APIRoute
    from tools.eos.api.headcount_requisition_router import _DECIDE
    from tools.eos.api.interview_assessment_plan_router import _CHECKER
    assert target._FOUNDER_EXECUTIVE.platform_employer_permission_id == (
        "platform_employer:headcount_requisition:decide"
    )
    assert target._FOUNDER_EXECUTIVE.platform_employer_permission_id == (
        _DECIDE.platform_employer_permission_id
    )
    assert target._FOUNDER_EXECUTIVE.platform_employer_permission_id != (
        _CHECKER.platform_employer_permission_id
    )
    routes = {
        (route.path, tuple(route.methods)): route for route in target.router.routes
        if isinstance(route, APIRoute)
    }
    founder_routes = [route for route in routes.values()
                      if "founder-interview-plans" in route.path
                      or "founder-requisitions" in route.path
                      or route.path.endswith("/founder-decision")]
    assert len(founder_routes) == 3
    for route in founder_routes:
        dependencies = [dep.call for dep in route.dependant.dependencies]
        assert target._FOUNDER_EXECUTIVE in dependencies
        assert _CHECKER not in dependencies


def test_founder_queue_and_readback_verify_designation_before_source(monkeypatch):
    """Founder read permission is an active verified governance decision, not a title."""
    from tools.eos.saas.domain.headcount_requisition import RequisitionStatus
    record = SimpleNamespace(status=RequisitionStatus.APPROVED,
                             position_title="Senior Architect")
    seen = []
    class Requisitions:
        def get(self, *, tenant_id, requisition_id, session):
            seen.append("requisition")
            return record
    class Plans:
        def list_submitted(self, *, tenant_id, limit, session):
            seen.append("list")
            return {"items":[{
                "plan_id":"IAP-"+("A"*32),
                "requisition_id":"REQ-50EE73038BA5026E13BC5F40",
                "revision":2,"status":"SUBMITTED",
                "updated_at":"2026-12-05T00:00:00Z",
                "created_by_principal_id":"principal-test",
            }], "has_more":False}
        def get(self, *, tenant_id, plan_id, session):
            seen.append("get")
            return {"plan_id":plan_id,
                    "requisition_id":"REQ-50EE73038BA5026E13BC5F40",
                    "status":"SUBMITTED","revision":2,
                    "created_by_principal_id":"principal-test"}
    def designation(*,principal_id,session):
        seen.append("designation")
    monkeypatch.setattr(target,"_require_canonical_founder_designation",designation)
    monkeypatch.setattr(target,"_transaction",lambda fn,*,mutate: fn(Plans(),Requisitions(),object()))
    context=ctx(WILSY_COMPANY_TENANT_ID)
    queue=target.list_founder_interview_plan_decisions(12,context)
    assert queue["scope"]=="CURRENT_APPROVED_REQUISITIONS"
    assert queue["items"][0]["can_request_decision"] is False
    assert seen[0]=="designation"
    seen.clear()
    read=target.read_founder_interview_plan(
        "REQ-50EE73038BA5026E13BC5F40","IAP-"+("A"*32),context)
    assert read["status"]=="SUBMITTED"
    assert seen==["designation","requisition","get"]


def test_founder_queue_and_readback_reject_non_owner_before_source():
    """Ordinary HR Director and foreign tenants cannot enter Founder queue."""
    for context in (ctx("customer"),ctx(WILSY_COMPANY_TENANT_ID,"tenant_hr_director")):
        with pytest.raises(HTTPException) as denied:
            target.list_founder_interview_plan_decisions(12,context)
        assert denied.value.status_code==403
        with pytest.raises(HTTPException) as denied:
            target.read_founder_interview_plan(
                "REQ-50EE73038BA5026E13BC5F40","IAP-"+("A"*32),context)
        assert denied.value.status_code==403


# ARTIFACT: tests/unit/test_hr23_founder_interview_compensating_http.py
# VERSION: v1.1.3-SYNC-INTERVIEW-ROUTER-TEST-CERT
# AUTHORITY BOUNDARY: Synthetic direct handler checks; IAM dependency enforced by API mounting.
# TENANT POSTURE: Canonical single-tenant exception only.
# FAIL-CLOSED POSTURE: No self approval absent signed-off explicit override.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
