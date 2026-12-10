"""TITLE: Candidate activation private SES worker boundary tests.
VERSION: v1.0.0-CANDIDATE-ACTIVATION-SES-WORKER-TEST
AUTHORITY: Synthetic transport clients only.
EPITOME: Verify private worker refuses missing protected source and role configuration.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_activation_ses_worker.py
COLLABORATION / OWNERSHIP: Candidate activation SES worker and AWS IAM owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: Adds fail-closed worker construction tests; no production AWS evidence.
COMPLIANCE: Synthetic data only.
SECURITY / PRIVACY POSTURE: No PII, tokens or credentials.
TENANT BOUNDARY: Exact WILSY tenant enforced at runtime.
AUTHORITY BOUNDARY: No delivery or activation proof.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from types import SimpleNamespace
import pytest
from tools.eos.saas.hr.candidate_activation_ses_worker import (
    CandidateActivationSesDispatchWorker,CandidateActivationSesWorkerError)

def clients():
    return dict(mongo_client=object(),database=object(),sqs_client=object(),
        sts_client=object(),ses_client=SimpleNamespace(meta=SimpleNamespace(region_name="af-south-1")),
        queue_url="https://sqs.af-south-1.amazonaws.com/123456789012/candidate-activation",
        expected_role_arn="arn:aws:iam::123456789012:role/WilsyCandidateActivationWorker",
        expected_region="af-south-1",worker_id="candidate-activation-worker")

def test_worker_requires_protected_source_resolver():
    with pytest.raises(CandidateActivationSesWorkerError,match="SOURCE_RESOLVER_REQUIRED"):
        CandidateActivationSesDispatchWorker(**clients())

def test_worker_rejects_wrong_queue_account():
    args=clients();args["queue_url"]="https://sqs.af-south-1.amazonaws.com/999999999999/wrong"
    args["resolve_notice_source"]=lambda **kwargs:None
    with pytest.raises(CandidateActivationSesWorkerError,match="QUEUE_SCOPE_MISMATCH"):
        CandidateActivationSesDispatchWorker(**args)
