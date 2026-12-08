"""TITLE: WILSY OS Source-Owned Module Assignment Lineage
VERSION: v1.1.1-P0-MONGO-DRIVER-ID-FREE-RECEIPT
AUTHORITY: Operations and Intelligence source persistence only.
EPITOME: Immutable, actor-scoped assignment history with exact tenant/module,
         expected revision and assignee CAS inside a caller-owned Mongo transaction.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/workspaces/persistence/tenant_module_assignment_registry.py
COLLABORATION / OWNERSHIP: Tenant Module Work Registry, IAM, workforce recipient
         admission, module HTTP command and authenticated My Work consumers.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.1.1-P0-MONGO-DRIVER-ID-FREE-RECEIPT passes a detached dict to PyMongo insert_one so its driver-owned _id cannot mutate or leak into canonical source assignment receipts; immutable audit/CAS unchanged.
HISTORICAL CHANGELOG: v1.1.0-P0-REVOKED-ASSIGNMENT-RECOVERY permits one manager-authorized RESTORE of a revoked, unowned task with revision CAS and retained history; stale owner replay still denied.
HISTORICAL CHANGELOG: v1.0.1-P0-ASSIGNMENT-CANONICAL-READBACK removes driver-owned _id from source current/history and idempotent replay outputs.
HISTORICAL CHANGELOG: v1.0.0-P0-TRANSACTIONAL-MODULE-ASSIGNMENT-LINEAGE introduces
           source-native transfer/revocation storage; no IAM or recipient
           admission is inferred from this persistence component.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Opaque principal references and mandatory reason.
TENANT BOUNDARY: Every current/history/idempotency/CAS coordinate is tenant scoped.
AUTHORITY BOUNDARY: Callers MUST separately revalidate manager IAM, current
                    recipient and task state in the SAME owned transaction.
TRANSACTION BOUNDARY: Requires caller-owned transactional Mongo session;
                      never starts or commits a transaction itself.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
from json import dumps
from typing import Any, Final

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

VERSION: Final[str] = "v1.1.1-P0-MONGO-DRIVER-ID-FREE-RECEIPT"
CURRENT_COLLECTION: Final[str] = "tenant_module_work_assignment_current"
EVENT_COLLECTION: Final[str] = "tenant_module_work_assignment_events"
_MODULES: Final[frozenset[str]] = frozenset({"operations", "intelligence"})
_OPERATIONS: Final[frozenset[str]] = frozenset({"ASSIGN", "REASSIGN", "REVOKE", "RESTORE"})


class ModuleAssignmentError(RuntimeError):
    """Stable failure at the source-owned persistence boundary."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class ModuleAssignmentConflict(ModuleAssignmentError):
    """Expected revision, replay or source owner does not match."""


def _identifier(value: object, code: str) -> str:
    if (not isinstance(value, str) or not value or value != value.strip()
            or any(ord(ch) < 32 for ch in value) or len(value) > 200):
        raise ModuleAssignmentError(code)
    return value


def _now(value: datetime) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ModuleAssignmentError("MODULE_ASSIGNMENT_TIME_INVALID")
    return value.astimezone(timezone.utc)


def ensure_indexes(current: Any, events: Any) -> None:
    """Create deterministic tenant-first uniqueness and assignment query indexes."""
    if current is None or events is None:
        raise ModuleAssignmentError("MODULE_ASSIGNMENT_COLLECTION_REQUIRED")
    try:
        current.create_index(
            [("tenant_id", ASCENDING), ("module", ASCENDING), ("work_item_id", ASCENDING)],
            unique=True, name="module_assignment_current_identity_unique",
        )
        current.create_index(
            [("tenant_id", ASCENDING), ("module", ASCENDING),
             ("assignee_principal_id", ASCENDING), ("status", ASCENDING)],
            name="module_assignment_current_owner",
        )
        events.create_index(
            [("tenant_id", ASCENDING), ("module", ASCENDING),
             ("work_item_id", ASCENDING), ("revision", ASCENDING)],
            unique=True, name="module_assignment_revision_unique",
        )
        events.create_index(
            [("tenant_id", ASCENDING), ("module", ASCENDING),
             ("work_item_id", ASCENDING), ("actor_principal_id", ASCENDING),
             ("idempotency_key", ASCENDING)],
            unique=True, name="module_assignment_actor_replay_unique",
        )
    except PyMongoError as error:
        raise ModuleAssignmentError("MODULE_ASSIGNMENT_INDEX_UNAVAILABLE") from error


