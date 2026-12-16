"""TITLE: WILSY EOS authenticated candidate interview consent HTTP boundary.
VERSION: v1.3.0-CURRENT-PROFILE-SUBJECT-LOCK
 * CHANGELOG: v1.3.0-CURRENT-PROFILE-SUBJECT-LOCK Rejects candidate portal sessions bound to a superseded applicant profile.
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Admit only current independently enrolled candidate sessions to
    opt into or withdraw interview notices, with immutable EOS consent custody.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/interview_candidate_portal_router.py
COLLABORATION / OWNERSHIP: Canonical /hr/hiring router, candidate enrollment,
    protected applicant source and interview contact consent registry.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.2.0-HR19-SOURCE-DISCOVERABLE-CANDIDATE-PORTAL adds candidate-only enrollment discovery and bounded source-backed interview inbox, avoiding manual candidate ID input.\nHISTORICAL CHANGELOG: v1.1.0-HR19-IDENTITY-BOUND-RSVP records candidate-only interview confirmation/decline after independent enrollment, consent, exact interview revision and verified recipient-delivery receipt.\nHISTORICAL CHANGELOG: v1.0.0-HR19-ENROLLED-CANDIDATE-CONSENT adds candidate-only
    exact-tenant read and command bound to pre-existing maker-checker enrolled
    candidate identity; no browser-supplied principal, subject or approval.
COMPLIANCE: AGENTS.md; POPIA sections 11, 13, 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No plaintext applicant contact, identity or token.
TENANT BOUNDARY: Exact authenticated candidate tenant, source and enrollment.
AUTHORITY BOUNDARY: HR/Owner sessions deny; enrollment is read-only current
    external authority, consent is not candidate identity proof or offer consent.
FINANCIAL AUTHORITY BOUNDARY: No financial execution or contract acceptance.
TRANSACTION BOUNDARY: One majority snapshot Mongo transaction.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.auth.authentication import get_current_identity
from tools.eos.auth.identity import SovereignIdentity
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.hr.offer_candidate_session_admission import (
    CandidatePortalSessionAdmission, CandidatePortalSessionError,
)
from tools.eos.saas.hr.hiring_lifecycle_registry import (
    HiringLifecycleRegistry, HiringLifecycleRegistryError, HiringLifecycleNotFound,
    CANDIDATE_COLLECTION, OFFER_COLLECTION, EVENT_COLLECTION,
)
from tools.eos.saas.hr.interview_invitation_outbox import (
    InterviewInvitationOutbox, InterviewInvitationConflict,
    InterviewInvitationError, InterviewInvitationNotFound,
    COLLECTION as INVITATION_COLLECTION, EVENT_COLLECTION as INVITATION_EVENTS,
)
from tools.eos.saas.hr.interview_session_registry import (
    InterviewSessionRegistry, InterviewSessionError, InterviewSessionNotFound,
    COLLECTION as INTERVIEW_COLLECTION, EVENT_COLLECTION as INTERVIEW_EVENTS,
)
from tools.eos.saas.hr.interview_contact_consent_registry import (
    InterviewContactConsentRegistry, InterviewConsentError,
    InterviewConsentConflict, COLLECTION as CONSENT_COLLECTION,
    EVENT_COLLECTION as CONSENT_EVENTS,
)
from tools.eos.saas.hr.candidate_enrollment_identity_attestation import (
    candidate_subject_binding,
)

VERSION = "v1.3.0-CURRENT-PROFILE-SUBJECT-LOCK"
router = APIRouter(prefix="/candidate-portal/interviews", tags=["Candidate Interview Consent"])


class ConsentCommand(BaseModel):
    """Explicit candidate preference; never accept browser actor/identity data."""

    model_config = ConfigDict(extra="forbid")
    consent: bool = Field(strict=True)
    expected_revision: int | None = Field(default=None, strict=True, ge=1)


class CandidateInterviewResponse(BaseModel):
    """Current registered candidate's own RSVP, never an HR proxy response."""

    model_config = ConfigDict(extra="forbid")
    expected_invitation_revision: int = Field(strict=True, ge=1)
    confirmed: bool = Field(strict=True)


