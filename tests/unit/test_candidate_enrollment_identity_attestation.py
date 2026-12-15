"""TITLE: WILSY EOS candidate enrollment identity proof verifier regression.
VERSION: v1.0.0-CANDIDATE-ENROLLMENT-IDENTITY-PROOF-TEST
AUTHORITY: Synthetic Ed25519 fixtures only.
EPITOME: Prove exact source, issuer trust, freshness and signature gates.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_enrollment_identity_attestation.py
COLLABORATION / OWNERSHIP: Candidate enrollment identity attestation verifier.
CERTIFICATION / UPDATE DATE: 2026-12-15.
CHANGELOG: v1.0.0-CANDIDATE-ENROLLMENT-IDENTITY-PROOF-TEST covers valid independent proof, exact source binding, expired proof, trust drift, malformed claims and invalid signatures.
COMPLIANCE: POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No real identity documents, principals, issuers or secrets.
TENANT BOUNDARY: Synthetic exact tenant/candidate/profile/principal.
AUTHORITY BOUNDARY: Verifier only; no account or IAM writes.
FINANCIAL AUTHORITY BOUNDARY: No financial execution authority is exercised by this test.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
import base64
import hashlib
import json

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from tools.eos.saas.hr.candidate_enrollment_identity_attestation import (
    CLAIM_FIELDS, CandidateEnrollmentIdentityProofError,
    candidate_subject_binding, verify_candidate_enrollment_identity_attestation,
)

NOW = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
TENANT, CANDIDATE, PROFILE, PRINCIPAL = "tenant-A", "candidate-A", "profile-A", "principal-A"


def fixture():
    private = Ed25519PrivateKey.generate()
    public = private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    trust = {
        "tenant_id": TENANT, "issuer_id": "trusted-issuer",
        "trust_key_id": "key-1", "status": "APPROVED",
        "public_key_base64": base64.b64encode(public).decode(),
        "public_key_sha3_512": hashlib.sha3_512(public).hexdigest(),
        "created_by": "maker-A", "approved_by": "checker-A",
        "external_verified_by": "accreditor-A",
        "approved_at": NOW - timedelta(days=10),
        "effective_from": NOW - timedelta(days=11),
        "expires_at": NOW + timedelta(days=90),
        "accreditation_reference": "accreditation-reference-001",
    }
    claims = {
        "schema": "wilsy.hr.candidate_enrollment_identity_proof.v1",
        "tenant_id": TENANT, "candidate_id": CANDIDATE,
        "candidate_profile_reference": PROFILE,
        "candidate_principal_id": PRINCIPAL,
        "issuer_id": trust["issuer_id"], "trust_key_id": trust["trust_key_id"],
        "identity_proof_method": "GOVERNMENT_DOCUMENT_AND_LIVENESS",
        "identity_proof_reference": "proof-reference-0001",
        "verified_at": (NOW - timedelta(minutes=5)).isoformat(),
        "expires_at": (NOW + timedelta(days=2)).isoformat(),
        "subject_binding_sha3_512": candidate_subject_binding(
            tenant_id=TENANT, candidate_id=CANDIDATE,
            candidate_profile_reference=PROFILE,
        ),
    }
    payload = json.dumps(claims, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    signature = base64.b64encode(private.sign(payload)).decode()
    return claims, signature, trust


def verify(claims, signature, trust, **overrides):
    args = {
        "attestation": claims, "signature_base64": signature, "trust": trust,
        "tenant_id": TENANT, "candidate_id": CANDIDATE,
        "candidate_profile_reference": PROFILE, "candidate_principal_id": PRINCIPAL,
        "now": NOW,
    }
    args.update(overrides)
    return verify_candidate_enrollment_identity_attestation(**args)


def test_valid_attestation_binds_exact_candidate_profile_and_existing_principal():
    claims, signature, trust = fixture()
    result = verify(claims, signature, trust)
    assert result["independent_issuer_signature_verified"] == "true"
    assert result["subject_binding_sha3_512"] == claims["subject_binding_sha3_512"]
    assert result["candidate_principal_id"] == PRINCIPAL
    assert result["principal_created"] == "false"
    assert result["candidate_admitted"] == "false"
    assert len(result["enrollment_evidence_sha3_512"]) == 128


@pytest.mark.parametrize("field,value", [
    ("tenant_id", "tenant-B"),
    ("candidate_id", "candidate-B"),
    ("candidate_profile_reference", "profile-B"),
    ("candidate_principal_id", "principal-B"),
])
def test_attestation_cannot_be_replayed_for_another_source(field, value):
    claims, signature, trust = fixture()
    with pytest.raises(CandidateEnrollmentIdentityProofError, match="SOURCE_MISMATCH"):
        verify(claims, signature, trust, **{field: value})


def test_unapproved_or_expired_trust_is_denied():
    claims, signature, trust = fixture()
    trust["status"] = "REVOKED"
    with pytest.raises(CandidateEnrollmentIdentityProofError, match="TRUST_NOT_APPROVED"):
        verify(claims, signature, trust)
    claims, signature, trust = fixture()
    trust["expires_at"] = NOW - timedelta(seconds=1)
    with pytest.raises(CandidateEnrollmentIdentityProofError, match="PROOF_EXPIRED"):
        verify(claims, signature, trust)


def test_expired_or_overlong_candidate_proof_is_denied():
    claims, signature, trust = fixture()
    claims["expires_at"] = (NOW - timedelta(seconds=1)).isoformat()
    payload = json.dumps(claims, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    private = Ed25519PrivateKey.generate()
    signature = base64.b64encode(private.sign(payload)).decode()
    with pytest.raises(CandidateEnrollmentIdentityProofError, match="PROOF_EXPIRED"):
        verify(claims, signature, trust)
    claims, signature, trust = fixture()
    claims["expires_at"] = (datetime.fromisoformat(claims["verified_at"]) + timedelta(days=31)).isoformat()
    with pytest.raises(CandidateEnrollmentIdentityProofError, match="PROOF_WINDOW"):
        verify(claims, signature, trust)


def test_trust_maker_checker_and_accreditation_verifier_must_be_independent():
    claims, signature, trust = fixture()
    trust["external_verified_by"] = trust["approved_by"]
    with pytest.raises(CandidateEnrollmentIdentityProofError, match="TRUST_INDEPENDENCE"):
        verify(claims, signature, trust)


def test_wrong_subject_binding_and_bad_signature_are_denied():
    claims, signature, trust = fixture()
    claims["subject_binding_sha3_512"] = "a" * 128
    payload = json.dumps(claims, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    private = Ed25519PrivateKey.generate()
    signature = base64.b64encode(private.sign(payload)).decode()
    with pytest.raises(CandidateEnrollmentIdentityProofError, match="SUBJECT_MISMATCH"):
        verify(claims, signature, trust)
    claims, signature, trust = fixture()
    with pytest.raises(CandidateEnrollmentIdentityProofError, match="SIGNATURE_INVALID"):
        verify(claims, base64.b64encode(b"x" * 64).decode(), trust)


def test_claim_schema_is_closed_and_method_is_allowlisted():
    claims, signature, trust = fixture()
    claims["browser_verified"] = True
    with pytest.raises(CandidateEnrollmentIdentityProofError, match="CLAIM_SCHEMA"):
        verify(claims, signature, trust)
    claims, signature, trust = fixture()
    claims["identity_proof_method"] = "EMAIL_LINK_ONLY"
    payload = json.dumps(claims, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    private = Ed25519PrivateKey.generate()
    signature = base64.b64encode(private.sign(payload)).decode()
    with pytest.raises(CandidateEnrollmentIdentityProofError, match="METHOD_UNACCEPTABLE"):
        verify(claims, signature, trust)


# ARTIFACT: tests/unit/test_candidate_enrollment_identity_attestation.py
# VERSION: v1.0.0-CANDIDATE-ENROLLMENT-IDENTITY-PROOF-TEST
# AUTHORITY BOUNDARY: Pure synthetic verification only; no live issuer/accreditation claim.
# FAIL-CLOSED POSTURE: Exact source, trust, time, method and signature are mandatory.
# TENANT POSTURE: Exact tenant isolation under synthetic test authority.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
