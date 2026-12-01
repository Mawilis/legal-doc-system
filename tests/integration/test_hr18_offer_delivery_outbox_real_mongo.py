"""TITLE: WILSY HR18 offer dispatch real MongoDB certification.
VERSION: v1.3.0-SES-EVENT-ADMISSION-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certifies tenant-bound atomic outbox, idempotency, lease, provider receipt and dead-letter behavior.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_offer_delivery_outbox_real_mongo.py
COLLABORATION / OWNERSHIP: HR18 release gate, disposable MongoDB replica-set.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.3.0-SES-EVENT-ADMISSION-CERT validates signed-role SES EventBridge delivery against exact provider ID, correlation and duplicate receipt on real Mongo.
HISTORICAL CHANGELOG: v1.2.0-AMBIGUOUS-PROVIDER-QUARANTINE-CERT verifies immediate no-retry quarantine on ambiguous provider responses.
HISTORICAL CHANGELOG: v1.1.0-DUPLICATE-SEND-PREVENTION-CERT guards uncertain in-flight SES outcomes against automatic resend; retries only proven pre-provider errors.\nHISTORICAL CHANGELOG: v1.0.1-BSON-UTC-READBACK-CERT restores UTC to BSON-decoded next-attempt timestamps before submitting the next command.\nHISTORICAL CHANGELOG: v1.0.0-OFFER-DELIVERY-MONGO-CERT covers transaction rollback, isolation, provider acceptance versus delivery, duplicate receipt, lease and bounded retry.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Only synthetic IDs and hashes; no actual candidate PII or communications.
TENANT BOUNDARY: Two distinct tenants must remain isolated in every operation.
AUTHORITY BOUNDARY: The registry is a persistence primitive; authenticated IAM admission is tested independently.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import os
from uuid import uuid4

import pytest
from pymongo import MongoClient
from tools.eos.saas.hr.offer_delivery_outbox import OfferDeliveryOutbox, OfferDeliveryOutboxError

URI = os.getenv("HIRING_TEST_MONGODB_URI", "")
NOW = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)
TENANT = "WILSYTENANT-TST-ALPHA"
OTHER = "WILSYTENANT-TST-BETA"
OFFER = "OFR-TEST-01"


@pytest.fixture
def source():
    """Use a disposable RS database and clean it after each test."""
    if not URI:
        pytest.skip("HIRING_TEST_MONGODB_URI is required for MongoDB certification")
    client = MongoClient(URI, serverSelectionTimeoutMS=4000)
    client.admin.command("ping")
    db_name = "hr18_offer_" + uuid4().hex[:18]
    db = client[db_name]
    current = db[OfferDeliveryOutbox.COLLECTION]
    events = db[OfferDeliveryOutbox.EVENT_COLLECTION]
    OfferDeliveryOutbox.ensure_indexes(current, events)
    try:
        yield client, db, OfferDeliveryOutbox(current, events)
    finally:
        client.drop_database(db_name)
        client.close()


def tx(client, operation):
    """Run one actual caller-owned snapshot transaction."""
    with client.start_session() as session:
        return session.with_transaction(lambda current: operation(current))


def enqueue(registry, session, tenant=TENANT, key="idem-wilsy-offer-20261130"):
    """Create one synthetic dispatch intent, never a delivery."""
    return registry.enqueue(
        tenant_id=tenant, offer_id=OFFER, candidate_id="CAND-TEST-01",
        source_revision=4, source_fingerprint="a" * 128,
        actor_id="PRINCIPAL-MAKER", idempotency_key=key,
        now=NOW, session=session,
    )


def test_transaction_atomicity_and_idempotency(source):
    """Uncommitted source and outbox must both roll back."""
    client, db, registry = source
    with pytest.raises(RuntimeError, match="ABORT"):
        def abort(session):
            db["offer_source"].insert_one({"tenant_id": TENANT, "offer_id": OFFER}, session=session)
            enqueue(registry, session)
            raise RuntimeError("ABORT")
        tx(client, abort)
    assert registry.current.count_documents({}) == 0
    assert registry.events.count_documents({}) == 0
    assert db["offer_source"].count_documents({}) == 0

    tx(client, lambda session: (
        db["offer_source"].insert_one({"tenant_id": TENANT, "offer_id": OFFER}, session=session),
        enqueue(registry, session),
    ))
    assert registry.current.count_documents({"tenant_id": TENANT}) == 1
    assert registry.events.count_documents({"tenant_id": TENANT}) == 1
    assert tx(client, lambda session: enqueue(registry, session))["state"] == "PENDING_DISPATCH"
    assert registry.events.count_documents({}) == 1
    with pytest.raises(OfferDeliveryOutboxError, match="OFFER_DELIVERY_INTENT_CONFLICT"):
        tx(client, lambda session: enqueue(registry, session, key="a-different-idempotency-key"))
    assert registry.current.count_documents({}) == 1


def test_tenant_isolation_and_provider_delivery_truth(source):
    """Provider accepted is not delivered; two tenants never share receipts."""
    client, db, registry = source
    tx(client, lambda session: (enqueue(registry, session), enqueue(registry, session, tenant=OTHER)))
    assert tx(client, lambda session: registry.read(
        tenant_id="tenant-not-present", offer_id=OFFER, session=session)) is None
    assert registry.current.count_documents({}) == 2
    claim = tx(client, lambda session: registry.claim(
        tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-1", now=NOW, session=session))
    assert claim["state"] == "IN_FLIGHT" and claim["attempts"] == 1
    assert tx(client, lambda session: registry.claim(
        tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-2", now=NOW, session=session)) is None
    accepted = tx(client, lambda session: registry.provider_accepted(
        tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-1",
        provider_message_id="ses-message-0001", now=NOW + timedelta(seconds=1), session=session))
    assert accepted["state"] == "PROVIDER_ACCEPTED"
    assert accepted["provider_accepted_at"] is not None
    assert accepted["recipient_delivered_at"] is None
    with pytest.raises(OfferDeliveryOutboxError, match="SOURCE_OR_PROVIDER_CONFLICT"):
        tx(client, lambda session: registry.provider_delivery_event(
            tenant_id=OTHER, offer_id=OFFER, provider_message_id="ses-message-0001",
            outcome="DELIVERED", event_id="event-other-tenant", now=NOW, session=session))
    delivered = tx(client, lambda session: registry.provider_delivery_event(
        tenant_id=TENANT, offer_id=OFFER, provider_message_id="ses-message-0001",
        outcome="DELIVERED", event_id="provider-event-one", now=NOW + timedelta(seconds=2),
        session=session))
    assert delivered["state"] == "DELIVERED"
    assert delivered["recipient_delivered_at"] is not None
    again = tx(client, lambda session: registry.provider_delivery_event(
        tenant_id=TENANT, offer_id=OFFER, provider_message_id="ses-message-0001",
        outcome="DELIVERED", event_id="provider-event-one", now=NOW + timedelta(seconds=2),
        session=session))
    assert again["state"] == "DELIVERED"
    assert registry.events.count_documents({"tenant_id": TENANT, "kind": "DELIVERED"}) == 1
    assert registry.current.find_one({"tenant_id": OTHER, "offer_id": OFFER})["state"] == "PENDING_DISPATCH"


def test_expired_dispatch_lease_requires_reconciliation_not_duplicate_send(source):
    """A worker timeout may follow a successful provider call; no auto re-claim."""
    client, _, registry = source
    tx(client, lambda session: enqueue(registry, session))
    claim = tx(client, lambda session: registry.claim(
        tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-A", now=NOW, session=session))
    assert claim["attempts"] == 1
    assert tx(client, lambda session: registry.claim(
        tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-B",
        now=NOW + timedelta(minutes=4), session=session)) is None
    state = tx(client, lambda session: registry.mark_expired_lease_uncertain(
        tenant_id=TENANT, offer_id=OFFER, now=NOW + timedelta(minutes=4), session=session))
    assert state["state"] == "DELIVERY_UNCERTAIN"
    assert state["last_failure_code"] == "PROVIDER_ACCEPTANCE_UNKNOWN"
    assert state["recipient_delivered_at"] is None
    assert tx(client, lambda session: registry.mark_expired_lease_uncertain(
        tenant_id=TENANT, offer_id=OFFER, now=NOW + timedelta(minutes=5), session=session)) is None
    assert tx(client, lambda session: registry.claim(
        tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-B",
        now=NOW + timedelta(days=1), session=session)) is None
    assert registry.events.count_documents({"kind": "DELIVERY_UNCERTAIN_RECONCILIATION_REQUIRED"}) == 1


def test_pre_provider_failure_retry_dead_letter_and_ambiguity_guard(source):
    """Only a verified failure before the SES call is retryable."""
    client, _, registry = source
    tx(client, lambda session: enqueue(registry, session))
    time = NOW
    for attempt in range(1, OfferDeliveryOutbox.MAX_ATTEMPTS + 1):
        claim = tx(client, lambda session: registry.claim(
            tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-A",
            now=time, session=session))
        assert claim is not None and claim["attempts"] == attempt
        with pytest.raises(OfferDeliveryOutboxError, match="RETRY_SIDE_EFFECT_UNCERTAIN"):
            tx(client, lambda session: registry.retry_or_dead_letter(
                tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-A",
                reason_code="NETWORK_TIMEOUT_UNKNOWN",
                failure_classification="UNPROVEN",
                now=time, session=session))
        next_state = tx(client, lambda session: registry.retry_or_dead_letter(
            tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-A",
            reason_code="PROVIDER_NOT_CALLED",
            failure_classification="BEFORE_PROVIDER_CALL",
            now=time, session=session))
        if attempt == OfferDeliveryOutbox.MAX_ATTEMPTS:
            assert next_state["state"] == "DEAD_LETTER"
            assert next_state["next_attempt_at"] is None
        else:
            assert next_state["state"] == "RETRY_DUE"
            # PyMongo's default BSON datetime is naive UTC at the read boundary.
            time = next_state["next_attempt_at"].replace(tzinfo=timezone.utc)
    assert tx(client, lambda session: registry.claim(
        tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-A",
        now=time + timedelta(days=1), session=session)) is None
    assert registry.events.count_documents({"tenant_id": TENANT, "kind": "DEAD_LETTER"}) == 1


def test_ambiguous_provider_failure_quarantined_immediately(source):
    """An attempted provider call with uncertain result cannot enter retry."""
    client, _, registry = source
    tx(client, lambda session: enqueue(registry, session))
    tx(client, lambda session: registry.claim(
        tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-A", now=NOW, session=session))
    state = tx(client, lambda session: registry.mark_provider_outcome_uncertain(
        tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-A",
        now=NOW + timedelta(seconds=1), session=session))
    assert state["state"] == "DELIVERY_UNCERTAIN"
    assert state["last_failure_code"] == "PROVIDER_ACCEPTANCE_UNKNOWN"
    assert tx(client, lambda session: registry.claim(
        tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-B",
        now=NOW + timedelta(minutes=10), session=session)) is None
    assert registry.events.count_documents({"tenant_id": TENANT,
        "kind": "PROVIDER_OUTCOME_UNCERTAIN_RECONCILIATION_REQUIRED"}) == 1


def test_authenticated_ses_event_admission_and_duplicate_receipt(source):
    """SES event must match real provider message, account, role and source tag."""
    from hashlib import sha3_256
    from tools.eos.saas.hr.offer_ses_event_ingestion import (
        OfferSesEventError, ingest_verified_ses_event,
    )
    client, _, registry = source
    tx(client, lambda session: enqueue(registry, session))
    tx(client, lambda session: registry.claim(
        tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-1",
        now=NOW, session=session))
    tx(client, lambda session: registry.provider_accepted(
        tenant_id=TENANT, offer_id=OFFER, worker_id="WORKER-1",
        provider_message_id="ses-provider-message-one",
        now=NOW+timedelta(seconds=1), session=session))
    class Sts:
        def __init__(self, role="offer-ses-events"):
            self.role = role
        def get_caller_identity(self):
            return {"Account": "123456789012",
                    "Arn": "arn:aws:sts::123456789012:assumed-role/"+self.role+"/session"}
    role_arn = "arn:aws:iam::123456789012:role/offer-ses-events"
    correlation = sha3_256((TENANT+"|"+OFFER+"|4").encode()).hexdigest()[:32]
    event = {
        "source": "aws.ses", "account": "123456789012", "region": "af-south-1",
        "id": "ses-event-0011", "detail": {
            "eventType": "Delivery", "mail": {
                "messageId": "ses-provider-message-one",
                "tags": {"offer-correlation": [correlation]},
            },
        },
    }
    def admit(payload, sts=Sts()):
        return tx(client, lambda session: ingest_verified_ses_event(
            event=payload, tenant_id=TENANT, offer_id=OFFER,
            outbox=registry, session=session, sts_client=sts,
            expected_iam_role_arn=role_arn,
            expected_aws_region="af-south-1", now=NOW+timedelta(seconds=2),
        ))
    with pytest.raises(OfferSesEventError, match="EXACT_WORKER_ROLE_DENIED"):
        admit(event, Sts("wrong-role"))
    with pytest.raises(OfferSesEventError, match="CORRELATION_MISMATCH"):
        admit({**event, "detail": {**event["detail"], "mail": {
            **event["detail"]["mail"], "tags": {"offer-correlation": ["wrong"]},
        }}})
    with pytest.raises(OfferSesEventError, match="PROVIDER_MESSAGE_MISMATCH"):
        admit({**event, "detail": {**event["detail"], "mail": {
            **event["detail"]["mail"], "messageId": "wrong-message",
        }}})
    first = admit(event)
    assert first["delivery_state"] == "DELIVERED" and first["recipient_delivered"] is True
    again = admit(event)
    assert again["delivery_state"] == "DELIVERED"
    assert registry.events.count_documents({"kind": "DELIVERED", "tenant_id": TENANT}) == 1


# ARTIFACT: tests/integration/test_hr18_offer_delivery_outbox_real_mongo.py
# VERSION: v1.3.0-SES-EVENT-ADMISSION-CERT
# AUTHORITY BOUNDARY: Synthetic persistence only; authenticated IAM and transport admission are separate.
# TENANT POSTURE: Real RS test enforces independent tenants and rollback semantics.
# FAIL-CLOSED POSTURE: No provider success without provider receipt; no delivery without admitted provider event.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
