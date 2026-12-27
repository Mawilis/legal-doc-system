"""TITLE: WILSY EOS governed interview session HTTP operations.
VERSION: v1.33.0-FOUNDER-REJECTION-PANEL-SEMANTICS
CHANGELOG: v1.14.0-HR19-COMPLETED-EVIDENCE-RECONCILIATION permits a narrowly scoped assigned-reviewer repair for legacy completed interviews with missing exact-revision scorecard and recommendation evidence; late scorecards seal their completion-time provenance.
CHANGELOG: v1.33.0-FOUNDER-REJECTION-PANEL-SEMANTICS allows Founder rejection after complete panel evidence even when recommendations are HOLD or DECLINE; approval still requires unanimous ADVANCE.\nCHANGELOG: v1.27.0-SINGLE-USE-FOUNDER-FIRST-HIRE permits one Founder selection decision per tenant and blocks reuse after the first recorded decision.\nCHANGELOG: v1.26.0-FOUNDER-FIRST-HIRE-EMPLOYEE-LEDGER-GATE restricts the exception to zero admitted employees in the canonical tenant employee ledger.\nCHANGELOG: v1.25.0-CANONICAL-FOUNDER-FIRST-HIRE-SELECTION adds a separately authenticated canonical Founder first-hire decision route and exact Founder authority projection; HR Director governance remains unchanged.\nCHANGELOG: v1.24.0-UTC-AWARE-DIRECTOR-SOURCE-READ decodes persisted HR Director effective_at timestamps with explicit UTC-aware BSON options, preventing valid active office-holder records from failing closed as malformed.\nCHANGELOG: v1.23.0-SELECTION-APPROVER-IDENTITY-STRICTNESS exposes the current exact-tenant HR Director office-holder(s) eligible under the maker/checker rule, with strictly validated tenant-bound names and no implied IAM grant.
CHANGELOG: v1.15.0-HR-GOVERNANCE-AWARE-SELECTION resolves the exact tenant's active HR Director office-holder set in the selection transaction; a sole active director may make the separately recorded selection despite also being the interviewer, while multiple-director tenants retain distinct selector and reviewer/creator checks.
CHANGELOG: v1.21.0-HR21-STRUCTURED-INTERVIEW-OBSERVATIONS captures reviewer-authored criterion observations and only reads external candidate evidence when an optional complete reference/digest pair is supplied.
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Authorize exact-tenant interview booking commands against current
    candidate and approved requisition truth and preserve scorecard separation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/interview_session_router.py
COLLABORATION / OWNERSHIP: Included beneath canonical /hr/hiring router;
    reuses canonical candidate, headcount and interview session registries.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v1.21.0-HR21-STRUCTURED-INTERVIEW-OBSERVATIONS gates calendar event queue/readback with separate least-privilege permissions; candidate interview lifecycle retains its existing authority.
HISTORICAL CHANGELOG: v1.18.0-INVITATION-READINESS-PROJECTION exposes read-only current candidate opt-in and independently approved enrollment readiness to HR before queueing; actual queue rechecks all tenant, consent and authority gates, no proxy grant or delivery claim.
CHANGELOG: v1.17.0-REVIEWER-DIRECTORY-SOURCE-GATES requires exact candidate INTERVIEW stage and approved source requisition even for named reviewer discovery; no loose HR directory enumeration.
CHANGELOG: v1.17.0-REVIEWER-DIRECTORY-SOURCE-GATES permits genuinely unscheduled EOS drafts without a fabricated provider reference, preserving durable state gate at scheduling.
CHANGELOG: v1.15.0-HR-VERIFIED-PANEL-NAME-PICKER exposes bounded exact-tenant named reviewer choices through current panel authority and user-profile readback without inferring employment, invitation or grant.
CHANGELOG: v1.14.0-HR21-CALENDAR-STATUS-BY-INTERVIEW exposes bounded candidate+interview authorized calendar event custody with EOS source checks, no token or RSVP claims.
HISTORICAL CHANGELOG: v1.13.0-HR21-GOVERNED-CALENDAR-EVENT-QUEUE exposes EOS-authenticated source-checked calendar event intent and receipt endpoints, binds active interviewer connection and approved plan, and keeps external provider writes worker-only.
HISTORICAL CHANGELOG: v1.12.1-HR21-EXPLICIT-PANEL-SLOT-INJECTION exposes the exact panel slot collection binding as a testable function without weakening production reservations or source IAM.
HISTORICAL CHANGELOG: v1.12.0-HR21-TRANSACTIONAL-PANEL-CONFLICT-GATE serializes per-tenant interviewer reservations with Mongo write locks on schedule/reschedule and releases on terminal cancellation, preserving replay and maker authority.
HISTORICAL CHANGELOG: v1.11.1-HR20-LEGACY-CLOSURE-PROOF inspects the exact recommendation scorecard ID for legacy versus round schema, preserving verified exact-lookup and fingerprint checks without requiring an absent legacy field.
HISTORICAL CHANGELOG: v1.11.0-HR19-FROZEN-BOOKING-PLAN-ADMISSION requires an independently approved frozen job plan at new booking, preserves plan on reschedule, and rejects round scoring against any substituted plan version.
HISTORICAL CHANGELOG: v1.10.2-HR19-NO-LEGACY-RECOMMENDATION-BYPASS rejects new reviewer recommendations from historic ISC scorecards; only approved-plan exact-round IRS evidence can authorize new decision.
HISTORICAL CHANGELOG: v1.10.1-HR19-STRICT-ROUND-RATINGS rejects float, string, bool and out-of-band round ratings at Pydantic HTTP admission.
HISTORICAL CHANGELOG: v1.10.0-HR19-ROUND-SCORECARD-OUTCOME-PROOF validates exact-session V2 scorecard proof for reviewer recommendations and all-panel completion while retaining historical V1 receipts.
HISTORICAL CHANGELOG: v1.9.0-HR19-AUTHENTICATED-MULTIROUND-SCORECARD mounts exact tenant/candidate/interview approved-plan scoring commands, bounded round reads and legacy historical proof lookup.
HISTORICAL CHANGELOG: v1.8.0-HR19-APPROVED-ROUND-SCORECARD-HTTP records approved-plan-bound, exact-session reviewer scores and source evidence via separate v2 endpoints; legacy history retained read-only.
HISTORICAL CHANGELOG: v1.7.0-HR19-PANEL-EVIDENCE-FIRST-GATE checks complete source-owned panel recommendations before opening scorecard custody; absent panel evidence returns the correct non-disclosing 409, without bypassing scorecard verification.
HISTORICAL CHANGELOG: v1.6.0-HR19-EXPLICIT-CONSENT-INVITATIONS — Allows authorized HR to queue non-sent interview invitations only against current candidate-only consent, approved enrollment and exact scheduled interview revision.
HISTORICAL CHANGELOG: v1.5.0-HR19-PANEL-ATTENDANCE-ROUTES — Records independently authenticated panel acknowledgement and status per exact interview revision, with no candidate RSVP or delivery inference.
HISTORICAL CHANGELOG: v1.4.0-HR19-ALL-PANEL-COMPLETE-GATE — Requires every assigned panel member's verified current-revision scorecard and separately persisted recommendation before declaring the interview completed.
HISTORICAL CHANGELOG: v1.3.0-HR19-GOVERNED-OUTCOME-ROUTES — Adds reviewer recommendation and independent HR Director selection commands tied to verified scorecards, candidate revision, current panel and maker-checker.
HISTORICAL CHANGELOG: v1.2.0-HR19-CURRENT-PANEL-ADMISSION — Admits independently verified active panel principals from exact tenant identity, membership, business capacity and IAM read-grant authority; scheduling and completion remain independent.
HISTORICAL CHANGELOG: v1.1.0-HR19-SCORECARD-GATED-COMPLETION — Rejects COMPLETED without a current immutable verified scorecard from assigned actor.
HISTORICAL CHANGELOG: v1.0.0-HR19-INTERVIEW-ROUTES — Introduces guarded session create,
    detail, paged read, status and reschedule commands with exact tenant,
    revision, evidence and independent source currentness checks.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No exposed applicant PII, meeting credentials,
    narrative notes or artificial notification receipts.
TENANT BOUNDARY: All authentication, registry transactions and source reads
    use the caller's exact tenant and never accept tenant IDs from request body.
AUTHORITY BOUNDARY: Existing canonical candidate transition/read capabilities
    guard operations. Current panel sources must independently verify active eligibility and grants;
    panel membership must be current and independently IAM-granted;
    otherwise fail closed. A schedule is not a delivered invitation,
    confirmation is an internal assertion, and completion is not selection.
FINANCIAL AUTHORITY BOUNDARY: No FTE/monetary commitment or execution.
TRANSACTION BOUNDARY: Caller-owned majority/snapshot Mongo transactions.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json
from typing import Annotated, Literal

from bson.codec_options import CodecOptions
from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.auth.tenant_business_role_repository import (
    COLLECTION as TENANT_BUSINESS_ROLE_COLLECTION,
    MULTI_COLLECTION as TENANT_BUSINESS_ROLE_MULTI_COLLECTION,
)
from tools.eos.api.headcount_requisition_router import _require_canonical_founder_designation
from tools.eos.saas.domain.headcount_requisition import WILSY_COMPANY_TENANT_ID

from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization, TenantAuthorizationContext,
)
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.domain.hiring_lifecycle import CandidateStage
from tools.eos.saas.domain.headcount_requisition import RequisitionStatus
from tools.eos.saas.hr.hiring_lifecycle_registry import (
    HiringLifecycleRegistry, HiringLifecycleNotFound, HiringLifecycleRegistryError,
    CANDIDATE_COLLECTION, OFFER_COLLECTION, EVENT_COLLECTION,
)
from tools.eos.saas.hr.headcount_requisition_registry import (
    HeadcountRequisitionRegistry, HeadcountRequisitionNotFound,
    HeadcountRequisitionRegistryError, COLLECTION as HEADCOUNT_COLLECTION,
    EVENT_COLLECTION as HEADCOUNT_EVENTS,
)
from tools.eos.saas.hr.interview_contact_consent_registry import (
    InterviewContactConsentRegistry, InterviewConsentError,
    COLLECTION as CONTACT_CONSENTS,
    EVENT_COLLECTION as CONTACT_CONSENT_EVENTS,
)
from tools.eos.saas.hr.interview_invitation_outbox import (
    InterviewInvitationOutbox, InterviewInvitationError,
    InterviewInvitationConflict, InterviewInvitationNotFound,
    COLLECTION as INVITATION_COLLECTION,
    EVENT_COLLECTION as INVITATION_EVENTS,
)
from tools.eos.saas.hr.offer_candidate_session_admission import (
    CandidatePortalSessionAdmission,
)
from tools.eos.saas.hr.candidate_portal_access_registry import (
    CandidatePortalAccessRegistry, CandidatePortalAccessError,
    CandidatePortalAccessConflict, COLLECTION as PORTAL_ACCESS_COLLECTION,
    EVENT_COLLECTION as PORTAL_ACCESS_EVENTS,
)
from tools.eos.saas.hr.interview_attendance_registry import (
    InterviewPanelAttendanceRegistry, InterviewAttendanceError,
    InterviewAttendanceConflict, COLLECTION as ATTENDANCE_COLLECTION,
    EVENT_COLLECTION as ATTENDANCE_EVENTS,
)
from tools.eos.saas.hr.interview_outcome_registry import (
    InterviewOutcomeRegistry, InterviewOutcomeConflict, InterviewOutcomeError,
    InterviewOutcomeNotFound,
    REVIEW_COLLECTION, SELECTION_COLLECTION, EVENT_COLLECTION as OUTCOME_EVENTS,
)
from tools.eos.saas.hr.interview_panel_authority import (
    verify_interview_panel, InterviewPanelDenied, InterviewPanelUnavailable,
)
from tools.eos.saas.hr.interview_scorecard_registry import (
    InterviewScorecardRegistry, InterviewScorecardError,
    COLLECTION as SCORECARD_COLLECTION, EVENT_COLLECTION as SCORECARD_EVENTS,
)
from tools.eos.saas.domain.candidate_evidence import CandidateEvidenceKind
from tools.eos.saas.hr.candidate_evidence_registry import (
    CandidateEvidenceRegistry, CandidateEvidenceRegistryNotFound,
    COLLECTION as CANDIDATE_EVIDENCE_COLLECTION,
    EVENT_COLLECTION as CANDIDATE_EVIDENCE_EVENTS,
)
from tools.eos.saas.hr.interview_assessment_plan_registry import (
    InterviewAssessmentPlanRegistry, InterviewPlanError, InterviewPlanNotFound,
    COLLECTION as ASSESSMENT_PLANS, EVENT_COLLECTION as ASSESSMENT_PLAN_EVENTS,
)
from tools.eos.saas.hr.interview_round_scorecard_registry import (
    InterviewRoundScorecardRegistry, InterviewRoundScorecardError,
    InterviewRoundScorecardConflict, InterviewRoundScorecardNotFound,
    COLLECTION as ROUND_SCORECARDS, EVENT_COLLECTION as ROUND_SCORECARD_EVENTS,
)
from tools.eos.saas.hr.interview_session_registry import (
    InterviewSessionRegistry, InterviewSessionError, InterviewSessionConflict,
    InterviewSessionNotFound, COLLECTION as SESSION_COLLECTION,
    EVENT_COLLECTION as SESSION_EVENTS,
)
from tools.eos.saas.hr.interview_panel_slot_registry import (
    InterviewPanelSlotRegistry, InterviewPanelSlotError, InterviewPanelSlotConflict,
    SLOT_COLLECTION as PANEL_SLOTS, LOCK_COLLECTION as PANEL_SLOT_LOCKS,
)
from tools.eos.saas.hr.interview_calendar_provider import CalendarProvider, CalendarWindow
from tools.eos.saas.hr.interview_calendar_event_outbox import (
    InterviewCalendarEventOutbox, CalendarEventError, CalendarEventConflict,
    COLLECTION as CALENDAR_EVENTS, AUDIT_COLLECTION as CALENDAR_EVENT_AUDIT,
)
from tools.eos.saas.hr.interview_calendar_connection_registry import (
    CONNECTION_COLLECTION as CALENDAR_CONNECTIONS,
)

VERSION = "v1.33.0-FOUNDER-REJECTION-PANEL-SEMANTICS"
router = APIRouter(tags=["Hiring Interviews"])

_READ = RequireTenantAuthorization(
    "hr:hiring_candidate:read", "hr_hiring_candidate_read",
    platform_employer_permission_id="platform_employer:hiring_candidate:read",
    platform_employer_operation="platform_employer_hiring_candidate_read",
)
_WRITE = RequireTenantAuthorization(
    "hr:hiring_candidate:transition", "hr_hiring_candidate_transition",
    platform_employer_permission_id="platform_employer:hiring_candidate:transition",
    platform_employer_operation="platform_employer_hiring_candidate_transition",
)

_CALENDAR_READ = RequireTenantAuthorization(
    "hr:interview_calendar:read", "hr_interview_calendar_read",
    platform_employer_permission_id="platform_employer:interview_calendar:read",
    platform_employer_operation="platform_employer_interview_calendar_read",
)
_CALENDAR_MANAGE = RequireTenantAuthorization(
    "hr:interview_calendar:manage", "hr_interview_calendar_manage",
    platform_employer_permission_id="platform_employer:interview_calendar:manage",
    platform_employer_operation="platform_employer_interview_calendar_manage",
)

_FOUNDER_FIRST_HIRE = RequireTenantAuthorization(
    "hr:headcount_requisition:decide", "hr_headcount_requisition_decide",
    platform_employer_permission_id="platform_employer:headcount_requisition:decide",
    platform_employer_operation="platform_employer_headcount_requisition_decide",
)

_SELECTION_DECIDE = RequireTenantAuthorization(
    "hr:interview_selection:decide", "hr_interview_selection_decide",
    platform_employer_permission_id="platform_employer:interview_selection:decide",
    platform_employer_operation="platform_employer_interview_selection_decide",
)


class StrictBody(BaseModel):
    """Reject extra command fields, especially forged tenant, actor or time."""

    model_config = ConfigDict(extra="forbid")


class InterviewBooking(StrictBody):
    """Client booking proposal; only EOS persists its authoritative source ID."""

    interview_type: str = Field(min_length=1, max_length=80)
    channel: Literal["VIDEO", "PHONE", "ONSITE"]
    # Drafts may omit a location; the EOS schedule transition requires one.
    location_reference: str = Field(default="", max_length=180)
    starts_at: datetime
    ends_at: datetime
    panel_principal_ids: list[str] = Field(min_length=1, max_length=12)
    competency_codes: list[str] = Field(min_length=1, max_length=24)
    assessment_plan_id: str | None = Field(
        default=None, pattern=r"^IAP-[A-F0-9]{32}$",
    )
    assessment_plan_fingerprint: str | None = Field(
        default=None, pattern=r"^[a-f0-9]{128}$",
    )


class InterviewCalendarEventRequest(StrictBody):
    """Queue an approved interview's source-backed calendar event intent."""

    expected_interview_revision: int = Field(strict=True, ge=1)
    connection_id: str = Field(min_length=1,max_length=240)
    connection_revision: int = Field(strict=True,ge=1)


