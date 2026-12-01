"""TITLE: WILSY EOS interview panel attendance and acknowledgement registry.
VERSION: v1.1.0-HR19-RESCHEDULED-ATTENDANCE-REVISION
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Persist a current assigned panel member's own confirmed, declined,
    attended or no-show evidence without asserting candidate RSVP or delivery.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_attendance_registry.py
COLLABORATION / OWNERSHIP: Interview API, independently authenticated reviewer,
    current panel-assignment and session-state sources.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-HR19-RESCHEDULED-ATTENDANCE-REVISION requires fresh reviewer attendance for each rescheduled interview revision; old confirmations never carry forward.\nHISTORICAL CHANGELOG: v1.0.0-HR19-AUTHENTICATED-PANEL-ATTENDANCE adds revisioned exact-tenant
    independent panel participation receipts with idempotent event custody.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No candidate contact, profile data, or meeting URL.
TENANT BOUNDARY: Exact tenant, interview and actor across all reads/writes.
AUTHORITY BOUNDARY: Caller must authenticate the participating panel principal
    and verify current panel membership before mutation; no remote attendance
    is asserted. Candidate responses need separately verified portal identity.
FINANCIAL AUTHORITY BOUNDARY: No offer or monetary commitment.
TRANSACTION BOUNDARY: Caller-supplied majority snapshot Mongo transaction.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json
import secrets
from typing import Any, Mapping

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

VERSION = "v1.1.0-HR19-RESCHEDULED-ATTENDANCE-REVISION"
COLLECTION = "wilsy_hr_interview_panel_attendance"
EVENT_COLLECTION = "wilsy_hr_interview_panel_attendance_events"
SCHEMA = "wilsy.hr.interview_panel_attendance.v1"
_ALLOWED = {
    None: frozenset(("CONFIRMED", "DECLINED")),
    "CONFIRMED": frozenset(("ATTENDED", "DECLINED", "NO_SHOW")),
    "DECLINED": frozenset(),
    "ATTENDED": frozenset(),
    "NO_SHOW": frozenset(),
}


class InterviewAttendanceError(RuntimeError):
    """Stable non-PII attendance persistence or source-validation error."""

    def __init__(self, code: str) -> None:
        """Keep diagnostics bounded to an institutional status code."""
        self.code = code
        super().__init__(code)


class InterviewAttendanceConflict(InterviewAttendanceError):
    """Divergent command replay or incompatible attendance transition."""


def _exact(value: object, code: str, limit: int = 240) -> str:
    """Reject altered or absent authority, interview and reason identities."""
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > limit:
        raise InterviewAttendanceError(code)
    return value


def _now() -> datetime:
    """Return Mongo BSON millisecond-safe UTC record time."""
    now = datetime.now(timezone.utc)
    return now.replace(microsecond=(now.microsecond // 1000) * 1000)


def _hash(value: Mapping[str, object]) -> str:
    """SHA3-512 of strict non-PII attendance semantic source."""
    return sha3_512(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _public(value: Mapping[str, object]) -> dict[str, object]:
    """Emit only canonical source fields with timezone-aware instant."""
    fields = (
        "tenant_id", "interview_id", "principal_id", "candidate_id",
        "interview_revision", "status", "revision", "reason_code",
        "updated_at", "schema", "version",
    )
    if any(field not in value for field in fields) or value["schema"] != SCHEMA:
        raise InterviewAttendanceError("INTERVIEW_ATTENDANCE_SOURCE_CORRUPT")
    result = {field: value[field] for field in fields}
    clock = result["updated_at"]
    if not isinstance(clock, datetime):
        raise InterviewAttendanceError("INTERVIEW_ATTENDANCE_CLOCK_CORRUPT")
    result["updated_at"] = (
        clock.replace(tzinfo=timezone.utc) if clock.tzinfo is None
        else clock.astimezone(timezone.utc)
    ).isoformat()
    return result


class InterviewPanelAttendanceRegistry:
    """Persist independent authenticating principal's own panel attendance.

    An HR operator cannot record another principal's confirmation by supplying
    a principal ID. The route must independently verify that current request
    identity matches principal and that the member remains actively assigned.
    """

    def __init__(self, current: Any, events: Any) -> None:
        """Bind canonical collections without taking transaction ownership."""
        if current is None or events is None:
            raise InterviewAttendanceError("INTERVIEW_ATTENDANCE_COLLECTION_UNAVAILABLE")
        self.current, self.events = current, events

    @staticmethod
    def ensure_indexes(current: Any, events: Any) -> None:
        """Ensure exact-tenant unique reviewer and replay constraints."""
        try:
            current.create_index([
                ("tenant_id", ASCENDING), ("interview_id", ASCENDING),
                ("interview_revision", ASCENDING), ("principal_id", ASCENDING),
            ], unique=True, name="uq_hr19_panel_attendance_actor")
            events.create_index([
                ("tenant_id", ASCENDING), ("idempotency_key", ASCENDING),
            ], unique=True, name="uq_hr19_panel_attendance_replay")
            events.create_index([
                ("tenant_id", ASCENDING), ("attendance_id", ASCENDING),
                ("revision", ASCENDING),
            ], unique=True, name="uq_hr19_panel_attendance_revision")
        except PyMongoError as error:
            raise InterviewAttendanceError("INTERVIEW_ATTENDANCE_INDEX_UNAVAILABLE") from error

    def acknowledge(
        self, *, tenant_id: str, interview_id: str, candidate_id: str,
        interview_revision: int, principal_id: str, target_status: str,
        reason_code: str, expected_revision: int | None,
        idempotency_key: str, session: object,
    ) -> dict[str, object]:
        """Write one own-panel action and its immutable reason event.

        A first action has no current attendance revision; subsequent status
        changes require exact revision CAS. Caller rechecks current panel.
        """
        if session is None:
            raise InterviewAttendanceError("INTERVIEW_ATTENDANCE_TRANSACTION_REQUIRED")
        tenant = _exact(tenant_id, "INTERVIEW_ATTENDANCE_TENANT_INVALID")
        interview = _exact(interview_id, "INTERVIEW_ATTENDANCE_INTERVIEW_INVALID")
        candidate = _exact(candidate_id, "INTERVIEW_ATTENDANCE_CANDIDATE_INVALID")
        principal = _exact(principal_id, "INTERVIEW_ATTENDANCE_PRINCIPAL_INVALID")
        reason = _exact(reason_code, "INTERVIEW_ATTENDANCE_REASON_INVALID", 120)
        key = _exact(idempotency_key, "INTERVIEW_ATTENDANCE_KEY_INVALID", 160)
        if (type(interview_revision) is not int or interview_revision < 1
            or (expected_revision is not None
                and (type(expected_revision) is not int or expected_revision < 1))):
            raise InterviewAttendanceError("INTERVIEW_ATTENDANCE_REVISION_INVALID")
        if target_status not in {"CONFIRMED", "DECLINED", "ATTENDED", "NO_SHOW"}:
            raise InterviewAttendanceError("INTERVIEW_ATTENDANCE_STATUS_INVALID")
        semantic = {
            "tenant_id": tenant, "interview_id": interview, "candidate_id": candidate,
            "interview_revision": interview_revision, "principal_id": principal,
            "target_status": target_status, "reason_code": reason,
            "expected_revision": expected_revision,
        }
        fingerprint = _hash(semantic)
        try:
            prior = self.events.find_one(
                {"tenant_id": tenant, "idempotency_key": key}, session=session,
            )
            if prior is not None:
                if prior.get("fingerprint") != fingerprint or not isinstance(prior.get("receipt"), dict):
                    raise InterviewAttendanceConflict("INTERVIEW_ATTENDANCE_DIVERGENT_REPLAY")
                return dict(prior["receipt"])
            current = self.current.find_one({
                "tenant_id": tenant, "interview_id": interview,
                "principal_id": principal, "interview_revision": interview_revision,
            }, session=session)
            status = current.get("status") if current is not None else None
            if target_status not in _ALLOWED.get(status, frozenset()):
                raise InterviewAttendanceConflict("INTERVIEW_ATTENDANCE_TRANSITION_FORBIDDEN")
            if current is None:
                if expected_revision is not None:
                    raise InterviewAttendanceConflict("INTERVIEW_ATTENDANCE_EXPECTED_EMPTY")
                revision = 1
                attendance_id = "IAT-" + secrets.token_hex(16).upper()
            else:
                if expected_revision != current.get("revision"):
                    raise InterviewAttendanceConflict("INTERVIEW_ATTENDANCE_STALE_REVISION")
                if current.get("candidate_id") != candidate or current.get("interview_revision") != interview_revision:
                    raise InterviewAttendanceConflict("INTERVIEW_ATTENDANCE_SESSION_CHANGED")
                revision = expected_revision + 1
                attendance_id = current["attendance_id"]
            now = _now()
            next_record = {
                "tenant_id": tenant, "interview_id": interview,
                "principal_id": principal, "candidate_id": candidate,
                "interview_revision": interview_revision,
                "attendance_id": attendance_id, "status": target_status,
                "revision": revision, "reason_code": reason,
                "updated_at": now, "schema": SCHEMA, "version": VERSION,
            }
            if current is None:
                self.current.insert_one(dict(next_record), session=session)
            else:
                result = self.current.update_one(
                    {"tenant_id": tenant, "interview_id": interview,
                     "principal_id": principal, "interview_revision": interview_revision,
                     "revision": expected_revision,
                     "status": status},
                    {"$set": next_record}, session=session,
                )
                if result.matched_count != 1:
                    raise InterviewAttendanceConflict("INTERVIEW_ATTENDANCE_CONCURRENT_CHANGE")
            receipt = _public(next_record)
            self.events.insert_one({
                "tenant_id": tenant, "attendance_id": attendance_id,
                "interview_id": interview, "revision": revision,
                "idempotency_key": key, "fingerprint": fingerprint,
                "receipt": receipt, "action": target_status,
                "occurred_at": now, "schema": SCHEMA,
            }, session=session)
            return receipt
        except InterviewAttendanceError:
            raise
        except DuplicateKeyError as error:
            raise InterviewAttendanceConflict("INTERVIEW_ATTENDANCE_CONCURRENT_CONFLICT") from error
        except PyMongoError as error:
            raise InterviewAttendanceError("INTERVIEW_ATTENDANCE_WRITE_UNAVAILABLE") from error

    def list_panel(self, *, tenant_id: str, interview_id: str, session: object) -> list[dict[str, object]]:
        """Read recorded exact-tenant panel acknowledgements only."""
        tenant = _exact(tenant_id, "INTERVIEW_ATTENDANCE_TENANT_INVALID")
        interview = _exact(interview_id, "INTERVIEW_ATTENDANCE_INTERVIEW_INVALID")
        if session is None:
            raise InterviewAttendanceError("INTERVIEW_ATTENDANCE_TRANSACTION_REQUIRED")
        try:
            return [_public(row) for row in self.current.find(
                {"tenant_id": tenant, "interview_id": interview}, session=session,
            )]
        except PyMongoError as error:
            raise InterviewAttendanceError("INTERVIEW_ATTENDANCE_READ_UNAVAILABLE") from error


# ARTIFACT: tools/eos/saas/hr/interview_attendance_registry.py
# VERSION: v1.1.0-HR19-RESCHEDULED-ATTENDANCE-REVISION
# AUTHORITY BOUNDARY: Exact authenticated panel principal; no candidate RSVP claim.
# TENANT POSTURE: Unique tenant/actor/interview evidence and event keys.
# FAIL-CLOSED POSTURE: Foreign action, replay, absent revision and no identity deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
