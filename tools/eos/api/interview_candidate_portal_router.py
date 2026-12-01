"""TITLE: WILSY EOS authenticated candidate interview consent HTTP boundary.
VERSION: v1.0.0-HR19-ENROLLED-CANDIDATE-CONSENT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Admit only current independently enrolled candidate sessions to
    opt into or withdraw interview notices, with immutable EOS consent custody.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/interview_candidate_portal_router.py
COLLABORATION / OWNERSHIP: Canonical /hr/hiring router, candidate enrollment,
    protected applicant source and interview contact consent registry.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR19-ENROLLED-CANDIDATE-CONSENT adds candidate-only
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
from tools.eos.saas.hr.interview_contact_consent_registry import (
    InterviewContactConsentRegistry, InterviewConsentError,
    InterviewConsentConflict, COLLECTION as CONSENT_COLLECTION,
    EVENT_COLLECTION as CONSENT_EVENTS,
)

VERSION = "v1.0.0-HR19-ENROLLED-CANDIDATE-CONSENT"
router = APIRouter(prefix="/candidate-portal/interviews", tags=["Candidate Interview Consent"])


class ConsentCommand(BaseModel):
    """Explicit candidate preference; never accept browser actor/identity data."""

    model_config = ConfigDict(extra="forbid")
    consent: bool = Field(strict=True)
    expected_revision: int | None = Field(default=None, strict=True, ge=1)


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
    lifecycle.get_candidate(tenant_id=tenant, candidate_id=candidate_id, session=tx)
    enrollment = db[CandidatePortalSessionAdmission.COLLECTION].find_one({
        "tenant_id": tenant, "candidate_id": candidate_id,
        "principal_id": identity.identity_id, "role": "CANDIDATE",
        "state": "ACTIVE", "revoked_at": None,
    }, session=tx)
    if not isinstance(enrollment, dict):
        raise HTTPException(status_code=403, detail="INTERVIEW_CANDIDATE_NOT_ADMITTED")
    subject = enrollment.get("subject_binding_sha3_512")
    if (not isinstance(subject, str) or len(subject) != 128
        or any(c not in "0123456789abcdef" for c in subject)):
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


# ARTIFACT: tools/eos/api/interview_candidate_portal_router.py
# VERSION: v1.0.0-HR19-ENROLLED-CANDIDATE-CONSENT
# AUTHORITY BOUNDARY: Candidate-only identity-bound preference, no HR proxy.
# TENANT POSTURE: Exact authenticated candidate enrollment and source custody.
# FAIL-CLOSED POSTURE: Unenrolled sessions cannot invent contact consent.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
