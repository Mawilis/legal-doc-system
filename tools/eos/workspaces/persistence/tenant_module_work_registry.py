"""TITLE: WILSY OS Tenant Module Work Registry
VERSION: v1.5.2-P0-STRING-WORK-REVISION-LOOKUP
AUTHORITY: Tenant module work repository; caller independently enforces IAM.
EPITOME: Majority-transaction tenant registry, idempotency and principal-owned
completion until approved assignment edges are implemented.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/workspaces/persistence/tenant_module_work_registry.py
COLLABORATION / OWNERSHIP: TenantModuleWorkspaceService, module HTTP router,
My Work source projection, module work domain, tests.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.5.2-P0-STRING-WORK-REVISION-LOOKUP uses the independently hydrated string work ID as the exact revision-map key; no change to tenant, ownership or CAS.
HISTORICAL CHANGELOG: v1.5.1-P0-TYPED-SOURCE-ASSIGNMENT-REVISIONS requires exact nonnegative integer source revisions before building typed supervisor queue with no policy relaxation.
HISTORICAL CHANGELOG: v1.5.0-P0-REVOKED-OWNER-RESTORE-CAS permits exact null-owner revision CAS only for previously revoked tasks; never restores original creator automatically.
HISTORICAL CHANGELOG: v1.4.2-P0-SOURCE-OWNER-SYNTAX-REPAIR fixes owner/revision witness boolean grouping for Python parsing; no logic relaxation.
HISTORICAL CHANGELOG: v1.4.1-P0-SOURCE-OWNER-TYPED-CAS-READ gives Mongo owner CAS a heterogeneous typed query and exact string queue lookup for Pyright and runtime correctness.
HISTORICAL CHANGELOG: v1.4.0-P0-SUPERVISOR-CURRENT-OWNER-PROJECTION returns verified current assignee and revision in supervised and personal queues; revoked tasks have no assignee, creator remains intact.
HISTORICAL CHANGELOG: v1.3.2-P0-SOURCE-ASSIGNMENT-WITNESS adds current owner/revision source witness for same-transaction event-and-work CAS integration.
HISTORICAL CHANGELOG: v1.3.1-P0-OWNER-VERIFIED-PERSONAL-READ emits only the source-verified current assignee in personal work, preserving legacy owner fallback and fail-closed completion CAS.
HISTORICAL CHANGELOG: v1.3.0-P0-ATOMIC-MODULE-OWNER-CAS adds durable source owner/assignment revision, owner-backed completion and same-transaction CAS transfer; requires independent IAM and lineage adapter.
HISTORICAL CHANGELOG: v1.2.0-INDEXED-CREATOR-QUEUE adds a source-owned indexed creator/status read before limit to prevent cross-principal queue starvation; no delegation or grant.
HISTORICAL CHANGELOG: v1.1.0-ACTOR-BOUND-COMPLETION blocks one tenant worker from
completing another worker's item and repeats actor binding in Mongo CAS.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Non-owner receives not-found without item disclosure.
TENANT BOUNDARY: Tenant and creator principal must match on mutation.
AUTHORITY BOUNDARY: Creator ownership is not managerial reassignment authority.
TRANSACTION / IDEMPOTENCY BOUNDARY: Caller session, compare-and-set and existing
replay semantics; no synthetic audit or signature.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import replace
from datetime import timezone
from typing import Any

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

from tools.eos.workspaces.domain.tenant_module_work_item import (
    TenantModuleWorkItem,
    ModuleWorkItemError, ModuleWorkStatus,
    build_daily_queue,
    command_fingerprint,
)

COLLECTION = "tenant_module_work_items"
IDENTITY_INDEX = "module_work_tenant_identity_unique"
IDEMPOTENCY_INDEX = "module_work_tenant_idempotency_unique"
QUEUE_INDEX = "module_work_tenant_status_due"
PRINCIPAL_QUEUE_INDEX = "module_work_tenant_creator_status_due"
OWNER_QUEUE_INDEX = "module_work_tenant_owner_status_due"


class ModuleWorkRegistryError(RuntimeError):
    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class ModuleWorkRegistryConflict(ModuleWorkRegistryError):
    pass


class ModuleWorkRegistryNotFound(ModuleWorkRegistryError):
    pass


def _exact(value: object, code: str) -> str:
    if not isinstance(value, str) or not value or value != value.strip():
        raise ModuleWorkRegistryError(code)
    return value


def _session(value: object) -> object:
    if value is None:
        raise ModuleWorkRegistryError("MODULE_WORK_SESSION_REQUIRED")
    return value


def _collection(value: Any) -> Any:
    if value is None:
        raise ModuleWorkRegistryError("MODULE_WORK_COLLECTION_REQUIRED")
    return value


def _hydrate(row: Mapping[str, object]) -> TenantModuleWorkItem:
    try:
        projected = {
            "schema": row["schema"],
            **{key: row[key] for key in (
                "work_item_id", "tenant_id", "title", "description", "kind",
                "status", "priority", "created_by_principal_id", "due_at",
                "source_type", "source_id", "created_at", "updated_at",
                "completed_at", "completion_note",
            )},
        }
        return TenantModuleWorkItem.from_dict(projected)
    except (KeyError, TypeError, ValueError, ModuleWorkItemError) as error:
        raise ModuleWorkRegistryError("MODULE_WORK_CORRUPT_DOCUMENT") from error


def ensure_indexes(collection: Any) -> None:
    target = _collection(collection)
    try:
        target.create_index(
            [("tenant_id", ASCENDING), ("work_item_id", ASCENDING)],
            unique=True, name=IDENTITY_INDEX,
        )
        target.create_index(
            [("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)],
            unique=True, name=IDEMPOTENCY_INDEX,
        )
        target.create_index(
            [("tenant_id", ASCENDING), ("status", ASCENDING),
             ("due_at", ASCENDING), ("priority", ASCENDING)],
            name=QUEUE_INDEX,
        )
        target.create_index(
            [("tenant_id", ASCENDING), ("created_by_principal_id", ASCENDING),
             ("status", ASCENDING), ("due_at", ASCENDING), ("created_at", ASCENDING)],
            name=PRINCIPAL_QUEUE_INDEX,
        )
        target.create_index(
            [("tenant_id", ASCENDING), ("owner_principal_id", ASCENDING),
             ("status", ASCENDING), ("due_at", ASCENDING), ("created_at", ASCENDING)],
            name=OWNER_QUEUE_INDEX,
        )
    except PyMongoError as error:
        raise ModuleWorkRegistryError("MODULE_WORK_INDEX_UNAVAILABLE") from error


class TenantModuleWorkRegistry:
    """Durable, tenant-scoped creation and read projection."""

    __slots__ = ("_collection",)

    def __init__(self, collection: Any) -> None:
        self._collection = _collection(collection)

    def create_or_replay(
        self, item: TenantModuleWorkItem, *, idempotency_key: str,
        session: Any,
    ) -> TenantModuleWorkItem:
        if not isinstance(item, TenantModuleWorkItem):
            raise ModuleWorkRegistryError("MODULE_WORK_ITEM_REQUIRED")
        key = _exact(idempotency_key, "MODULE_WORK_IDEMPOTENCY_KEY_INVALID")
        caller_session = _session(session)
        fingerprint = command_fingerprint(item, key)
        coordinate = {"tenant_id": item.tenant_id, "idempotency_key": key}
        try:
            existing = self._collection.find_one(coordinate, session=caller_session)
            if existing is not None:
                if existing.get("command_fingerprint") != fingerprint:
                    raise ModuleWorkRegistryConflict("MODULE_WORK_DIVERGENT_REPLAY")
                return _hydrate(existing)
            document = item.to_dict()
            document.update({
                "owner_principal_id": item.created_by_principal_id,
                "assignment_revision": 0,
                "idempotency_key": key,
                "command_fingerprint": fingerprint,
            })
            self._collection.insert_one(document, session=caller_session)
            return item
        except ModuleWorkRegistryConflict:
            raise
        except DuplicateKeyError as error:
            try:
                raced = self._collection.find_one(coordinate, session=caller_session)
            except PyMongoError as read_error:
                raise ModuleWorkRegistryError("MODULE_WORK_PERSISTENCE_UNAVAILABLE") from read_error
            if raced is not None and raced.get("command_fingerprint") == fingerprint:
                return _hydrate(raced)
            raise ModuleWorkRegistryConflict("MODULE_WORK_DUPLICATE_OR_DIVERGENT_COMMAND") from error
        except PyMongoError as error:
            raise ModuleWorkRegistryError("MODULE_WORK_PERSISTENCE_UNAVAILABLE") from error

    def get(
        self, *, tenant_id: str, work_item_id: str, session: Any,
    ) -> TenantModuleWorkItem:
        tenant = _exact(tenant_id, "MODULE_WORK_TENANT_INVALID")
        identity = _exact(work_item_id, "MODULE_WORK_ID_INVALID")
        caller_session = _session(session)
        try:
            row = self._collection.find_one(
                {"tenant_id": tenant, "work_item_id": identity},
                session=caller_session,
            )
        except PyMongoError as error:
            raise ModuleWorkRegistryError("MODULE_WORK_PERSISTENCE_UNAVAILABLE") from error
        if row is None:
            raise ModuleWorkRegistryNotFound("MODULE_WORK_NOT_FOUND")
        return _hydrate(row)

    def list_for_tenant(
        self, *, tenant_id: str, session: Any, limit: int = 250,
    ) -> tuple[TenantModuleWorkItem, ...]:
        tenant = _exact(tenant_id, "MODULE_WORK_TENANT_INVALID")
        caller_session = _session(session)
        if type(limit) is not int or not 1 <= limit <= 1000:
            raise ModuleWorkRegistryError("MODULE_WORK_LIMIT_INVALID")
        try:
            cursor = self._collection.find(
                {"tenant_id": tenant}, session=caller_session,
            ).sort([("due_at", ASCENDING), ("created_at", ASCENDING)]).limit(limit)
            return tuple(_hydrate(row) for row in cursor)
        except PyMongoError as error:
            raise ModuleWorkRegistryError("MODULE_WORK_PERSISTENCE_UNAVAILABLE") from error

    def complete(
        self, *, tenant_id: str, work_item_id: str, principal_id: str,
        completion_note: str, now: Any, session: Any,
    ) -> TenantModuleWorkItem:
        """Complete only work created by the exact authenticated principal.

        No assignment authority is implied by tenant/module IAM. Until EOS has
        a governed effective-dated assignee edge, the maker is the sole owner.
        This check precedes terminal replay; CAS repeats it to deny races.
        """
        tenant = _exact(tenant_id, "MODULE_WORK_TENANT_INVALID")
        identity = _exact(work_item_id, "MODULE_WORK_ID_INVALID")
        actor = _exact(principal_id, "MODULE_WORK_ACTOR_REQUIRED")
        caller_session = _session(session)
        try:
            persisted = self._collection.find_one(
                {"tenant_id": tenant, "work_item_id": identity},
                session=caller_session,
            )
        except PyMongoError as error:
            raise ModuleWorkRegistryError("MODULE_WORK_PERSISTENCE_UNAVAILABLE") from error
        if persisted is None:
            raise ModuleWorkRegistryNotFound("MODULE_WORK_NOT_FOUND")
        current = _hydrate(persisted)
        assigned_revision = persisted.get("assignment_revision", 0)
        if type(assigned_revision) is not int or assigned_revision < 0:
            raise ModuleWorkRegistryError("MODULE_WORK_ASSIGNMENT_REVISION_CORRUPT")
        owner = persisted.get(
            "owner_principal_id", current.created_by_principal_id
        )
        if not isinstance(owner, str) or owner != actor:
            raise ModuleWorkRegistryNotFound("MODULE_WORK_NOT_FOUND")
        if current.status is ModuleWorkStatus.COMPLETED:
            if current.completion_note == completion_note:
                return current
            raise ModuleWorkRegistryConflict("MODULE_WORK_DIVERGENT_COMPLETION_REPLAY")
        if current.status is ModuleWorkStatus.CANCELLED:
            raise ModuleWorkRegistryConflict("MODULE_WORK_TERMINAL_STATE")
        updated = replace(
            current, status=ModuleWorkStatus.COMPLETED,
            updated_at=now, completed_at=now, completion_note=completion_note,
        )
        try:
            result = self._collection.update_one(
                {"tenant_id": tenant, "work_item_id": identity,
                 "status": current.status.value,
                 "owner_principal_id": actor if "owner_principal_id" in persisted else {"$exists": False},
                 "assignment_revision": assigned_revision if "assignment_revision" in persisted else {"$exists": False}},
                {"$set": updated.to_dict()}, session=caller_session,
            )
        except PyMongoError as error:
            raise ModuleWorkRegistryError("MODULE_WORK_PERSISTENCE_UNAVAILABLE") from error
        if getattr(result, "matched_count", 0) != 1:
            raise ModuleWorkRegistryConflict("MODULE_WORK_CONCURRENT_TRANSITION")
        return updated

    def source_assignment_state(
        self, *, tenant_id: str, work_item_id: str, session: Any,
    ) -> tuple[str | None, int, TenantModuleWorkItem]:
        """Read current task-owner CAS witness in the caller's transaction."""
        tenant = _exact(tenant_id, "MODULE_WORK_TENANT_INVALID")
        identity = _exact(work_item_id, "MODULE_WORK_ID_INVALID")
        tx = _session(session)
        try:
            row = self._collection.find_one(
                {"tenant_id": tenant, "work_item_id": identity}, session=tx,
            )
        except PyMongoError as error:
            raise ModuleWorkRegistryError("MODULE_WORK_PERSISTENCE_UNAVAILABLE") from error
        if row is None:
            raise ModuleWorkRegistryNotFound("MODULE_WORK_NOT_FOUND")
        item = _hydrate(row)
        owner = row.get("owner_principal_id", item.created_by_principal_id)
        revision = row.get("assignment_revision", 0)
        if (
            (owner is not None and (not isinstance(owner, str) or not owner))
            or type(revision) is not int or revision < 0
        ):
            raise ModuleWorkRegistryError("MODULE_WORK_ASSIGNMENT_SOURCE_CORRUPT")
        return owner, revision, item

    def transfer_owner(
        self, *, tenant_id: str, work_item_id: str,
        expected_owner_principal_id: str | None, expected_revision: int,
        recipient_principal_id: str | None, now: Any, session: Any,
    ) -> TenantModuleWorkItem:
        """Compare-and-set current source owner and assignment revision.

        An independently authorized service must write source lineage in the
        SAME Mongo transaction. This primitive grants no IAM or delegation.
        """
        tenant = _exact(tenant_id, "MODULE_WORK_TENANT_INVALID")
        identity = _exact(work_item_id, "MODULE_WORK_ID_INVALID")
        expected_owner = (
            _exact(expected_owner_principal_id, "MODULE_WORK_OWNER_INVALID")
            if expected_owner_principal_id is not None else None
        )
        if expected_owner is None and expected_revision == 0:
            raise ModuleWorkRegistryError("MODULE_WORK_UNINITIALIZED_RECOVERY_DENIED")
        tx = _session(session)
        if (type(expected_revision) is not int or expected_revision < 0
                or not hasattr(now, "tzinfo") or now.tzinfo is None
                or now.utcoffset() is None):
            raise ModuleWorkRegistryError("MODULE_WORK_ASSIGNMENT_INPUT_INVALID")
        if recipient_principal_id is not None:
            _exact(recipient_principal_id, "MODULE_WORK_RECIPIENT_INVALID")
        try:
            row = self._collection.find_one(
                {"tenant_id": tenant, "work_item_id": identity}, session=tx,
            )
            if row is None:
                raise ModuleWorkRegistryNotFound("MODULE_WORK_NOT_FOUND")
            current = _hydrate(row)
            if current.status not in (
                ModuleWorkStatus.OPEN, ModuleWorkStatus.IN_PROGRESS,
                ModuleWorkStatus.BLOCKED,
            ):
                raise ModuleWorkRegistryConflict("MODULE_WORK_NOT_ACTIONABLE")
            owner = row.get("owner_principal_id", current.created_by_principal_id)
            revision = row.get("assignment_revision", 0)
            if (owner != expected_owner or revision != expected_revision
                    or not isinstance(revision, int)):
                raise ModuleWorkRegistryConflict("MODULE_WORK_STALE_ASSIGNMENT")
            cas: dict[str, Any] = {"tenant_id": tenant, "work_item_id": identity,
                   "status": current.status.value, "updated_at": current.updated_at.isoformat()}
            if "owner_principal_id" in row:
                cas["owner_principal_id"] = expected_owner
            else:
                cas["owner_principal_id"] = {"$exists": False}
            if "assignment_revision" in row:
                cas["assignment_revision"] = expected_revision
            else:
                cas["assignment_revision"] = {"$exists": False}
            updated = self._collection.update_one(
                cas, {"$set": {
                    "owner_principal_id": recipient_principal_id,
                    "assignment_revision": expected_revision + 1,
                    "updated_at": now.astimezone(timezone.utc).isoformat(),
                }}, session=tx,
            )
            if updated.matched_count != 1:
                raise ModuleWorkRegistryConflict("MODULE_WORK_CONCURRENT_ASSIGNMENT")
            return replace(current, updated_at=now.astimezone(timezone.utc))
        except (ModuleWorkRegistryNotFound, ModuleWorkRegistryConflict, ModuleWorkRegistryError):
            raise
        except PyMongoError as error:
            raise ModuleWorkRegistryError("MODULE_WORK_PERSISTENCE_UNAVAILABLE") from error

    def daily_queue_for_principal(
        self, *, tenant_id: str, principal_id: str, now: Any,
        session: Any, limit: int = 250,
    ) -> tuple[dict[str, object], ...]:
        """Read the authenticated creator's actionable module work before limiting.

        This is creator ownership, not delegated assignment. Caller must first
        admit module read IAM and entitlement, and must bind principal_id to the
        authenticated identity. No other principal's work may enter this query.
        """
        tenant = _exact(tenant_id, "MODULE_WORK_TENANT_INVALID")
        principal = _exact(principal_id, "MODULE_WORK_PRINCIPAL_INVALID")
        tx = _session(session)
        if type(limit) is not int or not 1 <= limit <= 1000:
            raise ModuleWorkRegistryError("MODULE_WORK_LIMIT_INVALID")
        try:
            rows = self._collection.find(
                {"tenant_id": tenant,
                 "$or": [
                     {"owner_principal_id": principal},
                     {"owner_principal_id": {"$exists": False},
                      "created_by_principal_id": principal},
                 ],
                 "status": {"$in": [
                     ModuleWorkStatus.OPEN.value,
                     ModuleWorkStatus.IN_PROGRESS.value,
                     ModuleWorkStatus.BLOCKED.value,
                 ]}},
                session=tx,
            ).sort([("due_at", ASCENDING), ("created_at", ASCENDING)]).limit(limit)
            snapshots = tuple(rows)
            items = tuple(_hydrate(row) for row in snapshots)
            if any(
                item.tenant_id != tenant
                or row.get("owner_principal_id", item.created_by_principal_id) != principal
                for item, row in zip(items, snapshots, strict=True)
            ):
                raise ModuleWorkRegistryError("MODULE_WORK_PRINCIPAL_SOURCE_INVALID")
            revisions = {
                row["work_item_id"]: row.get("assignment_revision", 0)
                for row in snapshots
            }
            if any(type(revision) is not int or revision < 0
                   for revision in revisions.values()):
                raise ModuleWorkRegistryError("MODULE_WORK_ASSIGNMENT_SOURCE_CORRUPT")
            return tuple({
                **item, "owner_principal_id": principal,
                "assignment_revision": revisions[str(item["work_item_id"])],
            } for item in build_daily_queue(items, tenant_id=tenant, now=now))
        except PyMongoError as error:
            raise ModuleWorkRegistryError("MODULE_WORK_PERSISTENCE_UNAVAILABLE") from error

    def daily_queue(
        self, *, tenant_id: str, now: Any, session: Any, limit: int = 250,
    ) -> tuple[dict[str, object], ...]:
        """Read supervisor inventory with source-verified current owners.

        This is tenant inventory only; a personal My Work projection must use
        daily_queue_for_principal and independent IAM. No assignee is inferred
        from immutable creator after a recorded revocation.
        """
        tenant = _exact(tenant_id, "MODULE_WORK_TENANT_INVALID")
        tx = _session(session)
        if type(limit) is not int or not 1 <= limit <= 1000:
            raise ModuleWorkRegistryError("MODULE_WORK_LIMIT_INVALID")
        try:
            rows = tuple(self._collection.find(
                {"tenant_id": tenant, "status": {"$in": [
                    ModuleWorkStatus.OPEN.value,
                    ModuleWorkStatus.IN_PROGRESS.value,
                    ModuleWorkStatus.BLOCKED.value,
                ]}}, session=tx,
            ).sort([("due_at", ASCENDING), ("created_at", ASCENDING)]).limit(limit))
            items = tuple(_hydrate(row) for row in rows)
            if any(item.tenant_id != tenant for item in items):
                raise ModuleWorkRegistryError("MODULE_WORK_SOURCE_TENANT_MISMATCH")
            owners = {
                item.work_item_id: row.get(
                    "owner_principal_id", item.created_by_principal_id,
                )
                for item, row in zip(items, rows, strict=True)
            }
            revisions: dict[str, int] = {}
            for item, row in zip(items, rows, strict=True):
                revision = row.get("assignment_revision", 0)
                if not isinstance(revision, int) or type(revision) is not int or revision < 0:
                    raise ModuleWorkRegistryError("MODULE_WORK_ASSIGNMENT_SOURCE_CORRUPT")
                revisions[item.work_item_id] = revision
            if any(
                (owner is not None and (not isinstance(owner, str) or not owner))
                for owner in owners.values()
            ):
                raise ModuleWorkRegistryError("MODULE_WORK_ASSIGNMENT_SOURCE_CORRUPT")
            return tuple({
                **item,
                "owner_principal_id": owners[str(item["work_item_id"])],
                "assignment_revision": revisions[str(item["work_item_id"])],
            } for item in build_daily_queue(items, tenant_id=tenant, now=now))
        except PyMongoError as error:
            raise ModuleWorkRegistryError("MODULE_WORK_PERSISTENCE_UNAVAILABLE") from error


__all__ = [
    "COLLECTION", "TenantModuleWorkRegistry", "ModuleWorkRegistryConflict",
    "ModuleWorkRegistryError", "ModuleWorkRegistryNotFound", "ensure_indexes",
]

# ARTIFACT: tools/eos/workspaces/persistence/tenant_module_work_registry.py
# VERSION: v1.5.2-P0-STRING-WORK-REVISION-LOOKUP
# AUTHORITY BOUNDARY: Existing IAM + principal ownership; no delegation.
# TENANT POSTURE: Exact tenant and creator CAS for completion.
# FAIL-CLOSED POSTURE: Non-owner denied even on completed-item replay.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
