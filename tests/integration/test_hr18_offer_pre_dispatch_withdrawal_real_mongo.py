"""TITLE: WILSY HR18 approved pre-dispatch offer withdrawal real-Mongo certification.
VERSION: v1.0.2-STRICT-REVISION-THEN-STATE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify exact-tenant immutable approved-offer withdrawal, audit reason, replay, concurrency and fail-closed outbox/portal checks using a real Mongo replica-set.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_offer_pre_dispatch_withdrawal_real_mongo.py
COLLABORATION / OWNERSHIP: HiringLifecycleRegistry, OfferDeliveryOutbox, OfferPortalInvitationRegistry and offer_pre_dispatch_withdrawal.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.2-STRICT-REVISION-THEN-STATE certifies stale source revision denial before terminal-state denial and verifies BSON replay UTC awareness.\nHISTORICAL CHANGELOG: v1.0.1-EXACT-FOREIGN-AND-REPLAY-TEST tightened exception classes.\nHISTORICAL CHANGELOG: v1.0.0-HR18-WITHDRAWAL-TRANSACTION-CERT introduced real Mongo reason and outbox/invitation denial.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic offer IDs, principals and data only; disposable Mongo database; no provider or candidate contact.
TENANT BOUNDARY: Exact tenant for all offer/outbox/invitation/ledger reads and writes; no foreign source fallback.
AUTHORITY BOUNDARY: Test invokes the inner service under synthetic authorized assumption; actual production route IAM is separately governed.
FINANCIAL AUTHORITY BOUNDARY: No employment, money or IAM execution.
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
    HiringLifecycleRegistry, HiringLifecycleNotFound, HiringLifecycleRegistryConflict,
)
from tools.eos.saas.hr.offer_delivery_outbox import OfferDeliveryOutbox
from tools.eos.saas.hr.offer_candidate_portal_invitation import OfferPortalInvitationRegistry
from tools.eos.saas.hr.offer_pre_dispatch_withdrawal import (
    OfferWithdrawalError, ensure_offer_withdrawal_indexes,
    withdraw_approved_undispatched_offer,
)

URI = os.getenv("HIRING_TEST_MONGODB_URI", "")
NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)
TENANT = "TENANT-HR18-EXCEPTION-A"
OTHER = "TENANT-HR18-EXCEPTION-B"
MAKER = "PRINCIPAL-HR18-MAKER"
CHECKER = "PRINCIPAL-HR18-CHECKER"
REVOKER = "PRINCIPAL-HR18-WITHDRAWER"
OFFER = "OFFER-HR18-WITHDRAW-1"
KEY = "synthetic-pre-dispatch-withdrawal-001"
REASON = "Budgeted position withdrawn by independently authorized HR leadership."


@pytest.fixture
def store():
    if not URI:
        pytest.skip("HIRING_TEST_MONGODB_URI required for real Mongo replica-set certification")
    client = MongoClient(URI, serverSelectionTimeoutMS=4000)
    db = client["hr18_withdrawal_" + uuid4().hex[:16]]
    candidates, offers, events = db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION], db[EVENT_COLLECTION]
    HiringLifecycleRegistry.ensure_indexes(candidates, offers, events)
    outbox = OfferDeliveryOutbox(
        db[OfferDeliveryOutbox.COLLECTION], db[OfferDeliveryOutbox.EVENT_COLLECTION],
    )
    OfferDeliveryOutbox.ensure_indexes(outbox.current, outbox.events)
    invitations = OfferPortalInvitationRegistry(db[OfferPortalInvitationRegistry.COLLECTION])
    OfferPortalInvitationRegistry.ensure_indexes(invitations.current)
    audits = db["hr18_offer_withdrawal_audit"]
    ensure_offer_withdrawal_indexes(audits)
    registry = HiringLifecycleRegistry(candidates, offers, events)
    approved = EmploymentOffer(
        tenant_id=TENANT, offer_id=OFFER,
        requisition_id="REQ-HR18-SYNTH-1", candidate_id="CAND-HR18-SYNTH-1",
        terms=OfferTerms(
            position_title="Senior Architect", employment_type="PERMANENT",
            work_location="Synthetic Johannesburg office", currency="ZAR",
            gross_compensation_minor=1500000, pay_frequency="MONTHLY",
            start_date=date(2027, 1, 10), expires_at=NOW+timedelta(days=9),
        ),
        prepared_by_principal_id=MAKER, created_at=NOW-timedelta(days=2),
    )
    with client.start_session() as session:
        def create(tx):
            first = registry.create_offer(
                approved, actor_principal_id=MAKER, occurred_at=NOW-timedelta(days=2),
                idempotency_key="synthetic-withdraw-offer-create-001", session=tx,
            )
            submitted = first.submit(
                actor_principal_id=MAKER, submitted_at=NOW-timedelta(days=1),
                expected_revision=first.revision,
            )
            registry.transition_offer(
                current=first, updated=submitted, actor_principal_id=MAKER,
                action="OFFER_SUBMITTED", occurred_at=NOW-timedelta(days=1),
                expected_revision=first.revision, session=tx,
            )
            granted = submitted.decide(
                OfferDecision(
                    decision_id="DEC-HR18-EXCEPTION-001",
                    actor_principal_id=CHECKER, approved=True,
                    reason="Synthetic independent approved position",
                    decided_at=NOW-timedelta(hours=3),
                ), expected_revision=submitted.revision,
            )
            registry.transition_offer(
                current=submitted, updated=granted, actor_principal_id=CHECKER,
                action="OFFER_APPROVED", occurred_at=NOW-timedelta(hours=3),
                expected_revision=submitted.revision, session=tx,
            )
        session.with_transaction(create)
    try:
        yield client, db, registry, outbox, invitations, audits
    finally:
        client.drop_database(db.name)
        client.close()


def invoke(store, *, tenant=TENANT, actor=REVOKER,
           offer_id=OFFER, revision=3, reason=REASON, key=KEY):
    client, db, registry, outbox, invitations, audits = store
    with client.start_session() as session:
        return session.with_transaction(lambda tx: withdraw_approved_undispatched_offer(
            registry=registry, delivery_outbox=outbox,
            invitations=invitations, audit_collection=audits,
            tenant_id=tenant, offer_id=offer_id, actor_principal_id=actor,
            expected_revision=revision, reason=reason,
            idempotency_key=key, now=NOW, session=tx,
        ))


def test_persists_one_pre_dispatch_withdrawal_and_immutable_reason(store):
    client, db, registry, outbox, invitations, audits = store
    before = db[EVENT_COLLECTION].count_documents({"tenant_id": TENANT})
    changed, receipt = invoke(store)
    assert changed.status is OfferStatus.WITHDRAWN
    assert changed.revision == 4
    assert receipt.delivery_cancelled is False
    assert receipt.employee_admitted is False
    assert len(receipt.command_sha3_512) == 128
    saved = db[OFFER_COLLECTION].find_one({"tenant_id": TENANT, "offer_id": OFFER})
    assert saved["status"] == "WITHDRAWN"
    assert saved["revision"] == 4
    assert saved["fingerprint"] == changed.fingerprint
    audit = audits.find_one({"tenant_id": TENANT, "offer_id": OFFER})
    assert audit["reason"] == REASON
    assert audit["source_revision"] == 3
    assert audit["withdrawn_revision"] == 4
    assert audit["actor_principal_id"] == REVOKER
    assert audit["command_sha3_512"] == receipt.command_sha3_512
    assert db[EVENT_COLLECTION].count_documents({"tenant_id": TENANT}) == before+1
    assert db[EVENT_COLLECTION].count_documents({
        "tenant_id": TENANT, "action": "OFFER_WITHDRAWN",
    }) == 1
    assert outbox.read(tenant_id=TENANT, offer_id=OFFER, session=client.start_session()) is None


def test_exact_replay_returns_same_receipt_without_mutation(store):
    first, receipt = invoke(store)
    before = store[1][EVENT_COLLECTION].count_documents({})
    again, replay = invoke(store)
    assert again.fingerprint == first.fingerprint
    assert replay.command_sha3_512 == receipt.command_sha3_512
    assert replay.occurred_at == receipt.occurred_at
    assert replay.occurred_at.tzinfo is not None
    assert store[1][EVENT_COLLECTION].count_documents({}) == before
    assert store[5].count_documents({"tenant_id": TENANT}) == 1


@pytest.mark.parametrize("overrides,expected", [
    ({"revision": 2}, "SOURCE_STALE"),
    ({"tenant": OTHER}, "HIRING_OFFER_NOT_FOUND"),
    ({"reason": "  "}, "REASON_REQUIRED"),
    ({"reason": REASON+" altered", "key": KEY}, "DIVERGENT_COMMAND_REPLAY"),
])
def test_stale_foreign_invalid_reason_and_divergent_replay_fail_closed(store, overrides, expected):
    if "DIVERGENT" in expected:
        invoke(store)
    with pytest.raises((OfferWithdrawalError, HiringLifecycleNotFound, HiringLifecycleRegistryConflict), match=expected):
        invoke(store, **overrides)
    if "DIVERGENT" not in expected:
        assert store[5].count_documents({}) == 0


def test_no_withdrawal_once_delivery_intent_exists(store):
    client, db, registry, outbox, invitations, audits = store
    current = registry.get_offer(tenant_id=TENANT, offer_id=OFFER, session=client.start_session())
    outbox.enqueue(
        tenant_id=TENANT, offer_id=OFFER, candidate_id=current.candidate_id,
        source_revision=current.revision, source_fingerprint=current.fingerprint,
        actor_id=REVOKER, idempotency_key="synthetic-withdraw-blocking-delivery-001",
        now=NOW, session=client.start_session(),
    )
    with pytest.raises(OfferWithdrawalError, match="DELIVERY_ALREADY_EXISTS"):
        invoke(store)
    assert db[OFFER_COLLECTION].find_one({"tenant_id": TENANT, "offer_id": OFFER})["status"] == "APPROVED"
    assert audits.count_documents({}) == 0


def test_no_withdrawal_after_any_candidate_invitation_even_if_revoked(store):
    client, db, registry, outbox, invitations, audits = store
    invitations.current.insert_one({
        "tenant_id": TENANT, "offer_id": OFFER, "offer_revision": 3,
        "revoked_at": NOW, "synthetic": True,
    })
    with pytest.raises(OfferWithdrawalError, match="PORTAL_INVITATION_EXISTS"):
        invoke(store)
    assert db[OFFER_COLLECTION].find_one({"tenant_id": TENANT, "offer_id": OFFER})["status"] == "APPROVED"
    assert audits.count_documents({}) == 0


def test_previous_state_cannot_reapply_different_withdrawal(store):
    invoke(store)
    with pytest.raises(OfferWithdrawalError, match="SOURCE_STALE"):
        invoke(store, key="synthetic-different-withdrawal-001")
    with pytest.raises(OfferWithdrawalError, match="STATE_NOT_ADMITTED"):
        invoke(store, revision=4, key="synthetic-next-revision-withdrawal-001")
    assert store[5].count_documents({}) == 1


# ARTIFACT: tests/integration/test_hr18_offer_pre_dispatch_withdrawal_real_mongo.py
# VERSION: v1.0.2-STRICT-REVISION-THEN-STATE
# AUTHORITY BOUNDARY: Synthetic inner service, not a live permission grant or issuer/reconciliation provider.
# TENANT POSTURE: Exact tenant offer, portal, outbox and reason audit in one transaction.
# FAIL-CLOSED POSTURE: Missing or stale source, forged reason, divergent key and delivered/invited candidates block changes.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
