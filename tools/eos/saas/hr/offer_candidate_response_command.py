"""TITLE: WILSY EOS HR18 cryptographically governed candidate offer response command.
VERSION: v1.1.0-P256-CUSTODY-LIFECYCLE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify independent candidate identity, original offer custody, signer proof and exact source before recording offer acceptance or decline.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_candidate_response_command.py
COLLABORATION / OWNERSHIP: Canonical HiringLifecycleRegistry, offer_candidate_portal_review, tenant-scoped approved signer trust and candidate evidence custody.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.1.0-P256-CUSTODY-LIFECYCLE adds a P-256 custody-readback entry point that shares the existing canonical offer transition implementation; Ed25519 signer custody remains separate.\nHISTORICAL CHANGELOG: v1.0.2-CANONICAL-READ-BEFORE-REVIEW loads exact canonical offer before validating verified candidate review; preserves mandatory review before any replay.\nHISTORICAL CHANGELOG: v1.0.1-AUTHENTICATED-REPLAY-BOUNDARY verifies active review before replay, preventing revoked invitation reuse.\nHISTORICAL CHANGELOG: v1.0.0-SIGNED-CANDIDATE-RESPONSE-TRANSACTION adds transactional signed accept/decline command with replay and no admission.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: No bearer tokens or identity artifacts persisted in lifecycle event; Ed25519 proof is verified over canonical response evidence.
TENANT BOUNDARY: Candidate, principal, offer revision/fingerprint, protected PDF, invitation, signer approval and source transaction must all match exactly.
AUTHORITY BOUNDARY: Caller independently authenticates candidate session and loads source, issuer trust, signer trust and custody from server-only EOS services; never use this as a public endpoint without that boundary.
FINANCIAL AUTHORITY BOUNDARY: No payroll, banking, IAM or employment execution.
"""

from __future__ import annotations

import base64
import binascii
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from hashlib import sha3_512
import json
import re
from typing import Any, Literal, Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from tools.eos.saas.domain.hiring_lifecycle import (
    EmploymentOffer, OfferStatus, OfferAcceptanceEvidence, OfferDeclineEvidence,
)
from tools.eos.saas.hr.hiring_lifecycle_registry import HiringLifecycleRegistry
from tools.eos.saas.hr.offer_candidate_portal_invitation import OfferPortalInvitationRegistry
from tools.eos.saas.hr.offer_candidate_portal_review import (
    VerifiedCandidateReviewSource, authorize_candidate_offer_review,
)
from tools.eos.saas.hr.candidate_offer_response_p256 import CandidateP256ResponseEnvelope
from tools.eos.saas.hr.offer_candidate_response_s3_custody import OfferCandidateResponseCustody


