"""TITLE: WILSY HR21 Calendar Production Activation Readiness Gate.
VERSION: v1.0.0-HR21-RUNTIME-ATTESTATION-GATE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Fail closed before declaring a live Google/Microsoft calendar worker.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_calendar_deployment_readiness.py
COLLABORATION / OWNERSHIP: HR21 worker runner, pinned ECS image and task role,
    KMS token custody, provider app credentials, and the separately governed
    HR21 external scheduling service.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR21-RUNTIME-ATTESTATION-GATE checks approved exact image
    digest, actual ECS task, KMS, both provider app secret registrations,
    role/task environment and no false production readiness from dormant AWS.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Only booleans and non-sensitive readiness codes;
    no AWS secret values, OAuth tokens, candidate or provider event identifiers.
TENANT BOUNDARY: No queue reads, cross-tenant discovery or IAM privilege grants.
AUTHORITY BOUNDARY: This read-only infrastructure diagnostic is never proof of
    user OAuth consent, Google/Graph event writes, invitation delivery or RSVP.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns execution.
"""
from __future__ import annotations

import os
import re
from typing import Any

import boto3

_DIGEST = re.compile(r"^sha256:[0-9a-f]{64}$")
_REQUIRED_ENV = frozenset({
    "WILSY_HR21_CALENDAR_KMS_KEY_ID",
    "WILSY_HR21_CALENDAR_WORKER_TENANT_ID",
})
_REQUIRED_SECRETS = frozenset({
    "MONGODB_URI",
    "WILSY_HR21_CALENDAR_GOOGLE_CLIENT_ID",
    "WILSY_HR21_CALENDAR_GOOGLE_CLIENT_SECRET",
    "WILSY_HR21_CALENDAR_MICROSOFT_CLIENT_ID",
    "WILSY_HR21_CALENDAR_MICROSOFT_CLIENT_SECRET",
})


class CalendarDeploymentReadinessError(RuntimeError):
    """Typed non-sensitive refusal to certify calendar deployment."""


