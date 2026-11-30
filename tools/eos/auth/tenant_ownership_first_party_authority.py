"""First-party WILSY governance authority, independent approver custody.

TITLE: WILSY EOS First-Party Governance Appointment Resolution
VERSION: v1.0.0-FIRST-PARTY-GOVERNANCE-APPOINTMENT
AUTHORITY: WILSY corporate governance record plus separately controlled officers.
EPITOME: Resolve a company-operated independently appointed governance key
without relying on a commercial third-party governance signing service.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/tenant_ownership_first_party_authority.py
COLLABORATION / OWNERSHIP: EOS institutional authority and security.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-FIRST-PARTY-GOVERNANCE-APPOINTMENT adds fail-closed
company-operated appointment resolution and revocation/currentness gates.
COMPLIANCE: POPIA section 19; ISO 27001; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Public keys and digests only; no signing secrets.
TENANT BOUNDARY: Exact canonical WILSY tenant and governance enrollment purpose.
AUTHORITY BOUNDARY: Founder direction is necessary, never sufficient, to admit
an untrusted governance key; governance appointments require independent
attestation and a separately authenticated/controlled key custody record.
TRANSACTION BOUNDARY: Only immutable current snapshot; no network or writes.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
import re
from typing import Final, Protocol

from tools.eos.auth.tenant_ownership_governance_signature import (
    IndependentGovernanceAnchor,
    GovernanceSignatureError,
)
from tools.eos.auth.tenant_ownership_trust_root_registry import SOLO_FOUNDER_TENANT

PURPOSE: Final[str] = "TENANT_OWNERSHIP_GOVERNANCE_ENROLLMENT"
MAX_ATTESTATION_AGE: Final[timedelta] = timedelta(minutes=5)
_HEX = re.compile(r"[0-9a-f]{64}\Z")


class FirstPartyAuthorityError(GovernanceSignatureError):
    """Internal governance authority unavailable; no roots admitted."""


@dataclass(frozen=True, slots=True)
class FirstPartyAppointment:
    """Previously established, independently attestable corporate appointment.

    Neither this dataclass nor the DocuSign envelope creates an appointment.
    The trusted authority store must establish director capacity/mandate,
    corporate provenance, independent officer key custody, and currentness.
    """

    anchor: IndependentGovernanceAnchor
    resolution_envelope_id: str
    resolution_document_sha256: str
    three_signer_envelope_id: str
    three_signer_certificate_sha256: str
    independently_attested_by: tuple[str, ...]
    appointment_verified_at: datetime
    revoked: bool
    custody_verified: bool


class AuthenticatedCompanyAppointmentStore(Protocol):
    """WILSY-operated read-only authenticated source of appointed governance keys.

    A production implementation must verify corporate provenance, signer
    identity/independence and the issuing officer's real public-key custody.
    It cannot accept the caller's unverified declaration as a stored fact.
    """

    def current(self, key_reference: str, at: datetime) -> FirstPartyAppointment | None:
        ...


class FirstPartyGovernanceAnchorAuthority:
    """Adapt first-party governance records to existing signature verifier.

    Crucially, this does not create or sign governance decisions and does not
    replace the separate per-root Ed25519 detached signatures. A WILSY-operated
    verifier can satisfy the same contract as an external institution.
    """

    def __init__(self, *, store: AuthenticatedCompanyAppointmentStore) -> None:
        if store is None or not callable(getattr(store, "current", None)):
            raise FirstPartyAuthorityError("COMPANY_APPOINTMENT_STORE_REQUIRED")
        self._store = store

    def resolve(self, key_reference: str, at: datetime) -> IndependentGovernanceAnchor:
        if (
            type(key_reference) is not str or not key_reference.strip()
            or type(at) is not datetime or at.tzinfo is None or at.utcoffset() is None
        ):
            raise FirstPartyAuthorityError("FIRST_PARTY_APPOINTMENT_LOOKUP_INVALID")
        current_time = datetime.now(timezone.utc)
        verified_time = at.astimezone(timezone.utc)
        if verified_time > current_time or current_time - verified_time > MAX_ATTESTATION_AGE:
            raise FirstPartyAuthorityError("FIRST_PARTY_APPOINTMENT_LOOKUP_STALE")
        try:
            appointment = self._store.current(key_reference, verified_time)
        except Exception as error:
            raise FirstPartyAuthorityError("COMPANY_APPOINTMENT_SOURCE_UNAVAILABLE") from error
        if type(appointment) is not FirstPartyAppointment:
            raise FirstPartyAuthorityError("COMPANY_APPOINTMENT_NOT_VERIFIED")
        anchor = appointment.anchor
        if (
            type(anchor) is not IndependentGovernanceAnchor
            or anchor.key_reference != key_reference
            or anchor.tenant_id != SOLO_FOUNDER_TENANT
            or anchor.authority_scope != PURPOSE
            or anchor.jurisdiction != "ZA"
            or appointment.revoked is not False
            or appointment.custody_verified is not True
            or type(anchor.public_key_raw) is not bytes or len(anchor.public_key_raw) != 32
            or type(anchor.appointment_fingerprint) is not str
            or _HEX.fullmatch(anchor.appointment_fingerprint) is None
            or type(appointment.resolution_document_sha256) is not str
            or _HEX.fullmatch(appointment.resolution_document_sha256) is None
            or type(appointment.three_signer_certificate_sha256) is not str
            or _HEX.fullmatch(appointment.three_signer_certificate_sha256) is None
            or appointment.resolution_envelope_id != "9D81C861-9216-8132-8177-1206CD5FBC7B"
            or appointment.three_signer_envelope_id != "A901002A-9C5C-8645-835D-9FC227E27165"
            or type(appointment.independently_attested_by) is not tuple
            or len(appointment.independently_attested_by) < 2
            or len(set(appointment.independently_attested_by)) < 2
            or anchor.verifier_identity in appointment.independently_attested_by
            or type(appointment.appointment_verified_at) is not datetime
            or appointment.appointment_verified_at.tzinfo is None
            or appointment.appointment_verified_at.utcoffset() is None
        ):
            raise FirstPartyAuthorityError("COMPANY_APPOINTMENT_SCOPE_OR_CUSTODY_DENIED")
        attestation_time = appointment.appointment_verified_at.astimezone(timezone.utc)
        if (
            attestation_time > verified_time
            or verified_time - attestation_time > MAX_ATTESTATION_AGE
            or anchor.effective_from.tzinfo is None
            or anchor.effective_until.tzinfo is None
            or not anchor.effective_from <= verified_time < anchor.effective_until
        ):
            raise FirstPartyAuthorityError("COMPANY_APPOINTMENT_NOT_CURRENT")
        return anchor


__all__ = [
    "PURPOSE", "MAX_ATTESTATION_AGE", "FirstPartyAuthorityError",
    "FirstPartyAppointment", "AuthenticatedCompanyAppointmentStore",
    "FirstPartyGovernanceAnchorAuthority",
]

# ARTIFACT: tools/eos/auth/tenant_ownership_first_party_authority.py
# VERSION: v1.0.0-FIRST-PARTY-GOVERNANCE-APPOINTMENT
# AUTHORITY BOUNDARY: Company operated, independently evidenced keys only.
# TENANT POSTURE: Exact WILSY mandate and immutable envelope references.
# FAIL-CLOSED POSTURE: Missing, revoked or stale appointment never passes.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
