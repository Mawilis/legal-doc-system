"""TITLE: WILSY EOS HR18 authenticated candidate offer-review HTTP boundary.
VERSION: v1.4.0-CANDIDATE-INTERVIEW-INBOX-RSVP
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Independently admit candidate identity for pre-offer interview contact consent and protected signed-offer review without granting HR proxy consent, delivery, acceptance or public access.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/candidate_offer_portal_router.py
COLLABORATION / OWNERSHIP: Canonical EOS authenticated identity, candidate session enrollment, hiring source, protected evidence custody and independent issuer trust.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v1.4.0-CANDIDATE-INTERVIEW-INBOX-RSVP exposes enrolled candidate interview cases, current-revision invitation inbox and delivery-gated audited RSVP; no HR impersonation, invitation send or worker receipt inference.
HISTORICAL CHANGELOG: v1.3.0-CANDIDATE-INTERVIEW-CONTACT-OPTIN adds exact-candidate-only current consent read and idempotent opt-in/withdraw with independently approved portal enrollment and EOS audit, never HR self-attestation, invitation delivery or offer acceptance.
HISTORICAL CHANGELOG: v1.2.0-CANDIDATE-SIGNED-PDF-READBACK adds read-only candidate-document PDF streaming from exact encrypted S3 custody after current candidate, invitation, offer revision and issuer admission; does not enable acceptance.\nHISTORICAL CHANGELOG: v1.1.2-STABLE-BSON-DATETIME-TYPE restores BSON UTC issuer-trust dates safely.\nHISTORICAL CHANGELOG: v1.1.1-BSON-TRUST-UTC-BOUNDARY restores UTC for MongoDB issuer-trust timestamps.\nHISTORICAL CHANGELOG: v1.1.0-UNIFORM-TENANT-DENIAL denies source/issuer/tenant absence uniformly.\nHISTORICAL CHANGELOG: v1.0.0-EXACT-PRINCIPAL-READONLY-PORTAL-API mounts authenticated candidate-only protected review metadata.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: POST token body not logged, no bearer token or protected evidence bytes returned, uniform response denials.
TENANT BOUNDARY: Exact authenticated principal enrollment, tenant, candidate, current offer revision, approved signed PDF custody and issuer attestation required in one snapshot.
AUTHORITY BOUNDARY: EOS get_current_identity owns session currentness; candidate-only enrollment and independent third-party issuer trust never inherit HR/Owner permissions.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, employment admission, IAM grant or banking execution.
"""

from __future__ import annotations

from datetime import datetime, datetime as BsonDateTime, timezone
import os
from typing import Iterator
from typing import Any, Mapping

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.auth.authentication import get_current_identity
from tools.eos.auth.identity import SovereignIdentity
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.domain.hiring_lifecycle import OfferStatus
from tools.eos.saas.domain.candidate_evidence import CandidateEvidenceKind
from tools.eos.saas.hr.hiring_lifecycle_registry import (
    CANDIDATE_COLLECTION, OFFER_COLLECTION, EVENT_COLLECTION,
    HiringLifecycleRegistry, HiringLifecycleRegistryError,
)
from tools.eos.saas.hr.candidate_evidence_registry import (
    COLLECTION as EVIDENCE_COLLECTION,
    EVENT_COLLECTION as EVIDENCE_EVENT_COLLECTION,
    CandidateEvidenceRegistry, CandidateEvidenceRegistryError,
)
from tools.eos.saas.hr.candidate_evidence_s3_storage_adapter import (
    CandidateEvidenceS3Configuration, CandidateEvidenceS3StorageAdapter,
    CandidateEvidenceS3Error,
)
from tools.eos.saas.hr.offer_candidate_session_admission import (
    CandidatePortalSessionAdmission, CandidatePortalSessionError,
)
from tools.eos.saas.hr.interview_contact_consent_registry import (
    InterviewContactConsentRegistry, InterviewConsentError, InterviewConsentConflict,
    COLLECTION as INTERVIEW_CONTACT_CONSENTS,
    EVENT_COLLECTION as INTERVIEW_CONTACT_CONSENT_EVENTS,
)
from tools.eos.saas.hr.interview_session_registry import (
    InterviewSessionRegistry, InterviewSessionError, InterviewSessionNotFound,
    COLLECTION as INTERVIEW_SESSIONS,
    EVENT_COLLECTION as INTERVIEW_SESSION_EVENTS,
)
from tools.eos.saas.hr.interview_invitation_outbox import (
    InterviewInvitationOutbox, InterviewInvitationError,
    InterviewInvitationConflict, InterviewInvitationNotFound,
    COLLECTION as INTERVIEW_INVITATIONS,
    EVENT_COLLECTION as INTERVIEW_INVITATION_EVENTS,
)
from tools.eos.saas.hr.offer_candidate_portal_invitation import (
    OfferPortalInvitationRegistry, OfferPortalInvitationError,
)
from tools.eos.saas.hr.offer_candidate_portal_review import (
    CandidateOfferReviewError, VerifiedCandidateReviewSource,
    authorize_candidate_offer_review,
)
from tools.eos.saas.hr.offer_candidate_identity_attestation import CandidateIdentityAttestationError


