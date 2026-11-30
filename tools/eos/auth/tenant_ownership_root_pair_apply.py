"""Authenticated atomic application of two independently signed WILSY ownership roots.

TITLE: WILSY EOS Governed Ownership Trust-Root Pair Apply
VERSION: v1.0.0-AUTHENTICATED-ROOT-PAIR-APPLY
AUTHORITY: Authenticated Founder session plus verified company officer custody.
EPITOME: Connect company-controlled governance appointment and signed issuer/
recovery decisions to existing canonical Mongo trust-root lifecycle.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/tenant_ownership_root_pair_apply.py
COLLABORATION / OWNERSHIP: EOS Auth and Issue #300
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-AUTHENTICATED-ROOT-PAIR-APPLY adds guarded atomic pair apply.
COMPLIANCE: POPIA section 19; GDPR article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No key material, access code, or token logged.
TENANT BOUNDARY: Exact canonical WILSY founder recovery only.
AUTHORITY BOUNDARY: Real current MFA session, two pretrusted officer signatures,
company-governance key and two domain-separated root-specific signatures.
TRANSACTION BOUNDARY: One caller-created majority journaled Mongo transaction;
no network access or external signing during transactional writes.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Final, Mapping, cast

from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.auth.founder_owner_recovery_transaction import (
    FounderOwnerRecoveryTransaction, _session_authority,
)
from tools.eos.auth.tenant_ownership_company_appointment_store import (
    SignedCompanyAppointment, SignedCompanyAppointmentStore,
)
from tools.eos.auth.tenant_ownership_first_party_authority import (
    FirstPartyGovernanceAnchorAuthority,
)
from tools.eos.auth.tenant_ownership_governance_signature import (
    SignedEnrollmentDecision, SignedGovernanceEnrollmentVerifier,
)
from tools.eos.auth.tenant_ownership_trust_root_registry import (
    GovernedTrustRootRegistry, ROOT_SCOPE, RECOVERY_SCOPE, SOLO_FOUNDER_TENANT,
    SOLO_FOUNDER_RECOVERY_DECISION, SOLO_FOUNDER_MANDATE_SHA256,
    TrustRootRecord,
)
from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext

ISSUER_KMS_ARN: Final[str] = (
    "arn:aws:kms:af-south-1:121014832643:key/"
    "b0fa8801-e517-46fd-b0b5-3b7e6986636c"
)
RECOVERY_KMS_ARN: Final[str] = (
    "arn:aws:kms:af-south-1:121014832643:key/"
    "69b47da5-e40b-41c9-9dc0-f55bd08465c0"
)
ISSUER_FINGERPRINT: Final[str] = (
    "c78719dadf8025889bd200ebbf8c92f714f91a16008bb11d4f769bc5d11ba7a2"
)
RECOVERY_FINGERPRINT: Final[str] = (
    "dfb77c4d7e64356f3a6c9650ddf31193bc9593b3aabfa92160e26a403adc653e"
)
VERSION: Final[str] = "v1.0.0-AUTHENTICATED-ROOT-PAIR-APPLY"


class RootPairApplyError(RuntimeError):
    """Authenticated, exact-evidence root-apply denial. No partial grant."""


@dataclass(frozen=True, slots=True)
class RootPairApplyReceipt:
    """Two independently verified persisted records, never an IAM assignment."""

    issuer: TrustRootRecord
    recovery: TrustRootRecord


def _preflight(
    *,
    appointment: SignedCompanyAppointment,
    officer_pins: Mapping[str, bytes],
    revoked_officers: frozenset[str],
    issuer_decision: SignedEnrollmentDecision,
    recovery_decision: SignedEnrollmentDecision,
) -> tuple[SignedGovernanceEnrollmentVerifier, SignedGovernanceEnrollmentVerifier]:
    """Verify both exact root decisions and company officer custody before write."""
    company_store = SignedCompanyAppointmentStore(
        appointment=appointment,
        trusted_officer_public_keys=officer_pins,
        revoked_officers=revoked_officers,
    )
    authority = FirstPartyGovernanceAnchorAuthority(store=company_store)
    issuer = issuer_decision.request
    recovery = recovery_decision.request
    if (
        issuer.authority_scope != ROOT_SCOPE
        or recovery.authority_scope != RECOVERY_SCOPE
        or issuer.key_id != ISSUER_KMS_ARN
        or recovery.key_id != RECOVERY_KMS_ARN
        or issuer.fingerprint != ISSUER_FINGERPRINT
        or recovery.fingerprint != RECOVERY_FINGERPRINT
        or issuer.trust_root_reference == recovery.trust_root_reference
        or issuer.key_id == recovery.key_id
        or issuer.issuer_identity == recovery.issuer_identity
        or issuer.governance_decision_reference == recovery.governance_decision_reference
        or issuer.required_approvals != 2
        or len(issuer.approver_subjects) != 2
        or recovery.required_approvals != 1
        or len(recovery.approver_subjects) != 1
        or recovery.governance_decision_reference != SOLO_FOUNDER_RECOVERY_DECISION
        or recovery.governance_decision_fingerprint != SOLO_FOUNDER_MANDATE_SHA256
        or any(
            not request.trust_root_reference.startswith(SOLO_FOUNDER_TENANT + ":")
            or request.jurisdiction != "ZA"
            for request in (issuer, recovery)
        )
    ):
        raise RootPairApplyError("ISSUE_300_ROOT_PAIR_SCOPE_DENIED")
    verifier_a = SignedGovernanceEnrollmentVerifier(
        decision=issuer_decision, authority=authority,
    )
    verifier_b = SignedGovernanceEnrollmentVerifier(
        decision=recovery_decision, authority=authority,
    )
    # Both domain-separated proofs must be valid before the first Mongo write.
    verifier_a.verify(issuer)
    verifier_b.verify(recovery)
    return verifier_a, verifier_b


def apply_verified_root_pair(
    *,
    database: Any,
    authenticated: TenantAuthorizationContext,
    appointment: SignedCompanyAppointment,
    officer_pins: Mapping[str, bytes],
    revoked_officers: frozenset[str],
    issuer_decision: SignedEnrollmentDecision,
    recovery_decision: SignedEnrollmentDecision,
) -> RootPairApplyReceipt:
    """Apply approved root pair atomically under a current Founder MFA session.

    This function never creates a signer or governance decision and does NOT
    grant TENANT_OWNER. Caller must separately execute the existing protected
    FounderOwnerRecoveryTransaction after obtaining signed ownership claims.
    """
    FounderOwnerRecoveryTransaction.validate_actor(authenticated)
    if (
        database is None
        or getattr(database, "name", None) != "wilsy"
        or not callable(getattr(getattr(database, "client", None), "start_session", None))
    ):
        raise RootPairApplyError("ISSUE_300_CANONICAL_TRANSACTIONAL_DATABASE_REQUIRED")
    verifier_a, verifier_b = _preflight(
        appointment=appointment, officer_pins=officer_pins,
        revoked_officers=revoked_officers,
        issuer_decision=issuer_decision, recovery_decision=recovery_decision,
    )
    issuer_registry = GovernedTrustRootRegistry(database, verifier_a)
    recovery_registry = GovernedTrustRootRegistry(database, verifier_b)
    # Index provisioning is outside transactions, as required by Mongo.
    issuer_registry.ensure_indexes()
    current_sessions = _session_authority(database)
    identity = authenticated.identity
    with database.client.start_session() as session:
        with session.start_transaction(
            read_concern=ReadConcern("snapshot"),
            write_concern=WriteConcern(w="majority", j=True),
            read_preference=ReadPreference.PRIMARY,
        ):
            if current_sessions.is_session_current(
                principal_id=identity.identity_id,
                tenant_id=SOLO_FOUNDER_TENANT,
                session_reference=cast(str, identity.session_reference),
                session=session,
                expected_business_role="tenant_owner",
                expected_workspace_id="WILSY_HEADQUARTERS",
                expected_membership_revision=identity.membership_revision,
                expected_capacity_revision=identity.capacity_revision,
            ) is not True:
                raise RootPairApplyError("ISSUE_300_FOUNDER_MFA_SESSION_NOT_CURRENT")
            # Revalidate currentness within the same bounded transaction.
            issuer_record = issuer_registry.enroll(
                issuer_decision.request, session=session,
            )
            recovery_record = recovery_registry.enroll(
                recovery_decision.request, session=session,
            )
    return RootPairApplyReceipt(issuer=issuer_record, recovery=recovery_record)


__all__ = [
    "VERSION", "ISSUER_KMS_ARN", "RECOVERY_KMS_ARN",
    "RootPairApplyError", "RootPairApplyReceipt", "apply_verified_root_pair",
]

# ARTIFACT: tools/eos/auth/tenant_ownership_root_pair_apply.py
# VERSION: v1.0.0-AUTHENTICATED-ROOT-PAIR-APPLY
# AUTHORITY BOUNDARY: Current MFA + two real officer and root signatures.
# TENANT POSTURE: Single canonical WILSY recovery case, no arbitrary IAM grant.
# FAIL-CLOSED POSTURE: Missing signatures/session aborts both-root transaction.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
