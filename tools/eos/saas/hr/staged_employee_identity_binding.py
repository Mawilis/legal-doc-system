"""TITLE: WILSY EOS staged employee identity-binding authority.
VERSION: v1.0.0-STAGED-EMPLOYEE-IDENTITY-BINDING
AUTHORITY: Non-active employee identity staging and independent signed-proof verification.
EPITOME: Verify issuer-signed employee identity before employee creation without requiring an active employee record.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/staged_employee_identity_binding.py
COLLABORATION / OWNERSHIP: WILSY EOS HR lifecycle, IAM and security owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: Adds staged employee subject binding with current candidate IAM, independent issuer accreditation and maker/checker proof.
COMPLIANCE: POPIA section 19; GDPR Article 32; ECT Act.
SECURITY / PRIVACY POSTURE: Stores opaque evidence references and cryptographic fingerprints, never raw ID documents.
TENANT BOUNDARY: Exact tenant/candidate/principal/employee binding.
AUTHORITY BOUNDARY: Verified identity only; creates no employee, IAM, membership or employment.
TRANSACTION BOUNDARY: Caller-owned Mongo transaction.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from __future__ import annotations
from datetime import datetime, timezone
from hashlib import sha3_512
from typing import Any
import re
from pymongo import ASCENDING, ReturnDocument
from pymongo.errors import DuplicateKeyError, PyMongoError

from tools.eos.auth.principal_authority_repository import PrincipalAuthorityRepository
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_membership_repository import TenantMembershipRepository
from tools.eos.auth.tenant_membership import TenantMembershipStatus
from tools.eos.workforce.service.employee_identity_signature_verifier import (
    verify_employee_identity_attestation, EmployeeIdentityProofDenied,
)
from tools.eos.workforce.service.identity_issuer_accreditation_currentness import (
    require_current_identity_issuer_accreditation, IdentityIssuerAccreditationDenied,
)

COLLECTION="hr_employee_admission_staged_bindings"
EVENTS="hr_employee_admission_staged_binding_events"
EVIDENCE="hr_employee_identity_verification_receipts"
TRUST="hr_employee_identity_issuer_trust"
ENROLLMENTS="hr_offer_candidate_portal_session_enrollments"

class StagedEmployeeBindingError(RuntimeError):
    def __init__(self, code: str):
        self.code=code
        super().__init__(code)

def _id(v: Any, label: str) -> str:
    if not isinstance(v,str) or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}",v) is None:
        raise StagedEmployeeBindingError(f"STAGED_EMPLOYEE_BINDING_{label}_INVALID")
    return v

def _tx(session: Any) -> None:
    marker=getattr(session,"in_transaction",None)
    if not (marker() if callable(marker) else marker):
        raise StagedEmployeeBindingError("STAGED_EMPLOYEE_BINDING_TRANSACTION_REQUIRED")

def ensure_indexes(current: Any, events: Any) -> None:
    current.create_index([("tenant_id",ASCENDING),("employee_id",ASCENDING)],unique=True,name="uq_staged_employee_identity")
    current.create_index([("tenant_id",ASCENDING),("principal_id",ASCENDING)],unique=True,name="uq_staged_principal_identity")
    events.create_index([("tenant_id",ASCENDING),("event_id",ASCENDING)],unique=True,name="uq_staged_employee_binding_event")

def stage_employee_identity_binding(*, current: Any, events: Any, database: Any,
    tenant_id: str, candidate_id: str, employee_id: str, principal_id: str,
    evidence_reference: str, maker_principal_id: str, session: Any,
    now: datetime | None = None) -> dict[str,Any]:
    """Create a non-admissible stage record; no employee document is required."""
    _tx(session)
    tenant,candidate,employee,principal,reference,maker=(
        _id(tenant_id,"TENANT"),_id(candidate_id,"CANDIDATE"),_id(employee_id,"EMPLOYEE"),
        _id(principal_id,"PRINCIPAL"),_id(evidence_reference,"EVIDENCE_REFERENCE"),
        _id(maker_principal_id,"MAKER"))
    instant=now or datetime.now(timezone.utc)
    if not isinstance(instant,datetime) or instant.tzinfo is None or instant.utcoffset() is None:
        raise StagedEmployeeBindingError("STAGED_EMPLOYEE_BINDING_TIME_INVALID")
    enrollment=database[ENROLLMENTS].find_one({"tenant_id":tenant,"candidate_id":candidate,
        "principal_id":principal,"role":"CANDIDATE","state":"ACTIVE","approval_state":"APPROVED",
        "revoked_at":None,"valid_from":{"$lte":instant},"valid_until":{"$gt":instant}},session=session)
    if (not isinstance(enrollment,dict)
        or not isinstance(enrollment.get("enrolled_by_principal_id"),str)
        or not isinstance(enrollment.get("approved_by_principal_id"),str)
        or enrollment["enrolled_by_principal_id"]==enrollment["approved_by_principal_id"]
        or principal in {enrollment["enrolled_by_principal_id"],enrollment["approved_by_principal_id"]}
        or not isinstance(enrollment.get("subject_binding_sha3_512"),str)
        or not re.fullmatch(r"[0-9a-f]{128}",enrollment["subject_binding_sha3_512"])
        or not isinstance(enrollment.get("enrollment_evidence_sha3_512"),str)
        or not re.fullmatch(r"[0-9a-f]{128}",enrollment["enrollment_evidence_sha3_512"])):
        raise StagedEmployeeBindingError("STAGED_EMPLOYEE_BINDING_CANDIDATE_ENROLLMENT_NOT_CURRENT")
    principal_authority=PrincipalAuthorityRepository.get(principal,database["principal_authorities"],session=session)
    membership=TenantMembershipRepository.resolve(principal,tenant,database["tenant_memberships"],session=session)
    if principal_authority.status is not PrincipalStatus.ACTIVE or membership.status is not TenantMembershipStatus.ACTIVE:
        raise StagedEmployeeBindingError("STAGED_EMPLOYEE_BINDING_CANDIDATE_IAM_NOT_ACTIVE")
    evidence=database[EVIDENCE].find_one({"tenant_id":tenant,"employee_id":employee,
        "principal_id":principal,"evidence_reference":reference,"status":"VERIFIED"},
        {"_id":0,"claim":1,"issuer_id":1},session=session)
    if not isinstance(evidence,dict) or not isinstance(evidence.get("claim"),dict):
        raise StagedEmployeeBindingError("STAGED_EMPLOYEE_BINDING_INDEPENDENT_EVIDENCE_REQUIRED")
    claim=evidence["claim"]
    if claim.get("tenant_id")!=tenant or claim.get("employee_id")!=employee or claim.get("principal_id")!=principal:
        raise StagedEmployeeBindingError("STAGED_EMPLOYEE_BINDING_PROOF_SUBJECT_MISMATCH")
    row={"tenant_id":tenant,"candidate_id":candidate,"employee_id":employee,"principal_id":principal,
         "evidence_reference":reference,"status":"SUBMITTED","revision":1,
         "maker_principal_id":maker,"checker_principal_id":None,
         "created_at":instant,"verified_at":None,"evidence_fingerprint":None,
         "issuer_id":claim.get("issuer_id"),"trust_key_id":claim.get("trust_key_id"),
         "proof_expires_at":claim.get("expires_at")}
    try:
        current.insert_one(row,session=session)
        events.insert_one({"tenant_id":tenant,"event_id":f"{employee}:SUBMITTED",
            "action":"STAGED_IDENTITY_BINDING_SUBMITTED","candidate_id":candidate,
            "employee_id":employee,"principal_id":principal,"actor_principal_id":maker,
            "occurred_at":instant},session=session)
    except DuplicateKeyError as error:
        raise StagedEmployeeBindingError("STAGED_EMPLOYEE_BINDING_ALREADY_EXISTS") from error
    except PyMongoError as error:
        raise StagedEmployeeBindingError("STAGED_EMPLOYEE_BINDING_WRITE_FAILED") from error
    return {k:v for k,v in row.items() if k not in {"_id","evidence_reference","proof_expires_at"}}

def verify_staged_employee_identity_binding(*, current: Any, events: Any, database: Any,
    tenant_id: str, employee_id: str, checker_principal_id: str,
    session: Any, now: datetime | None = None) -> dict[str,Any]:
    """Independent checker re-reads protected issuer evidence and approves binding."""
    _tx(session)
    tenant,employee,checker=(_id(tenant_id,"TENANT"),_id(employee_id,"EMPLOYEE"),_id(checker_principal_id,"CHECKER"))
    instant=now or datetime.now(timezone.utc)
    row=current.find_one({"tenant_id":tenant,"employee_id":employee,"status":"SUBMITTED","revision":1},session=session)
    if not isinstance(row,dict): raise StagedEmployeeBindingError("STAGED_EMPLOYEE_BINDING_NOT_CURRENT")
    if checker in {row["maker_principal_id"],row["principal_id"]}:
        raise StagedEmployeeBindingError("STAGED_EMPLOYEE_BINDING_INDEPENDENCE_REQUIRED")
    principal=PrincipalAuthorityRepository.get(row["principal_id"],database["principal_authorities"],session=session)
    membership=TenantMembershipRepository.resolve(row["principal_id"],tenant,database["tenant_memberships"],session=session)
    enrollment=database[ENROLLMENTS].find_one({"tenant_id":tenant,"candidate_id":row["candidate_id"],
        "principal_id":row["principal_id"],"role":"CANDIDATE","state":"ACTIVE","approval_state":"APPROVED",
        "revoked_at":None,"valid_from":{"$lte":instant},"valid_until":{"$gt":instant}},session=session)
    if (principal.status is not PrincipalStatus.ACTIVE or membership.status is not TenantMembershipStatus.ACTIVE
        or not isinstance(enrollment,dict)
        or not isinstance(enrollment.get("enrolled_by_principal_id"),str)
        or not isinstance(enrollment.get("approved_by_principal_id"),str)
        or enrollment["enrolled_by_principal_id"]==enrollment["approved_by_principal_id"]
        or row["principal_id"] in {enrollment["enrolled_by_principal_id"],enrollment["approved_by_principal_id"]}
        or not isinstance(enrollment.get("subject_binding_sha3_512"),str)
        or not re.fullmatch(r"[0-9a-f]{128}",enrollment["subject_binding_sha3_512"])
        or not isinstance(enrollment.get("enrollment_evidence_sha3_512"),str)
        or not re.fullmatch(r"[0-9a-f]{128}",enrollment["enrollment_evidence_sha3_512"])):
        raise StagedEmployeeBindingError("STAGED_EMPLOYEE_BINDING_SUBJECT_NOT_CURRENT")
    evidence=database[EVIDENCE].find_one({"tenant_id":tenant,"employee_id":employee,
        "principal_id":row["principal_id"],"evidence_reference":row["evidence_reference"],"status":"VERIFIED"},
        {"_id":0,"claim":1,"signature_base64":1,"issuer_id":1},session=session)
    if not isinstance(evidence,dict) or not isinstance(evidence.get("claim"),dict):
        raise StagedEmployeeBindingError("STAGED_EMPLOYEE_BINDING_EVIDENCE_UNAVAILABLE")
    claim=evidence["claim"]
    trust=database[TRUST].find_one({"tenant_id":tenant,"issuer_id":evidence.get("issuer_id"),
        "trust_key_id":claim.get("trust_key_id"),"status":"APPROVED"},session=session)
    try:
        require_current_identity_issuer_accreditation(database=database,session=session,
            tenant_id=tenant,trust=trust,observed_at=instant,
            prohibited_principals=(checker,row["maker_principal_id"],row["principal_id"]))
        fingerprint=verify_employee_identity_attestation(
            claim=claim,signature_base64=evidence.get("signature_base64"),trust=trust,
            tenant_id=tenant,employee_id=employee,principal_id=row["principal_id"],
            evidence_reference=row["evidence_reference"],checker_principal_id=checker,
            maker_principal_id=row["maker_principal_id"],now=instant)
    except (IdentityIssuerAccreditationDenied,EmployeeIdentityProofDenied) as error:
        raise StagedEmployeeBindingError("STAGED_EMPLOYEE_BINDING_SIGNED_PROOF_DENIED") from error
    updated=current.find_one_and_update({"_id":row["_id"],"status":"SUBMITTED","revision":1},
        {"$set":{"status":"VERIFIED","checker_principal_id":checker,
            "verified_at":instant,"evidence_fingerprint":fingerprint,
            "issuer_id":claim["issuer_id"],"trust_key_id":claim["trust_key_id"],
            "proof_expires_at":datetime.fromisoformat(claim["expires_at"].replace("Z","+00:00"))},
         "$inc":{"revision":1}},return_document=ReturnDocument.AFTER,session=session)
    if updated is None: raise StagedEmployeeBindingError("STAGED_EMPLOYEE_BINDING_REVISION_CONFLICT")
    events.insert_one({"tenant_id":tenant,"event_id":f"{employee}:VERIFIED",
        "action":"STAGED_IDENTITY_BINDING_VERIFIED","candidate_id":row["candidate_id"],
        "employee_id":employee,"principal_id":row["principal_id"],"actor_principal_id":checker,
        "evidence_fingerprint":fingerprint,"occurred_at":instant},session=session)
    return {k:v for k,v in updated.items() if k not in {"_id","evidence_reference","proof_expires_at"}}

__all__=["COLLECTION","EVENTS","StagedEmployeeBindingError","ensure_indexes",
         "stage_employee_identity_binding","verify_staged_employee_identity_binding"]
# ARTIFACT: tools/eos/saas/hr/staged_employee_identity_binding.py
# VERSION: v1.0.0-STAGED-EMPLOYEE-IDENTITY-BINDING
# AUTHORITY BOUNDARY: Pre-employee signed identity proof only; no employment admission.
# TENANT POSTURE: Exact candidate, employee and principal binding.
# FAIL-CLOSED POSTURE: Missing current candidate IAM or independently accredited issuer denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
