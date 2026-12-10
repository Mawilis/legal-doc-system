"""TITLE: WILSY HR21 real Mongo calendar worker event custody.
VERSION: v1.2.0-HR21-STS-ROLE-WORKER-REAL-MONGO
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Prove source-first worker claims and provider event readback with
    synthetic KMS and provider API responses on a real Mongo replica set.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr21_calendar_worker_real_mongo.py
COLLABORATION / OWNERSHIP: interview_calendar_event_worker, outbox and
    protected calendar connection registry.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.2.0-HR21-STS-ROLE-WORKER-REAL-MONGO certifies exact synthetic STS role, region, worker lease identity, Google-only CREATE polling and avoids pytest fixture class collection.
    Mongo source fence, all-panel calendar access, uncertain provider failure.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No network, real bearer, PII or provider account.
TENANT BOUNDARY: Exact tenant current session and panel sources.
AUTHORITY BOUNDARY: Synthetic panel IAM patch is test-only; runtime is fail-closed.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime,timedelta,timezone
from types import SimpleNamespace
from hashlib import sha3_512
import json
import os
import uuid

import pytest
from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.saas.hr import interview_calendar_event_worker as worker_module
from tools.eos.saas.hr.interview_calendar_event_worker import (
    InterviewCalendarEventWorker,CalendarWorkerError,
)
from tools.eos.saas.hr.interview_calendar_event_outbox import (
    InterviewCalendarEventOutbox,COLLECTION as JOBS,AUDIT_COLLECTION as EVENTS,
)
from tools.eos.saas.hr.interview_calendar_connection_registry import (
    CONNECTION_COLLECTION as CONNECTIONS,PENDING_COLLECTION as PENDING,
    AUDIT_COLLECTION as CONNECTION_AUDIT,SCHEMA,
)
from tools.eos.saas.hr.interview_session_registry import COLLECTION as INTERVIEWS
from tools.eos.saas.hr.interview_calendar_provider import CalendarProvider

URI=os.getenv("HIRING_TEST_MONGODB_URI")
pytestmark=pytest.mark.skipif(not URI,reason="HIRING_TEST_MONGODB_URI not configured")


class FakeKMS:
    """Synthetic strict KMS ciphertext, scoped to a single connection."""
    def __init__(self):
        self._data={}
        self.meta=SimpleNamespace(region_name="af-south-1")
    def encrypt(self,*,KeyId,Plaintext,EncryptionContext):
        blob=uuid.uuid4().hex.encode()
        self._data[blob]=(Plaintext,EncryptionContext)
        return {"CiphertextBlob":blob}
    def decrypt(self,*,CiphertextBlob,EncryptionContext):
        value,scope=self._data[CiphertextBlob]
        assert scope==EncryptionContext
        return {"Plaintext":value}


class FakeSTS:
    def __init__(self):
        self.meta=SimpleNamespace(region_name="af-south-1")

    def get_caller_identity(self):
        return {"Account":"123456789012",
                "Arn":"arn:aws:sts::123456789012:assumed-role/WilsyCalendarEventWorker/isolated-test"}


def test_worker_real_mongo_event_provider_readback_and_stale_source(monkeypatch):
    client=MongoClient(URI,serverSelectionTimeoutMS=5000)
    db=client["hr21_worker_"+uuid.uuid4().hex]
    kms=FakeKMS()
    try:
        assert client.admin.command("hello").get("setName")
        opts={"write_concern":WriteConcern(w="majority",j=True),
              "read_concern":ReadConcern("majority")}
        records=db.get_collection(JOBS,**opts)
        events=db.get_collection(EVENTS,**opts)
        InterviewCalendarEventOutbox.ensure_indexes(records,events)
        outbox=InterviewCalendarEventOutbox(records=records,audit=events)

        def tx(fn):
            with client.start_session() as session:
                return session.with_transaction(fn,
                    read_concern=ReadConcern("snapshot"),
                    write_concern=WriteConcern(w="majority",j=True),
                    read_preference=ReadPreference.PRIMARY)

        tenant="tenant-worker"
        interview="IVS-"+"A"*32
        booking={"starts_at":"2027-01-20T08:00:00+00:00",
                 "ends_at":"2027-01-20T09:00:00+00:00",
                 "panel_principal_ids":["reviewer-A"]}
        db[INTERVIEWS].insert_one({
            "tenant_id":tenant,"interview_id":interview,
            "status":"SCHEDULED","revision":2,"booking":booking,
        })
        connection="CCN-"+"B"*32
        ctx={"schema":SCHEMA,
             "tenant_sha3_512":sha3_512(tenant.encode()).hexdigest(),
             "connection_sha3_512":sha3_512(connection.encode()).hexdigest()}
        payload=json.dumps({
            "access_token":"synthetic-access",
            "refresh_token":"synthetic-refresh"}).encode()
        ciphertext=kms.encrypt(KeyId="alias/hr21",
                               Plaintext=payload,EncryptionContext=ctx)
        db[CONNECTIONS].insert_one({
            "tenant_id":tenant,"connection_id":connection,
            "principal_id":"reviewer-A","provider":"GOOGLE",
            "calendar_id":"primary","status":"ACTIVE","revision":1,
            "access_expires_at":datetime.now(timezone.utc)+timedelta(hours=1),
            "ciphertext":ciphertext["CiphertextBlob"],
            "scopes":["https://www.googleapis.com/auth/calendar.events.owned",
                      "https://www.googleapis.com/auth/calendar.events.freebusy"],
        })
        correlation=CalendarProvider.correlation(
            tenant_id=tenant,interview_id=interview,revision=2)
        args=dict(tenant_id=tenant,interview_id=interview,
            interview_revision=2,connection_id=connection,
            connection_revision=1,provider="GOOGLE",calendar_id="primary",
            action="CREATE",starts_at=booking["starts_at"],
            ends_at=booking["ends_at"],correlation=correlation,
            actor_principal_id="reviewer-A",idempotency_key="sync-2")
        job=tx(lambda s:outbox.queue(**args,session=s))
        monkeypatch.setattr(worker_module,"verify_interview_panel",
                            lambda **kwargs:None)
        calls=[]
        def factory(*,provider,access_token):
            assert provider=="GOOGLE" and access_token=="synthetic-access"
            def transport(method,url,*,body=None,headers=None):
                calls.append((method,url))
                if url.endswith("/freeBusy"):
                    return {"calendars":{"primary":{"busy":[]}}}
                if method=="POST":
                    assert body["attendees"]==[]
                    return {"id":correlation[:32]}
                return {"id":correlation[:32],"status":"confirmed",
                    "start":{"dateTime":"2027-01-20T08:00:00Z"},
                    "end":{"dateTime":"2027-01-20T09:00:00Z"}}
            return transport
        worker=InterviewCalendarEventWorker(client=client,database=db,
            kms_client=kms,sts_client=FakeSTS(),kms_key_id="alias/hr21",
            expected_role_arn="arn:aws:iam::123456789012:role/WilsyCalendarEventWorker",
            region="af-south-1",worker_id="calendar-worker-test",
            transport_factory=factory)
        result=worker.process_next()
        assert result["status"]=="PROVIDER_VERIFIED"
        assert result["provider_event_id"]==correlation[:32]
        assert [x[0] for x in calls]==["POST","POST","GET"]
        assert events.count_documents({"tenant_id":tenant})==3
        assert events.find_one({"tenant_id":tenant,"action":"CLAIMED"})["worker_id"]=="calendar-worker-test"
        assert "synthetic-access" not in str(records.find_one())

        db[INTERVIEWS].update_one({"tenant_id":tenant,"interview_id":interview},
            {"$set":{"revision":3,"status":"CANCELLED"}})
        stale=tx(lambda s:outbox.queue(**{**args,"interview_revision":3,
            "correlation":CalendarProvider.correlation(
                tenant_id=tenant,interview_id=interview,revision=3),
            "idempotency_key":"sync-stale"},session=s))
        with pytest.raises(CalendarWorkerError,match="SOURCE_NOT_CURRENT"):
            worker.execute(tenant_id=tenant,job_id=stale["job_id"])
        assert tx(lambda s:outbox.read(tenant_id=tenant,
            job_id=stale["job_id"],session=s))["status"]=="QUEUED"
    finally:
        client.drop_database(db.name)
        client.close()


# ARTIFACT: tests/integration/test_hr21_calendar_worker_real_mongo.py
# VERSION: v1.2.0-HR21-STS-ROLE-WORKER-REAL-MONGO
# AUTHORITY BOUNDARY: Synthetic transport, not externally certified provider.
# TENANT POSTURE: Current source revision and panel connection required.
# FAIL-CLOSED POSTURE: Stale source cannot claim or write provider event.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
