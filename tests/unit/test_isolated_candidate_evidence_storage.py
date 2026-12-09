"""
TITLE: WILSY HR Synthetic Evidence Encrypted Custody Test
VERSION: v1.0.0-ISOLATED-EVIDENCE-CRYPTO-REGRESSION
AUTHORITY: Synthetic unit certification only.
EPITOME: Verify AES-GCM storage, authenticated readback, key persistence and cross-tenant denial with a memory Mongo fixture.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_isolated_candidate_evidence_storage.py
COLLABORATION / OWNERSHIP: IsolatedCandidateEvidenceStorage and EOS candidate evidence router.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.0-ISOLATED-EVIDENCE-CRYPTO-REGRESSION tests encrypted record custody and recovery with correct key, denies modified key, cross-scope and tampered parts.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic known bytes only; no real candidate information.
TENANT BOUNDARY: Exact synthetic managed HR scope; no production provider override.
AUTHORITY BOUNDARY: Does not issue IAM, candidate decisions or admitted employment.
FINANCIAL AUTHORITY BOUNDARY: None.
TRANSACTION BOUNDARY: Mongomock in-memory only.
FAIL-CLOSED POSTURE: All adverse changes must fail ciphertext readback.
"""
from __future__ import annotations
from datetime import datetime
import hashlib
import os
import secrets

import mongomock
import pytest

from tools.eos.engineering.isolated_candidate_evidence_storage import (
    COLLECTION, PROVIDER_ID, IsolatedCandidateEvidenceStorage,
    isolated_evidence_admitted, read_local_key,
)
from tools.eos.saas.hr.candidate_evidence_s3_storage_adapter import CandidateEvidenceS3Error
from tools.eos.saas.hr.candidate_evidence_storage import CandidateEvidenceWriteIntent
from tools.eos.saas.domain.candidate_evidence import (
    CandidateEvidenceObjectMetadata, CandidateEvidenceKind,
)


def _env():
    return {
        "WILSY_HR_APPLICANT_KMS_PROVIDER":"ISOLATED_AESGCM",
        "WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER":"ISOLATED_AESGCM_MONGO",
        "WILSY_ENGINEERING_MANAGED_HR":"1",
        "WILSY_ENGINEERING_TEST_MODE":"isolated",
        "WILSY_ENV":"test",
        "ENV":"development",
        "MONGODB_URI":"mongodb://127.0.0.1:65418/wilsy_l8_8m_r3_engineering_synthetic?directConnection=true",
        "AWS_EC2_METADATA_DISABLED":"true",
        "AWS_SHARED_CREDENTIALS_FILE":os.devnull,
        "AWS_CONFIG_FILE":os.devnull,
    }


def _intent(tenant="browser-tenant-00000000000000000000000000000000"):
    return CandidateEvidenceWriteIntent(
        tenant_id=tenant,candidate_id="CND-TEST",evidence_id="EVD-TEST",
        evidence_version_id="EVV-TEST",ingestion_reference="ING-TEST",
        media_type="application/pdf",original_filename="synthetic.pdf",
        admitted_max_content_length=100000,
    )


def test_guard_requires_exact_managed_synthetic_runtime():
    env = _env()
    assert isolated_evidence_admitted(env)
    for key, value in {
        "WILSY_ENGINEERING_MANAGED_HR":"0",
        "WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER":"aws_s3",
        "WILSY_ENV":"production",
        "AWS_CONFIG_FILE":"/tmp/aws-creds",
        "MONGODB_URI":"mongodb://remote.example.org/wilsy",
    }.items():
        altered = dict(env, **{key:value})
        assert not isolated_evidence_admitted(altered)


def test_encrypted_roundtrip_custody_and_wrong_key_failure():
    env = _env()
    collection = mongomock.MongoClient().db[COLLECTION]
    key = secrets.token_bytes(32)
    adapter = IsolatedCandidateEvidenceStorage(collection,key,environ=env)
    intent = _intent()
    session = adapter.begin(intent)
    plaintext = b"%PDF-1.4\nFictional profile, synthetic evidence\n%%EOF"
    adapter.write_chunk(session,plaintext)
    proof = adapter.complete(session)
    assert proof.content_digest_sha3_512 == hashlib.sha3_512(plaintext).hexdigest()
    assert proof.byte_length == len(plaintext)
    assert adapter.inspect(intent,proof) == proof
    part = collection.find_one({"_id":proof.storage_object_reference+":part:1"})
    assert plaintext not in bytes(part["ciphertext"])
    restored = IsolatedCandidateEvidenceStorage(collection,key,environ=env)
    metadata = CandidateEvidenceObjectMetadata(
        tenant_id=intent.tenant_id,candidate_id=intent.candidate_id,
        evidence_id=intent.evidence_id,evidence_version_id=intent.evidence_version_id,
        evidence_kind=CandidateEvidenceKind.CANDIDATE_PROFILE,
        media_type=intent.media_type,original_filename=intent.original_filename,
        byte_length=proof.byte_length,
        content_digest_sha3_512=proof.content_digest_sha3_512,
        storage_provider_id=PROVIDER_ID,
        storage_object_reference=proof.storage_object_reference,
        object_version_reference=proof.object_version_reference,
        provider_integrity_reference=proof.provider_integrity_reference,
        ingestion_reference=intent.ingestion_reference,
        created_at=datetime.now().astimezone(),
        created_by_principal_id="SYNTHETIC-HR-MANAGER",
    )
    assert restored.read_verified_object(metadata).read() == plaintext
    wrong = IsolatedCandidateEvidenceStorage(collection,secrets.token_bytes(32),environ=env)
    with pytest.raises(CandidateEvidenceS3Error,match="AUTHENTICATION_FAILED"):
        wrong.read_verified_object(metadata)
    with pytest.raises(CandidateEvidenceS3Error,match="SCOPE_MISMATCH"):
        restored.inspect(_intent("browser-tenant-11111111111111111111111111111111"),proof)
    collection.update_one({"_id":proof.storage_object_reference+":part:1"},
                          {"$set":{"ciphertext":b"tampered-ciphertext"}})
    with pytest.raises(CandidateEvidenceS3Error,match="AUTHENTICATION_FAILED"):
        restored.read_verified_object(metadata)


def test_owner_only_key_file_and_scope(monkeypatch,tmp_path):
    path=tmp_path/"hr-evidence.key"
    path.write_bytes(secrets.token_bytes(32))
    path.chmod(0o600)
    assert read_local_key(str(path),environ=_env())==path.read_bytes()
    path.chmod(0o644)
    with pytest.raises(CandidateEvidenceS3Error,match="KEY_CUSTODY_UNVERIFIED"):
        read_local_key(str(path),environ=_env())
    path.chmod(0o600)
    with pytest.raises(CandidateEvidenceS3Error,match="SCOPE_DENIED"):
        read_local_key(str(path),environ=dict(_env(),WILSY_ENV="production"))

# ARTIFACT: tests/unit/test_isolated_candidate_evidence_storage.py
# VERSION: v1.0.0-ISOLATED-EVIDENCE-CRYPTO-REGRESSION
# AUTHORITY BOUNDARY: Synthetic only, EOS routes remain governed.
# TENANT POSTURE: No real data.
# FAIL-CLOSED POSTURE: Cross-scope, bad keys, or altered bytes must deny.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
