"""TITLE: WILSY OS Customer Success Personal My Work Contract Certification
VERSION: v1.0.0-CUSTOMER-CASE-MY-WORK-CERT
AUTHORITY: EOS independently admitted source projection, never IAM grant.
EPITOME: Reject foreign/forged Customer Success task identities while preserving provenance and counts.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_customer_success_my_work_projection.py
COLLABORATION / OWNERSHIP: Customer case source and EOS unified My Work projection.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.0.0-CUSTOMER-CASE-MY-WORK-CERT covers exact-owner positive, foreign principal/tenant and forged task revisions.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque case IDs, no customer PII.
TENANT BOUNDARY: Each projected row remains exact-tenant and exact owner.
AUTHORITY BOUNDARY: Projection validates a previously admitted source; not permission issuance.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
import pytest

from tools.eos.workspaces.service.unified_my_work_projection import (
    UnifiedMyWorkProjectionError, build_unified_my_work,
)

TENANT = "TENANT-SYNTHETIC-CS"
PRINCIPAL = "PRINCIPAL-SYNTHETIC-CS"
NOW = datetime(2026, 12, 4, 10, 0, tzinfo=timezone.utc)
CASE_ID = "csc-" + ("a" * 48)


def _payload() -> dict:
    """Make one already-admitted case task source, never fictitious tenant IAM."""
    return {
        "tenant_id": TENANT,
        "principal_id": PRINCIPAL,
        "items": [{
            "tenant_id": TENANT,
            "work_item_id": CASE_ID,
            "title": "Customer Success case " + CASE_ID,
            "description": "Authorized source action",
            "owner_principal_id": PRINCIPAL,
            "revision": 2,
            "kind": "CUSTOMER_SUCCESS_CASE",
            "status": "IN_PROGRESS",
            "priority": "HIGH",
            "due_at": "2026-12-04T09:00:00+00:00",
            "updated_at": "2026-12-04T08:00:00+00:00",
        }],
    }


def _build(source: dict | None) -> dict:
    """Invoke the real deterministic My Work projector with no other source."""
    return build_unified_my_work(
        tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
        customer_success=source,
    )


def test_case_is_visible_only_as_source_owned_action() -> None:
    """A case is counted once, is overdue only by its stored deadline, and has no generic completion."""
    result = _build(_payload())
    assert result["summary"]["active_count"] == 1
    assert result["summary"]["overdue_count"] == 1
    assert result["summary"]["source_counts"] == {"CUSTOMER_SUCCESS": 1}
    work = result["items"][0]
    assert work["source_key"] == "CUSTOMER_SUCCESS:" + CASE_ID
    assert work["owner_principal_id"] == PRINCIPAL
    assert work["revision"] == 2
    assert work["completion_route"] is None
    assert work["action_authority"] == "SOURCE_SERVICE_ONLY"


def test_not_admitted_is_not_the_same_as_verified_empty() -> None:
    """Omitted source gets no pretend empty-source count."""
    assert _build(None)["summary"]["source_counts"] == {}
    assert _build({"tenant_id": TENANT, "items": []})["summary"]["source_counts"] == {
        "CUSTOMER_SUCCESS": 0,
    }


@pytest.mark.parametrize("field,value", [
    ("owner_principal_id", "PRINCIPAL-FOREIGN"),
    ("tenant_id", "TENANT-FOREIGN"),
    ("revision", 0),
    ("kind", "CRM_WORK_ITEM"),
    ("work_item_id", "not-an-eos-case"),
    ("status", "CLOSED"),
])
def test_forged_or_foreign_case_work_is_denied(field: str, value: object) -> None:
    """Wrong owner, tenant, revision, source identity or state all fail closed."""
    source = deepcopy(_payload())
    source["items"][0][field] = value
    with pytest.raises(UnifiedMyWorkProjectionError):
        _build(source)


def test_source_envelope_cannot_switch_tenants() -> None:
    """A source-level tenant mismatch is denied even with a valid inner case."""
    source = _payload()
    source["tenant_id"] = "TENANT-FOREIGN"
    with pytest.raises(UnifiedMyWorkProjectionError, match="SOURCE_TENANT_MISMATCH"):
        _build(source)


# ARTIFACT: tests/unit/test_customer_success_my_work_projection.py
# VERSION: v1.0.0-CUSTOMER-CASE-MY-WORK-CERT
# AUTHORITY BOUNDARY: Pure admitted projection, not live auth.
# TENANT POSTURE: Exact source tenant, case and principal validated.
# FAIL-CLOSED POSTURE: Missing source never implies zero; malformed source denies.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
