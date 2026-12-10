"""TITLE: WILSY EOS interview calendar event outbox and provider custody.
VERSION: v1.2.0-HR21-WORKER-IDENTITY-AUDIT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Separate audited EOS interview scheduling authority from uncertain
    third-party calendar writes through replay-safe durable worker leases.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_calendar_event_outbox.py
COLLABORATION / OWNERSHIP: interview_session_router source, protected calendar
    connection registry, calendar provider worker, invitation outbox.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.2.0-HR21-WORKER-IDENTITY-AUDIT records the exact assumed worker identity on the exclusive lease and immutable audit event without exposing credentials or claiming invitation delivery.
HISTORICAL CHANGELOG: v1.0.0-HR21-PROVIDER-EXECUTION-OUTBOX introduces idempotent
    event intents, immutable tenant-scoped transitions, exclusive worker leases,
    exact provider readback and UNCERTAIN reconciliation boundary.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No candidate names, email, OAuth tokens, provider
    private URLs or meeting secrets in worker receipts or state projections.
TENANT BOUNDARY: All lookups, idempotency, leases and writes exact tenant.
AUTHORITY BOUNDARY: Admission caller verifies approved interview, active
    connection, current panel rights and immutable source revision. A queued
    job is NEVER a scheduled external calendar event or invitation.
TRANSACTION BOUNDARY: Caller owns Mongo session; never call provider in it.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns execution.
"""
from __future__ import annotations
from datetime import datetime,timedelta,timezone
from hashlib import sha3_512
import json
import secrets
from typing import Any, Mapping
from pymongo import ASCENDING,ReturnDocument
from pymongo.errors import DuplicateKeyError,PyMongoError

VERSION="v1.0.0-HR21-PROVIDER-EXECUTION-OUTBOX"
COLLECTION="wilsy_hr_interview_calendar_events"
AUDIT_COLLECTION="wilsy_hr_interview_calendar_event_audit"
STATES=frozenset({"QUEUED","IN_FLIGHT","PROVIDER_VERIFIED","UNCERTAIN",
                  "RECONCILE_REQUIRED","CANCELLED"})
_ACTIONS=frozenset({"CREATE","RESCHEDULE","CANCEL"})


class CalendarEventError(RuntimeError):
    """Non-sensitive code identifying a source or worker integrity failure."""
    def __init__(self,code: str):
        self.code=code
        super().__init__(code)


class CalendarEventConflict(CalendarEventError):
    """Idempotency, lease or stale source conflict requiring fresh readback."""


def _exact(value: object,code: str) -> str:
    """Reject blank or unbounded identifiers at the event boundary."""
    if not isinstance(value,str) or not 1<=len(value)<=240 or value.strip()!=value:
        raise CalendarEventError(code)
    return value


def _revision(value: object) -> int:
    """Require integer version, not a boolean, guessed or submitted timestamp."""
    if type(value) is not int or value<1:
        raise CalendarEventError("CALENDAR_EVENT_REVISION_INVALID")
    return value


def _fingerprint(payload: Mapping[str,object]) -> str:
    """SHA3-512 of exact normalized source command semantic fields."""
    return sha3_512(json.dumps(payload,sort_keys=True,
        separators=(",",":"),ensure_ascii=False).encode()).hexdigest()


