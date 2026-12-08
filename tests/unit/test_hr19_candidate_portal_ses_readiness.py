"""TITLE: WILSY OS SES sender readiness exact-domain regression.
VERSION: v1.0.1-SES-EVENT-DESTINATION-PROVIDER-API
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Deny unverified SES sender, missing DKIM, missing receipt events and
    incorrect region; never infer platform domain control from corporate DNS.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_candidate_portal_ses_readiness.py
COLLABORATION / OWNERSHIP: HR19 activation worker and SES domain authority.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v1.0.1-SES-EVENT-DESTINATION-PROVIDER-API mocks separate SESv2 GetConfigurationSetEventDestinations readback; no inferred receipt destinations.\nHISTORICAL CHANGELOG: v1.0.0-HR19-SES-PLATFORM-SENDER-CERT tests exact current provider
    readback including live production-only delivery-event configuration.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Fake provider and sender; no keys or actual email.
TENANT BOUNDARY: Platform domain verification never grants tenant sender.
AUTHORITY BOUNDARY: Mock SES success is NOT live AWS activation.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
import pytest
from types import SimpleNamespace

from tools.eos.saas.hr.candidate_portal_ses_readiness import (
    check_candidate_platform_sender, CandidateSenderReadinessError,
    DOMAIN, SENDER, REGION,
)


class Ses:
    """Strict SES read-only fake for external provider source projection."""

    def __init__(self, *, production=True, sending=True, domain=True,
                 dkim=True, events=True, region=REGION):
        self.meta = SimpleNamespace(region_name=region)
        self.account = {"ProductionAccessEnabled": production,
                        "SendingEnabled": sending}
        self.identity = {"VerifiedForSendingStatus": domain,
                         "DkimAttributes": {"Status": "SUCCESS" if dkim else "FAILED"}}
        self.configuration = {"EventDestinations": [{
            "Enabled": True,
            "MatchingEventTypes": ["DELIVERY", "BOUNCE", "COMPLAINT"],
            "EventBridgeDestination": {"EventBusArn": "arn:aws:events:example"},
        }] if events else []}

    def get_account(self):
        return self.account

    def get_email_identity(self, *, EmailIdentity):
        assert EmailIdentity == DOMAIN
        return self.identity

    def get_configuration_set(self, *, ConfigurationSetName):
        assert ConfigurationSetName == "candidate-receipts"
        return {"ConfigurationSetName": ConfigurationSetName}

    def get_configuration_set_event_destinations(self, *, ConfigurationSetName):
        assert ConfigurationSetName == "candidate-receipts"
        return self.configuration


def test_verified_provider_source_is_sufficient_only_for_ses_preflight():
    """Provider gate returns an evidence projection but cannot grant IAM."""
    result=check_candidate_platform_sender(
        ses_client=Ses(), configuration_set="candidate-receipts")
    assert result.platform_domain == "wilsyos.co.za"
    assert result.sender_email == "notifications@wilsyos.co.za"
    assert result.ready is True and result.blockers == ()


@pytest.mark.parametrize("value,code", [
    ({"production": False}, "SES_PRODUCTION_ACCESS_REQUIRED"),
    ({"sending": False}, "SES_ACCOUNT_SENDING_DISABLED"),
    ({"domain": False}, "WILSYOS_DOMAIN_SENDER_NOT_VERIFIED"),
    ({"dkim": False}, "WILSYOS_DKIM_NOT_VERIFIED"),
    ({"events": False}, "SES_DELIVERY_EVENTS_NOT_CONFIGURED"),
])
def test_missing_production_fact_is_a_distinct_blocker(value, code):
    """Partial success may not be promoted to sending-ready."""
    result=check_candidate_platform_sender(
        ses_client=Ses(**value), configuration_set="candidate-receipts")
    assert result.ready is False
    assert code in result.blockers


def test_wrong_region_or_invalid_configuration_denied():
    """Do not use another region or a caller-supplied malformed set name."""
    with pytest.raises(CandidateSenderReadinessError, match="REGION_INVALID"):
        check_candidate_platform_sender(
            ses_client=Ses(region="us-east-1"),
            configuration_set="candidate-receipts")
    with pytest.raises(CandidateSenderReadinessError, match="CONFIGURATION_INVALID"):
        check_candidate_platform_sender(
            ses_client=Ses(), configuration_set="foo;bar")


def test_provider_errors_fail_closed():
    """Absent SES account, identity or configuration cannot signal readiness."""
    class Unavailable(Ses):
        def get_email_identity(self, **kwargs):
            raise RuntimeError("SES not available")

    with pytest.raises(CandidateSenderReadinessError,
                       match="PROVIDER_READ_UNAVAILABLE"):
        check_candidate_platform_sender(
            ses_client=Unavailable(), configuration_set="candidate-receipts")


# ARTIFACT: tests/unit/test_hr19_candidate_portal_ses_readiness.py
# VERSION: v1.0.1-SES-EVENT-DESTINATION-PROVIDER-API
# AUTHORITY BOUNDARY: SES-only evidence; no provider sends or IAM grants.
# TENANT POSTURE: Platform identity does not grant tenant authority.
# FAIL-CLOSED POSTURE: Provider configuration must be fully present.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
