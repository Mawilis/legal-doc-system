"""TITLE: WILSY OS External Employee Identity Attestation Verifier
VERSION: v1.2.0-P0-SIGNED-ISSUER-KEY-PINNING
AUTHORITY: Independently approved external identity issuer public-key trust.
EPITOME: Verify signed exact tenant/employee/principal identity source evidence
         with issuer approval, current timestamps and no self-authority.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/workforce/service/employee_identity_signature_verifier.py
COLLABORATION / OWNERSHIP: HR employee principal binding, independent trust-key
         enrollment, W3B position admission, HR agreement identity custody.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.2.0-P0-SIGNED-ISSUER-KEY-PINNING binds signed Ed25519 claim to exact approved trust_key_id for safe independent issuer key rotation.
HISTORICAL CHANGELOG: v1.1.0-P0-INDEPENDENT-TRUST-AND-CHECKER prevents binding decision checker from being the issuer trust approver; preserves separate issuer/governance checks.
HISTORICAL CHANGELOG: v1.0.1-P0-BSON-UTC-ISSUER-TRUST-TIME normalizes trusted Mongo BSON UTC-naive trust timestamps only, without accepting ambiguous signed claim times.
HISTORICAL CHANGELOG: v1.0.0-P0-HR-EXTERNAL-ED25519-IDENTITY-RECEIPT validates signed
           claims against independently approved current issuer key material.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; ECTA.
SECURITY / PRIVACY POSTURE: No personal identification numbers or documents.
TENANT BOUNDARY: Exact tenant and principal/employee subject binding.
AUTHORITY BOUNDARY: Cryptographic evidence only; not IAM or employee admission.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import base64
import binascii
import json
from datetime import datetime, timezone
from hashlib import sha3_512
from typing import Any, Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

VERSION = "v1.2.0-P0-SIGNED-ISSUER-KEY-PINNING"
SCHEMA = "WILSY-HR-EMPLOYEE-PRINCIPAL-IDENTITY-ATTESTATION/V1"
_METHODS = frozenset({
    "GOVERNMENT_DOCUMENT_AND_LIVENESS",
    "REGULATED_EID_HIGH_ASSURANCE",
    "IN_PERSON_VERIFIED_IDENTIFICATION",
})
_CLAIM_KEYS = frozenset({
    "schema", "tenant_id", "employee_id", "principal_id",
    "evidence_reference", "issuer_id", "trust_key_id", "verified_at", "expires_at",
    "identity_proof_method",
})


class EmployeeIdentityProofDenied(ValueError):
    """Stable deny reason without exposing protected identity content."""

    def __init__(self, code: str = "HR_IDENTITY_SIGNED_PROOF_INVALID") -> None:
        self.code = code
        super().__init__(code)


def _instant(value: Any) -> datetime:
    """Require UTC-aware datetime or canonical ISO time."""
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as error:
            raise EmployeeIdentityProofDenied() from error
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise EmployeeIdentityProofDenied()
    return value.astimezone(timezone.utc)


def _trusted_bson_instant(value: Any) -> datetime:
    """Normalize a trusted Mongo BSON UTC timestamp without UTC tz metadata.

    This is ONLY used on separately sourced approved trust records; signed
    claims must still contain explicit offset-aware issuer timestamps.
    """
    if isinstance(value, datetime) and value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return _instant(value)


def _decode(value: Any, expected_size: int) -> bytes:
    if not isinstance(value, str) or len(value) > 256:
        raise EmployeeIdentityProofDenied()
    try:
        decoded = base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError) as error:
        raise EmployeeIdentityProofDenied() from error
    if len(decoded) != expected_size:
        raise EmployeeIdentityProofDenied()
    return decoded


def verify_employee_identity_attestation(
    *, claim: Mapping[str, Any], signature_base64: str,
    trust: Mapping[str, Any], tenant_id: str, employee_id: str,
    principal_id: str, evidence_reference: str,
    checker_principal_id: str, maker_principal_id: str,
    now: datetime,
) -> str:
    """Return digest of independently signed claim; never an IAM permission.

    The caller must source both the signed claim and separately APPROVED trust
    key from authenticated protected Mongo sources in the same transaction.
    No self-signed trust, arbitrary receipt flag or browser-supplied public key.
    """
    if not isinstance(claim, Mapping) or frozenset(claim.keys()) != _CLAIM_KEYS:
        raise EmployeeIdentityProofDenied()
    if not isinstance(trust, Mapping) or trust.get("status") != "APPROVED":
        raise EmployeeIdentityProofDenied()
    observed = _instant(now)
    expected_subject = {
        "schema": SCHEMA, "tenant_id": tenant_id,
        "employee_id": employee_id, "principal_id": principal_id,
        "evidence_reference": evidence_reference,
    }
    if any(claim.get(key) != value for key, value in expected_subject.items()):
        raise EmployeeIdentityProofDenied()
    if claim.get("identity_proof_method") not in _METHODS:
        raise EmployeeIdentityProofDenied()
    issuer = claim.get("issuer_id")
    if (
        not isinstance(issuer, str) or not issuer
        or trust.get("tenant_id") != tenant_id
        or trust.get("issuer_id") != issuer
        or trust.get("trust_key_id") != claim.get("trust_key_id")
        or trust.get("approved_by") in (
            issuer, maker_principal_id, principal_id, checker_principal_id,
        )
        or not isinstance(trust.get("approved_by"), str)
        or not trust.get("approved_by")
        or issuer in (checker_principal_id, maker_principal_id, principal_id)
        or not isinstance(trust.get("trust_key_id"), str)
        or not trust.get("trust_key_id")
    ):
        raise EmployeeIdentityProofDenied()
    verified_at = _instant(claim.get("verified_at"))
    expires_at = _instant(claim.get("expires_at"))
    trust_from = _trusted_bson_instant(trust.get("effective_from"))
    trust_until = _trusted_bson_instant(trust.get("expires_at"))
    if not (trust_from <= verified_at <= observed < expires_at
            and trust_from <= observed < trust_until
            and verified_at < trust_until):
        raise EmployeeIdentityProofDenied()
    try:
        public_key = Ed25519PublicKey.from_public_bytes(
            _decode(trust.get("public_key_base64"), 32)
        )
        signed = json.dumps(dict(claim), sort_keys=True, separators=(",", ":"),
                            ensure_ascii=False).encode("utf-8")
        public_key.verify(_decode(signature_base64, 64), signed)
    except (InvalidSignature, ValueError, TypeError, EmployeeIdentityProofDenied) as error:
        raise EmployeeIdentityProofDenied() from error
    return sha3_512(signed).hexdigest()


__all__ = [
    "VERSION", "SCHEMA", "EmployeeIdentityProofDenied",
    "verify_employee_identity_attestation",
]
# ARTIFACT: tools/eos/workforce/service/employee_identity_signature_verifier.py
# VERSION: v1.2.0-P0-SIGNED-ISSUER-KEY-PINNING
# AUTHORITY BOUNDARY: Approved signed external issuer proof only; no IAM.
# TENANT POSTURE: Exact signed tenant, employee and principal.
# FAIL-CLOSED POSTURE: No approved trust or valid signature => no binding.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
