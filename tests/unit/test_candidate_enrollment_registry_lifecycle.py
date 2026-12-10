"""TITLE: WILSY EOS candidate enrollment lifecycle registry tests.
VERSION: v1.1.0-APPROVAL-POLICY-BOUND-TESTS
AUTHORITY: Engineering verification of CandidateEnrollmentRegistry only.
EPITOME: Exercise maker-checker rejection and policy-bounded renewal using
    deterministic collection doubles; real Mongo transaction certification is separate.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_enrollment_registry_lifecycle.py
COLLABORATION / OWNERSHIP: CandidateEnrollmentRegistry and HR IAM controller owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: v1.1.0-APPROVAL-POLICY-BOUND-TESTS adds approval policy-boundary and missing-policy regression cases; exercises trusted-policy enforcement for approval and renewal.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic identifiers and evidence digests only.
TENANT BOUNDARY: Exact tenant/candidate/principal predicates are asserted.
AUTHORITY BOUNDARY: Tests do not grant IAM, authenticate callers or issue credentials.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from datetime import datetime, timedelta, timezone

import pytest

from tools.eos.saas.hr.candidate_enrollment_registry import (
    CandidateEnrollmentConflict,
    CandidateEnrollmentRegistry,
)


TENANT = "tenant-test"
CANDIDATE = "candidate-test"
PRINCIPAL = "candidate-principal"
MAKER = "hr-maker"
CHECKER = "hr-checker"


class Session:
    """Minimal caller-owned transaction marker for isolated registry tests."""

    in_transaction = True


class Current:
    """Deterministic compare-and-swap collection double."""

    def __init__(self, row):
        self.row = dict(row)
        self.query = None
        self.update = None

    def find_one_and_update(self, query, update, *, return_document, session):
        assert session.in_transaction
        self.query = query
        self.update = update
        if any(self.row.get(key) != value for key, value in query.items()
               if not isinstance(value, dict)):
            return None
        for key, condition in query.items():
            if isinstance(condition, dict) and "$nin" in condition:
                if self.row.get(key) in condition["$nin"]:
                    return None
            if isinstance(condition, dict) and "$gt" in condition:
                if self.row.get(key) is None or self.row[key] <= condition["$gt"]:
                    return None
        self.row.update(update.get("$set", {}))
        self.row["revision"] += update.get("$inc", {}).get("revision", 0)
        return dict(self.row)


class Events:
    """Capture immutable event append calls without simulating persistence."""

    def __init__(self):
        self.rows = []

    def insert_one(self, row, *, session):
        assert session.in_transaction
        self.rows.append(dict(row))


def registry(state="PENDING"):
    row = {
        "tenant_id": TENANT,
        "candidate_id": CANDIDATE,
        "principal_id": PRINCIPAL,
        "role": "CANDIDATE",
        "state": state,
        "approval_state": "APPROVED" if state == "ACTIVE" else "PENDING",
        "revision": 2 if state == "ACTIVE" else 1,
        "subject_binding_sha3_512": "a" * 128,
        "enrollment_evidence_sha3_512": "b" * 128,
        "enrolled_by_principal_id": MAKER,
        "approved_by_principal_id": MAKER if state == "ACTIVE" else None,
        "revoked_at": None,
        "valid_until": datetime.now(timezone.utc) + timedelta(days=10) if state == "ACTIVE" else None,
    }
    current, events = Current(row), Events()
    return CandidateEnrollmentRegistry(current, events), current, events



def test_approve_requires_and_enforces_trusted_tenant_policy_bound():
    service, current, events = registry()
    now = datetime.now(timezone.utc)
    valid_until = now + timedelta(days=20)
    policy_limit = now + timedelta(days=30)

    result = service.approve(
        tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
        actor_id=CHECKER, expected_revision=1,
        verified_subject_binding_sha3_512="a" * 128,
        verified_enrollment_evidence_sha3_512="b" * 128,
        valid_until=valid_until, policy_max_valid_until=policy_limit,
        session=Session(),
    )

    assert result["state"] == "ACTIVE"
    assert result["approval_state"] == "APPROVED"
    assert result["revision"] == 2
    assert current.query["enrolled_by_principal_id"] == {"$nin": [CHECKER, PRINCIPAL, None]}
    assert len(events.rows) == 1
    assert events.rows[0]["action"] == "APPROVE"


def test_approve_denies_validity_beyond_trusted_tenant_policy():
    service, current, events = registry()
    now = datetime.now(timezone.utc)
    with pytest.raises(CandidateEnrollmentConflict, match="VALIDITY_INVALID"):
        service.approve(
            tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
            actor_id=CHECKER, expected_revision=1,
            verified_subject_binding_sha3_512="a" * 128,
            verified_enrollment_evidence_sha3_512="b" * 128,
            valid_until=now + timedelta(days=31),
            policy_max_valid_until=now + timedelta(days=30), session=Session(),
        )
    assert events.rows == []


def test_approve_rejects_missing_policy_bound():
    service, current, events = registry()
    now = datetime.now(timezone.utc)
    with pytest.raises(CandidateEnrollmentConflict, match="VALIDITY_INVALID"):
        service.approve(
            tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
            actor_id=CHECKER, expected_revision=1,
            verified_subject_binding_sha3_512="a" * 128,
            verified_enrollment_evidence_sha3_512="b" * 128,
            valid_until=now + timedelta(days=10),
            policy_max_valid_until=None, session=Session(),
        )
    assert events.rows == []


def test_reject_requires_independent_checker_and_appends_audit_event():
    service, current, events = registry()

    result = service.reject(
        tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
        actor_id=CHECKER, expected_revision=1, session=Session(),
    )

    assert result["state"] == "REJECTED"
    assert result["approval_state"] == "REJECTED"
    assert result["revision"] == 2
    assert current.query["tenant_id"] == TENANT
    assert current.query["candidate_id"] == CANDIDATE
    assert current.query["principal_id"] == PRINCIPAL
    assert current.query["enrolled_by_principal_id"] == {"$nin": [CHECKER, None]}
    assert len(events.rows) == 1
    assert events.rows[0]["action"] == "REJECT"
    assert events.rows[0]["actor_principal_id"] == CHECKER


def test_reject_denies_stale_revision_without_audit_event():
    service, current, events = registry()
    with pytest.raises(CandidateEnrollmentConflict, match="REVISION_INVALID"):
        service.reject(
            tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
            actor_id=CHECKER, expected_revision=2, session=Session(),
        )
    assert events.rows == []


def test_renew_requires_distinct_checker_and_trusted_policy_bound():
    service, current, events = registry("ACTIVE")
    now = datetime.now(timezone.utc)
    valid_until = now + timedelta(days=20)
    policy_limit = now + timedelta(days=30)

    result = service.renew(
        tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
        actor_id=CHECKER, expected_revision=2, valid_until=valid_until,
        policy_max_valid_until=policy_limit, session=Session(),
    )

    assert result["revision"] == 3
    assert result["state"] == "ACTIVE"
    assert current.query["approved_by_principal_id"] == {"$nin": [CHECKER, None]}
    assert current.query["enrolled_by_principal_id"] == {"$nin": [CHECKER, None]}
    assert current.query["valid_until"]["$gt"] < valid_until
    assert len(events.rows) == 1
    assert events.rows[0]["action"] == "RENEW"
    assert events.rows[0]["valid_until"] == valid_until.isoformat()


def test_renew_denies_date_beyond_trusted_tenant_policy():
    service, current, events = registry("ACTIVE")
    now = datetime.now(timezone.utc)
    with pytest.raises(CandidateEnrollmentConflict, match="VALIDITY_INVALID"):
        service.renew(
            tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
            actor_id=CHECKER, expected_revision=2,
            valid_until=now + timedelta(days=31),
            policy_max_valid_until=now + timedelta(days=30), session=Session(),
        )
    assert events.rows == []


# ARTIFACT: tests/unit/test_candidate_enrollment_registry_lifecycle.py
# VERSION: v1.1.0-APPROVAL-POLICY-BOUND-TESTS
# AUTHORITY BOUNDARY: Isolated registry behavior only; no runtime IAM proof.
# TENANT POSTURE: Exact tenant/candidate/principal predicates asserted.
# FAIL-CLOSED POSTURE: Stale revisions and out-of-policy dates deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
