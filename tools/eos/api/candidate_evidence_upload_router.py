"""TITLE: WILSY EOS authenticated candidate and offer evidence transport.
VERSION: v1.2.0-MANAGED-PROVIDER-READINESS
AUTHORITY: Python EOS tenant IAM, evidence custody registries, and verified S3 provider adapter.
EPITOME: Streams tenant-scoped candidate and offer evidence, verifies provider
         bytes, and records immutable custody without making evidence itself
         proof of candidate identity or accepted employment.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/candidate_evidence_upload_router.py
COLLABORATION / OWNERSHIP: Mounted once by tools/eos/api/server.py under /api; consumed by authenticated candidate and offer workflows.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG:
  v1.2.0-MANAGED-PROVIDER-READINESS — Requires managed isolated EOS to complete exact database/tenant/key/storage admission and encrypted readback before exposing the local provider as READY; adds a loopback-only readiness read.
  v1.1.0-EXPLICIT-ISOLATED-BINARY-CUSTODY — Selects exact admitted synthetic local storage explicitly, binds attempt and custody provider identities, and preserves AWS-only production discovery.
  v1.1.0-EXPLICIT-ISOLATED-BINARY-CUSTODY — Resolve missing local candidate-evidence storage from the verified AWS nonproduction CloudFormation stack, without production fallback, cross-account KMS binding, partial-env substitution, or tenant-IAM bypass.
  v1.1.0-EXPLICIT-ISOLATED-BINARY-CUSTODY — Corrects the release marker so the header, current changelog and end seal agree exactly; transport and authority behavior are unchanged.
  v1.0.1-PLATFORM-EMPLOYER-EVIDENCE-AUTHORITY-TYPE-CERT — Repeats the signed-offer id guard inside the transaction closure so the exact offer scope is statically and dynamically non-null before registry lookup; tenant authorization, evidence transport, custody and failure semantics are unchanged.
  v1.0.0-PLATFORM-EMPLOYER-EVIDENCE-AUTHORITY — Adds exact-WILSY platform-employer IAM pairs for evidence upload/read while retaining customer HR entitlement gates and source-owned custody behavior.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Evidence bytes use configured KMS-backed S3 custody; downloads require authenticated tenant IAM, verify content, and disable browser caching. Logs and responses exclude raw contents.
TENANT BOUNDARY: Candidate, offer, attempt, evidence, and provider references are bound to the exact authenticated tenant. Platform-employer pairs are selected only for canonical WILSY.
AUTHORITY BOUNDARY: Customer HR evidence access requires exact-tenant HR entitlement and tenant IAM. Canonical WILSY evidence operations use separately assigned platform-employer capability through the same EOS resolver. Evidence custody is not identity proof; offer acceptance and employee admission remain blocked pending candidate identity binding.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, execution, settlement, or commercial entitlement authority.
"""
from __future__ import annotations

import asyncio
import os
import uuid
from datetime import datetime, timezone
from typing import Any, AsyncIterable

import boto3
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.responses import StreamingResponse
from starlette.background import BackgroundTask
from pydantic import BaseModel, ConfigDict, Field
from tools.eos.saas.hr.candidate_evidence_upload_reconciliation import CandidateEvidenceUploadReconciler, CandidateEvidenceUploadReconciliationError
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization,
    TenantAuthorizationContext,
)
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.domain.candidate_evidence import (
    CandidateEvidenceKind,
    CandidateEvidenceObjectMetadata,
)
from tools.eos.saas.hr.candidate_evidence_registry import (
    COLLECTION as EVIDENCE_COLLECTION,
    EVENT_COLLECTION as EVIDENCE_EVENT_COLLECTION,
    CandidateEvidenceRegistry,
    CandidateEvidenceRegistryConflict,
    CandidateEvidenceRegistryError,
    CandidateEvidenceRegistryNotFound,
)
from tools.eos.saas.hr.candidate_evidence_s3_storage_adapter import (
    CandidateEvidenceS3Error,
    CandidateEvidenceS3Configuration,
    CandidateEvidenceS3StorageAdapter,
)
from tools.eos.saas.hr.candidate_evidence_storage import (
    CandidateEvidenceProviderError,
    MAX_OBJECT_BYTES,
    CandidateEvidenceWriteIntent,
)
from tools.eos.saas.hr.candidate_evidence_upload_attempt_registry import (
    COLLECTION as ATTEMPT_COLLECTION,
    EVENT_COLLECTION as ATTEMPT_EVENT_COLLECTION,
    CandidateEvidenceUploadAttemptRegistry,
    UploadAttemptStatus,
    UploadAttemptConflict,
    UploadAttemptError,
)
from tools.eos.saas.hr.candidate_evidence_upload_orchestrator import (
    CandidateEvidenceUploadOrchestrationError,
    CandidateEvidenceUploadOrchestrator,
)
from tools.eos.saas.hr.hiring_lifecycle_registry import (
    CANDIDATE_COLLECTION,
    OFFER_COLLECTION,
    HiringLifecycleRegistry,
    HiringLifecycleNotFound,
    EVENT_COLLECTION as HIRING_EVENT_COLLECTION,
)

