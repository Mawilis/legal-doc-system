"""TITLE: WILSY HR18 SES offer notice source and delivery-truth tests.
VERSION: v1.0.1-BAD-PORT-SOURCE-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Mock SES tests of source-scoped secure portal delivery notice and no recipient delivery claims.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_offer_ses_dispatch_adapter.py
COLLABORATION / OWNERSHIP: HR18 offer dispatch release gates.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.1-BAD-PORT-SOURCE-CERT exercises malformed portal URL port as an explicit failure before contacting SES.\nHISTORICAL CHANGELOG: v1.0.0-SES-DISPATCH-ADAPTER-CERT checks verified source conditions, provider acceptance versus delivery and fail-closed provider uncertainty.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Fake client only, no real SES calls or human data.
TENANT BOUNDARY: Source claim must match authenticated tenant, offer and candidate exactly.
AUTHORITY BOUNDARY: Tests do not admit provider workers or signed portal-token source.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from dataclasses import replace
from datetime import datetime, timedelta, timezone
from hashlib import sha3_512
from types import SimpleNamespace

import pytest

from tools.eos.saas.hr.offer_ses_dispatch_adapter import (
    OfferSesDispatchError, VerifiedOfferNoticeSource, submit_offer_notice_to_ses,
)

NOW = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)
TOKEN = "token-synthetic-nonhuman-013456789-abcdefghijklmnopqrstuvwxyz"


class FakeSes:
    """Capture fake messages; never communicate externally."""

    def __init__(self, *, fail=False):
        self.meta = SimpleNamespace(region_name="af-south-1")
        self.calls = []
        self.fail = fail

    def send_email(self, **kw):
        self.calls.append(kw)
        if self.fail:
            raise TimeoutError("ambiguous synthetic timeout")
        return {"MessageId": "ses-provider-message-001"}


def context():
    """Produce synthetic verified input representing already governed upstream sources."""
    src = VerifiedOfferNoticeSource(
        tenant_id="TENANT-TEST-ONE", offer_id="OFR-TEST-ONE",
        candidate_id="CAN-TEST-ONE", source_revision=4,
        source_fingerprint="a" * 128,
        candidate_profile_reference="protected-profile:SYNTH",
        protected_contact_reference="protected-contact:SYNTH",
        recipient_email="candidate@example.test",
        candidate_contact_consent_reference="consent:SYNTH",
        contact_verified_at=NOW - timedelta(hours=1),
        signed_offer_custody_reference="candidate-evidence://tenant/SYNTH",
        signed_offer_pdf_sha3_512="b" * 128,
        secure_portal_url="https://offers.example.test/offers/OFR-TEST-ONE?token=" + TOKEN,
        secure_portal_hostname="offers.example.test",
        portal_token_sha3_512=sha3_512(TOKEN.encode()).hexdigest(),
        portal_expires_at=NOW + timedelta(days=2),
        portal_operational_status="LIVE_VERIFIED",
        approved_sender_email="offers@example.test",
        sender_policy_reference="tenant-sender-policy:SYNTH",
        configuration_set="wilsyoftest",
    )
    claim = {
        "tenant_id": src.tenant_id, "offer_id": src.offer_id,
        "candidate_id": src.candidate_id,
        "state": "IN_FLIGHT", "source_revision": 4,
        "source_fingerprint": src.source_fingerprint,
        "lease_expires_at": NOW + timedelta(minutes=2),
    }
    return claim, src


def dispatch(client, claim, source):
    return submit_offer_notice_to_ses(
        claim=claim, source=source, ses_client=client,
        configured_region="af-south-1", now=NOW,
    )


def test_provider_acceptance_does_not_claim_delivery_or_expose_document():
    claim, source = context()
    fake = FakeSes()
    result = dispatch(fake, claim, source)
    assert len(fake.calls) == 1
    msg = fake.calls[0]
    assert msg["Destination"]["ToAddresses"] == ["candidate@example.test"]
    assert msg["FromEmailAddress"] == "offers@example.test"
    assert msg["ConfigurationSetName"] == "wilsyoftest"
    text = msg["Content"]["Simple"]["Body"]["Text"]["Data"]
    assert "https://offers.example.test/offers/OFR-TEST-ONE?token=" in text
    assert "compensation" not in text.lower()
    assert "application/pdf" not in str(msg)
    assert result["provider_accepted"] is True
    assert result["recipient_delivered"] is False
    assert result["candidate_accepted"] is False and result["employee_admitted"] is False


@pytest.mark.parametrize("change,code", [
    ({"tenant_id": "TENANT-OTHER"}, "OUTBOX_SOURCE_MISMATCH"),
    ({"source_revision": 5}, "OUTBOX_SOURCE_MISMATCH"),
    ({"portal_operational_status": "PENDING"}, "PORTAL_NOT_VERIFIED"),
    ({"secure_portal_hostname": "attacker.example"}, "PORTAL_ORIGIN_INVALID"),
    ({"secure_portal_url": "https://offers.example.test:bogus/offers/OFR-TEST-ONE?token="+TOKEN}, "PORTAL_ORIGIN_INVALID"),
    ({"portal_token_sha3_512": "f" * 128}, "PORTAL_TOKEN_SOURCE_MISMATCH"),
    ({"approved_sender_email": "invalid"}, "SENDER_EMAIL_INVALID"),
    ({"recipient_email": "invalid"}, "RECIPIENT_EMAIL_INVALID"),
    ({"portal_expires_at": NOW - timedelta(seconds=1)}, "SOURCE_OR_INVITATION_EXPIRED"),
])
def test_invalid_source_fails_before_ses_call(change, code):
    claim, source = context()
    fake = FakeSes()
    with pytest.raises(OfferSesDispatchError, match=code):
        dispatch(fake, claim, replace(source, **change))
    assert fake.calls == []


def test_expired_lease_or_wrong_region_fails_before_provider():
    claim, source = context()
    fake = FakeSes()
    claim["lease_expires_at"] = NOW
    with pytest.raises(OfferSesDispatchError, match="LEASE_EXPIRED"):
        dispatch(fake, claim, source)
    assert fake.calls == []
    claim["lease_expires_at"] = NOW + timedelta(minutes=2)
    with pytest.raises(OfferSesDispatchError, match="DEDICATED_REGION_CLIENT_REQUIRED"):
        submit_offer_notice_to_ses(
            claim=claim, source=source, ses_client=fake,
            configured_region="eu-west-1", now=NOW,
        )
    assert fake.calls == []


def test_ambiguous_ses_timeout_never_reports_sent_or_delivered():
    claim, source = context()
    fake = FakeSes(fail=True)
    with pytest.raises(OfferSesDispatchError, match="PROVIDER_OUTCOME_UNCERTAIN"):
        dispatch(fake, claim, source)
    assert len(fake.calls) == 1


# ARTIFACT: tests/unit/test_hr18_offer_ses_dispatch_adapter.py
# VERSION: v1.0.1-BAD-PORT-SOURCE-CERT
# AUTHORITY BOUNDARY: Fake SES test only; caller still requires authenticated worker.
# TENANT POSTURE: No cross-tenant sender or recipient passes.
# FAIL-CLOSED POSTURE: No provider acceptance equated to recipient delivery; ambiguous outcomes rejected.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
