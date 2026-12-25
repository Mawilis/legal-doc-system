"""WILSY OS append-only EmployeeRelation revision and event registry.

TITLE: Employee Relation Transition Registry
VERSION: v1.0.0-P0-HR-RELATION-TRANSITION-REGISTRY
AUTHORITY: Wilsy OS Core Governance / Python EOS
EPITOME: Append-only, tenant-scoped relation revisions and immutable transition
         events under caller-owned Mongo transactions.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/employee_relation_transition_registry.py
COLLABORATION / OWNERSHIP: WILSY OS Core Engineering / Python EOS HR.
CERTIFICATION / UPDATE DATE: 2026-12-25
CHANGELOG: v1.0.0-P0-HR-RELATION-TRANSITION-REGISTRY adds append-only
           revision/event collections, tenant-bound unique indexes, optimistic
           concurrency checks and transactional readback. Initial relation
           evidence remains owned by the existing EmployeeRelation registry.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Restricted HR evidence; exact schema and hashes
                            are revalidated on every hydration/readback.
TENANT BOUNDARY: All reads, writes, uniqueness and conflicts include tenant_id.
AUTHORITY BOUNDARY: Persistence only; caller must authenticate and authorize
                    every operation and revalidate employee binding.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, release or settlement.

The caller owns the Mongo transaction/session. This module never starts,
commits, aborts or retries a transaction. A revision and its transition event
must be persisted in the same caller-owned transaction.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
import hashlib
import hmac
import json
from typing import Any, Final, NoReturn, cast

from pymongo import ASCENDING, DESCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

from tools.eos.saas.domain.hr_operations import EmployeeRelation
from tools.eos.saas.domain.hr_employee_relation_transitions import (
    EmployeeRelationEventType,
    EmployeeRelationTransition,
)
from tools.eos.saas.hr.employee_relation_registry import (
    EmployeeRelationRegistryError,
    EmployeeRelationRegistryNotFoundError,
    get_relation,
)


VERSION: Final[str] = "v1.0.0-P0-HR-RELATION-TRANSITION-REGISTRY"
REVISION_COLLECTION: Final[str] = "hr_employee_relation_revisions"
EVENT_COLLECTION: Final[str] = "hr_employee_relation_events"
REVISION_INDEX: Final[str] = "hr_employee_relation_revision_unique"
EVENT_REVISION_INDEX: Final[str] = "hr_employee_relation_event_revision_unique"
EVENT_ID_INDEX: Final[str] = "hr_employee_relation_event_id_unique"
EVENT_FINGERPRINT_INDEX: Final[str] = "hr_employee_relation_event_fingerprint_unique"

_REVISION_FIELDS: Final[frozenset[str]] = frozenset({
    "tenant_id",
    "relation_id",
    "revision",
    "relation",
    "relation_fingerprint",
    "event_fingerprint",
})
_EVENT_FIELDS: Final[frozenset[str]] = frozenset({
    "tenant_id",
    "relation_id",
    "revision",
    "event_id",
    "event_type",
    "actor_principal_id",
    "reason",
    "occurred_at",
    "previous_fingerprint",
    "relation_fingerprint",
    "fingerprint",
})


class EmployeeRelationTransitionRegistryError(RuntimeError):
    """Stable registry boundary error with a non-sensitive code."""

    def __init__(self, code: str = "P0_HR_RELATION_TRANSITION_REGISTRY_ERROR") -> None:
        self.code = code
        super().__init__(code)


class EmployeeRelationTransitionRegistryConflictError(
    EmployeeRelationTransitionRegistryError
):
    """A revision precondition or unique transition key conflicts."""


class EmployeeRelationTransitionRegistryInputError(
    EmployeeRelationTransitionRegistryError
):
    """A supplied collection, session or evidence object is invalid."""


class EmployeeRelationTransitionRegistryNotFoundError(
    EmployeeRelationTransitionRegistryError
):
    """No relation exists within the requested tenant scope."""


class EmployeeRelationTransitionRegistryPersistenceError(
    EmployeeRelationTransitionRegistryError
):
    """Mongo persistence or transaction-bound readback is unavailable."""


def _raise(
    error_type: type[EmployeeRelationTransitionRegistryError],
    code: str,
    cause: BaseException | None = None,
) -> NoReturn:
    error = error_type(code)
    if cause is None:
        raise error
    raise error from cause


def _active_session(session: Any) -> Any:
    if session is None:
        _raise(
            EmployeeRelationTransitionRegistryInputError,
            "P0_HR_RELATION_TRANSITION_ACTIVE_TRANSACTION_REQUIRED",
        )
    marker = getattr(session, "in_transaction", None)
    try:
        active = marker() if callable(marker) else marker
    except (AttributeError, TypeError):
        active = False
    if active is not True:
        _raise(
            EmployeeRelationTransitionRegistryInputError,
            "P0_HR_RELATION_TRANSITION_ACTIVE_TRANSACTION_REQUIRED",
        )
    return session


def _collection(value: Any, name: str) -> Any:
    if value is None or not callable(getattr(value, "find_one", None)):
        _raise(
            EmployeeRelationTransitionRegistryInputError,
            f"P0_HR_RELATION_TRANSITION_{name.upper()}_COLLECTION_INVALID",
        )
    return value


def _hash(payload: Mapping[str, object]) -> str:
    encoded = json.dumps(
        dict(payload),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha3_512(encoded).hexdigest()


def _hydrate_relation(value: object) -> EmployeeRelation:
    if not isinstance(value, Mapping):
        _raise(
            EmployeeRelationTransitionRegistryPersistenceError,
            "P0_HR_RELATION_TRANSITION_RELATION_PAYLOAD_INVALID",
        )
    try:
        relation = EmployeeRelation.from_dict(cast(Mapping[str, object], value))
    except (TypeError, ValueError) as error:
        _raise(
            EmployeeRelationTransitionRegistryPersistenceError,
            "P0_HR_RELATION_TRANSITION_RELATION_PAYLOAD_INVALID",
            error,
        )
    if relation.to_dict() != dict(value):
        _raise(
            EmployeeRelationTransitionRegistryPersistenceError,
            "P0_HR_RELATION_TRANSITION_RELATION_CORRELATION_INVALID",
        )
    return relation


def _hydrate_event(value: object) -> EmployeeRelationTransition:
    if not isinstance(value, Mapping):
        _raise(
            EmployeeRelationTransitionRegistryPersistenceError,
            "P0_HR_RELATION_TRANSITION_EVENT_PAYLOAD_INVALID",
        )
    raw = dict(value)
    raw.pop("_id", None)
    if set(raw) != _EVENT_FIELDS:
        _raise(
            EmployeeRelationTransitionRegistryPersistenceError,
            "P0_HR_RELATION_TRANSITION_EVENT_SCHEMA_INVALID",
        )
    stored = raw.pop("fingerprint")
    try:
        event_type = EmployeeRelationEventType(raw["event_type"])
        occurred_at = datetime.fromisoformat(cast(str, raw["occurred_at"]))
        if occurred_at.tzinfo is None or occurred_at.utcoffset() is None:
            raise ValueError("timezone required")
        event = EmployeeRelationTransition(
            tenant_id=cast(str, raw["tenant_id"]),
            relation_id=cast(str, raw["relation_id"]),
            revision=cast(int, raw["revision"]),
            event_id=cast(str, raw["event_id"]),
            event_type=event_type,
            actor_principal_id=cast(str, raw["actor_principal_id"]),
            reason=cast(str, raw["reason"]),
            occurred_at=occurred_at,
            previous_fingerprint=cast(str, raw["previous_fingerprint"]),
            relation_fingerprint=cast(str, raw["relation_fingerprint"]),
            fingerprint=cast(str, stored),
        )
    except (TypeError, ValueError, KeyError) as error:
        _raise(
            EmployeeRelationTransitionRegistryPersistenceError,
            "P0_HR_RELATION_TRANSITION_EVENT_PAYLOAD_INVALID",
            error,
        )
    payload = event.to_dict()
    payload.pop("fingerprint")
    if not isinstance(stored, str) or not hmac.compare_digest(
        stored, _hash(payload)
    ):
        _raise(
            EmployeeRelationTransitionRegistryPersistenceError,
            "P0_HR_RELATION_TRANSITION_EVENT_FINGERPRINT_INVALID",
        )
    return event


def ensure_indexes(
    revision_collection: Any,
    event_collection: Any,
) -> None:
    """Create deterministic tenant-scoped uniqueness and lookup indexes."""
    revisions = _collection(revision_collection, "revision")
    events = _collection(event_collection, "event")
    try:
        revisions.create_index(
            [("tenant_id", ASCENDING), ("relation_id", ASCENDING), ("revision", ASCENDING)],
            unique=True,
            name=REVISION_INDEX,
        )
        events.create_index(
            [("tenant_id", ASCENDING), ("relation_id", ASCENDING), ("revision", ASCENDING)],
            unique=True,
            name=EVENT_REVISION_INDEX,
        )
        events.create_index(
            [("tenant_id", ASCENDING), ("event_id", ASCENDING)],
            unique=True,
            name=EVENT_ID_INDEX,
        )
        events.create_index(
            [("tenant_id", ASCENDING), ("fingerprint", ASCENDING)],
            unique=True,
            name=EVENT_FINGERPRINT_INDEX,
        )
    except PyMongoError as error:
        _raise(
            EmployeeRelationTransitionRegistryPersistenceError,
            "P0_HR_RELATION_TRANSITION_INDEX_CREATION_FAILED",
            error,
        )


def _latest_revision(
    tenant_id: str,
    relation_id: str,
    revision_collection: Any,
    *,
    session: Any,
) -> Mapping[str, Any] | None:
    try:
        row = revision_collection.find_one(
            {"tenant_id": tenant_id, "relation_id": relation_id},
            sort=[("revision", DESCENDING)],
            session=session,
        )
    except PyMongoError as error:
        _raise(
            EmployeeRelationTransitionRegistryPersistenceError,
            "P0_HR_RELATION_TRANSITION_READ_FAILED",
            error,
        )
    return cast(Mapping[str, Any] | None, row)


def _current(
    tenant_id: str,
    relation_id: str,
    relation_collection: Any,
    revision_collection: Any,
    event_collection: Any,
    *,
    session: Any,
) -> tuple[EmployeeRelation, int]:
    latest = _latest_revision(
        tenant_id, relation_id, revision_collection, session=session
    )
    if latest is None:
        try:
            return (
                get_relation(
                    tenant_id,
                    relation_id,
                    relation_collection,
                    session=session,
                ),
                1,
            )
        except EmployeeRelationRegistryNotFoundError as error:
            _raise(
                EmployeeRelationTransitionRegistryNotFoundError,
                "P0_HR_RELATION_TRANSITION_RELATION_NOT_FOUND",
                error,
            )
        except EmployeeRelationRegistryError as error:
            _raise(
                EmployeeRelationTransitionRegistryPersistenceError,
                "P0_HR_RELATION_TRANSITION_INITIAL_RELATION_READ_FAILED",
                error,
            )

    raw = dict(latest)
    raw.pop("_id", None)
    if set(raw) != _REVISION_FIELDS or type(raw.get("revision")) is not int:
        _raise(
            EmployeeRelationTransitionRegistryPersistenceError,
            "P0_HR_RELATION_TRANSITION_REVISION_SCHEMA_INVALID",
        )
    relation = _hydrate_relation(raw["relation"])
    if (
        relation.tenant_id != tenant_id
        or relation.relation_id != relation_id
        or relation.fingerprint != raw.get("relation_fingerprint")
        or raw["revision"] < 2
    ):
        _raise(
            EmployeeRelationTransitionRegistryPersistenceError,
            "P0_HR_RELATION_TRANSITION_REVISION_CORRELATION_INVALID",
        )
    previous = get_relation(
        tenant_id, relation_id, relation_collection, session=session
    )
    latest_revision_number = cast(int, raw["revision"])
    for revision_number in range(2, latest_revision_number + 1):
        try:
            revision_row = revision_collection.find_one(
                {
                    "tenant_id": tenant_id,
                    "relation_id": relation_id,
                    "revision": revision_number,
                },
                session=session,
            )
            if revision_row is None:
                _raise(
                    EmployeeRelationTransitionRegistryPersistenceError,
                    "P0_HR_RELATION_TRANSITION_REVISION_GAP",
                )
            revision_payload = dict(revision_row)
            revision_payload.pop("_id", None)
            if set(revision_payload) != _REVISION_FIELDS:
                _raise(
                    EmployeeRelationTransitionRegistryPersistenceError,
                    "P0_HR_RELATION_TRANSITION_REVISION_SCHEMA_INVALID",
                )
            revision_value = _hydrate_relation(revision_payload["relation"])
            event_row = event_collection.find_one(
                {
                    "tenant_id": tenant_id,
                    "relation_id": relation_id,
                    "revision": revision_number,
                    "fingerprint": revision_payload["event_fingerprint"],
                },
                session=session,
            )
        except PyMongoError as error:
            _raise(
                EmployeeRelationTransitionRegistryPersistenceError,
                "P0_HR_RELATION_TRANSITION_AUDIT_READ_FAILED",
                error,
            )
        event = _hydrate_event(event_row)
        if (
            revision_payload.get("tenant_id") != tenant_id
            or revision_payload.get("relation_id") != relation_id
            or revision_payload.get("revision") != revision_number
            or revision_value.tenant_id != tenant_id
            or revision_value.relation_id != relation_id
            or revision_value.fingerprint != revision_payload.get("relation_fingerprint")
            or event.tenant_id != tenant_id
            or event.relation_id != relation_id
            or event.revision != revision_number
            or event.previous_fingerprint != previous.fingerprint
            or event.relation_fingerprint != revision_value.fingerprint
        ):
            _raise(
                EmployeeRelationTransitionRegistryPersistenceError,
                "P0_HR_RELATION_TRANSITION_CHAIN_INVALID",
            )
        previous = revision_value
    if previous.fingerprint != relation.fingerprint:
        _raise(
            EmployeeRelationTransitionRegistryPersistenceError,
            "P0_HR_RELATION_TRANSITION_CHAIN_TAIL_INVALID",
        )
    return relation, latest_revision_number


def get_current_relation(
    tenant_id: str,
    relation_id: str,
    relation_collection: Any,
    revision_collection: Any,
    event_collection: Any,
    *,
    session: Any,
) -> tuple[EmployeeRelation, int]:
    """Read the current exact-tenant relation and revision in an active transaction."""
    tx = _active_session(session)
    return _current(
        tenant_id,
        relation_id,
        _collection(relation_collection, "initial_relation"),
        _collection(revision_collection, "revision"),
        _collection(event_collection, "event"),
        session=tx,
    )


def persist_transition(
    relation: EmployeeRelation,
    event: EmployeeRelationTransition,
    relation_collection: Any,
    revision_collection: Any,
    event_collection: Any,
    *,
    session: Any,
) -> tuple[EmployeeRelation, EmployeeRelationTransition]:
    """Append one CAS-guarded relation revision and event in caller transaction.

    The operation never updates or deletes the initial relation or earlier
    revisions. The event and revision are inserted in the same transaction,
    then independently read back and fingerprint-verified before returning.
    """
    tx = _active_session(session)
    initial = _collection(relation_collection, "initial_relation")
    revisions = _collection(revision_collection, "revision")
    events = _collection(event_collection, "event")
    if (
        not isinstance(relation, EmployeeRelation)
        or not isinstance(event, EmployeeRelationTransition)
        or relation.tenant_id != event.tenant_id
        or relation.relation_id != event.relation_id
        or relation.fingerprint != event.relation_fingerprint
        or event.revision < 2
    ):
        _raise(
            EmployeeRelationTransitionRegistryInputError,
            "P0_HR_RELATION_TRANSITION_CORRELATION_INVALID",
        )

    current, current_revision = _current(
        relation.tenant_id,
        relation.relation_id,
        initial,
        revisions,
        events,
        session=tx,
    )
    if (
        event.revision != current_revision + 1
        or event.previous_fingerprint != current.fingerprint
    ):
        _raise(
            EmployeeRelationTransitionRegistryConflictError,
            "P0_HR_RELATION_TRANSITION_REVISION_CONFLICT",
        )

    event_payload = event.to_dict()
    event_payload.pop("fingerprint")
    if not hmac.compare_digest(event.fingerprint, _hash(event_payload)):
        _raise(
            EmployeeRelationTransitionRegistryInputError,
            "P0_HR_RELATION_TRANSITION_EVENT_FINGERPRINT_INVALID",
        )
    revision_document = {
        "tenant_id": relation.tenant_id,
        "relation_id": relation.relation_id,
        "revision": event.revision,
        "relation": relation.to_dict(),
        "relation_fingerprint": relation.fingerprint,
        "event_fingerprint": event.fingerprint,
    }
    try:
        events.insert_one(event.to_dict(), session=tx)
        revisions.insert_one(revision_document, session=tx)
        saved_event = events.find_one(
            {
                "tenant_id": relation.tenant_id,
                "relation_id": relation.relation_id,
                "revision": event.revision,
                "event_id": event.event_id,
            },
            session=tx,
        )
        saved_revision = revisions.find_one(
            {
                "tenant_id": relation.tenant_id,
                "relation_id": relation.relation_id,
                "revision": event.revision,
            },
            session=tx,
        )
    except DuplicateKeyError as error:
        _raise(
            EmployeeRelationTransitionRegistryConflictError,
            "P0_HR_RELATION_TRANSITION_DUPLICATE_COMMAND",
            error,
        )
    except PyMongoError as error:
        _raise(
            EmployeeRelationTransitionRegistryPersistenceError,
            "P0_HR_RELATION_TRANSITION_PERSISTENCE_FAILED",
            error,
        )

    verified_event = _hydrate_event(saved_event)
    if (
        saved_revision is None
        or verified_event.to_dict() != event.to_dict()
        or _hydrate_relation(saved_revision.get("relation")).to_dict()
            != relation.to_dict()
        or saved_revision.get("event_fingerprint") != event.fingerprint
    ):
        _raise(
            EmployeeRelationTransitionRegistryPersistenceError,
            "P0_HR_RELATION_TRANSITION_READBACK_MISMATCH",
        )
    return relation, verified_event


__all__ = [
    "EVENT_COLLECTION",
    "REVISION_COLLECTION",
    "VERSION",
    "EmployeeRelationTransitionRegistryConflictError",
    "EmployeeRelationTransitionRegistryError",
    "EmployeeRelationTransitionRegistryInputError",
    "EmployeeRelationTransitionRegistryNotFoundError",
    "EmployeeRelationTransitionRegistryPersistenceError",
    "ensure_indexes",
    "get_current_relation",
    "persist_transition",
]


# ARTIFACT: WILSY OS SOVEREIGN EMPLOYEE RELATION TRANSITION REGISTRY
# VERSION: v1.0.0-P0-HR-RELATION-TRANSITION-REGISTRY
# AUTHORITY BOUNDARY: Append-only persistence; no authentication or authorization.
# TENANT POSTURE: All reads, writes and unique constraints include exact tenant.
# FAIL-CLOSED POSTURE: CAS conflicts, schema drift and failed readback are rejected.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
# END OF WILSY OS SOVEREIGN ARTIFACT
