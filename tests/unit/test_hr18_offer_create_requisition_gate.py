"""TITLE: WILSY HR18 offer-create approved requisition source gate certification.
VERSION: v1.0.0-HR18-OFFER-REQUISITION-GATE-TEST
AUTHORITY: WILSY OS Core Governance.
EPITOME: Certifies candidate, approved headcount, exact-tenant and term-matching
         preconditions before an employment-offer draft is persisted.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_offer_create_requisition_gate.py
COLLABORATION / OWNERSHIP: Source-owned hiring lifecycle API, requisition registry and immutable offer lifecycle.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR18-OFFER-REQUISITION-GATE-TEST introduces isolated command-boundary negative/positive cases.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque candidate IDs only; no real applicant or employer financial records.
TENANT BOUNDARY: Requisition lookup must use the authenticated tenant, never a body-supplied tenant.
AUTHORITY BOUNDARY: Existing EOS dependency authorizes the command; these tests do not bypass IAM at HTTP boundary.
FINANCIAL AUTHORITY BOUNDARY: Requisition approval does not prove budget or money commitment.
"""
from __future__ import annotations

import asyncio
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace

from fastapi import HTTPException
import pytest

import tools.eos.api.hiring_lifecycle_router as hiring
from tools.eos.saas.domain.headcount_requisition import RequisitionStatus
from tools.eos.saas.domain.hiring_lifecycle import CandidateStage

TENANT = "synthetic-hr18-employer"
OTHER_TENANT = "synthetic-cross-tenant"


class _OfferRegistry:
    """Captures one bounded, synthetic offer command and its tenant scope."""

    def __init__(self, *, candidate_stage: CandidateStage = CandidateStage.SELECTED):
        self.candidate_stage = candidate_stage
        self.created = []

    def get_candidate(self, *, tenant_id, candidate_id, session):
        assert tenant_id == TENANT and candidate_id == "CAN-01" and session is not None
        return SimpleNamespace(requisition_id="REQ-01", stage=self.candidate_stage)

    def create_offer(self, value, *, actor_principal_id, occurred_at, session, idempotency_key):
        assert value.tenant_id == TENANT
        assert value.requisition_id == "REQ-01"
        assert actor_principal_id == "synthetic-maker"
        self.created.append(value)
        return value


class _HeadcountRegistry:
    """Represents only a source-hydrated status and requisition particulars."""

    def __init__(self, *, status=RequisitionStatus.APPROVED, title="Senior Architect",
                 employment_type="FULL_TIME", location="Johannesburg"):
        self.source = SimpleNamespace(
            status=status, position_title=title,
            employment_type=employment_type, work_location=location,
        )
        self.reads = []

    def get(self, *, tenant_id, requisition_id, session):
        self.reads.append((tenant_id, requisition_id, session))
        assert tenant_id == TENANT
        assert requisition_id == "REQ-01"
        return self.source


def _prepare(monkeypatch, *, source=None, candidate_stage=CandidateStage.SELECTED):
    """Compose a deterministic source transaction without production IAM substitution."""
    offer_registry = _OfferRegistry(candidate_stage=candidate_stage)
    source = source or _HeadcountRegistry()
    monkeypatch.setattr(hiring, "get_database", lambda: object())
    monkeypatch.setattr(hiring, "HeadcountRequisitionRegistry", lambda *args: source)
    # The fake database exposes collection indexing but never network or durable writes.
    monkeypatch.setattr(hiring, "get_database", lambda: {"wilsy_headcount_requisitions": object(),
                                                         "wilsy_headcount_requisition_events": object()})
    monkeypatch.setattr(hiring, "_transaction", lambda callback: callback(offer_registry, object()))
    now = datetime.now(timezone.utc)
    body = hiring.OfferCreate(
        offer_id="OFF-01", candidate_id="CAN-01", requisition_id="REQ-01",
        position_title="Senior Architect", employment_type="FULL_TIME",
        work_location="Johannesburg", currency="ZAR",
        gross_compensation_minor=100_000, pay_frequency="MONTHLY",
        start_date=date.today() + timedelta(days=30),
        expires_at=now + timedelta(days=14),
    )
    context = SimpleNamespace(
        tenant_id=TENANT, identity=SimpleNamespace(identity_id="synthetic-maker"),
    )
    return body, context, source, offer_registry


def test_approved_matching_requisition_allows_draft_only(monkeypatch):
    """An approved matching source permits drafting, not budget authorization."""
    body, context, source, offers = _prepare(monkeypatch)
    result = asyncio.run(hiring.create_offer(body, "synthetic-idempotency-1", context))
    assert result["status"] == "DRAFT"
    assert len(offers.created) == 1
    assert source.reads[0][:2] == (TENANT, "REQ-01")


@pytest.mark.parametrize("status", [
    RequisitionStatus.DRAFT, RequisitionStatus.SUBMITTED, RequisitionStatus.REJECTED,
])
def test_nonapproved_requisition_rejects_without_creating_offer(monkeypatch, status):
    """Draft, awaiting-review and rejected vacancies cannot support a new offer."""
    body, context, _, offers = _prepare(monkeypatch, source=_HeadcountRegistry(status=status))
    with pytest.raises(HTTPException) as exc:
        asyncio.run(hiring.create_offer(body, "synthetic-idempotency-2", context))
    assert exc.value.status_code == 409
    assert exc.value.detail == "OFFER_APPROVED_REQUISITION_REQUIRED"
    assert not offers.created


@pytest.mark.parametrize("change", [
    {"title": "Different Position"}, {"employment_type": "CONTRACT"},
    {"location": "Cape Town"},
])
def test_mismatched_requisition_particulars_reject_offer(monkeypatch, change):
    """A client cannot substitute a position, employment type or location."""
    body, context, _, offers = _prepare(
        monkeypatch, source=_HeadcountRegistry(**change),
    )
    with pytest.raises(HTTPException) as exc:
        asyncio.run(hiring.create_offer(body, "synthetic-idempotency-3", context))
    assert exc.value.status_code == 409
    assert exc.value.detail == "OFFER_REQUISITION_TERMS_MISMATCH"
    assert not offers.created


def test_candidate_must_remain_selected_before_requisition_lookup(monkeypatch):
    """Stale candidate stage cannot create employer drafts."""
    body, context, source, offers = _prepare(
        monkeypatch, candidate_stage=CandidateStage.INTERVIEW,
    )
    with pytest.raises(HTTPException) as exc:
        asyncio.run(hiring.create_offer(body, "synthetic-idempotency-4", context))
    assert exc.value.status_code == 409
    assert exc.value.detail == "HIRING_CANDIDATE_NOT_SELECTED_FOR_OFFER"
    assert not source.reads
    assert not offers.created


# ARTIFACT: tests/unit/test_hr18_offer_create_requisition_gate.py
# VERSION: v1.0.0-HR18-OFFER-REQUISITION-GATE-TEST
# AUTHORITY BOUNDARY: Test doubles cannot confer permission to an authenticated caller.
# TENANT POSTURE: Synthetic exact-tenant scope required for every source read.
# FAIL-CLOSED POSTURE: Nonapproved or mismatched source must prevent draft persistence.
# FINANCIAL EXECUTION AUTHORITY: No budget, payroll, payment or settlement mutation.
# END OF WILSY OS SOVEREIGN ARTIFACT