router = APIRouter(prefix="/candidate-portal", tags=["Candidate Offer Portal"])


class CandidateInterviewResponseCommand(BaseModel):
    """Candidate-only current invitation response, not a fabricated receipt."""

    model_config = ConfigDict(extra="forbid")
    expected_invitation_revision: int = Field(strict=True, ge=1)
    confirmed: bool = Field(strict=True)


def _candidate_portal_transaction(operation: Any) -> dict[str, Any]:
    """Execute a fully source-scoped operation in a majority/snapshot transaction."""
    client, db = get_client(), get_database()
    if db is None or client is None:
        raise HTTPException(status_code=503, detail="HR19_CANDIDATE_PORTAL_SOURCE_UNAVAILABLE")
    try:
        with client.start_session() as session:
            return session.with_transaction(
                lambda tx: operation(db, tx),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except (CandidatePortalSessionError, HiringLifecycleRegistryError,
            InterviewSessionNotFound, InterviewInvitationNotFound) as exc:
        raise HTTPException(status_code=403, detail="HR19_CANDIDATE_PORTAL_NOT_ADMITTED") from exc
    except (InterviewConsentConflict, InterviewInvitationConflict) as exc:
        raise HTTPException(status_code=409, detail=exc.code) from exc
    except (InterviewConsentError, InterviewSessionError, InterviewInvitationError) as exc:
        raise HTTPException(status_code=503, detail=exc.code) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="HR19_CANDIDATE_PORTAL_SOURCE_UNAVAILABLE") from exc


@router.get("/interviews/my")
def read_my_candidate_interview_enrollments(
    tenant_id: str = Header(alias="X-Tenant-ID", min_length=1, max_length=180),
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, Any]:
    """List only independently admitted interview candidate cases for this session."""
    def read(db: Any, tx: Any) -> dict[str, Any]:
        if identity.tenant_id != tenant_id:
            raise HTTPException(status_code=403, detail="HR19_CANDIDATE_PORTAL_NOT_ADMITTED")
        now = datetime.now(timezone.utc)
        cursor = db[CandidatePortalSessionAdmission.COLLECTION].find({
            "tenant_id":tenant_id, "principal_id":identity.identity_id,
            "role":"CANDIDATE", "state":"ACTIVE", "revoked_at":None,
            "approval_state":"APPROVED",
            "valid_from":{"$lte":now}, "valid_until":{"$gt":now},
        }, session=tx).sort("candidate_id", 1).limit(51)
        enrollments = list(cursor)
        if len(enrollments) > 50:
            raise HTTPException(status_code=503, detail="HR19_CANDIDATE_ENROLLMENT_PAGE_LIMIT")
        candidates = []
        for row in enrollments:
            candidate_id = row.get("candidate_id")
            if not isinstance(candidate_id, str):
                raise HTTPException(status_code=503, detail="HR19_CANDIDATE_ENROLLMENT_SOURCE_INVALID")
            _candidate_interview_consent_admission(
                db=db, tenant_id=tenant_id, candidate_id=candidate_id,
                identity=identity, session=tx,
            )
            candidates.append({"candidate_id":candidate_id})
        # An empty collection is not permission to enter the candidate workspace:
        # the login identity itself must still be candidate-only.
        if identity.roles != ["CANDIDATE"] or identity.workspace_id != "CANDIDATE_PORTAL":
            raise HTTPException(status_code=403, detail="HR19_CANDIDATE_PORTAL_NOT_ADMITTED")
        return {"tenant_id":tenant_id,"items":candidates}
    return _candidate_portal_transaction(read)