router = APIRouter(prefix="/hr/hiring", tags=["Candidate Evidence"])
_isolated_provider_readiness: dict[str, str] | None = None
_UPLOAD = RequireTenantAuthorization(
    "hr:hiring_candidate_evidence:upload",
    "hr_hiring_candidate_evidence_upload",
    platform_employer_permission_id="platform_employer:hiring_candidate_evidence:upload",
    platform_employer_operation="platform_employer_hiring_candidate_evidence_upload",
)
_READ = RequireTenantAuthorization(
    "hr:hiring_candidate_evidence:read",
    "hr_hiring_candidate_evidence_read",
    platform_employer_permission_id="platform_employer:hiring_candidate_evidence:read",
    platform_employer_operation="platform_employer_hiring_candidate_evidence_read",
)

_ALLOWED_MEDIA_PREFIXES = ("application/pdf", "image/", "application/msword",
                            "application/vnd.openxmlformats-officedocument.")


def _database():
    database = get_database()
    client = get_client()
    if database is None or client is None:
        raise HTTPException(status_code=503, detail="CANDIDATE_EVIDENCE_DATABASE_UNAVAILABLE")
    return client, database


def _transaction(callback):
    client, _ = _database()
    try:
        with client.start_session() as session:
            return session.with_transaction(
                callback,
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HiringLifecycleNotFound as error:
        raise HTTPException(status_code=404, detail=error.code) from error
    except UploadAttemptConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except UploadAttemptError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except CandidateEvidenceRegistryConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except CandidateEvidenceRegistryError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=503, detail="CANDIDATE_EVIDENCE_TRANSACTION_UNAVAILABLE") from error


@router.on_event("startup")
def ensure_candidate_evidence_upload_indexes() -> None:
    """Install durable upload and custody indexes before accepting commands."""
    global _isolated_provider_readiness
    _, database = _database()
    CandidateEvidenceUploadAttemptRegistry.ensure_indexes(
        database[ATTEMPT_COLLECTION], database[ATTEMPT_EVENT_COLLECTION],
    )
    CandidateEvidenceRegistry.ensure_indexes(
        database[EVIDENCE_COLLECTION], database[EVIDENCE_EVENT_COLLECTION],
    )
    if os.getenv("WILSY_ENGINEERING_MANAGED_HR") != "1":
        _isolated_provider_readiness = None
        return
    if os.getenv("WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER", "").strip() != "isolated_local_aesgcm_v1":
        raise RuntimeError("CANDIDATE_EVIDENCE_PROVIDER_PREFLIGHT_REQUIRED")
    from tools.eos.engineering.isolated_candidate_evidence_storage import (
        IsolatedCandidateEvidenceStorage,
    )
    try:
        provider = IsolatedCandidateEvidenceStorage.from_environment(database_name=database.name)
        _isolated_provider_readiness = provider.preflight()
    except (CandidateEvidenceProviderError, OSError, ValueError) as error:
        _isolated_provider_readiness = None
        raise RuntimeError("CANDIDATE_EVIDENCE_PROVIDER_PREFLIGHT_FAILED") from error