def _transaction(callback, *, mutate: bool):
    """Own one current-candidate snapshot and atomic consent write/read."""
    client, db = get_client(), get_database()
    if client is None or db is None:
        raise HTTPException(status_code=503, detail="INTERVIEW_CANDIDATE_SOURCE_UNAVAILABLE")
    opts = {"write_concern": WriteConcern(w="majority", j=True),
            "read_concern": ReadConcern("majority")}
    records = db.get_collection(CONSENT_COLLECTION, **opts)
    events = db.get_collection(CONSENT_EVENTS, **opts)
    try:
        if mutate:
            InterviewContactConsentRegistry.ensure_indexes(records, events)
        lifecycle = HiringLifecycleRegistry(
            db.get_collection(CANDIDATE_COLLECTION, **opts),
            db.get_collection(OFFER_COLLECTION, **opts),
            db.get_collection(EVENT_COLLECTION, **opts),
        )
        with client.start_session() as session:
            return session.with_transaction(
                lambda tx: callback(db, lifecycle, InterviewContactConsentRegistry(
                    records, events,
                ), tx),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except InterviewInvitationConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except (InterviewInvitationNotFound, InterviewSessionNotFound) as error:
        raise HTTPException(status_code=403, detail="INTERVIEW_CANDIDATE_NOT_ADMITTED") from error
    except (InterviewInvitationError, InterviewSessionError) as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except (InterviewConsentConflict,) as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except (HiringLifecycleNotFound, CandidatePortalSessionError) as error:
        raise HTTPException(status_code=403, detail="INTERVIEW_CANDIDATE_NOT_ADMITTED") from error
    except (InterviewConsentError, HiringLifecycleRegistryError) as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=503, detail="INTERVIEW_CONSENT_TRANSACTION_UNAVAILABLE") from error


def _candidate_identity(*, db, lifecycle, tenant: str, candidate_id: str,
                        identity: SovereignIdentity, tx) -> str:
    """Use current independently maker-checked enrollment as candidate subject.

    The source digest is never browser-supplied or inferred from contact email.
    An unregistered candidate portal enrollment denies, not silently creates it.
    """
    if not isinstance(tenant, str) or not tenant or identity.tenant_id != tenant:
        raise HTTPException(status_code=403, detail="INTERVIEW_CANDIDATE_NOT_ADMITTED")
    candidate = lifecycle.get_candidate(
        tenant_id=tenant, candidate_id=candidate_id, session=tx,
    )
    current_subject = candidate_subject_binding(
        tenant_id=tenant, candidate_id=candidate_id,
        candidate_profile_reference=candidate.candidate_profile_reference,
    )
    enrollment = db[CandidatePortalSessionAdmission.COLLECTION].find_one({
        "tenant_id": tenant, "candidate_id": candidate_id,
        "principal_id": identity.identity_id, "role": "CANDIDATE",
        "state": "ACTIVE", "revoked_at": None,
    }, session=tx)
    if not isinstance(enrollment, dict):
        raise HTTPException(status_code=403, detail="INTERVIEW_CANDIDATE_NOT_ADMITTED")
    subject = enrollment.get("subject_binding_sha3_512")
    if (not isinstance(subject, str) or len(subject) != 128
        or any(c not in "0123456789abcdef" for c in subject)
        or subject != current_subject):
        raise HTTPException(status_code=403, detail="INTERVIEW_CANDIDATE_NOT_ADMITTED")
    CandidatePortalSessionAdmission(
        db[CandidatePortalSessionAdmission.COLLECTION],
    ).authorize(
        identity=identity, tenant_id=tenant, candidate_id=candidate_id,
        expected_subject_binding_sha3_512=subject,
        now=datetime.now(timezone.utc), session=tx,
    )
    return subject


@router.post("/candidates/{candidate_id}/contact-consent", status_code=201)
async def record_interview_contact_consent(
    candidate_id: str, body: ConsentCommand,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=160)],
    tenant_id: Annotated[str, Header(alias="X-Tenant-ID")],
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, object]:
    """Persist candidate's own notice permission after enrolled identity proof."""

    def command(db, lifecycle, consents, tx):
        subject = _candidate_identity(
            db=db, lifecycle=lifecycle, tenant=tenant_id,
            candidate_id=candidate_id, identity=identity, tx=tx,
        )
        return consents.record(
            tenant_id=tenant_id, candidate_id=candidate_id,
            principal_id=identity.identity_id,
            source_subject_sha3_512=subject,
            expected_revision=body.expected_revision,
            consent=body.consent, idempotency_key=idempotency_key, session=tx,
        )

    return _transaction(command, mutate=True)


