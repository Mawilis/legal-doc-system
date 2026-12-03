"""TITLE: WILSY HR23 Externally Verified Founder Employee Identity Source
VERSION: v1.0.3-HR23-IDENTITY-TRUST-KEY-PINNING
AUTHORITY: Independently IAM-admitted HR Director, cryptographically approved issuer.
EPITOME: Register external signed exact-FEI identity proof against preverified
protected subject binding; store only receipt digests, never identity documents.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/founder_employment_identity_source_router.py
COLLABORATION / OWNERSHIP: HR23 FEI, protected issuer trust, subject-binding
source, Ed25519 identity verifier and future employee identity-bound acceptance.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.3-HR23-IDENTITY-TRUST-KEY-PINNING normalizes MongoDB UTC expiry timestamps and rechecks approved trust window before claiming current identity status.\nHISTORICAL CHANGELOG: v1.0.0-HR23-INDEPENDENT-IDENTITY-ATTESTATION-REGISTRY implements
separate HR Director source-read/write authority, external cryptographic issuer,
non-PII receipt and revocation-aware current source verification.
COMPLIANCE: AGENTS.md; POPIA section 19; ECTA section 13.
SECURITY / PRIVACY POSTURE: No plaintext verified name, identity number,
government document or signed claim stored in MongoDB receipts.
TENANT BOUNDARY: Exact canonical WILSY, Founder FEI and principal only.
AUTHORITY BOUNDARY: Identity receipt only; no signing or employee admission.
FINANCIAL AUTHORITY BOUNDARY: No compensation or payroll action.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json,re
from typing import Any

from fastapi import APIRouter,Depends,HTTPException,Header
from pydantic import BaseModel,ConfigDict,Field
from pymongo.read_concern import ReadConcern
from pymongo.write_concern import WriteConcern

from tools.eos.api import founder_employment_agreement_router as agreements
from tools.eos.api import founder_appointment_link_router as owner_source
from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization,TenantAuthorizationContext,
)
from tools.eos.kernel.db import get_database
from tools.eos.saas.hr.founder_employment_identity_attestation import (
    verify_founder_employee_identity,FounderEmploymentIdentityError,
)

VERSION="v1.0.3-HR23-IDENTITY-TRUST-KEY-PINNING"
TENANT=agreements.TENANT
RECEIPTS="hr23_founder_employee_identity_attestation_receipts"
TRUST="hr23_founder_employee_identity_issuer_trust"
BINDINGS="hr23_founder_employee_protected_subject_bindings"
_ID=re.compile(r"^FEI-[A-F0-9]{32}$")
_DIGEST=re.compile(r"^[a-f0-9]{128}$")
_INGEST=RequireTenantAuthorization(
    "hr:document:highly_sensitive_identity:write",
    "hr_document_highly_sensitive_identity_write",
)
router=APIRouter(prefix="/api/hr/founder/employee-identity",
                 tags=["Founder employee identity attestation"])


class IssuerAttestationCommand(BaseModel):
    """External issuer signed proof, not a user-entered legal identity."""
    model_config=ConfigDict(extra="forbid")
    claim:dict[str,Any]
    signature_base64:str=Field(min_length=80,max_length=256)
    expected_instruction_revision:int=Field(strict=True,ge=1)


def _canonical(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,
                      separators=(",",":")).encode()


def _hash(value):
    return sha3_512(_canonical(value)).hexdigest()


def _collections():
    db=get_database()
    if db is None:
        raise HTTPException(503,"HR23_EMPLOYEE_IDENTITY_SOURCES_UNAVAILABLE")
    opts={"read_concern":ReadConcern("majority"),
          "write_concern":WriteConcern(w="majority",j=True)}
    return (db.get_collection(RECEIPTS,**opts),db.get_collection(TRUST,**opts),
            db.get_collection(BINDINGS,**opts))


def _principal(context):
    if (context.tenant_id!=TENANT
        or context.decision.business_role!="tenant_hr_director"
        or not context.identity.identity_id):
        raise HTTPException(403,"HR23_IDENTITY_INDEPENDENT_HR_DIRECTOR_REQUIRED")
    return context.identity.identity_id


def _source(*,principal_id,instruction_id,session):
    """Read independently verified subject-binding and approved external trust."""
    receipts,trusts,bindings=_collections()
    binding=bindings.find_one({
        "tenant_id":TENANT,"principal_id":principal_id,
        "state":"VERIFIED",
    },session=session)
    if (binding is None
        or not isinstance(binding.get("subject_binding_sha3_512"),str)
        or not _DIGEST.fullmatch(binding["subject_binding_sha3_512"])
        or binding.get("verified_by_principal_id") in (None,principal_id)
        or not isinstance(binding.get("protected_identity_source_reference"),str)
        or not binding["protected_identity_source_reference"]):
        raise HTTPException(409,"HR23_IDENTITY_INDEPENDENT_SUBJECT_SOURCE_REQUIRED")
    return receipts,trusts,binding


def _receipt(*,principal_id,instruction_id,revision,session):
    receipts,trusts,binding=_source(principal_id=principal_id,
                                   instruction_id=instruction_id,session=session)
    row=receipts.find_one({
        "tenant_id":TENANT,"principal_id":principal_id,
        "instruction_id":instruction_id,
        "instruction_revision":revision,
    },session=session)
    if row is None:
        raise HTTPException(409,"HR23_IDENTITY_EXTERNAL_ATTESTATION_REQUIRED")
    trust=trusts.find_one({
        "tenant_id":TENANT,"issuer_id":row["issuer_id"],
        "trust_key_id":row["trust_key_id"],
        "approval_status":"APPROVED",
        "approval_purpose":"FOUNDER_EMPLOYMENT_IDENTITY",
    },session=session)
    now=datetime.now(timezone.utc)
    expiry=row.get("expires_at")
    if isinstance(expiry,datetime) and expiry.tzinfo is None:
        expiry=expiry.replace(tzinfo=timezone.utc)
    valid_until=trust.get("valid_until") if trust else None
    valid_from=trust.get("valid_from") if trust else None
    approved_at=trust.get("approved_at") if trust else None
    def utc(value):
        if isinstance(value,datetime) and value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value
    valid_until=utc(valid_until)
    valid_from=utc(valid_from)
    approved_at=utc(approved_at)
    if (trust is None
        or trust.get("approved_by_principal_id") in (None,principal_id)
        or not isinstance(row.get("claim_sha3_512"),str)
        or not _DIGEST.fullmatch(row["claim_sha3_512"])
        or row.get("subject_binding_sha3_512")!=binding["subject_binding_sha3_512"]
        or row.get("subject_source_reference")
           !=binding["protected_identity_source_reference"]
        or row.get("issuer_approved_by_principal_id")
           !=trust.get("approved_by_principal_id")
        or row.get("issuer_public_key_sha3_512")
           !=sha3_512(trust.get("public_key_base64","").encode()).hexdigest()
        or row.get("registered_by_principal_id") in (None,principal_id)
        or not isinstance(expiry,datetime) or expiry<=now
        or not isinstance(valid_until,datetime) or valid_until<=now
        or not isinstance(valid_from,datetime) or valid_from>now
        or not isinstance(approved_at,datetime) or approved_at>now
        or valid_from>=valid_until):
        raise HTTPException(409,"HR23_IDENTITY_ATTESTATION_NOT_CURRENT")
    return row


def _public(row):
    """No legal name or personal-document evidence in public responses."""
    return {
        "instruction_id":row["instruction_id"],
        "instruction_revision":row["instruction_revision"],
        "claim_sha3_512":row["claim_sha3_512"],
        "issuer_id":row["issuer_id"],
        "identity_verified":True,
        "employee_signature_verified":False,
        "employee_admitted":False,
        "iam_granted":False,
    }


@router.post("/instructions/{instruction_id}/attestations",status_code=201)
def register_attestation(
    instruction_id:str,body:IssuerAttestationCommand,
    context:TenantAuthorizationContext=Depends(_INGEST),
):
    """Register a provider-signed identity proof, never a self-asserted name."""
    director=_principal(context)
    if not _ID.fullmatch(instruction_id):
        raise HTTPException(422,"HR23_IDENTITY_INSTRUCTION_ID_INVALID")
    client,_,_=agreements._sources()
    receipts,trusts,_=_collections()
    receipts.create_index([("tenant_id",1),("principal_id",1),
                           ("instruction_id",1),("instruction_revision",1)],unique=True)
    def command(session):
        owner=body.claim.get("principal_id")
        if not isinstance(owner,str) or owner==director:
            raise HTTPException(403,"HR23_IDENTITY_SUBJECT_SELF_ATTESTATION_DENIED")
        agreements._instruction(owner,instruction_id,
                                body.expected_instruction_revision,session)
        _,_,binding=_source(principal_id=owner,instruction_id=instruction_id,
                            session=session)
        trust=trusts.find_one({
            "tenant_id":TENANT,"issuer_id":body.claim.get("issuer_id"),
            "trust_key_id":body.claim.get("trust_key_id"),
            "approval_status":"APPROVED",
            "approval_purpose":"FOUNDER_EMPLOYMENT_IDENTITY",
        },session=session)
        if trust is None:
            raise HTTPException(409,"HR23_IDENTITY_ISSUER_TRUST_REQUIRED")
        try:
            proof=verify_founder_employee_identity(
                claim=body.claim,signature_base64=body.signature_base64,
                trust=trust,tenant_id=TENANT,principal_id=owner,
                instruction_id=instruction_id,
                instruction_revision=body.expected_instruction_revision,
                expected_subject_binding_sha3_512=
                    binding["subject_binding_sha3_512"],
                now=datetime.now(timezone.utc),
            )
        except FounderEmploymentIdentityError as error:
            raise HTTPException(409,error.code) from error
        existing=receipts.find_one({
            "tenant_id":TENANT,"principal_id":owner,
            "instruction_id":instruction_id,
            "instruction_revision":body.expected_instruction_revision,
        },session=session)
        if existing is not None:
            if existing["claim_sha3_512"]!=proof["claim_sha3_512"]:
                raise HTTPException(409,"HR23_IDENTITY_ATTESTATION_CONFLICT")
            return existing,True
        now=datetime.now(timezone.utc)
        receipt={
            "tenant_id":TENANT,"principal_id":owner,
            "instruction_id":instruction_id,
            "instruction_revision":body.expected_instruction_revision,
            "claim_sha3_512":proof["claim_sha3_512"],
            "subject_binding_sha3_512":proof["subject_binding_sha3_512"],
            "subject_source_reference":binding["protected_identity_source_reference"],
            "issuer_id":proof["issuer_id"],"trust_key_id":proof["trust_key_id"],
            "issuer_approved_by_principal_id":trust["approved_by_principal_id"],
            "issuer_public_key_sha3_512":sha3_512(
                trust["public_key_base64"].encode()).hexdigest(),
            "registered_by_principal_id":director,
            "verified_at":datetime.fromisoformat(proof["verified_at"]),
            "expires_at":datetime.fromisoformat(proof["expires_at"]),
            "created_at":now,
        }
        receipts.insert_one(receipt,session=session)
        return receipt,False
    row,replayed=agreements._run(client,command)
    return {"schema":"WILSY-HR23-FOUNDER-IDENTITY-RECEIPT/V1",
            "tenant_id":TENANT,"record":_public(row),"replayed":replayed}


@router.get("/instructions/{instruction_id}")
def read_identity(
    instruction_id:str,
    organization:TenantAuthorizationContext=Depends(owner_source._ORG_READ),
    headcount:TenantAuthorizationContext=Depends(owner_source._HC_READ),
):
    """Founder-only redacted readback; no issuer principal may grant Owner IAM."""
    owner=owner_source._scope(organization,headcount)
    if not _ID.fullmatch(instruction_id):
        raise HTTPException(422,"HR23_IDENTITY_INSTRUCTION_ID_INVALID")
    client,_,_=agreements._sources()
    def read(session):
        _,_,_,_,records,_=agreements.instructions_source._sources()
        instruction=records.find_one({
            "tenant_id":TENANT,"principal_id":owner,
            "instruction_id":instruction_id,
        },session=session)
        if instruction is None:
            raise HTTPException(404,"HR23_IDENTITY_INSTRUCTION_NOT_FOUND")
        revision=instruction.get("revision",1)
        agreements._instruction(owner,instruction_id,revision,session)
        return _public(_receipt(principal_id=owner,instruction_id=instruction_id,
                                revision=revision,session=session))
    return {"schema":"WILSY-HR23-FOUNDER-IDENTITY-RECEIPT/V1",
            "tenant_id":TENANT,"record":agreements._run(client,read)}


__all__=["VERSION","router","_receipt"]

# ARTIFACT: tools/eos/api/founder_employment_identity_source_router.py
# VERSION: v1.0.3-HR23-IDENTITY-TRUST-KEY-PINNING
# AUTHORITY BOUNDARY: Identity attestation only, no signature or employment.
# TENANT POSTURE: Exact WILSY Founder FEI, independent Director and issuer.
# FAIL-CLOSED POSTURE: No subject source/trust/proof means no verified receipt.
# FINANCIAL EXECUTION AUTHORITY: No payment or settlement.
# END OF WILSY OS SOVEREIGN ARTIFACT
