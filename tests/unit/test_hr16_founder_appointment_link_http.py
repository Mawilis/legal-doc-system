"""TITLE: WILSY OS HR16 Founder Approved Position Headcount Link Contract
VERSION: v1.3.1-CURRENT-FOUNDER-LINK-READBACK
AUTHORITY: Synthetic exact-tenant FastAPI boundary and transactional source simulation.
EPITOME: Verify dual IAM admission, current source revisions, exact company/role,
         audited Founder acknowledgement, idempotent readback and no employee.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr16_founder_appointment_link_http.py
COLLABORATION / OWNERSHIP: tools.eos.api.founder_appointment_link_router.
CERTIFICATION / UPDATE DATE: 2026-11-29
CHANGELOG: v1.3.1-CURRENT-FOUNDER-LINK-READBACK verifies Talent Acquisition Specialist first-hire progress is scoped to the explicitly selected requisition, ignores unrelated Founder links, rejects retired links and denies ambiguous candidate sets,
         source drift denial, same-key replay, tenant separation and nonemployment.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic roles and references; no personal data.
TENANT BOUNDARY: Canonical company; external tenants cannot read or write.
AUTHORITY BOUNDARY: Tests override IAM only locally; real EOS grants remain mandatory.
FINANCIAL AUTHORITY BOUNDARY: No payroll or remuneration.
"""
from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from tools.eos.api import founder_appointment_link_router as subject

TENANT=subject.TENANT
POSITION={"tenant_id":TENANT,"record_id":"POS-TALENT-ACQUISITION","kind":"POSITION",
    "status":"APPROVED","revision":2,"name":"Talent Acquisition Specialist",
    "department_id":"DEP-TECHNOLOGY","capacity":1,"effective_from":"2026-01-01"}
REQUISITION={"tenant_id":TENANT,"requisition_id":"REQ-"+"A"*24,
    "status":"APPROVED","revision":3,"position_title":"Talent Acquisition Specialist",
    "department_id":"DEP-TECHNOLOGY","headcount":1}
BODY={"position_id":POSITION["record_id"],"requisition_id":REQUISITION["requisition_id"],
    "expected_position_revision":2,"expected_requisition_revision":3,
    "founder_acknowledged":True,
    "reason":"I acknowledge this exact approved Talent Acquisition Specialist position and its approved headcount request as a nonemployment staffing link."}

class Rows:
    """A tiny tenant-exact collection preserving writes across TestClient calls."""
    def __init__(self,rows=()):
        self.rows=[dict(row) for row in rows]
    def find_one(self,query,*,session):
        return next((row for row in self.rows if all(row.get(key)==value for key,value in query.items())),None)
    def find(self,query,projection,*,session):
        result=[row for row in self.rows if all(row.get(key)==value for key,value in query.items())]
        class Cursor:
            def __init__(self,items):self.items=items
            def sort(self,*args):return self
            def limit(self,n):self.items=self.items[:n];return self
            def __iter__(self):return iter(self.items)
        return Cursor(result)
    def insert_one(self,row,*,session):
        if "link_id" in row and any(existing.get("position_id")==row.get("position_id")
            or existing.get("requisition_id")==row.get("requisition_id")
            for existing in self.rows):
            raise subject.DuplicateKeyError("duplicate synthetic position link")
        self.rows.append(dict(row))
        return SimpleNamespace(inserted_id="synthetic")
    def create_index(self,*args,**kwargs):return None


def harness(monkeypatch,role="tenant_owner",tenant=TENANT,principal="founder-principal"):
    api=FastAPI()
    api.include_router(subject.router)
    api.include_router(subject.progress_router)
    source=SimpleNamespace(tenant_id=tenant,identity=SimpleNamespace(identity_id=principal),
        decision=SimpleNamespace(business_role=role))
    api.dependency_overrides[subject._ORG_DECIDE]=lambda:source
    api.dependency_overrides[subject._HC_DECIDE]=lambda:source
    api.dependency_overrides[subject._ORG_READ]=lambda:source
    api.dependency_overrides[subject._HC_READ]=lambda:source
    positions,headcount,links,events=Rows([POSITION]),Rows([REQUISITION]),Rows(),Rows()
    monkeypatch.setattr(subject,"_database",lambda:(object(),positions,headcount,links,events))
    monkeypatch.setattr(subject,"_run",lambda client,fn:fn("TRANSACTION"))
    monkeypatch.setattr(subject,"_require_canonical_founder_designation",lambda **kwargs:None)
    return TestClient(api),positions,headcount,links,events


def request(client,body=BODY,key="founder-architect-link-key-1234"):
    return client.post("/api/hr/founder/appointment-links",
        headers={"Idempotency-Key":key},json=body)


def test_canonical_founder_links_two_approved_sources_and_reads_it_back(monkeypatch):
    client,positions,headcount,links,events=harness(monkeypatch)
    result=request(client)
    assert result.status_code==201,result.text
    record=result.json()["record"]
    assert record["state"]=="CURRENT_LINK"
    assert record["employee_admitted"] is False
    assert record["identity_granted"] is False
    assert record["basis"]==subject.BASIS
    assert len(links.rows)==len(events.rows)==1
    assert events.rows[0]["event_type"]=="APPROVED_POSITION_HEADCOUNT_LINKED"
    listed=client.get("/api/hr/founder/appointment-links")
    assert listed.status_code==200
    assert listed.json()["items"][0]["state"]=="CURRENT_LINK"
    assert listed.json()["employee_admitted"] is False
    assert "reason" not in listed.text
    assert "founder-principal" not in listed.text


