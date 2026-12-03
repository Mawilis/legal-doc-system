"""TITLE: WILSY OS HR23 Tenant Agreement HTTP Isolation Certification
VERSION: v1.2.0-TENANT-PREPARATION-FINANCE-HTTP-CERT
AUTHORITY: Synthetic authenticated People HR Manager/Director and platform tenant.
EPITOME: Prove same tenant offer/candidate/requisition scope, Finance currentness,
preparation idempotency, denied authority, audit and no employee admission.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr23_tenant_employment_agreement_http.py
COLLABORATION / OWNERSHIP: Tenant employment agreement router, existing hiring
registry source contracts, HR23 exact-head Python workflow.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.2.0-TENANT-PREPARATION-FINANCE-HTTP-CERT verifies approved
multi-tenant sources and active delegated Finance reservation before
revision-bound idempotent agreement preparation.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic references only, no real employees or data.
TENANT BOUNDARY: Cross-tenant, cross-principal and permission-loss negatives.
AUTHORITY BOUNDARY: No signature, admission or IAM grant from a preparation.
FINANCIAL AUTHORITY BOUNDARY: No funds executed, Kennel EOS exclusively.
"""
from types import SimpleNamespace
from fastapi import FastAPI
from fastapi.testclient import TestClient
from fastapi import HTTPException
from tools.eos.api import tenant_employment_agreement_router as subject

def actor(tenant,principal="hr-user",role="tenant_hr_manager"):
    return SimpleNamespace(tenant_id=tenant,identity=SimpleNamespace(identity_id=principal),
                           decision=SimpleNamespace(business_role=role))

def records(tenant):
    values=(
        SimpleNamespace(tenant_id=tenant,offer_id="OFF-0001",revision=3,
                        requisition_id="REQ-0001",candidate_id="CAN-0001",
                        status=SimpleNamespace(value="APPROVED"),
                        terms=SimpleNamespace(position_title="Accountant",
                                              employment_type="PERMANENT",
                                              work_location="Johannesburg")),
        SimpleNamespace(tenant_id=tenant,candidate_id="CAN-0001",revision=2,
                        requisition_id="REQ-0001"),
        SimpleNamespace(tenant_id=tenant,requisition_id="REQ-0001",
                        revision=4,position_title="Accountant",
                        employment_type="PERMANENT",work_location="Johannesburg",
                        status=subject.RequisitionStatus.APPROVED),
    )
    values[1].stage=SimpleNamespace(value="SELECTED")
    for value in values:
        value.to_dict=lambda obj=value: {
            k:(v.value if hasattr(v,"value") else v)
            for k,v in vars(obj).items() if k!="to_dict"
        }
    return values

def harness(monkeypatch,tenant="TENANT-ALPHA",principal="hr-user",role="tenant_hr_manager"):
    app=FastAPI()
    app.include_router(subject.router)
    source={"offer":records(tenant)[0],"candidate":records(tenant)[1],
            "requisition":records(tenant)[2],"database":True,"finance":True}
    actor_context=actor(tenant,principal,role)
    def current_actor():
        return actor_context
    for dep in (subject.hiring._OFFER_READ,subject.hiring._CANDIDATE_READ,
                subject.headcount._READ):
        app.dependency_overrides[dep]=current_actor
    class Registry:
        def get_offer(self,*,tenant_id,offer_id,session):
            if tenant_id!=source["offer"].tenant_id or offer_id!=source["offer"].offer_id:
                raise HTTPException(404,"OFFER_NOT_FOUND")
            return source["offer"]
        def get_candidate(self,*,tenant_id,candidate_id,session):
            if tenant_id!=source["candidate"].tenant_id or candidate_id!=source["candidate"].candidate_id:
                raise HTTPException(404,"CANDIDATE_NOT_FOUND")
            return source["candidate"]
    class Requisitions:
        def __init__(self,*args):pass
        def get(self,*,tenant_id,requisition_id,session):
            if tenant_id!=source["requisition"].tenant_id or requisition_id!=source["requisition"].requisition_id:
                raise subject.HeadcountRequisitionNotFound("missing")
            return source["requisition"]
    monkeypatch.setattr(subject,"get_database",
                        lambda:{subject.HEADCOUNT:object(),
                                subject.HEADCOUNT_EVENTS:object()}
                        if source["database"] else None)
    monkeypatch.setattr(subject,"HeadcountRequisitionRegistry",Requisitions)
    monkeypatch.setattr(subject,"_finance_current",
        lambda tenant,offer,db,session:
            {"status":"RESERVED","reservation_id":"SYNTHETIC-RESERVE"}
            if source["finance"] and offer.status.value=="APPROVED" else None)
    monkeypatch.setattr(subject.hiring,"_transaction",lambda fn,read_only=False:fn(Registry(),"snapshot"))
    return TestClient(app),source,app

class PreparationRows:
    def __init__(self):
        self.rows=[]
    def create_index(self,*args,**kwargs):
        return None
    def find_one(self,query,session=None):
        return next((r for r in self.rows if all(r.get(k)==v for k,v in query.items())),None)
    def insert_one(self,row,session=None):
        self.rows.append(dict(row))


