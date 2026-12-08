"""TITLE: WILSY OS Immutable Tenant Module Completion Audit
VERSION: v1.0.0-P0-MODULE-COMPLETION-CUSTODY
AUTHORITY: Durable source-owned Operations/Intelligence completion evidence.
EPITOME: One immutable completion event per source task, actor, before/after
         and owner revision, written in the same transaction as source CAS.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/workspaces/persistence/tenant_module_completion_audit_registry.py
COLLABORATION / OWNERSHIP: Tenant module workspace service, registry, HTTP
         completion readback and exact-head real-Mongo certification.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.0-P0-MODULE-COMPLETION-CUSTODY records and verifies immutable
           source-completion evidence, not task status or new IAM authority.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Exact scoped work and actor; no employee PII.
TENANT BOUNDARY: Tenant/module/work unique completion event and read.
AUTHORITY BOUNDARY: Command caller must separately check current worker
                    authority and source owner; event cannot grant access.
TRANSACTION BOUNDARY: Caller owns one majority/snapshot Mongo transaction;
                      failed event insert aborts completion source update.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from hashlib import sha3_512
from json import dumps
from typing import Any, Final

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

from tools.eos.workspaces.domain.tenant_module_work_item import (
    TenantModuleWorkItem, ModuleWorkStatus,
)

VERSION: Final[str] = "v1.0.0-P0-MODULE-COMPLETION-CUSTODY"
COLLECTION: Final[str] = "tenant_module_work_completion_events"
_ALLOWED: Final[frozenset[str]] = frozenset({"operations", "intelligence"})
_ACTIONABLE: Final[frozenset[str]] = frozenset({"OPEN", "IN_PROGRESS", "BLOCKED"})


class ModuleCompletionAuditError(RuntimeError):
    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class ModuleCompletionAuditConflict(ModuleCompletionAuditError):
    pass


def _coordinate(tenant_id: str, module: str, work_item_id: str, session: Any):
    if (not isinstance(tenant_id, str) or not tenant_id
            or tenant_id != tenant_id.strip()
            or module not in _ALLOWED
            or not isinstance(work_item_id, str) or not work_item_id
            or work_item_id != work_item_id.strip() or session is None):
        raise ModuleCompletionAuditError("MODULE_COMPLETION_SCOPE_INVALID")
    return {"tenant_id": tenant_id, "module": module, "work_item_id": work_item_id}


def _canonical(event: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in event.items() if k != "_id"}


def ensure_indexes(collection: Any) -> None:
    if collection is None:
        raise ModuleCompletionAuditError("MODULE_COMPLETION_COLLECTION_REQUIRED")
    try:
        collection.create_index(
            [("tenant_id", ASCENDING), ("module", ASCENDING),
             ("work_item_id", ASCENDING)],
            unique=True, name="module_completion_unique_source",
        )
        collection.create_index(
            [("tenant_id", ASCENDING), ("actor_principal_id", ASCENDING),
             ("completed_at", ASCENDING)],
            name="module_completion_actor_history",
        )
    except PyMongoError as error:
        raise ModuleCompletionAuditError("MODULE_COMPLETION_INDEX_UNAVAILABLE") from error


class ModuleCompletionAuditRegistry:
    __slots__ = ("_events",)

    def __init__(self, events: Any) -> None:
        if events is None:
            raise ModuleCompletionAuditError("MODULE_COMPLETION_COLLECTION_REQUIRED")
        self._events = events

    def read(
        self, *, tenant_id: str, module: str, work_item_id: str, session: Any,
    ) -> dict[str, Any] | None:
        query = _coordinate(tenant_id, module, work_item_id, session)
        try:
            event = self._events.find_one(query, session=session)
        except PyMongoError as error:
            raise ModuleCompletionAuditError("MODULE_COMPLETION_READ_UNAVAILABLE") from error
        return _canonical(event) if event is not None else None

    def persist(
        self, *, tenant_id: str, module: str, work_item_id: str,
        actor_principal_id: str, owner_principal_id: str,
        assignment_revision: int, before: TenantModuleWorkItem,
        after: TenantModuleWorkItem, session: Any,
    ) -> dict[str, Any]:
        query = _coordinate(tenant_id, module, work_item_id, session)
        if (not isinstance(actor_principal_id, str) or not actor_principal_id
                or actor_principal_id != owner_principal_id
                or type(assignment_revision) is not int or assignment_revision < 0
                or not isinstance(before, TenantModuleWorkItem)
                or not isinstance(after, TenantModuleWorkItem)
                or before.tenant_id != tenant_id or after.tenant_id != tenant_id
                or before.work_item_id != work_item_id or after.work_item_id != work_item_id
                or before.status.value not in _ACTIONABLE
                or after.status is not ModuleWorkStatus.COMPLETED
                or not after.completion_note or after.completed_at is None
                or after.created_by_principal_id != before.created_by_principal_id):
            raise ModuleCompletionAuditError("MODULE_COMPLETION_EVIDENCE_INVALID")
        event = {
            **query, "operation": "COMPLETE",
            "actor_principal_id": actor_principal_id,
            "owner_principal_id": owner_principal_id,
            "assignment_revision": assignment_revision,
            "before_status": before.status.value,
            "before_updated_at": before.updated_at.isoformat(),
            "after_status": after.status.value,
            "after_updated_at": after.updated_at.isoformat(),
            "completed_at": after.completed_at.isoformat(),
            "completion_note": after.completion_note,
        }
        material = dumps(event, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        event["fingerprint"] = sha3_512(material.encode("utf-8")).hexdigest()
        try:
            existing = self._events.find_one(query, session=session)
            if existing is not None:
                raise ModuleCompletionAuditConflict("MODULE_COMPLETION_ALREADY_RECORDED")
            self._events.insert_one(dict(event), session=session)
            return event
        except ModuleCompletionAuditConflict:
            raise
        except DuplicateKeyError as error:
            raise ModuleCompletionAuditConflict("MODULE_COMPLETION_CONCURRENT_RECORD") from error
        except PyMongoError as error:
            raise ModuleCompletionAuditError("MODULE_COMPLETION_WRITE_UNAVAILABLE") from error

    def verify(
        self, *, event: dict[str, Any] | None, task: TenantModuleWorkItem,
        owner_principal_id: str | None, assignment_revision: int,
    ) -> dict[str, Any]:
        """Readback only succeeds if immutable event matches persisted task truth."""
        if event is None or not isinstance(task, TenantModuleWorkItem):
            raise ModuleCompletionAuditError("MODULE_COMPLETION_AUDIT_MISSING")
        if (event.get("operation") != "COMPLETE"
                or event.get("tenant_id") != task.tenant_id
                or event.get("work_item_id") != task.work_item_id
                or event.get("module") not in _ALLOWED
                or event.get("actor_principal_id") != owner_principal_id
                or event.get("owner_principal_id") != owner_principal_id
                or event.get("assignment_revision") != assignment_revision
                or event.get("before_status") not in _ACTIONABLE
                or event.get("after_status") != "COMPLETED"
                or task.status is not ModuleWorkStatus.COMPLETED
                or event.get("completion_note") != task.completion_note
                or event.get("completed_at") != (
                    task.completed_at.isoformat() if task.completed_at else None)
                or event.get("after_updated_at") != task.updated_at.isoformat()):
            raise ModuleCompletionAuditError("MODULE_COMPLETION_SOURCE_MISMATCH")
        unsigned = {k: v for k, v in event.items() if k != "fingerprint"}
        expected = sha3_512(
            dumps(unsigned, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
        ).hexdigest()
        if event.get("fingerprint") != expected:
            raise ModuleCompletionAuditError("MODULE_COMPLETION_FINGERPRINT_INVALID")
        return event


__all__ = [
    "VERSION", "COLLECTION", "ModuleCompletionAuditRegistry",
    "ModuleCompletionAuditError", "ModuleCompletionAuditConflict", "ensure_indexes",
]

# ARTIFACT: tools/eos/workspaces/persistence/tenant_module_completion_audit_registry.py
# VERSION: v1.0.0-P0-MODULE-COMPLETION-CUSTODY
# AUTHORITY BOUNDARY: Immutable source evidence, never role or work permission.
# TENANT POSTURE: Exact tenant/module/task and actor.
# FAIL-CLOSED POSTURE: Absent or mismatched completion event rejects success.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
