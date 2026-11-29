"""TITLE: WILSY EOS tenant-scoped headcount requisition HTTP commands.
VERSION: v1.5.5-HEADCOUNT-STATUS-SUMMARY
AUTHORITY: Python EOS tenant authorization and headcount registry composition.
EPITOME: Exposes exact-tenant requisition read, creation, submission and independent
         decision routes over the canonical transactional headcount registry.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/headcount_requisition_router.py
COLLABORATION / OWNERSHIP: Mounted once by tools/eos/api/server.py under /api.
CERTIFICATION / UPDATE DATE: 2026-11-15.
CHANGELOG:
  v1.5.5-HEADCOUNT-STATUS-SUMMARY — Adds a separately authorized, exact-tenant full-register status summary; no identities or decision reasoning exposed and no writes.
  v1.5.4-HEADCOUNT-DRAFT-INSTRUCTION-GATE — Reject unresolved bracketed instructional prompts in new headcount approvals/rejections before any transaction; preserve historical immutable evidence.
  v1.5.3-HEADCOUNT-DECISION-EVIDENCE-PROJECTION — Adds the canonical, tenant-authorized terminal decision ID, reason, decision time and compensating basis to the paginated overview so completed approvals remain verifiable after refresh; avoids exposing actor identifiers.
  v1.5.2-FOUNDER-ONLY-OWNER-READ-DECISION — Any canonical Owner use of platform-employer headcount reads or decisions must prove the unique active durable Founder designation inside the source transaction. HR Director and Manager reads are unchanged.
  v1.5.1-DURABLE-FOUNDER-DESIGNATION-GATE — Requires exactly one active institutional Founder designation, bound to the EOS principal and canonical Owner role, in the same majority decision transaction; designation alone never grants IAM.
  v1.5.0-WILSY-FOUNDER-HEADCOUNT-COMPENSATING-REVIEW — Canonical company Owner, already admitted by independently assigned headcount decision IAM, may explicitly acknowledge same-principal headcount review with a reason of at least 20 characters; source owns exact-tenant CAS, replay fingerprint and immutable compensating approval basis. All other tenants retain maker-checker.
  v1.4.1-M03-SOURCE-STATUS-TYPE-NARROWING — Narrows the typed source-owned requisition status before
  serializing the bounded Overview projection; does not change authority.
  v1.4.1-M03-SOURCE-STATUS-TYPE-NARROWING — Adds role-gated exact-tenant paginated Headcount Overview,
  with source-owned status, transactional total and safe field projection.
  v1.4.1-M03-SOURCE-STATUS-TYPE-NARROWING — Adds an internal, read-only, source-owned
  minimal action projection for Unified My Work. It emits no position,
  department, justification, headcount, approver, or requester data and is
  callable only after the aggregate independently admits this route's current
  read and action authority.
  v1.2.1-PLATFORM-EMPLOYER-SCOPE — Corrects the release marker so the header, current changelog and end seal agree exactly; HTTP and transaction behavior are unchanged.
  v1.2.0-PLATFORM-EMPLOYER-SCOPE — Routes the same headcount operations through existing exact-WILSY platform-employer IAM pairs while preserving customer HR entitlement and tenant IAM requirements.
  v1.1.0-HEADCOUNT-DECISION-ID-FIX — Imports the decision identifier generator used by the independent approval route; supplies the required sovereign header, route contracts and end seal.
  v1.0.0-HEADCOUNT-HTTP — Adds authenticated own-tenant headcount requisition reads and maker-checker commands over majority transactions.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Strict request schemas; no raw identity document or candidate PII is accepted here.
TENANT BOUNDARY: Every record lookup and transition uses the authenticated exact tenant from current EOS authorization; employer pairs are selected only for canonical WILSY.
AUTHORITY BOUNDARY: Customer HR requires active exact-tenant HR entitlement, current membership, eligible HR business role, assigned permission and applicable workforce currentness. Canonical WILSY employer commands use separately assigned platform-employer permissions through the same EOS resolver. Creation/submission and decision remain split. Offer acceptance and employee admission remain disabled pending verified candidate identity binding.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, execution, settlement or product entitlement grant.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import re
import uuid
from typing import Any, Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization, TenantAuthorizationContext,
)
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.domain.headcount_requisition import (
    HeadcountApproval, HeadcountRequisition, RequisitionDecision, RequisitionError,
    RequisitionStatus, FOUNDER_DECISION_BASIS, WILSY_COMPANY_TENANT_ID,
)
from tools.eos.saas.hr.headcount_requisition_registry import (
    COLLECTION, EVENT_COLLECTION, HeadcountRequisitionNotFound,
    HeadcountRequisitionRegistry, HeadcountRequisitionRegistryConflict,
    HeadcountRequisitionRegistryError,
)

router = APIRouter(prefix="/hr/headcount-requisitions", tags=["Headcount Requisitions"])

_READ = RequireTenantAuthorization(
    "hr:headcount_requisition:read", "hr_headcount_requisition_read",
    platform_employer_permission_id="platform_employer:headcount_requisition:read",
    platform_employer_operation="platform_employer_headcount_requisition_read",
)
_CREATE = RequireTenantAuthorization(
    "hr:headcount_requisition:create", "hr_headcount_requisition_create",
    platform_employer_permission_id="platform_employer:headcount_requisition:create",
    platform_employer_operation="platform_employer_headcount_requisition_create",
)
_DECIDE = RequireTenantAuthorization(
    "hr:headcount_requisition:decide", "hr_headcount_requisition_decide",
    platform_employer_permission_id="platform_employer:headcount_requisition:decide",
    platform_employer_operation="platform_employer_headcount_requisition_decide",
)


class RequisitionCreateRequest(BaseModel):
    """Bounded own-tenant requisition facts; no employee or IAM data is accepted."""
    model_config = ConfigDict(extra="forbid")
    department_id: str = Field(min_length=1, max_length=180)
    position_title: str = Field(min_length=1, max_length=180)
    employment_type: str = Field(min_length=1, max_length=180)
    work_location: str = Field(min_length=1, max_length=180)
    headcount: int = Field(ge=1, le=50, strict=True)
    business_justification: str = Field(min_length=1, max_length=4000)


class RequisitionSubmitRequest(BaseModel):
    """Expected aggregate revision for the authorized maker submission command."""
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1, strict=True)


class RequisitionDecisionRequest(BaseModel):
    """Independent approve/reject decision and reason for a submitted requisition."""
    model_config = ConfigDict(extra="forbid")
    expected_revision: int = Field(ge=1)
    decision: Literal["APPROVE", "REJECT"]
    reason: str = Field(min_length=1, max_length=2000)
    founder_override_acknowledged: bool = False


def _registry(database: Any) -> HeadcountRequisitionRegistry:
    """Compose the canonical headcount registry with majority concerns."""
    current = database.get_collection(
        COLLECTION,
        write_concern=WriteConcern(w="majority", j=True),
        read_concern=ReadConcern("majority"),
    )
    events = database.get_collection(
        EVENT_COLLECTION,
        write_concern=WriteConcern(w="majority", j=True),
        read_concern=ReadConcern("majority"),
    )
    return HeadcountRequisitionRegistry(current, events)



def _require_canonical_founder_designation(*, principal_id: str, session: Any) -> None:
    """Verify the unique active canonical Founder identity inside the decision transaction.

    The designation is an identity fact, not a permission grant. A separate
    authorized tenant_owner headcount-decision admission has already succeeded.
    """
    database = get_database()
    if database is None:
        raise HTTPException(status_code=503, detail="FOUNDER_DESIGNATION_SOURCE_UNAVAILABLE")
    cursor = database.get_collection("institutional_principal_designations").find(
        {"tenant_id": WILSY_COMPANY_TENANT_ID, "designation": "Founder"},
        {"_id": 0, "principal_id": 1, "state": 1, "business_role": 1,
         "grants_permissions": 1},
        session=session,
    ).limit(2)
    founders = list(cursor)
    if len(founders) != 1 or not (
        founders[0].get("principal_id") == principal_id
        and founders[0].get("state") == "ACTIVE"
        and founders[0].get("business_role") == "tenant_owner"
        and founders[0].get("grants_permissions") is False
    ):
        raise HTTPException(status_code=403, detail="HEADCOUNT_FOUNDER_DESIGNATION_REQUIRED")

def _request_fingerprint(
    *, tenant_id: str, requisition_id: str, actor_principal_id: str,
    action: str, idempotency_key: str, payload: dict[str, object],
) -> str:
    """Fingerprint the exact tenant, actor, action, replay key, and command body."""
    command = {
        "tenant_id": tenant_id,
        "requisition_id": requisition_id,
        "actor_principal_id": actor_principal_id,
        "action": action,
        "idempotency_key": idempotency_key,
        "payload": payload,
    }
    raw = json.dumps(command, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha3_512(raw).hexdigest()


def _transaction(callback):
    """Run one registry operation in the route-owned majority Mongo transaction."""
    client, database = get_client(), get_database()
    if client is None or database is None:
        raise HTTPException(status_code=503, detail="HEADCOUNT_DATABASE_UNAVAILABLE")
    try:
        current = database.get_collection(COLLECTION, write_concern=WriteConcern(w="majority", j=True), read_concern=ReadConcern("majority"))
        events = database.get_collection(EVENT_COLLECTION, write_concern=WriteConcern(w="majority", j=True), read_concern=ReadConcern("majority"))
        HeadcountRequisitionRegistry.ensure_indexes(current, events)
        with client.start_session() as session:
            return session.with_transaction(
                lambda current: callback(_registry(database), current),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HeadcountRequisitionNotFound as error:
        raise HTTPException(status_code=404, detail=error.code) from error
    except HeadcountRequisitionRegistryConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except (HeadcountRequisitionRegistryError, RequisitionError) as error:
        code = getattr(error, "code", str(error))
        raise HTTPException(status_code=422 if isinstance(error, RequisitionError) else 503, detail=code) from error
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=503, detail="HEADCOUNT_TRANSACTION_UNAVAILABLE") from error


def _project_my_work(
    *,
    tenant_id: str,
    principal_id: str,
    may_submit: bool,
    may_decide: bool,
) -> dict[str, object]:
    """Return the source-owned, non-sensitive pending headcount actions.

    Unified My Work calls this internal adapter only after its independent
    dependencies have revalidated this source's read permission and the exact
    submit/decision capabilities for the current identity, membership and
    business capacity. This source function deliberately exposes neither the
    tenant-wide administrative read model nor identities, business rationale,
    position, department, location, headcount or revisions. The command routes
    remain the exclusive authority and repeat every authorization, status,
    maker-checker, revision, evidence and transaction check.

    The underlying registry has a bounded list contract. A full page is treated
    as unavailable rather than silently truncating pending work, so verified
    empty never means an incomplete administrative queue is clear.
    """
    if not isinstance(principal_id, str) or not principal_id.strip():
        raise HTTPException(status_code=503, detail="HEADCOUNT_MY_WORK_SCOPE_INVALID")

    def read(registry: HeadcountRequisitionRegistry, session: Any) -> dict[str, object]:
        values = registry.list_for_tenant(tenant_id=tenant_id, session=session, limit=500)
        if len(values) == 500:
            raise HTTPException(status_code=503, detail="HEADCOUNT_MY_WORK_BOUND_EXCEEDED")
        items: list[dict[str, object]] = []
        for value in values:
            if (
                may_submit
                and value.status is RequisitionStatus.DRAFT
                and value.requested_by_principal_id == principal_id
            ):
                items.append({
                    "work_item_id": f"HEADCOUNT:{value.requisition_id}:SUBMIT",
                    "title": "Submit headcount requisition",
                    "status": "PENDING_ACTION",
                    "priority": "NORMAL",
                    "kind": "HR_HEADCOUNT_SUBMIT",
                })
            elif (
                may_decide
                and value.status is RequisitionStatus.SUBMITTED
                and principal_id not in {
                    value.requested_by_principal_id,
                    value.submitted_by_principal_id,
                }
            ):
                items.append({
                    "work_item_id": f"HEADCOUNT:{value.requisition_id}:DECIDE",
                    "title": "Independently decide headcount requisition",
                    "status": "PENDING_ACTION",
                    "priority": "HIGH",
                    "kind": "HR_HEADCOUNT_DECISION",
                })
        return {"tenant_id": tenant_id, "items": items}

    return _transaction(read)


@router.get("/status-summary")
async def read_headcount_status_summary(
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Exact-tenant full-register counts for authorized Headquarters indicators."""
    def read(registry: HeadcountRequisitionRegistry, session: Any):
        if getattr(context.decision, "business_role", None) == "tenant_owner":
            _require_canonical_founder_designation(
                principal_id=context.identity.identity_id, session=session,
            )
        return registry.count_statuses_for_tenant(
            tenant_id=context.tenant_id, session=session,
        )
    counts = _transaction(read)
    return {
        "schema": "WILSY-HEADCOUNT-STATUS-SUMMARY/V1",
        "source": "EOS_HEADCOUNT_REQUISITIONS",
        "tenant_id": context.tenant_id,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total": counts["total"],
        "draft": counts["DRAFT"],
        "submitted": counts["SUBMITTED"],
        "approved": counts["APPROVED"],
        "rejected": counts["REJECTED"],
    }


