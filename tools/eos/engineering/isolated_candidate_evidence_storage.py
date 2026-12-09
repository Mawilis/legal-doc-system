"""
TITLE: WILSY Isolated Candidate Evidence AES-GCM Mongo Custody
VERSION: v1.0.0-ISOLATED-BINARY-ENCRYPTED-CUSTODY
AUTHORITY: WILSY OS Engineering synthetic HR only
EPITOME: Provide encrypted, exact-tenant candidate evidence for a managed local HR test process without AWS credentials or unprotected bytes.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/isolated_candidate_evidence_storage.py
COLLABORATION / OWNERSHIP: Candidate evidence storage port, EOS governed registry, isolated HR runner.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.0-ISOLATED-BINARY-ENCRYPTED-CUSTODY adds separately opted-in local Mongo AES256-GCM custody with externally protected key and verified readback; no production S3 substitution.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic only; ciphertext in replica-set collection, key in an explicitly configured mode-0600 local file; all reads authenticate AAD, SHA3 and exact source scope.
TENANT BOUNDARY: Hard managed HR isolated test admission and exact tenant/candidate/evidence/version/fingerprint.
AUTHORITY BOUNDARY: Source EOS IAM remains mandatory, never issues candidate or employment authority.
FINANCIAL AUTHORITY BOUNDARY: No financial operations.
TRANSACTION BOUNDARY: No business mutation except encrypted binary storage outside Mongo business transaction, followed by existing governed metadata registry.
FAIL-CLOSED POSTURE: Key absence or loss, provider mismatch, incomplete upload, tampering or scope mismatch returns failure and prevents screening.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import secrets
import stat
from typing import Any

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from tools.eos.engineering.isolated_applicant_kms import isolated_applicant_crypto_admitted
from tools.eos.saas.hr.candidate_evidence_s3_storage_adapter import CandidateEvidenceS3Error
from tools.eos.saas.hr.candidate_evidence_storage import (
    MAX_CHUNK_BYTES, CandidateEvidenceBinaryObjectEvidence,
    CandidateEvidenceWriteIntent, CandidateEvidenceWriteSession,
)
PROVIDER_ID = "isolated_aesgcm_mongo"
COLLECTION = "wilsy_hr_isolated_candidate_evidence_ciphertexts"


def _deny(code: str) -> None:
    raise CandidateEvidenceS3Error(code)


def isolated_evidence_admitted(environ: dict[str, str] | None = None) -> bool:
    env = os.environ if environ is None else environ
    return (
        isolated_applicant_crypto_admitted(env)
        and env.get("WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER") == "ISOLATED_AESGCM_MONGO"
    )


def read_local_key(path: str, *, environ: dict[str, str] | None = None) -> bytes:
    if not isolated_evidence_admitted(environ):
        _deny("CANDIDATE_EVIDENCE_ISOLATED_SCOPE_DENIED")
    file = Path(path)
    if not file.is_absolute() or file.is_symlink() or not file.is_file():
        _deny("CANDIDATE_EVIDENCE_ISOLATED_KEY_NOT_FOUND")
    st = file.stat()
    if (st.st_uid != os.getuid() or stat.S_IMODE(st.st_mode) != 0o600
            or st.st_size != 32):
        _deny("CANDIDATE_EVIDENCE_ISOLATED_KEY_CUSTODY_UNVERIFIED")
    key = file.read_bytes()
    if len(key) != 32:
        _deny("CANDIDATE_EVIDENCE_ISOLATED_KEY_INVALID")
    return key


def _reference(intent: CandidateEvidenceWriteIntent) -> str:
    values = "|".join((
        intent.tenant_id, intent.candidate_id, intent.evidence_id,
        intent.evidence_version_id, intent.ingestion_reference,
    ))
    return "ISOLATED-" + hashlib.sha3_256(values.encode()).hexdigest()


def _aad(fingerprint: str, reference: str, part: int) -> bytes:
    return json.dumps([PROVIDER_ID, fingerprint, reference, part],
                      separators=(",", ":")).encode()


class IsolatedCandidateEvidenceStorage:
    provider_id = PROVIDER_ID

    def __init__(self, collection: Any, key: bytes, *, environ: dict[str, str] | None = None):
        if not isolated_evidence_admitted(environ):
            _deny("CANDIDATE_EVIDENCE_ISOLATED_SCOPE_DENIED")
        if not isinstance(key, bytes) or len(key) != 32:
            _deny("CANDIDATE_EVIDENCE_ISOLATED_KEY_INVALID")
        self.collection = collection
        self._cipher = AESGCM(key)

    def begin(self, intent: CandidateEvidenceWriteIntent) -> CandidateEvidenceWriteSession:
        if type(intent) is not CandidateEvidenceWriteIntent:
            _deny("CANDIDATE_EVIDENCE_ISOLATED_INTENT_INVALID")
        reference = _reference(intent)
        session = CandidateEvidenceWriteSession(
            intent=intent, provider_upload_id="ISOU-" + secrets.token_hex(16),
            provider_object_key=reference,
            storage_object_reference=reference,
            created_at=datetime.now(timezone.utc),
        )
        doc = {
            "_id":reference, "state":"INCOMPLETE", "fingerprint":intent.fingerprint,
            "tenant_id":intent.tenant_id, "candidate_id":intent.candidate_id,
            "evidence_id":intent.evidence_id, "evidence_version_id":intent.evidence_version_id,
            "ingestion_reference":intent.ingestion_reference,
            "upload_id":session.provider_upload_id,
            "parts":0, "byte_length":0,
        }
        try:
            self.collection.insert_one(doc)
        except Exception as error:
            raise CandidateEvidenceS3Error("CANDIDATE_EVIDENCE_ISOLATED_INIT_FAILED") from error
        return session

    def write_chunk(self, session: CandidateEvidenceWriteSession, chunk: bytes) -> int:
        if (type(session) is not CandidateEvidenceWriteSession or session.closed
                or not isinstance(chunk, bytes) or not 1 <= len(chunk) <= MAX_CHUNK_BYTES
                or session.bytes_written + len(chunk) > session.intent.admitted_max_content_length):
            _deny("CANDIDATE_EVIDENCE_ISOLATED_PART_INVALID")
        number = len(session.parts) + 1
        nonce = secrets.token_bytes(12)
        ciphertext = self._cipher.encrypt(nonce, chunk, _aad(
            session.intent.fingerprint, session.storage_object_reference, number))
        try:
            self.collection.insert_one({
                "_id": session.storage_object_reference + ":part:" + str(number),
                "reference": session.storage_object_reference,
                "upload_id": session.provider_upload_id,
                "part_number": number, "nonce":nonce, "ciphertext":ciphertext,
            })
        except Exception as error:
            raise CandidateEvidenceS3Error("CANDIDATE_EVIDENCE_ISOLATED_PART_UNAVAILABLE", uncertain=True) from error
        digest = hashlib.sha3_256(ciphertext).hexdigest()
        session.parts.append({"PartNumber":number, "ETag":digest, "length":len(chunk)})
        session.bytes_written += len(chunk)
        session.hasher.update(chunk)
        return session.bytes_written

    def complete(self, session: CandidateEvidenceWriteSession) -> CandidateEvidenceBinaryObjectEvidence:
        if (type(session) is not CandidateEvidenceWriteSession or session.closed
                or not session.parts or session.bytes_written <= 0):
            _deny("CANDIDATE_EVIDENCE_ISOLATED_SESSION_INVALID")
        digest = session.hasher.hexdigest()
        integrity = hashlib.sha3_256((session.intent.fingerprint + digest
                                    + session.provider_upload_id).encode()).hexdigest()
        try:
            changed = self.collection.update_one(
                {"_id":session.storage_object_reference, "state":"INCOMPLETE",
                 "upload_id":session.provider_upload_id,
                 "fingerprint":session.intent.fingerprint},
                {"$set":{"state":"COMPLETE", "parts":len(session.parts),
                         "byte_length":session.bytes_written,
                         "digest":digest, "integrity":integrity}},
            )
            if changed.modified_count != 1:
                _deny("CANDIDATE_EVIDENCE_ISOLATED_COMPLETION_CONFLICT")
        except CandidateEvidenceS3Error:
            raise
        except Exception as error:
            raise CandidateEvidenceS3Error("CANDIDATE_EVIDENCE_ISOLATED_COMPLETION_UNCERTAIN",
                                            uncertain=True) from error
        session.closed = True
        proof = CandidateEvidenceBinaryObjectEvidence(
            intent_fingerprint=session.intent.fingerprint,
            storage_object_reference=session.storage_object_reference,
            object_version_reference=session.provider_upload_id,
            provider_integrity_reference=integrity,
            byte_length=session.bytes_written,
            content_digest_sha3_512=digest,
            completed_at=datetime.now(timezone.utc),
        )
        self.inspect(session.intent, proof)
        return proof

    def _verified_bytes(self, reference: str, fingerprint: str,
                        upload_id: str, digest: str, integrity: str,
                        byte_length: int) -> bytes:
        doc = self.collection.find_one({"_id":reference, "state":"COMPLETE",
                                        "fingerprint":fingerprint, "upload_id":upload_id,
                                        "digest":digest, "integrity":integrity,
                                        "byte_length":byte_length})
        if not doc or not isinstance(doc.get("parts"), int) or not 1 <= doc["parts"] <= 1000:
            _deny("CANDIDATE_EVIDENCE_ISOLATED_MANIFEST_UNVERIFIED")
        chunks = []
        try:
            for number in range(1, doc["parts"] + 1):
                part = self.collection.find_one({"_id":reference+":part:"+str(number),
                                                 "reference":reference,
                                                 "upload_id":upload_id,
                                                 "part_number":number})
                if part is None:
                    _deny("CANDIDATE_EVIDENCE_ISOLATED_PART_MISSING")
                chunks.append(self._cipher.decrypt(
                    bytes(part["nonce"]), bytes(part["ciphertext"]),
                    _aad(fingerprint, reference, number),
                ))
        except CandidateEvidenceS3Error:
            raise
        except Exception as error:
            raise CandidateEvidenceS3Error("CANDIDATE_EVIDENCE_ISOLATED_AUTHENTICATION_FAILED") from error
        raw = b"".join(chunks)
        if len(raw) != byte_length or hashlib.sha3_512(raw).hexdigest() != digest:
            _deny("CANDIDATE_EVIDENCE_ISOLATED_DIGEST_MISMATCH")
        return raw

    def inspect(self, intent: CandidateEvidenceWriteIntent,
                evidence: CandidateEvidenceBinaryObjectEvidence) -> CandidateEvidenceBinaryObjectEvidence:
        if (type(intent) is not CandidateEvidenceWriteIntent
                or type(evidence) is not CandidateEvidenceBinaryObjectEvidence
                or evidence.intent_fingerprint != intent.fingerprint
                or evidence.storage_object_reference != _reference(intent)):
            _deny("CANDIDATE_EVIDENCE_ISOLATED_SCOPE_MISMATCH")
        self._verified_bytes(
            evidence.storage_object_reference, intent.fingerprint,
            evidence.object_version_reference, evidence.content_digest_sha3_512,
            evidence.provider_integrity_reference, evidence.byte_length,
        )
        return evidence

    def read_verified_object(self, metadata: Any) -> io.BytesIO:
        if getattr(metadata, "storage_provider_id", None) != PROVIDER_ID:
            _deny("CANDIDATE_EVIDENCE_ISOLATED_PROVIDER_MISMATCH")
        doc = self.collection.find_one({
            "_id":metadata.storage_object_reference,
            "tenant_id":metadata.tenant_id,
            "candidate_id":metadata.candidate_id,
            "evidence_id":metadata.evidence_id,
            "evidence_version_id":metadata.evidence_version_id,
        })
        if not doc:
            _deny("CANDIDATE_EVIDENCE_ISOLATED_SCOPE_MISMATCH")
        raw = self._verified_bytes(
            metadata.storage_object_reference, doc["fingerprint"],
            metadata.object_version_reference, metadata.content_digest_sha3_512,
            metadata.provider_integrity_reference, metadata.byte_length,
        )
        return io.BytesIO(raw)

    def abort(self, session: CandidateEvidenceWriteSession) -> None:
        if type(session) is not CandidateEvidenceWriteSession or session.closed:
            _deny("CANDIDATE_EVIDENCE_ISOLATED_SESSION_INVALID")
        doc = self.collection.find_one({"_id":session.storage_object_reference,
                                        "upload_id":session.provider_upload_id,
                                        "state":"INCOMPLETE"})
        if not doc:
            _deny("CANDIDATE_EVIDENCE_ISOLATED_ABORT_DENIED")
        self.collection.delete_many({"reference":session.storage_object_reference,
                                     "upload_id":session.provider_upload_id})
        self.collection.delete_one({"_id":session.storage_object_reference,
                                    "upload_id":session.provider_upload_id,
                                    "state":"INCOMPLETE"})
        session.closed = True

# ARTIFACT: tools/eos/engineering/isolated_candidate_evidence_storage.py
# VERSION: v1.0.0-ISOLATED-BINARY-ENCRYPTED-CUSTODY
# AUTHORITY BOUNDARY: Local isolated test only; no production custody.
# TENANT POSTURE: Exact authenticated synthetic tenant, evidence and version.
# FAIL-CLOSED POSTURE: Key absence, scope mismatch or ciphertext modification denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
