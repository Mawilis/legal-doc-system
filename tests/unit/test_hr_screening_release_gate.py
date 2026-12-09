"""TITLE: WILSY HR Production Release Gate Regression Suite.
VERSION: v1.1.0-IMMUTABLE-RELEASE-TASK
AUTHORITY: CI-only gate regression certification.
EPITOME: Reject missing KMS, disposable crypto, missing roles, and absent runtime.
ABSOLUTE CANONICAL PATH: tests/unit/test_hr_screening_release_gate.py
COLLABORATION / OWNERSHIP: EOS deployment HR screening gate.
CERTIFICATION / UPDATE DATE: 2026-12-09.
CHANGELOG: v1.1.0-IMMUTABLE-RELEASE-TASK certifies task identity custody, isolated test provider denial, and no-task deployment boundaries.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic configurations only; no credentials or live KMS usage.
TENANT BOUNDARY: Crypto scope is a pinned exact-region, exact-key production identity.
AUTHORITY BOUNDARY: Pure unit tests, no IAM alteration.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

from tools.eos.deployment.hr_screening_release_gate import (
    audit_task_definition, evaluate_service,
)

KEY = "arn:aws:kms:af-south-1:123456789012:key/01234567-89ab-cdef-0123-456789abcdef"


def task(config=None, names=None):
    environment = {
        "WILSY_HR_APPLICANT_KMS_KEY_ID": KEY,
        "AWS_REGION": "af-south-1",
        "WILSY_ENV": "production",
    }
    environment.update(config or {})
    return {
        "taskRoleArn": "arn:aws:iam::123456789012:role/hr-task",
        "executionRoleArn": "arn:aws:iam::123456789012:role/hr-exec",
        "containerDefinitions": [
            {"name": "python-eos",
             "image": "123456789012.dkr.ecr.af-south-1.amazonaws.com/wilsy-eos@sha256:" + "a" * 64,
             "environment": [{"name":name, "value":value} for name,value in environment.items()]},
        ],
    }


def test_release_accepts_scoped_kms_task():
    assert audit_task_definition(task(), container="python-eos", key_arn=KEY) == []


def test_release_blocks_old_evidence_only_task():
    missing = task()
    missing["containerDefinitions"][0]["environment"] = [
        x for x in missing["containerDefinitions"][0]["environment"]
        if x["name"] != "WILSY_HR_APPLICANT_KMS_KEY_ID"
    ]
    assert "APPLICANT_KMS_KEY_NOT_PINNED" in audit_task_definition(
        missing, container="python-eos", key_arn=KEY,
    )


def test_release_denies_inmemory_engineering_crypto():
    configured = task({
        "WILSY_HR_APPLICANT_KMS_PROVIDER": "ISOLATED_AESGCM",
        "WILSY_ENGINEERING_MANAGED_HR": "1",
    })
    errors = audit_task_definition(configured, container="python-eos", key_arn=KEY)
    assert "DISPOSABLE_CRYPTO_PROVIDER_PRESENT" in errors
    assert "ENGINEERING_ISOLATION_FLAG_PRESENT" in errors


def test_release_denies_mutable_image_and_missing_production_environment():
    mutable = task({"WILSY_ENV": ""})
    mutable["containerDefinitions"][0]["image"] = "example:latest"
    issues = audit_task_definition(mutable, container="python-eos", key_arn=KEY)
    assert "HR_CONTAINER_IMAGE_DIGEST_NOT_PINNED" in issues
    assert "PRODUCTION_ENVIRONMENT_IDENTITY_REQUIRED" in issues


def test_release_denies_foreign_account_iam_role():
    configured = task()
    configured["taskRoleArn"] = "arn:aws:iam::999999999999:role/foreign"
    assert "HR_RUNTIME_ROLE_ACCOUNT_MISMATCH" in audit_task_definition(
        configured, container="python-eos", key_arn=KEY,
    )


def test_release_denies_missing_iam_role():
    configured = task()
    configured["taskRoleArn"] = ""
    assert "HR_TASK_ROLE_MISSING" in audit_task_definition(
        configured, container="python-eos", key_arn=KEY,
    )


def test_release_denies_stopped_service_or_unhealthy_tasks():
    service = {"status":"ACTIVE", "desiredCount":1, "runningCount":0, "taskDefinition":"task-revision:9"}
    errors = evaluate_service(service, [])
    assert "HR_SERVICE_HAS_NO_RUNNING_TASK" in errors
    assert "HR_RUNTIME_HEALTH_OR_REVISION_NOT_VERIFIED" in errors


def test_release_accepts_healthy_running_task():
    service = {"status":"ACTIVE", "desiredCount":1, "runningCount":1, "taskDefinition":"task-revision:9"}
    assert evaluate_service(service, [{
        "lastStatus":"RUNNING", "healthStatus":"HEALTHY", "taskDefinitionArn":"task-revision:9",
    }]) == []




def test_release_denies_stale_healthy_task_revision():
    service = {"status":"ACTIVE", "desiredCount":1, "runningCount":1, "taskDefinition":"task-revision:9"}
    errors = evaluate_service(service, [{
        "lastStatus":"RUNNING", "healthStatus":"HEALTHY", "taskDefinitionArn":"task-revision:8",
    }])
    assert "HR_RUNTIME_HEALTH_OR_REVISION_NOT_VERIFIED" in errors

# ARTIFACT: tests/unit/test_hr_screening_release_gate.py
# VERSION: v1.1.0-IMMUTABLE-RELEASE-TASK
# AUTHORITY BOUNDARY: Tests only.
# TENANT POSTURE: Synthetic crypto and IAM inputs only.
# FAIL-CLOSED POSTURE: A missing key or runtime rejects promotion.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
