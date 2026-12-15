"""TITLE: WILSY EOS candidate enrollment lifecycle real Mongo certification.
VERSION: v1.0.1-ENROLLMENT-LIFECYCLE-REAL-MONGO
AUTHORITY: Disposable replica-set Mongo and synthetic candidate references.
EPITOME: Certify maker/checker proposal, approval, rejection, policy-bounded
         renewal, exact tenant scope, revision fencing and atomic audit events.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_candidate_enrollment_registry_real_mongo.py
COLLABORATION / OWNERSHIP: CandidateEnrollmentRegistry and CandidatePortalSessionAdmission.
CERTIFICATION / UPDATE DATE: 2026-12-15.
CHANGELOG: v1.0.1-ENROLLMENT-LIFECYCLE-REAL-MONGO proves lifecycle persistence and transaction rollback on an isolated Mongo replica set.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic opaque IDs and digests; no identity documents or provider credentials.
TENANT BOUNDARY: Exact tenant/candidate/principal query scope.
AUTHORITY BOUNDARY: Registry behavior only; no authenticated controller or identity proof is certified.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import os
from uuid import uuid4

import pytest
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.saas.hr.candidate_enrollment_registry import (
    CandidateEnrollmentConflict,
    CandidateEnrollmentRegistry,
)

URI = os.environ.get("HIRING_TEST_MONGODB_URI")
pytestmark = pytest.mark.skipif(
    not URI, reason="HIRING_TEST_MONGODB_URI not configured",
)


def test_candidate_enrollment_lifecycle_policy_scope_and_audit_real_mongo():
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    db = client["candidate_enrollment_" + uuid4().hex]
    try:
        hello = client.admin.command("hello")
        assert hello.get("setName") and hello.get("isWritablePrimary") is True
        current = db.get_collection(
            CandidateEnrollmentRegistry.COLLECTION,
            write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        )
        events = db.get_collection(
            CandidateEnrollmentRegistry.EVENTS,
            write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        )
        CandidateEnrollmentRegistry.ensure_indexes(current, events)
        service = CandidateEnrollmentRegistry(current, events)

        def tx(callback):
            with client.start_session() as session:
                return session.with_transaction(
                    callback,
                    read_concern=ReadConcern("snapshot"),
                    write_concern=WriteConcern(w="majority", j=True),
                    read_preference=ReadPreference.PRIMARY,
                )

        tenant = "tenant-" + uuid4().hex
        candidate = "candidate-" + uuid4().hex
        principal = "candidate-principal-" + uuid4().hex
        maker, checker, renewer = "hr-maker-" + uuid4().hex, "hr-checker-" + uuid4().hex, "hr-renewer-" + uuid4().hex
        subject, evidence = "a" * 128, "b" * 128
        now = datetime.now(timezone.utc)

        proposed = tx(lambda session: service.propose(
            tenant_id=tenant, candidate_id=candidate, principal_id=principal,
            actor_id=maker, subject_binding_sha3_512=subject,
            enrollment_evidence_sha3_512=evidence, session=session,
        ))
        assert proposed["state"] == "PENDING" and proposed["revision"] == 1
        assert events.count_documents({"tenant_id": tenant}) == 1

        # Maker cannot approve their own proposal.
        with pytest.raises(CandidateEnrollmentConflict):
            tx(lambda session: service.approve(
                tenant_id=tenant, candidate_id=candidate, principal_id=principal,
                actor_id=maker, expected_revision=1,
                verified_subject_binding_sha3_512=subject,
                verified_enrollment_evidence_sha3_512=evidence,
                valid_until=now + timedelta(days=10),
                policy_max_valid_until=now + timedelta(days=20), session=session,
            ))

        approved = tx(lambda session: service.approve(
            tenant_id=tenant, candidate_id=candidate, principal_id=principal,
            actor_id=checker, expected_revision=1,
            verified_subject_binding_sha3_512=subject,
            verified_enrollment_evidence_sha3_512=evidence,
            valid_until=now + timedelta(days=10),
            policy_max_valid_until=now + timedelta(days=20), session=session,
        ))
        assert approved["state"] == "ACTIVE"
        assert approved["approval_state"] == "APPROVED"
        assert approved["revision"] == 2
        assert approved["role"] == "CANDIDATE"
        assert approved["approved_by_principal_id"] == checker

        with pytest.raises(CandidateEnrollmentConflict, match="VALIDITY_INVALID"):
            tx(lambda session: service.renew(
                tenant_id=tenant, candidate_id=candidate, principal_id=principal,
                actor_id=renewer, expected_revision=2,
                valid_until=datetime.now(timezone.utc) + timedelta(days=30),
                policy_max_valid_until=datetime.now(timezone.utc) + timedelta(days=15),
                session=session,
            ))
        assert current.find_one({"tenant_id": tenant, "candidate_id": candidate})["revision"] == 2

        renewed_until = datetime.now(timezone.utc) + timedelta(days=12)
        renewed = tx(lambda session: service.renew(
            tenant_id=tenant, candidate_id=candidate, principal_id=principal,
            actor_id=renewer, expected_revision=2,
            valid_until=renewed_until,
            policy_max_valid_until=datetime.now(timezone.utc) + timedelta(days=15),
            session=session,
        ))
        assert renewed["revision"] == 3
        assert renewed["valid_until"] <= renewed_until
        assert events.count_documents({"tenant_id": tenant}) == 3

        # Stale revision and cross-tenant reads cannot mutate or disclose.
        with pytest.raises(CandidateEnrollmentConflict, match="^CANDIDATE_ENROLLMENT_RENEWAL_CONFLICT$"):
            tx(lambda session: service.renew(
                tenant_id=tenant, candidate_id=candidate, principal_id=principal,
                actor_id=checker, expected_revision=2,
                valid_until=datetime.now(timezone.utc) + timedelta(days=5),
                policy_max_valid_until=datetime.now(timezone.utc) + timedelta(days=8),
                session=session,
            ))
        assert events.count_documents({"tenant_id": tenant}) == 3
        assert current.find_one({"tenant_id": tenant, "candidate_id": candidate})["revision"] == 3
        with pytest.raises(CandidateEnrollmentConflict, match="NOT_FOUND"):
            tx(lambda session: service.get(
                tenant_id="other-" + uuid4().hex, candidate_id=candidate,
                principal_id=principal, actor_id=checker, session=session,
            ))

        # A second pending candidate can be rejected by an independent checker.
        rejected_candidate = "candidate-" + uuid4().hex
        rejected_principal = "candidate-principal-" + uuid4().hex
        tx(lambda session: service.propose(
            tenant_id=tenant, candidate_id=rejected_candidate,
            principal_id=rejected_principal, actor_id=maker,
            subject_binding_sha3_512=subject,
            enrollment_evidence_sha3_512=evidence, session=session,
        ))
        rejected = tx(lambda session: service.reject(
            tenant_id=tenant, candidate_id=rejected_candidate,
            principal_id=rejected_principal, actor_id=checker,
            expected_revision=1, session=session,
        ))
        assert rejected["state"] == "REJECTED"
        assert rejected["approval_state"] == "REJECTED"
        assert rejected["revision"] == 2
        assert events.count_documents({
            "tenant_id": tenant, "candidate_id": rejected_candidate,
        }) == 2

        # Unique tenant/candidate enrollment prevents duplicate principals.
        with pytest.raises(DuplicateKeyError):
            tx(lambda session: current.insert_one({
                "tenant_id": tenant, "candidate_id": candidate,
                "principal_id": "different-principal", "role": "CANDIDATE",
                "state": "PENDING", "approval_state": "PENDING", "revision": 1,
            }, session=session))
    finally:
        client.drop_database(db.name)
        client.close()


# ARTIFACT: tests/integration/test_candidate_enrollment_registry_real_mongo.py
# VERSION: v1.0.1-ENROLLMENT-LIFECYCLE-REAL-MONGO
# AUTHORITY BOUNDARY: Registry transaction certification only, not HTTP IAM or identity proof.
# TENANT POSTURE: Exact scope, unique candidate and independent actors.
# FAIL-CLOSED POSTURE: No self-approval, policy overrun, cross-tenant read or stale revision.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
