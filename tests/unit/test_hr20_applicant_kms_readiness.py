"""TITLE: WILSY HR20 protected applicant KMS readiness regression.
VERSION: v1.0.0-HR20-ENCRYPTION-FAIL-CLOSED
AUTHORITY: WILSY OS Core Governance / Python EOS.
EPITOME: Prevent personal applicant data admission when dedicated KMS
         configuration is absent; never report encryption success on env alone.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr20_applicant_kms_readiness.py
COLLABORATION / OWNERSHIP: hiring_lifecycle_router, client HR protected admission.
CERTIFICATION / UPDATE DATE: 2026-12-01
CHANGELOG: v1.0.0-HR20-ENCRYPTION-FAIL-CLOSED verifies configuration failure and qualified preflight evidence.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No applicant PII or AWS secrets are used.
TENANT BOUNDARY: Runtime readiness does not bypass authorized candidate create.
AUTHORITY BOUNDARY: IAM dependency remains attached to the route.
FINANCIAL AUTHORITY BOUNDARY: Read-only; no key created.
"""
import asyncio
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


# ARTIFACT: tests/unit/test_hr20_applicant_kms_readiness.py
# VERSION: v1.0.0-HR20-ENCRYPTION-FAIL-CLOSED
# AUTHORITY BOUNDARY: Configuration detection, not encryption or grant proof.
# TENANT POSTURE: Source authorization remains FastAPI dependency.
# FAIL-CLOSED POSTURE: Never accept plaintext on KMS configuration failure.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
