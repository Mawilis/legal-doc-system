"""TITLE: WILSY OS HR23 Governed Agreement Document Issuance Intent
VERSION: v1.0.1-SOVEREIGN-ISSUANCE-INTENT
AUTHORITY: Exact authenticated Founder EOS organization/headcount decisions.
EPITOME: Durable issuance-intent command and recovery outbox for unsigned
source-bound agreement drafts; worker and external providers remain separate.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/founder_agreement_document_issuance_router.py
COLLABORATION / OWNERSHIP: HR23 signed employer policy, identity source,
agreement dossier, Finance reservation and protected document worker.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.1-SOVEREIGN-ISSUANCE-INTENT adds sovereign source documentation
without changing intent creation, transaction, permission or retry behavior.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No PDF bytes, signature or private identity logs.
TENANT BOUNDARY: Canonical employer tenant, exact FEI and actor scope.
AUTHORITY BOUNDARY: Issuance intent is not legal execution or employee admission.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime,timezone
from hashlib import sha3_512
import json
import re
from uuid import uuid4

from fastapi import APIRouter,Depends,Header,HTTPException
from pydantic import BaseModel,ConfigDict,Field
from pymongo.read_concern import ReadConcern
from pymongo.write_concern import WriteConcern

from tools.eos.api import founder_appointment_link_router as founder
from tools.eos.api import founder_employment_agreement_router as agreement
from tools.eos.api import founder_employment_identity_source_router as identity
from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.kernel.db import get_database

VERSION="v1.2.0-HR23-IMMUTABLE-DRAFT-CUSTODY-READBACK"
TENANT=agreement.TENANT
INTENTS="hr23_agreement_document_issuance_intents"
EVENTS="hr23_agreement_document_issuance_events"
_FEI=re.compile(r"^FEI-[A-F0-9]{32}$")
_KEY=re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{15,127}$")
router=APIRouter(prefix="/api/hr/founder/agreement-document-issuance",
                 tags=["Founder agreement source-bound issuance"])


class IssueIntent(BaseModel):
    model_config=ConfigDict(extra="forbid")
    expected_instruction_revision:int=Field(strict=True,ge=1)
    expected_dossier_revision:int=Field(strict=True,ge=2)


def _digest(obj):
    return sha3_512(json.dumps(obj,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def _collections():
    db=get_database()
    if db is None:
        raise HTTPException(503,"HR23_ISSUANCE_DATABASE_UNAVAILABLE")
    options={"read_concern":ReadConcern("majority"),
             "write_concern":WriteConcern(w="majority",j=True)}
    return db.get_collection(INTENTS,**options),db.get_collection(EVENTS,**options)


def _custody_verified(row,events,session):
    """Read the immutable draft custody event, never infer PDF from an intent."""
    if row.get("status")!="UNEXECUTED_DRAFT_CUSTODY_VERIFIED":
        return False
    proof=row.get("custody_proof")
    if (not isinstance(proof,dict) or proof.get("executed") is not False
        or proof.get("provider")!="aws_s3"
        or not isinstance(proof.get("object_version_id"),str)
        or not proof["object_version_id"]
        or not isinstance(proof.get("storage_key"),str)
        or not proof["storage_key"]
        or type(proof.get("byte_length")) is not int
        or proof["byte_length"]<100
        or any(not isinstance(proof.get(key),str)
               or not re.fullmatch(r"[a-f0-9]{128}",proof[key])
               for key in ("content_sha3_512","template_sha3_512",
                           "provenance_sha3_512"))
        or row.get("custody_proof_sha3_512")!=_digest(proof)):
        raise HTTPException(409,"HR23_ISSUANCE_CUSTODY_PROOF_INVALID")
    second=events.find_one({
        "tenant_id":TENANT,"intent_id":row["intent_id"],"revision":2,
    },session=session)
    if (second is None
        or second.get("event_type")!="UNEXECUTED_DRAFT_CUSTODY_VERIFIED"
        or second.get("instruction_id")!=row["instruction_id"]
        or second.get("source_fingerprint_sha3_512")
             !=row["source_fingerprint_sha3_512"]
        or second.get("custody_proof_sha3_512")
             !=row["custody_proof_sha3_512"]
        or type(second.get("lease_attempt")) is not int
        or second["lease_attempt"]<1
        or not second.get("actor_worker_id")):
        raise HTTPException(409,"HR23_ISSUANCE_CUSTODY_EVENT_INVALID")
    return True


def _public(row,*,custody_verified=False):
    return {
        "instruction_id":row["instruction_id"],
        "instruction_revision":row["instruction_revision"],
        "dossier_id":row["dossier_id"],
        "dossier_revision":row["dossier_revision"],
        "intent_id":row["intent_id"],
        "status":row["status"],
        "source_fingerprint_sha3_512":row["source_fingerprint_sha3_512"],
        "pdf_created":custody_verified,
        "document_custody_verified":custody_verified,
        "employer_signature_verified":False,"employee_signature_verified":False,
        "agreement_executed":False,"employee_admitted":False,"iam_granted":False,
        "next_action":("VERIFY_EMPLOYER_SIGNING_MANDATE" if custody_verified
            else "AUTHORIZE_PROTECTED_SOURCE_BINDING_AND_ISSUANCE_WORKER"),
    }


def _source_fingerprint(*,instruction_id,instruction_revision,dossier,proof):
    """Recompute the admitted sources on every replay/read, not just at create."""
    return _digest({
        "instruction_id":instruction_id,
        "instruction_revision":instruction_revision,
        "dossier_id":dossier["dossier_id"],
        "dossier_revision":dossier["revision"],
        "dossier_content_sha3_512":dossier["content_sha3_512"],
        "identity_claim_sha3_512":proof["claim_sha3_512"],
    })


def _verify_intent(row,event,*,instruction_id,instruction_revision,dossier,proof):
    """Reject changed terms, changed identity, stale FEI and tampered events."""
    current=_source_fingerprint(
        instruction_id=instruction_id,instruction_revision=instruction_revision,
        dossier=dossier,proof=proof,
    )
    if (row.get("source_fingerprint_sha3_512")!=current
        or row.get("dossier_id")!=dossier["dossier_id"]
        or row.get("dossier_revision")!=dossier["revision"]
        or row.get("instruction_revision")!=instruction_revision
        or event is None
        or event.get("source_fingerprint_sha3_512")!=current
        or event.get("instruction_id")!=instruction_id
        or event.get("event_type")!="DOCUMENT_ISSUANCE_INTENT_ADMITTED"
        or event.get("actor_principal_id")!=row.get("principal_id")):
        raise HTTPException(409,"HR23_ISSUANCE_SOURCE_OR_AUDIT_CHANGED")
    return current


def _read_source(actor,instruction_id,expected_instruction_revision,
                 expected_dossier_revision,session):
    # Re-verify every independently controlled source under the one snapshot.
    agreement._instruction(actor,instruction_id,expected_instruction_revision,session)
    _,dossiers,events=agreement._sources()
    dossier=dossiers.find_one({"tenant_id":TENANT,"principal_id":actor,
                               "instruction_id":instruction_id},session=session)
    if dossier is None:
        raise HTTPException(409,"HR23_ISSUANCE_DOSSIER_REQUIRED")
    agreement._check_event(dossier,events,session)
    if (dossier.get("instruction_revision")!=expected_instruction_revision
        or dossier.get("revision")!=expected_dossier_revision):
        raise HTTPException(409,"HR23_ISSUANCE_DOSSIER_STALE")
    if not agreement._legal_state(dossier,session):
        raise HTTPException(409,"HR23_ISSUANCE_LEGAL_APPROVAL_REQUIRED")
    if dossier.get("finance_review") is None or not agreement._funding_state(dossier,session):
        raise HTTPException(409,"HR23_ISSUANCE_FINANCE_RESERVATION_REQUIRED")
    proof=identity._receipt(principal_id=actor,instruction_id=instruction_id,
                            revision=expected_instruction_revision,session=session)
    return dossier,proof


@router.post("/instructions/{instruction_id}/intents",status_code=202)
def request_issuance(
    instruction_id:str,body:IssueIntent,
    idempotency_key:str|None=Header(default=None,alias="Idempotency-Key"),
    organization:TenantAuthorizationContext=Depends(founder._ORG_DECIDE),
    headcount:TenantAuthorizationContext=Depends(founder._HC_DECIDE),
):
    actor=founder._scope(organization,headcount)
    if not _FEI.fullmatch(instruction_id):
        raise HTTPException(422,"HR23_ISSUANCE_INSTRUCTION_ID_INVALID")
    if not idempotency_key or not _KEY.fullmatch(idempotency_key):
        raise HTTPException(422,"HR23_ISSUANCE_IDEMPOTENCY_KEY_REQUIRED")
    client,_,_=agreement._sources()
    intents,events=_collections()
    intents.create_index([("tenant_id",1),("instruction_id",1)],unique=True)
    events.create_index([("tenant_id",1),("intent_id",1),("revision",1)],unique=True)
    fingerprint=_digest({"tenant_id":TENANT,"principal_id":actor,
                         "instruction_id":instruction_id,
                         "instruction_revision":body.expected_instruction_revision,
                         "dossier_revision":body.expected_dossier_revision})
    key_hash=_digest({"tenant_id":TENANT,"principal_id":actor,"key":idempotency_key})

    def command(session):
        dossier,proof=_read_source(actor,instruction_id,body.expected_instruction_revision,
                                   body.expected_dossier_revision,session)
        existing=intents.find_one({"tenant_id":TENANT,"instruction_id":instruction_id},
                                  session=session)
        if existing is not None:
            if (existing["idempotency_key_sha3_512"]!=key_hash
                or existing["request_fingerprint_sha3_512"]!=fingerprint
                or existing["dossier_id"]!=dossier["dossier_id"]):
                raise HTTPException(409,"HR23_ISSUANCE_INTENT_EXISTS")
            event=events.find_one({"tenant_id":TENANT,"intent_id":existing["intent_id"],
                                   "revision":1},session=session)
            _verify_intent(
                existing,event,instruction_id=instruction_id,
                instruction_revision=body.expected_instruction_revision,
                dossier=dossier,proof=proof,
            )
            return existing,True
        source_fingerprint=_source_fingerprint(
            instruction_id=instruction_id,
            instruction_revision=body.expected_instruction_revision,
            dossier=dossier,proof=proof,
        )
        now=datetime.now(timezone.utc)
        row={"tenant_id":TENANT,"principal_id":actor,"instruction_id":instruction_id,
             "instruction_revision":body.expected_instruction_revision,
             "dossier_id":dossier["dossier_id"],
             "dossier_revision":body.expected_dossier_revision,
             "intent_id":"FAI-"+uuid4().hex.upper(),
             "status":"WAITING_PROTECTED_SOURCE_BINDINGS",
             "source_fingerprint_sha3_512":source_fingerprint,
             "request_fingerprint_sha3_512":fingerprint,
             "idempotency_key_sha3_512":key_hash,
             "created_at":now,"updated_at":now}
        intents.insert_one(row,session=session)
        events.insert_one({"tenant_id":TENANT,"intent_id":row["intent_id"],
                           "revision":1,"instruction_id":instruction_id,
                           "event_type":"DOCUMENT_ISSUANCE_INTENT_ADMITTED",
                           "actor_principal_id":actor,
                           "source_fingerprint_sha3_512":source_fingerprint,
                           "occurred_at":now},session=session)
        return row,False

    record,replayed=agreement._run(client,command)
    return {"schema":"WILSY-HR23-DOCUMENT-ISSUANCE-INTENT/V1",
            "tenant_id":TENANT,"record":_public(record),"replayed":replayed}


@router.get("/instructions/{instruction_id}/intents")
def read_issuance(
    instruction_id:str,
    organization:TenantAuthorizationContext=Depends(founder._ORG_READ),
    headcount:TenantAuthorizationContext=Depends(founder._HC_READ),
):
    actor=founder._scope(organization,headcount)
    if not _FEI.fullmatch(instruction_id):
        raise HTTPException(422,"HR23_ISSUANCE_INSTRUCTION_ID_INVALID")
    client,_,_=agreement._sources()
    intents,events=_collections()
    def inspect(session):
        row=intents.find_one({"tenant_id":TENANT,"principal_id":actor,
                              "instruction_id":instruction_id},session=session)
        if row is None:
            raise HTTPException(404,"HR23_ISSUANCE_INTENT_NOT_FOUND")
        dossier,proof=_read_source(actor,instruction_id,row["instruction_revision"],
                                    row["dossier_revision"],session)
        event=events.find_one({"tenant_id":TENANT,"intent_id":row["intent_id"],
                               "revision":1},session=session)
        _verify_intent(
            row,event,instruction_id=instruction_id,
            instruction_revision=row["instruction_revision"],
            dossier=dossier,proof=proof,
        )
        return _public(row,custody_verified=_custody_verified(row,events,session))
    return {"schema":"WILSY-HR23-DOCUMENT-ISSUANCE-INTENT/V1",
            "tenant_id":TENANT,"record":agreement._run(client,inspect)}


__all__=["VERSION","router"]

# ARTIFACT: tools/eos/api/founder_agreement_document_issuance_router.py
# VERSION: v1.0.1-SOVEREIGN-ISSUANCE-INTENT
# AUTHORITY BOUNDARY: Source-admitted intent only; protected worker separate.
# TENANT POSTURE: Exact employer tenant and FEI principal.
# FAIL-CLOSED POSTURE: Missing source/audit denies issuance claim.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
