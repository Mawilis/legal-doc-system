"""TITLE: WILSY EOS HR18 authenticated candidate offer-review HTTP boundary.
VERSION: v1.6.1-CANDIDATE-P256-TYPE-SAFETY
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Connect EOS current candidate identity to exact signed-offer custody and cryptographically verified invitation review and response, without employee or IAM admission.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/candidate_offer_portal_router.py
COLLABORATION / OWNERSHIP: Canonical EOS authenticated identity, candidate session enrollment, hiring source, protected evidence custody and independent issuer trust.
CERTIFICATION / UPDATE DATE: 2026-12-18.
CHANGELOG: v1.6.1-CANDIDATE-P256-TYPE-SAFETY corrects the challenge-consumption
    return contract and narrows transaction readback before envelope verification;
    no employee or IAM admission.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: POST tokens and opaque references are not logged; signed response bytes and signer metadata remain server-side, with uniform response denials.
TENANT BOUNDARY: Exact authenticated principal enrollment, tenant, candidate, current offer revision, approved signed PDF custody and issuer attestation required in one snapshot.
AUTHORITY BOUNDARY: EOS get_current_identity owns session currentness; candidate-only enrollment and independent third-party issuer trust never inherit HR/Owner permissions.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, employment admission, IAM grant or banking execution.
"""

from __future__ import annotations

from datetime import datetime, datetime as BsonDateTime, timezone
import os
from typing import Iterator, Literal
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
from tools.eos.saas.hr.offer_candidate_portal_invitation import (
    OfferPortalInvitationRegistry, OfferPortalInvitationError,
)
from tools.eos.saas.hr.offer_candidate_portal_review import (
    CandidateOfferReviewError, VerifiedCandidateReviewSource,
    authorize_candidate_offer_review,
)
from tools.eos.saas.hr.offer_candidate_identity_attestation import CandidateIdentityAttestationError
from tools.eos.saas.hr.offer_candidate_response_orchestration import CandidateResponseOrchestrationError
from tools.eos.saas.hr.offer_candidate_response_command import (
    CandidateOfferResponseError, apply_verified_p256_candidate_response,
)
from tools.eos.saas.hr.offer_candidate_signing_custody import (
    CandidateSigningCustodyError, CandidateSigningCustodyResolver,
)
from tools.eos.saas.hr.offer_candidate_response_s3_custody import (
    OfferCandidateResponseCustodyError, VersionedKmsCandidateResponseCustody,
)
from tools.eos.saas.hr.candidate_offer_response_p256 import (
    CandidateP256ResponseCustodyAdapter, CandidateP256ResponseEnvelope,
    CandidateP256ResponseError,
)
from tools.eos.saas.hr.offer_finance_commitments import OfferFinanceCommitmentRegistry
from tools.eos.saas.hr.candidate_offer_signing_authority import (
    CandidateP256SigningCredentialAuthority, CandidateSigningCredentialError,
    CandidateSigningCredentialScope,
    CREDENTIALS as SIGNING_CREDENTIALS, EVENTS as SIGNING_CREDENTIAL_EVENTS,
    PROPOSALS as SIGNING_CREDENTIAL_PROPOSALS,
)
from tools.eos.saas.hr.candidate_offer_signing_challenge import (
    CandidateOfferChallengeScope, CandidateOfferSigningChallengeAuthority,
    CandidateSigningChallengeError, CHALLENGES as SIGNING_CHALLENGES,
    EVENTS as SIGNING_CHALLENGE_EVENTS,
)


router = APIRouter(prefix="/candidate-portal", tags=["Candidate Offer Portal"])


class ProtectedOfferReviewRequest(BaseModel):
    """Only a non-URL bearer invitation; candidate and tenant come from independent sources."""

    model_config = ConfigDict(extra="forbid")
    invitation_token: str = Field(min_length=32, max_length=256, pattern=r"^[A-Za-z0-9_-]+$")


