"""TITLE: WILSY EOS candidate enrollment tenant-policy registry.
VERSION: v1.0.1-CANDIDATE-POLICY-REVISION-CAS
AUTHORITY: Tenant HR maker/checker policy evidence.
EPITOME: Govern maximum candidate portal enrollment validity without embedding
    an arbitrary duration in the candidate enrollment writer.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_enrollment_policy_registry.py
COLLABORATION / OWNERSHIP: CandidateEnrollmentRegistry and authenticated HR policy controller.
CERTIFICATION / UPDATE DATE: 2026-12-15.
CHANGELOG: v1.0.1-CANDIDATE-POLICY-REVISION-CAS exposes policy collection names while preserving revision and pending maker checks.
HISTORICAL CHANGELOG: v1.0.0 establishes tenant-scoped proposal, independent approval, revision CAS and immutable policy audit.
COMPLIANCE: POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No candidate PII, identity proof, credentials or provider state.
TENANT BOUNDARY: One exact policy per tenant.
AUTHORITY BOUNDARY: Policy maker/checker only; does not enroll candidates or grant IAM.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
TRANSACTION BOUNDARY: Caller-owned Mongo snapshot transaction.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json
import re
from typing import Any, ClassVar, Mapping

from pymongo import ASCENDING, ReturnDocument
from pymongo.errors import DuplicateKeyError, PyMongoError

VERSION = "v1.0.1-CANDIDATE-POLICY-REVISION-CAS"
COLLECTION = "hr_candidate_enrollment_policies"
EVENT_COLLECTION = "hr_candidate_enrollment_policy_events"


class CandidateEnrollmentPolicyError(RuntimeError):
    """Stable code-only policy persistence or authority refusal."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class CandidateEnrollmentPolicyConflict(CandidateEnrollmentPolicyError):
    """Stale revision, duplicate proposal or maker/checker conflict."""


def _ident(value: Any, label: str) -> str:
    if not isinstance(value, str) or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}", value) is None:
        raise CandidateEnrollmentPolicyError("CANDIDATE_ENROLLMENT_POLICY_" + label + "_INVALID")
    return value


def _utc(value: Any, label: str, *, persisted: bool = False) -> datetime:
    if not isinstance(value, datetime):
        raise CandidateEnrollmentPolicyError("CANDIDATE_ENROLLMENT_POLICY_" + label + "_INVALID")
    if value.tzinfo is None or value.utcoffset() is None:
        if not persisted:
            raise CandidateEnrollmentPolicyError("CANDIDATE_ENROLLMENT_POLICY_" + label + "_INVALID")
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


