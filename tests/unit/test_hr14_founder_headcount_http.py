"""TITLE: WILSY OS HR14 Founder headcount decision HTTP governance.
VERSION: v1.2.1-INCOMPLETE-REASON-DENIAL-CERT
AUTHORITY: Python EOS strict decision HTTP contract tests.
EPITOME: Validate canonical Owner context, explicit acknowledgement and no foreign tenant override.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr14_founder_headcount_http.py
COLLABORATION / OWNERSHIP: headcount_requisition_router, tenant_authorization_http.
CERTIFICATION / UPDATE DATE: 2026-11-29
CHANGELOG: v1.2.1-INCOMPLETE-REASON-DENIAL-CERT rejects unreplaced instructional brackets before EOS transactions, including non-Founder decisions.
CHANGELOG: v1.2.0-OWNER-HEADCOUNT-READ-DENIAL-CERT asserts a non-Founder Owner is denied read access despite a synthetic headcount read IAM grant.
CHANGELOG: v1.1.0 certifies unique active durable Founder designation inside the transaction and preserves independent IAM checks.
CHANGELOG: v1.0.0 pins authenticated compensating body, Owner capacity, explicit reason and domain self-decision denial; all admission dependencies remain independently required in production.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic requests and principals only.
TENANT BOUNDARY: Canonical company Founder exception only.
AUTHORITY BOUNDARY: Dependency override tests do not mint source IAM.
FINANCIAL AUTHORITY BOUNDARY: No financial execution.
"""
from datetime import datetime, timezone
from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from tools.eos.api import headcount_requisition_router as subject
from tools.eos.saas.domain.headcount_requisition import (
    HeadcountRequisition, FOUNDER_DECISION_BASIS,
)

TENANT = "WILSYTENANT-4CD2FZ4O"
ID = "REQ-0123456789ABCDEF01234567"


def submitted(tenant=TENANT):
    """Return a source-owned submitted synthetic record."""
    record = HeadcountRequisition(
        tenant_id=tenant, requisition_id=ID,
        department_id="DEP-OPERATIONS", position_title="HR Director",
        employment_type="PERMANENT", work_location="South Africa",
        headcount=1, business_justification="Leadership capacity justification.",
        requested_by_principal_id="founder-principal",
    )
    return record.submit(actor_principal_id="founder-principal",
                         submitted_at=datetime(2026,11,29,tzinfo=timezone.utc),
                         expected_revision=1)


def client(monkeypatch, tenant=TENANT, role="tenant_owner"):
    """Override IAM only inside TestClient, recording the exact domain transition."""
    api=FastAPI()
    api.include_router(subject.router)
    context=SimpleNamespace(
        tenant_id=tenant,
        identity=SimpleNamespace(identity_id="founder-principal"),
        decision=SimpleNamespace(business_role=role,authorized=True),
    )
    api.dependency_overrides[subject._DECIDE]=lambda: context
    state={"persisted":None}
    class Registry:
        def replay_transition(self,**kwargs):
            return None
        def get(self,**kwargs):
            return submitted(tenant)
        def transition(self,**kwargs):
            state["persisted"]=kwargs["updated"]
            return kwargs["updated"]
    monkeypatch.setattr(subject,"_require_canonical_founder_designation",lambda **kwargs:None)
    monkeypatch.setattr(subject,"_transaction",lambda callback:callback(Registry(),object()))
    return TestClient(api),state


def payload(*,ack=False,reason="Documented first-hire People leadership and accountable oversight."):
    """Create a strict revision-checked proposed decision."""
    return dict(expected_revision=2,decision="APPROVE",reason=reason,
                founder_override_acknowledged=ack)


def post(test_client,body):
    return test_client.post(
        f"/hr/headcount-requisitions/{ID}/decision",json=body,
        headers={"Idempotency-Key":"test-founder-decision-key"},
    )


