"""TITLE: WILSY EOS privileged interview calendar provider execution worker.
VERSION: v1.2.0-HR21-GOOGLE-WORKER-RENEWAL
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Revalidate tenant/source/panel/calendar consent before provider event
    transmission and persist exact readback or durable uncertain result.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_calendar_event_worker.py
COLLABORATION / OWNERSHIP: calendar connection KMS registry, event outbox,
    canonical interview registry, panel IAM source and provider adapter.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: v1.2.0-HR21-GOOGLE-WORKER-RENEWAL wires explicitly injected Google OAuth renewal into the worker, with current consent and credential-generation custody before provider writes.
HISTORICAL CHANGELOG: v1.1.0-HR21-CONFIRMED-SOURCE-WORKER aligns the worker admission and pre/post provider source fences with the confirmed-interview queue contract, preserving exact revision and time checks.
HISTORICAL CHANGELOG: v1.0.1-HR21-UTC-SOURCE-AND-POST-WRITE-FENCE canonicalizes interview UTC offsets versus provider Z timestamps and revalidates current source after provider write before green custody readback.\nHISTORICAL CHANGELOG: v1.0.0-HR21-CALENDAR-WORKER-EXACT-SOURCE introduces a privileged
    one-shot job executor with exact tenant interviewer authorization, encrypted
    provider token reads, all-panel free/busy and event verification.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No logs, plaintext token persistence, candidate
    names, attendance claims, meeting secrets or unsafe provider retries.
TENANT BOUNDARY: Worker receives explicit tenant scope and rechecks all
    interview, connection and panel sources before provider network operations.
AUTHORITY BOUNDARY: Only internal trusted worker may invoke; not a public HTTP
    endpoint or generic connector. Uncertain provider writes must reconcile.
TRANSACTION BOUNDARY: Source checks/claim and result use separate Mongo sessions;
    no provider I/O occurs inside a Mongo transaction.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns execution.
"""
from __future__ import annotations

from datetime import datetime,timedelta,timezone
from typing import Any, Callable
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern
from tools.eos.saas.hr.interview_calendar_event_outbox import (
    InterviewCalendarEventOutbox,CalendarEventError,
    COLLECTION as JOBS,AUDIT_COLLECTION as AUDIT,
)
from tools.eos.saas.hr.interview_calendar_connection_registry import (
    InterviewCalendarConnectionRegistry, CalendarConnectionError,
    CONNECTION_COLLECTION as CONNECTIONS,PENDING_COLLECTION as PENDING,
    AUDIT_COLLECTION as CONNECTION_AUDIT,
)
from tools.eos.saas.hr.interview_calendar_provider import (
    CalendarProvider,CalendarProviderError,CalendarWindow,
    AuthenticatedCalendarHTTPTransport,
)
from tools.eos.saas.hr.interview_session_registry import COLLECTION as INTERVIEWS
from tools.eos.saas.hr.interview_panel_authority import (
    verify_interview_panel,InterviewPanelDenied,InterviewPanelUnavailable,
)


from tools.eos.saas.hr.interview_calendar_oauth_provider import CalendarOAuthError


class CalendarWorkerError(RuntimeError):
    """Non-sensitive exact source, provider or connection denial code."""
    def __init__(self,code: str):
        self.code=code
        super().__init__(code)


