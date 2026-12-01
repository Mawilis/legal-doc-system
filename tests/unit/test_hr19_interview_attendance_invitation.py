"""TITLE: WILSY HR19 panel attendance and invitation evidence regression.
VERSION: v1.1.0-HR19-SINGLE-CLAIM-RECEIPT-CONTRACT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify exact-tenant panel acknowledgement and distinct invitation
    intent/provider/candidate receipt states without fabricated delivery.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_interview_attendance_invitation.py
COLLABORATION / OWNERSHIP: HR19 canonical attendance and invitation registries.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-HR19-SINGLE-CLAIM-RECEIPT-CONTRACT tests unique IN_FLIGHT worker claim before provider acceptance and quarantines duplicate send.\nHISTORICAL CHANGELOG: v1.0.0-HR19-RECEIPT-STATE-CONTRACT tests own reviewer revision,
    replay, stale actions, queued-only invites and external trust-stage boundaries.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque IDs, no real contact or PII.
TENANT BOUNDARY: Exact-tenant collection predicate assertions.
AUTHORITY BOUNDARY: Identity and provider source verification remain caller-owned.
FINANCIAL AUTHORITY BOUNDARY: No financial commitments or execution.
"""
from __future__ import annotations

from copy import deepcopy
from types import SimpleNamespace

import pytest

from tools.eos.saas.hr.interview_attendance_registry import (
    InterviewPanelAttendanceRegistry, InterviewAttendanceConflict,
)
from tools.eos.saas.hr.interview_invitation_outbox import (
    InterviewInvitationOutbox, InterviewInvitationError,
    InterviewInvitationConflict,
)


class Collection:
    """Deterministic strict Mongo double for transaction-owned registry tests."""

    def __init__(self):
        """Initialize independent current and event source rows."""
        self.rows = []

    def create_index(self, *args, **kwargs):
        """Record index declaration without modifying source data."""
        assert kwargs.get("name")

    def find_one(self, predicate, *, session):
        """Read only exact predicate rows from the same transaction."""
        assert session is not None
        return next((deepcopy(row) for row in self.rows
                     if all(row.get(k) == v for k, v in predicate.items())), None)

    def insert_one(self, row, *, session):
        """Append immutable copy and assert transaction propagation."""
        assert session is not None
        self.rows.append(deepcopy(row))

    def update_one(self, predicate, command, *, session):
        """Simulate revision CAS at source write boundary."""
        assert session is not None
        for row in self.rows:
            if all(row.get(k) == v for k, v in predicate.items()):
                row.update(deepcopy(command["$set"]))
                return SimpleNamespace(matched_count=1)
        return SimpleNamespace(matched_count=0)

    def find(self, predicate, *, session):
        """Return only current tenant/session matches."""
        assert session is not None
        return [deepcopy(row) for row in self.rows
                if all(row.get(k) == v for k, v in predicate.items())]


def test_panel_self_confirm_and_revision_replay():
    """Confirm, advance and reject stale old-session/actor revisions."""
    current, events, tx = Collection(), Collection(), object()
    InterviewPanelAttendanceRegistry.ensure_indexes(current, events)
    registry = InterviewPanelAttendanceRegistry(current, events)
    args = dict(
        tenant_id="tenant-A", interview_id="IVS-A", candidate_id="CND-A",
        interview_revision=2, principal_id="reviewer-A",
        target_status="CONFIRMED", reason_code="PANEL_AVAILABLE",
        expected_revision=None, idempotency_key="ack-one", session=tx,
    )
    first = registry.acknowledge(**args)
    assert registry.acknowledge(**args) == first
    assert first["status"] == "CONFIRMED" and first["revision"] == 1
    assert len(events.rows) == len(current.rows) == 1
    second = registry.acknowledge(**{
        **args, "target_status": "ATTENDED", "expected_revision": 1,
        "idempotency_key": "attended-one",
    })
    assert second["status"] == "ATTENDED" and second["revision"] == 2
    assert registry.list_panel(tenant_id="tenant-A", interview_id="IVS-A", session=tx)[0] == second
    assert registry.list_panel(tenant_id="tenant-B", interview_id="IVS-A", session=tx) == []
    with pytest.raises(InterviewAttendanceConflict, match="TRANSITION_FORBIDDEN"):
        registry.acknowledge(**{
            **args, "target_status":"CONFIRMED", "expected_revision":1,
            "idempotency_key":"stale-reply",
        })


