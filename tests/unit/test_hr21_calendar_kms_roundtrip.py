"""TITLE: WILSY HR21 synthetic context-bound KMS probe tests.
VERSION: v1.1.0-HR21-KMS-ERROR-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify exact crypto adapter success, tampered context rejection
and no claims about real tokens from a synthetic round-trip.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_calendar_kms_roundtrip.py
COLLABORATION / OWNERSHIP: interview_calendar_kms_roundtrip.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-HR21-KMS-ERROR-CERT verifies credential, authorization, expired token, wrong account and invalid ciphertext classification without leaking AWS details.\nHISTORICAL CHANGELOG: v1.0.0-HR21-KMS-ROUNDTRIP-CERT adds synthetic key/client,
wrong-context and mandatory decryption regressions.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: No AWS calls or provider credentials.
TENANT BOUNDARY: Synthetic only, no tenant documents.
AUTHORITY BOUNDARY: No IAM grant; crypto result cannot certify provider consent.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
import pytest
from botocore.exceptions import ClientError, NoCredentialsError
from tools.eos.saas.hr.interview_calendar_kms_roundtrip import (
    CalendarKmsProbeError, synthetic_roundtrip, classify_aws_kms_error,
)


class FakeKms:
    def __init__(self, *, allow_wrong_context=False):
        self.context = None
        self.allow_wrong_context = allow_wrong_context
        self.calls = []

    def encrypt(self, *, KeyId, Plaintext, EncryptionContext):
        assert KeyId == "alias/wilsy/hr21-calendar-oauth"
        self.context = EncryptionContext
        self.calls.append("encrypt")
        return {"CiphertextBlob": b"synthetic-encrypted"}

    def decrypt(self, *, KeyId, CiphertextBlob, EncryptionContext):
        assert KeyId == "alias/wilsy/hr21-calendar-oauth"
        assert CiphertextBlob == b"synthetic-encrypted"
        self.calls.append("decrypt")
        if EncryptionContext != self.context and not self.allow_wrong_context:
            raise ClientError({"Error": {
                "Code": "InvalidCiphertextException",
                "Message": "wrong context",
            }}, "Decrypt")
        return {"Plaintext": b"WILSY_HR21_SYNTHETIC_KMS_PROBE_NO_REAL_TOKENS"}


def test_exact_context_verified_with_separate_denial():
    """Encryption and decryption are both required before reporting success."""
    fake = FakeKms()
    result = synthetic_roundtrip(
        kms=fake, key_id="alias/wilsy/hr21-calendar-oauth")
    assert result["status"] == "SYNTHETIC_ENCRYPT_DECRYPT_VERIFIED"
    assert result["context_enforced"] is True
    assert result["real_oauth_token_custody_verified"] is False
    assert fake.calls == ["encrypt", "decrypt", "decrypt"]


def test_wrong_context_plaintext_must_fail():
    with pytest.raises(CalendarKmsProbeError, match="CALENDAR_KMS_CONTEXT_NOT_ENFORCED"):
        synthetic_roundtrip(
            kms=FakeKms(allow_wrong_context=True),
            key_id="alias/wilsy/hr21-calendar-oauth")


def test_missing_key_denied_before_any_provider_operation():
    fake = FakeKms()
    with pytest.raises(CalendarKmsProbeError, match="CALENDAR_KMS_KEY_NOT_CONFIGURED"):
        synthetic_roundtrip(kms=fake, key_id="")
    assert fake.calls == []



@pytest.mark.parametrize("aws_code,expected", [
    ("AccessDeniedException", "CALENDAR_KMS_ACCESS_DENIED"),
    ("ExpiredToken", "CALENDAR_AWS_SESSION_INVALID_OR_EXPIRED"),
    ("NotFoundException", "CALENDAR_KMS_KEY_NOT_FOUND_OR_WRONG_ACCOUNT"),
    ("InvalidCiphertextException", "CALENDAR_KMS_INVALID_CIPHERTEXT"),
])
def test_safe_aws_service_error_codes(aws_code, expected):
    error = ClientError({"Error": {"Code": aws_code,
        "Message": "sensitive account/key/identity data"}}, "DescribeKey")
    result = classify_aws_kms_error(error)
    assert result == expected
    assert "sensitive" not in result
    assert "/" not in result


def test_absent_aws_credentials_reported_without_secrets():
    assert classify_aws_kms_error(NoCredentialsError()) == (
        "CALENDAR_AWS_CREDENTIALS_MISSING"
    )


# ARTIFACT: tests/unit/test_hr21_calendar_kms_roundtrip.py
# VERSION: v1.1.0-HR21-KMS-ERROR-CERT
# AUTHORITY BOUNDARY: Synthetic crypto only; no real IAM or provider claim.
# TENANT POSTURE: No tenant records.
# FAIL-CLOSED POSTURE: Wrong context must fail.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