class InterviewCalendarEventWorker:
    """Run exactly one claimed calendar job, revalidating every panel calendar.

    Each connected reviewer needs exactly one active calendar account.
    The provider MAY differ across panel members; availability is checked
    individually with their scoped tokens. One designated authorized organizer
    receives the private, attendee-free event. Candidate notifications remain
    in the separate consent-gated invitation service.
    """

    def __init__(self,*,client: Any,database: Any,kms_client: Any,kms_key_id: str,
                 transport_factory: Callable=AuthenticatedCalendarHTTPTransport,
                 google_oauth_factory: Callable | None = None):
        if any(x is None for x in (client,database,kms_client)):
            raise CalendarWorkerError("CALENDAR_WORKER_SOURCE_UNAVAILABLE")
        if not callable(transport_factory):
            raise CalendarWorkerError("CALENDAR_TRANSPORT_FACTORY_REQUIRED")
        self._client=client
        self._database=database
        self._kms=kms_client
        self._key_id=kms_key_id
        self._transport_factory=transport_factory
        self._google_oauth_factory=google_oauth_factory

    def _tx(self,fn):
        """Run one majority/snapshot transaction; never wrap provider requests."""
        with self._client.start_session() as session:
            return session.with_transaction(
                fn,read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority",j=True),
                read_preference=ReadPreference.PRIMARY)

    def _outbox(self):
        """Provide canonical source outbox without silently provisioning indexes."""
        return InterviewCalendarEventOutbox(
            records=self._database[JOBS],audit=self._database[AUDIT])

    def _connections(self):
        """Bind protected tenant credentials through configured KMS custody."""
        return InterviewCalendarConnectionRegistry(
            pending=self._database[PENDING],
            connections=self._database[CONNECTIONS],
            events=self._database[CONNECTION_AUDIT],
            kms_client=self._kms,kms_key_id=self._key_id)

    def execute(self,*,tenant_id: str,job_id: str) -> dict[str,object]:
        """Execute one queued CREATE, or preserve uncertain outcome for review.

        No implicit retry after a failed or unknown external write. Refreshing
        a Google token uses separately fenced credential custody when configured.
        """
        if not isinstance(tenant_id,str) or not tenant_id:
            raise CalendarWorkerError("CALENDAR_WORKER_TENANT_REQUIRED")
        if not isinstance(job_id,str) or not job_id:
            raise CalendarWorkerError("CALENDAR_WORKER_JOB_REQUIRED")

        def admit_and_claim(tx):
            row=self._database[JOBS].find_one(
                {"tenant_id":tenant_id,"job_id":job_id,
                 "status":"QUEUED"},session=tx)
            if row is None:
                raise CalendarWorkerError("CALENDAR_WORKER_JOB_NOT_QUEUED")
            if row["action"]!="CREATE":
                raise CalendarWorkerError("CALENDAR_WORKER_ACTION_NOT_SUPPORTED")
            interview=self._database[INTERVIEWS].find_one({
                "tenant_id":tenant_id,"interview_id":row["interview_id"],
                "revision":row["interview_revision"],"status":{"$in":["SCHEDULED","CONFIRMED"]},
            },session=tx)
            if interview is None:
                raise CalendarWorkerError("CALENDAR_INTERVIEW_SOURCE_NOT_CURRENT")
            booking=interview["booking"]
            if not isinstance(booking,dict):
                raise CalendarWorkerError("CALENDAR_INTERVIEW_TIME_MISMATCH")
            try:
                source_window=CalendarWindow(
                    booking.get("starts_at"),booking.get("ends_at"))
            except CalendarProviderError as error:
                raise CalendarWorkerError("CALENDAR_INTERVIEW_TIME_MISMATCH") from error
            if (source_window.start_utc!=row["starts_at"]
                or source_window.end_utc!=row["ends_at"]):
                raise CalendarWorkerError("CALENDAR_INTERVIEW_TIME_MISMATCH")
            panel=booking.get("panel_principal_ids")
            if not isinstance(panel,list) or not panel or len(panel)!=len(set(panel)):
                raise CalendarWorkerError("CALENDAR_PANEL_SOURCE_INVALID")
            if row["actor_principal_id"] not in panel:
                raise CalendarWorkerError("CALENDAR_ORGANIZER_NOT_ASSIGNED")
            try:
                verify_interview_panel(
                    database=self._database,tenant_id=tenant_id,
                    principal_ids=panel,session=tx,
                    platform_employer=tenant_id=="WILSYTENANT-4CD2FZ4O")
            except (InterviewPanelDenied,InterviewPanelUnavailable) as error:
                raise CalendarWorkerError("CALENDAR_PANEL_AUTHORITY_DENIED") from error
            active=[]
            for principal in panel:
                matches=list(self._database[CONNECTIONS].find({
                    "tenant_id":tenant_id,"principal_id":principal,
                    "status":"ACTIVE"},session=tx).limit(2))
                if len(matches)!=1:
                    raise CalendarWorkerError("CALENDAR_PANEL_CONNECTION_REQUIRED")
                active.append(matches[0])
            organizer=[account for account in active
                       if account["connection_id"]==row["connection_id"]
                       and account["principal_id"]==row["actor_principal_id"]
                       and account["revision"]==row["connection_revision"]
                       and account["calendar_id"]==row["calendar_id"]
                       and account["provider"]==row["provider"]]
            if len(organizer)!=1:
                raise CalendarWorkerError("CALENDAR_ORGANIZER_CONNECTION_STALE")
            # Claim only AFTER all independent tenant/authority checks. The
            # provider operation follows the transaction commit.
            claimed=self._outbox().claim(
                tenant_id=tenant_id,job_id=job_id,session=tx)
            return claimed,tuple({
                "connection_id":account["connection_id"],
                "revision":account["revision"],
                "provider":account["provider"],
                "calendar_id":account["calendar_id"],
            } for account in active)

        claimed,accounts=self._tx(admit_and_claim)
        verified=None
        try:
            window=CalendarWindow(claimed["starts_at"],claimed["ends_at"])
            providers={}
            now=datetime.now(timezone.utc)
            for account in accounts:
                metadata=self._tx(lambda tx:self._connections().read(
                    tenant_id=tenant_id,connection_id=account["connection_id"],
                    session=tx))
                expiry=metadata["access_expires_at"]
                if expiry.tzinfo is None:
                    expiry=expiry.replace(tzinfo=timezone.utc)
                if (metadata["status"]!="ACTIVE"
                    or metadata["revision"]!=account["revision"]):
                    raise CalendarWorkerError("CALENDAR_ORGANIZER_CONNECTION_STALE")
                if expiry<=now+timedelta(minutes=2):
                    if account["provider"]!="GOOGLE" or not callable(self._google_oauth_factory):
                        raise CalendarWorkerError("CALENDAR_PROVIDER_TOKEN_REFRESH_REQUIRED")
                    snapshot=self._tx(lambda tx:self._connections().refresh_snapshot(
                        tenant_id=tenant_id,connection_id=account["connection_id"],
                        expected_revision=account["revision"],session=tx))
                    # Provider network exchange is outside the Mongo transaction.
                    renewed=self._google_oauth_factory().refresh_google(
                        refresh_token=snapshot["credentials"]["refresh_token"],
                        granted_scopes=tuple(snapshot["metadata"]["scopes"]))
                    self._tx(lambda tx:self._connections().persist_google_refresh(
                        tenant_id=tenant_id,connection_id=account["connection_id"],
                        expected_revision=account["revision"],
                        expected_generation=snapshot["generation"],tokens=renewed,session=tx))
                credentials=self._tx(lambda tx:self._connections().credentials_for_worker(
                    tenant_id=tenant_id,connection_id=account["connection_id"],
                    expected_revision=account["revision"],session=tx))
                transport=self._transport_factory(
                    provider=account["provider"],
                    access_token=credentials["access_token"])
                provider=CalendarProvider(provider=account["provider"],transport=transport)
                status=provider.check_availability(
                    calendar_ids=(account["calendar_id"],),window=window)
                if status["status"]!="FREE_VERIFIED_AT_CHECK":
                    raise CalendarWorkerError("CALENDAR_INTERVIEW_PANEL_BUSY")
                providers[account["connection_id"]]=provider
            source=self._tx(lambda tx:self._database[INTERVIEWS].find_one(
                {"tenant_id":tenant_id,"interview_id":claimed["interview_id"],
                 "revision":claimed["interview_revision"],"status":{"$in":["SCHEDULED","CONFIRMED"]},
                 },session=tx))
            if source is None:
                raise CalendarWorkerError("CALENDAR_INTERVIEW_CHANGED_DURING_SYNC")
            verify_window=CalendarWindow(
                source["booking"]["starts_at"],source["booking"]["ends_at"])
            if (verify_window.start_utc!=window.start_utc
                or verify_window.end_utc!=window.end_utc):
                raise CalendarWorkerError("CALENDAR_INTERVIEW_CHANGED_DURING_SYNC")
            provider=providers[claimed["connection_id"]]
            verified=provider.create_and_readback(
                calendar_id=claimed["calendar_id"],window=window,
                correlation=claimed["correlation"])
            after=self._tx(lambda tx:self._database[INTERVIEWS].find_one({
                "tenant_id":tenant_id,"interview_id":claimed["interview_id"],
                "revision":claimed["interview_revision"],"status":{"$in":["SCHEDULED","CONFIRMED"]},
            },session=tx))
            if after is None:
                verified=None
            else:
                final_window=CalendarWindow(
                    after["booking"]["starts_at"],after["booking"]["ends_at"])
                if (final_window.start_utc!=window.start_utc
                    or final_window.end_utc!=window.end_utc):
                    verified=None
        except (CalendarWorkerError,CalendarProviderError,
                CalendarConnectionError,CalendarEventError,CalendarOAuthError):
            # The exact failure is only reported to privileged operations.
            # The persisted public state remains UNCERTAIN, never green.
            pass
        except Exception:
            # Do not emit provider exception text or any token to logs/UI.
            pass
        return self._tx(lambda tx:self._outbox().record_result(
            tenant_id=tenant_id,job_id=job_id,lease_id=claimed["lease_id"],
            verified=verified,session=tx))


# ARTIFACT: tools/eos/saas/hr/interview_calendar_event_worker.py
# VERSION: v1.2.0-HR21-GOOGLE-WORKER-RENEWAL
# AUTHORITY BOUNDARY: Privileged source and independent IAM, no public route.
# TENANT POSTURE: Exact source tenant, panel accounts and provider connections.
# FAIL-CLOSED POSTURE: Uncertain writes never become provider-verified bookings.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
