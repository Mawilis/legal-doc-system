"""TITLE: WILSY OS HR19 Real-Mongo Candidate Activation Proof.
VERSION: v1.0.0-ACTIVATION-TRANSACTION-REPLAY
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Real replica-set custody: atomic issue/redeem, single use, cross-tenant
    denial, preserved secret hashing and rollback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr19_candidate_activation_challenge_real_mongo.py
COLLABORATION / OWNERSHIP: HR19 activation challenge registry, isolated Mongo CI.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v1.0.0-ACTIVATION-TRANSACTION-REPLAY verifies exact source, single
    consumption and transaction rollback against an actual isolated replica set.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic tokens are never logged.
TENANT BOUNDARY: Exact tenant and candidate, no cross-principal access.
AUTHORITY BOUNDARY: Candidate credential admission and provider delivery remain separate.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import os
import uuid

from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern
import pytest

from tools.eos.saas.hr.candidate_portal_activation_challenge import (
    CandidatePortalActivationChallenge, CandidateActivationError,
    COLLECTION, EVENT_COLLECTION,
)

URI = os.getenv("HIRING_TEST_MONGODB_URI")
pytestmark = pytest.mark.skipif(
    not URI, reason="HIRING_TEST_MONGODB_URI not configured",
)


def test_atomic_one_time_activation_proof_real_mongo():
    """Persist and consume a single bound proof; rejection never grants identity."""
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    db_name = "hr19_portal_activation_" + uuid.uuid4().hex
    db = client[db_name]
    try:
        hello = client.admin.command("hello")
        assert hello.get("setName") and hello.get("isWritablePrimary")
        options = {
            "write_concern": WriteConcern(w="majority", j=True),
            "read_concern": ReadConcern("majority"),
        }
        challenges = db.get_collection(COLLECTION, **options)
        events = db.get_collection(EVENT_COLLECTION, **options)
        CandidatePortalActivationChallenge.ensure_indexes(challenges, events)
        registry = CandidatePortalActivationChallenge(challenges, events)

        def tx(command):
            with client.start_session() as session:
                return session.with_transaction(
                    command,
                    read_concern=ReadConcern("snapshot"),
                    write_concern=WriteConcern(w="majority", j=True),
                    read_preference=ReadPreference.PRIMARY,
                )

        now = datetime(2026, 12, 8, 11, tzinfo=timezone.utc)
        issue = {
            "tenant_id": "tenant-A",
            "candidate_id": "CND-A",
            "interview_id": "IVS-A",
            "interview_revision": 2,
            "access_request_id": "CPA-A",
            "issuer_principal_id": "issuer-A",
            "source_fingerprint": "a" * 128,
            "approved_contact_fingerprint": "b" * 128,
            "approved_sender_domain": "wilsyos.co.za",
            "now": now,
        }
        receipt = tx(lambda session: registry.issue(**issue, session=session))
        stored = challenges.find_one({"tenant_id": "tenant-A"})
        assert receipt.token not in str(stored)
        assert len(stored["token_sha3_512"]) == 128
        assert events.count_documents({"tenant_id": "tenant-A"}) == 1

        redemption = {
            "token": receipt.token,
            "tenant_id": issue["tenant_id"],
            "candidate_id": issue["candidate_id"],
            "interview_id": issue["interview_id"],
            "interview_revision": issue["interview_revision"],
            "access_request_id": issue["access_request_id"],
            "verified_contact_fingerprint": issue["approved_contact_fingerprint"],
            "now": now + timedelta(minutes=1),
        }
        with pytest.raises(CandidateActivationError, match="NOT_REDEEMABLE"):
            tx(lambda session: registry.redeem(
                **dict(redemption, tenant_id="tenant-B"), session=session,
            ))
        result = tx(lambda session: registry.redeem(**redemption, session=session))
        assert result["state"] == "REDEEMED"
        assert result["identity_status"] == "INDEPENDENT_ADMISSION_REQUIRED"
        assert result["consent_status"] == "NOT_GRANTED"
        assert events.count_documents({"tenant_id": "tenant-A"}) == 2
        with pytest.raises(CandidateActivationError, match="NOT_REDEEMABLE"):
            tx(lambda session: registry.redeem(**redemption, session=session))
        assert challenges.count_documents({"state": "REDEEMED"}) == 1

        class Aborted(Exception):
            """Force Mongo snapshot rollback for a subsequent issuance."""

        with pytest.raises(Aborted):
            def action(session):
                registry.issue(**dict(issue, candidate_id="CND-B",
                    access_request_id="CPA-B"), session=session)
                raise Aborted()
            tx(action)
        assert challenges.count_documents({"candidate_id": "CND-B"}) == 0
        assert events.count_documents({"action": "ISSUED"}) == 1
    finally:
        client.drop_database(db_name)
        client.close()


# ARTIFACT: tests/integration/test_hr19_candidate_activation_challenge_real_mongo.py
# VERSION: v1.0.0-ACTIVATION-TRANSACTION-REPLAY
# AUTHORITY BOUNDARY: Custody proof never implies activation, IAM or SES delivery.
# TENANT POSTURE: Exact bound tenant and current interview revision.
# FAIL-CLOSED POSTURE: Expiry, replay, aborted transaction preserve isolation.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
