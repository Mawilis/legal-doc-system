"""POS procurement and inventory authority-separation certification.

TITLE: POS Procurement Authority Boundary Tests
VERSION: v1.0.1-POS-PROCUREMENT-AUTHORITY-TESTS
AUTHORITY: Test-only; tenant policy and authorization role maps own eligibility.
EPITOME: Proves cashier inventory read, procurement operator create/receive, and owner-only PO approval.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_pos_procurement_authority.py
COLLABORATION / OWNERSHIP: Tenant IAM, business-role policy, POS procurement service and route dependencies.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.1-POS-PROCUREMENT-AUTHORITY-TESTS certifies the final IAM role-map version alignment for cashier, procurement operator and independent owner checker eligibility. v1.0.0-POS-PROCUREMENT-AUTHORITY-TESTS proves the distinct business-role boundaries.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Static policy facts only; no role assignment or entitlement is created.
TENANT BOUNDARY: Eligibility remains conjunctive with exact active tenant membership and location assignment.
AUTHORITY BOUNDARY: Policy certification only; no runtime permission issuance or route execution.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
FAIL-CLOSED DECLARATION: Cashier cannot create/approve purchase orders or post goods receipts; procurement operator cannot approve.
"""
from tools.eos.auth.roles import ROLE_PERMISSIONS_MAP
from tools.eos.auth.tenant_authority_policy import (
    DENY,
    ELIGIBLE,
    OPERATIONS,
    tenant_role_operation_eligibility,
)


def test_pos_cashier_has_read_only_inventory_visibility():
    assert tenant_role_operation_eligibility("tenant_pos_operator", "pos_inventory_read") == ELIGIBLE
    assert tenant_role_operation_eligibility("tenant_pos_operator", "pos_procurement_order_create") == DENY
    assert tenant_role_operation_eligibility("tenant_pos_operator", "pos_procurement_order_approve") == DENY
    assert tenant_role_operation_eligibility("tenant_pos_operator", "pos_goods_receipt_post") == DENY


def test_pos_procurement_operator_can_create_and_receive_but_not_approve():
    assert tenant_role_operation_eligibility(
        "tenant_pos_procurement_operator", "pos_inventory_read"
    ) == ELIGIBLE
    assert tenant_role_operation_eligibility(
        "tenant_pos_procurement_operator", "pos_procurement_order_create"
    ) == ELIGIBLE
    assert tenant_role_operation_eligibility(
        "tenant_pos_procurement_operator", "pos_goods_receipt_post"
    ) == ELIGIBLE
    assert tenant_role_operation_eligibility(
        "tenant_pos_procurement_operator", "pos_procurement_order_approve"
    ) == DENY


def test_owner_checker_eligibility_remains_separate_and_conjunctive():
    assert tenant_role_operation_eligibility(
        "tenant_owner", "pos_procurement_order_approve"
    ) == ELIGIBLE
    assert tenant_role_operation_eligibility(
        "tenant_owner", "pos_goods_receipt_post"
    ) == ELIGIBLE


def test_authorization_role_pos_procurement_operator_has_no_approval_permission():
    permissions = ROLE_PERMISSIONS_MAP["POS_PROCUREMENT_OPERATOR"]
    assert "pos:procurement:purchase_order:create" in permissions
    assert "pos:procurement:goods_receipt:post" in permissions
    assert "pos:inventory:read" in permissions
    assert "pos:procurement:purchase_order:approve" not in permissions
    assert "pos:payment:authorize" not in permissions


# ARTIFACT: test_pos_procurement_authority.py
# VERSION: v1.0.1-POS-PROCUREMENT-AUTHORITY-TESTS
# AUTHORITY BOUNDARY: Static tenant-role and authorization-role eligibility tests only.
# TENANT POSTURE: Runtime active membership and location assignment remain mandatory.
# FAIL-CLOSED POSTURE: Cashier and procurement operator cannot self-approve purchase orders.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no financial execution permission is granted.
# END OF WILSY OS SOVEREIGN ARTIFACT
