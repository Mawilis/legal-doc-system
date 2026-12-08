"""TITLE: WILSY OS Operations and Intelligence Assignment Recipient Admission
VERSION: v1.1.0-P0-EFFECTIVE-EMPLOYEE-POSITION-ADMISSION
AUTHORITY: Existing EOS principal, tenant, IAM and workforce history sources.
EPITOME: Fail-closed, module-specific eligibility for transferring operational
         work to an actually admitted current tenant worker.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/workspaces/service/tenant_module_work_recipient_admission.py
COLLABORATION / OWNERSHIP: Module assignment command service, canonical
         principal/role/relationship repositories and source-owned lineage.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.1.0-P0-EFFECTIVE-EMPLOYEE-POSITION-ADMISSION requires an independently bound and effective HR employee-position source before admitting EMPLOYEE recipients, preserving contractor admission scope.
HISTORICAL CHANGELOG: v1.0.0-P0-MODULE-RECIPIENT-LIVE-AUTHORITY composes exact-module
           current completion eligibility without any IAM grant or assignment.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No recipient personal data in denial messages.
TENANT BOUNDARY: Exact tenant and principal used in every source read.
AUTHORITY BOUNDARY: Recipient source admission is necessary but insufficient;
                    manager reassignment IAM and source CAS stay independent.
TRANSACTION BOUNDARY: Every read uses the command's caller-owned transaction.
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
from tools.eos.workforce.domain.workforce_relationship import WorkforceScopeKind, WorkforceRelationshipType
from tools.eos.workforce.service.employee_position_currentness_gate import (
    EmployeePositionCurrentnessDenied, require_effective_employee_position,
)

VERSION: Final[str] = "v1.1.0-P0-EFFECTIVE-EMPLOYEE-POSITION-ADMISSION"
_ALLOWED: Final[frozenset[str]] = frozenset({"operations", "intelligence"})


class ModuleRecipientAdmissionDenied(RuntimeError):
    """Fail-closed absent/invalid/cross-tenant worker without existence leakage."""

    def __init__(self, code: str = "MODULE_WORK_RECIPIENT_NOT_ADMITTED") -> None:
        self.code = code
        super().__init__(code)


def require_current_module_recipient(
    *, module: str, tenant_id: str, recipient_principal_id: str,
    database: Any, session: Any, observed_at: datetime,
) -> None:
    """Validate module-completion recipient IAM AND workforce at command time.

    No browser claim is trusted. The caller must independently authorize the
    manager's module reassignment permission and source task/revision before
    invoking this gate; neither eligibility nor static IAM grants delegation.
    """
    if (module not in _ALLOWED or
            any(not isinstance(v, str) or not v or v != v.strip()
                for v in (tenant_id, recipient_principal_id))
            or not isinstance(observed_at, datetime)
            or observed_at.tzinfo is None or observed_at.utcoffset() is None):
        raise ModuleRecipientAdmissionDenied()
    if database is None or session is None:
        raise ModuleRecipientAdmissionDenied("MODULE_WORK_RECIPIENT_SOURCE_UNAVAILABLE")
    now = observed_at.astimezone(timezone.utc)
    operation = f"{module}_work_item_complete"
    permission = f"{module}:work_item:complete"
    try:
        principal = PrincipalAuthorityRepository.resolve(
            recipient_principal_id, database["principal_authorities"], session=session,
        )
        membership = TenantMembershipRepository.resolve(
            recipient_principal_id, tenant_id, database["tenant_memberships"], session=session,
        )
        if (principal.status is not PrincipalStatus.ACTIVE
                or membership.status is not TenantMembershipStatus.ACTIVE):
            raise ModuleRecipientAdmissionDenied()
        capacities = TenantBusinessRoleRepository.resolve_all(
            recipient_principal_id, tenant_id, database["tenant_business_roles"],
            session=session,
        )
        if not any(
            capacity.status is TenantBusinessRoleStatus.ACTIVE
            and capacity.effective_at.astimezone(timezone.utc) <= now
            and capacity.revoked_at is None
            and tenant_role_operation_eligibility(capacity.business_role, operation) == ELIGIBLE
            for capacity in capacities
        ):
            raise ModuleRecipientAdmissionDenied()
        assigned_roles = RoleAssignmentRepository.list_assignments(
            recipient_principal_id, tenant_id, database["role_assignments"], session=session,
        )
        permitted_roles = frozenset(get_roles_granting_permission(permission))
        if not any(
            binding.status is RoleAssignmentStatus.ACTIVE
            and binding.role_id in permitted_roles
            for binding in assigned_roles
        ):
            raise ModuleRecipientAdmissionDenied()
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
            raise ModuleRecipientAdmissionDenied()
        # For EMPLOYEEs, current workforce standing alone is not evidence
        # of approved effective-dated position or principal-to-employee identity.
        # Contractors keep their separately governed nonemployee IAM/workforce
        # admission and do not receive a fabricated HR employee position.
        if active[0].relationship.relationship_type is WorkforceRelationshipType.EMPLOYEE:
            try:
                require_effective_employee_position(
                    tenant_id=tenant_id, principal_id=recipient_principal_id,
                    database=database, session=session, observed_at=now,
                )
            except EmployeePositionCurrentnessDenied as error:
                raise ModuleRecipientAdmissionDenied(
                    "MODULE_WORK_EMPLOYEE_POSITION_NOT_VERIFIED"
                ) from error
    except ModuleRecipientAdmissionDenied:
        raise
    except Exception as error:
        raise ModuleRecipientAdmissionDenied("MODULE_WORK_RECIPIENT_SOURCE_UNAVAILABLE") from error


__all__ = ["VERSION", "ModuleRecipientAdmissionDenied", "require_current_module_recipient"]

# ARTIFACT: tools/eos/workspaces/service/tenant_module_work_recipient_admission.py
# VERSION: v1.1.0-P0-EFFECTIVE-EMPLOYEE-POSITION-ADMISSION
# AUTHORITY BOUNDARY: Worker receipt is prerequisite, never a permission grant.
# TENANT POSTURE: Exact tenant/principal/operation, no existence disclosure.
# FAIL-CLOSED POSTURE: Absent, ambiguous, revoked or unreadable sources deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
