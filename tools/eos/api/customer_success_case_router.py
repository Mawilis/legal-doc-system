"""TITLE: WILSY OS Source-Owned Customer Success Case HTTP Commands
VERSION: v1.0.0-CUSTOMER-CASE-AUTHENTICATED-HTTP
AUTHORITY: EOS authenticated tenant IAM, dedicated Customer Success permission and CRM product entitlement.
EPITOME: Current-session personal case read/create/transition and independently governed reassignment.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/customer_success_case_router.py
COLLABORATION / OWNERSHIP: Customer Success domain/registry, tenant IAM, CRM Core entitlement and My Work projection.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.0.0-CUSTOMER-CASE-AUTHENTICATED-HTTP adds exact-source owner and supervisor command paths with durable transaction semantics.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA client boundary.
SECURITY / PRIVACY POSTURE: No customer personal information or reason text in audit readback.
TENANT BOUNDARY: Never accepts a caller-supplied tenant or actor; current EOS authorization determines both.
AUTHORITY BOUNDARY: Separate read/create/transition/assign permissions; source owner and workforce receipt remain required.
TRANSACTION BOUNDARY: Majority/journaled caller-owned whole-transaction Mongo CAS and audit append.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; case resolution is not billing or settlement.
"""
from __future__ import annotations

from datetime import datetime, timezone
import secrets
from typing import Any, Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Path, Query
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import PyMongoError
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import RequireTenantAuthorization, TenantAuthorizationContext
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.entitlement.product_catalogue import TenantProductId, get_tenant_product
from tools.eos.saas.entitlement.tenant_product_entitlement_composer import derive_tenant_product_entitlement_id
from tools.eos.saas.entitlement.tenant_product_entitlement_registry import (
    CURRENT_COLLECTION, HISTORY_COLLECTION, get_current,
    TenantProductEntitlementRegistryNotFoundError, TenantProductEntitlementRegistryError,
)
from tools.eos.saas.domain.tenant_product_entitlement import TenantProductEntitlementState
from tools.eos.customer_success.domain.customer_case import (
    CustomerCase, CustomerCaseError, CasePriority, CaseStatus, CaseAction,
    advance_customer_case, customer_case_sla,
)
from tools.eos.customer_success.persistence.customer_case_registry import (
    CASES_COLLECTION, EVENTS_COLLECTION, CustomerCaseRegistry,
    CustomerCaseRegistryConflict, CustomerCaseRegistryNotFound,
    CustomerCaseRegistryError, ensure_case_indexes,
)
from tools.eos.customer_success.service.customer_case_recipient_admission import (
    CustomerCaseRecipientDenied, require_current_customer_case_recipient,
)

router = APIRouter(prefix="/customer-success/cases", tags=["Customer Success Cases"])
_READ = RequireTenantAuthorization("customer_success:case:read", "customer_success_case_read")
_CREATE = RequireTenantAuthorization("customer_success:case:create", "customer_success_case_create")
_TRANSITION = RequireTenantAuthorization("customer_success:case:transition", "customer_success_case_transition")
_ASSIGN = RequireTenantAuthorization("customer_success:case:assign", "customer_success_case_assign")


class CaseCreateRequest(BaseModel):
    """Create an exact tenant customer-service case without accepting owner/tenant claims."""

    model_config = ConfigDict(extra="forbid")
    customer_ref: str = Field(min_length=1, max_length=160)
    priority: Literal["CRITICAL", "HIGH", "NORMAL", "LOW"] = "NORMAL"
    response_due_at: datetime
    resolution_due_at: datetime


class CaseTransitionRequest(BaseModel):
    """Expected source revision, mandatory reason and one allowed source action."""

    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)
    action: Literal["START", "WAIT_FOR_CUSTOMER", "RESUME", "ESCALATE", "RESOLVE", "CLOSE", "REOPEN"]
    reason: str = Field(min_length=3, max_length=2000)


class CaseAssignRequest(BaseModel):
    """Explicit recipient and expected source revision under independent assign IAM."""

    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)
    recipient_principal_id: str = Field(min_length=1, max_length=160)
    reason: str = Field(min_length=3, max_length=2000)


def _source_case(case: CustomerCase, observed_at: datetime) -> dict[str, Any]:
    """Expose typed source state and SLA, never customer PII or private audit rationale."""
    return {
        "schema": "WILSY-CUSTOMER-SUCCESS-CASE-READ/V1",
        "tenant_id": case.tenant_id,
        "case_id": case.case_id,
        "customer_ref": case.customer_ref,
        "owner_principal_id": case.owner_principal_id,
        "status": case.status.value,
        "priority": case.priority.value,
        "revision": case.revision,
        "created_at": case.created_at.isoformat(),
        "updated_at": case.updated_at.isoformat(),
        "response_due_at": case.response_due_at.isoformat(),
        "resolution_due_at": case.resolution_due_at.isoformat(),
        "resolved_at": case.resolved_at.isoformat() if case.resolved_at else None,
        "closed_at": case.closed_at.isoformat() if case.closed_at else None,
        "escalation_count": case.escalation_count,
        "sla": customer_case_sla(case, as_of=observed_at),
        "customer_reference_verified": False,
    }