class InterviewCreate(StrictBody):
    """Requisition and candidate revision must match exact current source."""

    requisition_id: str = Field(min_length=1, max_length=180)
    expected_candidate_revision: int = Field(strict=True, ge=1)
    booking: InterviewBooking


class InterviewTransition(StrictBody):
    """Revision/CAS protected transition; no externally asserted delivery."""

    expected_revision: int = Field(strict=True, ge=1)
    target_status: Literal[
        "SCHEDULED", "CONFIRMED", "IN_PROGRESS", "COMPLETED",
        "CANCELLED", "NO_SHOW",
    ]
    reason_code: str = Field(min_length=1, max_length=120)
    replacement_booking: InterviewBooking | None = None


class PanelAttendanceBody(StrictBody):
    """Own attendance status, never candidate RSVP or another actor's response."""

    expected_interview_revision: int = Field(strict=True, ge=1)
    expected_attendance_revision: int | None = Field(default=None, strict=True, ge=1)
    status: Literal["CONFIRMED", "DECLINED", "ATTENDED", "NO_SHOW"]
    reason_code: str = Field(min_length=1, max_length=120)


class RoundScorecardCreate(StrictBody):
    """Source-plan-bound reviewer assessment with first-class observations."""

    expected_candidate_revision: int = Field(strict=True, ge=1)
    expected_interview_revision: int = Field(strict=True, ge=1)
    plan_id: str = Field(pattern=r"^IAP-[A-F0-9]{32}$")
    scores: dict[str, Annotated[int, Field(strict=True, ge=1, le=5)]]
    observations: dict[str, str]
    evidence_reference: str | None = Field(default=None, pattern=r"^candidate-evidence://[A-Za-z0-9][A-Za-z0-9._:-]{0,255}/[A-Za-z0-9][A-Za-z0-9._:-]{0,255}$")
    evidence_fingerprint: str | None = Field(default=None, pattern=r"^[a-f0-9]{128}$")


class InterviewRecommendationBody(StrictBody):
    """A reviewer judgment backed by exact verified immutable scorecard."""

    scorecard_id: str = Field(min_length=1, max_length=100)
    recommendation: Literal["ADVANCE", "HOLD", "DECLINE"]
    reason_code: str = Field(min_length=1, max_length=120)


class FounderFirstHireSelectionBody(StrictBody):
    """Explicit, audited canonical Founder decision for the company's first hire."""

    expected_candidate_revision: int = Field(strict=True, ge=1)
    decision: Literal["APPROVE", "REJECT"]
    reason_code: str = Field(min_length=20, max_length=120)
    founder_exception_acknowledged: Literal[True]


class InterviewSelectionBody(StrictBody):
    """Independent HR Director decision with current candidate source revision."""

    expected_candidate_revision: int = Field(strict=True, ge=1)
    decision: Literal["APPROVE", "REJECT"]
    reason_code: str = Field(min_length=1, max_length=120)


def _source_transaction(callback, *, mutate: bool) -> object:
    """Own one snapshot transaction with stable structured failures.

    Index DDL occurs outside transactions. No untrusted tenant/actor parameters
    can be substituted into the authenticated request context.
    """
    client, db = get_client(), get_database()
    if client is None or db is None:
        raise HTTPException(status_code=503, detail="INTERVIEW_DATABASE_UNAVAILABLE")
    options = {
        "write_concern": WriteConcern(w="majority", j=True),
        "read_concern": ReadConcern("majority"),
    }
    sessions = InterviewSessionRegistry(
        db.get_collection(SESSION_COLLECTION, **options),
        db.get_collection(SESSION_EVENTS, **options),
    )
    hiring = HiringLifecycleRegistry(
        db.get_collection(CANDIDATE_COLLECTION, **options),
        db.get_collection(OFFER_COLLECTION, **options),
        db.get_collection(EVENT_COLLECTION, **options),
    )
    requisitions = HeadcountRequisitionRegistry(
        db.get_collection(HEADCOUNT_COLLECTION, **options),
        db.get_collection(HEADCOUNT_EVENTS, **options),
    )
    try:
        if mutate:
            InterviewSessionRegistry.ensure_indexes(
                db.get_collection(SESSION_COLLECTION),
                db.get_collection(SESSION_EVENTS),
            )
            InterviewPanelSlotRegistry.ensure_indexes(
                db.get_collection(PANEL_SLOTS),
                db.get_collection(PANEL_SLOT_LOCKS),
            )
            InterviewCalendarEventOutbox.ensure_indexes(
                db.get_collection(CALENDAR_EVENTS),
                db.get_collection(CALENDAR_EVENT_AUDIT),
            )
            InterviewOutcomeRegistry.ensure_indexes(
                db.get_collection(REVIEW_COLLECTION),
                db.get_collection(SELECTION_COLLECTION),
                db.get_collection(OUTCOME_EVENTS),
            )
            InterviewPanelAttendanceRegistry.ensure_indexes(
                db.get_collection(ATTENDANCE_COLLECTION),
                db.get_collection(ATTENDANCE_EVENTS),
            )
            InterviewInvitationOutbox.ensure_indexes(
                db.get_collection(INVITATION_COLLECTION),
                db.get_collection(INVITATION_EVENTS),
            )
            CandidatePortalAccessRegistry.ensure_indexes(
                db.get_collection(PORTAL_ACCESS_COLLECTION),
                db.get_collection(PORTAL_ACCESS_EVENTS),
            )
            InterviewRoundScorecardRegistry.ensure_indexes(
                db.get_collection(ROUND_SCORECARDS),
                db.get_collection(ROUND_SCORECARD_EVENTS),
            )
        with client.start_session() as session:
            return session.with_transaction(
                lambda tx: callback(sessions, hiring, requisitions, tx),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except CandidatePortalAccessConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except CandidatePortalAccessError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except InterviewInvitationConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except InterviewInvitationNotFound as error:
        raise HTTPException(status_code=404, detail=error.code) from error
    except (InterviewInvitationError, InterviewConsentError) as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except InterviewAttendanceConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except InterviewAttendanceError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except InterviewRoundScorecardNotFound as error:
        raise HTTPException(status_code=404, detail=error.code) from error
    except InterviewRoundScorecardConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except InterviewRoundScorecardError as error:
        status = 422 if error.code.endswith(("_INVALID","_INCOMPLETE","_REQUIRED")) else 503
        raise HTTPException(status_code=status, detail=error.code) from error
    except (InterviewPlanError, CandidateEvidenceRegistryNotFound) as error:
        raise HTTPException(status_code=409, detail="INTERVIEW_ROUND_PLAN_OR_EVIDENCE_INVALID") from error
    except InterviewOutcomeConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except InterviewOutcomeError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except CalendarEventConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except CalendarEventError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except InterviewPanelSlotConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except InterviewPanelSlotError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except InterviewSessionNotFound as error:
        raise HTTPException(status_code=404, detail=error.code) from error
    except (HiringLifecycleNotFound, HeadcountRequisitionNotFound) as error:
        raise HTTPException(status_code=404, detail="INTERVIEW_SOURCE_NOT_FOUND") from error
    except InterviewSessionConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except InterviewSessionError as error:
        status = 422 if error.code.endswith((
            "_INVALID", "_REQUIRED", "_DUPLICATE",
        )) else 503
        raise HTTPException(status_code=status, detail=error.code) from error
    except (HiringLifecycleRegistryError, HeadcountRequisitionRegistryError) as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=503, detail="INTERVIEW_TRANSACTION_UNAVAILABLE") from error


