"""TITLE: Persistent isolated candidate evidence custody adapter.
VERSION: v1.3.0-AUTHORITY-SOURCE-SEPARATION
AUTHORITY: Explicit Engineering synthetic runtime capability; EOS owns custody and IAM.
EPITOME: Preserve authenticated synthetic document bytes across process restarts without AWS credentials or plaintext temporary files.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/isolated_candidate_evidence_storage.py
COLLABORATION / OWNERSHIP: Candidate evidence router, upload orchestrator and reconciler; Engineering browser runner.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.3.0-AUTHORITY-SOURCE-SEPARATION keeps the restored practice Mongo binding in a dedicated provider environment variable while EOS authentication remains on its governed canonical database; the provider never selects or reads the authentication source.
HISTORICAL CHANGELOG: v1.2.0-MANAGED-AWS-CREDENTIAL-SCOPE separates local evidence-provider admission from AWS authentication: the provider requires an explicit cloud-access-denied marker and never hides the AWS CLI configuration used by the authorized MFA/KMS/CIPC launcher.
CHANGELOG: v1.1.0-MANAGED-READINESS-PREFLIGHT adds a non-business encrypted write/read custody probe so managed HR cannot report READY before key, scope and storage admission are proven.
HISTORICAL CHANGELOG: v1.0.0-ENCRYPTED-PRACTICE-CUSTODY adds AES-256-GCM chunk and manifest custody, exclusive writes, durable keys, independent digest verification and exact synthetic admission.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Private ciphertext files only; no document bytes or identities in logs; no key rotation or missing-key replacement.
TENANT BOUNDARY: One explicitly bound synthetic tenant and isolated database per provider instance.
AUTHORITY BOUNDARY: Provider capability never registers custody, grants IAM or advances hiring.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; no financial execution.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import hmac
from io import BytesIO
import json
import os
from pathlib import Path
import re
import secrets
import stat
from typing import Any, Iterator
from urllib.parse import urlsplit

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

from tools.eos.saas.hr.candidate_evidence_storage import (
    MAX_CHUNK_BYTES, MAX_OBJECT_BYTES, CandidateEvidenceBinaryObjectEvidence,
    CandidateEvidenceWriteIntent, CandidateEvidenceWriteSession,
    CandidateEvidenceProviderError,
)

PROVIDER_ID = "isolated_local_aesgcm_v1"
_HEX = re.compile(r"^[a-f0-9]{128}$")
_SCHEMA = "WILSY-ISOLATED-CANDIDATE-BINARY/V1"


def _fail(code: str, *, uncertain: bool = False) -> None:
    raise CandidateEvidenceProviderError("CANDIDATE_EVIDENCE_LOCAL_" + code, uncertain=uncertain)


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def _digest(value: bytes) -> str:
    return hashlib.sha3_512(value).hexdigest()


def _private(info: os.stat_result, *, directory: bool = False) -> bool:
    return (info.st_uid == os.getuid()
            and (stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode))
            and stat.S_IMODE(info.st_mode) == (0o700 if directory else 0o600)
            and (directory or info.st_nlink == 1))


class IsolatedCandidateEvidenceStorage:
    """Implement the existing binary port with exact-scoped encrypted local bytes.

    Constructor callers must supply a private canonical root; runtime callers
    use from_environment. Provider IO owns no database transaction. Completed
    objects are immutable and abort never removes a sealed object. This is
    synthetic local custody, never S3/KMS or production certification.
    """
    provider_id = PROVIDER_ID

    def __init__(self, *, root: Path, tenant_id: str, database_name: str) -> None:
        """Open private custody and create a key only for a new, empty store.

        No existing key is rotated. A missing key in a populated store denies
        construction. Directory descriptors and O_NOFOLLOW prevent substitution.
        """
        if not re.fullmatch(r"browser-tenant-[a-f0-9]{32}", tenant_id):
            _fail("SYNTHETIC_TENANT_REQUIRED")
        if not re.fullmatch(r"wilsy_l8_8m_r3_[a-zA-Z0-9_-]{12,100}", database_name):
            _fail("ISOLATED_DATABASE_REQUIRED")
        if not root.is_absolute() or root.resolve() != root:
            _fail("PATH_DENIED")
        self.tenant_id, self.database_name, self._root = tenant_id, database_name, root
        # Parents are opened component by component with no symlink traversal.
        descriptor = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
        try:
            for index, part in enumerate(root.parts[1:]):
                if index == len(root.parts) - 2:
                    try:
                        os.mkdir(part, 0o700, dir_fd=descriptor)
                    except FileExistsError:
                        pass
                new = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
                os.close(descriptor)
                descriptor = new
            if not _private(os.fstat(descriptor), directory=True):
                _fail("DIRECTORY_CUSTODY_DENIED")
            entries = os.listdir(descriptor)
            if "key" not in entries:
                if entries:
                    _fail("EXISTING_STORE_KEY_MISSING")
                try:
                    fd = os.open("key", os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=descriptor)
                except FileExistsError:
                    pass  # Concurrent enrollment must read the winning complete key.
                else:
                    with os.fdopen(fd, "wb") as stream:
                        stream.write(secrets.token_bytes(32)); stream.flush(); os.fsync(stream.fileno())
                    os.fsync(descriptor)
            key = self._read(descriptor, "key", 32)
            if len(key) != 32:
                _fail("KEY_INVALID")
            self._cipher = AESGCM(key)
            # Bind this key/store to its database and tenant, without plaintext IDs.
            binding = _digest(_canonical([_SCHEMA, database_name, tenant_id])).encode()
            try:
                stored_binding = self._read(descriptor, "binding", 1024)
            except FileNotFoundError:
                if set(os.listdir(descriptor)) != {"key"}:
                    _fail("BINDING_MISSING")
                self._write(descriptor, "binding", self._encrypt(binding, b"binding"))
            else:
                if not hmac.compare_digest(self._decrypt(stored_binding, b"binding"), binding):
                    _fail("STORE_SCOPE_MISMATCH")
        except (OSError, InvalidTag, ValueError) as error:
            raise CandidateEvidenceProviderError("CANDIDATE_EVIDENCE_LOCAL_CUSTODY_UNAVAILABLE") from error
        finally:
            os.close(descriptor)

    @classmethod
    def from_environment(cls, *, database_name: str, environ: Any = None) -> IsolatedCandidateEvidenceStorage:
        """Admit only explicit isolated EOS with matching live DB and denied cloud custody.

        The launcher verifies the fixture and passes its exact scope. AWS
        authentication configuration remains visible to the authorized EOS
        runtime for MFA/KMS/CIPC checks, but this provider is explicitly
        prohibited from cloud storage and never performs an AWS call.
        """
        env = os.environ if environ is None else environ
        # Managed startup may run EOS against the governed Founder/tenant
        # source while the isolated provider proves custody against the
        # separately admitted restored practice Mongo instance. Never fall
        # back from an explicit provider URI to the EOS authority source.
        mongo_uri = env.get("WILSY_HR_CANDIDATE_EVIDENCE_MONGODB_URI", "")
        if not mongo_uri:
            mongo_uri = env.get("MONGODB_URI", "")
        mongo = urlsplit(mongo_uri)
        expected = env.get("WILSY_HR_CANDIDATE_EVIDENCE_DATABASE", "")
        if not (
            env.get("WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER") == PROVIDER_ID
            and env.get("WILSY_ENGINEERING_TEST_MODE") == "isolated"
            and env.get("WILSY_ENV") == "test" and env.get("ENV") == "development"
            and env.get("AWS_EC2_METADATA_DISABLED") == "true"
            and env.get("WILSY_HR_CANDIDATE_EVIDENCE_CLOUD_ACCESS") == "DENIED"
            and not any(env.get(k) for k in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN"))
            and mongo.scheme == "mongodb" and mongo.hostname == "127.0.0.1"
            and mongo.username is None and mongo.password is None
            and mongo.path == "/" + expected and expected == database_name
        ):
            _fail("RUNTIME_SCOPE_DENIED")
        raw_root = env.get("WILSY_HR_CANDIDATE_EVIDENCE_ROOT", "")
        if not raw_root:
            _fail("ROOT_REQUIRED")
        return cls(root=Path(raw_root), tenant_id=env.get("WILSY_HR_CANDIDATE_EVIDENCE_TENANT", ""), database_name=database_name)

    def preflight(self) -> dict[str, str]:
        """Prove private key custody and encrypted storage readback without business mutation.

        The probe is an opaque, temporary ciphertext file in the already admitted
        provider root. It is synchronously written, decrypted and digest-checked,
        then removed and fsynced. No candidate, evidence, Mongo, or custody
        registry record is created. A failure is deliberately raised so the
        managed EOS process cannot expose READY or accept an upload.
        """
        marker = secrets.token_bytes(32)
        name = ".readiness-" + secrets.token_hex(16)
        try:
            with self._directory() as root:
                self._write(root, name, self._encrypt(marker, b"readiness"))
                ciphertext = self._read(root, name, 4096)
                if not hmac.compare_digest(self._decrypt(ciphertext, b"readiness"), marker):
                    _fail("READINESS_READBACK_MISMATCH")
                os.unlink(name, dir_fd=root)
                os.fsync(root)
        except CandidateEvidenceProviderError:
            raise
        except (OSError, InvalidTag, ValueError) as error:
            raise CandidateEvidenceProviderError(
                "CANDIDATE_EVIDENCE_LOCAL_READINESS_UNAVAILABLE",
            ) from error
        return {
            "provider_id": PROVIDER_ID,
            "database_binding": self.database_name,
            "tenant_binding": self.tenant_id,
            "encryption_key_custody": "verified",
            "storage_readback": "verified",
        }

    @staticmethod
    def _read(fd: int, name: str, limit: int) -> bytes:
        handle = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
        with os.fdopen(handle, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not _private(info) or not 0 < info.st_size <= limit:
                _fail("FILE_CUSTODY_DENIED")
            result = stream.read(limit + 1)
            if len(result) != info.st_size:
                _fail("FILE_CHANGED")
            return result

    @staticmethod
    def _write(fd: int, name: str, payload: bytes) -> None:
        handle = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=fd)
        with os.fdopen(handle, "wb") as stream:
            stream.write(payload); stream.flush(); os.fsync(stream.fileno())
        os.fsync(fd)

    def _encrypt(self, payload: bytes, aad: bytes) -> bytes:
        nonce = secrets.token_bytes(12)
        return nonce + self._cipher.encrypt(nonce, payload, aad)

    def _decrypt(self, payload: bytes, aad: bytes) -> bytes:
        return self._cipher.decrypt(payload[:12], payload[12:], aad)

    @contextmanager
    def _directory(self, key: str | None = None) -> Iterator[int]:
        if key is not None and _HEX.fullmatch(key) is None:
            _fail("OBJECT_REFERENCE_INVALID")
        fd = os.open(self._root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            if not _private(os.fstat(fd), directory=True):
                _fail("DIRECTORY_CUSTODY_DENIED")
            if key is not None:
                child = os.open(key, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                os.close(fd); fd = child
                if not _private(os.fstat(fd), directory=True):
                    _fail("DIRECTORY_CUSTODY_DENIED")
            yield fd
        finally:
            os.close(fd)

    def object_key_for_scope(self, *, tenant_id: str, candidate_id: str, evidence_id: str,
                             evidence_version_id: str, ingestion_reference: str) -> str:
        """Derive a path-free opaque key; foreign tenant scope is always denied."""
        if tenant_id != self.tenant_id:
            _fail("TENANT_SCOPE_DENIED")
        return _digest(_canonical([_SCHEMA, self.database_name, tenant_id, candidate_id, evidence_id, evidence_version_id, ingestion_reference]))

    def storage_reference_for_scope(self, **scope: str) -> str:
        """Return the exact opaque provider reference used in canonical custody."""
        return self.object_key_for_scope(**scope)

    def _key(self, intent: CandidateEvidenceWriteIntent) -> str:
        return self.object_key_for_scope(**{name: getattr(intent, name) for name in ("tenant_id", "candidate_id", "evidence_id", "evidence_version_id", "ingestion_reference")})

    def begin(self, intent: CandidateEvidenceWriteIntent) -> CandidateEvidenceWriteSession:
        """Exclusively reserve an encrypted upload; never replace previous bytes."""
        key = self._key(intent)
        with self._directory() as root:
            try:
                os.mkdir(key, 0o700, dir_fd=root); os.fsync(root)
            except FileExistsError as error:
                raise CandidateEvidenceProviderError("CANDIDATE_EVIDENCE_LOCAL_OBJECT_EXISTS") from error
        session = CandidateEvidenceWriteSession(intent, secrets.token_hex(32), key, key, datetime.now(timezone.utc))
        with self._directory(key) as fd:
            self._write(fd, "intent", self._encrypt(_canonical({
                "intent": {field: getattr(intent, field) for field in intent.__dataclass_fields__},
                "upload_id": session.provider_upload_id, "created_at": session.created_at.isoformat(),
            }), (key + ":intent").encode()))
        return session

    def _intent(self, fd: int, key: str) -> dict[str, Any]:
        return json.loads(self._decrypt(self._read(fd, "intent", 16384), (key + ":intent").encode()))

    def _session(self, fd: int, session: CandidateEvidenceWriteSession) -> None:
        if session.closed or self._key(session.intent) != session.provider_object_key:
            _fail("SESSION_INVALID")
        source = self._intent(fd, session.provider_object_key)
        if source["upload_id"] != session.provider_upload_id or source["intent"]["fingerprint"] != session.intent.fingerprint:
            _fail("SESSION_SCOPE_MISMATCH")
        if "manifest" in os.listdir(fd):
            _fail("OBJECT_IMMUTABLE")

    def write_chunk(self, session: CandidateEvidenceWriteSession, chunk: bytes) -> int:
        """Encrypt each bounded part before any filesystem write; fsync progress."""
        if not isinstance(chunk, bytes) or not 0 < len(chunk) <= MAX_CHUNK_BYTES or session.bytes_written + len(chunk) > session.intent.admitted_max_content_length:
            _fail("CHUNK_LIMIT_EXCEEDED")
        index = len(session.parts) + 1
        if index > 10000:
            _fail("PART_LIMIT_EXCEEDED")
        key = session.provider_object_key
        with self._directory(key) as fd:
            self._session(fd, session)
            self._write(fd, f"part-{index:05d}", self._encrypt(chunk, f"{key}:part:{index}:{session.intent.fingerprint}".encode()))
        session.parts.append({"PartNumber": index, "ETag": _digest(chunk), "length": len(chunk)})
        session.bytes_written += len(chunk); session.hasher.update(chunk)
        return session.bytes_written

    def complete(self, session: CandidateEvidenceWriteSession) -> CandidateEvidenceBinaryObjectEvidence:
        """Seal completion then independently decrypt and hash every stored byte."""
        if session.bytes_written <= 0:
            _fail("EMPTY_OBJECT")
        key = session.provider_object_key
        with self._directory(key) as fd:
            self._session(fd, session)
            manifest = {"schema": _SCHEMA, "intent_fingerprint": session.intent.fingerprint,
                        "parts": session.parts, "byte_length": session.bytes_written,
                        "digest": session.hasher.hexdigest(), "completed_at": datetime.now(timezone.utc).isoformat()}
            try:
                self._write(fd, "manifest", self._encrypt(_canonical(manifest), (key + ":manifest").encode()))
            except OSError as error:
                raise CandidateEvidenceProviderError("CANDIDATE_EVIDENCE_LOCAL_COMPLETION_UNCERTAIN", uncertain=True) from error
        session.closed = True
        evidence, stream = self._verify(key, intent=session.intent)
        stream.close()
        return evidence

    def _verify(self, key: str, *, intent: CandidateEvidenceWriteIntent | None = None) -> tuple[CandidateEvidenceBinaryObjectEvidence, BytesIO]:
        stream = BytesIO()
        try:
            with self._directory(key) as fd:
                source = CandidateEvidenceWriteIntent(**self._intent(fd, key)["intent"])
                if self._key(source) != key or (intent is not None and source != intent):
                    _fail("OBJECT_SCOPE_MISMATCH")
                manifest = json.loads(self._decrypt(self._read(fd, "manifest", 4 * 1024 * 1024), (key + ":manifest").encode()))
                if manifest["schema"] != _SCHEMA or manifest["intent_fingerprint"] != source.fingerprint:
                    _fail("MANIFEST_INVALID")
                parts = manifest["parts"]
                if not isinstance(parts, list) or not 1 <= len(parts) <= 10000:
                    _fail("MANIFEST_INVALID")
                hasher = hashlib.sha3_512(); total = 0
                for index, part in enumerate(parts, 1):
                    if part["PartNumber"] != index:
                        _fail("PART_SEQUENCE_INVALID")
                    plaintext = self._decrypt(self._read(fd, f"part-{index:05d}", MAX_CHUNK_BYTES + 28), f"{key}:part:{index}:{source.fingerprint}".encode())
                    total += len(plaintext)
                    if not plaintext or total > min(source.admitted_max_content_length, MAX_OBJECT_BYTES) or len(plaintext) != part["length"] or not hmac.compare_digest(_digest(plaintext), part["ETag"]):
                        _fail("PART_INTEGRITY_MISMATCH")
                    hasher.update(plaintext); stream.write(plaintext)
                digest = hasher.hexdigest()
                if total != manifest["byte_length"] or not hmac.compare_digest(digest, manifest["digest"]):
                    _fail("DIGEST_MISMATCH")
                evidence = CandidateEvidenceBinaryObjectEvidence(source.fingerprint, key, key, _digest(_canonical(manifest)), total, digest, datetime.fromisoformat(manifest["completed_at"]))
                stream.seek(0)
                return evidence, stream
        except (OSError, InvalidTag, ValueError, KeyError, TypeError) as error:
            stream.close()
            raise CandidateEvidenceProviderError("CANDIDATE_EVIDENCE_LOCAL_INTEGRITY_UNAVAILABLE") from error
        except BaseException:
            stream.close(); raise

    def inspect(self, intent: CandidateEvidenceWriteIntent, evidence: CandidateEvidenceBinaryObjectEvidence) -> CandidateEvidenceBinaryObjectEvidence:
        """Independently verify exact scope, ciphertext, digest and completion evidence."""
        observed, stream = self._verify(self._key(intent), intent=intent); stream.close()
        if observed != evidence:
            _fail("OBSERVATION_MISMATCH")
        return observed

    def read_verified_object(self, metadata: Any) -> BytesIO:
        """Decrypt only exact canonical custody; return bounded memory, never a temp file."""
        if metadata.storage_provider_id != self.provider_id:
            _fail("PROVIDER_MISMATCH")
        key = self.object_key_for_scope(**{field: getattr(metadata, field) for field in ("tenant_id", "candidate_id", "evidence_id", "evidence_version_id", "ingestion_reference")})
        evidence, stream = self._verify(key)
        for name in ("storage_object_reference", "object_version_reference", "provider_integrity_reference", "byte_length", "content_digest_sha3_512"):
            if getattr(metadata, name) != getattr(evidence, name):
                stream.close(); _fail("CUSTODY_MISMATCH")
        return stream

    def abort(self, session: CandidateEvidenceWriteSession) -> None:
        """Abort only an unsealed exact upload; committed document bytes are retained."""
        key = self._key(session.intent)
        self.abort_provider_upload(key=key, upload_id=session.provider_upload_id)
        session.closed = True

    def list_multipart_uploads(self) -> list[dict[str, Any]]:
        """List at most 1000 unfinished uploads within this private tenant store."""
        result = []
        with self._directory() as root:
            keys = sorted(name for name in os.listdir(root) if _HEX.fullmatch(name))
        if len(keys) > 10000:
            _fail("STORE_INVENTORY_LIMIT")
        for key in keys:
            with self._directory(key) as fd:
                if "manifest" not in os.listdir(fd) and "intent" in os.listdir(fd):
                    source = self._intent(fd, key)
                    result.append({"key": key, "upload_id": source["upload_id"], "initiated_at": datetime.fromisoformat(source["created_at"])})
                    if len(result) > 1000:
                        _fail("UPLOAD_INVENTORY_LIMIT")
        return result

    def list_uploaded_parts(self, *, key: str, upload_id: str) -> tuple[dict[str, Any], ...]:
        """Inspect authenticated unfinished parts for governed reconciliation only."""
        result = []
        with self._directory(key) as fd:
            source = self._intent(fd, key)
            if source["upload_id"] != upload_id:
                _fail("SESSION_SCOPE_MISMATCH")
            fingerprint = source["intent"]["fingerprint"]
            for name in sorted(os.listdir(fd)):
                if re.fullmatch(r"part-[0-9]{5}", name):
                    index = int(name[5:])
                    payload = self._decrypt(self._read(fd, name, MAX_CHUNK_BYTES + 28), f"{key}:part:{index}:{fingerprint}".encode())
                    result.append({"PartNumber": index, "ETag": _digest(payload), "length": len(payload)})
        return tuple(result)

    def abort_provider_upload(self, *, key: str, upload_id: str) -> None:
        """Retire an unfinished upload durably without deleting any sealed object."""
        with self._directory(key) as fd:
            source = self._intent(fd, key)
            if source["upload_id"] != upload_id:
                _fail("SESSION_SCOPE_MISMATCH")
            if "manifest" in os.listdir(fd):
                _fail("OBJECT_IMMUTABLE")
            for name in os.listdir(fd):
                if re.fullmatch(r"part-[0-9]{5}", name):
                    os.unlink(name, dir_fd=fd)
            # Retain encrypted intent as provenance; prevent later completion.
            os.rename("intent", "aborted", src_dir_fd=fd, dst_dir_fd=fd); os.fsync(fd)

    def inspect_completed_attempt(self, **scope: str) -> CandidateEvidenceBinaryObjectEvidence | None:
        """Recover exact completion after lost acknowledgements; never invent custody."""
        intent_fingerprint = scope.pop("intent_fingerprint"); media_type = scope.pop("media_type")
        key = self.object_key_for_scope(**scope)
        try:
            with self._directory(key) as fd:
                if "manifest" not in os.listdir(fd):
                    return None
                source = self._intent(fd, key)["intent"]
                if source["fingerprint"] != intent_fingerprint or source["media_type"] != media_type:
                    _fail("RECONCILIATION_SCOPE_MISMATCH")
        except FileNotFoundError:
            return None
        evidence, stream = self._verify(key); stream.close()
        return evidence

# ARTIFACT: isolated_candidate_evidence_storage.py
# VERSION: v1.3.0-AUTHORITY-SOURCE-SEPARATION
# AUTHORITY BOUNDARY: Provider capability only; canonical EOS IAM and custody remain mandatory.
# TENANT POSTURE: Exact explicitly admitted synthetic tenant and database.
# FAIL-CLOSED POSTURE: Missing key, scope, completion, digest or ciphertext denies success; no production fallback.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
