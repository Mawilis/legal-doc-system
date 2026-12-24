"""TITLE: Candidate activation SES dispatch adapter authority tests.
VERSION: v1.0.0-CANDIDATE-ACTIVATION-SES-DISPATCH-TEST
AUTHORITY: Synthetic source and provider clients only.
EPITOME: Prove notice and sender authority precede SES transport and provider acceptance is not delivery.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_activation_ses_dispatch_adapter.py
COLLABORATION / OWNERSHIP: Candidate activation notice and SES dispatch engineering.
CERTIFICATION / UPDATE DATE: 2026-12-24.
CHANGELOG: v1.0.0-CANDIDATE-ACTIVATION-SES-DISPATCH-TEST adds synthetic authority, mismatch and no-transport assertions for SES dispatch.
COMPLIANCE: Synthetic tests; no real candidate or recipient data.
SECURITY / PRIVACY POSTURE: No credentials, live recipient PII or production provider calls.
TENANT BOUNDARY / POSTURE: Synthetic tenant identifiers only; source binding is tested.
AUTHORITY BOUNDARY: Provider acceptance is not delivery, activation or employee admission.
FINANCIAL AUTHORITY BOUNDARY: No financial execution or payment authority.
"""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from tools.eos.saas.hr.candidate_activation_ses_dispatch_adapter import (
    VerifiedCandidateActivationNoticeSource,
    CandidateActivationSesDispatchError,
    submit_candidate_activation_notice_to_ses,
)

NOW = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
TOKEN = "candidate-token-" + "z" * 48


def source(**overrides):
    values = dict(
        tenant_id="tenant-A", candidate_id="candidate-A", principal_id="principal-A",
        outbox_id="HRA-OUTBOX-1", recipient_email="candidate@example.com",
        contact_source_verified=True, notice_authorization_reference="auth-A",
        sender_email="approved@wilsyos.co.za", sender_policy_reference="sender-A",
        configuration_set="candidate-activation-delivery",
        activation_url="https://activate.wilsyos.co.za/candidate-activation/complete?token=" + TOKEN,
        activation_hostname="activate.wilsyos.co.za", activation_token=TOKEN,
        expires_at=NOW + timedelta(minutes=10),
    )
    values.update(overrides)
    return VerifiedCandidateActivationNoticeSource(**values)


def claim(**overrides):
    values = dict(
        tenant_id="tenant-A", candidate_id="candidate-A", principal_id="principal-A",
        outbox_id="HRA-OUTBOX-1", state="IN_FLIGHT", challenge_token=TOKEN,
        authorization_id="auth-A", sender_policy_id="sender-A",
    )
    values.update(overrides)
    return values


def client():
    ses = Mock()
    ses.meta = SimpleNamespace(region_name="af-south-1")
    ses.send_email.return_value = {"MessageId": "ses-message-1234"}
    return ses


def test_activation_ses_acceptance_is_not_delivery():
    ses = client()
    result = submit_candidate_activation_notice_to_ses(
        claim=claim(), source=source(), ses_client=ses,
        configured_region="af-south-1", now=NOW,
    )
    assert result["provider_accepted"] is True
    assert result["recipient_delivered"] is False
    assert result["candidate_activated"] is False
    assert result["employee_admitted"] is False
    assert ses.send_email.call_args.kwargs["EmailTags"][0]["Name"] == "candidate-activation-correlation"


@pytest.mark.parametrize("overrides,code", [
    ({"contact_source_verified": False}, "NOTICE_AUTHORIZATION_REQUIRED"),
    ({"notice_authorization_reference": "other-auth"}, "NOTICE_AUTHORIZATION_REQUIRED"),
    ({"sender_policy_reference": "other-policy"}, "OUTBOX_SOURCE_MISMATCH"),
    ({"activation_url": "https://activate.wilsyos.co.za/candidate-activation/complete?token=other"}, "TOKEN_URL_MISMATCH"),
])
def test_unverified_or_mismatched_notice_source_never_calls_ses(overrides, code):
    ses = client()
    with pytest.raises(CandidateActivationSesDispatchError, match=code):
        submit_candidate_activation_notice_to_ses(
            claim=claim(), source=source(**overrides), ses_client=ses,
            configured_region="af-south-1", now=NOW,
        )
    ses.send_email.assert_not_called()


def test_activation_ses_denies_claim_token_mismatch():
    ses = client()
    with pytest.raises(CandidateActivationSesDispatchError, match="OUTBOX_TOKEN_MISMATCH"):
        submit_candidate_activation_notice_to_ses(
            claim=claim(challenge_token="other-token"), source=source(),
            ses_client=ses, configured_region="af-south-1", now=NOW,
        )
    ses.send_email.assert_not_called()

# ARTIFACT: tests/unit/test_candidate_activation_ses_dispatch_adapter.py
# VERSION: v1.0.0-CANDIDATE-ACTIVATION-SES-DISPATCH-TEST
# AUTHORITY BOUNDARY: Synthetic tests only; no delivery, activation or admission proof.
# TENANT POSTURE: Synthetic tenant identifiers only.
# FAIL-CLOSED POSTURE: Any missing or mismatched authority denies SES transport.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution or payment authority.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