@router.get("/overview")
async def read_headcount_overview(
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0, le=100000),
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read exact-tenant, role-bound requisition Overview without PII or writes."""
    def read(registry: HeadcountRequisitionRegistry, session: Any):
        if getattr(context.decision, "business_role", None) == "tenant_owner":
            _require_canonical_founder_designation(
                principal_id=context.identity.identity_id, session=session,
            )
        return registry.list_overview_page(
            tenant_id=context.tenant_id, session=session,
            limit=limit, offset=offset,
        )
    records, total = _transaction(read)
    return {
        "schema": "WILSY-HEADCOUNT-OVERVIEW/V1",
        "tenant_id": context.tenant_id,
        "source": "EOS_HEADCOUNT_REQUISITIONS",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total": total,
        "limit": limit,
        "offset": offset,
        "hasMore": offset + len(records) < total,
        "items": [{
            "current_principal_is_maker": context.identity.identity_id in {
                value.requested_by_principal_id, value.submitted_by_principal_id,
            },
            "requisition_id": value.requisition_id,
            "position_title": value.position_title,
            "department_id": value.department_id,
            "work_location": value.work_location,
            "headcount": value.headcount,
            "status": value.status.value if isinstance(value.status, RequisitionStatus) else str(value.status),
            "revision": value.revision,
            # Source-owned terminal evidence only, not a client-inferred status.
            # Decision actor and maker identity remain private in the overview;
            # the exact decision remains auditable in the canonical event log.
            "decision_evidence": ({
                "decision_id": value.approval.decision_id,
                "decision": value.approval.decision.value,
                "reason": value.approval.reason,
                "decided_at": value.approval.decided_at.isoformat(),
                "decision_basis": value.approval.decision_basis,
            } if value.approval is not None else None),
        } for value in records],
    }


@router.get("")
async def list_headcount_requisitions(
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read only requisitions owned by the authenticated exact tenant."""
    def read(registry: HeadcountRequisitionRegistry, session: Any):
        if getattr(context.decision, "business_role", None) == "tenant_owner":
            _require_canonical_founder_designation(
                principal_id=context.identity.identity_id, session=session,
            )
        return registry.list_for_tenant(tenant_id=context.tenant_id, session=session)
    values = _transaction(read)
    return {
        "schema": "WILSY-HEADCOUNT-REQUISITIONS/V1",
        "tenant_id": context.tenant_id,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "items": [value.to_dict() for value in values],
    }


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_headcount_requisition(
    body: RequisitionCreateRequest,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_CREATE),
) -> dict[str, object]:
    """Create or replay one own-tenant requisition through HR or employer IAM."""
    now = datetime.now(timezone.utc)
    stable_id = hashlib.sha3_256(
        f"{context.tenant_id}:{idempotency_key}".encode("utf-8")
    ).hexdigest()[:24].upper()
    requisition = HeadcountRequisition(
        tenant_id=context.tenant_id,
        requisition_id=f"REQ-{stable_id}",
        department_id=body.department_id,
        position_title=body.position_title,
        employment_type=body.employment_type,
        work_location=body.work_location,
        headcount=body.headcount,
        business_justification=body.business_justification,
        requested_by_principal_id=context.identity.identity_id,
    )
    value = _transaction(lambda registry, session: registry.create_or_replay(
        requisition, idempotency_key=idempotency_key,
        actor_principal_id=context.identity.identity_id,
        occurred_at=now, session=session,
    ))
    return value.to_dict()