def enable_preparations(monkeypatch):
    rows,events=PreparationRows(),PreparationRows()
    monkeypatch.setattr(subject,"_preparations",lambda db:(rows,events))
    return rows,events


def test_hr_manager_and_second_tenant_same_engine_without_founder(monkeypatch):
    for tenant,role in (("TENANT-ALPHA","tenant_hr_manager"),
                        ("TENANT-BETA","tenant_hr_director"),
                        ("WILSYTENANT-4CD2FZ4O","tenant_hr_director")):
        api,source,app=harness(monkeypatch,tenant=tenant,role=role)
        response=api.get("/hr/employment-agreements/offers/OFF-0001")
        assert response.status_code==200,response.text
        row=response.json()["case"]
        assert row["tenant_id"]==tenant
        assert row["position_title"]=="Accountant"
        assert row["candidate_id"]=="CAN-0001"
        assert row["requisition_revision"]==4
        assert row["agreement_executed"] is False
        assert row["employee_admitted"] is False
        assert row["iam_granted"] is False
        assert "salary" not in response.text
        assert "profile" not in response.text

def test_cross_tenant_and_mismatched_source_refused(monkeypatch):
    api,source,app=harness(monkeypatch)
    source["candidate"]=records("TENANT-BETA")[1]
    response=api.get("/hr/employment-agreements/offers/OFF-0001")
    assert response.status_code==404
    source["candidate"]=records("TENANT-ALPHA")[1]
    source["requisition"]=records("TENANT-BETA")[2]
    assert api.get("/hr/employment-agreements/offers/OFF-0001").status_code==409

def test_rejects_cross_principal_permissions_before_database(monkeypatch):
    api,source,app=harness(monkeypatch)
    app.dependency_overrides[subject.headcount._READ]=lambda:actor("TENANT-ALPHA","another-person")
    assert api.get("/hr/employment-agreements/offers/OFF-0001").status_code==403
    app.dependency_overrides[subject.headcount._READ]=lambda:actor("TENANT-BETA")
    assert api.get("/hr/employment-agreements/offers/OFF-0001").status_code==403

def test_missing_or_unapproved_requisition_denied(monkeypatch):
    api,source,_=harness(monkeypatch)
    source["requisition"].status=subject.RequisitionStatus.SUBMITTED
    assert api.get("/hr/employment-agreements/offers/OFF-0001").status_code==409
    source["requisition"].status=subject.RequisitionStatus.APPROVED
    source["candidate"].requisition_id="REQ-FOREIGN"
    assert api.get("/hr/employment-agreements/offers/OFF-0001").status_code==409

def test_database_failure_never_becomes_empty_case(monkeypatch):
    api,source,_=harness(monkeypatch)
    source["database"]=False
    assert api.get("/hr/employment-agreements/offers/OFF-0001").status_code==503


def test_different_position_or_employment_terms_cannot_bypass_approved_requisition(monkeypatch):
    api,source,_=harness(monkeypatch)
    source["offer"].terms.position_title="Sales Executive"
    assert api.get("/hr/employment-agreements/offers/OFF-0001").status_code==409
    source["offer"].terms.position_title="Accountant"
    source["offer"].terms.employment_type="CONTRACT"
    assert api.get("/hr/employment-agreements/offers/OFF-0001").status_code==409
    source["offer"].terms.employment_type="PERMANENT"
    source["offer"].terms.work_location="Different location"
    assert api.get("/hr/employment-agreements/offers/OFF-0001").status_code==409


def test_required_hr_capability_denial_fails_before_source_read(monkeypatch):
    api,source,app=harness(monkeypatch)
    app.dependency_overrides[subject.hiring._CANDIDATE_READ]=lambda:(
        (_ for _ in ()).throw(HTTPException(403,"TENANT_AUTHORIZATION_DENIED"))
    )
    assert api.get("/hr/employment-agreements/offers/OFF-0001").status_code==403
    app.dependency_overrides[subject.hiring._CANDIDATE_READ]=lambda:actor("TENANT-ALPHA")
    app.dependency_overrides[subject.hiring._OFFER_READ]=lambda:(
        (_ for _ in ()).throw(HTTPException(403,"TENANT_AUTHORIZATION_DENIED"))
    )
    assert api.get("/hr/employment-agreements/offers/OFF-0001").status_code==403


def test_offer_state_projects_distinct_hr_maker_checker_actions(monkeypatch):
    api,source,_=harness(monkeypatch)
    for status,next_action in (
        ("DRAFT","SUBMIT_OFFER_FOR_INDEPENDENT_APPROVAL"),
        ("SUBMITTED","INDEPENDENTLY_DECIDE_OFFER"),
        ("APPROVED","VERIFY_TENANT_AGREEMENT_POLICY_AND_SIGNING_SOURCES"),
        ("REJECTED","RESOLVE_TERMINAL_OFFER_BEFORE_AGREEMENT"),
    ):
        source["offer"].status=SimpleNamespace(value=status)
        response=api.get("/hr/employment-agreements/offers/OFF-0001")
        assert response.status_code==200,response.text
        assert response.json()["case"]["next_action"]==next_action
        assert response.json()["case"]["agreement_executed"] is False


