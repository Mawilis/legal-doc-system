"""TITLE: WILSY EOS policy-routed employment offer approval work graph.
VERSION: v1.0.0-HR10-OFFER-CHECKER-ROUTING
AUTHORITY: WILSY OS Core Governance.
EPITOME: Bind pending offer decisions to an explicit institutional checker
         capacity, immutable route events and source-revision-safe completion.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_approval_work_graph.py
COLLABORATION / OWNERSHIP: Existing hiring offer submit/decision source
    commands compose this graph inside their MongoDB snapshot transaction.
CERTIFICATION / UPDATE DATE: 2026-11-29.
CHANGELOG:
  v1.0.0-HR10-OFFER-CHECKER-ROUTING — Adds a fixed versioned baseline checker
  policy, source-atomic pending work and route completion with legacy adoption.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Graph contains no offer terms, candidate profile,
    compensation, identity documents or decision text. Reason stored as digest.
TENANT BOUNDARY: Every routing read, event and transition includes exact tenant.
AUTHORITY BOUNDARY: This does not grant IAM or approve offers. Source offer
    transitions retain independent EOS submit/decide capabilities and maker-checker.
FINANCIAL AUTHORITY BOUNDARY: No remuneration execution, payroll or settlement.
TRANSACTION BOUNDARY: All graph writes share the source-owned MongoDB
    transaction. Missing or divergent graph evidence fails closed.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_256, sha3_512
import re
from typing import Any

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

from tools.eos.auth.workspace_bootstrap_projection import WILSY_COMPANY_TENANT_ID

VERSION = "v1.0.0-HR10-OFFER-CHECKER-ROUTING"
POLICY_VERSION = "WILSY-HR-OFFER-CHECKER/V1"
COLLECTION = "wilsy_hr_offer_approval_work"
EVENT_COLLECTION = "wilsy_hr_offer_approval_work_events"
_GRAPH_ID = re.compile(r"^OAW-[A-F0-9]{32}$")


class OfferApprovalGraphError(RuntimeError):
    """Stable source-privacy-preserving graph integrity failure."""

    def __init__(self, code: str) -> None:
        """Record an institutional code, never candidate or compensation data."""
        self.code = code
        super().__init__(code)


class OfferApprovalGraphConflict(OfferApprovalGraphError):
    """Conflict with source revision, capacity or concurrent graph decision."""


def _scope(value: object, code: str) -> str:
    """Require one canonical nonempty scoped identity."""
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > 240:
        raise OfferApprovalGraphError(code)
    return value


def _tx(session: object) -> object:
    """Require the owning hiring source's Mongo transaction."""
    if session is None:
        raise OfferApprovalGraphError("OFFER_WORK_GRAPH_TRANSACTION_REQUIRED")
    return session


def policy_capacity(tenant_id: str) -> str:
    """Route canonical WILSY employer offers to Owner, others to HR Director.

    This first governed policy has one independent checker. It deliberately
    sets no compensation threshold, no automated ranking, and no IAM grant.
    """
    tenant = _scope(tenant_id, "OFFER_WORK_GRAPH_TENANT_INVALID")
    return "tenant_owner" if tenant == WILSY_COMPANY_TENANT_ID else "tenant_hr_director"


def _approval_id(tenant_id: str, offer_id: str) -> str:
    """Return a stable opaque identity across retries and graph reconciliation."""
    return "OAW-" + sha3_256((tenant_id + "\x00" + offer_id).encode("utf-8")).hexdigest()[:32].upper()


