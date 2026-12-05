"""TITLE: WILSY OS Tenant Module Workspace Service
VERSION: v1.8.1-P0-TYPED-ASSIGNMENT-CURRENTNESS
AUTHORITY: Independently IAM-authorized Operations/Intelligence module service.
EPITOME: Tenant product entitlement, durable personal work creation and
principal-owned completion, not ungoverned task reassignment.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/workspaces/service/tenant_module_workspace_service.py
COLLABORATION / OWNERSHIP: Tenant module registry, HTTP module router,
tenant entitlement sources and unified My Work reader.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.8.1-P0-TYPED-ASSIGNMENT-CURRENTNESS explicitly narrows verified assignment revisions and typed transition arguments without altering IAM, replay or source CAS.
HISTORICAL CHANGELOG: v1.8.0-P0-REVOKED-WORKER-PERSONAL-READ-FREEZE rechecks live IAM, tenant membership and workforce currentness on delegated personal-work reads, preserving historical source rows while denying revoked worker visibility.
HISTORICAL CHANGELOG: v1.7.0-P0-ADMITTED-MODULE-WORKER-PICKER adds bounded indexed tenant-member cursor selection with each candidate verified by current module-specific workforce and IAM authority.
HISTORICAL CHANGELOG: v1.6.0-P0-REVOKED-TASK-ASSIGNMENT-RECOVERY accepts only exact source and lineage REVOKED state for manager-controlled restoration to newly verified recipient.
HISTORICAL CHANGELOG: v1.5.0-P0-SUPERVISOR-COMPLETION-REVIEW adds source-verified supervisor completion review with distinct manager IAM responsibility and explicitly non-WORM custody status.
HISTORICAL CHANGELOG: v1.4.0-P0-MODULE-COMPLETION-IMMUTABLE-CUSTODY commits completion event with source CAS and validates independent audit readback.
HISTORICAL CHANGELOG: v1.3.1-P0-ASSIGNEE-LIVE-COMPLETION-CURRENTNESS revalidates reassigned worker IAM and workforce status before source completion; creator-only historical tasks preserve existing guards.
HISTORICAL CHANGELOG: v1.3.0-P0-TENANT-MODULE-ASSIGNMENT-COMPOSER binds exact source owner CAS to immutable assignment lineage and current recipient admission inside one caller-owned transaction.
HISTORICAL CHANGELOG: v1.2.1-ENTITLEMENT-STATE-TYPED-READBACK reads canonical string entitlement lifecycle without invalid enum .value; no policy relaxation.
HISTORICAL CHANGELOG: v1.2.0-INDEXED-PERSONAL-MODULE-QUEUE exposes indexed creator-owned actionable read after entitlement, distinct from tenant-wide workspace inventory.
HISTORICAL CHANGELOG: v1.1.0-PRINCIPAL-OWNED-EXECUTION binds module completion to
the authenticated actor and preserves caller-owned transaction semantics.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No employee PII or unverified assignment inference.
TENANT BOUNDARY: Existing tenant entitlement and actor-bound repository mutation.
AUTHORITY BOUNDARY: Work creator only until authorized assignment graph exists.
TRANSACTION / IDEMPOTENCY BOUNDARY: Registry owns idempotency and CAS; caller
owns majority transaction.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime
from hashlib import sha3_256
from typing import Any

from tools.eos.workspaces.persistence.tenant_module_completion_audit_registry import (
    ModuleCompletionAuditRegistry, ModuleCompletionAuditError,
)
from tools.eos.workspaces.persistence.tenant_module_assignment_registry import (
    ModuleAssignmentRegistry, ModuleAssignmentConflict,
)
from tools.eos.workspaces.service.tenant_module_work_recipient_admission import (
    require_current_module_recipient, ModuleRecipientAdmissionDenied,
)
from pymongo.errors import PyMongoError
from tools.eos.workspaces.domain.tenant_module_work_item import ModuleWorkStatus
from tools.eos.saas.entitlement.product_catalogue import TenantProductId, get_tenant_product
from tools.eos.saas.entitlement.tenant_product_entitlement_composer import derive_tenant_product_entitlement_id
from tools.eos.saas.entitlement.tenant_product_entitlement_registry import (
    TenantProductEntitlementRegistryError,
    TenantProductEntitlementRegistryNotFoundError,
    get_current,
)
from tools.eos.saas.domain.tenant_product_entitlement import TenantProductEntitlementState
from tools.eos.workspaces.domain.tenant_module_work_item import (
    TenantModuleWorkItem, ModuleWorkKind, ModuleWorkPriority,
)
from tools.eos.workspaces.persistence.tenant_module_work_registry import (
    TenantModuleWorkRegistry,
)


class TenantModuleWorkspaceError(RuntimeError):
    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class TenantModuleWorkspaceService:
    """Compose one exact product entitlement with its isolated tenant work queue."""

    __slots__ = ("_registry", "_product_id", "_history", "_current", "_assignments", "_database", "_completion_audit")

    def __init__(
        self, registry: TenantModuleWorkRegistry, product_id: TenantProductId,
        history_collection: Any, current_collection: Any,
        assignment_registry: ModuleAssignmentRegistry | None = None,
        database: Any = None,
        completion_audit: ModuleCompletionAuditRegistry | None = None,
    ) -> None:
        if not isinstance(registry, TenantModuleWorkRegistry):
            raise TenantModuleWorkspaceError("MODULE_WORK_REGISTRY_REQUIRED")
        if product_id not in {TenantProductId.OPERATIONS, TenantProductId.INTELLIGENCE}:
            raise TenantModuleWorkspaceError("MODULE_WORK_PRODUCT_UNSUPPORTED")
        if history_collection is None or current_collection is None:
            raise TenantModuleWorkspaceError("MODULE_WORK_ENTITLEMENT_DEPENDENCIES_REQUIRED")
        self._registry, self._product_id = registry, product_id
        self._history, self._current = history_collection, current_collection
        self._assignments, self._database = assignment_registry, database
        self._completion_audit = completion_audit

    def _require_product(self, tenant_id: str, session: Any):
        try:
            descriptor = get_tenant_product(self._product_id)
            entitlement_id = derive_tenant_product_entitlement_id(tenant_id, self._product_id)
            entitlement = get_current(
                tenant_id, entitlement_id, self._history, self._current, session=session,
            )
        except TenantProductEntitlementRegistryNotFoundError as error:
            raise TenantModuleWorkspaceError("MODULE_WORK_PRODUCT_NOT_ENTITLED") from error
        except (TenantProductEntitlementRegistryError, ValueError, TypeError) as error:
            raise TenantModuleWorkspaceError("MODULE_WORK_ENTITLEMENT_UNAVAILABLE") from error
        if (
            entitlement is None
            or descriptor.product_id is not self._product_id
            or entitlement.tenant_id != tenant_id
            or entitlement.entitlement_id != entitlement_id
            or entitlement.product_id is not self._product_id
            or entitlement.lifecycle_state is not TenantProductEntitlementState.ACTIVE
        ):
            raise TenantModuleWorkspaceError("MODULE_WORK_PRODUCT_NOT_ENTITLED")
        return entitlement

    def read_workspace(self, *, tenant_id: str, now: datetime, session: Any) -> dict[str, Any]:
        entitlement = self._require_product(tenant_id, session)
        return {
            "entitlement_id": entitlement.entitlement_id,
            "entitlement_revision": entitlement.lifecycle_revision,
            "entitlement_fingerprint": entitlement.fingerprint,
            "entitlement_state": entitlement.lifecycle_state,
            "items": self._registry.daily_queue(tenant_id=tenant_id, now=now, session=session),
        }

    def daily_queue(self, *, tenant_id: str, now: datetime, session: Any):
        return self.read_workspace(tenant_id=tenant_id, now=now, session=session)["items"]

    def daily_queue_for_principal(
        self, *, tenant_id: str, principal_id: str, now: datetime, session: Any,
    ) -> tuple[dict[str, object], ...]:
        """Return source-owned current creator work after product entitlement.

        This read does not admit IAM; the HTTP source must bind the principal
        from its authenticated context and enforce the module's read operation.
        """
        self._require_product(tenant_id, session)
        rows = self._registry.daily_queue_for_principal(
            tenant_id=tenant_id, principal_id=principal_id,
            now=now, session=session,
        )
        # A persisted owner pointer is not a current workforce admission.
        # Recheck the authenticated worker when at least one task was delegated.
        # Do not delete or reassign historical work on a read: revoked work
        # remains visible to authorized managers for governed recovery.
        revisions: list[int] = []
        for row in rows:
            revision = row.get("assignment_revision")
            if (
                type(revision) is not int
                or row.get("owner_principal_id") != principal_id
            ):
                raise TenantModuleWorkspaceError("MODULE_PERSONAL_WORK_OWNER_SOURCE_INVALID")
            assert isinstance(revision, int)
            if revision < 0:
                raise TenantModuleWorkspaceError("MODULE_PERSONAL_WORK_OWNER_SOURCE_INVALID")
            revisions.append(revision)
        if any(revision > 0 for revision in revisions):
            if self._database is None or self._assignments is None:
                raise TenantModuleWorkspaceError("MODULE_WORK_RECIPIENT_SOURCE_UNAVAILABLE")
            module = (
                "operations" if self._product_id is TenantProductId.OPERATIONS
                else "intelligence"
            )
            require_current_module_recipient(
                module=module, tenant_id=tenant_id,
                recipient_principal_id=principal_id,
                database=self._database, session=session, observed_at=now,
            )
        return rows

    def create(
        self, *, tenant_id: str, principal_id: str, title: str, description: str,
        kind: ModuleWorkKind, priority: ModuleWorkPriority, due_at: datetime | None,
        source_type: str | None, source_id: str | None, idempotency_key: str,
        now: datetime, session: Any,
    ) -> TenantModuleWorkItem:
        self._require_product(tenant_id, session)
        if not isinstance(idempotency_key, str) or not idempotency_key or idempotency_key != idempotency_key.strip():
            raise TenantModuleWorkspaceError("MODULE_WORK_IDEMPOTENCY_KEY_INVALID")
        stable_id = "tmw_" + sha3_256(
            (tenant_id + "\0" + self._product_id.value + "\0" + idempotency_key).encode("utf-8")
        ).hexdigest()[:32]
        item = TenantModuleWorkItem.create(
            tenant_id=tenant_id, title=title, description=description, kind=kind,
            priority=priority, created_by_principal_id=principal_id, due_at=due_at,
            source_type=source_type, source_id=source_id, now=now,
        )
        return self._registry.create_or_replay(
            replace(item, work_item_id=stable_id), idempotency_key=idempotency_key,
            session=session,
        )

    def eligible_assignment_recipients(
        self, *, tenant_id: str, now: datetime, session: Any,
        after_principal_id: str | None = None, limit: int = 50,
    ) -> dict[str, Any]:
        """Read current, module-admitted worker principals for manager selection.

        Manager authority is separately checked twice by the HTTP caller,
        including within this transaction. Every candidate is rechecked using
        the same current workforce and IAM gate as assignment execution.
        No invented worker names or employee relationships are returned.
        """
        if (self._database is None or session is None
                or not isinstance(tenant_id, str) or not tenant_id
                or tenant_id != tenant_id.strip()
                or type(limit) is not int or not 1 <= limit <= 50
                or not isinstance(now, datetime) or now.tzinfo is None
                or now.utcoffset() is None):
            raise TenantModuleWorkspaceError("MODULE_RECIPIENT_PICKER_INVALID")
        if after_principal_id is not None and (
                not isinstance(after_principal_id, str)
                or not after_principal_id
                or after_principal_id != after_principal_id.strip()):
            raise TenantModuleWorkspaceError("MODULE_RECIPIENT_CURSOR_INVALID")
        self._require_product(tenant_id, session)
        module = "operations" if self._product_id is TenantProductId.OPERATIONS else "intelligence"
        query: dict[str, Any] = {"tenant_id": tenant_id, "status": "ACTIVE"}
        if after_principal_id is not None:
            query["principal_id"] = {"$gt": after_principal_id}
        try:
            records = tuple(self._database["tenant_memberships"].find(
                query, {"_id": 0, "principal_id": 1}, session=session,
            ).sort("principal_id", 1).limit(200))
        except PyMongoError as error:
            raise TenantModuleWorkspaceError("MODULE_RECIPIENT_PICKER_UNAVAILABLE") from error
        admitted: list[dict[str, str]] = []
        last_scanned = after_principal_id
        for record in records:
            pid = record.get("principal_id")
            if not isinstance(pid, str) or not pid or pid != pid.strip():
                raise TenantModuleWorkspaceError("MODULE_RECIPIENT_PICKER_CORRUPT")
            last_scanned = pid
            try:
                require_current_module_recipient(
                    module=module, tenant_id=tenant_id,
                    recipient_principal_id=pid,
                    database=self._database, session=session, observed_at=now,
                )
            except ModuleRecipientAdmissionDenied as error:
                if error.code == "MODULE_WORK_RECIPIENT_NOT_ADMITTED":
                    continue
                raise
            admitted.append({"principal_id": pid, "admission": "CURRENT"})
            if len(admitted) >= limit:
                break
        return {
            "schema": "WILSY-MODULE-ELIGIBLE-RECIPIENTS/V1",
            "module": module, "tenant_id": tenant_id,
            "items": admitted,
            "next_cursor": last_scanned if len(admitted) >= limit or len(records) == 200 else None,
        }

    def transfer_work_assignment(
        self, *, tenant_id: str, work_item_id: str,
        actor_principal_id: str, expected_assignee_principal_id: str | None,
        recipient_principal_id: str | None, expected_revision: int,
        idempotency_key: str, reason: str, now: datetime, session: Any,
    ) -> dict[str, Any]:
        """Transfer task ownership and append lineage within the SAME transaction.

        The HTTP caller must independently enforce the manager's exact module
        reassign/revoke IAM. Recipient IAM and workforce source are revalidated
        here in that transaction. Neither stage grants roles or employment.
        """
        self._require_product(tenant_id, session)
        if self._assignments is None or self._database is None:
            raise TenantModuleWorkspaceError("MODULE_ASSIGNMENT_SOURCE_NOT_CONFIGURED")
        module = ("operations" if self._product_id is TenantProductId.OPERATIONS
                  else "intelligence")
        owner, source_revision, task = self._registry.source_assignment_state(
            tenant_id=tenant_id, work_item_id=work_item_id, session=session,
        )
        if task.status not in (
            ModuleWorkStatus.OPEN, ModuleWorkStatus.IN_PROGRESS, ModuleWorkStatus.BLOCKED,
        ):
            raise ModuleAssignmentConflict("MODULE_WORK_NOT_ACTIONABLE")
        expected_source_owner = (
            task.created_by_principal_id if expected_revision == 0
            else expected_assignee_principal_id
        )
        if recipient_principal_id is not None:
            require_current_module_recipient(
                module=module, tenant_id=tenant_id,
                recipient_principal_id=recipient_principal_id,
                database=self._database, session=session, observed_at=now,
            )

        if (source_revision == expected_revision + 1
                and owner == recipient_principal_id):
            replay = self._assignments.transition(
            tenant_id=tenant_id, module=module, work_item_id=work_item_id,
            actor_principal_id=actor_principal_id,
            expected_assignee_principal_id=expected_assignee_principal_id,
            recipient_principal_id=recipient_principal_id,
            expected_revision=expected_revision, idempotency_key=idempotency_key,
            reason=reason, observed_at=now, session=session,
        )
            if (replay["revision"] != source_revision
                    or replay["assignee_principal_id"] != owner):
                raise ModuleAssignmentConflict("MODULE_ASSIGNMENT_SOURCE_MISMATCH")
            return replay
        if (source_revision != expected_revision
                or owner != expected_source_owner):
            raise ModuleAssignmentConflict("MODULE_ASSIGNMENT_STALE_SOURCE")
        existing = self._assignments.current(
            tenant_id=tenant_id, module=module, work_item_id=work_item_id,
            session=session,
        )
        if expected_revision == 0:
            if existing is not None:
                raise ModuleAssignmentConflict("MODULE_ASSIGNMENT_SOURCE_MISMATCH")
        elif (existing is None or existing.get("revision") != source_revision
              or existing.get("assignee_principal_id") != owner
              or existing.get("status") != ("REVOKED" if owner is None else "ACTIVE")):
            raise ModuleAssignmentConflict("MODULE_ASSIGNMENT_SOURCE_MISMATCH")
        result = self._assignments.transition(
            tenant_id=tenant_id, module=module, work_item_id=work_item_id,
            actor_principal_id=actor_principal_id,
            expected_assignee_principal_id=expected_assignee_principal_id,
            recipient_principal_id=recipient_principal_id,
            expected_revision=expected_revision, idempotency_key=idempotency_key,
            reason=reason, observed_at=now, session=session,
        )
        self._registry.transfer_owner(
            tenant_id=tenant_id, work_item_id=work_item_id,
            expected_owner_principal_id=expected_source_owner,
            expected_revision=expected_revision,
            recipient_principal_id=recipient_principal_id, now=now, session=session,
        )
        return result

    def completion_evidence(
        self, *, tenant_id: str, work_item_id: str,
        principal_id: str, session: Any,
    ) -> dict[str, Any]:
        """Independent persisted source and immutable audit readback."""
        self._require_product(tenant_id, session)
        if self._completion_audit is None:
            raise TenantModuleWorkspaceError("MODULE_COMPLETION_CUSTODY_UNAVAILABLE")
        owner, revision, task = self._registry.source_assignment_state(
            tenant_id=tenant_id, work_item_id=work_item_id, session=session,
        )
        from tools.eos.workspaces.persistence.tenant_module_work_registry import (
            ModuleWorkRegistryNotFound,
        )
        if owner != principal_id:
            raise ModuleWorkRegistryNotFound("MODULE_WORK_NOT_FOUND")
        module = "operations" if self._product_id is TenantProductId.OPERATIONS else "intelligence"
        event = self._completion_audit.read(
            tenant_id=tenant_id, module=module,
            work_item_id=work_item_id, session=session,
        )
        if event is None or event.get("actor_principal_id") != principal_id:
            raise ModuleWorkRegistryNotFound("MODULE_WORK_NOT_FOUND")
        verified = self._completion_audit.verify(
            event=event, task=task, owner_principal_id=owner,
            assignment_revision=revision,
        )
        return {
            "schema": "WILSY-MODULE-COMPLETION-READBACK/V1",
            "tenant_id": tenant_id, "module": module,
            "work_item_id": work_item_id, "task": task.to_dict(),
            "owner_principal_id": owner, "assignment_revision": revision,
            "event": verified, "verified": True,
            "custody_scope": "TRANSACTIONAL_MONGO_AUDIT",
            "external_immutable_custody_verified": False,
        }

    def supervisor_completion_review(
        self, *, tenant_id: str, work_item_id: str,
        session: Any,
    ) -> dict[str, Any]:
        """Review exact tenant/module completion evidence under manager IAM.

        HTTP caller MUST independently revalidate current manager delegation
        authority in the SAME transaction; this method grants no permission,
        does not infer a worker admission and never modifies source custody.
        """
        self._require_product(tenant_id, session)
        if self._completion_audit is None:
            raise TenantModuleWorkspaceError("MODULE_COMPLETION_CUSTODY_UNAVAILABLE")
        owner, revision, task = self._registry.source_assignment_state(
            tenant_id=tenant_id, work_item_id=work_item_id, session=session,
        )
        module = (
            "operations" if self._product_id is TenantProductId.OPERATIONS
            else "intelligence"
        )
        event = self._completion_audit.read(
            tenant_id=tenant_id, module=module,
            work_item_id=work_item_id, session=session,
        )
        verified = self._completion_audit.verify(
            event=event, task=task, owner_principal_id=owner,
            assignment_revision=revision,
        )
        return {
            "schema": "WILSY-MODULE-COMPLETION-REVIEW/V1",
            "tenant_id": tenant_id, "module": module,
            "work_item_id": work_item_id, "task": task.to_dict(),
            "owner_principal_id": owner, "assignment_revision": revision,
            "event": verified,
            "verified": True,
            "custody_scope": "TRANSACTIONAL_MONGO_AUDIT",
            "external_immutable_custody_verified": False,
        }

    def complete(
        self, *, tenant_id: str, work_item_id: str, principal_id: str,
        completion_note: str, now: datetime, session: Any,
    ) -> TenantModuleWorkItem:
        self._require_product(tenant_id, session)
        if self._completion_audit is None:
            raise TenantModuleWorkspaceError("MODULE_COMPLETION_CUSTODY_UNAVAILABLE")
        owner, revision, before = self._registry.source_assignment_state(
            tenant_id=tenant_id, work_item_id=work_item_id, session=session,
        )
        from tools.eos.workspaces.persistence.tenant_module_work_registry import (
            ModuleWorkRegistryNotFound, ModuleWorkRegistryConflict,
        )
        if owner != principal_id:
            raise ModuleWorkRegistryNotFound("MODULE_WORK_NOT_FOUND")
        module = "operations" if self._product_id is TenantProductId.OPERATIONS else "intelligence"
        if revision > 0:
            if self._database is None or self._assignments is None:
                raise TenantModuleWorkspaceError("MODULE_ASSIGNMENT_SOURCE_NOT_CONFIGURED")
            require_current_module_recipient(
                module=module, tenant_id=tenant_id,
                recipient_principal_id=principal_id,
                database=self._database, session=session, observed_at=now,
            )
        existing = self._completion_audit.read(
            tenant_id=tenant_id, module=module,
            work_item_id=work_item_id, session=session,
        )
        if before.status is ModuleWorkStatus.COMPLETED:
            if before.completion_note != completion_note:
                raise ModuleWorkRegistryConflict("MODULE_WORK_DIVERGENT_COMPLETION_REPLAY")
            self._completion_audit.verify(
                event=existing, task=before,
                owner_principal_id=owner, assignment_revision=revision,
            )
            return before
        if existing is not None:
            raise ModuleCompletionAuditError("MODULE_COMPLETION_EVENT_WITHOUT_SOURCE")
        after = self._registry.complete(
            tenant_id=tenant_id, work_item_id=work_item_id, principal_id=principal_id,
            completion_note=completion_note, now=now, session=session,
        )
        event = self._completion_audit.persist(
            tenant_id=tenant_id, module=module, work_item_id=work_item_id,
            actor_principal_id=principal_id, owner_principal_id=principal_id,
            assignment_revision=revision, before=before, after=after,
            session=session,
        )
        self._completion_audit.verify(
            event=event, task=after, owner_principal_id=principal_id,
            assignment_revision=revision,
        )
        return after

__all__ = ["TenantModuleWorkspaceError", "TenantModuleWorkspaceService"]

# ARTIFACT: tools/eos/workspaces/service/tenant_module_workspace_service.py
# VERSION: v1.8.1-P0-TYPED-ASSIGNMENT-CURRENTNESS
# AUTHORITY BOUNDARY: No cross-worker completion or role grant.
# TENANT POSTURE: Exact tenant + caller principal at registry.
# FAIL-CLOSED POSTURE: Non-owner completion rejected.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
