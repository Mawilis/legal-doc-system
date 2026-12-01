"""TITLE: WILSY EOS interview panel current-authority preflight.
VERSION: v1.2.0-HR19-SCORER-ROLE-CURRENTNESS
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify each panel principal's current exact-tenant global principal,
    membership, business capacity, and independently held read-grant assignment.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_panel_authority.py
COLLABORATION / OWNERSHIP: Interview HTTP router within the same source Mongo
    transaction; canonical principal, membership, business-capacity and role
    assignment repositories remain read-only institutional authorities.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.2.0-HR19-SCORER-ROLE-CURRENTNESS admits only current HR Manager reviewers who actually hold the existing candidate-interview transition permission; HR Director remains independent checker, not implicitly a scorer.\nHISTORICAL CHANGELOG: v1.1.0-HR19-CAPACITY-GRANT-CONJUNCTION links compatible current capacity to the corresponding active granting role, refusing cross-capacity leakage.\nHISTORICAL CHANGELOG: v1.0.0-HR19-PANEL-IAM-ADMISSION adds exact tenant and source
    capacity/assignment validation for admitted HR reviewer assignments without
    inventing tenant_interviewer IAM grants or broadening current permissions.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No applicant PII, display identity, or authority
    record escapes; absent and foreign principals have identical denial.
TENANT BOUNDARY: Every membership/role/capacity read is scoped to exact tenant.
AUTHORITY BOUNDARY: Reader only; it does not assign any role, authenticate the
    eventual reviewing principal, or grant offer/selection permissions. The
    authenticated scheduling operator must independently pass the route's IAM.
FINANCIAL AUTHORITY BOUNDARY: No finance or payroll authority.
TRANSACTION BOUNDARY: Caller passes same candidate/session Mongo transaction.
"""
from __future__ import annotations

from typing import Any

from tools.eos.auth.principal_authority_repository import (
    COLLECTION as PRINCIPALS, PrincipalAuthorityRepository,
    PrincipalAuthorityNotFoundError, PrincipalAuthorityRepositoryError,
)
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_membership_repository import (
    COLLECTION as MEMBERSHIPS, TenantMembershipRepository,
    TenantMembershipNotFoundError, TenantMembershipRepositoryError,
)
from tools.eos.auth.tenant_membership import TenantMembershipStatus
from tools.eos.auth.tenant_business_role_repository import (
    COLLECTION as BUSINESS_ROLES, TenantBusinessRoleRepository,
    TenantBusinessRoleRepositoryError,
)
from tools.eos.auth.tenant_business_role import TenantBusinessRoleStatus
from tools.eos.auth.role_assignment_repository import (
    COLLECTION as ASSIGNMENTS, RoleAssignmentRepository,
    RoleAssignmentRepositoryError,
)
from tools.eos.auth.role_assignment import RoleAssignmentStatus
from tools.eos.auth.roles import get_roles_granting_permission

VERSION = "v1.2.0-HR19-SCORER-ROLE-CURRENTNESS"
_ROLE_CAPACITY = {
    "HR_MANAGER": frozenset({"tenant_hr_manager"}),
}
# Only currently defined static roles with an explicit candidate read grant
# may be considered. New interviewer role capabilities require separate IAM
# policy/capacity certification; the business role string alone is never enough.
_REVIEW_PERMISSION = "hr:hiring_candidate:read"
_EMPLOYER_REVIEW_PERMISSION = "platform_employer:hiring_candidate:read"


class InterviewPanelDenied(RuntimeError):
    """Non-enumerating current reviewer authority denial."""

    def __init__(self) -> None:
        """Suppress every distinction between absent, foreign and revoked."""
        super().__init__("INTERVIEW_PANEL_AUTHORITY_DENIED")


class InterviewPanelUnavailable(RuntimeError):
    """Current authority source unavailable or internally inconsistent."""

    def __init__(self) -> None:
        """Preserve an outage distinction without principal metadata."""
        super().__init__("INTERVIEW_PANEL_SOURCE_UNAVAILABLE")


def verify_interview_panel(
    *, database: Any, tenant_id: str, principal_ids: list[str],
    session: object, platform_employer: bool,
) -> tuple[str, ...]:
    """Validate active principals, membership, roles and exact grant possession.

    The caller MUST have passed the authenticated Scheduling IAM independently.
    A panel member is never an automatic candidate editor, checker, or offer
    approver. This check is a scheduled assignment preflight, not a delegation
    of another principal's login authority.
    """
    if (database is None or session is None
        or not isinstance(tenant_id, str) or not tenant_id or tenant_id != tenant_id.strip()
        or not isinstance(principal_ids, list) or not 1 <= len(principal_ids) <= 12
        or len(set(principal_ids)) != len(principal_ids)
        or any(not isinstance(p, str) or not p or p != p.strip() for p in principal_ids)):
        raise InterviewPanelDenied()
    granting = set(get_roles_granting_permission(
        _EMPLOYER_REVIEW_PERMISSION if platform_employer else _REVIEW_PERMISSION,
    ))
    if not granting:
        raise InterviewPanelUnavailable()
    try:
        for principal in principal_ids:
            authority = PrincipalAuthorityRepository.resolve(
                principal, collection=database[PRINCIPALS], session=session,
            )
            membership = TenantMembershipRepository.resolve(
                principal, tenant_id, collection=database[MEMBERSHIPS], session=session,
            )
            capacities = TenantBusinessRoleRepository.resolve_all(
                principal, tenant_id, collection=database[BUSINESS_ROLES], session=session,
            )
            assignments = RoleAssignmentRepository.list_assignments(
                principal, tenant_id, collection=database[ASSIGNMENTS], session=session,
            )
            if (authority.status is not PrincipalStatus.ACTIVE
                or membership.status is not TenantMembershipStatus.ACTIVE
                or not any(
                    a.status is RoleAssignmentStatus.ACTIVE
                    and a.role_id in granting
                    and any(
                        c.status is TenantBusinessRoleStatus.ACTIVE
                        and c.business_role in _ROLE_CAPACITY.get(a.role_id, frozenset())
                        for c in capacities
                    )
                    for a in assignments
                )):
                raise InterviewPanelDenied()
    except InterviewPanelDenied:
        raise
    except (PrincipalAuthorityNotFoundError, TenantMembershipNotFoundError):
        raise InterviewPanelDenied() from None
    except (PrincipalAuthorityRepositoryError, TenantMembershipRepositoryError,
            TenantBusinessRoleRepositoryError, RoleAssignmentRepositoryError,
            ValueError, TypeError, KeyError) as error:
        raise InterviewPanelUnavailable() from error
    return tuple(principal_ids)


# ARTIFACT: tools/eos/saas/hr/interview_panel_authority.py
# VERSION: v1.2.0-HR19-SCORER-ROLE-CURRENTNESS
# AUTHORITY BOUNDARY: Read-only current role/capacity/assignment preflight, no grants.
# TENANT POSTURE: Exact-tenant current source lookups and caller transaction.
# FAIL-CLOSED POSTURE: Missing/revoked/foreign reviewer denies without disclosure.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
