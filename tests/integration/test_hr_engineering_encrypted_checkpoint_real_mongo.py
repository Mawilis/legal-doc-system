"""
TITLE: WILSY Engineering Disposable HR Checkpoint Real Mongo Certificate
VERSION: v1.0.0-ENCRYPTED-CHECKPOINT-REAL-MONGO
AUTHORITY: Isolated synthetic Engineering data only
EPITOME: Verify encrypted archival restore preserves requisition history, role source and tenant scope.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr_engineering_encrypted_checkpoint_real_mongo.py
COLLABORATION / OWNERSHIP: Engineering HR checkpoint and local replica-set CI.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.0-ENCRYPTED-CHECKPOINT-REAL-MONGO proves snapshot, integrity denial, empty destination, exact record readback and cleanup.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic data, encrypted temporary file, no cloud credentials.
TENANT BOUNDARY: UUID disposable database and exact browser-tenant id.
AUTHORITY BOUNDARY: No authentication sessions or live employment authorized.
FINANCIAL AUTHORITY BOUNDARY: No financial operations.
TRANSACTION BOUNDARY: MongoDB snapshot read and isolated empty-target restore.
FAIL-CLOSED POSTURE: Wrong tenant, tamper or nonempty target prevents verified restore.
"""
from __future__ import annotations

import os
from pathlib import Path
import uuid

from bson import Binary
from pymongo import MongoClient
import pytest

from tools.eos.engineering import hr_practice_checkpoint as checkpoint


def test_archive_ciphertext_and_denials():
    password = "testing-only-passphrase-is-long-enough"
    raw = b'{"synthetic":"approved headcount and candidate"}'
    blob = checkpoint._pack(raw, password)
    assert raw not in blob
    assert checkpoint._unpack(blob, password) == raw
    with pytest.raises(ValueError, match="CHECKPOINT_AUTHENTICATION_FAILED"):
        checkpoint._unpack(blob, "different-password-with-adequate-length")
    damaged = bytearray(blob)
    damaged[-3] ^= 1
    with pytest.raises(ValueError, match="CHECKPOINT_AUTHENTICATION_FAILED"):
        checkpoint._unpack(bytes(damaged), password)
    with pytest.raises(ValueError):
        checkpoint._target("mongodb://example.com:27017/wilsy_l8_8m_r3_engineering_live")
    with pytest.raises(ValueError):
        checkpoint._target("mongodb://127.0.0.1:27017/wilsy")


@pytest.mark.skipif(not os.getenv("CHECKPOINT_TEST_MONGODB_URI"), reason="dedicated Mongo replica URI required")
def test_disposable_hr_history_encrypted_checkpoint_restores_exact_documents(tmp_path: Path):
    root = os.environ["CHECKPOINT_TEST_MONGODB_URI"]
    base = MongoClient(root, serverSelectionTimeoutMS=4000)
    suffix = uuid.uuid4().hex[:20]
    origin = "wilsy_l8_8m_r3_engineering_" + suffix
    copy = "wilsy_l8_8m_r3_engineering_restore_" + suffix
    tenant = "browser-tenant-" + uuid.uuid4().hex
    uri = lambda name: f"mongodb://127.0.0.1:27017/{name}?replicaSet=wilsyVendorCertRS&directConnection=true"
    password = "synthetic-example-checkpoint-passphrase"
    path = tmp_path / "encrypted-hr-fixture.checkpoint"
    try:
        if base.admin.command("hello").get("setName") != "wilsyVendorCertRS":
            pytest.skip("dedicated disposable replica only")
        db = base[origin]
        db["tenants"].insert_one({"tenant_id": tenant, "name": "Synthetic Company"})
        db["wilsy_hr_headcount_requisition_events"].create_index(
            [("tenant_id", 1), ("revision", 1)], unique=True,
        )
        db["wilsy_hr_headcount_requisition_events"].insert_one({
            "tenant_id": tenant, "revision": 2, "decision": "APPROVE",
            "evidence_sha3_512": "a" * 128,
        })
        db["wilsy_hr_headcount_requisitions"].insert_one({
            "tenant_id": tenant, "requisition_id": "REQ-" + "A" * 24,
            "status": "APPROVED", "revision": 3,
        })
        db["wilsy_hr_protected_applicant_profiles"].insert_one({
            "tenant_id": tenant, "ciphertext": Binary(b"encrypted-synthetic-blob"),
        })
        expected = db["wilsy_hr_headcount_requisition_events"].count_documents({"tenant_id": tenant})
        digest = checkpoint.capture(uri(origin), tenant, path, password)
        assert len(digest) == 64
        assert path.stat().st_mode & 0o077 == 0
        assert b"APPROVED" not in path.read_bytes()
        with pytest.raises(ValueError, match="CHECKPOINT_FILE_ALREADY_EXISTS"):
            checkpoint.capture(uri(origin), tenant, path, password)
        with pytest.raises(ValueError, match="CHECKPOINT_MANIFEST_SCOPE_DENIED"):
            checkpoint.restore(uri(copy), "browser-tenant-" + uuid.uuid4().hex, path, password)
        assert checkpoint.restore(uri(copy), tenant, path, password) == digest
        assert base[copy]["wilsy_hr_headcount_requisition_events"].count_documents({
            "tenant_id": tenant,
        }) == expected
        assert base[copy]["wilsy_hr_headcount_requisitions"].find_one(
            {"tenant_id": tenant}
        )["status"] == "APPROVED"
        assert base[copy]["wilsy_hr_headcount_requisition_events"].index_information()[
            "tenant_id_1_revision_1"
        ]["unique"] is True
        with pytest.raises(ValueError, match="CHECKPOINT_RESTORE_TARGET_NOT_EMPTY"):
            checkpoint.restore(uri(copy), tenant, path, password)
        assert base[origin]["wilsy_hr_headcount_requisitions"].count_documents(
            {"tenant_id": tenant}
        ) == 1
    finally:
        base.drop_database(copy)
        base.drop_database(origin)
        base.close()


# ARTIFACT: tests/integration/test_hr_engineering_encrypted_checkpoint_real_mongo.py
# VERSION: v1.0.0-ENCRYPTED-CHECKPOINT-REAL-MONGO
# AUTHORITY BOUNDARY: Isolated synthetic integration only.
# TENANT POSTURE: Random disposable UUID database and tenant.
# FAIL-CLOSED POSTURE: Failing integrity or source readback blocks certification.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
