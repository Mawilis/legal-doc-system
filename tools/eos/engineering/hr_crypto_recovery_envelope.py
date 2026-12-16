"""WILSY OS encrypted synthetic HR custody recovery envelope.

TITLE: WILSY Engineering HR cryptographic recovery envelope
VERSION: v1.0.0-ENCRYPTED-DEPENDENT-CUSTODY
AUTHORITY: Local Engineering practice recovery only.
EPITOME: Encrypt dependent synthetic custody manifests for checkpoint transfer
    without exposing key bytes in checkpoint metadata, logs, Git or browsers.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/hr_crypto_recovery_envelope.py
COLLABORATION / OWNERSHIP: Managed HR checkpoint capture/restoration and applicant recovery router.
CERTIFICATION / UPDATE DATE: 2026-12-16
CHANGELOG: v1.0.0-ENCRYPTED-DEPENDENT-CUSTODY adds versioned AES-GCM envelopes,
    passphrase-bound key derivation, exact tenant/database/source binding,
    tamper detection and cross-scope rejection.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Key material exists only in caller memory and the
    authenticated encrypted payload; clear metadata contains no secrets.
TENANT BOUNDARY: Disposable loopback HR practice database and exact tenant only.
AUTHORITY BOUNDARY: Custody transport only; it grants no IAM or lifecycle authority.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS remains exclusive for finance.
FAIL-CLOSED POSTURE: Invalid passphrase, envelope, binding, version or digest denies restoration.
"""
from __future__ import annotations

from dataclasses import dataclass
import base64
import hashlib
import hmac
import json
import re
import secrets
from typing import Mapping

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

MAGIC = b"WILSY-HR-CRYPTO-ENVELOPE/V1\x00"
SCHEMA = "WILSY-ENGINEERING-HR-CRYPTO-CUSTODY/V1"
_DATABASE = re.compile(r"^wilsy_l8_8m_r3_engineering_[a-f0-9]{20,32}$")
_TENANT = re.compile(r"^browser-tenant-[a-f0-9]{32}$")
_HEX_512 = re.compile(r"^[a-f0-9]{128}$")
_SALT_BYTES = 16
_NONCE_BYTES = 12


