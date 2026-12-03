"""TITLE: WILSY OS Source-Owned Work Assignment Execution Currentness
VERSION: v1.1.0-P0-CANONICAL-IAM-EVIDENCE-BINDING
AUTHORITY: EOS canonical work owners and the existing tenant IAM service.
EPITOME: Pure fail-closed conjunction of a source-owned work assignment,
source-verified record identity, and same-instant canonical EOS authorization evidence.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/workspaces/domain/source_owned_work_authority.py
COLLABORATION / OWNERSHIP: Legal assignment/currentness; HR organization edge;
Operations/Intelligence module work; CRM source work; authenticated My Work.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.1.0-P0-CANONICAL-IAM-EVIDENCE-BINDING additionally binds source work subject fingerprints to EOS canonical TenantAuthorizationDecisionEvidence, exact permission, and command evaluation time, rejecting fabricated all-true flag-only witnesses.
HISTORICAL CHANGELOG: v1.0.0-P0-SOURCE-OWNED-WORK-AUTHORITY-CONTRACT introduces a
non-persisting, source-neutral guard. It never creates an assignment, permission
grant, delegation command, employee relationship, or cross-module work ledger.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Opaque exact identifiers only; deny missing evidence.
TENANT BOUNDARY: Every source, assignment and IAM witness must match scope.
AUTHORITY BOUNDARY: Actual adapters must read current canonical source and IAM
inside their authorized execution transaction. The evidence value is not an
issuer credential: a caller cannot use this guard as
a substitute for IAM admission or assignment lineage validation.
TRANSACTION BOUNDARY: Pure/read-only; caller owns transactional source snapshots.
FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import StrEnum
from typing import Final

from tools.eos.auth.tenant_authorization_decision_evidence import (
    TenantAuthorizationDecisionEvidence,
)

VERSION: Final[str] = "v1.1.0-P0-CANONICAL-IAM-EVIDENCE-BINDING"
_OWNERS: Final[frozenset[str]] = frozenset({"LEGAL", "HR", "CRM", "OPERATIONS", "INTELLIGENCE"})
_FORBIDDEN_TENANTS: Final[frozenset[str]] = frozenset({
    "MASTER", "GLOBAL_ROOT", "WILSY_ROOT", "WILSY_MASTER",
    "WILSY_GLOBAL_ROOT", "SOVEREIGN_ROOT", "*", "DEFAULT",
})


class WorkAuthorityError(ValueError):
    """No truth is issued when a source, tenant, timestamp or authority fails.

    A stable code is suitable for server-side denial classification. It does
    not disclose any foreign tenant record or create authorization evidence.
    """

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class WorkAssignmentStatus(StrEnum):
    """The exact canonical owner-supplied effective assignment disposition."""

    ACTIVE = "ACTIVE"
    REVOKED = "REVOKED"
    SUPERSEDED = "SUPERSEDED"


def _identifier(value: object, code: str, *, tenant: bool = False) -> str:
    if (not isinstance(value, str) or not value or len(value) > 200
            or value != value.strip() or any(ord(char) < 33 for char in value)):
        raise WorkAuthorityError(code)
    if tenant and value.upper() in _FORBIDDEN_TENANTS:
        raise WorkAuthorityError(code)
    return value


def _instant(value: object, code: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise WorkAuthorityError(code)
    return value.astimezone(timezone.utc)


@dataclass(frozen=True, slots=True)
class SourceWorkAssignment:
    """Validated snapshot of ONE current work edge from its canonical owner.

    This object is NOT persisted and must be constructed only after the
    business module has independently checked immutable history, work scope
    and record status. Its effective interval is half-open [from, until).
    """

    source_owner: str
    tenant_id: str
    work_item_id: str
    assignment_id: str
    assignee_principal_id: str
    source_revision: int
    authorization_subject_reference: str
    authorization_subject_fingerprint: str
    effective_from: datetime
    effective_until: datetime | None
    status: WorkAssignmentStatus
    revoked_at: datetime | None = None

    def __post_init__(self) -> None:
        if self.source_owner not in _OWNERS:
            raise WorkAuthorityError("WORK_SOURCE_OWNER_UNRECOGNIZED")
        _identifier(self.tenant_id, "WORK_ASSIGNMENT_TENANT_INVALID", tenant=True)
        _identifier(self.work_item_id, "WORK_ITEM_ID_INVALID")
        _identifier(self.assignment_id, "WORK_ASSIGNMENT_ID_INVALID")
        _identifier(self.assignee_principal_id, "WORK_ASSIGNEE_INVALID")
        if type(self.source_revision) is not int or self.source_revision < 1:
            raise WorkAuthorityError("WORK_ASSIGNMENT_REVISION_INVALID")
        _identifier(self.authorization_subject_reference, "WORK_SUBJECT_REFERENCE_INVALID")
        fingerprint = self.authorization_subject_fingerprint
        if (not isinstance(fingerprint, str) or len(fingerprint) != 128
                or any(ch not in "0123456789abcdef" for ch in fingerprint)):
            raise WorkAuthorityError("WORK_SUBJECT_FINGERPRINT_INVALID")
        start = _instant(self.effective_from, "WORK_EFFECTIVE_FROM_INVALID")
        if self.effective_until is not None:
            end = _instant(self.effective_until, "WORK_EFFECTIVE_UNTIL_INVALID")
            if end <= start:
                raise WorkAuthorityError("WORK_EFFECTIVE_INTERVAL_INVALID")
        if not isinstance(self.status, WorkAssignmentStatus):
            raise WorkAuthorityError("WORK_ASSIGNMENT_STATUS_INVALID")
        if self.revoked_at is not None:
            revoked = _instant(self.revoked_at, "WORK_REVOKED_AT_INVALID")
            if revoked < start:
                raise WorkAuthorityError("WORK_REVOCATION_BEFORE_START")
        if self.status is WorkAssignmentStatus.REVOKED and self.revoked_at is None:
            raise WorkAuthorityError("WORK_REVOCATION_EVIDENCE_REQUIRED")
        if self.status is WorkAssignmentStatus.ACTIVE and self.revoked_at is not None:
            raise WorkAuthorityError("WORK_REVOCATION_STATUS_CONFLICT")


@dataclass(frozen=True, slots=True)
class CurrentWorkAuthorityWitness:
    """Source-verified tenant IAM read, not an asserted role or UI capacity.

    The owning caller must independently check active principal, membership,
    exact permission possession, operation eligibility, and work scope at the
    execution boundary; failure or absent proof makes this guard deny.
    """

    tenant_id: str
    principal_id: str
    source_owner: str
    work_item_id: str
    operation: str
    permission: str
    authorization_evidence: TenantAuthorizationDecisionEvidence
    evaluated_at: datetime
    active_membership: bool
    active_role_assignment: bool
    operation_eligible: bool
    permission_possessed: bool
    source_record_current: bool
    source_scope_admitted: bool

    def __post_init__(self) -> None:
        _identifier(self.tenant_id, "WORK_WITNESS_TENANT_INVALID", tenant=True)
        _identifier(self.principal_id, "WORK_WITNESS_PRINCIPAL_INVALID")
        _identifier(self.work_item_id, "WORK_WITNESS_ITEM_INVALID")
        _identifier(self.operation, "WORK_WITNESS_OPERATION_INVALID")
        _identifier(self.permission, "WORK_WITNESS_PERMISSION_INVALID")
        if type(self.authorization_evidence) is not TenantAuthorizationDecisionEvidence:
            raise WorkAuthorityError("WORK_CANONICAL_IAM_EVIDENCE_REQUIRED")
        if self.source_owner not in _OWNERS:
            raise WorkAuthorityError("WORK_WITNESS_OWNER_INVALID")
        _instant(self.evaluated_at, "WORK_WITNESS_EVALUATED_AT_INVALID")
        for name in (
            "active_membership", "active_role_assignment", "operation_eligible",
            "permission_possessed", "source_record_current", "source_scope_admitted",
        ):
            if type(getattr(self, name)) is not bool:
                raise WorkAuthorityError("WORK_WITNESS_TRUTH_INVALID")


def require_current_source_work_authority(
    assignment: SourceWorkAssignment,
    witness: CurrentWorkAuthorityWitness,
    *,
    tenant_id: str,
    principal_id: str,
    work_item_id: str,
    source_owner: str,
    operation: str,
    evaluated_at: datetime,
) -> None:
    """Deny unless all source-owned and live IAM conjuncts are current.

    Every coordinate is checked against caller identity, source evidence and
    IAM witness, not the browser. Source historical resolution, task state,
    IAM decisions and database transaction remain owned by their adapters.
    This pure guard neither authorizes a command by itself nor mutates truth.
    """
    if not isinstance(assignment, SourceWorkAssignment) or not isinstance(
        witness, CurrentWorkAuthorityWitness
    ):
        raise WorkAuthorityError("WORK_CURRENTNESS_EVIDENCE_REQUIRED")
    tenant = _identifier(tenant_id, "WORK_TENANT_INVALID", tenant=True)
    actor = _identifier(principal_id, "WORK_PRINCIPAL_INVALID")
    item = _identifier(work_item_id, "WORK_ITEM_INVALID")
    op = _identifier(operation, "WORK_OPERATION_INVALID")
    now = _instant(evaluated_at, "WORK_EVALUATED_AT_INVALID")
    if source_owner not in _OWNERS:
        raise WorkAuthorityError("WORK_SOURCE_OWNER_UNRECOGNIZED")
    if (assignment.tenant_id != tenant or witness.tenant_id != tenant
            or assignment.work_item_id != item or witness.work_item_id != item
            or assignment.source_owner != source_owner
            or witness.source_owner != source_owner
            or assignment.assignee_principal_id != actor
            or witness.principal_id != actor
            or witness.operation != op):
        raise WorkAuthorityError("WORK_CURRENTNESS_SCOPE_DENIED")
    authorization = witness.authorization_evidence
    if (authorization.tenant_id != tenant
            or authorization.principal_id != actor
            or authorization.operation != op
            or authorization.permission != witness.permission
            or authorization.subject_reference != assignment.authorization_subject_reference
            or authorization.subject_evidence_fingerprint != assignment.authorization_subject_fingerprint):
        raise WorkAuthorityError("WORK_CANONICAL_IAM_CORRELATION_DENIED")
    # A stale preflight cannot become command-time authorization evidence.
    if (_instant(witness.evaluated_at, "WORK_WITNESS_EVALUATED_AT_INVALID") != now
            or _instant(authorization.authorized_at, "WORK_IAM_AUTHORIZED_AT_INVALID") != now):
        raise WorkAuthorityError("WORK_AUTHORITY_WITNESS_STALE")
    if (assignment.status is not WorkAssignmentStatus.ACTIVE
            or _instant(assignment.effective_from, "WORK_EFFECTIVE_FROM_INVALID") > now
            or (assignment.effective_until is not None
                and now >= _instant(assignment.effective_until, "WORK_EFFECTIVE_UNTIL_INVALID"))):
        raise WorkAuthorityError("WORK_ASSIGNMENT_NOT_CURRENT")
    if not all((
        witness.active_membership, witness.active_role_assignment,
        witness.operation_eligible, witness.permission_possessed,
        witness.source_record_current, witness.source_scope_admitted,
    )):
        raise WorkAuthorityError("WORK_EXECUTION_AUTHORITY_DENIED")


__all__ = [
    "VERSION", "WorkAuthorityError", "WorkAssignmentStatus",
    "SourceWorkAssignment", "CurrentWorkAuthorityWitness",
    "require_current_source_work_authority",
]

# ARTIFACT: tools/eos/workspaces/domain/source_owned_work_authority.py
# VERSION: v1.1.0-P0-CANONICAL-IAM-EVIDENCE-BINDING
# AUTHORITY BOUNDARY: Non-authorizing guard; source-owned history and live IAM.
# TENANT POSTURE: Exact tenant, principal, work item, owner and operation.
# FAIL-CLOSED POSTURE: Missing/stale/denied source or IAM witness never admits.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
