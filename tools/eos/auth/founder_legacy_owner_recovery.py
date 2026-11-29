"""WILSY legacy Founder Owner IAM repair under independently verified recovery.

TITLE: WILSY EOS Founder Legacy Owner Authorization Reconciliation
VERSION: v1.0.0-VERIFIED-FOUNDER-OWNER-HISTORYLESS-RECOVERY
AUTHORITY: Canonical Issue #300 independent ownership lifecycle, current identity,
membership, business capacity and role-assignment repositories.
EPITOME: In one caller-owned Mongo transaction establish independently verified
legacy ownership evidence and issue the missing TENANT_OWNER role only to the
same active canonical Founder principal with existing administrative assignment.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/founder_legacy_owner_recovery.py
COLLABORATION / OWNERSHIP: WILSY Core Engineering
CERTIFICATION / UPDATE DATE: 2026-11-29
CHANGELOG: v1.0.0-VERIFIED-FOUNDER-OWNER-HISTORYLESS-RECOVERY adds a one-time, transaction-bound repair for the historical
WILSY tenant lacking an ownership ledger; neither Founder designation, uploaded
CIPC files, an administrator session nor environment flags are ownership proof.
COMPLIANCE: POPIA section 19; GDPR Article 32; ISO 27001.
SECURITY / PRIVACY POSTURE: No raw corporate, identity or signing documents persisted.
TENANT BOUNDARY: Fixed historical WILSY tenant; no paying tenant bootstrap.
AUTHORITY BOUNDARY: No issuer, trust root, verifier, revocation, authentication
or transaction authority created here. The independent lifecycle must admit.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Final

from tools.eos.auth.principal_authority_repository import PrincipalAuthorityRepository
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_membership import TenantMembershipStatus
from tools.eos.auth.tenant_membership_repository import TenantMembershipRepository
from tools.eos.auth.tenant_business_role import TenantBusinessRoleStatus
from tools.eos.auth.tenant_business_role_repository import TenantBusinessRoleRepository
from tools.eos.auth.role_assignment import RoleAssignmentAuthority, RoleAssignmentStatus
from tools.eos.auth.role_assignment_repository import (
    RoleAssignmentRepository, RoleAssignmentNotFoundError,
)
from tools.eos.auth.tenant_ownership_lifecycle_command import TenantOwnershipLifecycleCommand
from tools.eos.auth.tenant_ownership_verifier import (
    TenantOwnershipVerificationRequest, TenantOwnershipOperation,
    VerifiedTenantOwnershipEvidence,
)

VERSION: Final[str] = "v1.0.0-VERIFIED-FOUNDER-OWNER-HISTORYLESS-RECOVERY"
TENANT: Final[str] = "WILSYTENANT-4CD2FZ4O"


class FounderOwnerRecoveryError(RuntimeError):
    """Stable, PII-free denial for the exact owner-reconciliation boundary."""


@dataclass(frozen=True, slots=True)
class FounderOwnerRecoveryResult:
    tenant_id: str
    principal_id: str
    ownership_revision: int
    ownership_evidence_id: str
    role_id: str
    role_revision: int


class FounderLegacyOwnerRecovery:
    """One-shot, independently authorized repair; caller commits or aborts."""

    def __init__(self, *, database: Any, lifecycle: TenantOwnershipLifecycleCommand) -> None:
        if database is None or not isinstance(lifecycle, TenantOwnershipLifecycleCommand):
            raise FounderOwnerRecoveryError("RECOVERY_DEPENDENCY_REQUIRED")
        self._db = database
        self._lifecycle = lifecycle

    @staticmethod
    def _active(session: Any) -> None:
        marker = getattr(session, "in_transaction", None) if session is not None else None
        try:
            active = marker() if callable(marker) else marker
        except (AttributeError, TypeError) as error:
            raise FounderOwnerRecoveryError("ACTIVE_TRANSACTION_REQUIRED") from error
        if active is not True:
            raise FounderOwnerRecoveryError("ACTIVE_TRANSACTION_REQUIRED")

    def execute(
        self, *, request: TenantOwnershipVerificationRequest,
        evidence: VerifiedTenantOwnershipEvidence,
        authenticated_principal_id: str,
        command_id: str,
        session: Any,
    ) -> FounderOwnerRecoveryResult:
        """Recheck existing Founder admission and atomic ownership + IAM write.

        The verifier must be composed from independent approved issuer/recovery
        roots. No caller Boolean, PDF, designation or role substitutes for it.
        """
        self._active(session)
        if (
            type(request) is not TenantOwnershipVerificationRequest
            or request.tenant_id != TENANT
            or request.operation is not TenantOwnershipOperation.GOVERNED_RECOVERY
            or not isinstance(authenticated_principal_id, str)
            or not authenticated_principal_id
            or request.principal_id != authenticated_principal_id
        ):
            raise FounderOwnerRecoveryError("FOUNDER_RECOVERY_SCOPE_DENIED")
        if type(evidence) is not VerifiedTenantOwnershipEvidence or evidence.request != request:
            raise FounderOwnerRecoveryError("INDEPENDENT_VERIFIED_RECOVERY_REQUIRED")
        principal = authenticated_principal_id
        current_principal = PrincipalAuthorityRepository.resolve(
            principal, self._db["principal_authorities"], session=session
        )
        membership = TenantMembershipRepository.resolve(
            principal, TENANT, self._db["tenant_memberships"], session=session
        )
        capacity = TenantBusinessRoleRepository.resolve_business_role(
            principal, TENANT, "tenant_owner", self._db["tenant_business_roles"],
            session=session,
        )
        admin = RoleAssignmentRepository.resolve(
            principal, TENANT, "ENTERPRISE_ADMIN", self._db["role_assignments"],
            session=session,
        )
        if not (
            current_principal.status is PrincipalStatus.ACTIVE
            and membership.status is TenantMembershipStatus.ACTIVE
            and capacity.status is TenantBusinessRoleStatus.ACTIVE
            and admin.status is RoleAssignmentStatus.ACTIVE
        ):
            raise FounderOwnerRecoveryError("FOUNDER_CURRENT_AUTHORITY_DENIED")
        records = list(self._db["institutional_principal_designations"].find(
            {"tenant_id": TENANT, "designation": "Founder"},
            {"_id": 0, "principal_id": 1, "state": 1,
             "business_role": 1, "grants_permissions": 1},
            session=session,
        ).limit(2))
        if len(records) != 1 or not (
            records[0].get("principal_id") == principal
            and records[0].get("state") == "ACTIVE"
            and records[0].get("business_role") == "tenant_owner"
            and records[0].get("grants_permissions") is False
        ):
            raise FounderOwnerRecoveryError("FOUNDER_DESIGNATION_NOT_UNIQUE_CURRENT")
        try:
            RoleAssignmentRepository.resolve(
                principal, TENANT, "TENANT_OWNER", self._db["role_assignments"],
                session=session,
            )
        except RoleAssignmentNotFoundError:
            pass
        else:
            raise FounderOwnerRecoveryError("FOUNDER_OWNER_IAM_ALREADY_EXISTS")
        # Both independently verified recovery event and Owner IAM insert share
        # the SAME caller-owned Mongo transaction. No internal commit/retry.
        event = self._lifecycle.execute(
            request=request, evidence=evidence, actor_principal_id=principal,
            command_id=command_id, expected_revision=0, session=session,
        )
        if not (
            event.tenant_id == TENANT
            and event.principal_id == principal
            and event.operation is TenantOwnershipOperation.GOVERNED_RECOVERY
            and event.revision == 1
            and event.recovery_independent_of_current_owner is True
        ):
            raise FounderOwnerRecoveryError("RECOVERY_EVIDENCE_SCOPE_MISMATCH")
        owner = RoleAssignmentAuthority(
            principal, TENANT, "TENANT_OWNER", RoleAssignmentStatus.ACTIVE, 0
        )
        RoleAssignmentRepository.insert(
            owner, self._db["role_assignments"], session=session
        )
        if RoleAssignmentRepository.resolve(
            principal, TENANT, "TENANT_OWNER", self._db["role_assignments"],
            session=session,
        ) != owner:
            raise FounderOwnerRecoveryError("OWNER_ROLE_READBACK_FAILED")
        return FounderOwnerRecoveryResult(
            TENANT, principal, event.revision, event.evidence_id,
            owner.role_id, owner.revision,
        )


__all__ = [
    "VERSION", "TENANT", "FounderOwnerRecoveryError",
    "FounderOwnerRecoveryResult", "FounderLegacyOwnerRecovery",
]

# ARTIFACT: tools/eos/auth/founder_legacy_owner_recovery.py
# VERSION: v1.0.0-VERIFIED-FOUNDER-OWNER-HISTORYLESS-RECOVERY
# AUTHORITY BOUNDARY: independently signed ownership recovery only; no self-issuance
# TENANT POSTURE: exact canonical WILSY tenant and active same-principal Founder
# FAIL-CLOSED POSTURE: issuer/outage, missing proof, identity, capacity, role, transaction deny
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
# END OF WILSY OS SOVEREIGN ARTIFACT
