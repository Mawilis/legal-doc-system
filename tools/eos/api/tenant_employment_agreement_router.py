"""TITLE: WILSY OS Tenant-Scoped Employment Agreement Preparation API
VERSION: v1.5.0-AUDIT-VERIFIED-WORK-RETIREMENT
AUTHORITY: EOS independently authenticated customer HR and platform employer IAM.
EPITOME: Read an approved requisition, candidate and offer under exact tenant and
allow authorized makers to record an audited, idempotent agreement preparation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/tenant_employment_agreement_router.py
COLLABORATION / OWNERSHIP: Hiring Lifecycle registry, Headcount registry,
People Offers workspace, tenant Legal/Finance/identity sources and HR23 tests.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.5.0-AUDIT-VERIFIED-WORK-RETIREMENT requires an independently checked immutable preparation event and current full source fingerprint before removing tenant work from My Work.
HISTORICAL CHANGELOG: v1.4.0-WORKFORCE-WORK-EMISSION adds exact-principal, source-backed
agreement preparation task emission for My Work, suppressing tasks after
persisted preparation and respecting active Finance/candidate/offer truth.
HISTORICAL CHANGELOG: v1.3.1-READBACK-FINANCE-CURRENTNESS restored the
explicit database argument to audited preparation readback.
HISTORICAL CHANGELOG: v1.3.0-AUTHORITATIVE-TENANT-FINANCE-CURRENTNESS requires a
current HR18 Finance reservation, independently approved delegation, allocation,
and unrevoked compensation policy before tenant agreement preparation.
COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA for consuming client.
SECURITY / PRIVACY POSTURE: Return source reference metadata without salary,
candidate profile, contract bytes, signing credentials or identity documents.
TENANT BOUNDARY: Resolve exact tenant and actor exclusively from three independently
authorized session contexts; never accept browser-provided tenant identity.
AUTHORITY BOUNDARY: Preparation is not independent approval, contract issuance,
employee acceptance, execution, employment admission or an IAM grant.
FINANCIAL AUTHORITY BOUNDARY: Read-only financial references; Kennel EOS alone
controls financial execution.
"""
from __future__ import annotations

import re
import json
from datetime import datetime,timezone
from hashlib import sha3_512
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, Header
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import DuplicateKeyError
from tools.eos.api import hiring_lifecycle_router as hiring
from tools.eos.api import headcount_requisition_router as headcount
from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.saas.domain.headcount_requisition import RequisitionStatus
from tools.eos.saas.hr.headcount_requisition_registry import (
    HeadcountRequisitionRegistry, HeadcountRequisitionNotFound,
    COLLECTION as HEADCOUNT, EVENT_COLLECTION as HEADCOUNT_EVENTS,
)
from tools.eos.kernel.db import get_database
from tools.eos.saas.hr.offer_finance_commitments import (
    OfferFinanceCommitmentRegistry, OfferFundingConflict, OfferFundingError,
)

router = APIRouter(prefix="/hr/employment-agreements",tags=["Tenant Employment Agreements"])
VERSION = "v1.5.0-AUDIT-VERIFIED-WORK-RETIREMENT"
_OFFER_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{3,179}$")

PREPARATIONS="hr23_tenant_agreement_preparations"
PREPARATION_EVENTS="hr23_tenant_agreement_preparation_events"
_IDEMPOTENCY=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{15,159}$")


class AgreementPreparationRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    expected_offer_revision:int=Field(strict=True,ge=1)
    expected_candidate_revision:int=Field(strict=True,ge=1)
    expected_requisition_revision:int=Field(strict=True,ge=1)


def _digest(data):
    return sha3_512(json.dumps(data,sort_keys=True,separators=(",",":"),
                               default=str).encode()).hexdigest()


