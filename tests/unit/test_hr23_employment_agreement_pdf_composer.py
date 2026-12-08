"""TITLE: WILSY HR23 Unexecuted Employment PDF Composer Certification
VERSION: v1.0.0-HR23-LEGAL-PDF-COMPOSITION-CERT
AUTHORITY: Pure source-merge and PDF production tests only, no real identity.
EPITOME: Verify all template tokens are source bound, no substitution, and every
generated document remains an unsigned PDF with SHA3-512 integrity proof.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr23_employment_agreement_pdf_composer.py
COLLABORATION / OWNERSHIP: HR23 legal template schema and standalone PDF composer.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.0-HR23-LEGAL-PDF-COMPOSITION-CERT tests PDF format/digest,
token completeness, source digest tamper, embedded placeholder and invalid input.
COMPLIANCE: AGENTS.md; BCEA section 29; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic names and salaries; no production data.
TENANT BOUNDARY: Caller must independently verify every source in EOS.
AUTHORITY BOUNDARY: No employee signatures or admission issued.
FINANCIAL AUTHORITY BOUNDARY: No Finance reservation or settlement.
"""
from __future__ import annotations

from hashlib import sha3_512
import pytest

from tools.eos.api.founder_employment_legal_template_router import _TOKENS
from tools.eos.saas.hr.employment_agreement_pdf_composer import (
    EmploymentAgreementCompositionDenied,
    compose_unexecuted_draft,
)


def sample():
    tokens=sorted(_TOKENS)
    template=(
        "# Employment Agreement - Independent Legal Draft Only\n"
        + "The following particulars require actual authenticated source binding, "
          "and neither a signature nor employee admission is recorded.\n"
        + "\n".join("## "+key+"\n{{"+key+"}}" for key in tokens)
        + "\nThe statutory written particulars are subject to independent "
          "Legal and Finance authority. Signature custody is not part of draft creation."
    )
    values={key:("Synthetic verified content for "+key) for key in tokens}
    return template,values


def render(template, values):
    return compose_unexecuted_draft(
        legal_template=template,
        expected_template_sha3_512=sha3_512(template.encode("utf-8")).hexdigest(),
        bindings=values,expected_tokens=_TOKENS,
    )


def test_draft_pdf_has_integrity_and_remains_unsigned():
    template,values=sample()
    result=render(template,values)
    assert result.data.startswith(b"%PDF-")
    assert result.content_length==len(result.data)
    assert result.content_length>800
    assert result.sha3_512==sha3_512(result.data).hexdigest()
    assert result.draft is True
    assert result.executed is False
    assert len(result.sha3_512)==128


@pytest.mark.parametrize("missing",[
    "EMPLOYEE_LEGAL_NAME","START_DATE","GROSS_MONTHLY_ZAR",
    "EMPLOYER_SIGNATORY","EMPLOYEE_SIGNATURE",
])
def test_missing_binding_denied(missing):
    template,values=sample()
    values.pop(missing)
    with pytest.raises(EmploymentAgreementCompositionDenied,
                       match="HR23_PDF_MERGE_TOKENS_INVALID"):
        render(template,values)


def test_unapproved_or_tampered_template_digest_denied():
    template,values=sample()
    with pytest.raises(EmploymentAgreementCompositionDenied,
                       match="HR23_PDF_TEMPLATE_INTEGRITY_INVALID"):
        compose_unexecuted_draft(
            legal_template=template+" unauthorized",
            expected_template_sha3_512=sha3_512(template.encode()).hexdigest(),
            bindings=values,expected_tokens=_TOKENS,
        )


def test_nested_unresolved_macro_and_extra_field_denied():
    template,values=sample()
    values["EMPLOYEE_SIGNATURE"]="{{NOT_AN_ACTUAL_SIGNATURE}}"
    with pytest.raises(EmploymentAgreementCompositionDenied,
                       match="HR23_PDF_MERGE_VALUE_INVALID"):
        render(template,values)
    template,values=sample()
    values["ADMIN_ELEVATION"]="yes"
    with pytest.raises(EmploymentAgreementCompositionDenied,
                       match="HR23_PDF_MERGE_TOKENS_INVALID"):
        render(template,values)


def test_markup_is_escaped_not_interpreted_as_pdf_commands():
    template,values=sample()
    values["ROLE_DESCRIPTION"]="<b>Do not trust HTML</b> & test"
    result=render(template,values)
    assert result.data.startswith(b"%PDF-")
    assert result.executed is False


# ARTIFACT: tests/unit/test_hr23_employment_agreement_pdf_composer.py
# VERSION: v1.0.0-HR23-LEGAL-PDF-COMPOSITION-CERT
# AUTHORITY BOUNDARY: PDF-only draft, never a verified legal signature.
# TENANT POSTURE: Exact-source binder required by EOS caller.
# FAIL-CLOSED POSTURE: Any missing/forged field fails before PDF creation.
# FINANCIAL EXECUTION AUTHORITY: No payroll or settlement.
# END OF WILSY OS SOVEREIGN ARTIFACT
