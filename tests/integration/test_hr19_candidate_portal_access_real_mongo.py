"""TITLE: WILSY OS HR19 Candidate Access Real-Mongo Transaction Certification.
VERSION: v1.0.0-CANDIDATE-PORTAL-REQUEST-MONGO
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify real replica-set atomic HR candidate access request, replay,
    tenant/revision isolation, committed audit and rollback without issuance.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr19_candidate_portal_access_real_mongo.py
COLLABORATION / OWNERSHIP: HR19 candidate portal access registry; isolated CI Mongo.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v1.0.0-CANDIDATE-PORTAL-REQUEST-MONGO adds real source audit,
    isolation, idempotency and rollback certification for the access gate.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque selectors; no credentials or email.
TENANT BOUNDARY: Exact tenant/candidate/interview/revision.
AUTHORITY BOUNDARY: No human identity, SES provider or consent is simulated.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import os
import uuid

from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern
import pytest

from tools.eos.saas.hr.candidate_portal_access_registry import (
    COLLECTION, EVENT_COLLECTION, CandidatePortalAccessRegistry,
    CandidatePortalAccessConflict,
)

URI = os.getenv("HIRING_TEST_MONGODB_URI")
pytestmark = pytest.mark.skipif(not URI, reason="HIRING_TEST_MONGODB_URI not configured")


def test_real_candidate_access_request_atomicity_and_isolation():
    """Prove one audit event and no source mutation across failed commands."""
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    db_name = "hr19_candidate_access_" + uuid.uuid4().hex
    db = client[db_name]
    try:
        hello = client.admin.command("hello")
        assert hello.get("setName") and hello.get("isWritablePrimary")
        options = {"write_concern": WriteConcern(w="majority", j=True),
                   "read_concern": ReadConcern("majority")}
        requests = db.get_collection(COLLECTION, **options)
        events = db.get_collection(EVENT_COLLECTION, **options)
        CandidatePortalAccessRegistry.ensure_indexes(requests, events)
        registry = CandidatePortalAccessRegistry(requests, events)

        def tx(callback):
            with client.start_session() as session:
                return session.with_transaction(
                    callback, read_concern=ReadConcern("snapshot"),
                    write_concern=WriteConcern(w="majority", j=True),
                    read_preference=ReadPreference.PRIMARY,
                )

        args = dict(tenant_id="tenant-A", candidate_id="CND-A",
                    interview_id="IVS-A", interview_revision=2,
                    source_fingerprint="a" * 128,
                    actor_principal_id="hr-A", idempotency_key="request-1")
        first = tx(lambda session: registry.request(**args, session=session))
        replay = tx(lambda session: registry.request(**args, session=session))
        readback = tx(lambda session: registry.get(
            tenant_id="tenant-A", candidate_id="CND-A",
            interview_id="IVS-A", interview_revision=2, session=session,
        ))
        assert first == replay == readback
        assert readback["status"] == "REQUESTED"
        assert readback["activation_email_status"] == "NOT_ISSUED"
        assert requests.count_documents({"tenant_id": "tenant-A"}) == 1
        assert events.count_documents({"tenant_id": "tenant-A"}) == 1
        for differing in [
            {"tenant_id": "tenant-B"},
            {"candidate_id": "CND-B"},
            {"interview_revision": 3},
            {"interview_id": "IVS-B"},
        ]:
            selectors = dict(tenant_id="tenant-A", candidate_id="CND-A",
                             interview_id="IVS-A", interview_revision=2)
            selectors.update(differing)
            assert tx(lambda session: registry.get(
                **selectors, session=session,
            )) is None

        with pytest.raises(CandidatePortalAccessConflict, match="REPLAY_CONFLICT"):
            tx(lambda session: registry.request(
                **dict(args, source_fingerprint="b" * 128), session=session,
            ))
        assert events.count_documents({"tenant_id": "tenant-A"}) == 1

        class Abort(Exception):
            """Force whole Mongo transaction rollback after the request."""

        with pytest.raises(Abort):
            def command(session):
                registry.request(
                    **dict(args, candidate_id="CND-SECOND",
                           idempotency_key="request-second"), session=session,
                )
                raise Abort()
            tx(command)
        assert requests.count_documents({"candidate_id": "CND-SECOND"}) == 0
        assert events.count_documents({"idempotency_key": "request-second"}) == 0
    finally:
        client.drop_database(db_name)
        client.close()


# ARTIFACT: tests/integration/test_hr19_candidate_portal_access_real_mongo.py
# VERSION: v1.0.0-CANDIDATE-PORTAL-REQUEST-MONGO
# AUTHORITY BOUNDARY: Registry only; no candidate identity or SES message.
# TENANT POSTURE: Exact source-owned request and isolated audit evidence.
# FAIL-CLOSED POSTURE: Replica-set absence never claims a pass.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
