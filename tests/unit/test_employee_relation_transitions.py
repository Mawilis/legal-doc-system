"""WILSY OS employee-relation transition unit certification.

TITLE: Employee Relation Transition Unit Certificate
VERSION: v1.0.0-P0-HR-RELATION-TRANSITION-UNIT-CERT
AUTHORITY: Wilsy OS EOS unit-test authority; no runtime permissions granted.
EPITOME: Certify pure employee-relations transition graph, revision guards,
         required evidence and deterministic hash-linked event proposals.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_employee_relation_transitions.py
COLLABORATION / OWNERSHIP: Python EOS HR domain certification.
CERTIFICATION / UPDATE DATE: 2026-12-25
CHANGELOG: v1.0.0-P0-HR-RELATION-TRANSITION-UNIT-CERT verifies legal transition
           paths, terminal-state rejection, stale revision rejection, required
           hearing/closure evidence, timezone and reason validation.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic identities and records only.
TENANT BOUNDARY: Synthetic tenant-acme fixtures; no customer data.
AUTHORITY BOUNDARY: Tests validate domain rules only; no IAM or HTTP grants.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, release or settlement.
"""

from __future__ import annotations

from datetime import date, datetime, timezone

import pytest

from tools.eos.saas.domain.hr_operations import (
    EmployeeRelation,
    EmployeeRelationActionType,
    EmployeeRelationStatus,
)
from tools.eos.saas.domain.hr_employee_relation_transitions import (
    EmployeeRelationEventType,
    EmployeeRelationTransitionError,
    transition_employee_relation,
)


def _relation(status: EmployeeRelationStatus = EmployeeRelationStatus.DRAFT) -> EmployeeRelation:
    return EmployeeRelation(
        tenant_id="tenant-acme",
        relation_id="relation-001",
        employee_id="employee-001",
        action_type=EmployeeRelationActionType.WRITTEN_WARNING,
        incident_date=date(2026, 10, 1),
        policy_breach="Attendance policy",
        incident_summary="Documented attendance exception.",
        corrective_action="Written warning and review.",
        status=status,
    )


def _transition(
    current: EmployeeRelation,
    *,
    target: EmployeeRelationStatus,
    revision: int,
    event_id: str,
    reason: str = "Recorded after review of the current case evidence.",
    employee_response: str | None = None,
    hearing_date: date | None = None,
    outcome: str | None = None,
):
    return transition_employee_relation(
        current,
        target_status=target,
        expected_revision=revision,
        expected_fingerprint=current.fingerprint,
        event_id=event_id,
        actor_principal_id="principal-hr-001",
        reason=reason,
        occurred_at=datetime(2026, 12, 25, 10, 0, tzinfo=timezone.utc),
        employee_response=employee_response,
        hearing_date=hearing_date,
        outcome=outcome,
    )


def test_complete_transition_chain_is_revisioned_and_hash_linked() -> None:
    draft = _relation()
    issued = _transition(
        draft,
        target=EmployeeRelationStatus.ISSUED,
        revision=1,
        event_id="event-001",
    )
    assert issued.relation.status is EmployeeRelationStatus.ISSUED
    assert issued.event.revision == 2
    assert issued.event.event_type is EmployeeRelationEventType.ISSUED
    assert issued.event.previous_fingerprint == draft.fingerprint
    assert issued.event.relation_fingerprint == issued.relation.fingerprint

    pending = _transition(
        issued.relation,
        target=EmployeeRelationStatus.EMPLOYEE_RESPONSE_PENDING,
        revision=2,
        event_id="event-002",
    )
    assert pending.event.event_type is EmployeeRelationEventType.RESPONSE_REQUESTED

    response = _transition(
        pending.relation,
        target=EmployeeRelationStatus.EMPLOYEE_RESPONSE_PENDING,
        revision=3,
        event_id="event-003",
        employee_response="I acknowledge receipt and provide this written response.",
    )
    assert response.event.event_type is EmployeeRelationEventType.RESPONSE_RECORDED
    assert response.relation.employee_response is not None
    assert response.relation.employee_response.startswith("I acknowledge")

    hearing = _transition(
        response.relation,
        target=EmployeeRelationStatus.HEARING_SCHEDULED,
        revision=4,
        event_id="event-004",
        hearing_date=date(2027, 1, 5),
    )
    assert hearing.relation.hearing_date == date(2027, 1, 5)

    closed = _transition(
        hearing.relation,
        target=EmployeeRelationStatus.CLOSED,
        revision=5,
        event_id="event-005",
        outcome="Case closed after the hearing outcome was recorded.",
    )
    assert closed.relation.status is EmployeeRelationStatus.CLOSED
    assert closed.relation.outcome is not None
    assert closed.relation.outcome.startswith("Case closed")
    assert len(closed.event.fingerprint) == 128


