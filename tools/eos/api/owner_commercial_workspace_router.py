"""TITLE: WILSY OS CRM Owner Commercial Workspace HTTP Router
VERSION: v1.17.3-P0-CRM-ROUTER-SEAL-ALIGNMENT
AUTHORITY: WILSY OS Python EOS institutional CRM API.
EPITOME: Expose source-owned CRM owner work reads and commands through exact
         tenant authorization, entitlement admission and Mongo transactions.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/owner_commercial_workspace_router.py
COLLABORATION / OWNERSHIP: Tenant IAM dependency, CRM owner source service,
         tenant-scoped work registry and Python EOS API gateway.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.17.3-P0-CRM-ROUTER-SEAL-ALIGNMENT aligns mandatory sovereign header and end seal with committed CRM authority/nullable deadline transport, without relaxing IAM or business checks.
HISTORICAL CHANGELOG: v1.17.2-P0-OPTIONAL-SALES-DEADLINE-TYPING preserves nullable canonical lead due dates rather than calling isoformat on None.
HISTORICAL CHANGELOG: v1.17.1-P0-INDEPENDENT-RECEIPT-KEY-READBACK refuses replay where the independent source event fingerprint differs from the intake receipt.
HISTORICAL CHANGELOG: v1.17.0-P0-ATOMIC-SALES-LEAD-INTAKE-WORK binds independently permitted canonical CRM lead intake to same-transaction follow-up emission and replay receipts.
HISTORICAL CHANGELOG: v1.16.0-P0-SALES-COMPLETION-AUDIT-INDEPENDENT-READ independently reads immutable source CRM completion event alongside Sales task, refusing success without actor/time/before-after/fingerprint match.
HISTORICAL CHANGELOG: v1.15.0-P0-CURRENT-WORKER-SALES-ACCESS-FREEZE revalidates current principal, tenant capacity, exact CRM completion IAM and active workforce relationship on Sales list, personal work, emission and readback in same transaction.
HISTORICAL CHANGELOG: v1.14.1-P0-GROUNDED-SELLER-PAGINATION uses a bounded extra authenticated source row to report has_more accurately instead of assuming a full page implies additional leads.
HISTORICAL CHANGELOG: v1.14.0-P0-SOURCE-PRIORITIZED-SELLER-QUEUE applies source_type CRM_LEAD in owner-indexed Mongo BEFORE queue limit to prevent cross-module task starvation.
HISTORICAL CHANGELOG: v1.13.0-P0-INDEXED-SELLER-PERSONAL-SOURCE-WORK adds independent CRM READ IAM-gated personal Sales work, indexed by actual EOS principal before pagination, denying tenant-wide queue leakage.
HISTORICAL CHANGELOG: v1.12.0-P0-ACTIONABLE-SELLER-SOURCE-WORKLIST exposes bounded authenticated owner CRM leads with source emission state for real Sales daily action, no raw IDs or fabricated zeros.
HISTORICAL CHANGELOG: v1.11.0-P0-SALES-LEAD-EMISSION-HTTP-READBACK provides independently IAM-gated source Sales lead work-emission and completion-state GET readback, hiding reassigned work from former owner.
HISTORICAL CHANGELOG: v1.10.0-P0-SALES-LEAD-TO-DAILY-CRM-WORK adds source-verified Sales lead-created event materialization into existing owner CRM My Work with exact IAM, tenant owner, entitlement and atomic emission lineage.
HISTORICAL CHANGELOG: v1.9.0-P0-VERIFIED-RECIPIENT-SELECTOR-HTTP exposes an independently REASSIGN-IAM-authorized, cursor-bounded, active-workforce recipient picker. It enumerates no foreign tenant or unadmitted member, never infers names or grants identity, and leaves source assignment under the separate command.
HISTORICAL CHANGELOG: v1.8.0-P0-GOVERNED-CRM-WORK-REASSIGN-HTTP adds independently IAM-gated CRM work reassignment with authenticated actor, recipient current workforce/role admission, source revision/idempotency and immutable audit.
HISTORICAL CHANGELOG: v1.7.0-P0-PRINCIPAL-BOUND-CRM-COMPLETION passes only the authenticated EOS principal to the CRM source completion guard, preventing tenant-authorized non-owner completion without leaking task existence.
HISTORICAL CHANGELOG: v1.6.0-DIRECT-DRAFT-CREATE-HTTP accepts optional initial
           OPEN or DRAFT status on source create, without inventing active
           queue admission or changing canonical create IAM.
CHANGELOG: v1.5.0-DRAFT-PROGRESS-HTTP adds exact-owner draft listing
           under CRM READ and audited Draft/Open/In Progress status changes
           under CRM UPDATE, never elevating IAM or exposing foreign drafts.
CHANGELOG: v1.4.0-OWNER-CANCELLATION-HTTP adds a distinct terminal
           cancel command, actor-owned and current CRM UPDATE authorized,
           with strict reason, expected revision and idempotency key.
           No deletion, reassignment or tenant authorization is inferred.
CHANGELOG: v1.3.0-CRM-CORE-ADMISSION-ERRORS maps exact CRM Core
           entitlement absence to 403 and unverifiable CRM Core evidence
           to 503 without using Legal authorization or granting access.
CHANGELOG: v1.2.1-EXPLICIT-FULL-EDIT-REQUEST requires every editable
           task field in an explicit full-revision PATCH; omitted description,
           priority or deadline can no longer silently reset source state.
CHANGELOG: v1.2.0-EXACT-CRM-WORK-EDIT-HTTP adds a dedicated PATCH
           command gated by crm:work_item:update, active entitlement, strict
           request shape, exact actor, idempotency key and source-owned CAS;
           the source edit history is read-only and shares CRM read authority.
           Existing create/complete and denial contracts are unchanged.
CHANGELOG: v1.1.0-AUTHORIZED-CRM-WORK-DETAIL-READ exposes GET /work-items/{work_item_id}
           through existing CRM read permission for active or completed source
           records; absence returns 404 without disclosing foreign tenants.
           Existing create and complete HTTP contracts are preserved.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
SECURITY / PRIVACY POSTURE: No new IAM grants, cross-source reads or logs of
                            customer payloads, work content or completion notes.
TENANT BOUNDARY: Every lookup uses authorized context.tenant_id; no wildcard.
AUTHORITY BOUNDARY: CRM source owns records and mutations, no new write route.
TRANSACTION / IDEMPOTENCY BOUNDARY: Existing caller-owned Mongo session with
                                   snapshot read; no new command replay.
FINANCIAL AUTHORITY BOUNDARY: No payments, Kennel EOS exclusively executes.
FAIL-CLOSED POSTURE: Unauthorized context, entitlement outage or invalid
                     source evidence never becomes a verified empty record.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json
import logging
from typing import Any, Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization, TenantAuthorizationContext,
)
from tools.eos.crm.domain.owner_commercial_work_item import OwnerWorkKind, OwnerWorkPriority, OwnerWorkStatus, OwnerWorkItemError
from tools.eos.crm.persistence.owner_commercial_work_registry import (
    COLLECTION, EVENTS_COLLECTION, OwnerCommercialWorkRegistry, OwnerWorkRegistryError, OwnerWorkRegistryConflict, OwnerWorkRegistryNotFound, ensure_indexes,
)
from tools.eos.crm.service.owner_commercial_workspace_service import (
    OwnerCommercialWorkspaceError, OwnerCommercialWorkspaceService,
)
from tools.eos.crm.domain.crm_lead import (
    CrmLead, CrmLeadStatus, CrmLeadPriority, CrmLeadConsentBasis,
    CrmLeadSourceChannel, CrmLeadDomainError,
)
from tools.eos.crm.persistence.crm_lead_registry import (
    COLLECTION as CRM_LEADS_COLLECTION, CrmLeadRegistry,
    CrmLeadRegistryNotFoundError, CrmLeadRegistryError,
)
from tools.eos.crm.service.sales_lead_follow_up_emitter import (
    COLLECTION as SALES_EMISSIONS_COLLECTION,
    SalesLeadWorkEmissionDenied, emit_sales_lead_follow_up,
    read_sales_lead_follow_up, ensure_sales_lead_emission_indexes,
)
from tools.eos.crm.service.owner_commercial_work_recipient_admission import (
    CRMRecipientAdmissionDenied, require_current_crm_recipient,
)
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.entitlement.tenant_product_entitlement_registry import (
    CURRENT_COLLECTION, HISTORY_COLLECTION,
)
import tools.eos.saas.billing.subscription_registry as subscription_registry_module

router = APIRouter(prefix="/crm/owner-workspace", tags=["Owner Commercial Workspace"])

logger = logging.getLogger("WilsyOS.API.OwnerCommercialWorkspace")

_LEAD_CREATE = RequireTenantAuthorization("crm:lead:create", "crm_lead_create")
_READ = RequireTenantAuthorization("crm:work_item:read", "crm_work_item_read")
_CREATE = RequireTenantAuthorization("crm:work_item:create", "crm_work_item_create")
_COMPLETE = RequireTenantAuthorization("crm:work_item:complete", "crm_work_item_complete")
_UPDATE = RequireTenantAuthorization("crm:work_item:update", "crm_work_item_update")
_REASSIGN = RequireTenantAuthorization("crm:work_item:reassign", "crm_work_item_reassign")


class AtomicSalesLeadIntakeRequest(BaseModel):
    """Validated source lead fields; tenant and owner derive exclusively from EOS IAM."""
    model_config = ConfigDict(extra="forbid")
    full_name: str = Field(min_length=1, max_length=240)
    company_name: str = Field(min_length=1, max_length=240)
    email: str = Field(min_length=3, max_length=320)
    phone: str = Field(default="", max_length=80)
    mobile: str = Field(default="", max_length=80)
    source_channel: CrmLeadSourceChannel
    priority: CrmLeadPriority
    consent_basis: CrmLeadConsentBasis
    score: int = Field(ge=0, le=100)
    industry: str = Field(default="", max_length=240)
    due_at: datetime
    notes: str = Field(default="", max_length=4000)


class OwnerWorkCompleteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    completion_note: str = Field(min_length=1, max_length=1000)


class OwnerWorkStatusRequest(BaseModel):
    """Exact saved-work lifecycle command; no client-selected actor or tenant."""
    model_config = ConfigDict(extra="forbid")
    status: Literal["DRAFT", "OPEN", "IN_PROGRESS"]
    expected_updated_at: datetime


class OwnerWorkReassignRequest(BaseModel):
    """Exact CRM assignment recipient and expected revision, never actor."""
    model_config = ConfigDict(extra="forbid")
    recipient_principal_id: str = Field(min_length=1, max_length=160)
    expected_updated_at: datetime
    reason: str = Field(min_length=3, max_length=1000)


class OwnerWorkCancelRequest(BaseModel):
    """Exact user-authored reason and revision; actor/tenant come from EOS IAM."""
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=3, max_length=1000)
    expected_updated_at: datetime


class OwnerWorkReviseRequest(BaseModel):
    """Only source-owned editable fields and optimistic revision evidence.

    Tenant, actor and assignment are never accepted from the caller. HTTP
    requires separate CRM edit IAM and current entitlement, and the registry
    enforces transactional compare-and-set and idempotent audit.
    """
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=240)
    description: str = Field(max_length=4000)
    priority: Literal["CRITICAL", "HIGH", "NORMAL", "LOW"]
    due_at: datetime | None
    expected_updated_at: datetime


class OwnerWorkCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=240)
    description: str = Field(default="", max_length=4000)
    kind: Literal["TASK", "REMINDER", "FOLLOW_UP"] = "TASK"
    initial_status: Literal["OPEN", "DRAFT"] = "OPEN"
    priority: Literal["CRITICAL", "HIGH", "NORMAL", "LOW"] = "NORMAL"
    due_at: datetime | None = None
    source_type: str | None = Field(default=None, max_length=80)
    source_id: str | None = Field(default=None, max_length=160)


def _service(database: Any) -> OwnerCommercialWorkspaceService:
    return OwnerCommercialWorkspaceService(
        OwnerCommercialWorkRegistry(
            database.get_collection(
                COLLECTION, write_concern=WriteConcern(w="majority", j=True),
                read_concern=ReadConcern("majority"),
            ),
            database.get_collection(
                EVENTS_COLLECTION, write_concern=WriteConcern(w="majority", j=True),
                read_concern=ReadConcern("majority"),
            ),
        ),
        subscription_registry_module.subscriptions_collection,
        database.get_collection(HISTORY_COLLECTION),
        database.get_collection(CURRENT_COLLECTION),
    )


def _transaction(callback):
    client, database = get_client(), get_database()
    if client is None or database is None:
        raise HTTPException(status_code=503, detail="OWNER_WORK_DATABASE_UNAVAILABLE")
    try:
        ensure_indexes(database.get_collection(COLLECTION), database.get_collection(EVENTS_COLLECTION))
        with client.start_session() as session:
            return session.with_transaction(
                lambda current: callback(_service(database), current),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except OwnerCommercialWorkspaceError as error:
        code = error.code
        if code in {"OWNER_WORK_CRM_NOT_ENTITLED", "OWNER_WORK_CRM_ENTITLEMENT_UNAVAILABLE"}:
            raise HTTPException(status_code=403 if code.endswith("NOT_ENTITLED") else 503, detail=code) from error
        raise HTTPException(status_code=503, detail="OWNER_WORK_SERVICE_UNAVAILABLE") from error
    except CRMRecipientAdmissionDenied as error:
        raise HTTPException(status_code=503 if error.code.endswith('UNAVAILABLE') else 403, detail=error.code) from error
    except OwnerWorkRegistryNotFound as error:
        raise HTTPException(status_code=404, detail="OWNER_WORK_NOT_FOUND") from error
    except OwnerWorkRegistryConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except OwnerWorkRegistryError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except OwnerWorkItemError as error:
        raise HTTPException(status_code=422, detail=error.code) from error
    except HTTPException:
        raise
    except Exception as error:
        cause = error.__cause__
        traceback = error.__traceback__
        while traceback is not None and traceback.tb_next is not None:
            traceback = traceback.tb_next
        frame = traceback.tb_frame if traceback is not None else None
        location = (
            f"{frame.f_code.co_filename.rsplit('/', 1)[-1]}:{traceback.tb_lineno}:{frame.f_code.co_name}"
            if frame is not None and traceback is not None else None
        )
        logger.error(
            "OWNER_WORK_TRANSACTION_FAILURE error_type=%s error_code=%s cause_type=%s cause_code=%s attribute_name=%s object_type=%s location=%s",
            type(error).__name__,
            getattr(error, "code", None),
            type(cause).__name__ if cause is not None else None,
            getattr(cause, "code", None) if cause is not None else None,
            getattr(error, "name", None),
            type(getattr(error, "obj", None)).__name__,
            location,
        )
        raise HTTPException(status_code=503, detail="OWNER_WORK_TRANSACTION_UNAVAILABLE") from error


@router.get("")
async def read_owner_workspace(
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Return exact-tenant owner work queue after Legal entitlement admission."""
    def read(service: OwnerCommercialWorkspaceService, session: Any):
        queue = service.daily_queue(
            tenant_id=context.tenant_id, now=datetime.now(timezone.utc), session=session,
        )
        return {
            "schema": "WILSY-OWNER-COMMERCIAL-WORKSPACE/V1",
            "tenant_id": context.tenant_id,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "items": list(queue),
        }
    return _transaction(read)