@router.get("/interviews/candidates/{candidate_id}/invitations")
def read_my_candidate_interview_invitations(
    candidate_id: str,
    tenant_id: str = Header(alias="X-Tenant-ID", min_length=1, max_length=180),
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, Any]:
    """Read candidate's exact revision invitation inbox, never send-status inference."""
    def read(db: Any, tx: Any) -> dict[str, Any]:
        _candidate_interview_consent_admission(
            db=db, tenant_id=tenant_id, candidate_id=candidate_id,
            identity=identity, session=tx,
        )
        outbox = InterviewInvitationOutbox(
            db[INTERVIEW_INVITATIONS], db[INTERVIEW_INVITATION_EVENTS],
        )
        interviews = InterviewSessionRegistry(
            db[INTERVIEW_SESSIONS], db[INTERVIEW_SESSION_EVENTS],
        )
        ids = db[INTERVIEW_INVITATIONS].find({
            "tenant_id":tenant_id,"candidate_id":candidate_id,
        },{"invitation_id":1,"_id":0},session=tx).sort("created_at",-1).limit(51)
        invitation_ids = [row.get("invitation_id") for row in ids]
        if len(invitation_ids)>50 or any(not isinstance(v,str) for v in invitation_ids):
            raise HTTPException(status_code=503,detail="HR19_INVITATION_INBOX_SOURCE_INVALID")
        items = []
        for invitation_id in invitation_ids:
            receipt=outbox.get(tenant_id=tenant_id,invitation_id=invitation_id,session=tx)
            interview=interviews.get(
                tenant_id=tenant_id,interview_id=receipt["interview_id"],session=tx,
            )
            if interview["candidate_id"]!=candidate_id:
                raise HTTPException(status_code=503,detail="HR19_INVITATION_INBOX_SCOPE_MISMATCH")
            if receipt["interview_revision"]!=interview["revision"]:
                continue  # Stale revisions do not generate current candidate actions.
            booking=interview["booking"]
            items.append({
                "invitation_id":receipt["invitation_id"],
                "invitation_status":receipt["status"],
                "invitation_revision":receipt["revision"],
                "interview_id":interview["interview_id"],
                "interview_revision":interview["revision"],
                "booking":{
                    "interview_type":booking.get("interview_type"),
                    "channel":booking.get("channel"),
                    "starts_at":booking.get("starts_at"),
                    "location_reference":booking.get("location_reference"),
                },
            })
        return {"tenant_id":tenant_id,"candidate_id":candidate_id,"items":items}
    return _candidate_portal_transaction(read)


@router.post("/interviews/candidates/{candidate_id}/invitations/{invitation_id}/response")
def respond_to_my_interview_invitation(
    candidate_id: str,
    invitation_id: str,
    body: CandidateInterviewResponseCommand,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    tenant_id: str = Header(alias="X-Tenant-ID", min_length=1, max_length=180),
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, Any]:
    """Record actual authenticated candidate RSVP only after verified delivery."""
    def command(db: Any, tx: Any) -> dict[str, Any]:
        admitted=_candidate_interview_consent_admission(
            db=db,tenant_id=tenant_id,candidate_id=candidate_id,
            identity=identity,session=tx,
        )
        outbox=InterviewInvitationOutbox(
            db[INTERVIEW_INVITATIONS],db[INTERVIEW_INVITATION_EVENTS],
        )
        invitation=outbox.get(
            tenant_id=tenant_id,invitation_id=invitation_id,session=tx,
        )
        if invitation["candidate_id"]!=candidate_id:
            raise HTTPException(status_code=403,detail="HR19_CANDIDATE_PORTAL_NOT_ADMITTED")
        interview=InterviewSessionRegistry(
            db[INTERVIEW_SESSIONS],db[INTERVIEW_SESSION_EVENTS],
        ).get(tenant_id=tenant_id,interview_id=invitation["interview_id"],session=tx)
        if (interview["candidate_id"]!=candidate_id
            or interview["revision"]!=invitation["interview_revision"]):
            raise HTTPException(status_code=409,detail="HR19_INVITATION_INTERVIEW_REVISION_CHANGED")
        # Never conflate a queued/provider-accepted message with delivery proof.
        if invitation["status"]!="RECIPIENT_DELIVERED":
            raise HTTPException(status_code=409,detail="HR19_INVITATION_DELIVERY_NOT_VERIFIED")
        destination="CANDIDATE_CONFIRMED" if body.confirmed else "CANDIDATE_DECLINED"
        receipt=outbox.record_receipt(
            tenant_id=tenant_id,invitation_id=invitation_id,
            expected_revision=body.expected_invitation_revision,
            target_status=destination,verified_source="VERIFIED_CANDIDATE_PORTAL",
            verified_actor_reference=admitted["authenticated_candidate_principal_id"],
            receipt_reference="candidate-portal:"+invitation_id+":"+str(body.expected_invitation_revision),
            idempotency_key=idempotency_key,session=tx,
        )
        return {
            "tenant_id":tenant_id,"candidate_id":candidate_id,
            "invitation_id":invitation_id,"status":receipt["status"],
            "revision":receipt["revision"],
        }
    return _candidate_portal_transaction(command)


