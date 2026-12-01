"""TITLE: WILSY HR21 synthetic KMS encryption-custody certification.
VERSION: v1.1.1-HR21-PYTHON-SYNTAX-REPAIR
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Prove actual EOS AWS execution identity can encrypt/decrypt under
  HR21 KMS key with exact tenant/connection-hashed encryption context.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_calendar_kms_roundtrip.py
COLLABORATION / OWNERSHIP: HR21 calendar connection registry, AWS KMS key.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.1-HR21-PYTHON-SYNTAX-REPAIR repairs malformed Python imports introduced by escaped newline characters and restores executable diagnostics.
HISTORICAL CHANGELOG: v1.1.0-HR21-AWS-ERROR-CLASSIFICATION distinguishes missing local AWS credentials, expired tokens, access denial, wrong-account keys, unavailable endpoint and invalid ciphertext; never emits exception messages or secret identifiers.\nHISTORICAL CHANGELOG: v1.0.0-HR21-LIVE-KMS-ROUNDTRIP-PROBE provides one transient,
  non-PII, context-bound encrypt/decrypt and wrong-context denial proof.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic ephemeral plaintext only; no real tokens,
  secrets, ciphertext, key ARN, principal or AWS exception messages printed.
TENANT BOUNDARY: No tenant database reads, writes or source identity.
AUTHORITY BOUNDARY: Verifies AWS crypto only, never OAuth consent or IAM grant.
FINANCIAL AUTHORITY BOUNDARY: No monetary execution.
"""
from __future__ import annotations

import os
from hashlib import sha3_512
from typing import Any

import boto3
from botocore.exceptions import (
    ClientError, NoCredentialsError, PartialCredentialsError,
    CredentialRetrievalError, EndpointConnectionError,
)

from tools.eos.saas.hr.interview_calendar_connection_registry import SCHEMA


def classify_aws_kms_error(error: Exception) -> str:
    """Reduce AWS failures to allowlisted non-sensitive operational codes.

    Never expose exception text: provider exceptions can embed account,
    resource, endpoint, principal or credential details.
    """
    if isinstance(error, (NoCredentialsError, PartialCredentialsError)):
        return "CALENDAR_AWS_CREDENTIALS_MISSING"
    if isinstance(error, CredentialRetrievalError):
        return "CALENDAR_AWS_CREDENTIALS_UNAVAILABLE"
    if isinstance(error, EndpointConnectionError):
        return "CALENDAR_KMS_ENDPOINT_UNREACHABLE"
    if isinstance(error, ClientError):
        code = error.response.get("Error", {}).get("Code", "")
        if code in {"ExpiredToken", "ExpiredTokenException", "RequestExpired",
                    "InvalidClientTokenId", "UnrecognizedClientException"}:
            return "CALENDAR_AWS_SESSION_INVALID_OR_EXPIRED"
        if code in {"AccessDenied", "AccessDeniedException",
                    "UnauthorizedOperation", "NotAuthorizedException"}:
            return "CALENDAR_KMS_ACCESS_DENIED"
        if code in {"NotFoundException", "InvalidArnException"}:
            return "CALENDAR_KMS_KEY_NOT_FOUND_OR_WRONG_ACCOUNT"
        if code == "DisabledException":
            return "CALENDAR_KMS_KEY_NOT_ENABLED"
        if code == "InvalidCiphertextException":
            return "CALENDAR_KMS_INVALID_CIPHERTEXT"
        if code in {"ThrottlingException", "LimitExceededException"}:
            return "CALENDAR_KMS_RATE_LIMITED"
    return "CALENDAR_KMS_OPERATION_FAILED"


class CalendarKmsProbeError(RuntimeError):
    """Bounded, non-sensitive local KMS certification refusal."""


