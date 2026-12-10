"""TITLE: Candidate activation SQS publisher boundary tests.
VERSION: v1.0.0-CANDIDATE-ACTIVATION-SQS-PUBLISHER-TEST
AUTHORITY: Synthetic transport clients only.
EPITOME: Verify publisher enforces role, region and exact queue account.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_activation_sqs_publisher.py
COLLABORATION / OWNERSHIP: Candidate activation outbox and AWS queue owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: Adds fail-closed publisher construction tests; no production AWS evidence.
COMPLIANCE: Synthetic data only.
SECURITY / PRIVACY POSTURE: No PII, tokens or credentials.
TENANT BOUNDARY: Exact WILSY tenant enforced at runtime.
AUTHORITY BOUNDARY: SQS transport only; no delivery proof.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from unittest.mock import Mock
import pytest
from tools.eos.saas.hr.candidate_activation_sqs_publisher import (
    CandidateActivationSqsPublisher,CandidateActivationSqsPublisherError)

def args():
    return dict(mongo_client=object(),database=object(),sqs_client=object(),sts_client=object(),
        queue_url="https://sqs.af-south-1.amazonaws.com/123456789012/candidate-activation",
        expected_role_arn="arn:aws:iam::123456789012:role/WilsyCandidateActivationPublisher",
        expected_region="af-south-1")

def test_publisher_rejects_cross_account_queue():
    values=args();values["queue_url"]="https://sqs.af-south-1.amazonaws.com/999999999999/wrong"
    with pytest.raises(CandidateActivationSqsPublisherError,match="QUEUE_SCOPE_MISMATCH"):
        CandidateActivationSqsPublisher(**values)

def test_publisher_rejects_invalid_region():
    values=args();values["expected_region"]="us-east-1"
    with pytest.raises(CandidateActivationSqsPublisherError,match="QUEUE_SCOPE_MISMATCH"):
        CandidateActivationSqsPublisher(**values)
