"""TITLE: WILSY HR18 authenticated Finance commands real-Mongo integration.
VERSION: v1.2.1-HR18-READBACK-FIXTURE-IDENTITY
AUTHORITY: WILSY OS Core Governance.
EPITOME: Verify Owner-originated budget preparation, independent delegated
         Finance decisions, source-derived workqueue, reservation and denial.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_offer_finance_authority_real_mongo.py
COLLABORATION / OWNERSHIP: Offer Finance router and independent commitment registry.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.2.1-HR18-READBACK-FIXTURE-IDENTITY fixes source-created budget identifier readback in the independent Finance fixture.
HISTORICAL CHANGELOG: v1.2.0-HR18-AUTHORITATIVE-DECISION-READBACK-CERT verifies exact persisted tenant budget and offer decision actor, status and revision after Mongo transaction.
HISTORICAL CHANGELOG: v1.1.0-HR18-UNFUNDED-FINANCE-DENIAL-TEST proves independent rejection requires no fictional employer budget or salary commitment.
HISTORICAL CHANGELOG: v1.0.0-HR18-FINANCE-COMMAND-SOURCE-TEST adds transaction-backed
           synthetic command-lifecycle and exact-principal negative tests.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic identifiers only; no real bank, candidate PII or identity.
TENANT BOUNDARY: Source-coupled exact tenant matching; wrong tenant denies.
AUTHORITY BOUNDARY: HTTP IAM is separately enforced by EOS dependencies;
                    test-injected context cannot prove live principal authorization.
FINANCIAL AUTHORITY BOUNDARY: Reservation only, no payroll or payment.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import os
from types import SimpleNamespace
from uuid import uuid4

from fastapi import HTTPException
from pymongo import MongoClient
import pytest

import tools.eos.api.offer_finance_router as finance
from tools.eos.saas.domain.headcount_requisition import (
    HeadcountRequisition, HeadcountApproval, RequisitionDecision, RequisitionStatus,
)
from tools.eos.saas.domain.hiring_lifecycle import EmploymentOffer, OfferTerms, OfferStatus
from tools.eos.saas.hr.headcount_requisition_registry import COLLECTION as HEADCOUNT_COLLECTION
from tools.eos.saas.hr.hiring_lifecycle_registry import OFFER_COLLECTION
from tools.eos.saas.hr.offer_finance_commitments import (
    ALLOCATIONS, FINANCE_DECISIONS, DELEGATIONS, OfferFinanceCommitmentRegistry,
)

TENANT = "synthetic-authority-tenant"
COST = 13_445_000
NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)


def _context(role: str, principal: str, tenant: str = TENANT):
    """Return a test-only simulated EOS authorization outcome."""
    return SimpleNamespace(
        tenant_id=tenant, identity=SimpleNamespace(identity_id=principal),
        decision=SimpleNamespace(business_role=role),
    )


@pytest.fixture
def harness(monkeypatch):
    """Provide a live disposable replica-set database without skipping failures."""
    uri = os.environ.get("HIRING_TEST_MONGODB_URI", "mongodb://127.0.0.1:27017/?replicaSet=rs0")
    client = MongoClient(uri, serverSelectionTimeoutMS=4500)
    client.admin.command("ping")
    name = "hr18_finance_authority_" + uuid4().hex
    db = client[name]
    monkeypatch.setattr(finance, "get_client", lambda: client)
    monkeypatch.setattr(finance, "get_database", lambda: db)
    monkeypatch.setattr(finance, "_now", lambda: NOW)
    req = HeadcountRequisition(
        tenant_id=TENANT, requisition_id="REQ-ONE",
        department_id="DEPT-ONE", position_title="Senior Architect",
        employment_type="FULL_TIME", work_location="Johannesburg",
        headcount=1, business_justification="Approved synthetic funded vacancy",
        requested_by_principal_id="headcount-maker",
        status=RequisitionStatus.APPROVED,
        submitted_by_principal_id="headcount-maker",
        submitted_at=NOW - timedelta(days=4),
        approval=HeadcountApproval(
            decision_id="HC-APPROVED", actor_principal_id="headcount-checker",
            decision=RequisitionDecision.APPROVE,
            reason="Approved isolated synthetic position authority",
            decided_at=NOW - timedelta(days=3),
        ),
    )
    db[HEADCOUNT_COLLECTION].insert_one(req.to_dict())
    offer = EmploymentOffer(
        tenant_id=TENANT, offer_id="OFFER-ONE", requisition_id="REQ-ONE",
        candidate_id="CAN-ONE",
        terms=OfferTerms(
            position_title="Senior Architect", employment_type="FULL_TIME",
            work_location="Johannesburg", currency="ZAR",
            gross_compensation_minor=1_000_000, pay_frequency="MONTHLY",
            start_date=date(2027, 1, 15), expires_at=NOW + timedelta(days=12),
        ),
        prepared_by_principal_id="hr-maker",
        created_at=NOW - timedelta(days=1),
    )
    submitted = offer.submit(actor_principal_id="hr-maker", submitted_at=NOW, expected_revision=1)
    db[OFFER_COLLECTION].insert_one(submitted.to_dict())
    try:
        yield client, db, submitted
    finally:
        client.drop_database(name)
        client.close()


def _prepare_budget(harness):
    """Owner creates a budget and independently delegates Finance control."""
    _, db, offer = harness
    owner = _context("tenant_owner", "owner-principal")
    controller = _context("tenant_offer_finance_controller", "finance-controller")
    finance.issue_finance_delegation(finance.FinanceDelegationCreate(
        controller_principal_id="finance-controller", currency="ZAR",
        delegated_limit_minor=COST * 2,
        valid_until=NOW + timedelta(days=45),
        evidence_reference="authority://governed-resolution-1",
        reason="Approved separately issued Finance decision authority for synthetic hiring",
    ), "finance-delegation-key-123456", owner)
    budget = finance.prepare_offer_budget(finance.BudgetDraftCreate(
        requisition_id="REQ-ONE", currency="ZAR",
        approved_budget_minor=COST * 2, valid_until=NOW + timedelta(days=35),
        source_reference="budget://verified-budget-source-1",
        base_annual_min_minor=10_000_000, base_annual_max_minor=15_000_000,
        annual_allowances_minor=120_000, annual_benefits_minor=120_000,
        one_time_hiring_minor=5_000, employer_contributions_bps=1000,
    ), "finance-budget-key-123456789", owner)
    assert budget["status"] == "DRAFT"
    approved = finance.authorize_offer_budget(
        budget["allocation_id"],
        finance.BudgetAuthorization(expected_revision=1, approved=True,
                                    reason="Independent Finance synthetic budget review accepted"),
        controller,
    )
    assert approved["status"] == "APPROVED"
    budget_readback = finance.read_offer_budget_decision(budget["allocation_id"], controller)
    assert budget_readback["status"] == "APPROVED"
    assert budget_readback["revision"] == 2
    assert budget_readback["decision_by_principal_id"] == "finance-controller"
    assert budget_readback["source"] == "EOS_OFFER_FINANCE_APPROVED_ALLOCATION"
    return owner, controller, budget["allocation_id"], offer


def test_budget_and_offer_independent_finance_lifecycle(harness):
    """Finance allocation and offer remain distinct authorizations."""
    client, db, _ = harness
    owner, controller, aid, offer = _prepare_budget(harness)
    queue = finance.finance_work_queue(50, 0, controller)
    assert any(row["kind"] == "HR_FINANCE_OFFER_REVIEW" for row in queue["items"])
    assert queue["source"] == "EOS_OFFER_FINANCE_AUTHORITY"
    approved = finance.decide_offer_finance(
        offer.offer_id,
        finance.OfferFinanceReview(
            expected_offer_revision=offer.revision, allocation_id=aid,
            approved=True, reason="Independent compensation and budget authority verified",
        ),
        controller,
    )
    assert approved["finance_status"] == "APPROVED"
    persisted_decision = finance.read_offer_finance_decision(
        offer.offer_id, offer.revision, controller,
    )
    assert persisted_decision["status"] == "APPROVED"
    assert persisted_decision["offer_revision"] == offer.revision
    assert persisted_decision["approver_principal_id"] == "finance-controller"
    assert persisted_decision["source"] == "EOS_OFFER_FINANCE_INDEPENDENT_DECISION"
    assert approved["annual_employer_cost_minor"] == COST
    assert db[FINANCE_DECISIONS].count_documents({"tenant_id": TENANT}) == 1
    registry = OfferFinanceCommitmentRegistry(db)
    registry.ensure_indexes()
    with client.start_session() as session:
        commitment = session.with_transaction(lambda tx: registry.reserve(
            tenant_id=TENANT, offer=offer, checker_principal_id="hr-checker",
            session=tx, occurred_at=NOW,
        ))
    assert commitment["reserved_total_minor"] == COST
    assert commitment["reserved_fte"] == 1
    current = db[ALLOCATIONS].find_one({"tenant_id": TENANT})
    assert current["available_fte"] == 0 and current["available_minor"] == COST
    queue_after = finance.finance_work_queue(50, 0, controller)
    assert not any(item.get("offer_id") == offer.offer_id for item in queue_after["items"])


def test_no_finance_self_authorization_or_cross_tenant_budget(harness):
    """Separate capacity, principal and tenant are required for spending approval."""
    _, db, _ = harness
    owner, controller, aid, offer = _prepare_budget(harness)
    with pytest.raises(HTTPException) as error:
        finance.decide_offer_finance(
            offer.offer_id,
            finance.OfferFinanceReview(expected_offer_revision=offer.revision,
                                       allocation_id=aid, approved=True,
                                       reason="Forbidden self-made authorization request"),
            owner,
        )
    assert error.value.status_code == 403
    with pytest.raises(HTTPException) as error:
        finance.decide_offer_finance(
            offer.offer_id,
            finance.OfferFinanceReview(expected_offer_revision=offer.revision,
                                       allocation_id=aid, approved=True,
                                       reason="Denied tenant mismatch within finance source"),
            _context("tenant_offer_finance_controller", "finance-controller", "other-tenant"),
        )
    assert error.value.status_code == 404
    assert db[FINANCE_DECISIONS].count_documents({}) == 0
    db[DELEGATIONS].update_one({"tenant_id": TENANT}, {"$set": {"status": "REVOKED"}})
    with pytest.raises(HTTPException) as error:
        finance.decide_offer_finance(
            offer.offer_id,
            finance.OfferFinanceReview(expected_offer_revision=offer.revision,
                                       allocation_id=aid, approved=True,
                                       reason="Revoked Finance delegation cannot approve"),
            controller,
        )
    assert error.value.status_code == 403


def test_finance_can_reject_unfunded_offer_without_fabricating_allocation(harness):
    """An independent decision can reject even before any budget exists."""
    _, db, offer = harness
    owner = _context("tenant_owner", "owner-principal")
    controller = _context("tenant_offer_finance_controller", "finance-controller")
    finance.issue_finance_delegation(finance.FinanceDelegationCreate(
        controller_principal_id="finance-controller", currency="ZAR",
        delegated_limit_minor=COST * 2,
        valid_until=NOW + timedelta(days=35),
        evidence_reference="authority://governed-resolution-for-rejection",
        reason="Independent Finance rejection authority for a currently unfunded offer",
    ), "finance-reject-delegation-key-123456", owner)
    denied = finance.decide_offer_finance(
        offer.offer_id,
        finance.OfferFinanceReview(
            expected_offer_revision=offer.revision, allocation_id=None,
            approved=False,
            reason="Reject this selected application because no budget was ever approved",
        ),
        controller,
    )
    assert denied["finance_status"] == "REJECTED"
    assert denied["annual_employer_cost_minor"] is None
    recorded = db[FINANCE_DECISIONS].find_one({"tenant_id": TENANT})
    assert recorded["status"] == "REJECTED"
    assert recorded["authorized_total_minor"] == 0
    assert db[ALLOCATIONS].count_documents({"tenant_id": TENANT}) == 0
    assert finance.finance_work_queue(50, 0, controller)["items"] == []


# ARTIFACT: tests/integration/test_hr18_offer_finance_authority_real_mongo.py
# VERSION: v1.2.1-HR18-READBACK-FIXTURE-IDENTITY
# AUTHORITY BOUNDARY: Fixtures do not assign production IAM.
# TENANT POSTURE: Source and tenant isolation tested with real Mongo.
# FAIL-CLOSED POSTURE: Revoked authority, wrong tenant and self-checker deny.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
