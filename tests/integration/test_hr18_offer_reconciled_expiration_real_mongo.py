"""TITLE: WILSY HR18 reconciled sent-offer expiration real-Mongo certification.
VERSION: v1.0.0-HR18-EXPIRY-RECONCILED-TEST
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Test atomic terminal receipt + invitation revocation + canonical EXPIRED event, without suggesting recipient delivery recalled.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_offer_reconciled_expiration_real_mongo.py
COLLABORATION / OWNERSHIP: offer_reconciled_expiration, HiringLifecycleRegistry, OfferDeliveryOutbox, OfferPortalInvitationRegistry and real Mongo replica-set.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-HR18-EXPIRY-RECONCILED-TEST covers exact source revision, terminal provider outcome, invitation revocation, UTC replay, early expiry and fail-closed uncertain/out-of-tenant state.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic provider IDs and candidate offer references only; disposable MongoDB.
TENANT BOUNDARY: Every offer, delivery, portal and expiry-audit operation is tenant bound.
AUTHORITY BOUNDARY: Test does not admit real provider event or IAM, candidate authentication or employment.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from datetime import date, datetime, timedelta, timezone
import os
from uuid import uuid4

from pymongo import MongoClient
import pytest

from tools.eos.saas.domain.hiring_lifecycle import (
    EmploymentOffer, OfferDecision, OfferStatus, OfferTerms,
)
from tools.eos.saas.hr.hiring_lifecycle_registry import (
    CANDIDATE_COLLECTION, OFFER_COLLECTION, EVENT_COLLECTION,
    HiringLifecycleNotFound, HiringLifecycleRegistry,
)
from tools.eos.saas.hr.offer_delivery_outbox import OfferDeliveryOutbox
from tools.eos.saas.hr.offer_candidate_portal_invitation import OfferPortalInvitationRegistry
from tools.eos.saas.hr.offer_reconciled_expiration import (
    OfferExpirationError, ensure_offer_expiration_indexes,
    expire_reconciled_sent_offer,
)

URI = os.getenv("HIRING_TEST_MONGODB_URI", "")
NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)
TENANT = "TENANT-HR18-EXPIRY-A"
FOREIGN = "TENANT-HR18-EXPIRY-B"
OFFER = "OFFER-HR18-EXPIRY-1"
MAKER = "PRINCIPAL-HR18-EXPIRY-MAKER"
CHECKER = "PRINCIPAL-HR18-EXPIRY-CHECKER"
ACTOR = "PRINCIPAL-HR18-EXPIRY-AUTHORIZED"
KEY = "synthetic-reconciled-expiry-001"


@pytest.fixture
def dbscope():
    if not URI:
        pytest.skip("HIRING_TEST_MONGODB_URI required for real Mongo certification")
    client = MongoClient(URI, serverSelectionTimeoutMS=4000)
    db = client["hr18_reconciled_expiry_"+uuid4().hex[:17]]
    registry = HiringLifecycleRegistry(
        db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION], db[EVENT_COLLECTION],
    )
    HiringLifecycleRegistry.ensure_indexes(
        db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION], db[EVENT_COLLECTION],
    )
    outbox = OfferDeliveryOutbox(
        db[OfferDeliveryOutbox.COLLECTION], db[OfferDeliveryOutbox.EVENT_COLLECTION],
    )
    OfferDeliveryOutbox.ensure_indexes(outbox.current, outbox.events)
    invitations = OfferPortalInvitationRegistry(db[OfferPortalInvitationRegistry.COLLECTION])
    OfferPortalInvitationRegistry.ensure_indexes(invitations.current)
    audit = db["hr18_offer_expiration_audit"]
    ensure_offer_expiration_indexes(audit)
    offer = EmploymentOffer(
        tenant_id=TENANT, offer_id=OFFER,
        requisition_id="REQ-EXPIRY-001", candidate_id="CAND-EXPIRY-001",
        terms=OfferTerms(
            position_title="Synthetic Architect", employment_type="PERMANENT",
            work_location="Synthetic office", currency="ZAR",
            gross_compensation_minor=1000000, pay_frequency="MONTHLY",
            start_date=date(2027, 1, 10), expires_at=NOW-timedelta(hours=1),
        ),
        prepared_by_principal_id=MAKER, created_at=NOW-timedelta(days=4),
    )
    with client.start_session() as session:
        def seed(tx):
            draft = registry.create_offer(
                offer, actor_principal_id=MAKER,
                occurred_at=NOW-timedelta(days=4), session=tx,
                idempotency_key="synthetic-expiry-create-001",
            )
            submitted = draft.submit(
                actor_principal_id=MAKER, submitted_at=NOW-timedelta(days=3),
                expected_revision=draft.revision,
            )
            registry.transition_offer(
                current=draft, updated=submitted, actor_principal_id=MAKER,
                action="OFFER_SUBMITTED", occurred_at=NOW-timedelta(days=3),
                expected_revision=1, session=tx,
            )
            approved = submitted.decide(
                OfferDecision(
                    decision_id="DEC-EXPIRY-001",
                    actor_principal_id=CHECKER, approved=True,
                    reason="Synthetic independent approval",
                    decided_at=NOW-timedelta(days=2),
                ), expected_revision=2,
            )
            registry.transition_offer(
                current=submitted, updated=approved, actor_principal_id=CHECKER,
                action="OFFER_APPROVED", occurred_at=NOW-timedelta(days=2),
                expected_revision=2, session=tx,
            )
            sent = approved.send(
                actor_principal_id=ACTOR, sent_at=NOW-timedelta(days=1),
                expected_revision=3,
            )
            registry.transition_offer(
                current=approved, updated=sent, actor_principal_id=ACTOR,
                action="OFFER_SENT", occurred_at=NOW-timedelta(days=1),
                expected_revision=3, session=tx,
            )
            outbox.enqueue(
                tenant_id=TENANT, offer_id=OFFER, candidate_id=sent.candidate_id,
                source_revision=sent.revision, source_fingerprint=sent.fingerprint,
                actor_id=ACTOR, idempotency_key="synthetic-expiry-dispatch-001",
                now=NOW-timedelta(days=1), session=tx,
            )
        session.with_transaction(seed)
    # Synthetic receipt state: NO real AWS provider communication.
    outbox.current.update_one(
        {"tenant_id": TENANT, "offer_id": OFFER},
        {"$set": {
            "state": "DELIVERED",
            "recipient_delivered_at": NOW-timedelta(hours=6),
            "provider_accepted_at": NOW-timedelta(hours=6),
            "provider_message_id": "SES-SYNTH-EXPIRY-001",
        }},
    )
    invitations.current.insert_one({
        "tenant_id": TENANT, "offer_id": OFFER,
        "offer_revision": 4, "revoked_at": None,
        "candidate_id": "CAND-EXPIRY-001",
        "synthetic": True,
    })
    try:
        yield client, db, registry, outbox, invitations, audit
    finally:
        client.drop_database(db.name)
        client.close()


def execute(dbscope, *, tenant=TENANT, revision=4, now=NOW, key=KEY):
    client, db, registry, outbox, invitations, audit = dbscope
    with client.start_session() as session:
        return session.with_transaction(lambda tx: expire_reconciled_sent_offer(
            registry=registry, outbox=outbox, invitations=invitations,
            audit_collection=audit,
            tenant_id=tenant, offer_id=OFFER,
            actor_principal_id=ACTOR, expected_revision=revision,
            idempotency_key=key, now=now, session=tx,
        ))


def test_expiry_revokes_current_portal_and_persists_one_offer_event(dbscope):
    client, db, registry, outbox, invitations, audit = dbscope
    before = db[EVENT_COLLECTION].count_documents({"tenant_id": TENANT})
    updated, receipt = execute(dbscope)
    assert updated.status is OfferStatus.EXPIRED and updated.revision == 5
    assert receipt.provider_delivery_outcome == "DELIVERED"
    assert receipt.portal_invitation_revoked is True
    assert receipt.recipient_delivery_recalled is False
    assert receipt.employee_admitted is False
    assert db[OFFER_COLLECTION].find_one({"tenant_id": TENANT, "offer_id": OFFER})["status"] == "EXPIRED"
    assert db[EVENT_COLLECTION].count_documents({"tenant_id": TENANT}) == before+1
    assert db[EVENT_COLLECTION].count_documents({"tenant_id": TENANT, "action": "OFFER_EXPIRED"}) == 1
    invitation = invitations.current.find_one({"tenant_id": TENANT, "offer_id": OFFER})
    assert invitation["revoked_at"] is not None
    assert invitation["revoked_by_principal_id"] == ACTOR
    proof = audit.find_one({"tenant_id": TENANT, "offer_id": OFFER})
    assert proof["source_revision"] == 4
    assert proof["expired_revision"] == 5
    assert proof["provider_delivery_outcome"] == "DELIVERED"
    assert proof["portal_invitation_revoked"] is True


def test_replay_receipt_utc_and_no_extra_mutation(dbscope):
    first, before = execute(dbscope)
    n = dbscope[1][EVENT_COLLECTION].count_documents({})
    second, after = execute(dbscope)
    assert second.fingerprint == first.fingerprint
    assert before.command_sha3_512 == after.command_sha3_512
    assert before.occurred_at == after.occurred_at
    assert after.occurred_at.tzinfo is not None
    assert dbscope[1][EVENT_COLLECTION].count_documents({}) == n


@pytest.mark.parametrize("outcome", ["PENDING_DISPATCH","RETRY_DUE","IN_FLIGHT","PROVIDER_ACCEPTED","DELIVERY_UNCERTAIN"])
def test_no_automatic_expiry_when_provider_outcome_unresolved(dbscope, outcome):
    client, db, registry, outbox, invitations, audit = dbscope
    outbox.current.update_one(
        {"tenant_id": TENANT, "offer_id": OFFER}, {"$set": {"state": outcome}},
    )
    with pytest.raises(OfferExpirationError, match="TRANSPORT_NOT_RECONCILED"):
        execute(dbscope)
    assert db[OFFER_COLLECTION].find_one({"tenant_id": TENANT, "offer_id": OFFER})["status"] == "SENT"
    assert invitations.current.find_one({"tenant_id": TENANT, "offer_id": OFFER})["revoked_at"] is None
    assert audit.count_documents({}) == 0


def test_reject_early_expiry_and_foreign_tenant_and_stale_revision(dbscope):
    client, db, registry, outbox, invitations, audit = dbscope
    with pytest.raises(OfferExpirationError, match="TOO_EARLY"):
        execute(dbscope, now=NOW-timedelta(days=2))
    with pytest.raises(HiringLifecycleNotFound, match="HIRING_OFFER_NOT_FOUND"):
        execute(dbscope, tenant=FOREIGN)
    with pytest.raises(OfferExpirationError, match="SOURCE_STALE"):
        execute(dbscope, revision=3)
    assert audit.count_documents({}) == 0


def test_no_expiry_on_mismatched_delivery_source(dbscope):
    client, db, registry, outbox, invitations, audit = dbscope
    outbox.current.update_one(
        {"tenant_id": TENANT, "offer_id": OFFER},
        {"$set": {"source_revision": 3}},
    )
    with pytest.raises(OfferExpirationError, match="DELIVERY_SOURCE_MISMATCH"):
        execute(dbscope)
    assert audit.count_documents({}) == 0


def test_expiry_never_auto_admits_employment_or_retracts_delivery(dbscope):
    client, db, registry, outbox, invitations, audit = dbscope
    _, receipt = execute(dbscope)
    assert receipt.employee_admitted is False
    assert receipt.candidate_accepted is False
    assert receipt.recipient_delivery_recalled is False
    assert outbox.current.find_one({"tenant_id": TENANT, "offer_id": OFFER})["state"] == "DELIVERED"


# ARTIFACT: tests/integration/test_hr18_offer_reconciled_expiration_real_mongo.py
# VERSION: v1.0.0-HR18-EXPIRY-RECONCILED-TEST
# AUTHORITY BOUNDARY: Synthetic provider record, not signed EventBridge receipt or independent expiry IAM admission.
# TENANT POSTURE: Every source and event exact tenant with one transaction and original revision.
# FAIL-CLOSED POSTURE: Outbox uncertain states, stale offer, wrong tenant or premature expiry reject and leave invitation usable.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