class CandidateInterviewContactConsentCommand(BaseModel):
    """Candidate-only decision: opt in or withdraw interview-contact consent.

    No tenant, candidate principal, subject digest or evidence references can
    be supplied in the body. They come exclusively from the authenticated EOS
    session and current independently approved candidate enrollment.
    """

    model_config = ConfigDict(extra="forbid")
    consent: bool = Field(strict=True)
    expected_revision: int | None = Field(default=None, strict=True, ge=1)


def _candidate_interview_consent_admission(
    *, db: Any, tenant_id: str, candidate_id: str,
    identity: SovereignIdentity, session: Any,
) -> dict[str, str]:
    """Read and verify candidate source plus independently approved enrollment.

    A bearer session or HR/Owner capacity cannot manufacture candidate consent.
    The subject digest is read solely from exact current tenant/candidate/principal
    enrollment and revalidated by canonical CandidatePortalSessionAdmission.
    """
    if identity.tenant_id != tenant_id:
        raise HTTPException(status_code=403, detail="HR19_CANDIDATE_CONSENT_NOT_ADMITTED")
    lifecycle = HiringLifecycleRegistry(
        db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION], db[EVENT_COLLECTION],
    )
    lifecycle.get_candidate(
        tenant_id=tenant_id, candidate_id=candidate_id, session=session,
    )
    enrollment = db[CandidatePortalSessionAdmission.COLLECTION].find_one({
        "tenant_id": tenant_id,
        "candidate_id": candidate_id,
        "principal_id": identity.identity_id,
        "role": "CANDIDATE",
        "state": "ACTIVE",
        "revoked_at": None,
        "approval_state": "APPROVED",
    }, session=session)
    if not isinstance(enrollment, Mapping):
        raise HTTPException(status_code=403, detail="HR19_CANDIDATE_CONSENT_NOT_ADMITTED")
    expected_subject = enrollment.get("subject_binding_sha3_512")
    return CandidatePortalSessionAdmission(
        db[CandidatePortalSessionAdmission.COLLECTION],
    ).authorize(
        identity=identity, tenant_id=tenant_id, candidate_id=candidate_id,
        expected_subject_binding_sha3_512=expected_subject,
        now=datetime.now(timezone.utc), session=session,
    )


def _interview_consent_receipt(row: Mapping[str, Any] | None,
                               *, candidate_id: str) -> dict[str, Any]:
    """Expose only candidate-owned state and EOS revision, not identity digests."""
    if row is None:
        return {"candidate_id": candidate_id, "status": "NOT_RECORDED",
                "revision": None}
    return {
        "candidate_id": candidate_id,
        "status": row["status"],
        "revision": row["revision"],
        "consent_reference": row["consent_reference"],
        "recorded_at": row["recorded_at"],
    }