def test_closed_relation_is_terminal() -> None:
    with pytest.raises(EmployeeRelationTransitionError) as error:
        _transition(
            _relation(EmployeeRelationStatus.CLOSED),
            target=EmployeeRelationStatus.ISSUED,
            revision=1,
            event_id="event-terminal",
        )
    assert error.value.code == "P0_HR_RELATION_TRANSITION_NOT_ALLOWED"


def test_compare_and_swap_rejects_stale_relation_fingerprint() -> None:
    current = _relation()
    with pytest.raises(EmployeeRelationTransitionError) as error:
        transition_employee_relation(
            current,
            target_status=EmployeeRelationStatus.ISSUED,
            expected_revision=1,
            expected_fingerprint="0" * 128,
            event_id="event-stale",
            actor_principal_id="principal-hr-001",
            reason="Recorded after review of the current case evidence.",
            occurred_at=datetime(2026, 12, 25, tzinfo=timezone.utc),
        )
    assert error.value.code == "P0_HR_RELATION_REVISION_CONFLICT"


def test_hearing_requires_date_and_closure_requires_outcome() -> None:
    pending = _relation(EmployeeRelationStatus.EMPLOYEE_RESPONSE_PENDING)
    with pytest.raises(EmployeeRelationTransitionError) as hearing_error:
        _transition(
            pending,
            target=EmployeeRelationStatus.HEARING_SCHEDULED,
            revision=1,
            event_id="event-no-hearing-date",
        )
    assert hearing_error.value.code == "P0_HR_RELATION_HEARING_DATE_REQUIRED"

    with pytest.raises(EmployeeRelationTransitionError) as close_error:
        _transition(
            pending,
            target=EmployeeRelationStatus.CLOSED,
            revision=1,
            event_id="event-no-outcome",
        )
    assert close_error.value.code == "P0_HR_RELATION_CLOSURE_OUTCOME_REQUIRED"


def test_transition_requires_timezone_aware_time_and_material_reason() -> None:
    current = _relation()
    with pytest.raises(EmployeeRelationTransitionError) as time_error:
        transition_employee_relation(
            current,
            target_status=EmployeeRelationStatus.ISSUED,
            expected_revision=1,
            expected_fingerprint=current.fingerprint,
            event_id="event-no-timezone",
            actor_principal_id="principal-hr-001",
            reason="Recorded after review of the current case evidence.",
            occurred_at=datetime(2026, 12, 25),
        )
    assert time_error.value.code == "P0_HR_RELATION_TRANSITION_TIMESTAMP_INVALID"

    with pytest.raises(EmployeeRelationTransitionError) as reason_error:
        _transition(
            current,
            target=EmployeeRelationStatus.ISSUED,
            revision=1,
            event_id="event-short-reason",
            reason="No",
        )
    assert reason_error.value.code == "P0_HR_RELATION_TRANSITION_REASON_INVALID"

# ARTIFACT: WILSY OS EMPLOYEE RELATION TRANSITION UNIT CERTIFICATE
# VERSION: v1.0.0-P0-HR-RELATION-TRANSITION-UNIT-CERT
# AUTHORITY BOUNDARY: Test evidence only; no production authority.
# TENANT POSTURE: Synthetic tenant fixtures only.
# FAIL-CLOSED POSTURE: Invalid transitions and evidence are rejected.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
# END OF WILSY OS SOVEREIGN ARTIFACT
