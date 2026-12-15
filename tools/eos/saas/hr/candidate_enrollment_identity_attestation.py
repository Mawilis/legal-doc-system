"""TITLE: WILSY EOS candidate enrollment identity-attestation verifier.
VERSION: v1.0.0-CANDIDATE-ENROLLMENT-IDENTITY-PROOF
AUTHORITY: Pure Ed25519 claim verification against caller-resolved current issuer trust.
EPITOME: Bind a verified natural-person proof to one exact tenant candidate,
    protected applicant profile and already-issued global principal.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_enrollment_identity_attestation.py
COLLABORATION / OWNERSHIP: Candidate enrollment controller, HR issuer-trust router and global principal IAM.
CERTIFICATION / UPDATE DATE: 2026-12-15.
CHANGELOG: v1.0.0-CANDIDATE-ENROLLMENT-IDENTITY-PROOF adds source-bound, time-bounded Ed25519 verification; it never creates principals, memberships, consent or employment.
COMPLIANCE: POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Only opaque references and SHA3-512 digests leave the verifier; no identity-document content.
TENANT BOUNDARY: Exact tenant, candidate, profile, principal, issuer and trust key.
AUTHORITY BOUNDARY: Caller must independently load current approved issuer trust and external accreditation in the same transaction.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import base64
import hashlib
import hmac
import json
import re
from typing import Any, Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from tools.eos.saas.hr.offer_candidate_identity_attestation import IDENTITY_PROOF_METHODS

VERSION = "v1.0.0-CANDIDATE-ENROLLMENT-IDENTITY-PROOF"
CLAIM_FIELDS = frozenset({
    "schema", "tenant_id", "candidate_id", "candidate_profile_reference",
    "candidate_principal_id", "issuer_id", "trust_key_id",
    "identity_proof_method", "identity_proof_reference",
    "verified_at", "expires_at", "subject_binding_sha3_512",
})
TRUST_FIELDS = frozenset({
    "tenant_id", "issuer_id", "trust_key_id", "status", "public_key_base64",
    "public_key_sha3_512", "approved_by", "created_by", "external_verified_by",
    "approved_at", "effective_from", "expires_at", "accreditation_reference",
})


class CandidateEnrollmentIdentityProofError(ValueError):
    """Stable code-only identity proof rejection."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _text(value: Any, label: str, maximum: int = 240) -> str:
    if not isinstance(value, str) or not 1 <= len(value) <= maximum or value != value.strip():
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_" + label + "_INVALID")
    return value


def _time(value: Any, label: str) -> datetime:
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as error:
            raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_" + label + "_INVALID") from error
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_" + label + "_INVALID")
    return value.astimezone(timezone.utc)


def _digest(value: Any, label: str) -> str:
    if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{128}", value) is None:
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_" + label + "_INVALID")
    return value


def _b64(value: Any, label: str, size: int) -> bytes:
    try:
        decoded = base64.b64decode(value, validate=True)
    except (ValueError, TypeError) as error:
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_" + label + "_INVALID") from error
    if len(decoded) != size:
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_" + label + "_INVALID")
    return decoded