def _panel_slot_registry(db) -> InterviewPanelSlotRegistry:
    """Bind exact tenant panel reservations to caller-owned Mongo transaction.

    EOS authenticated interview source and current candidate remain the
    independent business authority; this helper does not grant calendar rights.
    """
    return InterviewPanelSlotRegistry(
        reservations=db[PANEL_SLOTS],
        locks=db[PANEL_SLOT_LOCKS],
        sessions=db[SESSION_COLLECTION],
    )


def _admit_candidate(
    hiring: HiringLifecycleRegistry,
    requisitions: HeadcountRequisitionRegistry,
    *, tenant: str, candidate_id: str, expected_revision: int,
    requisition_id: str, tx: object,
) -> None:
    """Enforce actual INTERVIEW-stage candidate and approved headcount source."""
    candidate = hiring.get_candidate(
        tenant_id=tenant, candidate_id=candidate_id, session=tx,
    )
    if (candidate.stage is not CandidateStage.INTERVIEW
            or candidate.revision != expected_revision
            or candidate.requisition_id != requisition_id):
        raise HTTPException(status_code=409, detail="INTERVIEW_CANDIDATE_SOURCE_NOT_CURRENT")
    requisition = requisitions.get(
        tenant_id=tenant, requisition_id=requisition_id, session=tx,
    )
    if requisition.status is not RequisitionStatus.APPROVED:
        raise HTTPException(status_code=409, detail="INTERVIEW_APPROVED_REQUISITION_REQUIRED")


def _admit_panel(booking: InterviewBooking, actor: str) -> None:
    """Verify request shape; durable panel authority requires caller transaction."""
    if not isinstance(actor, str) or not actor:
        raise HTTPException(status_code=403, detail="INTERVIEW_PANEL_AUTHORITY_REQUIRED")
    if (len(set(booking.panel_principal_ids)) != len(booking.panel_principal_ids)
        or not booking.panel_principal_ids):
        raise HTTPException(status_code=422, detail="INTERVIEW_PANEL_INVALID")


def _verify_panel_current(booking: InterviewBooking, tenant: str, tx: object) -> None:
    """Recheck every exact-tenant principal's active membership/capacity/grant."""
    db = get_database()
    if db is None:
        raise HTTPException(status_code=503, detail="INTERVIEW_PANEL_SOURCE_UNAVAILABLE")
    try:
        verify_interview_panel(
            database=db, tenant_id=tenant,
            principal_ids=booking.panel_principal_ids, session=tx,
            platform_employer=tenant == "WILSYTENANT-4CD2FZ4O",
        )
    except InterviewPanelDenied as error:
        raise HTTPException(status_code=403, detail="INTERVIEW_PANEL_AUTHORITY_DENIED") from error
    except InterviewPanelUnavailable as error:
        raise HTTPException(status_code=503, detail="INTERVIEW_PANEL_SOURCE_UNAVAILABLE") from error


def _verified_scorecard(*, db, tenant: str, candidate: str,
                        scorecard_id: str, tx: object) -> dict[str, object]:
    """Verify exact immutable V2 round or historical V1 record without inference."""
    if scorecard_id.startswith("IRS-"):
        return InterviewRoundScorecardRegistry(
            db[ROUND_SCORECARDS], db[ROUND_SCORECARD_EVENTS],
        ).get(tenant_id=tenant, candidate_id=candidate, scorecard_id=scorecard_id,
              session=tx)
    if scorecard_id.startswith("ISC-"):
        return InterviewScorecardRegistry(
            db[SCORECARD_COLLECTION], db[SCORECARD_EVENTS],
        ).get(tenant_id=tenant, candidate_id=candidate,
              scorecard_id=scorecard_id, session=tx)
    raise HTTPException(status_code=422, detail="INTERVIEW_SCORECARD_ID_INVALID")


@router.post("/candidates/{candidate_id}/interviews/{interview_id}/round-scorecards", status_code=201)
async def record_interview_round_scorecard(
    candidate_id: str, interview_id: str, body: RoundScorecardCreate,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=160)],
    context: TenantAuthorizationContext = Depends(_WRITE),
) -> dict[str, object]:
    """Record per-round scores only under current panel and approved job policy.

    This command is independent from generic candidate-stage transition. It
    cannot select, offer, employ or grant interviewer access. All source checks
    and protected evidence read occur inside the same EOS transaction.
    """

    def command(sessions, hiring, requisitions, tx):
        interview = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if interview["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_ROUND_SESSION_NOT_FOUND")
        if (interview["status"] not in {"IN_PROGRESS", "COMPLETED"}
            or interview["candidate_revision"] != body.expected_candidate_revision
            or interview["revision"] != body.expected_interview_revision):
            raise HTTPException(status_code=409, detail="INTERVIEW_ROUND_SOURCE_NOT_CURRENT")
        reconciliation = interview["status"] == "COMPLETED"
        actor = context.identity.identity_id
        if actor not in interview["booking"]["panel_principal_ids"]:
            raise HTTPException(status_code=403, detail="INTERVIEW_ROUND_REVIEWER_NOT_ASSIGNED")
        _verify_panel_current(
            InterviewBooking.model_validate(interview["booking"]), context.tenant_id, tx,
        )
        _admit_candidate(
            hiring, requisitions, tenant=context.tenant_id,
            candidate_id=candidate_id,
            expected_revision=body.expected_candidate_revision,
            requisition_id=interview["requisition_id"], tx=tx,
        )
        db = get_database()
        if db is None:
            raise HTTPException(status_code=503, detail="INTERVIEW_ROUND_SOURCE_UNAVAILABLE")
        if reconciliation:
            # A late assessment is accepted only when this same assigned
            # principal already recorded ATTENDED for this exact revision.
            attendance = _attendance().list_panel(
                tenant_id=context.tenant_id,interview_id=interview_id,session=tx,
            )
            if not any(
                row.get("principal_id") == actor
                and row.get("interview_revision") == interview["revision"]
                and row.get("status") == "ATTENDED"
                for row in attendance
            ):
                raise HTTPException(
                    status_code=409,detail="INTERVIEW_ROUND_RECONCILIATION_ATTENDANCE_REQUIRED",
                )
            # The immutable scorecard registry enforces one record per exact
            # interview revision/reviewer and supports exact-key replay. A new
            # key cannot replace existing evidence; a replay returns its receipt.
        approved = InterviewAssessmentPlanRegistry(
            db[ASSESSMENT_PLANS],db[ASSESSMENT_PLAN_EVENTS],
        ).get(tenant_id=context.tenant_id,plan_id=body.plan_id,session=tx)
        if (approved["status"] != "APPROVED"
            or approved["requisition_id"] != interview["requisition_id"]
            or interview["booking"].get("assessment_plan_id") != approved["plan_id"]
            or interview["booking"].get("assessment_plan_fingerprint") != approved["rubric_fingerprint"]):
            raise HTTPException(status_code=409, detail="INTERVIEW_APPROVED_ROLE_PLAN_REQUIRED")
        if set(interview["booking"]["competency_codes"]) != {
            entry["code"] for entry in approved["criteria"]
        }:
            raise HTTPException(status_code=409, detail="INTERVIEW_PLAN_COMPETENCIES_MISMATCH")
        if body.evidence_reference is not None or body.evidence_fingerprint is not None:
            if body.evidence_reference is None or body.evidence_fingerprint is None:
                raise HTTPException(status_code=422, detail="INTERVIEW_ROUND_EVIDENCE_INVALID")
            identity = body.evidence_reference.removeprefix("candidate-evidence://")
            evidence_id, _, evidence_version_id = identity.partition("/")
            custody = CandidateEvidenceRegistry(
                db[CANDIDATE_EVIDENCE_COLLECTION], db[CANDIDATE_EVIDENCE_EVENTS],
            ).get(
                tenant_id=context.tenant_id, candidate_id=candidate_id,
                evidence_id=evidence_id, evidence_version_id=evidence_version_id, session=tx,
            )
            if (custody.evidence_kind is not CandidateEvidenceKind.CANDIDATE_PROFILE
                or custody.content_digest_sha3_512 != body.evidence_fingerprint):
                raise HTTPException(status_code=409, detail="INTERVIEW_ROUND_EVIDENCE_NOT_VERIFIED")
        return InterviewRoundScorecardRegistry(
            db[ROUND_SCORECARDS],db[ROUND_SCORECARD_EVENTS],
        ).record(
            tenant_id=context.tenant_id,candidate_id=candidate_id,
            requisition_id=interview["requisition_id"],
            candidate_revision=body.expected_candidate_revision,
            interview_id=interview_id,
            interview_revision=body.expected_interview_revision,
            reviewer_principal_id=actor,approved_plan=approved,
            scores=body.scores, observations=body.observations,
            evidence_reference=body.evidence_reference,
            evidence_fingerprint=body.evidence_fingerprint,
            idempotency_key=idempotency_key,session=tx,
            interview_status_at_recording=interview["status"],
        )

    return _source_transaction(command, mutate=True)


@router.get("/candidates/{candidate_id}/interview-round-scorecards")
async def list_interview_round_scorecards(
    candidate_id: str, limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0, le=1000000),
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read bounded exact-tenant per-round candidate scorecards with readback."""

    def query(sessions,hiring,requisitions,tx):
        hiring.get_candidate(tenant_id=context.tenant_id,candidate_id=candidate_id,session=tx)
        db=get_database()
        if db is None:
            raise HTTPException(status_code=503,detail="INTERVIEW_ROUND_SOURCE_UNAVAILABLE")
        return InterviewRoundScorecardRegistry(
            db[ROUND_SCORECARDS],db[ROUND_SCORECARD_EVENTS],
        ).list_candidate(
            tenant_id=context.tenant_id,candidate_id=candidate_id,
            limit=limit,offset=offset,session=tx,
        )

    return _source_transaction(query,mutate=False)


@router.get("/candidates/{candidate_id}/interview-round-scorecards/{scorecard_id}")
async def read_interview_round_scorecard(
    candidate_id: str, scorecard_id: str,
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read a fingerprint-sealed exact interview assessment without PII."""

    def query(sessions,hiring,requisitions,tx):
        hiring.get_candidate(tenant_id=context.tenant_id,candidate_id=candidate_id,session=tx)
        db=get_database()
        if db is None:
            raise HTTPException(status_code=503,detail="INTERVIEW_ROUND_SOURCE_UNAVAILABLE")
        return InterviewRoundScorecardRegistry(
            db[ROUND_SCORECARDS],db[ROUND_SCORECARD_EVENTS],
        ).get(
            tenant_id=context.tenant_id,candidate_id=candidate_id,
            scorecard_id=scorecard_id,session=tx,
        )

    return _source_transaction(query,mutate=False)