@router.get("/candidates/{candidate_id}/contact-consent")
async def read_interview_contact_consent(
    candidate_id: str,
    tenant_id: Annotated[str, Header(alias="X-Tenant-ID")],
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, object]:
    """Read candidate-only current interview notice permission, never applicant email."""

    def query(db, lifecycle, consents, tx):
        _candidate_identity(
            db=db, lifecycle=lifecycle, tenant=tenant_id,
            candidate_id=candidate_id, identity=identity, tx=tx,
        )
        current = consents.get(tenant_id=tenant_id, candidate_id=candidate_id, session=tx)
        if current is None:
            return {"tenant_id":tenant_id, "candidate_id":candidate_id,
                    "status":"NOT_GRANTED", "revision":None}
        if current["principal_id"] != identity.identity_id:
            raise HTTPException(status_code=403, detail="INTERVIEW_CANDIDATE_NOT_ADMITTED")
        return current

    return _transaction(query, mutate=False)


@router.post("/candidates/{candidate_id}/invitations/{invitation_id}/response")
async def respond_to_interview_invitation(
    candidate_id: str, invitation_id: str, body: CandidateInterviewResponse,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=160)],
    tenant_id: Annotated[str, Header(alias="X-Tenant-ID")],
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, object]:
    """Record current authenticated applicant's own RSVP after real delivery."""

    def command(db, lifecycle, consents, tx):
        subject = _candidate_identity(
            db=db, lifecycle=lifecycle, tenant=tenant_id,
            candidate_id=candidate_id, identity=identity, tx=tx,
        )
        current_consent = consents.get(
            tenant_id=tenant_id, candidate_id=candidate_id, session=tx,
        )
        if (current_consent is None or current_consent["status"] != "OPTED_IN"
            or current_consent["principal_id"] != identity.identity_id
            or current_consent["source_subject_sha3_512"] != subject):
            raise HTTPException(status_code=403, detail="INTERVIEW_CANDIDATE_NOT_ADMITTED")
        invitation = InterviewInvitationOutbox(
            db[INVITATION_COLLECTION], db[INVITATION_EVENTS],
        ).get(
            tenant_id=tenant_id, invitation_id=invitation_id, session=tx,
        )
        if invitation["candidate_id"] != candidate_id:
            raise HTTPException(status_code=403, detail="INTERVIEW_CANDIDATE_NOT_ADMITTED")
        source = InterviewSessionRegistry(
            db[INTERVIEW_COLLECTION], db[INTERVIEW_EVENTS],
        ).get(
            tenant_id=tenant_id, interview_id=invitation["interview_id"], session=tx,
        )
        if (source["candidate_id"] != candidate_id
            or source["revision"] != invitation["interview_revision"]
            or source["status"] not in ("SCHEDULED","CONFIRMED")
            or invitation["status"] != "RECIPIENT_DELIVERED"):
            raise HTTPException(status_code=409, detail="INTERVIEW_DELIVERED_INVITATION_REQUIRED")
        if invitation["revision"] != body.expected_invitation_revision:
            raise HTTPException(status_code=409, detail="INTERVIEW_INVITATION_STALE_REVISION")
        next_status = "CANDIDATE_CONFIRMED" if body.confirmed else "CANDIDATE_DECLINED"
        receipt_reference = sha3_512((
            tenant_id+"|"+invitation_id+"|"+identity.identity_id+"|"
            +str(invitation["revision"])+"|"+next_status
        ).encode()).hexdigest()
        return InterviewInvitationOutbox(
            db[INVITATION_COLLECTION], db[INVITATION_EVENTS],
        ).record_receipt(
            tenant_id=tenant_id, invitation_id=invitation_id,
            expected_revision=invitation["revision"],
            target_status=next_status,
            verified_source="VERIFIED_CANDIDATE_PORTAL",
            verified_actor_reference=identity.identity_id,
            receipt_reference=receipt_reference,
            idempotency_key=idempotency_key, session=tx,
        )

    return _transaction(command, mutate=True)


