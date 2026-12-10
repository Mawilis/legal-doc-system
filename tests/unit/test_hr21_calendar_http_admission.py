"""TITLE: WILSY HR21 Calendar HTTP Business-Authority Certification.
VERSION: v1.1.0-HR21-CALENDAR-READBACK-HTTP-GATE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Check authenticated interview source, frozen plan, panel membership and
    exact tenant calendar connection before emitting any provider event intent.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_calendar_http_admission.py
COLLABORATION / OWNERSHIP: tools.eos.api.interview_session_router and calendar outbox.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-HR21-CALENDAR-READBACK-HTTP-GATE validates current authorized candidate+interview status queries and denies mismatched candidate identity.
HISTORICAL CHANGELOG: v1.0.0-HR21-CURRENT-INTERVIEW-CONNECTION-GATE verifies no
    cross-tenant connection, stale revision or unassigned interviewer queue.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic principal and session; no real OAuth tokens.
TENANT BOUNDARY: Both interview and connection are exact tenant scoped.
AUTHORITY BOUNDARY: Direct-call tests exclude separately enforced HTTP JWT admission.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations
import asyncio
from types import SimpleNamespace
from fastapi import HTTPException
import pytest

from tools.eos.api import interview_session_router as route

ACTOR="panel-A"
TENANT="tenant-A"
CANDIDATE="CND-A"
INTERVIEW="IVS-"+"A"*32
PLAN="IAP-"+"B"*32
BOOKING={
    "interview_type":"STRUCTURED","channel":"VIDEO","location_reference":"approved-room",
    "starts_at":"2027-01-20T08:00:00+00:00",
    "ends_at":"2027-01-20T09:00:00+00:00",
    "panel_principal_ids":[ACTOR],
    "competency_codes":["role_competence"],
    "assessment_plan_id":PLAN,"assessment_plan_fingerprint":"a"*128,
}


class Sessions:
    def __init__(self,status="SCHEDULED",revision=2):
        self.status=status
        self.revision=revision
    def get(self,*,tenant_id,interview_id,session):
        assert tenant_id==TENANT and interview_id==INTERVIEW and session is not None
        return {"tenant_id":TENANT,"candidate_id":CANDIDATE,
                "interview_id":INTERVIEW,"requisition_id":"REQ-A",
                "candidate_revision":3,"status":self.status,
                "revision":self.revision,"booking":BOOKING}


class Hiring:
    def get_candidate(self,*,tenant_id,candidate_id,session):
        assert tenant_id==TENANT and candidate_id==CANDIDATE
        return SimpleNamespace(stage=route.CandidateStage.INTERVIEW,
            revision=3,requisition_id="REQ-A")


class Requisitions:
    def get(self,*,tenant_id,requisition_id,session):
        assert tenant_id==TENANT and requisition_id=="REQ-A"
        return SimpleNamespace(status=route.RequisitionStatus.APPROVED)


class Outbox:
    calls=[]
    def __init__(self,*,records,audit):
        assert records is not None and audit is not None
    def list_interview(self,**kwargs):
        assert kwargs["tenant_id"]==TENANT
        assert kwargs["interview_id"]==INTERVIEW
        assert kwargs["session"] is not None
        assert kwargs["limit"]==20
        return {"scope":"CURRENT_INTERVIEW_EVENT_JOBS","items":[],
                "limit":20,"has_more":False}

    def queue(self,**kwargs):
        self.calls.append(kwargs)
        assert kwargs["tenant_id"]==TENANT
        assert kwargs["provider"]=="GOOGLE"
        assert kwargs["correlation"]
        assert kwargs["session"] is not None
        return {"tenant_id":TENANT,"interview_id":INTERVIEW,"status":"QUEUED"}


def invoke(monkeypatch,*,source_status="SCHEDULED",revision=2,
           connected=True,actor=ACTOR,candidate=CANDIDATE):
    Outbox.calls.clear()
    connection={"connection_id":"CCN-1","revision":1,
                "provider":"GOOGLE","calendar_id":"primary"}
    class ConnectionDB:
        def find_one(self,predicate,*,session):
            assert predicate["tenant_id"]==TENANT
            assert predicate["status"]=="ACTIVE"
            assert predicate["principal_id"]==actor
            return connection if connected else None
    database={
        route.CALENDAR_CONNECTIONS:ConnectionDB(),
        route.CALENDAR_EVENTS:object(),route.CALENDAR_EVENT_AUDIT:object(),
    }
    monkeypatch.setattr(route,"get_database",lambda:database)
    monkeypatch.setattr(route,"_verify_panel_current",lambda *args,**kwargs:None)
    monkeypatch.setattr(route,"_require_booking_approved_plan",
        lambda *args,**kwargs:{"status":"APPROVED"})
    monkeypatch.setattr(route,"InterviewCalendarEventOutbox",Outbox)
    monkeypatch.setattr(route,"_source_transaction",
        lambda callback,*,mutate:callback(
            Sessions(source_status,revision),Hiring(),Requisitions(),object()))
    context=SimpleNamespace(tenant_id=TENANT,
                            identity=SimpleNamespace(identity_id=actor))
    return asyncio.run(route.queue_interview_calendar_event(
        candidate_id=candidate,interview_id=INTERVIEW,
        body=route.InterviewCalendarEventRequest(
            expected_interview_revision=2,connection_id="CCN-1",
            connection_revision=1),
        idempotency_key="calendar-2",context=context))


def test_exact_source_and_connection_admit_only_pending_external_intent(monkeypatch):
    result=invoke(monkeypatch)
    assert result["status"]=="QUEUED"
    assert len(Outbox.calls)==1
    assert Outbox.calls[0]["interview_revision"]==2


@pytest.mark.parametrize("case,code",[
    ({"source_status":"DRAFT"},"CALENDAR_INTERVIEW_SOURCE_NOT_CURRENT"),
    ({"revision":3},"CALENDAR_INTERVIEW_SOURCE_NOT_CURRENT"),
    ({"connected":False},"CALENDAR_CONNECTION_NOT_CURRENT"),
    ({"candidate":"CND-OTHER"},"INTERVIEW_SESSION_NOT_FOUND"),
])
def test_no_event_intent_when_source_denied(monkeypatch,case,code):
    with pytest.raises(HTTPException) as error:
        invoke(monkeypatch,**case)
    assert error.value.detail==code
    assert not Outbox.calls


def test_unassigned_current_principal_cannot_queue(monkeypatch):
    with pytest.raises(HTTPException) as error:
        invoke(monkeypatch,actor="intruder")
    assert error.value.status_code==403
    assert error.value.detail=="CALENDAR_INTERVIEWER_NOT_ASSIGNED"
    assert not Outbox.calls


def test_calendar_http_routes_use_dedicated_runtime_iam():
    from tools.eos.api import interview_calendar_oauth_router as oauth
    assert oauth._MANAGE.permission_id == "hr:interview_calendar:manage"
    assert oauth._MANAGE.operation == "hr_interview_calendar_manage"
    assert oauth._READ.permission_id == "hr:interview_calendar:read"
    assert oauth._READ.operation == "hr_interview_calendar_read"
    assert route._CALENDAR_MANAGE.permission_id == "hr:interview_calendar:manage"
    assert route._CALENDAR_READ.permission_id == "hr:interview_calendar:read"


def test_calendar_readback_requires_exact_candidate_source(monkeypatch):
    monkeypatch.setattr(route,"get_database",lambda: {
        route.CALENDAR_EVENTS:object(),route.CALENDAR_EVENT_AUDIT:object()})
    monkeypatch.setattr(route,"InterviewCalendarEventOutbox",Outbox)
    monkeypatch.setattr(route,"_source_transaction",
        lambda callback,*,mutate:callback(Sessions(),Hiring(),Requisitions(),object()))
    context=SimpleNamespace(tenant_id=TENANT,
                            identity=SimpleNamespace(identity_id=ACTOR))
    page=asyncio.run(route.list_interview_calendar_events(
        candidate_id=CANDIDATE,interview_id=INTERVIEW,
        limit=20,context=context))
    assert page["scope"]=="CURRENT_INTERVIEW_EVENT_JOBS"
    assert page["items"]==[] and page["has_more"] is False
    with pytest.raises(HTTPException) as error:
        asyncio.run(route.list_interview_calendar_events(
            candidate_id="CND-OTHER",interview_id=INTERVIEW,
            limit=20,context=context))
    assert error.value.status_code==404
    assert error.value.detail=="INTERVIEW_SESSION_NOT_FOUND"


# ARTIFACT: tests/unit/test_hr21_calendar_http_admission.py
# VERSION: v1.1.0-HR21-CALENDAR-READBACK-HTTP-GATE
# AUTHORITY BOUNDARY: Direct-call post-IAM source, never bypasses actual IAM.
# TENANT POSTURE: Current interview and exact connection required.
# FAIL-CLOSED POSTURE: Denied candidate/panel/source cannot queue provider writes.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
