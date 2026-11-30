"""TITLE: WILSY EOS jurisdiction-bound employment offer document renderer.
VERSION: v1.0.0-JURISDICTION-SOURCE-BOUND-OFFER-PDF
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Render a deterministic, unsigned PDF from an exact-tenant authorized offer and approved employment-particulars policy.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_document_renderer.py
COLLABORATION / OWNERSHIP: Offer custody service after EOS source, identity, jurisdiction policy and role verification.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-JURISDICTION-SOURCE-BOUND-OFFER-PDF requires mandatory country-specific particulars and approved policy provenance before PDF rendering; no automatic signature or delivery.
COMPLIANCE: AGENTS.md; South African BCEA section 29; ECT Act; POPIA section 19.
SECURITY / PRIVACY POSTURE: Does not log applicant PII or document bytes; caller must store generated PDF in protected encrypted custody.
TENANT BOUNDARY: Identity, country and policy-source tenant must match source offer tenant.
AUTHORITY BOUNDARY: Caller verifies source, employer policy approval and encrypted candidate identity; this pure renderer confers no authorization.
FINANCIAL AUTHORITY BOUNDARY: Compensation description only, never payroll or payment execution.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from hashlib import sha3_512
from io import BytesIO
from typing import Mapping
import json
import re
import textwrap

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas


class OfferDocumentError(ValueError):
    """Structured fail-closed rejection without offer terms or personal details."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _text(value: object, *, name: str, max_length: int = 1000) -> str:
    if not isinstance(value, str) or not (1 <= len(value.strip()) <= max_length):
        raise OfferDocumentError(f"OFFER_DOCUMENT_{name}_REQUIRED")
    if any(ord(ch) < 32 and ch not in "\n\t" for ch in value):
        raise OfferDocumentError(f"OFFER_DOCUMENT_{name}_INVALID")
    return value.strip()


def _now(value: object) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise OfferDocumentError("OFFER_DOCUMENT_APPROVAL_CLOCK_INVALID")
    return value.astimezone(timezone.utc)


def _canonical(value: Mapping[str, object]) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str).encode("utf-8")


SOUTH_AFRICA_PARTICULARS = (
    "employer_registered_name", "employer_address", "employee_legal_name",
    "occupation_description", "work_location", "start_date",
    "ordinary_working_days", "ordinary_working_hours",
    "remuneration_basis", "gross_compensation", "pay_frequency",
    "overtime_rate_or_policy", "cash_payments", "in_kind_payments",
    "deductions", "leave_entitlement", "notice_period",
    "collective_agreement", "prior_service_recognition",
)


@dataclass(frozen=True)
class RenderedOfferDocument:
    """Unsigned canonical document result; custody and identity proof remain separate."""

    tenant_id: str
    offer_id: str
    offer_revision: int
    policy_revision: int
    pdf_bytes: bytes
    pdf_sha3_512: str
    source_manifest_sha3_512: str


