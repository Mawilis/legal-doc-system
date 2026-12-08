"""TITLE: WILSY EOS role-specific interview plan HTTP authority.
VERSION: v1.4.1-NONBLOCKING-SYNC-MONGO-ROUTES
AUTHORITY: WILSY OS Core Governance.
EPITOME: Prepare, submit and independently approve job-specific interview
    questions, behavioural anchors, weights and their immutable source version.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/interview_assessment_plan_router.py
COLLABORATION / OWNERSHIP: Mounted beneath /hr/hiring; canonical headcount,
    IAM and interview assessment plan registries.
CERTIFICATION / UPDATE DATE: 2026-12-07.
CHANGELOG: v1.4.1-NONBLOCKING-SYNC-MONGO-ROUTES dispatches blocking synchronous PyMongo transactions on FastAPI worker threads, preventing event-loop stalls across Founder and ordinary interview plan operations without altering IAM, source readback or CAS.
HISTORICAL CHANGELOG: v1.4.0-FOUNDER-EXECUTIVE-REVIEW-ADMISSION reuses verified Founder executive governance IAM for the canonically scoped compensating interview decision, retaining independent HR approval rules for ordinary tenants.\nHISTORICAL CHANGELOG: v1.3.0-FOUNDER-INTERVIEW-COMPENSATING-REVIEW adds explicitly acknowledged Founder interview compensating review admitted only by assigned checker IAM, current canonical Owner identity, durable Founder designation and majority-transaction source readback.\nHISTORICAL CHANGELOG: v1.2.0-HR-DIRECTOR-PENDING-INTERVIEW-DECISIONS exposes independently checker-authorized bounded submitted role standards tasks, verifies each current approved requisition and signals same-principal conflict without deciding.\nHISTORICAL CHANGELOG: v1.1.0-HR20-AUTO-APPROVED-ROLE-BASIS derives the source-owned approved requisition revision/fingerprint as interview evidence without manual job-analysis IDs; no separate job-analysis approval is inferred.
HISTORICAL CHANGELOG: v1.0.1-HR19-SEPARATE-MAKER-CHECKER-ROUTES — Splits submit and approve/reject into independently authenticated HTTP routes, preventing a forced intersection of maker/checker permissions.\nHISTORICAL CHANGELOG: v1.0.0-HR19-ROLE-ASSESSMENT-PLAN-HTTP — Exposes authenticated
    exact-tenant requisition plan creation, submission, independent HR Director
    approval/rejection and source readback without inventing role standards.
COMPLIANCE: AGENTS.md; POPIA; Employment Equity Act.
SECURITY / PRIVACY POSTURE: No candidate PII or raw interview responses.
TENANT BOUNDARY: Exact authenticated tenant and current approved requisition.
AUTHORITY BOUNDARY: Maker uses candidate-transition permission; independent
    checker requires interview-selection decision authority and cannot approve
    self-authored rubric. A plan never makes a candidate assessment/decision.
FINANCIAL AUTHORITY BOUNDARY: No funding or employment commitment.
TRANSACTION BOUNDARY: Majority-journaled snapshot with explicit session.
"""
from __future__ import annotations

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization, TenantAuthorizationContext,
)
from tools.eos.kernel.db import get_client, get_database
from tools.eos.api.headcount_requisition_router import _require_canonical_founder_designation
from tools.eos.saas.domain.headcount_requisition import WILSY_COMPANY_TENANT_ID
from tools.eos.saas.domain.headcount_requisition import RequisitionStatus
from tools.eos.saas.hr.headcount_requisition_registry import (
    COLLECTION as REQUISITIONS, EVENT_COLLECTION as REQUISITION_EVENTS,
    HeadcountRequisitionRegistry, HeadcountRequisitionNotFound,
    HeadcountRequisitionRegistryError,
)
from tools.eos.saas.hr.interview_assessment_plan_registry import (
    COLLECTION as PLANS, EVENT_COLLECTION as EVENTS,
    InterviewAssessmentPlanRegistry, InterviewPlanError,
    InterviewPlanConflict, InterviewPlanNotFound,
)

VERSION = "v1.4.1-NONBLOCKING-SYNC-MONGO-ROUTES"
router = APIRouter(tags=["Hiring Assessment Plans"])