@router.get("/interviews/candidates/{candidate_id}/contact-consent")
def read_candidate_interview_contact_consent(
    candidate_id: str,
    tenant_id: str = Header(alias="X-Tenant-ID", min_length=1, max_length=180),
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, Any]:
    """Read exact current consent only as the independently admitted candidate."""
    db, client = get_database(), get_client()
    if db is None or client is None:
        raise HTTPException(status_code=503, detail="HR19_CONSENT_SOURCE_UNAVAILABLE")

    def read(tx: Any) -> dict[str, Any]:
        _candidate_interview_consent_admission(
            db=db, tenant_id=tenant_id, candidate_id=candidate_id,
            identity=identity, session=tx,
        )
        current = InterviewContactConsentRegistry(
            db[INTERVIEW_CONTACT_CONSENTS],
            db[INTERVIEW_CONTACT_CONSENT_EVENTS],
        ).get(tenant_id=tenant_id, candidate_id=candidate_id, session=tx)
        return _interview_consent_receipt(current, candidate_id=candidate_id)

    try:
        with client.start_session() as session:
            return session.with_transaction(
                read, read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except (CandidatePortalSessionError, HiringLifecycleRegistryError) as exc:
        raise HTTPException(
            status_code=403, detail="HR19_CANDIDATE_CONSENT_NOT_ADMITTED",
        ) from exc
    except InterviewConsentError as exc:
        raise HTTPException(status_code=503, detail=exc.code) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=503, detail="HR19_CONSENT_SOURCE_UNAVAILABLE",
        ) from exc


@router.post("/interviews/candidates/{candidate_id}/contact-consent")
def decide_candidate_interview_contact_consent(
    candidate_id: str,
    body: CandidateInterviewContactConsentCommand,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    tenant_id: str = Header(alias="X-Tenant-ID", min_length=1, max_length=180),
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, Any]:
    """Record actual candidate-authored opt-in/withdrawal with immutable event.

    Consent does not send an invitation, prove delivery, grant HR access, enroll
    a candidate or imply acceptance of an offer. Transaction and key replay are
    delegated to the canonical consent registry.
    """
    db, client = get_database(), get_client()
    if db is None or client is None:
        raise HTTPException(status_code=503, detail="HR19_CONSENT_SOURCE_UNAVAILABLE")
    registry = InterviewContactConsentRegistry(
        db[INTERVIEW_CONTACT_CONSENTS],
        db[INTERVIEW_CONTACT_CONSENT_EVENTS],
    )
    try:
        InterviewContactConsentRegistry.ensure_indexes(
            db[INTERVIEW_CONTACT_CONSENTS],
            db[INTERVIEW_CONTACT_CONSENT_EVENTS],
        )

        def decide(tx: Any) -> dict[str, Any]:
            admitted = _candidate_interview_consent_admission(
                db=db, tenant_id=tenant_id, candidate_id=candidate_id,
                identity=identity, session=tx,
            )
            receipt = registry.record(
                tenant_id=tenant_id, candidate_id=candidate_id,
                principal_id=admitted["authenticated_candidate_principal_id"],
                source_subject_sha3_512=admitted["subject_binding_sha3_512"],
                expected_revision=body.expected_revision,
                consent=body.consent, idempotency_key=idempotency_key,
                session=tx,
            )
            return _interview_consent_receipt(receipt, candidate_id=candidate_id)

        with client.start_session() as session:
            return session.with_transaction(
                decide, read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except (CandidatePortalSessionError, HiringLifecycleRegistryError) as exc:
        raise HTTPException(
            status_code=403, detail="HR19_CANDIDATE_CONSENT_NOT_ADMITTED",
        ) from exc
    except InterviewConsentConflict as exc:
        raise HTTPException(status_code=409, detail=exc.code) from exc
    except InterviewConsentError as exc:
        raise HTTPException(status_code=503, detail=exc.code) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=503, detail="HR19_CONSENT_SOURCE_UNAVAILABLE",
        ) from exc


class ProtectedOfferReviewRequest(BaseModel):
    """Only a non-URL bearer invitation; candidate and tenant come from independent sources."""

    model_config = ConfigDict(extra="forbid")
    invitation_token: str = Field(min_length=32, max_length=256, pattern=r"^[A-Za-z0-9_-]+$")


