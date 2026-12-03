"""TITLE: WILSY OS Source-Owned Work Currentness Unit Certificate
VERSION: v1.1.0-P0-CANONICAL-IAM-CORRELATION-CERT
AUTHORITY: EOS source/IAM policy tests, never a permission grant.
EPITOME: Verify exact source, principal, tenant, operation, effective-dated
revocation, same-instant IAM evidence, and fail-closed source denial.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_source_owned_work_authority.py
COLLABORATION / OWNERSHIP: Source-owned currentness domain; eventual module adapters.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.1.0-P0-CANONICAL-IAM-CORRELATION-CERT additionally rejects mismatched canonical IAM subject, tenant, principal, operation, permission, and authorized-at instant without substituting all-true flags.
HISTORICAL CHANGELOG: v1.0.0-P0-SOURCE-OWNED-CURRENTNESS-CERT proves no prior
assignment, future assignment, revoked assignment, stale IAM, foreign scope,
or missing privilege can be accepted by the shared contract.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque identifiers only.
TENANT BOUNDARY: Exact tenant/actor/item/owner tuple required.
AUTHORITY BOUNDARY: Pure policy proof; not live IAM or a DB command.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from tools.eos.auth.tenant_authorization_decision_evidence import (
    TenantAuthorizationDecisionEvidence,
)
from tools.eos.workspaces.domain.source_owned_work_authority import (
    CurrentWorkAuthorityWitness,
    SourceWorkAssignment,
    WorkAssignmentStatus,
    WorkAuthorityError,
    require_current_source_work_authority,
)

NOW = datetime(2026, 12, 3, 10, 0, tzinfo=timezone.utc)
TENANT = "TENANT-SYNTHETIC-ONE"
ACTOR = "PRINCIPAL-SYNTHETIC-ONE"
ITEM = "WORK-SYNTHETIC-ONE"
OPERATION = "operations:work_item:complete"
OWNER = "OPERATIONS"


def _assignment(**changes: object) -> SourceWorkAssignment:
    """Use test-only exact scoped evidence from a hypothetical source adapter."""
    base = SourceWorkAssignment(
        source_owner=OWNER, tenant_id=TENANT, work_item_id=ITEM,
        assignment_id="ASSIGN-SYNTHETIC-001",
        assignee_principal_id=ACTOR, source_revision=2,
        authorization_subject_reference="work-currentness:TENANT-SYNTHETIC-ONE:WORK-SYNTHETIC-ONE",
        authorization_subject_fingerprint="a" * 128,
        effective_from=NOW - timedelta(days=1), effective_until=None,
        status=WorkAssignmentStatus.ACTIVE,
    )
    return replace(base, **changes)


def _evidence(**changes: object) -> TenantAuthorizationDecisionEvidence:
    """Use a synthetic canonical evidence value, never a live issuer result."""
    base = TenantAuthorizationDecisionEvidence(
        tenant_id=TENANT,
        authorization_decision_id="AUTH-SYNTHETIC-001",
        principal_id=ACTOR,
        operation=OPERATION,
        permission=OPERATION,
        business_role="tenant_owner",
        authorization_role="TENANT_MODULE_OPERATOR",
        membership_revision=3,
        role_assignment_revision=5,
        subject_reference="work-currentness:TENANT-SYNTHETIC-ONE:WORK-SYNTHETIC-ONE",
        subject_evidence_fingerprint="a" * 128,
        permission_namespace_version="SYNTHETIC-PERMISSION-V1",
        authorization_role_policy_version="SYNTHETIC-ROLE-V1",
        tenant_business_role_policy_version="SYNTHETIC-BUSINESS-V1",
        tenant_authorization_composition_version="SYNTHETIC-AUTH-V1",
        idempotency_key="synthetic-authorization-001",
        authorized_at=NOW,
    )
    return replace(base, **changes)


def _witness(**changes: object) -> CurrentWorkAuthorityWitness:
    """Model current source checks and canonical IAM evidence correlation."""
    base = CurrentWorkAuthorityWitness(
        tenant_id=TENANT, principal_id=ACTOR, source_owner=OWNER,
        work_item_id=ITEM, operation=OPERATION, permission=OPERATION,
        authorization_evidence=_evidence(), evaluated_at=NOW,
        active_membership=True, active_role_assignment=True,
        operation_eligible=True, permission_possessed=True,
        source_record_current=True, source_scope_admitted=True,
    )
    return replace(base, **changes)


def _require(assignment: SourceWorkAssignment, witness: CurrentWorkAuthorityWitness,
             **changes: object) -> None:
    """Execute the same exact authority-coordinate conjunction as an adapter."""
    args: dict[str, object] = {
        "tenant_id": TENANT, "principal_id": ACTOR, "work_item_id": ITEM,
        "source_owner": OWNER, "operation": OPERATION, "evaluated_at": NOW,
    }
    args.update(changes)
    require_current_source_work_authority(assignment, witness, **args)


def _denied(code: str, assignment: SourceWorkAssignment,
            witness: CurrentWorkAuthorityWitness, **changes: object) -> None:
    """Require the expected explicit denial, not an arbitrary exception."""
    with pytest.raises(WorkAuthorityError) as caught:
        _require(assignment, witness, **changes)
    assert caught.value.code == code


def test_current_verified_assignment_and_exact_iam_can_pass_guard() -> None:
    """A source-aligned current witness is the only structurally valid case."""
    assert _require(_assignment(), _witness()) is None


@pytest.mark.parametrize("field,value", [
    ("tenant_id", "TENANT-SYNTHETIC-TWO"),
    ("work_item_id", "WORK-SYNTHETIC-TWO"),
    ("source_owner", "LEGAL"),
    ("assignee_principal_id", "PRINCIPAL-SYNTHETIC-TWO"),
])
def test_assignment_cross_scope_denied(field: str, value: str) -> None:
    """Foreign tenant/worker/source items cannot be disclosed or executed."""
    _denied("WORK_CURRENTNESS_SCOPE_DENIED", _assignment(**{field: value}), _witness())


@pytest.mark.parametrize("field,value", [
    ("tenant_id", "TENANT-SYNTHETIC-TWO"),
    ("work_item_id", "WORK-SYNTHETIC-TWO"),
    ("source_owner", "CRM"),
    ("principal_id", "PRINCIPAL-SYNTHETIC-TWO"),
    ("operation", "operations:work_item:read"),
])
def test_witness_cross_scope_denied(field: str, value: str) -> None:
    """A valid assignment cannot inherit another IAM witness's authority."""
    _denied("WORK_CURRENTNESS_SCOPE_DENIED", _assignment(), _witness(**{field: value}))


