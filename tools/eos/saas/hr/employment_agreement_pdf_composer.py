"""TITLE: WILSY OS HR23 Protected Employment Agreement PDF Composer
VERSION: v1.0.0-HR23-SOURCE-MERGE-DRAFT-PDF
AUTHORITY: Trusted EOS source binder; no browser-provided contract template.
EPITOME: Compose exactly source-bound approved legal template text as an
unexecuted watermarked PDF, with mandatory token validation and digest custody.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/employment_agreement_pdf_composer.py
COLLABORATION / OWNERSHIP: HR23 Legal template, Finance approved salary,
Founder FEI, future protected KMS/S3 document custody source.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.0-HR23-SOURCE-MERGE-DRAFT-PDF introduces strict no-missing-token
merge, maximum-size limits, embedded script/markup escaping, render validation,
and SHA3-512 content fingerprint. NOT a signed employment agreement.
COMPLIANCE: AGENTS.md; POPIA section 19; BCEA section 29.
SECURITY / PRIVACY POSTURE: No logging of personal names, terms, salaries
or PDF bytes. Caller must supply source-verified material, never user claims.
TENANT BOUNDARY: Caller must separately authenticate tenant and source custody.
AUTHORITY BOUNDARY: Watermarked DRAFT only. No signature or employee admission.
FINANCIAL AUTHORITY BOUNDARY: No allocation, payroll or settlement execution.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha3_512
from html import escape
from io import BytesIO
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, KeepTogether

VERSION = "v1.0.0-HR23-SOURCE-MERGE-DRAFT-PDF"
_TOKEN = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
_MAX_TEMPLATE = 25000
_MAX_TEXT = 60000
_MAX_PDF = 4_000_000


class EmploymentAgreementCompositionDenied(ValueError):
    """A source-integrity or document-composition boundary denied rendering."""
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class UnexecutedEmploymentAgreementPdf:
    """Only a draft PDF and digest, not a signature or custody acknowledgement."""
    data: bytes
    sha3_512: str
    content_length: int
    draft: bool = True
    executed: bool = False


def _watermark(canvas, doc):
    """Make unexecuted status unambiguous on *every* page."""
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(colors.HexColor("#475569"))
    canvas.setFont("Helvetica-Bold", 8)
    canvas.drawString(42, height - 30, "WILSY OS / EMPLOYMENT AGREEMENT DRAFT")
    canvas.setFont("Helvetica", 8)
    canvas.drawString(42, 34, "UNEXECUTED DRAFT - NOT AN EMPLOYMENT ADMISSION OR SIGNATURE")
    canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(width-42, 34, "Page " + str(doc.page))
    canvas.restoreState()


def compose_unexecuted_draft(*, legal_template: str,
                             expected_template_sha3_512: str,
                             bindings: dict[str, str],
                             expected_tokens: frozenset[str]
                             ) -> UnexecutedEmploymentAgreementPdf:
    """Render only exact authoritative merge fields, with no placeholder residue.

    Legal/Finance/identity source attestation must be performed BEFORE invoking
    this pure document engine. Passing data here never verifies an external
    signer, employer mandate or employee identity.
    """
    if (not isinstance(legal_template, str)
            or not 600 <= len(legal_template) <= _MAX_TEMPLATE
            or not re.fullmatch(r"[a-f0-9]{128}", expected_template_sha3_512)
            or sha3_512(legal_template.encode("utf-8")).hexdigest()
                != expected_template_sha3_512):
        raise EmploymentAgreementCompositionDenied("HR23_PDF_TEMPLATE_INTEGRITY_INVALID")
    if (not isinstance(expected_tokens, frozenset) or not expected_tokens
            or not isinstance(bindings, dict)):
        raise EmploymentAgreementCompositionDenied("HR23_PDF_MERGE_SCHEMA_REQUIRED")
    found=frozenset(_TOKEN.findall(legal_template))
    if (found != expected_tokens or frozenset(bindings) != expected_tokens
            or "{{" in _TOKEN.sub("", legal_template)
            or "}}" in _TOKEN.sub("", legal_template)):
        raise EmploymentAgreementCompositionDenied("HR23_PDF_MERGE_TOKENS_INVALID")
    for key,value in bindings.items():
        if (not re.fullmatch(r"[A-Z][A-Z0-9_]{2,64}", key)
                or not isinstance(value, str)
                or not 1 <= len(value.strip()) <= 1000
                or any(ord(c)<32 and c not in "\n\t" for c in value)
                or _TOKEN.search(value) is not None
                or "{{" in value or "}}" in value):
            raise EmploymentAgreementCompositionDenied("HR23_PDF_MERGE_VALUE_INVALID")
    merged=_TOKEN.sub(lambda m:bindings[m.group(1)].strip(),legal_template)
    if (len(merged.encode("utf-8"))>_MAX_TEXT or "{{" in merged or "}}" in merged):
        raise EmploymentAgreementCompositionDenied("HR23_PDF_MERGED_TEXT_INVALID")
    stylesheet=getSampleStyleSheet()
    normal=ParagraphStyle("WILSYAgreement",parent=stylesheet["BodyText"],
                          fontName="Helvetica",fontSize=9,leading=14,
                          textColor=colors.HexColor("#1e293b"),spaceAfter=8)
    heading=ParagraphStyle("WILSYHeading",parent=normal,
                           fontName="Helvetica-Bold",fontSize=12,leading=16,
                           spaceBefore=12,spaceAfter=9)
    title=ParagraphStyle("WILSYAgreementTitle",parent=heading,
                         fontSize=17,leading=22,alignment=TA_CENTER)
    story=[]
    for raw in merged.splitlines():
        raw=raw.strip()
        if not raw:
            story.append(Spacer(1,6))
            continue
        if raw.startswith("# "):
            story.append(Paragraph(escape(raw[2:]),title))
        elif raw.startswith("## "):
            story.append(Paragraph(escape(raw[3:]),heading))
        else:
            story.append(Paragraph(escape(raw),normal))
    if not story:
        raise EmploymentAgreementCompositionDenied("HR23_PDF_NO_PARAGRAPHS")
    buffer=BytesIO()
    try:
        document=SimpleDocTemplate(buffer,pagesize=A4,
            leftMargin=43,rightMargin=43,topMargin=60,bottomMargin=62,
            title="WILSY OS Unexecuted Employment Agreement Draft",
            author="WILSY OS EOS Agreement Preparation",
            pageCompression=1)
        document.build(story,onFirstPage=_watermark,onLaterPages=_watermark)
    except Exception as error:
        raise EmploymentAgreementCompositionDenied("HR23_PDF_COMPOSITION_FAILED") from error
    result=buffer.getvalue()
    if not result.startswith(b"%PDF-") or len(result)>_MAX_PDF:
        raise EmploymentAgreementCompositionDenied("HR23_PDF_OUTPUT_INVALID")
    return UnexecutedEmploymentAgreementPdf(
        data=result,sha3_512=sha3_512(result).hexdigest(),
        content_length=len(result))


__all__=["VERSION","compose_unexecuted_draft",
         "EmploymentAgreementCompositionDenied","UnexecutedEmploymentAgreementPdf"]

# ARTIFACT: tools/eos/saas/hr/employment_agreement_pdf_composer.py
# VERSION: v1.0.0-HR23-SOURCE-MERGE-DRAFT-PDF
# AUTHORITY BOUNDARY: PDF draft only; provider signatures require separate EOS.
# TENANT POSTURE: Called only after exact source authority verified.
# FAIL-CLOSED POSTURE: No missing or substituted merge token accepted.
# FINANCIAL EXECUTION AUTHORITY: No money movement or reserve.
# END OF WILSY OS SOVEREIGN ARTIFACT
