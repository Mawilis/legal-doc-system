"""TITLE: WILSY EOS canonical interview session registry.
VERSION: v1.8.0-CANDIDATE-SOURCE-RECONCILIATION
 * CHANGELOG: v1.8.0-CANDIDATE-SOURCE-RECONCILIATION Adds audited candidate revision rebind with interview CAS, exact replay and immutable recovery evidence.
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Transactional interview booking state, panel references and immutable
    exact-tenant command events without representing invitation delivery or selection.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_session_registry.py
COLLABORATION / OWNERSHIP: The separately authenticated interview API must verify
    candidate/requisition currentness and panel IAM before invoking this registry.
CERTIFICATION / UPDATE DATE: 2026-12-07.
CHANGELOG: v1.7.0-PANEL-DRAFT-NOT-SCHEDULE allows incomplete one-reviewer panel DRAFT evidence while durable CAS rejects SCHEDULED until two distinct reviewers are authorized; later states retain source invariants.
CHANGELOG: v1.7.0-PANEL-DRAFT-NOT-SCHEDULE allows real draft persistence before provider/room enrollment, but refuses transition into scheduled or later state without a verified nonempty reference.
CHANGELOG: v1.7.0-PANEL-DRAFT-NOT-SCHEDULE restricts booking types to the three implemented client choices and enforces at least two distinct reviewers for PANEL at the durable source write, independently of UI.
CHANGELOG: v1.4.0-HR19-FROZEN-ROUND-ASSESSMENT-BASIS — Persists optional exact approved-plan identity and digest in versioned session booking; actual new HTTP admission requires a nonempty independently approved basis.\nHISTORICAL CHANGELOG: v1.3.0-HR19-MILLISECOND-COMMAND-TRUTH — Aligns command timestamps to MongoDB millisecond precision before persisted event receipts and replay.\nHISTORICAL CHANGELOG: v1.2.0-HR19-BSON-UTC-PROJECTION — Normalizes trusted BSON UTC timestamps to consistent ISO-8601 source readback and replay.\nHISTORICAL CHANGELOG: v1.1.0-HR19-IMMUTABLE-REASON-EVIDENCE — Retains normalized operator action reason on immutable transition events; no personal notes or invented delivery.\nHISTORICAL CHANGELOG: v1.0.0-HR19-SESSION-STATE — Introduces source-issued session IDs,
    tenant-first identities, revision-controlled scheduling, cancellation,
    attendance and completion, deterministic command fingerprints, atomic
    event writes, exact-tenant readback and bounded pagination.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: Store no contact details, names, narrative interview
    notes or meeting access credentials. Fail closed on unexpected source state.
TENANT BOUNDARY: Every command, event, replay and read includes exact tenant.
AUTHORITY BOUNDARY: Registry does not grant access; authenticated router must
    independently check actors, candidate stage/revision and approved requisition.
    SCHEDULED does not assert an invitation was sent or delivered. COMPLETED
    does not authorize selection, an offer, employment admission or IAM.
FINANCIAL AUTHORITY BOUNDARY: No money, FTE reservation, offer funding or
    financial execution. Kennel EOS remains exclusive financial executor.
TRANSACTION BOUNDARY: Caller owns a MongoDB transaction and passes its session
    on all reads and writes. Unique indexes must be provisioned before commands.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json
import re
import secrets
from typing import Any, Mapping

from pymongo import ASCENDING, DESCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

VERSION = "v1.8.0-CANDIDATE-SOURCE-RECONCILIATION"
COLLECTION = "wilsy_hr_interview_sessions"
EVENT_COLLECTION = "wilsy_hr_interview_session_events"
SCHEMA = "wilsy.hr.interview_session.v1"
STATUSES = frozenset({
    "DRAFT", "SCHEDULED", "CONFIRMED", "IN_PROGRESS",
    "COMPLETED", "CANCELLED", "NO_SHOW",
})
TRANSITIONS = {
    "DRAFT": frozenset({"SCHEDULED", "CANCELLED"}),
    "SCHEDULED": frozenset({"CONFIRMED", "CANCELLED", "NO_SHOW"}),
    "CONFIRMED": frozenset({"IN_PROGRESS", "CANCELLED", "NO_SHOW"}),
    "IN_PROGRESS": frozenset({"COMPLETED", "CANCELLED"}),
    "COMPLETED": frozenset(),
    "CANCELLED": frozenset(),
    "NO_SHOW": frozenset(),
}
_ID = re.compile(r"^IVS-[A-F0-9]{32}$")
_CODE = re.compile(r"^[a-z][a-z0-9_]{1,63}$")
_MAX_PANEL = 12


class InterviewSessionError(RuntimeError):
    """Stable error code, deliberately without candidate or panel personal data."""

    def __init__(self, code: str) -> None:
        """Preserve a machine-readable fail-closed code for authorized API use."""
        self.code = code
        super().__init__(code)


class InterviewSessionConflict(InterviewSessionError):
    """Command revision, lifecycle, uniqueness or idempotency conflict."""


class InterviewSessionNotFound(InterviewSessionError):
    """No session visible in the exact authorized tenant."""


def _scope(value: object, code: str, maximum: int = 240) -> str:
    """Validate exact nonempty scope without trimming and altering identity."""
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > maximum:
        raise InterviewSessionError(code)
    return value


def _session(value: object) -> object:
    """Require a caller-owned MongoDB transaction context."""
    if value is None:
        raise InterviewSessionError("INTERVIEW_SESSION_TRANSACTION_REQUIRED")
    return value


def _fingerprint(payload: Mapping[str, object]) -> str:
    """Produce a deterministic SHA3-512 fingerprint of semantic command data."""
    return sha3_512(json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")).hexdigest()


def _booking(data: Mapping[str, object]) -> dict[str, object]:
    """Validate a timezone-aware schedule and non-PII interview assignment."""
    if not isinstance(data, Mapping):
        raise InterviewSessionError("INTERVIEW_BOOKING_INVALID")
    kind = _scope(data.get("interview_type"), "INTERVIEW_TYPE_REQUIRED", 80)
    if kind not in {"STRUCTURED", "TECHNICAL", "PANEL"}:
        raise InterviewSessionError("INTERVIEW_TYPE_UNSUPPORTED")
    channel = data.get("channel")
    if channel not in {"VIDEO", "PHONE", "ONSITE"}:
        raise InterviewSessionError("INTERVIEW_CHANNEL_INVALID")
    # Drafts can be saved without an invented provider meeting reference.
    # A scheduled transition is independently gated against an empty reference.
    raw_location = data.get("location_reference", "")
    if not isinstance(raw_location, str):
        raise InterviewSessionError("INTERVIEW_LOCATION_INVALID")
    location = (_scope(raw_location, "INTERVIEW_LOCATION_REQUIRED", 180)
                if raw_location else "")
    start = data.get("starts_at")
    end = data.get("ends_at")
    if not isinstance(start, datetime) or not isinstance(end, datetime):
        raise InterviewSessionError("INTERVIEW_TIME_INVALID")
    if start.tzinfo is None or end.tzinfo is None:
        raise InterviewSessionError("INTERVIEW_TIMEZONE_REQUIRED")
    start = start.astimezone(timezone.utc)
    end = end.astimezone(timezone.utc)
    if not start < end or (end - start).total_seconds() > 8 * 3600:
        raise InterviewSessionError("INTERVIEW_DURATION_INVALID")
    panel = data.get("panel_principal_ids")
    if not isinstance(panel, (tuple, list)) or not 1 <= len(panel) <= _MAX_PANEL:
        raise InterviewSessionError("INTERVIEW_PANEL_INVALID")
    principals = [_scope(p, "INTERVIEW_PANEL_PRINCIPAL_INVALID") for p in panel]
    # Incomplete panel membership may be recorded as DRAFT intent only.
    # No SCHEDULED transition may claim that a one-reviewer panel exists.
    if len(set(principals)) != len(principals):
        raise InterviewSessionError("INTERVIEW_PANEL_DUPLICATE")
    competencies = data.get("competency_codes")
    if not isinstance(competencies, (tuple, list)) or not 1 <= len(competencies) <= 24:
        raise InterviewSessionError("INTERVIEW_COMPETENCIES_REQUIRED")
    codes = [_scope(c, "INTERVIEW_COMPETENCY_INVALID", 64) for c in competencies]
    if len(set(codes)) != len(codes) or any(_CODE.fullmatch(c) is None for c in codes):
        raise InterviewSessionError("INTERVIEW_COMPETENCIES_INVALID")
    plan_id = data.get("assessment_plan_id")
    plan_digest = data.get("assessment_plan_fingerprint")
    if (plan_id is None) != (plan_digest is None):
        raise InterviewSessionError("INTERVIEW_ASSESSMENT_PLAN_PAIR_REQUIRED")
    if plan_id is not None:
        if not isinstance(plan_id, str) or re.fullmatch(r"IAP-[A-F0-9]{32}", plan_id) is None:
            raise InterviewSessionError("INTERVIEW_ASSESSMENT_PLAN_ID_INVALID")
        if not isinstance(plan_digest, str) or re.fullmatch(r"[a-f0-9]{128}", plan_digest) is None:
            raise InterviewSessionError("INTERVIEW_ASSESSMENT_PLAN_DIGEST_INVALID")
    return {
        "interview_type": kind, "channel": channel,
        "location_reference": location,
        "starts_at": start.isoformat(), "ends_at": end.isoformat(),
        "panel_principal_ids": principals, "competency_codes": codes,
        "assessment_plan_id": plan_id,
        "assessment_plan_fingerprint": plan_digest,
    }


class InterviewSessionRegistry:
    """Persist operational interview sessions, not candidate or offer decisions.

    The authenticated caller MUST validate approved requisition, current candidate
    and exact-tenant panel eligibility in its own transaction before mutations.
    This registry does not contact calendars or invitation delivery providers.
    """

    __slots__ = ("_records", "_events")

    def __init__(self, records: Any, events: Any) -> None:
        """Bind authoritative Mongo collections; never own a Mongo session."""
        if records is None or events is None:
            raise InterviewSessionError("INTERVIEW_SESSION_COLLECTION_REQUIRED")
        self._records, self._events = records, events

    @staticmethod
    def ensure_indexes(records: Any, events: Any) -> None:
        """Provision tenant-first uniqueness, paging and command replay indexes."""
        try:
            records.create_index(
                [("tenant_id", ASCENDING), ("interview_id", ASCENDING)],
                unique=True, name="uq_interview_session_tenant_id",
            )
            records.create_index(
                [("tenant_id", ASCENDING), ("candidate_id", ASCENDING),
                 ("created_at", DESCENDING), ("interview_id", ASCENDING)],
                name="ix_interview_session_candidate_page",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)],
                unique=True, name="uq_interview_session_command_key",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("interview_id", ASCENDING),
                 ("revision", ASCENDING)],
                unique=True, name="uq_interview_session_event_revision",
            )
        except PyMongoError as error:
            raise InterviewSessionError("INTERVIEW_SESSION_INDEX_UNAVAILABLE") from error

    def _replay(
        self, tenant: str, key: str, digest: str, tx: object,
    ) -> dict[str, object] | None:
        """Return an exact command replay; reject a reused divergent key."""
        prior = self._events.find_one(
            {"tenant_id": tenant, "idempotency_key": key}, session=tx,
        )
        if prior is None:
            return None
        if prior.get("command_fingerprint") != digest:
            raise InterviewSessionConflict("INTERVIEW_SESSION_DIVERGENT_REPLAY")
        stored = self._records.find_one(
            {"tenant_id": tenant, "interview_id": prior.get("interview_id")},
            session=tx,
        )
        if stored is None:
            raise InterviewSessionError("INTERVIEW_SESSION_REPLAY_RECORD_MISSING")
        if stored.get("revision", 0) < prior.get("revision", 0):
            raise InterviewSessionError("INTERVIEW_SESSION_REPLAY_INCONSISTENT")
        receipt = prior.get("receipt")
        if not isinstance(receipt, dict) or receipt.get("revision") != prior.get("revision"):
            raise InterviewSessionError("INTERVIEW_SESSION_REPLAY_RECEIPT_INVALID")
        return dict(receipt)

    def _event(
        self, *, tenant: str, interview_id: str, revision: int,
        key: str, digest: str, action: str, actor: str,
        snapshot: dict[str, object], tx: object,
        reason_code: str | None = None,
        source_evidence: Mapping[str, object] | None = None,
    ) -> dict[str, object]:
        """Atomically append a source-owned immutable command event."""
        receipt = dict(snapshot)
        event = {
            "tenant_id": tenant, "interview_id": interview_id,
            "revision": revision, "idempotency_key": key,
            "command_fingerprint": digest, "action": action,
            "actor_principal_id": actor, "reason_code": reason_code,
            "receipt": receipt,
            "at": datetime.now(timezone.utc), "schema": SCHEMA,
        }
        if source_evidence is not None:
            event["source_evidence"] = dict(source_evidence)
        self._events.insert_one(event, session=tx)
        return receipt

    def create(
        self, *, tenant_id: str, candidate_id: str, requisition_id: str,
        candidate_revision: int, created_by_principal_id: str,
        booking: Mapping[str, object], idempotency_key: str, session: object,
    ) -> dict[str, object]:
        """Create DRAFT only after caller verifies candidate/requisition/actor.

        Idempotent replay remains exact within the tenant. New session ID is
        server-issued. The client cannot declare booking or invitation delivery.
        """
        tx = _session(session)
        tenant = _scope(tenant_id, "INTERVIEW_TENANT_REQUIRED")
        candidate = _scope(candidate_id, "INTERVIEW_CANDIDATE_REQUIRED")
        requisition = _scope(requisition_id, "INTERVIEW_REQUISITION_REQUIRED")
        actor = _scope(created_by_principal_id, "INTERVIEW_ACTOR_REQUIRED")
        key = _scope(idempotency_key, "INTERVIEW_IDEMPOTENCY_REQUIRED", 160)
        if type(candidate_revision) is not int or candidate_revision < 1:
            raise InterviewSessionError("INTERVIEW_CANDIDATE_REVISION_INVALID")
        sanitized = _booking(booking)
        semantic = {
            "action": "CREATE", "tenant_id": tenant, "candidate_id": candidate,
            "requisition_id": requisition, "candidate_revision": candidate_revision,
            "actor": actor, "booking": sanitized,
        }
        digest = _fingerprint(semantic)
        try:
            replay = self._replay(tenant, key, digest, tx)
            if replay is not None:
                return replay
            interview_id = "IVS-" + secrets.token_hex(16).upper()
            source_now = datetime.now(timezone.utc)
            now = source_now.replace(microsecond=(source_now.microsecond // 1000) * 1000)
            record = {
                "tenant_id": tenant, "interview_id": interview_id,
                "candidate_id": candidate, "requisition_id": requisition,
                "candidate_revision": candidate_revision,
                "created_by_principal_id": actor,
                "booking": sanitized, "status": "DRAFT", "revision": 1,
                "created_at": now, "updated_at": now, "schema": SCHEMA,
                "version": VERSION,
            }
            self._records.insert_one(dict(record), session=tx)
            return self._event(
                tenant=tenant, interview_id=interview_id, revision=1,
                key=key, digest=digest, action="CREATE", actor=actor,
                snapshot=self._public(record), tx=tx,
            )
        except InterviewSessionError:
            raise
        except DuplicateKeyError as error:
            raise InterviewSessionConflict("INTERVIEW_SESSION_CREATE_CONFLICT") from error
        except PyMongoError as error:
            raise InterviewSessionError("INTERVIEW_SESSION_CREATE_UNAVAILABLE") from error

    def transition(
        self, *, tenant_id: str, interview_id: str,
        expected_revision: int, target_status: str, actor_principal_id: str,
        reason_code: str, idempotency_key: str, session: object,
        replacement_booking: Mapping[str, object] | None = None,
    ) -> dict[str, object]:
        """Apply authorized lifecycle change via revision CAS and event append.

        SCHEDULED represents an internal appointment only; no invitation
        delivery or candidate confirmation is implied. Rebooking a scheduled
        appointment uses SCHEDULED -> SCHEDULED with a changed booking.
        The caller must independently authorize each operation and any actor
        allowed to assert CONFIRMED, IN_PROGRESS or COMPLETED.
        """
        tx = _session(session)
        tenant = _scope(tenant_id, "INTERVIEW_TENANT_REQUIRED")
        identifier = _scope(interview_id, "INTERVIEW_SESSION_ID_REQUIRED")
        if _ID.fullmatch(identifier) is None:
            raise InterviewSessionError("INTERVIEW_SESSION_ID_INVALID")
        actor = _scope(actor_principal_id, "INTERVIEW_ACTOR_REQUIRED")
        reason = _scope(reason_code, "INTERVIEW_REASON_REQUIRED", 120)
        key = _scope(idempotency_key, "INTERVIEW_IDEMPOTENCY_REQUIRED", 160)
        if type(expected_revision) is not int or expected_revision < 1:
            raise InterviewSessionError("INTERVIEW_REVISION_INVALID")
        if target_status not in STATUSES:
            raise InterviewSessionError("INTERVIEW_TARGET_STATUS_INVALID")
        booking = _booking(replacement_booking) if replacement_booking is not None else None
        semantic = {
            "action": "TRANSITION", "tenant_id": tenant,
            "interview_id": identifier, "expected_revision": expected_revision,
            "target_status": target_status, "actor": actor,
            "reason_code": reason, "replacement_booking": booking,
        }
        digest = _fingerprint(semantic)
        try:
            replay = self._replay(tenant, key, digest, tx)
            if replay is not None:
                return replay
            current = self._records.find_one(
                {"tenant_id": tenant, "interview_id": identifier}, session=tx,
            )
            if current is None:
                raise InterviewSessionNotFound("INTERVIEW_SESSION_NOT_FOUND")
            if current.get("revision") != expected_revision:
                raise InterviewSessionConflict("INTERVIEW_SESSION_STALE_REVISION")
            status = current.get("status")
            if status not in TRANSITIONS:
                raise InterviewSessionError("INTERVIEW_SESSION_STATE_CORRUPT")
            rebooking = status in {"SCHEDULED", "CONFIRMED"} and target_status == status and booking is not None
            if not rebooking and target_status not in TRANSITIONS[status]:
                raise InterviewSessionConflict("INTERVIEW_SESSION_TRANSITION_FORBIDDEN")
            if booking is not None and not (rebooking or (status == "DRAFT" and target_status == "SCHEDULED")):
                raise InterviewSessionConflict("INTERVIEW_SESSION_BOOKING_CHANGE_FORBIDDEN")
            # A draft without a provider/room reference is legitimate progress,
            # but it must NEVER become an internally scheduled interview.
            if target_status in {"SCHEDULED", "CONFIRMED", "IN_PROGRESS", "COMPLETED"}:
                selected = booking if booking is not None else current.get("booking")
                if not isinstance(selected, Mapping) or not selected.get("location_reference"):
                    raise InterviewSessionConflict("INTERVIEW_SCHEDULING_MEETING_REFERENCE_REQUIRED")
                if (selected.get("interview_type") == "PANEL"
                    and len(selected.get("panel_principal_ids", [])) < 2):
                    raise InterviewSessionConflict("INTERVIEW_PANEL_MINIMUM_REVIEWERS_REQUIRED")
            if rebooking and booking == current.get("booking"):
                raise InterviewSessionConflict("INTERVIEW_SESSION_BOOKING_UNCHANGED")
            source_now = datetime.now(timezone.utc)
            now = source_now.replace(microsecond=(source_now.microsecond // 1000) * 1000)
            changes: dict[str, object] = {
                "status": target_status, "revision": expected_revision + 1,
                "updated_at": now,
            }
            if booking is not None:
                changes["booking"] = booking
            result = self._records.update_one(
                {"tenant_id": tenant, "interview_id": identifier,
                 "revision": expected_revision, "status": status},
                {"$set": changes}, session=tx,
            )
            if result.matched_count != 1:
                raise InterviewSessionConflict("INTERVIEW_SESSION_CONCURRENT_CHANGE")
            updated = dict(current)
            updated.update(changes)
            return self._event(
                tenant=tenant, interview_id=identifier,
                revision=expected_revision + 1, key=key, digest=digest,
                action="RESCHEDULE" if rebooking else target_status,
                actor=actor, snapshot=self._public(updated), tx=tx,
                reason_code=reason,
            )
        except InterviewSessionError:
            raise
        except DuplicateKeyError as error:
            raise InterviewSessionConflict("INTERVIEW_SESSION_REVISION_CONFLICT") from error
        except PyMongoError as error:
            raise InterviewSessionError("INTERVIEW_SESSION_WRITE_UNAVAILABLE") from error


    def reconcile_candidate_source(
        self, *, tenant_id: str, interview_id: str, candidate_id: str,
        requisition_id: str, expected_interview_revision: int,
        expected_candidate_revision: int, new_candidate_revision: int,
        actor_principal_id: str, reason: str, idempotency_key: str,
        recovery_audit_idempotency_key: str, recovery_audit_fingerprint: str,
        session: object,
    ) -> dict[str, object]:
        """CAS-rebind one scheduled interview to an audited newer candidate source.

        The authenticated router verifies recovery audit, candidate/requisition,
        approved plan, current panel and absence of downstream decisions. This
        registry changes only the candidate revision and interview revision.
        Booking, panel and assessment-plan data remain byte-for-byte unchanged.
        """
        tx = _session(session)
        tenant = _scope(tenant_id, "INTERVIEW_TENANT_REQUIRED")
        identifier = _scope(interview_id, "INTERVIEW_SESSION_ID_REQUIRED")
        candidate = _scope(candidate_id, "INTERVIEW_CANDIDATE_REQUIRED")
        requisition = _scope(requisition_id, "INTERVIEW_REQUISITION_REQUIRED")
        actor = _scope(actor_principal_id, "INTERVIEW_ACTOR_REQUIRED")
        key = _scope(idempotency_key, "INTERVIEW_IDEMPOTENCY_REQUIRED", 160)
        audit_key = _scope(recovery_audit_idempotency_key, "INTERVIEW_RECOVERY_AUDIT_REFERENCE_REQUIRED", 160)
        reason_value = _scope(reason, "INTERVIEW_RECONCILIATION_REASON_REQUIRED", 1000)
        if len(reason_value) < 12:
            raise InterviewSessionError("INTERVIEW_RECONCILIATION_REASON_TOO_SHORT")
        if _ID.fullmatch(identifier) is None:
            raise InterviewSessionError("INTERVIEW_SESSION_ID_INVALID")
        if (type(expected_interview_revision) is not int or expected_interview_revision < 1
            or type(expected_candidate_revision) is not int or expected_candidate_revision < 1
            or type(new_candidate_revision) is not int
            or new_candidate_revision != expected_candidate_revision + 1):
            raise InterviewSessionError("INTERVIEW_RECONCILIATION_REVISION_INVALID")
        if (not isinstance(recovery_audit_fingerprint, str)
            or re.fullmatch(r"[0-9a-f]{128}", recovery_audit_fingerprint) is None):
            raise InterviewSessionError("INTERVIEW_RECOVERY_AUDIT_FINGERPRINT_INVALID")
        semantic = {
            "action": "CANDIDATE_SOURCE_RECONCILED",
            "tenant_id": tenant, "interview_id": identifier,
            "candidate_id": candidate, "requisition_id": requisition,
            "expected_interview_revision": expected_interview_revision,
            "expected_candidate_revision": expected_candidate_revision,
            "new_candidate_revision": new_candidate_revision,
            "actor": actor, "reason": reason_value,
            "recovery_audit_idempotency_key": audit_key,
            "recovery_audit_fingerprint": recovery_audit_fingerprint,
        }
        digest = _fingerprint(semantic)
        try:
            replay = self._replay(tenant, key, digest, tx)
            if replay is not None:
                return replay
            current = self._records.find_one({
                "tenant_id": tenant, "interview_id": identifier,
            }, session=tx)
            if current is None:
                raise InterviewSessionNotFound("INTERVIEW_SESSION_NOT_FOUND")
            if (current.get("candidate_id") != candidate
                or current.get("requisition_id") != requisition):
                raise InterviewSessionConflict("INTERVIEW_RECONCILIATION_SCOPE_MISMATCH")
            if current.get("revision") != expected_interview_revision:
                raise InterviewSessionConflict("INTERVIEW_SESSION_STALE_REVISION")
            if current.get("candidate_revision") != expected_candidate_revision:
                raise InterviewSessionConflict("INTERVIEW_CANDIDATE_SOURCE_NOT_STALE")
            if current.get("status") != "SCHEDULED":
                raise InterviewSessionConflict("INTERVIEW_RECONCILIATION_SCHEDULED_SESSION_REQUIRED")
            now = datetime.now(timezone.utc)
            now = now.replace(microsecond=(now.microsecond // 1000) * 1000)
            changes: dict[str, object] = {
                "candidate_revision": new_candidate_revision,
                "revision": expected_interview_revision + 1,
                "updated_at": now,
            }
            result = self._records.update_one({
                "tenant_id": tenant, "interview_id": identifier,
                "candidate_id": candidate, "requisition_id": requisition,
                "revision": expected_interview_revision,
                "candidate_revision": expected_candidate_revision,
                "status": "SCHEDULED",
            }, {"$set": changes}, session=tx)
            if result.matched_count != 1:
                raise InterviewSessionConflict("INTERVIEW_RECONCILIATION_CONCURRENT_CHANGE")
            updated = dict(current)
            updated.update(changes)
            return self._event(
                tenant=tenant, interview_id=identifier,
                revision=expected_interview_revision + 1, key=key,
                digest=digest, action="CANDIDATE_SOURCE_RECONCILED",
                actor=actor, snapshot=self._public(updated), tx=tx,
                reason_code=reason_value,
                source_evidence={
                    "kind": "APPROVED_APPLICANT_PROFILE_RECOVERY",
                    "candidate_id": candidate, "requisition_id": requisition,
                    "from_candidate_revision": expected_candidate_revision,
                    "to_candidate_revision": new_candidate_revision,
                    "recovery_audit_idempotency_key": audit_key,
                    "recovery_audit_fingerprint": recovery_audit_fingerprint,
                },
            )
        except InterviewSessionError:
            raise
        except DuplicateKeyError as error:
            raise InterviewSessionConflict("INTERVIEW_RECONCILIATION_EVENT_CONFLICT") from error
        except PyMongoError as error:
            raise InterviewSessionError("INTERVIEW_RECONCILIATION_WRITE_UNAVAILABLE") from error

    @staticmethod
    def _public(record: Mapping[str, object]) -> dict[str, object]:
        """Project exact fields; reject malformed persisted source rows."""
        fields = (
            "tenant_id", "interview_id", "candidate_id", "requisition_id",
            "candidate_revision", "created_by_principal_id", "booking",
            "status", "revision", "created_at", "updated_at", "schema", "version",
        )
        if any(field not in record for field in fields):
            raise InterviewSessionError("INTERVIEW_SESSION_SOURCE_CORRUPT")
        if record["schema"] != SCHEMA or record["status"] not in STATUSES:
            raise InterviewSessionError("INTERVIEW_SESSION_SOURCE_CORRUPT")
        projection = {field: record[field] for field in fields}
        for field in ("created_at", "updated_at"):
            value = projection[field]
            if not isinstance(value, datetime):
                raise InterviewSessionError("INTERVIEW_SESSION_TIMESTAMP_CORRUPT")
            # PyMongo returns naive UTC from the known canonical Mongo source;
            # only this trusted read boundary may restore explicit timezone.
            stamp = value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)
            projection[field] = stamp.isoformat()
        return projection

    def get(
        self, *, tenant_id: str, interview_id: str, session: object,
    ) -> dict[str, object]:
        """Read one authoritative interview; never reveal another tenant's row."""
        tenant = _scope(tenant_id, "INTERVIEW_TENANT_REQUIRED")
        identifier = _scope(interview_id, "INTERVIEW_SESSION_ID_REQUIRED")
        tx = _session(session)
        try:
            record = self._records.find_one(
                {"tenant_id": tenant, "interview_id": identifier}, session=tx,
            )
            if record is None:
                raise InterviewSessionNotFound("INTERVIEW_SESSION_NOT_FOUND")
            return self._public(record)
        except InterviewSessionError:
            raise
        except PyMongoError as error:
            raise InterviewSessionError("INTERVIEW_SESSION_READ_UNAVAILABLE") from error

    def list_candidate(
        self, *, tenant_id: str, candidate_id: str,
        limit: int, offset: int, session: object,
    ) -> dict[str, object]:
        """Return a bounded candidate interview page and exact-tenant total."""
        tenant = _scope(tenant_id, "INTERVIEW_TENANT_REQUIRED")
        candidate = _scope(candidate_id, "INTERVIEW_CANDIDATE_REQUIRED")
        tx = _session(session)
        if type(limit) is not int or not 1 <= limit <= 100:
            raise InterviewSessionError("INTERVIEW_PAGE_LIMIT_INVALID")
        if type(offset) is not int or not 0 <= offset <= 1000000:
            raise InterviewSessionError("INTERVIEW_PAGE_OFFSET_INVALID")
        predicate = {"tenant_id": tenant, "candidate_id": candidate}
        try:
            total = self._records.count_documents(predicate, session=tx)
            cursor = self._records.find(predicate, {"_id": False}, session=tx).sort(
                [("created_at", DESCENDING), ("interview_id", ASCENDING)],
            ).skip(offset).limit(limit)
            rows = [self._public(record) for record in cursor]
            return {
                "items": rows, "total": total, "limit": limit,
                "offset": offset, "hasMore": offset + len(rows) < total,
            }
        except InterviewSessionError:
            raise
        except PyMongoError as error:
            raise InterviewSessionError("INTERVIEW_SESSION_PAGE_UNAVAILABLE") from error


# =============================================================================
# WILSY OS SOVEREIGN ARTIFACT SEAL
# ARTIFACT: tools/eos/saas/hr/interview_session_registry.py
# VERSION: v1.8.0-CANDIDATE-SOURCE-RECONCILIATION
# AUTHORITY BOUNDARY: Caller-owned authenticated panel and candidate currentness.
# TENANT POSTURE: Exact-tenant transaction reads, CAS, events and replay.
# FAIL-CLOSED POSTURE: No invented confirmation, delivery, hiring or test success.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
