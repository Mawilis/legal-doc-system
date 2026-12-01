"""TITLE: WILSY HR18 cryptographically authenticated candidate offer review tests.
VERSION: v1.0.0-CANDIDATE-REVIEW-NEGATIVE-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify that protected document review requires separately authenticated candidate, independent issuer signature and exact invitation source.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_offer_candidate_portal_review.py
COLLABORATION / OWNERSHIP: OfferCandidatePortalReview, protected invitation registry, signed issuer trust and EOS release CI.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-CANDIDATE-REVIEW-NEGATIVE-CERT uses ephemeral Ed25519 keys and synthetic offer sources for positive and fail-closed review cases.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Ephemeral synthetic keys; no real identity, email or employee records.
TENANT BOUNDARY: Two synthetic tenants and wrong candidate/offer/revision subject bindings denied.
AUTHORITY BOUNDARY: Mock protected source does not prove live issuer enrollment, platform authentication or legally signed offer.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

import base64
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from tools.eos.saas.hr.offer_candidate_portal_review import (
    CandidateOfferReviewError,
    VerifiedCandidateReviewSource,
    authorize_candidate_offer_review,
)
from tools.eos.saas.hr.offer_candidate_portal_invitation import OfferPortalInvitationRegistry
from tools.eos.saas.hr.offer_candidate_identity_attestation import CandidateIdentityAttestationError

NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)
TOKEN = "SYNTHETIC-SECURE-PORTAL-TOKEN-NOT-EMAIL-PROOF-0001"
SOURCE = VerifiedCandidateReviewSource(
    tenant_id="TENANT-HR18-REVIEW-A",
    offer_id="OFFER-HR18-REVIEW-A",
    offer_revision=4,
    offer_fingerprint="c" * 128,
    offer_state="SENT",
    candidate_id="CAND-HR18-REVIEW-A",
    candidate_profile_reference="protected-profile:synthetic",
    authenticated_candidate_principal_id="PRINCIPAL-CAND-A",
    subject_binding_sha3_512="b" * 128,
    signed_document_sha3_512="a" * 128,
    signed_document_custody_reference="protected:custody:revision-4",
    signed_document_state="SIGNED_CUSTODY_VERIFIED",
)


class ProtectedInvitation(OfferPortalInvitationRegistry):
    """Deterministic mock; checks that cryptographic proof passed before source lookup."""

    def __init__(self):
        self.calls = []

    def authorize_view(self, **kwargs):
        self.calls.append(kwargs)
        assert kwargs["tenant_id"] == SOURCE.tenant_id
        assert kwargs["offer_id"] == SOURCE.offer_id
        assert kwargs["invitation_token"] == TOKEN
        return {"candidate_id": SOURCE.candidate_id,
                "signed_custody_reference": SOURCE.signed_document_custody_reference}


def proof(source=SOURCE):
    signer = Ed25519PrivateKey.generate()
    public = signer.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    trust = {
        "tenant_id": source.tenant_id, "issuer_id": "ISSUER-INDEPENDENT-SYNTHETIC",
        "trust_key_id": "KEY-ONE",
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
        "tenant_id": source.tenant_id,
        "offer_id": source.offer_id,
        "offer_revision": source.offer_revision,
        "offer_fingerprint": source.offer_fingerprint,
        "candidate_id": source.candidate_id,
        "candidate_profile_reference": source.candidate_profile_reference,
        "candidate_authenticated_principal_id": source.authenticated_candidate_principal_id,
        "document_sha3_512": source.signed_document_sha3_512,
        "identity_proof_method": "GOVERNMENT_DOCUMENT_AND_LIVENESS",
        "identity_proof_reference": "protected-identity://synthetic-proof-1",
        "issuer_id": trust["issuer_id"],
        "trust_key_id": trust["trust_key_id"],
        "verified_at": (NOW - timedelta(hours=1)).isoformat(),
        "expires_at": (NOW + timedelta(days=1)).isoformat(),
        "subject_binding_sha3_512": source.subject_binding_sha3_512,
    }
    raw = json.dumps(claim, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    signature = base64.b64encode(signer.sign(raw)).decode()
    return trust, claim, signature


def admit(source=SOURCE, **overrides):
    registry = ProtectedInvitation()
    trust, claim, signature = proof()
    data = {
        "source": source,
        "invitation_registry": registry,
        "invitation_token": TOKEN,
        "authenticated_session_principal_id": SOURCE.authenticated_candidate_principal_id,
        "issuer_attestation": claim,
        "issuer_signature_base64": signature,
        "approved_issuer_trust": trust,
        "now": NOW,
        "session": object(),
    }
    data.update(overrides)
    return registry, lambda: authorize_candidate_offer_review(**data)


def test_independently_authenticated_candidate_gets_review_metadata_only():
    registry, call = admit()
    result = call()
    assert result["review_admitted"] is True
    assert result["independent_issuer_signature_verified"] == "true"
    assert len(result["identity_attestation_sha3_512"]) == 128
    assert result["candidate_accepted"] is False
    assert result["employee_admitted"] is False
    assert "invitation_token" not in result
    assert "pdf" not in result
    assert len(registry.calls) == 1


@pytest.mark.parametrize("modified,reason", [
    ({"offer_state": "DRAFT"}, "OFFER_OR_CUSTODY_NOT_ADMITTED"),
    ({"signed_document_state": "UNSIGNED"}, "OFFER_OR_CUSTODY_NOT_ADMITTED"),
])
def test_unsigned_or_unreleased_offer_denied_before_identity_lookup(modified, reason):
    registry, call = admit(source=replace(SOURCE, **modified))
    with pytest.raises(CandidateOfferReviewError, match=reason):
        call()
    assert registry.calls == []


def test_session_principal_cannot_be_replaced_by_mail_token():
    registry, call = admit(authenticated_session_principal_id="PRINCIPAL-ANOTHER-CAND")
    with pytest.raises(CandidateOfferReviewError, match="CANDIDATE_SESSION_MISMATCH"):
        call()
    assert registry.calls == []


@pytest.mark.parametrize("modified", [
    {"tenant_id": "TENANT-HR18-REVIEW-B"},
    {"offer_revision": 5},
    {"candidate_id": "CAND-HR18-REVIEW-B"},
    {"signed_document_sha3_512": "d" * 128},
    {"subject_binding_sha3_512": "e" * 128},
])
def test_wrong_tenant_revision_candidate_document_and_subject_denied(modified):
    registry, call = admit(source=replace(SOURCE, **modified))
    with pytest.raises(CandidateIdentityAttestationError):
        call()
    assert registry.calls == []


def test_expired_attestation_and_unapproved_issuer_never_open_invitation():
    registry, call = admit(now=NOW + timedelta(days=2))
    with pytest.raises(CandidateIdentityAttestationError):
        call()
    assert registry.calls == []
    trust, claim, signature = proof()
    trust["approval_status"] = "DRAFT"
    registry, call = admit(approved_issuer_trust=trust, issuer_attestation=claim,
                           issuer_signature_base64=signature)
    with pytest.raises(CandidateIdentityAttestationError):
        call()
    assert registry.calls == []


def test_missing_session_denied_before_identity_and_invitation_lookup():
    registry, call = admit(session=None)
    with pytest.raises(CandidateOfferReviewError, match="TRANSACTION_REQUIRED"):
        call()
    assert registry.calls == []


def test_stale_protected_custody_conflict_blocks_review():
    class ConflictingInvitation(ProtectedInvitation):
        def authorize_view(self, **kwargs):
            result = super().authorize_view(**kwargs)
            return {**result, "signed_custody_reference": "protected:custody:old-revision"}
    registry, call = admit(invitation_registry=ConflictingInvitation())
    with pytest.raises(CandidateOfferReviewError, match="PROTECTED_SOURCE_CONFLICT"):
        call()


# ARTIFACT: tests/unit/test_hr18_offer_candidate_portal_review.py
# VERSION: v1.0.0-CANDIDATE-REVIEW-NEGATIVE-CERT
# AUTHORITY BOUNDARY: Synthetic issuer proof is not a real admitted candidate session or signer.
# TENANT POSTURE: Foreign tenant, revision, digest, candidate or source subject denied.
# FAIL-CLOSED POSTURE: Refuse portal review until source, identity and invitation all agree.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
