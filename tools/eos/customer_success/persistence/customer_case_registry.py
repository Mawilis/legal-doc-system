"""TITLE: WILSY OS Customer Success Case Transactional Registry
VERSION: v1.0.2-CUSTOMER-CASE-BSON-UTC-READBACK
AUTHORITY: Customer Success source-owned MongoDB custody; caller EOS IAM and transaction.
EPITOME: Exact-tenant, indexed, majority/journaled case persistence, CAS and immutable events.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/customer_success/persistence/customer_case_registry.py
COLLABORATION / OWNERSHIP: Case domain, future authorized HTTP source and unified My Work projection.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.0.2-CUSTOMER-CASE-BSON-UTC-READBACK restores UTC timezone exclusively on trusted BSON datetime decode because the shared PyMongo client uses naive UTC reads; external/domain naive input remains forbidden.
HISTORICAL CHANGELOG: v1.0.1-CUSTOMER-CASE-SEMANTIC-IDEMPOTENCY fingerprinted stable create command semantics across generated IDs.
HISTORICAL CHANGELOG: v1.0.0-CUSTOMER-CASE-MONGO-CUSTODY introduced indexed transaction-owned creation, case CAS and immutable event receipts.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No customer PII or rationale in audit event; opaque identifiers.
TENANT BOUNDARY: Every persistence query includes exact tenant and case/owner identity.
AUTHORITY BOUNDARY: Registry never grants IAM or infers an eligible recipient.
TRANSACTION BOUNDARY: Caller owns transaction/session; CAS and event must commit atomically.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
from hashlib import sha3_512
import json
from typing import Any, Mapping

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

from tools.eos.customer_success.domain.customer_case import (
    SCHEMA, CustomerCase, CustomerCaseEvent, CustomerCaseError,
    CaseStatus, CasePriority, CaseAction,
)

CASES_COLLECTION = "customer_success_cases"
EVENTS_COLLECTION = "customer_success_case_events"
CASE_IDENTITY_INDEX = "cs_case_exact_tenant_identity"
CASE_REPLAY_INDEX = "cs_case_exact_tenant_idempotency"
CASE_OWNER_INDEX = "cs_case_tenant_owner_status_due"
EVENT_IDENTITY_INDEX = "cs_case_event_tenant_revision"
EVENT_TIME_INDEX = "cs_case_event_tenant_time"


class CustomerCaseRegistryError(RuntimeError):
    """Persisted source custody failure with an opaque institutional error code."""

    def __init__(self, code: str) -> None:
        """Keep database internals and customer identifiers out of error messages."""
        self.code = code
        super().__init__(code)


class CustomerCaseRegistryConflict(CustomerCaseRegistryError):
    """Exact revision or idempotency conflict requiring a fresh transaction."""


class CustomerCaseRegistryNotFound(CustomerCaseRegistryError):
    """Tenant-scoped absence, deliberately indistinguishable from foreign case."""


def _require_session(session: Any) -> Any:
    """Fail closed instead of silently conducting partial writes outside transaction."""
    if session is None or not getattr(session, "in_transaction", False):
        raise CustomerCaseRegistryError("CUSTOMER_CASE_TRANSACTION_REQUIRED")
    return session


def _identifier(value: str, code: str) -> str:
    """Validate opaque, bounded selectors without trusting caller-supplied tenant."""
    if (not isinstance(value, str) or not 1 <= len(value) <= 160
            or value != value.strip() or any(c.isspace() or ord(c) < 32 for c in value)):
        raise CustomerCaseRegistryError(code)
    return value


def _case_document(case: CustomerCase) -> dict[str, Any]:
    """Serialize validated case without maintaining a second business truth."""
    if not isinstance(case, CustomerCase):
        raise CustomerCaseRegistryError("CUSTOMER_CASE_OBJECT_REQUIRED")
    value = asdict(case)
    value["schema"] = SCHEMA
    value["status"] = case.status.value
    value["priority"] = case.priority.value
    return value


def _hydrate_case(row: Mapping[str, Any]) -> CustomerCase:
    """Validate source record, enums, timestamps and mandatory fields on every read."""
    try:
        if row.get("schema") != SCHEMA:
            raise CustomerCaseRegistryError("CUSTOMER_CASE_SCHEMA_INVALID")
        fields = {key: row[key] for key in (
            "tenant_id", "case_id", "customer_ref", "owner_principal_id",
            "status", "priority", "revision", "created_at", "updated_at",
            "response_due_at", "resolution_due_at", "escalation_count",
            "resolved_at", "closed_at",
        )}
        fields["status"] = CaseStatus(fields["status"])
        fields["priority"] = CasePriority(fields["priority"])
        # BSON datetime is stored as UTC, while the shared PyMongo client
        # decodes UTC to naive datetime by default. Normalize exclusively at
        # this trusted BSON boundary; API/domain timestamps still require tz.
        for stamp in ("created_at", "updated_at", "response_due_at",
                      "resolution_due_at", "resolved_at", "closed_at"):
            value = fields[stamp]
            if isinstance(value, datetime) and value.tzinfo is None:
                fields[stamp] = value.replace(tzinfo=timezone.utc)
        return CustomerCase(**fields)
    except (KeyError, TypeError, ValueError, CustomerCaseError) as exc:
        raise CustomerCaseRegistryError("CUSTOMER_CASE_CORRUPT_SOURCE") from exc


def _canonical_create_fingerprint(case: CustomerCase, key: str) -> str:
    """Bind exact creation data and key; do not include Mongo-generated metadata."""
    # Case identity and server-created timestamps are generated only once.
    # A genuine retry with the same authenticated command must replay the
    # originally stored case, not be rejected because now()/random ID differs.
    value = _case_document(case)
    semantic_keys = ("schema", "tenant_id", "customer_ref", "owner_principal_id",
                     "status", "priority", "response_due_at", "resolution_due_at")
    payload = {k: v.isoformat() if isinstance(v, datetime) else v
               for k, v in value.items() if k in semantic_keys}
    payload["idempotency_key"] = key
    return sha3_512(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def ensure_case_indexes(cases: Any, events: Any) -> None:
    """Install tenant uniqueness, principal queue and immutable event revision keys."""
    if cases is None or events is None:
        raise CustomerCaseRegistryError("CUSTOMER_CASE_COLLECTION_REQUIRED")
    try:
        cases.create_index([("tenant_id", ASCENDING), ("case_id", ASCENDING)],
                           unique=True, name=CASE_IDENTITY_INDEX)
        cases.create_index([("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)],
                           unique=True, name=CASE_REPLAY_INDEX)
        cases.create_index([
            ("tenant_id", ASCENDING), ("owner_principal_id", ASCENDING),
            ("status", ASCENDING), ("resolution_due_at", ASCENDING),
        ], name=CASE_OWNER_INDEX)
        events.create_index([
            ("tenant_id", ASCENDING), ("case_id", ASCENDING),
            ("revision", ASCENDING),
        ], unique=True, name=EVENT_IDENTITY_INDEX)
        events.create_index([
            ("tenant_id", ASCENDING), ("occurred_at", ASCENDING),
        ], name=EVENT_TIME_INDEX)
    except PyMongoError as exc:
        raise CustomerCaseRegistryError("CUSTOMER_CASE_INDEX_UNAVAILABLE") from exc


class CustomerCaseRegistry:
    """Transactional case registry; HTTP service must independently authorize actor."""

    __slots__ = ("_cases", "_events")

    def __init__(self, cases: Any, events: Any) -> None:
        """Bind two protected collections; no connection or transaction ownership."""
        if cases is None or events is None:
            raise CustomerCaseRegistryError("CUSTOMER_CASE_COLLECTION_REQUIRED")
        self._cases = cases
        self._events = events

    def create(self, case: CustomerCase, *, idempotency_key: str, session: Any) -> CustomerCase:
        """Insert or exact-replay case in caller transaction with immutable create receipt.

        A raced unique constraint must cause whole-transaction retry from new
        source truth; it is not interpreted as a successful synthetic replay.
        """
        sess = _require_session(session)
        key = _identifier(idempotency_key, "CUSTOMER_CASE_IDEMPOTENCY_INVALID")
        if case.status is not CaseStatus.OPEN or case.revision != 1:
            raise CustomerCaseRegistryError("CUSTOMER_CASE_CREATION_STATE_INVALID")
        fingerprint = _canonical_create_fingerprint(case, key)
        selector = {"tenant_id": case.tenant_id, "idempotency_key": key}
        try:
            existing = self._cases.find_one(selector, session=sess)
            if existing is not None:
                if existing.get("create_fingerprint") != fingerprint:
                    raise CustomerCaseRegistryConflict("CUSTOMER_CASE_DIVERGENT_REPLAY")
                return _hydrate_case(existing)
            document = _case_document(case)
            document["idempotency_key"] = key
            document["create_fingerprint"] = fingerprint
            self._cases.insert_one(document, session=sess)
            receipt = {
                "schema": SCHEMA, "tenant_id": case.tenant_id, "case_id": case.case_id,
                "revision": 1, "action": "CREATED",
                "actor_principal_id": case.owner_principal_id,
                "prior_status": None, "status": CaseStatus.OPEN.value,
                "prior_owner_principal_id": None,
                "owner_principal_id": case.owner_principal_id,
                "occurred_at": case.created_at, "create_fingerprint": fingerprint,
            }
            self._events.insert_one(receipt, session=sess)
            return case
        except CustomerCaseRegistryConflict:
            raise
        except DuplicateKeyError as exc:
            raise CustomerCaseRegistryConflict("CUSTOMER_CASE_CONCURRENT_COMMAND") from exc
        except PyMongoError as exc:
            raise CustomerCaseRegistryError("CUSTOMER_CASE_PERSISTENCE_UNAVAILABLE") from exc

    def get(self, *, tenant_id: str, case_id: str, session: Any) -> CustomerCase:
        """Retrieve exact tenant/case or mask foreign source as not-found."""
        sess = _require_session(session)
        tenant = _identifier(tenant_id, "CUSTOMER_CASE_TENANT_INVALID")
        case_key = _identifier(case_id, "CUSTOMER_CASE_ID_INVALID")
        try:
            row = self._cases.find_one(
                {"tenant_id": tenant, "case_id": case_key}, session=sess,
            )
        except PyMongoError as exc:
            raise CustomerCaseRegistryError("CUSTOMER_CASE_PERSISTENCE_UNAVAILABLE") from exc
        if row is None:
            raise CustomerCaseRegistryNotFound("CUSTOMER_CASE_NOT_FOUND")
        return _hydrate_case(row)

    def list_for_owner(self, *, tenant_id: str, principal_id: str,
                       session: Any, limit: int = 100) -> tuple[CustomerCase, ...]:
        """Project indexed assigned cases only, never a tenant-wide accidental queue."""
        sess = _require_session(session)
        tenant = _identifier(tenant_id, "CUSTOMER_CASE_TENANT_INVALID")
        principal = _identifier(principal_id, "CUSTOMER_CASE_ACTOR_INVALID")
        if type(limit) is not int or not 1 <= limit <= 250:
            raise CustomerCaseRegistryError("CUSTOMER_CASE_LIMIT_INVALID")
        try:
            cursor = self._cases.find(
                {"tenant_id": tenant, "owner_principal_id": principal,
                 "status": {"$in": [CaseStatus.OPEN.value, CaseStatus.IN_PROGRESS.value,
                                    CaseStatus.WAITING_CUSTOMER.value]}},
                session=sess,
            ).sort([("resolution_due_at", ASCENDING), ("case_id", ASCENDING)]).limit(limit)
            return tuple(_hydrate_case(row) for row in cursor)
        except PyMongoError as exc:
            raise CustomerCaseRegistryError("CUSTOMER_CASE_PERSISTENCE_UNAVAILABLE") from exc

    def commit_transition(self, *, before: CustomerCase, after: CustomerCase,
                          event: CustomerCaseEvent, session: Any) -> CustomerCase:
        """CAS exact case and append immutable event in same caller transaction.

        Callers MUST authorize current actor/assignee and recompute domain
        transition before calling. Never update a case without its event.
        """
        sess = _require_session(session)
        if not (isinstance(before, CustomerCase) and isinstance(after, CustomerCase)
                and isinstance(event, CustomerCaseEvent)):
            raise CustomerCaseRegistryError("CUSTOMER_CASE_TRANSITION_PROOF_REQUIRED")
        if (before.tenant_id != after.tenant_id or before.case_id != after.case_id
                or event.tenant_id != after.tenant_id or event.case_id != after.case_id
                or after.revision != before.revision + 1 or event.revision != after.revision
                or event.prior_status != before.status or event.status != after.status
                or event.prior_owner_principal_id != before.owner_principal_id
                or event.owner_principal_id != after.owner_principal_id
                or event.occurred_at != after.updated_at):
            raise CustomerCaseRegistryError("CUSTOMER_CASE_EVENT_STATE_MISMATCH")
        try:
            result = self._cases.replace_one(
                {"tenant_id": before.tenant_id, "case_id": before.case_id,
                 "revision": before.revision, "status": before.status.value,
                 "owner_principal_id": before.owner_principal_id},
                {**_case_document(after),
                 "idempotency_key": self._read_create_key(before, sess),
                 "create_fingerprint": self._read_create_fingerprint(before, sess)},
                session=sess,
            )
            if result.matched_count != 1:
                raise CustomerCaseRegistryConflict("CUSTOMER_CASE_REVISION_CONFLICT")
            record = asdict(event)
            record["schema"] = SCHEMA
            record["action"] = event.action.value
            record["prior_status"] = event.prior_status.value
            record["status"] = event.status.value
            self._events.insert_one(record, session=sess)
            return after
        except CustomerCaseRegistryConflict:
            raise
        except DuplicateKeyError as exc:
            raise CustomerCaseRegistryConflict("CUSTOMER_CASE_EVENT_DUPLICATE") from exc
        except PyMongoError as exc:
            raise CustomerCaseRegistryError("CUSTOMER_CASE_PERSISTENCE_UNAVAILABLE") from exc

    def _read_create_key(self, before: CustomerCase, session: Any) -> str:
        """Preserve immutable original create command key under same transaction."""
        row = self._read_create_metadata(before, session)
        return _identifier(row.get("idempotency_key"), "CUSTOMER_CASE_CREATE_CUSTODY_INVALID")

    def _read_create_fingerprint(self, before: CustomerCase, session: Any) -> str:
        """Preserve original create fingerprint across command revisions."""
        row = self._read_create_metadata(before, session)
        value = row.get("create_fingerprint")
        if not isinstance(value, str) or len(value) != 128:
            raise CustomerCaseRegistryError("CUSTOMER_CASE_CREATE_CUSTODY_INVALID")
        return value

    def _read_create_metadata(self, before: CustomerCase, session: Any) -> Mapping[str, Any]:
        """Read the expected source revision under the exact caller transaction."""
        try:
            row = self._cases.find_one(
                {"tenant_id": before.tenant_id, "case_id": before.case_id,
                 "revision": before.revision}, session=session,
            )
        except PyMongoError as exc:
            raise CustomerCaseRegistryError("CUSTOMER_CASE_PERSISTENCE_UNAVAILABLE") from exc
        if row is None:
            raise CustomerCaseRegistryConflict("CUSTOMER_CASE_REVISION_CONFLICT")
        return row


__all__ = [
    "CASES_COLLECTION", "EVENTS_COLLECTION", "CustomerCaseRegistry",
    "CustomerCaseRegistryError", "CustomerCaseRegistryConflict",
    "CustomerCaseRegistryNotFound", "ensure_case_indexes",
]

# ARTIFACT: tools/eos/customer_success/persistence/customer_case_registry.py
# VERSION: v1.0.2-CUSTOMER-CASE-BSON-UTC-READBACK
# AUTHORITY BOUNDARY: Registry never authorizes HTTP, actor, or assignee.
# TENANT POSTURE: Exact tenant CAS and indexed principal queue.
# FAIL-CLOSED POSTURE: Transaction required, mismatched revision or event denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