def _require_product(database: Any, *, tenant_id: str, session: Any) -> None:
    """Require current CRM Core entitlement, not an inferred Customer Success grant.

    The source keeps independent Customer Success IAM and custody. CRM is the
    existing product catalogue parent for customer operations, not their truth
    owner. No extra product entitlement is silently manufactured.
    """
    try:
        descriptor = get_tenant_product(TenantProductId.CRM)
        entitlement_id = derive_tenant_product_entitlement_id(tenant_id, TenantProductId.CRM)
        actual = get_current(
            tenant_id, entitlement_id, database[HISTORY_COLLECTION],
            database[CURRENT_COLLECTION], session=session,
        )
    except TenantProductEntitlementRegistryNotFoundError as exc:
        raise HTTPException(403, "CUSTOMER_CASE_PRODUCT_NOT_ENTITLED") from exc
    except (TenantProductEntitlementRegistryError, TypeError, ValueError) as exc:
        raise HTTPException(503, "CUSTOMER_CASE_ENTITLEMENT_SOURCE_UNAVAILABLE") from exc
    if (actual is None or descriptor.product_id is not TenantProductId.CRM
            or actual.tenant_id != tenant_id or actual.entitlement_id != entitlement_id
            or actual.product_id is not TenantProductId.CRM
            or actual.lifecycle_state is not TenantProductEntitlementState.ACTIVE):
        raise HTTPException(403, "CUSTOMER_CASE_PRODUCT_NOT_ENTITLED")


