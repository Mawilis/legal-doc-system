"""TITLE: WILSY OS Customer Success Independent IAM Policy Certification
VERSION: v1.0.0-CUSTOMER-CASE-IAM-CERT
AUTHORITY: Canonical EOS role/permission/tenant-capacity model (synthetic tests).
EPITOME: Prevent CRM permission crossover, worker self-assignment and privileged scope inheritance.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_customer_success_iam_policy.py
COLLABORATION / OWNERSHIP: Customer Success router authorization, roles, permission vocabulary and business capacity.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.0.0-CUSTOMER-CASE-IAM-CERT asserts separate case permissions and deny-by-default business eligibility.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No real user identifiers.
TENANT BOUNDARY: Static eligibility alone never grants tenant membership.
AUTHORITY BOUNDARY: No principal IAM mutation or role assignment.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import pytest

from tools.eos.auth.roles import ROLE_PERMISSIONS_MAP
from tools.eos.auth.tenant_authority_policy import (
    tenant_role_operation_eligibility, permission_for_business_role_operation,
    ELIGIBLE, DENY,
)
from tools.eos.auth.permission_namespace import permission_metadata

CS_PERMISSIONS = (
    "customer_success:case:read",
    "customer_success:case:create",
    "customer_success:case:transition",
    "customer_success:case:assign",
)
OPS = (
    "customer_success_case_read",
    "customer_success_case_create",
    "customer_success_case_transition",
    "customer_success_case_assign",
)


def test_source_vocabulary_is_canonical_and_distinct_from_crm() -> None:
    """Every CS operation has own exact permission; no inherited CRM command."""
    for operation, permission in zip(OPS, CS_PERMISSIONS):
        assert permission_for_business_role_operation(operation) == permission
        assert permission_metadata(permission) is not None
        assert permission != permission.replace("customer_success:", "crm:")


def test_customer_success_roles_require_separate_possession() -> None:
    """Agent cannot reassign, supervisor needs its own explicit static role."""
    agent = ROLE_PERMISSIONS_MAP["CUSTOMER_SUCCESS_AGENT"]
    supervisor = ROLE_PERMISSIONS_MAP["CUSTOMER_SUCCESS_SUPERVISOR"]
    assert set(agent) == set(CS_PERMISSIONS[:3])
    assert set(supervisor) == set(CS_PERMISSIONS)
    assert "customer_success:case:assign" not in agent
    assert not any(permission.startswith("crm:") for permission in supervisor)


@pytest.mark.parametrize("role,operation,expected", [
    ("tenant_owner", "customer_success_case_read", ELIGIBLE),
    ("tenant_admin", "customer_success_case_assign", ELIGIBLE),
    ("tenant_manager", "customer_success_case_transition", ELIGIBLE),
    ("tenant_manager", "customer_success_case_assign", DENY),
    ("tenant_auditor", "customer_success_case_read", DENY),
    ("tenant_legal_partner", "customer_success_case_read", DENY),
    ("tenant_owner", "customer_success_case_delete", DENY),
    ("not-a-role", "customer_success_case_create", DENY),
])
def test_business_role_matrix_is_separate_from_granted_iam(
    role: str, operation: str, expected: str,
) -> None:
    """Current membership and role assignment remain necessary conjuncts."""
    assert tenant_role_operation_eligibility(role, operation) == expected


# ARTIFACT: tests/unit/test_customer_success_iam_policy.py
# VERSION: v1.0.0-CUSTOMER-CASE-IAM-CERT
# AUTHORITY BOUNDARY: Static policy only, not authorization success.
# TENANT POSTURE: Unknown legal/auditor roles denied by eligibility.
# FAIL-CLOSED POSTURE: No CRM permission crossover.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
