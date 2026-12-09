"""TITLE: WILSY Candidate Evidence Governed Provider-Neutral Upload Orchestrator
VERSION: v1.1.0-EXACT-PROVIDER-EVIDENCE-ID
AUTHORITY: Python EOS transactional candidate evidence custody.
EPITOME: Persist upload attempt before provider initiation, store exact provider identity and verify bytes before governed custody.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_evidence_upload_orchestrator.py
COLLABORATION / OWNERSHIP: Candidate evidence upload router, S3 storage, isolated synthetic storage and Mongo attempt registry.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.1.0-EXACT-PROVIDER-EVIDENCE-ID records the real storage port provider id for exact source custody, preserving S3 as default and requiring explicit synthetic scope separately.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Bytes remain within authorized provider custody, not the attempt ledger; no plaintext logs.
TENANT BOUNDARY: Exact tenant, candidate, evidence version, and ingestion scope.
AUTHORITY BOUNDARY: No independent employee admission, IAM or candidate stage authority.
FINANCIAL AUTHORITY BOUNDARY: No financial operations.
TRANSACTION BOUNDARY: Mongo attempt events committed outside provider calls and verified independently.
FAIL-CLOSED POSTURE: Uncertain or missing provider confirmation cannot become registered custody.

Mongo transactions are caller-owned and never span network calls. Upload
INITIATING is committed before provider access. Missing final confirmation
remains an explicit unresolved state.
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Any, AsyncIterable, Callable
import uuid

from tools.eos.saas.hr.candidate_evidence_storage import (
    MAX_CHUNK_BYTES,
    MAX_OBJECT_BYTES,
    CandidateEvidenceBinaryObjectEvidence,
    CandidateEvidenceWriteIntent,
)
from tools.eos.saas.hr.candidate_evidence_upload_attempt_registry import (
    CandidateEvidenceUploadAttempt,
    CandidateEvidenceUploadAttemptRegistry,
    UploadAttemptStatus,
)
from tools.eos.saas.hr.candidate_evidence_s3_storage_adapter import (
    PROVIDER_ID,
    CandidateEvidenceS3Error,
)

_TARGET_PART_BYTES = 8 * 1024 * 1024


class CandidateEvidenceUploadOrchestrationError(RuntimeError):
    def __init__(self, code: str, *, uncertain: bool = False):
        self.code = code
        self.uncertain = uncertain
        super().__init__(code)


class CandidateEvidenceUploadOrchestrator:
    """Coordinates a durable attempt registry and provider storage port.

    transaction(callback) must execute callback(session) in a committed
    replica-set transaction. It must not retain a transaction while provider
    calls or request streaming are in progress.
    """

    def __init__(
        self,
        *,
        registry: CandidateEvidenceUploadAttemptRegistry,
        storage: Any,
        transaction: Callable[[Callable[[Any], Any]], Any],
        clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
        id_factory: Callable[[], str] = lambda: "UPL-" + uuid.uuid4().hex,
    ):
        self._registry = registry
        self._storage = storage
        self._transaction = transaction
        self._clock = clock
        self._id_factory = id_factory

    def _create_pending(self, intent: CandidateEvidenceWriteIntent, attempt_id: str,
                        actor_id: str, offer_id: str | None, evidence_kind: str | None) -> CandidateEvidenceUploadAttempt:
        now = self._clock()
        pending = CandidateEvidenceUploadAttempt(
            tenant_id=intent.tenant_id,
            upload_attempt_id=attempt_id,
            candidate_id=intent.candidate_id,
            evidence_id=intent.evidence_id,
            evidence_version_id=intent.evidence_version_id,
            ingestion_reference=intent.ingestion_reference,
            intent_fingerprint=intent.fingerprint,
            provider_id=getattr(self._storage, "provider_id", PROVIDER_ID),
            provider_upload_id=None,
            provider_object_reference=None,
            status=UploadAttemptStatus.INITIATING,
            revision=1,
            created_at=now,
            updated_at=now,
            offer_id=offer_id,
            actor_principal_id=actor_id,
            evidence_kind=evidence_kind,
            media_type=intent.media_type,
            original_filename=intent.original_filename,
            admitted_max_content_length=intent.admitted_max_content_length,
        )
        return self._transaction(lambda session: self._registry.create(pending, session=session))

    def _advance(self, *, tenant_id: str, attempt_id: str, actor_id: str,
                 status: UploadAttemptStatus, **changes: Any) -> CandidateEvidenceUploadAttempt:
        def command(session: Any):
            current = self._registry.get(
                tenant_id=tenant_id, upload_attempt_id=attempt_id, session=session,
            )
            updated = current.advance(
                status=status, expected_revision=current.revision,
                occurred_at=self._clock(), **changes,
            )
            return self._registry.transition(
                current, updated, expected_revision=current.revision,
                actor_principal_id=actor_id, session=session,
            )
        return self._transaction(command)

    async def upload(
        self,
        *,
        intent: CandidateEvidenceWriteIntent,
        chunks: AsyncIterable[bytes],
        actor_principal_id: str,
        offer_id: str | None = None,
        evidence_kind: str | None = None,
    ) -> tuple[str, CandidateEvidenceBinaryObjectEvidence]:
        if not actor_principal_id or actor_principal_id != actor_principal_id.strip():
            raise CandidateEvidenceUploadOrchestrationError("UPLOAD_ACTOR_REQUIRED")
        attempt_id = self._id_factory()
        # Commit this record before S3 is contacted. A process crash from this
        # point forward leaves a durable item for reconciliation.
        self._create_pending(intent, attempt_id, actor_principal_id, offer_id, evidence_kind)

        try:
            session = await asyncio.to_thread(self._storage.begin, intent)
        except CandidateEvidenceS3Error as error:
            # A provider-reported definitive rejection (e.g. S3 AccessDenied)
            # cannot have registered candidate custody. Do not manufacture an
            # ambiguous acknowledgement that causes a speculative GET 404.
            # Preserve INITIATING for durable audit/recovery without claiming
            # the provider accepted a multipart session.
            raise CandidateEvidenceUploadOrchestrationError(
                "UPLOAD_PROVIDER_INITIATION_UNCERTAIN" if error.uncertain
                else "UPLOAD_PROVIDER_INITIATION_REJECTED",
                uncertain=error.uncertain,
            ) from error
        except Exception as error:
            # A lost transport acknowledgement genuinely may be ambiguous.
            # Preserve INITIATING and require operator reconciliation.
            raise CandidateEvidenceUploadOrchestrationError(
                "UPLOAD_PROVIDER_INITIATION_UNCERTAIN", uncertain=True,
            ) from error

        self._advance(
            tenant_id=intent.tenant_id, attempt_id=attempt_id,
            actor_id=actor_principal_id, status=UploadAttemptStatus.INITIATED,
            provider_upload_id=session.provider_upload_id,
            provider_object_reference=session.storage_object_reference,
        )

        total = 0
        buffer = bytearray()
        try:
            async for incoming in chunks:
                if not isinstance(incoming, bytes) or not incoming:
                    raise CandidateEvidenceUploadOrchestrationError("UPLOAD_CHUNK_INVALID")
                if len(incoming) > MAX_CHUNK_BYTES:
                    raise CandidateEvidenceUploadOrchestrationError("UPLOAD_CHUNK_LIMIT_EXCEEDED")
                total += len(incoming)
                if total > min(intent.admitted_max_content_length, MAX_OBJECT_BYTES):
                    raise CandidateEvidenceUploadOrchestrationError("UPLOAD_OBJECT_LIMIT_EXCEEDED")
                buffer.extend(incoming)
                while len(buffer) >= _TARGET_PART_BYTES:
                    part = bytes(buffer[:_TARGET_PART_BYTES])
                    del buffer[:_TARGET_PART_BYTES]
                    await self._write_part(session, part, intent, attempt_id, actor_principal_id)
            if buffer:
                await self._write_part(session, bytes(buffer), intent, attempt_id, actor_principal_id)
            if total <= 0:
                raise CandidateEvidenceUploadOrchestrationError("UPLOAD_EMPTY_OBJECT")
        except Exception as error:
            try:
                await asyncio.to_thread(self._storage.abort, session)
                self._advance(
                    tenant_id=intent.tenant_id, attempt_id=attempt_id,
                    actor_id=actor_principal_id, status=UploadAttemptStatus.ABORTED,
                    failure_code=getattr(error, "code", "UPLOAD_STREAM_FAILED"),
                )
            except Exception:
                # Preserve the original failure; durable INITIATED/PARTS state
                # remains available for provider-side reconciliation.
                pass
            if isinstance(error, CandidateEvidenceUploadOrchestrationError):
                raise
            raise CandidateEvidenceUploadOrchestrationError("UPLOAD_STREAM_FAILED") from error

        try:
            evidence = await asyncio.to_thread(self._storage.complete, session)
        except CandidateEvidenceS3Error as error:
            if error.uncertain:
                self._advance(
                    tenant_id=intent.tenant_id, attempt_id=attempt_id,
                    actor_id=actor_principal_id,
                    status=UploadAttemptStatus.COMPLETION_UNCERTAIN,
                    failure_code=error.code,
                )
                raise CandidateEvidenceUploadOrchestrationError(
                    "UPLOAD_COMPLETION_UNCERTAIN", uncertain=True,
                ) from error
            raise CandidateEvidenceUploadOrchestrationError(error.code) from error
        except Exception as error:
            self._advance(
                tenant_id=intent.tenant_id, attempt_id=attempt_id,
                actor_id=actor_principal_id,
                status=UploadAttemptStatus.COMPLETION_UNCERTAIN,
                failure_code="PROVIDER_COMPLETION_UNCERTAIN",
            )
            raise CandidateEvidenceUploadOrchestrationError(
                "UPLOAD_COMPLETION_UNCERTAIN", uncertain=True,
            ) from error

        if evidence.byte_length != total or evidence.intent_fingerprint != intent.fingerprint:
            self._advance(
                tenant_id=intent.tenant_id, attempt_id=attempt_id,
                actor_id=actor_principal_id,
                status=UploadAttemptStatus.COMPLETION_UNCERTAIN,
                failure_code="PROVIDER_COMPLETION_OBSERVATION_MISMATCH",
            )
            raise CandidateEvidenceUploadOrchestrationError(
                "UPLOAD_COMPLETION_UNCERTAIN", uncertain=True,
            )
        self._advance(
            tenant_id=intent.tenant_id, attempt_id=attempt_id,
            actor_id=actor_principal_id, status=UploadAttemptStatus.PROVIDER_VERIFIED,
            byte_length=evidence.byte_length,
            object_version_reference=evidence.object_version_reference,
            content_digest_sha3_512=evidence.content_digest_sha3_512,
            provider_integrity_reference=evidence.provider_integrity_reference,
        )
        return attempt_id, evidence

    async def _write_part(self, session: Any, part: bytes,
                         intent: CandidateEvidenceWriteIntent, attempt_id: str,
                         actor_id: str) -> None:
        await asyncio.to_thread(self._storage.write_chunk, session, part)
        persisted_parts = tuple(
            {"part_number": item["PartNumber"], "etag": item["ETag"], "length": item["length"]}
            for item in session.parts
        )
        self._advance(
            tenant_id=intent.tenant_id, attempt_id=attempt_id,
            actor_id=actor_id, status=UploadAttemptStatus.PARTS_UPLOADED,
            parts=persisted_parts, byte_length=session.bytes_written,
        )


__all__ = [
    "CandidateEvidenceUploadOrchestrationError",
    "CandidateEvidenceUploadOrchestrator",
]

# ARTIFACT: tools/eos/saas/hr/candidate_evidence_upload_orchestrator.py
# VERSION: v1.1.0-EXACT-PROVIDER-EVIDENCE-ID
# AUTHORITY BOUNDARY: Existing EOS authorized upstream transactions only.
# TENANT POSTURE: Exact tenant scoped existing attempt record and storage.
# FAIL-CLOSED POSTURE: No custody is claimed without verified provider evidence.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
