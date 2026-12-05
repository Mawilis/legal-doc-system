"""TITLE: WILSY OS Customer Success Effective Worker Recipient Admission
VERSION: v1.0.0-CUSTOMER-CASE-RECIPIENT-IAM
AUTHORITY: Canonical principal, tenant membership, business capacity and workforce sources.
EPITOME: Revalidate the actual destination worker before accepting a case transfer.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/customer_success/service/customer_case_recipient_admission.py
COLLABORATION / OWNERSHIP: Customer Case commands, current workforce and role-assignment services.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.0.0-CUSTOMER-CASE-RECIPIENT-IAM requires effective source workforce, CS IAM and position standing before transfer.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Errors never disclose another principal's existence.
TENANT BOUNDARY: Every source lookup uses exact tenant and principal.
AUTHORITY BOUNDARY: Recipient admission does not authorize the transferring actor or create an IAM grant.
TRANSACTION BOUNDARY: Caller provides same transaction used for source case CAS.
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
from tools.eos.workforce.domain.workforce_relationship import (
    WorkforceScopeKind, WorkforceRelationshipType,
)
from tools.eos.workforce.service.employee_position_currentness_gate import (
    EmployeePositionCurrentnessDenied, require_effective_employee_position,
)

VERSION: Final[str] = "v1.0.0-CUSTOMER-CASE-RECIPIENT-IAM"


class CustomerCaseRecipientDenied(RuntimeError):
    """Return a stable failure code without leaking recipient identity."""

    def __init__(self, code: str = "CUSTOMER_CASE_RECIPIENT_NOT_ADMITTED") -> None:
        """Never serialize source personal information into a denial."""
        self.code = code
        super().__init__(code)


def require_current_customer_case_recipient(
    *, tenant_id: str, recipient_principal_id: str,
    database: Any, session: Any, observed_at: datetime,
) -> None:
    """Verify current CS case-transition IAM and effective workforce in transaction.

    Caller must independently possess customer_success:case:assign and
    successfully compare-and-swap the original case and revision. This method
    does not approve the sender, mutate identity, or auto-admit a worker.
    """
    if (any(not isinstance(v, str) or not v or v != v.strip()
            for v in (tenant_id, recipient_principal_id))
            or not isinstance(observed_at, datetime)
            or observed_at.tzinfo is None or observed_at.utcoffset() is None):
        raise CustomerCaseRecipientDenied()
    if database is None or session is None:
        raise CustomerCaseRecipientDenied("CUSTOMER_CASE_RECIPIENT_SOURCE_UNAVAILABLE")
    now = observed_at.astimezone(timezone.utc)
    try:
        principal = PrincipalAuthorityRepository.resolve(
            recipient_principal_id, database["principal_authorities"], session=session,
        )
        membership = TenantMembershipRepository.resolve(
            recipient_principal_id, tenant_id, database["tenant_memberships"], session=session,
        )
        if (principal.status is not PrincipalStatus.ACTIVE
                or membership.status is not TenantMembershipStatus.ACTIVE):
            raise CustomerCaseRecipientDenied()
        capacities = TenantBusinessRoleRepository.resolve_all(
            recipient_principal_id, tenant_id, database["tenant_business_roles"],
            session=session,
        )
        if not any(
            capacity.status is TenantBusinessRoleStatus.ACTIVE
            and capacity.effective_at.astimezone(timezone.utc) <= now
            and capacity.revoked_at is None
            and tenant_role_operation_eligibility(
                capacity.business_role, "customer_success_case_transition",
            ) == ELIGIBLE
            for capacity in capacities
        ):
            raise CustomerCaseRecipientDenied()
        assigned_roles = RoleAssignmentRepository.list_assignments(
            recipient_principal_id, tenant_id, database["role_assignments"],
            session=session,
        )
        allowed = frozenset(get_roles_granting_permission("customer_success:case:transition"))
        if not any(
            binding.status is RoleAssignmentStatus.ACTIVE
            and binding.role_id in allowed
            for binding in assigned_roles
        ):
            raise CustomerCaseRecipientDenied()
        relations = list_principal_relationships(
            WorkforceScopeKind.TENANT.value, tenant_id, recipient_principal_id,
            collection=database["workforce_relationship_history"], session=session,
        )
        active = []
        for relationship_id in {record.relationship_id for record in relations}:
            history = list_history(
                WorkforceScopeKind.TENANT.value, tenant_id, relationship_id,
                collection=database["workforce_relationship_history"], session=session,
            )
            current = derive_workforce_relationship_currentness(history, now)
            if current.is_active:
                active.append(current)
        if len(active) != 1:
            raise CustomerCaseRecipientDenied()
        if active[0].relationship.relationship_type is WorkforceRelationshipType.EMPLOYEE:
            try:
                require_effective_employee_position(
                    tenant_id=tenant_id, principal_id=recipient_principal_id,
                    database=database, session=session, observed_at=now,
                )
            except EmployeePositionCurrentnessDenied as exc:
                raise CustomerCaseRecipientDenied(
                    "CUSTOMER_CASE_EMPLOYEE_POSITION_NOT_VERIFIED"
                ) from exc
    except CustomerCaseRecipientDenied:
        raise
    except Exception as exc:
        raise CustomerCaseRecipientDenied(
            "CUSTOMER_CASE_RECIPIENT_SOURCE_UNAVAILABLE"
        ) from exc


__all__ = [
    "VERSION", "CustomerCaseRecipientDenied", "require_current_customer_case_recipient",
]

# ARTIFACT: tools/eos/customer_success/service/customer_case_recipient_admission.py
# VERSION: v1.0.0-CUSTOMER-CASE-RECIPIENT-IAM
# AUTHORITY BOUNDARY: Necessary recipient gate only; no sender authorization.
# TENANT POSTURE: Exact tenant, principal and effective workforce currentness.
# FAIL-CLOSED POSTURE: Absent, revoked or ambiguous source denies transfer.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