def test_hr_manager_preparation_is_idempotent_and_not_signed(monkeypatch):
    api,source,app=harness(monkeypatch)
    rows,events=enable_preparations(monkeypatch)
    app.dependency_overrides[subject.hiring._OFFER_CREATE]=lambda:actor("TENANT-ALPHA")
    path="/hr/employment-agreements/offers/OFF-0001/preparations"
    body={"expected_offer_revision":3,"expected_candidate_revision":2,
          "expected_requisition_revision":4}
    headers={"Idempotency-Key":"tenant-preparation-test-key-001"}
    first=api.post(path,json=body,headers=headers)
    assert first.status_code==201,first.text
    assert first.json()["record"]["status"]=="PREPARATION_AWAITING_INDEPENDENT_APPROVALS"
    assert first.json()["record"]["document_generated"] is False
    assert first.json()["record"]["agreement_executed"] is False
    assert first.json()["record"]["employee_admitted"] is False
    assert len(rows.rows)==len(events.rows)==1
    assert api.post(path,json=body,headers=headers).json()["replayed"] is True
    assert len(rows.rows)==len(events.rows)==1
    assert api.get(path).status_code==200
    assert api.post(path,json=body,headers={
        "Idempotency-Key":"tenant-preparation-different-key-002"}).status_code==409
    events.rows[0]["source_sha3_512"]="0"*128
    assert api.get(path).status_code==409


def test_preparation_denies_unapproved_offer_or_candidate_and_stale_revision(monkeypatch):
    api,source,app=harness(monkeypatch)
    rows,events=enable_preparations(monkeypatch)
    app.dependency_overrides[subject.hiring._OFFER_CREATE]=lambda:actor("TENANT-ALPHA")
    path="/hr/employment-agreements/offers/OFF-0001/preparations"
    body={"expected_offer_revision":3,"expected_candidate_revision":2,
          "expected_requisition_revision":4}
    headers={"Idempotency-Key":"tenant-preparation-test-key-001"}
    source["offer"].status.value="DRAFT"
    assert api.post(path,json=body,headers=headers).status_code==409
    source["offer"].status.value="APPROVED"
    source["candidate"].stage.value="INTERVIEW"
    assert api.post(path,json=body,headers=headers).status_code==409
    source["candidate"].stage.value="SELECTED"
    assert api.post(path,json={**body,"expected_offer_revision":4},headers=headers).status_code==409
    assert not rows.rows and not events.rows


def test_preparation_requires_maker_permission_and_exact_tenant(monkeypatch):
    api,source,app=harness(monkeypatch)
    rows,events=enable_preparations(monkeypatch)
    body={"expected_offer_revision":3,"expected_candidate_revision":2,
          "expected_requisition_revision":4}
    path="/hr/employment-agreements/offers/OFF-0001/preparations"
    headers={"Idempotency-Key":"tenant-preparation-test-key-001"}
    app.dependency_overrides[subject.hiring._OFFER_CREATE]=lambda:(
        (_ for _ in ()).throw(HTTPException(403,"TENANT_AUTHORIZATION_DENIED")))
    assert api.post(path,json=body,headers=headers).status_code==403
    app.dependency_overrides[subject.hiring._OFFER_CREATE]=lambda:actor("TENANT-BETA")
    assert api.post(path,json=body,headers=headers).status_code==403
    assert not rows.rows


def test_finance_revocation_blocks_tenant_preparation_and_invalidates_receipt(monkeypatch):
    api,source,app=harness(monkeypatch)
    rows,events=enable_preparations(monkeypatch)
    app.dependency_overrides[subject.hiring._OFFER_CREATE]=lambda:actor("TENANT-ALPHA")
    base="/hr/employment-agreements/offers/OFF-0001"
    body={"expected_offer_revision":3,"expected_candidate_revision":2,
          "expected_requisition_revision":4}
    headers={"Idempotency-Key":"tenant-preparation-finance-001"}
    assert api.get(base).json()["case"]["checks"]["committed_budget_and_fte"]=="VERIFIED"
    source["finance"]=False
    assert api.get(base).json()["case"]["checks"]["committed_budget_and_fte"]=="BLOCKED"
    assert api.get(base).json()["case"]["next_action"]=="COMMIT_TENANT_APPROVED_FINANCE_RESERVATION"
    assert api.post(base+"/preparations",json=body,headers=headers).status_code==409
    assert not rows.rows
    source["finance"]=True
    assert api.post(base+"/preparations",json=body,headers=headers).status_code==201
    source["finance"]=False
    assert api.get(base+"/preparations").status_code==409

# ARTIFACT: tests/unit/test_hr23_tenant_employment_agreement_http.py
# VERSION: v1.2.0-TENANT-PREPARATION-FINANCE-HTTP-CERT
# AUTHORITY BOUNDARY: Synthetic HTTP authorization tests only.
# TENANT POSTURE: No cross-tenant record projection or mutation allowed.
# FAIL-CLOSED POSTURE: Invalid source, permission or audit returns denial.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