@router.get("/provider-readiness")
def candidate_evidence_provider_readiness(request: Request) -> dict[str, str]:
    """Expose bounded local startup proof to the managed runner only.

    The route intentionally returns no tenant ID, path, key fingerprint, or
    database name. The authenticated upload/read routes remain the authority;
    this loopback-only observation merely prevents a kernel-only READY claim.
    """
    if (
        os.getenv("WILSY_ENGINEERING_MANAGED_HR") != "1"
        or request.client is None
        or request.client.host not in {"127.0.0.1", "::1"}
        or _isolated_provider_readiness is None
    ):
        raise HTTPException(status_code=404, detail="CANDIDATE_EVIDENCE_PROVIDER_READINESS_UNAVAILABLE")
    return {
        "status": "READY",
        "provider": _isolated_provider_readiness["provider_id"],
        "database_binding": "verified",
        "tenant_binding": "verified",
        "encryption_key_custody": _isolated_provider_readiness["encryption_key_custody"],
        "storage_readback": _isolated_provider_readiness["storage_readback"],
    }


def _storage() -> Any:
    """Resolve explicit provider config, or independently verified local-only AWS custody.

    Missing explicit configuration in production remains an availability denial.
    A partial explicit configuration is never silently replaced by another bucket.
    Local development may discover the dedicated *nonproduction* CloudFormation
    output through its AWS workload principal; this does not grant EOS IAM.
    """
    requested = os.getenv("WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER", "").strip()
    if requested:
        if requested != "isolated_local_aesgcm_v1":
            raise HTTPException(503, "CANDIDATE_EVIDENCE_PROVIDER_UNKNOWN")
        from tools.eos.engineering.isolated_candidate_evidence_storage import IsolatedCandidateEvidenceStorage
        _, database = _database()
        try:
            return IsolatedCandidateEvidenceStorage.from_environment(database_name=database.name)
        except (CandidateEvidenceProviderError, OSError, ValueError) as error:
            raise HTTPException(503, "CANDIDATE_EVIDENCE_ISOLATED_PROVIDER_DENIED") from error
    bucket = os.getenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_BUCKET", "").strip()
    region = os.getenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_REGION", "").strip()
    kms_key_id = os.getenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_KMS_KEY_ID", "").strip()

    if not all((bucket, region, kms_key_id)):
        if any((bucket, region, kms_key_id)) or any(
            os.getenv(name, "").strip().lower() in {"production", "prod"}
            for name in ("WILSY_ENV", "ENV")
        ):
            raise HTTPException(
                status_code=503, detail="CANDIDATE_EVIDENCE_PROVIDER_NOT_CONFIGURED",
            )
        try:
            # The dedicated local-development stack can be found without
            # installing credentials in the browser or using a developer key.
            region = "af-south-1"
            stack = boto3.client(
                "cloudformation", region_name=region,
            ).describe_stacks(
                StackName="wilsy-hr20-candidate-evidence-custody",
            )["Stacks"][0]
            tags = {item["Key"]: item["Value"] for item in stack.get("Tags", ())}
            outputs = {
                item["OutputKey"]: item["OutputValue"]
                for item in stack.get("Outputs", ())
            }
            account = boto3.client(
                "sts", region_name=region,
            ).get_caller_identity()["Account"]
            if (
                stack.get("StackStatus") not in {"CREATE_COMPLETE", "UPDATE_COMPLETE"}
                or tags.get("Environment") != "nonproduction"
                or tags.get("Application") != "WILSY-OS"
                or not str(stack.get("StackId", "")).startswith(
                    f"arn:aws:cloudformation:{region}:{account}:stack/"
                    "wilsy-hr20-candidate-evidence-custody/"
                )
            ):
                raise ValueError("CANDIDATE_EVIDENCE_NONPRODUCTION_STACK_INVALID")
            bucket = outputs["CandidateEvidenceBucketName"]
            kms_key_id = outputs["CandidateEvidenceKeyArn"]
            if not kms_key_id.startswith(f"arn:aws:kms:{region}:{account}:key/"):
                raise ValueError("CANDIDATE_EVIDENCE_KMS_ACCOUNT_MISMATCH")
        except Exception as error:
            raise HTTPException(
                status_code=503, detail="CANDIDATE_EVIDENCE_PROVIDER_NOT_CONFIGURED",
            ) from error
    try:
        config = CandidateEvidenceS3Configuration(
            bucket=bucket, region=region, kms_key_id=kms_key_id,
        )
        return CandidateEvidenceS3StorageAdapter(
            config, client=boto3.client("s3", region_name=region),
        )
    except Exception as error:
        raise HTTPException(
            status_code=503, detail="CANDIDATE_EVIDENCE_PROVIDER_UNAVAILABLE",
        ) from error


