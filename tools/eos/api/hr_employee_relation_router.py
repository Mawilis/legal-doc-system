"""WILSY OS authenticated EmployeeRelation command transport.

TITLE: Employee Relation HTTP Router
VERSION: v1.0.0-P0-HR-RELATION-AUTHENTICATED-COMMANDS
AUTHORITY: Python EOS HTTP composition over frozen tenant IAM.
EPITOME: Expose authenticated, exact-tenant employee-relation creation and
         lifecycle-transition commands with persisted canonical readback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/hr_employee_relation_router.py
COLLABORATION / OWNERSHIP: WILSY OS Core Engineering / Python EOS HR and IAM.
CERTIFICATION / UPDATE DATE: 2026-12-25
CHANGELOG: v1.0.0-P0-HR-RELATION-AUTHENTICATED-COMMANDS mounts no authority by
           itself; it requires the existing hr_employee_relation_write
           operation/permission binding, authenticated principal, exact tenant
           and active role composition before creating or transitioning a case.
           Read/list transport is intentionally excluded until a distinct
           canonical read permission and role eligibility are established.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Strict request schemas, no caller-selected actor,
                            no cross-tenant fallback and no evidence in logs.
TENANT BOUNDARY: X-Tenant-ID is a requested scope only; canonical tenant IAM
                 must admit the active principal and eligible HR role.
AUTHORITY BOUNDARY: Uses only hr_employee_relation_write. No Founder elevation,
                    HR role creation, admission, dismissal execution, or
                    unauthenticated read access.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, release or settlement.

The router is a transport adapter. Domain transitions, transactional persistence
and immutable audit readback remain owned by Python EOS service and registry.
"""

from __future__ import annotations

from datetime import date, datetime, timezone
import re
from typing import Any, Final

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from tools.eos.api.exceptions import ForbiddenOperationException
from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization,
    TenantAuthorizationContext,
    get_role_assignment_repository,
)
from tools.eos.auth.authentication import (
    get_current_identity,
    get_principal_authority_repository,
)
from tools.eos.auth.identity import SovereignIdentity
from tools.eos.auth.tenant_access import get_tenant_membership_repository
from tools.eos.auth.tenant_authority_policy import permission_for_business_role_operation
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.domain.hr_operations import (
    EmployeeRelation,
    EmployeeRelationActionType,
    EmployeeRelationStatus,
)
from tools.eos.saas.domain.hr_employee_relation_transitions import (
    EmployeeRelationTransitionError,
)
from tools.eos.saas.employee.employee_registry import get_employee_registry
from tools.eos.saas.hr.employee_relation_registry import (
    COLLECTION as RELATION_COLLECTION,
    EmployeeRelationRegistryError,
    ensure_indexes as ensure_relation_indexes,
)
from tools.eos.saas.hr.employee_relation_service import (
    EmployeeRelationServiceConflictError,
    EmployeeRelationServiceEmployeeNotFoundError,
    EmployeeRelationServiceError,
    EmployeeRelationServiceInputError,
    EmployeeRelationServicePersistenceError,
    apply_employee_relation_transition,
    record_employee_relation,
)
from tools.eos.saas.hr.employee_relation_transition_registry import (
    EVENT_COLLECTION,
    REVISION_COLLECTION,
    ensure_indexes as ensure_transition_indexes,
)


VERSION: Final[str] = "v1.0.0-P0-HR-RELATION-AUTHENTICATED-COMMANDS"
OPERATION: Final[str] = "hr_employee_relation_write"
_PERMISSION: Final[str] = "hr:employee_relation:write"
_IDENTITY_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,159}$"
)

router = APIRouter(
    prefix="/api/hr/employee-relations",
    tags=["hr-employee-relations"],
)


class EmployeeRelationCreateCommand(BaseModel):
    """Create one DRAFT case; no sanction or employee-status decision."""

    model_config = ConfigDict(extra="forbid")

    relation_id: str = Field(min_length=1, max_length=160, pattern=_IDENTITY_PATTERN.pattern)
    employee_id: str = Field(min_length=1, max_length=160, pattern=_IDENTITY_PATTERN.pattern)
    action_type: EmployeeRelationActionType
    incident_date: date
    policy_breach: str = Field(min_length=3, max_length=4096)
    incident_summary: str = Field(min_length=3, max_length=4096)
    corrective_action: str = Field(min_length=3, max_length=4096)
    source_artifact_id: str | None = Field(default=None, max_length=160)
    source_artifact_fingerprint: str | None = Field(default=None, pattern=r"^[0-9a-f]{128}$")


