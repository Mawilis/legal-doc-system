"""TITLE: Candidate activation private SES worker boundary tests.
VERSION: v1.0.2-CANDIDATE-ACTIVATION-SES-WORKER-TEST
AUTHORITY: Synthetic transport clients only.
EPITOME: Verify worker revalidates notice authority and live SES gates without applicant-profile decryption.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_activation_ses_worker.py
COLLABORATION / OWNERSHIP: Candidate activation SES worker and AWS IAM owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: v1.0.2-CANDIDATE-ACTIVATION-SES-WORKER-TEST completes sovereign test seals; v1.0.1-CANDIDATE-ACTIVATION-SES-WORKER-TEST removes the applicant-profile resolver dependency and tests live SES identity and production access gates.
COMPLIANCE: Synthetic data only.
SECURITY / PRIVACY POSTURE: No PII, tokens or credentials.
TENANT BOUNDARY: Exact WILSY tenant enforced at runtime.
AUTHORITY BOUNDARY: No delivery or activation proof.
FINANCIAL AUTHORITY BOUNDARY: Synthetic tests only; no financial execution, payment, delivery or activation authority.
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

def test_worker_does_not_require_or_receive_applicant_profile_resolver():
    worker = CandidateActivationSesDispatchWorker(**clients())
    assert worker.database is not None
    assert not hasattr(worker, "resolve_source")

def test_worker_rejects_wrong_queue_account():
    args=clients();args["queue_url"]="https://sqs.af-south-1.amazonaws.com/999999999999/wrong"
    with pytest.raises(CandidateActivationSesWorkerError,match="QUEUE_SCOPE_MISMATCH"):
        CandidateActivationSesDispatchWorker(**args)

def _worker_with_ses_account(account, identity):
    args = clients()
    args["ses_client"] = SimpleNamespace(
        meta=SimpleNamespace(region_name="af-south-1"),
        get_account=lambda: account,
        get_email_identity=lambda **kwargs: identity,
    )
    return CandidateActivationSesDispatchWorker(**args)


def test_worker_requires_live_ses_production_access_before_dispatch():
    worker = _worker_with_ses_account(
        {"ProductionAccessEnabled": False, "SendingEnabled": True},
        {"VerificationStatus": "SUCCESS", "VerifiedForSendingStatus": True,
         "DkimAttributes": {"Status": "SUCCESS"}},
    )
    with pytest.raises(CandidateActivationSesWorkerError, match="PRODUCTION_SENDING_NOT_ENABLED"):
        worker._verify_live_ses_authority()


def test_worker_requires_verified_os_identity_and_dkim_before_dispatch():
    worker = _worker_with_ses_account(
        {"ProductionAccessEnabled": True, "SendingEnabled": True},
        {"VerificationStatus": "PENDING", "VerifiedForSendingStatus": False,
         "DkimAttributes": {"Status": "PENDING"}},
    )
    with pytest.raises(CandidateActivationSesWorkerError, match="IDENTITY_NOT_VERIFIED"):
        worker._verify_live_ses_authority()


def test_worker_fails_closed_when_ses_authority_cannot_be_read():
    args = clients()
    args["ses_client"] = SimpleNamespace(
        meta=SimpleNamespace(region_name="af-south-1"),
        get_account=lambda: (_ for _ in ()).throw(RuntimeError("unavailable")),
    )
    worker = CandidateActivationSesDispatchWorker(**args)
    with pytest.raises(CandidateActivationSesWorkerError, match="SES_AUTHORITY_UNAVAILABLE"):
        worker._verify_live_ses_authority()

# ARTIFACT: tests/unit/test_candidate_activation_ses_worker.py
# VERSION: v1.0.2-CANDIDATE-ACTIVATION-SES-WORKER-TEST
# AUTHORITY BOUNDARY: Synthetic transport tests only; no delivery or activation proof.
# TENANT POSTURE: Runtime tests enforce exact tenant binding.
# FAIL-CLOSED POSTURE: Missing or unverifiable live SES authority denies dispatch.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution or payment authority.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
