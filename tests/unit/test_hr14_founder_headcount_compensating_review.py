"""TITLE: WILSY OS HR14 Founder compensating headcount review regression.
VERSION: v1.0.0-FOUNDER-HEADCOUNT-COMPENSATING-DECISION-CERT
AUTHORITY: Python EOS headcount aggregate tests, no live IAM.
EPITOME: Verify immutable Founder decision basis and tenant-specific maker-checker preservation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr14_founder_headcount_compensating_review.py
COLLABORATION / OWNERSHIP: headcount_requisition domain, router and exact-tenant IAM admission.
CERTIFICATION / UPDATE DATE: 2026-11-29
CHANGELOG: v1.0.0-FOUNDER-HEADCOUNT-COMPENSATING-DECISION-CERT certifies compensating Founder aggregate evidence, canonical tenant only, substantive reason, ordinary legacy fingerprints and denial for all other tenants.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic principal identifiers and no financial, candidate, employee or credential records.
TENANT BOUNDARY: Canonical WILSY approval explicitly differs from paying tenant decisions.
AUTHORITY BOUNDARY: Domain guard only; router must independently verify current Owner IAM and explicit acknowledgement.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from datetime import datetime, timezone

import pytest

from tools.eos.saas.domain.headcount_requisition import (
    FOUNDER_DECISION_BASIS, HeadcountApproval, HeadcountRequisition,
    RequisitionError, RequisitionDecision,
)

NOW = datetime(2026, 11, 29, tzinfo=timezone.utc)
TENANT = "WILSYTENANT-4CD2FZ4O"


def submitted(tenant: str = TENANT) -> HeadcountRequisition:
    """Create a synthetic submitted request without fabricating IAM authority."""
    requisition = HeadcountRequisition(
        tenant_id=tenant, requisition_id="REQ-TEST",
        department_id="DEP-OPERATIONS", position_title="HR Director",
        employment_type="PERMANENT", work_location="South Africa",
        headcount=1, business_justification="Approved role scope requires review.",
        requested_by_principal_id="same-founder",
    )
    return requisition.submit(
        actor_principal_id="same-founder", submitted_at=NOW, expected_revision=1,
    )


def decision(actor: str, *, basis: str | None = None, reason: str = "Documented and confirmed need for the first People leader.") -> HeadcountApproval:
    """Build independently inspectable synthetic decision evidence."""
    return HeadcountApproval(
        decision_id="DECISION-FOUNDER-TEST", actor_principal_id=actor,
        decision=RequisitionDecision.APPROVE, reason=reason,
        decided_at=NOW, decision_basis=basis,
    )


def test_canonical_compensating_approval_persists_basis_and_fingerprint():
    """Same-principal Founder evidence has an explicit immutable decision basis."""
    value = submitted().decide(
        decision("same-founder", basis=FOUNDER_DECISION_BASIS), expected_revision=2,
    )
    assert value.status.value == "APPROVED"
    assert value.approval.decision_basis == FOUNDER_DECISION_BASIS
    assert value.to_dict()["approval"]["decision_basis"] == FOUNDER_DECISION_BASIS
    restored = HeadcountRequisition.from_dict(value.to_dict())
    assert restored.fingerprint == value.fingerprint
    assert restored.approval.actor_principal_id == "same-founder"
    assert restored.revision == 3


def test_same_principal_without_compensating_basis_is_still_denied():
    """Ordinary capacity changes never satisfy the independent-review rule."""
    with pytest.raises(RequisitionError, match="REQUISITION_MAKER_CHECKER_VIOLATION"):
        submitted().decide(decision("same-founder"), expected_revision=2)


def test_foreign_tenant_cannot_use_founder_basis():
    """A paying tenant cannot create compensating Founder decision evidence."""
    with pytest.raises(RequisitionError, match="REQUISITION_MAKER_CHECKER_VIOLATION"):
        submitted("PAYING-TENANT").decide(
            decision("same-founder", basis=FOUNDER_DECISION_BASIS), expected_revision=2,
        )


def test_short_founder_reason_is_denied():
    """Canonical Founder decisions require substantive acknowledgement evidence."""
    with pytest.raises(RequisitionError, match="REQUISITION_MAKER_CHECKER_VIOLATION"):
        submitted().decide(
            decision("same-founder", basis=FOUNDER_DECISION_BASIS, reason="Approved"),
            expected_revision=2,
        )


def test_independent_legacy_approval_retains_exact_persisted_shape():
    """Existing independent approvals retain their legacy digest and schema."""
    value = submitted().decide(decision("separate-reviewer"), expected_revision=2)
    record = value.to_dict()
    assert "decision_basis" not in record["approval"]
    assert HeadcountRequisition.from_dict(record).fingerprint == value.fingerprint


def test_founder_basis_cannot_be_reused_by_a_distinct_reviewer():
    """Compensating evidence never masquerades as an independent checker."""
    with pytest.raises(RequisitionError, match="REQUISITION_FOUNDER_BASIS_NOT_APPLICABLE"):
        submitted().decide(
            decision("separate-reviewer", basis=FOUNDER_DECISION_BASIS),
            expected_revision=2,
        )


def test_forged_basis_corrupts_requisition_fingerprint():
    """Persistent evidence cannot have its decision basis silently rewritten."""
    value = submitted().decide(
        decision("same-founder", basis=FOUNDER_DECISION_BASIS), expected_revision=2,
    )
    payload = value.to_dict()
    payload["approval"]["reason"] += " Tampered"
    with pytest.raises(RequisitionError, match="REQUISITION_FINGERPRINT_MISMATCH"):
        HeadcountRequisition.from_dict(payload)


# ARTIFACT: tests/unit/test_hr14_founder_headcount_compensating_review.py
# VERSION: v1.0.0-FOUNDER-HEADCOUNT-COMPENSATING-DECISION-CERT
# AUTHORITY BOUNDARY: Synthetic aggregate tests, no IAM grant or live Founder approval.
# TENANT POSTURE: Compensating evidence valid for canonical company only.
# FAIL-CLOSED POSTURE: Unknown, self-authored non-Founder and contradictory approval evidence rejected.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
