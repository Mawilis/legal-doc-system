"""TITLE: WILSY HR23 Document Execution Gate HTTP Certification
VERSION: v1.1.0-HR23-INDEPENDENT-IDENTITY-GATE-CERT
AUTHORITY: Synthetic authenticated Founder and actual HR23 source signatures.
EPITOME: Certify exact FEI/revision, audited dossier, legal and Finance
prerequisites without inventing identity, signatures, generated PDF or admission.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr23_document_preflight_http.py
COLLABORATION / OWNERSHIP: Founder agreement document preflight and HR23 sources.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.1.0-HR23-INDEPENDENT-IDENTITY-GATE-CERT tests missing independent issuer receipt, authenticated proof success and tampered receipt denial.\nHISTORICAL CHANGELOG: v1.0.0-HR23-DOCUMENT-GATE-SOURCE-CERT tests missing dossier, both
independent sources and foreign/tampered source fail-closed behavior.
COMPLIANCE: AGENTS.md; POPIA section 19; BCEA section 29.
SECURITY / PRIVACY POSTURE: No real personal names, contract bytes or salaries.
TENANT BOUNDARY: Exact current Owner, instruction and original event chain.
AUTHORITY BOUNDARY: Read-only assessment cannot create signed agreement.
FINANCIAL AUTHORITY BOUNDARY: No reservation or financial execution.
"""
from __future__ import annotations

from fastapi import HTTPException
from tools.eos.api import founder_agreement_document_preflight_router as subject
from tools.eos.api import founder_employment_agreement_router as agreements
import test_hr23_founder_agreement_dossier_http as dossier_test

TENANT=subject.TENANT


def harness(monkeypatch, *, tenant=TENANT, role="tenant_owner"):
    """Use the existing Founder source/IAM test harness with the new route."""
    client,dossiers,events,fei,fei_events=dossier_test.harness(
        monkeypatch,tenant=tenant,role=role,
    )
    client.app.include_router(subject.router)
    monkeypatch.setattr(subject,"get_database",lambda:object())
    monkeypatch.setattr(subject.identity_source,"_receipt",lambda **kwargs:
        (_ for _ in ()).throw(
            HTTPException(409,"HR23_IDENTITY_EXTERNAL_ATTESTATION_REQUIRED")
        ))
    return client,dossiers,events,fei,fei_events


def test_missing_dossier_reports_next_action_without_legal_or_employee_claim(monkeypatch):
    client,_,_,_,_=harness(monkeypatch)
    answer=client.get("/api/hr/founder/agreement-document-preflight/instructions/"
                      +dossier_test.FEI)
    assert answer.status_code==200,answer.text
    case=answer.json()["case"]
    assert case["instruction_revision"]==1
    assert case["dossier_id"] is None
    assert case["checks"]["agreement_dossier"]=="BLOCKED"
    assert case["checks"]["committed_budget_and_fte"]=="BLOCKED"
    assert case["next_action"]=="PREPARE_SOURCE_BOUND_AGREEMENT_DOSSIER"
    assert case["document_generation_admitted"] is False
    assert case["agreement_executed"] is False
    assert case["employee_admitted"] is False


def test_complete_finance_and_legal_still_needs_independent_identity(monkeypatch):
    client,_,_,_,_=harness(monkeypatch)
    created=client.post("/api/hr/founder/employment-agreements/drafts",
        json=dossier_test.draft(),
        headers={"Idempotency-Key":"synthetic-preflight-case-001"})
    assert created.status_code==201,created.text
    monkeypatch.setattr(agreements,"_legal_state",lambda row,session:True)
    monkeypatch.setattr(agreements,"_funding_state",lambda row,session:True)
    answer=client.get("/api/hr/founder/agreement-document-preflight/instructions/"
                      +dossier_test.FEI)
    assert answer.status_code==200,answer.text
    case=answer.json()["case"]
    assert case["checks"]["approved_legal_template"]=="VERIFIED"
    assert case["checks"]["committed_budget_and_fte"]=="VERIFIED"
    assert case["checks"]["independently_verified_employee_identity"]=="BLOCKED"
    assert case["next_action"]=="COMPLETE_INDEPENDENT_FINANCE_REVIEW"
    assert case["document_generation_admitted"] is False
    assert case["employee_admitted"] is False