class RecoveryEnvelopeError(ValueError):
    """Stable non-secret envelope failure."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class RecoveryBinding:
    """Exact practice scope required for envelope creation and restoration."""

    tenant_id: str
    database_name: str
    source_revision: str

    def __post_init__(self) -> None:
        if _TENANT.fullmatch(self.tenant_id) is None:
            raise RecoveryEnvelopeError("HR_RECOVERY_TENANT_INVALID")
        if _DATABASE.fullmatch(self.database_name) is None:
            raise RecoveryEnvelopeError("HR_RECOVERY_DATABASE_INVALID")
        if re.fullmatch(r"[a-f0-9]{40}", self.source_revision) is None:
            raise RecoveryEnvelopeError("HR_RECOVERY_SOURCE_REVISION_INVALID")


def _derive(passphrase: str, salt: bytes) -> bytes:
    if not isinstance(passphrase, str) or len(passphrase) < 16:
        raise RecoveryEnvelopeError("HR_RECOVERY_PASSPHRASE_INVALID")
    try:
        return Scrypt(salt=salt, length=32, n=2**15, r=8, p=1).derive(passphrase.encode("utf-8"))
    except (TypeError, ValueError) as error:
        raise RecoveryEnvelopeError("HR_RECOVERY_PASSPHRASE_INVALID") from error


def _aad(binding: RecoveryBinding) -> bytes:
    return json.dumps({"schema": SCHEMA, "tenant_id": binding.tenant_id,
                       "database_name": binding.database_name,
                       "source_revision": binding.source_revision}, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def _payload(binding: RecoveryBinding, custody: Mapping[str, bytes | str]) -> bytes:
    if not isinstance(custody, Mapping) or not custody:
        raise RecoveryEnvelopeError("HR_RECOVERY_CUSTODY_EMPTY")
    encoded: dict[str, str] = {}
    for name, value in custody.items():
        if not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9_]{1,63}", name):
            raise RecoveryEnvelopeError("HR_RECOVERY_CUSTODY_LABEL_INVALID")
        if isinstance(value, bytes):
            if not value or len(value) > 4096:
                raise RecoveryEnvelopeError("HR_RECOVERY_CUSTODY_VALUE_INVALID")
            encoded[name] = base64.b64encode(value).decode("ascii")
        elif isinstance(value, str):
            if not value or len(value) > 4096:
                raise RecoveryEnvelopeError("HR_RECOVERY_CUSTODY_VALUE_INVALID")
            encoded[name] = value
        else:
            raise RecoveryEnvelopeError("HR_RECOVERY_CUSTODY_VALUE_INVALID")
    body = {
        "schema": SCHEMA,
        "tenant_id": binding.tenant_id,
        "database_name": binding.database_name,
        "source_revision": binding.source_revision,
        "custody": encoded,
    }
    return json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")


def seal(binding: RecoveryBinding, custody: Mapping[str, bytes | str], passphrase: str) -> bytes:
    """Encrypt a complete dependent-custody manifest with authenticated scope metadata."""
    plain = _payload(binding, custody)
    salt, nonce = secrets.token_bytes(_SALT_BYTES), secrets.token_bytes(_NONCE_BYTES)
    encrypted = AESGCM(_derive(passphrase, salt)).encrypt(nonce, plain, _aad(binding))
    metadata = {
        "schema": SCHEMA,
        "tenant_id": binding.tenant_id,
        "database_name": binding.database_name,
        "source_revision": binding.source_revision,
        "salt": base64.b64encode(salt).decode("ascii"),
        "nonce": base64.b64encode(nonce).decode("ascii"),
        "ciphertext_sha3_512": hashlib.sha3_512(encrypted).hexdigest(),
    }
    header = json.dumps(metadata, sort_keys=True, separators=(",", ":")).encode("utf-8")
    if len(header) > 4096:
        raise RecoveryEnvelopeError("HR_RECOVERY_HEADER_TOO_LARGE")
    return MAGIC + len(header).to_bytes(2, "big") + header + encrypted


def open_envelope(blob: bytes, binding: RecoveryBinding, passphrase: str) -> dict[str, object]:
    """Decrypt and verify one exact-boundary custody manifest in memory only."""
    if not isinstance(blob, bytes) or not blob.startswith(MAGIC) or len(blob) < len(MAGIC) + 2:
        raise RecoveryEnvelopeError("HR_RECOVERY_ENVELOPE_INVALID")
    offset = len(MAGIC)
    header_length = int.from_bytes(blob[offset:offset + 2], "big")
    if not 1 <= header_length <= 4096 or len(blob) <= offset + 2 + header_length:
        raise RecoveryEnvelopeError("HR_RECOVERY_ENVELOPE_INVALID")
    try:
        header = json.loads(blob[offset + 2:offset + 2 + header_length])
    except (TypeError, ValueError, UnicodeDecodeError) as error:
        raise RecoveryEnvelopeError("HR_RECOVERY_ENVELOPE_INVALID") from error
    if not isinstance(header, dict) or header.get("schema") != SCHEMA:
        raise RecoveryEnvelopeError("HR_RECOVERY_SCHEMA_INVALID")
    if any(header.get(key) != getattr(binding, key) for key in ("tenant_id", "database_name", "source_revision")):
        raise RecoveryEnvelopeError("HR_RECOVERY_SCOPE_MISMATCH")
    try:
        salt, nonce = base64.b64decode(header["salt"], validate=True), base64.b64decode(header["nonce"], validate=True)
        encrypted = blob[offset + 2 + header_length:]
    except (KeyError, TypeError, ValueError) as error:
        raise RecoveryEnvelopeError("HR_RECOVERY_ENVELOPE_INVALID") from error
    if len(salt) != _SALT_BYTES or len(nonce) != _NONCE_BYTES or not encrypted:
        raise RecoveryEnvelopeError("HR_RECOVERY_ENVELOPE_INVALID")
    if not hmac.compare_digest(hashlib.sha3_512(encrypted).hexdigest(), str(header.get("ciphertext_sha3_512", ""))):
        raise RecoveryEnvelopeError("HR_RECOVERY_ENVELOPE_TAMPERED")
    try:
        plain = AESGCM(_derive(passphrase, salt)).decrypt(nonce, encrypted, _aad(binding))
        value = json.loads(plain)
    except Exception as error:
        raise RecoveryEnvelopeError("HR_RECOVERY_AUTHENTICATION_FAILED") from error
    if (not isinstance(value, dict) or value.get("schema") != SCHEMA
            or any(value.get(key) != getattr(binding, key) for key in ("tenant_id", "database_name", "source_revision"))
            or not isinstance(value.get("custody"), dict)):
        raise RecoveryEnvelopeError("HR_RECOVERY_PAYLOAD_INVALID")
    return value


def custody_digest(value: bytes) -> str:
    """Return an opaque SHA3-512 digest for an audit manifest, never plaintext."""
    if not isinstance(value, bytes) or not value:
        raise RecoveryEnvelopeError("HR_RECOVERY_CUSTODY_VALUE_INVALID")
    return hashlib.sha3_512(value).hexdigest()


# ARTIFACT: tools/eos/engineering/hr_crypto_recovery_envelope.py
# VERSION: v1.0.0-ENCRYPTED-DEPENDENT-CUSTODY
# AUTHORITY BOUNDARY: Encrypted practice custody transport only; no IAM authority.
# TENANT POSTURE: Exact synthetic loopback tenant and database binding required.
# FAIL-CLOSED POSTURE: Wrong passphrase, tampering, scope substitution or invalid payload denies restoration.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