class CandidateOfferResponseRequest(BaseModel):
    """Opaque candidate command inputs; signed response bytes remain server-side."""

    model_config = ConfigDict(extra="forbid")
    invitation_token: str = Field(min_length=32, max_length=256, pattern=r"^[A-Za-z0-9_-]+$")
    challenge_id: str = Field(min_length=9, max_length=192, pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{8,191}$")
    challenge_payload_base64url: str = Field(min_length=16, max_length=4096, pattern=r"^[A-Za-z0-9_-]+$")
    challenge_signature_base64url: str = Field(min_length=16, max_length=256, pattern=r"^[A-Za-z0-9_-]+$")
    decision: Literal["ACCEPT", "DECLINE"] = "ACCEPT"


class CandidateOfferChallengeRequest(BaseModel):
    """Candidate invitation and decision intent for one exact P-256 challenge."""

    model_config = ConfigDict(extra="forbid")
    invitation_token: str = Field(min_length=32, max_length=256, pattern=r"^[A-Za-z0-9_-]+$")
    decision: Literal["ACCEPT", "DECLINE"] = "ACCEPT"


def _challenge_authority(db: Any) -> CandidateOfferSigningChallengeAuthority:
    """Compose the certified credential and single-use challenge authorities."""
    credentials = CandidateP256SigningCredentialAuthority(
        proposals=db[SIGNING_CREDENTIAL_PROPOSALS],
        credentials=db[SIGNING_CREDENTIALS],
        events=db[SIGNING_CREDENTIAL_EVENTS],
    )
    return CandidateOfferSigningChallengeAuthority(
        challenges=db[SIGNING_CHALLENGES], events=db[SIGNING_CHALLENGE_EVENTS],
        credential_authority=credentials,
    )


def _candidate_challenge_scope(
    *, db: Any, tenant_id: str, offer_id: str, identity: SovereignIdentity,
    decision: str, session: Any,
) -> CandidateOfferChallengeScope:
    """Build challenge scope only from the already admitted canonical offer source."""
    lifecycle = HiringLifecycleRegistry(
        db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION], db[EVENT_COLLECTION],
    )
    offer = lifecycle.get_offer(tenant_id=tenant_id, offer_id=offer_id, session=session)
    source = _source_record(
        db, tenant_id=tenant_id, offer_id=offer_id, candidate_id=offer.candidate_id,
        revision=offer.revision, session=session,
    )
    document_digest = _required_source_text(source, "signed_document_sha3_512")
    authority = CandidateP256SigningCredentialAuthority(
        proposals=db[SIGNING_CREDENTIAL_PROPOSALS],
        credentials=db[SIGNING_CREDENTIALS], events=db[SIGNING_CREDENTIAL_EVENTS],
    )
    credential = authority.current_for_subject(
        tenant_id=tenant_id, candidate_id=offer.candidate_id,
        principal_id=identity.identity_id, session=session,
    )
    credential_id = credential.get("credential_id")
    if not isinstance(credential_id, str):
        raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_CREDENTIAL_INVALID")
    return CandidateOfferChallengeScope(
        tenant_id=tenant_id, candidate_id=offer.candidate_id,
        principal_id=identity.identity_id, credential_id=credential_id,
        offer_id=offer_id, offer_revision=offer.revision,
        offer_fingerprint=offer.fingerprint, document_sha3_512=document_digest,
        decision=decision,
    )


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


def _required_source_text(source: Mapping[str, Any], field: str) -> str:
    """Return a required server-owned source string or fail closed."""
    value = source.get(field)
    if not isinstance(value, str) or not value.strip():
        raise HTTPException(status_code=503, detail="HR18_CANDIDATE_SOURCE_INVALID")
    return value


def _required_claim_text(claim: Mapping[str, Any], field: str) -> str:
    """Return a required identity-attestation string or fail closed."""
    value = claim.get(field)
    if not isinstance(value, str) or not value.strip():
        raise HTTPException(status_code=503, detail="HR18_CANDIDATE_IDENTITY_SOURCE_INVALID")
    return value