@router.post("/{requisition_id}/submit")
async def submit_headcount_requisition(
    requisition_id: str,
    body: RequisitionSubmitRequest,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_CREATE),
) -> dict[str, object]:
    """Submit a revision-checked requisition as its authorized maker."""
    now = datetime.now(timezone.utc)
    request_fingerprint = _request_fingerprint(
        tenant_id=context.tenant_id, requisition_id=requisition_id,
        actor_principal_id=context.identity.identity_id, action="SUBMITTED",
        idempotency_key=idempotency_key, payload=body.model_dump(),
    )
    def submit(registry: HeadcountRequisitionRegistry, session: Any):
        replay = registry.replay_transition(
            tenant_id=context.tenant_id, idempotency_key=idempotency_key,
            request_fingerprint=request_fingerprint, session=session,
        )
        if replay is not None:
            return replay
        current = registry.get(
            tenant_id=context.tenant_id, requisition_id=requisition_id, session=session,
        )
        updated = current.submit(
            actor_principal_id=context.identity.identity_id,
            submitted_at=now, expected_revision=body.expected_revision,
        )
        return registry.transition(
            tenant_id=context.tenant_id, requisition_id=requisition_id,
            expected_revision=body.expected_revision, updated=updated,
            action="SUBMITTED", actor_principal_id=context.identity.identity_id,
            idempotency_key=idempotency_key, request_fingerprint=request_fingerprint,
            occurred_at=now, session=session,
        )
    return _transaction(submit).to_dict()


