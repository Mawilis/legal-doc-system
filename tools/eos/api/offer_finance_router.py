"""TITLE: WILSY HR18 authenticated employer-offer Finance authority API.
VERSION: v1.3.0-HR18-AUTHORITATIVE-FINANCE-DECISION-READBACK
AUTHORITY: WILSY OS Core Governance; exact EOS tenant/role IAM at every operation.
EPITOME: Source-backed delegation, budget preparation/independent approval,
         offer affordability decision, revocation and actionable Finance queue.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/offer_finance_router.py
COLLABORATION / OWNERSHIP: Mounted only by EOS hiring_lifecycle_router; produces
                         sources consumed by OfferFinanceCommitmentRegistry.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.3.0-HR18-AUTHORITATIVE-FINANCE-DECISION-READBACK adds exact tenant Finance budget and offer persisted revision, actor, policy and decision evidence reads without granting approval or settlement.
HISTORICAL CHANGELOG: v1.2.0-HR18-UNFUNDED-OFFER-REJECTION lets authorized Finance controllers reject unfunded or out-of-band offers with audited reason, while approval still requires approved allocation and salary cost.
HISTORICAL CHANGELOG: v1.1.0-HR18-FINANCE-TASK-ALLOCATION-READBACK attaches current exact-requisition approved allocation identity to Finance offer review task; absent funding stays visibly blocked.
HISTORICAL CHANGELOG: v1.0.1-HR18-CANONICAL-SOURCE-UTC normalizes canonical offer ISO timestamps and shares Finance delegation collection identifier with the commitment registry.
HISTORICAL CHANGELOG: v1.0.0-HR18-FINANCE-AUTHORITY-WORKSPACE introduces three distinct
           authenticated authority gates, majority-transacted Finance evidence
           and bounded, source-owned action queue.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No candidate names or contact details; no browser
                            supplied tenant, actor, role or authorization outcome.
TENANT BOUNDARY: All source, permission, replay and event actions use exact EOS tenant.
AUTHORITY BOUNDARY: Budget maker is Owner; independent Finance Controller
                    approves budgets and offers. Neither role is auto-assigned.
FINANCIAL AUTHORITY BOUNDARY: Approved spending encumbrance only; no payroll,
                              Kennel execution, payment, settlement or bank data.
TRANSACTION BOUNDARY: Mongo session.with_transaction owns full writes and evidence.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from hashlib import sha3_256, sha3_512
import json
from typing import Any, Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization, TenantAuthorizationContext,
)
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.domain.headcount_requisition import RequisitionStatus
from tools.eos.saas.domain.hiring_lifecycle import EmploymentOffer, OfferStatus
from tools.eos.saas.hr.headcount_requisition_registry import (
    COLLECTION as HEADCOUNT_COLLECTION, EVENT_COLLECTION as HEADCOUNT_EVENTS,
    HeadcountRequisitionRegistry, HeadcountRequisitionNotFound,
    HeadcountRequisitionRegistryError,
)
from tools.eos.saas.hr.hiring_lifecycle_registry import OFFER_COLLECTION
from tools.eos.saas.hr.offer_finance_commitments import (
    ALLOCATIONS, FINANCE_DECISIONS, RESERVATIONS, EVENTS, DELEGATIONS, OfferFundingConflict,
    annual_employer_cost,
)

router = APIRouter(prefix="/finance", tags=["Employment Offer Finance Authority"])
_BUDGET_PREPARE = RequireTenantAuthorization("hr:offer_budget:prepare", "hr_offer_budget_prepare")
_BUDGET_AUTHORIZE = RequireTenantAuthorization("hr:offer_budget:authorize", "hr_offer_budget_authorize")
_FINANCE_REVIEW = RequireTenantAuthorization("hr:offer_finance:review", "hr_offer_finance_review")
FINANCE_EVENTS = "wilsy_hr_offer_finance_authority_events"


class _Strict(BaseModel):
    """Exclude unaudited tenant, principal, budget status or role assertion fields."""

    model_config = ConfigDict(extra="forbid")


class FinanceDelegationCreate(_Strict):
    """Owner-issued bounded Finance review delegation for one exact principal."""

    controller_principal_id: str = Field(min_length=1, max_length=180)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    delegated_limit_minor: int = Field(strict=True, gt=0, le=10**16)
    valid_until: datetime
    evidence_reference: str = Field(min_length=8, max_length=240)
    reason: str = Field(min_length=20, max_length=2000)


class BudgetDraftCreate(_Strict):
    """Proposal of approved-funding ceiling, FTE and immutable compensation policy."""

    requisition_id: str = Field(min_length=1, max_length=180)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    approved_budget_minor: int = Field(strict=True, gt=0, le=10**16)
    valid_until: datetime
    source_reference: str = Field(min_length=8, max_length=240)
    base_annual_min_minor: int = Field(strict=True, gt=0, le=10**16)
    base_annual_max_minor: int = Field(strict=True, gt=0, le=10**16)
    annual_allowances_minor: int = Field(strict=True, ge=0, le=10**16)
    annual_benefits_minor: int = Field(strict=True, ge=0, le=10**16)
    one_time_hiring_minor: int = Field(strict=True, ge=0, le=10**16)
    employer_contributions_bps: int = Field(strict=True, ge=0, le=10000)
    approved_hours_per_year: int | None = Field(default=None, strict=True, ge=1, le=2500)


class BudgetAuthorization(_Strict):
    """Independent Finance controller decision, expected revision and reason."""

    expected_revision: int = Field(strict=True, ge=1)
    approved: bool
    reason: str = Field(min_length=20, max_length=2000)


class OfferFinanceReview(_Strict):
    """Finance approval or rejection of a current submitted offer revision."""

    expected_offer_revision: int = Field(strict=True, ge=1)
    allocation_id: str | None = Field(default=None, min_length=1, max_length=180)
    approved: bool
    reason: str = Field(min_length=20, max_length=2000)


class FinanceRevoke(_Strict):
    """Revocation reason; previously sent offer cannot be unsent."""

    reason: str = Field(min_length=20, max_length=2000)


def _now() -> datetime:
    """Generate one timezone-aware command timestamp server-side."""
    return datetime.now(timezone.utc)


def _source_time(value: object) -> datetime:
    """Read BSON UTC correctly without admitting naive HTTP request timestamps."""
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value)
        except ValueError as error:
            raise HTTPException(503, "HR18_FINANCE_PERSISTED_TIME_CORRUPT") from error
    if not isinstance(value, datetime):
        raise HTTPException(503, "HR18_FINANCE_PERSISTED_TIME_CORRUPT")
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def _digest(payload: dict[str, Any]) -> str:
    """SHA3-512 of deterministic JSON; omit driver-owned _id and event metadata."""
    return sha3_512(json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        default=lambda x: x.isoformat() if isinstance(x, datetime) else str(x),
    ).encode()).hexdigest()


def _identity(tenant: str, key: str, purpose: str) -> str:
    """Stable opaque identifier for tenant-scoped idempotency."""
    return purpose + "-" + sha3_256((tenant + "\x00" + purpose + "\x00" + key).encode()).hexdigest()[:32].upper()


def _current(db: Any, tenant: str, principal: str, currency: str, now: datetime, session: Any) -> dict[str, Any]:
    """Require an active, independently issued and nonexpired exact-scope delegation."""
    delegation = db[DELEGATIONS].find_one({
        "tenant_id": tenant, "controller_principal_id": principal,
        "currency": currency, "status": "ACTIVE",
    }, session=session)
    if delegation is None or _source_time(delegation.get("valid_until")) <= now:
        raise HTTPException(403, "HR18_FINANCE_CURRENT_DELEGATION_REQUIRED")
    if delegation.get("issuer_principal_id") == principal:
        raise HTTPException(403, "HR18_FINANCE_SELF_ISSUED_DELEGATION_DENIED")
    return delegation


def _event(db: Any, *, tenant: str, actor: str, action: str, subject: str,
           revision: int, occurred_at: datetime, fingerprint: str, session: Any) -> None:
    """Append one event without exposing candidate or compensation particulars."""
    event = {
        "tenant_id": tenant, "actor_principal_id": actor, "action": action,
        "subject_id": subject, "revision": revision, "occurred_at": occurred_at,
        "subject_fingerprint_sha3_512": fingerprint,
    }
    event["event_id"] = _digest(event)
    db[FINANCE_EVENTS].insert_one(event, session=session)


def _prepare(db: Any) -> None:
    """Ensure source-owned transactional uniqueness before beginning any write."""
    try:
        db[DELEGATIONS].create_index(
            [("tenant_id", ASCENDING), ("controller_principal_id", ASCENDING), ("currency", ASCENDING)],
            unique=True, name="uq_hr18_finance_delegation",
        )
        db[ALLOCATIONS].create_index(
            [("tenant_id", ASCENDING), ("allocation_id", ASCENDING)],
            unique=True, name="uq_offer_finance_allocation",
        )
        db[ALLOCATIONS].create_index(
            [("tenant_id", ASCENDING), ("requisition_id", ASCENDING)],
            unique=True, name="uq_offer_finance_one_allocation_per_requisition",
        )
        db[FINANCE_DECISIONS].create_index(
            [("tenant_id", ASCENDING), ("offer_id", ASCENDING), ("offer_revision", ASCENDING)],
            unique=True, name="uq_offer_finance_decision_revision",
        )
        db[FINANCE_EVENTS].create_index(
            [("tenant_id", ASCENDING), ("event_id", ASCENDING)],
            unique=True, name="uq_hr18_finance_evidence",
        )
    except PyMongoError as error:
        raise HTTPException(503, "HR18_FINANCE_INDEX_UNAVAILABLE") from error


def _transaction(work: Any) -> Any:
    """Own one majority transaction; retries must rerun the whole callback."""
    client, db = get_client(), get_database()
    if client is None or db is None:
        raise HTTPException(503, "HR18_FINANCE_DATABASE_UNAVAILABLE")
    _prepare(db)
    try:
        with client.start_session() as session:
            return session.with_transaction(
                lambda tx: work(db, tx),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except DuplicateKeyError as error:
        raise HTTPException(409, "HR18_FINANCE_CONCURRENT_OR_DUPLICATE") from error
    except PyMongoError as error:
        raise HTTPException(503, "HR18_FINANCE_TRANSACTION_UNAVAILABLE") from error


def _require_future(value: datetime, now: datetime) -> None:
    """Deny non-aware and expired authority before persistence."""
    if value.tzinfo is None or value.utcoffset() is None or value <= now:
        raise HTTPException(422, "HR18_FINANCE_EXPIRY_INVALID")


@router.post("/delegations", status_code=201)
def issue_finance_delegation(
    body: FinanceDelegationCreate,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=16, max_length=160),
    context: TenantAuthorizationContext = Depends(_BUDGET_PREPARE),
) -> dict[str, Any]:
    """Owner issues one bounded nonfinancial spending decision delegation."""
    if context.decision.business_role != "tenant_owner":
        raise HTTPException(403, "HR18_FINANCE_BUDGET_OWNER_CAPACITY_REQUIRED")
    now = _now()
    _require_future(body.valid_until, now)
    if body.controller_principal_id == context.identity.identity_id:
        raise HTTPException(409, "HR18_FINANCE_SELF_DELEGATION_DENIED")
    payload = body.model_dump(mode="json")
    fp = _digest({"tenant_id": context.tenant_id, "owner": context.identity.identity_id, "body": payload})
    identity = _identity(context.tenant_id, idempotency_key, "FDEL")

    def command(db: Any, tx: Any) -> dict[str, Any]:
        scope = {"tenant_id": context.tenant_id, "controller_principal_id": body.controller_principal_id,
                 "currency": body.currency}
        original = db[DELEGATIONS].find_one(scope, session=tx)
        if original is not None:
            if original.get("idempotency_key") == idempotency_key and original.get("command_fingerprint") == fp:
                return {key: value for key, value in original.items() if key != "_id"}
            raise HTTPException(409, "HR18_FINANCE_DELEGATION_CONFLICT")
        record = {
            **scope, "delegation_id": identity, "issuer_principal_id": context.identity.identity_id,
            "delegated_limit_minor": body.delegated_limit_minor,
            "valid_until": body.valid_until, "evidence_reference": body.evidence_reference,
            "reason_sha3_512": _digest({"reason": body.reason}),
            "status": "ACTIVE", "revision": 1, "created_at": now,
            "idempotency_key": idempotency_key, "command_fingerprint": fp,
        }
        db[DELEGATIONS].insert_one(dict(record), session=tx)
        _event(db, tenant=context.tenant_id, actor=context.identity.identity_id,
               action="FINANCE_DELEGATION_ISSUED", subject=identity, revision=1,
               occurred_at=now, fingerprint=fp, session=tx)
        return record

    return _transaction(command)


@router.post("/delegations/{delegation_id}/revoke")
def revoke_finance_delegation(
    delegation_id: str,
    body: FinanceRevoke,
    context: TenantAuthorizationContext = Depends(_BUDGET_PREPARE),
) -> dict[str, Any]:
    """Owner revokes a delegation without retroactive repayment or settlement."""
    if context.decision.business_role != "tenant_owner":
        raise HTTPException(403, "HR18_FINANCE_BUDGET_OWNER_CAPACITY_REQUIRED")
    now = _now()

    def command(db: Any, tx: Any) -> dict[str, Any]:
        record = db[DELEGATIONS].find_one({
            "tenant_id": context.tenant_id, "delegation_id": delegation_id,
        }, session=tx)
        if record is None:
            raise HTTPException(404, "HR18_FINANCE_DELEGATION_NOT_FOUND")
        if record.get("status") == "REVOKED":
            raise HTTPException(409, "HR18_FINANCE_ALREADY_REVOKED")
        changed = db[DELEGATIONS].update_one({
            "tenant_id": context.tenant_id, "delegation_id": delegation_id,
            "status": "ACTIVE", "revision": record.get("revision"),
        }, {"$set": {"status": "REVOKED", "revoked_at": now,
                     "revoked_by_principal_id": context.identity.identity_id,
                     "revocation_reason_sha3_512": _digest({"reason": body.reason})},
            "$inc": {"revision": 1}}, session=tx)
        if changed.modified_count != 1:
            raise HTTPException(409, "HR18_FINANCE_DELEGATION_REVISION_CONFLICT")
        _event(db, tenant=context.tenant_id, actor=context.identity.identity_id,
               action="FINANCE_DELEGATION_REVOKED", subject=delegation_id,
               revision=record["revision"] + 1, occurred_at=now,
               fingerprint=_digest({"delegation_id": delegation_id, "reason": body.reason}), session=tx)
        return {"delegation_id": delegation_id, "status": "REVOKED", "revision": record["revision"] + 1}

    return _transaction(command)


@router.post("/budgets", status_code=201)
def prepare_offer_budget(
    body: BudgetDraftCreate,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=16, max_length=160),
    context: TenantAuthorizationContext = Depends(_BUDGET_PREPARE),
) -> dict[str, Any]:
    """Owner proposes a budget, but cannot authorize it for expenditure."""
    if context.decision.business_role != "tenant_owner":
        raise HTTPException(403, "HR18_FINANCE_BUDGET_OWNER_CAPACITY_REQUIRED")
    now = _now()
    _require_future(body.valid_until, now)
    if body.base_annual_min_minor > body.base_annual_max_minor:
        raise HTTPException(422, "HR18_FINANCE_SALARY_BAND_INVALID")
    fp = _digest({"tenant_id": context.tenant_id, "maker": context.identity.identity_id,
                  "body": body.model_dump(mode="json")})
    identity = _identity(context.tenant_id, idempotency_key, "FBUD")

    def command(db: Any, tx: Any) -> dict[str, Any]:
        headcount = HeadcountRequisitionRegistry(
            db[HEADCOUNT_COLLECTION], db[HEADCOUNT_EVENTS],
        )
        try:
            requisition = headcount.get(
                tenant_id=context.tenant_id, requisition_id=body.requisition_id,
                session=tx,
            )
        except HeadcountRequisitionNotFound as error:
            raise HTTPException(409, "HR18_FINANCE_APPROVED_HEADCOUNT_REQUIRED") from error
        except HeadcountRequisitionRegistryError as error:
            raise HTTPException(503, error.code) from error
        if requisition.status is not RequisitionStatus.APPROVED:
            raise HTTPException(409, "HR18_FINANCE_APPROVED_HEADCOUNT_REQUIRED")
        replay = db[ALLOCATIONS].find_one({
            "tenant_id": context.tenant_id, "allocation_id": identity,
        }, session=tx)
        if replay is not None:
            if replay.get("idempotency_key") == idempotency_key and replay.get("command_fingerprint") == fp:
                return {"allocation_id": identity, "status": replay["status"], "revision": replay["revision"]}
            raise HTTPException(409, "HR18_FINANCE_DIVERGENT_BUDGET_REPLAY")
        policy = {
            "base_annual_min_minor": body.base_annual_min_minor,
            "base_annual_max_minor": body.base_annual_max_minor,
            "annual_allowances_minor": body.annual_allowances_minor,
            "annual_benefits_minor": body.annual_benefits_minor,
            "one_time_hiring_minor": body.one_time_hiring_minor,
            "employer_contributions_bps": body.employer_contributions_bps,
        }
        if body.approved_hours_per_year is not None:
            policy["approved_hours_per_year"] = body.approved_hours_per_year
        record = {
            "tenant_id": context.tenant_id, "allocation_id": identity,
            "requisition_id": body.requisition_id, "status": "DRAFT",
            "currency": body.currency, "valid_until": body.valid_until,
            "compensation_policy": policy,
            "policy_version": _digest({"currency": body.currency, "policy": policy}),
            "approved_budget_minor": body.approved_budget_minor,
            "authorized_fte": requisition.headcount,
            "available_minor": 0, "available_fte": 0,
            "approved_by_principal_id": None, "budget_authority_reference": body.source_reference,
            "created_by_principal_id": context.identity.identity_id,
            "revision": 1, "created_at": now,
            "idempotency_key": idempotency_key, "command_fingerprint": fp,
        }
        db[ALLOCATIONS].insert_one(dict(record), session=tx)
        _event(db, tenant=context.tenant_id, actor=context.identity.identity_id,
               action="FINANCE_BUDGET_DRAFT_CREATED", subject=identity, revision=1,
               occurred_at=now, fingerprint=fp, session=tx)
        return {"allocation_id": identity, "status": "DRAFT", "revision": 1}

    return _transaction(command)


@router.post("/budgets/{allocation_id}/decision")
def authorize_offer_budget(
    allocation_id: str,
    body: BudgetAuthorization,
    context: TenantAuthorizationContext = Depends(_BUDGET_AUTHORIZE),
) -> dict[str, Any]:
    """Distinct Finance principal may approve budget within current delegation."""
    if context.decision.business_role != "tenant_offer_finance_controller":
        raise HTTPException(403, "HR18_FINANCE_CONTROLLER_CAPACITY_REQUIRED")
    now = _now()

    def command(db: Any, tx: Any) -> dict[str, Any]:
        allocation = db[ALLOCATIONS].find_one({
            "tenant_id": context.tenant_id, "allocation_id": allocation_id,
        }, session=tx)
        if allocation is None or allocation.get("status") != "DRAFT":
            raise HTTPException(409, "HR18_FINANCE_BUDGET_NOT_DRAFT")
        if allocation.get("revision") != body.expected_revision:
            raise HTTPException(409, "HR18_FINANCE_BUDGET_REVISION_CONFLICT")
        if allocation.get("created_by_principal_id") == context.identity.identity_id:
            raise HTTPException(403, "HR18_FINANCE_MAKER_CHECKER_DENIED")
        if _source_time(allocation["valid_until"]) <= now:
            raise HTTPException(409, "HR18_FINANCE_BUDGET_EXPIRED")
        delegation = _current(db, context.tenant_id, context.identity.identity_id,
                              allocation["currency"], now, tx)
        if allocation["approved_budget_minor"] > delegation["delegated_limit_minor"]:
            raise HTTPException(409, "HR18_FINANCE_DELEGATION_LIMIT_EXCEEDED")
        state = "APPROVED" if body.approved else "REJECTED"
        changed = db[ALLOCATIONS].update_one({
            "tenant_id": context.tenant_id, "allocation_id": allocation_id,
            "status": "DRAFT", "revision": body.expected_revision,
        }, {
            "$set": {
                "status": state, "approved_by_principal_id": (
                    context.identity.identity_id if body.approved else None
                ), "decision_by_principal_id": context.identity.identity_id,
                "decision_at": now, "decision_reason_sha3_512": _digest({"reason": body.reason}),
                "available_minor": (allocation["approved_budget_minor"] if body.approved else 0),
                "available_fte": (allocation["authorized_fte"] if body.approved else 0),
                "delegation_id": delegation["delegation_id"],
            }, "$inc": {"revision": 1},
        }, session=tx)
        if changed.modified_count != 1:
            raise HTTPException(409, "HR18_FINANCE_BUDGET_CONCURRENT_DECISION")
        _event(db, tenant=context.tenant_id, actor=context.identity.identity_id,
               action="FINANCE_BUDGET_" + state, subject=allocation_id,
               revision=body.expected_revision + 1, occurred_at=now,
               fingerprint=_digest({"budget": allocation_id, "decision": state, "reason": body.reason}),
               session=tx)
        return {"allocation_id": allocation_id, "status": state,
                "revision": body.expected_revision + 1}

    return _transaction(command)


@router.post("/offers/{offer_id}/decision")
def decide_offer_finance(
    offer_id: str,
    body: OfferFinanceReview,
    context: TenantAuthorizationContext = Depends(_FINANCE_REVIEW),
) -> dict[str, Any]:
    """Review exact current submitted offer and persist an independent Finance decision."""
    if context.decision.business_role != "tenant_offer_finance_controller":
        raise HTTPException(403, "HR18_FINANCE_CONTROLLER_CAPACITY_REQUIRED")
    now = _now()

    def command(db: Any, tx: Any) -> dict[str, Any]:
        raw = db[OFFER_COLLECTION].find_one({
            "tenant_id": context.tenant_id, "offer_id": offer_id,
        }, session=tx)
        if raw is None:
            raise HTTPException(404, "HR18_FINANCE_OFFER_NOT_FOUND")
        try:
            offer = EmploymentOffer.from_dict({k: v for k, v in raw.items() if k != "_id"})
        except Exception as error:
            raise HTTPException(503, "HR18_FINANCE_OFFER_SOURCE_CORRUPT") from error
        if offer.status is not OfferStatus.SUBMITTED or offer.revision != body.expected_offer_revision:
            raise HTTPException(409, "HR18_FINANCE_OFFER_REVISION_OR_STATE_CONFLICT")
        if offer.prepared_by_principal_id == context.identity.identity_id:
            raise HTTPException(403, "HR18_FINANCE_OFFER_MAKER_DENIED")
        delegation = _current(db, context.tenant_id, context.identity.identity_id,
                              offer.terms.currency, now, tx)
        allocation = None
        cost = None
        if body.approved:
            if body.allocation_id is None:
                raise HTTPException(409, "HR18_FINANCE_CURRENT_ALLOCATION_REQUIRED")
            allocation = db[ALLOCATIONS].find_one({
                "tenant_id": context.tenant_id, "allocation_id": body.allocation_id,
                "requisition_id": offer.requisition_id, "status": "APPROVED",
            }, session=tx)
            if allocation is None or allocation["currency"] != offer.terms.currency:
                raise HTTPException(409, "HR18_FINANCE_CURRENT_ALLOCATION_REQUIRED")
            if _source_time(allocation["valid_until"]) <= now:
                raise HTTPException(409, "HR18_FINANCE_BUDGET_EXPIRED")
            try:
                base, cost = annual_employer_cost(offer.terms, allocation["compensation_policy"])
            except OfferFundingConflict as error:
                raise HTTPException(409, error.code) from error
            policy = allocation["compensation_policy"]
            if not policy["base_annual_min_minor"] <= base <= policy["base_annual_max_minor"]:
                raise HTTPException(409, "HR18_FINANCE_SALARY_BAND_EXCEEDED")
            if cost > delegation["delegated_limit_minor"]:
                raise HTTPException(409, "HR18_FINANCE_DELEGATION_LIMIT_EXCEEDED")
            if cost > allocation["available_minor"] or allocation["available_fte"] < 1:
                raise HTTPException(409, "HR18_FINANCE_ALLOCATION_EXHAUSTED")
        elif body.allocation_id is not None:
            # Even a rejection may not disclose or cross-reference foreign funding.
            allocation = db[ALLOCATIONS].find_one({
                "tenant_id": context.tenant_id, "allocation_id": body.allocation_id,
                "requisition_id": offer.requisition_id,
            }, session=tx)
            if allocation is None:
                raise HTTPException(409, "HR18_FINANCE_ALLOCATION_REFERENCE_INVALID")
        scope = {
            "tenant_id": context.tenant_id, "offer_id": offer_id,
            "offer_revision": offer.revision,
        }
        if db[FINANCE_DECISIONS].find_one(scope, session=tx):
            raise HTTPException(409, "HR18_FINANCE_OFFER_ALREADY_DECIDED")
        state = "APPROVED" if body.approved else "REJECTED"
        aid = _identity(context.tenant_id, offer_id + ":" + str(offer.revision), "FAPR")
        record = {
            **scope, "allocation_id": body.allocation_id, "status": state,
            "currency": offer.terms.currency,
            "policy_version": allocation["policy_version"] if allocation else None,
            "approver_principal_id": context.identity.identity_id,
            "delegation_reference": delegation["delegation_id"],
            "delegated_limit_minor": delegation["delegated_limit_minor"],
            "authorized_total_minor": cost if body.approved else 0,
            "valid_until": (min(_source_time(allocation["valid_until"]),
                                _source_time(delegation["valid_until"]))
                            if body.approved else _source_time(delegation["valid_until"])),
            "approval_id": aid, "reason_sha3_512": _digest({"reason": body.reason}),
            "decided_at": now,
        }
        db[FINANCE_DECISIONS].insert_one(dict(record), session=tx)
        _event(db, tenant=context.tenant_id, actor=context.identity.identity_id,
               action="FINANCE_OFFER_" + state, subject=offer_id,
               revision=offer.revision, occurred_at=now,
               fingerprint=_digest({"approval": aid, "cost": cost, "decision": state}),
               session=tx)
        return {"offer_id": offer_id, "offer_revision": offer.revision,
                "finance_status": state, "annual_employer_cost_minor": cost,
                "currency": offer.terms.currency, "allocation_id": body.allocation_id}

    return _transaction(command)


@router.get("/budgets/{allocation_id}")
def read_offer_budget_decision(
    allocation_id: str,
    context: TenantAuthorizationContext = Depends(_FINANCE_REVIEW),
) -> dict[str, Any]:
    """Read authoritative persisted budget decision with exact revision and actor."""
    if context.decision.business_role != "tenant_offer_finance_controller":
        raise HTTPException(403, "HR18_FINANCE_CONTROLLER_CAPACITY_REQUIRED")

    def read(db: Any, tx: Any) -> dict[str, Any]:
        record = db[ALLOCATIONS].find_one({
            "tenant_id": context.tenant_id, "allocation_id": allocation_id,
        }, session=tx)
        if record is None:
            raise HTTPException(404, "HR18_FINANCE_BUDGET_NOT_FOUND")
        return {
            "tenant_id": context.tenant_id,
            "allocation_id": allocation_id,
            "status": record["status"],
            "revision": record["revision"],
            "decision_by_principal_id": record.get("decision_by_principal_id"),
            "decision_at": (
                _source_time(record["decision_at"]).isoformat()
                if record.get("decision_at") else None
            ),
            "decision_reason_sha3_512": record.get("decision_reason_sha3_512"),
            "approved_budget_minor": record["approved_budget_minor"],
            "available_minor": record["available_minor"],
            "authorized_fte": record["authorized_fte"],
            "available_fte": record["available_fte"],
            "currency": record["currency"],
            "policy_version": record["policy_version"],
            "source": "EOS_OFFER_FINANCE_APPROVED_ALLOCATION",
        }

    return _transaction(read)


@router.get("/offers/{offer_id}/decision")
def read_offer_finance_decision(
    offer_id: str,
    expected_offer_revision: int = Query(ge=1),
    context: TenantAuthorizationContext = Depends(_FINANCE_REVIEW),
) -> dict[str, Any]:
    """Read durable independent Finance decision, never a browser receipt."""
    if context.decision.business_role != "tenant_offer_finance_controller":
        raise HTTPException(403, "HR18_FINANCE_CONTROLLER_CAPACITY_REQUIRED")

    def read(db: Any, tx: Any) -> dict[str, Any]:
        record = db[FINANCE_DECISIONS].find_one({
            "tenant_id": context.tenant_id, "offer_id": offer_id,
            "offer_revision": expected_offer_revision,
        }, session=tx)
        if record is None:
            raise HTTPException(404, "HR18_FINANCE_OFFER_DECISION_NOT_FOUND")
        return {
            "tenant_id": context.tenant_id,
            "offer_id": offer_id,
            "offer_revision": record["offer_revision"],
            "status": record["status"],
            "allocation_id": record.get("allocation_id"),
            "approver_principal_id": record["approver_principal_id"],
            "approval_id": record["approval_id"],
            "decision_reason_sha3_512": record["reason_sha3_512"],
            "decided_at": _source_time(record["decided_at"]).isoformat(),
            "authorized_total_minor": record["authorized_total_minor"],
            "currency": record["currency"],
            "source": "EOS_OFFER_FINANCE_INDEPENDENT_DECISION",
        }

    return _transaction(read)


@router.get("/queue")
def finance_work_queue(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0, le=1000000),
    context: TenantAuthorizationContext = Depends(_FINANCE_REVIEW),
) -> dict[str, Any]:
    """Return an authenticated source-backed Finance review queue without candidate PII."""
    if context.decision.business_role != "tenant_offer_finance_controller":
        raise HTTPException(403, "HR18_FINANCE_CONTROLLER_CAPACITY_REQUIRED")
    now = _now()

    def read(db: Any, tx: Any) -> dict[str, Any]:
        tenant = context.tenant_id
        allocations = list(db[ALLOCATIONS].find(
            {"tenant_id": tenant, "status": "DRAFT"},
            {"_id": 0, "allocation_id": 1, "currency": 1, "revision": 1,
             "approved_budget_minor": 1, "valid_until": 1},
            session=tx,
        ).sort([("allocation_id", ASCENDING)]).limit(101))
        if len(allocations) > 100:
            raise HTTPException(503, "HR18_FINANCE_BUDGET_QUEUE_EXCEEDS_LIMIT")
        offer_rows = list(db[OFFER_COLLECTION].find(
            {"tenant_id": tenant, "status": "SUBMITTED"},
            {"_id": 0, "offer_id": 1, "requisition_id": 1, "revision": 1,
             "submitted_at": 1, "terms": 1},
            session=tx,
        ).sort([("offer_id", ASCENDING)]).limit(1001))
        if len(offer_rows) > 1000:
            raise HTTPException(503, "HR18_FINANCE_OFFER_QUEUE_EXCEEDS_LIMIT")
        items: list[dict[str, Any]] = []
        for b in allocations:
            items.append({
                "work_item_id": "FINANCE:BUDGET:" + b["allocation_id"],
                "kind": "HR_FINANCE_BUDGET_DECISION", "status": "PENDING_ACTION",
                "allocation_id": b["allocation_id"], "revision": b["revision"],
                "currency": b["currency"],
                "budget_minor": b["approved_budget_minor"],
                "due_at": _source_time(b["valid_until"]).isoformat(),
                "priority": "HIGH", "next_action": "Review budget authorization",
            })
        for o in offer_rows:
            if db[FINANCE_DECISIONS].find_one({
                "tenant_id": tenant, "offer_id": o["offer_id"], "offer_revision": o["revision"],
            }, {"_id": 1}, session=tx):
                continue
            allocation = db[ALLOCATIONS].find_one({
                "tenant_id": tenant, "requisition_id": o["requisition_id"],
                "status": "APPROVED",
            }, {"_id": 0, "allocation_id": 1}, session=tx)
            due = _source_time(o["submitted_at"]) if o.get("submitted_at") else now
            items.append({
                "work_item_id": "FINANCE:OFFER:" + o["offer_id"],
                "kind": "HR_FINANCE_OFFER_REVIEW", "status": "PENDING_ACTION",
                "offer_id": o["offer_id"], "requisition_id": o["requisition_id"],
                "allocation_id": allocation["allocation_id"] if allocation else None,
                "revision": o["revision"],
                "submitted_at": due.isoformat(),
                "due_at": (due + timedelta(days=2)).isoformat(),
                "priority": "HIGH" if (now - due).total_seconds() > 172800 else "NORMAL",
                "next_action": "Verify budget and remuneration",
            })
        items.sort(key=lambda item: (item["due_at"], item["work_item_id"]))
        return {"tenant_id": tenant, "items": items[offset:offset + limit],
                "total": len(items), "limit": limit, "offset": offset,
                "hasMore": offset + limit < len(items), "as_of": now.isoformat(),
                "source": "EOS_OFFER_FINANCE_AUTHORITY"}

    return _transaction(read)


# ARTIFACT: tools/eos/api/offer_finance_router.py
# VERSION: v1.3.0-HR18-AUTHORITATIVE-FINANCE-DECISION-READBACK
# AUTHORITY BOUNDARY: Owner budget proposal/delegation and independently assigned
#                     Finance controller budget/offer decisions never merge.
# TENANT POSTURE: Exact active authenticated tenant; no caller-controlled scope.
# FAIL-CLOSED POSTURE: Missing role, delegation, approved budget, revisions or money deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment/settlement.
# END OF WILSY OS SOVEREIGN ARTIFACT
