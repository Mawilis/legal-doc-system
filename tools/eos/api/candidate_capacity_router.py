"""TITLE: WILSY EOS candidate capacity governance HTTP commands.
VERSION: v1.0.0-CANDIDATE-CAPACITY-GOVERNANCE-ROUTER
AUTHORITY: Independent HR Manager maker / HR Director checker through canonical IAM.
EPITOME: Approve tenant candidate portal seat limits before any candidate principal reservation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/candidate_capacity_router.py
COLLABORATION / OWNERSHIP: WILSY EOS HR lifecycle, IAM and security owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: Exposes maker/checker policy proposal and decision commands.
COMPLIANCE: POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No candidate PII; only tenant limit, reason and authority receipts.
TENANT BOUNDARY: Canonical WILSY company tenant only.
AUTHORITY BOUNDARY: Capacity policy only; no candidate admission, employee headcount or IAM issuance.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from __future__ import annotations
from typing import Any,Literal
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import RequireTenantAuthorization,TenantAuthorizationContext
from tools.eos.kernel.db import get_client,get_database
from tools.eos.saas.domain.headcount_requisition import WILSY_COMPANY_TENANT_ID
from tools.eos.saas.hr.candidate_capacity_registry import CandidateCapacityRegistry,CandidateCapacityError

router=APIRouter(prefix="/hr/candidate-capacity",tags=["Candidate Capacity Governance"])
_MAKER=RequireTenantAuthorization("hr:headcount_requisition:create","hr_headcount_requisition_create",
    platform_employer_permission_id="platform_employer:candidate_capacity:propose",
    platform_employer_operation="platform_employer_candidate_capacity_propose")
_CHECKER=RequireTenantAuthorization("hr:headcount_requisition:decide","hr_headcount_requisition_decide",
    platform_employer_permission_id="platform_employer:candidate_capacity:decide",
    platform_employer_operation="platform_employer_candidate_capacity_decide")

class CapacityProposal(BaseModel):
    model_config=ConfigDict(extra="forbid")
    max_active_candidates:int=Field(ge=1,le=100000,strict=True)
    reason:str=Field(min_length=12,max_length=1000)
    expected_revision:int|None=Field(default=None,ge=1,strict=True)

class CapacityDecision(BaseModel):
    model_config=ConfigDict(extra="forbid")
    expected_revision:int=Field(ge=1,strict=True)
    decision:Literal["APPROVE","REJECT"]
    reason:str=Field(min_length=12,max_length=1000)

def _registry(database:Any)->CandidateCapacityRegistry:
    return CandidateCapacityRegistry(database["hr_candidate_capacity_policies"],
        database["hr_candidate_capacity_reservations"],database["hr_candidate_capacity_events"])

def _run(context:TenantAuthorizationContext,callback:Any)->Any:
    if context.tenant_id!=WILSY_COMPANY_TENANT_ID:
        raise HTTPException(status_code=403,detail="PLATFORM_EMPLOYER_TENANT_REQUIRED")
    client,database=get_client(),get_database()
    if client is None or database is None:
        raise HTTPException(status_code=503,detail="CANDIDATE_CAPACITY_DATABASE_UNAVAILABLE")
    try:
        CandidateCapacityRegistry.ensure_indexes(database["hr_candidate_capacity_policies"],
            database["hr_candidate_capacity_reservations"],database["hr_candidate_capacity_events"])
        with client.start_session() as session:
            return session.with_transaction(lambda tx:callback(_registry(database),tx),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority",j=True),
                read_preference=ReadPreference.PRIMARY)
    except CandidateCapacityError as error:
        raise HTTPException(status_code=409 if "CONFLICT" in error.code or "REVISION" in error.code else 422,detail=error.code) from error
    except HTTPException:raise
    except Exception as error:
        raise HTTPException(status_code=503,detail="CANDIDATE_CAPACITY_SOURCE_UNAVAILABLE") from error

@router.post("/proposals",status_code=201)
def propose_capacity(body:CapacityProposal,context:TenantAuthorizationContext=Depends(_MAKER))->dict[str,Any]:
    return _run(context,lambda registry,tx:registry.propose_limit(
        tenant_id=context.tenant_id,actor_id=context.identity.identity_id,
        max_active_candidates=body.max_active_candidates,reason=body.reason,
        expected_revision=body.expected_revision,session=tx))

@router.post("/decision")
def decide_capacity(body:CapacityDecision,context:TenantAuthorizationContext=Depends(_CHECKER))->dict[str,Any]:
    return _run(context,lambda registry,tx:registry.approve_limit(
        tenant_id=context.tenant_id,actor_id=context.identity.identity_id,
        expected_revision=body.expected_revision,decision=body.decision,
        reason=body.reason,session=tx))

__all__=["router","propose_capacity","decide_capacity"]
# ARTIFACT: tools/eos/api/candidate_capacity_router.py
# VERSION: v1.0.0-CANDIDATE-CAPACITY-GOVERNANCE-ROUTER
# AUTHORITY BOUNDARY: Independent maker/checker capacity policy only.
# TENANT POSTURE: Canonical WILSY tenant fence.
# FAIL-CLOSED POSTURE: No approved policy or current capacity => no reservations.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
