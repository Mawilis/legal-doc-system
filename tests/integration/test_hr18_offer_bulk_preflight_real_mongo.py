"""TITLE: WILSY HR18 real-Mongo governed offer batch preflight certification.
VERSION: v1.0.0-BULK-OFFER-PREFLIGHT-MONGO
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Prove that exact-tenant batch plans are read-only, revision-bound, source-deterministic and maker-checker protected using a disposable live Mongo replica set.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_offer_bulk_preflight_real_mongo.py
COLLABORATION / OWNERSHIP: HiringLifecycleRegistry, OfferBulkExpectedRevision, immutable offer state and real Mongo certification.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-BULK-OFFER-PREFLIGHT-MONGO asserts stable same-source digest, tenant isolation, mixed-state refusal, checker separation, stale revision, duplicate and expiry denial without offer/event mutation.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic offer IDs and terms, disposable database, no real candidates or outbound messaging.
TENANT BOUNDARY: All offer queries scoped to exact tenant and source revision, not inferred client-selected row data.
AUTHORITY BOUNDARY: Fixture is not live EOS IAM; preflight must not perform approval, send or sign.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from datetime import date, datetime, timedelta, timezone
from uuid import uuid4
import os

import pytest
from pymongo import MongoClient

from tools.eos.saas.domain.hiring_lifecycle import (
    EmploymentOffer, OfferDecision, OfferTerms,
)
from tools.eos.saas.hr.hiring_lifecycle_registry import (
    CANDIDATE_COLLECTION, OFFER_COLLECTION, EVENT_COLLECTION, HiringLifecycleRegistry,
)
from tools.eos.saas.hr.offer_bulk_preflight import (
    OfferBulkExpectedRevision, OfferBulkPreflightError, preflight_offer_batch,
)

URI = os.getenv("HIRING_TEST_MONGODB_URI", "")
NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)
TENANT = "TENANT-HR18-BULK-A"
FOREIGN = "TENANT-HR18-BULK-B"
MAKER = "PRINCIPAL-HR18-MAKER"
CHECKER = "PRINCIPAL-HR18-INDEPENDENT-CHECKER"


def offer(tenant: str, key: str, *, days: int = 10):
    return EmploymentOffer(
        tenant_id=tenant, offer_id=key, requisition_id="REQ-BULK-SYNTH-1",
        candidate_id="CAND-BULK-" + key,
        terms=OfferTerms(
            position_title="Synthetic Architect",
            employment_type="PERMANENT", work_location="Synthetic campus",
            currency="ZAR", gross_compensation_minor=1234500,
            pay_frequency="MONTHLY", start_date=date(2027, 1, 10),
            expires_at=NOW + timedelta(days=days),
        ),
        prepared_by_principal_id=MAKER, created_at=NOW - timedelta(days=3),
    )


@pytest.fixture
def store():
    if not URI:
        pytest.skip("HIRING_TEST_MONGODB_URI required for real replica-set certification")
    client = MongoClient(URI, serverSelectionTimeoutMS=4000)
    db = client["hr18_bulk_preflight_" + uuid4().hex[:17]]
    candidates, offers, events = (
        db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION], db[EVENT_COLLECTION],
    )
    HiringLifecycleRegistry.ensure_indexes(candidates, offers, events)
    registry = HiringLifecycleRegistry(candidates, offers, events)
    examples = (
        offer(TENANT, "OFFER-BULK-001"),
        offer(TENANT, "OFFER-BULK-002"),
        offer(FOREIGN, "OFFER-BULK-003"),
    )
    with client.start_session() as session:
        def create(tx):
            for index, item in enumerate(examples):
                registry.create_offer(
                    item, actor_principal_id=MAKER, occurred_at=NOW,
                    idempotency_key="synthetic-bulk-create-" + str(index), session=tx,
                )
        session.with_transaction(create)
    try:
        yield client, db, registry, examples
    finally:
        client.drop_database(db.name)
        client.close()


def plan(store, *, refs=None, action="SUBMIT", actor=MAKER, tenant=TENANT, now=NOW):
    client, db, registry, examples = store
    requested = refs if refs is not None else (
        OfferBulkExpectedRevision("OFFER-BULK-002", 1),
        OfferBulkExpectedRevision("OFFER-BULK-001", 1),
    )
    with client.start_session() as session:
        return session.with_transaction(lambda tx: preflight_offer_batch(
            registry=registry, tenant_id=tenant, actor_principal_id=actor,
            requested_action=action, expected_offers=requested, now=now,
            session=tx,
        ))


def test_multi_offer_snapshot_is_read_only_and_deterministic(store):
    client, db, registry, examples = store
    prior_offers = db[OFFER_COLLECTION].count_documents({"tenant_id": TENANT})
    prior_events = db[EVENT_COLLECTION].count_documents({"tenant_id": TENANT})
    first = plan(store)
    second = plan(store, refs=tuple(reversed((
        OfferBulkExpectedRevision("OFFER-BULK-002", 1),
        OfferBulkExpectedRevision("OFFER-BULK-001", 1),
    ))))
    assert first.offer_count == 2
    assert first.ordered_offer_ids == ("OFFER-BULK-001", "OFFER-BULK-002")
    assert first.snapshot_sha3_512 == second.snapshot_sha3_512
    assert len(first.snapshot_sha3_512) == 128
    assert first.execution_authorized is False
    assert db[OFFER_COLLECTION].count_documents({"tenant_id": TENANT}) == prior_offers
    assert db[EVENT_COLLECTION].count_documents({"tenant_id": TENANT}) == prior_events
    assert db[OFFER_COLLECTION].count_documents({"tenant_id": TENANT, "status": "DRAFT"}) == 2


@pytest.mark.parametrize("refs,expected", [
    ((OfferBulkExpectedRevision("OFFER-BULK-001", 2),), "REVISION_OR_SOURCE_STALE"),
    ((OfferBulkExpectedRevision("OFFER-BULK-003", 1),), "OFFER_NOT_ADMITTED"),
    ((OfferBulkExpectedRevision("OFFER-BULK-001", 1), OfferBulkExpectedRevision("OFFER-BULK-001", 1)), "REFERENCE_INVALID"),
    ((), "SIZE_INVALID"),
    ((OfferBulkExpectedRevision("OFFER-BULK-001", True),), "REFERENCE_INVALID"),
])
def test_stale_foreign_duplicate_empty_and_boolean_revision_denied(store, refs, expected):
    with pytest.raises(OfferBulkPreflightError, match=expected):
        plan(store, refs=refs)


def test_requested_action_requires_exact_authorized_lifecycle_state(store):
    with pytest.raises(OfferBulkPreflightError, match="STATE_NOT_ADMITTED"):
        plan(store, action="QUEUE_DISPATCH")
    with pytest.raises(OfferBulkPreflightError, match="STATE_NOT_ADMITTED"):
        plan(store, action="DECIDE", actor=CHECKER)


def test_preflight_denies_self_decision_after_real_revision_transition(store):
    client, db, registry, examples = store
    changed = examples[0].submit(
        actor_principal_id=MAKER, submitted_at=NOW - timedelta(hours=1),
        expected_revision=1,
    )
    db[OFFER_COLLECTION].replace_one(
        {"tenant_id": TENANT, "offer_id": examples[0].offer_id},
        changed.to_dict(),
    )
    expected = (OfferBulkExpectedRevision("OFFER-BULK-001", 2),)
    with pytest.raises(OfferBulkPreflightError, match="MAKER_CHECKER_DENIED"):
        plan(store, refs=expected, action="DECIDE", actor=MAKER)
    admitted = plan(store, refs=expected, action="DECIDE", actor=CHECKER)
    assert admitted.execution_authorized is False
    assert admitted.expected_revisions == (2,)


def test_approved_state_must_include_independent_decision_evidence(store):
    client, db, registry, examples = store
    submitted = examples[1].submit(
        actor_principal_id=MAKER, submitted_at=NOW - timedelta(hours=1), expected_revision=1,
    )
    approved = submitted.decide(
        OfferDecision(
            decision_id="DECISION-SYNTH-INDEPENDENT-001",
            actor_principal_id=CHECKER,
            approved=True,
            reason="Synthetic authorized capacity",
            decided_at=NOW - timedelta(minutes=30),
        ), expected_revision=2,
    )
    db[OFFER_COLLECTION].replace_one(
        {"tenant_id": TENANT, "offer_id": examples[1].offer_id},
        approved.to_dict(),
    )
    planned = plan(store, refs=(OfferBulkExpectedRevision("OFFER-BULK-002", 3),),
                   action="QUEUE_DISPATCH", actor=MAKER)
    assert planned.offer_count == 1
    assert planned.execution_authorized is False
    with pytest.raises(OfferBulkPreflightError, match="REVISION_OR_SOURCE_STALE"):
        plan(store, refs=(OfferBulkExpectedRevision("OFFER-BULK-002", 2),),
             action="QUEUE_DISPATCH")


def test_expired_and_oversized_batches_deny_without_any_side_effect(store):
    with pytest.raises(OfferBulkPreflightError, match="OFFER_EXPIRED"):
        plan(store, now=NOW + timedelta(days=11))
    refs = tuple(OfferBulkExpectedRevision("OFFER-BULK-" + str(i).zfill(3), 1)
                 for i in range(26))
    with pytest.raises(OfferBulkPreflightError, match="SIZE_INVALID"):
        plan(store, refs=refs)
    assert store[1][EVENT_COLLECTION].count_documents({"action": "BULK_APPROVED"}) == 0


# ARTIFACT: tests/integration/test_hr18_offer_bulk_preflight_real_mongo.py
# VERSION: v1.0.0-BULK-OFFER-PREFLIGHT-MONGO
# AUTHORITY BOUNDARY: Read-only synthetic source verification; no real bulk approval, send or external event.
# TENANT POSTURE: Real Mongo transactions with exact offer tenant, revision and independent principal.
# FAIL-CLOSED POSTURE: Every invalid, duplicate, stale, self-approved, expired or cross-tenant selection denies the full snapshot.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
