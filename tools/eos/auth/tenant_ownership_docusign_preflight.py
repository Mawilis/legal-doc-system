"""DocuSign ownership-recovery documentary preflight; no IAM or root admission.

TITLE: WILSY EOS Ownership Governance Signing-Evidence Preflight
VERSION: v1.0.0-SIGNING-EVIDENCE-PREFLIGHT
AUTHORITY: Provider-originated completion evidence, not issuer appointment.
EPITOME: Match an already-verified provider transcript to one exact recovery
case without promoting electronic signatures into trust-root authority.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/tenant_ownership_docusign_preflight.py
COLLABORATION / OWNERSHIP: WILSY EOS security, Issue #300 evidence intake.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-SIGNING-EVIDENCE-PREFLIGHT exact-case and three-event checks.
COMPLIANCE: POPIA section 19; GDPR article 32; ISO 27001.
SECURITY / PRIVACY POSTURE: No access codes or document bodies retained.
TENANT BOUNDARY: Canonical WILSY only; no ambiguous zero/O coercion.
AUTHORITY BOUNDARY: Signed provider record is NOT an independent governance
appointment or Ed25519 root-enrollment approval.
TRANSACTION BOUNDARY: Pure read-only validation; zero database mutation.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import re
from typing import Final

CANONICAL_TENANT: Final[str] = "WILSYTENANT-4CD2FZ4O"
CASE: Final[str] = "WILSY-IAM-OWNER-RECOVERY-20261129"
PRINCIPAL: Final[str] = "695e423c9d355c0675c6835d"
ENVELOPE: Final[str] = "A901002A-9C5C-8645-835D-9FC227E27165"
NAMES: Final[tuple[str, ...]] = (
    "Wilson Khanyezi", "Siyabonga Khanyezi", "Ray Ngilazi",
)
_SHA256 = re.compile(r"[0-9a-f]{64}\Z")
_ENVELOPE = re.compile(r"[0-9A-F]{8}(?:-[0-9A-F]{4}){3}-[0-9A-F]{12}\Z")


class SigningEvidencePreflightError(ValueError):
    """Documentary preflight failed, no authority admitted."""


@dataclass(frozen=True, slots=True)
class SignerEvent:
    name: str
    email: str
    signed_at: datetime
    signing_method: str


@dataclass(frozen=True, slots=True)
class CompletedEnvelopeTranscript:
    """Values transcribed from independently authenticated provider records.

    Constructing this instance does NOT prove that the provider was contacted,
    that signers were identity-proofed, or that governance was appointed.
    The authenticated record and trust-chain evidence must be checked upstream.
    """

    envelope_id: str
    status: str
    tenant_id: str
    recovery_case: str
    principal_id: str
    document_sha256: str
    certificate_sha256: str
    signers: tuple[SignerEvent, ...]


@dataclass(frozen=True, slots=True)
class DocumentaryPreflight:
    envelope_id: str
    document_sha256: str
    certificate_sha256: str
    signer_count: int
    status: str = "DOCUMENTARY_SIGNING_EVENTS_MATCHED_NOT_GOVERNANCE_VERIFIED"
    can_enroll_roots: bool = False
    can_grant_owner: bool = False


def validate_completed_envelope(transcript: CompletedEnvelopeTranscript) -> DocumentaryPreflight:
    """Only certify structure and exact linkage of a provider transcript.

    Never pass this receipt to GovernedTrustRootRegistry.enroll as an
    independent governance proof. Enrollment requires an entirely separate,
    currently appointed verifier and an exact signed enrollment decision.
    """
    if type(transcript) is not CompletedEnvelopeTranscript:
        raise SigningEvidencePreflightError("TRANSCRIPT_REQUIRED")
    if (
        transcript.envelope_id != ENVELOPE
        or _ENVELOPE.fullmatch(transcript.envelope_id) is None
        or transcript.status != "Completed"
        or transcript.tenant_id != CANONICAL_TENANT
        or transcript.recovery_case != CASE
        or transcript.principal_id != PRINCIPAL
    ):
        raise SigningEvidencePreflightError("ENVELOPE_CASE_BINDING_FAILED")
    if any(
        type(digest) is not str or _SHA256.fullmatch(digest) is None
        for digest in (transcript.document_sha256, transcript.certificate_sha256)
    ):
        raise SigningEvidencePreflightError("EVIDENCE_DIGEST_INVALID")
    if type(transcript.signers) is not tuple or len(transcript.signers) != len(NAMES):
        raise SigningEvidencePreflightError("THREE_SEPARATE_EVENTS_REQUIRED")
    if tuple(event.name for event in transcript.signers) != NAMES:
        raise SigningEvidencePreflightError("SIGNING_ORDER_OR_NAME_MISMATCH")
    email_set: set[str] = set()
    previous: datetime | None = None
    for event in transcript.signers:
        if (
            type(event) is not SignerEvent
            or type(event.email) is not str
            or event.email != event.email.strip()
            or "@" not in event.email
            or type(event.signing_method) is not str
            or event.signing_method != "Email + Access Code"
            or type(event.signed_at) is not datetime
            or event.signed_at.tzinfo is None
            or event.signed_at.utcoffset() is None
        ):
            raise SigningEvidencePreflightError("SIGNER_EVENT_INVALID")
        address = event.email.casefold()
        if address in email_set:
            raise SigningEvidencePreflightError("SHARED_RECIPIENT_ADDRESS")
        email_set.add(address)
        instant = event.signed_at.astimezone(timezone.utc)
        if previous is not None and instant <= previous:
            raise SigningEvidencePreflightError("SIGNING_ORDER_TIME_INVALID")
        previous = instant
    return DocumentaryPreflight(
        envelope_id=transcript.envelope_id,
        document_sha256=transcript.document_sha256,
        certificate_sha256=transcript.certificate_sha256,
        signer_count=len(transcript.signers),
    )


__all__ = [
    "CANONICAL_TENANT", "CASE", "PRINCIPAL", "ENVELOPE", "SignerEvent",
    "CompletedEnvelopeTranscript", "DocumentaryPreflight",
    "SigningEvidencePreflightError", "validate_completed_envelope",
]

# ARTIFACT: tools/eos/auth/tenant_ownership_docusign_preflight.py
# VERSION: v1.0.0-SIGNING-EVIDENCE-PREFLIGHT
# AUTHORITY BOUNDARY: No governance appointments, signatures or IAM grants.
# TENANT POSTURE: Exact tenant/case/principal, no normalization.
# FAIL-CLOSED POSTURE: Missing events or mismatched evidence deny.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
