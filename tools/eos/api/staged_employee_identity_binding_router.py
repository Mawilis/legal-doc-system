"""TITLE: WILSY EOS staged employee identity-binding API.
VERSION: v1.0.0-STAGED-EMPLOYEE-IDENTITY-BINDING-ROUTER
AUTHORITY: Existing HR Manager maker and HR Director independent checker.
EPITOME: Stage and independently verify identity before employee record creation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/staged_employee_identity_binding_router.py
COLLABORATION / OWNERSHIP: WILSY EOS HR identity, candidate enrollment and tenant IAM owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: Exposes non-active staged employee identity proof through separate maker/checker commands.
COMPLIANCE: POPIA section 19; GDPR Article 32; ECTA.
SECURITY / PRIVACY POSTURE: Only opaque evidence references and fingerprints; no identity document payload.
TENANT BOUNDARY: Authenticated exact tenant on every lookup and write.
AUTHORITY BOUNDARY: Does not create employees, IAM, roles or employment; admission remains separate.
TRANSACTION BOUNDARY: Caller-owned majority Mongo transaction.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from __future__ import annotations
from typing import Any
from fastapi import APIRouter,Depends,HTTPException,Header
from pydantic import BaseModel,ConfigDict,Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import RequireTenantAuthorization,TenantAuthorizationContext
from tools.eos.kernel.db import get_client,get_database
from tools.eos.saas.hr.staged_employee_identity_binding import (
    COLLECTION,EVENTS,ensure_indexes,stage_employee_identity_binding,
    verify_staged_employee_identity_binding,StagedEmployeeBindingError)

router=APIRouter(prefix="/hr/workforce/staged-identity-bindings",tags=["Staged Employee Identity Binding"])
_MAKER=RequireTenantAuthorization("hr:employee_relation:write","hr_employee_relation_write")
_CHECKER=RequireTenantAuthorization("hr:organization:decide","hr_organization_decide")

class StageBindingRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    candidate_id:str=Field(min_length=1,max_length=180)
    employee_id:str=Field(min_length=1,max_length=180)
    principal_id:str=Field(min_length=1,max_length=180)
    evidence_reference:str=Field(min_length=12,max_length=180)

class VerifyBindingRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")

def _transaction(callback:Any)->Any:
    client,database=get_client(),get_database()
    if client is None or database is None:
        raise HTTPException(status_code=503,detail="STAGED_EMPLOYEE_BINDING_DATABASE_UNAVAILABLE")
    try:
        current=database.get_collection(COLLECTION,write_concern=WriteConcern(w="majority",j=True),read_concern=ReadConcern("majority"))
        events=database.get_collection(EVENTS,write_concern=WriteConcern(w="majority",j=True),read_concern=ReadConcern("majority"))
        ensure_indexes(current,events)
        with client.start_session() as session:
            return session.with_transaction(lambda tx:callback(database,current,events,tx),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority",j=True),
                read_preference=ReadPreference.PRIMARY)
    except StagedEmployeeBindingError as error:
        raise HTTPException(status_code=409 if "CONFLICT" in error.code or "EXISTS" in error.code else 422,detail=error.code) from error
    except HTTPException:raise
    except Exception as error:
        raise HTTPException(status_code=503,detail="STAGED_EMPLOYEE_BINDING_SOURCE_UNAVAILABLE") from error

@router.post("",status_code=201)
def stage_binding(body:StageBindingRequest,
    context:TenantAuthorizationContext=Depends(_MAKER))->dict[str,Any]:
    return _transaction(lambda db,current,events,tx:stage_employee_identity_binding(
        current=current,events=events,database=db,tenant_id=context.tenant_id,
        candidate_id=body.candidate_id,employee_id=body.employee_id,
        principal_id=body.principal_id,evidence_reference=body.evidence_reference,
        maker_principal_id=context.identity.identity_id,session=tx))

@router.post("/{employee_id}/verify")
def verify_binding(employee_id:str,body:VerifyBindingRequest,
    context:TenantAuthorizationContext=Depends(_CHECKER))->dict[str,Any]:
    return _transaction(lambda db,current,events,tx:verify_staged_employee_identity_binding(
        current=current,events=events,database=db,tenant_id=context.tenant_id,
        employee_id=employee_id,checker_principal_id=context.identity.identity_id,
        session=tx))

__all__=["router","stage_binding","verify_binding"]
# ARTIFACT: tools/eos/api/staged_employee_identity_binding_router.py
# VERSION: v1.0.0-STAGED-EMPLOYEE-IDENTITY-BINDING-ROUTER
# AUTHORITY BOUNDARY: HR maker/checker proof staging only; no employment or IAM grant.
# TENANT POSTURE: Exact authenticated tenant and transaction.
# FAIL-CLOSED POSTURE: Missing current candidate enrollment or accredited signed proof denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
