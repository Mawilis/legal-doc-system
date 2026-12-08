"""TITLE: WILSY OS Customer Success Source HTTP Mount Certification
VERSION: v1.0.0-CUSTOMER-CASE-HTTP-MOUNT-CERT
AUTHORITY: EOS source transport static contract, not authentication execution.
EPITOME: Ensure canonical EOS host has one case router and distinct role/tenant command gates.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_customer_success_case_http_mount.py
COLLABORATION / OWNERSHIP: Customer Success router, EOS canonical server, GitHub CI gate.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.0.0-CUSTOMER-CASE-HTTP-MOUNT-CERT guards exact source mount, protected commands and no legacy CS API.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Static source only; no customer records or identity.
TENANT BOUNDARY: Browser tenant and actor are not accepted in case commands.
AUTHORITY BOUNDARY: Static source checks do not replace in-process authenticated admission.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CASE_ROUTER = ROOT / "tools/eos/api/customer_success_case_router.py"
SERVER = ROOT / "tools/eos/api/server.py"
MY_WORK = ROOT / "tools/eos/api/unified_my_work_router.py"


def test_case_router_is_mounted_exactly_once_from_canonical_eos() -> None:
    """The owner-backed source cannot remain an unmounted backend decoration."""
    server = SERVER.read_text(encoding="utf-8")
    assert server.count(
        'from .customer_success_case_router import router as customer_success_case_router'
    ) == 1
    assert server.count(
        'app.include_router(customer_success_case_router, prefix="/api")'
    ) == 1


def test_case_commands_have_distinct_permissions_and_no_authority_fields() -> None:
    """No caller-supplied actor/tenant or CRM permission substitutes for CS authority."""
    code = CASE_ROUTER.read_text(encoding="utf-8")
    assert 'prefix="/customer-success/cases"' in code
    for permission, operation in (
        ("read", "read"), ("create", "create"), ("transition", "transition"),
        ("assign", "assign"),
    ):
        assert (f'RequireTenantAuthorization("customer_success:case:{permission}", '
                f'"customer_success_case_{operation}")') in code
    assert "context.tenant_id, context.identity.identity_id" in code
    assert "recipient_principal_id" in code
    assert "require_current_customer_case_recipient(" in code
    assert "class CaseCreateRequest(BaseModel)" in code
    assert "model_config = ConfigDict(extra=\"forbid\")" in code
    assert "'/cs/tickets'" not in code


def test_my_work_is_independently_admitted_not_inferred_from_crm() -> None:
    """Customer tasks enter the aggregate only after their exact own permission."""
    code = MY_WORK.read_text(encoding="utf-8")
    assert '_CUSTOMER_SUCCESS_READ = OptionalTenantAuthorization(' in code
    assert '"customer_success:case:read", "customer_success_case_read"' in code
    assert 'if customer_success_context is not None:' in code
    assert '"CUSTOMER_SUCCESS",' in code
    assert 'customer_success=payloads["CUSTOMER_SUCCESS"]' in code


# ARTIFACT: tests/unit/test_customer_success_case_http_mount.py
# VERSION: v1.0.0-CUSTOMER-CASE-HTTP-MOUNT-CERT
# AUTHORITY BOUNDARY: Static mount only; live authenticated test independent.
# TENANT POSTURE: Exact actor and tenant binding asserted in source.
# FAIL-CLOSED POSTURE: Unmounted or unsafely authorized source fails.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