def _require_booking_approved_plan(
    booking: InterviewBooking, *, db, tenant: str, requisition_id: str, tx: object,
) -> dict[str, object]:
    """Admit only approved exact-source job standards frozen on the session."""
    if not booking.assessment_plan_id or not booking.assessment_plan_fingerprint:
        raise HTTPException(status_code=409, detail="INTERVIEW_APPROVED_ASSESSMENT_PLAN_REQUIRED")
    try:
        approved = InterviewAssessmentPlanRegistry(
            db[ASSESSMENT_PLANS],db[ASSESSMENT_PLAN_EVENTS],
        ).get(tenant_id=tenant,plan_id=booking.assessment_plan_id,session=tx)
    except (InterviewPlanError, InterviewPlanNotFound) as error:
        raise HTTPException(status_code=409, detail="INTERVIEW_APPROVED_ASSESSMENT_PLAN_NOT_CURRENT") from error
    if (approved["requisition_id"] != requisition_id
        or approved["status"] != "APPROVED"
        or approved["rubric_fingerprint"] != booking.assessment_plan_fingerprint
        or set(booking.competency_codes) != {x["code"] for x in approved["criteria"]}):
        raise HTTPException(status_code=409, detail="INTERVIEW_APPROVED_ASSESSMENT_PLAN_MISMATCH")
    return approved


@router.post("/candidates/{candidate_id}/interviews", status_code=201)
async def create_interview(
    candidate_id: str,
    body: InterviewCreate,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=160)],
    context: TenantAuthorizationContext = Depends(_WRITE),
) -> dict[str, object]:
    """Create source-backed DRAFT; no invitations or candidate acceptance."""
    _admit_panel(body.booking, context.identity.identity_id)

    def command(sessions, hiring, requisitions, tx):
        _admit_candidate(
            hiring, requisitions, tenant=context.tenant_id,
            candidate_id=candidate_id,
            expected_revision=body.expected_candidate_revision,
            requisition_id=body.requisition_id, tx=tx,
        )
        _verify_panel_current(body.booking, context.tenant_id, tx)
        db = get_database()
        if db is None:
            raise HTTPException(status_code=503, detail="INTERVIEW_PLAN_SOURCE_UNAVAILABLE")
        _require_booking_approved_plan(
            body.booking,db=db,tenant=context.tenant_id,
            requisition_id=body.requisition_id,tx=tx,
        )
        return sessions.create(
            tenant_id=context.tenant_id, candidate_id=candidate_id,
            requisition_id=body.requisition_id,
            candidate_revision=body.expected_candidate_revision,
            created_by_principal_id=context.identity.identity_id,
            booking=body.booking.model_dump(), idempotency_key=idempotency_key,
            session=tx,
        )

    return _source_transaction(command, mutate=True)


@router.post(
    "/candidates/{candidate_id}/interviews/{interview_id}/calendar-events",
    status_code=202,
)
async def queue_interview_calendar_event(
    candidate_id: str, interview_id: str, body: InterviewCalendarEventRequest,
    idempotency_key: Annotated[str,Header(
        alias="Idempotency-Key",min_length=1,max_length=160)],
    context: TenantAuthorizationContext = Depends(_CALENDAR_MANAGE),
) -> dict[str,object]:
    """Enqueue only an active, approved-plan, tenant-verified internal interview.

    This command does NOT write to a calendar or send invitations. Worker
    credentials and provider event state stay in a separately leased outbox.
    """
    def command(sessions,hiring,requisitions,tx):
        current=sessions.get(
            tenant_id=context.tenant_id,interview_id=interview_id,session=tx)
        if current["candidate_id"]!=candidate_id:
            raise HTTPException(status_code=404,detail="INTERVIEW_SESSION_NOT_FOUND")
        if (current["status"]!="SCHEDULED"
            or current["revision"]!=body.expected_interview_revision):
            raise HTTPException(status_code=409,detail="CALENDAR_INTERVIEW_SOURCE_NOT_CURRENT")
        _admit_candidate(hiring,requisitions,tenant=context.tenant_id,
            candidate_id=candidate_id,
            expected_revision=current["candidate_revision"],
            requisition_id=current["requisition_id"],tx=tx)
        booking=InterviewBooking.model_validate(current["booking"])
        _verify_panel_current(booking,context.tenant_id,tx)
        db=get_database()
        if db is None:
            raise HTTPException(status_code=503,detail="CALENDAR_SOURCE_UNAVAILABLE")
        _require_booking_approved_plan(
            booking,db=db,tenant=context.tenant_id,
            requisition_id=current["requisition_id"],tx=tx)
        actor=context.identity.identity_id
        if actor not in current["booking"]["panel_principal_ids"]:
            raise HTTPException(status_code=403,detail="CALENDAR_INTERVIEWER_NOT_ASSIGNED")
        connection=db[CALENDAR_CONNECTIONS].find_one({
            "tenant_id":context.tenant_id,
            "connection_id":body.connection_id,
            "revision":body.connection_revision,
            "status":"ACTIVE","principal_id":actor,
        },session=tx)
        if connection is None:
            raise HTTPException(status_code=409,detail="CALENDAR_CONNECTION_NOT_CURRENT")
        window=CalendarWindow(
            current["booking"]["starts_at"],current["booking"]["ends_at"])
        outbox=InterviewCalendarEventOutbox(
            records=db[CALENDAR_EVENTS],audit=db[CALENDAR_EVENT_AUDIT])
        return outbox.queue(
            tenant_id=context.tenant_id,interview_id=interview_id,
            interview_revision=current["revision"],
            connection_id=connection["connection_id"],
            connection_revision=connection["revision"],
            provider=connection["provider"],
            calendar_id=connection["calendar_id"],action="CREATE",
            starts_at=window.start_utc,ends_at=window.end_utc,
            correlation=CalendarProvider.correlation(
                tenant_id=context.tenant_id,interview_id=interview_id,
                revision=current["revision"]),
            actor_principal_id=actor,idempotency_key=idempotency_key,
            session=tx)
    return _source_transaction(command,mutate=True)


@router.get(
    "/candidates/{candidate_id}/interviews/{interview_id}/calendar-events",
)
async def list_interview_calendar_events(
    candidate_id: str, interview_id: str,
    limit: int = Query(default=20,ge=1,le=20),
    context: TenantAuthorizationContext = Depends(_CALENDAR_READ),
) -> dict[str,object]:
    """Read source-verified calendar execution state for one current interview.

    PROVIDER_VERIFIED proves an event exists, never invitation delivery or
    candidate attendance. Stale interview identifiers never reveal other
    candidate or tenant jobs.
    """
    def query(sessions,hiring,requisitions,tx):
        current=sessions.get(
            tenant_id=context.tenant_id,interview_id=interview_id,session=tx)
        if current["candidate_id"]!=candidate_id:
            raise HTTPException(status_code=404,detail="INTERVIEW_SESSION_NOT_FOUND")
        hiring.get_candidate(
            tenant_id=context.tenant_id,candidate_id=candidate_id,session=tx)
        db=get_database()
        if db is None:
            raise HTTPException(status_code=503,detail="CALENDAR_SOURCE_UNAVAILABLE")
        return InterviewCalendarEventOutbox(
            records=db[CALENDAR_EVENTS],audit=db[CALENDAR_EVENT_AUDIT]
        ).list_interview(
            tenant_id=context.tenant_id,interview_id=interview_id,
            session=tx,limit=limit)
    return _source_transaction(query,mutate=False)


@router.get(
    "/candidates/{candidate_id}/interviews/{interview_id}/calendar-events/{job_id}",
)
async def read_interview_calendar_event(
    candidate_id: str,interview_id: str,job_id: str,
    context: TenantAuthorizationContext = Depends(_CALENDAR_READ),
) -> dict[str,object]:
    """Read exact interview's provider status, never credentials or worker leases."""
    def query(sessions,hiring,requisitions,tx):
        current=sessions.get(
            tenant_id=context.tenant_id,interview_id=interview_id,session=tx)
        if current["candidate_id"]!=candidate_id:
            raise HTTPException(status_code=404,detail="INTERVIEW_SESSION_NOT_FOUND")
        hiring.get_candidate(
            tenant_id=context.tenant_id,candidate_id=candidate_id,session=tx)
        db=get_database()
        if db is None:
            raise HTTPException(status_code=503,detail="CALENDAR_SOURCE_UNAVAILABLE")
        row=InterviewCalendarEventOutbox(
            records=db[CALENDAR_EVENTS],audit=db[CALENDAR_EVENT_AUDIT]).read(
                tenant_id=context.tenant_id,job_id=job_id,session=tx)
        if row["interview_id"]!=interview_id:
            raise HTTPException(status_code=404,detail="CALENDAR_JOB_NOT_FOUND")
        return row
    return _source_transaction(query,mutate=False)


@router.get("/candidates/{candidate_id}/interview-panel-options")
async def list_interview_panel_options(
    candidate_id: str,
    limit: int = Query(default=50, ge=1, le=50),
    offset: int = Query(default=0, ge=0, le=100000),
    context: TenantAuthorizationContext = Depends(_WRITE),
) -> dict[str, object]:
    """Find current, individually authorized interviewers with verified names.

    An exact-candidate HR scheduling authority is required before disclosure.
    Tenant membership is only the pagination source: each candidate must pass
    the same independently current principal/capacity/IAM verification as the
    booking command, and has to have a matching tenant user display profile.
    This read never grants a role, sends an invite or makes a booking.
    """
    from bson import ObjectId
    from pymongo.errors import PyMongoError

    def query(sessions, hiring, requisitions, tx):
        candidate = hiring.get_candidate(
            tenant_id=context.tenant_id, candidate_id=candidate_id, session=tx,
        )
        if candidate.stage is not CandidateStage.INTERVIEW:
            raise HTTPException(status_code=409, detail="INTERVIEW_CANDIDATE_SOURCE_NOT_CURRENT")
        requisition = requisitions.get(
            tenant_id=context.tenant_id, requisition_id=candidate.requisition_id, session=tx,
        )
        if requisition.status is not RequisitionStatus.APPROVED:
            raise HTTPException(status_code=409, detail="INTERVIEW_APPROVED_REQUISITION_REQUIRED")
        db = get_database()
        if db is None:
            raise HTTPException(status_code=503, detail="INTERVIEW_PANEL_DIRECTORY_UNAVAILABLE")
        try:
            members = list(db["tenant_memberships"].find(
                {"tenant_id": context.tenant_id, "status": "ACTIVE"},
                {"_id": 0, "principal_id": 1}, session=tx,
            ).sort("principal_id", 1).skip(offset).limit(limit + 1))
        except PyMongoError as error:
            raise HTTPException(status_code=503, detail="INTERVIEW_PANEL_DIRECTORY_UNAVAILABLE") from error
        results = []
        for entry in members[:limit]:
            principal = entry.get("principal_id")
            if not isinstance(principal, str) or not principal or principal != principal.strip():
                raise HTTPException(status_code=503, detail="INTERVIEW_PANEL_DIRECTORY_INVALID")
            try:
                verify_interview_panel(
                    database=db, tenant_id=context.tenant_id,
                    principal_ids=[principal], session=tx,
                    platform_employer=context.tenant_id == "WILSYTENANT-4CD2FZ4O",
                )
            except InterviewPanelDenied:
                continue
            except InterviewPanelUnavailable as error:
                raise HTTPException(status_code=503, detail="INTERVIEW_PANEL_DIRECTORY_UNAVAILABLE") from error
            clauses = [{"user_id": principal}]
            if len(principal) == 24 and all(c in "0123456789abcdefABCDEF" for c in principal):
                clauses.append({"_id": ObjectId(principal)})
            try:
                profiles = list(db["users"].find({
                    "tenantId": context.tenant_id, "$or": clauses,
                }, {"_id": 1, "user_id": 1, "tenantId": 1,
                    "firstName": 1, "lastName": 1}, session=tx).limit(3))
            except PyMongoError as error:
                raise HTTPException(status_code=503, detail="INTERVIEW_PANEL_NAMES_UNAVAILABLE") from error
            if len(profiles) > 1:
                raise HTTPException(status_code=503, detail="INTERVIEW_PANEL_NAME_COLLISION")
            if not profiles:
                continue  # Never substitute an opaque principal ID for a human name.
            row = profiles[0]
            if row.get("tenantId") != context.tenant_id:
                raise HTTPException(status_code=503, detail="INTERVIEW_PANEL_NAMES_INVALID")
            identity = row.get("user_id")
            legacy = str(row.get("_id")) if isinstance(row.get("_id"), ObjectId) else None
            if identity != principal and (legacy != principal or identity not in (None, legacy)):
                raise HTTPException(status_code=503, detail="INTERVIEW_PANEL_NAMES_INVALID")
            first, last = row.get("firstName"), row.get("lastName")
            if (not isinstance(first, str) or not first.strip() or first != first.strip()
                or len(first) > 100 or not isinstance(last, str)
                or not last.strip() or last != last.strip() or len(last) > 100):
                continue
            results.append({
                "principal_id": principal, "first_name": first, "last_name": last,
            })
        return {
            "schema": "WILSY-HR-INTERVIEW-PANEL-OPTIONS/V1",
            "tenant_id": context.tenant_id,
            "candidate_id": candidate_id,
            "principal_id": context.identity.identity_id,
            "items": results, "limit": limit, "offset": offset,
            "has_more": len(members) > limit,
            "next_offset": offset + limit if len(members) > limit else None,
        }

    return _source_transaction(query, mutate=False)


