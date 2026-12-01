"""TITLE: WILSY HR18 jurisdiction-source-bound offer PDF certification.
VERSION: v1.0.0-OFFER-PARTICULARS-PDF-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify that unsigned offer PDF requires complete approved same-tenant policy and country-specific particulars.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_offer_document_renderer.py
COLLABORATION / OWNERSHIP: HR18 exact-head release certification.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-OFFER-PARTICULARS-PDF-CERT guards deterministic PDF, tenant/currency/source approval and missing statutory particulars.
COMPLIANCE: AGENTS.md; POPIA section 19; BCEA section 29.
SECURITY / PRIVACY POSTURE: Synthetic identities and terms only; no persisted or shared human data.
TENANT BOUNDARY: Country and tenant policies must be explicit; no global fallback.
AUTHORITY BOUNDARY: Synthetic approved policy does not confer production policy sign-off.
FINANCIAL AUTHORITY BOUNDARY: No payroll or financial execution.
"""

from datetime import datetime, timezone
from hashlib import sha3_512

import pytest

from tools.eos.saas.hr.offer_document_renderer import (
    OfferDocumentError, SOUTH_AFRICA_PARTICULARS, render_offer_document,
)

TENANT = "WILSYTENANT-SYNTHETIC-1"
NOW = datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc)


def policy(country="ZA", currency="ZAR"):
    return {
        "tenant_id": TENANT, "country_code": country, "currency": currency,
        "approval_status": "APPROVED", "revision": 3,
        "policy_key": "hr:employment:offer:2026", "approved_by_principal_id": "PRINCIPAL-HR-POLICY",
        "approved_at": NOW, "legal_source_reference": "BCEA section 29 and approved company employment policy",
    }


def particulars():
    fields = {key: f"Synthetic {key.replace('_', ' ')}" for key in SOUTH_AFRICA_PARTICULARS}
    fields["employee_legal_name"] = "Synthetic Candidate"
    fields["start_date"] = "2026-12-10"
    fields["gross_compensation"] = "ZAR 100000 annually"
    fields["pay_frequency"] = "MONTHLY"
    return fields


def render(*, supplied_policy=None, fields=None, country="ZA", currency="ZAR"):
    return render_offer_document(
        tenant_id=TENANT, offer_id="OFR-SYNTH-001", offer_revision=4,
        candidate_id="CAND-SYNTH-001", candidate_source_reference="protected-profile:SYNTHETIC-001",
        work_country_code=country, currency=currency,
        policy=supplied_policy if supplied_policy is not None else policy(country, currency),
        particulars=fields if fields is not None else particulars(),
    )


def test_approved_complete_zambound_policy_produces_deterministic_unsigned_pdf():
    a, b = render(), render()
    assert a.pdf_bytes.startswith(b"%PDF-")
    assert a.pdf_bytes == b.pdf_bytes
    assert a.pdf_sha3_512 == sha3_512(a.pdf_bytes).hexdigest()
    assert len(a.source_manifest_sha3_512) == 128
    assert a.policy_revision == 3 and a.offer_revision == 4


def test_rejects_missing_mandatory_section29_particulars():
    fields = particulars()
    del fields["ordinary_working_hours"]
    with pytest.raises(OfferDocumentError, match="OFFER_DOCUMENT_ORDINARY_WORKING_HOURS_REQUIRED"):
        render(fields=fields)
    fields = particulars()
    fields["start_date"] = "date undecided"
    with pytest.raises(OfferDocumentError, match="OFFER_DOCUMENT_START_DATE_INVALID"):
        render(fields=fields)


def test_wrong_tenant_policy_not_automatically_imported():
    x = policy()
    x["tenant_id"] = "OTHER-TENANT"
    with pytest.raises(OfferDocumentError, match="OFFER_DOCUMENT_POLICY_TENANT_COUNTRY_MISMATCH"):
        render(supplied_policy=x)


def test_policy_must_be_approved_explicitly_and_country_currency_match():
    x = policy()
    x["approval_status"] = "DRAFT"
    with pytest.raises(OfferDocumentError, match="OFFER_DOCUMENT_POLICY_NOT_APPROVED"):
        render(supplied_policy=x)
    with pytest.raises(OfferDocumentError, match="OFFER_DOCUMENT_POLICY_TENANT_COUNTRY_MISMATCH"):
        render(supplied_policy=policy(), country="GB", currency="GBP")
    with pytest.raises(OfferDocumentError, match="OFFER_DOCUMENT_ZA_CURRENCY_INVALID"):
        render(supplied_policy=policy(currency="USD"), currency="USD")


def test_other_country_requires_approved_explicit_particulars_policy():
    x = policy(country="GB", currency="GBP")
    with pytest.raises(OfferDocumentError, match="OFFER_DOCUMENT_JURISDICTION_REQUIREMENTS_UNAVAILABLE"):
        render(supplied_policy=x, country="GB", currency="GBP")
    x["required_particulars"] = ["employee_legal_name", "work_location"]
    result = render(supplied_policy=x, fields={
        "employee_legal_name": "Synthetic Candidate",
        "work_location": "London, UK",
    }, country="GB", currency="GBP")
    assert result.pdf_bytes.startswith(b"%PDF-")


# ARTIFACT: tests/unit/test_hr18_offer_document_renderer.py
# VERSION: v1.0.0-OFFER-PARTICULARS-PDF-CERT
# AUTHORITY BOUNDARY: Pure synthetic unit source; production tenant-policy approval is separate.
# TENANT POSTURE: No fallback to another tenant or jurisdiction.
# FAIL-CLOSED POSTURE: Missing statutory terms or unapproved policy prevents PDF generation.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
