"""
TITLE: WILSY Isolated Applicant Encryption Adapter
VERSION: v1.0.0-ENGINEERING-ISOLATED-APPLICANT-CUSTODY
AUTHORITY: WILSY OS Engineering local testing only
EPITOME: Encrypt synthetic applicant records only inside an explicitly disposable test process.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/isolated_applicant_kms.py
COLLABORATION / OWNERSHIP: Engineering isolated HR certification
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.0-ENGINEERING-ISOLATED-APPLICANT-CUSTODY establishes isolated encryption and regression assertions.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32
SECURITY / PRIVACY POSTURE: Synthetic data only; no production keys or plaintext custody.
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


class IsolatedApplicantKms:
    """Minimal KMS encrypt/decrypt shape with scope authenticated as AAD."""

    def __init__(self) -> None:
        self._key = AESGCM(secrets.token_bytes(32))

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
# VERSION: v1.0.0-ENGINEERING-ISOLATED-APPLICANT-CUSTODY
# AUTHORITY BOUNDARY: Test encryption only, no tenant or IAM authority.
# TENANT POSTURE: Disposable synthetic tenant only.
# FAIL-CLOSED POSTURE: Cryptographic failures deny reads and writes.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