@router.get("/candidates/{candidate_id}/interviews")
async def list_interviews(
    candidate_id: str,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0, le=1000000),
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read current-tenant bounded interview list for an authorized candidate."""

    def query(sessions, hiring, requisitions, tx):
        hiring.get_candidate(
            tenant_id=context.tenant_id, candidate_id=candidate_id, session=tx,
        )
        return sessions.list_candidate(
            tenant_id=context.tenant_id, candidate_id=candidate_id,
            limit=limit, offset=offset, session=tx,
        )

    return _source_transaction(query, mutate=False)


@router.get("/candidates/{candidate_id}/interviews/{interview_id}")
async def read_interview(
    candidate_id: str, interview_id: str,
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read exact session only if its candidate matches authorized context."""

    def query(sessions, hiring, requisitions, tx):
        hiring.get_candidate(
            tenant_id=context.tenant_id, candidate_id=candidate_id, session=tx,
        )
        row = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if row["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_SESSION_NOT_FOUND")
        return row

    return _source_transaction(query, mutate=False)


@router.post("/candidates/{candidate_id}/interviews/{interview_id}/transition")
async def transition_interview(
    candidate_id: str, interview_id: str, body: InterviewTransition,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=160)],
    context: TenantAuthorizationContext = Depends(_WRITE),
) -> dict[str, object]:
    """Mutate only the authenticated actor's assigned source-backed interview.

    SCHEDULED means internally scheduled, not invitation sent. CONFIRMED is
    an internal operator status, not an externally verified candidate RSVP.
    Completion cannot automatically select the candidate or draft an offer.
    """
    if body.replacement_booking is not None:
        _admit_panel(body.replacement_booking, context.identity.identity_id)

    def command(sessions, hiring, requisitions, tx):
        current = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if current["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_SESSION_NOT_FOUND")
        if (context.identity.identity_id != current["created_by_principal_id"]
            and context.identity.identity_id not in current["booking"]["panel_principal_ids"]):
            raise HTTPException(status_code=403, detail="INTERVIEW_PANEL_AUTHORITY_REQUIRED")
        if (body.target_status == "COMPLETED"
            and context.identity.identity_id not in current["booking"]["panel_principal_ids"]):
            raise HTTPException(status_code=403, detail="INTERVIEW_REVIEWER_REQUIRED")
        _admit_candidate(
            hiring, requisitions, tenant=context.tenant_id,
            candidate_id=candidate_id,
            expected_revision=current["candidate_revision"],
            requisition_id=current["requisition_id"], tx=tx,
        )
        if body.replacement_booking is not None:
            _verify_panel_current(body.replacement_booking, context.tenant_id, tx)
            if (body.replacement_booking.assessment_plan_id != current["booking"].get("assessment_plan_id")
                or body.replacement_booking.assessment_plan_fingerprint != current["booking"].get("assessment_plan_fingerprint")):
                raise HTTPException(status_code=409, detail="INTERVIEW_FROZEN_ASSESSMENT_PLAN_CHANGE_FORBIDDEN")
            db = get_database()
            if db is None:
                raise HTTPException(status_code=503, detail="INTERVIEW_PLAN_SOURCE_UNAVAILABLE")
            _require_booking_approved_plan(
                body.replacement_booking,db=db,tenant=context.tenant_id,
                requisition_id=current["requisition_id"],tx=tx,
            )
        if body.target_status == "COMPLETED":
            db = get_database()
            if db is None:
                raise HTTPException(status_code=503, detail="INTERVIEW_SCORECARD_SOURCE_UNAVAILABLE")
            recommendations = _outcomes().panel(
                tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
            )
            panel = current["booking"]["panel_principal_ids"]
            by_reviewer = {row["reviewer_principal_id"]: row for row in recommendations}
            if len(recommendations) != len(panel) or set(by_reviewer) != set(panel):
                raise HTTPException(status_code=409, detail="INTERVIEW_PANEL_RECOMMENDATIONS_REQUIRED")
            # Avoid opening scorecard custody before the canonical panel
            # evidence establishes that an assessment lookup is meaningful.
            for reviewer in panel:
                source = by_reviewer[reviewer]
                try:
                    checked = _verified_scorecard(
                        db=db,tenant=context.tenant_id,candidate=candidate_id,
                        scorecard_id=source["scorecard_id"],tx=tx,
                    )
                except (InterviewScorecardError, InterviewRoundScorecardError, KeyError) as error:
                    raise HTTPException(
                        status_code=409, detail="INTERVIEW_PANEL_SCORECARD_PROOF_INVALID",
                    ) from error
                if (source["candidate_id"] != candidate_id
                    or source["candidate_revision"] != current["candidate_revision"]
                    or source["interview_id"] != interview_id
                    or checked["candidate_revision"] != current["candidate_revision"]
                    or checked["reviewer_principal_id"] != reviewer
                    or checked["fingerprint"] != source["scorecard_fingerprint"]
                    or (source["scorecard_id"].startswith("IRS-") and (
                        checked["interview_id"] != interview_id
                        or checked["interview_revision"] != current["revision"]
                        or checked["requisition_id"] != current["requisition_id"]
                    ))):
                    raise HTTPException(status_code=409, detail="INTERVIEW_PANEL_SCORECARD_MISMATCH")
        # Only new canonical transitions allocate/release a panel slot. Exact
        # replay/stale commands are handled by sessions.transition unchanged.
        # All reservations and source changes share the caller-owned snapshot
        # transaction; provider free/busy is a separate independent boundary.
        if current["revision"] == body.expected_revision:
            slot_change = (
                (current["status"] == "DRAFT" and body.target_status == "SCHEDULED")
                or (current["status"] in {"SCHEDULED","CONFIRMED"}
                    and body.target_status == current["status"]
                    and body.replacement_booking is not None)
            )
            slot_release = body.target_status in {"CANCELLED","COMPLETED","NO_SHOW"}
            if slot_change or slot_release:
                db = get_database()
                if db is None:
                    raise HTTPException(status_code=503, detail="INTERVIEW_PANEL_SLOT_SOURCE_UNAVAILABLE")
                slots = _panel_slot_registry(db)
                if slot_change:
                    slots.reserve(
                        tenant_id=context.tenant_id,interview_id=interview_id,
                        booking=(body.replacement_booking.model_dump()
                                 if body.replacement_booking is not None
                                 else current["booking"]),
                        revision=body.expected_revision+1,session=tx,
                    )
                elif slot_release:
                    slots.release(
                        tenant_id=context.tenant_id,interview_id=interview_id,
                        session=tx,
                    )
        return sessions.transition(
            tenant_id=context.tenant_id, interview_id=interview_id,
            expected_revision=body.expected_revision,
            target_status=body.target_status, actor_principal_id=context.identity.identity_id,
            reason_code=body.reason_code, idempotency_key=idempotency_key,
            replacement_booking=(
                body.replacement_booking.model_dump()
                if body.replacement_booking is not None else None
            ),
            session=tx,
        )

    return _source_transaction(command, mutate=True)


def _outcomes() -> InterviewOutcomeRegistry:
    """Bind canonical recommendation and selection collections without new authority."""
    db = get_database()
    if db is None:
        raise HTTPException(status_code=503, detail="INTERVIEW_OUTCOME_SOURCE_UNAVAILABLE")
    return InterviewOutcomeRegistry(
        db[REVIEW_COLLECTION], db[SELECTION_COLLECTION], db[OUTCOME_EVENTS],
    )


@router.post("/candidates/{candidate_id}/interviews/{interview_id}/recommendations", status_code=201)
async def record_interview_recommendation(
    candidate_id: str, interview_id: str, body: InterviewRecommendationBody,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=160)],
    context: TenantAuthorizationContext = Depends(_WRITE),
) -> dict[str, object]:
    """Save authenticated panel review only after exact verified scorecard readback."""

    def command(sessions, hiring, requisitions, tx):
        current = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if current["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_NOT_FOUND")
        if (current["status"] not in {"IN_PROGRESS", "COMPLETED"}
            or context.identity.identity_id not in current["booking"]["panel_principal_ids"]):
            raise HTTPException(status_code=403, detail="INTERVIEW_REVIEWER_NOT_ASSIGNED_OR_ACTIVE")
        reconciliation = current["status"] == "COMPLETED"
        if reconciliation:
            _verify_panel_current(
                InterviewBooking.model_validate(current["booking"]),context.tenant_id,tx,
            )
            attendance = _attendance().list_panel(
                tenant_id=context.tenant_id,interview_id=interview_id,session=tx,
            )
            if not any(
                row.get("principal_id") == context.identity.identity_id
                and row.get("interview_revision") == current["revision"]
                and row.get("status") == "ATTENDED"
                for row in attendance
            ):
                raise HTTPException(
                    status_code=409,detail="INTERVIEW_RECOMMENDATION_RECONCILIATION_ATTENDANCE_REQUIRED",
                )
            # The immutable outcome registry enforces one recommendation per
            # reviewer and exact-key replay; no existing judgment is replaced.
        _admit_candidate(
            hiring, requisitions, tenant=context.tenant_id, candidate_id=candidate_id,
            expected_revision=current["candidate_revision"],
            requisition_id=current["requisition_id"], tx=tx,
        )
        if not body.scorecard_id.startswith("IRS-"):
            raise HTTPException(status_code=409, detail="INTERVIEW_APPROVED_ROUND_SCORECARD_REQUIRED")
        db = get_database()
        if db is None:
            raise HTTPException(status_code=503, detail="INTERVIEW_SCORECARD_SOURCE_UNAVAILABLE")
        try:
            scorecard = _verified_scorecard(
                db=db,tenant=context.tenant_id,candidate=candidate_id,
                scorecard_id=body.scorecard_id,tx=tx,
            )
        except (InterviewScorecardError, InterviewRoundScorecardError) as error:
            raise HTTPException(status_code=409, detail="INTERVIEW_SCORECARD_NOT_VERIFIED") from error
        if (scorecard["candidate_revision"] != current["candidate_revision"]
            or scorecard["reviewer_principal_id"] != context.identity.identity_id
            or (body.scorecard_id.startswith("IRS-") and (
                scorecard["interview_id"] != interview_id
                or scorecard["interview_revision"] != current["revision"]
                or scorecard["requisition_id"] != current["requisition_id"]
            ))):
            raise HTTPException(status_code=409, detail="INTERVIEW_REVIEWER_SCORECARD_MISMATCH")
        return _outcomes().recommend(
            tenant_id=context.tenant_id, interview_id=interview_id,
            candidate_id=candidate_id, interview_revision=current["revision"],
            candidate_revision=current["candidate_revision"],
            reviewer_principal_id=context.identity.identity_id,
            scorecard_id=body.scorecard_id,
            scorecard_fingerprint=scorecard["fingerprint"],
            recommendation=body.recommendation, reason_code=body.reason_code,
            idempotency_key=idempotency_key, session=tx,
        )

    return _source_transaction(command, mutate=True)


