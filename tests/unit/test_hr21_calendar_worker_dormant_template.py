"""TITLE: WILSY HR21 dormant calendar infrastructure contract certification.
VERSION: v1.0.1-HR21-PRIVATE-EGRESS-CONTRACT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Guard fail-closed infrastructure-as-code against enabling calendar
    provider writes or leaking OAuth credentials through source code.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_calendar_worker_dormant_template.py
COLLABORATION / OWNERSHIP: infrastructure/aws/hr21-calendar-worker-dormant.yaml,
    HR21 worker entrypoint and AWS CloudFormation.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.1-HR21-PRIVATE-EGRESS-CONTRACT rejects public-IP Fargate launch and production runtime flags in the dormant template.\nHISTORICAL CHANGELOG: v1.0.0-HR21-DORMANT-DEPLOYMENT-CONTRACT checks mandatory
    immutable image, disabled schedule, bound tenant, credential references
    and no unrestricted task-role permission.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No secret material, service deployment or network.
TENANT BOUNDARY: Explicit tenant task configuration and no wildcard KMS grant.
AUTHORITY BOUNDARY: No scheduler activation or authenticated provider claim.
FINANCIAL AUTHORITY BOUNDARY: No financial execution.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "infrastructure/aws/hr21-calendar-worker-dormant.yaml"


def _template():
    """Load JSON-subset YAML after removing sovereign comment metadata."""
    source = "\n".join(line for line in TEMPLATE.read_text().splitlines()
                       if not line.startswith("#"))
    return json.loads(source)


def test_calendar_scheduler_dormant_and_pinned_to_fargate():
    """A published template cannot activate provider network execution."""
    data = _template()
    resources = data["Resources"]
    schedule = resources["DisabledCalendarSchedule"]["Properties"]
    assert schedule["State"] == "DISABLED"
    assert schedule["ScheduleExpression"] == "rate(5 minutes)"
    target = schedule["Target"]
    assert target["EcsParameters"]["LaunchType"] == "FARGATE"
    assert target["EcsParameters"]["TaskCount"] == 1
    assert target["EcsParameters"]["NetworkConfiguration"]["AwsvpcConfiguration"]["AssignPublicIp"] == "DISABLED"
    task = resources["CalendarWorkerTask"]["Properties"]
    assert task["RequiresCompatibilities"] == ["FARGATE"]
    assert data["Parameters"]["ApprovedImageUri"]["AllowedPattern"].endswith(
        "@sha256:[0-9a-f]{64}$"
    )
    container, = task["ContainerDefinitions"]
    assert container["Image"] == {"Ref": "ApprovedImageUri"}
    assert container["Command"] == [
        "python", "-m", "tools.eos.saas.hr.interview_calendar_worker_runner"
    ]


def test_calendar_tenant_and_provider_credentials_are_not_baked_into_image():
    """Runtime must source only secret references and one explicit tenant."""
    container, = _template()["Resources"]["CalendarWorkerTask"]["Properties"][
        "ContainerDefinitions"
    ]
    env = {row["Name"]: row["Value"] for row in container["Environment"]}
    secret_names = {row["Name"] for row in container["Secrets"]}
    assert env["WILSY_ENV"] == "nonproduction"
    assert env["WILSY_HR21_CALENDAR_WORKER_TENANT_ID"] == {"Ref": "TenantId"}
    assert env["WILSY_HR21_CALENDAR_KMS_KEY_ID"] == {
        "Ref": "CalendarKmsKeyArn"
    }
    assert {
        "MONGODB_URI",
        "WILSY_HR21_CALENDAR_GOOGLE_CLIENT_ID",
        "WILSY_HR21_CALENDAR_GOOGLE_CLIENT_SECRET",
        "WILSY_HR21_CALENDAR_MICROSOFT_CLIENT_ID",
        "WILSY_HR21_CALENDAR_MICROSOFT_CLIENT_SECRET",
    } == secret_names
    assert all(isinstance(row["ValueFrom"], dict)
               and "Ref" in row["ValueFrom"] for row in container["Secrets"])


def test_calendar_task_iam_is_not_a_global_admin():
    """Worker task role may use only selected existing key operations."""
    resources = _template()["Resources"]
    policies = resources["CalendarWorkerTaskRole"]["Properties"]["Policies"]
    statements = policies[0]["PolicyDocument"]["Statement"]
    assert statements == [{
        "Effect": "Allow",
        "Action": ["kms:Decrypt", "kms:Encrypt", "kms:DescribeKey"],
        "Resource": {"Ref": "CalendarKmsKeyArn"},
    }]
    assert resources["DisabledCalendarSchedule"]["Properties"]["State"] == "DISABLED"


# ARTIFACT: tests/unit/test_hr21_calendar_worker_dormant_template.py
# VERSION: v1.0.1-HR21-PRIVATE-EGRESS-CONTRACT
# AUTHORITY BOUNDARY: Read-only code certification, never provider execution.
# TENANT POSTURE: Explicit deployment tenant; no implicit cross-tenant dispatch.
# FAIL-CLOSED POSTURE: Scheduler must remain disabled.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
