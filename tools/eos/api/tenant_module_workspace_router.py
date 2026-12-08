"""TITLE: WILSY OS Tenant Module Work HTTP Authority
VERSION: v1.6.0-P0-ADMITTED-WORKER-PICKER-HTTP
AUTHORITY: Existing exact-tenant IAM for Operations and Intelligence.
EPITOME: Separate module read, creation and completion operations; completion
requires the exact authenticated task creator until governed delegation exists.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/tenant_module_workspace_router.py
COLLABORATION / OWNERSHIP: Tenant Authorization HTTP, module work service,
registry, product entitlement and EOS My Work projection.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.6.0-P0-ADMITTED-WORKER-PICKER-HTTP exposes bounded, independently manager-IAM-gated current worker picker with transaction-time IAM recomposition.
HISTORICAL CHANGELOG: v1.5.0-P0-REVOKED-REASSIGNMENT-RECOVERY-HTTP allows manager reassignment of exact revoked null-owner revision while source CAS and new recipient admission remain mandatory.
HISTORICAL CHANGELOG: v1.4.0-P0-SUPERVISOR-COMPLETION-REVIEW-HTTP adds separately manager-IAM-gated completion-review read and recomposes current authorization in the same Mongo transaction.
HISTORICAL CHANGELOG: v1.3.0-P0-COMPLETION-AUDIT-READBACK-HTTP registers same-transaction immutable completion custody and principal-scoped independent evidence GET.
HISTORICAL CHANGELOG: v1.2.0-P0-AUTHORIZED-MODULE-ASSIGNMENT-COMMANDS adds distinct IAM-admitted assign/reassign/revoke routes with same-transaction manager IAM and recipient source checks.
HISTORICAL CHANGELOG: v1.1.0-ACTOR-BOUND-OPERATING-COMPLETION passes authenticated
actor principal to all module completion calls rather than only tenant ID.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No browser-supplied principal or completion owner.
TENANT BOUNDARY: Exact authenticated tenant and creator binding.
AUTHORITY BOUNDARY: Independent IAM for read/create/complete; no reviewer grant.
TRANSACTION / IDEMPOTENCY BOUNDARY: Caller-controlled majority Mongo transaction.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import RequireTenantAuthorization, TenantAuthorizationContext
from tools.eos.api import tenant_authorization_http as tenant_iam
from tools.eos.auth.tenant_authorization import authorize_tenant_operation
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.entitlement.product_catalogue import TenantProductId
from tools.eos.saas.entitlement.tenant_product_entitlement_registry import (
    CURRENT_COLLECTION, HISTORY_COLLECTION,
)
from tools.eos.workspaces.domain.tenant_module_work_item import (
    ModuleWorkItemError, ModuleWorkKind, ModuleWorkPriority,
)
from tools.eos.workspaces.persistence.tenant_module_completion_audit_registry import (
    ModuleCompletionAuditRegistry, ModuleCompletionAuditError,
    ModuleCompletionAuditConflict,
    COLLECTION as COMPLETION_EVENTS, ensure_indexes as ensure_completion_indexes,
)
from tools.eos.workspaces.persistence.tenant_module_assignment_registry import (
    ModuleAssignmentRegistry, ModuleAssignmentError, ModuleAssignmentConflict,
    CURRENT_COLLECTION as ASSIGNMENT_CURRENT, EVENT_COLLECTION as ASSIGNMENT_EVENTS,
    ensure_indexes as ensure_assignment_indexes,
)
from tools.eos.workspaces.service.tenant_module_work_recipient_admission import (
    ModuleRecipientAdmissionDenied,
)
from tools.eos.workspaces.persistence.tenant_module_work_registry import (
    TenantModuleWorkRegistry, ModuleWorkRegistryError,
    ModuleWorkRegistryConflict, ModuleWorkRegistryNotFound, ensure_indexes,
)
from tools.eos.workspaces.service.tenant_module_workspace_service import (
    TenantModuleWorkspaceError, TenantModuleWorkspaceService,
)

router = APIRouter(prefix="/tenant-modules", tags=["Tenant Module Workspaces"])


class ModuleWorkCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=240)
    description: str = Field(default="", max_length=4000)
    kind: Literal["TASK", "REMINDER", "FOLLOW_UP"] = "TASK"
    priority: Literal["CRITICAL", "HIGH", "NORMAL", "LOW"] = "NORMAL"
    due_at: datetime | None = None


class ModuleWorkCompleteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    completion_note: str = Field(min_length=1, max_length=1000)


class ModuleWorkTransferRequest(BaseModel):
    """Exact expected lineage, target and reason; actor comes only from IAM."""
    model_config = ConfigDict(extra="forbid")
    recipient_principal_id: str | None = Field(default=None, max_length=160)
    expected_assignee_principal_id: str | None = Field(default=None, max_length=160)
    expected_revision: int = Field(ge=0)
    reason: str = Field(min_length=3, max_length=1000)


_PRODUCTS = {
    "operations": (
        TenantProductId.OPERATIONS, "OPERATIONS_DASHBOARD",
        "tenant_operations_work_items", "operations",
    ),
    "intelligence": (
        TenantProductId.INTELLIGENCE, "INTELLIGENCE_DASHBOARD",
        "tenant_intelligence_work_items", "intelligence",
    ),
}


def _service(database: Any, product_id: TenantProductId, collection_name: str) -> TenantModuleWorkspaceService:
    collection = database.get_collection(
        collection_name,
        write_concern=WriteConcern(w="majority", j=True),
        read_concern=ReadConcern("majority"),
    )
    assignment_registry = ModuleAssignmentRegistry(
        database.get_collection(
            ASSIGNMENT_CURRENT, write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        ),
        database.get_collection(
            ASSIGNMENT_EVENTS, write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        ),
    )
    return TenantModuleWorkspaceService(
        TenantModuleWorkRegistry(collection), product_id,
        database.get_collection(HISTORY_COLLECTION),
        database.get_collection(CURRENT_COLLECTION),
        assignment_registry=assignment_registry, database=database,
        completion_audit=ModuleCompletionAuditRegistry(
            database.get_collection(
                COMPLETION_EVENTS, write_concern=WriteConcern(w="majority", j=True),
                read_concern=ReadConcern("majority"),
            )
        ),
    )


def _transaction(product_id: TenantProductId, collection_name: str, callback):
    client, database = get_client(), get_database()
    if client is None or database is None:
        raise HTTPException(status_code=503, detail="MODULE_WORK_DATABASE_UNAVAILABLE")
    try:
        ensure_indexes(database.get_collection(collection_name))
        ensure_assignment_indexes(
            database.get_collection(ASSIGNMENT_CURRENT),
            database.get_collection(ASSIGNMENT_EVENTS),
        )
        ensure_completion_indexes(database.get_collection(COMPLETION_EVENTS))
        with client.start_session() as session:
            return session.with_transaction(
                lambda current: callback(_service(database, product_id, collection_name), current),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except TenantModuleWorkspaceError as error:
        if error.code == "MODULE_WORK_PRODUCT_NOT_ENTITLED":
            raise HTTPException(status_code=403, detail=error.code) from error
        raise HTTPException(status_code=503, detail=error.code) from error
    except ModuleCompletionAuditConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except ModuleCompletionAuditError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except ModuleRecipientAdmissionDenied as error:
        raise HTTPException(status_code=403, detail=error.code) from error
    except ModuleAssignmentConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except ModuleAssignmentError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except ModuleWorkRegistryConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except ModuleWorkRegistryNotFound as error:
        raise HTTPException(status_code=404, detail=error.code) from error
    except ModuleWorkItemError as error:
        raise HTTPException(status_code=422, detail=error.code) from error
    except ModuleWorkRegistryError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=503, detail="MODULE_WORK_TRANSACTION_UNAVAILABLE") from error


def _register_module(
    slug: str, config: tuple, *, read_permission: str, create_permission: str,
    complete_permission: str, assign_permission: str,
    reassign_permission: str, revoke_permission: str,
) -> None:
    product_id, workspace_key, collection_name, operation_prefix = config
    read_auth = RequireTenantAuthorization(read_permission, f"{operation_prefix}_work_item_read")
    create_auth = RequireTenantAuthorization(create_permission, f"{operation_prefix}_work_item_create")
    complete_auth = RequireTenantAuthorization(complete_permission, f"{operation_prefix}_work_item_complete")
    assign_auth = RequireTenantAuthorization(assign_permission, f"{operation_prefix}_work_item_assign")
    reassign_auth = RequireTenantAuthorization(reassign_permission, f"{operation_prefix}_work_item_reassign")
    revoke_auth = RequireTenantAuthorization(revoke_permission, f"{operation_prefix}_work_item_revoke")

    def _revalidate_manager(
        *, context: TenantAuthorizationContext, operation: str,
        permission: str, session: Any,
    ) -> None:
        """Recompose current IAM inside the same Mongo transaction as work CAS."""
        role_reader = tenant_iam.get_role_assignment_repository()
        selected = None
        if context.identity.principal_scope == "GLOBAL":
            if len(context.identity.roles) != 1:
                raise HTTPException(403, "MODULE_ASSIGNMENT_IAM_NOT_CURRENT")
            selected = context.identity.roles[0]
        decision = authorize_tenant_operation(
            principal_id=context.identity.identity_id,
            tenant_id=context.tenant_id,
            permission_id=permission,
            operation=operation,
            principal_repository=tenant_iam.get_principal_authority_repository(),
            membership_repository=tenant_iam.get_tenant_membership_repository(),
            business_role_repository=role_reader,
            role_assignment_repository=role_reader,
            selected_business_role=selected, session=session,
        )
        if decision.authorized is not True:
            raise HTTPException(403, "MODULE_ASSIGNMENT_IAM_NOT_CURRENT")

    async def read_workspace(context: TenantAuthorizationContext = Depends(read_auth)):
        def read(service: TenantModuleWorkspaceService, session: Any):
            readback = service.read_workspace(
                tenant_id=context.tenant_id, now=datetime.now(timezone.utc), session=session,
            )
            return {
                "schema": "WILSY-TENANT-MODULE-WORKSPACE/V1",
                "tenant_id": context.tenant_id,
                "product_id": product_id.value,
                "workspace_key": workspace_key,
                "generated_at": datetime.now(timezone.utc).isoformat(),
                **readback,
                "items": list(readback["items"]),
            }
        return _transaction(product_id, collection_name, read)

    async def create_work_item(
        body: ModuleWorkCreateRequest,
        idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
        context: TenantAuthorizationContext = Depends(create_auth),
    ):
        def create(service: TenantModuleWorkspaceService, session: Any):
            if body.due_at is not None and (body.due_at.tzinfo is None or body.due_at.utcoffset() is None):
                raise HTTPException(status_code=422, detail="DUE_AT_MUST_BE_TIMEZONE_AWARE")
            item = service.create(
                tenant_id=context.tenant_id, principal_id=context.identity.identity_id,
                title=body.title, description=body.description,
                kind=ModuleWorkKind(body.kind), priority=ModuleWorkPriority(body.priority),
                due_at=body.due_at, source_type=None, source_id=None,
                idempotency_key=idempotency_key, now=datetime.now(timezone.utc), session=session,
            )
            return item.to_dict()
        return _transaction(product_id, collection_name, create)

    async def complete_work_item(
        work_item_id: str,
        body: ModuleWorkCompleteRequest,
        context: TenantAuthorizationContext = Depends(complete_auth),
    ):
        def complete(service: TenantModuleWorkspaceService, session: Any):
            item = service.complete(
                tenant_id=context.tenant_id, work_item_id=work_item_id,
                principal_id=context.identity.identity_id,
                completion_note=body.completion_note,
                now=datetime.now(timezone.utc), session=session,
            )
            return item.to_dict()
        return _transaction(product_id, collection_name, complete)

    async def read_completion_evidence(
        work_item_id: str,
        context: TenantAuthorizationContext = Depends(read_auth),
    ):
        def read(service: TenantModuleWorkspaceService, session: Any):
            return service.completion_evidence(
                tenant_id=context.tenant_id, work_item_id=work_item_id,
                principal_id=context.identity.identity_id, session=session,
            )
        return _transaction(product_id, collection_name, read)

    async def read_eligible_recipients(
        after: str | None = Query(default=None, min_length=1, max_length=160),
        limit: int = Query(default=50, ge=1, le=50),
        context: TenantAuthorizationContext = Depends(reassign_auth),
    ):
        """Source-admitted recipient picker, independently protected from module read."""
        def read(service: TenantModuleWorkspaceService, session: Any):
            _revalidate_manager(
                context=context, operation=f"{operation_prefix}_work_item_reassign",
                permission=reassign_permission, session=session,
            )
            return service.eligible_assignment_recipients(
                tenant_id=context.tenant_id, now=datetime.now(timezone.utc),
                after_principal_id=after, limit=limit, session=session,
            )
        return _transaction(product_id, collection_name, read)

    async def review_completed_work(
        work_item_id: str,
        context: TenantAuthorizationContext = Depends(reassign_auth),
    ):
        """Supervisor evidence access requires independent current manager IAM."""
        def read(service: TenantModuleWorkspaceService, session: Any):
            _revalidate_manager(
                context=context, operation=f"{operation_prefix}_work_item_reassign",
                permission=reassign_permission, session=session,
            )
            return service.supervisor_completion_review(
                tenant_id=context.tenant_id,
                work_item_id=work_item_id, session=session,
            )
        return _transaction(product_id, collection_name, read)

    def _transfer(
        *, action: str, body: ModuleWorkTransferRequest,
        work_item_id: str, idempotency_key: str, context: TenantAuthorizationContext,
    ):
        if (action == "assign" and (
                body.expected_revision != 0
                or body.expected_assignee_principal_id is not None
                or body.recipient_principal_id is None)):
            raise HTTPException(422, "MODULE_ASSIGNMENT_INITIAL_STATE_INVALID")
        # A null expected owner at revision > 0 is a *revoked* task
        # recovery, never a fresh unapproved assignment; the source ledger
        # must independently prove matching REVOKED status and exact revision.
        if (action == "reassign" and (
                body.expected_revision < 1
                or body.recipient_principal_id is None)):
            raise HTTPException(422, "MODULE_ASSIGNMENT_TRANSFER_INVALID")
        if (action == "revoke" and (
                body.expected_revision < 1
                or body.expected_assignee_principal_id is None
                or body.recipient_principal_id is not None)):
            raise HTTPException(422, "MODULE_ASSIGNMENT_REVOCATION_INVALID")
        permission = {
            "assign": assign_permission,
            "reassign": reassign_permission,
            "revoke": revoke_permission,
        }[action]
        operation = f"{operation_prefix}_work_item_{action}"

        def commit(service: TenantModuleWorkspaceService, session: Any):
            _revalidate_manager(
                context=context, operation=operation,
                permission=permission, session=session,
            )
            return service.transfer_work_assignment(
                tenant_id=context.tenant_id, work_item_id=work_item_id,
                actor_principal_id=context.identity.identity_id,
                expected_assignee_principal_id=body.expected_assignee_principal_id,
                recipient_principal_id=body.recipient_principal_id,
                expected_revision=body.expected_revision,
                idempotency_key=idempotency_key, reason=body.reason,
                now=datetime.now(timezone.utc), session=session,
            )
        return _transaction(product_id, collection_name, commit)

    async def assign_work_item(
        work_item_id: str, body: ModuleWorkTransferRequest,
        idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
        context: TenantAuthorizationContext = Depends(assign_auth),
    ):
        return _transfer(
            action="assign", body=body, work_item_id=work_item_id,
            idempotency_key=idempotency_key, context=context,
        )

    async def reassign_work_item(
        work_item_id: str, body: ModuleWorkTransferRequest,
        idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
        context: TenantAuthorizationContext = Depends(reassign_auth),
    ):
        return _transfer(
            action="reassign", body=body, work_item_id=work_item_id,
            idempotency_key=idempotency_key, context=context,
        )

    async def revoke_work_item_assignment(
        work_item_id: str, body: ModuleWorkTransferRequest,
        idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
        context: TenantAuthorizationContext = Depends(revoke_auth),
    ):
        return _transfer(
            action="revoke", body=body, work_item_id=work_item_id,
            idempotency_key=idempotency_key, context=context,
        )

    prefix = f"/{slug}/workspace"
    router.add_api_route(prefix, read_workspace, methods=["GET"], name=f"{slug}_workspace_read")
    router.add_api_route(f"{prefix}/work-items", create_work_item, methods=["POST"],
                         status_code=status.HTTP_201_CREATED, name=f"{slug}_work_item_create")
    router.add_api_route(f"{prefix}/work-items/{{work_item_id}}/complete", complete_work_item,
                         methods=["POST"], name=f"{slug}_work_item_complete")
    router.add_api_route(
        f"{prefix}/work-items/{{work_item_id}}/completion-evidence",
        read_completion_evidence, methods=["GET"],
        name=f"{slug}_work_item_completion_evidence",
    )
    router.add_api_route(
        f"{prefix}/work-items/{{work_item_id}}/completion-review",
        review_completed_work, methods=["GET"],
        name=f"{slug}_work_item_completion_review",
    )
    router.add_api_route(
        f"{prefix}/eligible-recipients",
        read_eligible_recipients, methods=["GET"],
        name=f"{slug}_eligible_assignment_recipients",
    )
    router.add_api_route(
        f"{prefix}/work-items/{{work_item_id}}/assign", assign_work_item,
        methods=["POST"], name=f"{slug}_work_item_assign",
    )
    router.add_api_route(
        f"{prefix}/work-items/{{work_item_id}}/reassign", reassign_work_item,
        methods=["POST"], name=f"{slug}_work_item_reassign",
    )
    router.add_api_route(
        f"{prefix}/work-items/{{work_item_id}}/revoke", revoke_work_item_assignment,
        methods=["POST"], name=f"{slug}_work_item_revoke",
    )


_register_module(
    "operations", _PRODUCTS["operations"],
    read_permission="operations:work_item:read",
    create_permission="operations:work_item:create",
    complete_permission="operations:work_item:complete",
    assign_permission="operations:work_item:assign",
    reassign_permission="operations:work_item:reassign",
    revoke_permission="operations:work_item:revoke",
)
_register_module(
    "intelligence", _PRODUCTS["intelligence"],
    read_permission="intelligence:work_item:read",
    create_permission="intelligence:work_item:create",
    complete_permission="intelligence:work_item:complete",
    assign_permission="intelligence:work_item:assign",
    reassign_permission="intelligence:work_item:reassign",
    revoke_permission="intelligence:work_item:revoke",
)

__all__ = ["router", "ModuleWorkCreateRequest", "ModuleWorkCompleteRequest", "ModuleWorkTransferRequest"]

# ARTIFACT: tools/eos/api/tenant_module_workspace_router.py
# VERSION: v1.6.0-P0-ADMITTED-WORKER-PICKER-HTTP
# AUTHORITY BOUNDARY: Existing module IAM plus task creator ownership.
# TENANT POSTURE: Exact tenant and actor from authenticated EOS context.
# FAIL-CLOSED POSTURE: Cross-principal completion denied without disclosure.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