def test_dossier_and_funding_provenance_fail_closed(monkeypatch):
    client,dossiers,events,_,_=harness(monkeypatch)
    created=client.post("/api/hr/founder/employment-agreements/drafts",
        json=dossier_test.draft(),
        headers={"Idempotency-Key":"synthetic-preflight-case-002"})
    assert created.status_code==201,created.text
    events.rows[0]["content_sha3_512"]="0"*128
    answer=client.get("/api/hr/founder/agreement-document-preflight/instructions/"
                      +dossier_test.FEI)
    assert answer.status_code==409


def test_foreign_tenant_forbidden_even_for_known_fei(monkeypatch):
    client,_,_,_,_=harness(monkeypatch,tenant="FOREIGN-TENANT")
    response=client.get("/api/hr/founder/agreement-document-preflight/instructions/"
                        +dossier_test.FEI)
    assert response.status_code==403



def test_independently_verified_issuer_receipt_is_separate_from_signature(monkeypatch):
    client,_,_,_,_=harness(monkeypatch)
    created=client.post("/api/hr/founder/employment-agreements/drafts",
        json=dossier_test.draft(),
        headers={"Idempotency-Key":"synthetic-preflight-identity-001"})
    assert created.status_code==201,created.text
    monkeypatch.setattr(agreements,"_legal_state",lambda row,session:True)
    monkeypatch.setattr(agreements,"_funding_state",lambda row,session:True)
    monkeypatch.setattr(subject.identity_source,"_receipt",
                        lambda **kwargs: {"claim_sha3_512":"a"*128})
    response=client.get("/api/hr/founder/agreement-document-preflight/instructions/"
                        +dossier_test.FEI)
    assert response.status_code==200,response.text
    case=response.json()["case"]
    assert case["checks"]["independently_verified_employee_identity"]=="VERIFIED"
    assert case["checks"]["employee_cryptographic_acceptance"]=="NOT_CONNECTED"
    assert case["checks"]["signed_document_immutable_custody"]=="NOT_CONNECTED"
    assert case["next_action"]=="COMPLETE_INDEPENDENT_FINANCE_REVIEW"
    assert case["document_generation_admitted"] is False
    assert case["employee_admitted"] is False


def test_untrusted_issuer_receipt_failure_is_not_downgraded(monkeypatch):
    client,_,_,_,_=harness(monkeypatch)
    created=client.post("/api/hr/founder/employment-agreements/drafts",
        json=dossier_test.draft(),
        headers={"Idempotency-Key":"synthetic-preflight-identity-002"})
    assert created.status_code==201,created.text
    monkeypatch.setattr(subject.identity_source,"_receipt",lambda **kwargs:
        (_ for _ in ()).throw(
            HTTPException(409,"HR23_IDENTITY_ATTESTATION_NOT_CURRENT")
        ))
    response=client.get("/api/hr/founder/agreement-document-preflight/instructions/"
                        +dossier_test.FEI)
    assert response.status_code==409


# ARTIFACT: tests/unit/test_hr23_document_preflight_http.py
# VERSION: v1.1.0-HR23-INDEPENDENT-IDENTITY-GATE-CERT
# AUTHORITY BOUNDARY: Read-only prerequisites, not identity or contract.
# TENANT POSTURE: Authenticated exact Founder only.
# FAIL-CLOSED POSTURE: Tampered or foreign source never becomes green.
# FINANCIAL EXECUTION AUTHORITY: No payment or settlement.
# END OF WILSY OS SOVEREIGN ARTIFACT
