"""TITLE: WILSY OS Founder Approved Position-to-Headcount Binding
VERSION: v1.3.0-EXACT-FOUNDER-REQUISITION-PROGRESS
AUTHORITY: EOS separately admitted organization and headcount decision IAM.
EPITOME: Bind one approved canonical WILSY organization position to its exact
         approved requisition with source revisions and compensating Owner audit.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/founder_appointment_link_router.py
COLLABORATION / OWNERSHIP: HR Organization canonical registry, headcount registry,
         current Founder designation and independent employee-admission service.
CERTIFICATION / UPDATE DATE: 2026-11-29
CHANGELOG: v1.3.0-EXACT-FOUNDER-REQUISITION-PROGRESS scopes readback to the explicit Founder-selected approved requisition so unrelated position links cannot mask the first hire; exact tenant, revisions and source checks remain mandatory.
CHANGELOG: v1.0.0-FOUNDER-POSITION-HEADCOUNT-LINK adds a majority-transaction
         source-checked, idempotent Founder binding with immutable event, exact
         current revision, department/position title and capacity validation.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC2 CC7.2.
SECURITY / PRIVACY POSTURE: No candidate PII, identification numbers, payroll,
         compensation, identity grant or document bytes.
TENANT BOUNDARY: Exact WILSY company tenant only; all source and ledger queries
         derive tenant from current EOS authorization, never caller input.
AUTHORITY BOUNDARY: Owner must independently hold BOTH canonical organization
         decision and headcount decision permissions; unique ACTIVE Founder
         designation, explicit compensating acknowledgement and reason required.
FINANCIAL AUTHORITY BOUNDARY: Creates no financial or employee authority.
FAIL-CLOSED POSTURE: Missing, retired, stale, foreign, mismatched, replayed with
         different fingerprint or concurrent records deny without mutation.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
import hashlib
import json
import re
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import DuplicateKeyError
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import RequireTenantAuthorization, TenantAuthorizationContext
from tools.eos.api.headcount_requisition_router import _require_canonical_founder_designation
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.hr.hiring_lifecycle_registry import CANDIDATE_COLLECTION, OFFER_COLLECTION

TENANT="WILSYTENANT-4CD2FZ4O"
LINKS="founder_approved_position_headcount_links"
EVENTS="founder_approved_position_headcount_events"
ORG="hr_organization_records"
HEADCOUNT="wilsy_headcount_requisitions"
BASIS="WILSY_CANONICAL_OWNER_POSITION_HEADCOUNT_COMPENSATING_LINK_V1"
router=APIRouter(prefix="/api/hr/founder/appointment-links",tags=["Founder appointment links"])
progress_router=APIRouter(prefix="/api/hr/founder",tags=["Founder hiring progress"])
_ORG_DECIDE=RequireTenantAuthorization(
    "hr:organization:decide","hr_organization_decide",
    platform_employer_permission_id="platform_employer:organization:decide",
    platform_employer_operation="platform_employer_organization_decide",
)
_HC_DECIDE=RequireTenantAuthorization(
    "hr:headcount_requisition:decide","hr_headcount_requisition_decide",
    platform_employer_permission_id="platform_employer:headcount_requisition:decide",
    platform_employer_operation="platform_employer_headcount_requisition_decide",
)
_ORG_READ=RequireTenantAuthorization(
    "hr:organization:read","hr_organization_read",
    platform_employer_permission_id="platform_employer:organization:read",
    platform_employer_operation="platform_employer_organization_read",
)
_HC_READ=RequireTenantAuthorization(
    "hr:headcount_requisition:read","hr_headcount_requisition_read",
    platform_employer_permission_id="platform_employer:headcount_requisition:read",
    platform_employer_operation="platform_employer_headcount_requisition_read",
)


class FounderPositionLinkRequest(BaseModel):
    """Exact revision-bound legal-entity staffing link, never an employee record."""
    model_config=ConfigDict(extra="forbid",str_strip_whitespace=True)
    position_id:str=Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}$")
    requisition_id:str=Field(pattern=r"^REQ-[A-F0-9]{24}$")
    expected_position_revision:int=Field(strict=True,ge=1)
    expected_requisition_revision:int=Field(strict=True,ge=1)
    founder_acknowledged:bool
    reason:str=Field(min_length=30,max_length=2000)


def _scope(org_context:TenantAuthorizationContext,headcount_context:TenantAuthorizationContext)->str:
    """Both separately authorized sources must agree on exact current Founder."""
    a=getattr(org_context.identity,"identity_id",None)
    b=getattr(headcount_context.identity,"identity_id",None)
    if not(a and a==b and org_context.tenant_id==TENANT
           and headcount_context.tenant_id==TENANT
           and getattr(org_context.decision,"business_role",None)=="tenant_owner"
           and getattr(headcount_context.decision,"business_role",None)=="tenant_owner"):
        raise HTTPException(403,"FOUNDER_APPOINTMENT_EXACT_OWNER_AUTHORITY_REQUIRED")
    return a


def _database():
    """Source-owned majority database and session, no caller-provided collection."""
    db,client=get_database(),get_client()
    if db is None or client is None:
        raise HTTPException(503,"FOUNDER_APPOINTMENT_SOURCE_UNAVAILABLE")
    def collection(name):
        return db.get_collection(name,read_concern=ReadConcern("majority"),
            write_concern=WriteConcern(w="majority",j=True))
    return client,collection(ORG),collection(HEADCOUNT),collection(LINKS),collection(EVENTS)


def _indexes(links,events):
    """Tenant-first immutable binding and exact idempotency uniqueness."""
    links.create_index([("tenant_id",1),("position_id",1)],unique=True)
    links.create_index([("tenant_id",1),("requisition_id",1)],unique=True)
    links.create_index([("tenant_id",1),("principal_id",1),("idempotency_hash",1)],unique=True)
    events.create_index([("tenant_id",1),("link_id",1),("event_type",1)],unique=True)


def _run(client,fn):
    """Re-execute full closure on driver transaction retry; never partial approval."""
    try:
        with client.start_session() as session:
            return session.with_transaction(
                fn,read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority",j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except DuplicateKeyError as exc:
        raise HTTPException(409,"FOUNDER_APPOINTMENT_CONCURRENT_BINDING_CONFLICT") from exc
    except Exception as exc:
        raise HTTPException(503,"FOUNDER_APPOINTMENT_TRANSACTION_UNAVAILABLE") from exc


def _source_link(*,position:dict,requisition:dict,body:FounderPositionLinkRequest):
    """Validate exact approved source revisions, matching role/department, capacity and effective date."""
    if position is None or requisition is None:
        raise HTTPException(404,"FOUNDER_APPOINTMENT_SOURCE_NOT_FOUND")
    if(position.get("kind")!="POSITION" or position.get("status")!="APPROVED"
       or requisition.get("status")!="APPROVED"):
        raise HTTPException(409,"FOUNDER_APPOINTMENT_APPROVAL_REQUIRED")
    if(position.get("revision")!=body.expected_position_revision
       or requisition.get("revision")!=body.expected_requisition_revision):
        raise HTTPException(409,"FOUNDER_APPOINTMENT_SOURCE_REVISION_CHANGED")
    if(not isinstance(position.get("name"),str) or not position["name"].strip()
       or not isinstance(requisition.get("position_title"),str) or not requisition["position_title"].strip()
       or requisition["position_title"].strip().casefold()!=position["name"].strip().casefold()
       or not isinstance(position.get("department_id"),str) or not position["department_id"].strip()
       or position.get("department_id")!=requisition.get("department_id")):
        raise HTTPException(409,"FOUNDER_APPOINTMENT_POSITION_REQUISITION_MISMATCH")
    if(not isinstance(position.get("capacity"),int)
       or isinstance(position.get("capacity"),bool)
       or not isinstance(requisition.get("headcount"),int)
       or position["capacity"]<requisition["headcount"]
       or requisition["headcount"]<1):
        raise HTTPException(409,"FOUNDER_APPOINTMENT_CAPACITY_NOT_AVAILABLE")
    try:
        effective=date.fromisoformat(position["effective_from"])
    except (TypeError,KeyError,ValueError) as exc:
        raise HTTPException(409,"FOUNDER_APPOINTMENT_POSITION_NOT_EFFECTIVE") from exc
    if effective>datetime.now(timezone.utc).date():
        raise HTTPException(409,"FOUNDER_APPOINTMENT_POSITION_NOT_EFFECTIVE")


def _public(link:dict,*,current:bool)->dict:
    """Return a bounded nonemployment projection with current source status."""
    return {"link_id":link["link_id"],"position_id":link["position_id"],
        "requisition_id":link["requisition_id"],"position_revision":link["position_revision"],
        "requisition_revision":link["requisition_revision"],"linked_at":link["linked_at"].isoformat(),
        "basis":BASIS,"state":"CURRENT_LINK" if current else "SOURCE_CHANGED",
        "employee_admitted":False,"identity_granted":False}


@router.post("",status_code=201)
def link_approved_position_to_headcount(
    body:FounderPositionLinkRequest,
    idempotency_key:str=Header(...,alias="Idempotency-Key",min_length=16,max_length=120),
    organization:TenantAuthorizationContext=Depends(_ORG_DECIDE),
    headcount:TenantAuthorizationContext=Depends(_HC_DECIDE),
)->dict:
    """Bind any exact approved position to its matching requisition; never create employee or applicant."""
    actor=_scope(organization,headcount)
    if not body.founder_acknowledged or len(body.reason.strip())<30:
        raise HTTPException(422,"FOUNDER_APPOINTMENT_COMPENSATING_REASON_REQUIRED")
    digest=hashlib.sha3_512(json.dumps({
        "tenant":TENANT,"actor":actor,"action":"LINK_APPROVED_POSITION_HEADCOUNT",
        "idempotency_key":idempotency_key,"payload":body.model_dump(mode="json"),
    },sort_keys=True,separators=(",",":")).encode()).hexdigest()
    client,positions,requisitions,links,events=_database()
    try:
        _indexes(links,events)
    except Exception as exc:
        raise HTTPException(503,"FOUNDER_APPOINTMENT_INDEX_UNAVAILABLE") from exc
    def bind(session):
        _require_canonical_founder_designation(principal_id=actor,session=session)
        previous=links.find_one({"tenant_id":TENANT,"principal_id":actor,
                                 "idempotency_hash":hashlib.sha3_512(idempotency_key.encode()).hexdigest()},
                                session=session)
        if previous:
            if previous.get("command_fingerprint")!=digest:
                raise HTTPException(409,"FOUNDER_APPOINTMENT_REPLAY_CONFLICT")
            current_position=positions.find_one(
                {"tenant_id":TENANT,"record_id":body.position_id,"kind":"POSITION"},
                session=session)
            current_requisition=requisitions.find_one(
                {"tenant_id":TENANT,"requisition_id":body.requisition_id},session=session)
            _source_link(position=current_position,requisition=current_requisition,body=body)
            return previous,True
        pos=positions.find_one({"tenant_id":TENANT,"record_id":body.position_id,"kind":"POSITION"},
                               session=session)
        req=requisitions.find_one({"tenant_id":TENANT,"requisition_id":body.requisition_id},
                                  session=session)
        _source_link(position=pos,requisition=req,body=body)
        now=datetime.now(timezone.utc)
        link={
            "tenant_id":TENANT,"principal_id":actor,"link_id":"FAL-"+uuid4().hex.upper(),
            "position_id":body.position_id,"requisition_id":body.requisition_id,
            "position_revision":body.expected_position_revision,
            "requisition_revision":body.expected_requisition_revision,
            "idempotency_hash":hashlib.sha3_512(idempotency_key.encode()).hexdigest(),
            "command_fingerprint":digest,"reason":body.reason.strip(),
            "acknowledged":True,"basis":BASIS,"linked_at":now,
        }
        links.insert_one(link,session=session)
        events.insert_one({"tenant_id":TENANT,"link_id":link["link_id"],
            "event_type":"APPROVED_POSITION_HEADCOUNT_LINKED",
            "actor_principal_id":actor,"source_position_revision":body.expected_position_revision,
            "source_requisition_revision":body.expected_requisition_revision,
            "basis":BASIS,"fingerprint":digest,"at":now},session=session)
        return link,False
    record,replayed=_run(client,bind)
    return {"schema":"WILSY-FOUNDER-APPOINTMENT-LINK/V1","tenant_id":TENANT,
        "record":_public(record,current=True),"replayed":replayed}


@router.get("")
def read_founder_appointment_links(
    organization:TenantAuthorizationContext=Depends(_ORG_READ),
    headcount:TenantAuthorizationContext=Depends(_HC_READ),
)->dict:
    """Read exact tenant linked source coordinates, rechecking current revisions."""
    actor=_scope(organization,headcount)
    client,positions,requisitions,links,_=_database()
    def query(session):
        _require_canonical_founder_designation(principal_id=actor,session=session)
        rows=list(links.find({"tenant_id":TENANT,"principal_id":actor},
            {"_id":0},session=session).sort([("linked_at",-1)]).limit(51))
        if len(rows)>50:
            raise HTTPException(503,"FOUNDER_APPOINTMENT_LINK_PAGE_EXCEEDED")
        projected=[]
        for row in rows:
            pos=positions.find_one({"tenant_id":TENANT,"record_id":row["position_id"],
                                    "kind":"POSITION"},session=session)
            req=requisitions.find_one({"tenant_id":TENANT,"requisition_id":row["requisition_id"]},
                                      session=session)
            current=bool(
                pos and req
                and pos.get("status")=="APPROVED"
                and req.get("status")=="APPROVED"
                and pos.get("revision")==row["position_revision"]
                and req.get("revision")==row["requisition_revision"]
                and pos.get("department_id")==req.get("department_id")
                and isinstance(pos.get("name"),str)
                and isinstance(req.get("position_title"),str)
                and pos["name"].strip().casefold()==req["position_title"].strip().casefold()
            )
            projected.append(_public(row,current=current))
        return projected
    items=_run(client,query)
    return {"schema":"WILSY-FOUNDER-APPOINTMENT-LINKS/V1",
        "tenant_id":TENANT,"items":items,"count":len(items),
        "employee_admitted":False}


@progress_router.get("/hiring-progress")
def read_founder_hiring_progress(
    requisition_id:str,
    organization:TenantAuthorizationContext=Depends(_ORG_READ),
    headcount:TenantAuthorizationContext=Depends(_HC_READ),
)->dict:
    """Read minimal hiring stage for one exact Founder-selected requisition.

    The caller must supply the requisition selected from approved Organization
    and Headcount source rows. Unrelated staffing links cannot make this target
    ambiguous. This remains a read-only projection, never a hiring capability.
    No candidate identity, profile, offer terms, compensation, evidence, signing,
    acceptance, or admission data is returned.
    """
    if not re.fullmatch(r"REQ-[A-F0-9]{24}",requisition_id):
        raise HTTPException(422,"FOUNDER_HIRING_PROGRESS_REQUISITION_INVALID")
    actor=_scope(organization,headcount)
    client,positions,requisitions,links,_=_database()
    db=get_database()
    if db is None:
        raise HTTPException(503,"FOUNDER_HIRING_PROGRESS_SOURCE_UNAVAILABLE")
    candidates=db.get_collection(CANDIDATE_COLLECTION,read_concern=ReadConcern("majority"))
    offers=db.get_collection(OFFER_COLLECTION,read_concern=ReadConcern("majority"))
    def query(session):
        _require_canonical_founder_designation(principal_id=actor,session=session)
        bound=list(links.find({"tenant_id":TENANT,"principal_id":actor,"requisition_id":requisition_id},
            {"_id":0},session=session).limit(2))
        if len(bound)!=1:
            raise HTTPException(409,"FOUNDER_HIRING_PROGRESS_LINK_AMBIGUOUS" if bound else "FOUNDER_HIRING_PROGRESS_LINK_NOT_FOUND")
        link=bound[0]
        pos=positions.find_one({"tenant_id":TENANT,"record_id":link["position_id"],"kind":"POSITION"},session=session)
        req=requisitions.find_one({"tenant_id":TENANT,"requisition_id":requisition_id},session=session)
        if (not pos or not req or not isinstance(pos.get("name"),str) or not pos["name"].strip()
            or not isinstance(req.get("position_title"),str) or not req["position_title"].strip()
            or req["position_title"].strip().casefold()!=pos["name"].strip().casefold()):
            raise HTTPException(409,"FOUNDER_HIRING_PROGRESS_POSITION_REQUISITION_MISMATCH")
        current=bool(pos.get("status")=="APPROVED" and req.get("status")=="APPROVED"
            and pos.get("revision")==link.get("position_revision")
            and req.get("revision")==link.get("requisition_revision")
            and pos.get("department_id")==req.get("department_id"))
        if not current:
            raise HTTPException(409,"FOUNDER_HIRING_PROGRESS_SOURCE_CHANGED")
        rows=list(candidates.find({"tenant_id":TENANT,"requisition_id":req["requisition_id"]},
            {"_id":0,"candidate_id":1,"stage":1,"revision":1},session=session).limit(2))
        if len(rows)>1:
            raise HTTPException(409,"FOUNDER_HIRING_PROGRESS_CANDIDATE_AMBIGUOUS")
        if not rows:
            return {"schema":"WILSY-FOUNDER-HIRING-PROGRESS/V1","tenant_id":TENANT,
                "requisition_id":req["requisition_id"],"status":"NO_CANDIDATE",
                "candidate_stage":None,"offer_status":None}
        candidate=rows[0]
        offer_rows=list(offers.find({"tenant_id":TENANT,"requisition_id":req["requisition_id"],
            "candidate_id":candidate["candidate_id"]},
            {"_id":0,"status":1,"offer_id":1},session=session).limit(2))
        if len(offer_rows)>1:
            raise HTTPException(409,"FOUNDER_HIRING_PROGRESS_OFFER_AMBIGUOUS")
        return {"schema":"WILSY-FOUNDER-HIRING-PROGRESS/V1","tenant_id":TENANT,
            "requisition_id":req["requisition_id"],"status":"VERIFIED",
            "candidate_stage":candidate.get("stage"),
            "offer_status":offer_rows[0].get("status") if offer_rows else None}
    return _run(client,query)


# ARTIFACT: tools/eos/api/founder_appointment_link_router.py
# VERSION: v1.3.0-EXACT-FOUNDER-REQUISITION-PROGRESS
# AUTHORITY BOUNDARY: Two EOS source permissions plus active canonical Founder designation.
# TENANT POSTURE: Exact WILSY company and actor; source revisions rechecked on read.
# FAIL-CLOSED POSTURE: No approved current position/requisition means no link; no employment inferred.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
