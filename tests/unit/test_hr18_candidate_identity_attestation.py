"""TITLE: WILSY HR18 signed candidate identity attestation negative/positive certification.
VERSION: v1.0.0-HR18-IDENTITY-TRUST-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify exact tenant/candidate/document subject proof and independent issuer signature without inventing acceptance.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_candidate_identity_attestation.py
COLLABORATION / OWNERSHIP: HR18 candidate identity-source admission certification.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-HR18-IDENTITY-TRUST-CERT tests valid signed binding, wrong tenant/subject/doc, invalid issuer, expired trust and mail-only proof denial.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: All keys and identity hashes are synthetic ephemeral test material.
TENANT BOUNDARY: Proof and trust bind the exact offer tenant.
AUTHORITY BOUNDARY: No authenticated EOS acceptance or employment is written.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from datetime import datetime, timedelta, timezone
import base64
import json

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from tools.eos.saas.hr.offer_candidate_identity_attestation import (
    CandidateIdentityAttestationError, verify_candidate_identity_attestation,
)

NOW = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)
TENANT = "TENANT-IDENTITY-SYNTHETIC"
OFFER = "OFR-SYNTHETIC"
CANDIDATE = "CAND-SYNTHETIC"
PROFILE = "protected-profile:synthetic-profile"
PRINCIPAL = "PRINCIPAL-CANDIDATE-1"
SUBJECT = "b" * 128
DOCUMENT = "a" * 128
FINGERPRINT = "c" * 128


def valid():
    """Generate ephemeral independent issuer key with no protected identity material."""
    signer = Ed25519PrivateKey.generate()
    public = signer.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    trust = {
        "tenant_id": TENANT, "issuer_id": "ISSUER-INDEPENDENT-SYNTHETIC",
        "trust_key_id": "TRUST-KEY-ONE",
        "public_key_base64": base64.b64encode(public).decode(),
        "approval_status": "APPROVED",
        "approved_by_principal_id": "PRINCIPAL-COMPLIANCE",
        "approved_at": NOW - timedelta(days=7),
        "valid_from": NOW - timedelta(days=7),
        "valid_until": NOW + timedelta(days=30),
        "allowed_methods": ["GOVERNMENT_DOCUMENT_AND_LIVENESS"],
    }
    claim = {
        "schema": "wilsy.hr.candidate_identity_attestation.v1",
        "tenant_id": TENANT,
        "offer_id": OFFER, "offer_revision": 4,
        "offer_fingerprint": FINGERPRINT,
        "candidate_id": CANDIDATE,
        "candidate_profile_reference": PROFILE,
        "candidate_authenticated_principal_id": PRINCIPAL,
        "document_sha3_512": DOCUMENT,
        "identity_proof_method": "GOVERNMENT_DOCUMENT_AND_LIVENESS",
        "identity_proof_reference": "protected-identity://synthetic-proof-1",
        "issuer_id": trust["issuer_id"], "trust_key_id": trust["trust_key_id"],
        "verified_at": (NOW - timedelta(hours=1)).isoformat(),
        "expires_at": (NOW + timedelta(days=1)).isoformat(),
        "subject_binding_sha3_512": SUBJECT,
    }
    return signer, trust, claim


def verify(signer, trust, claim, **overrides):
    """Supply protected source values separately from issuer claims."""
    signature = signer.sign(json.dumps(claim, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())
    expected = {
        "tenant_id": TENANT, "offer_id": OFFER, "offer_revision": 4,
        "offer_fingerprint": FINGERPRINT, "candidate_id": CANDIDATE,
        "candidate_profile_reference": PROFILE,
        "candidate_authenticated_principal_id": PRINCIPAL,
        "document_sha3_512": DOCUMENT,
        "expected_subject_binding_sha3_512": SUBJECT,
        "now": NOW,
    }
    expected.update(overrides)
    return verify_candidate_identity_attestation(
        attestation=claim, trust=trust,
        signature_base64=base64.b64encode(signature).decode(),
        **expected,
    )


def test_valid_independent_signed_proof_never_grants_acceptance_or_employment():
    signer, trust, claim = valid()
    result = verify(signer, trust, claim)
    assert result["independent_issuer_signature_verified"] == "true"
    assert result["source_binding_sha3_512"] == SUBJECT
    assert result["offer_accepted"] == "false"
    assert result["employee_admitted"] == "false"
    assert len(result["attestation_sha3_512"]) == 128


def test_attestation_cannot_cross_tenant_or_document_or_candidate_subject():
    signer, trust, claim = valid()
    for kwargs in (
        {"tenant_id": "OTHER-TENANT"},
        {"document_sha3_512": "d" * 128},
        {"candidate_id": "OTHER-CANDIDATE"},
    ):
        with pytest.raises(CandidateIdentityAttestationError, match="MISMATCH"):
            verify(signer, trust, claim, **kwargs)
    with pytest.raises(CandidateIdentityAttestationError, match="SUBJECT_SOURCE_MISMATCH"):
        verify(signer, trust, claim, expected_subject_binding_sha3_512="e" * 128)


def test_unapproved_trust_and_forged_signature_fail_closed():
    signer, trust, claim = valid()
    trust["approval_status"] = "DRAFT"
    with pytest.raises(CandidateIdentityAttestationError, match="TRUST_NOT_APPROVED"):
        verify(signer, trust, claim)
    trust["approval_status"] = "APPROVED"
    attacker, _, _ = valid()
    with pytest.raises(CandidateIdentityAttestationError, match="ISSUER_SIGNATURE_INVALID"):
        verify(attacker, trust, claim)


def test_expired_identity_and_unacceptable_mail_only_method_fail_closed():
    signer, trust, claim = valid()
    claim["expires_at"] = (NOW - timedelta(seconds=1)).isoformat()
    with pytest.raises(CandidateIdentityAttestationError, match="PROOF_EXPIRED_OR_UNTRUSTED"):
        verify(signer, trust, claim)
    claim["expires_at"] = (NOW + timedelta(days=1)).isoformat()
    claim["identity_proof_method"] = "EMAIL_VERIFIED"
    with pytest.raises(CandidateIdentityAttestationError, match="METHOD_UNACCEPTABLE"):
        verify(signer, trust, claim)


# ARTIFACT: tests/unit/test_hr18_candidate_identity_attestation.py
# VERSION: v1.0.0-HR18-IDENTITY-TRUST-CERT
# AUTHORITY BOUNDARY: Ephemeral issuer key and synthetic source; no real identity record or signature grant.
# TENANT POSTURE: Foreign tenant/source hash is denied.
# FAIL-CLOSED POSTURE: Invalid signature, trust, identity level or expiry produces no acceptance.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
