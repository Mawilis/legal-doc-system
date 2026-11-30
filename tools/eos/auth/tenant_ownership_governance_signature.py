"""Externally anchored governance signature verifier for ownership-root enrollment.

TITLE: WILSY EOS Signed Governance Trust Root Enrollment Verifier
VERSION: v1.0.0-EXTERNAL-GOVERNANCE-ENROLLMENT
AUTHORITY: Independent institutional governance appointment and approved public key.
EPITOME: Verify an already-issued exact-case governance enrollment signature
before the existing registry accepts one immutable issuer or recovery trust root.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/tenant_ownership_governance_signature.py
COLLABORATION / OWNERSHIP: EOS authorization governance; external independent approver.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-EXTERNAL-GOVERNANCE-ENROLLMENT adds detached signed-proof
verification, independent anchor currentness, purpose and scope binding.
COMPLIANCE: POPIA section 19; GDPR article 32; SOC 2 CC7.2; ISO 27001.
SECURITY / PRIVACY POSTURE: Public verification material only; never creates
keys, signed claims, governance appointments, or self-attested evidence.
TENANT BOUNDARY: Exact canonical WILSY tenant and separately scoped roots.
AUTHORITY BOUNDARY: Only independently appointed, current governance authorities
may attest enrollment; a KMS key tag or AWS account cannot appoint an issuer.
TRANSACTION BOUNDARY: Pre-fetched immutable evidence; local-only verification
inside the registry's caller-owned transaction. No external network in transaction.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import dataclass, fields
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import re
from typing import Final, Protocol

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from tools.eos.auth.tenant_ownership_trust_root_registry import (
    MAX_GOVERNANCE_VERIFICATION_AGE,
    ROOT_SCOPE,
    RECOVERY_SCOPE,
    SOLO_FOUNDER_RECOVERY_DECISION,
    SOLO_FOUNDER_MANDATE_SHA256,
    SOLO_FOUNDER_TENANT,
    TrustRootEnrollmentRequest,
    VerifiedTrustRootEnrollment,
)

VERSION: Final[str] = "v1.0.0-EXTERNAL-GOVERNANCE-ENROLLMENT"
_DOMAIN: Final[bytes] = b"WILSY:OWNERSHIP:GOVERNANCE-ENROLLMENT:v1\x00"
_GOVERNANCE_PURPOSE: Final[str] = "TENANT_OWNERSHIP_GOVERNANCE_ENROLLMENT"
_HEX_SHA256: Final[re.Pattern[str]] = re.compile(r"[0-9a-f]{64}\Z")
_HEX_SIG: Final[re.Pattern[str]] = re.compile(r"[0-9a-f]{128}\Z")


class GovernanceSignatureError(RuntimeError):
    """Stable, non-disclosing failure; grants no authority or persistence."""


@dataclass(frozen=True, slots=True)
class IndependentGovernanceAnchor:
    """Independently appointed and current external public signing authority.

    A trusted external appointment source must construct this object after
    checking institutional delegation, jurisdiction, independence, revocation,
    custody and effective period. Repository configuration, Founder documents,
    provider claims or AWS tags must never be treated as this appointment.
    """

    verifier_identity: str
    key_reference: str
    public_key_raw: bytes
    authority_scope: str
    jurisdiction: str
    tenant_id: str
    effective_from: datetime
    effective_until: datetime
    appointment_fingerprint: str


class IndependentGovernanceAnchorAuthority(Protocol):
    """Resolve one existing institutional appointment, without self-appointment.

    A real deployment must provide an independently sourced currentness and
    revocation implementation. This adapter supplies none and has no fallback.
    """

    def resolve(self, key_reference: str, at: datetime) -> IndependentGovernanceAnchor:
        """Return an externally verified, current, purpose-bound public anchor."""
        ...


@dataclass(frozen=True, slots=True)
class SignedEnrollmentDecision:
    """Immutable detached governance receipt fetched before the transaction.

    No input field is treated as proof until the independently sourced Ed25519
    verification key verifies the exact canonical request and decision bytes.
    """

    request: TrustRootEnrollmentRequest
    key_reference: str
    governance_verifier_id: str
    governance_verifier_version: str
    verified_at: datetime
    signature_hex: str


def _instant(value: datetime) -> datetime:
    if type(value) is not datetime or value.tzinfo is None or value.utcoffset() is None:
        raise GovernanceSignatureError("GOVERNANCE_SIGNATURE_TIME_INVALID")
    return value.astimezone(timezone.utc)


def _string(value: object) -> str:
    if type(value) is not str or not value or value != value.strip() or len(value) > 256:
        raise GovernanceSignatureError("GOVERNANCE_SIGNATURE_IDENTIFIER_INVALID")
    return value


def _canonical_request(request: TrustRootEnrollmentRequest) -> dict[str, object]:
    if type(request) is not TrustRootEnrollmentRequest:
        raise GovernanceSignatureError("GOVERNANCE_SIGNATURE_REQUEST_INVALID")
    result: dict[str, object] = {}
    for field in fields(TrustRootEnrollmentRequest):
        value = getattr(request, field.name)
        if field.name in {"valid_from", "valid_until"}:
            result[field.name] = _instant(value).isoformat(timespec="microseconds")
        elif field.name == "approver_subjects":
            if type(value) is not tuple or not all(type(x) is str for x in value):
                raise GovernanceSignatureError("GOVERNANCE_SIGNATURE_APPROVERS_INVALID")
            result[field.name] = [_string(x) for x in value]
        elif field.name in {"key_revision", "required_approvals"}:
            if type(value) is not int or value < 1:
                raise GovernanceSignatureError("GOVERNANCE_SIGNATURE_REVISION_INVALID")
            result[field.name] = value
        else:
            result[field.name] = _string(value)
    return result


def enrollment_signing_message(decision: SignedEnrollmentDecision) -> bytes:
    """Deterministic domain-separated exact request + issuer-provenance bytes.

    Returns no signature and cannot create an approval. A remote issuer must
    sign the returned message with the appointed external governance key.
    """
    if type(decision) is not SignedEnrollmentDecision:
        raise GovernanceSignatureError("GOVERNANCE_SIGNATURE_DECISION_INVALID")
    material = {
        "request": _canonical_request(decision.request),
        "key_reference": _string(decision.key_reference),
        "governance_verifier_id": _string(decision.governance_verifier_id),
        "governance_verifier_version": _string(decision.governance_verifier_version),
        "verified_at": _instant(decision.verified_at).isoformat(timespec="microseconds"),
    }
    return _DOMAIN + json.dumps(
        material, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
        allow_nan=False,
    ).encode("utf-8")


class SignedGovernanceEnrollmentVerifier:
    """Locally verify a pre-fetched external decision against a current appointment.

    The independent anchor provider, not this class, establishes the legal
    governance delegation and revocation status. No external call occurs in
    the transaction except the provider's local/currentness lookup; deployments
    must make that lookup transaction-safe without network requests.
    """

    def __init__(
        self, *, decision: SignedEnrollmentDecision,
        authority: IndependentGovernanceAnchorAuthority,
    ) -> None:
        if type(decision) is not SignedEnrollmentDecision or authority is None:
            raise GovernanceSignatureError("GOVERNANCE_SIGNATURE_DEPENDENCIES_REQUIRED")
        self._decision = decision
        self._authority = authority

    def verify(self, request: TrustRootEnrollmentRequest) -> VerifiedTrustRootEnrollment:
        """Verify exact request, independent root and detached signed proof.

        Called by the existing governed registry while the caller's Mongo
        transaction is active; no issuance, key creation, network fallback or
        database mutation is performed by this verifier.
        """
        decision = self._decision
        if type(request) is not TrustRootEnrollmentRequest or request != decision.request:
            raise GovernanceSignatureError("GOVERNANCE_SIGNATURE_REQUEST_MISMATCH")
        instant = _instant(decision.verified_at)
        now = datetime.now(timezone.utc)
        if instant > now or now - instant > MAX_GOVERNANCE_VERIFICATION_AGE:
            raise GovernanceSignatureError("GOVERNANCE_SIGNATURE_EXPIRED")
        if (
            request.jurisdiction != "ZA"
            or not request.trust_root_reference.startswith(SOLO_FOUNDER_TENANT + ":")
            or request.authority_scope not in {ROOT_SCOPE, RECOVERY_SCOPE}
            or not _instant(request.valid_from) <= instant < _instant(request.valid_until)
        ):
            raise GovernanceSignatureError("GOVERNANCE_SIGNATURE_SCOPE_INVALID")

        solo_case = (
            request.authority_scope == RECOVERY_SCOPE
            and request.governance_decision_reference == SOLO_FOUNDER_RECOVERY_DECISION
            and request.governance_decision_fingerprint == SOLO_FOUNDER_MANDATE_SHA256
        )
        required = 1 if solo_case else 2
        if (
            request.required_approvals != required
            or len(request.approver_subjects) != required
            or len(set(request.approver_subjects)) != required
            or request.issuer_identity in request.approver_subjects
        ):
            raise GovernanceSignatureError("GOVERNANCE_SIGNATURE_QUORUM_INVALID")

        try:
            anchor = self._authority.resolve(decision.key_reference, instant)
        except Exception as error:
            raise GovernanceSignatureError("GOVERNANCE_ANCHOR_UNAVAILABLE") from error
        if type(anchor) is not IndependentGovernanceAnchor:
            raise GovernanceSignatureError("GOVERNANCE_ANCHOR_INVALID")
        if (
            anchor.key_reference != decision.key_reference
            or anchor.verifier_identity != decision.governance_verifier_id
            or anchor.verifier_identity == request.issuer_identity
            or anchor.verifier_identity in request.approver_subjects
            or anchor.authority_scope != _GOVERNANCE_PURPOSE
            or anchor.jurisdiction != request.jurisdiction
            or anchor.tenant_id != SOLO_FOUNDER_TENANT
            or not _instant(anchor.effective_from) <= instant < _instant(anchor.effective_until)
            or type(anchor.appointment_fingerprint) is not str
            or _HEX_SHA256.fullmatch(anchor.appointment_fingerprint) is None
            or type(anchor.public_key_raw) is not bytes
            or len(anchor.public_key_raw) != 32
            or type(decision.signature_hex) is not str
            or _HEX_SIG.fullmatch(decision.signature_hex) is None
        ):
            raise GovernanceSignatureError("GOVERNANCE_ANCHOR_SCOPE_INVALID")
        message = enrollment_signing_message(decision)
        try:
            Ed25519PublicKey.from_public_bytes(anchor.public_key_raw).verify(
                bytes.fromhex(decision.signature_hex), message
            )
        except (ValueError, InvalidSignature) as error:
            raise GovernanceSignatureError("GOVERNANCE_SIGNATURE_INVALID") from error
        # The fingerprint binds the independently verified receipt to both the
        # exact signed payload and the previously approved appointment.
        proof_fingerprint = sha256(
            b"WILSY:GOVERNANCE-PROOF:v1\x00"
            + bytes.fromhex(anchor.appointment_fingerprint)
            + message + bytes.fromhex(decision.signature_hex)
        ).hexdigest()
        return VerifiedTrustRootEnrollment(
            request=request,
            verified_at=instant,
            governance_verifier_id=anchor.verifier_identity,
            governance_verifier_version=decision.governance_verifier_version,
            governance_proof_fingerprint=proof_fingerprint,
        )


__all__ = [
    "VERSION",
    "GovernanceSignatureError",
    "IndependentGovernanceAnchor",
    "IndependentGovernanceAnchorAuthority",
    "SignedEnrollmentDecision",
    "SignedGovernanceEnrollmentVerifier",
    "enrollment_signing_message",
]

# ARTIFACT: tools/eos/auth/tenant_ownership_governance_signature.py
# VERSION: v1.0.0-EXTERNAL-GOVERNANCE-ENROLLMENT
# AUTHORITY BOUNDARY: Existing external appointment and detached verification only.
# TENANT POSTURE: Exact WILSY and purpose-bound independent enrollment.
# FAIL-CLOSED POSTURE: Missing anchor, expired proof, wrong identity or signature denies.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
