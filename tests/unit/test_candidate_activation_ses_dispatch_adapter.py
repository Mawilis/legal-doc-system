"""TITLE: Candidate activation SES adapter unit tests.
VERSION: v1.1.0-PRIVATE-ACTIVATION-LINK-CERT
CHANGELOG: v1.1.0-PRIVATE-ACTIVATION-LINK-CERT Checks candidate-bound fragment links.
AUTHORITY: Synthetic SES client only.
EPITOME: Verify exact activation outbox/contact consent/source and non-delivery semantics.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_activation_ses_dispatch_adapter.py
CERTIFICATION / UPDATE DATE: 2026-12-15.
COLLABORATION / OWNERSHIP: Candidate activation and provider delivery owners.
CHANGELOG: Covers exact source matching, HTTPS activation URL and provider accepted versus delivered.
COMPLIANCE: POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic contact and token only.
TENANT BOUNDARY: Exact tenant/candidate/principal/outbox.
AUTHORITY BOUNDARY: Synthetic provider acceptance only; no delivery proof.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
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

NOW=datetime(2026,12,10,12,0,tzinfo=timezone.utc)
TOKEN="candidate-token-"+"z"*48

def source(**overrides):
    values=dict(tenant_id="tenant-A",candidate_id="candidate-A",principal_id="principal-A",
        outbox_id="HRA-OUTBOX-1",recipient_email="candidate@example.com",
        contact_verified=True,contact_consent_reference="contact-consent-0001",
        sender_email="noreply@example.com",sender_policy_reference="sender-policy-0001",
        configuration_set="wilsy-hr",activation_url="https://hr.example.com/candidate-activation/candidate-A#token="+TOKEN,
        activation_hostname="hr.example.com",activation_token=TOKEN,
        expires_at=NOW+timedelta(minutes=10))
    values.update(overrides)
    return VerifiedCandidateActivationNoticeSource(**values)

def test_activation_ses_acceptance_is_not_delivery():
    ses=Mock()
    ses.meta=SimpleNamespace(region_name="af-south-1")
    ses.send_email.return_value={"MessageId":"ses-message-1234"}
    claim={"tenant_id":"tenant-A","candidate_id":"candidate-A","principal_id":"principal-A",
        "outbox_id":"HRA-OUTBOX-1","state":"IN_FLIGHT"}
    result=submit_candidate_activation_notice_to_ses(claim=claim,source=source(),
        ses_client=ses,configured_region="af-south-1",now=NOW)
    assert result["provider_accepted"] is True
    assert result["recipient_delivered"] is False
    assert result["candidate_activated"] is False
    assert result["employee_admitted"] is False
    assert ses.send_email.call_args.kwargs["EmailTags"][0]["Name"]=="candidate-activation-correlation"

def test_activation_ses_denies_unverified_contact():
    ses=Mock()
    ses.meta=SimpleNamespace(region_name="af-south-1")
    with pytest.raises(CandidateActivationSesDispatchError,match="CONTACT_CONSENT_REQUIRED"):
        submit_candidate_activation_notice_to_ses(
            claim={"tenant_id":"tenant-A","candidate_id":"candidate-A","principal_id":"principal-A",
                "outbox_id":"HRA-OUTBOX-1","state":"IN_FLIGHT"},
            source=source(contact_verified=False),ses_client=ses,
            configured_region="af-south-1",now=NOW)
    ses.send_email.assert_not_called()

def test_activation_ses_denies_token_url_mismatch():
    ses=Mock()
    ses.meta=SimpleNamespace(region_name="af-south-1")
    with pytest.raises(CandidateActivationSesDispatchError,match="TOKEN_URL_MISMATCH"):
        submit_candidate_activation_notice_to_ses(
            claim={"tenant_id":"tenant-A","candidate_id":"candidate-A","principal_id":"principal-A",
                "outbox_id":"HRA-OUTBOX-1","state":"IN_FLIGHT"},
            source=source(activation_url="https://hr.example.com/candidate-activation/candidate-A#token=other"),
            ses_client=ses,configured_region="af-south-1",now=NOW)
    ses.send_email.assert_not_called()

# ARTIFACT: tests/unit/test_candidate_activation_ses_dispatch_adapter.py
# VERSION: v1.1.0-PRIVATE-ACTIVATION-LINK-CERT
# AUTHORITY BOUNDARY: Synthetic SES unit tests only.
# FAIL-CLOSED POSTURE: Contact/consent/source mismatch blocks transport.
# FINANCIAL EXECUTION AUTHORITY: None.
# TENANT POSTURE: Exact tenant isolation under synthetic test authority.
# END OF WILSY OS SOVEREIGN ARTIFACT
