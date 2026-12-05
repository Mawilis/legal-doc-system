"""TITLE: WILSY OS CRM Work Recipient Live Admission
VERSION: v1.0.0-P0-CRM-REASSIGN-RECIPIENT-CURRENTNESS
AUTHORITY: Canonical IAM and append-only workforce relationship readers only.
EPITOME: Validate an exact tenant recipient as current employed/contracted
worker with active membership, effective role capacity, exact CRM COMPLETE
static permission possession, and immutable relationship history.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/crm/service/owner_commercial_work_recipient_admission.py
COLLABORATION / OWNERSHIP: CRM source reassign command; existing sovereign
principal/membership/business role/role assignment/workforce history.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.0-P0-CRM-REASSIGN-RECIPIENT-CURRENTNESS composes the current
recipient from canonical repositories within the caller's transaction; no
new workforce or IAM authority is manufactured.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Denial codes never disclose recipient data.
TENANT BOUNDARY: All queries require exact tenant and principal identifiers.
AUTHORITY BOUNDARY: Proof is a prerequisite, not a permission grant or claim
that a worker possesses all sector-specific work authorizations.
TRANSACTION BOUNDARY: Reads use the caller's same Mongo snapshot transaction.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Final

from tools.eos.auth.principal_authority_repository import PrincipalAuthorityRepository
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_membership_repository import TenantMembershipRepository
from tools.eos.auth.tenant_membership import TenantMembershipStatus
from tools.eos.auth.tenant_business_role_repository import TenantBusinessRoleRepository
from tools.eos.auth.tenant_business_role import TenantBusinessRoleStatus
from tools.eos.auth.role_assignment_repository import RoleAssignmentRepository
from tools.eos.auth.role_assignment import RoleAssignmentStatus
from tools.eos.auth.roles import get_roles_granting_permission
from tools.eos.auth.tenant_authority_policy import ELIGIBLE, tenant_role_operation_eligibility
from tools.eos.workforce.registry.workforce_relationship_registry import (
    list_principal_relationships, list_history,
)
from tools.eos.workforce.domain.workforce_relationship_currentness import (
    derive_workforce_relationship_currentness,
)
from tools.eos.workforce.domain.workforce_relationship import WorkforceScopeKind

VERSION: Final[str] = "v1.0.0-P0-CRM-REASSIGN-RECIPIENT-CURRENTNESS"


class CRMRecipientAdmissionDenied(RuntimeError):
    """No worker identity or relationship existence details are exposed."""

    def __init__(self, code: str = "CRM_WORK_RECIPIENT_NOT_ADMITTED") -> None:
        self.code = code
        super().__init__(code)


def require_current_crm_recipient(
    *,
    tenant_id: str,
    recipient_principal_id: str,
    database: Any,
    session: Any,
    observed_at: datetime,
) -> None:
    """Recheck all current recipient sources without writing or granting.

    Read all current IAM and workforce histories within the same snapshot
    transaction that will perform source work CAS. The caller must separately
    possess CRM reassign permission and its business-role eligibility.
    """
    if any(
        not isinstance(v, str) or not v or v != v.strip()
        for v in (tenant_id, recipient_principal_id)
    ) or not isinstance(observed_at, datetime) or observed_at.tzinfo is None:
        raise CRMRecipientAdmissionDenied()
    now = observed_at.astimezone(timezone.utc)
    if database is None or session is None:
        raise CRMRecipientAdmissionDenied("CRM_WORK_RECIPIENT_SOURCE_UNAVAILABLE")
    try:
        principal = PrincipalAuthorityRepository.resolve(
            recipient_principal_id, database["principal_authorities"], session=session,
        )
        membership = TenantMembershipRepository.resolve(
            recipient_principal_id, tenant_id, database["tenant_memberships"], session=session,
        )
        if (principal.status is not PrincipalStatus.ACTIVE
                or membership.status is not TenantMembershipStatus.ACTIVE):
            raise CRMRecipientAdmissionDenied()
        capacities = TenantBusinessRoleRepository.resolve_all(
            recipient_principal_id, tenant_id, database["tenant_business_roles"],
            session=session,
        )
        eligible = tuple(
            capacity for capacity in capacities
            if (capacity.status is TenantBusinessRoleStatus.ACTIVE
                and capacity.effective_at.astimezone(timezone.utc) <= now
                and capacity.revoked_at is None
                and tenant_role_operation_eligibility(
                    capacity.business_role, "crm_work_item_complete",
                ) == ELIGIBLE)
        )
        if not eligible:
            raise CRMRecipientAdmissionDenied()
        assigned_roles = RoleAssignmentRepository.list_assignments(
            recipient_principal_id, tenant_id, database["role_assignments"], session=session,
        )
        complete_roles = frozenset(get_roles_granting_permission("crm:work_item:complete"))
        if not any(
            binding.status is RoleAssignmentStatus.ACTIVE
            and binding.role_id in complete_roles
            for binding in assigned_roles
        ):
            raise CRMRecipientAdmissionDenied()
        rows = list_principal_relationships(
            WorkforceScopeKind.TENANT.value, tenant_id, recipient_principal_id,
            collection=database["workforce_relationship_history"], session=session,
        )
        relation_ids = {value.relationship_id for value in rows}
        active = []
        for relation_id in relation_ids:
            history = list_history(
                WorkforceScopeKind.TENANT.value, tenant_id, relation_id,
                collection=database["workforce_relationship_history"], session=session,
            )
            current = derive_workforce_relationship_currentness(history, now)
            if current.is_active:
                active.append(current)
        if len(active) != 1:
            # An absent or ambiguous worker relationship never silently grants.
            raise CRMRecipientAdmissionDenied()
    except CRMRecipientAdmissionDenied:
        raise
    except Exception as error:
        raise CRMRecipientAdmissionDenied("CRM_WORK_RECIPIENT_SOURCE_UNAVAILABLE") from error


__all__ = ["VERSION", "CRMRecipientAdmissionDenied", "require_current_crm_recipient"]

# ARTIFACT: tools/eos/crm/service/owner_commercial_work_recipient_admission.py
# VERSION: v1.0.0-P0-CRM-REASSIGN-RECIPIENT-CURRENTNESS
# AUTHORITY BOUNDARY: Canonical currentness prerequisite only, never IAM.
# TENANT POSTURE: Exact tenant/principal/source history.
# FAIL-CLOSED POSTURE: Absent, ambiguous, inactive or unreadable recipient denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