@router.post("/work-items", status_code=status.HTTP_201_CREATED)
async def create_owner_work_item(
    body: OwnerWorkCreateRequest,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_CREATE),
) -> dict[str, object]:
    """Persist one explicit owner task/reminder/follow-up under Legal entitlement."""
    def create(service: OwnerCommercialWorkspaceService, session: Any):
        if body.due_at is not None and (body.due_at.tzinfo is None or body.due_at.utcoffset() is None):
            raise HTTPException(status_code=422, detail="DUE_AT_MUST_BE_TIMEZONE_AWARE")
        if (body.source_type is None) != (body.source_id is None):
            raise HTTPException(status_code=422, detail="SOURCE_COORDINATE_INVALID")
        item = service.create(
            tenant_id=context.tenant_id,
            principal_id=context.identity.identity_id,
            title=body.title, description=body.description,
            kind=OwnerWorkKind(body.kind), priority=OwnerWorkPriority(body.priority),
            due_at=body.due_at, source_type=body.source_type, source_id=body.source_id,
            idempotency_key=idempotency_key,
            now=datetime.now(timezone.utc), session=session,
            initial_status=OwnerWorkStatus(body.initial_status),
        )
        return item.to_dict()
    return _transaction(create)


@router.get("/my-sales-work")
async def read_authenticated_personal_sales_work(
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Return only owner-indexed CRM Lead work for the current principal.

    Never read tenant-wide CRM queue then filter after pagination. Source
    registry indexes tenant, principal and actionable status before limiting.
    This preserves independent My Work access and avoids task starvation.
    """
    def read(service: OwnerCommercialWorkspaceService, session: Any):
        require_current_crm_recipient(
            tenant_id=context.tenant_id,
            recipient_principal_id=context.identity.identity_id,
            database=get_database(), session=session,
            observed_at=datetime.now(timezone.utc),
        )
        rows = service.daily_queue_for_owner(
            tenant_id=context.tenant_id,
            owner_principal_id=context.identity.identity_id,
            now=datetime.now(timezone.utc),
            session=session, source_type="CRM_LEAD",
        )
        if any(
            row.get("owner_principal_id") != context.identity.identity_id
            or row.get("tenant_id") != context.tenant_id
            for row in rows
        ):
            raise HTTPException(503, "SALES_PERSONAL_WORK_SCOPE_INVALID")
        return {
            "schema": "WILSY-SALES-PERSONAL-WORK/V1",
            "tenant_id": context.tenant_id,
            "principal_id": context.identity.identity_id,
            "items": [
                row for row in rows
                if row.get("source_type") == "CRM_LEAD"
            ],
        }
    return _transaction(read)


@router.get("/sales-leads/actionable")
async def read_actionable_sales_leads(
    limit: int = Query(25, ge=1, le=50),
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """One bounded source-owned seller worklist; no fake pipeline metrics.

    Real Lead owner filter and actionable status/due selection happen inside
    Mongo before the limit. Completion ownership remains at CRM Work source.
    """
    database = get_database()
    if database is None:
        raise HTTPException(503, "SALES_LEAD_SOURCE_UNAVAILABLE")
    def read(service: OwnerCommercialWorkspaceService, session: Any):
        require_current_crm_recipient(
            tenant_id=context.tenant_id,
            recipient_principal_id=context.identity.identity_id,
            database=database, session=session,
            observed_at=datetime.now(timezone.utc),
        )
        service._require_entitlement(context.tenant_id, session)
        try:
            page_with_next = CrmLeadRegistry(
                database.get_collection(CRM_LEADS_COLLECTION)
            ).list_actionable_for_owner(
                tenant_id=context.tenant_id,
                owner_principal_id=context.identity.identity_id,
                session=session, limit=limit + 1,
            )
            has_more = len(page_with_next) > limit
            leads = page_with_next[:limit]
            identities = [lead.lead_id for lead in leads]
            emission_rows = list(database.get_collection(
                SALES_EMISSIONS_COLLECTION
            ).find({
                "tenant_id": context.tenant_id,
                "lead_id": {"$in": identities},
                "source_event": "CRM_LEAD_CREATED",
            }, {"_id": 0, "lead_id": 1, "owner_principal_id": 1,
                "work_item_id": 1, "source_verified": 1},
                session=session))
        except CrmLeadRegistryError as error:
            raise HTTPException(
                503, "SALES_LEAD_SOURCE_UNAVAILABLE"
            ) from error
        by_id = {}
        for row in emission_rows:
            lead = next(
                (entry for entry in leads if entry.lead_id == row.get("lead_id")),
                None,
            )
            if (
                lead is None or lead.lead_id in by_id
                or row.get("owner_principal_id") != context.identity.identity_id
                or row.get("source_verified") is not True
                or not isinstance(row.get("work_item_id"), str)
            ):
                raise HTTPException(503, "SALES_LEAD_EMISSION_SOURCE_CORRUPT")
            by_id[lead.lead_id] = row
        return {
            "schema": "WILSY-SALES-ACTIONABLE-LEAD-WORKLIST/V1",
            "tenant_id": context.tenant_id,
            "principal_id": context.identity.identity_id,
            "items": [{
                "lead_id": lead.lead_id,
                "company_name": lead.company_name,
                "status": lead.status.value,
                "priority": lead.priority.value,
                "due_at": lead.due_at.isoformat() if lead.due_at is not None else None,
                "work_item_id": by_id.get(lead.lead_id, {}).get("work_item_id"),
                "emitted": lead.lead_id in by_id,
            } for lead in leads],
            "has_more": has_more,
        }
    return _transaction(read)


@router.post("/sales-leads/intake-with-follow-up", status_code=status.HTTP_201_CREATED)
async def intake_sales_lead_with_follow_up(
    body: AtomicSalesLeadIntakeRequest,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    lead_context: TenantAuthorizationContext = Depends(_LEAD_CREATE),
    work_context: TenantAuthorizationContext = Depends(_CREATE),
) -> dict[str, object]:
    """Create canonical CRM lead + its assigned work in one majority transaction.

    Both independent permissions must admit the same authenticated principal
    and tenant. The intake receipt is replay-only, source-verified and unique.
    No actor, tenant, record ID, customer communication, or financial state is
    accepted from the client; a transaction failure must roll back all writes.
    """
    if (lead_context.tenant_id != work_context.tenant_id
            or lead_context.identity.identity_id != work_context.identity.identity_id):
        raise HTTPException(403, "SALES_LEAD_INTAKE_AUTHORITY_MISMATCH")
    if body.due_at.tzinfo is None or body.due_at.utcoffset() is None:
        raise HTTPException(422, "SALES_LEAD_DUE_DATE_TIMEZONE_REQUIRED")
    database = get_database()
    if database is None:
        raise HTTPException(503, "SALES_LEAD_SOURCE_UNAVAILABLE")
    receipt_collection = database.get_collection(
        "crm_sales_lead_intake_receipts",
        write_concern=WriteConcern(w="majority", j=True),
        read_concern=ReadConcern("majority"),
    )
    emissions = database.get_collection(
        SALES_EMISSIONS_COLLECTION,
        write_concern=WriteConcern(w="majority", j=True),
        read_concern=ReadConcern("majority"),
    )
    try:
        receipt_collection.create_index(
            [("tenant_id", 1), ("idempotency_key", 1)],
            unique=True, name="sales_lead_intake_tenant_key_unique",
        )
        ensure_sales_lead_emission_indexes(emissions)
    except Exception as error:
        raise HTTPException(503, "SALES_LEAD_INTAKE_INDEXES_UNAVAILABLE") from error
    tenant = lead_context.tenant_id
    principal = lead_context.identity.identity_id
    canonical = json.dumps({
        "tenant_id": tenant, "principal_id": principal,
        "payload": body.model_dump(mode="json"),
    }, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    fingerprint = sha3_512(canonical.encode("utf-8")).hexdigest()

    def execute(service: OwnerCommercialWorkspaceService, session: Any):
        require_current_crm_recipient(
            tenant_id=tenant, recipient_principal_id=principal,
            database=database, session=session,
            observed_at=datetime.now(timezone.utc),
        )
        # Admission must be checked for every attempt, including idempotent replay.
        service._require_entitlement(tenant, session)
        leads = CrmLeadRegistry(database.get_collection(CRM_LEADS_COLLECTION))
        coordinate = {"tenant_id": tenant, "idempotency_key": idempotency_key}
        receipt = receipt_collection.find_one(coordinate, session=session)
        if receipt is not None:
            if (receipt.get("fingerprint") != fingerprint
                    or receipt.get("principal_id") != principal
                    or not isinstance(receipt.get("lead_id"), str)
                    or not isinstance(receipt.get("work_item_id"), str)):
                raise HTTPException(409, "SALES_LEAD_INTAKE_DIVERGENT_REPLAY")
            verified = read_sales_lead_follow_up(
                tenant_id=tenant, actor_principal_id=principal,
                lead_id=receipt["lead_id"], lead_registry=leads,
                work_service=service, emissions=emissions,
                completion_events=database.get_collection(EVENTS_COLLECTION),
                session=session,
            )
            if (verified["work_item_id"] != receipt["work_item_id"]
                    or verified["source_event_key"] != receipt.get("source_event_key")
                    or verified["source_verified"] is not True):
                raise HTTPException(409, "SALES_LEAD_INTAKE_RECEIPT_DRIFT")
            return {"schema": "WILSY-SALES-LEAD-ATOMIC-INTAKE/V1",
                    "lead_id": receipt["lead_id"],
                    "work_item_id": receipt["work_item_id"],
                    "source_verified": True, "replayed": True}
        now = datetime.now(timezone.utc)
        try:
            lead = CrmLead.create(
                tenant_id=tenant, full_name=body.full_name,
                company_name=body.company_name, email=body.email,
                phone=body.phone, mobile=body.mobile,
                status=CrmLeadStatus.NEW, owner_id=principal,
                source_channel=body.source_channel,
                priority=body.priority, consent_basis=body.consent_basis,
                score=body.score, industry=body.industry,
                due_at=body.due_at, notes=body.notes, created_at=now,
            )
        except CrmLeadDomainError as error:
            raise HTTPException(422, str(error)) from error
        leads.create_or_replay(
            lead, idempotency_key="sales-intake:" + idempotency_key,
            session=session,
        )
        emitted = emit_sales_lead_follow_up(
            tenant_id=tenant, actor_principal_id=principal,
            lead_id=lead.lead_id, lead_registry=leads,
            work_service=service, emissions=emissions,
            session=session, observed_at=now,
        )
        receipt_collection.insert_one({
            **coordinate, "principal_id": principal,
            "fingerprint": fingerprint, "lead_id": lead.lead_id,
            "work_item_id": emitted["work_item_id"],
            "source_event_key": emitted["source_event_key"],
            "recorded_at": now,
        }, session=session)
        return {"schema": "WILSY-SALES-LEAD-ATOMIC-INTAKE/V1",
                "lead_id": lead.lead_id,
                "work_item_id": emitted["work_item_id"],
                "source_verified": True, "replayed": False}
    return _transaction(execute)


@router.get("/sales-leads/{lead_id}/work-emission")
async def read_sales_lead_work_emission(
    lead_id: str,
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read actual source work, no inferred Sales task or cross-worker disclosure."""
    database = get_database()
    if database is None:
        raise HTTPException(503, "SALES_LEAD_SOURCE_UNAVAILABLE")
    def read(service: OwnerCommercialWorkspaceService, session: Any):
        require_current_crm_recipient(
            tenant_id=context.tenant_id,
            recipient_principal_id=context.identity.identity_id,
            database=database, session=session,
            observed_at=datetime.now(timezone.utc),
        )
        try:
            return read_sales_lead_follow_up(
                tenant_id=context.tenant_id,
                actor_principal_id=context.identity.identity_id,
                lead_id=lead_id,
                lead_registry=CrmLeadRegistry(
                    database.get_collection(CRM_LEADS_COLLECTION)
                ),
                work_service=service,
                emissions=database.get_collection(SALES_EMISSIONS_COLLECTION),
                completion_events=database.get_collection(EVENTS_COLLECTION),
                session=session,
            )
        except CrmLeadRegistryNotFoundError as error:
            raise HTTPException(404, "SALES_LEAD_NOT_FOUND") from error
        except CrmLeadRegistryError as error:
            raise HTTPException(503, "SALES_LEAD_SOURCE_UNAVAILABLE") from error
        except SalesLeadWorkEmissionDenied as error:
            raise HTTPException(
                404 if error.code in {
                    "SALES_LEAD_EMISSION_NOT_FOUND",
                    "SALES_LEAD_WORK_NOT_OWNED",
                } else 409, error.code,
            ) from error
    return _transaction(read)


@router.post("/sales-leads/{lead_id}/emit-follow-up", status_code=status.HTTP_201_CREATED)
async def emit_sales_lead_owner_follow_up(
    lead_id: str,
    context: TenantAuthorizationContext = Depends(_CREATE),
) -> dict[str, object]:
    """Materialize the actual CRM lead-created event into personal EOS work.

    CRM Lead truth must already be persisted. Only its current authenticated
    principal-owner, with current CRM CREATE IAM and entitlement, can emit.
    The resulting FOLLOW_UP is stored in the existing CRM My Work registry;
    a separate lead-event lineage row is atomically committed in Mongo.
    No client-selected owner, financial action, customer message or seed task.
    """
    database = get_database()
    if database is None:
        raise HTTPException(503, "SALES_LEAD_SOURCE_UNAVAILABLE")
    try:
        emissions = database.get_collection(
            SALES_EMISSIONS_COLLECTION,
            write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        )
        ensure_sales_lead_emission_indexes(emissions)
    except Exception as error:
        raise HTTPException(
            503, "SALES_LEAD_EMISSION_INDEXES_UNAVAILABLE",
        ) from error

    def emit(service: OwnerCommercialWorkspaceService, session: Any):
        require_current_crm_recipient(
            tenant_id=context.tenant_id,
            recipient_principal_id=context.identity.identity_id,
            database=database, session=session,
            observed_at=datetime.now(timezone.utc),
        )
        try:
            return emit_sales_lead_follow_up(
                tenant_id=context.tenant_id,
                actor_principal_id=context.identity.identity_id,
                lead_id=lead_id,
                lead_registry=CrmLeadRegistry(
                    database.get_collection(CRM_LEADS_COLLECTION)
                ),
                work_service=service,
                emissions=emissions,
                session=session, observed_at=datetime.now(timezone.utc),
            )
        except CrmLeadRegistryNotFoundError as error:
            raise HTTPException(404, "SALES_LEAD_NOT_FOUND") from error
        except CrmLeadRegistryError as error:
            raise HTTPException(503, "SALES_LEAD_SOURCE_UNAVAILABLE") from error
        except SalesLeadWorkEmissionDenied as error:
            raise HTTPException(
                403 if error.code == "SALES_LEAD_NOT_CURRENT_OWNER"
                else 409 if error.code in {
                    "SALES_LEAD_FOLLOW_UP_NOT_ACTIONABLE",
                    "SALES_LEAD_EMISSION_CONFLICT",
                    "SALES_LEAD_WORK_SOURCE_DIVERGED",
                }
                else 422, error.code,
            ) from error
    return _transaction(emit)


@router.get("/drafts")
async def read_owner_work_drafts(
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read the current authenticated principal's saved drafts, not active work."""
    def read(service: OwnerCommercialWorkspaceService, session: Any):
        return {
            "schema": "WILSY-OWNER-COMMERCIAL-DRAFTS/V1",
            "tenant_id": context.tenant_id,
            "principal_id": context.identity.identity_id,
            "items": list(service.drafts_for_owner(
                tenant_id=context.tenant_id,
                owner_principal_id=context.identity.identity_id,
                session=session,
            )),
        }
    return _transaction(read)


@router.post("/work-items/{work_item_id}/status")
async def transition_owner_work_status(
    work_item_id: str,
    body: OwnerWorkStatusRequest,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_UPDATE),
) -> dict[str, object]:
    """Transition own Draft/Open/In Progress work under current CRM UPDATE IAM."""
    if body.expected_updated_at.tzinfo is None or body.expected_updated_at.utcoffset() is None:
        raise HTTPException(status_code=422, detail="WORK_TIMESTAMP_MUST_BE_TIMEZONE_AWARE")

    def transition(service: OwnerCommercialWorkspaceService, session: Any):
        return service.transition_status(
            tenant_id=context.tenant_id, work_item_id=work_item_id,
            actor_principal_id=context.identity.identity_id,
            target_status=OwnerWorkStatus(body.status),
            expected_updated_at=body.expected_updated_at,
            idempotency_key=idempotency_key,
            now=datetime.now(timezone.utc), session=session,
        ).to_dict()
    return _transaction(transition)


@router.get("/work-items/{work_item_id}")
async def read_owner_work_item(
    work_item_id: str,
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read exact tenant-owned persisted CRM work, including completed evidence.

    Existing CRM work-item read authorization and active entitlement are
    required. The source registry returns only same-tenant records. Missing
    and cross-tenant work both resolve to OWNER_WORK_NOT_FOUND without
    disclosing another tenant's record. This endpoint cannot mutate work,
    infer an actor, or assert a source event history not persisted by CRM.
    """
    def read(service: OwnerCommercialWorkspaceService, session: Any):
        item = service.read_work_item(
            tenant_id=context.tenant_id, work_item_id=work_item_id,
            session=session,
        )
        return item.to_dict()
    return _transaction(read)



@router.patch("/work-items/{work_item_id}")
async def revise_owner_work_item(
    work_item_id: str,
    body: OwnerWorkReviseRequest,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_UPDATE),
) -> dict[str, object]:
    """Edit only source-owned fields after independent CRM update permission.

    The token-bound actor and tenant are supplied by EOS, not request data.
    Current entitlement is checked inside the transaction. Stale revisions,
    terminal work, changed replay payloads and foreign tenants fail closed;
    a successful source edit and audit event commit atomically.
    """
    def revise(service: OwnerCommercialWorkspaceService, session: Any):
        for instant in (body.expected_updated_at, body.due_at):
            if instant is not None and (instant.tzinfo is None or instant.utcoffset() is None):
                raise HTTPException(status_code=422, detail="WORK_TIMESTAMP_MUST_BE_TIMEZONE_AWARE")
        item = service.revise(
            tenant_id=context.tenant_id, work_item_id=work_item_id,
            actor_principal_id=context.identity.identity_id,
            title=body.title, description=body.description,
            priority=OwnerWorkPriority(body.priority), due_at=body.due_at,
            expected_updated_at=body.expected_updated_at,
            idempotency_key=idempotency_key,
            now=datetime.now(timezone.utc), session=session,
        )
        return item.to_dict()
    return _transaction(revise)


@router.post("/work-items/{work_item_id}/cancel")
async def cancel_owner_work_item(
    work_item_id: str,
    body: OwnerWorkCancelRequest,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_UPDATE),
) -> dict[str, object]:
    """Cancel only the authenticated actor's own active CRM task.

    CRM update IAM, current commercial admission, source ownership, revision,
    durable reason and idempotency are required; neither client-selected
    principals nor delete authority is accepted. EOS persists before/after
    audit and terminal status in one Mongo transaction.
    """
    if body.expected_updated_at.tzinfo is None or body.expected_updated_at.utcoffset() is None:
        raise HTTPException(status_code=422, detail="WORK_TIMESTAMP_MUST_BE_TIMEZONE_AWARE")

    def cancel(service: OwnerCommercialWorkspaceService, session: Any):
        item = service.cancel(
            tenant_id=context.tenant_id, work_item_id=work_item_id,
            actor_principal_id=context.identity.identity_id,
            reason=body.reason, expected_updated_at=body.expected_updated_at,
            idempotency_key=idempotency_key, now=datetime.now(timezone.utc),
            session=session,
        )
        return item.to_dict()

    return _transaction(cancel)


@router.get("/work-items/{work_item_id}/history")
async def read_owner_work_item_history(
    work_item_id: str,
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Return only persisted own-tenant CRM edit evidence under current read IAM.

    Legacy records with no edit events have an empty edit history; no
    synthetic history or workforce actor name is supplied. The source
    registry and entitlement service enforce exact tenant reads.
    """
    def history(service: OwnerCommercialWorkspaceService, session: Any):
        return {
            "schema": "WILSY-OWNER-COMMERCIAL-WORK-HISTORY/V1",
            "tenant_id": context.tenant_id,
            "work_item_id": work_item_id,
            "events": list(service.revision_history(
                tenant_id=context.tenant_id, work_item_id=work_item_id,
                session=session,
            )),
        }
    return _transaction(history)


@router.get("/eligible-recipients")
async def read_eligible_crm_work_recipients(
    after: str | None = Query(default=None, min_length=1, max_length=160),
    limit: int = Query(default=50, ge=1, le=50),
    context: TenantAuthorizationContext = Depends(_REASSIGN),
) -> dict[str, object]:
    """Return source-verified tenant worker identities for the reassign picker.

    A separate actual CRM reassignment authorization gate is mandatory.
    User profile/display names are deliberately excluded until a governed
    employee-to-principal binding exists; no fabricated workforce roster.
    """
    def read(service: OwnerCommercialWorkspaceService, session: Any):
        database = get_database()
        if database is None:
            raise HTTPException(status_code=503, detail="OWNER_WORK_DATABASE_UNAVAILABLE")
        return service.eligible_reassignment_recipients(
            tenant_id=context.tenant_id, database=database,
            now=datetime.now(timezone.utc), session=session,
            after_principal_id=after, limit=limit,
        )
    return _transaction(read)


@router.post("/work-items/{work_item_id}/reassign")
async def reassign_owner_work_item(
    work_item_id: str,
    body: OwnerWorkReassignRequest,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_REASSIGN),
) -> dict[str, object]:
    """Reassign CRM work through independent IAM and one source transaction.

    Source-owned mutation never accepts the actor or tenant in the body.
    An authorized manager cannot hand off to a person without current
    authenticated-tenant IAM and admitted workforce relationship.
    """
    if (body.expected_updated_at.tzinfo is None
            or body.expected_updated_at.utcoffset() is None):
        raise HTTPException(status_code=422, detail="WORK_TIMESTAMP_MUST_BE_TIMEZONE_AWARE")

    def reassign(service: OwnerCommercialWorkspaceService, session: Any):
        database = get_database()
        if database is None:
            raise HTTPException(status_code=503, detail="OWNER_WORK_DATABASE_UNAVAILABLE")
        item = service.reassign(
            tenant_id=context.tenant_id, work_item_id=work_item_id,
            actor_principal_id=context.identity.identity_id,
            recipient_principal_id=body.recipient_principal_id,
            expected_updated_at=body.expected_updated_at,
            reason=body.reason, idempotency_key=idempotency_key,
            now=datetime.now(timezone.utc), database=database, session=session,
        )
        return item.to_dict()

    return _transaction(reassign)


@router.post("/work-items/{work_item_id}/complete")
async def complete_owner_work_item(
    work_item_id: str,
    body: OwnerWorkCompleteRequest,
    context: TenantAuthorizationContext = Depends(_COMPLETE),
) -> dict[str, object]:
    """Complete one exact tenant work item with server-owned completion time."""
    def complete(service: OwnerCommercialWorkspaceService, session: Any):
        item = service.complete(
            tenant_id=context.tenant_id, work_item_id=work_item_id,
            principal_id=context.identity.identity_id,
            completion_note=body.completion_note,
            now=datetime.now(timezone.utc), session=session,
        )
        return item.to_dict()
    return _transaction(complete)


__all__ = ["router", "OwnerWorkCreateRequest", "OwnerWorkReviseRequest", "OwnerWorkCancelRequest", "OwnerWorkStatusRequest", "read_owner_work_drafts", "transition_owner_work_status", "OwnerWorkCompleteRequest", "OwnerWorkReassignRequest", "read_eligible_crm_work_recipients", "reassign_owner_work_item", "read_owner_work_item", "read_owner_work_item_history", "revise_owner_work_item", "cancel_owner_work_item"]

# ARTIFACT: tools/eos/api/owner_commercial_workspace_router.py
# VERSION: v1.17.3-P0-CRM-ROUTER-SEAL-ALIGNMENT
# AUTHORITY BOUNDARY: Existing CRM read IAM and owner source entitlement.
# TENANT POSTURE: Authorized tenant only; foreign work is indistinguishable from absent.
# FAIL-CLOSED POSTURE: 401/403/404/503 remain distinct without fabricated evidence.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
