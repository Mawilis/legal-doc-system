"""
TITLE: WILSY Isolated Applicant Encryption Adapter
VERSION: v1.1.0-ISOLATED-DURABLE-KEY-CUSTODY
AUTHORITY: WILSY OS Engineering local testing only
EPITOME: Encrypt synthetic applicant records only inside an explicitly disposable test process.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/isolated_applicant_kms.py
COLLABORATION / OWNERSHIP: Engineering isolated HR certification
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.1.0-ISOLATED-DURABLE-KEY-CUSTODY requires explicit owner-only per-database key custody for managed runtime construction, preserving ephemeral unit fixtures and refusing automatic replacement of a missing key.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32
SECURITY / PRIVACY POSTURE: Synthetic data only; no production keys or plaintext custody; key material never logged or stored in Mongo.
TENANT BOUNDARY: Exact authenticated encryption context; isolated tenant only.
AUTHORITY BOUNDARY: Does not grant employment, IAM, or candidate approval.
FINANCIAL AUTHORITY BOUNDARY: No settlement or financial operations.
TRANSACTION BOUNDARY: No independent database authority.
FAIL-CLOSED POSTURE: Missing scope or tampered ciphertext is denied.
"""

from __future__ import annotations

import json
import os
import secrets
import stat
from pathlib import Path
import re
from urllib.parse import urlparse

from botocore.exceptions import ClientError
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def isolated_applicant_crypto_admitted(environ: dict[str, str] | None = None) -> bool:
    """Require a disposable HR browser runtime; never a generic test or production host."""
    env = os.environ if environ is None else environ
    try:
        mongo = urlparse(env.get("MONGODB_URI", ""))
        return (
            env.get("WILSY_HR_APPLICANT_KMS_PROVIDER") == "ISOLATED_AESGCM"
            and env.get("WILSY_ENGINEERING_MANAGED_HR") == "1"
            and env.get("WILSY_ENGINEERING_TEST_MODE") == "isolated"
            and env.get("WILSY_ENV") == "test"
            and env.get("ENV") == "development"
            and mongo.scheme == "mongodb"
            and mongo.hostname in ("127.0.0.1", "localhost")
            and mongo.path.startswith("/wilsy_l8_8m_r3_engineering_")
            and mongo.username is None and mongo.password is None
            and env.get("AWS_EC2_METADATA_DISABLED") == "true"
            and env.get("AWS_SHARED_CREDENTIALS_FILE") == os.devnull
            and env.get("AWS_CONFIG_FILE") == os.devnull
        )
    except (ValueError, TypeError):
        return False


class IsolatedApplicantKeyError(RuntimeError):
    """Structured synthetic key-custody failure; never contains key material."""


def read_isolated_applicant_key(environ: dict[str, str] | None = None) -> bytes:
    """Read the explicitly provisioned, database-named owner-only key.

    Never creates, rotates, exports or recovers a key. This adapter is admitted
    only in the existing isolated Engineering runtime; EOS still owns IAM.
    """
    env = os.environ if environ is None else environ
    if not isolated_applicant_crypto_admitted(env):
        raise IsolatedApplicantKeyError("APPLICANT_ISOLATED_ENCRYPTION_CONTEXT_DENIED")
    database = urlparse(env["MONGODB_URI"]).path[1:]
    if not re.fullmatch(r"wilsy_l8_8m_r3_engineering_[a-f0-9]{20}", database):
        raise IsolatedApplicantKeyError("APPLICANT_ISOLATED_KEY_SCOPE_INVALID")
    raw_path = env.get("WILSY_HR_APPLICANT_KEY_FILE", "")
    if not raw_path:
        raise IsolatedApplicantKeyError("APPLICANT_ISOLATED_DURABLE_KEY_REQUIRED")
    path = Path(raw_path)
    if not path.is_absolute() or path.name != database + ".key":
        raise IsolatedApplicantKeyError("APPLICANT_ISOLATED_KEY_SCOPE_INVALID")
    try:
        parent = path.parent
        parent_stat = parent.lstat()
        if (not stat.S_ISDIR(parent_stat.st_mode) or parent_stat.st_uid != os.getuid()
                or stat.S_IMODE(parent_stat.st_mode) != 0o700
                or parent.resolve(strict=True) != parent):
            raise IsolatedApplicantKeyError("APPLICANT_ISOLATED_KEY_CUSTODY_DENIED")
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(stream.fileno())
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                    or stat.S_IMODE(info.st_mode) != 0o600
                    or info.st_nlink != 1 or info.st_size != 32):
                raise IsolatedApplicantKeyError("APPLICANT_ISOLATED_KEY_CUSTODY_DENIED")
            key = stream.read(33)
        if len(key) != 32:
            raise IsolatedApplicantKeyError("APPLICANT_ISOLATED_KEY_CUSTODY_DENIED")
        return key
    except OSError as error:
        raise IsolatedApplicantKeyError("APPLICANT_ISOLATED_KEY_UNAVAILABLE") from None


