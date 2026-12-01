"""TITLE: WILSY EOS governed offer funding and vacancy commitment registry.
VERSION: v1.3.1-HR18-FULL-TRANSACTION-WRITE-CONFLICT-RETRY
AUTHORITY: WILSY OS Core Governance; financial budget approval originates only
           from an independently authorized employer Finance source.
EPITOME: Fail-closed, same-transaction source checks and atomic cash-free
         budget/FTE reservations for independent offer approval.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_finance_commitments.py
COLLABORATION / OWNERSHIP: Called by authenticated hiring decision sources; consumes
                         Finance allocation/approval evidence, never provisions it.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.3.1-HR18-FULL-TRANSACTION-WRITE-CONFLICT-RETRY — Preserve PyMongo transient labels so caller-owned with_transaction retries the entire funding/headcount/offer source transaction, not just an update.
HISTORICAL CHANGELOG: v1.3.0-HR18-LIVE-FINANCE-DELEGATION-RECHECK — Bind every approval and dispatch to a current independently issued Finance controller delegation and deny revocation or expiry.
HISTORICAL CHANGELOG: v1.2.1-HR18-POLICY-FINGERPRINT-DISPATCH-GATE — Bind policy SHA3-512 to reserved terms and block changed or expired allocation at dispatch.
HISTORICAL CHANGELOG: v1.2.0-HR18-HEADCOUNT-AND-BUDGET-CEILINGS — Bind one allocation per current approved headcount requisition and prevent release beyond authorized budget and FTE ceilings.
HISTORICAL CHANGELOG: v1.1.0-HR18-ACTIVE-RELEASE-BOUNDARY — Enforce active budget reservations and nonrevoked Finance approval on dispatch.
HISTORICAL CHANGELOG: v1.0.1-HR18-PERSISTED-BSON-UTC-NORMALIZATION — Normalize default PyMongo BSON UTC dates while rejecting ambiguous caller timestamps.
HISTORICAL CHANGELOG: v1.0.0-HR18-FUNDING-RESERVATION — Current approved allocation,
           compensation, delegation and maker-checker checks; atomic budget
           and FTE CAS reservation; terminal-source-bound audited release.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Only opaque offer IDs; no candidate PII, bank data,
                            payroll records or access grants.
TENANT BOUNDARY: Every lookup, CAS, update and event includes exact tenant.
AUTHORITY BOUNDARY: Allocation and Finance approval are independently-issued
                    evidence, NOT user input or authority created by this module.
FINANCIAL AUTHORITY BOUNDARY: Reservation is an encumbrance only; never payment,
                              payroll, release authorization or settlement.
TRANSACTION BOUNDARY: All reads/writes require the caller's Mongo transaction;
                       write-conflict retry must repeat the entire transaction.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json
from typing import Any

from pymongo import ASCENDING, ReturnDocument
from pymongo.errors import DuplicateKeyError, PyMongoError

from tools.eos.saas.domain.headcount_requisition import RequisitionStatus
from tools.eos.saas.hr.headcount_requisition_registry import (
    COLLECTION as HEADCOUNT_COLLECTION, EVENT_COLLECTION as HEADCOUNT_EVENTS,
    HeadcountRequisitionRegistry, HeadcountRequisitionNotFound,
    HeadcountRequisitionRegistryError,
)

VERSION = "v1.3.1-HR18-FULL-TRANSACTION-WRITE-CONFLICT-RETRY"
ALLOCATIONS = "wilsy_hr_offer_budget_allocations"
FINANCE_DECISIONS = "wilsy_hr_offer_finance_decisions"
RESERVATIONS = "wilsy_hr_offer_funding_reservations"
EVENTS = "wilsy_hr_offer_funding_events"
OFFERS = "wilsy_hr_employment_offers"
DELEGATIONS = "wilsy_hr_offer_finance_delegations"
TERMINAL_RELEASE_STATUSES = frozenset({"REJECTED", "DECLINED", "WITHDRAWN", "EXPIRED"})
_PERIODS = {"MONTHLY": 12, "ANNUAL": 1, "WEEKLY": 52, "FORTNIGHTLY": 26}


class OfferFundingError(RuntimeError):
    """Privacy-preserving financial admission or persistence failure."""

    def __init__(self, code: str):
        """Expose stable machine-readable error only, no financial amounts."""
        self.code = code
        super().__init__(code)


class OfferFundingConflict(OfferFundingError):
    """A policy, authorization, stale source or balance conflict (HTTP 409)."""


def _id(value: object, code: str) -> str:
    """Validate exact nonblank identity before a tenant-scoped database lookup."""
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > 180:
        raise OfferFundingConflict(code)
    return value


def _amount(value: object, code: str, *, positive: bool = False) -> int:
    """Reject float, bool, negative and unbounded financial quantities."""
    if type(value) is not int or value < int(positive) or value > 10**16:
        raise OfferFundingConflict(code)
    return value


def _time(value: object, code: str) -> datetime:
    """Require a genuine aware datetime for expiration evaluation."""
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise OfferFundingConflict(code)
    return value.astimezone(timezone.utc)


def _persisted_utc(value: object, code: str) -> datetime:
    """Normalize Mongo BSON UTC date values read by the default PyMongo client.

    PyMongo's default tz_aware=False decodes BSON UTC into a naive datetime.
    This is an established persistence representation, not an authorization to
    accept ambiguous naive caller timestamps, which remain forbidden by _time.
    """
    if not isinstance(value, datetime):
        raise OfferFundingConflict(code)
    return _time(value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value, code)


def annual_employer_cost(terms: Any, policy: dict[str, Any]) -> tuple[int, int]:
    """Return (annual base, annual total employer cost) in minor currency units.

    Annual cost includes policy-approved allowances, benefits, contributions
    and one-time recruiting provision; no browser-entered cost is trusted.
    Hourly pay requires policy-issued annual working hours. Rounded percentage
    contributions are always rounded up, not silently understated.
    """
    frequency = terms.pay_frequency
    amount = _amount(terms.gross_compensation_minor, "OFFER_FINANCE_PAY_INVALID", positive=True)
    if frequency == "HOURLY":
        factor = _amount(policy.get("approved_hours_per_year"), "OFFER_FINANCE_HOURS_REQUIRED", positive=True)
        if factor > 2500:
            raise OfferFundingConflict("OFFER_FINANCE_HOURS_INVALID")
    elif frequency in _PERIODS:
        factor = _PERIODS[frequency]
    else:
        raise OfferFundingConflict("OFFER_FINANCE_FREQUENCY_UNSUPPORTED")
    base = amount * factor
    allowance = _amount(policy.get("annual_allowances_minor"), "OFFER_FINANCE_ALLOWANCE_POLICY_REQUIRED")
    benefits = _amount(policy.get("annual_benefits_minor"), "OFFER_FINANCE_BENEFITS_POLICY_REQUIRED")
    one_time = _amount(policy.get("one_time_hiring_minor"), "OFFER_FINANCE_HIRING_COST_POLICY_REQUIRED")
    contributions = _amount(policy.get("employer_contributions_bps"), "OFFER_FINANCE_CONTRIBUTIONS_POLICY_REQUIRED")
    if contributions > 10000:
        raise OfferFundingConflict("OFFER_FINANCE_CONTRIBUTIONS_POLICY_INVALID")
    total = base + allowance + benefits + one_time + (base * contributions + 9999) // 10000
    _amount(base, "OFFER_FINANCE_BASE_OVERFLOW", positive=True)
    _amount(total, "OFFER_FINANCE_COST_OVERFLOW", positive=True)
    return base, total


class OfferFinanceCommitmentRegistry:
    """Read independent source truth and reserve/release budget and FTE atomically.

    No method creates a budget, grants a Finance role, authorizes a budget,
    approves legal employment, sends an offer or executes any financial payment.
    Its caller must independently admit the hiring operation via EOS IAM.
    """

    def __init__(self, database: Any):
        """Bind existing canonical tenant-scope Mongo collections."""
        if database is None:
            raise OfferFundingError("OFFER_FINANCE_DATABASE_REQUIRED")
        self.allocations = database[ALLOCATIONS]
        self.decisions = database[FINANCE_DECISIONS]
        self.reservations = database[RESERVATIONS]
        self.events = database[EVENTS]
        self.offers = database[OFFERS]
        self.delegations = database[DELEGATIONS]
        self.headcount = HeadcountRequisitionRegistry(database[HEADCOUNT_COLLECTION], database[HEADCOUNT_EVENTS])

    def ensure_indexes(self) -> None:
        """Create uniqueness constraints outside the caller's transaction."""
        try:
            self.allocations.create_index(
                [("tenant_id", ASCENDING), ("allocation_id", ASCENDING)],
                unique=True, name="uq_offer_finance_allocation",
            )
            self.allocations.create_index(
                [("tenant_id", ASCENDING), ("requisition_id", ASCENDING)],
                unique=True, name="uq_offer_finance_one_allocation_per_requisition",
            )
            self.decisions.create_index(
                [("tenant_id", ASCENDING), ("offer_id", ASCENDING), ("offer_revision", ASCENDING)],
                unique=True, name="uq_offer_finance_decision_revision",
            )
            self.reservations.create_index(
                [("tenant_id", ASCENDING), ("offer_id", ASCENDING)],
                unique=True, name="uq_offer_finance_reservation",
            )
            self.events.create_index(
                [("tenant_id", ASCENDING), ("event_id", ASCENDING)],
                unique=True, name="uq_offer_finance_event",
            )
        except PyMongoError as error:
            raise OfferFundingError("OFFER_FINANCE_INDEX_UNAVAILABLE") from error

    def reserve(
        self, *, tenant_id: str, offer: Any, checker_principal_id: str,
        session: Any, occurred_at: datetime,
    ) -> dict[str, Any]:
        """Atomically commit one FTE and all-policy-in annual employer cost.

        Source allocation and its independent Finance approval must preexist.
        Both are exact tenant/requisition/offer/revision/currency scoped. The
        allocation CAS prevents simultaneous offers exceeding FTE or funding.
        This reservation must commit in the same transaction as offer approval.
        """
        tenant = _id(tenant_id, "OFFER_FINANCE_TENANT_INVALID")
        checker = _id(checker_principal_id, "OFFER_FINANCE_CHECKER_REQUIRED")
        if session is None:
            raise OfferFundingError("OFFER_FINANCE_TRANSACTION_REQUIRED")
        now = _time(occurred_at, "OFFER_FINANCE_TIMESTAMP_REQUIRED")
        if offer.tenant_id != tenant or offer.status.value != "SUBMITTED":
            raise OfferFundingConflict("OFFER_FINANCE_OFFER_NOT_CURRENT")
        offer_id = _id(offer.offer_id, "OFFER_FINANCE_OFFER_INVALID")
        requisition_id = _id(offer.requisition_id, "OFFER_FINANCE_REQUISITION_INVALID")
        if offer.prepared_by_principal_id == checker:
            raise OfferFundingConflict("OFFER_FINANCE_MAKER_CHECKER_VIOLATION")
        scope = {"tenant_id": tenant, "offer_id": offer_id}
        try:
            existing = self.reservations.find_one(scope, session=session)
            if existing is not None:
                if (
                    existing.get("status") == "RESERVED"
                    and existing.get("offer_revision") == offer.revision
                    and existing.get("checker_principal_id") == checker
                ):
                    return {key: value for key, value in existing.items() if key != "_id"}
                raise OfferFundingConflict("OFFER_FINANCE_RESERVATION_ALREADY_EXISTS")
            decision = self.decisions.find_one({
                **scope, "offer_revision": offer.revision, "status": "APPROVED",
            }, session=session)
            if decision is None:
                raise OfferFundingConflict("OFFER_FINANCE_INDEPENDENT_APPROVAL_REQUIRED")
            allocation_id = _id(decision.get("allocation_id"), "OFFER_FINANCE_ALLOCATION_REQUIRED")
            allocation = self.allocations.find_one({
                "tenant_id": tenant, "allocation_id": allocation_id,
                "requisition_id": requisition_id, "status": "APPROVED",
            }, session=session)
            if allocation is None:
                raise OfferFundingConflict("OFFER_FINANCE_APPROVED_ALLOCATION_REQUIRED")
            try:
                requisition = self.headcount.get(
                    tenant_id=tenant, requisition_id=requisition_id, session=session,
                )
            except HeadcountRequisitionNotFound as error:
                raise OfferFundingConflict("OFFER_FINANCE_HEADCOUNT_REQUIRED") from error
            except HeadcountRequisitionRegistryError as error:
                raise OfferFundingError(error.code) from error
            if requisition.status is not RequisitionStatus.APPROVED:
                raise OfferFundingConflict("OFFER_FINANCE_HEADCOUNT_NOT_APPROVED")
            authorized_fte = _amount(allocation.get("authorized_fte"), "OFFER_FINANCE_AUTHORIZED_FTE_REQUIRED", positive=True)
            if authorized_fte != requisition.headcount:
                raise OfferFundingConflict("OFFER_FINANCE_ALLOCATION_HEADCOUNT_MISMATCH")
            budget_ceiling = _amount(allocation.get("approved_budget_minor"), "OFFER_FINANCE_APPROVED_BUDGET_REQUIRED", positive=True)
            if _amount(allocation.get("available_minor"), "OFFER_FINANCE_BALANCE_INVALID") > budget_ceiling:
                raise OfferFundingConflict("OFFER_FINANCE_BALANCE_EXCEEDS_APPROVAL")
            if _amount(allocation.get("available_fte"), "OFFER_FINANCE_FTE_BALANCE_INVALID") > authorized_fte:
                raise OfferFundingConflict("OFFER_FINANCE_FTE_EXCEEDS_APPROVAL")
            if _persisted_utc(allocation.get("valid_until"), "OFFER_FINANCE_ALLOCATION_EXPIRY_INVALID") <= now:
                raise OfferFundingConflict("OFFER_FINANCE_ALLOCATION_EXPIRED")
            if _persisted_utc(decision.get("valid_until"), "OFFER_FINANCE_DECISION_EXPIRY_INVALID") <= now:
                raise OfferFundingConflict("OFFER_FINANCE_DECISION_EXPIRED")
            if allocation.get("currency") != offer.terms.currency or decision.get("currency") != offer.terms.currency:
                raise OfferFundingConflict("OFFER_FINANCE_CURRENCY_MISMATCH")
            policy = allocation.get("compensation_policy")
            if not isinstance(policy, dict):
                raise OfferFundingConflict("OFFER_FINANCE_COMPENSATION_POLICY_REQUIRED")
            if decision.get("policy_version") != allocation.get("policy_version"):
                raise OfferFundingConflict("OFFER_FINANCE_POLICY_VERSION_MISMATCH")
            if _id(allocation.get("approved_by_principal_id"), "OFFER_FINANCE_BUDGET_APPROVER_REQUIRED") == offer.prepared_by_principal_id:
                raise OfferFundingConflict("OFFER_FINANCE_BUDGET_MAKER_CONFLICT")
            finance = _id(decision.get("approver_principal_id"), "OFFER_FINANCE_DECISION_APPROVER_REQUIRED")
            if finance in {offer.prepared_by_principal_id, checker}:
                raise OfferFundingConflict("OFFER_FINANCE_DECISION_MAKER_CHECKER_CONFLICT")
            _id(decision.get("delegation_reference"), "OFFER_FINANCE_DELEGATION_REQUIRED")
            _id(allocation.get("budget_authority_reference"), "OFFER_FINANCE_BUDGET_EVIDENCE_REQUIRED")
            delegation = self.delegations.find_one({
                "tenant_id": tenant,
                "delegation_id": decision.get("delegation_reference"),
                "controller_principal_id": finance,
                "currency": offer.terms.currency,
                "status": "ACTIVE",
            }, session=session)
            if delegation is None or _persisted_utc(
                delegation.get("valid_until"), "OFFER_FINANCE_DELEGATION_EXPIRY_INVALID",
            ) <= now:
                raise OfferFundingConflict("OFFER_FINANCE_DELEGATION_REVOKED_OR_EXPIRED")
            max_delegation = _amount(decision.get("delegated_limit_minor"), "OFFER_FINANCE_DELEGATION_LIMIT_REQUIRED", positive=True)
            if max_delegation > _amount(
                delegation.get("delegated_limit_minor"),
                "OFFER_FINANCE_CURRENT_DELEGATION_LIMIT_INVALID", positive=True,
            ):
                raise OfferFundingConflict("OFFER_FINANCE_DELEGATION_LIMIT_REVOKED")
            lower = _amount(policy.get("base_annual_min_minor"), "OFFER_FINANCE_BAND_MIN_REQUIRED", positive=True)
            upper = _amount(policy.get("base_annual_max_minor"), "OFFER_FINANCE_BAND_MAX_REQUIRED", positive=True)
            policy_sha3_512 = sha3_512(json.dumps(
                policy, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            ).encode("utf-8")).hexdigest()
            base, total = annual_employer_cost(offer.terms, policy)
            if lower > upper or base < lower or base > upper:
                raise OfferFundingConflict("OFFER_FINANCE_OUTSIDE_APPROVED_SALARY_BAND")
            if total > max_delegation or total != decision.get("authorized_total_minor"):
                raise OfferFundingConflict("OFFER_FINANCE_COST_NOT_AUTHORIZED")
            available = _amount(allocation.get("available_minor"), "OFFER_FINANCE_BALANCE_INVALID")
            fte = _amount(allocation.get("available_fte"), "OFFER_FINANCE_FTE_BALANCE_INVALID")
            if available < total or fte < 1:
                raise OfferFundingConflict("OFFER_FINANCE_CAPACITY_EXHAUSTED")
            updated = self.allocations.find_one_and_update({
                "tenant_id": tenant, "allocation_id": allocation_id,
                "requisition_id": requisition_id, "status": "APPROVED",
                "revision": allocation.get("revision"),
                "available_minor": {"$gte": total},
                "available_fte": {"$gte": 1},
            }, {"$inc": {"available_minor": -total, "available_fte": -1, "revision": 1}},
                session=session, return_document=ReturnDocument.AFTER)
            if updated is None:
                raise OfferFundingConflict("OFFER_FINANCE_CONCURRENT_CAPACITY_CONFLICT")
            evidence = {
                **scope, "requisition_id": requisition_id,
                "allocation_id": allocation_id, "offer_revision": offer.revision,
                "currency": offer.terms.currency, "base_annual_minor": base,
                "reserved_total_minor": total, "reserved_fte": 1,
                "policy_version": allocation["policy_version"],
                "compensation_policy_sha3_512": policy_sha3_512,
                "finance_approver_principal_id": finance,
                "checker_principal_id": checker,
                "finance_approval_id": _id(decision.get("approval_id"), "OFFER_FINANCE_APPROVAL_ID_REQUIRED"),
                "status": "RESERVED", "revision": 1, "reserved_at": now,
            }
            self.reservations.insert_one(evidence, session=session)
            self._event(evidence=evidence, action="RESERVED", occurred_at=now, session=session)
            return evidence
        except OfferFundingError:
            raise
        except DuplicateKeyError as error:
            raise OfferFundingConflict("OFFER_FINANCE_CONCURRENT_RESERVATION_CONFLICT") from error
        except PyMongoError as error:
            # Mongo with_transaction must see the original transient label
            # and restart the ENTIRE source+Finance decision transaction.
            if error.has_error_label("TransientTransactionError") or error.has_error_label("UnknownTransactionCommitResult"):
                raise
            raise OfferFundingError("OFFER_FINANCE_PERSISTENCE_UNAVAILABLE") from error

    def require_active(
        self, *, tenant_id: str, offer: Any, session: Any, occurred_at: datetime,
    ) -> dict[str, Any]:
        """Admit dispatch only with a current reserved financial commitment.

        Existing approved offers without reservation remain blocked. Finance
        approval revocation or expiry prevents subsequent legal dispatch.
        No additional funds or FTE are reserved by this read-only gate.
        """
        tenant = _id(tenant_id, "OFFER_FINANCE_TENANT_INVALID")
        now = _time(occurred_at, "OFFER_FINANCE_TIMESTAMP_REQUIRED")
        if session is None:
            raise OfferFundingError("OFFER_FINANCE_TRANSACTION_REQUIRED")
        if offer.tenant_id != tenant or offer.status.value != "APPROVED":
            raise OfferFundingConflict("OFFER_FINANCE_APPROVED_SOURCE_REQUIRED")
        scope = {"tenant_id": tenant, "offer_id": _id(offer.offer_id, "OFFER_FINANCE_OFFER_INVALID")}
        try:
            row = self.reservations.find_one({**scope, "status": "RESERVED"}, session=session)
            if row is None or row.get("offer_revision") != offer.revision - 1:
                raise OfferFundingConflict("OFFER_FINANCE_ACTIVE_RESERVATION_REQUIRED")
            approval = self.decisions.find_one({
                **scope, "offer_revision": row["offer_revision"],
                "allocation_id": row["allocation_id"], "status": "APPROVED",
            }, session=session)
            if approval is None:
                raise OfferFundingConflict("OFFER_FINANCE_APPROVAL_REVOKED")
            delegation = self.delegations.find_one({
                "tenant_id": tenant,
                "delegation_id": approval.get("delegation_reference"),
                "controller_principal_id": approval.get("approver_principal_id"),
                "currency": row.get("currency"), "status": "ACTIVE",
            }, session=session)
            if delegation is None or _persisted_utc(
                delegation.get("valid_until"), "OFFER_FINANCE_DELEGATION_EXPIRY_INVALID",
            ) <= now:
                raise OfferFundingConflict("OFFER_FINANCE_DELEGATION_REVOKED_OR_EXPIRED")
            if _persisted_utc(approval.get("valid_until"), "OFFER_FINANCE_DECISION_EXPIRY_INVALID") <= now:
                raise OfferFundingConflict("OFFER_FINANCE_DECISION_EXPIRED")
            allocation = self.allocations.find_one({
                "tenant_id": tenant, "allocation_id": row["allocation_id"],
                "requisition_id": row["requisition_id"], "status": "APPROVED",
            }, session=session)
            if allocation is None or allocation.get("policy_version") != row.get("policy_version"):
                raise OfferFundingConflict("OFFER_FINANCE_ALLOCATION_REVOKED")
            if _persisted_utc(allocation.get("valid_until"), "OFFER_FINANCE_ALLOCATION_EXPIRY_INVALID") <= now:
                raise OfferFundingConflict("OFFER_FINANCE_ALLOCATION_EXPIRED")
            current_policy = allocation.get("compensation_policy")
            if not isinstance(current_policy, dict):
                raise OfferFundingConflict("OFFER_FINANCE_COMPENSATION_POLICY_REQUIRED")
            current_hash = sha3_512(json.dumps(
                current_policy, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            ).encode("utf-8")).hexdigest()
            if current_hash != row.get("compensation_policy_sha3_512"):
                raise OfferFundingConflict("OFFER_FINANCE_POLICY_CHANGED_AFTER_RESERVATION")
            if approval.get("currency") != row.get("currency") or offer.terms.currency != row.get("currency"):
                raise OfferFundingConflict("OFFER_FINANCE_CURRENCY_MISMATCH")
            return {key: value for key, value in row.items() if key != "_id"}
        except OfferFundingError:
            raise
        except PyMongoError as error:
            # Mongo with_transaction must see the original transient label
            # and restart the ENTIRE source+Finance decision transaction.
            if error.has_error_label("TransientTransactionError") or error.has_error_label("UnknownTransactionCommitResult"):
                raise
            raise OfferFundingError("OFFER_FINANCE_PERSISTENCE_UNAVAILABLE") from error

    def release(
        self, *, tenant_id: str, offer_id: str, session: Any, occurred_at: datetime,
    ) -> dict[str, Any]:
        """Release reserved FTE and budget only after canonical terminal offer truth.

        A second release is a no-op, but a pending/accepted/draft offer can never
        release funds. The source offer must be read in the same transaction.
        """
        tenant = _id(tenant_id, "OFFER_FINANCE_TENANT_INVALID")
        identity = _id(offer_id, "OFFER_FINANCE_OFFER_INVALID")
        now = _time(occurred_at, "OFFER_FINANCE_TIMESTAMP_REQUIRED")
        if session is None:
            raise OfferFundingError("OFFER_FINANCE_TRANSACTION_REQUIRED")
        scope = {"tenant_id": tenant, "offer_id": identity}
        try:
            offer = self.offers.find_one(scope, session=session)
            if offer is None or offer.get("status") not in TERMINAL_RELEASE_STATUSES:
                raise OfferFundingConflict("OFFER_FINANCE_TERMINAL_SOURCE_REQUIRED")
            reservation = self.reservations.find_one(scope, session=session)
            if reservation is None:
                raise OfferFundingConflict("OFFER_FINANCE_RESERVATION_NOT_FOUND")
            if reservation.get("status") == "RELEASED":
                return {key: value for key, value in reservation.items() if key != "_id"}
            if reservation.get("status") != "RESERVED":
                raise OfferFundingConflict("OFFER_FINANCE_RESERVATION_STATE_INVALID")
            updated = self.reservations.find_one_and_update({
                **scope, "status": "RESERVED", "revision": reservation.get("revision"),
            }, {"$set": {"status": "RELEASED", "released_at": now, "terminal_offer_status": offer["status"]},
                "$inc": {"revision": 1}}, session=session, return_document=ReturnDocument.AFTER)
            if updated is None:
                raise OfferFundingConflict("OFFER_FINANCE_CONCURRENT_RELEASE_CONFLICT")
            allocation_scope = {
                "tenant_id": tenant, "allocation_id": reservation["allocation_id"],
                "requisition_id": reservation["requisition_id"],
            }
            original_allocation = self.allocations.find_one(allocation_scope, session=session)
            if original_allocation is None:
                raise OfferFundingError("OFFER_FINANCE_ALLOCATION_RELEASE_UNAVAILABLE")
            budget_ceiling = _amount(original_allocation.get("approved_budget_minor"), "OFFER_FINANCE_APPROVED_BUDGET_REQUIRED", positive=True)
            fte_ceiling = _amount(original_allocation.get("authorized_fte"), "OFFER_FINANCE_AUTHORIZED_FTE_REQUIRED", positive=True)
            if (_amount(original_allocation.get("available_minor"), "OFFER_FINANCE_BALANCE_INVALID") + reservation["reserved_total_minor"] > budget_ceiling
                or _amount(original_allocation.get("available_fte"), "OFFER_FINANCE_FTE_BALANCE_INVALID") + reservation["reserved_fte"] > fte_ceiling):
                raise OfferFundingError("OFFER_FINANCE_RELEASE_OVERFLOW")
            allocation = self.allocations.find_one_and_update(
                {**allocation_scope,
                 "revision": original_allocation.get("revision"),
                 "available_minor": {"$lte": budget_ceiling - reservation["reserved_total_minor"]},
                 "available_fte": {"$lte": fte_ceiling - reservation["reserved_fte"]}},
                {"$inc": {
                    "available_minor": reservation["reserved_total_minor"],
                    "available_fte": reservation["reserved_fte"], "revision": 1,
                }}, session=session, return_document=ReturnDocument.AFTER,
            )
            if allocation is None:
                raise OfferFundingError("OFFER_FINANCE_ALLOCATION_RELEASE_UNAVAILABLE")
            evidence = {key: value for key, value in updated.items() if key != "_id"}
            self._event(evidence=evidence, action="RELEASED", occurred_at=now, session=session)
            return evidence
        except OfferFundingError:
            raise
        except PyMongoError as error:
            # Mongo with_transaction must see the original transient label
            # and restart the ENTIRE source+Finance decision transaction.
            if error.has_error_label("TransientTransactionError") or error.has_error_label("UnknownTransactionCommitResult"):
                raise
            raise OfferFundingError("OFFER_FINANCE_PERSISTENCE_UNAVAILABLE") from error

    def _event(self, *, evidence: dict[str, Any], action: str,
               occurred_at: datetime, session: Any) -> None:
        """Append an exact-tenant SHA3-512 event in the caller's transaction."""
        canonical = {
            "tenant_id": evidence["tenant_id"], "offer_id": evidence["offer_id"],
            "reservation_revision": evidence["revision"], "action": action,
            "reserved_total_minor": evidence["reserved_total_minor"],
            "reserved_fte": evidence["reserved_fte"], "currency": evidence["currency"],
            "allocation_id": evidence["allocation_id"],
            "occurred_at": occurred_at.isoformat(),
        }
        digest = sha3_512(json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        self.events.insert_one({
            **canonical, "event_id": digest, "fingerprint_sha3_512": digest,
        }, session=session)


# ARTIFACT: tools/eos/saas/hr/offer_finance_commitments.py
# VERSION: v1.3.1-HR18-FULL-TRANSACTION-WRITE-CONFLICT-RETRY
# AUTHORITY BOUNDARY: Only independently authorized Finance approval evidence
#                     can fund an approved offer; no Finance grants are minted.
# TENANT POSTURE: Exact tenant for every allocation, decision, offer and event.
# FAIL-CLOSED POSTURE: Missing policy, funds, FTE, permission or transaction denies.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; this records no payment.
# END OF WILSY OS SOVEREIGN ARTIFACT
