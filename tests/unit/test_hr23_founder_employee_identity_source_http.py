"""TITLE: WILSY HR23 Founder Employee Identity Receipt HTTP Certification
VERSION: v1.0.0-HR23-INDEPENDENT-ISSUER-RECEIPT-CERT
AUTHORITY: Synthetic HR Director IAM, trusted Ed25519 issuer and Founder FEI.
EPITOME: Prove cryptographic issuer, external protected subject source, exact
principal/FEI custody, replay, revocation and independent capacity denials.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr23_founder_employee_identity_source_http.py
COLLABORATION / OWNERSHIP: HR23 identity receipt router and signed claim verifier.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.0-HR23-INDEPENDENT-ISSUER-RECEIPT-CERT tests real
FastAPI dependency admission and redacted source-owned Mongo receipt.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Ephemeral synthetic signing key and invented legal name.
TENANT BOUNDARY: Exact WILSY Founder principal, not Director impersonation.
AUTHORITY BOUNDARY: No employee admission or identity number exposure.
FINANCIAL AUTHORITY BOUNDARY: No payroll or funding commitment.
"""
from __future__ import annotations

from datetime import datetime,timedelta,timezone
from hashlib import sha3_512
from types import SimpleNamespace
import base64,json

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from fastapi import FastAPI
from fastapi.testclient import TestClient

from tools.eos.api import founder_employment_identity_source_router as subject

TENANT=subject.TENANT
OWNER="synthetic-founder-principal"
DIRECTOR="independent-hr-director"
FEI="FEI-"+"A"*32
BIND=sha3_512(b"synthetic-provider-bound-government-identity").hexdigest()
NOW=datetime.now(timezone.utc)


class Rows:
    def __init__(self,rows=()):
        self.rows=[dict(r) for r in rows]
    def create_index(self,*a,**kw):
        return None
    def find_one(self,query,*,session=None):
        return next((r for r in self.rows if all(r.get(k)==v
                     for k,v in query.items())),None)
    def insert_one(self,row,*,session=None):
        self.rows.append(dict(row))
        return SimpleNamespace(inserted_id="synthetic")


def harness(monkeypatch,*,tenant=TENANT,capacity="tenant_hr_director"):
    private=Ed25519PrivateKey.generate()
    public=private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,format=serialization.PublicFormat.Raw,
    )
    trust=Rows([{
        "tenant_id":TENANT,"issuer_id":"TEST-IDENTITY-ISSUER",
        "trust_key_id":"TRUST-KEY-ONE",
        "approval_status":"APPROVED",
        "approval_purpose":"FOUNDER_EMPLOYMENT_IDENTITY",
        "approved_by_principal_id":"security-governor",
        "public_key_base64":base64.b64encode(public).decode(),
        "allowed_methods":["GOVERNMENT_DOCUMENT_AND_LIVENESS"],
        "approved_at":NOW-timedelta(days=5),
        "valid_from":NOW-timedelta(days=5),
        "valid_until":NOW+timedelta(days=180),
    }])
    binding=Rows([{
        "tenant_id":TENANT,"principal_id":OWNER,
        "state":"VERIFIED",
        "subject_binding_sha3_512":BIND,
        "verified_by_principal_id":"independent-identity-provider",
        "protected_identity_source_reference":"PROTECTED-IDENTITY-SOURCE-01",
    }])
    receipts=Rows()
    app=FastAPI()
    app.include_router(subject.router)
    director=SimpleNamespace(tenant_id=tenant,
        identity=SimpleNamespace(identity_id=DIRECTOR),
        decision=SimpleNamespace(business_role=capacity))
    founder=SimpleNamespace(tenant_id=TENANT,
        identity=SimpleNamespace(identity_id=OWNER),
        decision=SimpleNamespace(business_role="tenant_owner"))
    app.dependency_overrides[subject._INGEST]=lambda:director
    for dependency in (subject.owner_source._ORG_READ,
                       subject.owner_source._HC_READ):
        app.dependency_overrides[dependency]=lambda:founder
    monkeypatch.setattr(subject,"_collections",lambda:(receipts,trust,binding))
    monkeypatch.setattr(subject.agreements,"_sources",lambda:(
        object(),None,None,
    ))
    monkeypatch.setattr(subject.agreements,"_run",
                        lambda client,fn:fn("SYNTHETIC_TRANSACTION"))
    monkeypatch.setattr(subject.agreements,"_instruction",
                        lambda *args,**kwargs:None)
    monkeypatch.setattr(subject.agreements.instructions_source,"_sources",
                        lambda:(None,None,None,None,Rows([{
                            "tenant_id":TENANT,"principal_id":OWNER,
                            "instruction_id":FEI,"revision":1,
                        }]),None))
    claim={
        "schema":"WILSY-HR23-FOUNDER-IDENTITY-ATTESTATION/V1",
        "tenant_id":TENANT,"principal_id":OWNER,
        "instruction_id":FEI,"instruction_revision":1,
        "verified_legal_name":"Synthetic Founder Employee",
        "subject_binding_sha3_512":BIND,
        "identity_proof_method":"GOVERNMENT_DOCUMENT_AND_LIVENESS",
        "identity_proof_reference":"ISSUER-PROOF-REDACTED-001",
        "issuer_id":"TEST-IDENTITY-ISSUER","trust_key_id":"TRUST-KEY-ONE",
        "verified_at":(NOW-timedelta(minutes=2)).isoformat(),
        "expires_at":(NOW+timedelta(days=10)).isoformat(),
    }
    def signed(value=claim):
        canonical=json.dumps(value,sort_keys=True,ensure_ascii=False,
                             separators=(",",":")).encode()
        return {"claim":value,"signature_base64":
                base64.b64encode(private.sign(canonical)).decode(),
                "expected_instruction_revision":1}
    return TestClient(app),signed,receipts,trust,binding,director


