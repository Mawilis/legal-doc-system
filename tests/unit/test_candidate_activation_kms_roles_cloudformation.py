"""TITLE: Candidate activation KMS and IAM CloudFormation contract tests.
VERSION: v1.0.4-CANDIDATE-ACTIVATION-KMS-IAM-TEST
AUTHORITY: Source-level CloudFormation contract; no deployed AWS authority.
EPITOME: Enforce split publisher/worker roles, KMS purpose boundary and queue isolation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_activation_kms_roles_cloudformation.py
COLLABORATION / OWNERSHIP: WILSY EOS platform and candidate activation owners.
CERTIFICATION / UPDATE DATE: 2026-12-24.
CHANGELOG: v1.0.4-CANDIDATE-ACTIVATION-KMS-IAM-TEST adds executable publisher runtime preflight tests; v1.0.3-CANDIDATE-ACTIVATION-KMS-IAM-TEST adds the conditional publisher task-definition contract; v1.0.2-CANDIDATE-ACTIVATION-KMS-IAM-TEST adds publisher process assertions; v1.0.1-CANDIDATE-ACTIVATION-KMS-IAM-TEST added source assertions for conditional candidate activation KMS environment injection into the production EOS API task.
COMPLIANCE: POPIA section 19; GDPR Article 32; AWS IAM least privilege.
SECURITY / PRIVACY POSTURE: Static template assertions only; no production deployment proof.
TENANT BOUNDARY: Candidate activation purpose-scoped; tenant authorization remains EOS-owned.
AUTHORITY BOUNDARY: Infrastructure roles do not grant candidate admission or activation authority.
FINANCIAL AUTHORITY BOUNDARY: No financial execution authority.
Synthetic source inspection only; these tests do not prove deployed AWS policy.
"""
from pathlib import Path
from datetime import datetime, timezone
import re
import pytest

TEMPLATE = Path("infra/aws/candidate-activation-kms-roles.yaml").read_text()
FOUNDATION = Path("infra/aws/eos-production-ecs-foundation.yaml").read_text()
PUBLISHER_RUNTIME = Path("tools/eos/saas/hr/candidate_activation_publisher_runtime.py").read_text()


def _section(name: str, next_name: str) -> str:
    match = re.search(
        rf"^  {re.escape(name)}:\n(.*?)(?=^  {re.escape(next_name)}:|^Outputs:)",
        TEMPLATE,
        re.MULTILINE | re.DOTALL,
    )
    assert match, f"missing CloudFormation section: {name}"
    return match.group(1)


def test_candidate_activation_has_separate_publisher_and_worker_roles():
    assert "CandidateActivationPublisherRole:" in TEMPLATE
    assert "CandidateActivationWorkerRole:" in TEMPLATE
    assert "wilsy-candidate-activation-publisher-production" in TEMPLATE
    assert "wilsy-candidate-activation-ses-worker-production" in TEMPLATE


def test_workloads_trust_ecs_tasks_only_in_approved_account():
    assert TEMPLATE.count("Service: ecs-tasks.amazonaws.com") == 2
    assert TEMPLATE.count("aws:SourceAccount: !Ref AWS::AccountId") == 2
    assert TEMPLATE.count("aws:SourceArn: !Sub arn:${AWS::Partition}:ecs:") == 2


def test_publisher_is_opaque_transport_only_and_api_encrypts_outbox():
    publisher = _section("CandidateActivationPublisherPolicy", "CandidateActivationWorkerPolicy")
    assert "sqs:SendMessage" in publisher
    assert "kms:Encrypt" not in publisher
    assert "kms:Decrypt" not in publisher
    assert "ses:SendEmail" not in publisher
    assert "sqs:ReceiveMessage" not in publisher
    assert "EosApiOutboxEncryptOnly" in TEMPLATE
    assert "EosApiTaskRoleArn" in TEMPLATE


def test_worker_is_decrypt_consume_and_os_identity_send_only():
    worker = TEMPLATE.split("  CandidateActivationWorkerPolicy:", 1)[1].split("\nOutputs:", 1)[0]
    assert "sqs:ReceiveMessage" in worker
    assert "sqs:DeleteMessage" in worker
    assert "kms:Decrypt" in worker
    assert "kms:Encrypt" not in worker
    assert "sqs:SendMessage" not in worker
    assert "ses:SendEmail" in worker
    assert "identity/${SesIdentityDomain}" in worker


