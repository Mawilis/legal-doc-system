"""TITLE: WILSY EOS candidate-to-offer identity attestation verifier.
VERSION: v1.0.1-EXACT-SOURCE-SUBJECT-BINDING
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Cryptographically verify a candidate identity attestation against an independently approved exact-tenant trust record and offer source.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_candidate_identity_attestation.py
COLLABORATION / OWNERSHIP: Candidate acceptance gateway after EOS IAM, protected profile read and source-document custody.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.1-EXACT-SOURCE-SUBJECT-BINDING additionally requires exact match against a separately retrieved protected identity source binding, not merely an issuer-supplied subject hash.\nHISTORICAL CHANGELOG: v1.0.0-EXTERNAL-IDENTITY-PROOF-TRUST requires exact offer/source-document fingerprint, current trusted issuer Ed25519 signature, candidate principal binding, freshness and real identity-proof method.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; ECT Act jurisdictional signing assessment.
SECURITY / PRIVACY POSTURE: No plaintext identity-number or ID image; do not accept an email or self-assertion as identity proof.
TENANT BOUNDARY: Attestation, trust key, authenticated candidate and offer share one tenant.
AUTHORITY BOUNDARY: Caller obtains approved issuer trust from EOS and separately authorizes candidate acceptance; this verifier grants no IAM or employment.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import base64
import hashlib
import json
import re
from typing import Any, Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


class CandidateIdentityAttestationError(ValueError):
    """Fail-closed structured identity proof validation error."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


IDENTITY_PROOF_METHODS = frozenset({
    "GOVERNMENT_DOCUMENT_AND_LIVENESS",
    "REGULATED_EID_HIGH_ASSURANCE",
    "IN_PERSON_VERIFIED_IDENTIFICATION",
})
CLAIM_FIELDS = frozenset({
    "schema", "tenant_id", "offer_id", "offer_revision",
    "offer_fingerprint", "candidate_id", "candidate_profile_reference",
    "candidate_authenticated_principal_id", "document_sha3_512",
    "identity_proof_method", "identity_proof_reference",
    "issuer_id", "trust_key_id", "verified_at", "expires_at",
    "subject_binding_sha3_512",
})
TRUST_FIELDS = frozenset({
    "tenant_id", "issuer_id", "trust_key_id", "public_key_base64",
    "approval_status", "approved_by_principal_id", "approved_at",
    "valid_from", "valid_until", "allowed_methods",
})


def _text(value: Any, label: str, max_length: int = 240) -> str:
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= max_length or value.strip() != value:
        raise CandidateIdentityAttestationError(f"HR_IDENTITY_{label}_INVALID")
    return value


def _clock(value: Any, label: str) -> datetime:
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as exc:
            raise CandidateIdentityAttestationError(f"HR_IDENTITY_{label}_INVALID") from exc
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise CandidateIdentityAttestationError(f"HR_IDENTITY_{label}_INVALID")
    return value.astimezone(timezone.utc)


