"""TITLE: WILSY HR19 assigned interview My Work source tests.
VERSION: v1.1.0-HR19-MY-WORK-ROUND-SCORE-QUEUE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify current reviewer and checker task ownership, source readiness,
    tenant separation and no inferred candidate work.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_interview_my_work_projection.py
COLLABORATION / OWNERSHIP: Interview My Work read-only registry adapter.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-HR19-MY-WORK-ROUND-SCORE-QUEUE checks assigned-only
    attendance, scorecard, recommendation and independent checker actions.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque records, no applicant PII.
TENANT BOUNDARY: Exact tenant and principal are mandatory for every task.
AUTHORITY BOUNDARY: Source projection cannot create role assignments.
FINANCIAL AUTHORITY BOUNDARY: No offer or payment execution.
"""
from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace

from tools.eos.saas.hr import interview_my_work_projection as source


class Cursor:
    """Bounded Mongo read cursor for exact-tenant task evidence."""

    def __init__(self, rows):
        """Own deterministic current source rows."""
        self.rows=list(rows)

    def sort(self, fields):
        """Sort by bounded Mongo field order."""
        for field,direction in reversed(fields):
            self.rows.sort(key=lambda row:row[field],reverse=direction<0)
        return self

    def limit(self,count):
        """Enforce the source upper bound."""
        self.rows=self.rows[:count]
        return self

    def __iter__(self):
        """Return the current page without exposing extra records."""
        return iter(self.rows)


class Collection:
    """Strict source current Mongo-shaped collection."""

    def __init__(self, rows=()):
        """Hold isolated indexed test records."""
        self.rows=list(rows)

    def find(self, predicate, *, session):
        """Return only exact tenant-filtered rows."""
        assert session is not None
        return Cursor([row for row in self.rows
          if all(row.get(k)==v for k,v in predicate.items())])

    def find_one(self, predicate, *, session):
        """Return the exact current reviewer or decision source."""
        assert session is not None
        return next((row for row in self.rows
          if all(row.get(k)==v for k,v in predicate.items())),None)


class FakeHiring:
    """Return source candidate currentness with no applicant contact."""

    stage="INTERVIEW"

    def __init__(self, *args):
        """Accept canonical candidate/offer/event registry collections."""
        assert len(args)==3

    def get_candidate(self, *, tenant_id, candidate_id, session):
        """Enforce exact tenant and opaque candidate identity."""
        assert tenant_id=="tenant-A" and candidate_id=="CND-A"
        assert session is not None
        return SimpleNamespace(stage=self.stage,revision=3)


def _db(status, panel, creator):
    """Build strict interview and dependent source collections."""
    row={
        "tenant_id":"tenant-A", "interview_id":"IVS-"+"A"*32,
        "candidate_id":"CND-A","revision":4,
        "created_at":datetime(2026,12,1,tzinfo=timezone.utc),
        "created_by_principal_id":creator,"status":status,
        "booking":{"panel_principal_ids":panel,
                   "starts_at":"2026-12-15T11:00:00+00:00"},
    }
    return {
        source.SESSIONS:Collection([row]),
        source.ATTENDANCE:Collection(),
        source.ROUND_SCORECARDS:Collection(),
        source.REVIEWS:Collection(),
        source.SELECTIONS:Collection(),
        source.CANDIDATE_COLLECTION:Collection(),
        source.OFFER_COLLECTION:Collection(),
        source.HIRING_EVENTS:Collection(),
    }


def _project(database, principal, review, decide):
    """Read owned tasks in one source transaction."""
    return source.project_interview_my_work(
        database=database,tenant_id="tenant-A",principal_id=principal,
        may_review=review,may_decide=decide,session=object(),
        now=datetime(2026,12,1,tzinfo=timezone.utc),
    )


def test_panel_member_gets_owned_assessment_and_attendance_tasks(monkeypatch):
    """Reviewer receives only genuine source-owned missing work."""
    monkeypatch.setattr(source,"HiringLifecycleRegistry",FakeHiring)
    FakeHiring.stage=source.CandidateStage.INTERVIEW
    db=_db("IN_PROGRESS",["reviewer-A"],"scheduler-A")
    work=_project(db,"reviewer-A",True,False)
    assert {item["title"] for item in work["items"]}=={
        "Confirm interview participation","Record interview scorecard",
    }
    assert all(item["owner_principal_id"]=="reviewer-A" for item in work["items"])
    assert all(item["audience_evidence"]["source_verified"] is True for item in work["items"])
    assert not _project(db,"foreign-reviewer",True,False)["items"]


def test_independent_checker_sees_only_completed_pending_selection(monkeypatch):
    """A director outside maker/panel can decide after reference-check stage."""
    monkeypatch.setattr(source,"HiringLifecycleRegistry",FakeHiring)
    FakeHiring.stage=source.CandidateStage.REFERENCE_CHECK
    db=_db("COMPLETED",["reviewer-A"],"scheduler-A")
    work=_project(db,"director-A",False,True)
    assert len(work["items"])==1
    assert work["items"][0]["title"]=="Review independent interview selection"
    assert not _project(db,"scheduler-A",False,True)["items"]
    assert not _project(db,"reviewer-A",False,True)["items"]


# ARTIFACT: tests/unit/test_hr19_interview_my_work_projection.py
# VERSION: v1.1.0-HR19-MY-WORK-ROUND-SCORE-QUEUE
# AUTHORITY BOUNDARY: Task ownership only; no reviewer/checker permission grant.
# TENANT POSTURE: Exact tenant/principal evidence, non-enumerating foreign denial.
# FAIL-CLOSED POSTURE: No source status or candidate state inferred.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