@pytest.mark.parametrize("flag", [
    "active_membership", "active_role_assignment", "operation_eligible",
    "permission_possessed", "source_record_current", "source_scope_admitted",
])
def test_any_missing_current_authority_denies(flag: str) -> None:
    """Authority is a full conjunction, never just a previous assignment."""
    _denied("WORK_EXECUTION_AUTHORITY_DENIED", _assignment(), _witness(**{flag: False}))


def test_witness_from_previous_instant_is_stale() -> None:
    """A read-time IAM check cannot be reused as a command-time grant."""
    _denied("WORK_AUTHORITY_WITNESS_STALE", _assignment(),
            _witness(evaluated_at=NOW - timedelta(microseconds=1)))


@pytest.mark.parametrize("changes", [
    {"effective_from": NOW + timedelta(seconds=1)},
    {"effective_until": NOW},
    {"status": WorkAssignmentStatus.SUPERSEDED},
    {"status": WorkAssignmentStatus.REVOKED, "revoked_at": NOW},
])
def test_future_expired_superseded_or_revoked_assignment_denied(changes: dict) -> None:
    """The half-open interval and durable revocation status deny execution."""
    _denied("WORK_ASSIGNMENT_NOT_CURRENT", _assignment(**changes), _witness())


@pytest.mark.parametrize("changes,code", [
    ({"source_revision": 0}, "WORK_ASSIGNMENT_REVISION_INVALID"),
    ({"source_revision": True}, "WORK_ASSIGNMENT_REVISION_INVALID"),
    ({"effective_from": NOW}, "WORK_REVOCATION_BEFORE_START"),
])
def test_corrupt_assignment_cannot_be_admitted(changes: dict, code: str) -> None:
    """Invalid version and impossible chronology fail before command admission."""
    if "effective_from" in changes:
        changes = {**changes, "status": WorkAssignmentStatus.REVOKED,
                   "revoked_at": NOW - timedelta(seconds=1)}
    with pytest.raises(WorkAuthorityError) as caught:
        _assignment(**changes)
    assert caught.value.code == code


