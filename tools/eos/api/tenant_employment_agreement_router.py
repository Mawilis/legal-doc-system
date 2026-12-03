"""Tenant-scoped employment agreement source desk for all authorized HR users.

Unlike the Founder FEI specialization, the canonical hiring case is keyed by
authenticated tenant + offer + candidate + approved requisition. Read only:
no browser-provided tenant or role, no signature or employee admission claim.
"""
from __future__ import annotations

import re
from fastapi import APIRouter, Depends, HTTPException
from tools.eos.api import hiring_lifecycle_router as hiring
from tools.eos.api import headcount_requisition_router as headcount
from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.saas.domain.headcount_requisition import RequisitionStatus
from tools.eos.saas.hr.headcount_requisition_registry import (
    HeadcountRequisitionRegistry, HeadcountRequisitionNotFound,
    COLLECTION as HEADCOUNT, EVENT_COLLECTION as HEADCOUNT_EVENTS,
)
from tools.eos.kernel.db import get_database

router = APIRouter(prefix="/hr/employment-agreements",tags=["Tenant Employment Agreements"])
VERSION = "v1.1.0-TENANT-OFFER-NEXT-ACTION"
_OFFER_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{3,179}$")


def _authorized_scope(offer_context, candidate_context, requisition_context):
    """Independent permissions MUST resolve to one current authenticated scope."""
    contexts=(offer_context,candidate_context,requisition_context)
    tenant=offer_context.tenant_id
    principal=offer_context.identity.identity_id
    if (not isinstance(tenant,str) or not tenant
        or not isinstance(principal,str) or not principal
        or any(c.tenant_id!=tenant or c.identity.identity_id!=principal for c in contexts)):
        raise HTTPException(403,"HR23_AGREEMENT_TENANT_OR_PRINCIPAL_MISMATCH")
    return tenant,principal


def _case_projection(*,tenant,offer,candidate,requisition):
    """Source-owned reference fields only; no profile, salary or document bytes."""
    if (offer.tenant_id!=tenant or candidate.tenant_id!=tenant
        or requisition.tenant_id!=tenant
        or candidate.candidate_id!=offer.candidate_id
        or candidate.requisition_id!=offer.requisition_id
        or requisition.requisition_id!=offer.requisition_id):
        raise HTTPException(409,"HR23_AGREEMENT_SOURCE_SCOPE_MISMATCH")
    if requisition.status is not RequisitionStatus.APPROVED:
        raise HTTPException(409,"HR23_AGREEMENT_APPROVED_REQUISITION_REQUIRED")
    if (not isinstance(requisition.position_title,str)
        or not requisition.position_title.strip()):
        raise HTTPException(409,"HR23_AGREEMENT_APPROVED_ROLE_INVALID")
    terms=getattr(offer,"terms",None)
    if (terms is None
        or getattr(terms,"position_title",None)!=requisition.position_title
        or getattr(terms,"employment_type",None)!=requisition.employment_type
        or getattr(terms,"work_location",None)!=requisition.work_location):
        raise HTTPException(409,"HR23_AGREEMENT_APPROVED_TERMS_SOURCE_MISMATCH")
    return {
        "tenant_id":tenant,
        "offer_id":offer.offer_id,
        "offer_revision":offer.revision,
        "candidate_id":candidate.candidate_id,
        "candidate_revision":candidate.revision,
        "requisition_id":requisition.requisition_id,
        "requisition_revision":requisition.revision,
        "position_title":requisition.position_title,
        "offer_status":offer.status.value,
        "checks":{
            "approved_requisition":"VERIFIED",
            "candidate_offer_binding":"VERIFIED",
            "approved_legal_template":"BLOCKED",
            "committed_budget_and_fte":"BLOCKED",
            "independently_verified_employee_identity":"BLOCKED",
            "unsigned_draft_custody":"BLOCKED",
            "employer_signing_authority":"NOT_CONNECTED",
            "candidate_or_employee_protected_document_delivery":"NOT_CONNECTED",
            "employee_cryptographic_acceptance":"NOT_CONNECTED",
            "signed_document_immutable_custody":"NOT_CONNECTED",
            "separate_employment_admission":"NOT_CONNECTED",
        },
        "document_generation_admitted":False,
        "agreement_executed":False,
        "employee_admitted":False,
        "iam_granted":False,
        "next_action":(
            "SUBMIT_OFFER_FOR_INDEPENDENT_APPROVAL"
            if offer.status.value=="DRAFT" else
            "INDEPENDENTLY_DECIDE_OFFER"
            if offer.status.value=="SUBMITTED" else
            "VERIFY_TENANT_AGREEMENT_POLICY_AND_SIGNING_SOURCES"
            if offer.status.value in ("APPROVED","SENT","ACCEPTED") else
            "RESOLVE_TERMINAL_OFFER_BEFORE_AGREEMENT"
        ),
    }


@router.get("/offers/{offer_id}")
def read_tenant_agreement_case(
    offer_id:str,
    offer_authority:TenantAuthorizationContext=Depends(hiring._OFFER_READ),
    candidate_authority:TenantAuthorizationContext=Depends(hiring._CANDIDATE_READ),
    headcount_authority:TenantAuthorizationContext=Depends(headcount._READ),
):
    """Read live case with independent offer, candidate and headcount IAM."""
    tenant,_=_authorized_scope(offer_authority,candidate_authority,headcount_authority)
    if not _OFFER_ID.fullmatch(offer_id):
        raise HTTPException(422,"HR23_AGREEMENT_OFFER_ID_INVALID")
    db=get_database()
    if db is None:
        raise HTTPException(503,"HR23_AGREEMENT_DATABASE_UNAVAILABLE")
    requisitions=HeadcountRequisitionRegistry(db[HEADCOUNT],db[HEADCOUNT_EVENTS])
    def read(registry,session):
        offer=registry.get_offer(tenant_id=tenant,offer_id=offer_id,session=session)
        candidate=registry.get_candidate(
            tenant_id=tenant,candidate_id=offer.candidate_id,session=session)
        try:
            requisition=requisitions.get(
                tenant_id=tenant,requisition_id=offer.requisition_id,session=session)
        except HeadcountRequisitionNotFound as error:
            raise HTTPException(409,"HR23_AGREEMENT_APPROVED_REQUISITION_REQUIRED") from error
        return _case_projection(
            tenant=tenant,offer=offer,candidate=candidate,requisition=requisition)
    return {
        "schema":"WILSY-HR23-TENANT-AGREEMENT-CASE/V1",
        "case":hiring._transaction(read,read_only=True),
    }

__all__=["VERSION","router"]