class ModuleAssignmentRegistry:
    """Source-owner durable assignment, excluding IAM and worker admission.

    Callers must prove task existence, currentness, source entitlement, active
    manager IAM and, for assignments, current worker admission before entering
    this transaction component. These records do NOT themselves issue access.
    """

    __slots__ = ("_current", "_events")

    def __init__(self, current: Any, events: Any) -> None:
        if current is None or events is None:
            raise ModuleAssignmentError("MODULE_ASSIGNMENT_COLLECTION_REQUIRED")
        self._current = current
        self._events = events

    def current(self, *, tenant_id: str, module: str, work_item_id: str,
                session: Any) -> dict[str, Any] | None:
        """Read exact tenant/module source current owner or None, without fallback."""
        tenant = _identifier(tenant_id, "MODULE_ASSIGNMENT_TENANT_INVALID")
        identity = _identifier(work_item_id, "MODULE_ASSIGNMENT_WORK_ID_INVALID")
        if module not in _MODULES or session is None:
            raise ModuleAssignmentError("MODULE_ASSIGNMENT_SCOPE_INVALID")
        try:
            row = self._current.find_one(
                {"tenant_id": tenant, "module": module, "work_item_id": identity},
                session=session,
            )
        except PyMongoError as error:
            raise ModuleAssignmentError("MODULE_ASSIGNMENT_PERSISTENCE_UNAVAILABLE") from error
        return {key: value for key, value in row.items() if key != "_id"} if row is not None else None

    def history(self, *, tenant_id: str, module: str, work_item_id: str,
                session: Any) -> tuple[dict[str, Any], ...]:
        """Read source audit events in exact revision order."""
        tenant = _identifier(tenant_id, "MODULE_ASSIGNMENT_TENANT_INVALID")
        identity = _identifier(work_item_id, "MODULE_ASSIGNMENT_WORK_ID_INVALID")
        if module not in _MODULES or session is None:
            raise ModuleAssignmentError("MODULE_ASSIGNMENT_SCOPE_INVALID")
        try:
            cursor = self._events.find(
                {"tenant_id": tenant, "module": module, "work_item_id": identity},
                session=session,
            ).sort("revision", ASCENDING)
            return tuple({key: value for key, value in row.items() if key != "_id"} for row in cursor)
        except PyMongoError as error:
            raise ModuleAssignmentError("MODULE_ASSIGNMENT_PERSISTENCE_UNAVAILABLE") from error

    def transition(
        self, *, tenant_id: str, module: str, work_item_id: str,
        actor_principal_id: str, expected_assignee_principal_id: str | None,
        recipient_principal_id: str | None, expected_revision: int,
        idempotency_key: str, reason: str, observed_at: datetime,
        session: Any,
    ) -> dict[str, Any]:
        """Append one source-native transition and current CAS in one transaction.

        First ASSIGN requires no prior lineage and expected_revision=0.
        REASSIGN and REVOKE require exact current ACTIVE assignment;
        RESTORE requires the exact REVOKED revision and a newly admitted worker. Replaying the same actor/key/payload returns only matching
        current source truth; superseded replay is rejected.
        """
        tenant = _identifier(tenant_id, "MODULE_ASSIGNMENT_TENANT_INVALID")
        identity = _identifier(work_item_id, "MODULE_ASSIGNMENT_WORK_ID_INVALID")
        actor = _identifier(actor_principal_id, "MODULE_ASSIGNMENT_ACTOR_INVALID")
        key = _identifier(idempotency_key, "MODULE_ASSIGNMENT_KEY_INVALID")
        if module not in _MODULES or session is None or type(expected_revision) is not int or expected_revision < 0:
            raise ModuleAssignmentError("MODULE_ASSIGNMENT_SCOPE_INVALID")
        if not isinstance(reason, str) or reason != reason.strip() or not 3 <= len(reason) <= 1000:
            raise ModuleAssignmentError("MODULE_ASSIGNMENT_REASON_INVALID")
        current_owner = (_identifier(expected_assignee_principal_id, "MODULE_ASSIGNMENT_OWNER_INVALID")
                         if expected_assignee_principal_id is not None else None)
        recipient = (_identifier(recipient_principal_id, "MODULE_ASSIGNMENT_RECIPIENT_INVALID")
                     if recipient_principal_id is not None else None)
        instant = _now(observed_at)
        operation = ("ASSIGN" if expected_revision == 0 else
                     "REVOKE" if recipient is None else
                     "RESTORE" if current_owner is None else "REASSIGN")
        if (operation not in _OPERATIONS or
                (operation == "ASSIGN" and (current_owner is not None or recipient is None)) or
                (operation in {"REASSIGN", "REVOKE"} and current_owner is None) or
                (operation == "RESTORE" and recipient is None) or
                (operation == "REASSIGN" and current_owner == recipient)):
            raise ModuleAssignmentError("MODULE_ASSIGNMENT_TRANSITION_INVALID")
        scope = {"tenant_id": tenant, "module": module, "work_item_id": identity}
        replay = {**scope, "actor_principal_id": actor, "idempotency_key": key}
        command = {
            **scope, "actor_principal_id": actor, "operation": operation,
            "expected_revision": expected_revision,
            "expected_assignee_principal_id": current_owner,
            "recipient_principal_id": recipient, "reason": reason,
        }
        fingerprint = sha3_512(
            dumps(command, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        try:
            prior = self._events.find_one(replay, session=session)
            if prior is not None:
                if prior.get("fingerprint") != fingerprint:
                    raise ModuleAssignmentConflict("MODULE_ASSIGNMENT_DIVERGENT_REPLAY")
                held = self._current.find_one(scope, session=session)
                if (held is None or held.get("revision") != prior["revision"]
                        or held.get("assignee_principal_id") != recipient):
                    raise ModuleAssignmentConflict("MODULE_ASSIGNMENT_REPLAY_SUPERSEDED")
                return {key: value for key, value in held.items() if key != "_id"}
            existing = self._current.find_one(scope, session=session)
            if expected_revision == 0:
                if existing is not None:
                    raise ModuleAssignmentConflict("MODULE_ASSIGNMENT_ALREADY_INITIALIZED")
            elif (existing is None or existing.get("revision") != expected_revision
                  or existing.get("assignee_principal_id") != current_owner
                  or existing.get("status") != ("REVOKED" if operation == "RESTORE" else "ACTIVE")):
                raise ModuleAssignmentConflict("MODULE_ASSIGNMENT_STALE_REVISION")
            revision = expected_revision + 1
            state = {
                **scope, "revision": revision,
                "assignee_principal_id": recipient,
                "status": "REVOKED" if recipient is None else "ACTIVE",
                "changed_at": instant.isoformat(),
            }
            if existing is None:
                self._current.insert_one(dict(state), session=session)
            else:
                changed = self._current.update_one(
                    {**scope, "revision": expected_revision,
                     "assignee_principal_id": current_owner,
                     "status": "REVOKED" if operation == "RESTORE" else "ACTIVE"},
                    {"$set": state}, session=session,
                )
                if changed.matched_count != 1:
                    raise ModuleAssignmentConflict("MODULE_ASSIGNMENT_CONCURRENT_CHANGE")
            self._events.insert_one(
                {**replay, "revision": revision, "fingerprint": fingerprint,
                 "operation": operation, "reason": reason,
                 "previous_assignee_principal_id": current_owner,
                 "recipient_principal_id": recipient,
                 "observed_at": instant.isoformat()}, session=session,
            )
            return state
        except (ModuleAssignmentConflict, ModuleAssignmentError):
            raise
        except DuplicateKeyError as error:
            raise ModuleAssignmentConflict("MODULE_ASSIGNMENT_CONCURRENT_CHANGE") from error
        except PyMongoError as error:
            raise ModuleAssignmentError("MODULE_ASSIGNMENT_PERSISTENCE_UNAVAILABLE") from error


__all__ = [
    "VERSION", "CURRENT_COLLECTION", "EVENT_COLLECTION", "ModuleAssignmentError",
    "ModuleAssignmentConflict", "ModuleAssignmentRegistry", "ensure_indexes",
]

# ARTIFACT: tools/eos/workspaces/persistence/tenant_module_assignment_registry.py
# VERSION: v1.1.1-P0-MONGO-DRIVER-ID-FREE-RECEIPT
# AUTHORITY BOUNDARY: No IAM/recipient admission is inferred from current records.
# TENANT POSTURE: Every event and CAS bound by tenant, module, task and actor.
# FAIL-CLOSED POSTURE: Missing history, stale versions, divergent replay deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
