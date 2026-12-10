"""TITLE: WILSY EOS employer-authorized employee admission command.
VERSION: v1.0.0-EMPLOYER-AUTHORIZED-EMPLOYEE-ADMISSION
AUTHORITY: Explicit employer admission after signed offer and verified identity.
EPITOME: Consume accepted offer, approved requisition, staged identity, candidate IAM and headcount slot in one governed transaction.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/employee_admission_command.py
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: Adds independent employer authorization, current signed-offer admission, staged binding, atomic headcount reservation, employee write and tenant_employee business capacity.
COMPLIANCE: POPIA section 19; GDPR Article 32; ECT Act.
SECURITY / PRIVACY POSTURE: Employee PII comes only from protected profile resolver; no browser-supplied employee document.
TENANT BOUNDARY: Exact WILSY employer tenant and tenant-scoped offer/requisition/candidate/employee records.
AUTHORITY BOUNDARY: Offer acceptance is necessary but never sufficient; admission requires current independent employer IAM.
TRANSACTION BOUNDARY: Caller-owned Mongo transaction across every read and write.
FINANCIAL AUTHORITY BOUNDARY: No payroll, compensation, banking, payment or settlement execution.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha3_512
import json, re
from typing import Any, Mapping

from pymongo import ASCENDING, ReturnDocument
from pymongo.errors import DuplicateKeyError, PyMongoError

from tools.eos.auth.tenant_authorization import authorize_tenant_operation, TenantAuthorizationDecision, TenantAuthorizationReason
from tools.eos.auth.tenant_business_role import TenantBusinessRoleAuthority, TenantBusinessRoleStatus
from tools.eos.auth.tenant_business_role_repository import TenantBusinessRoleRepository
from tools.eos.saas.domain.employee import EmployeeEntity
from tools.eos.saas.domain.hiring_lifecycle import OfferStatus
from tools.eos.saas.domain.headcount_requisition import RequisitionStatus
from tools.eos.saas.hr.hiring_lifecycle_registry import HiringLifecycleRegistry
from tools.eos.saas.hr.headcount_requisition_registry import HeadcountRequisitionRegistry
from tools.eos.auth.principal_authority_repository import PrincipalAuthorityRepository
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_membership_repository import TenantMembershipRepository
from tools.eos.auth.tenant_membership import TenantMembershipStatus
from tools.eos.saas.hr.candidate_capacity_registry import CandidateCapacityRegistry
from tools.eos.saas.hr.staged_employee_identity_binding import COLLECTION as STAGED_BINDINGS
from tools.eos.workforce.service.employee_identity_signature_verifier import verify_employee_identity_attestation, EmployeeIdentityProofDenied
from tools.eos.workforce.service.identity_issuer_accreditation_currentness import require_current_identity_issuer_accreditation, IdentityIssuerAccreditationDenied

SLOT_COLLECTION="hr_employee_admission_headcount_counters"
SLOT_EVENTS="hr_employee_admission_headcount_events"
ADMISSION_EVENTS="hr_employee_admission_events"
ENROLLMENTS="hr_offer_candidate_portal_session_enrollments"
BINDINGS="hr_employee_principal_bindings"
EMPLOYEES="employees"
EMPLOYEE_BUSINESS_ROLE="tenant_employee"
EMPLOYER_OPERATION="platform_employer_employee_admission_create"
EMPLOYER_PERMISSION="platform_employer:employee_admission:create"
REQUIRED_EMPLOYER_BUSINESS_ROLE="tenant_hr_director"
REQUIRED_AUTHORIZATION_ROLE="PLATFORM_EMPLOYEE_ADMISSION_OFFICER"

class EmployeeAdmissionError(RuntimeError):
    def __init__(self, code: str):
        self.code=code
        super().__init__(code)

@dataclass(frozen=True,slots=True)
class EmployeeAdmissionReceipt:
    tenant_id: str
    candidate_id: str
    principal_id: str
    employee_id: str
    offer_id: str
    requisition_id: str
    employee_revision: int
    admitted_at: datetime
    business_role: str

def _id(value: Any,label: str) -> str:
    if not isinstance(value,str) or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}",value) is None:
        raise EmployeeAdmissionError(f"EMPLOYEE_ADMISSION_{label}_INVALID")
    return value

def _tx(session: Any) -> None:
    marker=getattr(session,"in_transaction",None)
    if not (marker() if callable(marker) else marker):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_TRANSACTION_REQUIRED")

def ensure_indexes(database: Any) -> None:
    database[SLOT_COLLECTION].create_index([("tenant_id",ASCENDING),("requisition_id",ASCENDING)],unique=True,name="uq_employee_admission_headcount_counter")
    database[SLOT_EVENTS].create_index([("tenant_id",ASCENDING),("event_id",ASCENDING)],unique=True,name="uq_employee_admission_slot_event")
    database[ADMISSION_EVENTS].create_index([("tenant_id",ASCENDING),("idempotency_key",ASCENDING)],unique=True,name="uq_employee_admission_idempotency")
    database[ADMISSION_EVENTS].create_index([("tenant_id",ASCENDING),("employee_id",ASCENDING)],unique=True,name="uq_employee_admission_employee")
    database[EMPLOYEES].create_index([("tenantId",ASCENDING),("employeeId",ASCENDING)],unique=True,name="uq_employee_tenant_employee_id")
    database[BINDINGS].create_index([("tenant_id",ASCENDING),("employee_id",ASCENDING)],unique=True,name="uq_employee_binding_tenant_employee")
    database[BINDINGS].create_index([("tenant_id",ASCENDING),("principal_id",ASCENDING)],unique=True,name="uq_employee_binding_tenant_principal")
    TenantBusinessRoleRepository.ensure_multi_capacity_indexes(database)

def _reserve_headcount(database: Any, *, tenant: str, requisition_id: str,
                       headcount: int, employee_id: str, session: Any) -> None:
    counters=database[SLOT_COLLECTION]
    row=counters.find_one({"tenant_id":tenant,"requisition_id":requisition_id},session=session)
    if row is None:
        try:
            counters.insert_one({"tenant_id":tenant,"requisition_id":requisition_id,
                "headcount":headcount,"reserved_count":0,"revision":0},session=session)
        except DuplicateKeyError as error:
            raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_HEADCOUNT_COUNTER_RACE") from error
        row=counters.find_one({"tenant_id":tenant,"requisition_id":requisition_id},session=session)
    if not isinstance(row,dict) or row.get("headcount")!=headcount or type(row.get("reserved_count")) is not int:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_HEADCOUNT_COUNTER_CORRUPT")
    changed=counters.find_one_and_update(
        {"tenant_id":tenant,"requisition_id":requisition_id,"headcount":headcount,
         "$expr":{"$lt":["$reserved_count","$headcount"]}},
        {"$inc":{"reserved_count":1,"revision":1}},return_document=ReturnDocument.AFTER,session=session)
    if changed is None: raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_HEADCOUNT_EXHAUSTED")
    database[SLOT_EVENTS].insert_one({"tenant_id":tenant,"event_id":f"{requisition_id}:{employee_id}",
        "requisition_id":requisition_id,"employee_id":employee_id,
        "action":"HEADCOUNT_SLOT_RESERVED","reserved_count":changed["reserved_count"],
        "headcount":headcount,"occurred_at":datetime.now(timezone.utc)},session=session)

def admit_employee(*, database: Any, session: Any, tenant_id: str,
    candidate_id: str, principal_id: str, employee_id: str, offer_id: str,
    requisition_id: str, actor_principal_id: str, idempotency_key: str,
    hiring_registry: HiringLifecycleRegistry,
    headcount_registry: HeadcountRequisitionRegistry,
    candidate_capacity: CandidateCapacityRegistry,
    employee_profile_source: Any,
    principal_repository: Any, membership_repository: Any,
    role_assignment_repository: Any, business_role_repository: Any,
    now: datetime | None = None) -> EmployeeAdmissionReceipt:
    """Employer admission; all evidence, capacity, identity, employee and IAM writes are atomic."""
    _tx(session)
    tenant,candidate,principal,employee,offer_key,req,actor=(
        _id(tenant_id,"TENANT"),_id(candidate_id,"CANDIDATE"),_id(principal_id,"PRINCIPAL"),
        _id(employee_id,"EMPLOYEE"),_id(offer_id,"OFFER"),_id(requisition_id,"REQUISITION"),
        _id(actor_principal_id,"ACTOR"))
    key=_id(idempotency_key,"IDEMPOTENCY_KEY")
    instant=now or datetime.now(timezone.utc)
    if not isinstance(instant,datetime) or instant.tzinfo is None or instant.utcoffset() is None:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_TIME_INVALID")
    prior=database[ADMISSION_EVENTS].find_one({"tenant_id":tenant,"idempotency_key":key},session=session)
    if prior is not None:
        if prior.get("candidate_id")!=candidate or prior.get("principal_id")!=principal or prior.get("employee_id")!=employee or prior.get("offer_id")!=offer_key:
            raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_DIVERGENT_REPLAY")
        return EmployeeAdmissionReceipt(tenant,candidate,principal,employee,offer_key,req,
            prior["employee_revision"],prior["occurred_at"],EMPLOYEE_BUSINESS_ROLE)
    # Current employer IAM is composed here, not accepted as a browser assertion.
    decision=authorize_tenant_operation(principal_id=actor,tenant_id=tenant,
        permission_id=EMPLOYER_PERMISSION,operation=EMPLOYER_OPERATION,
        principal_repository=principal_repository,membership_repository=membership_repository,
        role_assignment_repository=role_assignment_repository,
        business_role_repository=business_role_repository,session=session,
        selected_business_role=REQUIRED_EMPLOYER_BUSINESS_ROLE)
    if (not isinstance(decision,TenantAuthorizationDecision) or not decision.authorized
        or decision.reason is not TenantAuthorizationReason.AUTHORIZED
        or decision.business_role!=REQUIRED_EMPLOYER_BUSINESS_ROLE
        or decision.authorization_role!=REQUIRED_AUTHORIZATION_ROLE):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_EMPLOYER_AUTHORIZATION_DENIED")
    if actor==principal: raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_SELF_ADMISSION_DENIED")
    offer=hiring_registry.get_offer(tenant_id=tenant,offer_id=offer_key,session=session)
    if (offer.status is not OfferStatus.ACCEPTED or offer.acceptance is None
        or offer.tenant_id!=tenant or offer.candidate_id!=candidate
        or offer.requisition_id!=req or offer.acceptance.accepted_at>=offer.terms.expires_at
        or offer.acceptance.accepted_at>instant
        or actor in {offer.prepared_by_principal_id, offer.decision.actor_principal_id}):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_SIGNED_ACCEPTED_OFFER_REQUIRED")
    requisition=headcount_registry.get(tenant_id=tenant,requisition_id=req,session=session)
    if (requisition.status is not RequisitionStatus.APPROVED
        or requisition.tenant_id!=tenant
        or requisition.position_title!=offer.terms.position_title
        or requisition.employment_type!=offer.terms.employment_type
        or requisition.work_location!=offer.terms.work_location
        or actor in {requisition.requested_by_principal_id, requisition.submitted_by_principal_id, requisition.approval.actor_principal_id}):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_APPROVED_HEADCOUNT_MISMATCH")
    enrollment=database[ENROLLMENTS].find_one({"tenant_id":tenant,"candidate_id":candidate,
        "principal_id":principal,"role":"CANDIDATE","state":"ACTIVE","approval_state":"APPROVED",
        "revoked_at":None,"valid_until":{"$gt":instant}},session=session)
    if not isinstance(enrollment,dict): raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_CANDIDATE_ENROLLMENT_NOT_CURRENT")
    principal_state=PrincipalAuthorityRepository.get(principal,database["principal_authorities"],session=session)
    membership=TenantMembershipRepository.resolve(principal,tenant,database["tenant_memberships"],session=session)
    if principal_state.status is not PrincipalStatus.ACTIVE or membership.status is not TenantMembershipStatus.ACTIVE:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_CANDIDATE_IAM_NOT_ACTIVE")
    staged=database[STAGED_BINDINGS].find_one({"tenant_id":tenant,"candidate_id":candidate,
        "employee_id":employee,"principal_id":principal,"status":"VERIFIED",
        "checker_principal_id":{"$ne":actor},"maker_principal_id":{"$ne":actor},
        "proof_expires_at":{"$gt":instant}},session=session)
    if not isinstance(staged,dict) or not isinstance(staged.get("evidence_fingerprint"),str) or len(staged["evidence_fingerprint"])!=128:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_VERIFIED_STAGED_IDENTITY_REQUIRED")
    # Re-read and re-verify the issuer proof at admission time: staging is not
    # a perpetual trust assertion and accreditation may have been revoked.
    proof=database["hr_employee_identity_verification_receipts"].find_one({
        "tenant_id":tenant,"employee_id":employee,"principal_id":principal,
        "evidence_reference":staged["evidence_reference"],"status":"VERIFIED"},
        {"_id":0,"claim":1,"signature_base64":1,"issuer_id":1},session=session)
    if not isinstance(proof,dict) or not isinstance(proof.get("claim"),dict):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_IDENTITY_PROOF_UNAVAILABLE")
    claim=proof["claim"]
    trust=database["hr_employee_identity_issuer_trust"].find_one({
        "tenant_id":tenant,"issuer_id":proof.get("issuer_id"),
        "trust_key_id":claim.get("trust_key_id"),"status":"APPROVED"},session=session)
    try:
        require_current_identity_issuer_accreditation(database=database,session=session,
            tenant_id=tenant,trust=trust,observed_at=instant,
            prohibited_principals=(actor,staged["maker_principal_id"],staged["checker_principal_id"],principal))
        current_identity_fingerprint=verify_employee_identity_attestation(
            claim=claim,signature_base64=proof.get("signature_base64"),trust=trust,
            tenant_id=tenant,employee_id=employee,principal_id=principal,
            evidence_reference=staged["evidence_reference"],
            checker_principal_id=staged["checker_principal_id"],
            maker_principal_id=staged["maker_principal_id"],now=instant)
    except (IdentityIssuerAccreditationDenied,EmployeeIdentityProofDenied) as error:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_IDENTITY_PROOF_NO_LONGER_CURRENT") from error
    if current_identity_fingerprint != staged["evidence_fingerprint"]:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_IDENTITY_PROOF_FINGERPRINT_CHANGED")
    # Only the protected HR profile source may supply PII and employment particulars.
    resolver=getattr(employee_profile_source,"resolve_employee_profile",None)
    if not callable(resolver): raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_PROFILE_SOURCE_INVALID")
    try: profile=resolver(tenant_id=tenant,candidate_id=candidate,principal_id=principal,session=session)
    except Exception as error: raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_PROFILE_SOURCE_UNAVAILABLE") from error
    if not isinstance(profile,Mapping): raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_PROFILE_INVALID")
    try: entity=EmployeeEntity.from_dict(dict(profile))
    except Exception as error: raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_PROFILE_INVALID") from error
    if (entity.employeeId!=employee or entity.tenantId!=tenant or entity.isActive is not False
        or entity.deletedAt is not None or entity.jobTitle!=offer.terms.position_title
        or entity.employmentType!=offer.terms.employment_type or entity.workLocation!=offer.terms.work_location
        or entity.basicSalary != offer.terms.gross_compensation_minor / 100
        or entity.salaryCurrency != offer.terms.currency or entity.payFrequency != offer.terms.pay_frequency):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_PROFILE_OFFER_MISMATCH")
    # Headcount slot is reserved atomically under the approved requisition's exact limit.
    _reserve_headcount(database,tenant=tenant,requisition_id=req,
        headcount=requisition.headcount,employee_id=employee,session=session)
    employee_doc=entity.to_dict()
    employee_doc.update({"tenantId":tenant,"employeeId":employee,"isActive":True,
        "metadata":{**(employee_doc.get("metadata") or {}),
        "admission_source":"SIGNED_ACCEPTED_OFFER","offer_id":offer_key,
        "requisition_id":req,"candidate_id":candidate,"principal_id":principal,
        "admission_authorized_by":actor,"identity_evidence_fingerprint":staged["evidence_fingerprint"]},
        "createdAt":instant.isoformat(),"updatedAt":instant.isoformat()})
    try: database[EMPLOYEES].insert_one(employee_doc,session=session)
    except DuplicateKeyError as error: raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_EMPLOYEE_ALREADY_EXISTS") from error
    employee_doc.setdefault("employment", {})["status"] = "ACTIVE"
    employee_doc["employment"]["hireDate"] = offer.terms.start_date.isoformat()
    # Promote the verified staged binding into the canonical binding source only
    # after the active employee record has been created in this same transaction.
    database[BINDINGS].insert_one({
        "tenant_id":tenant,"employee_id":employee,"principal_id":principal,"status":"VERIFIED",
        "verification_reference":staged["evidence_reference"],"verified_by":staged["checker_principal_id"],
        "created_by":staged["maker_principal_id"],"revision":1,
        "effective_from":instant.date().isoformat(),"effective_until":None,
        "verified_at":staged["verified_at"],"evidence_fingerprint":staged["evidence_fingerprint"],
        "proof_expires_at":staged["proof_expires_at"],"proof_issuer_id":staged["issuer_id"],
        "trust_key_id":staged["trust_key_id"],"staged_binding_id":str(staged["_id"]),
        "admitted_by":actor,"admitted_at":instant,
    },session=session)
    # Business-role fact is separate from authorization-role possession. The
    # candidate's existing ACTIVE membership is retained; no generic invitation.
    business_role=TenantBusinessRoleAuthority(principal,tenant,EMPLOYEE_BUSINESS_ROLE,
        TenantBusinessRoleStatus.ACTIVE,0,instant,None)
    try:
        TenantBusinessRoleRepository.record_capacity_revision(
            business_role,None,database,session=session)
    except Exception as error:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_BUSINESS_ROLE_ISSUANCE_FAILED") from error
    if not callable(getattr(candidate_capacity,"release_candidate_capacity",None)):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_CANDIDATE_CAPACITY_AUTHORITY_REQUIRED")
    try:
        candidate_capacity.release_candidate_capacity(tenant_id=tenant,candidate_id=candidate,
            principal_id=principal,employee_id=employee,session=session)
    except Exception as error:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_CANDIDATE_CAPACITY_CONVERSION_FAILED") from error
    event={"tenant_id":tenant,"idempotency_key":key,"candidate_id":candidate,"principal_id":principal,
        "employee_id":employee,"offer_id":offer_key,"requisition_id":req,
        "employee_revision":1,"actor_principal_id":actor,"identity_evidence_fingerprint":staged["evidence_fingerprint"],
        "offer_acceptance_fingerprint":offer.acceptance.evidence_fingerprint,
        "business_role":EMPLOYEE_BUSINESS_ROLE,"occurred_at":instant,
        "fingerprint":sha3_512(json.dumps({"tenant":tenant,"candidate":candidate,"principal":principal,
            "employee":employee,"offer":offer_key,"requisition":req,"actor":actor,
            "identity":staged["evidence_fingerprint"],"acceptance":offer.acceptance.evidence_fingerprint},
            sort_keys=True,separators=(",",":")).encode()).hexdigest()}
    database[ADMISSION_EVENTS].insert_one(event,session=session)
    # The staged binding is consumed; it remains auditable without becoming reusable.
    database[STAGED_BINDINGS].update_one({"_id":staged["_id"],"status":"VERIFIED"},
        {"$set":{"status":"CONSUMED","admitted_at":instant,"admitted_by":actor},
         "$inc":{"revision":1}},session=session)
    return EmployeeAdmissionReceipt(tenant,candidate,principal,employee,offer_key,req,1,instant,EMPLOYEE_BUSINESS_ROLE)

__all__=["EmployeeAdmissionError","EmployeeAdmissionReceipt","ensure_indexes","admit_employee"]
# ARTIFACT: tools/eos/saas/hr/employee_admission_command.py
# VERSION: v1.0.0-EMPLOYER-AUTHORIZED-EMPLOYEE-ADMISSION
# AUTHORITY BOUNDARY: Exact employer IAM + accepted offer + approved headcount + verified staged identity.
# TENANT POSTURE: Exact WILSY company tenant; one employee per candidate/principal.
# FAIL-CLOSED POSTURE: Missing any current source or capacity denies the complete transaction.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
