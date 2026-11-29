"""TITLE: WILSY EOS governed pre-employment onboarding preparation registry.
VERSION: v1.0.0-HR11-NONADMISSION-PREPARATION
AUTHORITY: WILSY OS Core Governance.
EPITOME: Track source-approved employment offer preparation actions without
         treating the plan, attestations or checklist as employee admission.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/onboarding_preparation_registry.py
COLLABORATION / OWNERSHIP: Hiring lifecycle router checks authorized offer and
    candidate source status. This registry owns exact-tenant preparation only.
CERTIFICATION / UPDATE DATE: 2026-11-29.
CHANGELOG:
  v1.0.0-HR11-NONADMISSION-PREPARATION — Adds tenant-bound immutable checklist
  evidence, optimistic revision control and explicit blocked admission gates.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No applicant names, contacts, identity documents,
    salary, signed offer bytes or free-text attestations in the plan/event.
TENANT BOUNDARY: All planning writes and reads are exact-tenant, offer scoped.
AUTHORITY BOUNDARY: No identity proof, offer acceptance, employee, global
    principal, membership, access role, payroll or employment admission.
FINANCIAL AUTHORITY BOUNDARY: No payroll execution, payment or settlement.
TRANSACTION BOUNDARY: Caller owns Mongo snapshot transaction; plan state and
    immutable event append occur together with majority write concern.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_256, sha3_512
import hmac
import json
import re
from typing import Any, Mapping

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

VERSION = "v1.0.0-HR11-NONADMISSION-PREPARATION"
SCHEMA = "wilsy.hr.onboarding_preparation.v1"
COLLECTION = "wilsy_hr_onboarding_preparation"
EVENT_COLLECTION = "wilsy_hr_onboarding_preparation_events"
PREPARATION_TASKS = (
    "WORKPLACE_READINESS", "EQUIPMENT_READINESS", "ORIENTATION_SCHEDULED",
)
ADMISSION_GATES = (
    "CANDIDATE_IDENTITY_PROOF", "SIGNED_OFFER_ACCEPTANCE", "EMPLOYEE_ADMISSION_AUTHORITY",
)
_PLAN_ID = re.compile(r"^ONB-[A-F0-9]{32}$")
_SHA = re.compile(r"^[a-f0-9]{128}$")


class OnboardingPreparationError(RuntimeError):
    """Return stable non-personal-data source errors for gated preparation."""

    def __init__(self, code: str) -> None:
        """Keep applicant data and operator reason out of error values."""
        self.code = code
        super().__init__(code)


class OnboardingPreparationConflict(OnboardingPreparationError):
    """Reject stale revision, divergent replay or duplicate preparation commands."""


class OnboardingPreparationNotFound(OnboardingPreparationError):
    """Hide missing and cross-tenant plan references behind one outcome."""


def _scope(value: object, code: str) -> str:
    """Validate nonempty, canonical, bounded source identities."""
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > 240:
        raise OnboardingPreparationError(code)
    return value


def _session(value: object) -> object:
    """Reject operations without caller-owned transactional custody."""
    if value is None:
        raise OnboardingPreparationError("ONBOARDING_TRANSACTION_REQUIRED")
    return value


def _hash(value: Mapping[str, object]) -> str:
    """Hash canonical non-PII preparation records and event payloads."""
    return sha3_512(json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")).hexdigest()


def _id(tenant_id: str, offer_id: str) -> str:
    """Issue deterministic opaque plan identity scoped to exact tenant and offer."""
    return "ONB-" + sha3_256(
        (tenant_id + "\x00" + offer_id).encode("utf-8"),
    ).hexdigest()[:32].upper()


def _seal(record: dict[str, Any]) -> dict[str, Any]:
    """Return a sealed plan record with no unsupported admission projection."""
    return {**record, "fingerprint": _hash(record)}


def _verify(row: dict[str, Any]) -> dict[str, Any]:
    """Verify exact stored schema, revision, task states and fingerprint."""
    if not isinstance(row, dict) or set(row) != {
        "tenant_id", "plan_id", "offer_id", "candidate_id",
        "source_offer_revision", "source_offer_fingerprint",
        "created_by_principal_id", "created_at", "updated_at",
        "revision", "status", "tasks", "admission_gates", "schema",
        "version", "fingerprint",
    }:
        raise OnboardingPreparationError("ONBOARDING_RECORD_CORRUPT")
    if (
        row["schema"] != SCHEMA or row["version"] != VERSION
        or not isinstance(row["plan_id"], str) or _PLAN_ID.fullmatch(row["plan_id"]) is None
        or row["status"] != "PREPARATION_ONLY"
        or type(row["revision"]) is not int or row["revision"] < 1
        or not isinstance(row["source_offer_fingerprint"], str)
        or _SHA.fullmatch(row["source_offer_fingerprint"]) is None
        or not isinstance(row["tasks"], dict)
        or set(row["tasks"]) != set(PREPARATION_TASKS)
        or any(v not in ("PENDING", "CONFIRMED") for v in row["tasks"].values())
        or row["admission_gates"] != {gate: "BLOCKED" for gate in ADMISSION_GATES}
    ):
        raise OnboardingPreparationError("ONBOARDING_RECORD_CORRUPT")
    fingerprint = row["fingerprint"]
    data = {field: value for field, value in row.items() if field != "fingerprint"}
    if not isinstance(fingerprint, str) or not hmac.compare_digest(fingerprint, _hash(data)):
        raise OnboardingPreparationError("ONBOARDING_RECORD_FINGERPRINT_MISMATCH")
    return {**row, "admission_ready": False}


class OnboardingPreparationRegistry:
    """Source-bound preparation plan and immutable operational attestations."""

    __slots__ = ("_current", "_events")

    def __init__(self, current: Any, events: Any) -> None:
        """Bind tenant-owned collections without opening or replacing a session."""
        if current is None or events is None:
            raise OnboardingPreparationError("ONBOARDING_COLLECTION_UNAVAILABLE")
        self._current, self._events = current, events

    @staticmethod
    def ensure_indexes(current: Any, events: Any) -> None:
        """Create unique tenant/offer, plan and event-idempotency indexes."""
        try:
            current.create_index(
                [("tenant_id", ASCENDING), ("offer_id", ASCENDING)],
                unique=True, name="uq_onboarding_tenant_offer",
            )
            current.create_index(
                [("tenant_id", ASCENDING), ("plan_id", ASCENDING)],
                unique=True, name="uq_onboarding_tenant_plan",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)],
                unique=True, name="uq_onboarding_tenant_command",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("plan_id", ASCENDING), ("revision", ASCENDING)],
                unique=True, name="uq_onboarding_plan_revision_event",
            )
        except PyMongoError as error:
            raise OnboardingPreparationError("ONBOARDING_INDEX_UNAVAILABLE") from error

    def get(self, *, tenant_id: str, offer_id: str, session: object) -> dict[str, Any]:
        """Read an exact offer preparation plan, never a fabricated empty success."""
        tenant = _scope(tenant_id, "ONBOARDING_TENANT_INVALID")
        offer = _scope(offer_id, "ONBOARDING_OFFER_INVALID")
        tx = _session(session)
        try:
            row = self._current.find_one(
                {"tenant_id": tenant, "offer_id": offer}, session=tx,
            )
        except PyMongoError as error:
            raise OnboardingPreparationError("ONBOARDING_READ_UNAVAILABLE") from error
        if row is None:
            raise OnboardingPreparationNotFound("ONBOARDING_PLAN_NOT_FOUND")
        row.pop("_id", None)
        return _verify(row)

    def create(
        self, *, tenant_id: str, offer_id: str, candidate_id: str,
        source_offer_revision: int, source_offer_fingerprint: str,
        actor_principal_id: str, idempotency_key: str, session: object,
    ) -> dict[str, Any]:
        """Create plan+event atomically only for source-authorized offer scope.

        Exact replay recovers original source plan; divergent payload or actor
        fails. No employee, accepted-offer or IAM state is created.
        """
        tenant = _scope(tenant_id, "ONBOARDING_TENANT_INVALID")
        offer = _scope(offer_id, "ONBOARDING_OFFER_INVALID")
        candidate = _scope(candidate_id, "ONBOARDING_CANDIDATE_INVALID")
        actor = _scope(actor_principal_id, "ONBOARDING_ACTOR_INVALID")
        key = _scope(idempotency_key, "ONBOARDING_IDEMPOTENCY_INVALID")
        tx = _session(session)
        if type(source_offer_revision) is not int or source_offer_revision < 1:
            raise OnboardingPreparationError("ONBOARDING_SOURCE_REVISION_INVALID")
        if not isinstance(source_offer_fingerprint, str) or _SHA.fullmatch(source_offer_fingerprint) is None:
            raise OnboardingPreparationError("ONBOARDING_SOURCE_FINGERPRINT_INVALID")
        signature = _hash({
            "tenant_id": tenant, "offer_id": offer, "candidate_id": candidate,
            "source_offer_revision": source_offer_revision,
            "source_offer_fingerprint": source_offer_fingerprint, "actor": actor,
        })
        try:
            prior = self._events.find_one(
                {"tenant_id": tenant, "idempotency_key": key}, session=tx,
            )
            if prior is not None:
                if prior.get("action") != "ONBOARDING_PREPARATION_CREATED" or prior.get("signature") != signature:
                    raise OnboardingPreparationConflict("ONBOARDING_DIVERGENT_CREATE_REPLAY")
                current = self.get(tenant_id=tenant, offer_id=offer, session=tx)
                if current["plan_id"] != prior.get("plan_id"):
                    raise OnboardingPreparationError("ONBOARDING_EVENT_INCONSISTENT")
                return current
            timestamp = datetime.now(timezone.utc).isoformat()
            record = _seal({
                "tenant_id": tenant, "offer_id": offer, "plan_id": _id(tenant, offer),
                "candidate_id": candidate, "source_offer_revision": source_offer_revision,
                "source_offer_fingerprint": source_offer_fingerprint,
                "created_by_principal_id": actor, "created_at": timestamp,
                "updated_at": timestamp, "revision": 1, "status": "PREPARATION_ONLY",
                "tasks": {task: "PENDING" for task in PREPARATION_TASKS},
                "admission_gates": {gate: "BLOCKED" for gate in ADMISSION_GATES},
                "schema": SCHEMA, "version": VERSION,
            })
            self._current.insert_one(dict(record), session=tx)
            self._events.insert_one({
                "tenant_id": tenant, "offer_id": offer, "plan_id": record["plan_id"],
                "revision": 1, "idempotency_key": key, "actor_principal_id": actor,
                "action": "ONBOARDING_PREPARATION_CREATED", "signature": signature,
                "fingerprint": record["fingerprint"], "occurred_at": timestamp,
            }, session=tx)
            return _verify(record)
        except OnboardingPreparationError:
            raise
        except DuplicateKeyError as error:
            raise OnboardingPreparationConflict("ONBOARDING_PREPARATION_ALREADY_EXISTS") from error
        except PyMongoError as error:
            raise OnboardingPreparationError("ONBOARDING_CREATE_UNAVAILABLE") from error

    def confirm_task(
        self, *, tenant_id: str, offer_id: str, task_code: str,
        expected_revision: int, reason: str, actor_principal_id: str,
        idempotency_key: str, session: object,
    ) -> dict[str, Any]:
        """Attest one operational preparation task using revision CAS.

        Only non-admission tasks can be confirmed; a task confirmation is an
        authorized staff attestation, never external identity or payroll proof.
        """
        tenant = _scope(tenant_id, "ONBOARDING_TENANT_INVALID")
        offer = _scope(offer_id, "ONBOARDING_OFFER_INVALID")
        actor = _scope(actor_principal_id, "ONBOARDING_ACTOR_INVALID")
        key = _scope(idempotency_key, "ONBOARDING_IDEMPOTENCY_INVALID")
        tx = _session(session)
        if task_code not in PREPARATION_TASKS:
            raise OnboardingPreparationError("ONBOARDING_TASK_NOT_CONFIRMABLE")
        if type(expected_revision) is not int or expected_revision < 1:
            raise OnboardingPreparationError("ONBOARDING_EXPECTED_REVISION_INVALID")
        if not isinstance(reason, str) or not reason.strip() or len(reason) > 1000:
            raise OnboardingPreparationError("ONBOARDING_REASON_INVALID")
        reason_digest = sha3_512(reason.encode("utf-8")).hexdigest()
        signature = _hash({
            "tenant_id": tenant, "offer_id": offer, "task": task_code,
            "expected_revision": expected_revision, "actor": actor,
            "reason_sha3_512": reason_digest,
        })
        try:
            prior = self._events.find_one(
                {"tenant_id": tenant, "idempotency_key": key}, session=tx,
            )
            if prior is not None:
                if prior.get("action") != "ONBOARDING_PREPARATION_TASK_CONFIRMED" or prior.get("signature") != signature:
                    raise OnboardingPreparationConflict("ONBOARDING_DIVERGENT_TASK_REPLAY")
                return self.get(tenant_id=tenant, offer_id=offer, session=tx)
            current = self.get(tenant_id=tenant, offer_id=offer, session=tx)
            if current["revision"] != expected_revision or current["tasks"][task_code] != "PENDING":
                raise OnboardingPreparationConflict("ONBOARDING_TASK_STATE_CONFLICT")
            now = datetime.now(timezone.utc).isoformat()
            next_state = {field: value for field, value in current.items()
                          if field not in ("fingerprint", "admission_ready")}
            next_state["tasks"] = {**current["tasks"], task_code: "CONFIRMED"}
            next_state["revision"] = expected_revision + 1
            next_state["updated_at"] = now
            next_state = _seal(next_state)
            result = self._current.replace_one(
                {"tenant_id": tenant, "offer_id": offer,
                 "revision": expected_revision, "fingerprint": current["fingerprint"]},
                dict(next_state), session=tx,
            )
            if result.matched_count != 1:
                raise OnboardingPreparationConflict("ONBOARDING_TASK_CONCURRENT_UPDATE")
            self._events.insert_one({
                "tenant_id": tenant, "offer_id": offer, "plan_id": current["plan_id"],
                "revision": next_state["revision"], "idempotency_key": key,
                "actor_principal_id": actor, "action": "ONBOARDING_PREPARATION_TASK_CONFIRMED",
                "task_code": task_code, "reason_sha3_512": reason_digest,
                "signature": signature, "fingerprint": next_state["fingerprint"],
                "occurred_at": now,
            }, session=tx)
            return _verify(next_state)
        except OnboardingPreparationError:
            raise
        except DuplicateKeyError as error:
            raise OnboardingPreparationConflict("ONBOARDING_DUPLICATE_TASK_COMMAND") from error
        except PyMongoError as error:
            raise OnboardingPreparationError("ONBOARDING_TASK_WRITE_UNAVAILABLE") from error


__all__ = [
    "VERSION", "COLLECTION", "EVENT_COLLECTION", "PREPARATION_TASKS",
    "ADMISSION_GATES", "OnboardingPreparationRegistry",
    "OnboardingPreparationError", "OnboardingPreparationConflict",
    "OnboardingPreparationNotFound",
]


# ARTIFACT: tools/eos/saas/hr/onboarding_preparation_registry.py
# VERSION: v1.0.0-HR11-NONADMISSION-PREPARATION
# AUTHORITY BOUNDARY: HR offer-source admission only, never an employee grant.
# TENANT POSTURE: Exact tenant and offer atomic command and event predicates.
# FAIL-CLOSED POSTURE: Missing source truth, stale revision or divergent key reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively, no payroll or payment.
# END OF WILSY OS SOVEREIGN ARTIFACT
