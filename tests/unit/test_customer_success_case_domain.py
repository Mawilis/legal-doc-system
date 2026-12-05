"""TITLE: WILSY OS Customer Success Case Domain Certification
VERSION: v1.0.0-CUSTOMER-CASE-CONTRACT-TEST
AUTHORITY: WILSY OS governed unit acceptance, source-domain only.
EPITOME: Certify tenant denial, optimistic concurrency, ordered lifecycle, SLA and event integrity.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_customer_success_case_domain.py
COLLABORATION / OWNERSHIP: Customer Success case lifecycle, future independent EOS HTTP contract.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.0.0-CUSTOMER-CASE-CONTRACT-TEST covers happy and denial transitions without impersonating Mongo or customer contact.
COMPLIANCE: AGENTS.md, POPIA section 19.
SECURITY / PRIVACY POSTURE: Only synthetic identifiers and rationale.
TENANT BOUNDARY: Unauthorized foreign tenant never gets case contents.
AUTHORITY BOUNDARY: Unit domain proof never claims IAM or production completion.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import pytest

from tools.eos.customer_success.domain.customer_case import (
    CustomerCase, CustomerCaseError, CaseStatus, CasePriority,
    CaseAction, advance_customer_case, customer_case_sla,
)

T0 = datetime(2026, 12, 4, 8, 0, tzinfo=timezone.utc)


def _case() -> CustomerCase:
    """Create deterministic, wholly synthetic tenant-scoped case truth."""
    return CustomerCase(
        tenant_id="TENANT-A", case_id="CASE-1", customer_ref="CUSTOMER-1",
        owner_principal_id="ACTOR-1", status=CaseStatus.OPEN,
        priority=CasePriority.HIGH, revision=1, created_at=T0,
        updated_at=T0, response_due_at=T0 + timedelta(hours=2),
        resolution_due_at=T0 + timedelta(hours=8),
    )


def _act(case: CustomerCase, action: CaseAction, **kwargs):
    """Dispatch authorized-domain input, without fabricating IAM admission."""
    return advance_customer_case(
        case, tenant_id="TENANT-A", expected_revision=case.revision,
        action=action, actor_principal_id="ACTOR-1",
        reason="Verified synthetic business rationale",
        occurred_at=case.updated_at + timedelta(minutes=1), **kwargs,
    )


def test_full_case_lifecycle_and_independent_audit_lineage() -> None:
    """Every transition is explicit and each event reflects exact prior truth."""
    first = _case()
    started, e1 = _act(first, CaseAction.START)
    waiting, e2 = _act(started, CaseAction.WAIT_FOR_CUSTOMER)
    resumed, e3 = _act(waiting, CaseAction.RESUME)
    escalated, e4 = _act(resumed, CaseAction.ESCALATE)
    resolved, e5 = _act(escalated, CaseAction.RESOLVE)
    closed, e6 = _act(resolved, CaseAction.CLOSE)
    reopened, e7 = _act(closed, CaseAction.REOPEN)
    assert [x.status for x in (started, waiting, resumed, escalated, resolved, closed, reopened)] == [
        CaseStatus.IN_PROGRESS, CaseStatus.WAITING_CUSTOMER, CaseStatus.IN_PROGRESS,
        CaseStatus.IN_PROGRESS, CaseStatus.RESOLVED, CaseStatus.CLOSED, CaseStatus.OPEN,
    ]
    assert [e.revision for e in (e1, e2, e3, e4, e5, e6, e7)] == list(range(2, 9))
    assert len({e.fingerprint_sha3_512 for e in (e1, e2, e3, e4, e5, e6, e7)}) == 7
    assert all(len(e.rationale_sha3_512) == 128 for e in (e1, e2, e3))
    assert resolved.resolved_at == e5.occurred_at
    assert closed.closed_at == e6.occurred_at
    assert reopened.resolved_at is None and reopened.closed_at is None
    assert reopened.escalation_count == 1
    assert first.revision == 1


def test_assignment_preserves_exact_owner_lineage() -> None:
    """An assignee change produces an event; same-owner replay is denied."""
    source = _case()
    moved, event = _act(source, CaseAction.ASSIGN, recipient_principal_id="ACTOR-2")
    assert moved.owner_principal_id == "ACTOR-2"
    assert event.prior_owner_principal_id == "ACTOR-1"
    assert event.owner_principal_id == "ACTOR-2"
    with pytest.raises(CustomerCaseError, match="CUSTOMER_CASE_ASSIGNMENT_UNCHANGED"):
        _act(moved, CaseAction.ASSIGN, recipient_principal_id="ACTOR-2")


@pytest.mark.parametrize("tenant,revision,action,code", [
    ("TENANT-OTHER", 1, CaseAction.START, "CUSTOMER_CASE_NOT_FOUND"),
    ("TENANT-A", 2, CaseAction.START, "CUSTOMER_CASE_REVISION_CONFLICT"),
    ("TENANT-A", 1, CaseAction.CLOSE, "CUSTOMER_CASE_TRANSITION_DENIED"),
])
def test_wrong_tenant_revision_and_illegal_actions_denied(
    tenant: str, revision: int, action: CaseAction, code: str,
) -> None:
    """Foreign tenant gets not-found and stale revision cannot mutate."""
    with pytest.raises(CustomerCaseError) as err:
        advance_customer_case(
            _case(), tenant_id=tenant, expected_revision=revision,
            action=action, actor_principal_id="ACTOR-1",
            reason="Verified synthetic reason", occurred_at=T0 + timedelta(minutes=1),
        )
    assert err.value.code == code


def test_sla_never_implies_notification_or_resolution() -> None:
    """SLA truth comes from recorded timestamps and canonical case state."""
    item = _case()
    before = customer_case_sla(item, as_of=T0 + timedelta(minutes=2))
    assert before["response_due"] is False
    due = customer_case_sla(item, as_of=T0 + timedelta(hours=9))
    assert due["response_due"] is True
    assert due["resolution_breached"] is True
    started, _ = _act(item, CaseAction.START)
    resolved, _ = _act(started, CaseAction.RESOLVE)
    assert customer_case_sla(resolved, as_of=T0 + timedelta(hours=30))["resolution_breached"] is False


def test_naive_time_and_unverified_resolution_denied() -> None:
    """Naive datetimes and terminal states without evidence fail closed."""
    with pytest.raises(CustomerCaseError, match="CUSTOMER_CASE_INVALID_TIME"):
        advance_customer_case(
            _case(), tenant_id="TENANT-A", expected_revision=1,
            action=CaseAction.START, actor_principal_id="ACTOR-1",
            reason="Verified synthetic reason", occurred_at=datetime(2026, 12, 4, 9, 0),
        )
    with pytest.raises(CustomerCaseError, match="CUSTOMER_CASE_RESOLUTION_EVIDENCE_MISSING"):
        CustomerCase(
            tenant_id="TENANT-A", case_id="CASE-1", customer_ref="CUSTOMER-1",
            owner_principal_id="ACTOR-1", status=CaseStatus.RESOLVED,
            priority=CasePriority.HIGH, revision=2, created_at=T0,
            updated_at=T0, response_due_at=T0 + timedelta(hours=2),
            resolution_due_at=T0 + timedelta(hours=8),
        )


# ARTIFACT: tests/unit/test_customer_success_case_domain.py
# VERSION: v1.0.0-CUSTOMER-CASE-CONTRACT-TEST
# AUTHORITY BOUNDARY: Synthetic domain tests; live IAM, Mongo, HTTP are separate gates.
# TENANT POSTURE: Cross-tenant denial verified.
# FAIL-CLOSED POSTURE: Bad revisions, transitions and timestamps raise errors.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