_READ = RequireTenantAuthorization(
    "hr:hiring_candidate:read", "hr_hiring_candidate_read",
    platform_employer_permission_id="platform_employer:hiring_candidate:read",
    platform_employer_operation="platform_employer_hiring_candidate_read",
)
_MAKER = RequireTenantAuthorization(
    "hr:hiring_candidate:transition", "hr_hiring_candidate_transition",
    platform_employer_permission_id="platform_employer:hiring_candidate:transition",
    platform_employer_operation="platform_employer_hiring_candidate_transition",
)
_CHECKER = RequireTenantAuthorization(
    "hr:interview_selection:decide", "hr_interview_selection_decide",
    platform_employer_permission_id="platform_employer:interview_selection:decide",
    platform_employer_operation="platform_employer_interview_selection_decide",
)

# Solo-Founder exceptional review uses EXISTING separately admitted, actively
# assigned canonical WILSY headcount-governance decision authority. This is NOT
# an ordinary interview-selection grant and never relaxes the HR Director
# checker permission. The unique active Founder identity is reverified inside
# every underlying Mongo source transaction before even reading a plan.
_FOUNDER_EXECUTIVE = RequireTenantAuthorization(
    "hr:headcount_requisition:decide", "hr_headcount_requisition_decide",
    platform_employer_permission_id="platform_employer:headcount_requisition:decide",
    platform_employer_operation="platform_employer_headcount_requisition_decide",
)


def _require_founder_executive_context(context: TenantAuthorizationContext) -> None:
    if (context.tenant_id != WILSY_COMPANY_TENANT_ID
        or getattr(context.decision, "business_role", None) != "tenant_owner"):
        raise HTTPException(status_code=403, detail="INTERVIEW_PLAN_FOUNDER_DECISION_NOT_AUTHORIZED")



class Strict(BaseModel):
    """Allow only declared assessment-plan data; no supplied principal or tenant."""

    model_config = ConfigDict(extra="forbid")


class Criterion(Strict):
    """One required role-related job competency and behaviour scale."""

    code: Literal[
        "role_competence", "problem_solving", "communication", "professional_conduct",
    ]
    question: str = Field(min_length=20, max_length=600)
    anchors: dict[str, str]
    weight_basis_points: int = Field(strict=True, ge=100, le=9700)


class PlanProposal(Strict):
    """Job-analysis-backed plan proposal, not a hiring decision."""

    plan_version: int = Field(strict=True, ge=1)
    job_analysis_reference: str | None = Field(default=None, min_length=10, max_length=250)
    criteria: list[Criterion] = Field(min_length=4, max_length=4)


class FounderPlanDecision(Strict):
    """Explicit compensating Founder review, never an ordinary checker decision."""

    expected_revision: int = Field(strict=True, ge=1)
    action: Literal["APPROVE", "REJECT"]
    reason_code: str = Field(min_length=20, max_length=120)
    founder_override_acknowledged: Literal[True]


class PlanAction(Strict):
    """Revision-checked, explicitly reasoned proposal/decision."""

    expected_revision: int = Field(strict=True, ge=1)
    action: Literal["SUBMIT", "APPROVE", "REJECT"]
    reason_code: str = Field(min_length=4, max_length=120)


def _transaction(command, *, mutate: bool):
    """Run plan command against current approved requisition and source."""
    client, db = get_client(), get_database()
    if client is None or db is None:
        raise HTTPException(status_code=503, detail="INTERVIEW_PLAN_DATABASE_UNAVAILABLE")
    settings = {
        "write_concern": WriteConcern(w="majority", j=True),
        "read_concern": ReadConcern("majority"),
    }
    plans = InterviewAssessmentPlanRegistry(
        db.get_collection(PLANS, **settings), db.get_collection(EVENTS, **settings),
    )
    requisitions = HeadcountRequisitionRegistry(
        db.get_collection(REQUISITIONS, **settings),
        db.get_collection(REQUISITION_EVENTS, **settings),
    )
    try:
        if mutate:
            InterviewAssessmentPlanRegistry.ensure_indexes(db[PLANS], db[EVENTS])
        with client.start_session() as session:
            return session.with_transaction(
                lambda tx: command(plans, requisitions, tx),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except (InterviewPlanNotFound, HeadcountRequisitionNotFound) as error:
        raise HTTPException(status_code=404, detail="INTERVIEW_PLAN_SOURCE_NOT_FOUND") from error
    except InterviewPlanConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except InterviewPlanError as error:
        status = 422 if error.code.endswith((
            "_INVALID","_REQUIRED","_INCOMPLETE","_DUPLICATE",
            "_DISTINCT","_PERCENT",
        )) else 503
        raise HTTPException(status_code=status, detail=error.code) from error
    except HeadcountRequisitionRegistryError as error:
        raise HTTPException(status_code=503, detail="INTERVIEW_PLAN_REQUISITION_UNAVAILABLE") from error
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=503, detail="INTERVIEW_PLAN_TRANSACTION_UNAVAILABLE") from error


