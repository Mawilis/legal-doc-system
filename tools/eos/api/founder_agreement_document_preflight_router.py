"""TITLE: WILSY OS HR23 Employment Document Execution Preflight
VERSION: v1.2.0-HR23-SOURCE-VERIFIED-ISSUANCE-NEXT-ACTION
AUTHORITY: Canonical Founder Owner Organization and Headcount read admission.
EPITOME: Reconcile approved legal template, exact FEI and dossier revision,
source-owned Finance commitment and independent employee identity gates before
a draft PDF generation command can be admitted.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/founder_agreement_document_preflight_router.py
COLLABORATION / OWNERSHIP: Founder HR17, HR23 dossier, Legal template, HR18 Finance
reservation and separately verified identity/e-signature custody sources.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.2.0-HR23-SOURCE-VERIFIED-ISSUANCE-NEXT-ACTION uses external signed issuer/source-bound identity receipt as a separate verified gate, never a self-entered name.\nHISTORICAL CHANGELOG: v1.0.0-HR23-DOCUMENT-GENERATION-TRUTH adds an authoritative
read-only case checklist with exact source audits and explicit blocked operations.
COMPLIANCE: AGENTS.md; POPIA section 19; BCEA section 29; GDPR article 32.
SECURITY / PRIVACY POSTURE: No identities, salaries, contract bodies or
provider secrets returned. No browser-originated evidence references trusted.
TENANT BOUNDARY: Exact WILSY principal, FEI and current source revisions.
AUTHORITY BOUNDARY: Read-only preflight; no document execution or admission.
FINANCIAL AUTHORITY BOUNDARY: Verified budget encumbrance only; Kennel EOS
remains the sole financial execution authority.
"""
from __future__ import annotations

import re

from fastapi import APIRouter, Depends, HTTPException
from pymongo.read_concern import ReadConcern
from pymongo.write_concern import WriteConcern

from tools.eos.api import founder_appointment_link_router as founder_source
from tools.eos.api import founder_employment_agreement_router as agreement_source
from tools.eos.api import founder_agreement_reservation_router as funding_source
from tools.eos.api import founder_employment_legal_template_router as legal_source
from tools.eos.api import founder_employment_identity_source_router as identity_source
from tools.eos.api import founder_agreement_document_issuance_router as issuance_source
from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.kernel.db import get_database

VERSION = "v1.3.0-HR23-VERIFIED-DRAFT-CUSTODY-NEXT-ACTION"
TENANT = agreement_source.TENANT
router = APIRouter(
    prefix="/api/hr/founder/agreement-document-preflight",
    tags=["Founder agreement document preflight"],
)
_FEI = re.compile(r"FEI-[A-F0-9]{32}")


@router.get("/instructions/{instruction_id}")
def read_document_preflight(
    instruction_id: str,
    organization: TenantAuthorizationContext = Depends(founder_source._ORG_READ),
    headcount: TenantAuthorizationContext = Depends(founder_source._HC_READ),
):
    """Read the current canonical document execution gates without side effects.

    The caller is authenticated as exact current Owner; this operation separately
    verifies original FEI/audit, agreement dossier, Legal approval and Finance
    commitment, without treating any of those as employee identity or signature.
    Failure of an admitted provider never becomes a false 'verified' outcome.
    """
    actor = founder_source._scope(organization, headcount)
    if not _FEI.fullmatch(instruction_id):
        raise HTTPException(422, "HR23_DOCUMENT_INSTRUCTION_ID_INVALID")
    client, dossiers, dossier_events = agreement_source._sources()
    db = get_database()
    if db is None:
        raise HTTPException(503, "HR23_DOCUMENT_SOURCES_UNAVAILABLE")

    def inspect(session):
        _, _, _, _, instructions, _ = agreement_source.instructions_source._sources()
        fei = instructions.find_one({
            "tenant_id": TENANT, "principal_id": actor,
            "instruction_id": instruction_id,
        }, session=session)
        if fei is None:
            raise HTTPException(404, "HR23_DOCUMENT_INSTRUCTION_NOT_FOUND")
        revision = fei.get("revision", 1)
        if type(revision) is not int or revision < 1:
            raise HTTPException(409, "HR23_DOCUMENT_INSTRUCTION_REVISION_INVALID")
        agreement_source._instruction(actor, instruction_id, revision, session)
        dossier = dossiers.find_one({
            "tenant_id": TENANT, "principal_id": actor,
            "instruction_id": instruction_id,
        }, session=session)
        if dossier is None:
            return _projection(
                instruction_id, revision, None,
                legal=False, funding=False, identity=False, issuance=False,
            )
        agreement_source._check_event(dossier, dossier_events, session)
        if dossier.get("instruction_revision") != revision:
            raise HTTPException(409, "HR23_DOCUMENT_DOSSIER_STALE_SOURCE")
        legal = agreement_source._legal_state(dossier, session)
        funding = agreement_source._funding_state(dossier, session)
        try:
            identity_source._receipt(
                principal_id=actor,instruction_id=instruction_id,
                revision=revision,session=session,
            )
            identity=True
        except HTTPException as error:
            if (error.status_code==409 and error.detail in (
                "HR23_IDENTITY_INDEPENDENT_SUBJECT_SOURCE_REQUIRED",
                "HR23_IDENTITY_EXTERNAL_ATTESTATION_REQUIRED",
            )):
                identity=False
            else:
                raise
        issuance=False
        draft_custody=False
        if legal and funding and identity and dossier.get("finance_review") is not None:
            intents,intent_events=issuance_source._collections()
            intent=intents.find_one({
                "tenant_id":TENANT,"principal_id":actor,
                "instruction_id":instruction_id,
            },session=session)
            if intent is not None:
                event=intent_events.find_one({
                    "tenant_id":TENANT,"intent_id":intent["intent_id"],
                    "revision":1,
                },session=session)
                receipt=identity_source._receipt(
                    principal_id=actor,instruction_id=instruction_id,
                    revision=revision,session=session,
                )
                issuance_source._verify_intent(
                    intent,event,instruction_id=instruction_id,
                    instruction_revision=revision,dossier=dossier,proof=receipt,
                )
                issuance=True
                draft_custody=issuance_source._custody_verified(
                    intent,intent_events,session,
                )
        return _projection(
            instruction_id, revision, dossier,
            legal=legal, funding=funding, identity=identity, issuance=issuance,
            draft_custody=draft_custody,
        )

    return {
        "schema": "WILSY-HR23-DOCUMENT-EXECUTION-PREFLIGHT/V1",
        "tenant_id": TENANT,
        "case": agreement_source._run(client, inspect),
    }