def test_kms_key_is_purpose_scoped_and_retained():
    key = TEMPLATE.split("  CandidateActivationKey:", 1)[1].split("  CandidateActivationKeyAlias:", 1)[0]
    assert "DeletionPolicy: Retain" in key
    assert "UpdateReplacePolicy: Retain" in key
    assert "EnableKeyRotation: true" in key
    assert "kms:EncryptionContext:purpose: WILSY_CANDIDATE_ACTIVATION" in key
    assert "SeparateKeyAdministrator" in key


def test_dispatch_queue_is_distinct_from_ses_event_queue_and_has_dlq():
    assert "CandidateActivationDispatchQueue:" in TEMPLATE
    assert "CandidateActivationDispatchDeadLetterQueue:" in TEMPLATE
    assert "wilsy-candidate-activation-production-dispatch" in TEMPLATE
    assert "wilsy-candidate-activation-production-dispatch-dlq" in TEMPLATE
    assert "SqsManagedSseEnabled: true" in TEMPLATE
    assert "VisibilityTimeout: 300" in TEMPLATE
    assert "maxReceiveCount: 5" in TEMPLATE
    assert "wilsy-candidate-activation-production-events" not in TEMPLATE


def test_template_cannot_launch_or_activate_workloads():
    assert "AWS::ECS::Service" not in TEMPLATE
    assert "AWS::ECS::TaskDefinition" not in TEMPLATE
    assert "AWS::Lambda::Function" not in TEMPLATE
    assert "CandidateActivationKeyAlias" in TEMPLATE
    assert "identity/wilsy.co.za" not in TEMPLATE
    assert "identity/wilsyos.co.za" not in TEMPLATE  # ARN is parameterized, domain allow-list is exact
    assert "      - wilsyos.co.za" in TEMPLATE


def test_production_api_task_receives_activation_kms_configuration_only_after_key_exists():
    assert "CandidateActivationKmsKeyArn:" in FOUNDATION
    assert "CandidateActivationKmsConfigured:" in FOUNDATION
    assert "WILSY_HR_ACTIVATION_KMS_KEY_ID" in FOUNDATION
    assert "WILSY_HR_ACTIVATION_KMS_REGION" in FOUNDATION
    assert "CandidateActivationKmsConfigured" in FOUNDATION
    assert "Default: ''" in FOUNDATION
    assert "WILSY_HR_ACTIVATION_KMS_KEY_ID" not in TEMPLATE
# ARTIFACT: tests/unit/test_candidate_activation_kms_roles_cloudformation.py
# VERSION: v1.0.4-CANDIDATE-ACTIVATION-KMS-IAM-TEST
# AUTHORITY BOUNDARY: Static source contract only; no AWS deployment or runtime certification.
# TENANT POSTURE: Exact tenant authority remains EOS-owned and is not inferred by these tests.
# FAIL-CLOSED POSTURE: Source contract failures block integration; tests do not grant runtime authority.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
# END OF WILSY OS SOVEREIGN ARTIFACT


def test_publisher_process_fails_closed_before_database_access():
    assert "EXPECTED_ACCOUNT = \"121014832643\"" in PUBLISHER_RUNTIME
    assert "EXPECTED_REGION = \"af-south-1\"" in PUBLISHER_RUNTIME
    assert "wilsy-candidate-activation-publisher-production" in PUBLISHER_RUNTIME
    assert "wilsy-candidate-activation-production-dispatch" in PUBLISHER_RUNTIME
    assert PUBLISHER_RUNTIME.index("sts_client.get_caller_identity()") < PUBLISHER_RUNTIME.index("connect_db()")
    assert "CandidateActivationSqsPublisher" in PUBLISHER_RUNTIME
    assert "kms:" not in PUBLISHER_RUNTIME.lower()
    assert "ses:" not in PUBLISHER_RUNTIME.lower()
    assert "recipient_email" not in PUBLISHER_RUNTIME
    assert "activation_token" not in PUBLISHER_RUNTIME
# ARTIFACT: tests/unit/test_candidate_activation_kms_roles_cloudformation.py
# VERSION: v1.0.2-CANDIDATE-ACTIVATION-KMS-IAM-TEST
# AUTHORITY BOUNDARY: Static source contract only; no AWS deployment or runtime certification.
# TENANT POSTURE: Exact tenant authority remains EOS-owned and is not inferred by these tests.
# FAIL-CLOSED POSTURE: Source contract failures block integration; tests do not grant runtime authority.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
# END OF WILSY OS SOVEREIGN ARTIFACT


