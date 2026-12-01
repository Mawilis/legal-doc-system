"""TITLE: WILSY HR19 candidate multi-round stage admission contracts.
VERSION: v1.0.0-HR19-ALL-ROUNDS-TERMINAL-REGRESSION
AUTHORITY: WILSY OS Core Governance.
EPITOME: Ensure genuine completed interview rounds admit Reference Check only
    after every current round is finished, without false exact-one limitation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_candidate_multi_round_gate.py
COLLABORATION / OWNERSHIP: canonical hiring_lifecycle_router candidate transition.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR19-ALL-ROUNDS-TERMINAL-REGRESSION tests currentness,
    multi-round completion, unfinished/no-show/duplicate and foreign scope.
COMPLIANCE: AGENTS.md; POPIA section 19; governed hiring authorization.
SECURITY / PRIVACY POSTURE: Synthetic opaque sources with no applicant PII.
TENANT BOUNDARY: Only exact candidate, approved requisition and tenant sources.
AUTHORITY BOUNDARY: Post-IAM source stage proof only; actual IAM not bypassed.
FINANCIAL AUTHORITY BOUNDARY: No offer funds or hiring admission.
"""
from __future__ import annotations

from copy import deepcopy
import pytest
from fastapi import HTTPException

from tools.eos.api import hiring_lifecycle_router as route

TENANT="TENANT-A"
CANDIDATE="CND-A"
REVISION=3
REQUISITION="REQ-A"


def round_record(letter: str, status: str) -> dict[str, object]:
    """Produce one exact synthetic current interview source."""
    return {
        "tenant_id":TENANT,"interview_id":"IVS-"+letter*32,
        "candidate_id":CANDIDATE,"candidate_revision":REVISION,
        "requisition_id":REQUISITION,"status":status,
    }


class Cursor:
    """Apply exactly requested bounded candidate/interview source projection."""

    def __init__(self, rows):
        """Own matched source rows."""
        self.rows=rows

    def limit(self, count):
        """Bound the source page before materializing it."""
        return iter(self.rows[:count])


class Records:
    """Return only matching exact-tenant interview rows."""

    def __init__(self,rows):
        """Own immutable synthetic record set."""
        self.rows=rows

    def find(self,predicate,*,session):
        """Verify caller session and filter each requested authority dimension."""
        assert session is not None
        return Cursor([deepcopy(row) for row in self.rows
            if all(row.get(key)==value for key,value in predicate.items())])


class Database:
    """Expose session source and associated event collection handles."""

    def __init__(self,rows):
        """Bind recorded exact interview states to fake source."""
        self.records=Records(rows)

    def get_collection(self,name,**opts):
        """Return session source for source-bound queries and readback."""
        if name==route.INTERVIEW_SESSIONS:
            return self.records
        if name==route.INTERVIEW_SESSION_EVENTS:
            return object()
        raise AssertionError("WRONG_INTERVIEW_SOURCE")


class FakeSessionRegistry:
    """Simulate exact-tenant persisted readback for every selected session."""

    def __init__(self,records,events):
        """Bind interview and event handles."""
        self.records=records

    def get(self,*,tenant_id,interview_id,session):
        """Enforce exact authorized session and return source without fabrication."""
        assert session is not None
        return next(deepcopy(row) for row in self.records.rows
            if row["tenant_id"]==tenant_id and row["interview_id"]==interview_id)


def check(monkeypatch,rows,tenant=TENANT):
    """Run candidate's source gate against a bounded test transaction."""
    monkeypatch.setattr(route,"InterviewSessionRegistry",FakeSessionRegistry)
    route._verify_completed_interview_rounds(
        database=Database(rows),collection_options={},
        tenant_id=tenant,candidate_id=CANDIDATE,
        candidate_revision=REVISION,requisition_id=REQUISITION,tx=object(),
    )


def test_two_separate_completed_rounds_admit_reference_check(monkeypatch):
    """A technical and behavioural round can both complete in one candidate stage."""
    check(monkeypatch,[round_record("A","COMPLETED"),round_record("B","COMPLETED")])


def test_valid_completed_round_with_cancelled_or_no_show_exception(monkeypatch):
    """A cancelled or no-show attempt does not erase one genuine completed round."""
    check(monkeypatch,[round_record("A","COMPLETED"),round_record("B","CANCELLED")])
    check(monkeypatch,[round_record("A","COMPLETED"),round_record("B","NO_SHOW")])


@pytest.mark.parametrize("rounds,code",[
    ([], "INTERVIEW_COMPLETED_SOURCE_REQUIRED"),
    ([round_record("A","CANCELLED")],"INTERVIEW_COMPLETED_SOURCE_REQUIRED"),
    ([round_record("A","COMPLETED"),round_record("B","SCHEDULED")],"INTERVIEW_ROUND_STILL_OPEN"),
    ([round_record("A","COMPLETED"),round_record("B","IN_PROGRESS")],"INTERVIEW_ROUND_STILL_OPEN"),
    ([round_record("A","COMPLETED"),round_record("A","COMPLETED")],"INTERVIEW_ROUND_DUPLICATE"),
    ([round_record("A","COMPLETED")]+[
        round_record("B","CANCELLED") for _ in range(100)
    ],"INTERVIEW_COMPLETED_SOURCE_REQUIRED"),
])
def test_missing_open_duplicate_or_excessive_rounds_fail_closed(monkeypatch,rounds,code):
    """No incomplete or duplicated source can unlock reference checks."""
    with pytest.raises(HTTPException) as error:
        check(monkeypatch,rounds)
    assert error.value.status_code==409
    assert error.value.detail==code


def test_other_tenant_sessions_cannot_admit_candidate(monkeypatch):
    """A foreign tenant's completed interview is invisible to this tenant."""
    with pytest.raises(HTTPException) as error:
        check(monkeypatch,[round_record("A","COMPLETED")],tenant="TENANT-B")
    assert error.value.detail=="INTERVIEW_COMPLETED_SOURCE_REQUIRED"


def test_foreign_candidate_at_readback_is_denied(monkeypatch):
    """Do not progress if a candidate source changes between row and readback."""
    rows=[round_record("A","COMPLETED")]
    db=Database(rows)
    class AlteredRegistry(FakeSessionRegistry):
        """Return a tampered candidate identity from separate source readback."""

        def get(self,**kwargs):
            """Expose mismatched principal's candidate identity for rejection."""
            row=super().get(**kwargs)
            row["candidate_id"]="CND-FOREIGN"
            return row

    monkeypatch.setattr(route,"InterviewSessionRegistry",AlteredRegistry)
    with pytest.raises(HTTPException) as error:
        route._verify_completed_interview_rounds(
            database=db,collection_options={},tenant_id=TENANT,
            candidate_id=CANDIDATE,candidate_revision=REVISION,
            requisition_id=REQUISITION,tx=object(),
        )
    assert error.value.detail=="INTERVIEW_COMPLETED_SOURCE_INVALID"


# ARTIFACT: tests/unit/test_hr19_candidate_multi_round_gate.py
# VERSION: v1.0.0-HR19-ALL-ROUNDS-TERMINAL-REGRESSION
# AUTHORITY BOUNDARY: No candidate advancement without exact terminal rounds.
# TENANT POSTURE: Tenant-first bounded read and independent source readback.
# FAIL-CLOSED POSTURE: Missing, open, duplicate or foreign rounds deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