def _transaction(callback):
    """Run complete case/entitlement operation with caller-owned Mongo transaction."""
    client, database = get_client(), get_database()
    if client is None or database is None:
        raise HTTPException(503, "CUSTOMER_CASE_DATABASE_UNAVAILABLE")
    try:
        cases = database.get_collection(
            CASES_COLLECTION, write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        )
        events = database.get_collection(
            EVENTS_COLLECTION, write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        )
        ensure_case_indexes(cases, events)
        registry = CustomerCaseRegistry(cases, events)
        with client.start_session() as session:
            return session.with_transaction(
                lambda current: callback(registry, database, current),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except CustomerCaseRegistryNotFound as exc:
        raise HTTPException(404, "CUSTOMER_CASE_NOT_FOUND") from exc
    except CustomerCaseRegistryConflict as exc:
        raise HTTPException(409, exc.code) from exc
    except CustomerCaseRegistryError as exc:
        raise HTTPException(503, exc.code) from exc
    except CustomerCaseRecipientDenied as exc:
        raise HTTPException(403, exc.code) from exc
    except CustomerCaseError as exc:
        code = exc.code
        if code == "CUSTOMER_CASE_NOT_FOUND":
            raise HTTPException(404, "CUSTOMER_CASE_NOT_FOUND") from exc
        if code == "CUSTOMER_CASE_REVISION_CONFLICT":
            raise HTTPException(409, code) from exc
        raise HTTPException(422, code) from exc
    except PyMongoError as exc:
        raise HTTPException(503, "CUSTOMER_CASE_PERSISTENCE_UNAVAILABLE") from exc
    except Exception as exc:
        raise HTTPException(503, "CUSTOMER_CASE_TRANSACTION_UNAVAILABLE") from exc


@router.get("")
def list_my_customer_cases(
    limit: int = Query(default=50, ge=1, le=250),
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, Any]:
    """List indexed cases owned by the authenticated principal only."""
    observed = datetime.now(timezone.utc)
    tenant, actor = context.tenant_id, context.identity.identity_id

    def read(registry: CustomerCaseRegistry, database: Any, session: Any) -> dict[str, Any]:
        _require_product(database, tenant_id=tenant, session=session)
        cases = registry.list_for_owner(
            tenant_id=tenant, principal_id=actor, limit=limit, session=session,
        )
        return {
            "schema": "WILSY-CUSTOMER-SUCCESS-CASE-QUEUE/V1",
            "tenant_id": tenant, "principal_id": actor,
            "generated_at": observed.isoformat(),
            "items": [_source_case(case, observed) for case in cases],
            "authority": "SOURCE_CASE_REGISTRY",
        }

    return _transaction(read)


@router.get("/{case_id}")
def read_my_customer_case(
    case_id: str = Path(min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, Any]:
    """Read only current assigned case, not another worker's case by guessed ID."""
    tenant, actor = context.tenant_id, context.identity.identity_id
    observed = datetime.now(timezone.utc)

    def read(registry: CustomerCaseRegistry, database: Any, session: Any) -> dict[str, Any]:
        _require_product(database, tenant_id=tenant, session=session)
        case = registry.get(tenant_id=tenant, case_id=case_id, session=session)
        if case.owner_principal_id != actor:
            raise HTTPException(404, "CUSTOMER_CASE_NOT_FOUND")
        return _source_case(case, observed)

    return _transaction(read)


@router.post("", status_code=201)
def create_customer_case(
    body: CaseCreateRequest,
    idempotency_key: str = Header(..., alias="Idempotency-Key", min_length=8, max_length=160),
    context: TenantAuthorizationContext = Depends(_CREATE),
) -> dict[str, Any]:
    """Create or exact-replay a CRM-entitled, independently IAM-authorized case."""
    tenant, actor = context.tenant_id, context.identity.identity_id
    observed = datetime.now(timezone.utc)
    # The source record is not a verified CRM customer-account read. No
    # official customer standing is inferred from a submitted opaque reference.
    created = CustomerCase(
        tenant_id=tenant, case_id="csc-" + secrets.token_hex(24),
        customer_ref=body.customer_ref, owner_principal_id=actor,
        status=CaseStatus.OPEN, priority=CasePriority(body.priority),
        revision=1, created_at=observed, updated_at=observed,
        response_due_at=body.response_due_at,
        resolution_due_at=body.resolution_due_at,
    )

    def execute(registry: CustomerCaseRegistry, database: Any, session: Any) -> dict[str, Any]:
        _require_product(database, tenant_id=tenant, session=session)
        persisted = registry.create(created, idempotency_key=idempotency_key, session=session)
        return _source_case(persisted, observed)

    return _transaction(execute)


@router.post("/{case_id}/transition")
def transition_my_customer_case(
    body: CaseTransitionRequest,
    case_id: str = Path(min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_TRANSITION),
) -> dict[str, Any]:
    """Advance only the exact current owner and source revision with audited CAS."""
    tenant, actor = context.tenant_id, context.identity.identity_id
    observed = datetime.now(timezone.utc)

    def execute(registry: CustomerCaseRegistry, database: Any, session: Any) -> dict[str, Any]:
        _require_product(database, tenant_id=tenant, session=session)
        previous = registry.get(tenant_id=tenant, case_id=case_id, session=session)
        if previous.owner_principal_id != actor:
            raise HTTPException(404, "CUSTOMER_CASE_NOT_FOUND")
        after, event = advance_customer_case(
            previous, tenant_id=tenant, expected_revision=body.expected_revision,
            action=CaseAction(body.action), actor_principal_id=actor,
            reason=body.reason, occurred_at=observed,
        )
        result = registry.commit_transition(
            before=previous, after=after, event=event, session=session,
        )
        return {**_source_case(result, observed),
                "event_revision": event.revision, "event_fingerprint": event.fingerprint_sha3_512}

    return _transaction(execute)


@router.post("/{case_id}/assign")
def assign_customer_case(
    body: CaseAssignRequest,
    case_id: str = Path(min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_ASSIGN),
) -> dict[str, Any]:
    """Supervisor assignment with independent recipient admission and case CAS."""
    tenant, actor = context.tenant_id, context.identity.identity_id
    observed = datetime.now(timezone.utc)

    def execute(registry: CustomerCaseRegistry, database: Any, session: Any) -> dict[str, Any]:
        _require_product(database, tenant_id=tenant, session=session)
        previous = registry.get(tenant_id=tenant, case_id=case_id, session=session)
        require_current_customer_case_recipient(
            tenant_id=tenant, recipient_principal_id=body.recipient_principal_id,
            database=database, session=session, observed_at=observed,
        )
        after, event = advance_customer_case(
            previous, tenant_id=tenant, expected_revision=body.expected_revision,
            action=CaseAction.ASSIGN, actor_principal_id=actor,
            reason=body.reason, occurred_at=observed,
            recipient_principal_id=body.recipient_principal_id,
        )
        result = registry.commit_transition(
            before=previous, after=after, event=event, session=session,
        )
        return {**_source_case(result, observed),
                "event_revision": event.revision, "event_fingerprint": event.fingerprint_sha3_512}

    return _transaction(execute)


__all__ = ["router", "CaseCreateRequest", "CaseTransitionRequest", "CaseAssignRequest"]

# ARTIFACT: tools/eos/api/customer_success_case_router.py
# VERSION: v1.0.0-CUSTOMER-CASE-AUTHENTICATED-HTTP
# AUTHORITY BOUNDARY: Independent tenant IAM and source owner/recipient gates.
# TENANT POSTURE: Actor and tenant server-derived; no caller claims accepted.
# FAIL-CLOSED POSTURE: Denials and persistence uncertainty never become empty success.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
