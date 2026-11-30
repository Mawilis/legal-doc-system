"""TITLE: WILSY HR18 post-dispatch rescission real-Mongo certification.
VERSION: v1.0.2-RESCISSION-SESSION-OWNERSHIP-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify terminal transport, portal revocation, audited canonical rescission, exact replay and fail-closed denial over transactional MongoDB.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_offer_post_dispatch_rescission_real_mongo.py
COLLABORATION / OWNERSHIP: offer_post_dispatch_rescission, HiringLifecycleRegistry, OfferDeliveryOutbox, OfferPortalInvitationRegistry.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.2-RESCISSION-SESSION-OWNERSHIP-CERT verifies post-denial canonical source readback under an actual MongoDB session.\nHISTORICAL CHANGELOG: v1.0.1-RESCISSION-EXACT-AUDIT-BOUNDARY binds the actual rescission audit collection and verifies divergent idempotency using explicit conflict types.\nHISTORICAL CHANGELOG: v1.0.0-RESCISSION-ATOMIC-REAL-MONGO covers atomic success, replay, negative transport, mismatch, foreign scope, audit and candidate-invitation custody.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic provider events and disposable tenant data only; no real candidate contacted.
TENANT BOUNDARY: Exact-tenant source, outbox, invitation, replay and audits share one real MongoDB transaction.
AUTHORITY BOUNDARY: Synthetic command certification cannot grant IAM, prove legal rescission notice, sign, email or employ.
FINANCIAL AUTHORITY BOUNDARY: No financial action.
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
    HiringLifecycleNotFound, HiringLifecycleRegistry, HiringLifecycleRegistryConflict,
)
from tools.eos.saas.hr.offer_delivery_outbox import OfferDeliveryOutbox
from tools.eos.saas.hr.offer_candidate_portal_invitation import OfferPortalInvitationRegistry
from tools.eos.saas.hr.offer_post_dispatch_rescission import (
    AUDIT_COLLECTION, OfferRescissionError, ensure_offer_rescission_indexes,
    rescind_reconciled_sent_offer,
)

URI = os.getenv("HIRING_TEST_MONGODB_URI", "")
NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)
TENANT = "TENANT-HR18-RESCIND-A"
FOREIGN = "TENANT-HR18-RESCIND-B"
OFFER = "OFFER-HR18-RESCIND-1"
MAKER = "PRINCIPAL-HR18-RESCIND-MAKER"
CHECKER = "PRINCIPAL-HR18-RESCIND-CHECKER"
ACTOR = "PRINCIPAL-HR18-RESCIND-AUTHORIZED"
KEY = "synthetic-reconciled-rescission-001"


@pytest.fixture
def dbscope():
    if not URI:
        pytest.skip("HIRING_TEST_MONGODB_URI required for real Mongo certification")
    client = MongoClient(URI, serverSelectionTimeoutMS=4000)
    db = client["hr18_reconciled_rescission_"+uuid4().hex[:17]]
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
    audit = db[AUDIT_COLLECTION]
    ensure_offer_rescission_indexes(audit)
    offer = EmploymentOffer(
        tenant_id=TENANT, offer_id=OFFER,
        requisition_id="REQ-RESCIND-001", candidate_id="CAND-RESCIND-001",
        terms=OfferTerms(
            position_title="Synthetic Architect", employment_type="PERMANENT",
            work_location="Synthetic office", currency="ZAR",
            gross_compensation_minor=1000000, pay_frequency="MONTHLY",
            start_date=date(2027, 1, 10), expires_at=NOW+timedelta(days=1),
        ),
        prepared_by_principal_id=MAKER, created_at=NOW-timedelta(days=4),
    )
    with client.start_session() as session:
        def seed(tx):
            draft = registry.create_offer(
                offer, actor_principal_id=MAKER,
                occurred_at=NOW-timedelta(days=4), session=tx,
                idempotency_key="synthetic-rescission-create-001",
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
                    decision_id="DEC-RESCIND-001",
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
                actor_id=ACTOR, idempotency_key="synthetic-rescission-dispatch-001",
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
            "provider_message_id": "SES-SYNTH-RESCIND-001",
        }},
    )
    invitations.current.insert_one({
        "tenant_id": TENANT, "offer_id": OFFER,
        "offer_revision": 4, "revoked_at": None,
        "candidate_id": "CAND-RESCIND-001",
        "synthetic": True,
    })
    try:
        yield client, db, registry, outbox, invitations, audit
    finally:
        client.drop_database(db.name)
        client.close()



def execute(dbscope, *, tenant=TENANT, revision=4, now=NOW,
            key=KEY, reason="Authorized institutional offer rescission"):
    client, db, registry, outbox, invitations, audit = dbscope
    with client.start_session() as session:
        return session.with_transaction(lambda tx: rescind_reconciled_sent_offer(
            registry=registry, outbox=outbox, invitations=invitations,
            audit_collection=audit, tenant_id=tenant, offer_id=OFFER,
            actor_principal_id=ACTOR, expected_revision=revision, reason=reason,
            idempotency_key=key, now=now, session=tx,
        ))


def test_rescission_atomic_and_no_delivery_recall(dbscope):
    client, db, registry, outbox, invitations, audit = dbscope
    before = db[EVENT_COLLECTION].count_documents({"tenant_id": TENANT})
    updated, receipt = execute(dbscope)
    assert updated.status is OfferStatus.WITHDRAWN and updated.revision == 5
    assert updated.sent_at is not None
    assert receipt.delivery_outcome == "DELIVERED"
    assert receipt.portal_invitation_revoked is True
    assert receipt.recipient_delivery_recalled is False
    assert receipt.legal_notice_delivered is False
    assert receipt.candidate_accepted is False and receipt.employee_admitted is False
    assert db[EVENT_COLLECTION].count_documents({"tenant_id": TENANT}) == before + 1
    assert audit.count_documents({"tenant_id": TENANT}) == 1
    assert audit.find_one({"tenant_id": TENANT})["reason"] == "Authorized institutional offer rescission"
    assert invitations.current.find_one({"tenant_id": TENANT})["revoked_at"] is not None
    assert outbox.read(tenant_id=TENANT, offer_id=OFFER, session=None)["state"] == "DELIVERED"


def test_rescission_exact_replay_but_not_divergent_reason(dbscope):
    first, receipt = execute(dbscope)
    second, repeated = execute(dbscope)
    assert second.revision == first.revision == 5
    assert repeated.command_sha3_512 == receipt.command_sha3_512
    assert dbscope[-1].count_documents({"tenant_id": TENANT}) == 1
    with pytest.raises((OfferRescissionError, HiringLifecycleRegistryConflict)):
        execute(dbscope, reason="Different rescission authorization")


@pytest.mark.parametrize("outcome", [
    "PENDING_DISPATCH", "IN_FLIGHT", "PROVIDER_ACCEPTED",
    "RETRY_DUE", "DELIVERY_UNCERTAIN",
])
def test_rescission_denied_on_unreconciled_provider_outcome(dbscope, outcome):
    client, db, registry, outbox, invitations, audit = dbscope
    outbox.current.update_one({"tenant_id": TENANT, "offer_id": OFFER},
                              {"$set": {"state": outcome}})
    with pytest.raises(OfferRescissionError, match="HR18_RESCIND_TRANSPORT_NOT_RECONCILED"):
        execute(dbscope)
    with client.start_session() as session:
        assert registry.get_offer(tenant_id=TENANT, offer_id=OFFER, session=session).status is OfferStatus.SENT
    assert invitations.current.find_one({"tenant_id": TENANT})["revoked_at"] is None
    assert audit.count_documents({"tenant_id": TENANT}) == 0


def test_rescission_rejects_stale_revision_foreign_tenant_and_due_expiry(dbscope):
    for opts in ({"revision": 3}, {"tenant": FOREIGN}, {"now": NOW+timedelta(days=2)}):
        with pytest.raises((OfferRescissionError, HiringLifecycleNotFound)):
            execute(dbscope, **opts)
    assert dbscope[-1].count_documents({"tenant_id": TENANT}) == 0


def test_rescission_rejects_delivery_or_portal_source_mismatch(dbscope):
    client, db, registry, outbox, invitations, audit = dbscope
    outbox.current.update_one({"tenant_id": TENANT, "offer_id": OFFER},
                              {"$set": {"source_revision": 3}})
    with pytest.raises(OfferRescissionError, match="HR18_RESCIND_DELIVERY_SOURCE_MISMATCH"):
        execute(dbscope)
    outbox.current.update_one({"tenant_id": TENANT, "offer_id": OFFER},
                              {"$set": {"source_revision": 4}})
    invitations.current.update_one({"tenant_id": TENANT, "offer_id": OFFER},
                                   {"$set": {"candidate_id": "FOREIGN-CANDIDATE"}})
    with pytest.raises(OfferRescissionError, match="HR18_RESCIND_INVITATION_SOURCE_MISMATCH"):
        execute(dbscope)
    assert audit.count_documents({"tenant_id": TENANT}) == 0


# ARTIFACT: tests/integration/test_hr18_offer_post_dispatch_rescission_real_mongo.py
# VERSION: v1.0.2-RESCISSION-SESSION-OWNERSHIP-CERT
# AUTHORITY BOUNDARY: Synthetic tests do not grant legal notice, IAM, employment or provider recall.
# TENANT POSTURE: Independent disposable replica-set database and exact-tenant transactional calls.
# FAIL-CLOSED POSTURE: Stale, divergent, uncertain, unreceipted or foreign requests never commit rescission.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
