"""TITLE: WILSY HR09 interview scorecard real MongoDB transactions.
VERSION: v1.1.0-HR09-PAGED-REPLICA-SET-CONTRACT
AUTHORITY: WILSY OS Core Governance.
EPITOME: Certifies immutable rubric evidence, source replay, unique reviewer
         constraint, exact tenant isolation and persisted snapshot integrity.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_interview_scorecard_registry_real_mongo.py
COLLABORATION / OWNERSHIP: Python EOS hiring CI with disposable Mongo replica set.
CERTIFICATION / UPDATE DATE: 2026-11-29.
CHANGELOG:
  v1.1.0-HR09-PAGED-REPLICA-SET-CONTRACT verifies exact read and authoritative pagination after skip in real MongoDB.
  v1.0.0-HR09-REPLICA-SET-CONTRACT — Tests source commit/readback and conflict
  handling using majority writes and snapshot transactions against real Mongo.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic non-PII rubric scores only.
TENANT BOUNDARY: Exact-tenant source lookup and event replay validation.
AUTHORITY BOUNDARY: Persistence tests; HTTP IAM separately governs commands.
FINANCIAL AUTHORITY BOUNDARY: No financial mutation.
"""
from __future__ import annotations

import os
import uuid

import pytest
from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.saas.hr.interview_scorecard_registry import (
    COLLECTION, EVENT_COLLECTION, InterviewScorecardRegistry,
    InterviewScorecardConflict,
)

URI = os.getenv("HIRING_TEST_MONGODB_URI")


@pytest.mark.skipif(not URI, reason="HIRING_TEST_MONGODB_URI not configured")
def test_interview_rubric_persists_immutably_and_replays_in_real_mongo():
    """Verify source readback, reviewer uniqueness and tenant isolation."""
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    database_name = "hr09_scorecard_" + uuid.uuid4().hex
    db = client[database_name]
    try:
        assert client.admin.command("hello").get("isWritablePrimary") is True
        records = db.get_collection(
            COLLECTION, write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        )
        events = db.get_collection(
            EVENT_COLLECTION, write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        )
        InterviewScorecardRegistry.ensure_indexes(records, events)
        registry = InterviewScorecardRegistry(records, events)
        payload = {
            "tenant_id": "tenant-hr09-synthetic", "candidate_id": "CND-HR09",
            "candidate_revision": 3, "reviewer_principal_id": "HR09-REVIEWER",
            "idempotency_key": "reviewer-1-scorecard-1",
            "scores": {
                "role_competence": 4, "problem_solving": 5,
                "communication": 3, "professional_conduct": 5,
            },
            "evidence_reference": "candidate-evidence://EVD-HR09/VER-1",
            "evidence_fingerprint": "b" * 128,
        }

        def tx(callback):
            with client.start_session() as session:
                return session.with_transaction(
                    callback,
                    read_concern=ReadConcern("snapshot"),
                    write_concern=WriteConcern(w="majority", j=True),
                    read_preference=ReadPreference.PRIMARY,
                )

        first = tx(lambda session: registry.record(**payload, session=session))
        replay = tx(lambda session: registry.record(**payload, session=session))
        assert first == replay
        readback = tx(lambda session: registry.list_candidate(
            tenant_id=payload["tenant_id"], candidate_id=payload["candidate_id"],
            limit=50, offset=0, session=session,
        ))
        assert readback == ([first], 1)
        assert tx(lambda session: registry.get(
            tenant_id=payload["tenant_id"], candidate_id=payload["candidate_id"],
            scorecard_id=first["scorecard_id"], session=session,
        )) == first
        assert tx(lambda session: registry.list_candidate(
            tenant_id=payload["tenant_id"], candidate_id=payload["candidate_id"],
            limit=50, offset=1, session=session,
        )) == ([], 1)
        assert tx(lambda session: registry.list_candidate(
            tenant_id="tenant-hr09-other", candidate_id=payload["candidate_id"],
            limit=50, offset=0, session=session,
        )) == ([], 0)
        assert records.count_documents({"tenant_id": payload["tenant_id"]}) == 1
        assert events.count_documents({"tenant_id": payload["tenant_id"]}) == 1
        with pytest.raises(InterviewScorecardConflict) as error:
            tx(lambda session: registry.record(
                **{**payload, "scores": {**payload["scores"], "communication": 4}},
                session=session,
            ))
        assert error.value.code == "INTERVIEW_DIVERGENT_REPLAY"
        with pytest.raises(InterviewScorecardConflict) as error:
            tx(lambda session: registry.record(
                **{**payload, "idempotency_key": "second-key-same-reviewer"},
                session=session,
            ))
        assert error.value.code == "INTERVIEW_REVIEWER_ALREADY_RECORDED"
        assert records.count_documents({"tenant_id": payload["tenant_id"]}) == 1
    finally:
        client.drop_database(database_name)
        client.close()


# ARTIFACT: tests/integration/test_interview_scorecard_registry_real_mongo.py
# VERSION: v1.1.0-HR09-PAGED-REPLICA-SET-CONTRACT
# AUTHORITY BOUNDARY: Isolated persistence certificate only; HR IAM unchanged.
# TENANT POSTURE: Disposable exact-tenant scoped snapshot transactions.
# FAIL-CLOSED POSTURE: Divergent and duplicate scorer commands must reject.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
