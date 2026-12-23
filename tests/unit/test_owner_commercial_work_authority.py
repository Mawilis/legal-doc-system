"""TITLE: WILSY OS Owner Commercial Work Authority Certificate.
VERSION: v1.8.0-POS-PROCUREMENT-OWNER-STATIC-GRANT-CERT
AUTHORITY: Disposable unit evidence for existing EOS permission and eligibility contracts.
EPITOME: Certifies CRM work permissions remain exact tenant permissions and
         distinguishes possession from business-role eligibility.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_owner_commercial_work_authority.py
COLLABORATION / OWNERSHIP: Permission namespace, roles, tenant authorization, and Owner CRM routes.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.8.0-POS-PROCUREMENT-OWNER-STATIC-GRANT-CERT asserts the four exact POS inventory and procurement permissions appended to the owner role while retaining separate POS operator and maker-checker boundaries.
CHANGELOG: v1.7.0-CUSTOMER-SUCCESS-OWNER-STATIC-GRANT-CERT certifies four independent Customer Success source case grants appended to TENANT_OWNER while preserving exact legacy CRM and financial-authority denials.
HISTORICAL CHANGELOG: v1.6.0-P0-MODULE-DELEGATION-NARROW-ROLE-CERT retained previous source ownership and independent authorization contracts.
HISTORICAL CHANGELOG: v1.3.0-HR16-CANONICAL-OWNER-POSSESSION-RECONCILIATION certifies canonical
           work-update permission, least-eligible business capacities, exact
           owner/admin static possession and auditor/specialist denial.
CHANGELOG: v1.3.0-HR16-CANONICAL-OWNER-POSSESSION-RECONCILIATION certifies exact four additional independently gated Founder headcount and CIPC custody permissions alongside unchanged CRM/Commercial nonpossessory grants. No business eligibility, assignment, payroll or signing authority is added.
CHANGELOG: v1.1.0-CURRENT-TENANT-OWNER-PERMISSION-SET aligns the exact
           TENANT_OWNER possession fixture with the independently certified
           platform-employer signing permission; CRM assertions remain unchanged.
           v1.0.0-OWNER-COMMERCIAL-WORK-AUTHORITY certifies exact CRM work grants.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No credentials, tenant records, or external authority are used.
TENANT BOUNDARY: Permission metadata remains tenant scoped; no cross-tenant permission is introduced.
AUTHORITY BOUNDARY: Static possession and business eligibility are separate from runtime authorization.
FINANCIAL AUTHORITY BOUNDARY: No financial execution permission is added or exercised.
"""
import pytest

from tools.eos.auth.permission_namespace import PermissionDisposition, permission_metadata
from tools.eos.auth.roles import ROLE_PERMISSIONS_MAP, get_roles_granting_permission
from tools.eos.auth.tenant_authority_policy import (
    DENY, ELIGIBLE, OPERATIONS, permission_for_business_role_operation,
    tenant_role_operation_eligibility,
)
from tools.eos.auth.tenant_authorization import _BINDINGS

CASES = (
    ("crm_work_item_read", "crm:work_item:read"),
    ("crm_work_item_create", "crm:work_item:create"),
    ("crm_work_item_update", "crm:work_item:update"),
    ("crm_work_item_complete", "crm:work_item:complete"),
)


@pytest.mark.parametrize(("operation", "permission"), CASES)
def test_owner_work_item_operation_is_exact_canonical_tenant_permission(operation, permission):
    assert operation in OPERATIONS
    assert permission_for_business_role_operation(operation) == permission
    assert _BINDINGS[operation] == permission
    metadata = permission_metadata(permission)
    assert metadata.disposition is PermissionDisposition.CANONICAL
    assert metadata.namespace == "TENANT"
    assert metadata.scope_kind == "TENANT"
    assert metadata.tenant_membership_required is True
    assert metadata.cross_tenant_capable is False
    assert metadata.financial_execution_capable is False
    assert metadata.authorizes_by_itself is False


