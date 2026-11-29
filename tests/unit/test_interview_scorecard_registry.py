"""TITLE: WILSY HR09 immutable interview scorecard registry tests.
VERSION: v1.1.0-HR09-PAGED-REGISTRY-CONTRACT
AUTHORITY: WILSY OS Core Governance.
EPITOME: Certify exact-tenant review records, evidence metadata, idempotency
         replay and immutable source readback without granting hiring decisions.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_interview_scorecard_registry.py
COLLABORATION / OWNERSHIP: Isolated contract for canonical Python scorecard registry.
CERTIFICATION / UPDATE DATE: 2026-11-29.
CHANGELOG:
  v1.1.0-HR09-PAGED-REGISTRY-CONTRACT asserts bounded count, correct paging and exact scorecard readback under tenant scope.
  v1.0.0-HR09-REGISTRY-CONTRACT — Covers rubric validation, replay, tenant
  isolation, one reviewer per candidate revision, and snapshot integrity.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic scorecards only; no applicant PII.
TENANT BOUNDARY: Tenant-first keys are asserted in all registry operations.
AUTHORITY BOUNDARY: Router owns IAM and verified evidence admission.
FINANCIAL AUTHORITY BOUNDARY: No payroll or payment.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime

import pytest

from tools.eos.saas.hr.interview_scorecard_registry import (
    InterviewScorecardRegistry, InterviewScorecardError, InterviewScorecardConflict,
)

SCORES = {
    "role_competence": 4,
    "problem_solving": 5,
    "communication": 4,
    "professional_conduct": 5,
}
EVIDENCE = "candidate-evidence://EVD-INTERVIEW-1/VER-1"


class _Cursor:
    """Bounded sorted in-memory query cursor for read contract checks."""

    def __init__(self, rows):
        self.rows = rows

    def sort(self, fields):
        for field, direction in reversed(fields):
            self.rows.sort(key=lambda item: item[field], reverse=(direction < 0))
        return self

    def skip(self, count):
        self.rows = self.rows[count:]
        return self

    def limit(self, count):
        self.rows = self.rows[:count]
        return self

    def __iter__(self):
        return iter(self.rows)


class _Collection:
    """Deterministic Mongo-shaped unit double; replica tests remain separate."""

    def __init__(self, *, unique_by):
        self.rows = []
        self.unique_by = tuple(unique_by)
        self.indexes = []

    def create_index(self, fields, **kwargs):
        self.indexes.append((fields, kwargs))

    def insert_one(self, row, *, session):
        assert session is not None
        key = tuple(row.get(field) for field in self.unique_by)
        assert all(tuple(old.get(field) for field in self.unique_by) != key for old in self.rows)
        self.rows.append(deepcopy(row))

    def find_one(self, predicate, *, session):
        assert session is not None
        return next((deepcopy(row) for row in self.rows if all(
            row.get(field) == value for field, value in predicate.items()
        )), None)

    def count_documents(self, predicate, *, session):
        assert session is not None
        return sum(all(row.get(field) == value for field, value in predicate.items()) for row in self.rows)

    def find(self, predicate, *, projection, session):
        assert session is not None and projection == {"_id": False}
        return _Cursor([deepcopy(row) for row in self.rows if all(
            row.get(field) == value for field, value in predicate.items()
        )])


def _fixture():
    records = _Collection(unique_by=("tenant_id", "scorecard_id"))
    events = _Collection(unique_by=("tenant_id", "idempotency_key"))
    InterviewScorecardRegistry.ensure_indexes(records, events)
    return InterviewScorecardRegistry(records, events), records, events, object()


def _data(**changes):
    return {
        "tenant_id": "tenant-A",
        "candidate_id": "CND-A",
        "candidate_revision": 3,
        "reviewer_principal_id": "interviewer-A",
        "idempotency_key": "interview-A-1",
        "scores": SCORES,
        "evidence_reference": EVIDENCE,
        "evidence_fingerprint": "a" * 128,
        **changes,
    }


def test_immutable_rubric_and_tenant_scoped_readback():
    """Write one rubric and retrieve exact immutable evidence only for its tenant."""
    registry, records, events, tx = _fixture()
    saved = registry.record(**_data(), session=tx)
    assert saved["scorecard_id"].startswith("ISC-")
    assert saved["candidate_revision"] == 3
    assert saved["scores"] == SCORES
    assert isinstance(saved["created_at"], str)
    assert len(records.rows) == len(events.rows) == 1
    assert "candidate_profile_reference" not in records.rows[0]
    assert "notes" not in events.rows[0]
    assert registry.get(
        tenant_id="tenant-A", candidate_id="CND-A",
        scorecard_id=saved["scorecard_id"], session=tx,
    ) == saved
    assert registry.list_candidate(
        tenant_id="tenant-A", candidate_id="CND-A", limit=50, offset=0, session=tx,
    ) == ([saved], 1)
    assert registry.list_candidate(
        tenant_id="tenant-A", candidate_id="CND-A", limit=50, offset=1, session=tx,
    ) == ([], 1)
    assert registry.list_candidate(
        tenant_id="tenant-B", candidate_id="CND-A", limit=50, offset=0, session=tx,
    ) == ([], 0)
    assert registry.list_candidate(
        tenant_id="tenant-A", candidate_id="CND-B", limit=50, offset=0, session=tx,
    ) == ([], 0)
    assert records.indexes and events.indexes


def test_exact_replay_and_divergent_command():
    """Same-key retries never create duplicate scorecards or permit changed scores."""
    registry, records, events, tx = _fixture()
    saved = registry.record(**_data(), session=tx)
    assert registry.record(**_data(), session=tx) == saved
    with pytest.raises(InterviewScorecardConflict) as error:
        registry.record(**_data(scores={**SCORES, "role_competence": 2}), session=tx)
    assert error.value.code == "INTERVIEW_DIVERGENT_REPLAY"
    with pytest.raises(InterviewScorecardConflict):
        registry.record(**_data(reviewer_principal_id="interviewer-B"), session=tx)
    assert len(records.rows) == len(events.rows) == 1


def test_unstructured_personal_details_and_incomplete_scores_are_rejected():
    """No free-text or fabricated extra rubric criteria can enter immutable custody."""
    registry, records, events, tx = _fixture()
    for scores in (
        {"role_competence": 3},
        {**SCORES, "applicant_medical_status": 5},
        {**SCORES, "communication": True},
        {**SCORES, "problem_solving": 6},
    ):
        with pytest.raises(InterviewScorecardError):
            registry.record(**_data(scores=scores), session=tx)
    with pytest.raises(InterviewScorecardError):
        registry.record(**_data(evidence_reference="unverified-document"), session=tx)
    with pytest.raises(InterviewScorecardError):
        registry.record(**_data(candidate_revision=0), session=tx)
    with pytest.raises(InterviewScorecardError):
        registry.record(**_data(), session=None)
    assert records.rows == events.rows == []


def test_scorecard_integrity_detects_tampered_ratings():
    """Source read must not present an altered assessment as verified truth."""
    registry, records, _, tx = _fixture()
    registry.record(**_data(), session=tx)
    records.rows[0]["scores"]["communication"] = 1
    with pytest.raises(InterviewScorecardError) as error:
        registry.list_candidate(tenant_id="tenant-A", candidate_id="CND-A", limit=50, offset=0, session=tx)
    assert error.value.code == "INTERVIEW_RECORD_FINGERPRINT_MISMATCH"


# ARTIFACT: tests/unit/test_interview_scorecard_registry.py
# VERSION: v1.1.0-HR09-PAGED-REGISTRY-CONTRACT
# AUTHORITY BOUNDARY: Registry unit tests only; no IAM grants.
# TENANT POSTURE: Verified exact-tenant persistence isolation.
# FAIL-CLOSED POSTURE: Incomplete rubric, divergent replay and tampering reject.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