def _registries(database: Any):
    hiring = HiringLifecycleRegistry(
        database[CANDIDATE_COLLECTION],
        database[OFFER_COLLECTION],
        database[HIRING_EVENT_COLLECTION],
    )
    attempts = CandidateEvidenceUploadAttemptRegistry(
        database[ATTEMPT_COLLECTION], database[ATTEMPT_EVENT_COLLECTION],
    )
    custody = CandidateEvidenceRegistry(
        database[EVIDENCE_COLLECTION], database[EVIDENCE_EVENT_COLLECTION],
    )
    return hiring, attempts, custody


async def _request_chunks(request: Request, expected_length: int) -> AsyncIterable[bytes]:
    observed = 0
    async for chunk in request.stream():
        # Starlette emits a final empty sentinel; it is not an object part.
        if chunk:
            observed += len(chunk)
            if observed > expected_length:
                raise ValueError("CANDIDATE_EVIDENCE_CONTENT_LENGTH_EXCEEDED")
            yield chunk
    if observed != expected_length:
        raise ValueError("CANDIDATE_EVIDENCE_CONTENT_LENGTH_MISMATCH")


@router.put("/candidates/{candidate_id}/evidence/{evidence_id}/{evidence_version_id}", status_code=201)
async def upload_candidate_evidence(
    candidate_id: str,
    evidence_id: str,
    evidence_version_id: str,
    request: Request,
    content_length: int = Header(alias="Content-Length", ge=1, le=MAX_OBJECT_BYTES),
    media_type: str = Header(alias="X-Evidence-Media-Type", min_length=1, max_length=128),
    original_filename: str = Header(alias="X-Evidence-Filename", min_length=1, max_length=255),
    evidence_kind: CandidateEvidenceKind = Header(alias="X-Evidence-Kind"),
    offer_id: str | None = Header(default=None, alias="X-Offer-Id", max_length=180),
    context: TenantAuthorizationContext = Depends(_UPLOAD),
):
    """Stream an admitted evidence object and atomically register verified custody."""
    if not any(media_type.lower().startswith(prefix) for prefix in _ALLOWED_MEDIA_PREFIXES):
        raise HTTPException(status_code=415, detail="CANDIDATE_EVIDENCE_MEDIA_TYPE_UNSUPPORTED")
    if evidence_kind is CandidateEvidenceKind.SIGNED_OFFER and not offer_id:
        raise HTTPException(status_code=422, detail="CANDIDATE_EVIDENCE_SIGNED_OFFER_SCOPE_REQUIRED")
    if evidence_kind is CandidateEvidenceKind.CANDIDATE_PROFILE and offer_id is not None:
        raise HTTPException(status_code=422, detail="CANDIDATE_EVIDENCE_PROFILE_OFFER_SCOPE_FORBIDDEN")

    client, database = _database()
    hiring, attempts, custody = _registries(database)
    tenant_id = context.tenant_id
    actor_id = context.identity.identity_id

    def admit(tx):
        candidate = hiring.get_candidate(tenant_id=tenant_id, candidate_id=candidate_id, session=tx)
        try:
            custody.get(
                tenant_id=tenant_id, candidate_id=candidate_id,
                evidence_id=evidence_id, evidence_version_id=evidence_version_id,
                session=tx,
            )
        except CandidateEvidenceRegistryNotFound:
            pass
        else:
            raise HTTPException(status_code=409, detail="CANDIDATE_EVIDENCE_VERSION_ALREADY_REGISTERED")
        if evidence_kind is CandidateEvidenceKind.SIGNED_OFFER:
            if not isinstance(offer_id, str) or not offer_id:
                raise HTTPException(
                    status_code=422,
                    detail="CANDIDATE_EVIDENCE_SIGNED_OFFER_SCOPE_REQUIRED",
                )
            offer = hiring.get_offer(tenant_id=tenant_id, offer_id=offer_id, session=tx)
            if offer.candidate_id != candidate_id:
                raise HTTPException(status_code=404, detail="HIRING_OFFER_NOT_FOUND")
        return candidate

    try:
        candidate = _transaction(admit)
    except HiringLifecycleNotFound as error:
        raise HTTPException(status_code=404, detail=error.code) from error

    try:
        intent = CandidateEvidenceWriteIntent(
            tenant_id=tenant_id,
            candidate_id=candidate_id,
            evidence_id=evidence_id,
            evidence_version_id=evidence_version_id,
            ingestion_reference="ING-" + uuid.uuid4().hex,
            media_type=media_type,
            original_filename=original_filename,
            admitted_max_content_length=content_length,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    storage = _storage()

    def transaction(callback):
        return _transaction(lambda tx: callback(tx))

    orchestrator = CandidateEvidenceUploadOrchestrator(
        registry=attempts,
        storage=storage,
        transaction=transaction,
    )
    try:
        attempt_id, provider_evidence = await orchestrator.upload(
            intent=intent,
            chunks=_request_chunks(request, content_length),
            actor_principal_id=actor_id,
            offer_id=offer_id,
            evidence_kind=evidence_kind.value,
        )
        # Re-inspect the exact provider object version outside Mongo. A HEAD
        # failure leaves PROVIDER_VERIFIED evidence unregistered for recovery.
        verified = await asyncio.to_thread(storage.inspect, intent, provider_evidence)
    except CandidateEvidenceUploadOrchestrationError as error:
        # An S3 provider rejection is a service/custody availability failure,
        # not invalid recruiter input. Never disguise it as 202, and never
        # authorize a candidate stage transition from this failed upload.
        status = (202 if error.uncertain else
                  503 if error.code == "UPLOAD_PROVIDER_INITIATION_REJECTED" else 422)
        raise HTTPException(status_code=status, detail=error.code) from error
    except CandidateEvidenceProviderError as error:
        status = 202 if error.uncertain else 503
        raise HTTPException(status_code=status, detail=error.code) from error

    metadata = CandidateEvidenceObjectMetadata(
        tenant_id=tenant_id,
        candidate_id=candidate_id,
        evidence_id=evidence_id,
        evidence_version_id=evidence_version_id,
        evidence_kind=evidence_kind,
        media_type=media_type,
        original_filename=original_filename,
        byte_length=verified.byte_length,
        content_digest_sha3_512=verified.content_digest_sha3_512,
        storage_provider_id=getattr(storage, "provider_id", "aws_s3"),
        storage_object_reference=verified.storage_object_reference,
        object_version_reference=verified.object_version_reference,
        provider_integrity_reference=verified.provider_integrity_reference,
        ingestion_reference=intent.ingestion_reference,
        created_at=datetime.now(timezone.utc),
        created_by_principal_id=actor_id,
        offer_id=offer_id,
    )

    def register_custody(tx):
        custody.register(
            metadata,
            actor_principal_id=actor_id,
            idempotency_key=f"evidence-upload:{attempt_id}",
            session=tx,
        )
        current = attempts.get(
            tenant_id=tenant_id, upload_attempt_id=attempt_id, session=tx,
        )
        updated = current.advance(
            status=UploadAttemptStatus.CUSTODY_REGISTERED,
            expected_revision=current.revision,
            occurred_at=datetime.now(timezone.utc),
        )
        attempts.transition(
            current, updated, expected_revision=current.revision,
            actor_principal_id=actor_id, session=tx,
        )
        return updated

    registered = _transaction(register_custody)
    return {
        "upload_attempt_id": attempt_id,
        "status": registered.status.value,
        "candidate_id": candidate_id,
        "evidence_id": evidence_id,
        "evidence_version_id": evidence_version_id,
        "byte_length": verified.byte_length,
        "content_digest_sha3_512": verified.content_digest_sha3_512,
        "custody_registered": True,
        "storage_provider_id": metadata.storage_provider_id,
    }


class CandidateEvidenceReconciliationRequest(BaseModel):
    """Exact immutable evidence coordinates; no provider, path or tenant input."""
    model_config = ConfigDict(extra="forbid", strict=True)
    evidence_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,255}$")
    evidence_version_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,255}$")