def _status_text(status: Any) -> str:
    """Normalize enum or string status values without assuming an enum type."""
    value = getattr(status, "value", status)
    if not isinstance(value, str) or not value:
        raise HTTPException(status_code=503, detail="HR18_CANDIDATE_OFFER_STATUS_INVALID")
    return value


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
    expected_subject = _required_source_text(source_record, "subject_binding_sha3_512")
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
        evidence_id=_required_source_text(source_record, "evidence_id"),
        evidence_version_id=_required_source_text(source_record, "evidence_version_id"),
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
            offer_fingerprint=offer.fingerprint, offer_state=_status_text(offer.status),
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
        issuer_signature_base64=_required_claim_text(claim_row, "signature_base64"),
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
            HiringLifecycleRegistryError, CandidateEvidenceRegistryError,
            CandidateSigningCredentialError, CandidateSigningChallengeError) as exc:
        raise HTTPException(status_code=403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="HR18_CANDIDATE_REVIEW_READ_UNAVAILABLE") from exc


def _accept_candidate_offer(
    *, db: Any, tenant_id: str, offer_id: str, identity: SovereignIdentity,
    body: CandidateOfferResponseRequest, idempotency_key: str,
    storage: VersionedKmsCandidateResponseCustody, now: datetime, session: Any,
) -> dict[str, Any]:
    """Run the existing candidate response orchestration with server-only sources."""
    _admit_review(
        db=db, tenant_id=tenant_id, offer_id=offer_id,
        identity=identity, token=body.invitation_token, now=now, session=session,
    )
    lifecycle = HiringLifecycleRegistry(
        db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION], db[EVENT_COLLECTION],
    )
    offer = lifecycle.get_offer(tenant_id=tenant_id, offer_id=offer_id, session=session)
    candidate = lifecycle.get_candidate(
        tenant_id=tenant_id, candidate_id=offer.candidate_id, session=session,
    )
    source_record = _source_record(
        db, tenant_id=tenant_id, offer_id=offer_id,
        candidate_id=offer.candidate_id, revision=offer.revision, session=session,
    )
    evidence = CandidateEvidenceRegistry(
        db[EVIDENCE_COLLECTION], db[EVIDENCE_EVENT_COLLECTION],
    ).get(
        tenant_id=tenant_id, candidate_id=offer.candidate_id,
        evidence_id=_required_source_text(source_record, "evidence_id"),
        evidence_version_id=_required_source_text(source_record, "evidence_version_id"), session=session,
    )
    if (
        evidence.evidence_kind is not CandidateEvidenceKind.SIGNED_OFFER
        or evidence.offer_id != offer_id
        or evidence.candidate_id != offer.candidate_id
        or evidence.content_digest_sha3_512 != source_record.get("signed_document_sha3_512")
        or source_record.get("offer_fingerprint") != offer.fingerprint
    ):
        raise HTTPException(status_code=403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED")
    enrollment = CandidatePortalSessionAdmission(db[CandidatePortalSessionAdmission.COLLECTION])
    enrolled = enrollment.authorize(
        identity=identity, tenant_id=tenant_id, candidate_id=offer.candidate_id,
        expected_subject_binding_sha3_512=_required_source_text(
            source_record, "subject_binding_sha3_512",
        ),
        now=now, session=session,
    )
    claim_row = db["hr_offer_candidate_identity_attestations"].find_one(
        {"tenant_id": tenant_id, "offer_id": offer_id,
         "candidate_id": offer.candidate_id, "offer_revision": offer.revision,
         "candidate_principal_id": identity.identity_id}, session=session,
    )
    issuer_trust = db["hr_offer_candidate_identity_issuer_trust"].find_one(
        {"tenant_id": tenant_id,
         "issuer_id": (claim_row or {}).get("claim", {}).get("issuer_id"),
         "trust_key_id": (claim_row or {}).get("claim", {}).get("trust_key_id"),
         "approval_status": "APPROVED"}, session=session,
    )
    if not isinstance(claim_row, Mapping) or not isinstance(claim_row.get("claim"), Mapping) or not isinstance(issuer_trust, Mapping):
        raise HTTPException(status_code=403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED")
    trusted_issuer = dict(issuer_trust)
    for field in ("approved_at", "valid_from", "valid_until"):
        value = trusted_issuer.get(field)
        if isinstance(value, BsonDateTime) and value.tzinfo is None:
            trusted_issuer[field] = value.replace(tzinfo=timezone.utc)
    source = VerifiedCandidateReviewSource(
        tenant_id=tenant_id, offer_id=offer_id, offer_revision=offer.revision,
        offer_fingerprint=offer.fingerprint, offer_state=_status_text(offer.status),
        candidate_id=offer.candidate_id,
        candidate_profile_reference=candidate.candidate_profile_reference,
        authenticated_candidate_principal_id=identity.identity_id,
        subject_binding_sha3_512=enrolled["subject_binding_sha3_512"],
        signed_document_sha3_512=evidence.content_digest_sha3_512,
        signed_document_custody_reference=source_record["signed_document_custody_reference"],
        signed_document_state="SIGNED_CUSTODY_VERIFIED",
    )
    raise CandidateP256ResponseError("HR18_P256_RESPONSE_ENVELOPE_REQUIRED")


def _accept_p256_candidate_offer(
    *, db: Any, tenant_id: str, offer_id: str, identity: SovereignIdentity,
    body: CandidateOfferResponseRequest, idempotency_key: str, now: datetime,
    session: Any, envelope: CandidateP256ResponseEnvelope,
    custody: Any,
) -> dict[str, Any]:
    """Invoke the canonical lifecycle after P-256 custody readback only."""
    admitted = _admit_review(
        db=db, tenant_id=tenant_id, offer_id=offer_id, identity=identity,
        token=body.invitation_token, now=now, session=session,
    )
    lifecycle = HiringLifecycleRegistry(
        db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION], db[EVENT_COLLECTION],
    )
    offer = lifecycle.get_offer(tenant_id=tenant_id, offer_id=offer_id, session=session)
    candidate = lifecycle.get_candidate(
        tenant_id=tenant_id, candidate_id=offer.candidate_id, session=session,
    )
    source_record = _source_record(
        db, tenant_id=tenant_id, offer_id=offer_id,
        candidate_id=offer.candidate_id, revision=offer.revision, session=session,
    )
    source = VerifiedCandidateReviewSource(
        tenant_id=tenant_id, offer_id=offer_id, offer_revision=offer.revision,
        offer_fingerprint=offer.fingerprint, offer_state=_status_text(offer.status),
        candidate_id=offer.candidate_id,
        candidate_profile_reference=candidate.candidate_profile_reference,
        authenticated_candidate_principal_id=identity.identity_id,
        subject_binding_sha3_512=_required_source_text(
            source_record, "subject_binding_sha3_512",
        ),
        signed_document_sha3_512=_required_source_text(source_record, "signed_document_sha3_512"),
        signed_document_custody_reference=_required_source_text(
            source_record, "signed_document_custody_reference",
        ),
        signed_document_state="SIGNED_CUSTODY_VERIFIED",
    )
    claim_row = db["hr_offer_candidate_identity_attestations"].find_one(
        {"tenant_id": tenant_id, "offer_id": offer_id,
         "candidate_id": offer.candidate_id, "offer_revision": offer.revision,
         "candidate_principal_id": identity.identity_id}, session=session,
    )
    issuer_trust = db["hr_offer_candidate_identity_issuer_trust"].find_one(
        {"tenant_id": tenant_id,
         "issuer_id": (claim_row or {}).get("claim", {}).get("issuer_id"),
         "trust_key_id": (claim_row or {}).get("claim", {}).get("trust_key_id"),
         "approval_status": "APPROVED"}, session=session,
    )
    if not isinstance(claim_row, Mapping) or not isinstance(claim_row.get("claim"), Mapping) or not isinstance(issuer_trust, Mapping):
        raise HTTPException(status_code=403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED")
    trusted_issuer = dict(issuer_trust)
    for field in ("approved_at", "valid_from", "valid_until"):
        value = trusted_issuer.get(field)
        if isinstance(value, BsonDateTime) and value.tzinfo is None:
            trusted_issuer[field] = value.replace(tzinfo=timezone.utc)
    changed = apply_verified_p256_candidate_response(
        registry=lifecycle,
        invitation_registry=OfferPortalInvitationRegistry(
            db[OfferPortalInvitationRegistry.COLLECTION],
        ),
        source=source, authenticated_session_principal_id=identity.identity_id,
        invitation_token=body.invitation_token,
        identity_attestation=claim_row["claim"],
        identity_signature_base64=_required_claim_text(claim_row, "signature_base64"),
        approved_identity_issuer_trust=trusted_issuer,
        envelope=envelope, custody=custody, idempotency_key=idempotency_key,
        now=now, session=session,
    )
    return {
        "tenant_id": tenant_id, "offer_id": changed.offer_id,
        "offer_revision": changed.revision, "status": _status_text(changed.status),
        "candidate_accepted": _status_text(changed.status) == "ACCEPTED",
        "employee_admitted": False, "iam_granted": False,
    }


def _consume_candidate_challenge(
    *, db: Any, tenant_id: str, offer_id: str, identity: SovereignIdentity,
    body: CandidateOfferResponseRequest, now: datetime, session: Any,
) -> dict[str, Any]:
    """Commit one-time P-256 consumption before any custody or offer mutation.

    This deliberately runs in a separate caller-owned transaction. If later
    S3/KMS custody fails, Mongo cannot roll the challenge back into a reusable
    state; a retry must reconcile the same idempotency/custody scope rather
    than submit a second signature.
    """
    _admit_review(
        db=db, tenant_id=tenant_id, offer_id=offer_id, identity=identity,
        token=body.invitation_token, now=now, session=session,
    )
    scope = _candidate_challenge_scope(
        db=db, tenant_id=tenant_id, offer_id=offer_id, identity=identity,
        decision=body.decision, session=session,
    )
    authority = _challenge_authority(db)
    authority.consume(
        scope=scope, challenge_id=body.challenge_id,
        payload_base64url=body.challenge_payload_base64url,
        signature_base64url=body.challenge_signature_base64url,
        consumed_at=now, session=session,
    )
    credential = CandidateP256SigningCredentialAuthority(
        proposals=db[SIGNING_CREDENTIAL_PROPOSALS],
        credentials=db[SIGNING_CREDENTIALS], events=db[SIGNING_CREDENTIAL_EVENTS],
    ).current(scope=CandidateSigningCredentialScope(
        scope.tenant_id, scope.candidate_id, scope.principal_id, scope.credential_id,
    ), session=session)
    return {"scope": scope, "credential": credential}


def _issue_candidate_challenge(
    *, db: Any, tenant_id: str, offer_id: str, identity: SovereignIdentity,
    body: CandidateOfferChallengeRequest, now: datetime, session: Any,
) -> dict[str, Any]:
    """Issue an exact candidate P-256 challenge after normal portal admission."""
    _admit_review(
        db=db, tenant_id=tenant_id, offer_id=offer_id, identity=identity,
        token=body.invitation_token, now=now, session=session,
    )
    scope = _candidate_challenge_scope(
        db=db, tenant_id=tenant_id, offer_id=offer_id, identity=identity,
        decision=body.decision, session=session,
    )
    issued = _challenge_authority(db).issue(scope=scope, issued_at=now, session=session)
    return {
        "challenge_id": issued["challenge_id"],
        "algorithm": issued["algorithm"],
        "payload_base64url": issued["payload_base64url"],
        "expires_at": issued["expires_at"],
        "offer_id": offer_id,
        "offer_revision": scope.offer_revision,
        "document_sha3_512": scope.document_sha3_512,
        "decision": scope.decision,
    }


@router.post("/offers/{offer_id}/response-challenge")
def issue_candidate_offer_challenge(
    offer_id: str,
    body: CandidateOfferChallengeRequest,
    tenant_id: str = Header(alias="X-Tenant-ID", min_length=1, max_length=180),
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, Any]:
    """Issue a short-lived P-256 challenge; this route never accepts an offer."""
    db, client = get_database(), get_client()
    if db is None or client is None:
        raise HTTPException(status_code=503, detail="HR18_CANDIDATE_PORTAL_DATABASE_UNAVAILABLE")
    try:
        with client.start_session() as session:
            return session.with_transaction(
                lambda tx: _issue_candidate_challenge(
                    db=db, tenant_id=tenant_id, offer_id=offer_id,
                    identity=identity, body=body,
                    now=datetime.now(timezone.utc), session=tx,
                ), read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except (CandidatePortalSessionError, OfferPortalInvitationError,
            CandidateOfferReviewError, CandidateIdentityAttestationError,
            HiringLifecycleRegistryError, CandidateEvidenceRegistryError,
            CandidateSigningCredentialError, CandidateSigningChallengeError) as exc:
        raise HTTPException(status_code=403, detail=getattr(exc, "code", "HR18_CANDIDATE_CHALLENGE_DENIED")) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="HR18_CANDIDATE_CHALLENGE_UNAVAILABLE") from exc


@router.post("/offers/{offer_id}/respond")
def respond_to_candidate_offer(
    offer_id: str, body: CandidateOfferResponseRequest,
    tenant_id: str = Header(alias="X-Tenant-ID", min_length=1, max_length=180),
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=16, max_length=160),
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, Any]:
    """Accept or decline only through server-held response custody and EOS transaction."""
    db, client = get_database(), get_client()
    bucket = os.getenv("WILSY_HR18_RESPONSE_S3_BUCKET", "").strip()
    kms_key_arn = os.getenv("WILSY_HR18_RESPONSE_KMS_KEY_ARN", "").strip()
    if db is None or client is None:
        raise HTTPException(status_code=503, detail="HR18_CANDIDATE_PORTAL_DATABASE_UNAVAILABLE")
    if not bucket or not kms_key_arn:
        raise HTTPException(status_code=503, detail="HR18_RESPONSE_CUSTODY_PROVIDER_NOT_CONFIGURED")
    try:
        storage = VersionedKmsCandidateResponseCustody(
            bucket=bucket, kms_key_arn=kms_key_arn,
        )
        now = datetime.now(timezone.utc)
        with client.start_session() as mongo_session:
            consumed = mongo_session.with_transaction(
                lambda tx: _consume_candidate_challenge(
                    db=db, tenant_id=tenant_id, offer_id=offer_id,
                    identity=identity, body=body, now=now, session=tx,
                ), read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
            envelope = CandidateP256ResponseEnvelope.verify_challenge(
                scope=consumed["scope"], credential=consumed["credential"],
                challenge_id=body.challenge_id,
                payload_base64url=body.challenge_payload_base64url,
                signature_base64url=body.challenge_signature_base64url,
                signed_at=now, verified_at=now,
            )
            adapter = CandidateP256ResponseCustodyAdapter(storage)
            try:
                custody = adapter.store_and_verify(envelope)
            except OfferCandidateResponseCustodyError:
                custody = adapter.reconcile_and_verify(envelope)
            return mongo_session.with_transaction(
                lambda tx: _accept_p256_candidate_offer(
                    db=db, tenant_id=tenant_id, offer_id=offer_id,
                    identity=identity, body=body, idempotency_key=idempotency_key,
                    now=now, session=tx, envelope=envelope, custody=custody,
                ), read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except (CandidatePortalSessionError, OfferPortalInvitationError,
            CandidateOfferReviewError, CandidateIdentityAttestationError,
            CandidateSigningCustodyError, CandidateResponseOrchestrationError,
            CandidateOfferResponseError, OfferCandidateResponseCustodyError,
            CandidateP256ResponseError,
            HiringLifecycleRegistryError, CandidateEvidenceRegistryError,
            CandidateSigningCredentialError, CandidateSigningChallengeError) as exc:
        code = getattr(exc, "code", "HR18_CANDIDATE_RESPONSE_NOT_ADMITTED")
        raise HTTPException(status_code=403, detail=code) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="HR18_CANDIDATE_RESPONSE_UNAVAILABLE") from exc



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
        evidence_id=_required_source_text(source, "evidence_id"),
        evidence_version_id=_required_source_text(source, "evidence_version_id"),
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
# VERSION: v1.6.1-CANDIDATE-P256-TYPE-SAFETY
# AUTHORITY BOUNDARY: EOS authenticates session and the existing orchestration records candidate response; no employee or IAM admission.
# TENANT POSTURE: All reads are exact tenant, candidate, principal, offer revision and signed document source.
# FAIL-CLOSED POSTURE: Missing source/issuer, wrong tenant/session, unsigned PDF or expired invitation denies metadata and never streams bytes.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
