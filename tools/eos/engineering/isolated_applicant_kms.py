"""Ephemeral AES-GCM applicant custody adapter for disposable Engineering HR runs.

Only the explicitly isolated managed browser runner may invoke this class.
This is NOT AWS KMS, a production key, or an acceptable general fallback.
A fresh process key is intentionally unrecoverable after runner teardown.
"""
from __future__ import annotations

import json
import secrets

from botocore.exceptions import ClientError
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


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
