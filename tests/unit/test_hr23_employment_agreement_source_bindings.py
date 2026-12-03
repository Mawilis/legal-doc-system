"""TITLE: WILSY HR23 Governed Agreement Binding Certification
VERSION: v1.2.0-HR23-TENANT-LEGAL-IDENTITY-CERT
AUTHORITY: Synthetic separately verified employer, Finance, Legal, identity and HR.
EPITOME: Reject manually substituted references and source-role drift, while
deriving every required draft contract field from approved records.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr23_employment_agreement_source_bindings.py
COLLABORATION / OWNERSHIP: HR23 source binder and PDF composer.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.2.0-HR23-TENANT-LEGAL-IDENTITY-CERT adds cross-tenant Legal-template and foreign-subject identity denial tests and places all executable tests before the sovereign end seal.
HISTORICAL CHANGELOG: v1.2.0-HR23-TENANT-LEGAL-IDENTITY-CERT verifies approved exact legal template token body, full source merge to unexecuted PDF and legal tamper denial.\nHISTORICAL CHANGELOG: v1.0.0-HR23-APPROVED-TERMS-SOURCE-CERT tests complete 19-token
source binding, policy mismatch, no finance reservation and wrong identity.
COMPLIANCE: AGENTS.md; BCEA section 29; POPIA section 19.
SECURITY / PRIVACY POSTURE: All records and compensation values synthetic.
TENANT BOUNDARY: Exact FEI, principal, tenant and approved revisions.
AUTHORITY BOUNDARY: Binder never signs or admits employee.
FINANCIAL AUTHORITY BOUNDARY: Read-only approved budget evidence.
"""
from __future__ import annotations

from copy import deepcopy
from hashlib import sha3_512
import json
import pytest

from tools.eos.saas.hr.employment_agreement_source_bindings import (
    build_governed_agreement_bindings,compose_governed_agreement_draft,
    EmploymentAgreementSourceBindingError,
)
from tools.eos.api.founder_employment_legal_template_router import _TOKENS

TENANT="WILSYTENANT-4CD2FZ4O"
OWNER="SYNTHETIC-OWNER"
FEI="FEI-"+"A"*32
FAG="FAG-"+"B"*32
FAR="FAR-"+"C"*32


def h(value):
    return sha3_512(json.dumps(value,sort_keys=True,ensure_ascii=False,
                  separators=(",",":")).encode()).hexdigest()


