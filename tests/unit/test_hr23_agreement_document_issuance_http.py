"""TITLE: WILSY OS HR23 Agreement Issuance Intent HTTP Certification
VERSION: v1.0.1-SOVEREIGN-HTTP-ISSUANCE-CERT
AUTHORITY: Synthetic HTTP and independently admitted employment-source fixtures.
EPITOME: Check governed issuance intent, idempotency, IAM and exact source
readback without asserting live PDF custody, signature or employee admission.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr23_agreement_document_issuance_http.py
COLLABORATION / OWNERSHIP: Founder issuance router and HR23 Finance/Legal
approved source binder and protected custody worker tests.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.1-SOVEREIGN-HTTP-ISSUANCE-CERT adds required sovereign certification metadata
without changing the existing synthetic issuance HTTP assertions.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No live employee identity, PDF or signing provider.
TENANT BOUNDARY: Exact FEI tenant/principal source, never cross-tenant admission.
AUTHORITY BOUNDARY: Recorded intent does not execute agreement or admit staff.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from types import SimpleNamespace
from fastapi import FastAPI
from fastapi.testclient import TestClient

from tools.eos.api import founder_agreement_document_issuance_router as issue

FEI="FEI-"+"A"*32
FAG="FAG-"+"B"*32
TENANT=issue.TENANT
OWNER="synthetic-founder"
KEY="synthetic-issuance-key-123456"


class Rows:
    def __init__(self,rows=()):
        self.rows=[dict(row) for row in rows]
    def find_one(self,query,*,session=None):
        return next((row for row in self.rows
                     if all(row.get(k)==v for k,v in query.items())),None)
    def insert_one(self,row,*,session=None):
        self.rows.append(dict(row))
    def create_index(self,*args,**kwargs):
        return None


def harness(monkeypatch):
    intents,events=Rows(),Rows()
    dossier={"tenant_id":TENANT,"principal_id":OWNER,"instruction_id":FEI,
             "instruction_revision":1,"dossier_id":FAG,"revision":2,
             "content_sha3_512":"a"*128,"finance_review":{"state":"REVIEWED_NOT_RESERVED"}}
    state={"legal":True,"funding":True,"identity":True}
    app=FastAPI()
    app.include_router(issue.router)
    founder=SimpleNamespace(tenant_id=TENANT,identity=SimpleNamespace(identity_id=OWNER),
                            decision=SimpleNamespace(business_role="tenant_owner"))
    for dep in (issue.founder._ORG_DECIDE,issue.founder._HC_DECIDE,
                issue.founder._ORG_READ,issue.founder._HC_READ):
        app.dependency_overrides[dep]=lambda:founder
    monkeypatch.setattr(issue.founder,"_scope",lambda *args: OWNER)
    monkeypatch.setattr(issue,"_collections",lambda:(intents,events))
    dossier_rows=Rows([dossier])
    monkeypatch.setattr(issue.agreement,"_sources",lambda:(object(),dossier_rows,Rows()))
    monkeypatch.setattr(issue.agreement,"_run",lambda client,callback: callback("transaction"))
    monkeypatch.setattr(issue.agreement,"_instruction",lambda *args,**kwargs:None)
    monkeypatch.setattr(issue.agreement,"_check_event",lambda *args,**kwargs:None)
    monkeypatch.setattr(issue.agreement,"_legal_state",
                        lambda *args,**kwargs:state["legal"])
    monkeypatch.setattr(issue.agreement,"_funding_state",
                        lambda *args,**kwargs:state["funding"])
    def receipt(**kwargs):
        if not state["identity"]:
            from fastapi import HTTPException
            raise HTTPException(409,"HR23_IDENTITY_EXTERNAL_ATTESTATION_REQUIRED")
        return {"claim_sha3_512":"c"*128}
    monkeypatch.setattr(issue.identity,"_receipt",receipt)
    return TestClient(app),intents,events,state,dossier_rows.rows[0]


def test_source_bound_intent_replay_and_redacted_readback(monkeypatch):
    api,intents,events,state,dossier=harness(monkeypatch)
    path="/api/hr/founder/agreement-document-issuance/instructions/"+FEI+"/intents"
    body={"expected_instruction_revision":1,"expected_dossier_revision":2}
    first=api.post(path,json=body,headers={"Idempotency-Key":KEY})
    assert first.status_code==202,first.text
    record=first.json()["record"]
    assert record["status"]=="WAITING_PROTECTED_SOURCE_BINDINGS"
    assert record["pdf_created"] is False
    assert record["agreement_executed"] is False
    assert record["employee_admitted"] is False
    assert len(intents.rows)==len(events.rows)==1
    assert api.post(path,json=body,headers={"Idempotency-Key":KEY}).json()["replayed"] is True
    assert len(events.rows)==1
    assert api.get(path).status_code==200
    assert api.post(path,json=body,headers={"Idempotency-Key":KEY+"-different"}).status_code==409


def test_issuance_refuses_missing_independent_approvals(monkeypatch):
    api,intents,events,state,dossier=harness(monkeypatch)
    path="/api/hr/founder/agreement-document-issuance/instructions/"+FEI+"/intents"
    body={"expected_instruction_revision":1,"expected_dossier_revision":2}
    for gate in ("legal","funding","identity"):
        state[gate]=False
        response=api.post(path,json=body,headers={"Idempotency-Key":KEY})
        assert response.status_code==409,response.text
        state[gate]=True
    assert not intents.rows and not events.rows
    assert api.post(path,json={"expected_instruction_revision":1,
                                "expected_dossier_revision":3},
                    headers={"Idempotency-Key":KEY}).status_code==409
    assert api.post(path,json=body).status_code==422


def test_issuance_audit_tampering_denies_readback(monkeypatch):
    api,intents,events,state,dossier=harness(monkeypatch)
    path="/api/hr/founder/agreement-document-issuance/instructions/"+FEI+"/intents"
    body={"expected_instruction_revision":1,"expected_dossier_revision":2}
    assert api.post(path,json=body,headers={"Idempotency-Key":KEY}).status_code==202
    events.rows[0]["source_fingerprint_sha3_512"]="0"*128
    assert api.get(path).status_code==409


def test_issuance_replay_and_readback_refuse_changed_identity_or_terms(monkeypatch):
    api,intents,events,state,dossier=harness(monkeypatch)
    path="/api/hr/founder/agreement-document-issuance/instructions/"+FEI+"/intents"
    body={"expected_instruction_revision":1,"expected_dossier_revision":2}
    assert api.post(path,json=body,headers={"Idempotency-Key":KEY}).status_code==202
    dossier["content_sha3_512"]="d"*128
    assert api.get(path).status_code==409
    assert api.post(path,json=body,headers={"Idempotency-Key":KEY}).status_code==409
    dossier["content_sha3_512"]="a"*128
    assert api.get(path).status_code==200

    original=issue.identity._receipt
    monkeypatch.setattr(issue.identity,"_receipt",lambda **kw:{"claim_sha3_512":"e"*128})
    assert api.get(path).status_code==409
    assert api.post(path,json=body,headers={"Idempotency-Key":KEY}).status_code==409
    monkeypatch.setattr(issue.identity,"_receipt",original)
    assert api.get(path).status_code==200


def test_issuance_readback_refuses_tampered_event_authority(monkeypatch):
    api,intents,events,state,dossier=harness(monkeypatch)
    path="/api/hr/founder/agreement-document-issuance/instructions/"+FEI+"/intents"
    body={"expected_instruction_revision":1,"expected_dossier_revision":2}
    assert api.post(path,json=body,headers={"Idempotency-Key":KEY}).status_code==202
    events.rows[0]["actor_principal_id"]="forged-actor"
    assert api.get(path).status_code==409


def test_issuance_readback_requires_immutable_draft_custody_event(monkeypatch):
    api,intents,events,state,dossier=harness(monkeypatch)
    path="/api/hr/founder/agreement-document-issuance/instructions/"+FEI+"/intents"
    body={"expected_instruction_revision":1,"expected_dossier_revision":2}
    assert api.post(path,json=body,headers={"Idempotency-Key":KEY}).status_code==202
    assert api.get(path).json()["record"]["document_custody_verified"] is False

    row=intents.rows[0]
    proof={
        "provider":"aws_s3","storage_key":"encrypted-object-key",
        "object_version_id":"version-one",
        "content_sha3_512":"b"*128,"byte_length":400,
        "template_sha3_512":"c"*128,
        "provenance_sha3_512":"d"*128,"executed":False,
    }
    row["status"]="UNEXECUTED_DRAFT_CUSTODY_VERIFIED"
    row["custody_proof"]=proof
    row["custody_proof_sha3_512"]=issue._digest(proof)
    assert api.get(path).status_code==409
    events.rows.append({
        "tenant_id":TENANT,"intent_id":row["intent_id"],"revision":2,
        "instruction_id":FEI,
        "event_type":"UNEXECUTED_DRAFT_CUSTODY_VERIFIED",
        "source_fingerprint_sha3_512":row["source_fingerprint_sha3_512"],
        "custody_proof_sha3_512":row["custody_proof_sha3_512"],
        "lease_attempt":1,"actor_worker_id":"protected-execution-worker",
    })
    response=api.get(path)
    assert response.status_code==200,response.text
    record=response.json()["record"]
    assert record["document_custody_verified"] is True
    assert record["pdf_created"] is True
    assert record["agreement_executed"] is False
    assert record["employee_admitted"] is False
    assert record["iam_granted"] is False
    assert "storage_key" not in response.text
    events.rows[1]["custody_proof_sha3_512"]="0"*128
    assert api.get(path).status_code==409
    events.rows[1]["custody_proof_sha3_512"]=row["custody_proof_sha3_512"]
    row["custody_proof"]["content_sha3_512"]="0"*128
    assert api.get(path).status_code==409

# ARTIFACT: tests/unit/test_hr23_agreement_document_issuance_http.py
# VERSION: v1.0.1-SOVEREIGN-HTTP-ISSUANCE-CERT
# AUTHORITY BOUNDARY: Synthetic intent, never live PDF/signature/admission.
# TENANT POSTURE: Exact tenant/FEI and independently verified owner.
# FAIL-CLOSED POSTURE: Invalid source, IAM or idempotency denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