def test_publisher_task_definition_is_optional_and_uses_source_owned_entrypoint():
    assert "CandidateActivationPublisherTaskDefinition:" in FOUNDATION
    assert "CandidateActivationPublisherConfigured" in FOUNDATION
    assert "TaskRoleArn: !Ref CandidateActivationPublisherRoleArn" in FOUNDATION
    assert "tools.eos.saas.hr.candidate_activation_publisher_runtime" in FOUNDATION
    assert "WILSY_CANDIDATE_ACTIVATION_DISPATCH_QUEUE_URL" in FOUNDATION
    assert "WILSY_CANDIDATE_ACTIVATION_PUBLISHER_EXPECTED_ROLE_ARN" in FOUNDATION
    assert "AWS::ECS::Service" not in FOUNDATION
    assert "CandidateActivationPublisherTaskDefinitionArn:" in FOUNDATION
# ARTIFACT: tests/unit/test_candidate_activation_kms_roles_cloudformation.py
# VERSION: v1.0.3-CANDIDATE-ACTIVATION-KMS-IAM-TEST
# AUTHORITY BOUNDARY: Static source contract only; no AWS deployment or runtime certification.
# TENANT POSTURE: Exact tenant authority remains EOS-owned and is not inferred by these tests.
# FAIL-CLOSED POSTURE: Source contract failures block integration; tests do not grant runtime authority.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
# END OF WILSY OS SOVEREIGN ARTIFACT


def test_publisher_runtime_rejects_nonproduction_before_importing_runtime_dependencies():
    from tools.eos.saas.hr.candidate_activation_publisher_runtime import (
        CandidateActivationPublisherRuntimeError,
        run_once,
    )
    with pytest.raises(CandidateActivationPublisherRuntimeError) as raised:
        run_once(env={"WILSY_ENV": "development"})
    assert raised.value.code == "CANDIDATE_ACTIVATION_PUBLISHER_RUNTIME_SCOPE_DENIED"


def test_publisher_runtime_rejects_role_and_queue_overrides_before_database_access():
    from tools.eos.saas.hr.candidate_activation_publisher_runtime import (
        CandidateActivationPublisherRuntimeError,
        EXPECTED_QUEUE_URL,
        EXPECTED_ROLE_ARN,
        run_once,
    )
    valid = {
        "WILSY_ENV": "production",
        "ENV": "production",
        "AWS_REGION": "af-south-1",
        "WILSY_CANDIDATE_ACTIVATION_PUBLISHER_EXPECTED_ROLE_ARN": EXPECTED_ROLE_ARN,
        "WILSY_CANDIDATE_ACTIVATION_DISPATCH_QUEUE_URL": EXPECTED_QUEUE_URL,
    }
    for key, value in (
        ("WILSY_CANDIDATE_ACTIVATION_PUBLISHER_EXPECTED_ROLE_ARN", "arn:aws:iam::121014832643:role/wrong"),
        ("WILSY_CANDIDATE_ACTIVATION_DISPATCH_QUEUE_URL", "https://sqs.af-south-1.amazonaws.com/121014832643/other"),
    ):
        candidate = dict(valid)
        candidate[key] = value
        with pytest.raises(CandidateActivationPublisherRuntimeError) as raised:
            run_once(env=candidate)
        assert raised.value.code == "CANDIDATE_ACTIVATION_PUBLISHER_RUNTIME_SCOPE_DENIED"


def test_publisher_runtime_rejects_naive_clock_before_database_access():
    from tools.eos.saas.hr.candidate_activation_publisher_runtime import (
        CandidateActivationPublisherRuntimeError,
        EXPECTED_QUEUE_URL,
        EXPECTED_ROLE_ARN,
        run_once,
    )
    valid = {
        "WILSY_ENV": "production",
        "ENV": "production",
        "AWS_REGION": "af-south-1",
        "WILSY_CANDIDATE_ACTIVATION_PUBLISHER_EXPECTED_ROLE_ARN": EXPECTED_ROLE_ARN,
        "WILSY_CANDIDATE_ACTIVATION_DISPATCH_QUEUE_URL": EXPECTED_QUEUE_URL,
    }
    with pytest.raises(CandidateActivationPublisherRuntimeError) as raised:
        run_once(env=valid, now=datetime(2026, 12, 24))
    assert raised.value.code == "CANDIDATE_ACTIVATION_PUBLISHER_RUNTIME_CLOCK_INVALID"

# ARTIFACT: tests/unit/test_candidate_activation_kms_roles_cloudformation.py
# VERSION: v1.0.4-CANDIDATE-ACTIVATION-KMS-IAM-TEST
# AUTHORITY BOUNDARY: Static source and process-preflight contracts only; no AWS deployment or runtime certification.
# TENANT POSTURE: Exact tenant authority remains EOS-owned and is not inferred by these tests.
# FAIL-CLOSED POSTURE: Source contract failures block integration; tests do not grant runtime authority.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
# END OF WILSY OS SOVEREIGN ARTIFACT