@router.get("/candidates/{candidate_id}/interviews/{interview_id}/recommendations")
async def list_interview_recommendations(
    candidate_id: str, interview_id: str,
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read real reviewer evidence, no aggregate or AI-inferred verdict."""

    def query(sessions, hiring, requisitions, tx):
        source = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if source["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_NOT_FOUND")
        hiring.get_candidate(
            tenant_id=context.tenant_id, candidate_id=candidate_id, session=tx,
        )
        return {"items": _outcomes().panel(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )}
    return _source_transaction(query, mutate=False)


def _is_first_hire(*, database: Any, tenant_id: str, session: Any) -> bool:
    """Use the canonical admitted employee ledger; missing source is unavailable."""
    employees = database.get_collection("employees")
    selections = database.get_collection(SELECTION_COLLECTION)
    try:
        admitted = employees.count_documents({"tenantId": tenant_id}, session=session)
        prior_founder_decisions = selections.count_documents({
            "tenant_id": tenant_id,
            "authority_basis": "CANONICAL_FOUNDER_FIRST_HIRE",
        }, session=session)
        return admitted == 0 and prior_founder_decisions == 0
    except Exception as error:
        raise HTTPException(status_code=503, detail="FOUNDER_FIRST_HIRE_EMPLOYEE_SOURCE_UNAVAILABLE") from error

def _active_hr_director_principals(*, database: Any, tenant_id: str, session: Any) -> set[str]:
    """Resolve the current exact-tenant active HR Director office-holder set.

    Role records are capacity facts, not grants. The caller separately checks
    the selection permission before a command and owns the transaction.
    """
    active: set[str] = set()
    for collection_name in (
        TENANT_BUSINESS_ROLE_MULTI_COLLECTION, TENANT_BUSINESS_ROLE_COLLECTION,
    ):
        # MongoClient's canonical connection intentionally uses the driver's
        # default naive-datetime codec. Office-holder effective_at is a strict
        # UTC-aware contract, so decode this source with an explicit UTC codec
        # rather than misclassifying every valid persisted BSON date as corrupt.
        collection = database.get_collection(
            collection_name,
            codec_options=CodecOptions(tz_aware=True, tzinfo=timezone.utc),
        )
        rows = collection.find({
            "tenant_id": tenant_id,
            "business_role": "tenant_hr_director",
            "status": "ACTIVE",
        }, session=session)
        for row in rows:
            principal = row.get("principal_id")
            effective_at = row.get("effective_at")
            if (row.get("tenant_id") != tenant_id
                or row.get("business_role") != "tenant_hr_director"
                or row.get("status") != "ACTIVE"
                or not isinstance(principal, str) or not principal
                or principal != principal.strip()
                or not isinstance(effective_at, datetime)
                or effective_at.tzinfo is None or effective_at.utcoffset() is None
                or row.get("revoked_at") is not None):
                raise HTTPException(
                    status_code=503, detail="HR_DIRECTOR_CAPACITY_SOURCE_INVALID",
                )
            if effective_at <= datetime.now(timezone.utc):
                active.add(principal)
    return active


def _selection_authority_basis(
    *, database: Any, tenant_id: str, selector_principal_id: str, session: Any,
) -> str:
    """Resolve current HR Director capacity and distinguish sole-office policy.

    The canonical business-role snapshots are facts, not grants. The selection
    permission dependency independently authorizes the current actor.
    """
    active = _active_hr_director_principals(
        database=database, tenant_id=tenant_id, session=session,
    )
    if selector_principal_id not in active:
        raise HTTPException(
            status_code=403, detail="HR_DIRECTOR_CAPACITY_NOT_CURRENT",
        )
    return "SOLE_HR_DIRECTOR" if len(active) == 1 else "INDEPENDENT_HR_DIRECTOR"


@router.post("/candidates/{candidate_id}/interviews/{interview_id}/selection", status_code=201)
async def decide_interview_selection(
    candidate_id: str, interview_id: str, body: InterviewSelectionBody,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=160)],
    context: TenantAuthorizationContext = Depends(_SELECTION_DECIDE),
) -> dict[str, object]:
    """Record independent HR Director selection; never automatically advance candidate."""

    def command(sessions, hiring, requisitions, tx):
        source = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if source["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_NOT_FOUND")
        if source["status"] != "COMPLETED":
            raise HTTPException(status_code=409, detail="INTERVIEW_NOT_COMPLETED")
        selector = context.identity.identity_id
        authority_basis = _selection_authority_basis(
            database=get_database(), tenant_id=context.tenant_id,
            selector_principal_id=selector, session=tx,
        )
        if (authority_basis != "SOLE_HR_DIRECTOR"
            and (selector == source["created_by_principal_id"]
                 or selector in source["booking"]["panel_principal_ids"])):
            raise HTTPException(status_code=403, detail="INTERVIEW_SELECTION_MAKER_CHECKER")
        candidate = hiring.get_candidate(
            tenant_id=context.tenant_id, candidate_id=candidate_id, session=tx,
        )
        if (candidate.stage is not CandidateStage.REFERENCE_CHECK
            or candidate.revision != body.expected_candidate_revision
            or candidate.requisition_id != source["requisition_id"]):
            raise HTTPException(status_code=409, detail="INTERVIEW_SELECTION_CANDIDATE_NOT_CURRENT")
        requisition = requisitions.get(
            tenant_id=context.tenant_id, requisition_id=source["requisition_id"],
            session=tx,
        )
        if requisition.status is not RequisitionStatus.APPROVED:
            raise HTTPException(status_code=409, detail="INTERVIEW_SELECTION_HEADCOUNT_NOT_APPROVED")
        return outcomes.decide(
            tenant_id=context.tenant_id, interview_id=interview_id,
            candidate_id=candidate_id, candidate_revision=candidate.revision,
            selector_principal_id=selector,
            panel_principal_ids=source["booking"]["panel_principal_ids"],
            decision=body.decision, reason_code=body.reason_code,
            authority_basis=authority_basis,
            idempotency_key=idempotency_key, session=tx,
        )

    return _source_transaction(command, mutate=True)


@router.post("/candidates/{candidate_id}/interviews/{interview_id}/founder-selection", status_code=201)
def decide_founder_first_hire_selection(
    candidate_id: str, interview_id: str, body: FounderFirstHireSelectionBody,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=160)],
    context: TenantAuthorizationContext = Depends(_FOUNDER_FIRST_HIRE),
) -> dict[str, object]:
    """Record a canonical Founder first-hire decision without inventing an HR Director.

    This exception is restricted to the canonical WILSY tenant, verified tenant
    Owner IAM and durable Founder designation. It records a decision only; it
    does not issue an offer, execute an agreement, sign, or admit an employee.
    """
    if (context.tenant_id != WILSY_COMPANY_TENANT_ID
        or getattr(context.decision, "business_role", None) != "tenant_owner"):
        raise HTTPException(status_code=403, detail="FOUNDER_FIRST_HIRE_SELECTION_NOT_AUTHORIZED")

    def command(sessions, hiring, requisitions, tx):
        _require_canonical_founder_designation(
            principal_id=context.identity.identity_id, session=tx,
        )
        source = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if source["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_NOT_FOUND")
        if source["status"] != "COMPLETED":
            raise HTTPException(status_code=409, detail="INTERVIEW_NOT_COMPLETED")
        candidate = hiring.get_candidate(
            tenant_id=context.tenant_id, candidate_id=candidate_id, session=tx,
        )
        if (candidate.stage is not CandidateStage.REFERENCE_CHECK
            or candidate.revision != body.expected_candidate_revision
            or candidate.requisition_id != source["requisition_id"]):
            raise HTTPException(status_code=409, detail="INTERVIEW_SELECTION_CANDIDATE_NOT_CURRENT")
        requisition = requisitions.get(
            tenant_id=context.tenant_id, requisition_id=source["requisition_id"],
            session=tx,
        )
        if requisition.status is not RequisitionStatus.APPROVED:
            raise HTTPException(status_code=409, detail="INTERVIEW_SELECTION_HEADCOUNT_NOT_APPROVED")
        outcomes = _outcomes()
        try:
            existing_selection = outcomes.get_selection(
                tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
            )
        except InterviewOutcomeNotFound:
            existing_selection = None
        if existing_selection is not None:
            if (existing_selection.get("authority_basis") != "CANONICAL_FOUNDER_FIRST_HIRE"
                or existing_selection.get("selector_principal_id") != context.identity.identity_id):
                raise HTTPException(status_code=409, detail="FOUNDER_FIRST_HIRE_DECISION_ALREADY_RECORDED")
        else:
            database = get_database()
            if database is None:
                raise HTTPException(status_code=503, detail="FOUNDER_FIRST_HIRE_EMPLOYEE_SOURCE_UNAVAILABLE")
            if not _is_first_hire(database=database, tenant_id=context.tenant_id, session=tx):
                raise HTTPException(status_code=409, detail="FOUNDER_FIRST_HIRE_ALREADY_CONSUMED")
        panel = outcomes.panel(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if not panel:
            raise HTTPException(status_code=409, detail="FOUNDER_FIRST_HIRE_PANEL_EVIDENCE_INCOMPLETE")
        if body.decision == "APPROVE" and any(row.get("recommendation") != "ADVANCE" for row in panel):
            raise HTTPException(status_code=409, detail="FOUNDER_FIRST_HIRE_PANEL_EVIDENCE_NOT_UNANIMOUS_ADVANCE")
        return outcomes.decide(
            tenant_id=context.tenant_id, interview_id=interview_id,
            candidate_id=candidate_id, candidate_revision=candidate.revision,
            selector_principal_id=context.identity.identity_id,
            panel_principal_ids=source["booking"]["panel_principal_ids"],
            decision=body.decision, reason_code=body.reason_code,
            authority_basis="CANONICAL_FOUNDER_FIRST_HIRE",
            founder_exception_acknowledged=body.founder_exception_acknowledged,
            idempotency_key=idempotency_key, session=tx,
        )

    return _source_transaction(command, mutate=True)


@router.get("/candidates/{candidate_id}/interviews/{interview_id}/selection-authority")
async def read_interview_selection_authority(
    candidate_id: str, interview_id: str,
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Project the current required HR Director office-holder(s) for this case.

    The projection names only exact-tenant active office holders who can satisfy
    the maker/checker rule for this interview. It does not assert their IAM
    permission; the decision command independently rechecks it.
    """
    from bson import ObjectId

    def query(sessions, hiring, requisitions, tx):
        interview = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if interview["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_NOT_FOUND")
        candidate = hiring.get_candidate(
            tenant_id=context.tenant_id, candidate_id=candidate_id, session=tx,
        )
        if (candidate.stage is not CandidateStage.REFERENCE_CHECK
            or candidate.revision < 2
            or interview["status"] != "COMPLETED"
            or interview["requisition_id"] != candidate.requisition_id):
            raise HTTPException(status_code=409, detail="INTERVIEW_SELECTION_AUTHORITY_NOT_CURRENT")
        requisition = requisitions.get(
            tenant_id=context.tenant_id, requisition_id=candidate.requisition_id,
            session=tx,
        )
        if requisition.status is not RequisitionStatus.APPROVED:
            raise HTTPException(status_code=409, detail="INTERVIEW_SELECTION_HEADCOUNT_NOT_APPROVED")
        # A canonical Founder decision is a one-time compensating review.
        # Its current selector designation must remain verifiable on subsequent
        # reads by HR operators, otherwise a valid approval cannot be handed
        # off to the separate Selected-stage command after a page refresh.
        if context.tenant_id == WILSY_COMPANY_TENANT_ID:
            database = get_database()
            if database is None:
                raise HTTPException(status_code=503, detail="FOUNDER_FIRST_HIRE_EMPLOYEE_SOURCE_UNAVAILABLE")
            existing_selection = None
            try:
                existing_selection = _outcomes().get_selection(
                    tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
                )
            except InterviewOutcomeNotFound:
                pass

            def founder_authority(selector_principal_id: str) -> dict[str, object]:
                _require_canonical_founder_designation(
                    principal_id=selector_principal_id, session=tx,
                )
                return {
                    "tenant_id": context.tenant_id,
                    "candidate_id": candidate_id,
                    "interview_id": interview_id,
                    "candidate_revision": candidate.revision,
                    "authority_basis": "CANONICAL_FOUNDER_FIRST_HIRE",
                    "items": [{
                        "principal_id": selector_principal_id,
                        "display_name": "Verified canonical Founder",
                        "capacity": "founder_first_hire",
                    }],
                    "decision_route": "FOUNDER_FIRST_HIRE",
                }

            if existing_selection is not None:
                if existing_selection.get("authority_basis") == "CANONICAL_FOUNDER_FIRST_HIRE":
                    if (existing_selection.get("candidate_id") != candidate_id
                        or existing_selection.get("candidate_revision") != candidate.revision):
                        raise HTTPException(status_code=409, detail="FOUNDER_FIRST_HIRE_SELECTION_NOT_CURRENT")
                    return founder_authority(existing_selection["selector_principal_id"])
            elif getattr(context.decision, "business_role", None) == "tenant_owner":
                if _is_first_hire(database=database, tenant_id=context.tenant_id, session=tx):
                    return founder_authority(context.identity.identity_id)
        database = get_database()
        if database is None:
            raise HTTPException(status_code=503, detail="INTERVIEW_SELECTION_AUTHORITY_UNAVAILABLE")
        active = _active_hr_director_principals(
            database=database, tenant_id=context.tenant_id, session=tx,
        )
        sole = len(active) == 1
        panel = set(interview["booking"]["panel_principal_ids"])
        eligible = sorted(
            principal for principal in active
            if sole or (principal != interview["created_by_principal_id"] and principal not in panel)
        )
        items = []
        for principal in eligible:
            clauses = [{"user_id": principal}]
            if len(principal) == 24 and all(c in "0123456789abcdefABCDEF" for c in principal):
                clauses.append({"_id": ObjectId(principal)})
            profiles = list(database["users"].find({
                "tenantId": context.tenant_id, "$or": clauses,
            }, {"_id": 1, "user_id": 1, "tenantId": 1,
                "firstName": 1, "lastName": 1}, session=tx).limit(2))
            if len(profiles) > 1:
                raise HTTPException(status_code=503, detail="INTERVIEW_SELECTION_APPROVER_IDENTITY_AMBIGUOUS")
            display_name = principal
            if profiles:
                profile = profiles[0]
                identity = profile.get("user_id")
                legacy = str(profile.get("_id")) if isinstance(profile.get("_id"), ObjectId) else None
                if (profile.get("tenantId") != context.tenant_id
                    or (identity != principal and (
                        legacy != principal or identity not in (None, legacy)
                    ))
                    or not isinstance(profile.get("firstName"), str)
                    or not profile["firstName"].strip()
                    or profile["firstName"] != profile["firstName"].strip()
                    or len(profile["firstName"]) > 100
                    or not isinstance(profile.get("lastName"), str)
                    or not profile["lastName"].strip()
                    or profile["lastName"] != profile["lastName"].strip()
                    or len(profile["lastName"]) > 100):
                    raise HTTPException(status_code=503, detail="INTERVIEW_SELECTION_APPROVER_IDENTITY_INVALID")
                display_name = profile["firstName"].strip() + " " + profile["lastName"].strip()
            items.append({
                "principal_id": principal,
                "display_name": display_name,
                "capacity": "tenant_hr_director",
            })
        return {
            "tenant_id": context.tenant_id,
            "candidate_id": candidate_id,
            "interview_id": interview_id,
            "candidate_revision": candidate.revision,
            "authority_basis": "SOLE_HR_DIRECTOR" if sole else "INDEPENDENT_HR_DIRECTOR",
            "items": items,
        }

    return _source_transaction(query, mutate=False)


@router.get("/candidates/{candidate_id}/interviews/{interview_id}/selection")
async def read_interview_selection(
    candidate_id: str, interview_id: str,
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read persisted decision for a source-matched candidate and interview."""

    def query(sessions, hiring, requisitions, tx):
        source = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if source["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_NOT_FOUND")
        hiring.get_candidate(
            tenant_id=context.tenant_id, candidate_id=candidate_id, session=tx,
        )
        try:
            return _outcomes().get_selection(
                tenant_id=context.tenant_id, interview_id=interview_id,
                session=tx,
            )
        except InterviewOutcomeNotFound as error:
            raise HTTPException(status_code=404, detail="INTERVIEW_SELECTION_NOT_FOUND") from error

    return _source_transaction(query, mutate=False)


def _attendance() -> InterviewPanelAttendanceRegistry:
    """Bind current and immutable panel attendance source without IAM grant."""
    db = get_database()
    if db is None:
        raise HTTPException(status_code=503, detail="INTERVIEW_ATTENDANCE_SOURCE_UNAVAILABLE")
    return InterviewPanelAttendanceRegistry(
        db[ATTENDANCE_COLLECTION], db[ATTENDANCE_EVENTS],
    )


@router.post("/candidates/{candidate_id}/interviews/{interview_id}/panel-attendance")
async def acknowledge_interview_panel_attendance(
    candidate_id: str, interview_id: str, body: PanelAttendanceBody,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=160)],
    context: TenantAuthorizationContext = Depends(_WRITE),
) -> dict[str, object]:
    """Record the signed-in reviewer only; no proxy RSVP or physical presence proof."""

    def command(sessions, hiring, requisitions, tx):
        current = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        actor = context.identity.identity_id
        if current["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_NOT_FOUND")
        if actor not in current["booking"]["panel_principal_ids"]:
            raise HTTPException(status_code=403, detail="INTERVIEW_PANEL_MEMBER_REQUIRED")
        if current["revision"] != body.expected_interview_revision:
            raise HTTPException(status_code=409, detail="INTERVIEW_ATTENDANCE_INTERVIEW_STALE")
        if current["status"] not in ("SCHEDULED", "CONFIRMED", "IN_PROGRESS"):
            raise HTTPException(status_code=409, detail="INTERVIEW_ATTENDANCE_STAGE_INVALID")
        if body.status in ("ATTENDED", "NO_SHOW") and current["status"] != "IN_PROGRESS":
            raise HTTPException(status_code=409, detail="INTERVIEW_ATTENDANCE_ACTUAL_STAGE_REQUIRED")
        _admit_candidate(
            hiring, requisitions, tenant=context.tenant_id,
            candidate_id=candidate_id,
            expected_revision=current["candidate_revision"],
            requisition_id=current["requisition_id"], tx=tx,
        )
        _verify_panel_current(InterviewBooking(**current["booking"]), context.tenant_id, tx)
        return _attendance().acknowledge(
            tenant_id=context.tenant_id, interview_id=interview_id,
            candidate_id=candidate_id, interview_revision=current["revision"],
            principal_id=actor, target_status=body.status,
            reason_code=body.reason_code,
            expected_revision=body.expected_attendance_revision,
            idempotency_key=idempotency_key, session=tx,
        )

    return _source_transaction(command, mutate=True)


@router.get("/candidates/{candidate_id}/interviews/{interview_id}/panel-attendance")
async def read_interview_panel_attendance(
    candidate_id: str, interview_id: str,
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Project only recorded current-revision panel self-acknowledgements."""

    def query(sessions, hiring, requisitions, tx):
        current = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if current["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_NOT_FOUND")
        hiring.get_candidate(
            tenant_id=context.tenant_id, candidate_id=candidate_id, session=tx,
        )
        rows = _attendance().list_panel(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        return {"items": [row for row in rows
                if row["interview_revision"] == current["revision"]
                and row["principal_id"] in current["booking"]["panel_principal_ids"]],
                "interview_revision": current["revision"]}

    return _source_transaction(query, mutate=False)


def _invitation() -> InterviewInvitationOutbox:
    """Bind canonical dispatch intent without claiming provider send."""
    db = get_database()
    if db is None:
        raise HTTPException(status_code=503, detail="INTERVIEW_INVITATION_SOURCE_UNAVAILABLE")
    return InterviewInvitationOutbox(
        db[INVITATION_COLLECTION], db[INVITATION_EVENTS],
    )


def _require_current_contact_consent(*, db, hiring, tenant: str,
                                     candidate_id: str, tx) -> dict[str, object]:
    """Admit only explicit current enrolled candidate opt-in, never contact possession."""
    candidate = hiring.get_candidate(
        tenant_id=tenant, candidate_id=candidate_id, session=tx,
    )
    consent = InterviewContactConsentRegistry(
        db[CONTACT_CONSENTS], db[CONTACT_CONSENT_EVENTS],
    ).get(tenant_id=tenant, candidate_id=candidate_id, session=tx)
    if (consent is None or consent["status"] != "OPTED_IN"
        or not isinstance(consent.get("principal_id"), str)):
        raise HTTPException(status_code=409, detail="INTERVIEW_CANDIDATE_CONTACT_CONSENT_REQUIRED")
    current = datetime.now(timezone.utc)
    enrollment = db[CandidatePortalSessionAdmission.COLLECTION].find_one({
        "tenant_id": tenant, "candidate_id": candidate_id,
        "principal_id": consent["principal_id"], "role":"CANDIDATE",
        "state":"ACTIVE", "revoked_at": None,
        "approval_state":"APPROVED",
        "subject_binding_sha3_512": consent["source_subject_sha3_512"],
        "valid_from":{"$lte": current}, "valid_until":{"$gt": current},
    }, session=tx)
    if (not isinstance(enrollment, dict)
        or enrollment.get("approved_by_principal_id")
           in (enrollment.get("enrolled_by_principal_id"),consent["principal_id"],None)
        or enrollment.get("enrolled_by_principal_id") == consent["principal_id"]):
        raise HTTPException(status_code=409, detail="INTERVIEW_CURRENT_CANDIDATE_ENROLLMENT_REQUIRED")
    return {
        "candidate_profile_reference": candidate.candidate_profile_reference,
        "consent_reference": consent["consent_reference"],
        "consent_revision": consent["revision"],
        "source_subject_sha3_512": consent["source_subject_sha3_512"],
    }


def _candidate_access() -> CandidatePortalAccessRegistry:
    """Bind the canonical non-sending candidate access work registry."""
    db = get_database()
    if db is None:
        raise HTTPException(status_code=503, detail="CANDIDATE_ACCESS_SOURCE_UNAVAILABLE")
    return CandidatePortalAccessRegistry(
        db[PORTAL_ACCESS_COLLECTION], db[PORTAL_ACCESS_EVENTS],
    )


@router.get("/candidates/{candidate_id}/interviews/{interview_id}/portal-access")
async def read_candidate_portal_access(
    candidate_id: str, interview_id: str,
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Project truthful access request and independently approved enrollment.

    No candidate email, activation token, recipient or provider delivery is
    exposed. Source enrollment and access-request status remain independent.
    """
    def query(sessions, hiring, requisitions, tx):
        interview = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if interview["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_NOT_FOUND")
        _admit_candidate(
            hiring, requisitions, tenant=context.tenant_id,
            candidate_id=candidate_id,
            expected_revision=interview["candidate_revision"],
            requisition_id=interview["requisition_id"], tx=tx,
        )
        source = _candidate_access().get(
            tenant_id=context.tenant_id, candidate_id=candidate_id,
            interview_id=interview_id,
            interview_revision=interview["revision"], session=tx,
        )
        db = get_database()
        now = datetime.now(timezone.utc)
        enrolled = list(db[CandidatePortalSessionAdmission.COLLECTION].find({
            "tenant_id": context.tenant_id, "candidate_id": candidate_id,
            "role": "CANDIDATE", "state": "ACTIVE",
            "approval_state": "APPROVED", "revoked_at": None,
            "valid_from": {"$lte": now}, "valid_until": {"$gt": now},
        }, session=tx).limit(2))
        if len(enrolled) > 1:
            raise HTTPException(status_code=409, detail="CANDIDATE_ACCESS_ENROLLMENT_AMBIGUOUS")
        verified_enrollment = bool(enrolled)
        if verified_enrollment:
            record = enrolled[0]
            verified_enrollment = (
                isinstance(record.get("principal_id"), str)
                and isinstance(record.get("subject_binding_sha3_512"), str)
                and len(record["subject_binding_sha3_512"]) == 128
                and isinstance(record.get("approved_by_principal_id"), str)
                and record["approved_by_principal_id"] not in (
                    record.get("principal_id"), record.get("enrolled_by_principal_id"),
                )
                and isinstance(record.get("enrolled_by_principal_id"), str)
                and record["enrolled_by_principal_id"] != record.get("principal_id")
            )
        return {
            "tenant_id": context.tenant_id, "candidate_id": candidate_id,
            "interview_id": interview_id,
            "interview_revision": interview["revision"],
            "request_id": source["request_id"] if source else None,
            "request_status": "REQUESTED" if source else "NOT_REQUESTED",
            "enrollment_status": "ENROLLED" if verified_enrollment else "NOT_VERIFIED",
            "activation_delivery_status": "NOT_VERIFIED",
            "activation_delivery_verified": False,
            "can_request": source is None,
        }
    return _source_transaction(query, mutate=False)


@router.post("/candidates/{candidate_id}/interviews/{interview_id}/portal-access", status_code=201)
async def request_candidate_portal_access(
    candidate_id: str, interview_id: str,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=160)],
    context: TenantAuthorizationContext = Depends(_WRITE),
) -> dict[str, object]:
    """Record HR's candidate-access work request, never send an email.

    Only an authorized interview creator may open onboarding work. Contact
    permission, protected recipient, activation identity, sender verification
    and SES delivery require separate independent production operations.
    """
    def command(sessions, hiring, requisitions, tx):
        interview = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if interview["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_NOT_FOUND")
        if context.identity.identity_id != interview["created_by_principal_id"]:
            raise HTTPException(status_code=403, detail="CANDIDATE_ACCESS_CREATOR_AUTHORITY_REQUIRED")
        if interview["status"] != "SCHEDULED":
            raise HTTPException(status_code=409, detail="CANDIDATE_ACCESS_SCHEDULE_REQUIRED")
        _admit_candidate(
            hiring, requisitions, tenant=context.tenant_id,
            candidate_id=candidate_id,
            expected_revision=interview["candidate_revision"],
            requisition_id=interview["requisition_id"], tx=tx,
        )
        candidate = hiring.get_candidate(
            tenant_id=context.tenant_id,
            candidate_id=candidate_id, session=tx,
        )
        source_fingerprint = sha3_512(json.dumps({
            "tenant_id": context.tenant_id, "candidate_id": candidate_id,
            "interview_id": interview_id, "interview_revision": interview["revision"],
            "candidate_profile_reference": candidate.candidate_profile_reference,
            "candidate_revision": candidate.revision,
            "requisition_id": candidate.requisition_id,
        }, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        return _candidate_access().request(
            tenant_id=context.tenant_id, candidate_id=candidate_id,
            interview_id=interview_id, interview_revision=interview["revision"],
            actor_principal_id=context.identity.identity_id,
            source_fingerprint=source_fingerprint,
            idempotency_key=idempotency_key, session=tx,
        )
    return _source_transaction(command, mutate=True)


@router.get("/candidates/{candidate_id}/interviews/{interview_id}/invitation-readiness")
async def read_interview_invitation_readiness(
    candidate_id: str, interview_id: str,
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read exact EOS consent/enrollment gates before HR queues an invitation.

    This is a read-only, tenant-authorized projection. It never grants contact
    permission, enrolls the applicant, sends email or predicts provider delivery.
    Every actual queue command independently rechecks the same sources.
    """
    def query(sessions, hiring, requisitions, tx):
        interview = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if interview["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_NOT_FOUND")
        _admit_candidate(
            hiring, requisitions, tenant=context.tenant_id,
            candidate_id=candidate_id,
            expected_revision=interview["candidate_revision"],
            requisition_id=interview["requisition_id"], tx=tx,
        )
        db=get_database()
        if db is None:
            raise HTTPException(status_code=503, detail="INTERVIEW_CONSENT_SOURCE_UNAVAILABLE")
        consent=InterviewContactConsentRegistry(
            db[CONTACT_CONSENTS],db[CONTACT_CONSENT_EVENTS],
        ).get(tenant_id=context.tenant_id,candidate_id=candidate_id,session=tx)
        current=datetime.now(timezone.utc)
        state="READY"
        if interview["status"]!="SCHEDULED":
            state="INTERVIEW_NOT_SCHEDULED"
        elif (consent is None or consent["status"]!="OPTED_IN"
              or not isinstance(consent.get("principal_id"),str)):
            state="CANDIDATE_CONSENT_REQUIRED"
        else:
            enrollment=db[CandidatePortalSessionAdmission.COLLECTION].find_one({
                "tenant_id":context.tenant_id,"candidate_id":candidate_id,
                "principal_id":consent["principal_id"],"role":"CANDIDATE",
                "state":"ACTIVE","revoked_at":None,"approval_state":"APPROVED",
                "subject_binding_sha3_512":consent["source_subject_sha3_512"],
                "valid_from":{"$lte":current},"valid_until":{"$gt":current},
            },session=tx)
            if (not isinstance(enrollment,dict)
                or enrollment.get("approved_by_principal_id")
                   in (None,enrollment.get("enrolled_by_principal_id"),consent["principal_id"])
                or enrollment.get("enrolled_by_principal_id")==consent["principal_id"]):
                state="CANDIDATE_ENROLLMENT_REQUIRED"
        return {
            "tenant_id":context.tenant_id,
            "candidate_id":candidate_id,
            "interview_id":interview_id,
            "interview_revision":interview["revision"],
            "status":state,
            "can_queue":state=="READY",
        }
    return _source_transaction(query,mutate=False)


@router.post("/candidates/{candidate_id}/interviews/{interview_id}/invitations", status_code=201)
async def queue_interview_invitation(
    candidate_id: str, interview_id: str,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=160)],
    context: TenantAuthorizationContext = Depends(_WRITE),
) -> dict[str, object]:
    """Queue a consent-bound notification intent, not a sent invitation."""

    def command(sessions, hiring, requisitions, tx):
        interview = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if interview["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_NOT_FOUND")
        if context.identity.identity_id != interview["created_by_principal_id"]:
            raise HTTPException(status_code=403, detail="INTERVIEW_INVITATION_CREATOR_AUTHORITY_REQUIRED")
        if interview["status"] != "SCHEDULED":
            raise HTTPException(status_code=409, detail="INTERVIEW_INVITATION_SCHEDULE_REQUIRED")
        _admit_candidate(
            hiring, requisitions, tenant=context.tenant_id,
            candidate_id=candidate_id,
            expected_revision=interview["candidate_revision"],
            requisition_id=interview["requisition_id"], tx=tx,
        )
        db = get_database()
        if db is None:
            raise HTTPException(status_code=503, detail="INTERVIEW_CONSENT_SOURCE_UNAVAILABLE")
        consent = _require_current_contact_consent(
            db=db, hiring=hiring, tenant=context.tenant_id,
            candidate_id=candidate_id, tx=tx,
        )
        source = {
            "tenant_id": context.tenant_id, "candidate_id": candidate_id,
            "interview_id": interview_id,
            "interview_revision": interview["revision"],
            "booking": interview["booking"],
            "consent_reference": consent["consent_reference"],
            "consent_revision": consent["consent_revision"],
            "candidate_profile_reference": consent["candidate_profile_reference"],
            "subject_binding": consent["source_subject_sha3_512"],
        }
        digest = sha3_512(json.dumps(
            source, sort_keys=True, separators=(",", ":"),
        ).encode()).hexdigest()
        return _invitation().queue(
            tenant_id=context.tenant_id,
            interview_id=interview_id, candidate_id=candidate_id,
            interview_revision=interview["revision"],
            source_fingerprint=digest,
            actor_principal_id=context.identity.identity_id,
            idempotency_key=idempotency_key, session=tx,
        )

    return _source_transaction(command, mutate=True)


@router.get("/candidates/{candidate_id}/interviews/{interview_id}/invitations")
async def read_interview_invitation(
    candidate_id: str, interview_id: str,
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read exact revision notification state, never assume successful delivery."""

    def query(sessions, hiring, requisitions, tx):
        interview = sessions.get(
            tenant_id=context.tenant_id, interview_id=interview_id, session=tx,
        )
        if interview["candidate_id"] != candidate_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_NOT_FOUND")
        hiring.get_candidate(
            tenant_id=context.tenant_id, candidate_id=candidate_id, session=tx,
        )
        current = _invitation().get_for_revision(
            tenant_id=context.tenant_id, interview_id=interview_id,
            interview_revision=interview["revision"], session=tx,
        )
        if current is None:
            return {"tenant_id":context.tenant_id, "candidate_id":candidate_id,
                    "interview_id":interview_id, "interview_revision":interview["revision"],
                    "status":"NOT_QUEUED"}
        if current["candidate_id"] != candidate_id:
            raise HTTPException(status_code=503, detail="INTERVIEW_INVITATION_SOURCE_MISMATCH")
        return current

    return _source_transaction(query, mutate=False)


# =============================================================================
# ARTIFACT: tools/eos/api/interview_session_router.py
# VERSION: v1.33.0-FOUNDER-REJECTION-PANEL-SEMANTICS
# AUTHORITY BOUNDARY: Authenticated candidate IAM; panel admission restricted
#   to the actor pending an independent interviewer IAM implementation.
# TENANT POSTURE: Exact authenticated tenant, snapshot reads and CAS writes.
# FAIL-CLOSED POSTURE: No fabricated booking confirmations or invitation delivery.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