def _projection(instruction_id, revision, dossier, *, legal, funding, identity=False, issuance=False, draft_custody=False):
    """Redact protected financial and personal data from the Founder checklist."""
    dossier_verified = dossier is not None
    finance_review = bool(dossier_verified and dossier.get("finance_review") is not None)
    checks = {
        "instruction_audit_and_staffing": "VERIFIED",
        "agreement_dossier": "VERIFIED" if dossier_verified else "BLOCKED",
        "approved_legal_template": "VERIFIED" if legal else "BLOCKED",
        "independent_finance_review": "VERIFIED" if finance_review else "BLOCKED",
        "committed_budget_and_fte": "VERIFIED" if funding else "BLOCKED",
        "independently_verified_employee_identity": "VERIFIED" if identity else "BLOCKED",
        "document_issuance_intent": "VERIFIED" if issuance else "BLOCKED",
        "unsigned_draft_custody": "VERIFIED" if draft_custody else "BLOCKED",
        "employer_signing_authority": "NOT_CONNECTED",
        "candidate_or_employee_protected_document_delivery": "NOT_CONNECTED",
        "employee_cryptographic_acceptance": "NOT_CONNECTED",
        "signed_document_immutable_custody": "NOT_CONNECTED",
        "separate_employment_admission": "NOT_CONNECTED",
    }
    return {
        "instruction_id": instruction_id,
        "instruction_revision": revision,
        "dossier_id": dossier["dossier_id"] if dossier_verified else None,
        "dossier_revision": dossier["revision"] if dossier_verified else None,
        "checks": checks,
        "document_generation_admitted": False,
        "agreement_executed": False,
        "employee_admitted": False,
        "iam_granted": False,
        "next_action": (
            "PREPARE_SOURCE_BOUND_AGREEMENT_DOSSIER" if not dossier_verified
            else "VERIFY_INDEPENDENT_LEGAL_TEMPLATE" if not legal
            else "COMPLETE_INDEPENDENT_FINANCE_REVIEW" if not finance_review
            else "COMMIT_APPROVED_BUDGET_AND_FTE" if not funding
            else "VERIFY_EXTERNAL_EMPLOYEE_IDENTITY" if not identity
            else "REQUEST_SOURCE_BOUND_DOCUMENT_ISSUANCE" if not issuance
            else "EXECUTE_PROTECTED_DOCUMENT_ISSUANCE_WORKER" if not draft_custody
            else "VERIFY_EMPLOYER_SIGNING_MANDATE"
        ),
    }


__all__ = ["VERSION", "router"]

# ARTIFACT: tools/eos/api/founder_agreement_document_preflight_router.py
# VERSION: v1.2.0-HR23-SOURCE-VERIFIED-ISSUANCE-NEXT-ACTION
# AUTHORITY BOUNDARY: Authenticated source read, never a signature or admission.
# TENANT POSTURE: Exact current Owner, FEI revision and dossier only.
# FAIL-CLOSED POSTURE: No unverified identity or provider event becomes success.
# FINANCIAL EXECUTION AUTHORITY: Encumbrance evidence only, no payment/settlement.
# END OF WILSY OS SOVEREIGN ARTIFACT
