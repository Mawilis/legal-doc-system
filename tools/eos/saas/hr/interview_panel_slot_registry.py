"""TITLE: WILSY EOS transactional interview panel slot reservations.
VERSION: v1.0.0-HR21-PANEL-SLOT-TRANSACTION-LOCK
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Deny overlapping scheduled interviews for an exact tenant's reviewer
    panel using MongoDB transaction-owned per-panel write serialization.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_panel_slot_registry.py
COLLABORATION / OWNERSHIP: Authenticated interview_session_router and canonical
    interview_session_registry remain authoritative for session lifecycle.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR21-PANEL-SLOT-TRANSACTION-LOCK protects internal EOS
    interviewer calendar conflicts with exact-tenant atomic write locks and
    historical session checks, without claiming external calendar availability.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Opaque reviewer principal IDs; no candidate PII,
    meetings, emails, provider tokens or calendar links in slot projections.
TENANT BOUNDARY: Every lock, conflict and reservation filters exact tenant.
AUTHORITY BOUNDARY: Caller verifies role, candidate, panel IAM, approved
    standards and current session revision before reserve/release.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns execution.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping
from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

LOCK_COLLECTION = "wilsy_hr_interview_panel_slot_locks"
SLOT_COLLECTION = "wilsy_hr_interview_panel_slots"
_ACTIVE_SESSION_STATES = ["SCHEDULED","CONFIRMED","IN_PROGRESS"]


class InterviewPanelSlotError(RuntimeError):
    """Machine-readable slot-source unavailability or invalid caller data."""
    def __init__(self, code: str):
        self.code=code
        super().__init__(code)


class InterviewPanelSlotConflict(InterviewPanelSlotError):
    """A verified overlap or concurrent panel reservation failed closed."""


def _exact(value: object) -> str:
    if not isinstance(value,str) or not value or value.strip()!=value or len(value)>240:
        raise InterviewPanelSlotError("INTERVIEW_PANEL_SLOT_SCOPE_INVALID")
    return value


def _window(booking: Mapping[str,object]) -> tuple[str,str]:
    """Admit only canonical timezone-aware ISO UTC source from session registry."""
    if not isinstance(booking,Mapping):
        raise InterviewPanelSlotError("INTERVIEW_PANEL_SLOT_BOOKING_INVALID")
    try:
        raw_start=booking["starts_at"]
        raw_end=booking["ends_at"]
        start=datetime.fromisoformat(str(raw_start).replace("Z","+00:00"))
        end=datetime.fromisoformat(str(raw_end).replace("Z","+00:00"))
        if start.tzinfo is None or end.tzinfo is None or start >= end:
            raise ValueError("time range")
        a=start.astimezone(timezone.utc).isoformat()
        b=end.astimezone(timezone.utc).isoformat()
        return a,b
    except (KeyError,ValueError,TypeError) as error:
        raise InterviewPanelSlotError("INTERVIEW_PANEL_SLOT_TIME_INVALID") from error


class InterviewPanelSlotRegistry:
    """Exact-tenant serializable competing panel slots within caller transaction.

    Caller must run reserve/release and canonical session.transition in the
    SAME majority snapshot MongoDB transaction. Locks are stable per reviewer;
    competing overlapping writes to the same lock force a write conflict or
    transient whole-transaction retry, preventing write-skew double booking.
    """

    def __init__(self, *, reservations: Any, locks: Any, sessions: Any):
        if reservations is None or locks is None or sessions is None:
            raise InterviewPanelSlotError("INTERVIEW_PANEL_SLOT_COLLECTION_REQUIRED")
        self._reservations=reservations
        self._locks=locks
        self._sessions=sessions

    @staticmethod
    def ensure_indexes(reservations: Any, locks: Any) -> None:
        """Create exact tenant unique resource identities outside transactions."""
        try:
            locks.create_index([("tenant_id",ASCENDING),("principal_id",ASCENDING)],
                               unique=True,name="uq_interview_panel_slot_lock")
            reservations.create_index([
                ("tenant_id",ASCENDING),("interview_id",ASCENDING),
                ("principal_id",ASCENDING)],
                unique=True,name="uq_interview_panel_slot_identity")
            reservations.create_index([
                ("tenant_id",ASCENDING),("principal_id",ASCENDING),
                ("status",ASCENDING),("starts_at",ASCENDING),("ends_at",ASCENDING)],
                name="ix_interview_panel_slot_overlap")
        except PyMongoError as error:
            raise InterviewPanelSlotError("INTERVIEW_PANEL_SLOT_INDEX_UNAVAILABLE") from error

    def _serialize(self, *, tenant: str, reviewers: tuple[str,...], session: object) -> None:
        """Write-lock every reviewer in sorted order, including first use."""
        for reviewer in sorted(set(reviewers)):
            self._locks.update_one(
                {"tenant_id":tenant,"principal_id":reviewer},
                {"$inc":{"generation":1},
                 "$setOnInsert":{"tenant_id":tenant,"principal_id":reviewer}},
                upsert=True,session=session,
            )

    def reserve(self, *, tenant_id: str, interview_id: str,
                booking: Mapping[str,object], revision: int,
                session: object) -> None:
        """Atomically reject overlapping active panels and reserve replacement."""
        tenant=_exact(tenant_id)
        interview=_exact(interview_id)
        if session is None:
            raise InterviewPanelSlotError("INTERVIEW_PANEL_SLOT_TRANSACTION_REQUIRED")
        if type(revision) is not int or revision<1:
            raise InterviewPanelSlotError("INTERVIEW_PANEL_SLOT_REVISION_INVALID")
        start,end=_window(booking)
        panel=booking.get("panel_principal_ids")
        if not isinstance(panel,(list,tuple)) or not 1<=len(panel)<=12:
            raise InterviewPanelSlotError("INTERVIEW_PANEL_SLOT_REVIEWERS_REQUIRED")
        reviewers=tuple(_exact(value) for value in panel)
        if len(set(reviewers))!=len(reviewers):
            raise InterviewPanelSlotError("INTERVIEW_PANEL_SLOT_REVIEWERS_DUPLICATE")
        try:
            self._serialize(tenant=tenant,reviewers=reviewers,session=session)
            conflicts=self._reservations.find_one({
                "tenant_id":tenant,"principal_id":{"$in":list(reviewers)},
                "status":"ACTIVE","interview_id":{"$ne":interview},
                "starts_at":{"$lt":end},"ends_at":{"$gt":start},
            },session=session)
            if conflicts is not None:
                raise InterviewPanelSlotConflict("INTERVIEW_PANEL_SLOT_ALREADY_RESERVED")
            # Historical scheduled sessions may predate this reservation index:
            # admit them as conflicts rather than pretending they are absent.
            historical=self._sessions.find_one({
                "tenant_id":tenant,"interview_id":{"$ne":interview},
                "status":{"$in":_ACTIVE_SESSION_STATES},
                "booking.panel_principal_ids":{"$in":list(reviewers)},
                "booking.starts_at":{"$lt":end},"booking.ends_at":{"$gt":start},
            },session=session)
            if historical is not None:
                raise InterviewPanelSlotConflict("INTERVIEW_PANEL_SLOT_LEGACY_CONFLICT")
            self._reservations.update_many(
                {"tenant_id":tenant,"interview_id":interview,"status":"ACTIVE"},
                {"$set":{"status":"RELEASED"}},session=session)
            for reviewer in reviewers:
                self._reservations.update_one(
                    {"tenant_id":tenant,"interview_id":interview,"principal_id":reviewer},
                    {"$set":{"tenant_id":tenant,"interview_id":interview,
                             "principal_id":reviewer,"starts_at":start,
                             "ends_at":end,"revision":revision,"status":"ACTIVE"}},
                    upsert=True,session=session)
        except InterviewPanelSlotError:
            raise
        except DuplicateKeyError as error:
            raise InterviewPanelSlotConflict("INTERVIEW_PANEL_SLOT_CONCURRENT_RESERVATION") from error
        except PyMongoError as error:
            raise InterviewPanelSlotError("INTERVIEW_PANEL_SLOT_SOURCE_UNAVAILABLE") from error

    def release(self, *, tenant_id: str, interview_id: str,
                session: object) -> None:
        """Release only the exact tenant/interview's active slots atomically."""
        tenant=_exact(tenant_id)
        interview=_exact(interview_id)
        if session is None:
            raise InterviewPanelSlotError("INTERVIEW_PANEL_SLOT_TRANSACTION_REQUIRED")
        try:
            prior=list(self._reservations.find(
                {"tenant_id":tenant,"interview_id":interview,"status":"ACTIVE"},
                {"principal_id":1},session=session))
            self._serialize(tenant=tenant,
                reviewers=tuple(_exact(row["principal_id"]) for row in prior),
                session=session)
            self._reservations.update_many(
                {"tenant_id":tenant,"interview_id":interview,"status":"ACTIVE"},
                {"$set":{"status":"RELEASED"}},session=session)
        except InterviewPanelSlotError:
            raise
        except PyMongoError as error:
            raise InterviewPanelSlotError("INTERVIEW_PANEL_SLOT_SOURCE_UNAVAILABLE") from error


# ARTIFACT: tools/eos/saas/hr/interview_panel_slot_registry.py
# VERSION: v1.0.0-HR21-PANEL-SLOT-TRANSACTION-LOCK
# AUTHORITY BOUNDARY: Authenticated caller owns admission and transaction.
# TENANT POSTURE: Tenant-scoped panel writes, conflicts and releases.
# FAIL-CLOSED POSTURE: No session scheduling when reservations overlap or fail.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
