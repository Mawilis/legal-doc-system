"""TITLE: WILSY HR20 Candidate Evidence Local Storage Discovery Regression
VERSION: v1.1.1-HR20-HISTORICAL-INDEX-READINESS-TEST
AUTHORITY: WILSY OS Core Governance, nonproduction configuration only.
EPITOME: Certify exact-account stack discovery without production or partial-env fallback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr20_candidate_evidence_provider_discovery.py
COLLABORATION / OWNERSHIP: tools/eos/api/candidate_evidence_upload_router.py
CERTIFICATION / UPDATE DATE: 2026-12-01
CHANGELOG: v1.1.1-HR20-HISTORICAL-INDEX-READINESS-TEST supplies collection-shaped doubles so managed startup also certifies the historical evidence index bootstrap before provider readiness.
HISTORICAL CHANGELOG: v1.1.0-HR20-MANAGED-READINESS-TEST certifies managed isolated startup calls exact provider admission and encrypted storage preflight before readiness.
HISTORICAL CHANGELOG: v1.0.0-HR20-CUSTODY-DISCOVERY-TEST establishes local-only S3 custody discovery cases.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No AWS credentials, applicant records or provider mutations.
TENANT BOUNDARY: Provider configuration does not confer tenant IAM.
AUTHORITY BOUNDARY: Never bypass EOS tenant authorization or production configuration.
FINANCIAL AUTHORITY BOUNDARY: No financial execution or real resources.
"""
from __future__ import annotations

import pytest
from types import SimpleNamespace
from fastapi import HTTPException

from tools.eos.api import candidate_evidence_upload_router as target

BUCKET = "wilsy-hr20-candidate-evidence-121014832643-af-south-1"
KEY = "arn:aws:kms:af-south-1:121014832643:key/484a3547-9f3b-458e-82dc-b3fd6964a49d"
STACK_ID = (
    "arn:aws:cloudformation:af-south-1:121014832643:stack/"
    "wilsy-hr20-candidate-evidence-custody/0e551b30-ed93-11f1-9acb-0efff5868abf"
)


class FakeClient:
    def __init__(self, service, stack=None):
        self.service = service
        self.stack = stack

    def describe_stacks(self, **kwargs):
        assert self.service == "cloudformation"
        assert kwargs["StackName"] == "wilsy-hr20-candidate-evidence-custody"
        return {"Stacks": [self.stack]}

    def get_caller_identity(self):
        assert self.service == "sts"
        return {"Account": "121014832643"}


def stack(**changes):
    source = {
        "StackId": STACK_ID,
        "StackStatus": "UPDATE_COMPLETE",
        "Tags": [
            {"Key": "Environment", "Value": "nonproduction"},
            {"Key": "Application", "Value": "WILSY-OS"},
        ],
        "Outputs": [
            {"OutputKey": "CandidateEvidenceBucketName", "OutputValue": BUCKET},
            {"OutputKey": "CandidateEvidenceKeyArn", "OutputValue": KEY},
        ],
    }
    source.update(changes)
    return source


@pytest.fixture
def wiring(monkeypatch):
    calls = []
    state = {"stack": stack()}

    def client(service, *, region_name):
        calls.append((service, region_name))
        return FakeClient(service, stack=state["stack"])

    monkeypatch.setattr(target.boto3, "client", client)
    monkeypatch.setattr(
        target, "CandidateEvidenceS3StorageAdapter",
        lambda config, *, client: (config, client),
    )
    for key in (
        "WILSY_HR_CANDIDATE_EVIDENCE_S3_BUCKET",
        "WILSY_HR_CANDIDATE_EVIDENCE_S3_REGION",
        "WILSY_HR_CANDIDATE_EVIDENCE_S3_KMS_KEY_ID",
        "WILSY_ENV", "ENV",
    ):
        monkeypatch.delenv(key, raising=False)
    return calls, state


def test_local_missing_config_discovers_exact_nonproduction_stack(wiring):
    calls, _ = wiring
    config, _ = target._storage()
    assert (config.bucket, config.region, config.kms_key_id) == (
        BUCKET, "af-south-1", KEY,
    )
    assert [name for name, _ in calls] == ["cloudformation", "sts", "s3"]


def test_explicit_configuration_does_not_discover(wiring, monkeypatch):
    calls, _ = wiring
    monkeypatch.setenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_BUCKET", BUCKET)
    monkeypatch.setenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_REGION", "af-south-1")
    monkeypatch.setenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_KMS_KEY_ID", KEY)
    config, _ = target._storage()
    assert config.kms_key_id == KEY
    assert [name for name, _ in calls] == ["s3"]


