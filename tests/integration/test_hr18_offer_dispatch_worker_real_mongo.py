"""TITLE: WILSY HR18 authenticated-role offer dispatch worker real Mongo certification.
VERSION: v1.0.0-HR18-ROLE-DISPATCH-WORKER-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify exact IAM role, protected source admission, SES provider receipt and ambiguous quarantine against a real MongoDB replica set.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_offer_dispatch_worker_real_mongo.py
COLLABORATION / OWNERSHIP: HR18 exact-head delivery worker certification.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-HR18-ROLE-DISPATCH-WORKER-CERT rejects unauthorized worker without claim, validates provider acceptance, source failure and quarantine without real SES.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Ephemeral synthetic company/recipient values and fake SES clients only.
TENANT BOUNDARY: Exact tenant/offer claim and worker identity on every operation.
AUTHORITY BOUNDARY: Synthetic STS is not production IAM authorization.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from datetime import datetime, timedelta, timezone
from hashlib import sha3_512
from types import SimpleNamespace
from uuid import uuid4
import os

import pytest
from pymongo import MongoClient

from tools.eos.saas.hr.offer_delivery_outbox import OfferDeliveryOutbox
from tools.eos.saas.hr.offer_dispatch_worker import OfferDispatchWorker, OfferDispatchWorkerError
from tools.eos.saas.hr.offer_ses_dispatch_adapter import VerifiedOfferNoticeSource

URI = os.getenv("HIRING_TEST_MONGODB_URI", "")
NOW = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)
TENANT = "TENANT-TEST-OFFER-WORKER"
OFFER = "OFR-WORKER-TEST"
ROLE = "arn:aws:iam::123456789012:role/wilsy-hr18-test-role"
TOKEN = "abcdefghijklmnopqrstuvwxyz0123456789-token-test"


class Sts:
    def __init__(self, authorized=True):
        self.authorized = authorized

    def get_caller_identity(self):
        return {
            "Account": "123456789012",
            "Arn": ("arn:aws:sts::123456789012:assumed-role/wilsy-hr18-test-role/session"
                    if self.authorized else
                    "arn:aws:sts::123456789012:assumed-role/another-role/session"),
        }


class Ses:
    def __init__(self, ambiguous=False):
        self.meta = SimpleNamespace(region_name="af-south-1")
        self.ambiguous = ambiguous
        self.calls = []

    def send_email(self, **kwargs):
        self.calls.append(kwargs)
        if self.ambiguous:
            raise TimeoutError("synthetic provider uncertainty")
        return {"MessageId": "ses-accepted-message-0001"}


def source_loader(**kwargs):
    claim = kwargs["claim"]
    assert kwargs["tenant_id"] == TENANT and kwargs["offer_id"] == OFFER
    assert claim["state"] == "IN_FLIGHT"
    return VerifiedOfferNoticeSource(
        tenant_id=TENANT, offer_id=OFFER, candidate_id="CAND-TEST",
        source_revision=3, source_fingerprint="a" * 128,
        candidate_profile_reference="protected-profile:SYNTH",
        protected_contact_reference="protected-contact:SYNTH",
        recipient_email="candidate@example.test",
        candidate_contact_consent_reference="consent:SYNTH",
        contact_verified_at=NOW - timedelta(hours=1),
        signed_offer_custody_reference="candidate-evidence://tenant/SYNTH",
        signed_offer_pdf_sha3_512="b" * 128,
        secure_portal_url="https://offers.example.test/offers/OFR-WORKER-TEST?token="+TOKEN,
        secure_portal_hostname="offers.example.test",
        portal_token_sha3_512=sha3_512(TOKEN.encode()).hexdigest(),
        portal_expires_at=NOW+timedelta(days=1),
        portal_operational_status="LIVE_VERIFIED",
        approved_sender_email="offers@example.test",
        sender_policy_reference="tenant-sender-policy:SYNTH",
        configuration_set="wilsytest",
    )


@pytest.fixture
def workplace():
    if not URI:
        pytest.skip("HIRING_TEST_MONGODB_URI required")
    client = MongoClient(URI, serverSelectionTimeoutMS=4000)
    name = "hr18_worker_"+uuid4().hex[:16]
    database = client[name]
    outbox = OfferDeliveryOutbox(
        database[OfferDeliveryOutbox.COLLECTION],
        database[OfferDeliveryOutbox.EVENT_COLLECTION],
    )
    OfferDeliveryOutbox.ensure_indexes(outbox.current, outbox.events)
    with client.start_session() as session:
        session.with_transaction(lambda tx: outbox.enqueue(
            tenant_id=TENANT, offer_id=OFFER, candidate_id="CAND-TEST",
            source_revision=3, source_fingerprint="a"*128,
            actor_id="PRINCIPAL-HR-DECIDER",
            idempotency_key="worker-offer-send-20261130",
            now=NOW, session=tx,
        ))
    try:
        yield client, database, outbox
    finally:
        client.drop_database(name)
        client.close()


def worker(client, database, *, sts=True, ambiguous=False, loader=source_loader):
    ses = Ses(ambiguous=ambiguous)
    return OfferDispatchWorker(
        mongo_client=client, database=database,
        sts_client=Sts(authorized=sts), ses_client=ses,
        region="af-south-1", expected_role_arn=ROLE,
        resolve_verified_source=loader,
    ), ses


def test_exact_role_accepted_provider_receipt_not_delivery(workplace):
    client, database, outbox = workplace
    service, ses = worker(client, database)
    result = service.process_one(tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-1", now=NOW)
    assert result["state"] == "PROVIDER_ACCEPTED"
    assert result["provider_accepted"] is True
    assert result["recipient_delivered"] is False
    assert len(ses.calls) == 1
    assert outbox.current.find_one({"tenant_id": TENANT, "offer_id": OFFER})["recipient_delivered_at"] is None
    assert outbox.events.count_documents({"tenant_id": TENANT, "kind": "PROVIDER_ACCEPTED_NOT_DELIVERED"}) == 1
    again = service.process_one(tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-1", now=NOW)
    assert again["state"] == "NOT_DUE_OR_NOT_AUTHORIZED"
    assert len(ses.calls) == 1


def test_wrong_iam_role_denied_without_claim_or_ses_side_effect(workplace):
    client, database, outbox = workplace
    service, ses = worker(client, database, sts=False)
    with pytest.raises(OfferDispatchWorkerError, match="EXACT_IAM_ROLE_DENIED"):
        service.process_one(tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-1", now=NOW)
    assert outbox.current.find_one({"tenant_id": TENANT, "offer_id": OFFER})["state"] == "PENDING_DISPATCH"
    assert ses.calls == []


def test_uncertain_ses_timeout_quarantines_without_retry(workplace):
    client, database, outbox = workplace
    service, ses = worker(client, database, ambiguous=True)
    outcome = service.process_one(tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-1", now=NOW)
    assert outcome["state"] == "DELIVERY_UNCERTAIN"
    assert outcome["recipient_delivered"] is False
    assert len(ses.calls) == 1
    assert service.process_one(tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-2", now=NOW+timedelta(days=1))["state"] == "NOT_DUE_OR_NOT_AUTHORIZED"
    assert len(ses.calls) == 1
    assert outbox.events.count_documents({"tenant_id": TENANT, "kind": "PROVIDER_OUTCOME_UNCERTAIN_RECONCILIATION_REQUIRED"}) == 1


def test_missing_verified_source_never_contacts_ses(workplace):
    client, database, outbox = workplace
    def source_missing(**kwargs):
        raise RuntimeError("synthetic protected source unavailable")
    service, ses = worker(client, database, loader=source_missing)
    outcome = service.process_one(tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-1", now=NOW)
    assert outcome["state"] == "RETRY_DUE"
    assert ses.calls == []
    assert outbox.current.find_one({"tenant_id": TENANT, "offer_id": OFFER})["last_failure_code"] == "PREPROVIDER_SOURCE_UNAVAILABLE"


# ARTIFACT: tests/integration/test_hr18_offer_dispatch_worker_real_mongo.py
# VERSION: v1.0.0-HR18-ROLE-DISPATCH-WORKER-CERT
# AUTHORITY BOUNDARY: Fake STS and SES only; production admitted IAM is a separate deployment gate.
# TENANT POSTURE: Source and delivery intent must match exact tenant and offer.
# FAIL-CLOSED POSTURE: No verified source or wrong role may send; unknown provider result is quarantined.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