def _hex(value: Any, label: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{128}", value):
        raise CandidateIdentityAttestationError(f"HR_IDENTITY_{label}_INVALID")
    return value


def _b64(value: Any, label: str, length: int) -> bytes:
    try:
        if not isinstance(value, str) or not value or len(value) > 512:
            raise ValueError("invalid base64 size")
        result = base64.b64decode(value, validate=True)
        if len(result) != length:
            raise ValueError("invalid decoded length")
        return result
    except (ValueError, TypeError, base64.binascii.Error) as exc:
        raise CandidateIdentityAttestationError(f"HR_IDENTITY_{label}_INVALID") from exc


def _canonical(claims: Mapping[str, Any]) -> bytes:
    return json.dumps(dict(claims), ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def verify_candidate_identity_attestation(
    *, attestation: Mapping[str, Any], signature_base64: str,
    trust: Mapping[str, Any],
    tenant_id: str, offer_id: str, offer_revision: int,
    offer_fingerprint: str, candidate_id: str,
    candidate_profile_reference: str, candidate_authenticated_principal_id: str,
    document_sha3_512: str, expected_subject_binding_sha3_512: str,
    now: datetime,
) -> dict[str, str]:
    """Verify a third-party/trusted-source claim without granting reviewer access.

    The independently authorized caller MUST load approved trust under the same
    authenticated tenant, independently check candidate session/profile binding
    and exact signed-offer document custody, then persist only a digest in EOS.
    The issuer does not sign into WILSY OS or receive any management capability.
    A proof is NOT candidate acceptance, a signature, or employment admission.
    """
    if not isinstance(attestation, Mapping) or set(attestation) != CLAIM_FIELDS:
        raise CandidateIdentityAttestationError("HR_IDENTITY_CLAIM_SCHEMA_INVALID")
    if not isinstance(trust, Mapping) or not TRUST_FIELDS.issubset(trust):
        raise CandidateIdentityAttestationError("HR_IDENTITY_TRUST_SCHEMA_INVALID")
    now = _clock(now, "CLOCK")
    tenant_id = _text(tenant_id, "TENANT")
    offer_id = _text(offer_id, "OFFER")
    candidate_id = _text(candidate_id, "CANDIDATE")
    candidate_profile_reference = _text(candidate_profile_reference, "PROFILE_REFERENCE")
    candidate_authenticated_principal_id = _text(candidate_authenticated_principal_id, "PRINCIPAL")
    offer_fingerprint = _hex(offer_fingerprint, "OFFER_FINGERPRINT")
    document_sha3_512 = _hex(document_sha3_512, "DOCUMENT_FINGERPRINT")
    if type(offer_revision) is not int or offer_revision < 1:
        raise CandidateIdentityAttestationError("HR_IDENTITY_OFFER_REVISION_INVALID")
    if (attestation["schema"] != "wilsy.hr.candidate_identity_attestation.v1"
        or attestation["tenant_id"] != tenant_id
        or attestation["offer_id"] != offer_id
        or attestation["offer_revision"] != offer_revision
        or attestation["offer_fingerprint"] != offer_fingerprint
        or attestation["candidate_id"] != candidate_id
        or attestation["candidate_profile_reference"] != candidate_profile_reference
        or attestation["candidate_authenticated_principal_id"] != candidate_authenticated_principal_id
        or attestation["document_sha3_512"] != document_sha3_512):
        raise CandidateIdentityAttestationError("HR_IDENTITY_OFFER_OR_CANDIDATE_MISMATCH")
    if (trust["tenant_id"] != tenant_id
        or trust["issuer_id"] != attestation["issuer_id"]
        or trust["trust_key_id"] != attestation["trust_key_id"]
        or trust["approval_status"] != "APPROVED"):
        raise CandidateIdentityAttestationError("HR_IDENTITY_TRUST_NOT_APPROVED")
    issuer_id = _text(trust["issuer_id"], "ISSUER")
    trusted_approver = _text(trust["approved_by_principal_id"], "TRUST_APPROVER")
    if issuer_id in {candidate_authenticated_principal_id, trusted_approver}:
        raise CandidateIdentityAttestationError("HR_IDENTITY_SELF_ISSUANCE_DENIED")
    if attestation["identity_proof_method"] not in IDENTITY_PROOF_METHODS:
        raise CandidateIdentityAttestationError("HR_IDENTITY_METHOD_UNACCEPTABLE")
    if attestation["identity_proof_method"] not in trust["allowed_methods"]:
        raise CandidateIdentityAttestationError("HR_IDENTITY_METHOD_NOT_TRUSTED")
    reference = _text(attestation["identity_proof_reference"], "EVIDENCE_REFERENCE")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/-]{8,239}", reference):
        raise CandidateIdentityAttestationError("HR_IDENTITY_EVIDENCE_REFERENCE_INVALID")
    observed = _clock(attestation["verified_at"], "VERIFICATION_TIME")
    expires = _clock(attestation["expires_at"], "EXPIRY_TIME")
    approved = _clock(trust["approved_at"], "TRUST_APPROVAL_TIME")
    valid_from = _clock(trust["valid_from"], "TRUST_VALID_FROM")
    valid_until = _clock(trust["valid_until"], "TRUST_VALID_UNTIL")
    if (observed < approved or observed < valid_from or observed > valid_until
        or not observed <= now < expires or expires > observed + timedelta(days=30)
        or expires > valid_until):
        raise CandidateIdentityAttestationError("HR_IDENTITY_PROOF_EXPIRED_OR_UNTRUSTED")
    subject = _hex(attestation["subject_binding_sha3_512"], "SUBJECT_BINDING")
    expected_subject_binding_sha3_512 = _hex(expected_subject_binding_sha3_512, "SOURCE_SUBJECT_BINDING")
    if subject != expected_subject_binding_sha3_512:
        raise CandidateIdentityAttestationError("HR_IDENTITY_SUBJECT_SOURCE_MISMATCH")
    # The attestation must be signed by the independently approved issuer.
    # The hash identifies a source-held identity binding, NOT a plain ID number.
    key = _b64(trust["public_key_base64"], "TRUST_PUBLIC_KEY", 32)
    signature = _b64(signature_base64, "SIGNATURE", 64)
    try:
        Ed25519PublicKey.from_public_bytes(key).verify(signature, _canonical(attestation))
    except (InvalidSignature, ValueError) as exc:
        raise CandidateIdentityAttestationError("HR_IDENTITY_ISSUER_SIGNATURE_INVALID") from exc
    return {
        "tenant_id": tenant_id,
        "offer_id": offer_id,
        "candidate_id": candidate_id,
        "issuer_id": issuer_id,
        "trust_key_id": _text(attestation["trust_key_id"], "TRUST_KEY"),
        "proof_method": attestation["identity_proof_method"],
        "source_binding_sha3_512": subject,
        "evidence_reference": reference,
        "attestation_sha3_512": hashlib.sha3_512(_canonical(attestation)).hexdigest(),
        "verified_at": observed.isoformat(),
        "expires_at": expires.isoformat(),
        "independent_issuer_signature_verified": "true",
        "offer_accepted": "false",
        "employee_admitted": "false",
    }


# ARTIFACT: tools/eos/saas/hr/offer_candidate_identity_attestation.py
# VERSION: v1.0.1-EXACT-SOURCE-SUBJECT-BINDING
# AUTHORITY BOUNDARY: Pure signature validator only; EOS retains all trust approvals and acceptance authorization.
# TENANT POSTURE: Issuer, candidate, offer, document, trust key and principal share one tenant.
# FAIL-CLOSED POSTURE: Email or self-attestation is not candidate identity; no auto-acceptance or employee grant.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
