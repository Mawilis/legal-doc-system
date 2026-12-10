"""TITLE: WILSY EOS employer employee admission HTTP boundary.
VERSION: v1.0.0-EMPLOYER-EMPLOYEE-ADMISSION-ROUTER
AUTHORITY: Exact WILSY platform-employer employee-admission permission.
EPITOME: Authenticated, tenant-authorized API for one transactional employer admission.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/employer_employee_admission_router.py
COLLABORATION / OWNERSHIP: WILSY EOS HR lifecycle, IAM and security owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: Adds dedicated employer-only route and caller-owned majority transaction.
COMPLIANCE: POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Employee PII accepted only from authorized employer source; response is opaque admission receipt.
TENANT BOUNDARY: Canonical WILSY employer tenant only.
AUTHORITY BOUNDARY: Canonical RequireTenantAuthorization operation; no candidate-controlled admission endpoint.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from __future__ import annotations
from typing import Any
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import RequireTenantAuthorization, TenantAuthorizationContext
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.domain.headcount_requisition import WILSY_COMPANY_TENANT_ID
from tools.eos.saas.hr.hiring_lifecycle_registry import HiringLifecycleRegistry, CANDIDATE_COLLECTION, OFFER_COLLECTION, EVENT_COLLECTION
from tools.eos.saas.hr.headcount_requisition_registry import HeadcountRequisitionRegistry, COLLECTION as HEADCOUNT_COLLECTION, EVENT_COLLECTION as HEADCOUNT_EVENTS
from tools.eos.saas.hr.candidate_capacity_registry import CandidateCapacityRegistry
from tools.eos.saas.hr.employer_employee_admission import admit_employee, ensure_indexes, EmployeeAdmissionError

router=APIRouter(prefix="/hr/employee-admissions",tags=["Employer Employee Admission"])
_ADMIT=RequireTenantAuthorization(
    "hr:employee_relation:write","hr_employee_relation_write",
    platform_employer_permission_id="platform_employer:employee_admission:create",
    platform_employer_operation="platform_employer_employee_admission_create",
)

class EmployeeAdmissionRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    offer_id:str=Field(min_length=1,max_length=180)
    employee_record:dict[str,Any]

@router.post("",status_code=201)
async def create_employee_admission(body:EmployeeAdmissionRequest,
    context:TenantAuthorizationContext=Depends(_ADMIT))->dict[str,Any]:
    if context.tenant_id!=WILSY_COMPANY_TENANT_ID:
        raise HTTPException(status_code=403,detail="PLATFORM_EMPLOYER_TENANT_REQUIRED")
    client,database=get_client(),get_database()
    if client is None or database is None:
        raise HTTPException(status_code=503,detail="EMPLOYEE_ADMISSION_DATABASE_UNAVAILABLE")
    try:
        ensure_indexes(database)
        from tools.eos.auth.tenant_business_role_repository import TenantBusinessRoleRepository
        TenantBusinessRoleRepository.ensure_multi_capacity_indexes(database)
        CandidateCapacityRegistry.ensure_indexes(
            database["hr_candidate_capacity_policies"],
            database["hr_candidate_capacity_reservations"],
            database["hr_candidate_capacity_events"])
        current=database.get_collection(OFFER_COLLECTION,write_concern=WriteConcern(w="majority",j=True),read_concern=ReadConcern("majority"))
        candidates=database.get_collection(CANDIDATE_COLLECTION,write_concern=WriteConcern(w="majority",j=True),read_concern=ReadConcern("majority"))
        hiring_events=database.get_collection(EVENT_COLLECTION,write_concern=WriteConcern(w="majority",j=True),read_concern=ReadConcern("majority"))
        headcount=HeadcountRequisitionRegistry(
            database.get_collection(HEADCOUNT_COLLECTION,write_concern=WriteConcern(w="majority",j=True),read_concern=ReadConcern("majority")),
            database.get_collection(HEADCOUNT_EVENTS,write_concern=WriteConcern(w="majority",j=True),read_concern=ReadConcern("majority")))
        hiring=HiringLifecycleRegistry(candidates,current,hiring_events)
        capacity=CandidateCapacityRegistry(database["hr_candidate_capacity_policies"],
            database["hr_candidate_capacity_reservations"],database["hr_candidate_capacity_events"])
        with client.start_session() as session:
            result=session.with_transaction(
                lambda tx:admit_employee(database=database,hiring_registry=hiring,
                    headcount_registry=headcount,capacity_authority=capacity,
                    tenant_id=context.tenant_id,offer_id=body.offer_id,
                    employee_record=body.employee_record,
                    employer_principal_id=context.identity.identity_id,session=tx),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority",j=True),
                read_preference=ReadPreference.PRIMARY)
        return {"admission":result}
    except EmployeeAdmissionError as error:
        raise HTTPException(status_code=409 if "CONFLICT" in error.code or "ALREADY" in error.code else 422,detail=error.code) from error
    except HTTPException: raise
    except Exception as error:
        raise HTTPException(status_code=503,detail="EMPLOYEE_ADMISSION_SOURCE_UNAVAILABLE") from error

__all__=["router","create_employee_admission"]
# ARTIFACT: tools/eos/api/employer_employee_admission_router.py
# VERSION: v1.0.0-EMPLOYER-EMPLOYEE-ADMISSION-ROUTER
# AUTHORITY BOUNDARY: Canonical employer admission IAM only; no candidate admission route.
# TENANT POSTURE: Exact canonical WILSY company tenant only.
# FAIL-CLOSED POSTURE: Missing source, authorization or transaction denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
