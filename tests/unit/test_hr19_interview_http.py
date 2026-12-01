"""TITLE: WILSY HR19 guarded interview HTTP command tests.
VERSION: v1.1.0-HR19-CURRENT-PANEL-SOURCE-REGRESSION
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify source, panel, and scorecard gates before interview mutation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_interview_http.py
COLLABORATION / OWNERSHIP: tools.eos.api.interview_session_router.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-HR19-CURRENT-PANEL-SOURCE-REGRESSION asserts current reviewer authority rejection through exact source admission and retains independent scorecard completion gates.\nHISTORICAL CHANGELOG: v1.0.0-HR19-AUTHORITY-HTTP-UNIT tests direct operation denial
    and current reviewer scorecard conditions without pretending to test IAM.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic identity and source records; no applicant PII.
TENANT BOUNDARY: Exact context tenant is passed to all source reads/commands.
AUTHORITY BOUNDARY: The HTTP authentication dependency itself is not bypassed
    in production; direct-call tests exercise post-admission business conditions.
FINANCIAL AUTHORITY BOUNDARY: No hiring payment authorization.
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace

from fastapi import HTTPException
import pytest

from tools.eos.api import interview_session_router as route
from tools.eos.saas.domain.hiring_lifecycle import CandidateStage
from tools.eos.saas.domain.headcount_requisition import RequisitionStatus

IDENTITY = SimpleNamespace(identity_id="reviewer-A")
CONTEXT = SimpleNamespace(tenant_id="tenant-A", identity=IDENTITY)


class FakeHiring:
    """Expose current source candidate state for command admission."""

    def get_candidate(self, *, tenant_id, candidate_id, session):
        """Assert transaction-bound exact tenant and return source candidate."""
        assert tenant_id == "tenant-A" and candidate_id == "CND-A" and session is not None
        return SimpleNamespace(
            stage=CandidateStage.INTERVIEW, revision=3, requisition_id="REQ-A",
        )


class FakeRequisitions:
    """Expose approved exact-tenant headcount for candidate admission."""

    def get(self, *, tenant_id, requisition_id, session):
        """Assert no alternate tenant or requisition is inferred."""
        assert tenant_id == "tenant-A" and requisition_id == "REQ-A"
        return SimpleNamespace(status=RequisitionStatus.APPROVED)


class FakeSessions:
    """Provide a fixed source-owned interview record for transition tests."""

    def __init__(self, panel=None, creator="reviewer-A"):
        """Initialize a source record without email, credentials or PII."""
        self.panel = panel or ["reviewer-A"]
        self.creator = creator
        self.transitions = []

    def get(self, *, tenant_id, interview_id, session):
        """Project only exact tenant/candidate source evidence."""
        assert tenant_id == "tenant-A" and interview_id == "IVS-" + "A" * 32
        return {
            "tenant_id": tenant_id, "interview_id": interview_id,
            "candidate_id": "CND-A", "requisition_id": "REQ-A",
            "candidate_revision": 3,
            "created_by_principal_id": self.creator,
            "booking": {"panel_principal_ids": self.panel},
            "revision": 4, "status": "IN_PROGRESS",
        }

    def transition(self, **kwargs):
        """Record the authorized command only after all gates pass."""
        self.transitions.append(kwargs)
        return {"interview_id": kwargs["interview_id"], "revision": 5,
                "tenant_id": kwargs["tenant_id"], "status": kwargs["target_status"]}


def body(status="COMPLETED"):
    """Construct strict exact-revision HTTP command without authority fields."""
    return route.InterviewTransition(
        expected_revision=4, target_status=status, reason_code="session-finished",
    )


def _invoke(monkeypatch, sessions, db):
    """Run post-dependency command in synthetic authenticated transaction."""
    def execute(callback, *, mutate):
        assert mutate is True
        return callback(sessions, FakeHiring(), FakeRequisitions(), object())

    monkeypatch.setattr(route, "_source_transaction", execute)
    monkeypatch.setattr(route, "get_database", lambda: db)
    return asyncio.run(route.transition_interview(
        candidate_id="CND-A", interview_id="IVS-" + "A" * 32,
        body=body(), idempotency_key="complete-CND-A-4",
        context=CONTEXT,
    ))


def test_complete_fails_without_source_scorecard(monkeypatch):
    """A panel member cannot complete an interview without score evidence."""
    class MissingScorecards:
        """Return an authoritative empty exact-tenant reviewer match."""

        def find_one(self, query, *, session):
            """Enforce current candidate revision and exact actor matching."""
            assert query == {
                "tenant_id": "tenant-A", "candidate_id": "CND-A",
                "candidate_revision": 3, "reviewer_principal_id": "reviewer-A",
            }
            assert session is not None
            return None

    sessions = FakeSessions()
    with pytest.raises(HTTPException) as error:
        _invoke(monkeypatch, sessions, {route.SCORECARD_COLLECTION: MissingScorecards()})
    assert error.value.status_code == 409
    assert error.value.detail == "INTERVIEW_CURRENT_REVIEWER_SCORECARD_REQUIRED"
    assert not sessions.transitions


def test_complete_accepts_verified_current_reviewer_scorecard(monkeypatch):
    """Completion is admitted only after exact reviewer evidence verification."""
    class StoredScorecards:
        """Expose a synthetic current scorecard reference."""

        def find_one(self, query, *, session):
            """Return no applicant PII from evidence lookup."""
            assert query["candidate_revision"] == 3
            return {"scorecard_id": "ISC-" + "F" * 32}

    class VerifiedScorecards:
        """Simulate canonical digest-verifying registry after authenticated gate."""

        def __init__(self, records, events):
            """Accept injected exact-tenant persistence collections."""
            assert records is not None and events is not None

        def get(self, *, tenant_id, candidate_id, scorecard_id, session):
            """Return only the checked current actor and candidate revision."""
            assert tenant_id == "tenant-A" and candidate_id == "CND-A"
            return {"candidate_revision": 3, "reviewer_principal_id": "reviewer-A"}

    monkeypatch.setattr(route, "InterviewScorecardRegistry", VerifiedScorecards)
    sessions = FakeSessions()
    response = _invoke(monkeypatch, sessions, {
        route.SCORECARD_COLLECTION: StoredScorecards(),
        route.SCORECARD_EVENTS: object(),
    })
    assert response["status"] == "COMPLETED"
    assert len(sessions.transitions) == 1
    assert sessions.transitions[0]["tenant_id"] == "tenant-A"


def test_panel_member_cannot_mutate_another_panel(monkeypatch):
    """Candidate transition IAM cannot bypass interview panel assignment."""
    sessions = FakeSessions(panel=["reviewer-B"], creator="reviewer-B")

    def execute(callback, *, mutate):
        """Supply current role-bound source to the post-auth command."""
        return callback(sessions, FakeHiring(), FakeRequisitions(), object())

    monkeypatch.setattr(route, "_source_transaction", execute)
    with pytest.raises(HTTPException) as error:
        asyncio.run(route.transition_interview(
            candidate_id="CND-A", interview_id="IVS-" + "A" * 32,
            body=body("CANCELLED"), idempotency_key="cancel-CND-A-4",
            context=CONTEXT,
        ))
    assert error.value.status_code == 403
    assert not sessions.transitions


def test_reject_unverified_panel_source_before_any_create(monkeypatch):
    """A browser cannot assign unverified second principals by request body."""
    start = datetime(2027, 1, 2, 10, tzinfo=timezone.utc)
    proposal = route.InterviewBooking(
        interview_type="STRUCTURED", channel="VIDEO",
        location_reference="approved-reference",
        starts_at=start, ends_at=start + timedelta(minutes=60),
        panel_principal_ids=["reviewer-B"],
        competency_codes=["role_competence"],
    )
    route._admit_panel(proposal, IDENTITY.identity_id)
    monkeypatch.setattr(route, "get_database", lambda: object())

    def deny(**kwargs):
        """Reject missing independently held IAM without inserting assignments."""
        assert kwargs["tenant_id"] == "tenant-A"
        assert kwargs["principal_ids"] == ["reviewer-B"]
        raise route.InterviewPanelDenied()

    monkeypatch.setattr(route, "verify_interview_panel", deny)
    with pytest.raises(HTTPException) as error:
        route._verify_panel_current(proposal, "tenant-A", object())
    assert error.value.status_code == 403
    assert error.value.detail == "INTERVIEW_PANEL_AUTHORITY_DENIED"


# ARTIFACT: tests/unit/test_hr19_interview_http.py
# VERSION: v1.1.0-HR19-CURRENT-PANEL-SOURCE-REGRESSION
# AUTHORITY BOUNDARY: Post-IAM business logic only; live identity separate.
# TENANT POSTURE: Exact tenant, candidate and revision source predicates.
# FAIL-CLOSED POSTURE: Missing scorecard and foreign panel reject without mutation.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