def test_canonical_owner_with_explicit_ack_can_record_compensating_basis(monkeypatch):
    """Domain evidence distinguishes a Founder compensation from independent review."""
    test_client,state=client(monkeypatch)
    response=post(test_client,payload(ack=True))
    assert response.status_code==200
    assert response.json()["status"]=="APPROVED"
    assert response.json()["approval"]["decision_basis"]==FOUNDER_DECISION_BASIS
    assert state["persisted"].approval.actor_principal_id=="founder-principal"


def test_same_principal_without_ack_remains_maker_checker_violation(monkeypatch):
    """No implicit Owner self-approval."""
    test_client,state=client(monkeypatch)
    response=post(test_client,payload(ack=False))
    assert response.status_code==422
    assert response.json()["detail"]=="REQUISITION_MAKER_CHECKER_VIOLATION"
    assert state["persisted"] is None


@pytest.mark.parametrize("tenant,role",[
    ("PAYING-TENANT","tenant_owner"),
    (TENANT,"tenant_hr_director"),
    (TENANT,"tenant_hr_manager"),
])
def test_foreign_tenant_or_capacity_cannot_acknowledge(monkeypatch,tenant,role):
    """Explicit Founder acknowledgement is rejected before transactional access."""
    test_client,state=client(monkeypatch,tenant=tenant,role=role)
    response=post(test_client,payload(ack=True))
    assert response.status_code==403
    assert response.json()["detail"]=="HEADCOUNT_FOUNDER_DECISION_NOT_AUTHORIZED"
    assert state["persisted"] is None


def test_founder_reason_minimum_enforced_before_transaction(monkeypatch):
    """An acknowledgement with insufficient reason cannot enter a write transaction."""
    test_client,state=client(monkeypatch)
    response=post(test_client,payload(ack=True,reason="Approved"))
    assert response.status_code==422
    assert response.json()["detail"]=="HEADCOUNT_FOUNDER_DECISION_REASON_REQUIRED"
    assert state["persisted"] is None


@pytest.mark.parametrize("ack,reason", [
    (True, "Documented people operations requirement. [State the evidence personally verified before approval.]"),
    (False, "Decision deferred because [identify the exact missing supporting evidence]."),
])
def test_unfinished_reason_instructions_rejected_before_any_transaction(monkeypatch, ack, reason):
    test_client, state = client(monkeypatch)
    response = post(test_client, payload(ack=ack, reason=reason))
    assert response.status_code == 422
    assert response.json()["detail"] == "HEADCOUNT_DECISION_DRAFT_INSTRUCTIONS_UNRESOLVED"
    assert state["persisted"] is None


def test_durable_founder_identity_requires_exact_unique_active_designation(monkeypatch):
    """Authoritative institutional designation denies duplicate, inactive and nonfounder subjects."""
    class Cursor:
        def __init__(self, rows):self.rows=rows
        def limit(self,maximum):return self
        def __iter__(self):return iter(self.rows)
    class Collection:
        def __init__(self,rows):self.rows=rows
        def find(self,query,projection,session):
            assert query=={"tenant_id":TENANT,"designation":"Founder"}
            assert session=="TRANSACTION"
            return Cursor(self.rows)
    class Database:
        def __init__(self,rows):self.rows=rows
        def get_collection(self,name):
            assert name=="institutional_principal_designations"
            return Collection(self.rows)
    row={"principal_id":"founder-principal","state":"ACTIVE","business_role":"tenant_owner","grants_permissions":False}
    monkeypatch.setattr(subject,"get_database",lambda:Database([row]))
    subject._require_canonical_founder_designation(principal_id="founder-principal",session="TRANSACTION")
    for rows,actor in [([row],"other-owner"),([dict(row,state="INACTIVE")],"founder-principal"),([row,row],"founder-principal"),([],"founder-principal")]:
        monkeypatch.setattr(subject,"get_database",lambda rows=rows:Database(rows))
        with pytest.raises(subject.HTTPException) as failure:
            subject._require_canonical_founder_designation(principal_id=actor,session="TRANSACTION")
        assert failure.value.status_code==403