def test_missing_evidence_and_pseudo_tenant_denied() -> None:
    """No fallback to creator, Owner, global tenant or a missing witness."""
    _denied("WORK_CURRENTNESS_EVIDENCE_REQUIRED", _assignment(), None)
    with pytest.raises(WorkAuthorityError) as caught:
        _assignment(tenant_id="GLOBAL_ROOT")
    assert caught.value.code == "WORK_ASSIGNMENT_TENANT_INVALID"


def test_execution_never_mutates_source_or_witness() -> None:
    """The shared policy contract cannot manufacture canonical evidence."""
    assignment, witness = _assignment(), _witness()
    before = (assignment, witness)
    _require(assignment, witness)
    assert (assignment, witness) == before



@pytest.mark.parametrize("changes", [
    {"tenant_id": "TENANT-SYNTHETIC-TWO"},
    {"principal_id": "PRINCIPAL-SYNTHETIC-TWO"},
    {"operation": "operations:work_item:read"},
    {"permission": "operations:work_item:read"},
    {"subject_reference": "work-currentness:OTHER"},
    {"subject_evidence_fingerprint": "b" * 128},
])
def test_canonical_iam_decision_scope_and_subject_must_match(changes: dict) -> None:
    """Boolean authority claims cannot stand in for correlated EOS issuance."""
    _denied("WORK_CANONICAL_IAM_CORRELATION_DENIED", _assignment(),
            _witness(authorization_evidence=_evidence(**changes)))


def test_canonical_iam_decision_must_be_issued_for_execution_instant() -> None:
    """Even a correct principal and subject cannot reuse stale IAM evidence."""
    _denied("WORK_AUTHORITY_WITNESS_STALE", _assignment(),
            _witness(authorization_evidence=_evidence(
                authorized_at=NOW - timedelta(seconds=1))))


def test_missing_canonical_iam_object_denied() -> None:
    """No fallback to self-asserted truth flags or untyped IAM payloads."""
    with pytest.raises(WorkAuthorityError) as caught:
        _witness(authorization_evidence=None)
    assert caught.value.code == "WORK_CANONICAL_IAM_EVIDENCE_REQUIRED"


def test_mismatched_assignment_subject_denied() -> None:
    """The source-owned assignment subject must match the issued IAM subject."""
    _denied("WORK_CANONICAL_IAM_CORRELATION_DENIED",
            _assignment(authorization_subject_fingerprint="c" * 128), _witness())


# ARTIFACT: tests/unit/test_source_owned_work_authority.py
# VERSION: v1.1.0-P0-CANONICAL-IAM-CORRELATION-CERT
# AUTHORITY BOUNDARY: Synthetic policy tests, not IAM assignment or execution.
# TENANT POSTURE: Exact synthetic isolation only.
# FAIL-CLOSED POSTURE: Stale, revoked, foreign, absent and false proof denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