class EmployeeRelationTransitionCommand(BaseModel):
    """CAS-guarded state transition with required human reason and evidence."""

    model_config = ConfigDict(extra="forbid")

    target_status: EmployeeRelationStatus
    expected_revision: int = Field(strict=True, ge=1)
    expected_fingerprint: str = Field(pattern=r"^[0-9a-f]{128}$")
    event_id: str = Field(min_length=1, max_length=160, pattern=_IDENTITY_PATTERN.pattern)
    reason: str = Field(min_length=30, max_length=2000)
    employee_response: str | None = Field(default=None, min_length=1, max_length=4096)
    hearing_date: date | None = None
    outcome: str | None = Field(default=None, min_length=10, max_length=2000)


async def _authorize(
    *,
    identity: SovereignIdentity,
    tenant_id: str,
) -> TenantAuthorizationContext:
    """Evaluate the existing exact write permission for this request."""
    permission = permission_for_business_role_operation(OPERATION)
    if permission != _PERMISSION:
        raise HTTPException(
            status_code=503,
            detail="Employee-relations authorization policy is unavailable.",
        )
    dependency = RequireTenantAuthorization(permission, OPERATION)
    try:
        return await dependency(
            identity=identity,
            tenant_id=tenant_id,
            principal_repository=get_principal_authority_repository(),
            membership_repository=get_tenant_membership_repository(),
            role_assignment_repository=get_role_assignment_repository(),
        )
    except ForbiddenOperationException as error:
        raise HTTPException(
            status_code=403,
            detail="Employee-relations operation is not authorized for this capacity.",
        ) from error


def _runtime_sources() -> tuple[Any, Any, Any, Any, Any]:
    """Bind canonical Mongo collections; no in-memory fallback is allowed."""
    client = get_client()
    database = get_database()
    if client is None or database is None:
        raise HTTPException(
            status_code=503,
            detail="Employee-relations persistence is unavailable.",
        )
    relation_collection = database.get_collection(RELATION_COLLECTION)
    revision_collection = database.get_collection(REVISION_COLLECTION)
    event_collection = database.get_collection(EVENT_COLLECTION)
    try:
        ensure_relation_indexes(relation_collection)
        ensure_transition_indexes(revision_collection, event_collection)
    except (EmployeeRelationRegistryError, AttributeError) as error:
        raise HTTPException(
            status_code=503,
            detail="Employee-relations persistence indexes are unavailable.",
        ) from error
    return (
        client,
        relation_collection,
        revision_collection,
        event_collection,
        get_employee_registry(),
    )


def _authorized_actor(
    authorization: TenantAuthorizationContext,
    identity: SovereignIdentity,
    tenant_id: str,
) -> str:
    """Reject any scope or principal drift between request and IAM decision."""
    if (
        authorization.tenant_id != tenant_id
        or authorization.identity.identity_id != identity.identity_id
        or not isinstance(identity.identity_id, str)
        or not identity.identity_id
    ):
        raise HTTPException(
            status_code=403,
            detail="Employee-relations authorization scope is invalid.",
        )
    return identity.identity_id


def _raise_service_http(error: BaseException) -> None:
    if isinstance(error, EmployeeRelationServiceConflictError):
        raise HTTPException(status_code=409, detail="Employee-relations revision conflict.") from error
    if isinstance(error, EmployeeRelationServiceEmployeeNotFoundError):
        raise HTTPException(status_code=404, detail="Employee or relation was not found.") from error
    if isinstance(error, EmployeeRelationServiceInputError):
        raise HTTPException(status_code=422, detail="Employee-relations command is invalid.") from error
    if isinstance(error, (EmployeeRelationServicePersistenceError, EmployeeRelationServiceError)):
        raise HTTPException(status_code=503, detail="Employee-relations command is unavailable.") from error
    if isinstance(error, EmployeeRelationTransitionError):
        raise HTTPException(status_code=422, detail="Employee-relations transition is invalid.") from error
    raise HTTPException(status_code=503, detail="Employee-relations command is unavailable.") from error