class InterviewCalendarEventOutbox:
    """Durable exact-tenant calendar event intents; not an OAuth authority.

    Separate logical intent replay from execution: once a worker has attempted
    provider writes, an ambiguous acknowledgement cannot be blindly retried.
    Provider proof is accepted only with exact correlation, event ID and
    UTC source time match by the independent worker.
    """

    def __init__(self,*,records: Any,audit: Any):
        if records is None or audit is None:
            raise CalendarEventError("CALENDAR_EVENT_COLLECTION_REQUIRED")
        self._records=records
        self._audit=audit

    @staticmethod
    def ensure_indexes(records: Any,audit: Any) -> None:
        """Provision tenant-first unique idempotency and bounded polling."""
        try:
            records.create_index([("tenant_id",ASCENDING),("job_id",ASCENDING)],
                                 unique=True,name="uq_calendar_job_identity")
            records.create_index([("tenant_id",ASCENDING),("idempotency_key",ASCENDING)],
                                 unique=True,name="uq_calendar_job_idempotency")
            records.create_index([("tenant_id",ASCENDING),("interview_id",ASCENDING),
                                  ("interview_revision",ASCENDING),
                                  ("action",ASCENDING)],
                                 unique=True,name="uq_calendar_job_source_action")
            records.create_index([("status",ASCENDING),("created_at",ASCENDING)],
                                 name="ix_calendar_pending_worker")
            audit.create_index([("tenant_id",ASCENDING),("job_id",ASCENDING),
                                ("revision",ASCENDING)],
                               unique=True,name="uq_calendar_job_revision")
        except PyMongoError as error:
            raise CalendarEventError("CALENDAR_EVENT_INDEX_UNAVAILABLE") from error

    @staticmethod
    def _public(row: Mapping[str,object]) -> dict[str,object]:
        """Expose only unambiguous source and provider proof status."""
        fields=("tenant_id","job_id","interview_id","interview_revision",
                "connection_id","connection_revision","provider","calendar_id",
                "action","status","revision","correlation","provider_event_id",
                "starts_at","ends_at")
        return {name:row.get(name) for name in fields}

    def _event(self,row: Mapping[str,object],action: str,*,session: object) -> None:
        """Append immutable source event in same Mongo snapshot transaction."""
        self._audit.insert_one({
            "tenant_id":row["tenant_id"],"job_id":row["job_id"],
            "revision":row["revision"],"status":row["status"],
            "action":action,"at":datetime.now(timezone.utc),
            "worker_id":row.get("worker_id"),
            "source_interview_revision":row["interview_revision"],
            "provider_event_id":row.get("provider_event_id"),
        },session=session)

    def queue(self,*,tenant_id: str,interview_id: str,interview_revision: int,
              connection_id: str,connection_revision: int,provider: str,
              calendar_id: str,action: str,starts_at: str,ends_at: str,
              correlation: str,actor_principal_id: str,idempotency_key: str,
              session: object) -> dict[str,object]:
        """Queue one verified-source command, without claiming provider custody."""
        if session is None:
            raise CalendarEventError("CALENDAR_TRANSACTION_REQUIRED")
        tenant=_exact(tenant_id,"CALENDAR_TENANT_REQUIRED")
        interview=_exact(interview_id,"CALENDAR_INTERVIEW_REQUIRED")
        cid=_exact(connection_id,"CALENDAR_CONNECTION_REQUIRED")
        crev=_revision(connection_revision)
        irev=_revision(interview_revision)
        actor=_exact(actor_principal_id,"CALENDAR_ACTOR_REQUIRED")
        key=_exact(idempotency_key,"CALENDAR_IDEMPOTENCY_REQUIRED")
        calendar=_exact(calendar_id,"CALENDAR_ID_REQUIRED")
        if provider not in {"GOOGLE","MICROSOFT"}:
            raise CalendarEventError("CALENDAR_PROVIDER_UNSUPPORTED")
        if action not in _ACTIONS:
            raise CalendarEventError("CALENDAR_ACTION_INVALID")
        if not isinstance(correlation,str) or len(correlation)!=64 or any(
                char not in "0123456789abcdef" for char in correlation):
            raise CalendarEventError("CALENDAR_CORRELATION_INVALID")
        # ISO values are already sourced from canonical EOS booking;
        # independently validated again at provider-worker boundary.
        from tools.eos.saas.hr.interview_calendar_provider import CalendarWindow
        window=CalendarWindow(starts_at,ends_at)
        semantic={"tenant":tenant,"interview":interview,"revision":irev,
                  "connection":cid,"connection_revision":crev,
                  "provider":provider,"calendar":calendar,"action":action,
                  "start":window.start_utc,"end":window.end_utc,
                  "actor":actor,"correlation":correlation}
        digest=_fingerprint(semantic)
        try:
            prior=self._records.find_one({"tenant_id":tenant,
                                          "idempotency_key":key},session=session)
            if prior is not None:
                if prior.get("fingerprint")!=digest:
                    raise CalendarEventConflict("CALENDAR_EVENT_DIVERGENT_REPLAY")
                return self._public(prior)
            job="CJ-"+secrets.token_hex(16).upper()
            now=datetime.now(timezone.utc)
            row={"tenant_id":tenant,"job_id":job,"interview_id":interview,
                 "interview_revision":irev,"connection_id":cid,
                 "connection_revision":crev,"provider":provider,
                 "calendar_id":calendar,"action":action,
                 "starts_at":window.start_utc,"ends_at":window.end_utc,
                 "correlation":correlation,"actor_principal_id":actor,
                 "idempotency_key":key,"fingerprint":digest,
                 "status":"QUEUED","revision":1,"provider_event_id":None,
                 "lease_id":None,"created_at":now,"updated_at":now}
            self._records.insert_one(row,session=session)
            self._event(row,"QUEUED",session=session)
            return self._public(row)
        except CalendarEventError:
            raise
        except DuplicateKeyError as error:
            raise CalendarEventConflict("CALENDAR_EVENT_CONCURRENT_REQUEST") from error
        except PyMongoError as error:
            raise CalendarEventError("CALENDAR_EVENT_QUEUE_UNAVAILABLE") from error

    def claim(self,*,tenant_id: str,job_id: str,worker_id: str,session: object) -> dict[str,object]:
        """Claim once, with a unique lease; no timeout-based blind re-dispatch."""
        if session is None:
            raise CalendarEventError("CALENDAR_TRANSACTION_REQUIRED")
        tenant=_exact(tenant_id,"CALENDAR_TENANT_REQUIRED")
        job=_exact(job_id,"CALENDAR_JOB_REQUIRED")
        worker=_exact(worker_id,"CALENDAR_WORKER_ID_REQUIRED")
        lease=secrets.token_hex(24)
        now=datetime.now(timezone.utc)
        try:
            row=self._records.find_one_and_update(
                {"tenant_id":tenant,"job_id":job,"status":"QUEUED"},
                {"$set":{"status":"IN_FLIGHT","lease_id":lease,"worker_id":worker,
                         "updated_at":now},"$inc":{"revision":1}},
                return_document=ReturnDocument.AFTER,session=session)
            if row is None:
                raise CalendarEventConflict("CALENDAR_JOB_NOT_CLAIMABLE")
            self._event(row,"CLAIMED",session=session)
            return {**self._public(row),"lease_id":lease}
        except CalendarEventError:
            raise
        except PyMongoError as error:
            raise CalendarEventError("CALENDAR_EVENT_CLAIM_UNAVAILABLE") from error

    def record_result(self,*,tenant_id: str,job_id: str,lease_id: str,
                      verified: Mapping[str,object]|None,session: object) -> dict[str,object]:
        """Complete only a current worker lease with exact provider proof.

        Absence of proof -> UNCERTAIN, never successful; downstream must
        reconcile provider by stable correlation before any new write.
        """
        if session is None:
            raise CalendarEventError("CALENDAR_TRANSACTION_REQUIRED")
        tenant=_exact(tenant_id,"CALENDAR_TENANT_REQUIRED")
        job=_exact(job_id,"CALENDAR_JOB_REQUIRED")
        lease=_exact(lease_id,"CALENDAR_LEASE_REQUIRED")
        try:
            row=self._records.find_one({"tenant_id":tenant,"job_id":job,
                                        "status":"IN_FLIGHT","lease_id":lease},
                                       session=session)
            if row is None:
                raise CalendarEventConflict("CALENDAR_JOB_LEASE_NOT_CURRENT")
            target="UNCERTAIN"
            event_id=None
            if verified is not None:
                if (not isinstance(verified,Mapping)
                    or verified.get("status")!="PROVIDER_EVENT_READBACK_VERIFIED"
                    or verified.get("provider")!=row["provider"]
                    or verified.get("correlation")!=row["correlation"]
                    or verified.get("starts_at")!=row["starts_at"]
                    or verified.get("ends_at")!=row["ends_at"]
                    or not isinstance(verified.get("event_id"),str)
                    or not verified["event_id"]):
                    raise CalendarEventConflict("CALENDAR_PROVIDER_PROOF_MISMATCH")
                target="PROVIDER_VERIFIED"
                event_id=verified["event_id"]
            now=datetime.now(timezone.utc)
            new=self._records.find_one_and_update(
                {"tenant_id":tenant,"job_id":job,
                 "status":"IN_FLIGHT","lease_id":lease,"revision":row["revision"]},
                {"$set":{"status":target,"provider_event_id":event_id,
                         "updated_at":now,"lease_id":None},
                 "$inc":{"revision":1}},
                return_document=ReturnDocument.AFTER,session=session)
            if new is None:
                raise CalendarEventConflict("CALENDAR_JOB_STALE_REVISION")
            self._event(new,target,session=session)
            return self._public(new)
        except CalendarEventError:
            raise
        except PyMongoError as error:
            raise CalendarEventError("CALENDAR_EVENT_RESULT_UNAVAILABLE") from error

    def list_interview(self,*,tenant_id: str,interview_id: str,
                       session: object,limit: int=20) -> dict[str,object]:
        """Bounded, exact-tenant event jobs for one already authorized interview.

        Caller independently authorizes candidate and interview access. A
        provider-verified job is evidence of event persistence only; it is
        never evidence of email delivery, candidate RSVP, or attendance.
        """
        if session is None:
            raise CalendarEventError("CALENDAR_TRANSACTION_REQUIRED")
        tenant=_exact(tenant_id,"CALENDAR_TENANT_REQUIRED")
        interview=_exact(interview_id,"CALENDAR_INTERVIEW_REQUIRED")
        if type(limit) is not int or not 1 <= limit <= 20:
            raise CalendarEventError("CALENDAR_EVENT_PAGE_INVALID")
        try:
            rows=list(self._records.find(
                {"tenant_id":tenant,"interview_id":interview},
                session=session).sort([("created_at",-1),("job_id",1)]).limit(limit+1))
            return {
                "items":[self._public(row) for row in rows[:limit]],
                "has_more":len(rows)>limit,
                "limit":limit,
                "scope":"CURRENT_INTERVIEW_EVENT_JOBS",
            }
        except PyMongoError as error:
            raise CalendarEventError("CALENDAR_EVENT_READ_UNAVAILABLE") from error

    def read(self,*,tenant_id: str,job_id: str,session: object) -> dict[str,object]:
        """Read exact-tenant job state without revealing worker lease or tokens."""
        if session is None:
            raise CalendarEventError("CALENDAR_TRANSACTION_REQUIRED")
        tenant=_exact(tenant_id,"CALENDAR_TENANT_REQUIRED")
        job=_exact(job_id,"CALENDAR_JOB_REQUIRED")
        try:
            row=self._records.find_one({"tenant_id":tenant,"job_id":job},session=session)
            if row is None:
                raise CalendarEventError("CALENDAR_JOB_NOT_FOUND")
            return self._public(row)
        except CalendarEventError:
            raise
        except PyMongoError as error:
            raise CalendarEventError("CALENDAR_EVENT_READ_UNAVAILABLE") from error


# ARTIFACT: tools/eos/saas/hr/interview_calendar_event_outbox.py
# VERSION: v1.1.0-HR21-INTERVIEW-EVENT-STATUS-READBACK
# AUTHORITY BOUNDARY: Queue and worker claims require separately authenticated EOS.
# TENANT POSTURE: Exact-tenant replay, job read, lease and audited result.
# FAIL-CLOSED POSTURE: QUEUED/UNCERTAIN never imply provider acceptance.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