class IsolatedApplicantKms:
    """Minimal KMS encrypt/decrypt shape with scope authenticated as AAD."""

    def __init__(self, *, key: bytes | None = None) -> None:
        """Ephemeral by default for direct unit fixtures; runtime uses from_environment."""
        if key is not None and (not isinstance(key, bytes) or len(key) != 32):
            raise IsolatedApplicantKeyError("APPLICANT_ISOLATED_KEY_CUSTODY_DENIED")
        self._key = AESGCM(secrets.token_bytes(32) if key is None else key)

    @classmethod
    def from_environment(cls, environ: dict[str, str] | None = None) -> IsolatedApplicantKms:
        """Construct a restart-stable synthetic adapter only from admitted key custody."""
        return cls(key=read_isolated_applicant_key(environ))

    @staticmethod
    def _aad(context: dict[str, str]) -> bytes:
        if not isinstance(context, dict) or not context or any(
            not isinstance(k, str) or not isinstance(v, str) or not k or not v
            for k, v in context.items()
        ):
            raise ValueError("isolated KMS scope is invalid")
        return json.dumps(context, sort_keys=True, separators=(",", ":")).encode("utf-8")

    @staticmethod
    def _error(operation: str) -> ClientError:
        return ClientError(
            {"Error": {"Code": "InvalidCiphertextException", "Message": "Isolated encrypted payload invalid"}},
            operation,
        )

    def encrypt(self, *, KeyId: str, Plaintext: bytes, EncryptionContext: dict[str, str]) -> dict:
        if KeyId != "WILSY-ISOLATED-HR-APPLICANT" or not isinstance(Plaintext, bytes) or not Plaintext:
            raise self._error("Encrypt")
        try:
            nonce = secrets.token_bytes(12)
            blob = b"WILSY-HR-ISOLATED-V1:" + nonce + self._key.encrypt(
                nonce, Plaintext, self._aad(EncryptionContext)
            )
            return {"CiphertextBlob": blob}
        except Exception as exc:
            raise self._error("Encrypt") from exc

    def decrypt(self, *, CiphertextBlob: bytes, EncryptionContext: dict[str, str]) -> dict:
        prefix = b"WILSY-HR-ISOLATED-V1:"
        if not isinstance(CiphertextBlob, bytes) or not CiphertextBlob.startswith(prefix):
            raise self._error("Decrypt")
        try:
            payload = CiphertextBlob[len(prefix):]
            return {"Plaintext": self._key.decrypt(
                payload[:12], payload[12:], self._aad(EncryptionContext)
            )}
        except Exception as exc:
            raise self._error("Decrypt") from exc

# ARTIFACT: tools/eos/engineering/isolated_applicant_kms.py
# VERSION: v1.1.0-ISOLATED-DURABLE-KEY-CUSTODY
# AUTHORITY BOUNDARY: Test encryption only, no tenant or IAM authority.
# TENANT POSTURE: Disposable synthetic tenant only.
# FAIL-CLOSED POSTURE: Cryptographic failures deny reads and writes.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