def synthetic_roundtrip(*, kms: Any, key_id: str) -> dict[str, object]:
    """Verify a real encrypt/decrypt cycle using the same registry context.

    The nonce and context are strictly synthetic and ephemeral. No MongoDB
    source, candidate identity, calendar data or OAuth token is accessed.
    """
    if not isinstance(key_id, str) or not key_id.strip():
        raise CalendarKmsProbeError("CALENDAR_KMS_KEY_NOT_CONFIGURED")
    if kms is None:
        raise CalendarKmsProbeError("CALENDAR_KMS_CLIENT_UNAVAILABLE")
    payload = b"WILSY_HR21_SYNTHETIC_KMS_PROBE_NO_REAL_TOKENS"
    context = {
        "schema": SCHEMA,
        "tenant_sha3_512": sha3_512(b"synthetic-test-tenant").hexdigest(),
        "connection_sha3_512": sha3_512(b"synthetic-test-connection").hexdigest(),
    }
    try:
        encrypted = kms.encrypt(
            KeyId=key_id, Plaintext=payload, EncryptionContext=context,
        )
        blob = encrypted.get("CiphertextBlob")
        if not isinstance(blob, (bytes, bytearray)) or not blob:
            raise CalendarKmsProbeError("CALENDAR_KMS_ENCRYPT_UNVERIFIED")
        decrypted = kms.decrypt(
            KeyId=key_id, CiphertextBlob=blob, EncryptionContext=context,
        )
        if decrypted.get("Plaintext") != payload:
            raise CalendarKmsProbeError("CALENDAR_KMS_DECRYPT_UNVERIFIED")
        wrong_context = dict(context)
        wrong_context["connection_sha3_512"] = sha3_512(b"wrong-connection").hexdigest()
        try:
            bad = kms.decrypt(
                KeyId=key_id, CiphertextBlob=blob,
                EncryptionContext=wrong_context,
            )
        except ClientError as error:
            if error.response.get("Error", {}).get("Code") != "InvalidCiphertextException":
                raise CalendarKmsProbeError("CALENDAR_KMS_WRONG_CONTEXT_UNVERIFIED") from None
        else:
            if bad.get("Plaintext") == payload:
                raise CalendarKmsProbeError("CALENDAR_KMS_CONTEXT_NOT_ENFORCED")
            raise CalendarKmsProbeError("CALENDAR_KMS_WRONG_CONTEXT_UNVERIFIED")
    except CalendarKmsProbeError:
        raise
    except Exception as error:
        raise CalendarKmsProbeError(classify_aws_kms_error(error)) from None
    return {
        "status": "SYNTHETIC_ENCRYPT_DECRYPT_VERIFIED",
        "context_enforced": True,
        "real_oauth_token_custody_verified": False,
        "provider_connection_verified": False,
    }


def main() -> int:
    """Print only bounded result codes; never emit secret or ciphertext bytes."""
    try:
        region = (
            os.environ.get("AWS_REGION")
            or os.environ.get("AWS_DEFAULT_REGION")
            or "af-south-1"
        )
        result = synthetic_roundtrip(
            kms=boto3.client("kms", region_name=region),
            key_id=os.environ.get("WILSY_HR21_CALENDAR_KMS_KEY_ID", ""),
        )
    except CalendarKmsProbeError as error:
        print("HR21 KMS custody: NOT_READY")
        print(str(error))
        return 1
    except Exception:
        print("HR21 KMS custody: NOT_READY / AWS_CLIENT_UNAVAILABLE")
        return 1
    print("HR21 KMS custody: " + str(result["status"]))
    print("Real provider credentials and Mongo token write/readback: NOT_VERIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# ARTIFACT: tools/eos/saas/hr/interview_calendar_kms_roundtrip.py
# VERSION: v1.1.1-HR21-PYTHON-SYNTAX-REPAIR
# AUTHORITY BOUNDARY: Synthetic data; no provider consent or IAM assignment.
# TENANT POSTURE: No tenant data is read or written.
# FAIL-CLOSED POSTURE: Decrypt and wrong-context denial must both succeed.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