def _finance_current(tenant,offer,db,session):
    """Read approved, non-revoked Finance reservation without granting money authority."""
    if offer.status.value!="APPROVED":
        return None
    try:
        return OfferFinanceCommitmentRegistry(db).require_active(
            tenant_id=tenant,offer=offer,session=session,
            occurred_at=datetime.now(timezone.utc),
        )
    except OfferFundingConflict:
        return None
    except OfferFundingError as error:
        raise HTTPException(503,"HR23_AGREEMENT_FINANCE_SOURCE_UNAVAILABLE") from error


def _preparation_sources(tenant,offer_id,registry,session,requisitions,db):
    offer=registry.get_offer(tenant_id=tenant,offer_id=offer_id,session=session)
    candidate=registry.get_candidate(
        tenant_id=tenant,candidate_id=offer.candidate_id,session=session)
    try:
        requisition=requisitions.get(
            tenant_id=tenant,requisition_id=offer.requisition_id,session=session)
    except HeadcountRequisitionNotFound as error:
        raise HTTPException(409,"HR23_AGREEMENT_APPROVED_REQUISITION_REQUIRED") from error
    finance=_finance_current(tenant,offer,db,session)
    projection=_case_projection(tenant=tenant,offer=offer,candidate=candidate,
                                 requisition=requisition,funding=finance is not None)
    fingerprint=_digest({
        "offer":offer.to_dict(),"candidate":candidate.to_dict(),
        "requisition":requisition.to_dict(),
        "finance":finance,
    })
    return offer,candidate,requisition,projection,fingerprint


def _preparations(db):
    rows=db.get_collection(PREPARATIONS)
    events=db.get_collection(PREPARATION_EVENTS)
    rows.create_index([("tenant_id",1),("offer_id",1)],unique=True)
    events.create_index([("tenant_id",1),("preparation_id",1),("revision",1)],unique=True)
    return rows,events


def _preparation_public(row):
    return {
        "preparation_id":row["preparation_id"],
        "offer_id":row["offer_id"],
        "offer_revision":row["offer_revision"],
        "candidate_id":row["candidate_id"],
        "candidate_revision":row["candidate_revision"],
        "requisition_id":row["requisition_id"],
        "requisition_revision":row["requisition_revision"],
        "status":row["status"],
        "document_generated":False,
        "agreement_executed":False,
        "employee_admitted":False,
        "iam_granted":False,
        "next_action":"VERIFY_INDEPENDENT_TENANT_FINANCE_LEGAL_AND_IDENTITY",
    }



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