def fixture():
    position_id="POS-SENIOR-ARCHITECT"
    details={
        "employer_legal_name":"Wilsy (Pty) Ltd",
        "role_description_reference":"APPROVED-ROLE-001",
        "leave_policy_reference":"APPROVED-LEAVE-001",
        "notice_policy_reference":"APPROVED-NOTICE-001",
        "deductions_policy_reference":"APPROVED-DEDUCTIONS-001",
        "bargaining_council_basis":"Statutory council assessment confirmed",
        "other_documents_reference":"APPROVED-ANNEXURES-001",
        "legal_template_reference":"ELT-"+"D"*32,
        "remuneration_period":"MONTHLY",
    }
    finance={
        "state":"REVIEWED_NOT_RESERVED",
        "reviewer_principal_id":"FINANCE-DIRECTOR",
        "allocation_id":"ALLOC-SYNTHETIC",
        "allocation_revision":2,
        "gross_monthly_minor":500000,
        "annual_base_minor":6000000,
        "annual_employer_cost_minor":6200000,
    }
    instruction={
        "tenant_id":TENANT,"principal_id":OWNER,"instruction_id":FEI,
        "revision":1,"status":"PREPARED_AGREEMENT_REQUIRED",
        "position_id":position_id,"position_revision":3,
        "intended_start_date":"2026-12-10",
    }
    dossier={
        "tenant_id":TENANT,"principal_id":OWNER,"instruction_id":FEI,
        "instruction_revision":1,"dossier_id":FAG,"revision":2,
        "position_id":position_id,"particulars":details,
        "content_sha3_512":h(details),"finance_review":finance,
    }
    position={
        "tenant_id":TENANT,"record_id":position_id,"kind":"POSITION",
        "status":"APPROVED","revision":3,"name":"Senior Architect",
    }
    employer={
        "tenant_id":TENANT,"legal_name":"Wilsy (Pty) Ltd",
        "registered_address":"Johannesburg, Gauteng, South Africa",
        "status":"VERIFIED",
        "verified_by_principal_id":"CIPC-EXTERNAL-AUTHORITY",
        "corporate_source_sha3_512":"1"*128,
    }
    policy={
        "tenant_id":TENANT,"status":"APPROVED",
        "approved_by_principal_id":"INDEPENDENT-HR-DIRECTOR",
        "policy_sha3_512":"2"*128,"position_id":position_id,
        "source_references":{v:details[v] for v in (
            "role_description_reference","leave_policy_reference",
            "notice_policy_reference","deductions_policy_reference",
            "bargaining_council_basis","other_documents_reference",
        )},
        "role_description":"Senior Architecture duties, governed role standard",
        "workplace":"Johannesburg, Gauteng, South Africa",
        "ordinary_hours":"40 hours each week",
        "work_days":"Monday to Friday",
        "overtime_policy":"Overtime and statutory requirements are governed by approved policy",
        "leave_policy":"Annual and statutory leave as specified by approved policy",
        "notice_policy":"Statutory and contractual notice policy as approved",
        "deductions_policy":"Only documented and lawful authorized deductions",
        "bargaining_council":"Source verified statutory bargaining council basis",
        "other_documents":"Approved employment annexures, current revision",
    }
    template=(
        "# Senior Architect Employment Agreement — Unexecuted Draft\\n"
        + "This independent approved Legal template is only a source of written "
          "particulars and never constitutes employer or employee signature.\\n"
        + "\\n".join("## "+token+"\\n{{"+token+"}}" for token in sorted(_TOKENS))
        + "\\nThis generic template remains subject to statutory and source-specific "
          "review. Employee admission, signatures and onboarding remain separate."
    )
    legal={
        "tenant_id":TENANT,"status":"APPROVED","revision":2,
        "template_id":details["legal_template_reference"],
        "created_by_principal_id":"LEGAL-DRAFTER",
        "reviewed_by_principal_id":"INDEPENDENT-LEGAL-REVIEWER",
        "content_sha3_512":sha3_512(template.encode("utf-8")).hexdigest(),
        "body_markdown":template,"token_schema":sorted(_TOKENS),
    }
    reservation={
        "tenant_id":TENANT,"dossier_id":FAG,"instruction_id":FEI,
        "dossier_revision":2,"state":"RESERVED","reservation_id":FAR,
        "annual_cost_minor":finance["annual_employer_cost_minor"],
        "allocation_id":finance["allocation_id"],
    }
    identity={
        "tenant_id":TENANT,"principal_id":OWNER,
        "identity_verified":"true","employee_admitted":"false",
        "verified_legal_name":"Synthetic Verified Founder",
        "claim_sha3_512":"4"*128,
        "subject_binding_sha3_512":"5"*128,
    }
    return dict(tenant_id=TENANT,principal_id=OWNER,
        instruction=instruction,dossier=dossier,position=position,
        employer=employer,policy=policy,legal_template=legal,
        reservation=reservation,verified_identity=identity)


def test_all_contract_fields_derived_from_separately_approved_sources():
    example=fixture()
    result=build_governed_agreement_bindings(**example)
    assert frozenset(result.bindings)==_TOKENS
    assert result.bindings["GROSS_MONTHLY_ZAR"]=="R 5,000.00"
    assert result.bindings["EMPLOYEE_LEGAL_NAME"]=="Synthetic Verified Founder"
    assert result.bindings["POSITION_TITLE"]=="Senior Architect"
    assert result.bindings["WORKPLACE"]==example["policy"]["workplace"]
    assert "UNEXECUTED" in result.bindings["EMPLOYEE_SIGNATURE"]
    assert "UNEXECUTED" in result.bindings["EMPLOYER_SIGNATORY"]
    assert result.executed is False
    assert result.employee_admitted is False
    assert len(result.provenance_sha3_512)==128


@pytest.mark.parametrize("change,code",[
    (lambda v:v["dossier"].update(principal_id="OTHER-OWNER"),
     "HR23_CONTRACT_BINDING_FOUNDER_SOURCE_MISMATCH"),
    (lambda v:v["employer"].update(status="UNVERIFIED"),
     "HR23_CONTRACT_BINDING_INDEPENDENT_EMPLOYER_SOURCE_REQUIRED"),
    (lambda v:v["position"].update(revision=4),
     "HR23_CONTRACT_BINDING_APPROVED_POSITION_CHANGED"),
    (lambda v:v["legal_template"].update(status="DRAFT"),
     "HR23_CONTRACT_BINDING_LEGAL_APPROVAL_REQUIRED"),
    (lambda v:v["reservation"].update(state="RELEASED"),
     "HR23_CONTRACT_BINDING_FUNDING_RESERVATION_REQUIRED"),
    (lambda v:v["verified_identity"].update(identity_verified="false"),
     "HR23_CONTRACT_BINDING_EXTERNAL_IDENTITY_REQUIRED"),
    (lambda v:v["policy"].update(approved_by_principal_id=OWNER),
     "HR23_CONTRACT_BINDING_WORKING_CONDITIONS_NOT_APPROVED"),
])
def test_missing_or_invalid_external_authority_denies(change,code):
    example=fixture()
    change(example)
    with pytest.raises(EmploymentAgreementSourceBindingError,match=code):
        build_governed_agreement_bindings(**example)