class CandidateEnrollmentPolicyRegistry:
    """Store active tenant policy separately from the next pending revision."""

    COLLECTION: ClassVar[str] = COLLECTION
    EVENT_COLLECTION: ClassVar[str] = EVENT_COLLECTION

    def __init__(self, policies: Any, events: Any) -> None:
        if policies is None or events is None:
            raise CandidateEnrollmentPolicyError("CANDIDATE_ENROLLMENT_POLICY_SOURCE_UNAVAILABLE")
        self.policies, self.events = policies, events

    @staticmethod
    def ensure_indexes(policies: Any, events: Any) -> None:
        """Install deterministic unique tenant and audit keys before opening transactions."""
        policies.create_index([("tenant_id", ASCENDING)], unique=True,
                              name="uq_candidate_enrollment_policy_tenant")
        events.create_index([("tenant_id", ASCENDING), ("revision", ASCENDING)],
                            unique=True, name="uq_candidate_enrollment_policy_event_revision")

    def _event(self, row: Mapping[str, Any], actor: str, action: str,
               session: Any) -> None:
        payload = {
            "tenant_id": row["tenant_id"], "revision": row["revision"],
            "actor_principal_id": actor, "action": action,
            "pending": row.get("pending"), "active": row.get("active"),
        }
        fingerprint = sha3_512(json.dumps(
            payload, sort_keys=True, separators=(",", ":"), default=str,
        ).encode()).hexdigest()
        self.events.insert_one({
            **payload, "fingerprint": fingerprint,
            "occurred_at": datetime.now(timezone.utc),
        }, session=session)

    def propose(self, *, tenant_id: str, actor_id: str, max_validity_days: int,
                policy_valid_from: datetime, policy_valid_until: datetime,
                reason: str, expected_revision: int | None, session: Any) -> dict[str, Any]:
        """Record a revision-fenced tenant validity proposal and event in the caller snapshot."""
        if session is None or not session.in_transaction:
            raise CandidateEnrollmentPolicyError("CANDIDATE_ENROLLMENT_POLICY_TRANSACTION_REQUIRED")
        tenant, actor = _ident(tenant_id, "TENANT"), _ident(actor_id, "ACTOR")
        if type(max_validity_days) is not int or not 1 <= max_validity_days <= 3650:
            raise CandidateEnrollmentPolicyError("CANDIDATE_ENROLLMENT_POLICY_MAX_DAYS_INVALID")
        start, end = _utc(policy_valid_from, "VALID_FROM"), _utc(policy_valid_until, "VALID_UNTIL")
        now = datetime.now(timezone.utc)
        if not start <= now < end:
            raise CandidateEnrollmentPolicyError("CANDIDATE_ENROLLMENT_POLICY_WINDOW_INVALID")
        if not isinstance(reason, str) or not 12 <= len(reason.strip()) <= 1000:
            raise CandidateEnrollmentPolicyError("CANDIDATE_ENROLLMENT_POLICY_REASON_INVALID")
        current = self.policies.find_one({"tenant_id": tenant}, session=session)
        if current is None:
            if expected_revision is not None:
                raise CandidateEnrollmentPolicyConflict("CANDIDATE_ENROLLMENT_POLICY_STALE_REVISION")
            row = {
                "tenant_id": tenant, "revision": 1, "active": None,
                "pending": {
                    "max_validity_days": max_validity_days,
                    "valid_from": start, "valid_until": end,
                    "maker_principal_id": actor, "reason": reason.strip(),
                    "proposed_at": now,
                },
                "created_at": now, "updated_at": now,
            }
            try:
                self.policies.insert_one(row, session=session)
            except DuplicateKeyError as error:
                raise CandidateEnrollmentPolicyConflict("CANDIDATE_ENROLLMENT_POLICY_CONCURRENT_PROPOSAL") from error
            self._event(row, actor, "PROPOSE", session)
            return {key: value for key, value in row.items() if key != "_id"}
        if type(expected_revision) is not int or current.get("revision") != expected_revision:
            raise CandidateEnrollmentPolicyConflict("CANDIDATE_ENROLLMENT_POLICY_STALE_REVISION")
        if current.get("pending") is not None:
            raise CandidateEnrollmentPolicyConflict("CANDIDATE_ENROLLMENT_POLICY_PENDING_EXISTS")
        row = self.policies.find_one_and_update(
            {"tenant_id": tenant, "revision": expected_revision, "pending": None},
            {"$set": {
                "pending": {
                    "max_validity_days": max_validity_days,
                    "valid_from": start, "valid_until": end,
                    "maker_principal_id": actor, "reason": reason.strip(),
                    "proposed_at": now,
                }, "updated_at": now,
            }, "$inc": {"revision": 1}},
            return_document=ReturnDocument.AFTER, session=session,
        )
        if row is None:
            raise CandidateEnrollmentPolicyConflict("CANDIDATE_ENROLLMENT_POLICY_STALE_REVISION")
        self._event(row, actor, "PROPOSE", session)
        return {key: value for key, value in row.items() if key != "_id"}

    def approve(self, *, tenant_id: str, actor_id: str, expected_revision: int,
                decision: str, reason: str, session: Any) -> dict[str, Any]:
        """Decide the pending tenant policy independently without replacing valid policy on rejection."""
        if session is None or not session.in_transaction:
            raise CandidateEnrollmentPolicyError("CANDIDATE_ENROLLMENT_POLICY_TRANSACTION_REQUIRED")
        tenant, actor = _ident(tenant_id, "TENANT"), _ident(actor_id, "ACTOR")
        if type(expected_revision) is not int or expected_revision < 1:
            raise CandidateEnrollmentPolicyError("CANDIDATE_ENROLLMENT_POLICY_REVISION_INVALID")
        if decision not in {"APPROVE", "REJECT"}:
            raise CandidateEnrollmentPolicyError("CANDIDATE_ENROLLMENT_POLICY_DECISION_INVALID")
        if not isinstance(reason, str) or not 12 <= len(reason.strip()) <= 1000:
            raise CandidateEnrollmentPolicyError("CANDIDATE_ENROLLMENT_POLICY_REASON_INVALID")
        current = self.policies.find_one({
            "tenant_id": tenant, "revision": expected_revision,
            "pending": {"$ne": None},
        }, session=session)
        if not isinstance(current, dict):
            raise CandidateEnrollmentPolicyConflict("CANDIDATE_ENROLLMENT_POLICY_DECISION_STALE")
        pending = current["pending"]
        if actor == pending["maker_principal_id"]:
            raise CandidateEnrollmentPolicyConflict("CANDIDATE_ENROLLMENT_POLICY_MAKER_CHECKER_REQUIRED")
        now = datetime.now(timezone.utc)
        if decision == "APPROVE":
            start, end = _utc(pending["valid_from"], "VALID_FROM", persisted=True), _utc(pending["valid_until"], "VALID_UNTIL", persisted=True)
            if not start <= now < end:
                raise CandidateEnrollmentPolicyConflict("CANDIDATE_ENROLLMENT_POLICY_WINDOW_EXPIRED")
            active = {
                "max_validity_days": pending["max_validity_days"],
                "valid_from": start, "valid_until": end,
                "maker_principal_id": pending["maker_principal_id"],
                "checker_principal_id": actor, "approved_at": now,
                "reason": reason.strip(), "proposal_reason": pending["reason"],
            }
            status = "APPROVED"
        else:
            active = current.get("active")
            status = "REJECTED"
        row = self.policies.find_one_and_update(
            {"tenant_id": tenant, "revision": expected_revision,
             "pending.maker_principal_id": pending["maker_principal_id"]},
            {"$set": {"active": active, "pending": None,
                      "last_decision": status, "updated_at": now},
             "$inc": {"revision": 1}},
            return_document=ReturnDocument.AFTER, session=session,
        )
        if row is None:
            raise CandidateEnrollmentPolicyConflict("CANDIDATE_ENROLLMENT_POLICY_DECISION_CONFLICT")
        self._event(row, actor, status, session)
        return {key: value for key, value in row.items() if key != "_id"}

    def current(self, *, tenant_id: str, session: Any,
                now: datetime | None = None) -> dict[str, Any]:
        """Require an independently approved, current tenant policy in the caller transaction."""
        tenant = _ident(tenant_id, "TENANT")
        if session is None:
            raise CandidateEnrollmentPolicyError("CANDIDATE_ENROLLMENT_POLICY_TRANSACTION_REQUIRED")
        row = self.policies.find_one({"tenant_id": tenant}, session=session)
        if not isinstance(row, dict) or not isinstance(row.get("active"), dict):
            raise CandidateEnrollmentPolicyError("CANDIDATE_ENROLLMENT_POLICY_NOT_APPROVED")
        instant = _utc(now or datetime.now(timezone.utc), "CLOCK")
        active = row["active"]
        if not _utc(active["valid_from"], "VALID_FROM", persisted=True) <= instant < _utc(active["valid_until"], "VALID_UNTIL", persisted=True):
            raise CandidateEnrollmentPolicyError("CANDIDATE_ENROLLMENT_POLICY_NOT_CURRENT")
        return {
            "tenant_id": tenant, "revision": row["revision"],
            "max_validity_days": active["max_validity_days"],
            "policy_valid_until": _utc(active["valid_until"], "VALID_UNTIL", persisted=True),
            "approved_by_principal_id": active["checker_principal_id"],
        }


# ARTIFACT: tools/eos/saas/hr/candidate_enrollment_policy_registry.py
# VERSION: v1.0.1-CANDIDATE-POLICY-REVISION-CAS
# AUTHORITY BOUNDARY: Active policy only after independent checker approval.
# TENANT POSTURE: Exact tenant and revision CAS; immutable event history.
# FAIL-CLOSED POSTURE: No active policy means candidate enrollment approval is denied.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