def test_status_summary_read_verifies_owner_and_full_tenant_counts(monkeypatch):
    """The Founder card receives no client-generated count or employee data."""
    api = FastAPI()
    api.include_router(subject.router)
    api.dependency_overrides[subject._READ] = lambda: SimpleNamespace(
        tenant_id=TENANT,
        identity=SimpleNamespace(identity_id="founder-principal"),
        decision=SimpleNamespace(business_role="tenant_owner", authorized=True),
    )
    admitted = []
    monkeypatch.setattr(
        subject, "_require_canonical_founder_designation",
        lambda **kwargs: admitted.append(kwargs),
    )
    class Registry:
        def count_statuses_for_tenant(self, **kwargs):
            assert kwargs["tenant_id"] == TENANT
            assert kwargs["session"] == "SNAPSHOT"
            return {"DRAFT": 0, "SUBMITTED": 0, "APPROVED": 1, "REJECTED": 0, "total": 1}
    monkeypatch.setattr(subject, "_transaction", lambda callback: callback(Registry(), "SNAPSHOT"))
    response = TestClient(api).get("/hr/headcount-requisitions/status-summary")
    assert response.status_code == 200
    value = response.json()
    assert value["schema"] == "WILSY-HEADCOUNT-STATUS-SUMMARY/V1"
    assert value["tenant_id"] == TENANT
    assert value["source"] == "EOS_HEADCOUNT_REQUISITIONS"
    assert (value["total"], value["submitted"], value["approved"]) == (1, 0, 1)
    assert "items" not in value and "principal_id" not in value
    assert admitted == [{"principal_id": "founder-principal", "session": "SNAPSHOT"}]


def test_status_summary_owner_denied_without_durable_founder_designation(monkeypatch):
    api = FastAPI()
    api.include_router(subject.router)
    api.dependency_overrides[subject._READ] = lambda: SimpleNamespace(
        tenant_id=TENANT,
        identity=SimpleNamespace(identity_id="unauthorized-owner"),
        decision=SimpleNamespace(business_role="tenant_owner", authorized=True),
    )
    def deny(**kwargs):
        raise subject.HTTPException(status_code=403, detail="HEADCOUNT_FOUNDER_DESIGNATION_REQUIRED")
    monkeypatch.setattr(subject, "_require_canonical_founder_designation", deny)
    monkeypatch.setattr(subject, "_transaction", lambda callback: callback(object(), "SNAPSHOT"))
    response = TestClient(api).get("/hr/headcount-requisitions/status-summary")
    assert response.status_code == 403
    assert response.json()["detail"] == "HEADCOUNT_FOUNDER_DESIGNATION_REQUIRED"


def test_owner_headcount_read_denies_without_durable_founder_designation(monkeypatch):
    """An Owner with source IAM does not see the register without Founder identity."""
    api=FastAPI()
    api.include_router(subject.router)
    api.dependency_overrides[subject._READ]=lambda:SimpleNamespace(
        tenant_id=TENANT,
        identity=SimpleNamespace(identity_id="another-owner"),
        decision=SimpleNamespace(business_role="tenant_owner",authorized=True),
    )
    def deny(**kwargs):
        raise subject.HTTPException(status_code=403,detail="HEADCOUNT_FOUNDER_DESIGNATION_REQUIRED")
    monkeypatch.setattr(subject,"_require_canonical_founder_designation",deny)
    monkeypatch.setattr(subject,"_transaction",lambda callback:callback(object(),"TRANSACTION"))
    response=TestClient(api).get("/hr/headcount-requisitions/overview")
    assert response.status_code==403
    assert response.json()["detail"]=="HEADCOUNT_FOUNDER_DESIGNATION_REQUIRED"



# ARTIFACT: tests/unit/test_hr14_founder_headcount_http.py
# VERSION: v1.2.1-INCOMPLETE-REASON-DENIAL-CERT
# AUTHORITY BOUNDARY: Synthetic dependency overrides never issue a real tenant permission.
# TENANT POSTURE: Cross-tenant acknowledgement denied.
# FAIL-CLOSED POSTURE: No-ack, wrong role and weak reason denied before mutation.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