@router.post("", status_code=201)
async def create_employee_relation(
    command: EmployeeRelationCreateCommand,
    identity: SovereignIdentity = Depends(get_current_identity),
    tenant_id: str = Header(..., alias="X-Tenant-ID", min_length=1, max_length=160),
) -> dict[str, object]:
    """Create a tenant-bound DRAFT relation under the existing HR write IAM."""
    authorization = await _authorize(identity=identity, tenant_id=tenant_id)
    _authorized_actor(authorization, identity, tenant_id)
    if (command.source_artifact_id is None) != (command.source_artifact_fingerprint is None):
        raise HTTPException(
            status_code=422,
            detail="Source artifact identifier and fingerprint must be supplied together.",
        )
    (
        client,
        relation_collection,
        _revision_collection,
        _event_collection,
        employee_registry,
    ) = _runtime_sources()
    try:
        relation = EmployeeRelation(
            tenant_id=tenant_id,
            relation_id=command.relation_id,
            employee_id=command.employee_id,
            action_type=command.action_type,
            status=EmployeeRelationStatus.DRAFT,
            incident_date=command.incident_date,
            policy_breach=command.policy_breach,
            incident_summary=command.incident_summary,
            corrective_action=command.corrective_action,
            source_artifact_id=command.source_artifact_id,
            source_artifact_fingerprint=command.source_artifact_fingerprint,
        )
        persisted = record_employee_relation(
            relation,
            employee_registry=employee_registry,
            relation_collection=relation_collection,
            mongo_client=client,
        )
    except (EmployeeRelationServiceError, EmployeeRelationTransitionError) as error:
        _raise_service_http(error)
    return {
        "schema": "WILSY-HR-EMPLOYEE-RELATION-COMMAND/V1",
        "tenant_id": tenant_id,
        "relation": persisted.to_dict(),
        "revision": 1,
        "status": "DRAFT",
        "employee_admitted": False,
        "iam_granted": False,
    }


@router.post("/{relation_id}/transitions")
async def transition_employee_relation_http(
    relation_id: str,
    command: EmployeeRelationTransitionCommand,
    identity: SovereignIdentity = Depends(get_current_identity),
    tenant_id: str = Header(..., alias="X-Tenant-ID", min_length=1, max_length=160),
) -> dict[str, object]:
    """Apply one authorized transition and return committed EOS readback."""
    if _IDENTITY_PATTERN.fullmatch(relation_id) is None:
        raise HTTPException(status_code=422, detail="Employee-relations identifier is invalid.")
    authorization = await _authorize(identity=identity, tenant_id=tenant_id)
    actor = _authorized_actor(authorization, identity, tenant_id)
    (
        client,
        relation_collection,
        revision_collection,
        event_collection,
        employee_registry,
    ) = _runtime_sources()
    try:
        persisted, revision = apply_employee_relation_transition(
            tenant_id,
            relation_id,
            target_status=command.target_status,
            expected_revision=command.expected_revision,
            expected_fingerprint=command.expected_fingerprint,
            event_id=command.event_id,
            actor_principal_id=actor,
            reason=command.reason,
            occurred_at=datetime.now(timezone.utc),
            employee_registry=employee_registry,
            relation_collection=relation_collection,
            revision_collection=revision_collection,
            event_collection=event_collection,
            mongo_client=client,
            employee_response=command.employee_response,
            hearing_date=command.hearing_date,
            outcome=command.outcome,
        )
    except (
        EmployeeRelationServiceError,
        EmployeeRelationTransitionError,
    ) as error:
        _raise_service_http(error)
    return {
        "schema": "WILSY-HR-EMPLOYEE-RELATION-TRANSITION/V1",
        "tenant_id": tenant_id,
        "relation": persisted.to_dict(),
        "revision": revision,
        "transition_event_id": command.event_id,
        "audit_readback_verified": True,
        "employee_admitted": False,
        "iam_granted": False,
    }


# ARTIFACT: WILSY OS SOVEREIGN EMPLOYEE RELATION HTTP ROUTER
# VERSION: v1.0.0-P0-HR-RELATION-AUTHENTICATED-COMMANDS
# AUTHORITY BOUNDARY: Existing HR write permission only; no implicit elevation.
# TENANT POSTURE: Every command is exact-tenant and principal bound.
# FAIL-CLOSED POSTURE: Denied IAM, stale CAS, invalid evidence and unavailable
# sources never become successful lifecycle state.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
# END OF WILSY OS SOVEREIGN ARTIFACT
