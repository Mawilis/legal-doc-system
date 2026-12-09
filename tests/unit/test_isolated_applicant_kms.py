"""
TITLE: WILSY Isolated Applicant Encryption Regression Certificate
VERSION: v1.0.0-ENGINEERING-ISOLATED-APPLICANT-CUSTODY
AUTHORITY: WILSY OS Engineering local testing only
EPITOME: Validate authenticated ciphertext and denial boundaries without cloud credentials.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_isolated_applicant_kms.py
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

import pytest
from botocore.exceptions import ClientError

from tools.eos.engineering.isolated_applicant_kms import IsolatedApplicantKms


def test_roundtrip_encrypted_and_scope_bound():
    kms = IsolatedApplicantKms()
    context = {"tenant_id": "browser-tenant-fixture", "profile_reference": "APR-TEST", "requisition_id": "REQ-TEST"}
    payload = b'{"name":"Synthetic Test Candidate"}'
    one = kms.encrypt(KeyId="WILSY-ISOLATED-HR-APPLICANT", Plaintext=payload, EncryptionContext=context)
    two = kms.encrypt(KeyId="WILSY-ISOLATED-HR-APPLICANT", Plaintext=payload, EncryptionContext=context)
    assert one["CiphertextBlob"] != payload
    assert one["CiphertextBlob"] != two["CiphertextBlob"]
    assert payload not in one["CiphertextBlob"]
    assert kms.decrypt(CiphertextBlob=one["CiphertextBlob"], EncryptionContext=context)["Plaintext"] == payload


def test_rejects_tampering_cross_tenant_and_wrong_process():
    first = IsolatedApplicantKms()
    context = {"tenant_id": "browser-tenant-a", "profile_reference": "APR-TEST", "requisition_id": "REQ-TEST"}
    blob = first.encrypt(KeyId="WILSY-ISOLATED-HR-APPLICANT", Plaintext=b"Synthetic only", EncryptionContext=context)["CiphertextBlob"]
    with pytest.raises(ClientError):
        first.decrypt(CiphertextBlob=blob, EncryptionContext={**context, "tenant_id": "browser-tenant-b"})
    with pytest.raises(ClientError):
        first.decrypt(CiphertextBlob=blob[:-1] + bytes([blob[-1] ^ 1]), EncryptionContext=context)
    with pytest.raises(ClientError):
        IsolatedApplicantKms().decrypt(CiphertextBlob=blob, EncryptionContext=context)


def test_rejects_wrong_key_identifier():
    with pytest.raises(ClientError):
        IsolatedApplicantKms().encrypt(
            KeyId="arn:aws:kms:af-south-1:000000000000:key/not-a-test-key",
            Plaintext=b"synthetic",
            EncryptionContext={"tenant_id": "test"},
        )


def test_isolated_provider_admission_requires_all_guards():
    import os
    from tools.eos.engineering.isolated_applicant_kms import isolated_applicant_crypto_admitted
    valid = {
        "WILSY_HR_APPLICANT_KMS_PROVIDER": "ISOLATED_AESGCM",
        "WILSY_ENGINEERING_MANAGED_HR": "1",
        "WILSY_ENGINEERING_TEST_MODE": "isolated",
        "WILSY_ENV": "test",
        "ENV": "development",
        "MONGODB_URI": "mongodb://127.0.0.1:27020/wilsy_l8_8m_r3_engineering_test?replicaSet=wilsyVendorCertRS&directConnection=true",
        "AWS_EC2_METADATA_DISABLED": "true",
        "AWS_SHARED_CREDENTIALS_FILE": os.devnull,
        "AWS_CONFIG_FILE": os.devnull,
    }
    assert isolated_applicant_crypto_admitted(valid) is True
    for key in valid:
        denied = dict(valid)
        denied.pop(key)
        assert isolated_applicant_crypto_admitted(denied) is False, key
    for key, value in [
        ("ENV", "production"),
        ("WILSY_ENV", "production"),
        ("WILSY_ENGINEERING_TEST_MODE", "general"),
        ("MONGODB_URI", "mongodb://prod.example.com:27017/wilsy_l8_8m_r3_engineering_test"),
        ("MONGODB_URI", "mongodb://127.0.0.1:27017/wilsy_prod"),
        ("MONGODB_URI", "mongodb://user:password@127.0.0.1:27017/wilsy_l8_8m_r3_engineering_test"),
    ]:
        denied = dict(valid)
        denied[key] = value
        assert isolated_applicant_crypto_admitted(denied) is False, (key, value)


def test_hiring_route_keeps_real_kms_and_uses_same_test_admission():
    from pathlib import Path
    source = Path("tools/eos/api/hiring_lifecycle_router.py").read_text(encoding="utf-8")
    assert 'if not isolated_applicant_crypto_admitted():' in source
    assert 'if isolated_requested and not isolated_applicant_crypto_admitted():' in source
    assert 'kms = boto3.client("kms", region_name=region)' in source
    assert 'APPLICANT_ISOLATED_ENCRYPTION_CONTEXT_DENIED' in source


# ARTIFACT: tests/unit/test_isolated_applicant_kms.py
# VERSION: v1.0.0-ENGINEERING-ISOLATED-APPLICANT-CUSTODY
# AUTHORITY BOUNDARY: Test encryption only, no tenant or IAM authority.
# TENANT POSTURE: Disposable synthetic tenant only.
# FAIL-CLOSED POSTURE: Cryptographic failures deny reads and writes.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