def _approved(requisitions, *, tenant: str, requisition_id: str, tx):
    """Verify the same source-owned approved requisition before every decision."""
    record = requisitions.get(
        tenant_id=tenant, requisition_id=requisition_id, session=tx,
    )
    if record.status is not RequisitionStatus.APPROVED:
        raise HTTPException(status_code=409, detail="INTERVIEW_PLAN_APPROVED_REQUISITION_REQUIRED")
    return record


def _approved_role_basis(record) -> str:
    """Source-owned approved requisition snapshot, NOT independent job analysis."""
    return (
        f"approved-requisition://{record.requisition_id}/revision/"
        f"{record.revision}/fingerprint/{record.fingerprint}"
    )


@router.get("/requisitions/{requisition_id}/interview-plan-basis")
def read_interview_plan_basis(
    requisition_id: str,
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read an actual approved source-basis without inventing job analysis."""

    def query(plans, requisitions, tx):
        record = _approved(requisitions, tenant=context.tenant_id, requisition_id=requisition_id, tx=tx)
        return {
            "requisition_id": record.requisition_id,
            "revision": record.revision,
            "source_kind": "APPROVED_REQUISITION",
            "source_reference": _approved_role_basis(record),
            "independent_job_analysis_verified": False,
        }

    return _transaction(query, mutate=False)


@router.post("/requisitions/{requisition_id}/interview-plans", status_code=201)
def prepare_interview_plan(
    requisition_id: str, body: PlanProposal,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=160)],
    context: TenantAuthorizationContext = Depends(_MAKER),
) -> dict[str, object]:
    """Prepare a source-frozen role-specific rubric; no approval inferred."""

    def command(plans, requisitions, tx):
        approved = _approved(requisitions, tenant=context.tenant_id, requisition_id=requisition_id, tx=tx)
        source_reference = _approved_role_basis(approved)
        if body.job_analysis_reference is not None and body.job_analysis_reference != source_reference:
            raise HTTPException(status_code=409, detail="INTERVIEW_PLAN_UNVERIFIED_JOB_ANALYSIS_REFERENCE")
        return plans.create(
            tenant_id=context.tenant_id, requisition_id=requisition_id,
            plan_version=body.plan_version, job_analysis_reference=source_reference,
            criteria=[criterion.model_dump() for criterion in body.criteria],
            actor_principal_id=context.identity.identity_id,
            idempotency_key=idempotency_key, session=tx,
        )

    return _transaction(command, mutate=True)


@router.get("/interview-plans/pending-decisions")
def list_pending_interview_plan_decisions(
    limit: int = Query(default=12,ge=1,le=20),
    context: TenantAuthorizationContext = Depends(_CHECKER),
) -> dict[str,object]:
    """Read Director's exact-tenant submitted plan queue in one source query.

    The output is a bounded, source-checked task list, not permission to
    approve. Same-principal submissions are marked nonactionable; the
    original independent checker command retains final EOS authority.
    """
    def query(plans,requisitions,tx):
        page=plans.list_submitted(
            tenant_id=context.tenant_id,limit=limit,session=tx)
        tasks=[]
        for plan in page["items"]:
            try:
                role=requisitions.get(
                    tenant_id=context.tenant_id,
                    requisition_id=plan["requisition_id"],session=tx)
            except HeadcountRequisitionNotFound:
                # Do not manufacture a current role for a withdrawn source.
                continue
            if role.status is not RequisitionStatus.APPROVED:
                continue
            tasks.append({
                "plan_id":plan["plan_id"],
                "requisition_id":plan["requisition_id"],
                "position_title":role.position_title,
                "revision":plan["revision"],
                "status":plan["status"],
                "submitted_at":plan["updated_at"],
                "can_request_decision":(
                    plan["created_by_principal_id"]!=context.identity.identity_id),
            })
        return {"items":tasks,"limit":limit,"has_more":page["has_more"],
                "scope":"CURRENT_APPROVED_REQUISITIONS"}
    return _transaction(query,mutate=False)


@router.get("/requisitions/{requisition_id}/interview-plans")
def list_interview_plans(
    requisition_id: str, limit: int = Query(default=25, ge=1, le=100),
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read only exact-tenant, approved-requisition plans with explicit status."""

    def query(plans, requisitions, tx):
        _approved(requisitions, tenant=context.tenant_id, requisition_id=requisition_id, tx=tx)
        rows = plans.list_requisition(
            tenant_id=context.tenant_id, requisition_id=requisition_id,
            limit=limit, session=tx,
        )
        return {"items":rows, "limit":limit}

    return _transaction(query, mutate=False)


@router.get("/requisitions/{requisition_id}/interview-plans/{plan_id}")
def read_interview_plan(
    requisition_id: str, plan_id: str,
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read exact source-approved job rubric and independent decision history."""

    def query(plans, requisitions, tx):
        _approved(requisitions, tenant=context.tenant_id, requisition_id=requisition_id, tx=tx)
        record = plans.get(tenant_id=context.tenant_id, plan_id=plan_id, session=tx)
        if record["requisition_id"] != requisition_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_PLAN_SOURCE_NOT_FOUND")
        return record

    return _transaction(query, mutate=False)


@router.post("/requisitions/{requisition_id}/interview-plans/{plan_id}/submit")
def submit_interview_plan(
    requisition_id: str, plan_id: str, body: PlanAction,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=160)],
    context: TenantAuthorizationContext = Depends(_MAKER),
) -> dict[str, object]:
    """Allow original HR maker to submit without invoking checker IAM."""
    if body.action != "SUBMIT":
        raise HTTPException(status_code=422, detail="INTERVIEW_PLAN_SUBMIT_ONLY")

    def command(plans, requisitions, tx):
        _approved(requisitions, tenant=context.tenant_id, requisition_id=requisition_id, tx=tx)
        record = plans.get(tenant_id=context.tenant_id, plan_id=plan_id, session=tx)
        if record["requisition_id"] != requisition_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_PLAN_SOURCE_NOT_FOUND")
        return plans.transition(
            tenant_id=context.tenant_id, plan_id=plan_id,
            expected_revision=body.expected_revision, action="SUBMIT",
            actor_principal_id=context.identity.identity_id,
            reason_code=body.reason_code, idempotency_key=idempotency_key,
            session=tx,
        )

    return _transaction(command, mutate=True)


@router.post("/requisitions/{requisition_id}/interview-plans/{plan_id}/decision")
def decide_interview_plan(
    requisition_id: str, plan_id: str, body: PlanAction,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=160)],
    context: TenantAuthorizationContext = Depends(_CHECKER),
) -> dict[str, object]:
    """Allow independently authorized HR Director to approve/reject only."""
    if body.action not in ("APPROVE", "REJECT"):
        raise HTTPException(status_code=422, detail="INTERVIEW_PLAN_DECISION_ONLY")

    def command(plans, requisitions, tx):
        _approved(requisitions, tenant=context.tenant_id, requisition_id=requisition_id, tx=tx)
        record = plans.get(tenant_id=context.tenant_id, plan_id=plan_id, session=tx)
        if record["requisition_id"] != requisition_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_PLAN_SOURCE_NOT_FOUND")
        return plans.transition(
            tenant_id=context.tenant_id, plan_id=plan_id,
            expected_revision=body.expected_revision, action=body.action,
            actor_principal_id=context.identity.identity_id,
            reason_code=body.reason_code, idempotency_key=idempotency_key,
            session=tx,
        )

    return _transaction(command, mutate=True)



@router.get("/founder-interview-plans/pending-decisions")
def list_founder_interview_plan_decisions(
    limit: int = Query(default=12, ge=1, le=20),
    context: TenantAuthorizationContext = Depends(_FOUNDER_EXECUTIVE),
) -> dict[str, object]:
    """Source-verified WILSY Founder-only pending plans, not Director queue."""
    _require_founder_executive_context(context)

    def query(plans, requisitions, tx):
        _require_canonical_founder_designation(
            principal_id=context.identity.identity_id, session=tx,
        )
        page = plans.list_submitted(
            tenant_id=context.tenant_id, limit=limit, session=tx,
        )
        tasks = []
        for plan in page["items"]:
            try:
                role = requisitions.get(
                    tenant_id=context.tenant_id,
                    requisition_id=plan["requisition_id"], session=tx,
                )
            except HeadcountRequisitionNotFound:
                continue
            if role.status is not RequisitionStatus.APPROVED:
                continue
            # A compensating review applies only to the same original maker.
            # Other plans retain normal independent HR Director decision law.
            tasks.append({
                "plan_id": plan["plan_id"],
                "requisition_id": plan["requisition_id"],
                "position_title": role.position_title,
                "revision": plan["revision"],
                "status": plan["status"],
                "submitted_at": plan["updated_at"],
                "can_request_decision": (
                    plan["created_by_principal_id"] != context.identity.identity_id
                ),
            })
        return {"items": tasks, "limit": limit, "has_more": page["has_more"],
                "scope": "CURRENT_APPROVED_REQUISITIONS"}

    return _transaction(query, mutate=False)


@router.get("/founder-requisitions/{requisition_id}/interview-plans/{plan_id}")
def read_founder_interview_plan(
    requisition_id: str, plan_id: str,
    context: TenantAuthorizationContext = Depends(_FOUNDER_EXECUTIVE),
) -> dict[str, object]:
    """Confidential exact-case pre/post readback under Founder governance."""
    _require_founder_executive_context(context)

    def query(plans, requisitions, tx):
        _require_canonical_founder_designation(
            principal_id=context.identity.identity_id, session=tx,
        )
        _approved(requisitions, tenant=context.tenant_id,
                  requisition_id=requisition_id, tx=tx)
        plan = plans.get(
            tenant_id=context.tenant_id, plan_id=plan_id, session=tx,
        )
        if plan["requisition_id"] != requisition_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_PLAN_SOURCE_NOT_FOUND")
        # Exception readback cannot create or confer unrelated candidate access.
        return plan

    return _transaction(query, mutate=False)


@router.post("/requisitions/{requisition_id}/interview-plans/{plan_id}/founder-decision")
def founder_decide_interview_plan(
    requisition_id: str, plan_id: str, body: FounderPlanDecision,
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=160)],
    context: TenantAuthorizationContext = Depends(_FOUNDER_EXECUTIVE),
) -> dict[str, object]:
    """Admit only the canonical WILSY Founder to a disclosed compensating review.

    Existing separately assigned Founder executive headcount decision IAM is
    verified before source access. The canonical designation is independently
    verified in the same transaction. Ordinary HR Director decisions retain the
    distinct-principal rule; no customer Owner gains this path.
    """
    _require_founder_executive_context(context)

    def command(plans, requisitions, tx):
        _require_canonical_founder_designation(
            principal_id=context.identity.identity_id, session=tx,
        )
        _approved(requisitions, tenant=context.tenant_id, requisition_id=requisition_id, tx=tx)
        record = plans.get(tenant_id=context.tenant_id, plan_id=plan_id, session=tx)
        if record["requisition_id"] != requisition_id:
            raise HTTPException(status_code=404, detail="INTERVIEW_PLAN_SOURCE_NOT_FOUND")
        if record["created_by_principal_id"] != context.identity.identity_id:
            raise HTTPException(status_code=409, detail="INTERVIEW_PLAN_FOUNDER_EXCEPTION_NOT_APPLICABLE")
        return plans.transition(
            tenant_id=context.tenant_id, plan_id=plan_id,
            expected_revision=body.expected_revision, action=body.action,
            actor_principal_id=context.identity.identity_id,
            reason_code=body.reason_code, idempotency_key=idempotency_key,
            session=tx, founder_compensating_review=True,
        )

    return _transaction(command, mutate=True)


# ARTIFACT: tools/eos/api/interview_assessment_plan_router.py
# VERSION: v1.4.1-NONBLOCKING-SYNC-MONGO-ROUTES
# AUTHORITY BOUNDARY: Maker and checker distinct authenticated capabilities.
# TENANT POSTURE: Exact authenticated source, approved requisition check.
# FAIL-CLOSED POSTURE: No free approval, no mocked questions or weight policy.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
