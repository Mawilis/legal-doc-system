"""TITLE: WILSY EOS candidate enrollment policy registry regression.
VERSION: v1.0.0-CANDIDATE-ENROLLMENT-POLICY-TEST
AUTHORITY: Deterministic in-memory transaction fixtures only.
EPITOME: Verify tenant policy proposal, maker/checker, CAS and currentness.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_enrollment_policy_registry.py
COLLABORATION / OWNERSHIP: Candidate enrollment policy registry.
CERTIFICATION / UPDATE DATE: 2026-12-15.
CHANGELOG: v1.0.0-CANDIDATE-ENROLLMENT-POLICY-TEST covers approved policy readback, stale revision, independent checker, rejection and expiry.
COMPLIANCE: POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic tenant and principals; no provider credentials.
TENANT BOUNDARY: Exact tenant policy lookup.
AUTHORITY BOUNDARY: Policy only; no candidate or IAM admission.
FINANCIAL AUTHORITY BOUNDARY: No financial execution authority is exercised by this test.
"""
from copy import deepcopy
from datetime import datetime, timedelta, timezone

import pytest

from tools.eos.saas.hr.candidate_enrollment_policy_registry import (
    CandidateEnrollmentPolicyConflict, CandidateEnrollmentPolicyError,
    CandidateEnrollmentPolicyRegistry,
)

NOW = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)


class Session:
    in_transaction = True


class Collection:
    def __init__(self):
        self.rows = []
        self.indexes = []

    def create_index(self, *args, **kwargs):
        self.indexes.append((args, kwargs))

    def _matches(self, row, query):
        for key, expected in query.items():
            actual = row
            for part in key.split("."):
                actual = actual.get(part) if isinstance(actual, dict) else None
            if isinstance(expected, dict) and "$ne" in expected:
                if actual == expected["$ne"]:
                    return False
            elif actual != expected:
                return False
        return True

    def find_one(self, query, session=None):
        row = next((x for x in self.rows if self._matches(x, query)), None)
        return deepcopy(row) if row is not None else None

    def insert_one(self, row, session=None):
        self.rows.append(deepcopy(row))
        return type("Result", (), {"inserted_id": len(self.rows)})()

    def find_one_and_update(self, query, update, return_document=None, session=None):
        for row in self.rows:
            if self._matches(row, query):
                row.update(deepcopy(update.get("$set", {})))
                for key, amount in update.get("$inc", {}).items():
                    row[key] = row.get(key, 0) + amount
                return deepcopy(row)
        return None


def setup():
    policies, events = Collection(), Collection()
    return CandidateEnrollmentPolicyRegistry(policies, events), policies, events


def propose(registry, *, actor="maker-A", expected_revision=None, days=14):
    return registry.propose(
        tenant_id="tenant-A", actor_id=actor, max_validity_days=days,
        policy_valid_from=NOW - timedelta(days=1),
        policy_valid_until=NOW + timedelta(days=365),
        reason="Approved candidate portal enrollment duration policy",
        expected_revision=expected_revision, session=Session(),
    )


def test_policy_requires_independent_checker_and_supports_current_readback():
    registry, policies, events = setup()
    pending = propose(registry)
    assert pending["revision"] == 1 and pending["active"] is None
    with pytest.raises(CandidateEnrollmentPolicyConflict, match="MAKER_CHECKER"):
        registry.approve(
            tenant_id="tenant-A", actor_id="maker-A", expected_revision=1,
            decision="APPROVE", reason="Attempted self approval is forbidden",
            session=Session(),
        )
    approved = registry.approve(
        tenant_id="tenant-A", actor_id="checker-A", expected_revision=1,
        decision="APPROVE", reason="Independent policy approval completed",
        session=Session(),
    )
    assert approved["revision"] == 2 and approved["pending"] is None
    current = registry.current(tenant_id="tenant-A", session=Session(), now=NOW)
    assert current["max_validity_days"] == 14
    assert current["approved_by_principal_id"] == "checker-A"
    assert len(events.rows) == 2


def test_policy_requires_current_approved_record_and_exact_tenant():
    registry, _, _ = setup()
    propose(registry)
    with pytest.raises(CandidateEnrollmentPolicyError, match="NOT_APPROVED"):
        registry.current(tenant_id="tenant-A", session=Session(), now=NOW)
    registry.approve(
        tenant_id="tenant-A", actor_id="checker-A", expected_revision=1,
        decision="APPROVE", reason="Independent policy approval completed",
        session=Session(),
    )
    with pytest.raises(CandidateEnrollmentPolicyError, match="NOT_APPROVED"):
        registry.current(tenant_id="tenant-B", session=Session(), now=NOW)


def test_policy_proposal_is_revisioned_and_rejection_does_not_replace_active():
    registry, _, _ = setup()
    propose(registry)
    registry.approve(
        tenant_id="tenant-A", actor_id="checker-A", expected_revision=1,
        decision="APPROVE", reason="Independent policy approval completed",
        session=Session(),
    )
    proposed = propose(registry, actor="maker-B", expected_revision=2, days=30)
    assert proposed["revision"] == 3
    rejected = registry.approve(
        tenant_id="tenant-A", actor_id="checker-B", expected_revision=3,
        decision="REJECT", reason="Policy revision rejected after review",
        session=Session(),
    )
    assert rejected["revision"] == 4
    assert rejected["active"]["max_validity_days"] == 14
    assert registry.current(tenant_id="tenant-A", session=Session(), now=NOW)["max_validity_days"] == 14


def test_stale_revision_and_expired_policy_deny():
    registry, _, _ = setup()
    propose(registry)
    with pytest.raises(CandidateEnrollmentPolicyConflict, match="STALE_REVISION"):
        propose(registry, actor="maker-B", expected_revision=9)
    registry.approve(
        tenant_id="tenant-A", actor_id="checker-A", expected_revision=1,
        decision="APPROVE", reason="Independent policy approval completed",
        session=Session(),
    )
    with pytest.raises(CandidateEnrollmentPolicyError, match="NOT_CURRENT"):
        registry.current(
            tenant_id="tenant-A", session=Session(),
            now=NOW + timedelta(days=366),
        )


def test_policy_requires_timezone_aware_proposal_window_and_bounded_days():
    registry, _, _ = setup()
    with pytest.raises(CandidateEnrollmentPolicyError, match="MAX_DAYS"):
        propose(registry, days=0)
    with pytest.raises(CandidateEnrollmentPolicyError, match="VALID_FROM"):
        registry.propose(
            tenant_id="tenant-A", actor_id="maker-A", max_validity_days=14,
            policy_valid_from=datetime(2026, 12, 9),
            policy_valid_until=NOW + timedelta(days=365),
            reason="Approved candidate portal enrollment duration policy",
            expected_revision=None, session=Session(),
        )


# ARTIFACT: tests/unit/test_candidate_enrollment_policy_registry.py
# VERSION: v1.0.0-CANDIDATE-ENROLLMENT-POLICY-TEST
# AUTHORITY BOUNDARY: Policy registry tests only; no candidate IAM writes.
# FAIL-CLOSED POSTURE: Missing, stale, self-approved or expired policy denies.
# TENANT POSTURE: Exact tenant isolation under synthetic test authority.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