@pytest.mark.parametrize("mode", ["production", "prod"])
def test_production_never_discovers(wiring, monkeypatch, mode):
    calls, _ = wiring
    monkeypatch.setenv("WILSY_ENV", mode)
    with pytest.raises(HTTPException) as result:
        target._storage()
    assert result.value.status_code == 503
    assert result.value.detail == "CANDIDATE_EVIDENCE_PROVIDER_NOT_CONFIGURED"
    assert calls == []


def test_partial_configuration_never_mixes_provider_settings(wiring, monkeypatch):
    calls, _ = wiring
    monkeypatch.setenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_BUCKET", BUCKET)
    with pytest.raises(HTTPException) as result:
        target._storage()
    assert result.value.status_code == 503
    assert calls == []


@pytest.mark.parametrize("changes", [
    {"StackStatus": "UPDATE_IN_PROGRESS"},
    {"StackId": STACK_ID.replace("121014832643", "000000000000")},
    {"Tags": [{"Key": "Environment", "Value": "production"}]},
    {"Outputs": []},
])
def test_unverified_stack_fails_closed(wiring, changes):
    _, state = wiring
    state["stack"] = stack(**changes)
    with pytest.raises(HTTPException) as result:
        target._storage()
    assert result.value.status_code == 503
    assert result.value.detail == "CANDIDATE_EVIDENCE_PROVIDER_NOT_CONFIGURED"


def test_managed_startup_requires_provider_preflight(monkeypatch):
    class Collection:
        def create_index(self, *args, **kwargs):
            calls.append(("index", args, kwargs))

    class Database:
        name = "wilsy_l8_8m_r3_engineering_" + "b" * 20

        def __getitem__(self, name):
            return Collection()

    calls = []

    class Registry:
        @staticmethod
        def ensure_indexes(*args):
            calls.append(args)

    class Provider:
        provider_id = "isolated_local_aesgcm_v1"

        @classmethod
        def from_environment(cls, *, database_name):
            assert database_name == Database.name
            calls.append("admitted")
            return cls()

        def preflight(self):
            calls.append("preflight")
            return {
                "provider_id": self.provider_id,
                "database_binding": Database.name,
                "tenant_binding": "browser-tenant-" + "a" * 32,
                "encryption_key_custody": "verified",
                "storage_readback": "verified",
            }

    monkeypatch.setenv("WILSY_ENGINEERING_MANAGED_HR", "1")
    monkeypatch.setenv("WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER", "isolated_local_aesgcm_v1")
    monkeypatch.setattr(target, "_database", lambda: (object(), Database()))
    monkeypatch.setattr(target, "CandidateEvidenceUploadAttemptRegistry", Registry)
    monkeypatch.setattr(target, "CandidateEvidenceRegistry", Registry)
    monkeypatch.setattr(
        "tools.eos.engineering.isolated_candidate_evidence_storage.IsolatedCandidateEvidenceStorage",
        Provider,
    )
    target.ensure_candidate_evidence_upload_indexes()
    assert calls[-2:] == ["admitted", "preflight"]
    assert target._isolated_provider_readiness["storage_readback"] == "verified"


def test_managed_provider_readiness_is_loopback_bounded_and_omits_scope_values(monkeypatch):
    monkeypatch.setenv("WILSY_ENGINEERING_MANAGED_HR", "1")
    monkeypatch.setattr(target, "_isolated_provider_readiness", {
        "provider_id": "isolated_local_aesgcm_v1",
        "database_binding": "exact-database-never-returned",
        "tenant_binding": "browser-tenant-never-returned",
        "encryption_key_custody": "verified",
        "storage_readback": "verified",
    })
    response = target.candidate_evidence_provider_readiness(
        SimpleNamespace(client=SimpleNamespace(host="127.0.0.1"))
    )
    assert response == {
        "status": "READY", "provider": "isolated_local_aesgcm_v1",
        "database_binding": "verified", "tenant_binding": "verified",
        "encryption_key_custody": "verified", "storage_readback": "verified",
    }
    with pytest.raises(HTTPException) as denied:
        target.candidate_evidence_provider_readiness(
            SimpleNamespace(client=SimpleNamespace(host="192.0.2.10"))
        )
    assert denied.value.status_code == 404


# ARTIFACT: tests/unit/test_hr20_candidate_evidence_provider_discovery.py
# VERSION: v1.1.1-HR20-HISTORICAL-INDEX-READINESS-TEST
# AUTHORITY BOUNDARY: Production cannot discover infrastructure implicitly.
# TENANT POSTURE: EOS IAM unchanged.
# FAIL-CLOSED POSTURE: Partial or mismatched stack configuration denies upload.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