def _source_record(db: Any, *, tenant_id: str, offer_id: str,
                   candidate_id: str, revision: int, session: Any) -> Mapping[str, Any]:
    """Read one independently governed protected source record, never browser-supplied custody."""
    row = db["hr_offer_candidate_protected_review_sources"].find_one(
        {"tenant_id": tenant_id, "offer_id": offer_id,
         "candidate_id": candidate_id, "offer_revision": revision,
         "status": "VERIFIED"},
        session=session,
    )
    if not isinstance(row, Mapping):
        raise HTTPException(status_code=403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED")
    return row


def _admit_review(*, db: Any, tenant_id: str, offer_id: str,
                  identity: SovereignIdentity, token: str,
                  now: datetime, session: Any) -> dict[str, Any]:
    """Bind one candidate session, exact protected source and Ed25519 issuer proof.

    All authority records originate from protected EOS collections. They are
    *read only*: management of issuer trust, candidate enrollment and approved
    document sources requires separate governed commands and audit evidence.
    """
    lifecycle = HiringLifecycleRegistry(
        db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION], db[EVENT_COLLECTION],
    )
    offer = lifecycle.get_offer(tenant_id=tenant_id, offer_id=offer_id, session=session)
    if offer.status is not OfferStatus.SENT or now >= offer.terms.expires_at:
        raise HTTPException(status_code=403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED")
    candidate = lifecycle.get_candidate(
        tenant_id=tenant_id, candidate_id=offer.candidate_id, session=session,
    )
    source_record = _source_record(
        db, tenant_id=tenant_id, offer_id=offer_id,
        candidate_id=offer.candidate_id, revision=offer.revision, session=session,
    )
    expected_subject = source_record.get("subject_binding_sha3_512")
    session_claim = CandidatePortalSessionAdmission(
        db[CandidatePortalSessionAdmission.COLLECTION],
    ).authorize(
        identity=identity, tenant_id=tenant_id,
        candidate_id=offer.candidate_id,
        expected_subject_binding_sha3_512=expected_subject,
        now=now, session=session,
    )
    evidence = CandidateEvidenceRegistry(
        db[EVIDENCE_COLLECTION], db[EVIDENCE_EVENT_COLLECTION],
    ).get(
        tenant_id=tenant_id, candidate_id=offer.candidate_id,
        evidence_id=source_record.get("evidence_id"),
        evidence_version_id=source_record.get("evidence_version_id"),
        session=session,
    )
    if (
        evidence.evidence_kind is not CandidateEvidenceKind.SIGNED_OFFER
        or evidence.offer_id != offer_id
        or evidence.media_type != "application/pdf"
        or not evidence.signature_verification_reference
        or evidence.content_digest_sha3_512 != source_record.get("signed_document_sha3_512")
        or source_record.get("offer_fingerprint") != offer.fingerprint
        or source_record.get("candidate_profile_reference") != candidate.candidate_profile_reference
        or not isinstance(source_record.get("signed_document_custody_reference"), str)
    ):
        raise HTTPException(status_code=403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED")
    claim_row = db["hr_offer_candidate_identity_attestations"].find_one(
        {"tenant_id": tenant_id, "offer_id": offer_id,
         "candidate_id": offer.candidate_id, "offer_revision": offer.revision,
         "candidate_principal_id": identity.identity_id},
        session=session,
    )
    if not isinstance(claim_row, Mapping) or not isinstance(claim_row.get("claim"), Mapping):
        raise HTTPException(status_code=403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED")
    identity_claim = claim_row["claim"]
    issuer_trust = db["hr_offer_candidate_identity_issuer_trust"].find_one(
        {"tenant_id": tenant_id, "issuer_id": identity_claim.get("issuer_id"),
         "trust_key_id": identity_claim.get("trust_key_id"),
         "approval_status": "APPROVED"},
        session=session,
    )
    if not isinstance(issuer_trust, Mapping):
        raise HTTPException(status_code=403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED")
    # PyMongo defaults to decoding BSON UTC Date values as naive datetimes.
    # The issuer-trust collection is protected EOS server evidence, not browser
    # input. Restore BSON's defined UTC before passing the immutable trust
    # projection to the strict independent-signature verifier.
    trusted_issuer = dict(issuer_trust)
    for timestamp_field in ("approved_at", "valid_from", "valid_until"):
        value = trusted_issuer.get(timestamp_field)
        if isinstance(value, BsonDateTime) and value.tzinfo is None:
            trusted_issuer[timestamp_field] = value.replace(tzinfo=timezone.utc)
    review = authorize_candidate_offer_review(
        source=VerifiedCandidateReviewSource(
            tenant_id=tenant_id, offer_id=offer_id, offer_revision=offer.revision,
            offer_fingerprint=offer.fingerprint, offer_state=offer.status.value,
            candidate_id=offer.candidate_id,
            candidate_profile_reference=candidate.candidate_profile_reference,
            authenticated_candidate_principal_id=session_claim["authenticated_candidate_principal_id"],
            subject_binding_sha3_512=session_claim["subject_binding_sha3_512"],
            signed_document_sha3_512=evidence.content_digest_sha3_512,
            signed_document_custody_reference=source_record["signed_document_custody_reference"],
            signed_document_state="SIGNED_CUSTODY_VERIFIED",
        ),
        invitation_registry=OfferPortalInvitationRegistry(
            db[OfferPortalInvitationRegistry.COLLECTION],
        ),
        invitation_token=token,
        authenticated_session_principal_id=identity.identity_id,
        issuer_attestation=identity_claim,
        issuer_signature_base64=claim_row.get("signature_base64"),
        approved_issuer_trust=trusted_issuer,
        now=now, session=session,
    )
    return {
        "tenant_id": tenant_id, "offer_id": offer_id,
        "offer_revision": offer.revision,
        "document_sha3_512": review["signed_document_sha3_512"],
        "identity_verified": True, "review_admitted": True,
        "candidate_accepted": False, "employee_admitted": False,
    }


@router.post("/offers/{offer_id}/review")
def review_candidate_offer(
    offer_id: str,
    body: ProtectedOfferReviewRequest,
    tenant_id: str = Header(alias="X-Tenant-ID", min_length=1, max_length=180),
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, Any]:
    """Return only signed-offer review metadata to one independently enrolled candidate.

    The EOS authorization dependency independently authenticates the session.
    No Owner, HR or platform-employer fallback applies. Portal admission then
    requires exact protected source records, current approval and a signed
    independent identity proof, all read within a snapshot transaction.
    Unavailable trust yields explicit 503; invalid candidate evidence denies.
    """
    client = get_client()
    db = get_database()
    if client is None or db is None:
        raise HTTPException(status_code=503, detail="HR18_CANDIDATE_PORTAL_DATABASE_UNAVAILABLE")
    try:
        with client.start_session() as session:
            return session.with_transaction(
                lambda tx: _admit_review(
                    db=db, tenant_id=tenant_id, offer_id=offer_id,
                    identity=identity, token=body.invitation_token,
                    now=datetime.now(timezone.utc), session=tx,
                ),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except (CandidatePortalSessionError, OfferPortalInvitationError,
            CandidateOfferReviewError, CandidateIdentityAttestationError,
            HiringLifecycleRegistryError, CandidateEvidenceRegistryError) as exc:
        raise HTTPException(status_code=403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="HR18_CANDIDATE_REVIEW_READ_UNAVAILABLE") from exc



def _authorized_document_metadata(
    *, db: Any, tenant_id: str, offer_id: str,
    identity: SovereignIdentity, token: str, now: datetime, session: Any,
) -> Any:
    """Return exact signed-offer custody after the complete current review gate."""
    _admit_review(
        db=db, tenant_id=tenant_id, offer_id=offer_id,
        identity=identity, token=token, now=now, session=session,
    )
    lifecycle = HiringLifecycleRegistry(
        db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION], db[EVENT_COLLECTION],
    )
    offer = lifecycle.get_offer(tenant_id=tenant_id, offer_id=offer_id, session=session)
    source = _source_record(
        db, tenant_id=tenant_id, offer_id=offer_id,
        candidate_id=offer.candidate_id, revision=offer.revision, session=session,
    )
    evidence = CandidateEvidenceRegistry(
        db[EVIDENCE_COLLECTION], db[EVIDENCE_EVENT_COLLECTION],
    ).get(
        tenant_id=tenant_id, candidate_id=offer.candidate_id,
        evidence_id=source.get("evidence_id"),
        evidence_version_id=source.get("evidence_version_id"),
        session=session,
    )
    if (
        evidence.evidence_kind is not CandidateEvidenceKind.SIGNED_OFFER
        or evidence.offer_id != offer_id
        or evidence.tenant_id != tenant_id
        or evidence.candidate_id != offer.candidate_id
        or evidence.media_type != "application/pdf"
        or evidence.content_digest_sha3_512 != source.get("signed_document_sha3_512")
        or not evidence.signature_verification_reference
        or not 1 <= evidence.byte_length <= 20 * 1024 * 1024
    ):
        raise HTTPException(status_code=403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED")
    return evidence


@router.post("/offers/{offer_id}/document")
def review_candidate_offer_document(
    offer_id: str,
    body: ProtectedOfferReviewRequest,
    tenant_id: str = Header(alias="X-Tenant-ID", min_length=1, max_length=180),
    identity: SovereignIdentity = Depends(get_current_identity),
) -> StreamingResponse:
    """Stream exact verified PDF bytes to one current candidate principal.

    The invitation token is POST body only, never a GET query or public storage
    URL. Independent signed issuer proof, candidate enrollment and current
    offer review are rechecked after immutable S3 readback. Does not approve,
    accept, decline, hire, send an email or grant IAM rights.
    """
    db, client = get_database(), get_client()
    if db is None or client is None:
        raise HTTPException(status_code=503, detail="HR18_CANDIDATE_PORTAL_DATABASE_UNAVAILABLE")
    bucket = os.getenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_BUCKET", "").strip()
    region = os.getenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_REGION", "").strip()
    kms = os.getenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_KMS_KEY_ID", "").strip()
    if not bucket or not region or not kms:
        raise HTTPException(status_code=503, detail="HR18_CANDIDATE_DOCUMENT_STORAGE_UNAVAILABLE")
    try:
        with client.start_session() as session:
            evidence = session.with_transaction(
                lambda tx: _authorized_document_metadata(
                    db=db, tenant_id=tenant_id, offer_id=offer_id,
                    identity=identity, token=body.invitation_token,
                    now=datetime.now(timezone.utc), session=tx,
                ),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except (CandidatePortalSessionError, OfferPortalInvitationError,
            CandidateOfferReviewError, CandidateIdentityAttestationError,
            HiringLifecycleRegistryError, CandidateEvidenceRegistryError) as exc:
        raise HTTPException(status_code=403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="HR18_CANDIDATE_DOCUMENT_SOURCE_UNAVAILABLE") from exc
    try:
        storage = CandidateEvidenceS3StorageAdapter(
            CandidateEvidenceS3Configuration(bucket=bucket, region=region, kms_key_id=kms),
        )
        spool = storage.read_verified_object(evidence)
    except (CandidateEvidenceS3Error, ValueError) as exc:
        raise HTTPException(status_code=503, detail="HR18_CANDIDATE_DOCUMENT_READ_UNAVAILABLE") from exc

    # Revocation during the protected object read must deny, not stream an
    # earlier authorized snapshot into an expired candidate browser session.
    try:
        with client.start_session() as session:
            latest = session.with_transaction(
                lambda tx: _authorized_document_metadata(
                    db=db, tenant_id=tenant_id, offer_id=offer_id,
                    identity=identity, token=body.invitation_token,
                    now=datetime.now(timezone.utc), session=tx,
                ),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
        if (
            latest.evidence_id != evidence.evidence_id
            or latest.evidence_version_id != evidence.evidence_version_id
            or latest.content_digest_sha3_512 != evidence.content_digest_sha3_512
        ):
            raise HTTPException(status_code=403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED")
    except HTTPException:
        spool.close()
        raise
    except (CandidatePortalSessionError, OfferPortalInvitationError,
            CandidateOfferReviewError, CandidateIdentityAttestationError,
            HiringLifecycleRegistryError, CandidateEvidenceRegistryError) as exc:
        spool.close()
        raise HTTPException(status_code=403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED") from exc
    except Exception as exc:
        spool.close()
        raise HTTPException(status_code=503, detail="HR18_CANDIDATE_DOCUMENT_SOURCE_UNAVAILABLE") from exc

    def chunks() -> Iterator[bytes]:
        """Stream a bounded encrypted-custody verified PDF and close its spool."""
        try:
            while True:
                data = spool.read(1024 * 1024)
                if not data:
                    break
                yield data
        finally:
            spool.close()

    return StreamingResponse(
        chunks(), media_type="application/pdf",
        headers={
            "Cache-Control": "private, no-store, max-age=0",
            "Pragma": "no-cache",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": "sandbox",
            "Content-Disposition": 'inline; filename="WILSY-Offer.pdf"',
            "X-Frame-Options": "DENY",
        },
    )


# ARTIFACT: tools/eos/api/candidate_offer_portal_router.py
# VERSION: v1.4.0-CANDIDATE-INTERVIEW-INBOX-RSVP
# AUTHORITY BOUNDARY: EOS authenticates session, governed records approve candidate enrollment and issuer; no automatic offer acceptance.
# TENANT POSTURE: All reads are exact tenant, candidate, principal, offer revision and signed document source.
# FAIL-CLOSED POSTURE: Missing source/issuer, wrong tenant/session, unsigned PDF or expired invitation denies metadata and never streams bytes.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
