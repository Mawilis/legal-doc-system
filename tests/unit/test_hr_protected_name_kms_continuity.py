"""TITLE: WILSY EOS Protected Applicant Restart-Safe KMS Read Certification.
VERSION: v1.1.2-REDACTED-REPLAY-DENIAL-CERT
AUTHORITY: Unit-level cryptographic custody contract; no production IAM bypass.
EPITOME: Confirm a new registry instance can read the same encrypted record with
         a durable KMS key, but cannot read a foreign requisition or tenant.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr_protected_name_kms_continuity.py
COLLABORATION / OWNERSHIP: ProtectedApplicantProfileRegistry, EOS hiring identity.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.1.2-REDACTED-REPLAY-DENIAL-CERT verifies only allowlisted replay errors survive projection; rejects raw validation inputs and malformed phone syntax while retaining original source and capsule checks.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic data, no AWS credentials or plaintext logging.
TENANT BOUNDARY: Exact tenant and approved requisition bound to KMS AAD.
AUTHORITY BOUNDARY: Tests registry storage contract only, not a production API grant.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

import json
import secrets

import pytest
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from tools.eos.saas.hr.protected_applicant_profile_registry import (
    SCHEMA,
    ProtectedApplicantProfileRegistry,
    ApplicantProfileError,
    _context,
    _profile_bytes,
)


TENANT = "browser-tenant-regression"
REFERENCE = "applicant-profile://" + "a" * 32
REQUISITION = "REQ-PROTECTED-TEST"
FIELDS = {
    "legal_given_name": "Example",
    "legal_family_name": "Candidate",
    "contact_email": "example@example.invalid",
}


class DurableTestKMS:
    def __init__(self, key):
        self._aes = AESGCM(key)
        self.calls = 0

    def decrypt(self, *, CiphertextBlob, EncryptionContext):
        self.calls += 1
        raw = bytes(CiphertextBlob)
        return {"Plaintext": self._aes.decrypt(
            raw[:12], raw[12:],
            json.dumps(EncryptionContext, sort_keys=True,
                       separators=(",", ":")).encode("utf-8"),
        )}


class FakeCollection:
    def __init__(self, record):
        self.record = record
        self.filters = []

    def find_one(self, query, *, session):
        assert session is not None
        self.filters.append(query)
        if (query.get("tenant_id") != TENANT or
                query.get("profile_reference") != REFERENCE):
            return None
        return self.record


def build_registry(key, *, record_requisition=REQUISITION):
    plaintext = _profile_bytes(FIELDS)
    aad = json.dumps(
        _context(TENANT, REFERENCE, record_requisition),
        sort_keys=True, separators=(",", ":"),
    ).encode("utf-8")
    nonce = secrets.token_bytes(12)
    row = {
        "tenant_id": TENANT,
        "profile_reference": REFERENCE,
        "schema": SCHEMA,
        "requisition_id": record_requisition,
        "ciphertext": nonce + AESGCM(key).encrypt(nonce, plaintext, aad),
    }
    collection = FakeCollection(row)
    kms = DurableTestKMS(key)
    registry = ProtectedApplicantProfileRegistry(
        collection, FakeCollection({}), kms_client=kms,
        kms_key_id="test-persistent-key",
    )
    return registry, kms, collection


def test_new_registry_instance_reads_with_same_persistent_kms_key():
    key = secrets.token_bytes(32)
    first, _, collection = build_registry(key)
    assert first.read_profile(
        tenant_id=TENANT, profile_reference=REFERENCE,
        expected_requisition_id=REQUISITION, session=object(),
    ) == FIELDS
    # A new registry + KMS adapter decrypt the EXACT SAME ciphertext row.
    # This simulates an ordinary durable-key process restart.
    replacement = ProtectedApplicantProfileRegistry(
        collection, FakeCollection({}),
        kms_client=DurableTestKMS(key),
        kms_key_id="test-persistent-key",
    )
    assert replacement.read_profile(
        tenant_id=TENANT, profile_reference=REFERENCE,
        expected_requisition_id=REQUISITION, session=object(),
    ) == FIELDS


def test_foreign_requisition_is_denied_before_kms_decrypt():
    registry, kms, _ = build_registry(secrets.token_bytes(32))
    with pytest.raises(ApplicantProfileError) as exc:
        registry.read_profile(
            tenant_id=TENANT, profile_reference=REFERENCE,
            expected_requisition_id="REQ-FOREIGN", session=object(),
        )
    assert exc.value.code == "APPLICANT_PROFILE_REQUISITION_BINDING_MISMATCH"
    assert kms.calls == 0


def test_foreign_tenant_cannot_find_the_profile():
    from tools.eos.saas.hr.protected_applicant_profile_registry import ApplicantProfileNotFound
    registry, kms, collection = build_registry(secrets.token_bytes(32))
    with pytest.raises(ApplicantProfileNotFound):
        registry.read_profile(
            tenant_id="browser-tenant-other", profile_reference=REFERENCE,
            expected_requisition_id=REQUISITION, session=object(),
        )
    assert collection.filters[-1]["tenant_id"] == "browser-tenant-other"
    assert kms.calls == 0



def test_legacy_recovery_capsule_rejects_divergence_and_source_mutation():
    """No capsule is allowed unless the original exact profile replay succeeded."""
    from scripts.hr_original_applicant_recovery_capsule import (
        RecoveryDenied, verify_exact_replay,
    )
    candidate = {"candidate_profile_reference": REFERENCE}
    before = (candidate, {"ciphertext": b"old"}, {"idempotency_key": "old-key"})
    response = {"profile_reference": REFERENCE, "custody_state": "ENCRYPTED"}
    verify_exact_replay(before, before, 201, response)
    for status, result in [(409, {}), (401, {}), (503, {}), (201, {**response, "profile_reference": "different"})]:
        with pytest.raises(RecoveryDenied, match="REPLAY_NOT_VERIFIED"):
            verify_exact_replay(before, before, status, result)
    with pytest.raises(RecoveryDenied, match="SOURCE_CHANGED"):
        verify_exact_replay(before, (candidate, {"ciphertext": b"changed"}, before[2]), 201, response)


def test_recovery_capsule_private_encryption_and_authenticated_readback(tmp_path):
    """Recovery custody never persists plaintext or accepts a wrong passphrase."""
    import stat
    from cryptography.exceptions import InvalidTag
    from scripts.hr_original_applicant_recovery_capsule import (
        open_capsule, seal_capsule, write_capsule,
    )
    record = {"source_candidate": {"candidate_id": "CND-SYNTHETIC"},
              "applicant_fields": FIELDS, "source_replay_verified": True}
    password = "synthetic-only-test-password"
    blob = seal_capsule(record, password)
    assert b"example@example.invalid" not in blob
    assert open_capsule(blob, password) == record
    with pytest.raises(InvalidTag):
        open_capsule(blob, "wrong-synthetic-password")
    with pytest.raises(InvalidTag):
        open_capsule(blob[:-1] + bytes([blob[-1] ^ 1]), password)
    target = write_capsule(tmp_path.resolve() / "private", blob)
    assert stat.S_IMODE(target.stat().st_mode) == 0o600
    assert open_capsule(target.read_bytes(), password) == record
    second = write_capsule(target.parent, blob)
    assert second != target and target.read_bytes() == blob



def test_recovery_uses_direct_process_port_not_browser_proxy():
    """The Vite origin is distinct from the owned direct EOS bind."""
    from scripts.hr_original_applicant_recovery_capsule import (
        RecoveryDenied, verified_eos_origin,
    )
    args = ["python", "-m", "uvicorn", "tools.eos.api.server:app",
            "--host", "127.0.0.1", "--port", "65435"]
    assert verified_eos_origin(args) == "http://127.0.0.1:65435"
    for invalid in [
        [*args[:-1], "0"], [*args[:-1], "65536"],
        [*args[:5], "0.0.0.0", *args[6:]],
        args + ["--port", "65436"], args[:-1],
        ["python", "-m", "other", *args[3:]],
    ]:
        with pytest.raises(RecoveryDenied):
            verified_eos_origin(invalid)


def test_recovery_original_mongo_scope_is_exact_but_query_order_independent():
    import os
    from scripts.hr_original_applicant_recovery_capsule import (
        DATABASE, RecoveryDenied, verify_original_environment,
    )
    uri = "mongodb://127.0.0.1:65418/" + DATABASE + "?"
    env = {
        "WILSY_ENGINEERING_MANAGED_HR": "1",
        "WILSY_ENGINEERING_TEST_MODE": "isolated",
        "WILSY_HR_APPLICANT_KMS_PROVIDER": "ISOLATED_AESGCM",
        "WILSY_ENV": "test", "ENV": "development",
        "AWS_EC2_METADATA_DISABLED": "true",
        "AWS_SHARED_CREDENTIALS_FILE": os.devnull,
        "AWS_CONFIG_FILE": os.devnull,
        "MONGODB_URI": uri + "directConnection=true&replicaSet=wilsyVendorCertRS",
    }
    verify_original_environment(env)
    for wrong in [
        uri + "directConnection=false&replicaSet=wilsyVendorCertRS",
        uri + "directConnection=true&replicaSet=wilsyVendorCertRS&tls=false",
        uri + "directConnection=true&replicaSet=wilsyVendorCertRS&directConnection=true",
        env["MONGODB_URI"].replace(DATABASE, "foreign"),
        env["MONGODB_URI"].replace("127.0.0.1", "example.invalid"),
    ]:
        with pytest.raises(RecoveryDenied, match="ORIGINAL_MONGO_SCOPE_DENIED"):
            verify_original_environment({**env, "MONGODB_URI": wrong})
    with pytest.raises(RecoveryDenied, match="ORIGINAL_ENV_GUARD_FAILED_WILSY_ENV"):
        verify_original_environment({**env, "WILSY_ENV": "production"})



def test_recovery_denial_diagnostics_do_not_disclose_source_fields():
    """Only fixed error codes survive HTTP error body projection."""
    from scripts.hr_original_applicant_recovery_capsule import (
        RecoveryDenied, safe_eos_error, verify_exact_replay, validate_original_fields,
    )
    assert safe_eos_error(b'{"detail":"APPLICANT_PROFILE_DIVERGENT_REPLAY"}') == {
        "safe_error": "APPLICANT_PROFILE_DIVERGENT_REPLAY"}
    assert safe_eos_error(b'{"detail":"APPLICANT_PROFILE_DECRYPTION_UNAVAILABLE"}') == {
        "safe_error": "APPLICANT_PROFILE_DECRYPTION_UNAVAILABLE"}
    assert safe_eos_error(b'{"detail":"private@example.invalid"}') == {}
    assert safe_eos_error(b'{"detail":[{"input":"private@example.invalid"}]}') == {
        "safe_error": "REQUEST_VALIDATION_ERROR"}
    assert safe_eos_error(b'{"detail":{"code":"private@example.invalid"}}') == {}
    assert safe_eos_error(b'x' * 32769) == {}
    candidate = {"candidate_profile_reference": REFERENCE}
    before = (candidate, {"ciphertext": b"old"}, {"idempotency_key": "old-key"})
    with pytest.raises(RecoveryDenied, match="HTTP_409_APPLICANT_PROFILE_DIVERGENT_REPLAY"):
        verify_exact_replay(before, before, 409, {"safe_error":"APPLICANT_PROFILE_DIVERGENT_REPLAY"})
    with pytest.raises(RecoveryDenied, match="HTTP_503_UNCLASSIFIED"):
        verify_exact_replay(before, before, 503, {"safe_error":"private@example.invalid"})
    validate_original_fields(FIELDS)
    with pytest.raises(RecoveryDenied, match="PHONE_E164_REQUIRED"):
        validate_original_fields({**FIELDS, "contact_phone":"0821234567"})


# ARTIFACT: tests/unit/test_hr_protected_name_kms_continuity.py
# VERSION: v1.1.2-REDACTED-REPLAY-DENIAL-CERT
# AUTHORITY BOUNDARY: Tests storage and key-continuity only.
# TENANT POSTURE: Synthetic scope and data only.
# FAIL-CLOSED POSTURE: No persisted key, foreign tenant or requisition read.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
