"""TITLE: WILSY HR Director Interview Standards Task Queue Admission.
VERSION: v1.1.0-SYNC-QUEUE-THREADPOOL-CONTRACT
AUTHORITY: WILSY OS Core Governance.
EPITOME: Verify current approved requisition and maker-checker risk on
    independently checker-authorized submitted assessment queue read.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_director_plan_queue_http.py
COLLABORATION / OWNERSHIP: Interview assessment plan HTTP router and HR Overview.
CERTIFICATION / UPDATE DATE: 2026-12-07.
CHANGELOG: v1.1.0-SYNC-QUEUE-THREADPOOL-CONTRACT updates direct HTTP handler calls to match FastAPI sync-threadpool transaction handlers while keeping original assertions.\nHISTORICAL CHANGELOG: v1.0.0-HR-DIRECTOR-PENDING-PLANS-EXACT-SOURCE tests bounded
    submitted queue, stale requisition exclusion and own-maker no-action.
COMPLIANCE: AGENTS.md; POPIA section 19; Employment Equity Act.
SECURITY / PRIVACY POSTURE: No candidate identity, scores or contact data.
TENANT BOUNDARY: Only independently authorized exact tenant receives tasks.
AUTHORITY BOUNDARY: Read is not approve; maker-checker enforced at transition.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations
from types import SimpleNamespace
import pytest
from tools.eos.api import interview_assessment_plan_router as route


class SubmittedPlans:
    def list_submitted(self,*,tenant_id,limit,session):
        assert tenant_id=="TENANT-A" and limit==12 and session is not None
        return {"items":[
            {"plan_id":"IAP-1","requisition_id":"REQ-1",
             "revision":2,"status":"SUBMITTED",
             "updated_at":"2026-12-01T18:00:00+00:00",
             "created_by_principal_id":"manager"},
            {"plan_id":"IAP-2","requisition_id":"REQ-2",
             "revision":2,"status":"SUBMITTED",
             "updated_at":"2026-12-01T18:00:00+00:00",
             "created_by_principal_id":"director"},
            {"plan_id":"IAP-3","requisition_id":"REQ-3",
             "revision":2,"status":"SUBMITTED",
             "updated_at":"2026-12-01T18:00:00+00:00",
             "created_by_principal_id":"manager"},
        ],"limit":12,"has_more":False}


class Requisitions:
    def get(self,*,tenant_id,requisition_id,session):
        assert tenant_id=="TENANT-A" and session is not None
        return SimpleNamespace(
            status=(route.RequisitionStatus.REJECTED
                    if requisition_id=="REQ-3"
                    else route.RequisitionStatus.APPROVED),
            position_title="Senior Architect" if requisition_id=="REQ-1"
              else "Other role")


def test_director_queue_sourced_not_inferred(monkeypatch):
    monkeypatch.setattr(route,"_transaction",
        lambda callback,*,mutate:callback(
            SubmittedPlans(),Requisitions(),object()))
    context=SimpleNamespace(tenant_id="TENANT-A",
        identity=SimpleNamespace(identity_id="director"))
    result=route.list_pending_interview_plan_decisions(
        limit=12,context=context)
    assert result["scope"]=="CURRENT_APPROVED_REQUISITIONS"
    assert result["has_more"] is False
    assert len(result["items"])==2
    assert result["items"][0]["position_title"]=="Senior Architect"
    assert result["items"][0]["can_request_decision"] is True
    assert result["items"][1]["can_request_decision"] is False
    assert "criteria" not in result["items"][0]
    assert "created_by_principal_id" not in result["items"][0]


def test_director_queue_enforces_strict_bound_and_current_source(monkeypatch):
    def fake(callback,*,mutate):
        assert mutate is False
        return callback(SubmittedPlans(),Requisitions(),object())
    monkeypatch.setattr(route,"_transaction",fake)
    context=SimpleNamespace(tenant_id="TENANT-A",
        identity=SimpleNamespace(identity_id="director"))
    assert len(route.list_pending_interview_plan_decisions(
        limit=12,context=context)["items"])==2
    assert route.list_pending_interview_plan_decisions.__name__=="list_pending_interview_plan_decisions"


# ARTIFACT: tests/unit/test_hr21_director_plan_queue_http.py
# VERSION: v1.1.0-SYNC-QUEUE-THREADPOOL-CONTRACT
# AUTHORITY BOUNDARY: Direct source test; actual HTTP checker IAM separate.
# TENANT POSTURE: Current approved requisition, independent principal evidence.
# FAIL-CLOSED POSTURE: No action on stale/absent plan or source.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