def _case_projection(*,tenant,offer,candidate,requisition,funding=False):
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
        "candidate_stage":candidate.stage.value,
        "requisition_id":requisition.requisition_id,
        "requisition_revision":requisition.revision,
        "position_title":requisition.position_title,
        "offer_status":offer.status.value,
        "checks":{
            "approved_requisition":"VERIFIED",
            "candidate_offer_binding":"VERIFIED",
            "approved_legal_template":"BLOCKED",
            "committed_budget_and_fte":"VERIFIED" if funding else "BLOCKED",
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
            if offer.status.value=="APPROVED" and funding else
            "COMMIT_TENANT_APPROVED_FINANCE_RESERVATION"
            if offer.status.value=="APPROVED" else
            "VERIFY_TENANT_AGREEMENT_POLICY_AND_SIGNING_SOURCES"
            if offer.status.value in ("SENT","ACCEPTED") else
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
        _,_,_,projection,_=_preparation_sources(
            tenant,offer_id,registry,session,requisitions,db)
        return projection
    return {
        "schema":"WILSY-HR23-TENANT-AGREEMENT-CASE/V1",
        "case":hiring._transaction(read,read_only=True),
    }


@router.post("/offers/{offer_id}/preparations",status_code=201)
def create_agreement_preparation(
    offer_id:str,body:AgreementPreparationRequest,
    idempotency_key:str|None=Header(default=None,alias="Idempotency-Key"),
    maker_authority:TenantAuthorizationContext=Depends(hiring._OFFER_CREATE),
    candidate_authority:TenantAuthorizationContext=Depends(hiring._CANDIDATE_READ),
    headcount_authority:TenantAuthorizationContext=Depends(headcount._READ),
):
    """Authorized HR maker starts preparation; not issuance/signing/admission."""
    tenant,actor=_authorized_scope(maker_authority,candidate_authority,headcount_authority)
    if not _OFFER_ID.fullmatch(offer_id):
        raise HTTPException(422,"HR23_AGREEMENT_OFFER_ID_INVALID")
    if not idempotency_key or not _IDEMPOTENCY.fullmatch(idempotency_key):
        raise HTTPException(422,"HR23_AGREEMENT_IDEMPOTENCY_REQUIRED")
    db=get_database()
    if db is None:
        raise HTTPException(503,"HR23_AGREEMENT_DATABASE_UNAVAILABLE")
    rows,events=_preparations(db)
    requisitions=HeadcountRequisitionRegistry(db[HEADCOUNT],db[HEADCOUNT_EVENTS])
    key_digest=_digest({"tenant_id":tenant,"actor":actor,"key":idempotency_key})
    def command(registry,session):
        offer,candidate,requisition,projection,source_digest=_preparation_sources(
            tenant,offer_id,registry,session,requisitions,db)
        if (offer.revision!=body.expected_offer_revision
            or candidate.revision!=body.expected_candidate_revision
            or requisition.revision!=body.expected_requisition_revision):
            raise HTTPException(409,"HR23_AGREEMENT_SOURCE_REVISION_CHANGED")
        if offer.status.value!="APPROVED" or candidate.stage.value!="SELECTED":
            raise HTTPException(409,"HR23_AGREEMENT_APPROVED_OFFER_AND_SELECTION_REQUIRED")
        if projection["checks"]["committed_budget_and_fte"]!="VERIFIED":
            raise HTTPException(409,"HR23_AGREEMENT_ACTIVE_FINANCE_RESERVATION_REQUIRED")
        prior=rows.find_one({"tenant_id":tenant,"offer_id":offer_id},session=session)
        if prior is not None:
            if (prior.get("idempotency_sha3_512")!=key_digest
                or prior.get("source_sha3_512")!=source_digest
                or prior.get("prepared_by_principal_id")!=actor):
                raise HTTPException(409,"HR23_AGREEMENT_PREPARATION_CONFLICT")
            event=events.find_one({"tenant_id":tenant,
                "preparation_id":prior["preparation_id"],"revision":1},session=session)
            if (event is None or event.get("source_sha3_512")!=source_digest
                or event.get("actor_principal_id")!=actor):
                raise HTTPException(409,"HR23_AGREEMENT_PREPARATION_AUDIT_INVALID")
            return prior,True
        now=datetime.now(timezone.utc)
        row={
            "tenant_id":tenant,"offer_id":offer_id,"offer_revision":offer.revision,
            "candidate_id":candidate.candidate_id,"candidate_revision":candidate.revision,
            "requisition_id":requisition.requisition_id,
            "requisition_revision":requisition.revision,
            "preparation_id":"EAP-"+uuid4().hex.upper(),
            "prepared_by_principal_id":actor,"source_sha3_512":source_digest,
            "idempotency_sha3_512":key_digest,
            "status":"PREPARATION_AWAITING_INDEPENDENT_APPROVALS",
            "created_at":now,"updated_at":now,
        }
        rows.insert_one(row,session=session)
        events.insert_one({
            "tenant_id":tenant,"preparation_id":row["preparation_id"],
            "revision":1,"event_type":"AGREEMENT_PREPARATION_STARTED",
            "offer_id":offer_id,"source_sha3_512":source_digest,
            "actor_principal_id":actor,"occurred_at":now,
        },session=session)
        return row,False
    try:
        record,replayed=hiring._transaction(command)
    except DuplicateKeyError as error:
        raise HTTPException(409,"HR23_AGREEMENT_PREPARATION_CONCURRENT_CREATE") from error
    return {"schema":"WILSY-HR23-TENANT-AGREEMENT-PREPARATION/V1",
            "tenant_id":tenant,"record":_preparation_public(record),"replayed":replayed}


def _require_current_preparation(*,record,events,tenant,offer,candidate,
                                 requisition,source_digest,session):
    """An existing row is never enough to retire source-owned work.

    Verify its immutable creation event and current source fingerprint under
    the SAME transaction as the offer/Finance/candidate snapshot.
    """
    if (not isinstance(record,dict)
        or record.get("tenant_id")!=tenant
        or record.get("offer_id")!=offer.offer_id
        or not isinstance(record.get("preparation_id"),str)
        or not re.fullmatch(r"EAP-[A-F0-9]{32}",record["preparation_id"])
        or record.get("status")!="PREPARATION_AWAITING_INDEPENDENT_APPROVALS"
        or record.get("source_sha3_512")!=source_digest
        or record.get("offer_revision")!=offer.revision
        or record.get("candidate_id")!=candidate.candidate_id
        or record.get("candidate_revision")!=candidate.revision
        or record.get("requisition_id")!=requisition.requisition_id
        or record.get("requisition_revision")!=requisition.revision
        or not isinstance(record.get("prepared_by_principal_id"),str)
        or not record["prepared_by_principal_id"]):
        raise HTTPException(409,"HR23_AGREEMENT_PREPARATION_SOURCE_OR_AUDIT_CHANGED")
    event=events.find_one({"tenant_id":tenant,
                           "preparation_id":record["preparation_id"],
                           "revision":1},session=session)
    if (event is None
        or event.get("event_type")!="AGREEMENT_PREPARATION_STARTED"
        or event.get("offer_id")!=offer.offer_id
        or event.get("source_sha3_512")!=source_digest
        or event.get("actor_principal_id")!=record["prepared_by_principal_id"]):
        raise HTTPException(409,"HR23_AGREEMENT_PREPARATION_SOURCE_OR_AUDIT_CHANGED")
    return record


@router.get("/offers/{offer_id}/preparations")
def read_agreement_preparation(
    offer_id:str,
    offer_authority:TenantAuthorizationContext=Depends(hiring._OFFER_READ),
    candidate_authority:TenantAuthorizationContext=Depends(hiring._CANDIDATE_READ),
    headcount_authority:TenantAuthorizationContext=Depends(headcount._READ),
):
    """Exact-tenant source and audit revalidation for preparatory work."""
    tenant,_=_authorized_scope(offer_authority,candidate_authority,headcount_authority)
    if not _OFFER_ID.fullmatch(offer_id):
        raise HTTPException(422,"HR23_AGREEMENT_OFFER_ID_INVALID")
    db=get_database()
    if db is None:
        raise HTTPException(503,"HR23_AGREEMENT_DATABASE_UNAVAILABLE")
    rows,events=_preparations(db)
    requisitions=HeadcountRequisitionRegistry(db[HEADCOUNT],db[HEADCOUNT_EVENTS])
    def read(registry,session):
        offer,candidate,requisition,_,source_digest=_preparation_sources(
            tenant,offer_id,registry,session,requisitions,db)
        record=rows.find_one({"tenant_id":tenant,"offer_id":offer_id},session=session)
        if record is None:
            raise HTTPException(404,"HR23_AGREEMENT_PREPARATION_NOT_FOUND")
        verified=_require_current_preparation(
            record=record,events=events,tenant=tenant,
            offer=offer,candidate=candidate,requisition=requisition,
            source_digest=source_digest,session=session)
        return _preparation_public(verified)
    return {"schema":"WILSY-HR23-TENANT-AGREEMENT-PREPARATION/V1",
            "tenant_id":tenant,"record":hiring._transaction(read,read_only=True)}


def project_preparation_my_work(*,tenant_id:str,principal_id:str,now:datetime):
    """Project only current tenant-owned agreement preparation work.

    The caller must independently authorize offer read/create, candidate read,
    and headcount read for the exact tenant and principal. This reader checks
    authoritative source state and the Finance reservation in its own snapshot.
    The projection does not assign a new user, create work, or grant authority.
    """
    if (not tenant_id or not principal_id or not isinstance(now,datetime)
        or now.tzinfo is None or now.utcoffset() is None):
        raise HTTPException(503,"HR23_AGREEMENT_MY_WORK_SCOPE_INVALID")
    db=get_database()
    if db is None:
        raise HTTPException(503,"HR23_AGREEMENT_DATABASE_UNAVAILABLE")
    requisitions=HeadcountRequisitionRegistry(db[HEADCOUNT],db[HEADCOUNT_EVENTS])
    preparations=db[PREPARATIONS]
    events=db[PREPARATION_EVENTS]
    def read(registry,session):
        items=[]
        offset=0
        total=None
        while total is None or offset<total:
            page,count=registry.list_offers(
                tenant_id=tenant_id,limit=hiring.MAX_PAGE_LIMIT,offset=offset,
                session=session)
            if total is None:
                total=count
            elif count!=total:
                raise HTTPException(503,"HR23_AGREEMENT_MY_WORK_SNAPSHOT_CHANGED")
            for offer in page:
                if (offer.tenant_id!=tenant_id
                    or offer.prepared_by_principal_id!=principal_id
                    or offer.status.value!="APPROVED"
                    or offer.terms.expires_at<=now):
                    continue
                _,candidate,requisition,projection,source_digest=_preparation_sources(
                    tenant_id,offer.offer_id,registry,session,requisitions,db)
                if (candidate.stage.value!="SELECTED"
                    or projection["checks"]["committed_budget_and_fte"]!="VERIFIED"):
                    continue
                existing=preparations.find_one(
                    {"tenant_id":tenant_id,"offer_id":offer.offer_id},session=session)
                if existing is not None:
                    # A task may disappear only after the immutable event and
                    # current offer/Finance/candidate sources are reconciled.
                    # A corrupt row fails the whole admitted My Work read.
                    _require_current_preparation(
                        record=existing,events=events,tenant=tenant_id,
                        offer=offer,candidate=candidate,requisition=requisition,
                        source_digest=source_digest,session=session)
                    continue
                items.append({
                    "tenant_id":tenant_id,
                    "work_item_id":"AGREEMENT_PREPARE:"+offer.offer_id,
                    "title":"Prepare employment agreement",
                    "description":"Source-approved offer and Finance reservation are ready",
                    "kind":"HR_TENANT_AGREEMENT_PREPARE",
                    "status":"PENDING_ACTION","priority":"HIGH",
                    "revision":offer.revision,
                    "owner_principal_id":principal_id,
                })
            offset+=len(page)
            if not page and offset<(total or 0):
                raise HTTPException(503,"HR23_AGREEMENT_MY_WORK_PAGE_INCOMPLETE")
            if offset>hiring.MAX_PAGE_OFFSET:
                raise HTTPException(503,"HR23_AGREEMENT_MY_WORK_LIMIT_EXCEEDED")
        return {"tenant_id":tenant_id,"items":items}
    return hiring._transaction(read,read_only=True)


__all__=["VERSION","router"]


# ARTIFACT: tools/eos/api/tenant_employment_agreement_router.py
# VERSION: v1.5.0-AUDIT-VERIFIED-WORK-RETIREMENT
# AUTHORITY BOUNDARY: Exact-tenant HR source admission and preparation only.
# TENANT POSTURE: No foreign tenant or cross-principal source read/write.
# FAIL-CLOSED POSTURE: Missing approval, stale sources or audit mismatches denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
