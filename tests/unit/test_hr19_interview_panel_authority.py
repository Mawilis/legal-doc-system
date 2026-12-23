"""TITLE: WILSY HR19 interview panel real-authority read tests.
VERSION: v1.0.0-HR19-PANEL-AUTHORITY-REGRESSION
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Reject foreign, revoked, missing and role-less panel principals;
    admit only explicit current exact-tenant membership/capacity/IAM grant.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_interview_panel_authority.py
COLLABORATION / OWNERSHIP: Canonical read-only panel authority admission.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR19-PANEL-AUTHORITY-REGRESSION exercises denial and
    allowed grant evidence without changing tenant role assignments.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic authority identities only.
TENANT BOUNDARY: Exactly scoped read assertions, no foreign fallback.
AUTHORITY BOUNDARY: Read-only admission test; no fake grants in production.
FINANCIAL AUTHORITY BOUNDARY: No financial decisions.
"""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from tools.eos.saas.hr import interview_panel_authority as policy

SESSION = object()


def _active(value):
    """Model a canonical persisted active authority value."""
    return SimpleNamespace(status=value)


def _allowed(monkeypatch, *, revoked=None):
    """Inject existing repository-authority read outcomes into exact tenant."""
    def principal(pid, *, collection, session):
        """Enforce exact source session and member."""
        assert pid == "reviewer-A" and session is SESSION
        return _active("INACTIVE" if revoked == "principal" else policy.PrincipalStatus.ACTIVE)

    def member(pid, tenant, *, collection, session):
        """Enforce exact tenant-scoped membership read."""
        assert pid == "reviewer-A" and tenant == "tenant-A" and session is SESSION
        return _active("INACTIVE" if revoked == "membership" else policy.TenantMembershipStatus.ACTIVE)

    def capacities(pid, tenant, *, collection, session):
        """Model one current canonical business-role fact."""
        assert pid == "reviewer-A" and tenant == "tenant-A"
        return (SimpleNamespace(status="REVOKED" if revoked == "capacity"
                                else policy.TenantBusinessRoleStatus.ACTIVE,
                                business_role="tenant_hr_manager"),)

    def assignments(pid, tenant, *, collection, session):
        """Model a separately assigned canonical read permission role."""
        assert pid == "reviewer-A" and tenant == "tenant-A"
        role = "SOME_UNAUTHORIZED_ROLE" if revoked == "assignment" else "HR_MANAGER"
        return (SimpleNamespace(status=policy.RoleAssignmentStatus.ACTIVE, role_id=role),)

    monkeypatch.setattr(policy.PrincipalAuthorityRepository, "resolve", principal)
    monkeypatch.setattr(policy.TenantMembershipRepository, "resolve", member)
    monkeypatch.setattr(policy.TenantBusinessRoleRepository, "resolve_all", capacities)
    monkeypatch.setattr(policy.RoleAssignmentRepository, "list_assignments", assignments)
    monkeypatch.setattr(policy, "get_roles_granting_permission", lambda permission: ("HR_MANAGER",))
    return {
        policy.PRINCIPALS: object(), policy.MEMBERSHIPS: object(),
        policy.BUSINESS_ROLES: object(), policy.ASSIGNMENTS: object(),
    }


def test_active_exact_tenant_reviewer_with_assignment_admitted(monkeypatch):
    """Complete independent source chain admits current assigned reviewer."""
    db = _allowed(monkeypatch)
    assert policy.verify_interview_panel(
        database=db, tenant_id="tenant-A", principal_ids=["reviewer-A"],
        session=SESSION, platform_employer=False,
    ) == ("reviewer-A",)


@pytest.mark.parametrize("revoked", ["principal", "membership", "capacity", "assignment"])
def test_revoked_or_missing_panel_authority_denies(monkeypatch, revoked):
    """One failed currentness conjunct must reject panel assignment."""
    db = _allowed(monkeypatch, revoked=revoked)
    with pytest.raises(policy.InterviewPanelDenied):
        policy.verify_interview_panel(
            database=db, tenant_id="tenant-A", principal_ids=["reviewer-A"],
            session=SESSION, platform_employer=False,
        )


def test_reviewer_capacity_is_derived_from_canonical_operation_policy():
    """No module-local role allowlist; only centrally eligible capacities pass."""
    assert policy._eligible_capacity_for_role(
        "HR_MANAGER", platform_employer=False,
    ) == "tenant_hr_manager"
    assert policy._eligible_capacity_for_role(
        "HR_DIRECTOR", platform_employer=False,
    ) is None
    assert policy._eligible_capacity_for_role(
        "HR_MANAGER", platform_employer=True,
    ) == "tenant_hr_manager"
    assert policy._eligible_capacity_for_role(
        "HR_DIRECTOR", platform_employer=True,
    ) is None
    assert policy._eligible_capacity_for_role(
        "UNREGISTERED_ROLE", platform_employer=False,
    ) is None


def test_invalid_scope_and_duplicate_principals_deny_without_read():
    """Untrusted duplicate or missing tenant cannot hit IAM stores."""
    for tenant, panel in (("", ["reviewer-A"]), ("tenant-A", ["reviewer-A", "reviewer-A"])):
        with pytest.raises(policy.InterviewPanelDenied):
            policy.verify_interview_panel(
                database={}, tenant_id=tenant, principal_ids=panel,
                session=SESSION, platform_employer=False,
            )


# ARTIFACT: tests/unit/test_hr19_interview_panel_authority.py
# VERSION: v1.0.0-HR19-PANEL-AUTHORITY-REGRESSION
# AUTHORITY BOUNDARY: Synthetic read-only authority source preflight only.
# TENANT POSTURE: Exact tenant membership/capacity/assignment.
# FAIL-CLOSED POSTURE: Revoked, absent and inconsistent sources denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