@router.get("/my")
async def read_my_interview_candidate_enrollments(
    tenant_id: Annotated[str, Header(alias="X-Tenant-ID")],
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, object]:
    """Discover only current separately approved candidate enrollment identities."""

    def query(db, lifecycle, consents, tx):
        if identity.tenant_id != tenant_id or identity.roles != ["CANDIDATE"]:
            raise HTTPException(status_code=403, detail="INTERVIEW_CANDIDATE_NOT_ADMITTED")
        rows = db[CandidatePortalSessionAdmission.COLLECTION].find({
            "tenant_id":tenant_id, "principal_id":identity.identity_id,
            "role":"CANDIDATE", "state":"ACTIVE", "revoked_at":None,
            "approval_state":"APPROVED",
        },session=tx).sort("candidate_id",1).limit(26)
        candidates=[]
        for row in rows:
            if len(candidates)>=25:
                raise HTTPException(status_code=409,detail="INTERVIEW_CANDIDATE_ENROLLMENT_PAGE_REQUIRED")
            candidate_id=row.get("candidate_id")
            if not isinstance(candidate_id,str):
                raise HTTPException(status_code=403,detail="INTERVIEW_CANDIDATE_NOT_ADMITTED")
            _candidate_identity(db=db,lifecycle=lifecycle,tenant=tenant_id,
                                candidate_id=candidate_id,identity=identity,tx=tx)
            candidates.append({"candidate_id":candidate_id})
        return {"tenant_id":tenant_id,"items":candidates,
                "total":len(candidates)}

    return _transaction(query,mutate=False)


@router.get("/candidates/{candidate_id}/invitations")
async def read_my_interview_inbox(
    candidate_id: str,
    tenant_id: Annotated[str, Header(alias="X-Tenant-ID")],
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, object]:
    """Read current interview invitations only for independently enrolled candidate."""

    def query(db,lifecycle,consents,tx):
        _candidate_identity(db=db,lifecycle=lifecycle,tenant=tenant_id,
                            candidate_id=candidate_id,identity=identity,tx=tx)
        sessions=db[INTERVIEW_COLLECTION].find({
            "tenant_id":tenant_id,"candidate_id":candidate_id,
        },session=tx).sort([("created_at",-1),("interview_id",1)]).limit(26)
        outbox=InterviewInvitationOutbox(db[INVITATION_COLLECTION],db[INVITATION_EVENTS])
        items=[]
        for row in sessions:
            if len(items)>=25:
                raise HTTPException(status_code=409,detail="INTERVIEW_CANDIDATE_INBOX_PAGE_REQUIRED")
            current=InterviewSessionRegistry(
                db[INTERVIEW_COLLECTION],db[INTERVIEW_EVENTS],
            ).get(tenant_id=tenant_id,interview_id=row["interview_id"],session=tx)
            invitation=outbox.get_for_revision(
                tenant_id=tenant_id,interview_id=current["interview_id"],
                interview_revision=current["revision"],session=tx,
            )
            if invitation is None:
                continue
            if invitation["candidate_id"] != candidate_id:
                raise HTTPException(status_code=503,detail="INTERVIEW_CANDIDATE_INBOX_CORRUPT")
            items.append({
                "candidate_id":candidate_id,"interview_id":current["interview_id"],
                "interview_revision":current["revision"],
                "interview_status":current["status"],
                "booking":current["booking"],
                "invitation_id":invitation["invitation_id"],
                "invitation_revision":invitation["revision"],
                "invitation_status":invitation["status"],
            })
        return {"tenant_id":tenant_id,"candidate_id":candidate_id,
                "items":items,"total":len(items)}

    return _transaction(query,mutate=False)


# ARTIFACT: tools/eos/api/interview_candidate_portal_router.py
# VERSION: v1.3.0-CURRENT-PROFILE-SUBJECT-LOCK
# AUTHORITY BOUNDARY: Candidate-only identity-bound preference, no HR proxy.
# TENANT POSTURE: Exact authenticated candidate enrollment and source custody.
# FAIL-CLOSED POSTURE: Unenrolled sessions cannot invent contact consent.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