def assess(
    *,
    ecs: Any,
    kms: Any,
    secrets: Any,
    cluster: str,
    task_definition: str,
    approved_image_digest: str,
    require_running: bool = True,
) -> dict[str, object]:
    """Read independently configured AWS infrastructure without mutation.

    Caller must supply an exact CI-approved HR21 image digest. An old image,
    missing provider app registration, absent KMS key, task without running
    evidence, or missing environment produces NOT_READY. This diagnostic
    never reads secret values or substitutes for provider consent.
    """
    if not isinstance(cluster, str) or not cluster.strip():
        raise CalendarDeploymentReadinessError("CALENDAR_CLUSTER_REQUIRED")
    if not isinstance(task_definition, str) or not task_definition.strip():
        raise CalendarDeploymentReadinessError("CALENDAR_TASK_DEFINITION_REQUIRED")
    if not isinstance(approved_image_digest, str) or not _DIGEST.fullmatch(
        approved_image_digest
    ):
        raise CalendarDeploymentReadinessError("CALENDAR_APPROVED_IMAGE_DIGEST_REQUIRED")
    errors: list[str] = []

    task = ecs.describe_task_definition(
        taskDefinition=task_definition
    )["taskDefinition"]
    containers = [
        row for row in task.get("containerDefinitions", [])
        if row.get("name") == "python-eos"
    ]
    if len(containers) != 1:
        errors.append("CALENDAR_WORKER_CONTAINER_MISSING")
        container = {}
    else:
        container = containers[0]
    image = container.get("image", "")
    if not isinstance(image, str) or not image.endswith(
        "@" + approved_image_digest
    ):
        errors.append("CALENDAR_WORKER_APPROVED_IMAGE_MISMATCH")
    if not task.get("taskRoleArn") or not task.get("executionRoleArn"):
        errors.append("CALENDAR_WORKER_RUNTIME_ROLES_MISSING")
    env = {row.get("name"): row.get("value")
           for row in container.get("environment", [])}
    if any(not env.get(name) for name in _REQUIRED_ENV):
        errors.append("CALENDAR_WORKER_ENVIRONMENT_INCOMPLETE")
    if not env.get("WILSY_HR21_CALENDAR_REDIRECT_URI", "").startswith("https://"):
        errors.append("CALENDAR_CALLBACK_NOT_HTTPS")
    elif not env["WILSY_HR21_CALENDAR_REDIRECT_URI"].split("?", 1)[0].endswith(
        "/people/overview"
    ):
        errors.append("CALENDAR_CALLBACK_ROUTE_MISMATCH")
    container_secrets = {
        row.get("name"): row.get("valueFrom")
        for row in container.get("secrets", [])
    }
    missing = _REQUIRED_SECRETS - container_secrets.keys()
    if missing:
        errors.append("CALENDAR_PROVIDER_APP_CREDENTIALS_MISSING")
    for name in sorted(_REQUIRED_SECRETS & container_secrets.keys()):
        reference = container_secrets[name]
        if not isinstance(reference, str) or not reference:
            errors.append("CALENDAR_SECRET_REFERENCE_INVALID")
            continue
        try:
            result = secrets.describe_secret(SecretId=reference)
            if result.get("DeletedDate"):
                errors.append("CALENDAR_SECRET_PENDING_DELETION")
        except Exception:
            errors.append("CALENDAR_SECRET_NOT_READABLE")
    key = env.get("WILSY_HR21_CALENDAR_KMS_KEY_ID")
    if key:
        try:
            row = kms.describe_key(KeyId=key)["KeyMetadata"]
            if row.get("KeyState") != "Enabled":
                errors.append("CALENDAR_KMS_KEY_NOT_ENABLED")
        except Exception:
            errors.append("CALENDAR_KMS_KEY_NOT_READABLE")
    if require_running:
        try:
            tasks = ecs.list_tasks(cluster=cluster, desiredStatus="RUNNING")
            if not tasks.get("taskArns"):
                errors.append("CALENDAR_WORKER_NOT_RUNNING")
            else:
                details = ecs.describe_tasks(
                    cluster=cluster, tasks=tasks["taskArns"][:100]
                ).get("tasks", [])
                if not any(
                    item.get("taskDefinitionArn") == task.get("taskDefinitionArn")
                    and item.get("lastStatus") == "RUNNING"
                    for item in details
                ):
                    errors.append("CALENDAR_APPROVED_WORKER_NOT_RUNNING")
        except Exception:
            errors.append("CALENDAR_WORKER_STATUS_UNAVAILABLE")
    return {"status": "NOT_READY" if errors else "INFRASTRUCTURE_READY",
            "errors": sorted(set(errors)),
            "provider_connection_verified": False,
            "external_event_verified": False,
            "invitation_delivery_verified": False,
            "rsvp_verified": False,
            "candidate_self_scheduling_verified": False}


def main() -> int:
    """Emit only infrastructure readiness codes; no credentials or provider claims."""
    region = os.environ.get("AWS_REGION", "af-south-1")
    cluster = os.environ.get("WILSY_HR21_CALENDAR_CLUSTER", "")
    task = os.environ.get("WILSY_HR21_CALENDAR_TASK_DEFINITION", "")
    digest = os.environ.get("WILSY_HR21_CALENDAR_APPROVED_IMAGE_DIGEST", "")
    try:
        result = assess(
            ecs=boto3.client("ecs", region_name=region),
            kms=boto3.client("kms", region_name=region),
            secrets=boto3.client("secretsmanager", region_name=region),
            cluster=cluster, task_definition=task,
            approved_image_digest=digest,
        )
    except Exception:
        print("HR21 calendar: NOT_READY; infrastructure source unavailable")
        return 1
    print("HR21 calendar: " + result["status"])
    for error in result["errors"]:
        print(error)
    print("External provider event, invitation, RSVP and candidate self-scheduling: UNVERIFIED")
    return 0 if result["status"] == "INFRASTRUCTURE_READY" else 1


if __name__ == "__main__":
    raise SystemExit(main())


# ARTIFACT: tools/eos/saas/hr/interview_calendar_deployment_readiness.py
# VERSION: v1.0.0-HR21-RUNTIME-ATTESTATION-GATE
# AUTHORITY BOUNDARY: Read-only AWS infrastructure, never provider authorization.
# TENANT POSTURE: No cross-tenant records or queue mutation.
# FAIL-CLOSED POSTURE: Dormant resources and missing secrets remain NOT_READY.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