@pytest.mark.parametrize("operation", [case[0] for case in CASES])
def test_owner_admin_manager_are_eligible_but_specialized_roles_are_not(operation):
    for role in ("tenant_owner", "tenant_admin", "tenant_manager"):
        assert tenant_role_operation_eligibility(role, operation) == ELIGIBLE
    for role in (
        "tenant_auditor", "tenant_legal_partner", "tenant_legal_attorney",
        "tenant_legal_paralegal", "tenant_legal_secretary", "tenant_legal_finance",
        "tenant_sheriff", "tenant_deputy", "tenant_legal_client",
    ):
        expected = ELIGIBLE if role == "tenant_auditor" and operation == "crm_work_item_read" else DENY
        assert tenant_role_operation_eligibility(role, operation) == expected


def test_static_role_grants_are_narrow_and_nonpossessory():
    assert ROLE_PERMISSIONS_MAP["TENANT_OWNER"] == [
        "subscription:read",
        "crm:work_item:read",
        "crm:work_item:create",
        "crm:work_item:update",
        "crm:work_item:complete",
        "operations:work_item:read",
        "operations:work_item:create",
        "operations:work_item:complete",
        "intelligence:work_item:read",
        "intelligence:work_item:create",
        "intelligence:work_item:complete",
        "hr:offer_budget:prepare",
        "platform_employer:headcount_requisition:read",
        "platform_employer:headcount_requisition:decide",
        "platform_employer:hiring_offer:sign",
        "platform_employer:corporate_evidence:read",
        "platform_employer:corporate_evidence:upload",
        "operations:work_item:assign",
        "operations:work_item:reassign",
        "operations:work_item:revoke",
        "intelligence:work_item:assign",
        "intelligence:work_item:reassign",
        "intelligence:work_item:revoke",
        "crm:work_item:reassign",
        "tenant:commercial_agreement:read",
        "tenant:commercial_agreement:draft:create",
        "tenant:commercial_agreement:execute",
        "tenant:commercial_agreement:activate",
        "pos:location_assignment:manage",
        "pos:sale:read",
        "pos:sale:create",
        "pos:tender:create",
        "pos:cash:record",
        "pos:return:create",
        "pos:refund:create",
        "pos:payment:authorize",
        "pos:inventory:read",
        "pos:procurement:purchase_order:create",
        "pos:procurement:purchase_order:approve",
        "pos:procurement:goods_receipt:post",
        "security:institutional_signer:enroll",
        "security:institutional_signer:approve",
        "security:institutional_signer:revoke",
        "hr:hiring_offer:sign",
        "customer_success:case:read",
        "customer_success:case:create",
        "customer_success:case:transition",
        "customer_success:case:assign",
    ]
    assert get_roles_granting_permission("crm:work_item:read") == ("AUDITOR", "ENTERPRISE_ADMIN", "TENANT_OWNER")
    assert get_roles_granting_permission("crm:work_item:create") == ("ENTERPRISE_ADMIN", "TENANT_OWNER")
    assert get_roles_granting_permission("crm:work_item:update") == ("ENTERPRISE_ADMIN", "TENANT_OWNER")
    assert get_roles_granting_permission("crm:work_item:complete") == ("ENTERPRISE_ADMIN", "TENANT_OWNER")
    assert get_roles_granting_permission("crm:work_item:reassign") == ("ENTERPRISE_ADMIN", "TENANT_OWNER")
    for module in ("operations", "intelligence"):
        for action in ("assign", "reassign", "revoke"):
            assert get_roles_granting_permission(f"{module}:work_item:{action}") == ("ENTERPRISE_ADMIN", "TENANT_OWNER")
    for role, grants in ROLE_PERMISSIONS_MAP.items():
        if role not in {"AUDITOR", "ENTERPRISE_ADMIN", "TENANT_OWNER"}:
            assert not any(permission in grants for _, permission in CASES)
            assert "crm:work_item:reassign" not in grants
            assert not any(f"{module}:work_item:{action}" in grants
                           for module in ("operations", "intelligence")
                           for action in ("assign", "reassign", "revoke"))


# ARTIFACT: tests/unit/test_owner_commercial_work_authority.py
# VERSION: v1.7.0-CUSTOMER-SUCCESS-OWNER-STATIC-GRANT-CERT
# AUTHORITY BOUNDARY: Test evidence only; runtime authorization remains EOS-owned.
# TENANT POSTURE: Canonical tenant permissions require active runtime scope.
# FAIL-CLOSED POSTURE: Specialized roles retain no CRM work-item grants.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