def test_independently_signed_identity_receipt_and_founder_redaction(monkeypatch):
    api,signed,receipts,trust,binding,director=harness(monkeypatch)
    endpoint="/api/hr/founder/employee-identity/instructions/"+FEI
    response=api.post(endpoint+"/attestations",json=signed())
    assert response.status_code==201,response.text
    row=response.json()["record"]
    assert row["identity_verified"] is True
    assert row["employee_admitted"] is False
    assert row["employee_signature_verified"] is False
    assert row["iam_granted"] is False
    assert len(receipts.rows)==1
    assert "Synthetic Founder Employee" not in response.text
    assert "verified_legal_name" not in str(receipts.rows[0])
    assert api.post(endpoint+"/attestations",json=signed()).json()["replayed"] is True
    read=api.get(endpoint)
    assert read.status_code==200,read.text
    assert read.json()["record"]["claim_sha3_512"]==row["claim_sha3_512"]


def test_missing_protected_source_and_revoked_issuer_fail_closed(monkeypatch):
    api,signed,receipts,trust,binding,_=harness(monkeypatch)
    endpoint="/api/hr/founder/employee-identity/instructions/"+FEI
    binding.rows.clear()
    assert api.post(endpoint+"/attestations",json=signed()).status_code==409
    binding.rows.append({
        "tenant_id":TENANT,"principal_id":OWNER,
        "state":"VERIFIED","subject_binding_sha3_512":BIND,
        "verified_by_principal_id":"independent-source",
        "protected_identity_source_reference":"PROTECTED-IDENTITY-SOURCE-01",
    })
    assert api.post(endpoint+"/attestations",json=signed()).status_code==201
    trust.rows[0]["approval_status"]="REVOKED"
    assert api.get(endpoint).status_code==409


def test_trust_key_material_rotation_invalidates_existing_receipt(monkeypatch):
    api,signed,receipts,trust,binding,_=harness(monkeypatch)
    endpoint="/api/hr/founder/employee-identity/instructions/"+FEI
    assert api.post(endpoint+"/attestations",json=signed()).status_code==201
    assert api.get(endpoint).status_code==200
    original=trust.rows[0]["public_key_base64"]
    trust.rows[0]["public_key_base64"]=base64.b64encode(bytes(32)).decode()
    response=api.get(endpoint)
    assert response.status_code==409
    assert response.json()["detail"]=="HR23_IDENTITY_ATTESTATION_NOT_CURRENT"
    trust.rows[0]["public_key_base64"]=original
    assert api.get(endpoint).status_code==200


def test_founder_cannot_self_attest_or_substitute_source(monkeypatch):
    api,signed,receipts,trust,binding,director=harness(monkeypatch)
    endpoint="/api/hr/founder/employee-identity/instructions/"+FEI
    director.decision.business_role="tenant_owner"
    assert api.post(endpoint+"/attestations",json=signed()).status_code==403
    director.decision.business_role="tenant_hr_director"
    altered=signed()
    altered["claim"]={**altered["claim"],"principal_id":"FOREIGN-FOUNDER"}
    assert api.post(endpoint+"/attestations",json=altered).status_code==409
    assert receipts.rows==[]


def test_foreign_hr_tenant_denied(monkeypatch):
    api,signed,receipts,_,_,_=harness(monkeypatch,tenant="FOREIGN-TENANT")
    endpoint="/api/hr/founder/employee-identity/instructions/"+FEI
    assert api.post(endpoint+"/attestations",json=signed()).status_code==403
    assert receipts.rows==[]


def test_readback_denies_future_or_invalid_issuer_trust_window(monkeypatch):
    api,signed,receipts,trust,binding,_=harness(monkeypatch)
    endpoint="/api/hr/founder/employee-identity/instructions/"+FEI
    assert api.post(endpoint+"/attestations",json=signed()).status_code==201
    assert api.get(endpoint).status_code==200
    source=trust.rows[0]
    source["valid_from"]=NOW+timedelta(days=1)
    assert api.get(endpoint).status_code==409
    source["valid_from"]=NOW-timedelta(days=5)
    source["approved_at"]=NOW+timedelta(days=1)
    assert api.get(endpoint).status_code==409
    source["approved_at"]=NOW-timedelta(days=5)
    source["valid_until"]=NOW-timedelta(seconds=1)
    assert api.get(endpoint).status_code==409
    source["valid_until"]=NOW+timedelta(days=180)
    assert api.get(endpoint).status_code==200


# ARTIFACT: tests/unit/test_hr23_founder_employee_identity_source_http.py
# VERSION: v1.0.0-HR23-INDEPENDENT-ISSUER-RECEIPT-CERT
# AUTHORITY BOUNDARY: External identity only, no employment or signature.
# TENANT POSTURE: Independent HR Director + trusted issuer + bound Founder.
# FAIL-CLOSED POSTURE: No missing source, forged signature or revoked issuer.
# FINANCIAL EXECUTION AUTHORITY: No budget or settlement.
# END OF WILSY OS SOVEREIGN ARTIFACT
