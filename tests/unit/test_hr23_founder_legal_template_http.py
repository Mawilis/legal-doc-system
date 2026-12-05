"""TITLE: WILSY HR23 Independent Employment Legal Template Certification
VERSION: v1.1.0-HR23-LEGAL-TEMPLATE-WORK-RECONCILIATION
AUTHORITY: Synthetic tenant Legal Attorney and Owner IAM test harness.
EPITOME: Verify token-safe template proposal, independent legal approval and
current Founder readback without signed-agreement or employee state.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr23_founder_legal_template_http.py
COLLABORATION / OWNERSHIP: HR23 legal template authority and Founder source.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.1.0-HR23-LEGAL-TEMPLATE-WORK-RECONCILIATION verifies exact source-owned Legal work, independent approval readback, queue removal and immutable-review tamper denial.\nHISTORICAL CHANGELOG: v1.0.0-HR23-LEGAL-TEMPLATE-QUORUM-CERT certifies separate maker-
checker authority, versioned audit, mandatory tokens, idempotency and denials.
COMPLIANCE: AGENTS.md; POPIA section 19; BCEA section 29.
SECURITY / PRIVACY POSTURE: Generic legal text only; no real employee identity.
TENANT BOUNDARY: Current exact company and legal reviewer, no fallback.
AUTHORITY BOUNDARY: Approved template is not a signed employment contract.
FINANCIAL AUTHORITY BOUNDARY: No salary/financial execution.
"""
from __future__ import annotations

from datetime import datetime
from types import SimpleNamespace
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from tools.eos.api import founder_employment_legal_template_router as subject

TENANT = subject.TENANT
MAKER = "legal-drafter"
REVIEWER = "independent-legal-reviewer"


class Rows:
    def __init__(self):
        self.rows=[]
    def create_index(self,*args,**kwargs):
        return None
    def find_one(self, query, *, session):
        return next((r for r in self.rows if all(r.get(k)==v for k,v in query.items())),None)
    def insert_one(self, row, *, session):
        self.rows.append(dict(row))
        return SimpleNamespace(inserted_id="test")
    def find(self, query, projection=None, *, session):
        matching=[dict(r) for r in self.rows
                  if all(r.get(k)==v for k,v in query.items())]
        class Cursor:
            def __init__(self, rows):self.rows=rows
            def sort(self, fields):return self
            def limit(self, number):self.rows=self.rows[:number];return self
            def __iter__(self):return iter(self.rows)
        return Cursor(matching)
    def update_one(self,query,update,*,session):
        row=self.find_one(query,session=session)
        if row is None:
            return SimpleNamespace(modified_count=0)
        row.update(update["$set"])
        return SimpleNamespace(modified_count=1)


def template_body():
    tokens=sorted(subject._TOKENS)
    return (
        "# Senior Architect Employment Written Particulars — DRAFT LEGAL TEMPLATE\n"
        "Proposed for independent legal counsel to review and approve. This "
        "generic form must not be represented as a signed employment agreement. "
        "Sections include employer and employee identity, duty, date, location, "
        "working time, remuneration, overtime, leave, deductions, notice, "
        "collective bargaining applicability and attached sources.\n"
        + "\n".join("Section "+str(i+1)+": {{"+token+"}}."
                    for i,token in enumerate(tokens))
        + "\nThe approved template and all source policies remain subject to "
          "applicable statutory and bargaining council requirements. "
          "The employee must receive their own individualized written details "
          "and any required signing/identity workflow remains separate."
    )


def harness(monkeypatch, *, tenant=TENANT, role="tenant_legal_attorney"):
    app=FastAPI()
    app.include_router(subject.router)
    legal=SimpleNamespace(
        tenant_id=tenant,identity=SimpleNamespace(identity_id=MAKER),
        decision=SimpleNamespace(business_role=role),
    )
    owner=SimpleNamespace(
        tenant_id=TENANT,identity=SimpleNamespace(identity_id="founder-principal"),
        decision=SimpleNamespace(business_role="tenant_owner"),
    )
    app.dependency_overrides[subject._LEGAL]=lambda:legal
    for dependency in (subject.founder_source._ORG_READ,
                       subject.founder_source._HC_READ):
        app.dependency_overrides[dependency]=lambda:owner
    templates,events=Rows(),Rows()
    monkeypatch.setattr(subject,"_sources",
                        lambda:(object(),templates,events))
    monkeypatch.setattr(subject,"_run",
                        lambda client,operation:operation("TX"))
    monkeypatch.setattr(subject,"_require_canonical_founder_designation",
                        lambda **kwargs:None)
    return TestClient(app),legal,templates,events


def draft():
    return {
        "template_key":"SA_BCEA_SENIOR_ARCHITECT",
        "body_markdown":template_body(),
        "reason":"Propose the general written-particulars template for independent statutory legal review.",
    }


def post(client,body=None):
    return client.post("/api/hr/employment-legal-templates/drafts",
                       json=body or draft(),
                       headers={"Idempotency-Key":"synthetic-template-review-001"})