def render_offer_document(
    *, tenant_id: str, offer_id: str, offer_revision: int,
    candidate_id: str, candidate_source_reference: str,
    work_country_code: str, currency: str,
    policy: Mapping[str, object], particulars: Mapping[str, object],
) -> RenderedOfferDocument:
    """Render an unsigned employer-employee document from verified policy inputs.

    A caller must verify the exact candidate's protected identity and current
    offer terms, and load an approved policy from the same tenant. No default
    country, policy, employee name, signature, offer delivery or acceptance is
    fabricated. PDF contains personal information and MUST be stored only in
    separately authorized encrypted document custody.
    """
    tenant_id = _text(tenant_id, name="TENANT", max_length=180)
    offer_id = _text(offer_id, name="OFFER", max_length=180)
    candidate_id = _text(candidate_id, name="CANDIDATE", max_length=180)
    candidate_source_reference = _text(candidate_source_reference, name="IDENTITY_REFERENCE", max_length=240)
    work_country_code = _text(work_country_code, name="COUNTRY", max_length=2).upper()
    currency = _text(currency, name="CURRENCY", max_length=3).upper()
    if not re.fullmatch("[A-Z]{2}", work_country_code) or not re.fullmatch("[A-Z]{3}", currency):
        raise OfferDocumentError("OFFER_DOCUMENT_LOCALE_INVALID")
    if type(offer_revision) is not int or offer_revision < 1:
        raise OfferDocumentError("OFFER_DOCUMENT_OFFER_REVISION_INVALID")
    if not isinstance(policy, Mapping) or not isinstance(particulars, Mapping):
        raise OfferDocumentError("OFFER_DOCUMENT_POLICY_OR_PARTICULARS_UNAVAILABLE")
    if policy.get("tenant_id") != tenant_id or policy.get("country_code") != work_country_code:
        raise OfferDocumentError("OFFER_DOCUMENT_POLICY_TENANT_COUNTRY_MISMATCH")
    if policy.get("currency") != currency or policy.get("approval_status") != "APPROVED":
        raise OfferDocumentError("OFFER_DOCUMENT_POLICY_NOT_APPROVED")
    policy_revision = policy.get("revision")
    if type(policy_revision) is not int or policy_revision < 1:
        raise OfferDocumentError("OFFER_DOCUMENT_POLICY_REVISION_INVALID")
    _text(policy.get("approved_by_principal_id"), name="POLICY_APPROVER", max_length=180)
    _now(policy.get("approved_at"))
    policy_key = _text(policy.get("policy_key"), name="POLICY_REFERENCE", max_length=180)
    legal_source = _text(policy.get("legal_source_reference"), name="LEGAL_SOURCE", max_length=500)
    required = SOUTH_AFRICA_PARTICULARS if work_country_code == "ZA" else policy.get("required_particulars")
    if not isinstance(required, (tuple, list)) or not required or len(required) > 80:
        raise OfferDocumentError("OFFER_DOCUMENT_JURISDICTION_REQUIREMENTS_UNAVAILABLE")
    if not all(isinstance(x, str) and re.fullmatch("[a-z][a-z0-9_]{1,80}", x) for x in required):
        raise OfferDocumentError("OFFER_DOCUMENT_JURISDICTION_REQUIREMENTS_INVALID")
    fields = {name: _text(particulars.get(name), name=name.upper(), max_length=2500) for name in required}
    if fields.get("employee_legal_name", "") == candidate_id:
        raise OfferDocumentError("OFFER_DOCUMENT_EMPLOYEE_ID_NOT_LEGAL_NAME")
    if work_country_code == "ZA":
        if currency != "ZAR":
            raise OfferDocumentError("OFFER_DOCUMENT_ZA_CURRENCY_INVALID")
        try:
            date.fromisoformat(fields["start_date"])
        except (ValueError, TypeError) as exc:
            raise OfferDocumentError("OFFER_DOCUMENT_START_DATE_INVALID") from exc
    if "pay_frequency" in fields and fields["pay_frequency"] not in {"WEEKLY", "FORTNIGHTLY", "MONTHLY", "ANNUAL", "HOURLY"}:
        raise OfferDocumentError("OFFER_DOCUMENT_PAY_FREQUENCY_INVALID")
    legal_manifest = {
        "schema": "wilsy.hr.unsigned_offer_document.v1",
        "tenant_id": tenant_id, "offer_id": offer_id, "offer_revision": offer_revision,
        "candidate_id": candidate_id, "candidate_source_reference": candidate_source_reference,
        "country_code": work_country_code, "currency": currency,
        "policy_key": policy_key, "policy_revision": policy_revision,
        "policy_approved_by": policy["approved_by_principal_id"],
        "policy_approved_at": _now(policy["approved_at"]).isoformat(),
        "legal_source": legal_source, "particulars": fields,
        "is_signed": False, "delivered": False, "candidate_accepted": False,
    }
    digest = sha3_512(_canonical(legal_manifest)).hexdigest()
    stream = BytesIO()
    canvas = Canvas(stream, pagesize=A4, pageCompression=1, invariant=1)
    width, height = A4
    canvas.setTitle(f"WILSY OS offer {offer_id} revision {offer_revision}")
    lines = [
        "WILSY OS | Employment offer particulars | UNSIGNED",
        f"Offer: {offer_id}  Revision: {offer_revision}",
        f"Jurisdiction: {work_country_code}  Currency: {currency}",
        f"Approved policy: {policy_key} / revision {policy_revision}",
        f"Legal source: {legal_source}",
        f"Source manifest SHA3-512: {digest}",
        "This document is a proposal, not proof of delivery, acceptance or employment.",
    ]
    lines += [f"{key.replace('_',' ').title()}: {value}" for key, value in fields.items()]
    y = height - 48
    for entry in lines:
        for line in textwrap.wrap(entry.replace("\n", " / "), width=95, break_long_words=True) or [""]:
            if y < 55:
                canvas.showPage()
                y = height - 48
            canvas.setFont("Helvetica", 9)
            canvas.drawString(38, y, line)
            y -= 14
        y -= 5
    canvas.save()
    data = stream.getvalue()
    if not data.startswith(b"%PDF-") or len(data) > 8 * 1024 * 1024:
        raise OfferDocumentError("OFFER_DOCUMENT_PDF_INTEGRITY_INVALID")
    return RenderedOfferDocument(
        tenant_id=tenant_id, offer_id=offer_id, offer_revision=offer_revision,
        policy_revision=policy_revision, pdf_bytes=data,
        pdf_sha3_512=sha3_512(data).hexdigest(),
        source_manifest_sha3_512=digest,
    )


# ARTIFACT: tools/eos/saas/hr/offer_document_renderer.py
# VERSION: v1.0.0-JURISDICTION-SOURCE-BOUND-OFFER-PDF
# AUTHORITY BOUNDARY: Pure renderer, caller verifies policy, source identities and protected custody.
# TENANT POSTURE: Policy tenant, country and currency must match the offer context.
# FAIL-CLOSED POSTURE: No default legal particulars or unsigned PDF represented as executed agreement.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; this document makes no payments.
# END OF WILSY OS SOVEREIGN ARTIFACT