@router.post("/candidates/{candidate_id}/evidence/reconcile")
async def reconcile_candidate_evidence(
    candidate_id: str, body: CandidateEvidenceReconciliationRequest,
    context: TenantAuthorizationContext = Depends(_UPLOAD),
):
    """Recover one current authorized candidate/version without resubmitting bytes.

    Existing upload IAM is mandatory. The source transaction verifies candidate
    scope before provider access; bounded attempt queries include all five
    coordinates. No unknown multipart cleanup is permitted in this HTTP scope.
    Provider inspection occurs outside transactions; custody and attempt audit
    commit together. A separate authenticated GET must still verify readback.
    """
    _, database = _database()
    hiring, attempts, custody = _registries(database)
    _transaction(lambda tx: hiring.get_candidate(tenant_id=context.tenant_id,candidate_id=candidate_id,session=tx))
    storage = _storage()
    try:
        counters = await asyncio.to_thread(CandidateEvidenceUploadReconciler(
            registry=attempts,custody_registry=custody,storage=storage,transaction=_transaction,
            reconciliation_actor_principal_id=context.identity.identity_id,
            reconciliation_scope={"tenant_id":context.tenant_id,"candidate_id":candidate_id,
                "evidence_id":body.evidence_id,"evidence_version_id":body.evidence_version_id,
                "provider_id":getattr(storage,"provider_id","aws_s3")},
        ).run_once)
        def read_custody(tx):
            try:
                return custody.get(tenant_id=context.tenant_id,candidate_id=candidate_id,
                    evidence_id=body.evidence_id,evidence_version_id=body.evidence_version_id,session=tx)
            except CandidateEvidenceRegistryNotFound:
                return None
        metadata = _transaction(read_custody)
        if metadata is None:
            raise HTTPException(409,"CANDIDATE_EVIDENCE_RECONCILIATION_PENDING")
    except CandidateEvidenceRegistryNotFound as error:
        raise HTTPException(409,"CANDIDATE_EVIDENCE_RECONCILIATION_PENDING") from error
    except (CandidateEvidenceProviderError,CandidateEvidenceUploadReconciliationError) as error:
        raise HTTPException(503,"CANDIDATE_EVIDENCE_RECONCILIATION_UNAVAILABLE") from error
    if metadata.storage_provider_id != getattr(storage,"provider_id","aws_s3"):
        raise HTTPException(503,"CANDIDATE_EVIDENCE_CUSTODY_PROVIDER_UNAVAILABLE")
    return {"status":"RECONCILED","tenant_id":context.tenant_id,"candidate_id":candidate_id,
        "evidence_id":body.evidence_id,"evidence_version_id":body.evidence_version_id,"counters":counters}