def test_separate_invitation_intent_and_proven_outcomes():
    """Queued intent is neither sent nor confirmed; receipts are separate."""
    current, events, tx = Collection(), Collection(), object()
    InterviewInvitationOutbox.ensure_indexes(current, events)
    outbox = InterviewInvitationOutbox(current, events)
    args = dict(
        tenant_id="tenant-A", interview_id="IVS-A", candidate_id="CND-A",
        interview_revision=2, source_fingerprint="a"*128,
        actor_principal_id="hr-manager", idempotency_key="queue-one", session=tx,
    )
    queued = outbox.queue(**args)
    assert queued["status"] == "QUEUED"
    assert outbox.queue(**args) == queued
    assert len(current.rows) == len(events.rows) == 1
    assert outbox.get_for_revision(
        tenant_id="tenant-B",interview_id="IVS-A",
        interview_revision=2,session=tx,
    ) is None
    with pytest.raises(InterviewInvitationError, match="PROOF_CLASS_INVALID"):
        outbox.record_receipt(
            tenant_id="tenant-A",invitation_id=queued["invitation_id"],
            expected_revision=1,target_status="CANDIDATE_CONFIRMED",
            verified_source="VERIFIED_PROVIDER", verified_actor_reference="unknown",
            receipt_reference="fake-receipt", idempotency_key="fake-rsvp",session=tx,
        )
    claimed = outbox.claim_for_delivery(
        tenant_id="tenant-A",invitation_id=queued["invitation_id"],
        verified_worker_reference="dedicated-ses-worker",session=tx,
    )
    assert claimed["status"] == "IN_FLIGHT" and claimed["revision"] == 2
    assert outbox.claim_for_delivery(
        tenant_id="tenant-A",invitation_id=queued["invitation_id"],
        verified_worker_reference="dedicated-ses-worker",session=tx,
    ) is None
    provider = outbox.record_receipt(
        tenant_id="tenant-A",invitation_id=queued["invitation_id"],
        expected_revision=2,target_status="PROVIDER_ACCEPTED",
        verified_source="VERIFIED_PROVIDER", verified_actor_reference="ses-worker",
        receipt_reference="provider-opaque-1", idempotency_key="provider-one", session=tx,
    )
    assert provider["status"] == "PROVIDER_ACCEPTED"
    assert provider["revision"] == 3
    assert outbox.record_receipt(
        tenant_id="tenant-A",invitation_id=queued["invitation_id"],
        expected_revision=2,target_status="PROVIDER_ACCEPTED",
        verified_source="VERIFIED_PROVIDER", verified_actor_reference="ses-worker",
        receipt_reference="provider-opaque-1", idempotency_key="provider-one", session=tx,
    ) == provider
    with pytest.raises(InterviewInvitationConflict, match="STATE_TRANSITION_FORBIDDEN"):
        outbox.record_receipt(
            tenant_id="tenant-A",invitation_id=queued["invitation_id"],
            expected_revision=3,target_status="CANDIDATE_CONFIRMED",
            verified_source="VERIFIED_CANDIDATE_PORTAL",
            verified_actor_reference="candidate",receipt_reference="candidate-receipt",
            idempotency_key="premature-response",session=tx,
        )


# ARTIFACT: tests/unit/test_hr19_interview_attendance_invitation.py
# VERSION: v1.1.0-HR19-SINGLE-CLAIM-RECEIPT-CONTRACT
# AUTHORITY BOUNDARY: No provider/identity proof inferred from test values.
# TENANT POSTURE: Cross-tenant absence and exact revision assertions.
# FAIL-CLOSED POSTURE: Unverified proof and unsupported transitions reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