def test_typed_policy_reference_substitution_does_not_become_a_contract_term():
    example=fixture()
    example["dossier"]["particulars"]["leave_policy_reference"]="USER-TYPED-LEAVE"
    example["dossier"]["content_sha3_512"]=h(example["dossier"]["particulars"])
    with pytest.raises(EmploymentAgreementSourceBindingError,
                       match="HR23_CONTRACT_BINDING_POLICY_REFERENCE_MISMATCH"):
        build_governed_agreement_bindings(**example)


def test_finance_amount_and_dossier_digest_tamper_denied():
    example=fixture()
    example["dossier"]["finance_review"]["gross_monthly_minor"]=600000
    with pytest.raises(EmploymentAgreementSourceBindingError,
                       match="HR23_CONTRACT_BINDING_FINANCE_AMOUNT_MISMATCH"):
        build_governed_agreement_bindings(**example)
    example=fixture()
    example["dossier"]["content_sha3_512"]="0"*128
    with pytest.raises(EmploymentAgreementSourceBindingError,
                       match="HR23_CONTRACT_BINDING_FINANCE_OR_DOSSIER_INVALID"):
        build_governed_agreement_bindings(**example)



def test_approved_source_binding_renders_unsigned_pdf_without_manual_terms():
    example=fixture()
    binding,pdf=compose_governed_agreement_draft(**example)
    assert frozenset(binding.bindings)==_TOKENS
    assert pdf.data.startswith(b"%PDF-")
    assert len(pdf.data)>1000
    assert pdf.sha3_512==sha3_512(pdf.data).hexdigest()
    assert pdf.executed is False
    assert binding.executed is False
    assert binding.employee_admitted is False


def test_tampered_approved_legal_template_bytes_are_refused():
    example=fixture()
    example["legal_template"]["body_markdown"]+="\\nTampered unauthorized clause."
    with pytest.raises(EmploymentAgreementSourceBindingError,
                       match="HR23_CONTRACT_BINDING_LEGAL_APPROVAL_REQUIRED"):
        compose_governed_agreement_draft(**example)


def test_other_approved_positions_use_same_governed_agreement_binder():
    from tools.eos.saas.hr.employment_agreement_source_bindings import (
        build_governed_agreement_bindings,
    )
    for title in ("Chief Financial Officer", "HR Manager", "Accountant",
                  "Sales Executive", "General Worker"):
        sources=fixture()
        sources["position"]["name"]=title
        sources["policy"]["role_description"]="Approved duties for "+title
        result=build_governed_agreement_bindings(**sources)
        assert result.bindings["POSITION_TITLE"]==title
        assert result.bindings["ROLE_DESCRIPTION"]=="Approved duties for "+title
        assert result.executed is False
        assert result.employee_admitted is False


def test_approved_position_name_must_still_be_valid():
    from tools.eos.saas.hr.employment_agreement_source_bindings import (
        build_governed_agreement_bindings,EmploymentAgreementSourceBindingError,
    )
    for invalid in ("", " ", "{{MANUAL_POSITION}}", "A"*161):
        sources=fixture()
        sources["position"]["name"]=invalid
        with pytest.raises(EmploymentAgreementSourceBindingError,
                           match="HR23_CONTRACT_BINDING_APPROVED_POSITION_CHANGED"):
            build_governed_agreement_bindings(**sources)




def test_cross_tenant_legal_or_identity_source_never_enters_contract():
    from tools.eos.saas.hr.employment_agreement_source_bindings import (
        build_governed_agreement_bindings,EmploymentAgreementSourceBindingError,
    )
    for key in ("legal_template","verified_identity"):
        sources=fixture()
        sources[key]["tenant_id"]="FOREIGN-TENANT"
        with pytest.raises(EmploymentAgreementSourceBindingError):
            build_governed_agreement_bindings(**sources)
    sources=fixture()
    sources["verified_identity"]["principal_id"]="foreign-person"
    with pytest.raises(EmploymentAgreementSourceBindingError):
        build_governed_agreement_bindings(**sources)

# ARTIFACT: tests/unit/test_hr23_employment_agreement_source_bindings.py
# VERSION: v1.2.0-HR23-TENANT-LEGAL-IDENTITY-CERT
# AUTHORITY BOUNDARY: Source binding only, never an agreement signature.
# TENANT POSTURE: Canonical approved tenant/principal/revision.
# FAIL-CLOSED POSTURE: False Finance, Legal, identity or manual refs denied.
# FINANCIAL EXECUTION AUTHORITY: No budget mutation or settlement.
# END OF WILSY OS SOVEREIGN ARTIFACT
