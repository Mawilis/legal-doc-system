"""
TITLE: WILSY HR Isolated EOS Live Handover Safety Contract
VERSION: v1.0.0-ENCRYPTED-HANDOVER-FAIL-CLOSED
AUTHORITY: Test-only verification of independently retained HR source and running process.
EPITOME: Verify the live cutover refuses invalid checkpoint, unauthorized preflight and wrong process; no Mac services are touched.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr_isolated_eos_handover.py
COLLABORATION / OWNERSHIP: scripts/hr_isolated_eos_handover.py, Engineering EOS and Browser test lifecycle.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.0-ENCRYPTED-HANDOVER-FAIL-CLOSED tests encrypted checkpoint scope/digest, synthetic actor secrecy, and authenticated readiness denial against mocked network.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No actual secrets, candidates or external connections.
TENANT BOUNDARY: Synthetic UUID tenant in isolated verification only.
AUTHORITY BOUNDARY: No current session, IAM grant or production EOS is changed.
FINANCIAL AUTHORITY BOUNDARY: None.
TRANSACTION BOUNDARY: Pure failure-mode tests, no persistent DB.
FAIL-CLOSED POSTURE: Rejects tampering, mismatched scope, unverified readiness and duplicate descriptors.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from bson import json_util
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
import pytest

from scripts import hr_isolated_eos_handover as recovery


def _cipher_archive(raw: bytes, password: str) -> bytes:
    salt, nonce = b"a" * 16, b"b" * 12
    key = PBKDF2HMAC(
        algorithm=hashes.SHA256(), length=32, salt=salt, iterations=600_000,
    ).derive(password.encode())
    return (
        b"WILSY-HR-CP1" + salt + nonce
        + AESGCM(key).encrypt(
            nonce, raw, b"WILSY-ENGINEERING-DISPOSABLE-HR-CHECKPOINT-V1",
        )
    )


def test_real_encrypted_checkpoint_digest_and_scope_are_verified_in_memory(monkeypatch, tmp_path: Path):
    passphrase = "synthetic-checkpoint-secret-passphrase"
    archive = tmp_path / "test.enc"
    document = {
        "tenant_id": recovery.EXPECTED_TENANT,
        "source_database": recovery.EXPECTED_DATABASE,
        "production_certified": False,
        "collections": {"wilsy_headcount_requisitions": {
            "documents": [{"status": "APPROVED"}], "indexes": [],
        }},
    }
    raw = json_util.dumps(document).encode()
    archive.write_bytes(_cipher_archive(raw, passphrase))
    archive.chmod(0o600)
    monkeypatch.setattr(recovery, "BACKUP_FILE", archive)
    monkeypatch.setattr(recovery, "EXPECTED_DIGEST", hashlib.sha3_256(raw).hexdigest())
    monkeypatch.setattr(recovery.getpass, "getpass", lambda prompt: passphrase)
    recovery._checkpoint()
    assert b"APPROVED" not in archive.read_bytes()
    monkeypatch.setattr(recovery, "EXPECTED_DIGEST", "0" * 64)
    with pytest.raises(recovery.HandoverDenied, match="HANDOVER_CHECKPOINT_DIGEST_MISMATCH"):
        recovery._checkpoint()
    monkeypatch.setattr(recovery, "EXPECTED_DIGEST", hashlib.sha3_256(raw).hexdigest())
    damaged = bytearray(archive.read_bytes())
    damaged[-1] ^= 4
    archive.write_bytes(bytes(damaged))
    with pytest.raises(recovery.HandoverDenied, match="HANDOVER_CHECKPOINT_AUTHENTICATION_FAILED"):
        recovery._checkpoint()


def test_disposable_session_descriptor_refuses_wrong_role_or_duplicate(monkeypatch, tmp_path: Path):
    token = "synthetic-non-functional-only-" + "x" * 64
    descriptor = {
        "schema": "WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1",
        "scope": "DISPOSABLE_HR_BUSINESS_ONLY",
        "origin": "http://127.0.0.1:65436",
        "tenant_id": recovery.EXPECTED_TENANT,
        "production_certified": False,
        "actors": {"hr_manager": {"access_token": token}, "hr_director": {"access_token": token}},
    }
    file = tmp_path / "wilsy-hr-practice-test.json"
    file.write_text(json.dumps(descriptor))
    monkeypatch.setattr(recovery.tempfile, "gettempdir", lambda: str(tmp_path))
    assert recovery._descriptor()["tenant_id"] == recovery.EXPECTED_TENANT
    file2 = tmp_path / "wilsy-hr-practice-extra.json"
    file2.write_text(json.dumps(descriptor))
    with pytest.raises(recovery.HandoverDenied, match="HANDOVER_UNIQUE_SESSION_DESCRIPTOR_REQUIRED"):
        recovery._descriptor()
    file2.unlink()
    descriptor["actors"]["hr_director"] = {}
    file.write_text(json.dumps(descriptor))
    with pytest.raises(recovery.HandoverDenied, match="HANDOVER_ACTORS_UNVERIFIED"):
        recovery._descriptor()


def test_readiness_requires_authenticated_isolated_provider(monkeypatch):
    monkeypatch.setattr(recovery, "_request", lambda port, path, token="": (
        (200, {"state": "CONFIGURED_UNVERIFIED", "encryption_verified": False})
        if path == recovery.READINESS and token == "synthetic-token"
        else (200, {"status": "ok"}) if path == "/api/kernel" else (403, {})
    ))
    recovery._probe(20000, "synthetic-token", timeout=0.2)
    with pytest.raises(recovery.HandoverDenied, match="HANDOVER_AUTHENTICATED_ISOLATED_ENCRYPTION_PREFLIGHT_FAILED"):
        recovery._probe(20000, "unauthorized-token", timeout=0.2)
    monkeypatch.setattr(recovery, "_request", lambda port, path, token="": (
        (200, {"state": "BLOCKED", "encryption_verified": False})
        if path == recovery.READINESS else (200, {"status": "ok"})
    ))
    with pytest.raises(recovery.HandoverDenied, match="HANDOVER_AUTHENTICATED_ISOLATED_ENCRYPTION_PREFLIGHT_FAILED"):
        recovery._probe(20000, "synthetic-token", timeout=0.2)


# ARTIFACT: tests/unit/test_hr_isolated_eos_handover.py
# VERSION: v1.0.0-ENCRYPTED-HANDOVER-FAIL-CLOSED
# AUTHORITY BOUNDARY: Synthetic, mocked, isolated; no real session issuance.
# TENANT POSTURE: Exact disposable tenant without real business interaction.
# FAIL-CLOSED POSTURE: Unexpected runtime or integrity always rejects handover.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
