"""TITLE: WILSY EOS employer-authorized employee admission command.
VERSION: v1.0.0-EMPLOYER-EMPLOYEE-ADMISSION
AUTHORITY: Explicit employer admission after accepted offer and independently verified identity.
EPITOME: Transactionally reserves approved headcount, creates canonical employee, grants only EMPLOYEE role and records immutable admission evidence.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/employer_employee_admission.py
COLLABORATION / OWNERSHIP: WILSY EOS HR lifecycle, IAM and security owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: First distinct employer admission command; no offer acceptance side effect or generic invitation path.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Employer supplies complete employee source record; identity documents remain outside this command.
TENANT BOUNDARY: Exact WILSY employer tenant across offer, candidate, principal, requisition and employee.
AUTHORITY BOUNDARY: Requires caller's canonical employer authorization and a distinct checker from offer/identity actors.
TRANSACTION BOUNDARY: One caller-owned Mongo transaction across all sources, slot reservation, employee, IAM and audit.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any, Mapping
import re
import json
from hashlib import sha3_512
from decimal import Decimal, InvalidOperation
from pymongo import ASCENDING, ReturnDocument
from pymongo.errors import DuplicateKeyError

from tools.eos.saas.domain.employee import EmployeeEntity
from tools.eos.saas.domain.headcount_requisition import RequisitionStatus
from tools.eos.saas.domain.hiring_lifecycle import OfferStatus
from tools.eos.saas.hr.hiring_lifecycle_registry import HiringLifecycleRegistry
from tools.eos.saas.hr.headcount_requisition_registry import HeadcountRequisitionRegistry
from tools.eos.auth.principal_authority_repository import PrincipalAuthorityRepository
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_membership_repository import TenantMembershipRepository
from tools.eos.auth.tenant_membership import TenantMembershipStatus
from tools.eos.auth.role_assignment import RoleAssignmentAuthority, RoleAssignmentStatus
from tools.eos.auth.role_assignment_repository import RoleAssignmentRepository
from tools.eos.auth.tenant_business_role import TenantBusinessRoleAuthority, TenantBusinessRoleStatus
from tools.eos.auth.tenant_business_role_repository import TenantBusinessRoleRepository
from tools.eos.saas.hr.candidate_enrollment_registry import CandidateEnrollmentRegistry
from tools.eos.workforce.service.employee_identity_signature_verifier import verify_employee_identity_attestation, EmployeeIdentityProofDenied
from tools.eos.workforce.service.identity_issuer_accreditation_currentness import require_current_identity_issuer_accreditation, IdentityIssuerAccreditationDenied

EMPLOYEES="employees"
SLOTS="hr_employee_admission_headcount_slots"
EVENTS="hr_employee_admission_events"
CANDIDATE_ENROLLMENTS="hr_offer_candidate_portal_session_enrollments"
STAGED_BINDINGS="hr_employee_admission_staged_bindings"
IDENTITY_EVIDENCE="hr_employee_identity_verification_receipts"
IDENTITY_TRUST="hr_employee_identity_issuer_trust"
EMPLOYEE_BINDINGS="hr_employee_principal_bindings"

class EmployeeAdmissionError(RuntimeError):
    def __init__(self, code: str):
        self.code=code
        super().__init__(code)

def _id(value: Any, label: str) -> str:
    if not isinstance(value,str) or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}",value) is None:
        raise EmployeeAdmissionError(f"EMPLOYEE_ADMISSION_{label}_INVALID")
    return value

def _tx(session: Any) -> None:
    marker=getattr(session,"in_transaction",None)
    if not (marker() if callable(marker) else marker):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_TRANSACTION_REQUIRED")

def ensure_indexes(database: Any) -> None:
    database[EMPLOYEES].create_index([("tenantId",ASCENDING),("employeeId",ASCENDING)],unique=True,name="uq_employee_tenant_id")
    database[SLOTS].create_index([("tenant_id",ASCENDING),("requisition_id",ASCENDING)],unique=True,name="uq_employee_admission_requisition_slots")
    database[EVENTS].create_index([("tenant_id",ASCENDING),("event_id",ASCENDING)],unique=True,name="uq_employee_admission_event")
    database[EVENTS].create_index([("tenant_id",ASCENDING),("candidate_id",ASCENDING)],unique=True,name="uq_employee_admission_candidate")
    database[EMPLOYEE_BINDINGS].create_index([("tenant_id",ASCENDING),("employee_id",ASCENDING)],unique=True,name="uq_employee_binding_tenant_employee")
    database[EMPLOYEE_BINDINGS].create_index([("tenant_id",ASCENDING),("principal_id",ASCENDING)],unique=True,name="uq_employee_binding_tenant_principal")
    TenantBusinessRoleRepository.ensure_multi_capacity_indexes(database)

def admit_employee(*, database: Any, hiring_registry: HiringLifecycleRegistry,
    headcount_registry: HeadcountRequisitionRegistry, capacity_authority: Any,
    tenant_id: str, offer_id: str, employee_record: Mapping[str,Any],
    employer_principal_id: str, session: Any, now: datetime | None = None) -> dict[str,Any]:
    """Commit employee creation and narrow IAM only after all independent gates pass.

    employee_record is an employer-entered canonical EmployeeEntity document.
    This command does not infer identity, compensation, bank, tax or personal data.
    """
    _tx(session)
    if not isinstance(hiring_registry,HiringLifecycleRegistry) or not isinstance(headcount_registry,HeadcountRequisitionRegistry):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_CANONICAL_REGISTRIES_REQUIRED")
    if not callable(getattr(capacity_authority,"release_candidate_capacity",None)):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_CANDIDATE_CAPACITY_AUTHORITY_REQUIRED")
    tenant,offer_key,actor=(_id(tenant_id,"TENANT"),_id(offer_id,"OFFER"),_id(employer_principal_id,"ACTOR"))
    instant=now or datetime.now(timezone.utc)
    if not isinstance(instant,datetime) or instant.tzinfo is None or instant.utcoffset() is None:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_TIME_INVALID")
    instant=instant.astimezone(timezone.utc)
    if not isinstance(employee_record,Mapping):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_EMPLOYER_RECORD_REQUIRED")
    try: employee=EmployeeEntity.from_dict(dict(employee_record))
    except Exception as error: raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_EMPLOYEE_RECORD_INVALID") from error
    employee_id=_id(employee.employeeId,"EMPLOYEE")
    employee_record_fingerprint=sha3_512(json.dumps(dict(employee_record),sort_keys=True,
        separators=(",",":"),default=str,ensure_ascii=False).encode("utf-8")).hexdigest()
    if employee.tenantId!=tenant or employee.isActive is not True or employee.status!="ACTIVE":
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_EMPLOYEE_SCOPE_OR_STATE_INVALID")
    if employee.deletedAt is not None:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_EMPLOYEE_DELETED")
    if employee.hireDate.tzinfo is None or employee.hireDate.utcoffset() is None:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_HIRE_DATE_INVALID")

    offer=hiring_registry.get_offer(tenant_id=tenant,offer_id=offer_key,session=session)
    if offer.status is not OfferStatus.ACCEPTED or offer.acceptance is None:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_SIGNED_ACCEPTED_OFFER_REQUIRED")
    if offer.acceptance.accepted_at>=offer.terms.expires_at or offer.acceptance.accepted_at>instant:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_OFFER_ACCEPTANCE_TIME_INVALID")
    requisition=headcount_registry.get(tenant_id=tenant,requisition_id=offer.requisition_id,session=session)
    if requisition.status is not RequisitionStatus.APPROVED or requisition.approval is None:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_APPROVED_HEADCOUNT_REQUIRED")
    if (offer.terms.position_title!=requisition.position_title
        or offer.terms.employment_type!=requisition.employment_type
        or offer.terms.work_location!=requisition.work_location):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_OFFER_REQUISITION_TERMS_MISMATCH")
    try:
        salary_scaled=Decimal(str(employee.basicSalary))*Decimal("100")
        if not salary_scaled.is_finite() or salary_scaled != salary_scaled.to_integral_value():
            raise InvalidOperation()
        salary_minor=int(salary_scaled)
    except (InvalidOperation,ValueError,TypeError) as error:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_COMPENSATION_SOURCE_INVALID") from error
    if (employee.jobTitle!=offer.terms.position_title or employee.employmentType!=offer.terms.employment_type
        or employee.workLocation!=offer.terms.work_location or employee.department!=requisition.department_id
        or employee.hireDate.date()!=offer.terms.start_date
        or employee.salaryCurrency!=offer.terms.currency
        or employee.payFrequency!=offer.terms.pay_frequency
        or salary_minor!=offer.terms.gross_compensation_minor):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_EMPLOYMENT_TERMS_MISMATCH")

    binding=database[STAGED_BINDINGS].find_one({"tenant_id":tenant,"candidate_id":offer.candidate_id,
        "employee_id":employee_id,"status":"VERIFIED","revision":2,
        "proof_expires_at":{"$gt":instant}},session=session)
    if not isinstance(binding,dict) or not binding.get("evidence_fingerprint") or not binding.get("checker_principal_id"):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_VERIFIED_IDENTITY_BINDING_REQUIRED")
    principal_id=_id(binding.get("principal_id"),"PRINCIPAL")
    if actor in {principal_id,binding.get("maker_principal_id"),binding.get("checker_principal_id"),
                 offer.prepared_by_principal_id,offer.decision.actor_principal_id if offer.decision else None,
                 requisition.requested_by_principal_id,requisition.submitted_by_principal_id,
                 requisition.approval.actor_principal_id if requisition.approval else None}:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_INDEPENDENT_EMPLOYER_AUTHORITY_REQUIRED")
    # Revalidate external identity trust at admission; a previously verified
    # stage cannot survive issuer accreditation revocation or proof expiry.
    proof=database[IDENTITY_EVIDENCE].find_one({
        "tenant_id":tenant,"employee_id":employee_id,"principal_id":principal_id,
        "evidence_reference":binding.get("evidence_reference"),"status":"VERIFIED"},
        {"_id":0,"claim":1,"signature_base64":1,"issuer_id":1},session=session)
    if not isinstance(proof,dict) or not isinstance(proof.get("claim"),dict):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_IDENTITY_PROOF_UNAVAILABLE")
    claim=proof["claim"]
    trust=database[IDENTITY_TRUST].find_one({"tenant_id":tenant,"issuer_id":proof.get("issuer_id"),
        "trust_key_id":claim.get("trust_key_id"),"status":"APPROVED"},session=session)
    try:
        require_current_identity_issuer_accreditation(database=database,session=session,
            tenant_id=tenant,trust=trust,observed_at=instant,
            prohibited_principals=(actor,binding.get("maker_principal_id"),
                binding.get("checker_principal_id"),principal_id))
        fingerprint=verify_employee_identity_attestation(
            claim=claim,signature_base64=proof.get("signature_base64"),trust=trust,
            tenant_id=tenant,employee_id=employee_id,principal_id=principal_id,
            evidence_reference=binding.get("evidence_reference"),
            checker_principal_id=binding.get("checker_principal_id"),
            maker_principal_id=binding.get("maker_principal_id"),now=instant)
    except (IdentityIssuerAccreditationDenied,EmployeeIdentityProofDenied) as error:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_IDENTITY_PROOF_NO_LONGER_CURRENT") from error
    if fingerprint!=binding.get("evidence_fingerprint"):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_IDENTITY_PROOF_FINGERPRINT_CHANGED")
    enrollment=database[CANDIDATE_ENROLLMENTS].find_one({"tenant_id":tenant,"candidate_id":offer.candidate_id,
        "principal_id":principal_id,"role":"CANDIDATE","state":"ACTIVE","approval_state":"APPROVED",
        "revoked_at":None,"valid_from":{"$lte":instant},"valid_until":{"$gt":instant}},session=session)
    if (not isinstance(enrollment,dict)
        or not isinstance(enrollment.get("enrolled_by_principal_id"),str)
        or not isinstance(enrollment.get("approved_by_principal_id"),str)
        or enrollment["enrolled_by_principal_id"]==enrollment["approved_by_principal_id"]
        or principal_id in {enrollment["enrolled_by_principal_id"],enrollment["approved_by_principal_id"]}
        or actor in {enrollment["enrolled_by_principal_id"],enrollment["approved_by_principal_id"]}
        or not isinstance(enrollment.get("subject_binding_sha3_512"),str)
        or not re.fullmatch(r"[0-9a-f]{128}",enrollment["subject_binding_sha3_512"])
        or not isinstance(enrollment.get("enrollment_evidence_sha3_512"),str)
        or not re.fullmatch(r"[0-9a-f]{128}",enrollment["enrollment_evidence_sha3_512"])):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_CANDIDATE_ENROLLMENT_NOT_CURRENT")
    principal=PrincipalAuthorityRepository.get(principal_id,database["principal_authorities"],session=session)
    membership=TenantMembershipRepository.resolve(principal_id,tenant,database["tenant_memberships"],session=session)
    if principal.status is not PrincipalStatus.ACTIVE or membership.status is not TenantMembershipStatus.ACTIVE:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_CANDIDATE_IAM_NOT_ACTIVE")

    prior=database[EVENTS].find_one({"tenant_id":tenant,"candidate_id":offer.candidate_id},session=session)
    if prior is not None:
        if (prior.get("offer_id")==offer_key and prior.get("employee_id")==employee_id
            and prior.get("principal_id")==principal_id
            and prior.get("employee_record_fingerprint")==employee_record_fingerprint):
            return {k:v for k,v in prior.items() if k!="_id"}
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_CANDIDATE_ALREADY_ADMITTED")

    database[SLOTS].update_one(
        {"tenant_id":tenant,"requisition_id":requisition.requisition_id},
        {"$setOnInsert":{"tenant_id":tenant,"requisition_id":requisition.requisition_id,
            "approved_headcount":requisition.headcount,"requisition_fingerprint":requisition.fingerprint,
            "reserved_count":database[EMPLOYEES].count_documents(
                {"tenantId":tenant,"admission.requisitionId":requisition.requisition_id},session=session),
            "created_at":instant}},
        upsert=True,session=session)
    slot=database[SLOTS].find_one({"tenant_id":tenant,"requisition_id":requisition.requisition_id},session=session)
    if (not isinstance(slot,dict) or slot.get("approved_headcount")!=requisition.headcount
        or slot.get("requisition_fingerprint")!=requisition.fingerprint):
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_HEADCOUNT_SLOT_SOURCE_CHANGED")
    reserved=database[SLOTS].find_one_and_update({"tenant_id":tenant,"requisition_id":requisition.requisition_id,
        "approved_headcount":requisition.headcount,"requisition_fingerprint":requisition.fingerprint,
        "$expr":{"$lt":["$reserved_count","$approved_headcount"]}},
        {"$inc":{"reserved_count":1}},return_document=ReturnDocument.AFTER,session=session)
    if reserved is None: raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_APPROVED_HEADCOUNT_EXHAUSTED")

    document=employee.to_dict()
    document["admission"]={"state":"ADMITTED","candidateId":offer.candidate_id,"principalId":principal_id,
        "offerId":offer_key,"requisitionId":requisition.requisition_id,
        "identityEvidenceFingerprint":binding["evidence_fingerprint"],
        "admittedByPrincipalId":actor,"admittedAt":instant.isoformat()}
    document["isActive"]=True
    try: database[EMPLOYEES].insert_one(document,session=session)
    except DuplicateKeyError as error: raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_EMPLOYEE_ALREADY_EXISTS") from error
    # Promote staged identity into the canonical principal/employee binding
    # collection only after the employee row exists in this same transaction.
    try:
        database[EMPLOYEE_BINDINGS].insert_one({
            "tenant_id":tenant,"employee_id":employee_id,"principal_id":principal_id,
            "status":"VERIFIED","verification_reference":binding["evidence_reference"],
            "verified_by":binding["checker_principal_id"],"created_by":binding["maker_principal_id"],
            "revision":1,"effective_from":instant.date().isoformat(),"effective_until":None,
            "verified_at":binding["verified_at"],"evidence_fingerprint":fingerprint,
            "proof_expires_at":binding["proof_expires_at"],"proof_issuer_id":claim["issuer_id"],
            "trust_key_id":claim["trust_key_id"],"staged_binding_id":str(binding["_id"]),
            "admitted_by":actor,"admitted_at":instant,
        },session=session)
    except DuplicateKeyError as error:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_IDENTITY_BINDING_ALREADY_EXISTS") from error
    try:
        RoleAssignmentRepository.insert(RoleAssignmentAuthority(
            principal_id=principal_id,tenant_id=tenant,role_id="EMPLOYEE",
            status=RoleAssignmentStatus.ACTIVE,revision=0),
            collection=database["role_assignments"],session=session)
    except Exception as error: raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_EMPLOYEE_ROLE_ISSUANCE_FAILED") from error
    # The tenant_employee business-role fact is a separate, non-authorizing
    # canonical IAM fact. Persist it in the multi-capacity authority so the
    # candidate role can coexist without overwriting another tenant capacity.
    try:
        TenantBusinessRoleRepository.record_capacity_revision(
            TenantBusinessRoleAuthority(
                principal_id=principal_id,tenant_id=tenant,business_role="tenant_employee",
                status=TenantBusinessRoleStatus.ACTIVE,revision=0,
                effective_at=instant,revoked_at=None),
            expected_revision=None,database=database,session=session)
    except Exception as error:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_TENANT_EMPLOYEE_BUSINESS_ROLE_ISSUANCE_FAILED") from error
    try:
        capacity_authority.release_candidate_capacity(tenant_id=tenant,candidate_id=offer.candidate_id,
            principal_id=principal_id,employee_id=employee_id,session=session)
    except Exception as error: raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_CANDIDATE_CAPACITY_CONVERSION_FAILED") from error
    event={"tenant_id":tenant,"event_id":f"EMPLOYEE_ADMITTED:{offer.candidate_id}",
        "candidate_id":offer.candidate_id,"employee_id":employee_id,"principal_id":principal_id,
        "offer_id":offer_key,"requisition_id":requisition.requisition_id,
        "admitted_by_principal_id":actor,"accepted_offer_fingerprint":offer.fingerprint,
        "acceptance_evidence_fingerprint":offer.acceptance.evidence_fingerprint,
        "identity_evidence_fingerprint":binding["evidence_fingerprint"],
        "employee_record_fingerprint":employee_record_fingerprint,
        "headcount_revision":requisition.revision,"headcount_fingerprint":requisition.fingerprint,
        "occurred_at":instant,"schema":"wilsy.hr.employee_admission_event.v1"}
    try: database[EVENTS].insert_one(event,session=session)
    except DuplicateKeyError as error: raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_EVENT_CONFLICT") from error
    consumed=database[STAGED_BINDINGS].update_one(
        {"_id":binding["_id"],"tenant_id":tenant,"status":"VERIFIED","revision":2},
        {"$set":{"status":"CONSUMED","consumed_at":instant,"consumed_by_principal_id":actor},
         "$inc":{"revision":1}},session=session)
    if consumed.modified_count!=1:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_STAGED_BINDING_CONSUMPTION_CONFLICT")
    # Employee admission ends candidate-portal enrollment; the global principal
    # and active tenant membership continue under the zero-privilege EMPLOYEE role.
    enrollment_registry=CandidateEnrollmentRegistry(
        database[CandidateEnrollmentRegistry.COLLECTION],
        database[CandidateEnrollmentRegistry.EVENTS])
    try:
        enrollment_registry.revoke(
            tenant_id=tenant,candidate_id=offer.candidate_id,principal_id=principal_id,
            actor_id=actor,expected_revision=enrollment["revision"],
            reason="Candidate portal access closed after employee admission",session=session)
    except Exception as error:
        raise EmployeeAdmissionError("EMPLOYEE_ADMISSION_CANDIDATE_ENROLLMENT_CLOSE_FAILED") from error
    return {k:v for k,v in event.items() if k!="_id"}

__all__=["EMPLOYEES","SLOTS","EVENTS","EmployeeAdmissionError","ensure_indexes","admit_employee"]
# ARTIFACT: tools/eos/saas/hr/employer_employee_admission.py
# VERSION: v1.0.0-EMPLOYER-EMPLOYEE-ADMISSION
# AUTHORITY BOUNDARY: Employer admission only after signed offer and independent identity verification.
# TENANT POSTURE: Exact tenant on every source, employee, membership, role and audit write.
# FAIL-CLOSED POSTURE: No approved offer, identity proof, headcount, active candidate IAM or capacity conversion => deny.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
