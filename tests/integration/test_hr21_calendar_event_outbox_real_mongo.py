"""TITLE: WILSY HR21 Real Mongo Calendar Event Execution Certification.
VERSION: v1.1.0-HR21-GOOGLE-ONLY-OUTBOX
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify durable event outbox semantics under majority Mongo transactions.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr21_calendar_event_outbox_real_mongo.py
COLLABORATION / OWNERSHIP: interview_calendar_event_outbox and EOS calendar worker.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-HR21-GOOGLE-ONLY-OUTBOX verifies Google-only queue admission, explicit worker identity, exact tenant,
    one-shot claims, divergent replay, unverified failure and proof mismatch.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque identities; no OAuth or candidate PII.
TENANT BOUNDARY: Exact tenant idempotency and isolation.
AUTHORITY BOUNDARY: Source-admitted queue only, not provider transmission.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations
from datetime import datetime,timezone
import os
import uuid
import pytest
from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern
from tools.eos.saas.hr.interview_calendar_event_outbox import (
    InterviewCalendarEventOutbox,CalendarEventConflict,CalendarEventError,
    COLLECTION,AUDIT_COLLECTION,
)
from tools.eos.saas.hr.interview_calendar_provider import CalendarProvider

URI=os.getenv("HIRING_TEST_MONGODB_URI")
pytestmark=pytest.mark.skipif(not URI,reason="HIRING_TEST_MONGODB_URI not configured")


def test_real_mongo_calendar_event_replay_worker_proof_and_cross_tenant():
    client=MongoClient(URI,serverSelectionTimeoutMS=5000)
    db=client["hr21_event_"+uuid.uuid4().hex]
    try:
        assert client.admin.command("hello").get("setName")
        opts={"write_concern":WriteConcern(w="majority",j=True),
              "read_concern":ReadConcern("majority")}
        records=db.get_collection(COLLECTION,**opts)
        audit=db.get_collection(AUDIT_COLLECTION,**opts)
        InterviewCalendarEventOutbox.ensure_indexes(records,audit)
        registry=InterviewCalendarEventOutbox(records=records,audit=audit)
        def tx(fn):
            with client.start_session() as sess:
                return sess.with_transaction(fn,read_concern=ReadConcern("snapshot"),
                   write_concern=WriteConcern(w="majority",j=True),
                   read_preference=ReadPreference.PRIMARY)
        correlation=CalendarProvider.correlation(
            tenant_id="TENANT-A",interview_id="IVS-A",revision=2)
        args=dict(tenant_id="TENANT-A",interview_id="IVS-A",
            interview_revision=2,connection_id="CCN-A",connection_revision=1,
            provider="GOOGLE",calendar_id="primary",action="CREATE",
            starts_at="2026-12-10T08:00:00+02:00",
            ends_at="2026-12-10T09:00:00+02:00",
            correlation=correlation,actor_principal_id="principal-A",
            idempotency_key="sync-interview-2")
        with pytest.raises(CalendarEventError,match="PROVIDER_UNSUPPORTED"):
            tx(lambda s:registry.queue(**{**args,"provider":"MICROSOFT",
                "idempotency_key":"outlook-deferred"},session=s))
        queued=tx(lambda s:registry.queue(**args,session=s))
        assert queued["status"]=="QUEUED" and queued["provider_event_id"] is None
        assert tx(lambda s:registry.queue(**args,session=s))==queued
        with pytest.raises(CalendarEventConflict,match="DIVERGENT_REPLAY"):
            tx(lambda s:registry.queue(**{**args,"calendar_id":"different"},
                                       session=s))
        with pytest.raises(Exception):
            tx(lambda s:registry.read(tenant_id="TENANT-B",
                            job_id=queued["job_id"],session=s))
        claimed=tx(lambda s:registry.claim(
            tenant_id="TENANT-A",job_id=queued["job_id"],worker_id="calendar-worker-A",session=s))
        assert claimed["status"]=="IN_FLIGHT" and claimed["lease_id"]
        assert records.find_one({"tenant_id":"TENANT-A","job_id":queued["job_id"]})["worker_id"]=="calendar-worker-A"
        with pytest.raises(CalendarEventConflict,match="NOT_CLAIMABLE"):
            tx(lambda s:registry.claim(
                tenant_id="TENANT-A",job_id=queued["job_id"],worker_id="calendar-worker-A",session=s))
        forged={"status":"PROVIDER_EVENT_READBACK_VERIFIED",
                "provider":"GOOGLE","correlation":correlation,
                "starts_at":queued["starts_at"],"ends_at":queued["ends_at"],
                "event_id":"spoof"}
        with pytest.raises(CalendarEventConflict,match="PROOF_MISMATCH"):
            tx(lambda s:registry.record_result(
                tenant_id="TENANT-A",job_id=queued["job_id"],
                lease_id=claimed["lease_id"],verified={**forged,
                    "starts_at":"2026-12-11T06:00:00Z"},session=s))
        assert registry._records.count_documents({
            "tenant_id":"TENANT-A","status":"IN_FLIGHT"})==1
        proven=tx(lambda s:registry.record_result(
            tenant_id="TENANT-A",job_id=queued["job_id"],
            lease_id=claimed["lease_id"],verified=forged,session=s))
        assert proven["status"]=="PROVIDER_VERIFIED"
        assert proven["provider_event_id"]=="spoof"
        with pytest.raises(CalendarEventConflict,match="LEASE_NOT_CURRENT"):
            tx(lambda s:registry.record_result(
                tenant_id="TENANT-A",job_id=queued["job_id"],
                lease_id=claimed["lease_id"],verified=forged,session=s))
        assert audit.count_documents({"tenant_id":"TENANT-A"})==3

        uncertain_args={**args,"interview_revision":3,
            "idempotency_key":"sync-interview-3",
            "correlation":CalendarProvider.correlation(
                tenant_id="TENANT-A",interview_id="IVS-A",revision=3)}
        second=tx(lambda s:registry.queue(**uncertain_args,session=s))
        second_claim=tx(lambda s:registry.claim(
            tenant_id="TENANT-A",job_id=second["job_id"],worker_id="calendar-worker-A",session=s))
        uncertain=tx(lambda s:registry.record_result(
            tenant_id="TENANT-A",job_id=second["job_id"],
            lease_id=second_claim["lease_id"],verified=None,session=s))
        assert uncertain["status"]=="UNCERTAIN"
        with pytest.raises(CalendarEventConflict,match="NOT_CLAIMABLE"):
            tx(lambda s:registry.claim(
                tenant_id="TENANT-A",job_id=second["job_id"],worker_id="calendar-worker-A",session=s))
    finally:
        client.drop_database(db.name)
        client.close()


# ARTIFACT: tests/integration/test_hr21_calendar_event_outbox_real_mongo.py
# VERSION: v1.1.0-HR21-GOOGLE-ONLY-OUTBOX
# AUTHORITY BOUNDARY: Registry certification, not live provider worker.
# TENANT POSTURE: Cross-tenant absent, duplicate and stale lease denied.
# FAIL-CLOSED POSTURE: Unknown acknowledgement becomes UNCERTAIN, not delivered.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
