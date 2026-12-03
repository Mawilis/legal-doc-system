"""TITLE: WILSY HR23 External Founder Employee Identity Attestation Certification
VERSION: v1.0.0-HR23-ED25519-INDEPENDENT-IDENTITY-CERT
AUTHORITY: Synthetic independent issuer cryptographic verification.
EPITOME: Verify exact current FEI/principal/trust/subject binding and deny
forgery, expiry, Owner self-approved trust and identity method substitution.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr23_founder_employee_identity_attestation.py
COLLABORATION / OWNERSHIP: HR23 cryptographic identity verifier and future admission.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.0-HR23-ED25519-INDEPENDENT-IDENTITY-CERT proves Ed25519
signature, exact source and protected issuer trust negative boundaries.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic identity only, ephemeral test signing keys.
TENANT BOUNDARY: Exact WILSY FEI and Founder principal.
AUTHORITY BOUNDARY: Cryptographic identity proof never grants IAM/admission.
FINANCIAL AUTHORITY BOUNDARY: No financial execution.
"""
from __future__ import annotations

from datetime import datetime,timezone,timedelta
from hashlib import sha3_512
import base64,json
import pytest

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

from tools.eos.saas.hr.founder_employment_identity_attestation import (
    FounderEmploymentIdentityError,
    verify_founder_employee_identity,
)

NOW=datetime(2026,12,3,11,0,tzinfo=timezone.utc)
TENANT="WILSYTENANT-4CD2FZ4O"
PRINCIPAL="PRINCIPAL-SYNTHETIC-OWNER"
FEI="FEI-"+"F"*32
BINDING=sha3_512(b"protected independent identity source").hexdigest()


def trusted():
    private=Ed25519PrivateKey.generate()
    public=private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    claim={
        "schema":"WILSY-HR23-FOUNDER-IDENTITY-ATTESTATION/V1",
        "tenant_id":TENANT,"principal_id":PRINCIPAL,
        "instruction_id":FEI,"instruction_revision":2,
        "verified_legal_name":"Synthetic Legal Person",
        "subject_binding_sha3_512":BINDING,
        "identity_proof_method":"GOVERNMENT_DOCUMENT_AND_LIVENESS",
        "identity_proof_reference":"ISSUER-VERIFIED-IDENTITY-01",
        "issuer_id":"INDEPENDENT-IDENTITY-SERVICE",
        "trust_key_id":"APPROVED-ISSUER-KEY-1",
        "verified_at":(NOW-timedelta(minutes=2)).isoformat(),
        "expires_at":(NOW+timedelta(days=30)).isoformat(),
    }
    trust={
        "tenant_id":TENANT,"issuer_id":claim["issuer_id"],
        "trust_key_id":claim["trust_key_id"],
        "public_key_base64":base64.b64encode(public).decode(),
        "approval_status":"APPROVED",
        "approval_purpose":"FOUNDER_EMPLOYMENT_IDENTITY",
        "approved_by_principal_id":"INDEPENDENT-SECURITY-GOVERNOR",
        "allowed_methods":["GOVERNMENT_DOCUMENT_AND_LIVENESS"],
        "approved_at":NOW-timedelta(days=1),
        "valid_from":NOW-timedelta(days=1),
        "valid_until":NOW+timedelta(days=100),
    }
    def sign(payload):
        canon=json.dumps(payload,sort_keys=True,ensure_ascii=False,
                         separators=(",",":")).encode()
        return base64.b64encode(private.sign(canon)).decode()
    return claim,trust,sign


def admit(claim,trust,signature,**kwargs):
    return verify_founder_employee_identity(
        claim=claim,signature_base64=signature,trust=trust,
        tenant_id=kwargs.get("tenant_id",TENANT),
        principal_id=kwargs.get("principal_id",PRINCIPAL),
        instruction_id=kwargs.get("instruction_id",FEI),
        instruction_revision=kwargs.get("instruction_revision",2),
        expected_subject_binding_sha3_512=kwargs.get("binding",BINDING),
        now=NOW,
    )


def test_approved_external_issuer_verified_without_employee_admission():
    claim,trust,sign=trusted()
    result=admit(claim,trust,sign(claim))
    assert result["identity_verified"]=="true"
    assert result["employee_admitted"]=="false"
    assert result["verified_legal_name"]=="Synthetic Legal Person"
    assert len(result["claim_sha3_512"])==128


@pytest.mark.parametrize("field,modified",[
    ("tenant_id","FOREIGN-TENANT"),
    ("principal_id","OTHER-OWNER"),
    ("instruction_id","FEI-"+"A"*32),
    ("instruction_revision",3),
    ("subject_binding_sha3_512","0"*128),
    ("identity_proof_method","SELF_ASSERTED_EMAIL"),
])
def test_identity_source_substitution_denied(field,modified):
    claim,trust,sign=trusted()
    claim[field]=modified
    with pytest.raises(FounderEmploymentIdentityError,
                       match="HR23_IDENTITY_EXACT_SOURCE_MISMATCH"):
        admit(claim,trust,sign(claim))


def test_forged_signature_and_independent_trust_denied():
    claim,trust,sign=trusted()
    signature=sign(claim)
    claim["verified_legal_name"]="Tampered Legal Name"
    with pytest.raises(FounderEmploymentIdentityError,
                       match="HR23_IDENTITY_SIGNATURE_INVALID"):
        admit(claim,trust,signature)
    claim,trust,sign=trusted()
    trust["approved_by_principal_id"]=PRINCIPAL
    with pytest.raises(FounderEmploymentIdentityError,
                       match="HR23_IDENTITY_ISSUER_NOT_APPROVED"):
        admit(claim,trust,sign(claim))


def test_expired_identity_and_unapproved_purpose_denied():
    claim,trust,sign=trusted()
    claim["expires_at"]=(NOW-timedelta(days=1)).isoformat()
    with pytest.raises(FounderEmploymentIdentityError,
                       match="HR23_IDENTITY_TIME_OUT_OF_POLICY"):
        admit(claim,trust,sign(claim))
    claim,trust,sign=trusted()
    trust["approval_purpose"]="CANDIDATE_OFFER_ONLY"
    with pytest.raises(FounderEmploymentIdentityError,
                       match="HR23_IDENTITY_ISSUER_NOT_APPROVED"):
        admit(claim,trust,sign(claim))


# ARTIFACT: tests/unit/test_hr23_founder_employee_identity_attestation.py
# VERSION: v1.0.0-HR23-ED25519-INDEPENDENT-IDENTITY-CERT
# AUTHORITY BOUNDARY: External identity only; no employment/IAM grants.
# TENANT POSTURE: Exact authenticated Founder, FEI and protected source.
# FAIL-CLOSED POSTURE: Forged cryptographic proof and wrong trust denied.
# FINANCIAL EXECUTION AUTHORITY: No settlement or budget action.
# END OF WILSY OS SOVEREIGN ARTIFACT
