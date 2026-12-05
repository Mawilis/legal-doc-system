"""TITLE: WILSY OS HR23 Governed Employment Agreement Source Binder
VERSION: v1.1.0-HR23-APPROVED-LEGAL-PDF-SOURCE-MERGE
AUTHORITY: Canonical FEI, HR17 position/headcount, HR18 Finance and
independent employer/legal/identity/working-conditions source verifiers.
EPITOME: Bind a legal-template PDF to exact approved records, not user-entered
reference strings or manually supplied remuneration terms.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/employment_agreement_source_bindings.py
COLLABORATION / OWNERSHIP: Founder agreement dossier, approved Legal template,
Finance reservation, independent company identity/working-conditions policies,
external identity-attestation verifier and PDF composer.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.1.0-HR23-APPROVED-LEGAL-PDF-SOURCE-MERGE checks approved Legal template bytes and 19-token schema, then can compose an unexecuted PDF solely from independently governed source bindings.\nHISTORICAL CHANGELOG: v1.0.0-HR23-APPROVED-TERMS-NO-MANUAL-REFERENCES validates
source identity/revisions, independent approvers, exact financial cost and
approved policy references, then produces a complete 19-token draft document.
COMPLIANCE: AGENTS.md; POPIA section 19; BCEA section 29.
SECURITY / PRIVACY POSTURE: Does not log identity, private amounts or names.
TENANT BOUNDARY: Caller independently verifies source records in one EOS
snapshot. This pure binder rejects mixed-tenant and cross-principal records.
AUTHORITY BOUNDARY: All text remains unsigned and cannot admit an employee.
FINANCIAL AUTHORITY BOUNDARY: Only reads an existing verified reservation.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date,datetime,timezone
from hashlib import sha3_512
from typing import Mapping,Any
import json,re

from tools.eos.api.founder_employment_legal_template_router import _TOKENS
from tools.eos.saas.hr.employment_agreement_pdf_composer import compose_unexecuted_draft

VERSION="v1.3.0-HR23-STRICT-TENANT-LEGAL-IDENTITY-BINDINGS"
_DIGEST=re.compile(r"^[a-f0-9]{128}$")
_FEI=re.compile(r"^FEI-[A-F0-9]{32}$")
_FAG=re.compile(r"^FAG-[A-F0-9]{32}$")
_FAR=re.compile(r"^FAR-[A-F0-9]{32}$")


class EmploymentAgreementSourceBindingError(ValueError):
    """Structured source-integrity denial without protected details."""
    def __init__(self,code):
        self.code=code
        super().__init__(code)


@dataclass(frozen=True)
class GovernedAgreementDraftBindings:
    """All legal merge fields plus SHA3-512 provenance, never a signed PDF."""
    bindings: Mapping[str,str]
    provenance_sha3_512: str
    instruction_id: str
    dossier_id: str
    dossier_revision: int
    executed: bool=False
    employee_admitted: bool=False


def _deny(code):
    raise EmploymentAgreementSourceBindingError(code)


def _text(value,*,limit=1000):
    return (isinstance(value,str) and 1<=len(value.strip())<=limit
            and value==value.strip()
            and not any(ord(c)<32 and c not in "\n\t" for c in value)
            and "{{" not in value and "}}" not in value)


def _hash(value):
    return sha3_512(json.dumps(value,sort_keys=True,
              ensure_ascii=False,separators=(",",":")).encode()).hexdigest()


def _exact_digest(value):
    return isinstance(value,str) and _DIGEST.fullmatch(value) is not None


def build_governed_agreement_bindings(
    *,tenant_id:str,principal_id:str,
    instruction:Mapping[str,Any],dossier:Mapping[str,Any],
    position:Mapping[str,Any],employer:Mapping[str,Any],
    policy:Mapping[str,Any],legal_template:Mapping[str,Any],
    reservation:Mapping[str,Any],verified_identity:Mapping[str,Any],
) -> GovernedAgreementDraftBindings:
    """Compose from CURRENT source records, not browser inputs.

    This is a pure consistency check. The EOS caller must retrieve and verify
    ALL supplied records from their independent source-authority collections
    in one authenticated session. Never call with a browser-supplied snapshot.
    """
    sources=(instruction,dossier,position,employer,policy,legal_template,
             reservation,verified_identity)
    if (not _text(tenant_id,limit=128) or not _text(principal_id,limit=180)
        or any(not isinstance(v,Mapping) for v in sources)):
        _deny("HR23_CONTRACT_BINDING_INPUT_INVALID")
    fei=instruction.get("instruction_id")
    fag=dossier.get("dossier_id")
    rev=dossier.get("revision")
    if (not isinstance(fei,str) or not _FEI.fullmatch(fei)
        or not isinstance(fag,str) or not _FAG.fullmatch(fag)
        or type(rev) is not int or rev<2
        or instruction.get("tenant_id")!=tenant_id
        or instruction.get("principal_id")!=principal_id
        or instruction.get("status","PREPARED_AGREEMENT_REQUIRED")
             !="PREPARED_AGREEMENT_REQUIRED"
        or dossier.get("tenant_id")!=tenant_id
        or dossier.get("principal_id")!=principal_id
        or dossier.get("instruction_id")!=fei
        or dossier.get("instruction_revision")!=instruction.get("revision",1)
        or dossier.get("position_id",instruction.get("position_id"))
             !=instruction.get("position_id")):
        _deny("HR23_CONTRACT_BINDING_FOUNDER_SOURCE_MISMATCH")
    details=dossier.get("particulars")
    review=dossier.get("finance_review")
    if (not isinstance(details,Mapping) or not isinstance(review,Mapping)
        or review.get("state")!="REVIEWED_NOT_RESERVED"
        or not _exact_digest(dossier.get("content_sha3_512"))
        or dossier["content_sha3_512"]!=_hash(dict(details))
        or review.get("reviewer_principal_id") in (None,principal_id)):
        _deny("HR23_CONTRACT_BINDING_FINANCE_OR_DOSSIER_INVALID")
    if (position.get("tenant_id")!=tenant_id
        or position.get("record_id")!=instruction.get("position_id")
        or position.get("kind")!="POSITION"
        or position.get("status")!="APPROVED"
        or position.get("revision")!=instruction.get("position_revision")
        or not _text(position.get("name"),limit=160)):
        _deny("HR23_CONTRACT_BINDING_APPROVED_POSITION_CHANGED")
    if (employer.get("tenant_id")!=tenant_id
        or employer.get("status")!="VERIFIED"
        or employer.get("verified_by_principal_id") in (None,principal_id)
        or not _exact_digest(employer.get("corporate_source_sha3_512"))
        or not _text(employer.get("legal_name"),limit=160)
        or not _text(employer.get("registered_address"),limit=240)
        or employer.get("legal_name")!=details.get("employer_legal_name")):
        _deny("HR23_CONTRACT_BINDING_INDEPENDENT_EMPLOYER_SOURCE_REQUIRED")
    if (legal_template.get("tenant_id")!=tenant_id
        or legal_template.get("status")!="APPROVED"
        or legal_template.get("revision")!=2
        or legal_template.get("template_id")!=details.get("legal_template_reference")
        or legal_template.get("reviewed_by_principal_id") in (
            None,principal_id,legal_template.get("created_by_principal_id"))
        or not _exact_digest(legal_template.get("content_sha3_512"))
        or not isinstance(legal_template.get("body_markdown"),str)
        or legal_template["content_sha3_512"] !=
            sha3_512(legal_template["body_markdown"].encode("utf-8")).hexdigest()
        or legal_template.get("token_schema") != sorted(_TOKENS)):
        _deny("HR23_CONTRACT_BINDING_LEGAL_APPROVAL_REQUIRED")
    if (reservation.get("tenant_id")!=tenant_id
        or reservation.get("dossier_id")!=fag
        or reservation.get("instruction_id")!=fei
        or reservation.get("dossier_revision")!=rev
        or reservation.get("state")!="RESERVED"
        or not isinstance(reservation.get("reservation_id"),str)
        or not _FAR.fullmatch(reservation["reservation_id"])
        or reservation.get("annual_cost_minor")!=review.get("annual_employer_cost_minor")
        or reservation.get("allocation_id")!=review.get("allocation_id")):
        _deny("HR23_CONTRACT_BINDING_FUNDING_RESERVATION_REQUIRED")
    if (verified_identity.get("tenant_id")!=tenant_id
        or verified_identity.get("principal_id")!=principal_id
        or verified_identity.get("identity_verified")!="true"
        or verified_identity.get("employee_admitted")!="false"
        or not _exact_digest(verified_identity.get("claim_sha3_512"))
        or not _text(verified_identity.get("verified_legal_name"),limit=200)
        or not _exact_digest(verified_identity.get("subject_binding_sha3_512"))):
        _deny("HR23_CONTRACT_BINDING_EXTERNAL_IDENTITY_REQUIRED")
    if (details.get("remuneration_period")!="MONTHLY"
        or type(review.get("gross_monthly_minor")) is not int
        or not 0<review["gross_monthly_minor"]<=10**14
        or review.get("annual_base_minor")!=review["gross_monthly_minor"]*12):
        _deny("HR23_CONTRACT_BINDING_FINANCE_AMOUNT_MISMATCH")
    if (policy.get("tenant_id")!=tenant_id
        or policy.get("status")!="APPROVED"
        or policy.get("approved_by_principal_id") in (None,principal_id)
        or not _exact_digest(policy.get("policy_sha3_512"))
        or policy.get("position_id")!=instruction["position_id"]):
        _deny("HR23_CONTRACT_BINDING_WORKING_CONDITIONS_NOT_APPROVED")
    references=policy.get("source_references")
    if not isinstance(references,Mapping):
        _deny("HR23_CONTRACT_BINDING_POLICY_REFERENCES_REQUIRED")
    mappings={
        "role_description_reference":"ROLE_DESCRIPTION",
        "leave_policy_reference":"LEAVE_POLICY",
        "notice_policy_reference":"NOTICE_POLICY",
        "deductions_policy_reference":"DEDUCTIONS_POLICY",
        "bargaining_council_basis":"BARGAINING_COUNCIL",
        "other_documents_reference":"OTHER_DOCUMENTS",
    }
    for source_key in mappings:
        if references.get(source_key)!=details.get(source_key):
            _deny("HR23_CONTRACT_BINDING_POLICY_REFERENCE_MISMATCH")
    start=instruction.get("intended_start_date")
    try:
        if not isinstance(start,str):
            raise ValueError()
        date.fromisoformat(start)
    except ValueError:
        _deny("HR23_CONTRACT_BINDING_START_DATE_INVALID")
    monthly=review["gross_monthly_minor"]
    bindings={
        "EMPLOYER_LEGAL_NAME":employer["legal_name"],
        "EMPLOYER_ADDRESS":employer["registered_address"],
        "EMPLOYEE_LEGAL_NAME":verified_identity["verified_legal_name"],
        "POSITION_TITLE":position["name"],
        "ROLE_DESCRIPTION":policy.get("role_description"),
        "START_DATE":start,
        "WORKPLACE":policy.get("workplace"),
        "ORDINARY_HOURS":policy.get("ordinary_hours"),
        "WORK_DAYS":policy.get("work_days"),
        "GROSS_MONTHLY_ZAR":f"R {monthly//100:,}.{monthly%100:02d}",
        "PAY_FREQUENCY":"Monthly",
        "OVERTIME_POLICY":policy.get("overtime_policy"),
        "LEAVE_POLICY":policy.get("leave_policy"),
        "NOTICE_POLICY":policy.get("notice_policy"),
        "DEDUCTIONS_POLICY":policy.get("deductions_policy"),
        "BARGAINING_COUNCIL":policy.get("bargaining_council"),
        "OTHER_DOCUMENTS":policy.get("other_documents"),
        "EMPLOYER_SIGNATORY":"UNEXECUTED — employer signature requires separately verified signing authority",
        "EMPLOYEE_SIGNATURE":"UNEXECUTED — employee acceptance requires independent identity-bound signature",
    }
    if frozenset(bindings)!=_TOKENS or any(not _text(v) for v in bindings.values()):
        _deny("HR23_CONTRACT_BINDING_MANDATORY_TERM_MISSING")
    provenance={
        "tenant_id":tenant_id,"instruction_id":fei,
        "instruction_revision":instruction.get("revision",1),
        "dossier_id":fag,"dossier_revision":rev,
        "position_id":position["record_id"],
        "position_revision":position["revision"],
        "corporate_sha3_512":employer["corporate_source_sha3_512"],
        "policy_sha3_512":policy["policy_sha3_512"],
        "legal_template_sha3_512":legal_template["content_sha3_512"],
        "finance_allocation_id":review["allocation_id"],
        "finance_allocation_revision":review["allocation_revision"],
        "funding_reservation_id":reservation["reservation_id"],
        "identity_claim_sha3_512":verified_identity["claim_sha3_512"],
    }
    return GovernedAgreementDraftBindings(
        bindings=bindings,provenance_sha3_512=_hash(provenance),
        instruction_id=fei,dossier_id=fag,dossier_revision=rev)


def compose_governed_agreement_draft(*,tenant_id,principal_id,
    instruction,dossier,position,employer,policy,legal_template,
    reservation,verified_identity):
    """Render a source-bound unsigned PDF plus provenance; never persist/sign.

    Caller MUST obtain exact source authority independently from EOS before
    passing these internal records. Persist via the separately certified KMS
    storage port only after a dedicated transactional issuance admission.
    """
    bound=build_governed_agreement_bindings(
        tenant_id=tenant_id,principal_id=principal_id,
        instruction=instruction,dossier=dossier,position=position,
        employer=employer,policy=policy,legal_template=legal_template,
        reservation=reservation,verified_identity=verified_identity,
    )
    pdf=compose_unexecuted_draft(
        legal_template=legal_template["body_markdown"],
        expected_template_sha3_512=legal_template["content_sha3_512"],
        bindings=dict(bound.bindings),expected_tokens=_TOKENS,
    )
    return bound,pdf


__all__=["VERSION","GovernedAgreementDraftBindings",
         "EmploymentAgreementSourceBindingError",
         "build_governed_agreement_bindings",
         "compose_governed_agreement_draft"]

# ARTIFACT: tools/eos/saas/hr/employment_agreement_source_bindings.py
# VERSION: v1.1.0-HR23-APPROVED-LEGAL-PDF-SOURCE-MERGE
# AUTHORITY BOUNDARY: Pure source binder cannot sign or admit an employee.
# TENANT POSTURE: Exact independently verified tenant/FEI/principal/revisions.
# FAIL-CLOSED POSTURE: Missing approved source/identity/policy/funding denies.
# FINANCIAL EXECUTION AUTHORITY: No payroll or budget mutation.
# END OF WILSY OS SOVEREIGN ARTIFACT
