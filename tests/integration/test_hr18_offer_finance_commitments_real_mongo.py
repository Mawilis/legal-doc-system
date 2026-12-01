"""TITLE: WILSY HR18 real-Mongo employer-cost and FTE reservation tests.
VERSION: v1.4.0-HR18-CONCURRENT-FTE-RESERVATION-CERT
AUTHORITY: WILSY OS Core Governance.
EPITOME: Contract-test source-bounded Finance decisions, salary bands, capacity
         CAS, tenant isolation, terminal release and same-session event evidence.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_offer_finance_commitments_real_mongo.py
COLLABORATION / OWNERSHIP: HR18 offer funding source registry and Mongo replica-set CI.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.4.0-HR18-CONCURRENT-FTE-RESERVATION-CERT verifies simultaneously submitted real Mongo reservations cannot double-spend one funded FTE.
HISTORICAL CHANGELOG: v1.3.0-HR18-CURRENT-DELEGATION-CERT seeds independent Finance delegation and rejects revoked authority on both reservation and dispatch.
HISTORICAL CHANGELOG: v1.2.0-HR18-DISPATCH-REVOCATION-GATE-CERT validates missing and revoked funding during dispatch and rejects allocation FTE beyond approved headcount.
HISTORICAL CHANGELOG: v1.1.0-HR18-HEADCOUNT-CAPACITY-SOURCE-CERT seeds immutable approved headcount authority and checks budget/FTE ceiling against it.
HISTORICAL CHANGELOG: v1.0.0-HR18-FINANCE-REAL-MONGO-CERT introduces fail-closed unit cost
           and transaction-backed monetary/FTE capacity tests.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Random test database, synthetic principals and sums.
TENANT BOUNDARY: Exact-tenant absence and mismatched authority fail closed.
AUTHORITY BOUNDARY: Fixtures provide explicit Finance decisions as test inputs,
                    never evidence of production authorization.
FINANCIAL AUTHORITY BOUNDARY: No payroll, bank payments or settlement claims.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import os
from types import SimpleNamespace
from uuid import uuid4

from pymongo import MongoClient
import pytest

from tools.eos.saas.domain.headcount_requisition import (
    HeadcountRequisition, HeadcountApproval, RequisitionDecision, RequisitionStatus,
)
from tools.eos.saas.hr.headcount_requisition_registry import COLLECTION as HEADCOUNT_COLLECTION
from tools.eos.saas.hr.offer_finance_commitments import (
    ALLOCATIONS, FINANCE_DECISIONS, OFFERS, EVENTS, RESERVATIONS, DELEGATIONS,
    OfferFinanceCommitmentRegistry, OfferFundingConflict, annual_employer_cost,
)

TENANT = "synthetic-employer-A"
OTHER = "synthetic-employer-B"
NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)
COST = 12_000_000 + 120_000 + 120_000 + 5_000 + 1_200_000


def _offer(*, offer_id="OFFER-A", currency="ZAR", maker="maker-A"):
    """Return only the canonical fields the funding boundary consumes."""
    return SimpleNamespace(
        tenant_id=TENANT, offer_id=offer_id, requisition_id="REQ-A",
        revision=2, prepared_by_principal_id=maker,
        status=SimpleNamespace(value="SUBMITTED"),
        terms=SimpleNamespace(
            pay_frequency="MONTHLY", gross_compensation_minor=1_000_000,
            currency=currency,
        ),
    )


def _seed(db, *, currency="ZAR", fte=1, budget=COST, include_decision=True,
          policy_version="P1", maker="maker-A"):
    """Seed synthetic independently sourced approved allocation and decision."""
    policy = {
        "base_annual_min_minor": 10_000_000,
        "base_annual_max_minor": 15_000_000,
        "annual_allowances_minor": 120_000,
        "annual_benefits_minor": 120_000,
        "one_time_hiring_minor": 5_000,
        "employer_contributions_bps": 1000,
    }
    requisition = HeadcountRequisition(
        tenant_id=TENANT, requisition_id="REQ-A",
        department_id="DEPT-A", position_title="Senior Architect",
        employment_type="FULL_TIME", work_location="Johannesburg",
        headcount=1, business_justification="Approved synthetic capacity for hiring",
        requested_by_principal_id="headcount-maker",
        status=RequisitionStatus.APPROVED,
        submitted_by_principal_id="headcount-maker",
        submitted_at=NOW - timedelta(days=10),
        approval=HeadcountApproval(
            decision_id="HEADCOUNT-APPROVAL-A",
            actor_principal_id="headcount-checker",
            decision=RequisitionDecision.APPROVE,
            reason="Approved synthetic headcount for isolated Finance tests",
            decided_at=NOW - timedelta(days=9),
        ),
    )
    db[HEADCOUNT_COLLECTION].insert_one(requisition.to_dict())
    db[ALLOCATIONS].insert_one({
        "tenant_id": TENANT, "allocation_id": "ALLOC-A",
        "requisition_id": "REQ-A", "status": "APPROVED",
        "currency": currency, "valid_until": NOW + timedelta(days=50),
        "policy_version": policy_version, "compensation_policy": policy,
        "approved_by_principal_id": "budget-controller",
        "budget_authority_reference": "finance-evidence-A",
        "approved_budget_minor": budget, "authorized_fte": 1,
        "available_minor": budget, "available_fte": fte, "revision": 1,
    })
    db[DELEGATIONS].insert_one({
        "tenant_id": TENANT, "delegation_id": "finance-delegation-A",
        "controller_principal_id": "finance-controller", "currency": currency,
        "status": "ACTIVE", "valid_until": NOW + timedelta(days=40),
        "delegated_limit_minor": COST, "issuer_principal_id": "budget-owner",
    })
    if include_decision:
        db[FINANCE_DECISIONS].insert_one({
            "tenant_id": TENANT, "offer_id": "OFFER-A", "offer_revision": 2,
            "status": "APPROVED", "allocation_id": "ALLOC-A",
            "currency": currency, "policy_version": policy_version,
            "valid_until": NOW + timedelta(days=30),
            "approver_principal_id": "finance-controller",
            "delegation_reference": "finance-delegation-A",
            "delegated_limit_minor": COST,
            "authorized_total_minor": COST,
            "approval_id": "FIN-A",
        })
    return policy


@pytest.fixture
def harness():
    """Use disposable majority-transaction Mongo with no fake green fallback."""
    uri = os.environ.get("HIRING_TEST_MONGODB_URI", "mongodb://127.0.0.1:27017/?replicaSet=rs0")
    client = MongoClient(uri, serverSelectionTimeoutMS=4500)
    client.admin.command("ping")
    name = "hr18_finance_" + uuid4().hex
    db = client[name]
    registry = OfferFinanceCommitmentRegistry(db)
    registry.ensure_indexes()
    try:
        yield client, db, registry
    finally:
        client.drop_database(name)
        client.close()


def _reserve(client, registry, offer=None, *, tenant=TENANT, checker="checker-B"):
    """Replay a whole Mongo transaction, as required for write conflict safety."""
    with client.start_session() as session:
        return session.with_transaction(lambda tx: registry.reserve(
            tenant_id=tenant, offer=offer or _offer(),
            checker_principal_id=checker, occurred_at=NOW, session=tx,
        ))


def test_employer_cost_uses_approved_policy_and_minor_units():
    """Annual employer cost includes all four mandated policy contributions."""
    terms = _offer().terms
    policy = {
        "base_annual_min_minor": 10_000_000,
        "base_annual_max_minor": 15_000_000,
        "annual_allowances_minor": 120_000,
        "annual_benefits_minor": 120_000,
        "one_time_hiring_minor": 5_000,
        "employer_contributions_bps": 1000,
    }
    assert annual_employer_cost(terms, policy) == (12_000_000, COST)
    with pytest.raises(OfferFundingConflict):
        annual_employer_cost(terms, {**policy, "annual_benefits_minor": None})


def test_reservation_decrements_budget_and_fte_in_one_real_transaction(harness):
    """A verified Finance decision reserves exact cost and one FTE once."""
    client, db, registry = harness
    _seed(db)
    saved = _reserve(client, registry)
    assert saved["reserved_total_minor"] == COST and saved["reserved_fte"] == 1
    allocation = db[ALLOCATIONS].find_one({"tenant_id": TENANT})
    assert allocation["available_minor"] == 0 and allocation["available_fte"] == 0
    assert db[EVENTS].count_documents({"tenant_id": TENANT, "action": "RESERVED"}) == 1
    assert _reserve(client, registry)["offer_id"] == "OFFER-A"
    assert db[EVENTS].count_documents({"tenant_id": TENANT}) == 1


def test_absent_finance_decision_denied_without_reserving(harness):
    """A headcount authorization alone cannot fund salary commitments."""
    client, db, registry = harness
    _seed(db, include_decision=False)
    with pytest.raises(OfferFundingConflict, match="OFFER_FINANCE_INDEPENDENT_APPROVAL_REQUIRED"):
        _reserve(client, registry)
    assert db[RESERVATIONS].count_documents({}) == 0
    assert db[ALLOCATIONS].find_one({"tenant_id": TENANT})["available_minor"] == COST


@pytest.mark.parametrize("change", [
    {"currency": "USD"}, {"fte": 0}, {"budget": COST - 1},
])
def test_mismatched_currency_or_exhausted_capacity_denies(harness, change):
    """An approved requisition never permits unbudgeted currency or FTE."""
    client, db, registry = harness
    _seed(db, **change)
    with pytest.raises(OfferFundingConflict):
        _reserve(client, registry)
    assert db[RESERVATIONS].count_documents({}) == 0


def test_maker_finance_and_checker_are_distinct(harness):
    """The HR maker cannot impersonate an independent hiring checker."""
    client, db, registry = harness
    _seed(db)
    with pytest.raises(OfferFundingConflict, match="OFFER_FINANCE_MAKER_CHECKER_VIOLATION"):
        _reserve(client, registry, checker="maker-A")
    assert db[EVENTS].count_documents({}) == 0


def test_wrong_tenant_or_policy_conflict_does_not_reserve(harness):
    """Approvals cannot transfer funding between tenants or policy revisions."""
    client, db, registry = harness
    _seed(db)
    with pytest.raises(OfferFundingConflict):
        _reserve(client, registry, tenant=OTHER)
    db[FINANCE_DECISIONS].update_one({"tenant_id": TENANT}, {"$set": {"policy_version": "stale-P0"}})
    with pytest.raises(OfferFundingConflict, match="OFFER_FINANCE_POLICY_VERSION_MISMATCH"):
        _reserve(client, registry)
    assert db[RESERVATIONS].count_documents({}) == 0


def test_terminal_offer_releases_funds_and_fte_once(harness):
    """No release until source status becomes terminal; duplicate is safe."""
    client, db, registry = harness
    _seed(db)
    _reserve(client, registry)
    db[OFFERS].insert_one({"tenant_id": TENANT, "offer_id": "OFFER-A", "status": "APPROVED"})
    with client.start_session() as session:
        with pytest.raises(OfferFundingConflict, match="OFFER_FINANCE_TERMINAL_SOURCE_REQUIRED"):
            session.with_transaction(lambda tx: registry.release(
                tenant_id=TENANT, offer_id="OFFER-A", session=tx, occurred_at=NOW,
            ))
    db[OFFERS].update_one({"tenant_id": TENANT}, {"$set": {"status": "DECLINED"}})
    for _ in range(2):
        with client.start_session() as session:
            result = session.with_transaction(lambda tx: registry.release(
                tenant_id=TENANT, offer_id="OFFER-A", session=tx, occurred_at=NOW,
            ))
        assert result["status"] == "RELEASED"
    current = db[ALLOCATIONS].find_one({"tenant_id": TENANT})
    assert current["available_minor"] == COST and current["available_fte"] == 1
    assert db[EVENTS].count_documents({"tenant_id": TENANT}) == 2


def test_second_offer_cannot_take_consumed_allocation(harness):
    """A second offer may not spend budget/FTE already committed by another."""
    client, db, registry = harness
    _seed(db)
    _reserve(client, registry)
    db[FINANCE_DECISIONS].insert_one({
        "tenant_id": TENANT, "offer_id": "OFFER-B", "offer_revision": 2,
        "status": "APPROVED", "allocation_id": "ALLOC-A", "currency": "ZAR",
        "policy_version": "P1", "valid_until": NOW + timedelta(days=30),
        "approver_principal_id": "finance-controller",
        "delegation_reference": "finance-delegation-A", "delegated_limit_minor": COST,
        "authorized_total_minor": COST, "approval_id": "FIN-B",
    })
    with pytest.raises(OfferFundingConflict, match="OFFER_FINANCE_CAPACITY_EXHAUSTED"):
        _reserve(client, registry, offer=_offer(offer_id="OFFER-B"))
    assert db[RESERVATIONS].count_documents({"tenant_id": TENANT}) == 1


def test_approved_offer_dispatch_requires_active_unrevoked_finance_reservation(harness):
    """Approved status alone is insufficient for employer document dispatch."""
    client, db, registry = harness
    _seed(db)
    approved = _offer()
    approved.status.value = "APPROVED"
    approved.revision = 3
    with client.start_session() as session:
        with pytest.raises(OfferFundingConflict, match="OFFER_FINANCE_ACTIVE_RESERVATION_REQUIRED"):
            session.with_transaction(lambda tx: registry.require_active(
                tenant_id=TENANT, offer=approved, session=tx, occurred_at=NOW,
            ))
    _reserve(client, registry)
    with client.start_session() as session:
        result = session.with_transaction(lambda tx: registry.require_active(
            tenant_id=TENANT, offer=approved, session=tx, occurred_at=NOW,
        ))
    assert result["status"] == "RESERVED"
    db[FINANCE_DECISIONS].update_one({"tenant_id": TENANT}, {"$set": {"status": "REVOKED"}})
    with client.start_session() as session:
        with pytest.raises(OfferFundingConflict, match="OFFER_FINANCE_APPROVAL_REVOKED"):
            session.with_transaction(lambda tx: registry.require_active(
                tenant_id=TENANT, offer=approved, session=tx, occurred_at=NOW,
            ))


def test_allocation_must_not_exceed_source_authorized_headcount(harness):
    """Finance cannot invent two FTE where immutable requisition permits one."""
    client, db, registry = harness
    _seed(db)
    db[ALLOCATIONS].update_one({"tenant_id": TENANT}, {"$set": {
        "authorized_fte": 2, "available_fte": 2,
    }})
    with pytest.raises(OfferFundingConflict, match="OFFER_FINANCE_ALLOCATION_HEADCOUNT_MISMATCH"):
        _reserve(client, registry)
    assert db[RESERVATIONS].count_documents({}) == 0


def test_revoked_finance_delegation_denies_reservation_and_dispatch(harness):
    """A revoked Finance controller cannot commit or dispatch employment costs."""
    client, db, registry = harness
    _seed(db)
    db[DELEGATIONS].update_one({"tenant_id": TENANT}, {"$set": {"status": "REVOKED"}})
    with pytest.raises(OfferFundingConflict, match="OFFER_FINANCE_DELEGATION_REVOKED_OR_EXPIRED"):
        _reserve(client, registry)
    assert db[RESERVATIONS].count_documents({"tenant_id": TENANT}) == 0
    db[DELEGATIONS].update_one({"tenant_id": TENANT}, {"$set": {"status": "ACTIVE"}})
    _reserve(client, registry)
    db[DELEGATIONS].update_one({"tenant_id": TENANT}, {"$set": {"status": "REVOKED"}})
    approved = _offer()
    approved.status.value = "APPROVED"
    approved.revision = 3
    with client.start_session() as session:
        with pytest.raises(OfferFundingConflict, match="OFFER_FINANCE_DELEGATION_REVOKED_OR_EXPIRED"):
            session.with_transaction(lambda tx: registry.require_active(
                tenant_id=TENANT, offer=approved, session=tx, occurred_at=NOW,
            ))


def test_concurrent_offers_cannot_double_reserve_same_fte_and_funding(harness):
    """Two actual concurrent Mongo transactions cannot spend one funded seat."""
    client, db, registry = harness
    _seed(db)
    db[FINANCE_DECISIONS].insert_one({
        "tenant_id": TENANT, "offer_id": "OFFER-B", "offer_revision": 2,
        "status": "APPROVED", "allocation_id": "ALLOC-A", "currency": "ZAR",
        "policy_version": "P1", "valid_until": NOW + timedelta(days=30),
        "approver_principal_id": "finance-controller",
        "delegation_reference": "finance-delegation-A", "delegated_limit_minor": COST,
        "authorized_total_minor": COST, "approval_id": "FIN-B",
    })
    barrier = Barrier(2)

    def attempt(offer_id):
        barrier.wait(timeout=10)
        try:
            row = _reserve(client, registry, offer=_offer(offer_id=offer_id))
            return row["offer_id"]
        except OfferFundingConflict:
            return "DENIED"

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [
            pool.submit(attempt, "OFFER-A"),
            pool.submit(attempt, "OFFER-B"),
        ]
        outcomes = [future.result(timeout=30) for future in futures]
    assert outcomes.count("DENIED") == 1
    assert sum(offer_id in outcomes for offer_id in ("OFFER-A", "OFFER-B")) == 1
    assert db[RESERVATIONS].count_documents({"tenant_id": TENANT, "status": "RESERVED"}) == 1
    current = db[ALLOCATIONS].find_one({"tenant_id": TENANT})
    assert current["available_fte"] == 0
    assert current["available_minor"] == 0


# ARTIFACT: tests/integration/test_hr18_offer_finance_commitments_real_mongo.py
# VERSION: v1.4.0-HR18-CONCURRENT-FTE-RESERVATION-CERT
# AUTHORITY BOUNDARY: No test-created policy represents live Finance authority.
# TENANT POSTURE: Exact scoped source and event assertions use disposable data.
# FAIL-CLOSED POSTURE: Missing Finance source, capacity and terminal state deny.
# FINANCIAL EXECUTION AUTHORITY: No money movement or settlement.
# END OF WILSY OS SOVEREIGN ARTIFACT
