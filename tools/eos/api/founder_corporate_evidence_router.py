"""TITLE: WILSY OS Founder Corporate Evidence Custody HTTP Authority
VERSION: v1.9.0-FOUNDER-SOURCE-DECLARATION
AUTHORITY: Python EOS current tenant authorization, Founder designation and private KMS/S3 custody.
EPITOME: Securely register a historical CIPC certificate or current CIPC disclosure for
         independent verification without granting directorship, employment or identity.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/founder_corporate_evidence_router.py
COLLABORATION / OWNERSHIP: EOS server; tenant IAM; institutional Founder designation;
         Mongo majority transactional evidence ledger; dedicated private S3 bucket.
CERTIFICATION / UPDATE DATE: 2026-11-29
CHANGELOG: v1.9.0-FOUNDER-SOURCE-DECLARATION introduces attributable source-backed solo Founder declaration in a majority transaction without independent CIPC claims.
HISTORICAL CHANGELOG: v1.8.0-ISOLATED-CIPC-STORAGE-IDENTITY supports an opt-in, exact-ARN-verified distinct AWS profile for KMS/S3 corporate evidence custody without changing Global Principal MFA credentials.\nHISTORICAL CHANGELOG: v1.7.0 supported CoR14.1A in KMS private custody, pinned the original PDF by digest and distinguished documented initial appointment from unverified current standing.
HISTORICAL CHANGELOG: v1.6.0-CIPC-DIRECTOR-VERIFICATION-READINESS reconciles stored CoR14.3, current disclosure and CIPC enquiry observation into a privacy-preserving official-verification next-step state without manufacturing directorship or identity.\nHISTORICAL CHANGELOG: v1.5.1-CIPC-ENTERPRISE-ENQUIRY-AUDIT commits immutable image custody event in same Mongo transaction as status change.
HISTORICAL CHANGELOG: v1.5.0-CIPC-ENTERPRISE-ENQUIRY-CUSTODY adds independently pending screenshot custody for current CIPC enterprise enquiry, without self-verification.\nHISTORICAL CHANGELOG: v1.4.0-EXISTING-COR143-TRUSTED-SOURCE-IMPORT adds a Founder-authenticated, fingerprint-pinned import of the already supplied official 2024 CIPC CoR14.3 repository source through the existing S3 KMS custody route, without a new file selection, private material exposure or any current director verification.
HISTORICAL CHANGELOG: v1.3.0-OWNER-CORPORATE-ACCESS-INSPECTION adds an authenticated, exact-tenant, read-only Owner self-diagnostic of active TENANT_OWNER assignment and current corporate-evidence authorization decisions; never creates IAM, grants or corporate verification.
CHANGELOG: v1.2.1-INDEPENDENT-CIPC-REVIEW-QUEUE exposes a bounded, redacted independently authorized current-disclosure review queue while rejecting the Founder's own principal across capacity switches.
CHANGELOG: v1.2.0-INDEPENDENT-CIPC-DISCLOSURE-REVIEW adds independently authorized, maker-checker-separated, time-bounded CIPC disclosure review with immutable event evidence; review is not yet current identity proof or employment admission.
CHANGELOG: v1.1.0-CIPC-KMS-EXACT-BYTE-READBACK independently reads back the exact private S3 object, verifies KMS identity, metadata, length and SHA-512 bytes before committing custodied truth; failed readback remains an incomplete intent.
CHANGELOG: v1.0.1-CIPC-MULTIPART-FORM-CONTRACT accepts the declared document kind and date as bounded multipart fields alongside the private PDF upload, enabling exact authenticated browser commands without query-string exposure.
CHANGELOG: v1.0.0-CORPORATE-CIPC-KMS-CUSTODY adds exact-principal Founder-only bounded PDF
         upload, idempotent KMS object custody, durable PENDING_VERIFICATION evidence
         ledger and redacted authenticated readback, with no corporate attestation.
COMPLIANCE: POPIA section 19; GDPR Article 32; Companies Act 71/2008 section 75.
SECURITY / PRIVACY POSTURE: Never logs, echoes, parses, indexes or stores raw ID numbers,
         private addresses or PDF bytes in Mongo; S3 objects use SSE-KMS and no public ACL.
TENANT BOUNDARY: WILSYTENANT-4CD2FZ4O only, with immutable identity/tenant-scoped queries.
AUTHORITY BOUNDARY: Exact selected tenant_owner, separately assigned corporate evidence
         read/upload IAM, unique active Founder designation; documents are unverified evidence.
FINANCIAL AUTHORITY BOUNDARY: No remuneration approval, offer, payroll or financial execution.
FAIL-CLOSED POSTURE: Unknown provider config, bad PDF, ambiguous Founder, incomplete or
         contradictory custody, replay conflicts and unavailable database are rejected.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from io import BytesIO
from pathlib import Path
import hashlib
import os
import re
from typing import Any, Literal
from uuid import uuid4

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, UploadFile
from starlette.datastructures import Headers
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import DuplicateKeyError
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization, TenantAuthorizationContext,
)
from tools.eos.auth.authentication import get_principal_authority_repository
from tools.eos.auth.tenant_access import get_tenant_membership_repository
from tools.eos.auth.tenant_authorization import authorize_tenant_operation
from tools.eos.auth.tenant_authorization import TenantAuthorizationReason
from tools.eos.auth.roles import ROLE_PERMISSIONS_MAP
from tools.eos.auth.role_assignment import RoleAssignmentStatus
from tools.eos.auth.role_assignment_repository import RoleAssignmentNotFoundError, RoleAssignmentRepositoryError
from tools.eos.api.tenant_authorization_http import get_role_assignment_repository

from tools.eos.kernel.db import get_client, get_database

TENANT = "WILSYTENANT-4CD2FZ4O"
COLLECTION = "founder_corporate_evidence"
EVENTS = "founder_corporate_evidence_events"
MAX_PDF_BYTES = 8 * 1024 * 1024
_ALLOWED_KINDS = ("CIPC_COR14_3", "CIPC_COR14_1A", "CIPC_CURRENT_DISCLOSURE")
# Exact original CIPC CoR14.1A obtained from the user's Gmail registration
# package (30 October 2024), reviewed outside Git. Retain fingerprint only,
# never PDF bytes or an initial director's identity number.
_ORIGINAL_COR141A_SHA512 = (
    "16d1f78d78525c851e21bf616fe33d2ce7ee9269a820a4584afab63f486"
    "c362eaf330b053e18a14496caa5d892661762055897a8ab5192b2b19703bedc960c40"
)
_ORIGINAL_COR141A_ISSUE_DATE = date(2024, 10, 30)
_ORIGINAL_COR141A_APPOINTMENT_DATE = date(2024, 10, 2)
router = APIRouter(prefix="/api/hr/founder/corporate-evidence", tags=["Founder corporate evidence"])
_READ = RequireTenantAuthorization(
    "hr:corporate_evidence:read", "hr_corporate_evidence_read",
    platform_employer_permission_id="platform_employer:corporate_evidence:read",
    platform_employer_operation="platform_employer_corporate_evidence_read",
)
_WRITE = RequireTenantAuthorization(
    "hr:corporate_evidence:upload", "hr_corporate_evidence_upload",
    platform_employer_permission_id="platform_employer:corporate_evidence:upload",
    platform_employer_operation="platform_employer_corporate_evidence_upload",
)
_REVIEW = RequireTenantAuthorization(
    "hr:corporate_evidence:review", "hr_corporate_evidence_review",
    platform_employer_permission_id="platform_employer:corporate_evidence:review",
    platform_employer_operation="platform_employer_corporate_evidence_review",
)

_OWNER_INSPECT = RequireTenantAuthorization(
    "hr:headcount_requisition:read", "hr_headcount_requisition_read",
    platform_employer_permission_id="platform_employer:headcount_requisition:read",
    platform_employer_operation="platform_employer_headcount_requisition_read",
)

class IndependentDisclosureReview(BaseModel):
    """Reviewer attests external CIPC disclosure inspection, never employee admission.

    The source is the contemporaneous official CIPC disclosure; the applicant's
    own uploaded document is evidence custody, not an independent identity proof.
    """
    model_config = ConfigDict(extra="forbid")
    official_disclosure_reference: str = Field(
        min_length=12, max_length=180,
        pattern=r"^[A-Za-z0-9][A-Za-z0-9/._:-]{11,179}$",
    )
    company_registration_number: str = Field(
        pattern=r"^2024/617944/07$",
    )
    observed_current_director: bool
    review_reason: str = Field(min_length=50, max_length=2000)
    verified_issuer_channel: Literal["CIPC_OFFICIAL_DISCLOSURE_PORTAL"]
    expected_record_status: Literal["CUSTODIED_PENDING_VERIFICATION"]


class FounderDirectorDeclaration(BaseModel):
    """Bounded personal declaration from an authenticated Founder holding recent CIPC evidence."""
    model_config = ConfigDict(extra="forbid")
    observed_current_director: bool
    acknowledged_personal_declaration: bool
    statement: str = Field(min_length=50, max_length=2000)
    expected_record_status: Literal["CUSTODIED_PENDING_VERIFICATION"]


class CorporateEvidencePublic(BaseModel):
    """Redacted, own-principal evidence receipt; not current CIPC verification."""

    model_config = ConfigDict(extra="forbid")
    evidence_id: str
    document_kind: Literal["CIPC_COR14_3", "CIPC_COR14_1A", "CIPC_CURRENT_DISCLOSURE"]
    claimed_document_date: date
    status: Literal["UPLOAD_PENDING", "CUSTODIED_PENDING_VERIFICATION", "INDEPENDENT_REVIEW_RECORDED"]
    registered_at: datetime
    linked_to_existing_principal: bool = True
    current_director_verified: bool = False
    independent_review_recorded: bool = False
    founder_declaration_recorded: bool = False
    founder_declaration_at: datetime | None = None
    original_director_appointment_documented: bool = False


def _source():
    """Return majority-read/write collections; never operate on an unverified database."""
    db, client = get_database(), get_client()
    if db is None or client is None:
        raise HTTPException(503, "CORPORATE_EVIDENCE_SOURCE_UNAVAILABLE")
    def collection(name: str):
        return db.get_collection(
            name, read_concern=ReadConcern("majority"),
            write_concern=WriteConcern(w="majority", j=True),
        )
    return client, collection(COLLECTION), collection(EVENTS), collection("institutional_principal_designations")


def _transaction(client: Any, callback):
    """Commit one majority Mongo transaction; never claim partial corporate verification."""
    try:
        with client.start_session() as session:
            return session.with_transaction(
                callback, read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except DuplicateKeyError as exc:
        raise HTTPException(409, "CORPORATE_EVIDENCE_CONCURRENT_CONFLICT") from exc
    except Exception as exc:
        raise HTTPException(503, "CORPORATE_EVIDENCE_TRANSACTION_UNAVAILABLE") from exc


def _founder(context: TenantAuthorizationContext, founders: Any, session: Any) -> str:
    """Verify exactly one active canonical Founder without creating IAM or a principal."""
    if context.tenant_id != TENANT or getattr(context.decision, "business_role", None) != "tenant_owner":
        raise HTTPException(403, "CORPORATE_FOUNDER_OWNER_REQUIRED")
    identity = getattr(context.identity, "identity_id", None)
    if not isinstance(identity, str) or not identity:
        raise HTTPException(403, "CORPORATE_FOUNDER_IDENTITY_UNAVAILABLE")
    records = list(founders.find(
        {"tenant_id": TENANT, "designation": "Founder"},
        {"_id": 0, "principal_id": 1, "state": 1, "business_role": 1, "grants_permissions": 1},
        session=session,
    ).limit(2))
    if len(records) != 1 or not (
        records[0].get("principal_id") == identity
        and records[0].get("state") == "ACTIVE"
        and records[0].get("business_role") == "tenant_owner"
        and records[0].get("grants_permissions") is False
    ):
        raise HTTPException(403, "CORPORATE_FOUNDER_DESIGNATION_REQUIRED")
    return identity


def _public(row: dict[str, Any]) -> dict[str, Any]:
    """Project only safe audit metadata, never object identifiers or certificate PII."""
    return CorporateEvidencePublic(
        evidence_id=row["evidence_id"],
        document_kind=row["document_kind"],
        claimed_document_date=row["claimed_document_date"],
        status=row["status"],
        registered_at=row["registered_at"],
        independent_review_recorded=row["status"]=="INDEPENDENT_REVIEW_RECORDED",
        founder_declaration_recorded=bool(row.get("founder_declaration_fingerprint")),
        founder_declaration_at=row.get("founder_declaration_at"),
        original_director_appointment_documented=(
            row.get("document_kind") == "CIPC_COR14_1A"
            and row.get("sha512") == _ORIGINAL_COR141A_SHA512
            and row.get("claimed_document_date") == _ORIGINAL_COR141A_ISSUE_DATE.isoformat()
            and row.get("status") in ("CUSTODIED_PENDING_VERIFICATION", "INDEPENDENT_REVIEW_RECORDED")
        ),
    ).model_dump(mode="json")


def _s3():
    """Construct only private KMS-backed custody with explicitly configured resources."""
    bucket = os.getenv("WILSY_FOUNDER_CIPC_EVIDENCE_BUCKET", "").strip()
    key_id = os.getenv("WILSY_FOUNDER_CIPC_EVIDENCE_KMS_KEY_ARN", "").strip()
    region = os.getenv("AWS_REGION", "af-south-1").strip()
    if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{2,62}", bucket) or not re.fullmatch(
        r"arn:aws:kms:[a-z0-9-]+:\d{12}:key/[A-Za-z0-9-]{12,}", key_id
    ) or region != "af-south-1":
        raise HTTPException(503, "CORPORATE_EVIDENCE_KMS_CUSTODY_UNCONFIGURED")
    # A named corporate-evidence credential profile is isolated from the MFA
    # AWS_PROFILE used by the local EOS launcher. Never export assumed credentials.
    # The expected ARN must be the exact IAM role, not a session or user ARN.
    evidence_profile = os.getenv("WILSY_FOUNDER_CIPC_EVIDENCE_AWS_PROFILE", "").strip()
    expected_role = os.getenv("WILSY_FOUNDER_CIPC_EVIDENCE_ROLE_ARN", "").strip()
    if bool(evidence_profile) != bool(expected_role):
        raise HTTPException(503, "CORPORATE_EVIDENCE_STORAGE_IDENTITY_UNCONFIGURED")
    if evidence_profile:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{1,63}", evidence_profile) or not re.fullmatch(
            r"arn:aws:iam::121014832643:role/[A-Za-z0-9+=,.@_/-]+", expected_role
        ):
            raise HTTPException(503, "CORPORATE_EVIDENCE_STORAGE_IDENTITY_INVALID")
        try:
            evidence_session = boto3.Session(profile_name=evidence_profile, region_name=region)
            identity = evidence_session.client("sts").get_caller_identity()
            caller = str(identity.get("Arn", ""))
            role_name = expected_role.split(":role/", 1)[1]
            expected_session_prefix = f"arn:aws:sts::121014832643:assumed-role/{role_name}/"
            if identity.get("Account") != "121014832643" or not caller.startswith(expected_session_prefix):
                raise HTTPException(503, "CORPORATE_EVIDENCE_STORAGE_IDENTITY_MISMATCH")
            return evidence_session.client("s3"), bucket, key_id
        except (BotoCoreError, ClientError, OSError) as exc:
            raise HTTPException(503, "CORPORATE_EVIDENCE_STORAGE_IDENTITY_UNAVAILABLE") from exc
    return boto3.client("s3", region_name=region), bucket, key_id


def _indexes(records: Any, events: Any):
    """Ensure replay and immutable-event uniqueness within tenant scope."""
    records.create_index([("tenant_id", 1), ("principal_id", 1), ("idempotency_digest", 1)], unique=True)
    records.create_index([("tenant_id", 1), ("evidence_id", 1)], unique=True)
    events.create_index([("tenant_id", 1), ("evidence_id", 1), ("event_type", 1)], unique=True)


@router.get("/access-inspection")
def inspect_own_corporate_evidence_authority(
    context: TenantAuthorizationContext = Depends(_OWNER_INSPECT),
    principal_repository: Any = Depends(get_principal_authority_repository),
    membership_repository: Any = Depends(get_tenant_membership_repository),
    role_repository: Any = Depends(get_role_assignment_repository),
) -> dict[str, Any]:
    """Read-only self-diagnostic after a separate exact-tenant Owner admission.

    This route grants no permissions, never returns another user's assignments
    and cannot infer company-director status or expose CIPC document content.
    """
    identity = context.identity
    if (context.tenant_id != TENANT
        or getattr(context.decision, "business_role", None) != "tenant_owner"
        or getattr(identity, "principal_scope", None) != "GLOBAL"
        or tuple(getattr(identity, "roles", ())) != ("tenant_owner",)
        or not getattr(identity, "identity_id", None)):
        raise HTTPException(403, "CORPORATE_ACCESS_INSPECTION_OWNER_REQUIRED")
    principal_id = identity.identity_id
    try:
        assignment = role_repository.resolve(principal_id, TENANT, "TENANT_OWNER")
        assignment_status = (
            "ACTIVE" if assignment.status is RoleAssignmentStatus.ACTIVE else "REVOKED"
        )
        assignment_revision = assignment.revision
    except RoleAssignmentNotFoundError:
        assignment_status, assignment_revision = "NOT_ASSIGNED", None
    except RoleAssignmentRepositoryError as exc:
        raise HTTPException(503, "CORPORATE_ACCESS_ROLE_SOURCE_UNAVAILABLE") from exc
    pairs = (
        ("platform_employer:corporate_evidence:read", "platform_employer_corporate_evidence_read"),
        ("platform_employer:corporate_evidence:upload", "platform_employer_corporate_evidence_upload"),
    )
    decisions = []
    for permission, operation in pairs:
        try:
            decision = authorize_tenant_operation(
                principal_id=principal_id,
                tenant_id=TENANT,
                permission_id=permission,
                operation=operation,
                principal_repository=principal_repository,
                membership_repository=membership_repository,
                business_role_repository=role_repository,
                role_assignment_repository=role_repository,
                selected_business_role="tenant_owner",
            )
        except Exception as exc:
            raise HTTPException(503, "CORPORATE_ACCESS_EVALUATION_UNAVAILABLE") from exc
        if decision.reason in (
            TenantAuthorizationReason.PRINCIPAL_AUTHORITY_UNAVAILABLE,
            TenantAuthorizationReason.MEMBERSHIP_AUTHORITY_UNAVAILABLE,
            TenantAuthorizationReason.TENANT_BUSINESS_ROLE_AUTHORITY_UNAVAILABLE,
            TenantAuthorizationReason.ROLE_ASSIGNMENT_AUTHORITY_UNAVAILABLE,
            TenantAuthorizationReason.WORKFORCE_AUTHORITY_UNAVAILABLE,
        ):
            raise HTTPException(503, "CORPORATE_ACCESS_EVALUATION_UNAVAILABLE")
        decisions.append({
            "permission_id": permission,
            "allowed": decision.authorized is True,
            "reason_code": decision.reason.value,
        })
    return {
        "schema": "WILSY-FOUNDER-SELF-ACCESS-INSPECTION/V1",
        "tenant_id": TENANT,
        "selected_capacity": "tenant_owner",
        "authorization_role": "TENANT_OWNER",
        "assignment_status": assignment_status,
        "assignment_revision": assignment_revision,
        "policy_declares_corporate_read": "platform_employer:corporate_evidence:read" in ROLE_PERMISSIONS_MAP["TENANT_OWNER"],
        "permissions": decisions,
        "read_only": True,
        "current_director_verified": False,
        "grants_permissions": False,
    }


@router.get("")
def read_corporate_evidence(context: TenantAuthorizationContext = Depends(_READ)) -> dict[str, Any]:
    """Read own redacted custody receipts, never infer contemporary director standing."""
    client, records, _, founders = _source()
    def read(session):
        actor = _founder(context, founders, session)
        entries = list(records.find(
            {"tenant_id": TENANT, "principal_id": actor},
            {"_id": 0}, session=session,
        ).sort([("registered_at", -1), ("evidence_id", 1)]).limit(51))
        if len(entries)>50:
            raise HTTPException(503, "CORPORATE_EVIDENCE_PAGE_LIMIT_EXCEEDED")
        return entries
    entries = _transaction(client, read)
    return {"schema": "WILSY-FOUNDER-CORPORATE-EVIDENCE/V1",
            "tenant_id": TENANT, "source": "EOS_PRIVATE_CORPORATE_EVIDENCE",
            "current_director_verified": False, "items": [_public(row) for row in entries]}


@router.get("/director-verification-readiness")
def read_director_verification_readiness(
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, Any]:
    """Reconcile protected CIPC sources without inventing official director confirmation.

    Registration, current disclosure custody, independent document review and
    the self-supplied CIPC enquiry screenshot are separate states. This view is
    diagnostic: none is an independently identity-bound government assertion.
    """
    client, records, _, founders = _source()
    db = get_database()
    if db is None:
        raise HTTPException(503, "CORPORATE_EVIDENCE_SOURCE_UNAVAILABLE")
    observations = db.get_collection(
        ENQUIRY_COLLECTION, read_concern=ReadConcern("majority"),
        write_concern=WriteConcern(w="majority", j=True),
    )
    def reconcile(session):
        actor = _founder(context, founders, session)
        rows = list(records.find(
            {"tenant_id": TENANT, "principal_id": actor},
            {"_id": 0}, session=session,
        ).sort([("registered_at", -1), ("evidence_id", 1)]).limit(51))
        images = list(observations.find(
            {"tenant_id": TENANT, "principal_id": actor},
            {"_id": 0}, session=session,
        ).sort([("registered_at", -1), ("evidence_id", 1)]).limit(51))
        if len(rows) > 50 or len(images) > 50:
            raise HTTPException(503, "CORPORATE_EVIDENCE_PAGE_LIMIT_EXCEEDED")
        return rows, images

    rows, images = _transaction(client, reconcile)
    current = next((row for row in rows if row.get("document_kind") == "CIPC_CURRENT_DISCLOSURE"
                    and row.get("status") == "INDEPENDENT_REVIEW_RECORDED"), None)
    founder_declared = next((row for row in rows
        if row.get("document_kind") == "CIPC_CURRENT_DISCLOSURE"
        and row.get("status") == "CUSTODIED_PENDING_VERIFICATION"
        and row.get("founder_declaration_fingerprint")), None)
    held = next((row for row in rows if row.get("document_kind") == "CIPC_CURRENT_DISCLOSURE"
                 and row.get("status") == "CUSTODIED_PENDING_VERIFICATION"), None)
    certificate = next((row for row in rows if row.get("document_kind") == "CIPC_COR14_3"
                        and row.get("status") in
                        ("CUSTODIED_PENDING_VERIFICATION", "INDEPENDENT_REVIEW_RECORDED")), None)
    initial_appointment = next((
        row for row in rows
        if row.get("document_kind") == "CIPC_COR14_1A"
        and row.get("sha512") == _ORIGINAL_COR141A_SHA512
        and row.get("claimed_document_date") == _ORIGINAL_COR141A_ISSUE_DATE.isoformat()
        and row.get("status") in ("CUSTODIED_PENDING_VERIFICATION", "INDEPENDENT_REVIEW_RECORDED")
    ), None)
    observation = next((row for row in images if row.get("status") ==
                        "CUSTODIED_PENDING_INDEPENDENT_VERIFICATION"), None)
    if current:
        state, step = ("DOCUMENTARY_REVIEW_RECORDED_IDENTITY_UNVERIFIED",
                       "INDEPENDENT_IDENTITY_BINDING_REQUIRED")
    elif founder_declared:
        state, step = ("FOUNDER_DIRECTOR_DECLARATION_RECORDED",
                       "FOUNDER_DECLARATION_RECORDED_NO_INDEPENDENT_CIPC_CONFIRMATION")
    elif held:
        state, step = ("CURRENT_DISCLOSURE_AWAITING_INDEPENDENT_REVIEW",
                       "INDEPENDENT_OFFICIAL_CIPC_REVIEW_REQUIRED")
    elif observation:
        state, step = ("CIPC_ENQUIRY_HELD_NOT_INDEPENDENTLY_VERIFIED",
                       "OFFICIAL_CURRENT_DISCLOSURE_REQUIRED")
    elif initial_appointment:
        state, step = ("INITIAL_DIRECTOR_APPOINTMENT_DOCUMENTED",
                       "CURRENT_DIRECTOR_STANDING_CONFIRMATION_REQUIRED")
    elif certificate:
        state, step = ("REGISTRATION_CERTIFICATE_HELD",
                       "OFFICIAL_CURRENT_DISCLOSURE_REQUIRED")
    else:
        state, step = ("NO_VERIFIED_CIPC_CUSTODY", "REGISTER_OFFICIAL_CIPC_EVIDENCE")
    return {
        "schema": "WILSY-FOUNDER-DIRECTOR-VERIFICATION-READINESS/V1",
        "tenant_id": TENANT,
        "status": state, "next_step": step,
        "certificate_evidence_id": certificate.get("evidence_id") if certificate else None,
        "initial_director_appointment_documented": bool(initial_appointment),
        "initial_director_appointment_date": (
            _ORIGINAL_COR141A_APPOINTMENT_DATE.isoformat() if initial_appointment else None
        ),
        "initial_director_appointment_evidence_id": (
            initial_appointment.get("evidence_id") if initial_appointment else None
        ),
        "current_disclosure_evidence_id": (current or founder_declared or held or {}).get("evidence_id"),
        "founder_declaration_recorded": bool(founder_declared),
        "enquiry_observation_evidence_id": observation.get("evidence_id") if observation else None,
        "current_director_verified": False,
        "independent_identity_bound": False,
        "employee_admitted": False,
        "grants_permissions": False,
    }


@router.post("", status_code=201)
async def register_corporate_evidence(
    document_kind: Literal["CIPC_COR14_3", "CIPC_COR14_1A", "CIPC_CURRENT_DISCLOSURE"] = Form(...),
    claimed_document_date: date = Form(...),
    file: UploadFile = File(...),
    idempotency_key: str = Header(..., alias="Idempotency-Key", min_length=16, max_length=120),
    context: TenantAuthorizationContext = Depends(_WRITE),
) -> dict[str, Any]:
    """Custody only a bounded PDF, with idempotent durable source receipt and no verification."""
    if not idempotency_key.strip() or len(idempotency_key.strip())<16:
        raise HTTPException(422, "CORPORATE_EVIDENCE_IDEMPOTENCY_KEY_INVALID")
    if claimed_document_date > datetime.now(timezone.utc).date():
        raise HTTPException(422, "CORPORATE_EVIDENCE_DATE_IN_FUTURE")
    if file.content_type != "application/pdf":
        raise HTTPException(422, "CORPORATE_EVIDENCE_PDF_REQUIRED")
    pdf = await file.read(MAX_PDF_BYTES+1)
    await file.close()
    if len(pdf)<100 or len(pdf)>MAX_PDF_BYTES or not pdf.startswith(b"%PDF-") or b"%%EOF" not in pdf[-2048:]:
        raise HTTPException(422, "CORPORATE_EVIDENCE_PDF_INVALID")
    # The PDF remains opaque, private and never parsed into unverified identity fields.
    digest = hashlib.sha512(pdf).hexdigest()
    replay = hashlib.sha512(f"{TENANT}|{idempotency_key.strip()}".encode()).hexdigest()
    client, records, events, founders = _source()
    try:
        _indexes(records, events)
    except Exception as exc:
        raise HTTPException(503, "CORPORATE_EVIDENCE_INDEX_UNAVAILABLE") from exc
    now = datetime.now(timezone.utc)
    def begin(session):
        actor = _founder(context, founders, session)
        existing = records.find_one(
            {"tenant_id": TENANT, "principal_id": actor, "idempotency_digest": replay},
            session=session,
        )
        if existing:
            if existing["sha512"]!=digest or existing["document_kind"]!=document_kind or (
                existing["claimed_document_date"]!=claimed_document_date.isoformat()
            ):
                raise HTTPException(409, "CORPORATE_EVIDENCE_REPLAY_CONFLICT")
            return existing
        evidence_id = "CEV-"+uuid4().hex.upper()
        row = {
            "tenant_id": TENANT, "principal_id": actor,
            "evidence_id": evidence_id, "idempotency_digest": replay,
            "document_kind": document_kind, "claimed_document_date": claimed_document_date.isoformat(),
            "sha512": digest, "status": "UPLOAD_PENDING",
            "object_key": f"corporate-evidence/{TENANT}/{evidence_id}.pdf",
            "registered_at": now,
        }
        records.insert_one(row, session=session)
        return row
    row = _transaction(client, begin)
    if row["status"]=="CUSTODIED_PENDING_VERIFICATION":
        return {"schema": "WILSY-FOUNDER-CORPORATE-EVIDENCE/V1",
                "tenant_id": TENANT, "source": "EOS_PRIVATE_CORPORATE_EVIDENCE",
                "record": _public(row), "replayed": True}
    if row["status"]!="UPLOAD_PENDING":
        raise HTTPException(409, "CORPORATE_EVIDENCE_STATE_CONFLICT")
    storage, bucket, key_id = _s3()
    try:
        storage.put_object(
            Bucket=bucket, Key=row["object_key"], Body=pdf,
            ContentType="application/pdf",
            ServerSideEncryption="aws:kms", SSEKMSKeyId=key_id,
            Metadata={"sha512": digest, "evidence-id": row["evidence_id"]},
        )
        # A write acknowledgement is not proof of durable encrypted bytes.
        # Read back the exact private object with the same KMS authority and
        # compare its content, metadata, encryption and length before majority
        # Mongo state can advance to CUSTODIED_PENDING_VERIFICATION.
        verified = storage.get_object(Bucket=bucket, Key=row["object_key"])
        body = verified.get("Body")
        try:
            returned = body.read(MAX_PDF_BYTES + 1) if body is not None else b""
        finally:
            if body is not None:
                body.close()
        if (
            verified.get("ServerSideEncryption") != "aws:kms"
            or verified.get("SSEKMSKeyId") != key_id
            or verified.get("ContentLength") != len(pdf)
            or verified.get("ContentType") != "application/pdf"
            or verified.get("Metadata", {}).get("sha512") != digest
            or verified.get("Metadata", {}).get("evidence-id") != row["evidence_id"]
            or len(returned) != len(pdf)
            or hashlib.sha512(returned).hexdigest() != digest
        ):
            raise HTTPException(503, "CORPORATE_EVIDENCE_PROVIDER_READBACK_INVALID")
    except (BotoCoreError, ClientError, OSError) as exc:
        raise HTTPException(503, "CORPORATE_EVIDENCE_PRIVATE_STORAGE_UNAVAILABLE") from exc
    finally:
        del pdf
    def commit(session):
        actor = _founder(context, founders, session)
        current = records.find_one(
            {"tenant_id": TENANT, "principal_id": actor, "evidence_id": row["evidence_id"]},
            session=session,
        )
        if current is None or current["sha512"]!=digest:
            raise HTTPException(409, "CORPORATE_EVIDENCE_CUSTODY_CONFLICT")
        if current["status"]=="CUSTODIED_PENDING_VERIFICATION":
            return current, True
        result = records.update_one(
            {"tenant_id": TENANT, "principal_id": actor, "evidence_id": row["evidence_id"],
             "status": "UPLOAD_PENDING", "sha512": digest},
            {"$set": {"status": "CUSTODIED_PENDING_VERIFICATION"}},
            session=session,
        )
        if result.modified_count!=1:
            raise HTTPException(409, "CORPORATE_EVIDENCE_REVISION_CONFLICT")
        events.insert_one({
            "tenant_id": TENANT, "evidence_id": row["evidence_id"],
            "event_type": "CUSTODIED_PENDING_VERIFICATION",
            "principal_id": actor, "sha512": digest, "at": now,
        }, session=session)
        return {**current, "status": "CUSTODIED_PENDING_VERIFICATION"}, False
    saved, replayed = _transaction(client, commit)
    return {"schema": "WILSY-FOUNDER-CORPORATE-EVIDENCE/V1",
            "tenant_id": TENANT, "source": "EOS_PRIVATE_CORPORATE_EVIDENCE",
            "record": _public(saved), "replayed": replayed}


_EXISTING_COR143_RELATIVE_PATH = Path("docs/verification/COR14.3.pdf")
# User's pre-existing repository source was separately fingerprinted on 14 Nov.
# This digest pins the historical *repository* PDF. The other Library copy
# ('Wilsy_Reg.pdf') is a separate valid original with a different digest.
_EXISTING_COR143_SHA256 = "100116d88fa4f3a57234af553b9bc757815d69401890350bdc3c46ee24a8635d"
_EXISTING_COR143_ISSUED = date(2024, 10, 2)


def _existing_cor143_bytes(path: Path) -> bytes:
    """Read only the existing fingerprint-pinned CIPC source, never arbitrary paths.

    No caller may select a path, digest, date or alternate corporate document.
    An absent, symlinked or modified source fails before evidence registration.
    """
    try:
        if path.is_symlink() or not path.is_file():
            raise HTTPException(409, "FOUNDER_CIPC_VERIFIED_LOCAL_SOURCE_MISSING")
        with path.open("rb") as handle:
            data = handle.read(MAX_PDF_BYTES + 1)
    except HTTPException:
        raise
    except OSError as error:
        raise HTTPException(503, "FOUNDER_CIPC_EXISTING_SOURCE_UNAVAILABLE") from error
    if (
        not (100 <= len(data) <= MAX_PDF_BYTES)
        or not data.startswith(b"%PDF-")
        or b"%%EOF" not in data[-2048:]
        or hashlib.sha256(data).hexdigest() != _EXISTING_COR143_SHA256
    ):
        raise HTTPException(409, "FOUNDER_CIPC_EXISTING_SOURCE_FINGERPRINT_MISMATCH")
    return data


@router.post("/import-existing-cor14-3", status_code=201)
async def import_existing_cor143(
    context: TenantAuthorizationContext = Depends(_WRITE),
) -> dict[str, Any]:
    """Use existing official 2024 CIPC PDF without asking Founder to select it.

    The current exact-scope authenticated TENANT_OWNER must authorize this
    *explicit POST*. The existing protected upload path still enforces
    encrypted S3/KMS custody, byte-for-byte readback, Mongo transaction,
    idempotency, active Founder designation and principal isolation.
    This documents historical CoR14.3 only, never current directorship.
    """
    local_source = (
        Path(__file__).resolve().parents[3] / _EXISTING_COR143_RELATIVE_PATH
    )
    data = _existing_cor143_bytes(local_source)
    upload = UploadFile(
        file=BytesIO(data),
        filename="COR14.3.pdf",
        headers=Headers({"content-type": "application/pdf"}),
    )
    return await register_corporate_evidence(
        document_kind="CIPC_COR14_3",
        claimed_document_date=_EXISTING_COR143_ISSUED,
        file=upload,
        idempotency_key="wilsy-founder-existing-cor143-20241002-" + _EXISTING_COR143_SHA256[:24],
        context=context,
    )


@router.get("/review-queue")
def list_independent_disclosure_reviews(
    context: TenantAuthorizationContext = Depends(_REVIEW),
) -> dict[str, Any]:
    """Bounded current-disclosure work for a separately authorized checker only.

    No PDF, director identity number, original filename, S3 object key or
    principal ID is exposed. An HR capacity switched by the Founder principal
    is denied because it is not independent of the document maker.
    """
    if context.tenant_id!=TENANT or getattr(context.decision,"business_role",None)!="tenant_hr_director":
        raise HTTPException(403,"CORPORATE_REVIEWER_CAPACITY_REQUIRED")
    actor=getattr(context.identity,"identity_id",None)
    client,records,_,founders=_source()
    def query(session):
        found=list(founders.find(
            {"tenant_id":TENANT,"designation":"Founder"},
            {"_id":0,"principal_id":1,"state":1,"business_role":1,"grants_permissions":1},
            session=session,
        ).limit(2))
        if len(found)!=1 or not (found[0].get("state")=="ACTIVE"
            and found[0].get("business_role")=="tenant_owner"
            and found[0].get("grants_permissions") is False):
            raise HTTPException(403,"CORPORATE_FOUNDER_DESIGNATION_REQUIRED")
        principal=found[0].get("principal_id")
        if not isinstance(actor,str) or not actor or not isinstance(principal,str) or actor==principal:
            raise HTTPException(403,"CORPORATE_INDEPENDENT_REVIEW_REQUIRED")
        rows=list(records.find(
            {"tenant_id":TENANT,"principal_id":principal,
             "document_kind":"CIPC_CURRENT_DISCLOSURE",
             "status":"CUSTODIED_PENDING_VERIFICATION"},
            {"_id":0,"evidence_id":1,"claimed_document_date":1,"registered_at":1},
            session=session,
        ).sort([("registered_at",-1)]).limit(51))
        if len(rows)>50:
            raise HTTPException(503,"CORPORATE_REVIEW_QUEUE_LIMIT_EXCEEDED")
        return rows
    rows=_transaction(client,query)
    return {"schema":"WILSY-FOUNDER-CIPC-REVIEW-QUEUE/V1",
            "tenant_id":TENANT,"items":[{
                "evidence_id":row["evidence_id"],
                "document_kind":"CIPC_CURRENT_DISCLOSURE",
                "claimed_document_date":row["claimed_document_date"],
                "registered_at":row["registered_at"].isoformat(),
            } for row in rows],"count":len(rows)}


@router.post("/{evidence_id}/founder-declaration", status_code=201)
def record_founder_current_director_declaration(
    evidence_id: str,
    body: FounderDirectorDeclaration,
    idempotency_key: str = Header(..., alias="Idempotency-Key", min_length=16, max_length=120),
    context: TenantAuthorizationContext = Depends(_WRITE),
) -> dict[str, Any]:
    """Record source-linked sole Founder declaration, never independent CIPC confirmation.

    Exact Owner corporate evidence permission and Founder designation are checked
    under EOS tenant authorization. Source SHA512, actor, idempotency key and
    declaration bind one immutable majority-transaction event. No independent
    checker, external source response, identity binding, employee or IAM is minted.
    """
    if not re.fullmatch(r"CEV-[A-F0-9]{32}", evidence_id):
        raise HTTPException(422, "CORPORATE_EVIDENCE_ID_INVALID")
    if not (body.observed_current_director and body.acknowledged_personal_declaration):
        raise HTTPException(422, "FOUNDER_DIRECTOR_DECLARATION_ACKNOWLEDGEMENT_REQUIRED")
    if len(body.statement.strip()) < 50:
        raise HTTPException(422, "FOUNDER_DIRECTOR_DECLARATION_STATEMENT_REQUIRED")
    client, records, events, founders = _source()
    def decide(session):
        actor = _founder(context, founders, session)
        row = records.find_one(
            {"tenant_id": TENANT, "principal_id": actor, "evidence_id": evidence_id},
            session=session,
        )
        if row is None:
            raise HTTPException(404, "CORPORATE_EVIDENCE_NOT_FOUND")
        if row.get("document_kind") != "CIPC_CURRENT_DISCLOSURE" or row.get("status") != "CUSTODIED_PENDING_VERIFICATION":
            raise HTTPException(409, "FOUNDER_DECLARATION_CURRENT_CUSTODY_REQUIRED")
        try:
            source_date = date.fromisoformat(row["claimed_document_date"])
        except (KeyError, ValueError, TypeError) as exc:
            raise HTTPException(409, "FOUNDER_DECLARATION_DOCUMENT_DATE_INVALID") from exc
        age = (datetime.now(timezone.utc).date()-source_date).days
        if age < 0 or age > 30:
            raise HTTPException(409, "FOUNDER_DECLARATION_DISCLOSURE_STALE")
        source_digest = row.get("sha512")
        if not isinstance(source_digest, str) or not re.fullmatch(r"[a-f0-9]{128}", source_digest):
            raise HTTPException(409, "FOUNDER_DECLARATION_EVIDENCE_DIGEST_INVALID")
        fingerprint = hashlib.sha3_512(
            (TENANT+"|"+actor+"|"+evidence_id+"|"+source_digest+"|"+
             idempotency_key.strip()+"|"+body.model_dump_json()).encode("utf-8")
        ).hexdigest()
        existing = row.get("founder_declaration_fingerprint")
        if existing:
            if existing != fingerprint:
                raise HTTPException(409, "FOUNDER_DECLARATION_REPLAY_CONFLICT")
            return row, True
        now = datetime.now(timezone.utc)
        updated = records.update_one(
            {"tenant_id": TENANT, "principal_id": actor, "evidence_id": evidence_id,
             "status": "CUSTODIED_PENDING_VERIFICATION",
             "founder_declaration_fingerprint": {"$exists": False}},
            {"$set": {
                "founder_declaration_fingerprint": fingerprint,
                "founder_declaration_at": now,
                "founder_declaration_statement": body.statement.strip(),
                "founder_declaration_source_sha512": source_digest,
                "founder_declaration_principal_id": actor,
                "founder_declaration_basis": "FOUNDER_OFFICIAL_CIPC_DISCLOSURE_PERSONAL_ATTESTATION_V1",
            }}, session=session,
        )
        if updated.modified_count != 1:
            raise HTTPException(409, "FOUNDER_DECLARATION_CONCURRENT_CONFLICT")
        events.insert_one({
            "tenant_id": TENANT, "evidence_id": evidence_id,
            "event_type": "FOUNDER_DIRECTOR_SOURCE_DECLARATION_RECORDED",
            "principal_id": actor, "source_sha512": source_digest,
            "fingerprint": fingerprint, "occurred_at": now,
            "source_kind": "CIPC_CURRENT_DISCLOSURE",
            "independent_cipc_confirmation": False,
            "grants_permissions": False, "employee_admitted": False,
        }, session=session)
        return {**row, "founder_declaration_fingerprint": fingerprint,
                "founder_declaration_at": now}, False
    saved, replayed = _transaction(client, decide)
    return {
        "schema": "WILSY-FOUNDER-CORPORATE-EVIDENCE/V1",
        "tenant_id": TENANT, "source": "EOS_PRIVATE_CORPORATE_EVIDENCE",
        "record": _public(saved), "replayed": replayed,
        "founder_director_declared": True,
        "current_director_verified": False,
        "independent_identity_bound": False,
        "employee_admitted": False, "grants_permissions": False,
    }


@router.post("/{evidence_id}/independent-review")
def independently_review_current_disclosure(
    evidence_id: str,
    body: IndependentDisclosureReview,
    idempotency_key: str = Header(..., alias="Idempotency-Key", min_length=16, max_length=120),
    context: TenantAuthorizationContext = Depends(_REVIEW),
) -> dict[str, Any]:
    """Record an independently authorized CIPC documentary review, not current identity proof.

    The reviewer must be a different actual principal from the Founder. The
    current CIPC disclosure must already be stored with verified private KMS
    custody and have a document date within 30 days. The independent reviewer
    records their official-channel observation; the attestation is immutable and
    auditable but is NOT a machine CIPC API response or employee admission.
    """
    if not re.fullmatch(r"CEV-[A-F0-9]{32}", evidence_id):
        raise HTTPException(422, "CORPORATE_EVIDENCE_ID_INVALID")
    if context.tenant_id != TENANT or getattr(context.decision, "business_role", None) != "tenant_hr_director":
        raise HTTPException(403, "CORPORATE_REVIEWER_CAPACITY_REQUIRED")
    actor = getattr(context.identity, "identity_id", None)
    if not isinstance(actor, str) or not actor:
        raise HTTPException(403, "CORPORATE_REVIEWER_IDENTITY_REQUIRED")
    if not body.observed_current_director:
        raise HTTPException(422, "CORPORATE_CURRENT_DISCLOSURE_MUST_CONFIRM_DIRECTOR")
    if len(body.review_reason.strip()) < 50:
        raise HTTPException(422, "CORPORATE_REVIEW_REASON_INCOMPLETE")
    request_fingerprint = hashlib.sha3_512(
        (TENANT+"|"+actor+"|"+evidence_id+"|"+idempotency_key+"|"+
         body.model_dump_json(exclude_none=True)).encode("utf-8")
    ).hexdigest()
    client, records, events, founders = _source()

    def decide(session):
        active_founders = list(founders.find(
            {"tenant_id": TENANT, "designation": "Founder"},
            {"_id": 0, "principal_id": 1, "state": 1,
             "business_role": 1, "grants_permissions": 1}, session=session,
        ).limit(2))
        if len(active_founders)!=1 or not (
            active_founders[0].get("state")=="ACTIVE"
            and active_founders[0].get("business_role")=="tenant_owner"
            and active_founders[0].get("grants_permissions") is False
        ):
            raise HTTPException(403, "CORPORATE_FOUNDER_DESIGNATION_REQUIRED")
        principal=active_founders[0].get("principal_id")
        if not isinstance(principal,str) or not principal or actor==principal:
            raise HTTPException(403, "CORPORATE_INDEPENDENT_REVIEW_REQUIRED")
        row=records.find_one(
            {"tenant_id":TENANT,"principal_id":principal,"evidence_id":evidence_id},
            session=session,
        )
        if not row:
            raise HTTPException(404, "CORPORATE_EVIDENCE_NOT_FOUND")
        if row.get("status")=="INDEPENDENT_REVIEW_RECORDED":
            if row.get("review_fingerprint") != request_fingerprint:
                raise HTTPException(409, "CORPORATE_REVIEW_REPLAY_CONFLICT")
            return row, True
        if (row.get("status")!="CUSTODIED_PENDING_VERIFICATION"
                or row.get("document_kind")!="CIPC_CURRENT_DISCLOSURE"):
            raise HTTPException(409,"CORPORATE_CURRENT_DISCLOSURE_REQUIRED")
        try:
            declared_date=date.fromisoformat(row["claimed_document_date"])
        except (KeyError,TypeError,ValueError) as exc:
            raise HTTPException(409,"CORPORATE_DOCUMENT_DATE_UNVERIFIED") from exc
        age=(datetime.now(timezone.utc).date()-declared_date).days
        if age<0 or age>30:
            raise HTTPException(409,"CORPORATE_CURRENT_DISCLOSURE_STALE")
        now=datetime.now(timezone.utc)
        update=records.update_one(
            {"tenant_id":TENANT,"principal_id":principal,"evidence_id":evidence_id,
             "status":"CUSTODIED_PENDING_VERIFICATION"},
            {"$set":{
                "status":"INDEPENDENT_REVIEW_RECORDED",
                "reviewer_principal_id":actor,
                "review_fingerprint":request_fingerprint,
                "reviewed_at":now,
                "verified_channel":body.verified_issuer_channel,
                "official_disclosure_reference":body.official_disclosure_reference,
                "review_reason":body.review_reason.strip(),
                "company_registration_number":body.company_registration_number,
            }},session=session,
        )
        if update.modified_count!=1:
            raise HTTPException(409,"CORPORATE_REVIEW_CONCURRENT_CONFLICT")
        events.insert_one({
            "tenant_id":TENANT,"evidence_id":evidence_id,
            "event_type":"INDEPENDENT_REVIEW_RECORDED",
            "maker_principal_id":principal,"checker_principal_id":actor,
            "request_fingerprint":request_fingerprint,"occurred_at":now,
            "disclosure_sha512":row["sha512"],
            "review_method":body.verified_issuer_channel,
        },session=session)
        return {**row,"status":"INDEPENDENT_REVIEW_RECORDED"},False
    saved,replayed=_transaction(client,decide)
    return {"schema":"WILSY-FOUNDER-CORPORATE-EVIDENCE/V1",
            "tenant_id":TENANT,"source":"EOS_PRIVATE_CORPORATE_EVIDENCE",
            "record":_public(saved),"replayed":replayed,
            "current_director_verified":False}



# Source observation and legal verification remain different states. This route
# preserves the original CIPC enterprise-enquiry image; it cannot certify a
# director, beneficial owner, employment relationship, or IAM assignment.
ENQUIRY_COLLECTION = "founder_cipc_enterprise_enquiry_observations"
_ENQUIRY_MAX_BYTES = 8 * 1024 * 1024


def _enquiry_public(row: dict[str, Any]) -> dict[str, Any]:
    """Return the bounded source receipt without PII, object key, or file bytes."""
    return {
        "schema": "WILSY-CIPC-ENTERPRISE-ENQUIRY-EVIDENCE/V1",
        "tenant_id": TENANT,
        "evidence_id": row["evidence_id"],
        "document_kind": "CIPC_ENTERPRISE_ENQUIRY_SCREENSHOT",
        "enterprise_registration_number": "2024/617944/07",
        "source_classification": "CIPC_ENTERPRISE_ENQUIRY_SUBMITTED_BY_FOUNDER",
        "source_assertions_independently_verified": False,
        "observation_date": row["observation_date"],
        "source_evidence_id": row["source_evidence_id"],
        "status": row["status"],
        "current_director_verified": False,
        "independent_review_recorded": False,
        "employment_admitted": False,
    }


@router.get("/enterprise-enquiry-observations")
def read_enterprise_enquiry_observations(
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, Any]:
    """Read current Founder's tenant-scoped observed-source custody receipts.

    Requires exact read admission and active Founder designation. No reviewer
    identity, S3 key, image content, private address, or identity number leaks.
    """
    client, _, _, founders = _source()
    db = get_database()
    if db is None:
        raise HTTPException(503, "CORPORATE_EVIDENCE_SOURCE_UNAVAILABLE")
    observations = db.get_collection(
        ENQUIRY_COLLECTION, read_concern=ReadConcern("majority"),
        write_concern=WriteConcern(w="majority", j=True),
    )
    def read(session):
        actor = _founder(context, founders, session)
        rows = list(observations.find(
            {"tenant_id": TENANT, "principal_id": actor},
            {"_id": 0}, session=session,
        ).sort([("registered_at", -1), ("evidence_id", 1)]).limit(51))
        if len(rows) > 50:
            raise HTTPException(503, "CIPC_ENQUIRY_PAGE_LIMIT_EXCEEDED")
        return rows
    rows = _transaction(client, read)
    return {
        "schema": "WILSY-CIPC-ENTERPRISE-ENQUIRY-EVIDENCE/V1",
        "tenant_id": TENANT,
        "items": [_enquiry_public(row) for row in rows],
    }


@router.post("/enterprise-enquiry-observations", status_code=201)
async def register_enterprise_enquiry_observation(
    observation_date: date = Form(...),
    file: UploadFile = File(...),
    idempotency_key: str = Header(..., alias="Idempotency-Key", min_length=16, max_length=120),
    context: TenantAuthorizationContext = Depends(_WRITE),
) -> dict[str, Any]:
    """Register the original CIPC enterprise-enquiry screenshot as unverified source evidence.

    Only a PNG/JPEG of bounded size is accepted. The current Founder must pass
    exact tenant Owner IAM; deterministic replay, private SSE-KMS exact-byte
    readback, and majority Mongo persistence precede custody acknowledgement.
    An observed ACTIVE director is never a verified appointment or employment.
    """
    if observation_date > datetime.now(timezone.utc).date():
        raise HTTPException(422, "CIPC_ENQUIRY_OBSERVATION_DATE_FUTURE")
    payload = await file.read(_ENQUIRY_MAX_BYTES + 1)
    await file.close()
    is_png = payload.startswith(bytes.fromhex("89504e470d0a1a0a"))
    is_jpeg = (payload.startswith(bytes.fromhex("ffd8ff"))
               and payload.endswith(bytes.fromhex("ffd9")))
    if not (100 <= len(payload) <= _ENQUIRY_MAX_BYTES) or not (
        (is_png and file.content_type == "image/png")
        or (is_jpeg and file.content_type == "image/jpeg")
    ):
        raise HTTPException(422, "CIPC_ENQUIRY_IMAGE_INVALID")
    content_type = "image/png" if is_png else "image/jpeg"
    suffix = "png" if is_png else "jpg"
    digest = hashlib.sha512(payload).hexdigest()
    replay = hashlib.sha512((TENANT + "|" + idempotency_key.strip()).encode()).hexdigest()
    client, corporate_records, events, founders = _source()
    db = get_database()
    if db is None:
        raise HTTPException(503, "CORPORATE_EVIDENCE_SOURCE_UNAVAILABLE")
    observations = db.get_collection(
        ENQUIRY_COLLECTION, read_concern=ReadConcern("majority"),
        write_concern=WriteConcern(w="majority", j=True),
    )
    try:
        observations.create_index(
            [("tenant_id", 1), ("principal_id", 1), ("idempotency_digest", 1)],
            unique=True,
        )
        observations.create_index([("tenant_id", 1), ("evidence_id", 1)], unique=True)
        events.create_index([("tenant_id", 1), ("evidence_id", 1), ("event_type", 1)], unique=True)
    except Exception as exc:
        raise HTTPException(503, "CIPC_ENQUIRY_INDEX_UNAVAILABLE") from exc
    now = datetime.now(timezone.utc)
    def begin(session):
        actor = _founder(context, founders, session)
        certificate = corporate_records.find_one(
            {"tenant_id": TENANT, "principal_id": actor,
             "document_kind": "CIPC_COR14_3",
             "status": {"$in": ["CUSTODIED_PENDING_VERIFICATION", "INDEPENDENT_REVIEW_RECORDED"]}},
            {"_id": 0, "evidence_id": 1},
            sort=[("registered_at", -1)], session=session,
        )
        if certificate is None:
            raise HTTPException(409, "CIPC_ENQUIRY_REQUIRES_CUSTODIED_COR143")
        existing = observations.find_one(
            {"tenant_id": TENANT, "principal_id": actor, "idempotency_digest": replay},
            session=session,
        )
        if existing:
            if (existing["sha512"] != digest
                or existing["observation_date"] != observation_date.isoformat()
                or existing["content_type"] != content_type):
                raise HTTPException(409, "CIPC_ENQUIRY_REPLAY_CONFLICT")
            return existing
        evidence_id = "CEN-" + uuid4().hex.upper()
        row = {
            "tenant_id": TENANT, "principal_id": actor,
            "evidence_id": evidence_id, "idempotency_digest": replay,
            "sha512": digest, "observation_date": observation_date.isoformat(),
            "source_evidence_id": certificate["evidence_id"],
            "content_type": content_type, "status": "UPLOAD_PENDING",
            "object_key": f"corporate-evidence/{TENANT}/enterprise-enquiry/{evidence_id}.{suffix}",
            "registered_at": now,
        }
        observations.insert_one(row, session=session)
        return row
    row = _transaction(client, begin)
    if row["status"] == "CUSTODIED_PENDING_INDEPENDENT_VERIFICATION":
        return {"record": _enquiry_public(row), "replayed": True}
    if row["status"] != "UPLOAD_PENDING":
        raise HTTPException(409, "CIPC_ENQUIRY_STATE_CONFLICT")
    storage, bucket, key_id = _s3()
    try:
        storage.put_object(
            Bucket=bucket, Key=row["object_key"], Body=payload,
            ContentType=content_type, ServerSideEncryption="aws:kms",
            SSEKMSKeyId=key_id,
            Metadata={"sha512": digest, "evidence-id": row["evidence_id"]},
        )
        verified = storage.get_object(Bucket=bucket, Key=row["object_key"])
        body = verified.get("Body")
        try:
            returned = body.read(_ENQUIRY_MAX_BYTES + 1) if body is not None else b""
        finally:
            if body is not None:
                body.close()
        if (verified.get("ServerSideEncryption") != "aws:kms"
            or verified.get("SSEKMSKeyId") != key_id
            or verified.get("ContentLength") != len(payload)
            or verified.get("ContentType") != content_type
            or verified.get("Metadata", {}).get("sha512") != digest
            or verified.get("Metadata", {}).get("evidence-id") != row["evidence_id"]
            or hashlib.sha512(returned).hexdigest() != digest):
            raise HTTPException(503, "CIPC_ENQUIRY_PROVIDER_READBACK_INVALID")
    except (BotoCoreError, ClientError, OSError) as exc:
        raise HTTPException(503, "CIPC_ENQUIRY_PRIVATE_STORAGE_UNAVAILABLE") from exc
    finally:
        del payload
    def commit(session):
        actor = _founder(context, founders, session)
        current = observations.find_one(
            {"tenant_id": TENANT, "principal_id": actor,
             "evidence_id": row["evidence_id"]}, session=session,
        )
        if current is None or current["sha512"] != digest:
            raise HTTPException(409, "CIPC_ENQUIRY_CUSTODY_CONFLICT")
        if current["status"] == "CUSTODIED_PENDING_INDEPENDENT_VERIFICATION":
            return current, True
        updated = observations.update_one(
            {"tenant_id": TENANT, "principal_id": actor,
             "evidence_id": row["evidence_id"], "status": "UPLOAD_PENDING",
             "sha512": digest},
            {"$set": {"status": "CUSTODIED_PENDING_INDEPENDENT_VERIFICATION"}},
            session=session,
        )
        if updated.modified_count != 1:
            raise HTTPException(409, "CIPC_ENQUIRY_REVISION_CONFLICT")
        events.insert_one({
            "tenant_id": TENANT, "evidence_id": row["evidence_id"],
            "event_type": "CIPC_ENQUIRY_CUSTODIED_PENDING_INDEPENDENT_VERIFICATION",
            "principal_id": actor, "sha512": digest,
            "source_evidence_id": current["source_evidence_id"],
            "occurred_at": datetime.now(timezone.utc),
        }, session=session)
        return {**current, "status": "CUSTODIED_PENDING_INDEPENDENT_VERIFICATION"}, False
    saved, replayed = _transaction(client, commit)
    return {"record": _enquiry_public(saved), "replayed": replayed}


# ARTIFACT: tools/eos/api/founder_corporate_evidence_router.py
# VERSION: v1.9.0-FOUNDER-SOURCE-DECLARATION
# AUTHORITY BOUNDARY: Exact Owner/IAM plus unique active Founder designation; custody does not verify appointment.
# TENANT POSTURE: One exact authenticated company and principal; no other employer's evidence.
# FAIL-CLOSED POSTURE: KMS misconfiguration, incomplete upload and absent independent CIPC verification never become director truth.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
