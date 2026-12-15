"""TITLE: WILSY managed-HR AWS credential scope regression certificate.
VERSION: v1.1.0-AUTHORITY-SOURCE-SEPARATION
AUTHORITY: WILSY OS Core Governance; launcher and isolated provider boundaries.
EPITOME: Proves the restored-HR launcher preserves legitimate AWS discovery for
         login, STS, MFA/KMS and CIPC while the local evidence provider remains
         explicitly cloud-custody denied.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_managed_hr_aws_credential_scope.py
COLLABORATION / OWNERSHIP: scripts/start-dev-stack.sh, scripts/start-eos-local-mfa.sh, isolated evidence provider.
CERTIFICATION / UPDATE DATE: 2026-12-15
CHANGELOG: v1.1.0-AUTHORITY-SOURCE-SEPARATION proves the restored practice
    database is provider-only and cannot replace the governed EOS authentication
    source; v1.0.0-MANAGED-AWS-CREDENTIAL-SCOPE certifies no pre-authentication
    AWS config masking, consistent profiles, isolated local custody admission,
    exact Mongo binding and fail-closed identity boundaries.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Static launcher contracts and synthetic provider
    scopes only; no credentials, tokens, applicant records or AWS calls.
TENANT BOUNDARY: Provider tests use one synthetic tenant and exact database.
AUTHORITY BOUNDARY: Tests confer no IAM, AWS, tenant or business authority.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; no financial execution.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest

from tools.eos.engineering.isolated_candidate_evidence_storage import (
    CandidateEvidenceProviderError,
    IsolatedCandidateEvidenceStorage,
    PROVIDER_ID,
)


ROOT = Path(__file__).resolve().parents[2]
START = (ROOT / "scripts/start-dev-stack.sh").read_text()
MFA = (ROOT / "scripts/start-eos-local-mfa.sh").read_text()
DATABASE = "wilsy_l8_8m_r3_engineering_" + "a" * 20
TENANT = "browser-tenant-" + "b" * 32


def _provider_env(root: Path) -> dict[str, str]:
    return {
        "WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER": PROVIDER_ID,
        "WILSY_HR_CANDIDATE_EVIDENCE_CLOUD_ACCESS": "DENIED",
        "WILSY_ENGINEERING_TEST_MODE": "isolated",
        "WILSY_ENGINEERING_MANAGED_HR": "1",
        "WILSY_ENV": "test",
        "ENV": "development",
        "AWS_EC2_METADATA_DISABLED": "true",
        "AWS_PROFILE": "wilsy-eos-mfa-local",
        "AWS_SHARED_CREDENTIALS_FILE": "/authorized/aws/credentials",
        "AWS_CONFIG_FILE": "/authorized/aws/config",
        "MONGODB_URI": "mongodb+srv://authorized.example/wilsy",
        "WILSY_HR_CANDIDATE_EVIDENCE_MONGODB_URI": f"mongodb://127.0.0.1:27021/{DATABASE}?replicaSet=wilsyVendorCertRS",
        "WILSY_HR_CANDIDATE_EVIDENCE_DATABASE": DATABASE,
        "WILSY_HR_CANDIDATE_EVIDENCE_TENANT": TENANT,
        "WILSY_HR_CANDIDATE_EVIDENCE_ROOT": str(root),
    }


def test_root_launcher_does_not_hide_aws_configuration_before_login():
    assert "aws login --profile wilsy-legal-cert --region af-south-1" in START
    assert "aws sts get-caller-identity --profile \"$profile\" --region af-south-1" in START
    assert "export AWS_SHARED_CREDENTIALS_FILE=/dev/null" not in START
    assert "export AWS_CONFIG_FILE=/dev/null" not in START
    assert "WILSY_HR_CANDIDATE_EVIDENCE_CLOUD_ACCESS=DENIED" in START
    assert "&directConnection=true&authSource=admin" in START
    assert "WILSY_HR_CANDIDATE_EVIDENCE_MONGODB_URI" in START
    assert "export MONGODB_URI=\"mongodb://127.0.0.1:27021" not in START
    assert START.index("aws login --profile") < START.index("Starting EOS through")


def test_mfa_launcher_preserves_aws_context_and_rejects_hidden_managed_config():
    assert 'AWS_ADMIN_PROFILE="${WILSY_EOS_AWS_ADMIN_PROFILE:-wilsy-legal-cert}"' in MFA
    assert 'AWS_RUNTIME_PROFILE="${WILSY_EOS_AWS_RUNTIME_PROFILE:-wilsy-eos-mfa-local}"' in MFA
    assert 'WILSY_HR_CANDIDATE_EVIDENCE_CLOUD_ACCESS:-' in MFA
    assert "AWS_CONFIGURATION_HIDDEN_BEFORE_AUTHENTICATION" in MFA
    assert 'aws cloudformation describe-stacks' in MFA
    assert 'aws sts get-caller-identity --query Arn' in MFA
    assert 'global_principal_mfa_kms_probe' in MFA
    assert 'CIPC_EVIDENCE_ROLE_MISMATCH' in MFA
    assert 'MONGODB_URI remains the sole database connection authority' in MFA


def test_isolated_provider_accepts_legitimate_aws_config_without_using_cloud_storage(tmp_path: Path):
    environment = _provider_env(tmp_path / "custody")
    provider = IsolatedCandidateEvidenceStorage.from_environment(
        database_name=DATABASE, environ=environment,
    )
    assert provider.provider_id == PROVIDER_ID


def test_isolated_provider_uses_practice_uri_without_replacing_eos_auth_source(tmp_path: Path):
    environment = _provider_env(tmp_path / "custody")
    provider = IsolatedCandidateEvidenceStorage.from_environment(
        database_name=DATABASE, environ=environment,
    )
    assert provider.database_name == DATABASE
    assert environment["MONGODB_URI"].endswith("/wilsy")


@pytest.mark.parametrize(
    "change",
    [
        {"WILSY_HR_CANDIDATE_EVIDENCE_CLOUD_ACCESS": ""},
        {"WILSY_HR_CANDIDATE_EVIDENCE_CLOUD_ACCESS": "AWS_S3"},
        {"AWS_ACCESS_KEY_ID": "must-not-be-used"},
        {"WILSY_ENV": "production"},
        {"WILSY_HR_CANDIDATE_EVIDENCE_MONGODB_URI": "mongodb://127.0.0.1:27021/other?replicaSet=wilsyVendorCertRS"},
    ],
)
def test_isolated_provider_denies_cloud_fallback_or_scope_drift(tmp_path: Path, change: dict[str, str]):
    environment = _provider_env(tmp_path / "custody")
    environment.update(change)
    with pytest.raises(CandidateEvidenceProviderError):
        IsolatedCandidateEvidenceStorage.from_environment(
            database_name=DATABASE, environ=environment,
        )


def test_canonical_dual_startup_remains_one_launcher_path():
    package = (ROOT / "package.json").read_text()
    assert '"dev": "bash scripts/start-dev-stack.sh"' in package
    assert 'bash "$ROOT_DIR/scripts/start-eos-local-mfa.sh" &' in START
    assert 'node node_modules/vite/bin/vite.js' in START


# ARTIFACT: test_managed_hr_aws_credential_scope.py
# VERSION: v1.1.0-AUTHORITY-SOURCE-SEPARATION
# AUTHORITY BOUNDARY: Static launcher and synthetic provider contract only.
# TENANT POSTURE: Exact synthetic database and tenant; no external data.
# FAIL-CLOSED POSTURE: Hidden AWS configuration, authority-source replacement, cloud fallback and scope drift fail tests.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no financial action.
# END OF WILSY OS SOVEREIGN ARTIFACT
