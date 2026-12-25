"""WILSY OS sovereign employee-relations transition domain.

TITLE: Employee Relation Transition Domain
VERSION: v1.0.0-P0-HR-RELATION-TRANSITIONS
AUTHORITY: Wilsy OS Core Governance / Python EOS
EPITOME: Pure immutable state-transition rules and hash-linked transition
         evidence for the canonical EmployeeRelation aggregate.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/domain/hr_employee_relation_transitions.py
COLLABORATION / OWNERSHIP: WILSY OS Core Engineering / Python EOS HR.
CERTIFICATION / UPDATE DATE: 2026-12-25
CHANGELOG: v1.0.0-P0-HR-RELATION-TRANSITIONS introduces a fail-closed
           transition graph, revision preconditions, employee-response capture,
           hearing scheduling, closure outcomes and deterministic event
           fingerprints. It does not persist, authorize or expose HTTP.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Pure validation only; evidence is restricted HR data.
TENANT BOUNDARY: Every transition carries the exact relation tenant.
AUTHORITY BOUNDARY: No principal, membership, HR capacity, IAM, sanction,
                    dismissal, admission or legal sufficiency authority.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, release or settlement.

This module has no database, HTTP, clock, filesystem, network or side effects.
The caller supplies an authenticated actor identifier and timezone-aware
effective timestamp; HTTP/EOS composition must independently authorize the
operation and persist relation + event atomically under exact tenant scope.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from enum import StrEnum
import hashlib
import hmac
import json
import re
from typing import Final

from tools.eos.saas.domain.hr_operations import (
    EmployeeRelation,
    EmployeeRelationStatus,
)


VERSION: Final[str] = "v1.0.0-P0-HR-RELATION-TRANSITIONS"
_IDENTITY: Final[re.Pattern[str]] = re.compile(
    r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,159}$"
)
_FINGERPRINT: Final[re.Pattern[str]] = re.compile(r"^[0-9a-f]{128}$")


class EmployeeRelationTransitionError(ValueError):
    """Stable, non-sensitive transition validation error."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class EmployeeRelationEventType(StrEnum):
    """Canonical event kinds emitted by the transition domain."""

    ISSUED = "EMPLOYEE_RELATION_ISSUED"
    RESPONSE_REQUESTED = "EMPLOYEE_RESPONSE_REQUESTED"
    RESPONSE_RECORDED = "EMPLOYEE_RESPONSE_RECORDED"
    HEARING_SCHEDULED = "EMPLOYEE_RELATION_HEARING_SCHEDULED"
    CLOSED = "EMPLOYEE_RELATION_CLOSED"


@dataclass(frozen=True, slots=True)
class EmployeeRelationTransition:
    """One immutable, hash-linked revision proposal.

    This value is not a persisted audit receipt. The HTTP/service boundary
    must persist it atomically with its relation and verify both by readback.
    """

    tenant_id: str
    relation_id: str
    revision: int
    event_id: str
    event_type: EmployeeRelationEventType
    actor_principal_id: str
    reason: str
    occurred_at: datetime
    previous_fingerprint: str
    relation_fingerprint: str
    fingerprint: str

    def to_dict(self) -> dict[str, object]:
        """Return deterministic JSON-compatible evidence fields."""
        return {
            "tenant_id": self.tenant_id,
            "relation_id": self.relation_id,
            "revision": self.revision,
            "event_id": self.event_id,
            "event_type": self.event_type.value,
            "actor_principal_id": self.actor_principal_id,
            "reason": self.reason,
            "occurred_at": self.occurred_at.isoformat(),
            "previous_fingerprint": self.previous_fingerprint,
            "relation_fingerprint": self.relation_fingerprint,
            "fingerprint": self.fingerprint,
        }


@dataclass(frozen=True, slots=True)
class EmployeeRelationTransitionResult:
    """Pure result containing the next relation and its transition event."""

    relation: EmployeeRelation
    event: EmployeeRelationTransition


def _identity(name: str, value: object) -> str:
    if not isinstance(value, str) or _IDENTITY.fullmatch(value) is None:
        raise EmployeeRelationTransitionError(
            f"P0_HR_RELATION_{name.upper()}_INVALID"
        )
    return value