def test_template_maker_checker_approval_and_owner_readback(monkeypatch):
    api,legal,templates,events=harness(monkeypatch)
    unapproved=api.get("/api/hr/employment-legal-templates/current")
    assert unapproved.status_code==409
    proposed=post(api)
    assert proposed.status_code==201,proposed.text
    row=proposed.json()["record"]
    assert row["status"]=="DRAFT"
    assert row["revision"]==1
    assert len(row["content_sha3_512"])==128
    assert row["employee_admitted"] is False
    assert "body_markdown" not in proposed.text
    assert api.get("/api/hr/employment-legal-templates/current").status_code==409
    assert post(api).json()["replayed"] is True
    legal.identity.identity_id=REVIEWER
    review=api.post("/api/hr/employment-legal-templates/drafts/"
        +row["template_id"]+"/decision",json={
            "expected_revision":1,"expected_content_sha3_512":row["content_sha3_512"],
            "approved":True,
            "reason":"I independently approve the governed draft's token structure for controlled legal use.",
        })
    assert review.status_code==200,review.text
    assert review.json()["record"]["status"]=="APPROVED"
    assert review.json()["record"]["revision"]==2
    assert len(events.rows)==2
    current=api.get("/api/hr/employment-legal-templates/current")
    assert current.status_code==200,current.text
    assert current.json()["record"]["template_id"]==row["template_id"]
    assert current.json()["record"]["employee_admitted"] is False
    assert current.json()["record"]["employment_agreement_executed"] is False
    assert "body_markdown" not in current.text


def test_template_denies_same_principal_and_tampering(monkeypatch):
    api,legal,templates,events=harness(monkeypatch)
    recorded=post(api).json()["record"]
    uri="/api/hr/employment-legal-templates/drafts/"+recorded["template_id"]+"/decision"
    approval={
        "expected_revision":1,
        "expected_content_sha3_512":recorded["content_sha3_512"],
        "approved":True,
        "reason":"The independently verified material and included policies meet our template review standard.",
    }
    assert api.post(uri,json=approval).status_code==403
    legal.identity.identity_id=REVIEWER
    assert api.post(uri,json={**approval,"expected_revision":2}).status_code==409
    assert api.post(uri,json=approval).status_code==200
    assert api.post(uri,json=approval).status_code==409
    templates.rows[0]["body_markdown"]+=" a silent change"
    assert api.get("/api/hr/employment-legal-templates/current").status_code==409


@pytest.mark.parametrize("missing",[
    "EMPLOYER_ADDRESS","EMPLOYEE_LEGAL_NAME","GROSS_MONTHLY_ZAR",
    "LEAVE_POLICY","EMPLOYEE_SIGNATURE",
])
def test_legal_template_missing_statutory_merge_token_denied(monkeypatch,missing):
    api,_,templates,events=harness(monkeypatch)
    invalid=draft()
    invalid["body_markdown"]=invalid["body_markdown"].replace(
        "{{"+missing+"}}","MISSING"
    )
    assert post(api,invalid).status_code==422
    assert templates.rows==[] and events.rows==[]


@pytest.mark.parametrize("tenant,capacity",[
    ("FOREIGN-TENANT","tenant_legal_attorney"),
    (TENANT,"tenant_owner"),
    (TENANT,"tenant_hr_director"),
])
def test_wrong_tenant_or_role_denied(monkeypatch,tenant,capacity):
    api,_,templates,events=harness(monkeypatch,tenant=tenant,role=capacity)
    assert post(api).status_code==403
    assert templates.rows==[] and events.rows==[]



def test_legal_template_my_work_appears_for_checker_only_then_clears(monkeypatch):
    api,legal,templates,events=harness(monkeypatch)
    recorded=post(api)
    assert recorded.status_code==201,recorded.text
    row=recorded.json()["record"]
    assert subject._project_legal_my_work(
        tenant_id=TENANT,principal_id=MAKER)["items"]==[]
    work=subject._project_legal_my_work(
        tenant_id=TENANT,principal_id=REVIEWER)
    assert len(work["items"])==1
    task=work["items"][0]
    assert task["kind"]=="HR_EMPLOYMENT_LEGAL_TEMPLATE_REVIEW"
    assert task["work_item_id"]=="LEGAL_TEMPLATE:"+row["template_id"]+":REVIEW"
    assert task["revision"]==1
    assert task["owner_principal_id"]==REVIEWER
    assert task["audience_evidence"]["source_revision"]==1
    legal.identity.identity_id=REVIEWER
    exact=api.get("/api/hr/employment-legal-templates/drafts/"+row["template_id"])
    assert exact.status_code==200,exact.text
    assert exact.json()["record"]["body_markdown"]==template_body()
    decided=api.post("/api/hr/employment-legal-templates/drafts/"
        +row["template_id"]+"/decision",json={
            "expected_revision":1,"expected_content_sha3_512":row["content_sha3_512"],
            "approved":True,
            "reason":"Independent statutory review approves this proposed Legal source for agreement drafting only.",
        })
    assert decided.status_code==200,decided.text
    assert subject._project_legal_my_work(
        tenant_id=TENANT,principal_id=REVIEWER)["items"]==[]
    assert api.get("/api/hr/employment-legal-templates/review-queue").json()["items"]==[]
    events.rows.pop(0)
    assert api.get("/api/hr/employment-legal-templates/current").status_code==409


# ARTIFACT: tests/unit/test_hr23_founder_legal_template_http.py
# VERSION: v1.1.0-HR23-LEGAL-TEMPLATE-WORK-RECONCILIATION
# AUTHORITY BOUNDARY: Synthetic legal approval, not an employee agreement.
# TENANT POSTURE: Wrong role and foreign tenant denied.
# FAIL-CLOSED POSTURE: No missing tokens or missing reviewer events accepted.
# FINANCIAL EXECUTION AUTHORITY: No payment execution or settlement.
# END OF WILSY OS SOVEREIGN ARTIFACT