def _canonical(claims: Mapping[str, Any]) -> bytes:
    return json.dumps(dict(claims), sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def candidate_subject_binding(*, tenant_id: str, candidate_id: str,
                               candidate_profile_reference: str) -> str:
    """Derive an opaque source binding; it is not a government ID or identity proof."""
    tenant = _text(tenant_id, "TENANT")
    candidate = _text(candidate_id, "CANDIDATE")
    profile = _text(candidate_profile_reference, "PROFILE_REFERENCE")
    payload = {
        "schema": "wilsy.hr.candidate_profile_subject_binding.v1",
        "tenant_id": tenant, "candidate_id": candidate,
        "candidate_profile_reference": profile,
    }
    return hashlib.sha3_512(_canonical(payload)).hexdigest()


def verify_candidate_enrollment_identity_attestation(
    *, attestation: Mapping[str, Any], signature_base64: str,
    trust: Mapping[str, Any], tenant_id: str, candidate_id: str,
    candidate_profile_reference: str, candidate_principal_id: str,
    now: datetime,
) -> dict[str, str]:
    """Verify independent issuer proof against the exact source and current trust row.

    The caller must read the approved trust row and revalidate its external
    accreditation in the same majority snapshot transaction. A valid signature
    is proof evidence only: it does not create or activate the principal.
    """
    if not isinstance(attestation, Mapping) or set(attestation) != CLAIM_FIELDS:
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_CLAIM_SCHEMA_INVALID")
    if not isinstance(trust, Mapping) or not TRUST_FIELDS.issubset(trust):
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_TRUST_SCHEMA_INVALID")
    now = _time(now, "CLOCK")
    tenant = _text(tenant_id, "TENANT")
    candidate = _text(candidate_id, "CANDIDATE")
    profile = _text(candidate_profile_reference, "PROFILE_REFERENCE")
    principal = _text(candidate_principal_id, "PRINCIPAL")
    if (
        attestation["schema"] != "wilsy.hr.candidate_enrollment_identity_proof.v1"
        or attestation["tenant_id"] != tenant
        or attestation["candidate_id"] != candidate
        or attestation["candidate_profile_reference"] != profile
        or attestation["candidate_principal_id"] != principal
    ):
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_SOURCE_MISMATCH")
    issuer = _text(attestation["issuer_id"], "ISSUER")
    key_id = _text(attestation["trust_key_id"], "TRUST_KEY")
    if (
        trust["tenant_id"] != tenant or trust["issuer_id"] != issuer
        or trust["trust_key_id"] != key_id or trust["status"] != "APPROVED"
    ):
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_TRUST_NOT_APPROVED")
    created_by = _text(trust["created_by"], "TRUST_MAKER")
    approved_by = _text(trust["approved_by"], "TRUST_CHECKER")
    external_verified_by = _text(trust["external_verified_by"], "ACCREDITATION_VERIFIER")
    if len({created_by, approved_by, external_verified_by, issuer}) != 4:
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_TRUST_INDEPENDENCE_INVALID")
    method = attestation["identity_proof_method"]
    if not isinstance(method, str) or method not in IDENTITY_PROOF_METHODS:
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_METHOD_UNACCEPTABLE")
    reference = _text(attestation["identity_proof_reference"], "EVIDENCE_REFERENCE")
    if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/-]{8,239}", reference) is None:
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_EVIDENCE_REFERENCE_INVALID")
    verified_at = _time(attestation["verified_at"], "VERIFIED_AT")
    expires_at = _time(attestation["expires_at"], "EXPIRES_AT")
    approved_at = _time(trust["approved_at"], "TRUST_APPROVED_AT")
    effective_from = _time(trust["effective_from"], "TRUST_EFFECTIVE_FROM")
    trust_expires = _time(trust["expires_at"], "TRUST_EXPIRES_AT")
    if not effective_from <= approved_at <= verified_at <= now < expires_at <= trust_expires:
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_PROOF_EXPIRED_OR_UNTRUSTED")
    if expires_at > verified_at + timedelta(days=30):
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_PROOF_WINDOW_INVALID")
    expected_subject = candidate_subject_binding(
        tenant_id=tenant, candidate_id=candidate,
        candidate_profile_reference=profile,
    )
    subject = _digest(attestation["subject_binding_sha3_512"], "SUBJECT_BINDING")
    if subject != expected_subject:
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_SUBJECT_MISMATCH")
    public_key = _b64(trust["public_key_base64"], "TRUST_PUBLIC_KEY", 32)
    public_digest = hashlib.sha3_512(public_key).hexdigest()
    if not hmac.compare_digest(public_digest, _digest(trust["public_key_sha3_512"], "TRUST_KEY_DIGEST")):
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_TRUST_KEY_DRIFT")
    signature = _b64(signature_base64, "SIGNATURE", 64)
    try:
        Ed25519PublicKey.from_public_bytes(public_key).verify(signature, _canonical(attestation))
    except (InvalidSignature, ValueError) as error:
        raise CandidateEnrollmentIdentityProofError("CANDIDATE_IDENTITY_ISSUER_SIGNATURE_INVALID") from error
    fingerprint = hashlib.sha3_512(_canonical(attestation)).hexdigest()
    return {
        "tenant_id": tenant, "candidate_id": candidate,
        "candidate_profile_reference": profile,
        "candidate_principal_id": principal,
        "issuer_id": issuer, "trust_key_id": key_id,
        "identity_proof_method": method,
        "identity_proof_reference": reference,
        "subject_binding_sha3_512": subject,
        "enrollment_evidence_sha3_512": fingerprint,
        "verified_at": verified_at.isoformat(),
        "expires_at": expires_at.isoformat(),
        "independent_issuer_signature_verified": "true",
        "principal_created": "false", "candidate_admitted": "false",
    }


# ARTIFACT: tools/eos/saas/hr/candidate_enrollment_identity_attestation.py
# VERSION: v1.0.0-CANDIDATE-ENROLLMENT-IDENTITY-PROOF
# AUTHORITY BOUNDARY: Pure proof verifier; caller owns issuer trust currentness and all IAM.
# TENANT POSTURE: Exact candidate/profile/principal/issuer key binding.
# FAIL-CLOSED POSTURE: Expired, mismatched, unapproved or invalidly signed claims deny.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
