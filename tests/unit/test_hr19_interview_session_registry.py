"""TITLE: WILSY HR19 transactional interview session registry unit contracts.
VERSION: v1.4.0-CANDIDATE-SOURCE-RECONCILIATION
 * CHANGELOG: v1.4.0-CANDIDATE-SOURCE-RECONCILIATION Covers source revision CAS, immutable recovery metadata, appointment preservation and exact idempotent replay.
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Exercise exact-tenant scheduling, lifecycle, CAS, replay, and bad input.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_interview_session_registry.py
COLLABORATION / OWNERSHIP: Canonical interview session registry, no HTTP/IAM doubles.
CERTIFICATION / UPDATE DATE: 2026-12-07.\nCHANGELOG: v1.3.0-INCOMPLETE-PANEL-DRAFT-CERT certifies incomplete panel intent can be saved while durable EOS scheduling refuses fewer than two authorized reviewer IDs.\nCHANGELOG: v1.3.0-INCOMPLETE-PANEL-DRAFT-CERT proves a real unscheduled draft persists without a fictitious meeting link; schedule refusal is side-effect-free until an independently entered reference is saved under CAS.
CHANGELOG: v1.3.0-INCOMPLETE-PANEL-DRAFT-CERT tests invalid interview types and one-reviewer PANEL denial at the durable registry boundary.
CHANGELOG: v1.3.0-INCOMPLETE-PANEL-DRAFT-CERT — Adds deterministic synthetic
    registry behavior tests without pretending to exercise live replica sets.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic opaque IDs, no personal information.
TENANT BOUNDARY: Tests cross-tenant absence and replay isolation.
AUTHORITY BOUNDARY: HTTP authentication and approved source admission tested separately.
FINANCIAL AUTHORITY BOUNDARY: No payroll or payment tests.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace

import pytest

from tools.eos.saas.hr.interview_session_registry import (
    InterviewSessionRegistry, InterviewSessionError, InterviewSessionConflict,
    InterviewSessionNotFound,
)


class Collection:
    """Minimal strict Mongo shape enforcing caller session and revision CAS."""

    def __init__(self):
        """Initialize an isolated deterministic in-memory document collection."""
        self.rows = []
        self.indexes = []

    def create_index(self, fields, **kwargs):
        """Track collection index declarations for schema assertions."""
        self.indexes.append((fields, kwargs))

    def find_one(self, predicate, *, session):
        """Return a copy of only an exactly matching scoped source document."""
        assert session is not None
        return next((deepcopy(r) for r in self.rows if all(
            r.get(k) == v for k, v in predicate.items()
        )), None)

    def insert_one(self, row, *, session):
        """Insert one source row within caller transaction double."""
        assert session is not None
        self.rows.append(deepcopy(row))
        return SimpleNamespace(inserted_id=len(self.rows))

    def update_one(self, predicate, command, *, session):
        """Simulate exact-tenant, revision-bound Mongo compare-and-swap."""
        assert session is not None
        for row in self.rows:
            if all(row.get(k) == v for k, v in predicate.items()):
                row.update(deepcopy(command["$set"]))
                return SimpleNamespace(matched_count=1)
        return SimpleNamespace(matched_count=0)

    def count_documents(self, predicate, *, session):
        """Count only exact-filter matches for paginated readback."""
        assert session is not None
        return sum(all(r.get(k) == v for k, v in predicate.items()) for r in self.rows)

    def find(self, predicate, projection, *, session):
        """Provide tenant-scoped collection cursor with bounded projection."""
        assert session is not None and projection == {"_id": False}
        return Cursor([deepcopy(r) for r in self.rows if all(
            r.get(k) == v for k, v in predicate.items()
        )])


class Cursor:
    """Deterministic sort/skip/limit cursor for synthetic read contracts."""

    def __init__(self, rows):
        """Own isolated rows for read projection tests."""
        self.rows = rows

    def sort(self, keys):
        """Apply ordered Mongo-compatible ascending/descending sort."""
        for field, direction in reversed(keys):
            self.rows.sort(key=lambda r: r[field], reverse=direction < 0)
        return self

    def skip(self, count):
        """Apply requested offset without modifying the original collection."""
        self.rows = self.rows[count:]
        return self

    def limit(self, count):
        """Apply requested bounded page size."""
        self.rows = self.rows[:count]
        return self

    def __iter__(self):
        """Iterate over a source projection page."""
        return iter(self.rows)


def fixture():
    """Produce registry and isolated caller transaction reference."""
    records, events = Collection(), Collection()
    InterviewSessionRegistry.ensure_indexes(records, events)
    return InterviewSessionRegistry(records, events), records, events, object()


def booking(**changes):
    """Produce role-only interview scheduling data without applicant PII."""
    start = datetime(2027, 1, 10, 9, tzinfo=timezone.utc)
    return {
        "interview_type": "STRUCTURED", "channel": "VIDEO",
        "location_reference": "approved-meeting-room-reference",
        "starts_at": start, "ends_at": start + timedelta(minutes=60),
        "panel_principal_ids": ["reviewer-A"],
        "competency_codes": ["role_competence", "problem_solving"],
        **changes,
    }


def create(registry, tx, **changes):
    """Create a source-supplied synthetic authorized interview input."""
    data = {
        "tenant_id": "tenant-A", "candidate_id": "CND-A",
        "requisition_id": "REQ-A", "candidate_revision": 3,
        "created_by_principal_id": "reviewer-A",
        "booking": booking(), "idempotency_key": "interview-create-A",
        "session": tx,
        **changes,
    }
    return registry.create(**data)


def test_interview_type_is_real_source_contract_and_panel_requires_multiple_reviewers():
    """Unknown types fail; incomplete panel draft persists but cannot schedule."""
    registry, rows, events, tx = fixture()
    for invalid in ("AD_HOC", "OTHER", "ONE_TO_ONE"):
        with pytest.raises(InterviewSessionError, match="INTERVIEW_TYPE_UNSUPPORTED"):
            create(registry, tx, booking=booking(interview_type=invalid))
    assert not rows.rows and not events.rows
    draft = create(registry, tx, booking=booking(interview_type="PANEL"))
    assert draft["booking"]["interview_type"] == "PANEL"
    assert draft["booking"]["panel_principal_ids"] == ["reviewer-A"]
    with pytest.raises(InterviewSessionConflict, match="INTERVIEW_PANEL_MINIMUM_REVIEWERS_REQUIRED"):
        registry.transition(
            tenant_id="tenant-A", interview_id=draft["interview_id"],
            expected_revision=1, target_status="SCHEDULED",
            actor_principal_id="reviewer-A", reason_code="panel-not-ready",
            idempotency_key="panel-not-ready", session=tx,
        )
    assert rows.rows[0]["status"] == "DRAFT" and len(events.rows) == 1
    scheduled = registry.transition(
        tenant_id="tenant-A", interview_id=draft["interview_id"],
        expected_revision=1, target_status="SCHEDULED",
        actor_principal_id="reviewer-A", reason_code="panel-verified",
        idempotency_key="panel-verified", session=tx,
        replacement_booking=booking(interview_type="PANEL",
            panel_principal_ids=["reviewer-A", "reviewer-B"]),
    )
    assert scheduled["booking"]["panel_principal_ids"] == ["reviewer-A", "reviewer-B"]
    assert scheduled["status"] == "SCHEDULED"


def test_draft_can_be_saved_without_fake_meeting_but_cannot_be_scheduled_without_real_reference():
    """A useful draft can persist without a provider link; schedule remains governed."""
    registry, rows, events, tx = fixture()
    created = create(registry, tx, booking=booking(location_reference=""))
    assert created["status"] == "DRAFT"
    assert created["booking"]["location_reference"] == ""
    assert len(rows.rows) == len(events.rows) == 1
    with pytest.raises(
        InterviewSessionConflict, match="INTERVIEW_SCHEDULING_MEETING_REFERENCE_REQUIRED"
    ):
        registry.transition(
            tenant_id="tenant-A", interview_id=created["interview_id"],
            expected_revision=1, target_status="SCHEDULED",
            actor_principal_id="reviewer-A", reason_code="no-meeting-yet",
            idempotency_key="schedule-without-reference", session=tx,
        )
    assert rows.rows[0]["status"] == "DRAFT"
    assert rows.rows[0]["revision"] == 1
    assert len(events.rows) == 1
    scheduled = registry.transition(
        tenant_id="tenant-A", interview_id=created["interview_id"],
        expected_revision=1, target_status="SCHEDULED",
        actor_principal_id="reviewer-A", reason_code="approved-meeting-arranged",
        idempotency_key="schedule-with-verified-reference", session=tx,
        replacement_booking=booking(location_reference="approved-room-reference"),
    )
    assert scheduled["status"] == "SCHEDULED"
    assert scheduled["booking"]["location_reference"] == "approved-room-reference"
    assert scheduled["revision"] == 2
    assert len(events.rows) == 2


def test_create_replay_and_exact_tenant_isolation():
    """Same command replays exact receipt; cross-tenant read stays absent."""
    registry, rows, events, tx = fixture()
    first = create(registry, tx)
    second = create(registry, tx)
    assert first == second
    assert first["status"] == "DRAFT" and first["revision"] == 1
    assert first["interview_id"].startswith("IVS-")
    assert len(rows.rows) == len(events.rows) == 1
    assert registry.get(
        tenant_id="tenant-A", interview_id=first["interview_id"], session=tx,
    ) == first
    with pytest.raises(InterviewSessionNotFound):
        registry.get(
            tenant_id="tenant-B", interview_id=first["interview_id"], session=tx,
        )
    with pytest.raises(InterviewSessionConflict, match="DIVERGENT_REPLAY"):
        create(registry, tx, candidate_id="CND-B")


def test_revision_cas_and_lifecycle_without_false_delivery():
    """A booked session never claims external invitation or candidate consent."""
    registry, rows, events, tx = fixture()
    first = create(registry, tx)
    scheduled = registry.transition(
        tenant_id="tenant-A", interview_id=first["interview_id"],
        expected_revision=1, target_status="SCHEDULED",
        actor_principal_id="reviewer-A", reason_code="approved-slot",
        idempotency_key="schedule-A", session=tx,
    )
    assert scheduled["status"] == "SCHEDULED"
    assert scheduled["revision"] == 2
    assert "delivered" not in scheduled and "candidate_rsvp" not in scheduled
    assert len(events.rows) == 2
    with pytest.raises(InterviewSessionConflict, match="STALE_REVISION"):
        registry.transition(
            tenant_id="tenant-A", interview_id=first["interview_id"],
            expected_revision=1, target_status="CANCELLED",
            actor_principal_id="reviewer-A", reason_code="stale",
            idempotency_key="stale-A", session=tx,
        )
    assert registry.transition(
        tenant_id="tenant-A", interview_id=first["interview_id"],
        expected_revision=2, target_status="CONFIRMED",
        actor_principal_id="reviewer-A", reason_code="internal-confirmation",
        idempotency_key="confirm-A", session=tx,
    )["revision"] == 3
    assert registry.transition(
        tenant_id="tenant-A", interview_id=first["interview_id"],
        expected_revision=3, target_status="IN_PROGRESS",
        actor_principal_id="reviewer-A", reason_code="session-start",
        idempotency_key="start-A", session=tx,
    )["revision"] == 4
    completed = registry.transition(
        tenant_id="tenant-A", interview_id=first["interview_id"],
        expected_revision=4, target_status="COMPLETED",
        actor_principal_id="reviewer-A", reason_code="session-ended",
        idempotency_key="complete-A", session=tx,
    )
    assert completed["status"] == "COMPLETED"
    with pytest.raises(InterviewSessionConflict, match="TRANSITION_FORBIDDEN"):
        registry.transition(
            tenant_id="tenant-A", interview_id=first["interview_id"],
            expected_revision=5, target_status="SCHEDULED",
            actor_principal_id="reviewer-A", reason_code="reopen",
            idempotency_key="reopen-A", session=tx,
        )


def test_rebooking_preserves_status_and_prior_receipt():
    """Rescheduling creates a new revision without overwriting old event."""
    registry, rows, events, tx = fixture()
    record = create(registry, tx)
    registry.transition(
        tenant_id="tenant-A", interview_id=record["interview_id"],
        expected_revision=1, target_status="SCHEDULED",
        actor_principal_id="reviewer-A", reason_code="first-booking",
        idempotency_key="scheduled-A", session=tx,
    )
    new_booking = booking(starts_at=datetime(2027, 1, 11, 10, tzinfo=timezone.utc),
                          ends_at=datetime(2027, 1, 11, 11, tzinfo=timezone.utc))
    updated = registry.transition(
        tenant_id="tenant-A", interview_id=record["interview_id"],
        expected_revision=2, target_status="SCHEDULED",
        actor_principal_id="reviewer-A", reason_code="different-slot",
        idempotency_key="reschedule-A", session=tx,
        replacement_booking=new_booking,
    )
    assert updated["revision"] == 3
    assert len(events.rows) == 3
    assert events.rows[-1]["action"] == "RESCHEDULE"
    assert events.rows[-2]["receipt"]["revision"] == 2
    assert registry.list_candidate(
        tenant_id="tenant-A", candidate_id="CND-A",
        limit=10, offset=0, session=tx,
    )["total"] == 1


@pytest.mark.parametrize("bad", [
    {"starts_at": datetime(2027, 1, 10, 9)},
    {"panel_principal_ids": ["reviewer-A", "reviewer-A"]},
    {"competency_codes": ["role_competence", "role_competence"]},
    {"channel": "UNVERIFIED_PROVIDER"},
])
def test_invalid_booking_fails_closed(bad):
    """Reject unsound schedule, panel, competency or transport declarations."""
    registry, rows, events, tx = fixture()
    with pytest.raises(InterviewSessionError):
        create(registry, tx, booking=booking(**bad))
    assert not rows.rows and not events.rows




def test_audited_candidate_source_reconciliation_preserves_booking_and_replays_exactly():
    """Rebind revision 3→4 with interview CAS and an immutable audit reference."""
    registry, rows, events, tx = fixture()
    draft = create(registry, tx)
    scheduled = registry.transition(
        tenant_id="tenant-A", interview_id=draft["interview_id"],
        expected_revision=1, target_status="SCHEDULED",
        actor_principal_id="reviewer-A", reason_code="approved-slot",
        idempotency_key="schedule-reconcile-A", session=tx,
    )
    original_booking = deepcopy(scheduled["booking"])
    command = {
        "tenant_id": "tenant-A", "interview_id": scheduled["interview_id"],
        "candidate_id": "CND-A", "requisition_id": "REQ-A",
        "expected_interview_revision": scheduled["revision"],
        "expected_candidate_revision": 3, "new_candidate_revision": 4,
        "actor_principal_id": "reviewer-A",
        "reason": "Approved applicant profile recovery requires the scheduled interview source to follow candidate revision four.",
        "idempotency_key": "reconcile-candidate-A",
        "recovery_audit_idempotency_key": "approved-recovery-A",
        "recovery_audit_fingerprint": "a" * 128, "session": tx,
    }
    receipt = registry.reconcile_candidate_source(**command)
    assert receipt["candidate_revision"] == 4
    assert receipt["revision"] == scheduled["revision"] + 1
    assert receipt["status"] == "SCHEDULED"
    assert receipt["booking"] == original_booking
    event = events.rows[-1]
    assert event["action"] == "CANDIDATE_SOURCE_RECONCILED"
    assert event["reason_code"] == command["reason"]
    assert event["source_evidence"]["from_candidate_revision"] == 3
    assert event["source_evidence"]["to_candidate_revision"] == 4
    assert event["source_evidence"]["recovery_audit_idempotency_key"] == "approved-recovery-A"
    assert event["source_evidence"]["recovery_audit_fingerprint"] == "a" * 128
    assert registry.reconcile_candidate_source(**command) == receipt
    assert len(events.rows) == 3
    assert rows.rows[0]["booking"] == original_booking


def test_candidate_source_reconciliation_rejects_non_scheduled_session():
    """A draft cannot be rebound by the scheduled-interview recovery command."""
    registry, rows, events, tx = fixture()
    draft = create(registry, tx)
    with pytest.raises(InterviewSessionConflict, match="RECONCILIATION_SCHEDULED_SESSION_REQUIRED"):
        registry.reconcile_candidate_source(
            tenant_id="tenant-A", interview_id=draft["interview_id"],
            candidate_id="CND-A", requisition_id="REQ-A",
            expected_interview_revision=1, expected_candidate_revision=3,
            new_candidate_revision=4, actor_principal_id="reviewer-A",
            reason="A sufficiently detailed reason for the attempted reconciliation.",
            idempotency_key="reconcile-unscheduled-A",
            recovery_audit_idempotency_key="approved-recovery-A",
            recovery_audit_fingerprint="b" * 128, session=tx,
        )
    assert rows.rows[0]["candidate_revision"] == 3
    assert rows.rows[0]["revision"] == 1
    assert len(events.rows) == 1

# ARTIFACT: tests/unit/test_hr19_interview_session_registry.py
# VERSION: v1.4.0-CANDIDATE-SOURCE-RECONCILIATION
# AUTHORITY BOUNDARY: Synthetic registry behavior only; HTTP IAM separate.
# TENANT POSTURE: Cross-tenant absence and exact idempotency.
# FAIL-CLOSED POSTURE: No claimed live Mongo, calendar or browser test.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