@router.post("/{requisition_id}/decision")
async def decide_headcount_requisition(
    requisition_id: str,
    body: RequisitionDecisionRequest,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_DECIDE),
) -> dict[str, object]:
    """Record an independent decision or audited canonical Owner compensating review."""
    now = datetime.now(timezone.utc)
    role = getattr(context.decision, "business_role", None)
    # Existing _DECIDE dependency must independently admit assigned decision IAM.
    # No browser-provided role, tenant alias or designation is trusted here.
    founder_eligible = (
        context.tenant_id == WILSY_COMPANY_TENANT_ID
        and role == "tenant_owner"
    )
    if body.founder_override_acknowledged and not founder_eligible:
        raise HTTPException(status_code=403, detail="HEADCOUNT_FOUNDER_DECISION_NOT_AUTHORIZED")
    if body.founder_override_acknowledged and len(body.reason.strip()) < 20:
        raise HTTPException(status_code=422, detail="HEADCOUNT_FOUNDER_DECISION_REASON_REQUIRED")
    if re.search(r"\[[^\]\r\n]{8,300}\]", body.reason):
        raise HTTPException(status_code=422, detail="HEADCOUNT_DECISION_DRAFT_INSTRUCTIONS_UNRESOLVED")
    request_fingerprint = _request_fingerprint(
        tenant_id=context.tenant_id, requisition_id=requisition_id,
        actor_principal_id=context.identity.identity_id, action=body.decision,
        idempotency_key=idempotency_key,
        payload=body.model_dump(exclude={"founder_override_acknowledged"})
        if not body.founder_override_acknowledged else body.model_dump(),
    )
    def decide(registry: HeadcountRequisitionRegistry, session: Any):
        replay = registry.replay_transition(
            tenant_id=context.tenant_id, idempotency_key=idempotency_key,
            request_fingerprint=request_fingerprint, session=session,
        )
        if replay is not None:
            return replay
        current = registry.get(
            tenant_id=context.tenant_id, requisition_id=requisition_id, session=session,
        )
        creator_is_reviewer = context.identity.identity_id in {
            current.requested_by_principal_id, current.submitted_by_principal_id,
        }
        if creator_is_reviewer and not body.founder_override_acknowledged:
            raise HTTPException(status_code=422, detail="REQUISITION_MAKER_CHECKER_VIOLATION")
        if body.founder_override_acknowledged and not creator_is_reviewer:
            raise HTTPException(status_code=422, detail="HEADCOUNT_FOUNDER_ACK_NOT_APPLICABLE")
        if role == "tenant_owner":
            _require_canonical_founder_designation(
                principal_id=context.identity.identity_id, session=session,
            )
        approval = HeadcountApproval(
            decision_id=f"HCA-{uuid.uuid4().hex.upper()}",
            actor_principal_id=context.identity.identity_id,
            decision=RequisitionDecision(body.decision),
            reason=body.reason,
            decided_at=now,
            decision_basis=FOUNDER_DECISION_BASIS if creator_is_reviewer else None,
        )
        updated = current.decide(approval, expected_revision=body.expected_revision)
        return registry.transition(
            tenant_id=context.tenant_id, requisition_id=requisition_id,
            expected_revision=body.expected_revision, updated=updated,
            action=body.decision, actor_principal_id=context.identity.identity_id,
            idempotency_key=idempotency_key, request_fingerprint=request_fingerprint,
            occurred_at=now, session=session,
        )
    return _transaction(decide).to_dict()


__all__ = [
    "router", "RequisitionCreateRequest", "RequisitionSubmitRequest",
    "RequisitionDecisionRequest",
]


# ARTIFACT: headcount_requisition_router.py
# VERSION: v1.5.5-HEADCOUNT-STATUS-SUMMARY
# AUTHORITY BOUNDARY: Existing exact-tenant EOS IAM; separately assigned platform-employer permissions apply only to canonical WILSY. Customer HR still requires active HR entitlement. No offer acceptance, employee admission, IAM provisioning, payroll, payment, execution, settlement, or entitlement grant.
# TENANT POSTURE: Authenticated exact tenant scope on every read, command, replay, and aggregate lookup; platform-employer pair selection is exact-WILSY only.
# FAIL-CLOSED POSTURE: Missing authority, entitlement, stale revision, duplicate replay, transaction failure, or invalid request never reports success.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