def _reason(value: object) -> str:
    if (
        not isinstance(value, str)
        or value != value.strip()
        or len(value) < 30
        or len(value) > 2000
        or "\x00" in value
    ):
        raise EmployeeRelationTransitionError(
            "P0_HR_RELATION_TRANSITION_REASON_INVALID"
        )
    return value


def _timestamp(value: object) -> datetime:
    if (
        not isinstance(value, datetime)
        or value.tzinfo is None
        or value.utcoffset() is None
    ):
        raise EmployeeRelationTransitionError(
            "P0_HR_RELATION_TRANSITION_TIMESTAMP_INVALID"
        )
    return value.astimezone(timezone.utc)


def _fingerprint(value: object, name: str) -> str:
    if not isinstance(value, str) or _FINGERPRINT.fullmatch(value) is None:
        raise EmployeeRelationTransitionError(
            f"P0_HR_RELATION_{name.upper()}_INVALID"
        )
    return value


def _canonical_fingerprint(payload: dict[str, object]) -> str:
    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha3_512(encoded).hexdigest()


def _resolve_transition(
    current: EmployeeRelationStatus,
    target: EmployeeRelationStatus,
    *,
    employee_response: str | None,
    hearing_date: object,
    outcome: str | None,
) -> EmployeeRelationEventType:
    allowed: dict[EmployeeRelationStatus, frozenset[EmployeeRelationStatus]] = {
        EmployeeRelationStatus.DRAFT: frozenset({EmployeeRelationStatus.ISSUED}),
        EmployeeRelationStatus.ISSUED: frozenset({
            EmployeeRelationStatus.EMPLOYEE_RESPONSE_PENDING,
        }),
        EmployeeRelationStatus.EMPLOYEE_RESPONSE_PENDING: frozenset({
            EmployeeRelationStatus.EMPLOYEE_RESPONSE_PENDING,
            EmployeeRelationStatus.HEARING_SCHEDULED,
            EmployeeRelationStatus.CLOSED,
        }),
        EmployeeRelationStatus.HEARING_SCHEDULED: frozenset({
            EmployeeRelationStatus.CLOSED,
        }),
        EmployeeRelationStatus.CLOSED: frozenset(),
    }
    response_update = (
        current is EmployeeRelationStatus.EMPLOYEE_RESPONSE_PENDING
        and target is current
        and isinstance(employee_response, str)
        and bool(employee_response.strip())
    )
    if target not in allowed[current] or (
        target is current and not response_update
    ):
        raise EmployeeRelationTransitionError(
            "P0_HR_RELATION_TRANSITION_NOT_ALLOWED"
        )
    if target is EmployeeRelationStatus.ISSUED:
        return EmployeeRelationEventType.ISSUED
    if target is EmployeeRelationStatus.EMPLOYEE_RESPONSE_PENDING:
        return (
            EmployeeRelationEventType.RESPONSE_RECORDED
            if response_update
            else EmployeeRelationEventType.RESPONSE_REQUESTED
        )
    if target is EmployeeRelationStatus.HEARING_SCHEDULED:
        if not hasattr(hearing_date, "isoformat"):
            raise EmployeeRelationTransitionError(
                "P0_HR_RELATION_HEARING_DATE_REQUIRED"
            )
        return EmployeeRelationEventType.HEARING_SCHEDULED
    if target is EmployeeRelationStatus.CLOSED:
        if (
            not isinstance(outcome, str)
            or outcome != outcome.strip()
            or len(outcome) < 10
            or len(outcome) > 2000
        ):
            raise EmployeeRelationTransitionError(
                "P0_HR_RELATION_CLOSURE_OUTCOME_REQUIRED"
            )
        return EmployeeRelationEventType.CLOSED
    raise EmployeeRelationTransitionError(
        "P0_HR_RELATION_TRANSITION_NOT_ALLOWED"
    )


