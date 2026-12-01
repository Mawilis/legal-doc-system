"""TITLE: WILSY HR19 real Mongo interview session transaction certification.
VERSION: v1.0.0-HR19-MONGO-REPLAY-CAS
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify source-owned interview scheduling against a true replica-set
    transaction, including persisted UTC, replay, revision, tenant and rollback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr19_interview_sessions_real_mongo.py
COLLABORATION / OWNERSHIP: HR19 registry and exact-head disposable Mongo CI.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR19-MONGO-REPLAY-CAS executes tenant-first persisted
    booking, currentness, immutable reason, rollback and cross-tenant absence.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque identity; no applicant PII.
TENANT BOUNDARY: Exact tenant-first records, reads and command events.
AUTHORITY BOUNDARY: Registry certification only; authenticated HTTP separate.
FINANCIAL AUTHORITY BOUNDARY: No monetary execution.
"""
from __future__ import annotations

from datetime import datetime, timezone, timedelta
import os
import uuid

from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern
import pytest

from tools.eos.saas.hr.interview_session_registry import (
    COLLECTION, EVENT_COLLECTION, InterviewSessionRegistry,
    InterviewSessionConflict, InterviewSessionNotFound,
)

URI = os.getenv("HIRING_TEST_MONGODB_URI")
pytestmark = pytest.mark.skipif(not URI, reason="HIRING_TEST_MONGODB_URI not configured")


def test_real_replica_set_interview_transaction_and_utc_readback():
    """Verify exact persisted event, replay, state, tenant and rollback truth."""
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    name = "hr19_interview_" + uuid.uuid4().hex
    db = client[name]
    try:
        hello = client.admin.command("hello")
        assert hello.get("isWritablePrimary") and hello.get("setName")
        options = {
            "write_concern": WriteConcern(w="majority", j=True),
            "read_concern": ReadConcern("majority"),
        }
        records = db.get_collection(COLLECTION, **options)
        events = db.get_collection(EVENT_COLLECTION, **options)
        InterviewSessionRegistry.ensure_indexes(records, events)
        registry = InterviewSessionRegistry(records, events)

        def tx(callback):
            """Run a complete source command in a majority snapshot transaction."""
            with client.start_session() as session:
                return session.with_transaction(
                    callback,
                    read_concern=ReadConcern("snapshot"),
                    write_concern=WriteConcern(w="majority", j=True),
                    read_preference=ReadPreference.PRIMARY,
                )

        tenant = "tenant-real-hr19"
        start = datetime(2027, 1, 12, 10, tzinfo=timezone.utc)
        booking = {
            "interview_type": "STRUCTURED", "channel": "VIDEO",
            "location_reference": "approved-conference-reference",
            "starts_at": start, "ends_at": start + timedelta(hours=1),
            "panel_principal_ids": ["reviewer-A"],
            "competency_codes": ["role_competence", "problem_solving"],
        }
        args = {
            "tenant_id": tenant, "candidate_id": "CND-REAL",
            "requisition_id": "REQ-REAL", "candidate_revision": 3,
            "created_by_principal_id": "reviewer-A",
            "booking": booking, "idempotency_key": "create-real-hr19",
        }
        first = tx(lambda session: registry.create(**args, session=session))
        replay = tx(lambda session: registry.create(**args, session=session))
        read = tx(lambda session: registry.get(
            tenant_id=tenant, interview_id=first["interview_id"], session=session,
        ))
        assert replay == read == first
        assert first["created_at"].endswith("+00:00")
        assert first["updated_at"].endswith("+00:00")
        assert first["status"] == "DRAFT"
        assert records.count_documents({"tenant_id": tenant}) == 1
        assert events.count_documents({"tenant_id": tenant}) == 1
        with pytest.raises(InterviewSessionNotFound):
            tx(lambda session: registry.get(
                tenant_id="tenant-other", interview_id=first["interview_id"],
                session=session,
            ))
        assert tx(lambda session: registry.list_candidate(
            tenant_id="tenant-other", candidate_id="CND-REAL",
            limit=10, offset=0, session=session,
        ))["total"] == 0

        schedule_args = {
            "tenant_id": tenant, "interview_id": first["interview_id"],
            "expected_revision": 1, "target_status": "SCHEDULED",
            "actor_principal_id": "reviewer-A",
            "reason_code": "approved-interview-slot",
            "idempotency_key": "schedule-real-hr19",
        }
        scheduled = tx(lambda session: registry.transition(
            **schedule_args, session=session,
        ))
        assert scheduled["revision"] == 2
        assert scheduled["status"] == "SCHEDULED"
        assert tx(lambda session: registry.transition(
            **schedule_args, session=session,
        )) == scheduled
        assert tx(lambda session: registry.get(
            tenant_id=tenant, interview_id=first["interview_id"], session=session,
        )) == scheduled
        event = events.find_one({
            "tenant_id": tenant, "interview_id": first["interview_id"],
            "revision": 2,
        })
        assert event["reason_code"] == "approved-interview-slot"
        assert event["action"] == "SCHEDULED"
        with pytest.raises(InterviewSessionConflict, match="STALE_REVISION"):
            tx(lambda session: registry.transition(
                tenant_id=tenant, interview_id=first["interview_id"],
                expected_revision=1, target_status="CANCELLED",
                actor_principal_id="reviewer-A", reason_code="stale-change",
                idempotency_key="stale-real-hr19", session=session,
            ))
        assert records.count_documents({"tenant_id": tenant}) == 1

        class Abort(Exception):
            """Simulate an application decision abort within atomic writes."""

        with pytest.raises(Abort):
            def cancel_then_abort(session):
                registry.transition(
                    tenant_id=tenant, interview_id=first["interview_id"],
                    expected_revision=2, target_status="CANCELLED",
                    actor_principal_id="reviewer-A", reason_code="rollback",
                    idempotency_key="cancel-abort-real-hr19", session=session,
                )
                raise Abort()
            tx(cancel_then_abort)
        assert tx(lambda session: registry.get(
            tenant_id=tenant, interview_id=first["interview_id"], session=session,
        ))["status"] == "SCHEDULED"
        assert events.count_documents({
            "tenant_id": tenant, "idempotency_key": "cancel-abort-real-hr19",
        }) == 0
    finally:
        client.drop_database(name)
        client.close()


# ARTIFACT: tests/integration/test_hr19_interview_sessions_real_mongo.py
# VERSION: v1.0.0-HR19-MONGO-REPLAY-CAS
# AUTHORITY BOUNDARY: Isolated replica-set registry evidence only.
# TENANT POSTURE: No cross-tenant visibility or write.
# FAIL-CLOSED POSTURE: Unavailable replica set means no certification.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
