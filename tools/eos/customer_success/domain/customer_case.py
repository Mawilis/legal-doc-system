"""TITLE: WILSY OS Customer Success Source-Owned Case Lifecycle
VERSION: v1.0.0-CUSTOMER-CASE-TRUTH
AUTHORITY: Customer Success source domain; EOS IAM and persistence are separate gates.
EPITOME: Exact-tenant case identity, owner lineage, SLA and immutable event semantics.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/customer_success/domain/customer_case.py
COLLABORATION / OWNERSHIP: Customer Success cases, future transactional repository, EOS My Work.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.0.0-CUSTOMER-CASE-TRUTH establishes canonical case lifecycle and deterministic audit fingerprints without granting access.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No raw customer PII is placed in audit payloads.
TENANT BOUNDARY: Every transition requires the exact tenant and expected revision.
AUTHORITY BOUNDARY: Pure domain transitions only. Caller must independently authorize actor and assignee with current IAM.
TRANSACTION BOUNDARY: Caller must atomically persist revision and audit event in one majority/journaled Mongo transaction.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; case completion is not settlement.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from enum import StrEnum
from hashlib import sha3_512
import json
from typing import Final, Mapping

VERSION: Final[str] = "v1.0.0-CUSTOMER-CASE-TRUTH"
SCHEMA: Final[str] = "WILSY-CUSTOMER-SUCCESS-CASE/V1"


class CustomerCaseError(ValueError):
    """Fail-closed customer-case contract violation with a stable safe code."""

    def __init__(self, code: str) -> None:
        """Expose a non-PII error code; do not expose foreign case existence."""
        self.code = code
        super().__init__(code)


class CaseStatus(StrEnum):
    """Canonical case states; escalation is a distinct action, not a fake terminal state."""

    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    WAITING_CUSTOMER = "WAITING_CUSTOMER"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"


class CasePriority(StrEnum):
    """Explicit service priorities; SLA policy owns due dates."""

    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    NORMAL = "NORMAL"
    LOW = "LOW"


class CaseAction(StrEnum):
    """Permitted source-owned transitions used for immutable event lineage."""

    START = "START"
    WAIT_FOR_CUSTOMER = "WAIT_FOR_CUSTOMER"
    RESUME = "RESUME"
    ASSIGN = "ASSIGN"
    ESCALATE = "ESCALATE"
    RESOLVE = "RESOLVE"
    CLOSE = "CLOSE"
    REOPEN = "REOPEN"


def _utc(value: datetime, code: str) -> datetime:
    """Require timezone-aware timestamps and normalize without guessing timezones."""
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise CustomerCaseError(code)
    return value.astimezone(timezone.utc)


def _identity(value: str, code: str) -> str:
    """Require bounded opaque identifiers without whitespace or control characters."""
    if (not isinstance(value, str) or not 1 <= len(value) <= 160
            or value.strip() != value or any(c.isspace() or ord(c) < 32 for c in value)):
        raise CustomerCaseError(code)
    return value


def _reason(value: str) -> str:
    """Validate mandatory, bounded human-authored rationale; avoid logging contents."""
    if not isinstance(value, str) or not 3 <= len(value.strip()) <= 2000:
        raise CustomerCaseError("CUSTOMER_CASE_REASON_REQUIRED")
    return value.strip()


@dataclass(frozen=True, slots=True)
class CustomerCase:
    """Immutable exact-tenant state for transactional case CAS and source projection."""

    tenant_id: str
    case_id: str
    customer_ref: str
    owner_principal_id: str
    status: CaseStatus
    priority: CasePriority
    revision: int
    created_at: datetime
    updated_at: datetime
    response_due_at: datetime
    resolution_due_at: datetime
    escalation_count: int = 0
    resolved_at: datetime | None = None
    closed_at: datetime | None = None

    def __post_init__(self) -> None:
        """Reject malformed or impossible persisted state before any command."""
        for key in ("tenant_id", "case_id", "customer_ref", "owner_principal_id"):
            _identity(getattr(self, key), "CUSTOMER_CASE_INVALID_IDENTITY")
        if not isinstance(self.status, CaseStatus) or not isinstance(self.priority, CasePriority):
            raise CustomerCaseError("CUSTOMER_CASE_INVALID_STATUS")
        if not isinstance(self.revision, int) or isinstance(self.revision, bool) or self.revision < 1:
            raise CustomerCaseError("CUSTOMER_CASE_INVALID_REVISION")
        if not isinstance(self.escalation_count, int) or isinstance(self.escalation_count, bool) or self.escalation_count < 0:
            raise CustomerCaseError("CUSTOMER_CASE_INVALID_ESCALATION")
        created = _utc(self.created_at, "CUSTOMER_CASE_INVALID_TIME")
        updated = _utc(self.updated_at, "CUSTOMER_CASE_INVALID_TIME")
        response_due = _utc(self.response_due_at, "CUSTOMER_CASE_INVALID_SLA")
        resolution_due = _utc(self.resolution_due_at, "CUSTOMER_CASE_INVALID_SLA")
        if updated < created or response_due < created or resolution_due < response_due:
            raise CustomerCaseError("CUSTOMER_CASE_INVALID_CHRONOLOGY")
        if self.status in (CaseStatus.RESOLVED, CaseStatus.CLOSED) and self.resolved_at is None:
            raise CustomerCaseError("CUSTOMER_CASE_RESOLUTION_EVIDENCE_MISSING")
        if self.status not in (CaseStatus.RESOLVED, CaseStatus.CLOSED) and self.resolved_at is not None:
            raise CustomerCaseError("CUSTOMER_CASE_RESOLUTION_STATE_CONFLICT")
        if self.resolved_at is not None and not created <= _utc(self.resolved_at, "CUSTOMER_CASE_INVALID_TIME") <= updated:
            raise CustomerCaseError("CUSTOMER_CASE_INVALID_CHRONOLOGY")
        if self.status is CaseStatus.CLOSED and self.closed_at is None:
            raise CustomerCaseError("CUSTOMER_CASE_CLOSURE_EVIDENCE_MISSING")
        if self.status is not CaseStatus.CLOSED and self.closed_at is not None:
            raise CustomerCaseError("CUSTOMER_CASE_CLOSURE_STATE_CONFLICT")
        if self.closed_at is not None and (self.resolved_at is None
                or not _utc(self.resolved_at, "CUSTOMER_CASE_INVALID_TIME") <= _utc(self.closed_at, "CUSTOMER_CASE_INVALID_TIME") <= updated):
            raise CustomerCaseError("CUSTOMER_CASE_INVALID_CHRONOLOGY")


@dataclass(frozen=True, slots=True)
class CustomerCaseEvent:
    """PII-free immutable event to append atomically with exact case revision."""

    tenant_id: str
    case_id: str
    revision: int
    action: CaseAction
    actor_principal_id: str
    prior_status: CaseStatus
    status: CaseStatus
    prior_owner_principal_id: str
    owner_principal_id: str
    occurred_at: datetime
    rationale_sha3_512: str
    fingerprint_sha3_512: str

    def __post_init__(self) -> None:
        """Validate immutable event identities and digest shape."""
        for key in ("tenant_id", "case_id", "actor_principal_id",
                    "prior_owner_principal_id", "owner_principal_id"):
            _identity(getattr(self, key), "CUSTOMER_CASE_INVALID_EVENT")
        if (self.revision < 2 or not isinstance(self.action, CaseAction)
                or len(self.rationale_sha3_512) != 128 or len(self.fingerprint_sha3_512) != 128):
            raise CustomerCaseError("CUSTOMER_CASE_INVALID_EVENT")
        _utc(self.occurred_at, "CUSTOMER_CASE_INVALID_EVENT")


_ALLOWED: Final[Mapping[CaseAction, frozenset[CaseStatus]]] = {
    CaseAction.START: frozenset({CaseStatus.OPEN}),
    CaseAction.WAIT_FOR_CUSTOMER: frozenset({CaseStatus.IN_PROGRESS}),
    CaseAction.RESUME: frozenset({CaseStatus.WAITING_CUSTOMER}),
    CaseAction.ASSIGN: frozenset({CaseStatus.OPEN, CaseStatus.IN_PROGRESS, CaseStatus.WAITING_CUSTOMER}),
    CaseAction.ESCALATE: frozenset({CaseStatus.OPEN, CaseStatus.IN_PROGRESS, CaseStatus.WAITING_CUSTOMER}),
    CaseAction.RESOLVE: frozenset({CaseStatus.IN_PROGRESS, CaseStatus.WAITING_CUSTOMER}),
    CaseAction.CLOSE: frozenset({CaseStatus.RESOLVED}),
    CaseAction.REOPEN: frozenset({CaseStatus.RESOLVED, CaseStatus.CLOSED}),
}


def advance_customer_case(
    case: CustomerCase, *, tenant_id: str, expected_revision: int,
    action: CaseAction, actor_principal_id: str, reason: str,
    occurred_at: datetime, recipient_principal_id: str | None = None,
) -> tuple[CustomerCase, CustomerCaseEvent]:
    """Compute one CAS transition and immutable event; caller must enforce IAM.

    Persistence must use (tenant_id, case_id, expected_revision) compare-and-swap
    and append event in the same transaction. No transition performs an HTTP
    call, financial command, IAM decision, notification or customer contact.
    """
    _identity(tenant_id, "CUSTOMER_CASE_INVALID_TENANT")
    if tenant_id != case.tenant_id:
        raise CustomerCaseError("CUSTOMER_CASE_NOT_FOUND")
    _identity(actor_principal_id, "CUSTOMER_CASE_INVALID_ACTOR")
    if not isinstance(expected_revision, int) or isinstance(expected_revision, bool) or expected_revision != case.revision:
        raise CustomerCaseError("CUSTOMER_CASE_REVISION_CONFLICT")
    if not isinstance(action, CaseAction) or case.status not in _ALLOWED.get(action, frozenset()):
        raise CustomerCaseError("CUSTOMER_CASE_TRANSITION_DENIED")
    rationale = _reason(reason)
    when = _utc(occurred_at, "CUSTOMER_CASE_INVALID_TIME")
    if when < _utc(case.updated_at, "CUSTOMER_CASE_INVALID_TIME"):
        raise CustomerCaseError("CUSTOMER_CASE_TIME_REGRESSION")
    owner = case.owner_principal_id
    if action is CaseAction.ASSIGN:
        owner = _identity(recipient_principal_id, "CUSTOMER_CASE_RECIPIENT_REQUIRED")
        if owner == case.owner_principal_id:
            raise CustomerCaseError("CUSTOMER_CASE_ASSIGNMENT_UNCHANGED")
    elif recipient_principal_id is not None:
        raise CustomerCaseError("CUSTOMER_CASE_UNEXPECTED_RECIPIENT")
    next_status = {
        CaseAction.START: CaseStatus.IN_PROGRESS,
        CaseAction.WAIT_FOR_CUSTOMER: CaseStatus.WAITING_CUSTOMER,
        CaseAction.RESUME: CaseStatus.IN_PROGRESS,
        CaseAction.RESOLVE: CaseStatus.RESOLVED,
        CaseAction.CLOSE: CaseStatus.CLOSED,
        CaseAction.REOPEN: CaseStatus.OPEN,
    }.get(action, case.status)
    next_case = replace(
        case, revision=case.revision + 1, status=next_status,
        owner_principal_id=owner, updated_at=when,
        escalation_count=case.escalation_count + (1 if action is CaseAction.ESCALATE else 0),
        resolved_at=when if action is CaseAction.RESOLVE else
                    None if action is CaseAction.REOPEN else case.resolved_at,
        closed_at=when if action is CaseAction.CLOSE else
                  None if action is CaseAction.REOPEN else case.closed_at,
    )
    rationale_digest = sha3_512(rationale.encode("utf-8")).hexdigest()
    audit = {
        "schema": SCHEMA, "tenant_id": tenant_id, "case_id": case.case_id,
        "revision": next_case.revision, "action": action.value,
        "actor_principal_id": actor_principal_id,
        "prior_status": case.status.value, "status": next_case.status.value,
        "prior_owner_principal_id": case.owner_principal_id,
        "owner_principal_id": owner, "occurred_at": when.isoformat(),
        "rationale_sha3_512": rationale_digest,
    }
    fingerprint = sha3_512(json.dumps(audit, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    event = CustomerCaseEvent(
        tenant_id=tenant_id, case_id=case.case_id, revision=next_case.revision,
        action=action, actor_principal_id=actor_principal_id,
        prior_status=case.status, status=next_case.status,
        prior_owner_principal_id=case.owner_principal_id, owner_principal_id=owner,
        occurred_at=when, rationale_sha3_512=rationale_digest,
        fingerprint_sha3_512=fingerprint,
    )
    return next_case, event


def customer_case_sla(case: CustomerCase, *, as_of: datetime) -> dict[str, bool]:
    """Report actual timestamp-based SLA conditions, never inferred notification success."""
    now = _utc(as_of, "CUSTOMER_CASE_INVALID_TIME")
    active = case.status not in (CaseStatus.RESOLVED, CaseStatus.CLOSED)
    return {
        "response_due": active and now >= _utc(case.response_due_at, "CUSTOMER_CASE_INVALID_SLA"),
        "resolution_breached": active and now > _utc(case.resolution_due_at, "CUSTOMER_CASE_INVALID_SLA"),
        "awaiting_customer": case.status is CaseStatus.WAITING_CUSTOMER,
        "escalated": case.escalation_count > 0,
    }


__all__ = [
    "VERSION", "SCHEMA", "CustomerCaseError", "CaseStatus",
    "CasePriority", "CaseAction", "CustomerCase", "CustomerCaseEvent",
    "advance_customer_case", "customer_case_sla",
]

# ARTIFACT: tools/eos/customer_success/domain/customer_case.py
# VERSION: v1.0.0-CUSTOMER-CASE-TRUTH
# AUTHORITY BOUNDARY: Pure domain only; independently authorized HTTP and persistence required.
# TENANT POSTURE: Exact-tenant case and owner lineage, foreign tenant masked.
# FAIL-CLOSED POSTURE: Invalid states/revisions/transitions rejected before persistence.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