class CandidateOfferResponseError(ValueError):
    """Stable response-provenance rejection; no lifecycle mutation is authorized."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class SignedCandidateResponse:
    """Signed statement from an independently governed candidate-signing service.

    Exact fields are covered by the provider's Ed25519 signature; signed
    content alone does not grant EOS authority. The caller resolves the public
    key and its current approval independently under the authenticated tenant.
    """

    tenant_id: str
    offer_id: str
    offer_revision: int
    offer_fingerprint: str
    candidate_id: str
    authenticated_candidate_principal_id: str
    document_sha3_512: str
    decision: Literal["ACCEPT", "DECLINE"]
    signature_evidence_reference: str
    signature_evidence_sha3_512: str
    signer_issuer_id: str
    signer_key_id: str
    signed_at: datetime

    def signed_payload(self) -> bytes:
        """Canonical, domain-separated candidate response bytes for independent signing."""
        if not isinstance(self.signed_at, datetime) or self.signed_at.tzinfo is None:
            raise CandidateOfferResponseError("HR18_RESPONSE_TIME_INVALID")
        fields = {
            "schema": "wilsy.hr.signed_candidate_response.v1",
            "tenant_id": self.tenant_id,
            "offer_id": self.offer_id,
            "offer_revision": self.offer_revision,
            "offer_fingerprint": self.offer_fingerprint,
            "candidate_id": self.candidate_id,
            "authenticated_candidate_principal_id": self.authenticated_candidate_principal_id,
            "document_sha3_512": self.document_sha3_512,
            "decision": self.decision,
            "signature_evidence_reference": self.signature_evidence_reference,
            "signature_evidence_sha3_512": self.signature_evidence_sha3_512,
            "signer_issuer_id": self.signer_issuer_id,
            "signer_key_id": self.signer_key_id,
            "signed_at": self.signed_at.astimezone(timezone.utc).isoformat(),
        }
        return json.dumps(fields, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def _utc(value: Any) -> datetime:
    """Reject unverifiable or naive event times before any lifecycle transition."""
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise CandidateOfferResponseError("HR18_RESPONSE_TIME_INVALID")
    return value.astimezone(timezone.utc)


def _fingerprint(value: SignedCandidateResponse) -> str:
    """Bind idempotent command replay to every signed source and evidence field."""
    return sha3_512(value.signed_payload()).hexdigest()


def _apply_verified_lifecycle(
    *, registry: HiringLifecycleRegistry, invitation_registry: OfferPortalInvitationRegistry,
    source: VerifiedCandidateReviewSource, authenticated_session_principal_id: str,
    invitation_token: str, identity_attestation: Mapping[str, Any],
    identity_signature_base64: str, approved_identity_issuer_trust: Mapping[str, Any],
    decision: Literal["ACCEPT", "DECLINE"], signed_at: datetime,
    evidence_reference: str, evidence_fingerprint: str, command_fingerprint: str,
    idempotency_key: str, now: datetime, session: Any,
) -> EmploymentOffer:
    """Apply one already-verified response through the sole HR18 transition path."""
    current = registry.get_offer(tenant_id=source.tenant_id, offer_id=source.offer_id, session=session)
    review = authorize_candidate_offer_review(
        source=source, invitation_registry=invitation_registry,
        invitation_token=invitation_token,
        authenticated_session_principal_id=authenticated_session_principal_id,
        issuer_attestation=identity_attestation,
        issuer_signature_base64=identity_signature_base64,
        approved_issuer_trust=approved_identity_issuer_trust,
        now=now, session=session,
    )
    if not review["review_admitted"] or review["candidate_id"] != current.candidate_id:
        raise CandidateOfferResponseError("HR18_RESPONSE_REVIEW_DENIED")
    action = "OFFER_ACCEPTED" if decision == "ACCEPT" else "OFFER_DECLINED"
    prior = registry.get_transition_replay(
        tenant_id=source.tenant_id, aggregate_type="OFFER", aggregate_id=source.offer_id,
        action=action, idempotency_key=idempotency_key,
        command_fingerprint=command_fingerprint, session=session,
    )
    if prior is not None:
        return prior
    if (current.status is not OfferStatus.SENT
        or current.revision != source.offer_revision
        or current.fingerprint != source.offer_fingerprint
        or current.candidate_id != source.candidate_id
        or now >= current.terms.expires_at
        or signed_at >= current.terms.expires_at):
        raise CandidateOfferResponseError("HR18_RESPONSE_OFFER_STALE_OR_EXPIRED")
    if decision == "ACCEPT":
        changed = current.accept(
            OfferAcceptanceEvidence(
                evidence_reference=evidence_reference,
                evidence_fingerprint=evidence_fingerprint,
                accepted_at=signed_at,
            ), expected_revision=current.revision,
        )
    else:
        changed = current.decline(
            OfferDeclineEvidence(
                evidence_reference=evidence_reference,
                evidence_fingerprint=evidence_fingerprint,
                declined_at=signed_at,
            ), expected_revision=current.revision,
        )
    return registry.transition_offer(
        current=current, updated=changed,
        actor_principal_id=authenticated_session_principal_id,
        action=action, occurred_at=now,
        expected_revision=current.revision, session=session,
        idempotency_key=idempotency_key, command_fingerprint=command_fingerprint,
    )


def apply_verified_candidate_response(
    *, registry: HiringLifecycleRegistry, invitation_registry: OfferPortalInvitationRegistry,
    source: VerifiedCandidateReviewSource, authenticated_session_principal_id: str,
    invitation_token: str, identity_attestation: Mapping[str, Any],
    identity_signature_base64: str, approved_identity_issuer_trust: Mapping[str, Any],
    response: SignedCandidateResponse, response_signature_base64: str,
    approved_signer_trust: Mapping[str, Any],
    idempotency_key: str, now: datetime, session: Any,
) -> EmploymentOffer:
    """Persist a strictly verified ACCEPT or DECLINE in the caller-owned transaction.

    Requirements: caller has independently authenticated a candidate session,
    loaded *current* offer, custody, issuer trust, signer trust and protected
    subject binding in the exact tenant, and is holding the same MongoDB
    transaction for all reads and writes. Browser claims cannot supply those
    authoritative objects. This service does not mount a route or authenticate
    a public user by itself.

    Same-key/same-signed-source replay uses canonical durable EOS events. A
    divergent replay, changed offer revision, expired evidence, wrong principal,
    wrong tenant, forged signer or missing invitation fails closed. No employee,
    payroll, tenant role or IAM assignment is created by an offer decision.
    """
    if session is None:
        raise CandidateOfferResponseError("HR18_RESPONSE_TRANSACTION_REQUIRED")
    if not isinstance(registry, HiringLifecycleRegistry) or not isinstance(invitation_registry, OfferPortalInvitationRegistry):
        raise CandidateOfferResponseError("HR18_RESPONSE_CANONICAL_REGISTRY_REQUIRED")
    if not isinstance(source, VerifiedCandidateReviewSource) or not isinstance(response, SignedCandidateResponse):
        raise CandidateOfferResponseError("HR18_RESPONSE_TRUSTED_SOURCE_REQUIRED")
    now = _utc(now)
    signed_at = _utc(response.signed_at)
    if not isinstance(idempotency_key, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{15,159}", idempotency_key):
        raise CandidateOfferResponseError("HR18_RESPONSE_IDEMPOTENCY_INVALID")
    if response.decision not in ("ACCEPT", "DECLINE"):
        raise CandidateOfferResponseError("HR18_RESPONSE_DECISION_INVALID")
    if (response.tenant_id != source.tenant_id
        or response.offer_id != source.offer_id
        or response.candidate_id != source.candidate_id
        or response.authenticated_candidate_principal_id != authenticated_session_principal_id
        or source.authenticated_candidate_principal_id != authenticated_session_principal_id
        or response.offer_revision != source.offer_revision
        or response.offer_fingerprint != source.offer_fingerprint
        or response.document_sha3_512 != source.signed_document_sha3_512):
        raise CandidateOfferResponseError("HR18_RESPONSE_CANDIDATE_SOURCE_MISMATCH")
    if not re.fullmatch(r"[0-9a-f]{128}", response.signature_evidence_sha3_512):
        raise CandidateOfferResponseError("HR18_RESPONSE_SIGNATURE_DIGEST_INVALID")
    if not isinstance(response.signature_evidence_reference, str) or not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9._:/-]{8,239}", response.signature_evidence_reference
    ):
        raise CandidateOfferResponseError("HR18_RESPONSE_SIGNATURE_CUSTODY_INVALID")
    if not signed_at <= now or now - signed_at > timedelta(minutes=10):
        raise CandidateOfferResponseError("HR18_RESPONSE_SIGNATURE_NOT_FRESH")
    if not isinstance(approved_signer_trust, Mapping) or (
        approved_signer_trust.get("tenant_id") != source.tenant_id
        or approved_signer_trust.get("issuer_id") != response.signer_issuer_id
        or approved_signer_trust.get("key_id") != response.signer_key_id
        or approved_signer_trust.get("approval_status") != "APPROVED"
    ):
        raise CandidateOfferResponseError("HR18_RESPONSE_SIGNER_NOT_APPROVED")
    try:
        key = base64.b64decode(approved_signer_trust["public_key_base64"], validate=True)
        signature = base64.b64decode(response_signature_base64, validate=True)
        if len(key) != 32 or len(signature) != 64:
            raise ValueError("wrong key length")
        Ed25519PublicKey.from_public_bytes(key).verify(signature, response.signed_payload())
    except (KeyError, TypeError, ValueError, binascii.Error, InvalidSignature) as exc:
        raise CandidateOfferResponseError("HR18_RESPONSE_SIGNER_SIGNATURE_INVALID") from exc

    return _apply_verified_lifecycle(
        registry=registry, invitation_registry=invitation_registry, source=source,
        authenticated_session_principal_id=authenticated_session_principal_id,
        invitation_token=invitation_token, identity_attestation=identity_attestation,
        identity_signature_base64=identity_signature_base64,
        approved_identity_issuer_trust=approved_identity_issuer_trust,
        decision=response.decision, signed_at=signed_at,
        evidence_reference=response.signature_evidence_reference,
        evidence_fingerprint=response.signature_evidence_sha3_512,
        command_fingerprint=_fingerprint(response), idempotency_key=idempotency_key,
        now=now, session=session,
    )


def apply_verified_p256_candidate_response(
    *, registry: HiringLifecycleRegistry, invitation_registry: OfferPortalInvitationRegistry,
    source: VerifiedCandidateReviewSource, authenticated_session_principal_id: str,
    invitation_token: str, identity_attestation: Mapping[str, Any],
    identity_signature_base64: str, approved_identity_issuer_trust: Mapping[str, Any],
    envelope: CandidateP256ResponseEnvelope, custody: OfferCandidateResponseCustody,
    idempotency_key: str, now: datetime, session: Any,
) -> EmploymentOffer:
    """Apply a P-256 decision only after exact immutable custody readback."""
    if not isinstance(envelope, CandidateP256ResponseEnvelope) or not isinstance(
        custody, OfferCandidateResponseCustody
    ):
        raise CandidateOfferResponseError("HR18_P256_RESPONSE_CUSTODY_REQUIRED")
    response_digest = envelope.response_sha3_512()
    if (
        envelope.tenant_id != source.tenant_id
        or envelope.offer_id != source.offer_id
        or envelope.candidate_id != source.candidate_id
        or envelope.principal_id != authenticated_session_principal_id
        or envelope.offer_revision != source.offer_revision
        or envelope.offer_fingerprint != source.offer_fingerprint
        or envelope.document_sha3_512 != source.signed_document_sha3_512
        or custody.tenant_id != envelope.tenant_id
        or custody.offer_id != envelope.offer_id
        or custody.candidate_id != envelope.candidate_id
        or custody.offer_revision != envelope.offer_revision
        or custody.offer_fingerprint != envelope.offer_fingerprint
        or custody.document_sha3_512 != envelope.document_sha3_512
        or custody.response_sha3_512 != response_digest
        or custody.evidence_reference != f"H18P256-{envelope.challenge_id}"
    ):
        raise CandidateOfferResponseError("HR18_P256_RESPONSE_CUSTODY_SCOPE_MISMATCH")
    return _apply_verified_lifecycle(
        registry=registry, invitation_registry=invitation_registry, source=source,
        authenticated_session_principal_id=authenticated_session_principal_id,
        invitation_token=invitation_token, identity_attestation=identity_attestation,
        identity_signature_base64=identity_signature_base64,
        approved_identity_issuer_trust=approved_identity_issuer_trust,
        decision=envelope.decision, signed_at=envelope.signed_at,
        evidence_reference=custody.storage_reference,
        evidence_fingerprint=response_digest, command_fingerprint=response_digest,
        idempotency_key=idempotency_key, now=now, session=session,
    )


# ARTIFACT: tools/eos/saas/hr/offer_candidate_response_command.py
# VERSION: v1.1.0-P256-CUSTODY-LIFECYCLE
# AUTHORITY BOUNDARY: No API route, issuer trust enrollment, signer authority or employee/IAM grant is created.
# TENANT POSTURE: Exact candidate principal, offer, revision, signed evidence and tenant transaction required.
# FAIL-CLOSED POSTURE: Wrong source, replay conflict, missing signer, expired offer or candidate session denies transition.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