@router.get("/candidates/{candidate_id}/evidence/{evidence_id}/{evidence_version_id}")
async def read_candidate_evidence(
    candidate_id: str,
    evidence_id: str,
    evidence_version_id: str,
    context: TenantAuthorizationContext = Depends(_READ),
):
    """Read exact-version evidence only after tenant-scoped custody and byte verification."""
    _, database = _database()
    _, _, custody = _registries(database)

    def load(tx):
        try:
            return custody.get(
                tenant_id=context.tenant_id,
                candidate_id=candidate_id,
                evidence_id=evidence_id,
                evidence_version_id=evidence_version_id,
                session=tx,
            )
        except CandidateEvidenceRegistryNotFound as error:
            raise HTTPException(status_code=404, detail="CANDIDATE_EVIDENCE_NOT_FOUND") from error

    metadata = _transaction(load)
    storage = _storage()
    if metadata.storage_provider_id != getattr(storage, "provider_id", "aws_s3"):
        raise HTTPException(503, "CANDIDATE_EVIDENCE_CUSTODY_PROVIDER_UNAVAILABLE")
    try:
        verified_file = await asyncio.to_thread(storage.read_verified_object, metadata)
    except CandidateEvidenceProviderError as error:
        raise HTTPException(status_code=503, detail=error.code) from error

    return StreamingResponse(
        iter(lambda: verified_file.read(64 * 1024), b""),
        media_type=metadata.media_type,
        headers={
            "Content-Length": str(metadata.byte_length),
            "Content-Disposition": "attachment",
            "Cache-Control": "no-store",
            "X-Content-Digest-SHA3-512": metadata.content_digest_sha3_512,
        },
        background=BackgroundTask(verified_file.close),
    )


__all__ = ["router", "upload_candidate_evidence", "read_candidate_evidence", "reconcile_candidate_evidence"]


# ARTIFACT: candidate_evidence_upload_router.py
# VERSION: v1.2.0-MANAGED-PROVIDER-READINESS
# AUTHORITY BOUNDARY: Existing exact-tenant EOS IAM and evidence custody only; candidate evidence is not candidate identity proof or accepted employment.
# TENANT POSTURE: Candidate, offer, evidence, attempt and provider scopes are exact-tenant bound; employer alternates apply only to canonical WILSY.
# FAIL-CLOSED POSTURE: Missing authorization, provider configuration, verified bytes, transaction or custody evidence never reports successful registration.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
