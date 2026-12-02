"""TITLE: WILSY HR21 infrastructure readiness gate tests.
VERSION: v1.0.0-HR21-FAIL-CLOSED-AWS-GATE-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Distinguish a fully specified synthetic AWS task from missing
    approved image, unconfigured provider credentials and dormant ECS runtime.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_calendar_deployment_readiness.py
COLLABORATION / OWNERSHIP: interview_calendar_deployment_readiness.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR21-FAIL-CLOSED-AWS-GATE-CERT adds isolated AWS client
    contracts without network or credentials and enforces no external claim.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic only; no provider tokens, PII or network.
TENANT BOUNDARY: Infrastructure diagnostic cannot inspect tenant records.
AUTHORITY BOUNDARY: Infrastructure readiness never certifies live provider state.
FINANCIAL AUTHORITY BOUNDARY: No monetary authority.
"""
from __future__ import annotations

import pytest
from tools.eos.saas.hr.interview_calendar_deployment_readiness import (
    CalendarDeploymentReadinessError, assess,
)

DIGEST = "sha256:" + "a" * 64


class ECS:
    """Synthetic exact task and current task evidence."""
    def __init__(self):
        self.image = "123.dkr.ecr.af-south-1.amazonaws.com/wilsy/hr21@" + DIGEST
        self.running = True
        self.credentials = True

    def describe_task_definition(self, *, taskDefinition):
        assert taskDefinition == "hr21:4"
        names = (
            "MONGODB_URI", "WILSY_HR21_CALENDAR_GOOGLE_CLIENT_ID",
            "WILSY_HR21_CALENDAR_GOOGLE_CLIENT_SECRET",
            "WILSY_HR21_CALENDAR_MICROSOFT_CLIENT_ID",
            "WILSY_HR21_CALENDAR_MICROSOFT_CLIENT_SECRET",
        )
        return {"taskDefinition": {
            "taskDefinitionArn": "arn:aws:ecs:af-south-1:123:task-definition/hr21:4",
            "taskRoleArn": "task", "executionRoleArn": "execution",
            "containerDefinitions": [{
                "name": "python-eos", "image": self.image,
                "environment": [
                    {"name": "WILSY_HR21_CALENDAR_KMS_KEY_ID", "value": "alias/hr21"},
                    {"name": "WILSY_HR21_CALENDAR_WORKER_TENANT_ID", "value": "tenant-A"},
                    {"name": "WILSY_HR21_CALENDAR_REDIRECT_URI",
                     "value": "https://wilsy.example/people/overview"},
                ],
                "secrets": [
                    {"name": name, "valueFrom": "arn:secret:" + name}
                    for name in (names if self.credentials else names[:1])
                ],
            }],
        }}

    def list_tasks(self, *, cluster, desiredStatus):
        assert cluster == "hr21-cluster" and desiredStatus == "RUNNING"
        return {"taskArns": ["task-A"] if self.running else []}

    def describe_tasks(self, *, cluster, tasks):
        return {"tasks": [{
            "lastStatus": "RUNNING",
            "taskDefinitionArn": "arn:aws:ecs:af-south-1:123:task-definition/hr21:4",
        }]}


class KMS:
    """Synthetic enabled key metadata without cryptographic material."""
    def describe_key(self, *, KeyId):
        assert KeyId == "alias/hr21"
        return {"KeyMetadata": {"KeyState": "Enabled"}}


class Secrets:
    """Synthetic presence-only registration metadata."""
    def describe_secret(self, *, SecretId):
        assert SecretId.startswith("arn:secret:")
        return {"Name": SecretId}


def run(ecs):
    """Evaluate only AWS metadata with explicit approved immutable digest."""
    return assess(
        ecs=ecs, kms=KMS(), secrets=Secrets(),
        cluster="hr21-cluster", task_definition="hr21:4",
        approved_image_digest=DIGEST,
    )


def test_infrastructure_ready_never_means_provider_delivered():
    """All metadata may pass while provider states remain unverified."""
    result = run(ECS())
    assert result["status"] == "INFRASTRUCTURE_READY"
    assert result["errors"] == []
    assert not any(value for key, value in result.items()
                   if key.endswith("_verified"))


def test_dormant_ecs_and_missing_provider_secrets_block_readiness():
    """Neither an existing task definition nor Mongo alone implies a worker."""
    ecs = ECS()
    ecs.running = False
    ecs.credentials = False
    result = run(ecs)
    assert result["status"] == "NOT_READY"
    assert "CALENDAR_WORKER_NOT_RUNNING" in result["errors"]
    assert "CALENDAR_PROVIDER_APP_CREDENTIALS_MISSING" in result["errors"]


def test_old_image_never_certifies_current_hr21_code():
    """The deployed digest must match the explicitly approved immutable image."""
    ecs = ECS()
    ecs.image = ecs.image.replace("a" * 64, "b" * 64)
    assert "CALENDAR_WORKER_APPROVED_IMAGE_MISMATCH" in run(ecs)["errors"]


@pytest.mark.parametrize("digest", ["", "latest", "sha256:abc", "sha256:" + "G" * 64])
def test_missing_or_mutable_approval_is_refused(digest):
    """No mutable tag, absent digest or malformed approval can certify."""
    with pytest.raises(CalendarDeploymentReadinessError):
        assess(ecs=ECS(), kms=KMS(), secrets=Secrets(),
               cluster="hr21-cluster", task_definition="hr21:4",
               approved_image_digest=digest)


# ARTIFACT: tests/unit/test_hr21_calendar_deployment_readiness.py
# VERSION: v1.0.0-HR21-FAIL-CLOSED-AWS-GATE-CERT
# AUTHORITY BOUNDARY: Synthetic AWS only, no provider or IAM certification.
# TENANT POSTURE: No EOS database mutations or cross-tenant projections.
# FAIL-CLOSED POSTURE: Missing credentials, task or image remains NOT_READY.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