def test_same_command_replays_but_changed_reason_conflicts(monkeypatch):
    client,positions,headcount,links,events=harness(monkeypatch)
    assert request(client).status_code==201
    repeated=request(client)
    assert repeated.status_code==201 and repeated.json()["replayed"] is True
    altered=request(client,{**BODY,"reason":BODY["reason"]+" changed"})
    assert altered.status_code==409
    assert len(links.rows)==len(events.rows)==1


@pytest.mark.parametrize("field,value",[
    ("status","DRAFT"),
    ("revision",4),
    ("position_title","HR Director"),
    ("department_id","DEP-DIFFERENT"),
    ("headcount",2),
])
def test_unapproved_stale_or_unrelated_requisition_denied(monkeypatch,field,value):
    client,positions,headcount,links,events=harness(monkeypatch)
    headcount.rows[0][field]=value
    result=request(client)
    assert result.status_code==409,result.text
    assert links.rows==[] and events.rows==[]


@pytest.mark.parametrize("role,tenant,principal",[
    ("tenant_hr_director",TENANT,"founder-principal"),
    ("tenant_owner","CUSTOMER-TENANT","founder-principal"),
    ("tenant_owner",TENANT,""),
])
def test_wrong_capacity_tenant_and_identity_denied(monkeypatch,role,tenant,principal):
    client,positions,headcount,links,events=harness(monkeypatch,role,tenant,principal)
    assert request(client).status_code==403
    assert client.get("/api/hr/founder/appointment-links").status_code==403
    assert links.rows==[]


def test_founder_hiring_progress_reads_minimal_stage_without_hr_read_permissions(monkeypatch):
    client,positions,headcount,links,events=harness(monkeypatch)
    assert request(client).status_code==201
    candidate_rows=Rows([{"tenant_id":TENANT,"candidate_id":"CAND-1",
        "requisition_id":REQUISITION["requisition_id"],"stage":"OFFER","revision":7}])
    offer_rows=Rows([{"tenant_id":TENANT,"candidate_id":"CAND-1",
        "requisition_id":REQUISITION["requisition_id"],"offer_id":"OFFER-1","status":"DRAFT"}])
    class Database:
        def get_collection(self,name,**kwargs):
            return {subject.CANDIDATE_COLLECTION:candidate_rows,
                subject.OFFER_COLLECTION:offer_rows}[name]
    monkeypatch.setattr(subject,"get_database",lambda:Database())
    links.rows.append({"tenant_id":TENANT,"principal_id":links.rows[0]["principal_id"],
        "position_id":"POS-UNRELATED","requisition_id":"REQ-"+"B"*24})
    result=client.get("/api/hr/founder/hiring-progress",params={"requisition_id":REQUISITION["requisition_id"]})
    assert result.status_code==200,result.text
    body=result.json()
    assert body["status"]=="VERIFIED"
    assert body["candidate_stage"]=="OFFER"
    assert body["offer_status"]=="DRAFT"
    assert "candidate_id" not in body and "offer_id" not in body
    assert "compensation" not in result.text and "profile" not in result.text


def test_founder_hiring_progress_rejects_retired_staffing_link(monkeypatch):
    client,positions,headcount,links,events=harness(monkeypatch)
    assert request(client).status_code==201
    links.rows[0]["state"]="REVOKED"
    class Database:
        def get_collection(self,name,**kwargs):
            return {subject.CANDIDATE_COLLECTION:Rows(),
                subject.OFFER_COLLECTION:Rows()}[name]
    monkeypatch.setattr(subject,"get_database",lambda:Database())
    result=client.get("/api/hr/founder/hiring-progress",
        params={"requisition_id":REQUISITION["requisition_id"]})
    assert result.status_code==409
    assert "SOURCE_CHANGED" in result.text


def test_founder_hiring_progress_fails_closed_on_ambiguous_candidate(monkeypatch):
    client,positions,headcount,links,events=harness(monkeypatch)
    assert request(client).status_code==201
    candidate_rows=Rows([
        {"tenant_id":TENANT,"candidate_id":"CAND-1","requisition_id":REQUISITION["requisition_id"],"stage":"OFFER"},
        {"tenant_id":TENANT,"candidate_id":"CAND-2","requisition_id":REQUISITION["requisition_id"],"stage":"OFFER"},
    ])
    class Database:
        def get_collection(self,name,**kwargs):
            return {subject.CANDIDATE_COLLECTION:candidate_rows,subject.OFFER_COLLECTION:Rows()}[name]
    monkeypatch.setattr(subject,"get_database",lambda:Database())
    result=client.get("/api/hr/founder/hiring-progress",params={"requisition_id":REQUISITION["requisition_id"]})
    assert result.status_code==409
    assert "CANDIDATE_AMBIGUOUS" in result.text


def test_acknowledgement_is_not_optional(monkeypatch):
    client,positions,headcount,links,events=harness(monkeypatch)
    result=request(client,{**BODY,"founder_acknowledged":False})
    assert result.status_code==422
    assert links.rows==[]


def test_persisted_link_becomes_stale_when_source_revision_changes(monkeypatch):
    client,positions,headcount,links,events=harness(monkeypatch)
    assert request(client).status_code==201
    positions.rows[0]["revision"]=3
    current=client.get("/api/hr/founder/appointment-links")
    assert current.status_code==200
    assert current.json()["items"][0]["state"]=="SOURCE_CHANGED"
    replay=request(client)
    assert replay.status_code==409
    assert len(links.rows)==len(events.rows)==1


# ARTIFACT: tests/unit/test_hr16_founder_appointment_link_http.py
# VERSION: v1.3.1-CURRENT-FOUNDER-LINK-READBACK
# AUTHORITY BOUNDARY: Synthetic test IAM only; current EOS dual source permissions still mandatory.
# TENANT POSTURE: Every current source check includes exact WILSY company tenant.
# FAIL-CLOSED POSTURE: Stale position/requisition and replay disagreement cannot prove hiring authority.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
