"""TITLE: WILSY HR19 interview SES worker trust-boundary tests.
VERSION: v1.0.0-SES-WORKER-TRUST-BOUNDARY
AUTHORITY: Synthetic worker identity and sender-policy fixtures only.
EPITOME: Verify exact assumed-role, region, approved sender and secure portal gates.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_interview_invitation_ses_worker.py
COLLABORATION / OWNERSHIP: InterviewInvitationSesWorker and isolated provider-blocked suite.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: v1.0.0-SES-WORKER-TRUST-BOUNDARY adds no-network tests for worker STS role, SES region, verified sender policy and candidate portal origin.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic addresses, tokens and AWS identity only; no provider calls.
TENANT BOUNDARY: Explicit tenant policy lookup only.
AUTHORITY BOUNDARY: Tests validate admission gates, not SES delivery or external sender verification.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from types import SimpleNamespace

import pytest

from tools.eos.saas.hr.interview_invitation_ses_worker import (
    InterviewDispatchWorkerError,
    InterviewInvitationSesWorker,
)


ROLE = "arn:aws:iam::123456789012:role/wilsy-interview-ses-worker"
ASSUMED = "arn:aws:sts::123456789012:assumed-role/wilsy-interview-ses-worker/session-1"


class Sts:
    def __init__(self, arn=ASSUMED):
        self.arn = arn

    def get_caller_identity(self):
        return {"Account": "123456789012", "Arn": self.arn}


class Ses:
    def __init__(self, region="af-south-1"):
        self.meta = SimpleNamespace(region_name=region)


def worker(*, arn=ASSUMED, region="af-south-1", ses_region=None, policy=None):
    return InterviewInvitationSesWorker(
        mongo_client=object(), database=object(), kms_client=object(),
        kms_key_id="alias/synthetic-kms", sts_client=Sts(arn),
        ses_client=Ses(ses_region or region), region=region, expected_role_arn=ROLE,
        tenant_sender_policies={
            "tenant-A": policy or {
                "status": "LIVE_VERIFIED",
                "sender_email": "verified@example.test",
                "candidate_portal_url": "https://app.example.test/candidate-portal/interviews",
                "configuration_set": "wilsy-interview-notices",
            },
        },
    )


def test_worker_requires_exact_assumed_sts_role_and_region():
    admitted = worker()
    assert admitted._verify_worker_role() == ASSUMED

    with pytest.raises(InterviewDispatchWorkerError, match="IAM_REGION_DENIED"):
        worker(arn="arn:aws:sts::123456789012:assumed-role/other-worker/session")._verify_worker_role()

    with pytest.raises(InterviewDispatchWorkerError, match="IAM_REGION_DENIED"):
        worker(region="af-south-1", ses_region="eu-west-1")._verify_worker_role()


def test_worker_requires_live_verified_tenant_sender_and_configuration_set():
    admitted = worker()
    policy = admitted._policy("tenant-A")
    assert policy["sender"] == "verified@example.test"
    assert policy["config"] == "wilsy-interview-notices"

    unverified = worker(policy={
        "status": "PENDING", "sender_email": "verified@example.test",
        "candidate_portal_url": "https://app.example.test/candidate-portal/interviews",
        "configuration_set": "wilsy-interview-notices",
    })
    with pytest.raises(InterviewDispatchWorkerError, match="SENDER_NOT_APPROVED"):
        unverified._policy("tenant-A")

    with pytest.raises(InterviewDispatchWorkerError, match="SENDER_NOT_APPROVED"):
        admitted._policy("tenant-missing")


@pytest.mark.parametrize("portal", [
    "http://app.example.test/candidate-portal/interviews",
    "https://user@app.example.test/candidate-portal/interviews",
    "https://app.example.test/other",
    "https://app.example.test/candidate-portal/interviews#fragment",
])
def test_worker_rejects_unverified_candidate_portal_origin(portal):
    candidate = worker(policy={
        "status": "LIVE_VERIFIED", "sender_email": "verified@example.test",
        "candidate_portal_url": portal,
        "configuration_set": "wilsy-interview-notices",
    })
    with pytest.raises(InterviewDispatchWorkerError, match="PORTAL_NOT_VERIFIED"):
        candidate._policy("tenant-A")


# ARTIFACT: tests/unit/test_hr19_interview_invitation_ses_worker.py
# VERSION: v1.0.0-SES-WORKER-TRUST-BOUNDARY
# AUTHORITY BOUNDARY: No real STS, SES, sender verification or delivery evidence.
# TENANT POSTURE: Synthetic tenant sender policy only.
# FAIL-CLOSED POSTURE: Unapproved sender, role, region or portal origin denied.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
