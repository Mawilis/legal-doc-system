"""Authenticated WILSY-operated corporate governance appointment store.

TITLE: WILSY EOS First-Party Signed Appointment Store
VERSION: v1.0.0-SIGNED-COMPANY-APPOINTMENT-STORE
AUTHORITY: Pretrusted, independently controlled corporate-governance officer keys.
EPITOME: Verify two separate attested signatures over an exact, immutable
governance-key appointment and feed the existing guarded governance verifier.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/tenant_ownership_company_appointment_store.py
COLLABORATION / OWNERSHIP: EOS institutional authority; delegated WILSY officers.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-SIGNED-COMPANY-APPOINTMENT-STORE implements deterministic
domain-separated Ed25519 officer attestation and revocation-aware snapshot.
COMPLIANCE: POPIA section 19; GDPR article 32; ISO 27001; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Public pins only; no private keys or access codes.
TENANT BOUNDARY: Exact WILSY case and approved corporate evidence references.
AUTHORITY BOUNDARY: Trust pins must be provisioned independently of this
record. Neither DocuSign envelope IDs nor an actor-authored JSON file can
create trusted officer identities or appoint a governance verification key.
TRANSACTION BOUNDARY: Read-only immutable snapshot, no I/O or Mongo mutation.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
import re
from typing import Final, Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from tools.eos.auth.tenant_ownership_first_party_authority import (
    FirstPartyAppointment, FirstPartyAuthorityError,
)
from tools.eos.auth.tenant_ownership_governance_signature import IndependentGovernanceAnchor
from tools.eos.auth.tenant_ownership_trust_root_registry import SOLO_FOUNDER_TENANT

_DOMAIN: Final[bytes] = b"WILSY:CORPORATE:GOVERNANCE-KEY-APPOINTMENT:v1\x00"
_SHA: Final[re.Pattern[str]] = re.compile(r"[0-9a-f]{64}\Z")
_SIG: Final[re.Pattern[str]] = re.compile(r"[0-9a-f]{128}\Z")
_PURPOSE: Final[str] = "TENANT_OWNERSHIP_GOVERNANCE_ENROLLMENT"
_RESOLUTION: Final[str] = "9D81C861-9216-8132-8177-1206CD5FBC7B"
_GOVERNANCE: Final[str] = "A901002A-9C5C-8645-835D-9FC227E27165"


class CompanyAppointmentStoreError(FirstPartyAuthorityError):
    """Appointment or source custody invalid; no root enrollment authorized."""


@dataclass(frozen=True, slots=True)
class OfficerSignature:
    """One independently produced signature, never an inferred DocuSign event."""

    officer_id: str
    signature_hex: str


@dataclass(frozen=True, slots=True)
class SignedCompanyAppointment:
    """Pre-existing appointment claim, independently signed by two officers.

    The signed company assertion cannot be promoted unless its signers match
    distinct, previously trusted officer keys and the statement is not revoked.
    """

    anchor: IndependentGovernanceAnchor
    resolution_document_sha256: str
    three_signer_certificate_sha256: str
    appointment_verified_at: datetime
    officer_signatures: tuple[OfficerSignature, ...]
    revoked: bool = False


def _utc(value: datetime) -> str:
    if type(value) is not datetime or value.tzinfo is None or value.utcoffset() is None:
        raise CompanyAppointmentStoreError("COMPANY_APPOINTMENT_TIME_INVALID")
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds")


def company_appointment_signing_message(appointment: SignedCompanyAppointment) -> bytes:
    """Domain-separated, deterministic payload for approved officer signature.

    Excludes detached signatures and revocation status; revocation is checked
    against the independent currentness source, not signed as a grant.
    """
    if type(appointment) is not SignedCompanyAppointment:
        raise CompanyAppointmentStoreError("COMPANY_APPOINTMENT_REQUIRED")
    a = appointment.anchor
    if (
        type(a) is not IndependentGovernanceAnchor
        or a.tenant_id != SOLO_FOUNDER_TENANT or a.jurisdiction != "ZA"
        or a.authority_scope != _PURPOSE
        or type(a.public_key_raw) is not bytes or len(a.public_key_raw) != 32
        or type(a.appointment_fingerprint) is not str
        or _SHA.fullmatch(a.appointment_fingerprint) is None
        or not all(type(s) is str and s and s == s.strip()
                   for s in (a.key_reference, a.verifier_identity))
        or type(appointment.resolution_document_sha256) is not str
        or _SHA.fullmatch(appointment.resolution_document_sha256) is None
        or type(appointment.three_signer_certificate_sha256) is not str
        or _SHA.fullmatch(appointment.three_signer_certificate_sha256) is None
    ):
        raise CompanyAppointmentStoreError("COMPANY_APPOINTMENT_SCOPE_INVALID")
    body = {
        "authority_scope": a.authority_scope,
        "effective_from": _utc(a.effective_from),
        "effective_until": _utc(a.effective_until),
        "jurisdiction": a.jurisdiction,
        "key_reference": a.key_reference,
        "public_key_hex": a.public_key_raw.hex(),
        "verifier_identity": a.verifier_identity,
        "tenant_id": a.tenant_id,
        "appointment_fingerprint": a.appointment_fingerprint,
        "verified_at": _utc(appointment.appointment_verified_at),
        "resolution_envelope": _RESOLUTION,
        "resolution_sha256": appointment.resolution_document_sha256,
        "three_signer_envelope": _GOVERNANCE,
        "three_signer_certificate_sha256": appointment.three_signer_certificate_sha256,
    }
    return _DOMAIN + json.dumps(
        body, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    ).encode("ascii")


class SignedCompanyAppointmentStore:
    """Preverified, read-only appointment snapshot with independent officer pins.

    The pins must come from an authenticated, out-of-band corporate trust
    provisioning operation and must NOT be loaded from the same untrusted
    document as the claim. Revocation/currentness is supplied independently
    by trusted operations during snapshot construction; stale snapshots must
    not be reused for a new enrollment.
    """

    def __init__(
        self,
        *,
        appointment: SignedCompanyAppointment,
        trusted_officer_public_keys: Mapping[str, bytes],
        revoked_officers: frozenset[str],
    ) -> None:
        if (
            type(appointment) is not SignedCompanyAppointment
            or not isinstance(trusted_officer_public_keys, Mapping)
            or type(revoked_officers) is not frozenset
        ):
            raise CompanyAppointmentStoreError("COMPANY_TRUST_SNAPSHOT_REQUIRED")
        self._appointment = appointment
        self._pins = dict(trusted_officer_public_keys)
        self._revoked = revoked_officers
        self._verified = self._verify()

    def _verify(self) -> FirstPartyAppointment:
        claim = self._appointment
        message = company_appointment_signing_message(claim)
        signatures = claim.officer_signatures
        if (
            claim.revoked is not False
            or type(signatures) is not tuple or len(signatures) != 2
            or not all(type(item) is OfficerSignature for item in signatures)
        ):
            raise CompanyAppointmentStoreError("COMPANY_QUORUM_NOT_ATTESTED")
        ids = tuple(item.officer_id for item in signatures)
        if (
            len(set(ids)) != 2
            or claim.anchor.verifier_identity in ids
            or any(not isinstance(i, str) or not i or i not in self._pins or i in self._revoked for i in ids)
        ):
            raise CompanyAppointmentStoreError("COMPANY_OFFICER_INDEPENDENCE_DENIED")
        if self._pins[ids[0]] == self._pins[ids[1]] or claim.anchor.public_key_raw in (self._pins[ids[0]], self._pins[ids[1]]):
            raise CompanyAppointmentStoreError("COMPANY_KEY_CUSTODY_NOT_INDEPENDENT")
        for item in signatures:
            key = self._pins[item.officer_id]
            if (
                type(key) is not bytes or len(key) != 32
                or type(item.signature_hex) is not str
                or _SIG.fullmatch(item.signature_hex) is None
            ):
                raise CompanyAppointmentStoreError("COMPANY_OFFICER_KEY_OR_SIGNATURE_INVALID")
            try:
                Ed25519PublicKey.from_public_bytes(key).verify(
                    bytes.fromhex(item.signature_hex), message,
                )
            except (ValueError, InvalidSignature) as error:
                raise CompanyAppointmentStoreError("COMPANY_OFFICER_SIGNATURE_DENIED") from error
        return FirstPartyAppointment(
            anchor=claim.anchor,
            resolution_envelope_id=_RESOLUTION,
            resolution_document_sha256=claim.resolution_document_sha256,
            three_signer_envelope_id=_GOVERNANCE,
            three_signer_certificate_sha256=claim.three_signer_certificate_sha256,
            independently_attested_by=ids,
            appointment_verified_at=claim.appointment_verified_at,
            revoked=False,
            custody_verified=True,
        )

    def current(self, key_reference: str, at: datetime) -> FirstPartyAppointment | None:
        """Resolve one exact authorized key without self-appointment or writes.

        Caller still must apply first-party currentness and later detached
        per-root enrollment signature checks; this is not an IAM grant.
        """
        if (
            type(key_reference) is not str
            or type(at) is not datetime or at.tzinfo is None or at.utcoffset() is None
        ):
            raise CompanyAppointmentStoreError("COMPANY_APPOINTMENT_LOOKUP_INVALID")
        if key_reference != self._verified.anchor.key_reference:
            return None
        if not (
            self._verified.anchor.effective_from <= at.astimezone(timezone.utc)
            < self._verified.anchor.effective_until
        ):
            return None
        return self._verified


__all__ = [
    "OfficerSignature", "SignedCompanyAppointment", "CompanyAppointmentStoreError",
    "SignedCompanyAppointmentStore", "company_appointment_signing_message",
]

# ARTIFACT: tools/eos/auth/tenant_ownership_company_appointment_store.py
# VERSION: v1.0.0-SIGNED-COMPANY-APPOINTMENT-STORE
# AUTHORITY BOUNDARY: Two independent pretrusted officer signatures required.
# TENANT POSTURE: Exact WILSY, no owner or key appointment by user text.
# FAIL-CLOSED POSTURE: Missing, stale, forged or revoked custody denies.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