def transition_employee_relation(
    current: EmployeeRelation,
    *,
    target_status: EmployeeRelationStatus | str,
    expected_revision: int,
    expected_fingerprint: str,
    event_id: str,
    actor_principal_id: str,
    reason: str,
    occurred_at: datetime,
    employee_response: str | None = None,
    hearing_date: object = None,
    outcome: str | None = None,
) -> EmployeeRelationTransitionResult:
    """Construct the next immutable relation revision and hash-linked event.

    The caller must authorize the actor for the exact tenant and operation,
    revalidate the employee binding, and persist/read back both values in one
    transaction. CAS preconditions are not authorization credentials.
    No financial authority is conferred.
    """
    if not isinstance(current, EmployeeRelation):
        raise EmployeeRelationTransitionError(
            "P0_HR_RELATION_CURRENT_REQUIRED"
        )
    if type(expected_revision) is not int or expected_revision < 1:
        raise EmployeeRelationTransitionError(
            "P0_HR_RELATION_REVISION_INVALID"
        )
    previous = _fingerprint(expected_fingerprint, "EXPECTED_FINGERPRINT")
    if not hmac.compare_digest(previous, current.fingerprint):
        raise EmployeeRelationTransitionError(
            "P0_HR_RELATION_REVISION_CONFLICT"
        )
    if not isinstance(target_status, (str, EmployeeRelationStatus)):
        raise EmployeeRelationTransitionError(
            "P0_HR_RELATION_TARGET_STATUS_INVALID"
        )
    try:
        target = EmployeeRelationStatus(target_status)
    except ValueError as error:
        raise EmployeeRelationTransitionError(
            "P0_HR_RELATION_TARGET_STATUS_INVALID"
        ) from error

    actor = _identity("actor_principal_id", actor_principal_id)
    event_key = _identity("event_id", event_id)
    transition_reason = _reason(reason)
    timestamp = _timestamp(occurred_at)
    try:
        current_status = EmployeeRelationStatus(current.status)
    except ValueError as error:
        raise EmployeeRelationTransitionError(
            "P0_HR_RELATION_CURRENT_STATUS_INVALID"
        ) from error
    event_type = _resolve_transition(
        current_status,
        target,
        employee_response=employee_response,
        hearing_date=hearing_date,
        outcome=outcome,
    )
    changes: dict[str, object] = {"status": target, "fingerprint": ""}
    if employee_response is not None:
        changes["employee_response"] = employee_response
    if hearing_date is not None:
        changes["hearing_date"] = hearing_date
    if outcome is not None:
        changes["outcome"] = outcome
    try:
        next_relation = replace(current, **changes)
    except (TypeError, ValueError) as error:
        raise EmployeeRelationTransitionError(
            "P0_HR_RELATION_TRANSITION_EVIDENCE_INVALID"
        ) from error

    revision = expected_revision + 1
    event_payload: dict[str, object] = {
        "tenant_id": current.tenant_id,
        "relation_id": current.relation_id,
        "revision": revision,
        "event_id": event_key,
        "event_type": event_type.value,
        "actor_principal_id": actor,
        "reason": transition_reason,
        "occurred_at": timestamp.isoformat(),
        "previous_fingerprint": previous,
        "relation_fingerprint": next_relation.fingerprint,
    }
    event = EmployeeRelationTransition(
        tenant_id=current.tenant_id,
        relation_id=current.relation_id,
        revision=revision,
        event_id=event_key,
        event_type=event_type,
        actor_principal_id=actor,
        reason=transition_reason,
        occurred_at=timestamp,
        previous_fingerprint=previous,
        relation_fingerprint=next_relation.fingerprint,
        fingerprint=_canonical_fingerprint(event_payload),
    )
    return EmployeeRelationTransitionResult(
        relation=next_relation,
        event=event,
    )


__all__ = [
    "VERSION",
    "EmployeeRelationEventType",
    "EmployeeRelationTransition",
    "EmployeeRelationTransitionError",
    "EmployeeRelationTransitionResult",
    "transition_employee_relation",
]


# ARTIFACT: WILSY OS SOVEREIGN EMPLOYEE RELATION TRANSITION DOMAIN
# VERSION: v1.0.0-P0-HR-RELATION-TRANSITIONS
# AUTHORITY BOUNDARY: Pure transition semantics only; no authorization or persistence.
# TENANT POSTURE: Every proposal is bound to the exact relation tenant.
# FAIL-CLOSED POSTURE: Invalid states, CAS preconditions and evidence are rejected.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
# END OF WILSY OS SOVEREIGN ARTIFACT
