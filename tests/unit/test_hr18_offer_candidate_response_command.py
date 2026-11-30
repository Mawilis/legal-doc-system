"""TITLE: WILSY HR18 signed candidate accept/decline transaction certification.
VERSION: v1.0.0-SYNTHETIC-SIGNED-RESPONSE-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify signed provider response, canonical offer transition, replay and exact candidate/tenant denials without external candidate or AWS.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_offer_candidate_response_command.py
COLLABORATION / OWNERSHIP: Candidate offer review, canonical HiringLifecycleRegistry and immutable Ed25519 response service.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-SYNTHETIC-SIGNED-RESPONSE-CERT exercises approved signing, decline, expiry, source mismatch, forgery and replay using synthetic offers.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Ephemeral signing keys, synthetic evidence references and no actual outbound traffic.
TENANT BOUNDARY: Exact tenant, principal, revision, document and source fingerprint on every command.
AUTHORITY BOUNDARY: No browser endpoint, actual signer enrollment, offer issuance or employee admission.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from hashlib import sha3_512
import base64

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from tools.eos.saas.domain.hiring_lifecycle import (
    EmploymentOffer, OfferDecision, OfferStatus, OfferTerms,
)
from tools.eos.saas.hr.hiring_lifecycle_registry import HiringLifecycleRegistry
from tools.eos.saas.hr.offer_candidate_portal_invitation import OfferPortalInvitationRegistry
from tools.eos.saas.hr.offer_candidate_portal_review import VerifiedCandidateReviewSource
from tools.eos.saas.hr import offer_candidate_response_command as command

NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)


def offer():
    """Build a fully governed synthetic offer without short-circuiting maker-checker."""
    draft = EmploymentOffer(
        tenant_id="TENANT-HR18-A", offer_id="OFFER-HR18-A",
        requisition_id="REQ-HR18-A", candidate_id="CAND-HR18-A",
        terms=OfferTerms(
            position_title="Architect", employment_type="PERMANENT",
            work_location="Remote", currency="ZAR",
            gross_compensation_minor=120000, pay_frequency="MONTHLY",
            start_date=date(2026, 12, 10),
            expires_at=NOW + timedelta(days=2),
        ),
        prepared_by_principal_id="PRINCIPAL-HR-MAKER",
        created_at=NOW - timedelta(days=1),
    )
    submitted = draft.submit(
        actor_principal_id="PRINCIPAL-HR-MAKER", submitted_at=NOW - timedelta(hours=4),
        expected_revision=draft.revision,
    )
    approved = submitted.decide(
        OfferDecision(
            decision_id="DECISION-HR18-A", actor_principal_id="PRINCIPAL-HR-CHECKER",
            approved=True, reason="Synthetic approved headcount",
            decided_at=NOW - timedelta(hours=3),
        ),
        expected_revision=submitted.revision,
    )
    return approved.send(
        actor_principal_id="PRINCIPAL-HR-SENDER",
        sent_at=NOW - timedelta(hours=2), expected_revision=approved.revision,
    )


class MemoryRegistry(HiringLifecycleRegistry):
    """Exercise canonical offer transitions without database or IAM side effects."""

    def __init__(self, original):
        self.current = original
        self.events = {}
        self.writes = 0

    def get_offer(self, *, tenant_id, offer_id, session):
        assert session is not None
        if tenant_id != self.current.tenant_id or offer_id != self.current.offer_id:
            raise AssertionError("Mismatched tenant must never be read")
        return self.current

    def get_transition_replay(self, *, tenant_id, aggregate_type, aggregate_id,
                              action, idempotency_key, command_fingerprint, session):
        existing = self.events.get((tenant_id, idempotency_key))
        if existing is None:
            return None
        if existing["action"] != action or existing["fingerprint"] != command_fingerprint:
            raise ValueError("HIRING_DIVERGENT_COMMAND_REPLAY")
        return existing["snapshot"]

    def transition_offer(self, *, current, updated, actor_principal_id, action,
                         occurred_at, expected_revision, session, idempotency_key,
                         command_fingerprint):
        assert session is not None and current == self.current
        assert updated.revision == expected_revision + 1
        self.current = updated
        self.events[(current.tenant_id, idempotency_key)] = {
            "action": action, "fingerprint": command_fingerprint, "snapshot": updated,
        }
        self.writes += 1
        return updated


class Invitation(OfferPortalInvitationRegistry):
    """No token or protected document bytes are produced by this mock."""

    def __init__(self):
        self.calls = 0

    def authorize_view(self, **kwargs):
        self.calls += 1
        return {"candidate_id": "CAND-HR18-A",
                "signed_custody_reference": "protected:custody:offer-a"}


def source_for(original):
    """Bind source claims to the exact readback of the synthetic canonical offer."""
    return VerifiedCandidateReviewSource(
        tenant_id=original.tenant_id, offer_id=original.offer_id,
        offer_revision=original.revision, offer_fingerprint=original.fingerprint,
        offer_state="SENT", candidate_id=original.candidate_id,
        candidate_profile_reference="protected-profile:synthetic-a",
        authenticated_candidate_principal_id="PRINCIPAL-CAND-A",
        subject_binding_sha3_512="b" * 128,
        signed_document_sha3_512="a" * 128,
        signed_document_custody_reference="protected:custody:offer-a",
        signed_document_state="SIGNED_CUSTODY_VERIFIED",
    )


def case(decision="ACCEPT"):
    original = offer()
    source = source_for(original)
    signer = Ed25519PrivateKey.generate()
    public = signer.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw,
    )
    signed = command.SignedCandidateResponse(
        tenant_id=source.tenant_id, offer_id=source.offer_id,
        offer_revision=source.offer_revision, offer_fingerprint=source.offer_fingerprint,
        candidate_id=source.candidate_id,
        authenticated_candidate_principal_id=source.authenticated_candidate_principal_id,
        document_sha3_512=source.signed_document_sha3_512, decision=decision,
        signature_evidence_reference="protected-signing://synthetic-accept-1",
        signature_evidence_sha3_512="d" * 128,
        signer_issuer_id="INDEPENDENT-SIGNER-SYNTHETIC",
        signer_key_id="SIGNER-KEY-ONE", signed_at=NOW - timedelta(minutes=1),
    )
    trust = {
        "tenant_id": source.tenant_id, "issuer_id": signed.signer_issuer_id,
        "key_id": signed.signer_key_id,
        "approval_status": "APPROVED",
        "public_key_base64": base64.b64encode(public).decode(),
    }
    return MemoryRegistry(original), Invitation(), source, signed, signer, trust


def invoke(monkeypatch, *, decision="ACCEPT", modify=None, tamper_signature=False,
           now=NOW, idempotency_key="synthetic-response-key-0001"):
    registry, invitations, source, signed, signer, trust = case(decision)
    if modify is not None:
        signed = replace(signed, **modify)
    signature = signer.sign(signed.signed_payload())
    if tamper_signature:
        signature = b"0" * 64
    def authorized_review(**kwargs):
        assert kwargs["source"] is source
        return {"review_admitted": True, "candidate_id": source.candidate_id}
    monkeypatch.setattr(command, "authorize_candidate_offer_review", authorized_review)
    kwargs = {
        "registry": registry, "invitation_registry": invitations, "source": source,
        "authenticated_session_principal_id": "PRINCIPAL-CAND-A",
        "invitation_token": "SYNTHETIC-TEST-TOKEN-NO-AUTHORITY",
        "identity_attestation": {}, "identity_signature_base64": "",
        "approved_identity_issuer_trust": {},
        "response": signed, "response_signature_base64": base64.b64encode(signature).decode(),
        "approved_signer_trust": trust,
        "idempotency_key": idempotency_key, "now": now, "session": object(),
    }
    return registry, kwargs


@pytest.mark.parametrize("decision,status", [
    ("ACCEPT", OfferStatus.ACCEPTED), ("DECLINE", OfferStatus.DECLINED),
])
def test_signed_response_changes_only_canonical_offer(monkeypatch, decision, status):
    registry, args = invoke(monkeypatch, decision=decision)
    updated = command.apply_verified_candidate_response(**args)
    assert updated.status is status
    assert updated.revision == args["source"].offer_revision + 1
    assert registry.writes == 1
    assert (updated.acceptance is None) != (updated.decline_evidence is None)
    assert updated.candidate_id == "CAND-HR18-A"
    assert not hasattr(updated, "employee_admitted")


def test_same_signed_response_replays_without_second_mutation(monkeypatch):
    registry, args = invoke(monkeypatch)
    original = command.apply_verified_candidate_response(**args)
    replay = command.apply_verified_candidate_response(**args)
    assert original == replay and registry.writes == 1
    args["idempotency_key"] = "synthetic-response-key-0002"
    with pytest.raises(command.CandidateOfferResponseError, match="STALE_OR_EXPIRED"):
        command.apply_verified_candidate_response(**args)


@pytest.mark.parametrize("changed", [
    {"tenant_id": "TENANT-HR18-B"}, {"offer_revision": 8},
    {"candidate_id": "CAND-HR18-B"}, {"document_sha3_512": "c" * 128},
    {"authenticated_candidate_principal_id": "PRINCIPAL-CAND-B"},
    {"offer_fingerprint": "e" * 128},
])
def test_cross_tenant_wrong_principal_revision_and_document_denied(monkeypatch, changed):
    registry, args = invoke(monkeypatch, modify=changed)
    with pytest.raises(command.CandidateOfferResponseError, match="SOURCE_MISMATCH"):
        command.apply_verified_candidate_response(**args)
    assert registry.writes == 0


def test_forged_signer_and_unapproved_trust_denied(monkeypatch):
    registry, args = invoke(monkeypatch, tamper_signature=True)
    with pytest.raises(command.CandidateOfferResponseError, match="SIGNER_SIGNATURE_INVALID"):
        command.apply_verified_candidate_response(**args)
    assert registry.writes == 0
    registry, args = invoke(monkeypatch)
    args["approved_signer_trust"]["approval_status"] = "REVOKED"
    with pytest.raises(command.CandidateOfferResponseError, match="SIGNER_NOT_APPROVED"):
        command.apply_verified_candidate_response(**args)
    assert registry.writes == 0


def test_expired_offer_and_stale_signed_response_denied(monkeypatch):
    registry, args = invoke(monkeypatch, now=NOW + timedelta(days=3))
    with pytest.raises(command.CandidateOfferResponseError, match="SIGNATURE_NOT_FRESH"):
        command.apply_verified_candidate_response(**args)
    assert registry.writes == 0


def test_invalid_identity_review_never_mutates_even_for_replay(monkeypatch):
    registry, args = invoke(monkeypatch)
    authorized = command.apply_verified_candidate_response(**args)
    assert authorized.status == OfferStatus.ACCEPTED
    def revoke(**kwargs):
        raise ValueError("SYNTHETIC_CANDIDATE_PROOF_REVOKED")
    monkeypatch.setattr(command, "authorize_candidate_offer_review", revoke)
    with pytest.raises(ValueError, match="PROOF_REVOKED"):
        command.apply_verified_candidate_response(**args)
    assert registry.writes == 1


# ARTIFACT: tests/unit/test_hr18_offer_candidate_response_command.py
# VERSION: v1.0.0-SYNTHETIC-SIGNED-RESPONSE-CERT
# AUTHORITY BOUNDARY: Synthetic proof is not live candidate authentication or admitted signature.
# TENANT POSTURE: Foreign tenant, candidate principal, revision and signed source denied.
# FAIL-CLOSED POSTURE: Signed replay requires valid active candidate review and never creates employment.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
