"""TITLE: WILSY HR20 protected applicant KMS readiness regression.
VERSION: v1.2.0-REBOUND-CUSTODY-READINESS
AUTHORITY: WILSY OS Core Governance / Python EOS.
EPITOME: Prevent personal applicant data admission when dedicated KMS
         configuration is absent; never report encryption success on env alone.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr20_applicant_kms_readiness.py
COLLABORATION / OWNERSHIP: hiring_lifecycle_router, client HR protected admission.
CERTIFICATION / UPDATE DATE: 2026-12-01
CHANGELOG: v1.2.0-REBOUND-CUSTODY-READINESS protects the recovered revision-four audit boundary in both startup and proof export.
HISTORICAL CHANGELOG: v1.1.0-HR20-RESTORED-CUSTODY-READINESS protects restored HR with an existing-key and canonical profile-decryption preflight; no replacement key or profile write is permitted.
HISTORICAL CHANGELOG: v1.0.0-HR20-ENCRYPTION-FAIL-CLOSED verifies configuration failure and qualified preflight evidence.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No applicant PII or AWS secrets are used.
TENANT BOUNDARY: Runtime readiness does not bypass authorized candidate create.
AUTHORITY BOUNDARY: IAM dependency remains attached to the route.
FINANCIAL AUTHORITY BOUNDARY: Read-only; no key created.
"""
import asyncio
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from tools.eos.api import hiring_lifecycle_router as route


def test_missing_applicant_kms_configuration_is_blocked_before_storage(monkeypatch):
    monkeypatch.delenv("AWS_REGION", raising=False)
    monkeypatch.delenv("WILSY_HR_APPLICANT_KMS_KEY_ID", raising=False)
    context = SimpleNamespace(tenant_id="tenant-A")
    readiness = asyncio.run(route.applicant_profile_readiness(context=context))
    assert readiness == {
        "state": "BLOCKED",
        "reason": "APPLICANT_PROFILE_KMS_CONFIGURATION_REQUIRED",
        "encryption_verified": False,
    }
    with pytest.raises(HTTPException) as exc:
        route._profile_registry(None)
    assert exc.value.status_code == 503
    assert exc.value.detail == "APPLICANT_PROFILE_KMS_CONFIGURATION_REQUIRED"


def test_configured_environment_is_never_misreported_as_encrypted(monkeypatch):
    monkeypatch.setenv("AWS_REGION", "af-south-1")
    monkeypatch.setenv(
        "WILSY_HR_APPLICANT_KMS_KEY_ID", "alias/wilsy/hr-applicant-profiles",
    )
    result = asyncio.run(route.applicant_profile_readiness(
        context=SimpleNamespace(tenant_id="tenant-A"),
    ))
    assert result["state"] == "CONFIGURED_UNVERIFIED"
    assert result["encryption_verified"] is False
    assert result["reason"] is None


def test_managed_runner_requires_existing_restored_key_and_profile_decryption_preflight():
    source = (Path(__file__).parents[2] / "tests/e2e/run-browser-cert.mjs").read_text()
    assert ".wilsy-isolated-applicant-keys" in source
    assert "BROWSER_CERT_MANAGED_APPLICANT_KEY_CUSTODY_UNVERIFIED" in source
    assert "BROWSER_CERT_MANAGED_APPLICANT_PROFILE_' + stage + '_UNVERIFIED" in source
    assert 'stage = "CANONICAL_PROFILE_DECRYPTION"' in source
    assert "registry.verify_reference" in source
    # A restored profile cannot silently receive a fresh key.
    profile_start = source.index("const profileKeyPath = durableHr")
    durable_branch = source[source.index("if (durableHr) {", profile_start):source.index("} else {", profile_start)]
    assert "writeFile(profileKeyPath, randomBytes(32)" not in durable_branch


def test_rebound_candidate_requires_matching_committed_recovery_evidence():
    root = Path(__file__).parents[2]
    runner = (root / "tests/e2e/run-browser-cert.mjs").read_text()
    router = (root / "tools/eos/api/engineering_local_test_router.py").read_text()
    export = router.split("def _prepare_synthetic_identity_proof()", 1)[1]
    for source in (runner, export):
        assert "CandidateApplication.from_dict" in source
        assert "result.candidate_revision_before" in source
        assert "result.candidate_revision_after" in source
        assert "SYNTHETIC_REPLACEMENT_AND_REBIND_VERIFIED" in source
        assert "replacement_profile_reference" in source
    assert "registry.verify_reference" in runner
    assert "verify_candidate_enrollment_identity_attestation" in export


# ARTIFACT: tests/unit/test_hr20_applicant_kms_readiness.py
# VERSION: v1.2.0-REBOUND-CUSTODY-READINESS
# AUTHORITY BOUNDARY: Configuration detection, not encryption or grant proof.
# TENANT POSTURE: Source authorization remains FastAPI dependency.
# FAIL-CLOSED POSTURE: Never accept plaintext on KMS configuration failure.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
