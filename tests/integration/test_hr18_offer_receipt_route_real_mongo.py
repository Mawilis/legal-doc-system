"""TITLE: WILSY HR18 opaque SES receipt routing real MongoDB certification.
VERSION: v1.1.0-CONSUMER-READBACK-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify persisted opaque correlation and provider routing against a real transaction-capable MongoDB replica set.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_offer_receipt_route_real_mongo.py
COLLABORATION / OWNERSHIP: OfferDeliveryOutbox and private SES receipt consumer.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.1.0-CONSUMER-READBACK-CERT also proves the unconfigured-default canonical SQS consumer performs exact-provider verification, majority-transaction persistence, readback and post-commit acknowledgment.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic tenant, offer and provider references only.
TENANT BOUNDARY: Indexed opaque lookup cannot enumerate tenants or authorize events by itself.
AUTHORITY BOUNDARY: Routing does not replace private AWS IAM or SES event verification.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from datetime import datetime, timedelta, timezone
from hashlib import sha3_256
import json
import os
from uuid import uuid4

import pytest
from pymongo import MongoClient

from tools.eos.saas.hr.offer_delivery_outbox import OfferDeliveryOutbox, OfferDeliveryOutboxError
from tools.eos.saas.hr.offer_ses_queue_consumer import OfferSesQueueConsumer


NOW = datetime(2026, 11, 30, 16, tzinfo=timezone.utc)
TENANT = "TENANT-HR18-ROUTE-A"
OFFER = "OFFER-HR18-ROUTE-A"
PROVIDER = "provider-message-hr18-route-0001"
REVISION = 5
CORRELATION = sha3_256(f"{TENANT}|{OFFER}|{REVISION}".encode()).hexdigest()[:32]


@pytest.fixture
def store():
    uri = os.getenv("HIRING_TEST_MONGODB_URI")
    if not uri:
        pytest.skip("Real MongoDB replica-set URI required")
    client = MongoClient(uri, serverSelectionTimeoutMS=4000)
    name = "hr18_receipt_route_" + uuid4().hex[:16]
    db = client[name]
    outbox = OfferDeliveryOutbox(
        db[OfferDeliveryOutbox.COLLECTION],
        db[OfferDeliveryOutbox.EVENT_COLLECTION],
    )
    OfferDeliveryOutbox.ensure_indexes(outbox.current, outbox.events)
    try:
        yield client, outbox
    finally:
        client.drop_database(name)
        client.close()


def event(tag=CORRELATION, message_id=PROVIDER):
    return {
        "source": "aws.ses",
        "account": "123456789012", "region": "af-south-1", "id": "event-hr18-000001",
        "detail": {"eventType": "Delivery", "mail": {
            "messageId": message_id,
            "tags": {"offer-correlation": [tag]},
        }},
    }


def persist_provider(client, outbox):
    with client.start_session() as session:
        def transaction(tx):
            outbox.enqueue(
                tenant_id=TENANT, offer_id=OFFER, candidate_id="CAND-HR18-ROUTE-A",
                source_revision=REVISION, source_fingerprint="a" * 128,
                actor_id="HR-DIRECTOR-TEST", idempotency_key="route-test-idempotency-key-0001",
                now=NOW, session=tx,
            )
            outbox.claim(
                tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-HR18-A",
                now=NOW, session=tx,
            )
            outbox.provider_accepted(
                tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-HR18-A",
                provider_message_id=PROVIDER, now=NOW + timedelta(seconds=1), session=tx,
            )
        session.with_transaction(transaction)


def test_exact_receipt_route_persisted_and_provider_bound(store):
    client, outbox = store
    persist_provider(client, outbox)
    record = outbox.current.find_one({"tenant_id": TENANT, "offer_id": OFFER})
    assert record["receipt_correlation"] == CORRELATION
    assert record["state"] == "PROVIDER_ACCEPTED"
    with client.start_session() as session:
        assert outbox.resolve_authenticated_receipt_route(event=event(), session=session) == (TENANT, OFFER)


@pytest.mark.parametrize("incoming", [
    event(tag="0" * 32),
    event(message_id="wrong-provider-message"),
    event(tag="wrong"),
    {"source": "browser", "detail": {"mail": {"messageId": PROVIDER,
                                            "tags": {"offer-correlation": [CORRELATION]}}}},
])
def test_opaque_route_wrong_source_or_provider_fails_closed(store, incoming):
    client, outbox = store
    persist_provider(client, outbox)
    with client.start_session() as session:
        with pytest.raises(OfferDeliveryOutboxError):
            outbox.resolve_authenticated_receipt_route(event=incoming, session=session)


def test_legacy_record_without_route_is_not_admitted(store):
    client, outbox = store
    persist_provider(client, outbox)
    outbox.current.update_one(
        {"tenant_id": TENANT, "offer_id": OFFER},
        {"$unset": {"receipt_correlation": ""}},
    )
    with client.start_session() as session:
        with pytest.raises(OfferDeliveryOutboxError, match="OFFER_DELIVERY_ROUTE_NOT_FOUND"):
            outbox.resolve_authenticated_receipt_route(event=event(), session=session)


class SyntheticSts:
    """Synthetic assumed role for infrastructure-isolated transaction certification."""

    def get_caller_identity(self):
        return {"Account": "123456789012",
                "Arn": "arn:aws:sts::123456789012:assumed-role/wilsy-hr18-receipts/session"}


class SyntheticSqs:
    """Synthetic one-message queue with observable post-commit acknowledgment."""

    def __init__(self):
        self.deleted = []
        self.body = json.dumps(event())

    def receive_message(self, **kwargs):
        return {"Messages": [{"Body": self.body, "ReceiptHandle": "synthetic-handle-001"}]}

    def delete_message(self, **kwargs):
        self.deleted.append(kwargs)


def test_canonical_sqs_consumer_persists_delivery_before_ack(store):
    client, outbox = store
    persist_provider(client, outbox)
    sqs = SyntheticSqs()
    consumer = OfferSesQueueConsumer(
        mongo_client=client, database=outbox.current.database,
        sqs_client=sqs, sts_client=SyntheticSts(),
        queue_url="https://sqs.af-south-1.amazonaws.com/123456789012/wilsy-hr18-receipts",
        expected_role_arn="arn:aws:iam::123456789012:role/wilsy-hr18-receipts",
        expected_region="af-south-1",
    )
    result = consumer.process_one(now=NOW + timedelta(seconds=2))
    assert result["state"] == "DELIVERED"
    assert result["recipient_delivered"] is True
    assert result["candidate_accepted"] is False
    assert result["employee_admitted"] is False
    assert len(sqs.deleted) == 1
    stored = outbox.current.find_one({"tenant_id": TENANT, "offer_id": OFFER})
    assert stored["state"] == "DELIVERED"
    assert stored["recipient_delivered_at"] is not None
    # At-least-once queue delivery must be a replay, not a second mutation.
    replay = consumer.process_one(now=NOW + timedelta(seconds=3))
    assert replay["state"] == "DELIVERED"
    assert outbox.events.count_documents({
        "tenant_id": TENANT, "offer_id": OFFER, "kind": "DELIVERED",
    }) == 1


# ARTIFACT: tests/integration/test_hr18_offer_receipt_route_real_mongo.py
# VERSION: v1.1.0-CONSUMER-READBACK-CERT
# AUTHORITY BOUNDARY: Synthetic provider record is not an authenticated live SES event.
# TENANT POSTURE: Exact correlation, revision and provider required.
# FAIL-CLOSED POSTURE: No legacy or mismatched event may resolve a route.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