class OfferApprovalWorkGraph:
    """Persist offer decision work without becoming a second approval authority."""

    __slots__ = ("_current", "_events")

    def __init__(self, current: Any, events: Any) -> None:
        """Bind tenant-first current work and immutable evidence collections."""
        if current is None or events is None:
            raise OfferApprovalGraphError("OFFER_WORK_GRAPH_COLLECTION_UNAVAILABLE")
        self._current, self._events = current, events

    @staticmethod
    def ensure_indexes(current: Any, events: Any) -> None:
        """Enforce single route per source offer and one event per source revision."""
        try:
            current.create_index(
                [("tenant_id", ASCENDING), ("offer_id", ASCENDING)],
                unique=True, name="uq_offer_work_tenant_offer",
            )
            current.create_index(
                [("tenant_id", ASCENDING), ("status", ASCENDING), ("approver_capacity", ASCENDING),
                 ("submitted_at", ASCENDING), ("approval_id", ASCENDING)],
                name="ix_offer_work_pending_by_capacity",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("offer_id", ASCENDING), ("action", ASCENDING)],
                unique=True, name="uq_offer_work_source_action",
            )
        except PyMongoError as error:
            raise OfferApprovalGraphError("OFFER_WORK_GRAPH_INDEX_UNAVAILABLE") from error

    def submitted(
        self, *, tenant_id: str, offer_id: str, source_revision: int,
        maker_principal_id: str, occurred_at: datetime, session: object,
        legacy_reconciled: bool = False,
    ) -> dict[str, object]:
        """Record one pending checker work edge with exact source submission.

        Existing submitted offers may be adopted only during an independently
        authorized source decision, using the offer's real submission time.
        """
        tx = _tx(session)
        tenant = _scope(tenant_id, "OFFER_WORK_GRAPH_TENANT_INVALID")
        offer = _scope(offer_id, "OFFER_WORK_GRAPH_OFFER_INVALID")
        maker = _scope(maker_principal_id, "OFFER_WORK_GRAPH_MAKER_INVALID")
        if type(source_revision) is not int or source_revision != 2:
            raise OfferApprovalGraphError("OFFER_WORK_GRAPH_SUBMISSION_REVISION_INVALID")
        if not isinstance(occurred_at, datetime) or occurred_at.tzinfo is None:
            raise OfferApprovalGraphError("OFFER_WORK_GRAPH_TIME_INVALID")
        capacity = policy_capacity(tenant)
        approval_id = _approval_id(tenant, offer)
        now = datetime.now(timezone.utc)
        record = {
            "tenant_id": tenant, "offer_id": offer, "approval_id": approval_id,
            "source_revision": source_revision, "status": "PENDING",
            "maker_principal_id": maker, "approver_capacity": capacity,
            "policy_id": POLICY_VERSION, "work_id": "offer-approval:" + approval_id,
            "submitted_at": occurred_at.astimezone(timezone.utc),
            "recorded_at": now, "origin": (
                "LEGACY_RECONCILED_ON_DECISION" if legacy_reconciled
                else "SOURCE_SUBMISSION"
            ),
            "step": 1, "step_count": 1,
        }
        try:
            self._current.insert_one(dict(record), session=tx)
            self._events.insert_one({
                "tenant_id": tenant, "offer_id": offer, "approval_id": approval_id,
                "action": "OFFER_APPROVAL_ROUTED", "source_revision": source_revision,
                "actor_principal_id": maker, "policy_id": POLICY_VERSION,
                "approver_capacity": capacity, "recorded_at": now,
                "origin": record["origin"],
            }, session=tx)
        except DuplicateKeyError as error:
            raise OfferApprovalGraphConflict("OFFER_WORK_GRAPH_ALREADY_ROUTED") from error
        except PyMongoError as error:
            raise OfferApprovalGraphError("OFFER_WORK_GRAPH_WRITE_UNAVAILABLE") from error
        return record

    def decided(
        self, *, tenant_id: str, offer_id: str, source_revision: int,
        maker_principal_id: str, checker_principal_id: str,
        checker_business_role: str | None, approved: bool, reason: str,
        original_submitted_at: datetime, session: object,
    ) -> None:
        """Complete the pending route only with the designated checker capacity.

        Existing legacy submitted source records are adopted and completed
        atomically with the actual offer decision. Source makes the decision;
        this graph only verifies and records the matching routed work.
        """
        tx = _tx(session)
        tenant = _scope(tenant_id, "OFFER_WORK_GRAPH_TENANT_INVALID")
        offer = _scope(offer_id, "OFFER_WORK_GRAPH_OFFER_INVALID")
        maker = _scope(maker_principal_id, "OFFER_WORK_GRAPH_MAKER_INVALID")
        checker = _scope(checker_principal_id, "OFFER_WORK_GRAPH_CHECKER_INVALID")
        if type(source_revision) is not int or source_revision != 3:
            raise OfferApprovalGraphError("OFFER_WORK_GRAPH_DECISION_REVISION_INVALID")
        expected_capacity = policy_capacity(tenant)
        if checker_business_role != expected_capacity:
            raise OfferApprovalGraphConflict("OFFER_WORK_GRAPH_CHECKER_CAPACITY_DENIED")
        # The canonical WILSY employer's Owner is the designated offer
        # approver. For the organisation's first-hire workflow, the Owner may
        # also have prepared the offer; this is an explicit compensating
        # Owner review, not a claim of independent maker-checker separation.
        # Customer tenants retain strict distinct-principal maker/checker.
        owner_compensating_review = (
            maker == checker
            and tenant == WILSY_COMPANY_TENANT_ID
            and checker_business_role == "tenant_owner"
        )
        if maker == checker and not owner_compensating_review:
            raise OfferApprovalGraphConflict("OFFER_WORK_GRAPH_MAKER_CHECKER_DENIED")
        if type(approved) is not bool or not isinstance(reason, str) or not reason.strip():
            raise OfferApprovalGraphError("OFFER_WORK_GRAPH_DECISION_INVALID")
        try:
            current = self._current.find_one(
                {"tenant_id": tenant, "offer_id": offer}, session=tx,
            )
            if current is None:
                self.submitted(
                    tenant_id=tenant, offer_id=offer, source_revision=2,
                    maker_principal_id=maker, occurred_at=original_submitted_at,
                    session=tx, legacy_reconciled=True,
                )
                current = self._current.find_one(
                    {"tenant_id": tenant, "offer_id": offer}, session=tx,
                )
            if (
                current is None or current.get("approval_id") != _approval_id(tenant, offer)
                or current.get("status") != "PENDING"
                or current.get("source_revision") != source_revision - 1
                or current.get("maker_principal_id") != maker
                or current.get("approver_capacity") != expected_capacity
                or current.get("policy_id") != POLICY_VERSION
            ):
                raise OfferApprovalGraphConflict("OFFER_WORK_GRAPH_SOURCE_CONFLICT")
            decided_at = datetime.now(timezone.utc)
            status = "APPROVED" if approved else "REJECTED"
            result = self._current.update_one(
                {"tenant_id": tenant, "offer_id": offer,
                 "source_revision": source_revision - 1, "status": "PENDING",
                 "approver_capacity": expected_capacity},
                {"$set": {
                    "source_revision": source_revision, "status": status,
                    "decided_by_principal_id": checker, "decided_at": decided_at,
                    "reason_sha3_512": sha3_512(reason.encode("utf-8")).hexdigest(),
                    "approval_mode": (
                        "OWNER_COMPENSATING_REVIEW" if owner_compensating_review
                        else "INDEPENDENT_CHECKER"
                    ),
                }}, session=tx,
            )
            if result.matched_count != 1:
                raise OfferApprovalGraphConflict("OFFER_WORK_GRAPH_CONCURRENT_DECISION")
            self._events.insert_one({
                "tenant_id": tenant, "offer_id": offer, "approval_id": current["approval_id"],
                "action": "OFFER_APPROVAL_DECIDED", "source_revision": source_revision,
                "actor_principal_id": checker, "policy_id": POLICY_VERSION,
                "approved": approved, "decided_at": decided_at,
                "approval_mode": (
                    "OWNER_COMPENSATING_REVIEW" if owner_compensating_review
                    else "INDEPENDENT_CHECKER"
                ),
                "reason_sha3_512": sha3_512(reason.encode("utf-8")).hexdigest(),
            }, session=tx)
        except OfferApprovalGraphError:
            raise
        except DuplicateKeyError as error:
            raise OfferApprovalGraphConflict("OFFER_WORK_GRAPH_DUPLICATE_DECISION") from error
        except PyMongoError as error:
            raise OfferApprovalGraphError("OFFER_WORK_GRAPH_DECISION_UNAVAILABLE") from error

    def pending(
        self, *, tenant_id: str, checker_business_role: str | None,
        limit: int, session: object,
    ) -> list[dict[str, object]]:
        """Read only pending work edges addressed to this authenticated capacity.

        This projection contains no offer remuneration, candidate profile or
        reviewer identity; the caller separately validates source state.
        """
        tx = _tx(session)
        tenant = _scope(tenant_id, "OFFER_WORK_GRAPH_TENANT_INVALID")
        if checker_business_role != policy_capacity(tenant):
            raise OfferApprovalGraphConflict("OFFER_WORK_GRAPH_CHECKER_CAPACITY_DENIED")
        if type(limit) is not int or not 1 <= limit <= 100:
            raise OfferApprovalGraphError("OFFER_WORK_GRAPH_LIMIT_INVALID")
        try:
            rows = list(self._current.find(
                {"tenant_id": tenant, "status": "PENDING",
                 "approver_capacity": checker_business_role},
                {"_id": False, "maker_principal_id": False},
                session=tx,
            ).sort([("submitted_at", ASCENDING), ("approval_id", ASCENDING)]).limit(limit + 1))
        except PyMongoError as error:
            raise OfferApprovalGraphError("OFFER_WORK_GRAPH_READ_UNAVAILABLE") from error
        if len(rows) > limit:
            raise OfferApprovalGraphError("OFFER_WORK_GRAPH_PAGE_BOUND_EXCEEDED")
        return rows


__all__ = [
    "VERSION", "POLICY_VERSION", "COLLECTION", "EVENT_COLLECTION",
    "OfferApprovalGraphError", "OfferApprovalGraphConflict", "OfferApprovalWorkGraph",
    "policy_capacity",
]


# ARTIFACT: tools/eos/saas/hr/offer_approval_work_graph.py
# VERSION: v1.0.0-HR10-OFFER-CHECKER-ROUTING
# AUTHORITY BOUNDARY: Offer source remains sole submit and decide authority.
# TENANT POSTURE: Exact tenant, offer and policy checks on every mutation/read.
# FAIL-CLOSED POSTURE: Missing checker capacity, graph evidence and CAS reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS only; no remuneration execution.
# END OF WILSY OS SOVEREIGN ARTIFACT
