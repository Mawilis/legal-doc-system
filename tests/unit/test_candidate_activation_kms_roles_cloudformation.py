"""Candidate activation KMS/IAM CloudFormation security contract tests.

Synthetic source inspection only; these tests do not prove deployed AWS policy.
"""
from pathlib import Path
import re

TEMPLATE = Path("infra/aws/candidate-activation-kms-roles.yaml").read_text()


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


def test_publisher_is_encrypt_and_send_only():
    publisher = _section("CandidateActivationPublisherPolicy", "CandidateActivationWorkerPolicy")
    assert "sqs:SendMessage" in publisher
    assert "kms:Encrypt" in publisher
    assert "kms:Decrypt" not in publisher
    assert "ses:SendEmail" not in publisher
    assert "sqs:ReceiveMessage" not in publisher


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
    assert "wilsy.co.za" not in TEMPLATE
