"""TITLE: WILSY EOS authenticated candidate and employment-offer lifecycle API.
VERSION: v2.32.0-REVISION-BOUND-OWNER-OFFER-DECISION
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Exposes tenant-authorized hiring reads and commands over the canonical
         candidate, offer, evidence, and signature registries.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/hiring_lifecycle_router.py
COLLABORATION / OWNERSHIP: Mounted by the Python EOS API server; consumed by the HR client and candidate-evidence routes.
CERTIFICATION / UPDATE DATE: 2026-12-11.
CHANGELOG:
  v2.32.0-REVISION-BOUND-OWNER-OFFER-DECISION stores the exact reviewed revision and explicit canonical Owner compensating-review mode in immutable offer decision evidence; no other tenant gains Owner checker capacity.
  v2.31.0-SELECTED-STAGE-SOURCE-EVIDENCE derives candidate Selected-stage history evidence from the same-transaction verified immutable HR Director selection receipt and complete current panel basis; no duplicate candidate-profile upload is required.
  v2.30.0-SELECTION-AUTHORITY-REVALIDATION — Revalidates the active HR Director office-holder basis, immutable selection event, candidate revision and complete current panel fingerprint set in the same candidate-transition transaction.
  v2.29.0-HR19-SOURCE-GENERATED-INTERVIEW-TRANSITION — Derives immutable completed interview evidence from exact-tenant session, assigned panel, event-verified scorecards and recommendations inside the candidate transition transaction; removes duplicate HR Manager upload without changing other evidence gates.
  v2.28.0-ISOLATED-APPLICANT-REENROLMENT — Adds explicitly opted-in synthetic recovery proposal and independent HR Director approval, preserving original ciphertext, candidate history and exact tenant/requisition binding; no identity-continuity, offer or admission claim.
  CHANGELOG: v2.27.6-DURABLE-REVIEWER-NAME obtains the current authorized reviewer's exact tenant-bound durable given and family names under the same read session as the applicant; no JWT username, email or caller-provided fallback.
  HISTORICAL CHANGELOG: v2.27.5-ISOLATED-KEY-CONTINUITY requires existing protected isolated applicant key custody for both readiness and registry composition, preserving canonical production KMS and exact authorization.
  HISTORICAL CHANGELOG: v2.27.4-NONCACHEABLE-PROTECTED-NAME exposes a separately authorized candidate-specific protected-name read and current authenticated reviewer account/capacity without exposing email or applicant profile content.
  v2.27.4-NONCACHEABLE-PROTECTED-NAME — Mounts independently authenticated own-principal calendar OAuth start, completion, status and revocation routes; no secret or provider truth shortcut.\n  HISTORICAL v2.25.0-HR20-CANDIDATE-EVENT-HISTORY-READ — Adds authenticated candidate-only immutable stage/activity metadata with no profile, snapshot or communications disclosure.
  HISTORICAL v2.24.0-HR20-CANDIDATE-AUTHORIZED-FILTERS — Exposes exact-scoped candidate identity, requisition and stage filters via the existing authorized Mongo read path.
  HISTORICAL v2.23.1-HR19-TESTABLE-COMPLETE-ROUND-ADMISSION — Isolates current candidate multi-round stage admission in a transaction-bound source verifier with explicit cross-tenant/unfinished-round tests.
  v2.23.0-HR19-COMPLETE-MULTIROUND-STAGE-GATE — Permits multiple independently verified terminal interview rounds at one candidate revision, but denies reference-check progression with any unfinished round, duplicates or incomplete bounded source.
  v2.22.0-HR19-RETIRE-UNAPPROVED-LEGACY-SCORING — Retires unapproved legacy candidate-revision scorecard POST with 410; keeps historical immutable GET and uses approved-plan per-interview round scoring for new records.
  v2.21.0-HR19-VERSIONED-ROLE-PLAN-ROUTES — Mounts tenant-scoped requisition interview plans with separate HR maker and independent HR Director checker commands.
  v2.20.0-HR19-PANEL-SCORECARD-WRITE-AUTHORITY — Requires exact current interview ID/revision, IN_PROGRESS stage and active assigned panel IAM before any legacy rubric write; candidate-stage grant alone is insufficient.
  v2.19.0-HR19-CANDIDATE-CONTACT-CONSENT-MOUNT mounts candidate-only interview consent behind current separate authenticated portal enrollment; no email delivery authorization is inferred.\n  v2.19.0-HR19-CANDIDATE-CONTACT-CONSENT-MOUNT — Requires exactly source-completed, verified-current interview session before INTERVIEW-to-REFERENCE_CHECK candidate transition; recorded recommendation and selection remain independent.\n  v2.19.0-HR19-CANDIDATE-CONTACT-CONSENT-MOUNT — Blocks candidate SELECTED transition without exact-source approved, independent, fingerprint-verified HR Director interview selection decision and completed source session.\n  v2.19.0-HR19-CANDIDATE-CONTACT-CONSENT-MOUNT — Includes separately authorized interview-session scheduling, tenant-scoped reads and revision-controlled transitions. No panel IAM bypass, invitation delivery claim, hiring selection or financial authority.
  HISTORICAL v2.15.0-HR18-FINANCE-COMMAND-ROUTES — Mounts separately authenticated Owner/Finance offer budget and delegation commands and Finance review queue without inheriting Owner approval power.
  HISTORICAL v2.15.0-HR18-FINANCE-COMMAND-ROUTES — Approved offers require independently approved Finance commitment in the same offer-decision transaction; dispatch requires active unrevoked reservation. No budget source is minted and a missing source denies.
  HISTORICAL v2.15.0-HR18-FINANCE-COMMAND-ROUTES — Draft offer creation now requires a current approved exact-tenant requisition and matching position, employment type and location in the same transaction; no budget authorization is implied.
  HISTORICAL v2.15.0-HR18-FINANCE-COMMAND-ROUTES — Authenticated offer/candidate list/detail snapshot reads no longer require unrelated custody/index DDL, but retain canonical Mongo session, exact tenant permission and fail-closed results; write path unchanged.
  v2.11.0-POST-DISPATCH-RESCISSION-MOUNT — Mounts independently IAM-gated reason-bound post-dispatch rescission, preserving sent delivery truth and no legal notice claim.
  v2.10.0-RECONCILED-EXPIRY-MOUNT — Mounts independently IAM-guarded sent-offer expiration requiring reconciled terminal provider receipt and revocation of active candidate invitation.\n  HISTORICAL v2.9.0-WITHDRAWAL-EXCEPTION-MOUNT — Adds pre-dispatch approved withdrawal.\n  HISTORICAL v2.8.0-CANONICAL-OFFER-FACET-FILTERS — Adds canonical requisition, position, location and employment type filters.\n  HISTORICAL v2.7.0-GOVERNED-BULK-PREFLIGHT-MOUNT — Mounts IAM-separate read-only batch preview.
  HISTORICAL v2.6.0-CANDIDATE-ONLY-PORTAL-REVIEW — Mounts candidate-only protected offer review, retaining disabled acceptance.
  v2.10.0-RECONCILED-EXPIRY-MOUNT — Preserves the V1 unfiltered offer page response shape while emitting explicit sort/filter metadata only for actual filtered requests.
  HISTORICAL v2.5.0-OFFERS-GOVERNED-QUEUE-FILTERS — Adds authorized server-side status, exact offer/candidate identity filters and expiry-aware sorting to consistent offer pages.
  HISTORICAL v2.4.1-TENANT-OFFER-DELIVERY-READBACK — Joins exact-tenant dispatch status into canonical paginated and detail reads so UI cannot infer delivery from SENT.
  HISTORICAL v2.4.0-ATOMIC-OFFER-DELIVERY-INTENT — Couples authorized OFFER_SENT to transactional tenant-bound dispatch intent and separate receipt readback. No provider or recipient delivery is claimed.\n  HISTORICAL v2.3.0-GOVERNED-ONBOARDING-PREPARATION — Adds authorized, source-verified non-admission onboarding preparation and revision-controlled operational task confirmations; proof of identity, signed acceptance, employee admission, IAM and payroll remain blocked.
  v2.2.0-POLICY-ROUTED-OFFER-DECISIONS — Couples existing offer submit/decision to exact-tenant policy capacity work edges and immutable events in the same transaction, with limited legacy-source adoption and a capacity-scoped pending offer queue.
  v2.1.0-EXACT-SCORECARD-READBACK — Adds direct scorecard proof read and bounded paginated interview history with independent exact candidate authorization, avoiding false complete-history claims.
  v2.25.1-ISOLATED-APPLICANT-CRYPTO-TEST requires exact disposable managed HR isolation to use process-only AES-GCM; all other runtimes remain on configured AWS KMS and fail closed.\n  v2.0.0-EVIDENCE-BACKED-INTERVIEW-SCORECARDS — Adds candidate-stage-gated numeric interview scorecards with source evidence digest validation, immutable tenant-scoped events and revision-bound readback. Existing candidate transition authorization is required; scorecards do not decide offers or employment.
  v1.9.0-APPROVED-REQUISITION-PII-ADMISSION — Requires currently approved same-tenant headcount before encrypted PII custody is recorded; profile, replay and candidate binding remain requisition scoped.
  v1.8.0-ENCRYPTED-PROFILE-BINDING — Adds KMS-encrypted applicant profile creation and exact-tenant profile custody verification to both candidate create routes; offer acceptance remains disabled.
  v1.7.0-SERVER-ISSUED-CANDIDATE-INTAKE — Adds a distinct authorized candidate intake route with server-issued opaque identity, exact-tenant approved-requisition checks, existing protected profile-reference contract, and transactionally reconciled idempotency replay. Does not claim to store PII or perform identity proofing.
  v1.6.0-SAFE-MY-WORK-PROJECTION — Adds an internal, source-owned, minimal
  action projection for Unified My Work. Candidate, offer-term, compensation,
  identity and evidence data remain inside this owner; every action command
  retains its own current authorization, maker-checker, revision and evidence
  checks.
  v1.5.0-PLATFORM-EMPLOYER-ROUTE-SCOPE — Adds exact-WILSY platform-employer permission pairs to candidate and offer operations while retaining customer HR entitlement gating and disabled acceptance.
  v1.4.0-CANDIDATE-IDENTITY-BINDING-FAIL-CLOSED — Keeps the authenticated acceptance route unavailable before offer lookup, PKI verification, or persistence until an approved candidate identity proofing source binds the signer to the candidate.
  v1.3.0-CUSTODY-VERIFIED-CANDIDATE-TRANSITION — Requires an immutable candidate evidence ID/version in the exact tenant and verifies its registered content digest before recording a stage transition.
  v1.2.0-APPROVED-REQUISITION-CANDIDATE-GATE — Requires a source-verified approved requisition in the same tenant before candidate creation.
  v1.1.0-TENANT-SCOPED-HIRING-READ-PAGES — Adds bounded candidate and offer list reads using existing exact-tenant read capabilities and snapshot transactions.
  v1.0.0 — Establishes authenticated tenant-scoped candidate and offer lifecycle commands.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Applicant names/contact details are encrypted by KMS in separate custody; candidate create binds only verified exact-tenant profile references. Candidate evidence is digest-bound; institutional signing is not identity proof.
TENANT BOUNDARY: Every lifecycle read and command uses the exact authenticated tenant; platform-employer pairs are selected only for canonical WILSY.
AUTHORITY BOUNDARY: Customer HR routes require active exact-tenant HR entitlement plus tenant IAM and applicable workforce currentness. Canonical WILSY employer routes use separately assigned platform-employer permissions through the same EOS resolver. Candidate transitions require exact evidence custody; offer acceptance remains disabled until a governed candidate identity source binds the signer to the candidate.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, execution, or settlement authority is granted.
TRANSACTION BOUNDARY: MongoDB snapshot transactions own persisted lifecycle changes and consistent list totals.
"""
from __future__ import annotations

from dataclasses import replace
from datetime import date, datetime, timezone
from uuid import uuid4
import base64
import hashlib
import hmac
import json
import os
import re
from typing import Annotated, Any, Literal

import boto3
from botocore.exceptions import ClientError
from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import RequireTenantAuthorization, TenantAuthorizationContext
from tools.eos.auth.workspace_bootstrap_projection import WILSY_COMPANY_TENANT_ID
from tools.eos.saas.hr.interview_outcome_registry import (
    InterviewOutcomeRegistry, InterviewOutcomeError, InterviewOutcomeNotFound,
    REVIEW_COLLECTION as INTERVIEW_REVIEWS,
    SELECTION_COLLECTION as INTERVIEW_SELECTIONS,
    EVENT_COLLECTION as INTERVIEW_OUTCOME_EVENTS,
)
from tools.eos.saas.hr.interview_session_registry import (
    InterviewSessionRegistry, InterviewSessionError, InterviewSessionNotFound,
    COLLECTION as INTERVIEW_SESSIONS,
    EVENT_COLLECTION as INTERVIEW_SESSION_EVENTS,
)
from tools.eos.saas.hr.interview_round_scorecard_registry import (
    InterviewRoundScorecardRegistry,
    COLLECTION as INTERVIEW_ROUND_SCORECARDS,
    EVENT_COLLECTION as INTERVIEW_ROUND_SCORECARD_EVENTS,
)
from tools.eos.api.interview_session_router import router as interview_session_router, _selection_authority_basis
from tools.eos.api.interview_calendar_oauth_router import router as interview_calendar_oauth_router
from tools.eos.api.interview_assessment_plan_router import router as interview_assessment_plan_router
from tools.eos.api.interview_candidate_portal_router import router as interview_candidate_portal_router
from tools.eos.api.offer_finance_router import router as offer_finance_router
from tools.eos.api.candidate_offer_portal_router import router as candidate_offer_portal_router
from tools.eos.api.offer_bulk_preflight_router import router as offer_bulk_preflight_router
from tools.eos.api.offer_pre_dispatch_withdrawal_router import router as offer_pre_dispatch_withdrawal_router
from tools.eos.api.offer_reconciled_expiration_router import router as offer_reconciled_expiration_router
from tools.eos.api.offer_post_dispatch_rescission_router import router as offer_post_dispatch_rescission_router
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.domain.hiring_lifecycle import (
    CandidateApplication, CandidateStage, CandidateStageEvidence,
    EmploymentOffer, OfferTerms, OfferDecision, OfferStatus,
)
from tools.eos.saas.domain.candidate_evidence import CandidateEvidenceKind
from tools.eos.saas.domain.headcount_requisition import RequisitionStatus
from tools.eos.saas.hr.candidate_evidence_registry import (
    COLLECTION as CANDIDATE_EVIDENCE_COLLECTION,
    EVENT_COLLECTION as CANDIDATE_EVIDENCE_EVENT_COLLECTION,
    CandidateEvidenceRegistry,
    CandidateEvidenceRegistryNotFound,
    CandidateEvidenceRegistryError,
)
from tools.eos.saas.hr.candidate_evidence_s3_storage_adapter import (
    CandidateEvidenceS3Configuration,
    CandidateEvidenceS3Error,
    CandidateEvidenceS3StorageAdapter,
)
from tools.eos.security.institutional_signer_enrollment_registry import (
    COLLECTION as INSTITUTIONAL_SIGNER_COLLECTION,
    EVENT_COLLECTION as INSTITUTIONAL_SIGNER_EVENT_COLLECTION,
    INSTITUTIONAL_TENANT_ID,
    InstitutionalSignerEnrollmentRegistry,
    InstitutionalSignerRegistryConflict,
    InstitutionalSignerRegistryError,
)
from tools.eos.security.institutional_signature_evidence_registry import (
    COLLECTION as INSTITUTIONAL_SIGNATURE_COLLECTION,
    EVENT_COLLECTION as INSTITUTIONAL_SIGNATURE_EVENT_COLLECTION,
    InstitutionalSignatureEvidenceError,
    InstitutionalSignatureEvidenceRegistry,
)
from tools.eos.saas.hr.headcount_requisition_registry import (
    COLLECTION as HEADCOUNT_COLLECTION,
    EVENT_COLLECTION as HEADCOUNT_EVENT_COLLECTION,
    HeadcountRequisitionNotFound,
    HeadcountRequisitionRegistry,
    HeadcountRequisitionRegistryError,
)
from tools.eos.saas.hr.onboarding_preparation_registry import (
    COLLECTION as ONBOARDING_COLLECTION,
    EVENT_COLLECTION as ONBOARDING_EVENT_COLLECTION,
    OnboardingPreparationRegistry, OnboardingPreparationError,
    OnboardingPreparationConflict, OnboardingPreparationNotFound,
)
from tools.eos.saas.hr.offer_finance_commitments import (
    OfferFinanceCommitmentRegistry, OfferFundingConflict, OfferFundingError,
)
from tools.eos.saas.hr.offer_delivery_outbox import (
    OfferDeliveryOutbox, OfferDeliveryOutboxError,
)
from tools.eos.saas.hr.offer_approval_work_graph import (
    COLLECTION as OFFER_WORK_COLLECTION,
    EVENT_COLLECTION as OFFER_WORK_EVENT_COLLECTION,
    OfferApprovalWorkGraph, OfferApprovalGraphError, OfferApprovalGraphConflict,
)
from tools.eos.saas.hr.interview_scorecard_registry import (
    COLLECTION as INTERVIEW_SCORECARD_COLLECTION,
    EVENT_COLLECTION as INTERVIEW_SCORECARD_EVENT_COLLECTION,
    InterviewScorecardRegistry, InterviewScorecardError, InterviewScorecardConflict,
    InterviewScorecardNotFound,
)
from tools.eos.saas.hr.protected_applicant_profile_registry import (
    PROFILE_COLLECTION, PROFILE_EVENT_COLLECTION,
    ProtectedApplicantProfileRegistry,
    ApplicantProfileError, ApplicantProfileConflict, ApplicantProfileNotFound,
)
from tools.eos.saas.hr.hiring_lifecycle_registry import (
    CANDIDATE_COLLECTION, OFFER_COLLECTION, EVENT_COLLECTION,
    MAX_PAGE_LIMIT, MAX_PAGE_OFFSET, HiringLifecycleRegistry,
    HiringLifecycleNotFound, HiringLifecycleRegistryConflict,
    HiringLifecycleRegistryError,
)

VERSION = "v2.30.0-SELECTION-AUTHORITY-REVALIDATION"
router = APIRouter(prefix="/hr/hiring", tags=["Hiring Lifecycle"])
_CANDIDATE_READ = RequireTenantAuthorization(
    "hr:hiring_candidate:read", "hr_hiring_candidate_read",
    platform_employer_permission_id="platform_employer:hiring_candidate:read",
    platform_employer_operation="platform_employer_hiring_candidate_read",
)
_CANDIDATE_PROFILE_READ = RequireTenantAuthorization(
    "hr:hiring_candidate:profile_read", "hr_hiring_candidate_profile_read",
    platform_employer_permission_id="platform_employer:hiring_candidate:profile_read",
    platform_employer_operation="platform_employer_hiring_candidate_profile_read",
)
_CANDIDATE_CREATE = RequireTenantAuthorization(
    "hr:hiring_candidate:create", "hr_hiring_candidate_create",
    platform_employer_permission_id="platform_employer:hiring_candidate:create",
    platform_employer_operation="platform_employer_hiring_candidate_create",
)
_PRACTICE_RECOVERY_DECIDE = RequireTenantAuthorization(
    "hr:hiring_candidate:practice_identity_recover",
    "hr_hiring_candidate_practice_identity_recover",
)
_CANDIDATE_TRANSITION = RequireTenantAuthorization(
    "hr:hiring_candidate:transition", "hr_hiring_candidate_transition",
    platform_employer_permission_id="platform_employer:hiring_candidate:transition",
    platform_employer_operation="platform_employer_hiring_candidate_transition",
)
_OFFER_READ = RequireTenantAuthorization(
    "hr:hiring_offer:read", "hr_hiring_offer_read",
    platform_employer_permission_id="platform_employer:hiring_offer:read",
    platform_employer_operation="platform_employer_hiring_offer_read",
)
_OFFER_CREATE = RequireTenantAuthorization(
    "hr:hiring_offer:create", "hr_hiring_offer_create",
    platform_employer_permission_id="platform_employer:hiring_offer:create",
    platform_employer_operation="platform_employer_hiring_offer_create",
)
_OFFER_SUBMIT = RequireTenantAuthorization(
    "hr:hiring_offer:submit", "hr_hiring_offer_submit",
    platform_employer_permission_id="platform_employer:hiring_offer:submit",
    platform_employer_operation="platform_employer_hiring_offer_submit",
)
_OFFER_DECIDE = RequireTenantAuthorization(
    "hr:hiring_offer:decide", "hr_hiring_offer_decide",
    platform_employer_permission_id="platform_employer:hiring_offer:decide",
    platform_employer_operation="platform_employer_hiring_offer_decide",
)
_OFFER_SEND = RequireTenantAuthorization(
    "hr:hiring_offer:send", "hr_hiring_offer_send",
    platform_employer_permission_id="platform_employer:hiring_offer:send",
    platform_employer_operation="platform_employer_hiring_offer_send",
)
_OFFER_ACCEPT = RequireTenantAuthorization("hr:hiring_offer:accept", "hr_hiring_offer_accept")
_OFFER_SIGN = RequireTenantAuthorization(
    "hr:hiring_offer:sign", "hr_hiring_offer_sign",
    platform_employer_permission_id="platform_employer:hiring_offer:sign",
    platform_employer_operation="platform_employer_hiring_offer_sign",
)


class StrictModel(BaseModel):
    """Reject undeclared command fields at authenticated hiring boundaries."""

    model_config = ConfigDict(extra="forbid")


class CandidateCreate(StrictModel):
    """Canonical candidate creation input; tenant and actor come from EOS context."""

    candidate_id: str = Field(min_length=1, max_length=180)
    requisition_id: str = Field(min_length=1, max_length=180)
    candidate_profile_reference: str = Field(min_length=1, max_length=240)
    source: str = Field(min_length=1, max_length=120)


class ApplicantProfileCreate(StrictModel):
    """PII intake for an already approved tenant recruiting requisition."""

    requisition_id: str = Field(min_length=1, max_length=180)
    legal_given_name: str = Field(min_length=1, max_length=240)
    legal_family_name: str = Field(min_length=1, max_length=240)
    contact_email: str = Field(min_length=3, max_length=254)
    contact_phone: str | None = Field(default=None, max_length=240)


class PracticeIdentityRecoveryProposal(StrictModel):
    """Fresh synthetic applicant submission; it never proves the original identity."""

    expected_revision: int = Field(strict=True, ge=1)
    acknowledge_original_identity_unverified: Literal[True]
    legal_given_name: str = Field(min_length=1, max_length=240)
    legal_family_name: str = Field(min_length=1, max_length=240)
    contact_email: str = Field(min_length=3, max_length=254)
    contact_phone: str | None = Field(default=None, max_length=240)


class PracticeIdentityRecoveryDecision(StrictModel):
    """Independent approval of one reserved submission, not a stage advancement."""

    expected_revision: int = Field(strict=True, ge=1)
    proposal_reference: str = Field(pattern=r"^applicant-profile://[a-f0-9]{32}$")
    acknowledge_original_identity_unverified: Literal[True]


class CandidateIntake(StrictModel):
    """Create a candidate using only an existing protected profile reference.

    The server issues the candidate identifier. This input has no plain-text
    name, contact, identity-document or applicant-PII fields. The reference
    must already exist in a separately authorized protected profile service.
    """

    requisition_id: str = Field(min_length=1, max_length=180)
    candidate_profile_reference: str = Field(min_length=1, max_length=240)
    source: str = Field(min_length=1, max_length=120)


class InterviewScorecardCreate(StrictModel):
    """A source-custody-backed assessment, never a hiring decision."""

    expected_candidate_revision: int = Field(ge=1, strict=True)
    interview_id: str = Field(pattern=r"^IVS-[A-F0-9]{32}$")
    expected_interview_revision: int = Field(strict=True, ge=1)
    scores: dict[str, Annotated[int, Field(strict=True, ge=1, le=5)]]
    evidence_reference: str = Field(
        pattern=r"^candidate-evidence://[A-Za-z0-9][A-Za-z0-9._:-]{0,255}/[A-Za-z0-9][A-Za-z0-9._:-]{0,255}$",
    )
    evidence_fingerprint: str = Field(pattern=r"^[0-9a-f]{128}$")


class CandidateTransition(StrictModel):
    """Evidence-backed candidate transition with optimistic revision control."""

    expected_revision: int = Field(ge=1, strict=True)
    target_stage: CandidateStage
    reason: str = Field(min_length=1, max_length=2000)
    evidence_reference: str | None = Field(
        default=None, min_length=1, max_length=240,
        pattern=r"^candidate-evidence://[A-Za-z0-9][A-Za-z0-9._:-]{0,255}/[A-Za-z0-9][A-Za-z0-9._:-]{0,255}$",
    )
    evidence_fingerprint: str | None = Field(default=None, pattern=r"^[0-9a-f]{128}$")


class OfferCreate(StrictModel):
    """Offer preparation input; approval and acceptance remain separate commands."""

    offer_id: str = Field(min_length=1, max_length=180)
    candidate_id: str = Field(min_length=1, max_length=180)
    requisition_id: str = Field(min_length=1, max_length=180)
    position_title: str = Field(min_length=1, max_length=180)
    employment_type: str = Field(min_length=1, max_length=80)
    work_location: str = Field(min_length=1, max_length=180)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    gross_compensation_minor: int = Field(gt=0, strict=True)
    pay_frequency: str = Field(min_length=1, max_length=40)
    start_date: date
    expires_at: datetime


class OnboardingPreparationCreate(StrictModel):
    """Admit preparation only against the current existing approved offer."""

    expected_offer_revision: int = Field(strict=True, ge=1)


class OnboardingTaskConfirm(StrictModel):
    """Staff-attest one operational task; no legal/identity gate can be completed."""

    expected_plan_revision: int = Field(strict=True, ge=1)
    reason: str = Field(min_length=1, max_length=1000)


class OfferDecisionRequest(StrictModel):
    """Independent offer decision input bound to the expected revision."""

    expected_revision: int = Field(ge=1, strict=True)
    approved: bool
    reason: str = Field(min_length=1, max_length=2000)


class OfferSignatureManifestRequest(StrictModel):
    """Exact signed-offer evidence reference used for signing and verification."""

    expected_revision: int = Field(ge=1, strict=True)
    evidence_reference: str = Field(min_length=1, max_length=240)
    evidence_fingerprint: str = Field(pattern=r"^[0-9a-f]{128}$")
    evidence_version_id: str = Field(min_length=1, max_length=256)


class OfferAcceptanceRequest(OfferSignatureManifestRequest):
    """Candidate-consent evidence; this request never admits an employee or IAM principal."""

    accepted_at: datetime
    signer_certificate_pem_base64: str = Field(min_length=1, max_length=65536)
    intermediate_certificate_pems_base64: list[Annotated[str, Field(min_length=1, max_length=65536)]] = Field(min_length=1, max_length=8)
    detached_signature_base64: str = Field(min_length=1, max_length=32768)


def _signed_offer_manifest(*, tenant_id: str, offer: EmploymentOffer, evidence: Any) -> bytes:
    """Canonical signer input commits to exact offer terms and immutable document bytes."""
    terms_bytes = json.dumps(
        offer.terms.to_dict(), sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")
    manifest = {
        "schema": "wilsy.hr.signed_offer_signature_manifest.v1",
        "tenant_id": tenant_id,
        "offer_id": offer.offer_id,
        "requisition_id": offer.requisition_id,
        "candidate_id": offer.candidate_id,
        "offer_terms_sha3_512": hashlib.sha3_512(terms_bytes).hexdigest(),
        "evidence_id": evidence.evidence_id,
        "evidence_version_id": evidence.evidence_version_id,
        "evidence_kind": CandidateEvidenceKind.SIGNED_OFFER.value,
        "evidence_digest_sha3_512": evidence.content_digest_sha3_512,
    }
    return json.dumps(
        manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")


def _registry(db: Any) -> HiringLifecycleRegistry:
    """Compose canonical lifecycle collections with majority read/write concern."""
    opts = {"write_concern": WriteConcern(w="majority", j=True), "read_concern": ReadConcern("majority")}
    return HiringLifecycleRegistry(
        db.get_collection(CANDIDATE_COLLECTION, **opts),
        db.get_collection(OFFER_COLLECTION, **opts),
        db.get_collection(EVENT_COLLECTION, **opts),
    )


def _transaction(callback, *, read_only: bool = False):
    """Run one registry operation in the existing caller-owned snapshot transaction.

    This boundary ensures indexes before use, translates persistence failures to
    stable HTTP outcomes, and never converts an unavailable read into empty data.
    """
    client, db = get_client(), get_database()
    if client is None or db is None:
        raise HTTPException(status_code=503, detail="HIRING_DATABASE_UNAVAILABLE")
    try:
        registry = _registry(db)
        # Authorized GETs must not require unrelated signature/evidence index DDL.
        # Mutations retain all existing index and majority transaction checks.
        if not read_only:
            HiringLifecycleRegistry.ensure_indexes(
                db.get_collection(CANDIDATE_COLLECTION),
                db.get_collection(OFFER_COLLECTION),
                db.get_collection(EVENT_COLLECTION),
            )
            CandidateEvidenceRegistry.ensure_indexes(
                db.get_collection(CANDIDATE_EVIDENCE_COLLECTION),
                db.get_collection(CANDIDATE_EVIDENCE_EVENT_COLLECTION),
            )
            InstitutionalSignatureEvidenceRegistry.ensure_indexes(
                db[INSTITUTIONAL_SIGNATURE_COLLECTION],
                db[INSTITUTIONAL_SIGNATURE_EVENT_COLLECTION],
            )
            InstitutionalSignerEnrollmentRegistry.ensure_indexes(
                db[INSTITUTIONAL_SIGNER_COLLECTION],
                db[INSTITUTIONAL_SIGNER_EVENT_COLLECTION],
            )
        with client.start_session() as session:
            return session.with_transaction(
                lambda tx: callback(registry, tx),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except OfferDeliveryOutboxError as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except HiringLifecycleNotFound as error:
        raise HTTPException(status_code=404, detail=error.code) from error
    except HiringLifecycleRegistryConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except InstitutionalSignerRegistryConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except (HiringLifecycleRegistryError, CandidateEvidenceRegistryError,
            InstitutionalSignatureEvidenceError, InstitutionalSignerRegistryError) as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except HTTPException:
        raise
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=503, detail="HIRING_TRANSACTION_UNAVAILABLE") from error


def _command_fingerprint(*, tenant_id: str, actor_id: str, aggregate_id: str, action: str, payload: dict[str, Any]) -> str:
    """Fingerprint the exact tenant, actor, aggregate, action, and command payload."""
    canonical = json.dumps({"tenant_id": tenant_id, "actor_id": actor_id, "aggregate_id": aggregate_id, "action": action, "payload": payload}, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha3_512(canonical.encode("utf-8")).hexdigest()


def _idempotent_id(tenant_id: str, key: str, prefix: str) -> str:
    """Derive a stable opaque decision identifier from tenant-scoped input."""
    digest = hashlib.sha3_256(f"{tenant_id}:{key}".encode()).hexdigest()[:24].upper()
    return f"{prefix}-{digest}"


def _project_my_work(
    *,
    tenant_id: str,
    principal_id: str,
    may_submit: bool,
    may_decide: bool,
    may_send: bool,
    now: datetime,
) -> dict[str, object]:
    """Return source-owned, non-sensitive pending offer actions only.

    The aggregate must independently admit the offer read capability and each
    action capability before invoking this private adapter. The lifecycle owner
    reads its own snapshot transaction and returns opaque action identities and
    lifecycle state only; candidate identifiers, profile references, offer
    terms, remuneration, evidence and actor identities never cross into My
    Work. Candidate transitions are intentionally absent because the current
    domain has no authenticated-principal action assignment. Offer commands
    retain authoritative status, revision, maker-checker and evidence checks.
    """
    if not isinstance(principal_id, str) or not principal_id.strip():
        raise HTTPException(status_code=503, detail="HIRING_MY_WORK_SCOPE_INVALID")
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise HTTPException(status_code=503, detail="HIRING_MY_WORK_CLOCK_INVALID")

    def read(registry: HiringLifecycleRegistry, session: Any) -> dict[str, object]:
        items: list[dict[str, object]] = []
        offset = 0
        total: int | None = None
        while total is None or offset < total:
            page, page_total = registry.list_offers(
                tenant_id=tenant_id,
                limit=MAX_PAGE_LIMIT,
                offset=offset,
                session=session,
            )
            if total is None:
                total = page_total
            elif page_total != total:
                raise HTTPException(status_code=503, detail="HIRING_MY_WORK_SNAPSHOT_INCONSISTENT")
            for value in page:
                if (
                    may_submit
                    and value.status is OfferStatus.DRAFT
                    and value.prepared_by_principal_id == principal_id
                ):
                    items.append({
                        "work_item_id": f"OFFER:{value.offer_id}:SUBMIT",
                        "title": "Submit employment offer",
                        "status": "PENDING_ACTION",
                        "priority": "NORMAL",
                        "kind": "HR_OFFER_SUBMIT",
                    })
                elif (
                    may_decide
                    and value.status is OfferStatus.SUBMITTED
                    and value.prepared_by_principal_id != principal_id
                ):
                    items.append({
                        "work_item_id": f"OFFER:{value.offer_id}:DECIDE",
                        "title": "Independently decide employment offer",
                        "status": "PENDING_ACTION",
                        "priority": "HIGH",
                        "kind": "HR_OFFER_DECISION",
                    })
                elif (
                    may_send
                    and value.status is OfferStatus.APPROVED
                    and value.terms.expires_at > now
                ):
                    items.append({
                        "work_item_id": f"OFFER:{value.offer_id}:SEND",
                        "title": "Send approved employment offer",
                        "status": "PENDING_ACTION",
                        "priority": "HIGH",
                        "kind": "HR_OFFER_SEND",
                    })
            offset += len(page)
            if not page and offset < (total or 0):
                raise HTTPException(status_code=503, detail="HIRING_MY_WORK_PAGE_INCOMPLETE")
            if offset > MAX_PAGE_OFFSET:
                raise HTTPException(status_code=503, detail="HIRING_MY_WORK_BOUND_EXCEEDED")
        return {"tenant_id": tenant_id, "items": items}

    return _transaction(read)


def _profile_registry(database: Any, *, initialize_indexes: bool = True) -> ProtectedApplicantProfileRegistry:
    """Bind exact-tenant KMS-backed custody; never fall back to plaintext."""
    key_id = os.environ.get("WILSY_HR_APPLICANT_KMS_KEY_ID", "").strip()
    region = os.environ.get("AWS_REGION", "").strip()
    isolated = os.environ.get("WILSY_HR_APPLICANT_KMS_PROVIDER") == "ISOLATED_AESGCM"
    if isolated:
        from tools.eos.engineering.isolated_applicant_kms import isolated_applicant_crypto_admitted
        if not isolated_applicant_crypto_admitted():
            raise HTTPException(status_code=503, detail="APPLICANT_ISOLATED_ENCRYPTION_CONTEXT_DENIED")
        from tools.eos.engineering.isolated_applicant_kms import (
            IsolatedApplicantKms, IsolatedApplicantKeyError,
        )
        try:
            kms = IsolatedApplicantKms.from_environment()
        except IsolatedApplicantKeyError as error:
            raise HTTPException(status_code=503, detail=str(error)) from error
        key_id = "WILSY-ISOLATED-HR-APPLICANT"
    else:
        if not key_id or not region:
            raise HTTPException(status_code=503, detail="APPLICANT_PROFILE_KMS_CONFIGURATION_REQUIRED")
        try:
            kms = boto3.client("kms", region_name=region)
        except Exception as error:
            raise HTTPException(status_code=503, detail="APPLICANT_PROFILE_DEPENDENCY_UNAVAILABLE") from error
    try:
        profiles = database.get_collection(
            PROFILE_COLLECTION, write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        )
        events = database.get_collection(
            PROFILE_EVENT_COLLECTION, write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        )
        if initialize_indexes:
            ProtectedApplicantProfileRegistry.ensure_indexes(profiles, events)
        return ProtectedApplicantProfileRegistry(
            profiles, events, kms_client=kms, kms_key_id=key_id,
        )
    except ApplicantProfileError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except Exception as error:
        raise HTTPException(status_code=503, detail="APPLICANT_PROFILE_DEPENDENCY_UNAVAILABLE") from error


def _verify_profile(
    custody: ProtectedApplicantProfileRegistry, *,
    tenant_id: str, requisition_id: str, profile_reference: str, session: Any,
) -> None:
    """Reject a missing, invalid or cross-tenant profile before candidate writes."""
    try:
        custody.verify_reference(
            tenant_id=tenant_id, requisition_id=requisition_id,
            profile_reference=profile_reference, session=session,
        )
    except (ApplicantProfileNotFound, ApplicantProfileConflict) as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except ApplicantProfileError as error:
        status = 422 if error.code == "APPLICANT_PROFILE_REFERENCE_INVALID" else 503
        raise HTTPException(status_code=status, detail=error.code) from error


@router.get("/profiles/readiness")
async def applicant_profile_readiness(
    context: TenantAuthorizationContext = Depends(_CANDIDATE_CREATE),
) -> dict[str, object]:
    """Fail-closed capacity-authorized configuration preflight, not KMS proof."""
    key_id = os.environ.get("WILSY_HR_APPLICANT_KMS_KEY_ID", "").strip()
    region = os.environ.get("AWS_REGION", "").strip()
    isolated_requested = os.environ.get("WILSY_HR_APPLICANT_KMS_PROVIDER") == "ISOLATED_AESGCM"
    if isolated_requested:
        from tools.eos.engineering.isolated_applicant_kms import isolated_applicant_crypto_admitted
    if isolated_requested and not isolated_applicant_crypto_admitted():
        return {
            "state": "BLOCKED",
            "reason": "APPLICANT_ISOLATED_ENCRYPTION_CONTEXT_DENIED",
            "encryption_verified": False,
        }
    if isolated_requested:
        from tools.eos.engineering.isolated_applicant_kms import (
            read_isolated_applicant_key, IsolatedApplicantKeyError,
        )
        try:
            read_isolated_applicant_key()
        except IsolatedApplicantKeyError as error:
            return {"state": "BLOCKED", "reason": str(error), "encryption_verified": False}
    if not isolated_requested and (not key_id or not region):
        return {
            "state": "BLOCKED",
            "reason": "APPLICANT_PROFILE_KMS_CONFIGURATION_REQUIRED",
            "encryption_verified": False,
        }
    return {
        "state": "CONFIGURED_UNVERIFIED",
        "reason": None,
        "encryption_verified": False,
    }


@router.post("/profiles", status_code=201)
async def create_applicant_profile(
    body: ApplicantProfileCreate,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_CANDIDATE_CREATE),
):
    """Create encrypted applicant custody; no identity proof, candidate, IAM or employment."""
    database = get_database()
    if database is None:
        raise HTTPException(status_code=503, detail="HIRING_DATABASE_UNAVAILABLE")
    custody = _profile_registry(database)
    fields = body.model_dump(exclude_none=True, exclude={"requisition_id"})
    headcount_current = database.get_collection(
        HEADCOUNT_COLLECTION, write_concern=WriteConcern(w="majority", j=True),
        read_concern=ReadConcern("majority"),
    )
    headcount_events = database.get_collection(
        HEADCOUNT_EVENT_COLLECTION, write_concern=WriteConcern(w="majority", j=True),
        read_concern=ReadConcern("majority"),
    )
    try:
        HeadcountRequisitionRegistry.ensure_indexes(headcount_current, headcount_events)
    except HeadcountRequisitionRegistryError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    headcount = HeadcountRequisitionRegistry(headcount_current, headcount_events)

    def command(_hiring: HiringLifecycleRegistry, tx: Any) -> str:
        try:
            try:
                requisition = headcount.get(
                    tenant_id=context.tenant_id, requisition_id=body.requisition_id,
                    session=tx,
                )
            except HeadcountRequisitionNotFound as error:
                raise HTTPException(
                    status_code=409, detail="HIRING_APPROVED_REQUISITION_REQUIRED",
                ) from error
            if requisition.status is not RequisitionStatus.APPROVED:
                raise HTTPException(status_code=409, detail="HIRING_APPROVED_REQUISITION_REQUIRED")
            return custody.create_profile(
                tenant_id=context.tenant_id, requisition_id=body.requisition_id,
                actor_principal_id=context.identity.identity_id,
                idempotency_key=idempotency_key, fields=fields, session=tx,
            )
        except ApplicantProfileConflict as error:
            raise HTTPException(status_code=409, detail=error.code) from error
        except ApplicantProfileError as error:
            status = 422 if error.code in {
                "APPLICANT_PROFILE_FIELDS_INVALID", "APPLICANT_PROFILE_EMAIL_INVALID",
                "APPLICANT_PROFILE_TOO_LARGE",
            } else 503
            raise HTTPException(status_code=status, detail=error.code) from error

    ref = _transaction(command)
    return {"profile_reference": ref, "custody_state": "ENCRYPTED"}


@router.post("/candidates", status_code=201)
async def create_candidate(
    body: CandidateCreate,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_CANDIDATE_CREATE),
):
    """Create a candidate only for an approved requisition in the exact tenant.

    The headcount registry is read inside the same snapshot transaction as the
    candidate write. This prevents an unapproved or cross-tenant requisition ID
    from creating a candidate lifecycle record.
    """
    database = get_database()
    if database is None:
        raise HTTPException(status_code=503, detail="HIRING_DATABASE_UNAVAILABLE")
    headcount_current = database.get_collection(
        HEADCOUNT_COLLECTION,
        write_concern=WriteConcern(w="majority", j=True),
        read_concern=ReadConcern("majority"),
    )
    headcount_events = database.get_collection(
        HEADCOUNT_EVENT_COLLECTION,
        write_concern=WriteConcern(w="majority", j=True),
        read_concern=ReadConcern("majority"),
    )
    try:
        HeadcountRequisitionRegistry.ensure_indexes(headcount_current, headcount_events)
    except HeadcountRequisitionRegistryError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    headcount_registry = HeadcountRequisitionRegistry(headcount_current, headcount_events)
    custody = _profile_registry(database)
    now = datetime.now(timezone.utc)
    value = CandidateApplication(
        tenant_id=context.tenant_id, candidate_id=body.candidate_id,
        requisition_id=body.requisition_id,
        candidate_profile_reference=body.candidate_profile_reference,
        source=body.source, created_by_principal_id=context.identity.identity_id,
        created_at=now,
    )

    def command(registry: HiringLifecycleRegistry, tx: Any) -> CandidateApplication:
        try:
            requisition = headcount_registry.get(
                tenant_id=context.tenant_id,
                requisition_id=body.requisition_id,
                session=tx,
            )
        except HeadcountRequisitionNotFound as error:
            raise HTTPException(
                status_code=409,
                detail="HIRING_APPROVED_REQUISITION_REQUIRED",
            ) from error
        if requisition.status is not RequisitionStatus.APPROVED:
            raise HTTPException(
                status_code=409,
                detail="HIRING_APPROVED_REQUISITION_REQUIRED",
            )
        _verify_profile(
            custody, tenant_id=context.tenant_id, requisition_id=body.requisition_id,
            profile_reference=body.candidate_profile_reference, session=tx,
        )
        return registry.create_candidate(
            value, actor_principal_id=context.identity.identity_id,
            occurred_at=now, session=tx, idempotency_key=idempotency_key,
        )

    return _transaction(command).to_dict()


@router.post("/candidates/intake", status_code=201)
async def intake_candidate(
    body: CandidateIntake,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_CANDIDATE_CREATE),
):
    """Issue an opaque candidate ID without asking a browser to choose it.

    Only existing protected profile references are accepted, never name/email
    PII. The same exact-tenant, authorized-requisition transaction and
    immutable candidate-event registry remain authoritative. Replays recover
    the stored candidate by event key and compare the requested source
    semantics and actor before returning it. This is not a protected applicant
    profile creation endpoint and does not grant employment or IAM authority.
    """
    db = get_database()
    if db is None:
        raise HTTPException(status_code=503, detail="HIRING_DATABASE_UNAVAILABLE")
    current = db.get_collection(
        HEADCOUNT_COLLECTION,
        write_concern=WriteConcern(w="majority", j=True),
        read_concern=ReadConcern("majority"),
    )
    events = db.get_collection(
        HEADCOUNT_EVENT_COLLECTION,
        write_concern=WriteConcern(w="majority", j=True),
        read_concern=ReadConcern("majority"),
    )
    try:
        HeadcountRequisitionRegistry.ensure_indexes(current, events)
    except HeadcountRequisitionRegistryError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    headcount = HeadcountRequisitionRegistry(current, events)
    custody = _profile_registry(db)
    actor_id = context.identity.identity_id
    tenant_id = context.tenant_id

    def command(registry: HiringLifecycleRegistry, tx: Any) -> CandidateApplication:
        try:
            requisition = headcount.get(
                tenant_id=tenant_id, requisition_id=body.requisition_id, session=tx,
            )
        except HeadcountRequisitionNotFound as error:
            raise HTTPException(
                status_code=409, detail="HIRING_APPROVED_REQUISITION_REQUIRED",
            ) from error
        if requisition.status is not RequisitionStatus.APPROVED:
            raise HTTPException(status_code=409, detail="HIRING_APPROVED_REQUISITION_REQUIRED")

        _verify_profile(
            custody, tenant_id=tenant_id, requisition_id=body.requisition_id,
            profile_reference=body.candidate_profile_reference, session=tx,
        )
        prior = db[EVENT_COLLECTION].find_one(
            {"tenant_id": tenant_id, "idempotency_key": idempotency_key},
            session=tx,
        )
        if prior is not None:
            snapshot = prior.get("snapshot")
            if not isinstance(snapshot, dict) or (
                prior.get("aggregate_type") != "CANDIDATE"
                or prior.get("action") != "CANDIDATE_CREATED"
                or prior.get("actor_principal_id") != actor_id
                or snapshot.get("requisition_id") != body.requisition_id
                or snapshot.get("candidate_profile_reference") != body.candidate_profile_reference
                or snapshot.get("source") != body.source
                or snapshot.get("tenant_id") != tenant_id
            ):
                raise HTTPException(status_code=409, detail="HIRING_DIVERGENT_CREATE_REPLAY")
            return CandidateApplication.from_dict(snapshot)

        value = CandidateApplication(
            tenant_id=tenant_id,
            candidate_id=f"CND-{uuid4().hex.upper()}",
            requisition_id=body.requisition_id,
            candidate_profile_reference=body.candidate_profile_reference,
            source=body.source,
            created_by_principal_id=actor_id,
            created_at=datetime.now(timezone.utc),
        )
        return registry.create_candidate(
            value, actor_principal_id=actor_id,
            occurred_at=value.created_at, session=tx,
            idempotency_key=idempotency_key,
        )

    return _transaction(command).to_dict()


@router.get("/candidates")
async def list_candidates(
    limit: int = Query(default=50, ge=1, le=MAX_PAGE_LIMIT),
    offset: int = Query(default=0, ge=0, le=MAX_PAGE_OFFSET),
    candidate_id: str | None = Query(default=None, min_length=1, max_length=180),
    requisition_id: str | None = Query(default=None, min_length=1, max_length=180),
    stage: CandidateStage | None = Query(default=None),
    context: TenantAuthorizationContext = Depends(_CANDIDATE_READ),
):
    """Read authorized exact-tenant candidate facets without applicant PII.

    Identity, requisition and stage filter values never control tenant scope.
    No broad text, regex or decrypted profile search is authorized here.
    """
    items, total = _transaction(lambda registry, tx: registry.list_candidates(
        tenant_id=context.tenant_id, limit=limit, offset=offset, session=tx,
        candidate_id=candidate_id, requisition_id=requisition_id,
        stage=stage.value if stage is not None else None,
    ), read_only=True)
    return {
        "items": [item.to_dict() for item in items],
        "total": total,
        "limit": limit,
        "offset": offset,
        "hasMore": offset + len(items) < total,
    }


@router.get("/candidates/{candidate_id}")
async def read_candidate(candidate_id: str, context: TenantAuthorizationContext = Depends(_CANDIDATE_READ)):
    """Read one candidate only within the authenticated tenant."""
    return _transaction(lambda registry, tx: registry.get_candidate(
        tenant_id=context.tenant_id, candidate_id=candidate_id, session=tx,
    ), read_only=True).to_dict()


@router.get("/candidates/{candidate_id}/screening-identity")
async def read_screening_identity(
    candidate_id: str,
    response: Response,
    context: TenantAuthorizationContext = Depends(_CANDIDATE_PROFILE_READ),
) -> dict[str, str]:
    """Exact-candidate protected-name read for an authorized screening reviewer.

    No contact data, broad profile search, applicant snapshots or identity
    verification claim. All information is sourced from authenticated EOS
    candidate and independently encrypted applicant profile custody.
    """
    response.headers["Cache-Control"] = "no-store, private"
    response.headers["Pragma"] = "no-cache"
    database = get_database()
    if database is None:
        raise HTTPException(status_code=503, detail="HIRING_DATABASE_UNAVAILABLE")
    custody = _profile_registry(database, initialize_indexes=False)

    def read(registry: HiringLifecycleRegistry, tx: Any) -> dict[str, str]:
        candidate = registry.get_candidate(
            tenant_id=context.tenant_id, candidate_id=candidate_id, session=tx,
        )
        if candidate.stage is not CandidateStage.SCREENING:
            raise HTTPException(status_code=409, detail="HR_SCREENING_STAGE_REQUIRED")
        fields = custody.read_profile(
            tenant_id=context.tenant_id,
            profile_reference=candidate.candidate_profile_reference, session=tx,
            expected_requisition_id=candidate.requisition_id,
        )
        given = fields.get("legal_given_name", "")
        family = fields.get("legal_family_name", "")
        if not all(isinstance(value, str) and value.strip() for value in (given, family)):
            raise HTTPException(status_code=503, detail="APPLICANT_PROTECTED_NAME_UNAVAILABLE")
        principal = context.identity
        from tools.eos.saas.auth.auth_registry import AuthRegistry
        try:
            reviewer = AuthRegistry().read_tenant_principal_display_name(
                context.tenant_id, principal.identity_id, session=tx,
            )
        except Exception as error:
            raise HTTPException(
                status_code=503, detail="REVIEWER_NAMED_IDENTITY_UNAVAILABLE",
            ) from error
        if not isinstance(reviewer, str) or not reviewer.strip():
            raise HTTPException(status_code=503, detail="REVIEWER_NAMED_IDENTITY_UNAVAILABLE")
        return {
            "candidate_id": candidate.candidate_id,
            "requisition_id": candidate.requisition_id,
            "candidate_given_name": given.strip(),
            "candidate_family_name": family.strip(),
            "candidate_name_source": "EOS_PROTECTED_APPLICANT_PROFILE",
            "reviewer_display_name": reviewer.strip(),
            "reviewer_name_source": "EOS_DURABLE_PRINCIPAL_PROFILE",
            "reviewer_capacity": context.decision.business_role or "CAPACITY_NOT_AVAILABLE",
            "reviewer_principal_id": principal.identity_id,
            "tenant_id": context.tenant_id,
        }

    try:
        return _transaction(read, read_only=True)
    except ApplicantProfileNotFound as error:
        raise HTTPException(status_code=404, detail="APPLICANT_PROFILE_NOT_FOUND") from error
    except ApplicantProfileError as error:
        raise HTTPException(status_code=503, detail=error.code) from error


def _practice_recovery_scope(context: TenantAuthorizationContext, candidate_id: str, role: str) -> tuple[Any, str]:
    """Admit only one explicitly selected restored synthetic company/candidate."""
    from urllib.parse import urlsplit
    from tools.eos.engineering.isolated_applicant_kms import isolated_applicant_crypto_admitted

    tenant = context.tenant_id
    digest = os.getenv("WILSY_HR_PRACTICE_RECOVERY_CHECKPOINT_SHA3_256", "")
    database = get_database()
    uri = urlsplit(os.getenv("MONGODB_URI", ""))
    if (
        os.getenv("WILSY_HR_PRACTICE_IDENTITY_RECOVERY_ENABLED") != "1"
        or not isolated_applicant_crypto_admitted()
        or not re.fullmatch(r"browser-tenant-[a-f0-9]{32}", tenant)
        or tenant != os.getenv("WILSY_HR_PRACTICE_RECOVERY_TENANT")
        or not re.fullmatch(r"CND-[A-F0-9]{32}", candidate_id)
        or candidate_id != os.getenv("WILSY_HR_PRACTICE_RECOVERY_CANDIDATE")
        or not re.fullmatch(r"[a-f0-9]{64}", digest)
        or context.decision.business_role != role
        or database is None or database.name != uri.path[1:]
        or any(os.getenv(key) for key in (
            "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN",
            "AWS_PROFILE", "AWS_DEFAULT_PROFILE", "AWS_WEB_IDENTITY_TOKEN_FILE",
            "AWS_ROLE_ARN", "AWS_CONTAINER_CREDENTIALS_RELATIVE_URI",
            "AWS_CONTAINER_CREDENTIALS_FULL_URI",
        ))
    ):
        raise HTTPException(status_code=403, detail="PRACTICE_IDENTITY_RECOVERY_SCOPE_DENIED")
    return database, digest


def _practice_recovery_candidate(registry: HiringLifecycleRegistry, tx: Any, database: Any,
                                 tenant: str, candidate_id: str, revision: int) -> CandidateApplication:
    """Require the exact unchanged Applied candidate and approved headcount."""
    current = registry.get_candidate(tenant_id=tenant, candidate_id=candidate_id, session=tx)
    if current.stage is not CandidateStage.APPLIED or current.revision != revision:
        raise HTTPException(status_code=409, detail="PRACTICE_RECOVERY_APPLIED_REVISION_REQUIRED")
    headcount = HeadcountRequisitionRegistry(database[HEADCOUNT_COLLECTION], database[HEADCOUNT_EVENT_COLLECTION])
    try:
        requisition = headcount.get(tenant_id=tenant, requisition_id=current.requisition_id, session=tx)
    except HeadcountRequisitionNotFound as error:
        raise HTTPException(status_code=409, detail="HIRING_APPROVED_REQUISITION_REQUIRED") from error
    if requisition.status is not RequisitionStatus.APPROVED:
        raise HTTPException(status_code=409, detail="HIRING_APPROVED_REQUISITION_REQUIRED")
    return current


def _practice_unreadable_original(database: Any, custody: ProtectedApplicantProfileRegistry,
                                  current: CandidateApplication, tx: Any) -> str:
    """Return only the original ciphertext digest after a specific AEAD failure.

    Configuration/network errors, missing records, malformed data, and a
    successfully decryptable original cannot authorize a fresh submission.
    Authentication failure does not establish why the original is unreadable.
    """
    query = {"tenant_id": current.tenant_id, "profile_reference": current.candidate_profile_reference,
             "requisition_id": current.requisition_id}
    row = database[PROFILE_COLLECTION].find_one(query, session=tx)
    event = database[PROFILE_EVENT_COLLECTION].find_one({**query, "action": "APPLICANT_PROFILE_CREATED"}, session=tx)
    blob = row.get("ciphertext") if row else None
    if (not row or not event or row.get("schema") != "wilsy.hr.applicant_profile.v1"
            or row.get("kms_key_id") != "WILSY-ISOLATED-HR-APPLICANT"
            or event.get("actor_principal_id") != row.get("created_by_principal_id")
            or not isinstance(blob, bytes) or not blob.startswith(b"WILSY-HR-ISOLATED-V1:")
            or len(blob) <= len(b"WILSY-HR-ISOLATED-V1:") + 28):
        raise HTTPException(status_code=409, detail="PRACTICE_RECOVERY_ORIGINAL_CUSTODY_UNVERIFIED")
    try:
        custody.read_profile(tenant_id=current.tenant_id, profile_reference=current.candidate_profile_reference,
                             expected_requisition_id=current.requisition_id, session=tx)
    except ApplicantProfileError as error:
        cause = error.__cause__
        if (error.code != "APPLICANT_PROFILE_DECRYPTION_UNAVAILABLE"
                or not isinstance(cause, ClientError)
                or cause.response.get("Error", {}).get("Code") != "InvalidCiphertextException"):
            raise HTTPException(status_code=503, detail="PRACTICE_RECOVERY_ORIGINAL_READ_UNAVAILABLE") from error
        return hashlib.sha3_512(blob).hexdigest()
    raise HTTPException(status_code=409, detail="PRACTICE_RECOVERY_ORIGINAL_DECRYPTABLE")


@router.post("/candidates/{candidate_id}/practice-identity-recovery/proposals", status_code=201)
async def propose_practice_identity_recovery(
    candidate_id: str, body: PracticeIdentityRecoveryProposal,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_CANDIDATE_CREATE),
):
    """Reserve a separately encrypted fresh submission without altering the candidate."""
    database, digest = _practice_recovery_scope(context, candidate_id, "tenant_hr_manager")
    tenant, actor = context.tenant_id, context.identity.identity_id
    custody = _profile_registry(database)
    fields = body.model_dump(exclude_none=True, exclude={"expected_revision", "acknowledge_original_identity_unverified"})
    profile_key = "practice-recovery:" + hashlib.sha3_512(idempotency_key.encode()).hexdigest()
    command_hash = _command_fingerprint(tenant_id=tenant, actor_id=actor, aggregate_id=candidate_id,
        action="PRACTICE_IDENTITY_RECOVERY_PROPOSED", payload={"expected_revision": body.expected_revision, "checkpoint": digest})

    def command(registry: HiringLifecycleRegistry, tx: Any):
        prior = database[PROFILE_EVENT_COLLECTION].find_one({"tenant_id": tenant, "idempotency_key": profile_key}, session=tx)
        if prior:
            row = database[PROFILE_COLLECTION].find_one({"tenant_id": tenant, "profile_reference": prior.get("profile_reference")}, session=tx)
            proposal = row.get("practice_recovery") if row else None
            if (not isinstance(proposal, dict) or proposal.get("proposal_command_fingerprint") != command_hash
                    or proposal.get("submitted_by") != actor or proposal.get("candidate_id") != candidate_id):
                raise HTTPException(status_code=409, detail="PRACTICE_RECOVERY_DIVERGENT_REPLAY")
            ref = custody.create_profile(tenant_id=tenant, requisition_id=row["requisition_id"],
                actor_principal_id=actor, idempotency_key=profile_key, fields=fields, session=tx)
            return {"proposal_reference": ref, "status": proposal["status"], "candidate_id": candidate_id,
                    "identity_continuity_verified": False}
        current = _practice_recovery_candidate(registry, tx, database, tenant, candidate_id, body.expected_revision)
        original_digest = _practice_unreadable_original(database, custody, current, tx)
        ref = custody.create_profile(tenant_id=tenant, requisition_id=current.requisition_id,
            actor_principal_id=actor, idempotency_key=profile_key, fields=fields, session=tx)
        marker = {"status": "PENDING", "candidate_id": candidate_id, "candidate_revision": current.revision,
            "original_profile_reference": current.candidate_profile_reference,
            "original_ciphertext_sha3_512": original_digest, "checkpoint_sha3_256": digest,
            "submitted_by": actor, "submitted_at": datetime.now(timezone.utc).isoformat(),
            "proposal_command_fingerprint": command_hash, "identity_continuity_verified": False}
        changed = database[PROFILE_COLLECTION].update_one(
            {"tenant_id": tenant, "profile_reference": ref, "practice_recovery": {"$exists": False}},
            {"$set": {"practice_recovery": marker}}, session=tx)
        if changed.matched_count != 1:
            raise HTTPException(status_code=409, detail="PRACTICE_RECOVERY_PROPOSAL_CONFLICT")
        return {"proposal_reference": ref, "status": "PENDING", "candidate_id": candidate_id,
                "identity_continuity_verified": False}

    try:
        return _transaction(command)
    except ApplicantProfileConflict as error:
        raise HTTPException(status_code=409, detail=error.code) from error
    except ApplicantProfileError as error:
        raise HTTPException(status_code=503, detail=error.code) from error


@router.get("/candidates/{candidate_id}/practice-identity-recovery/proposals")
async def read_practice_identity_recovery_proposals(candidate_id: str, response: Response,
        context: TenantAuthorizationContext = Depends(_PRACTICE_RECOVERY_DECIDE)):
    """Read only current synthetic submissions for the independent reviewer."""
    database, digest = _practice_recovery_scope(context, candidate_id, "tenant_hr_director")
    tenant = context.tenant_id
    response.headers["Cache-Control"] = "no-store, private"
    custody = _profile_registry(database, initialize_indexes=False)

    def read(registry: HiringLifecycleRegistry, tx: Any):
        current = registry.get_candidate(tenant_id=tenant, candidate_id=candidate_id, session=tx)
        rows = list(database[PROFILE_COLLECTION].find({"tenant_id": tenant, "requisition_id": current.requisition_id,
            "practice_recovery.candidate_id": candidate_id, "practice_recovery.candidate_revision": current.revision,
            "practice_recovery.checkpoint_sha3_256": digest, "practice_recovery.status": "PENDING"}, session=tx).limit(11))
        if len(rows) > 10:
            raise HTTPException(status_code=409, detail="PRACTICE_RECOVERY_PROPOSAL_LIMIT")
        items = []
        for row in rows:
            marker = row["practice_recovery"]
            if marker["submitted_by"] == context.identity.identity_id:
                continue
            fields = custody.read_profile(tenant_id=tenant, profile_reference=row["profile_reference"],
                expected_requisition_id=current.requisition_id, session=tx)
            items.append({"proposal_reference": row["profile_reference"], "expected_revision": current.revision,
                "legal_given_name": fields["legal_given_name"], "legal_family_name": fields["legal_family_name"],
                "submitted_by": marker["submitted_by"], "identity_continuity_verified": False})
        return {"candidate_id": candidate_id, "items": items}
    return _transaction(read, read_only=True)


@router.post("/candidates/{candidate_id}/practice-identity-recovery/decision")
async def approve_practice_identity_recovery(candidate_id: str, body: PracticeIdentityRecoveryDecision,
        idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
        context: TenantAuthorizationContext = Depends(_PRACTICE_RECOVERY_DECIDE)):
    """Approve a distinct maker's submission and append one same-stage revision.

    The original ciphertext and its creation event remain immutable. The new
    reference is reserved to this candidate, not proof of identity continuity.
    Neither Screening nor employment/admission is advanced by this command.
    """
    database, digest = _practice_recovery_scope(context, candidate_id, "tenant_hr_director")
    tenant, actor = context.tenant_id, context.identity.identity_id
    custody = _profile_registry(database)
    action = "CANDIDATE_PRACTICE_IDENTITY_REENROLLED"
    command_hash = _command_fingerprint(tenant_id=tenant, actor_id=actor, aggregate_id=candidate_id,
        action=action, payload={**body.model_dump(mode="json"), "checkpoint": digest})

    def command(registry: HiringLifecycleRegistry, tx: Any):
        replay = registry.get_transition_replay(tenant_id=tenant, aggregate_type="CANDIDATE", aggregate_id=candidate_id,
            action=action, idempotency_key=idempotency_key, command_fingerprint=command_hash, session=tx)
        if replay is not None:
            return replay
        current = _practice_recovery_candidate(registry, tx, database, tenant, candidate_id, body.expected_revision)
        ref = body.proposal_reference
        row = database[PROFILE_COLLECTION].find_one({"tenant_id": tenant, "profile_reference": ref,
            "requisition_id": current.requisition_id}, session=tx)
        marker = row.get("practice_recovery") if row else None
        event = database[PROFILE_EVENT_COLLECTION].find_one({"tenant_id": tenant, "profile_reference": ref,
            "requisition_id": current.requisition_id, "action": "APPLICANT_PROFILE_CREATED"}, session=tx)
        if (not isinstance(marker, dict) or not event or ref == current.candidate_profile_reference
                or marker.get("status") != "PENDING" or marker.get("candidate_id") != candidate_id
                or marker.get("candidate_revision") != current.revision
                or marker.get("checkpoint_sha3_256") != digest
                or marker.get("original_profile_reference") != current.candidate_profile_reference
                or not marker.get("submitted_by") or marker["submitted_by"] == actor
                or marker["submitted_by"] != event.get("actor_principal_id")
                or marker["submitted_by"] != row.get("created_by_principal_id")
                or marker.get("identity_continuity_verified") is not False):
            raise HTTPException(status_code=409, detail="PRACTICE_RECOVERY_PROPOSAL_NOT_CURRENT")
        original_digest = _practice_unreadable_original(database, custody, current, tx)
        if not hmac.compare_digest(original_digest, str(marker.get("original_ciphertext_sha3_512", ""))):
            raise HTTPException(status_code=409, detail="PRACTICE_RECOVERY_ORIGINAL_CHANGED")
        if database[CANDIDATE_COLLECTION].find_one({"tenant_id": tenant, "candidate_profile_reference": ref}, session=tx):
            raise HTTPException(status_code=409, detail="PRACTICE_RECOVERY_PROFILE_ALREADY_BOUND")
        now = datetime.now(timezone.utc)
        approved = {**marker, "status": "APPROVED", "approved_by": actor, "approved_at": now.isoformat(),
                    "decision_command_fingerprint": command_hash}
        changed = database[PROFILE_COLLECTION].update_one({"tenant_id": tenant, "profile_reference": ref,
            "practice_recovery": marker}, {"$set": {"practice_recovery": approved}}, session=tx)
        if changed.matched_count != 1:
            raise HTTPException(status_code=409, detail="PRACTICE_RECOVERY_PROPOSAL_CONFLICT")
        custody.verify_reference(tenant_id=tenant, requisition_id=current.requisition_id, profile_reference=ref,
            recovery_candidate_id=candidate_id, session=tx)
        history = CandidateStageEvidence(actor_principal_id=actor, target_stage=CandidateStage.APPLIED,
            reason="Synthetic applicant identity re-enrollment approved; original identity continuity unverified",
            evidence_reference=ref, evidence_fingerprint=command_hash, occurred_at=now)
        updated = replace(current, candidate_profile_reference=ref, history=(*current.history, history),
            revision=current.revision+1, fingerprint="")
        return registry.transition_candidate(current=current, updated=updated, actor_principal_id=actor,
            action=action, occurred_at=now, expected_revision=body.expected_revision, session=tx,
            idempotency_key=idempotency_key, command_fingerprint=command_hash)
    updated = _transaction(command)
    return {"candidate": updated.to_dict(), "identity_continuity_verified": False}


@router.get("/candidates/{candidate_id}/activity")
async def list_candidate_activity(
    candidate_id: str,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0, le=MAX_PAGE_OFFSET),
    context: TenantAuthorizationContext = Depends(_CANDIDATE_READ),
) -> dict[str, object]:
    """Read an exact authorized candidate's immutable event metadata.

    Ledger snapshots, applicant profiles and communications stay concealed.
    """
    rows, total = _transaction(lambda registry, tx: registry.list_candidate_activity(
        tenant_id=context.tenant_id, candidate_id=candidate_id,
        limit=limit, offset=offset, session=tx,
    ), read_only=True)
    return {
        "tenant_id": context.tenant_id, "candidate_id": candidate_id,
        "items": rows, "total": total, "limit": limit,
        "offset": offset, "hasMore": offset + len(rows) < total,
    }


def _interview_registry(database: Any) -> InterviewScorecardRegistry:
    """Verify tenant-first scorecard indexes before caller-owned transactions."""
    settings = {
        "write_concern": WriteConcern(w="majority", j=True),
        "read_concern": ReadConcern("majority"),
    }
    scorecards = database.get_collection(INTERVIEW_SCORECARD_COLLECTION, **settings)
    events = database.get_collection(INTERVIEW_SCORECARD_EVENT_COLLECTION, **settings)
    try:
        InterviewScorecardRegistry.ensure_indexes(scorecards, events)
        return InterviewScorecardRegistry(scorecards, events)
    except InterviewScorecardError as error:
        raise HTTPException(status_code=503, detail=error.code) from error


@router.post("/candidates/{candidate_id}/interview-scorecards", status_code=201)
async def record_interview_scorecard(
    candidate_id: str,
    body: InterviewScorecardCreate,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_CANDIDATE_TRANSITION),
):
    """Retire legacy candidate-revision scoring writes; preserve historical reads.

    Source verified round scorecards require current assigned interview, frozen
    independently approved job-specific plan and KMS evidence under the v2
    interview scoring route. Returning 410 before opening any source prevents
    direct API callers from evading that independently governed assessment.
    """
    raise HTTPException(
        status_code=410,
        detail="INTERVIEW_APPROVED_ROUND_SCORECARD_REQUIRED",
    )


@router.get("/candidates/{candidate_id}/interview-scorecards")
async def list_interview_scorecards(
    candidate_id: str,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0, le=1_000_000),
    context: TenantAuthorizationContext = Depends(_CANDIDATE_READ),
):
    """Read bounded source-authored assessments without applicant PII."""
    database = get_database()
    if database is None:
        raise HTTPException(status_code=503, detail="HIRING_DATABASE_UNAVAILABLE")
    scorecards = _interview_registry(database)

    def read(registry: HiringLifecycleRegistry, tx: Any) -> dict[str, object]:
        registry.get_candidate(
            tenant_id=context.tenant_id, candidate_id=candidate_id, session=tx,
        )
        try:
            records, total = scorecards.list_candidate(
                tenant_id=context.tenant_id, candidate_id=candidate_id,
                limit=limit, offset=offset, session=tx,
            )
        except InterviewScorecardError as error:
            raise HTTPException(status_code=503, detail=error.code) from error
        return {
            "tenant_id": context.tenant_id, "candidate_id": candidate_id,
            "items": records, "total": total, "limit": limit,
            "offset": offset, "hasMore": offset + len(records) < total,
        }

    return _transaction(read)


@router.get("/candidates/{candidate_id}/interview-scorecards/{scorecard_id}")
async def read_interview_scorecard(
    candidate_id: str, scorecard_id: str,
    context: TenantAuthorizationContext = Depends(_CANDIDATE_READ),
):
    """Resolve one exact source scorecard for authenticated immutable readback."""
    database = get_database()
    if database is None:
        raise HTTPException(status_code=503, detail="HIRING_DATABASE_UNAVAILABLE")
    scorecards = _interview_registry(database)

    def read(registry: HiringLifecycleRegistry, tx: Any) -> dict[str, object]:
        registry.get_candidate(
            tenant_id=context.tenant_id, candidate_id=candidate_id, session=tx,
        )
        try:
            return scorecards.get(
                tenant_id=context.tenant_id, candidate_id=candidate_id,
                scorecard_id=scorecard_id, session=tx,
            )
        except InterviewScorecardNotFound as error:
            raise HTTPException(status_code=404, detail=error.code) from error
        except InterviewScorecardError as error:
            raise HTTPException(status_code=503, detail=error.code) from error

    return _transaction(read)


def _verify_completed_interview_rounds(
    *, database: Any, collection_options: dict[str, object], tenant_id: str,
    candidate_id: str, candidate_revision: int, requisition_id: str, tx: Any,
) -> None:
    """Admit reference checks only after all current source interview rounds are terminal.

    At least one real completed interview is required. Cancelled and no-show
    rounds are permitted as exceptions; open rounds, duplicates, foreign
    candidates and excessive unbounded history deny progression.
    """
    # Multiple source-backed rounds may belong to one candidate revision.
    # A bounded, complete scan prevents hidden/paged unfinished rounds
    # from being bypassed during progression to reference checks.
    rounds = list(database.get_collection(
        INTERVIEW_SESSIONS, **collection_options,
    ).find({
        "tenant_id": tenant_id,
        "candidate_id": candidate_id,
        "candidate_revision": candidate_revision,
        "requisition_id": requisition_id,
    }, session=tx).limit(101))
    if not rounds or len(rounds) > 100:
        raise HTTPException(status_code=409, detail="INTERVIEW_COMPLETED_SOURCE_REQUIRED")
    if not any(row.get("status") == "COMPLETED" for row in rounds):
        raise HTTPException(status_code=409, detail="INTERVIEW_COMPLETED_SOURCE_REQUIRED")
    if any(row.get("status") not in {"COMPLETED", "CANCELLED", "NO_SHOW"}
           for row in rounds):
        raise HTTPException(status_code=409, detail="INTERVIEW_ROUND_STILL_OPEN")
    session_registry = InterviewSessionRegistry(
        database.get_collection(INTERVIEW_SESSIONS, **collection_options),
        database.get_collection(INTERVIEW_SESSION_EVENTS, **collection_options),
    )
    distinct_ids = set()
    try:
        for row in rounds:
            interview_id = row["interview_id"]
            if interview_id in distinct_ids:
                raise HTTPException(status_code=409, detail="INTERVIEW_ROUND_DUPLICATE")
            distinct_ids.add(interview_id)
            interview = session_registry.get(
                tenant_id=tenant_id,
                interview_id=interview_id, session=tx,
            )
            if (interview["status"] != row["status"]
                or interview["candidate_id"] != candidate_id
                or interview["requisition_id"] != requisition_id
                or interview["candidate_revision"] != candidate_revision):
                raise HTTPException(status_code=409, detail="INTERVIEW_COMPLETED_SOURCE_INVALID")
    except (InterviewSessionError, KeyError) as error:
        raise HTTPException(status_code=409, detail="INTERVIEW_COMPLETED_SOURCE_INVALID") from error


def _verified_completed_interview_evidence(
    *, database: Any, collection_options: dict[str, object], tenant_id: str,
    candidate_id: str, candidate_revision: int, requisition_id: str, tx: Any,
) -> tuple[str, str]:
    """Build the transition evidence directly from immutable EOS interview sources.

    This replaces a duplicate HR Manager upload. Every completed round must
    have one recommendation and one event-verified scorecard for every booked
    panel member, all tied to the exact candidate and interview revisions.
    """
    _verify_completed_interview_rounds(
        database=database, collection_options=collection_options,
        tenant_id=tenant_id, candidate_id=candidate_id,
        candidate_revision=candidate_revision, requisition_id=requisition_id, tx=tx,
    )
    sessions = InterviewSessionRegistry(
        database.get_collection(INTERVIEW_SESSIONS, **collection_options),
        database.get_collection(INTERVIEW_SESSION_EVENTS, **collection_options),
    )
    outcomes = InterviewOutcomeRegistry(
        database.get_collection(INTERVIEW_REVIEWS, **collection_options),
        database.get_collection(INTERVIEW_SELECTIONS, **collection_options),
        database.get_collection(INTERVIEW_OUTCOME_EVENTS, **collection_options),
    )
    scorecards = InterviewRoundScorecardRegistry(
        database.get_collection(INTERVIEW_ROUND_SCORECARDS, **collection_options),
        database.get_collection(INTERVIEW_ROUND_SCORECARD_EVENTS, **collection_options),
    )
    page = scorecards.list_candidate(
        tenant_id=tenant_id, candidate_id=candidate_id,
        limit=100, offset=0, session=tx,
    )
    if page.get("hasMore") or page.get("total") != len(page.get("items", [])):
        raise HTTPException(status_code=409, detail="INTERVIEW_SCORECARD_SOURCE_INCOMPLETE")
    round_rows = list(database.get_collection(
        INTERVIEW_SESSIONS, **collection_options,
    ).find({
        "tenant_id": tenant_id, "candidate_id": candidate_id,
        "candidate_revision": candidate_revision, "requisition_id": requisition_id,
        "status": "COMPLETED",
    }, session=tx).limit(101))
    proofs = []
    for raw in round_rows:
        interview_id = raw.get("interview_id")
        try:
            interview = sessions.get(tenant_id=tenant_id, interview_id=interview_id, session=tx)
            recommendations = outcomes.panel(
                tenant_id=tenant_id, interview_id=interview_id, session=tx,
            )
        except (InterviewSessionError, InterviewOutcomeError) as error:
            raise HTTPException(status_code=409, detail="INTERVIEW_PANEL_EVIDENCE_INVALID") from error
        booking = interview.get("booking")
        panel = booking.get("panel_principal_ids") if isinstance(booking, dict) else None
        if (
            not isinstance(panel, list) or not panel
            or any(not isinstance(value, str) or not value for value in panel)
            or len(panel) != len(set(panel))
        ):
            raise HTTPException(status_code=409, detail="INTERVIEW_PANEL_MEMBERSHIP_INVALID")
        by_reviewer = {row.get("reviewer_principal_id"): row for row in recommendations}
        if len(by_reviewer) != len(recommendations) or set(by_reviewer) != set(panel):
            raise HTTPException(status_code=409, detail="INTERVIEW_PANEL_RECOMMENDATIONS_INCOMPLETE")
        reviewer_proofs = []
        for reviewer in sorted(panel):
            recommendation = by_reviewer[reviewer]
            matches = [
                card for card in page["items"]
                if card.get("tenant_id") == tenant_id
                and card.get("candidate_id") == candidate_id
                and card.get("candidate_revision") == candidate_revision
                and card.get("interview_id") == interview_id
                and card.get("reviewer_principal_id") == reviewer
                and card.get("scorecard_id") == recommendation.get("scorecard_id")
                and card.get("fingerprint") == recommendation.get("scorecard_fingerprint")
                and card.get("interview_revision") == recommendation.get("interview_revision")
                and card.get("interview_revision") in {
                    interview.get("revision"), interview.get("revision") - 1,
                }
            ]
            if len(matches) != 1:
                raise HTTPException(status_code=409, detail="INTERVIEW_PANEL_SCORECARD_NOT_VERIFIED")
            card = matches[0]
            if (
                recommendation.get("tenant_id") != tenant_id
                or recommendation.get("interview_id") != interview_id
                or recommendation.get("reviewer_principal_id") != reviewer
                or recommendation.get("candidate_id") != candidate_id
                or recommendation.get("candidate_revision") != candidate_revision
                or recommendation.get("recommendation") not in {"ADVANCE", "HOLD", "DECLINE"}
                or not isinstance(recommendation.get("fingerprint"), str)
            ):
                raise HTTPException(status_code=409, detail="INTERVIEW_PANEL_RECOMMENDATION_INVALID")
            reviewer_proofs.append({
                "reviewer": reviewer, "scorecard_id": card["scorecard_id"],
                "scorecard_revision": card["interview_revision"],
                "scorecard_fingerprint": card["fingerprint"],
                "recommendation": recommendation["recommendation"],
                "recommendation_fingerprint": recommendation["fingerprint"],
            })
        proofs.append({
            "interview_id": interview_id, "interview_revision": interview["revision"],
            "panel": reviewer_proofs,
        })
    if not proofs:
        raise HTTPException(status_code=409, detail="INTERVIEW_COMPLETED_SOURCE_REQUIRED")
    source = {
        "tenant_id": tenant_id, "candidate_id": candidate_id,
        "candidate_revision": candidate_revision, "requisition_id": requisition_id,
        "rounds": sorted(proofs, key=lambda row: row["interview_id"]),
    }
    fingerprint = hashlib.sha3_512(json.dumps(
        source, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")).hexdigest()
    return f"interview-evidence://{candidate_id}/{candidate_revision}", fingerprint



@router.post("/candidates/{candidate_id}/transition")
async def transition_candidate(
    candidate_id: str, body: CandidateTransition,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_CANDIDATE_TRANSITION),
):
    """Advance a candidate only with matching immutable, tenant-scoped evidence custody.

    The evidence record is resolved by exact tenant, candidate, evidence ID and
    version inside the same snapshot transaction as candidate stage persistence.
    Missing, cross-candidate, wrong-kind or digest-mismatched evidence is exposed
    as one non-disclosing command conflict.
    """
    now = datetime.now(timezone.utc)
    database = get_database()
    if database is None:
        raise HTTPException(status_code=503, detail="HIRING_DATABASE_UNAVAILABLE")
    collection_options = {
        "write_concern": WriteConcern(w="majority", j=True),
        "read_concern": ReadConcern("majority"),
    }
    evidence_registry = CandidateEvidenceRegistry(
        database.get_collection(CANDIDATE_EVIDENCE_COLLECTION, **collection_options),
        database.get_collection(CANDIDATE_EVIDENCE_EVENT_COLLECTION, **collection_options),
    )
    evidence_id = evidence_version_id = None
    if body.evidence_reference:
        evidence_identity = body.evidence_reference.removeprefix("candidate-evidence://")
        evidence_id, separator, evidence_version_id = evidence_identity.partition("/")
        if not separator or not evidence_id or not evidence_version_id:
            raise HTTPException(status_code=422, detail="CANDIDATE_EVIDENCE_REFERENCE_INVALID")

    def command(registry, tx):
        command_hash = _command_fingerprint(tenant_id=context.tenant_id, actor_id=context.identity.identity_id, aggregate_id=candidate_id, action=f"CANDIDATE_{body.target_stage.value}", payload=body.model_dump(mode="json"))
        replay = registry.get_transition_replay(tenant_id=context.tenant_id, aggregate_type="CANDIDATE", aggregate_id=candidate_id, action=f"CANDIDATE_{body.target_stage.value}", idempotency_key=idempotency_key, command_fingerprint=command_hash, session=tx)
        if replay is not None:
            return replay
        current = registry.get_candidate(tenant_id=context.tenant_id, candidate_id=candidate_id, session=tx)
        if (body.target_stage is CandidateStage.SCREENING
                and os.getenv("WILSY_HR_PRACTICE_IDENTITY_RECOVERY_ENABLED") == "1"):
            _practice_recovery_scope(context, candidate_id, "tenant_hr_manager")
            try:
                _profile_registry(database, initialize_indexes=False).verify_reference(
                    tenant_id=context.tenant_id, requisition_id=current.requisition_id,
                    profile_reference=current.candidate_profile_reference,
                    recovery_candidate_id=candidate_id, session=tx)
            except ApplicantProfileError as error:
                raise HTTPException(status_code=409, detail="PRACTICE_RECOVERY_PROTECTED_IDENTITY_REQUIRED") from error
        evidence_reference = body.evidence_reference
        evidence_fingerprint = body.evidence_fingerprint
        if body.target_stage is CandidateStage.REFERENCE_CHECK:
            if current.stage is not CandidateStage.INTERVIEW:
                raise HTTPException(status_code=409, detail="INTERVIEW_STAGE_CURRENTNESS_REQUIRED")
            if evidence_reference is not None or evidence_fingerprint is not None:
                raise HTTPException(status_code=422, detail="INTERVIEW_EVIDENCE_IS_SOURCE_GENERATED")
            evidence_reference, evidence_fingerprint = _verified_completed_interview_evidence(
                database=database, collection_options=collection_options,
                tenant_id=context.tenant_id, candidate_id=candidate_id,
                candidate_revision=current.revision,
                requisition_id=current.requisition_id, tx=tx,
            )
        elif body.target_stage is CandidateStage.SELECTED:
            if evidence_reference is not None or evidence_fingerprint is not None:
                raise HTTPException(status_code=422, detail="INTERVIEW_SELECTION_EVIDENCE_IS_SOURCE_GENERATED")
            # Selection approval and the immutable panel basis are the source evidence
            # for this transition. No second document upload or profile-file substitute.
        else:
            if not evidence_id or not evidence_version_id or not evidence_fingerprint:
                raise HTTPException(status_code=409, detail="CANDIDATE_TRANSITION_VERIFIED_EVIDENCE_REQUIRED")
            try:
                source_evidence = evidence_registry.get(
                    tenant_id=context.tenant_id, candidate_id=candidate_id,
                    evidence_id=evidence_id, evidence_version_id=evidence_version_id,
                    session=tx,
                )
            except CandidateEvidenceRegistryNotFound as error:
                raise HTTPException(
                    status_code=409,
                    detail="CANDIDATE_TRANSITION_VERIFIED_EVIDENCE_REQUIRED",
                ) from error
            if (
                source_evidence.evidence_kind is not CandidateEvidenceKind.CANDIDATE_PROFILE
                or not hmac.compare_digest(
                    source_evidence.content_digest_sha3_512, evidence_fingerprint,
                )
            ):
                raise HTTPException(
                    status_code=409,
                    detail="CANDIDATE_TRANSITION_VERIFIED_EVIDENCE_REQUIRED",
                )
        if body.target_stage is CandidateStage.SELECTED:
            if current.stage is not CandidateStage.REFERENCE_CHECK:
                raise HTTPException(status_code=409, detail="INTERVIEW_SELECTION_CANDIDATE_STAGE_INVALID")
            approved = list(database.get_collection(
                INTERVIEW_SELECTIONS, **collection_options,
            ).find({
                "tenant_id": context.tenant_id,
                "candidate_id": candidate_id,
                "candidate_revision": current.revision,
                "decision": "APPROVE",
            }, session=tx).limit(2))
            if len(approved) != 1:
                raise HTTPException(status_code=409, detail="INTERVIEW_SELECTION_APPROVAL_REQUIRED")
            decision_row = approved[0]
            outcomes = InterviewOutcomeRegistry(
                database.get_collection(INTERVIEW_REVIEWS, **collection_options),
                database.get_collection(INTERVIEW_SELECTIONS, **collection_options),
                database.get_collection(INTERVIEW_OUTCOME_EVENTS, **collection_options),
            )
            try:
                decision = outcomes.get_selection(
                    tenant_id=context.tenant_id,
                    interview_id=decision_row["interview_id"], session=tx,
                )
                session_registry = InterviewSessionRegistry(
                    database.get_collection(INTERVIEW_SESSIONS, **collection_options),
                    database.get_collection(INTERVIEW_SESSION_EVENTS, **collection_options),
                )
                interview = session_registry.get(
                    tenant_id=context.tenant_id,
                    interview_id=decision["interview_id"], session=tx,
                )
            except (InterviewOutcomeError, InterviewSessionError, KeyError) as error:
                raise HTTPException(status_code=409, detail="INTERVIEW_SELECTION_SOURCE_INVALID") from error
            if (decision["decision"] != "APPROVE"
                or decision["candidate_id"] != candidate_id
                or decision["candidate_revision"] != current.revision
                or interview["candidate_id"] != candidate_id
                or interview["status"] != "COMPLETED"
                or interview["requisition_id"] != current.requisition_id):
                raise HTTPException(status_code=409, detail="INTERVIEW_SELECTION_APPROVAL_NOT_CURRENT")
            current_authority_basis = _selection_authority_basis(
                database=database, tenant_id=context.tenant_id,
                selector_principal_id=decision["selector_principal_id"], session=tx,
            )
            if (decision.get("authority_basis") != current_authority_basis
                or (current_authority_basis != "SOLE_HR_DIRECTOR"
                    and (decision["selector_principal_id"] == current.created_by_principal_id
                         or decision["selector_principal_id"] in interview["booking"]["panel_principal_ids"]))):
                raise HTTPException(status_code=409, detail="INTERVIEW_SELECTION_APPROVAL_AUTHORITY_STALE")
            current_panel = outcomes.panel(
                tenant_id=context.tenant_id, interview_id=decision["interview_id"], session=tx,
            )
            current_panel_basis = [
                [row["reviewer_principal_id"], row["fingerprint"]]
                for row in sorted(current_panel, key=lambda item: item["reviewer_principal_id"])
            ]
            if decision.get("panel_basis") != current_panel_basis:
                raise HTTPException(status_code=409, detail="INTERVIEW_SELECTION_PANEL_EVIDENCE_STALE")
            # Bind the stage-history evidence to the verified immutable decision
            # receipt. The decision fingerprint covers selector authority and panel basis.
            evidence_reference = f"interview-selection://{decision['interview_id']}"
            evidence_fingerprint = decision["fingerprint"]
        evidence = CandidateStageEvidence(
            actor_principal_id=context.identity.identity_id,
            target_stage=body.target_stage, reason=body.reason,
            evidence_reference=evidence_reference,
            evidence_fingerprint=evidence_fingerprint, occurred_at=now,
        )
        updated = current.advance(body.target_stage, evidence, expected_revision=body.expected_revision)
        return registry.transition_candidate(
            current=current, updated=updated, actor_principal_id=context.identity.identity_id,
            action=f"CANDIDATE_{body.target_stage.value}", occurred_at=now,
            expected_revision=body.expected_revision, session=tx,
            idempotency_key=idempotency_key,
            command_fingerprint=command_hash,
        )
    return _transaction(command).to_dict()


@router.post("/offers", status_code=201)
async def create_offer(
    body: OfferCreate,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_OFFER_CREATE),
):
    """Prepare a draft only from a current approved exact-tenant requisition.

    Headcount approval is not compensation or budget authorization. No draft
    created here constitutes a funded commitment, employment, or payroll.
    """
    now = datetime.now(timezone.utc)
    database = get_database()
    if database is None:
        raise HTTPException(status_code=503, detail="HIRING_DATABASE_UNAVAILABLE")
    headcount = HeadcountRequisitionRegistry(
        database[HEADCOUNT_COLLECTION], database[HEADCOUNT_EVENT_COLLECTION],
    )

    def command(registry, tx):
        candidate = registry.get_candidate(tenant_id=context.tenant_id, candidate_id=body.candidate_id, session=tx)
        if candidate.requisition_id != body.requisition_id or candidate.stage is not CandidateStage.SELECTED:
            raise HTTPException(status_code=409, detail="HIRING_CANDIDATE_NOT_SELECTED_FOR_OFFER")
        try:
            requisition = headcount.get(
                tenant_id=context.tenant_id, requisition_id=body.requisition_id, session=tx,
            )
        except HeadcountRequisitionNotFound as error:
            raise HTTPException(status_code=409, detail="OFFER_APPROVED_REQUISITION_REQUIRED") from error
        except HeadcountRequisitionRegistryError as error:
            raise HTTPException(status_code=503, detail=error.code) from error
        if requisition.status is not RequisitionStatus.APPROVED:
            raise HTTPException(status_code=409, detail="OFFER_APPROVED_REQUISITION_REQUIRED")
        if (
            requisition.position_title != body.position_title
            or requisition.employment_type != body.employment_type
            or requisition.work_location != body.work_location
        ):
            raise HTTPException(status_code=409, detail="OFFER_REQUISITION_TERMS_MISMATCH")
        value = EmploymentOffer(
            tenant_id=context.tenant_id, offer_id=body.offer_id,
            requisition_id=body.requisition_id, candidate_id=body.candidate_id,
            terms=OfferTerms(
                position_title=body.position_title, employment_type=body.employment_type,
                work_location=body.work_location, currency=body.currency,
                gross_compensation_minor=body.gross_compensation_minor,
                pay_frequency=body.pay_frequency, start_date=body.start_date,
                expires_at=body.expires_at,
            ),
            prepared_by_principal_id=context.identity.identity_id, created_at=now,
        )
        return registry.create_offer(
            value, actor_principal_id=context.identity.identity_id,
            occurred_at=now, session=tx, idempotency_key=idempotency_key,
        )
    return _transaction(command).to_dict()


@router.get("/offers")
async def list_offers(
    limit: int = Query(default=50, ge=1, le=MAX_PAGE_LIMIT),
    offset: int = Query(default=0, ge=0, le=MAX_PAGE_OFFSET),
    status: OfferStatus | None = Query(default=None),
    offer_id: str | None = Query(default=None, min_length=1, max_length=180),
    candidate_id: str | None = Query(default=None, min_length=1, max_length=180),
    requisition_id: str | None = Query(default=None, min_length=1, max_length=180),
    position_title: str | None = Query(default=None, min_length=1, max_length=240),
    work_location: str | None = Query(default=None, min_length=1, max_length=240),
    employment_type: str | None = Query(default=None, min_length=1, max_length=120),
    sort: Literal["newest", "oldest", "expiry_soon"] = Query(default="newest"),
    context: TenantAuthorizationContext = Depends(_OFFER_READ),
):
    """Read one bounded, offer-authorized page for the exact tenant."""
    database = get_database()
    if database is None:
        raise HTTPException(503, "HIRING_DATABASE_UNAVAILABLE")

    def query(registry, tx):
        items, total = registry.list_offers(
            tenant_id=context.tenant_id, limit=limit, offset=offset, session=tx,
            status=status.value if status is not None else None,
            offer_id=offer_id, candidate_id=candidate_id,
            requisition_id=requisition_id, position_title=position_title,
            work_location=work_location, employment_type=employment_type,
            sort=sort,
        )
        outbox = OfferDeliveryOutbox(
            database[OfferDeliveryOutbox.COLLECTION],
            database[OfferDeliveryOutbox.EVENT_COLLECTION],
        )
        data = []
        for offer in items:
            row = offer.to_dict()
            if offer.status in {OfferStatus.SENT, OfferStatus.ACCEPTED}:
                delivery = outbox.read(tenant_id=context.tenant_id, offer_id=offer.offer_id, session=tx)
                row["delivery_state"] = delivery["state"] if delivery else "DELIVERY_UNPROVEN_LEGACY"
                row["recipient_delivered"] = bool(delivery and delivery.get("recipient_delivered_at"))
                row["provider_accepted"] = bool(delivery and delivery.get("provider_accepted_at"))
            else:
                row["delivery_state"] = "NOT_QUEUED"
                row["recipient_delivered"] = False
                row["provider_accepted"] = False
            data.append(row)
        return data, total

    data, total = _transaction(query, read_only=True)
    page = {
        "items": data,
        "total": total,
        "limit": limit,
        "offset": offset,
        "hasMore": offset + len(data) < total,
    }
    # The unfiltered canonical response retains its certified V1 envelope;
    # explicit query metadata is added only for non-default server filters.
    if (status is not None or offer_id is not None or candidate_id is not None
        or requisition_id is not None or position_title is not None
        or work_location is not None or employment_type is not None or sort != "newest"):
        page["sort"] = sort
        page["filters"] = {"status": status.value if status is not None else None,
                           "offer_id": offer_id, "candidate_id": candidate_id,
                           "requisition_id": requisition_id,
                           "position_title": position_title,
                           "work_location": work_location,
                           "employment_type": employment_type}
    return page


@router.get("/offers/{offer_id}")
async def read_offer(offer_id: str, context: TenantAuthorizationContext = Depends(_OFFER_READ)):
    """Read one offer, including terms, only within the authenticated tenant."""
    database = get_database()
    if database is None:
        raise HTTPException(503, "HIRING_DATABASE_UNAVAILABLE")

    def query(registry, tx):
        offer = registry.get_offer(tenant_id=context.tenant_id, offer_id=offer_id, session=tx)
        delivery = OfferDeliveryOutbox(
            database[OfferDeliveryOutbox.COLLECTION],
            database[OfferDeliveryOutbox.EVENT_COLLECTION],
        ).read(tenant_id=context.tenant_id, offer_id=offer_id, session=tx)
        return {**offer.to_dict(),
                "delivery_state": delivery["state"] if delivery else (
                    "DELIVERY_UNPROVEN_LEGACY" if offer.status is OfferStatus.SENT else "NOT_QUEUED"),
                "provider_accepted": bool(delivery and delivery.get("provider_accepted_at")),
                "recipient_delivered": bool(delivery and delivery.get("recipient_delivered_at"))}

    return _transaction(query, read_only=True)


def _offer_work_graph(db: Any) -> OfferApprovalWorkGraph:
    """Bind source-owned checker routing with tenant-first verified indexes."""
    options = {
        "read_concern": ReadConcern("majority"),
        "write_concern": WriteConcern(w="majority", j=True),
    }
    current = db.get_collection(OFFER_WORK_COLLECTION, **options)
    events = db.get_collection(OFFER_WORK_EVENT_COLLECTION, **options)
    try:
        OfferApprovalWorkGraph.ensure_indexes(current, events)
        return OfferApprovalWorkGraph(current, events)
    except OfferApprovalGraphError as error:
        raise HTTPException(status_code=503, detail=error.code) from error


@router.get("/offers/pending-decisions")
async def list_pending_offer_decisions(
    limit: int = Query(default=50, ge=1, le=100),
    context: TenantAuthorizationContext = Depends(_OFFER_DECIDE),
):
    """Read policy-routed pending offer work, with live authoritative source checks."""
    db = get_database()
    if db is None:
        raise HTTPException(status_code=503, detail="HIRING_DATABASE_UNAVAILABLE")
    graph = _offer_work_graph(db)

    def query(registry: HiringLifecycleRegistry, tx: Any) -> dict[str, object]:
        try:
            items = graph.pending(
                tenant_id=context.tenant_id, checker_business_role=context.decision.business_role,
                limit=limit, session=tx,
            )
        except OfferApprovalGraphConflict as error:
            raise HTTPException(status_code=403, detail=error.code) from error
        except OfferApprovalGraphError as error:
            raise HTTPException(status_code=503, detail=error.code) from error
        for item in items:
            offer = registry.get_offer(
                tenant_id=context.tenant_id, offer_id=str(item["offer_id"]), session=tx,
            )
            if (
                offer.status is not OfferStatus.SUBMITTED
                or offer.revision != item["source_revision"]
                or offer.prepared_by_principal_id == context.identity.identity_id
            ):
                raise HTTPException(status_code=409, detail="OFFER_WORK_GRAPH_SOURCE_OR_MAKER_CONFLICT")
        return {"tenant_id": context.tenant_id, "items": items, "total": len(items)}

    return _transaction(query)


@router.post("/offers/{offer_id}/submit")
async def submit_offer(
    offer_id: str, expected_revision: int = Header(alias="Expected-Revision", ge=1),
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_OFFER_SUBMIT),
):
    """Submit one prepared offer for independent approval."""
    now = datetime.now(timezone.utc)
    db = get_database()
    if db is None:
        raise HTTPException(status_code=503, detail="HIRING_DATABASE_UNAVAILABLE")
    graph = _offer_work_graph(db)

    def command(registry, tx):
        command_hash = _command_fingerprint(tenant_id=context.tenant_id, actor_id=context.identity.identity_id, aggregate_id=offer_id, action="OFFER_SUBMITTED", payload={"expected_revision": expected_revision})
        replay = registry.get_transition_replay(tenant_id=context.tenant_id, aggregate_type="OFFER", aggregate_id=offer_id, action="OFFER_SUBMITTED", idempotency_key=idempotency_key, command_fingerprint=command_hash, session=tx)
        if replay is not None:
            return replay
        current = registry.get_offer(tenant_id=context.tenant_id, offer_id=offer_id, session=tx)
        updated = current.submit(actor_principal_id=context.identity.identity_id, submitted_at=now, expected_revision=expected_revision)
        persisted = registry.transition_offer(
            current=current, updated=updated, actor_principal_id=context.identity.identity_id,
            action="OFFER_SUBMITTED", occurred_at=now, expected_revision=expected_revision, session=tx,
            idempotency_key=idempotency_key,
            command_fingerprint=command_hash,
        )
        try:
            graph.submitted(
                tenant_id=context.tenant_id, offer_id=offer_id, source_revision=persisted.revision,
                maker_principal_id=context.identity.identity_id,
                occurred_at=persisted.submitted_at, session=tx,
            )
        except OfferApprovalGraphConflict as error:
            raise HTTPException(status_code=409, detail=error.code) from error
        except OfferApprovalGraphError as error:
            raise HTTPException(status_code=503, detail=error.code) from error
        return persisted
    return _transaction(command).to_dict()


@router.post("/offers/{offer_id}/decision")
async def decide_offer(
    offer_id: str, body: OfferDecisionRequest,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_OFFER_DECIDE),
):
    """Approve or reject an offer only with source-authorized policy-routed checker capacity."""
    now = datetime.now(timezone.utc)
    db = get_database()
    if db is None:
        raise HTTPException(status_code=503, detail="HIRING_DATABASE_UNAVAILABLE")
    graph = _offer_work_graph(db)
    finance = OfferFinanceCommitmentRegistry(db)
    try:
        finance.ensure_indexes()
    except OfferFundingError as error:
        raise HTTPException(status_code=503, detail=error.code) from error

    def command(registry, tx):
        action = "OFFER_APPROVED" if body.approved else "OFFER_REJECTED"
        command_hash = _command_fingerprint(tenant_id=context.tenant_id, actor_id=context.identity.identity_id, aggregate_id=offer_id, action=action, payload=body.model_dump(mode="json"))
        replay = registry.get_transition_replay(tenant_id=context.tenant_id, aggregate_type="OFFER", aggregate_id=offer_id, action=action, idempotency_key=idempotency_key, command_fingerprint=command_hash, session=tx)
        if replay is not None:
            return replay
        current = registry.get_offer(tenant_id=context.tenant_id, offer_id=offer_id, session=tx)
        if body.approved:
            try:
                finance.reserve(
                    tenant_id=context.tenant_id, offer=current,
                    checker_principal_id=context.identity.identity_id,
                    session=tx, occurred_at=now,
                )
            except OfferFundingConflict as error:
                raise HTTPException(status_code=409, detail=error.code) from error
            except OfferFundingError as error:
                raise HTTPException(status_code=503, detail=error.code) from error
        owner_compensating_review = (
            current.prepared_by_principal_id == context.identity.identity_id
            and context.tenant_id == WILSY_COMPANY_TENANT_ID
            and context.decision.business_role == "tenant_owner"
        )
        decision = OfferDecision(
            decision_id=_idempotent_id(context.tenant_id, f"{offer_id}:{body.expected_revision}", "HOD"),
            actor_principal_id=context.identity.identity_id, approved=body.approved,
            reason=body.reason, decided_at=now,
            reviewed_revision=body.expected_revision,
            approval_mode="OWNER_COMPENSATING_REVIEW" if owner_compensating_review else "INDEPENDENT_CHECKER",
        )
        updated = current.decide(decision, expected_revision=body.expected_revision)
        persisted = registry.transition_offer(
            current=current, updated=updated, actor_principal_id=context.identity.identity_id,
            action="OFFER_APPROVED" if body.approved else "OFFER_REJECTED",
            occurred_at=now, expected_revision=body.expected_revision, session=tx,
            idempotency_key=idempotency_key,
            command_fingerprint=command_hash,
        )
        try:
            graph.decided(
                tenant_id=context.tenant_id, offer_id=offer_id, source_revision=persisted.revision,
                maker_principal_id=current.prepared_by_principal_id,
                checker_principal_id=context.identity.identity_id,
                checker_business_role=context.decision.business_role,
                approved=body.approved, reason=body.reason,
                original_submitted_at=current.submitted_at, session=tx,
            )
        except OfferApprovalGraphConflict as error:
            raise HTTPException(status_code=409, detail=error.code) from error
        except OfferApprovalGraphError as error:
            raise HTTPException(status_code=503, detail=error.code) from error
        return persisted
    return _transaction(command).to_dict()


@router.post("/offers/{offer_id}/send")
async def send_offer(
    offer_id: str, expected_revision: int = Header(alias="Expected-Revision", ge=1),
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=16, max_length=160),
    context: TenantAuthorizationContext = Depends(_OFFER_SEND),
):
    """Authorize offer dispatch and atomically queue intent, NOT recipient delivery.

    The historical OFFER_SENT lifecycle means authorized handoff. No delivery
    claim is made until separately authenticated provider delivery events
    confirm the recipient. The outbox insert and canonical transition commit
    in the SAME caller-owned MongoDB transaction.
    """
    now = datetime.now(timezone.utc)
    db = get_database()
    if db is None:
        raise HTTPException(503, "HIRING_DATABASE_UNAVAILABLE")
    finance = OfferFinanceCommitmentRegistry(db)
    try:
        finance.ensure_indexes()
    except OfferFundingError as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    outbox = OfferDeliveryOutbox(
        db[OfferDeliveryOutbox.COLLECTION], db[OfferDeliveryOutbox.EVENT_COLLECTION],
    )
    try:
        OfferDeliveryOutbox.ensure_indexes(outbox.current, outbox.events)
    except Exception as error:
        raise HTTPException(503, "OFFER_DELIVERY_OUTBOX_INDEX_UNAVAILABLE") from error

    def command(registry, tx):
        command_hash = _command_fingerprint(tenant_id=context.tenant_id, actor_id=context.identity.identity_id, aggregate_id=offer_id, action="OFFER_SENT", payload={"expected_revision": expected_revision})
        replay = registry.get_transition_replay(tenant_id=context.tenant_id, aggregate_type="OFFER", aggregate_id=offer_id, action="OFFER_SENT", idempotency_key=idempotency_key, command_fingerprint=command_hash, session=tx)
        if replay is not None:
            receipt = outbox.read(tenant_id=context.tenant_id, offer_id=offer_id, session=tx)
            if receipt is None:
                raise HTTPException(409, "OFFER_DELIVERY_REPLAY_WITHOUT_INTENT")
            return replay, receipt
        current = registry.get_offer(tenant_id=context.tenant_id, offer_id=offer_id, session=tx)
        try:
            finance.require_active(
                tenant_id=context.tenant_id, offer=current, session=tx, occurred_at=now,
            )
        except OfferFundingConflict as error:
            raise HTTPException(status_code=409, detail=error.code) from error
        except OfferFundingError as error:
            raise HTTPException(status_code=503, detail=error.code) from error
        updated = current.send(actor_principal_id=context.identity.identity_id, sent_at=now, expected_revision=expected_revision)
        persisted = registry.transition_offer(
            current=current, updated=updated, actor_principal_id=context.identity.identity_id,
            action="OFFER_SENT", occurred_at=now, expected_revision=expected_revision, session=tx,
            idempotency_key=idempotency_key,
            command_fingerprint=command_hash,
        )
        queued = outbox.enqueue(
            tenant_id=context.tenant_id, offer_id=offer_id,
            candidate_id=persisted.candidate_id,
            source_revision=persisted.revision,
            source_fingerprint=persisted.fingerprint,
            actor_id=context.identity.identity_id,
            idempotency_key=idempotency_key,
            now=now, session=tx,
        )
        return persisted, queued

    persisted, receipt = _transaction(command)
    return {**persisted.to_dict(),
            "delivery_state": receipt["state"],
            "provider_accepted": receipt.get("provider_accepted_at") is not None,
            "recipient_delivered": receipt.get("recipient_delivered_at") is not None,
            "delivery_note": "OFFER_DISPATCH_QUEUED_NOT_DELIVERED"}


@router.get("/offers/{offer_id}/delivery-status")
async def read_offer_delivery_status(
    offer_id: str,
    context: TenantAuthorizationContext = Depends(_OFFER_READ),
) -> dict[str, Any]:
    """Read tenant-authorized offer dispatch status, never infer delivery.

    No recipient address, compensation, raw provider payload, or another
    tenant's offer identity is returned.
    """
    database = get_database()
    if database is None:
        raise HTTPException(503, "HIRING_DATABASE_UNAVAILABLE")

    def query(registry, tx):
        source = registry.get_offer(tenant_id=context.tenant_id, offer_id=offer_id, session=tx)
        outbox = OfferDeliveryOutbox(
            database[OfferDeliveryOutbox.COLLECTION],
            database[OfferDeliveryOutbox.EVENT_COLLECTION],
        )
        receipt = outbox.read(tenant_id=context.tenant_id, offer_id=offer_id, session=tx)
        if receipt is None:
            return {"state": "NOT_QUEUED", "source_revision": source.revision,
                    "provider_accepted": False, "recipient_delivered": False}
        if source.revision < receipt["source_revision"]:
            raise HTTPException(409, "OFFER_DELIVERY_SOURCE_REVISION_CONFLICT")
        return {"state": receipt["state"], "source_revision": receipt["source_revision"],
                "attempts": receipt["attempts"], "next_attempt_at": receipt.get("next_attempt_at"),
                "last_failure_code": receipt.get("last_failure_code"),
                "provider_accepted": receipt.get("provider_accepted_at") is not None,
                "recipient_delivered": receipt.get("recipient_delivered_at") is not None}
    result = _transaction(query)
    return {"schema": "WILSY-OFFER-DELIVERY-STATUS/V1",
            "tenant_id": context.tenant_id, "offer_id": offer_id, **result}


def _onboarding_registry(db: Any) -> OnboardingPreparationRegistry:
    """Provision tenant/offer scoped readiness custody before transactions."""
    options = {
        "read_concern": ReadConcern("majority"),
        "write_concern": WriteConcern(w="majority", j=True),
    }
    current = db.get_collection(ONBOARDING_COLLECTION, **options)
    events = db.get_collection(ONBOARDING_EVENT_COLLECTION, **options)
    try:
        OnboardingPreparationRegistry.ensure_indexes(current, events)
        return OnboardingPreparationRegistry(current, events)
    except OnboardingPreparationError as error:
        raise HTTPException(status_code=503, detail=error.code) from error


def _check_preparation_source(
    registry: HiringLifecycleRegistry, *,
    tenant_id: str, offer_id: str, session: Any,
) -> EmploymentOffer:
    """A live approved/unexpired offer is necessary but never employment admission."""
    offer = registry.get_offer(tenant_id=tenant_id, offer_id=offer_id, session=session)
    if offer.status not in {OfferStatus.APPROVED, OfferStatus.SENT}:
        raise HTTPException(status_code=409, detail="ONBOARDING_OFFER_NOT_PREPARABLE")
    if offer.terms.expires_at <= datetime.now(timezone.utc):
        raise HTTPException(status_code=409, detail="ONBOARDING_OFFER_EXPIRED")
    candidate = registry.get_candidate(
        tenant_id=tenant_id, candidate_id=offer.candidate_id, session=session,
    )
    if candidate.requisition_id != offer.requisition_id or candidate.stage is not CandidateStage.SELECTED:
        raise HTTPException(status_code=409, detail="ONBOARDING_SELECTED_CANDIDATE_REQUIRED")
    return offer


@router.post("/offers/{offer_id}/onboarding-preparation", status_code=201)
async def create_onboarding_preparation(
    offer_id: str, body: OnboardingPreparationCreate,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_OFFER_SEND),
):
    """Prepare a non-admission onboarding plan under separately authorized offer command."""
    database = get_database()
    if database is None:
        raise HTTPException(status_code=503, detail="HIRING_DATABASE_UNAVAILABLE")
    plans = _onboarding_registry(database)

    def command(registry: HiringLifecycleRegistry, tx: Any) -> dict[str, Any]:
        offer = _check_preparation_source(
            registry, tenant_id=context.tenant_id, offer_id=offer_id, session=tx,
        )
        if offer.revision != body.expected_offer_revision:
            raise HTTPException(status_code=409, detail="ONBOARDING_OFFER_REVISION_CONFLICT")
        try:
            return plans.create(
                tenant_id=context.tenant_id, offer_id=offer_id,
                candidate_id=offer.candidate_id, source_offer_revision=offer.revision,
                source_offer_fingerprint=offer.fingerprint,
                actor_principal_id=context.identity.identity_id,
                idempotency_key=idempotency_key, session=tx,
            )
        except OnboardingPreparationConflict as error:
            raise HTTPException(status_code=409, detail=error.code) from error
        except OnboardingPreparationError as error:
            raise HTTPException(status_code=503, detail=error.code) from error

    return _transaction(command)


@router.get("/offers/{offer_id}/onboarding-preparation")
async def read_onboarding_preparation(
    offer_id: str,
    context: TenantAuthorizationContext = Depends(_OFFER_READ),
):
    """Read exact-tenant preparation truth; missing plans do not become empty success."""
    database = get_database()
    if database is None:
        raise HTTPException(status_code=503, detail="HIRING_DATABASE_UNAVAILABLE")
    plans = _onboarding_registry(database)

    def read(registry: HiringLifecycleRegistry, tx: Any) -> dict[str, Any]:
        registry.get_offer(tenant_id=context.tenant_id, offer_id=offer_id, session=tx)
        try:
            return plans.get(tenant_id=context.tenant_id, offer_id=offer_id, session=tx)
        except OnboardingPreparationNotFound as error:
            raise HTTPException(status_code=404, detail=error.code) from error
        except OnboardingPreparationError as error:
            raise HTTPException(status_code=503, detail=error.code) from error

    return _transaction(read)


@router.post("/offers/{offer_id}/onboarding-preparation/tasks/{task_code}/confirm")
async def confirm_onboarding_preparation_task(
    offer_id: str, task_code: str, body: OnboardingTaskConfirm,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_OFFER_SEND),
):
    """Record staff-attested operational preparation only; all admission gates blocked."""
    database = get_database()
    if database is None:
        raise HTTPException(status_code=503, detail="HIRING_DATABASE_UNAVAILABLE")
    plans = _onboarding_registry(database)

    def command(registry: HiringLifecycleRegistry, tx: Any) -> dict[str, Any]:
        _check_preparation_source(
            registry, tenant_id=context.tenant_id, offer_id=offer_id, session=tx,
        )
        try:
            return plans.confirm_task(
                tenant_id=context.tenant_id, offer_id=offer_id,
                task_code=task_code, expected_revision=body.expected_plan_revision,
                reason=body.reason, actor_principal_id=context.identity.identity_id,
                idempotency_key=idempotency_key, session=tx,
            )
        except OnboardingPreparationConflict as error:
            raise HTTPException(status_code=409, detail=error.code) from error
        except OnboardingPreparationError as error:
            status = 422 if error.code in {
                "ONBOARDING_TASK_NOT_CONFIRMABLE", "ONBOARDING_REASON_INVALID",
            } else 503
            raise HTTPException(status_code=status, detail=error.code) from error

    return _transaction(command)


@router.post("/offers/{offer_id}/signing-document")
async def download_offer_signing_document(
    offer_id: str,
    body: OfferSignatureManifestRequest,
    context: TenantAuthorizationContext = Depends(_OFFER_SIGN),
):
    """Stream the exact custody version for the authorised institutional signatory."""
    if context.tenant_id != INSTITUTIONAL_TENANT_ID:
        raise HTTPException(status_code=403, detail="INSTITUTIONAL_PKI_TENANT_SCOPE_INVALID")

    def query(registry, tx):
        current = registry.get_offer(tenant_id=context.tenant_id, offer_id=offer_id, session=tx)
        if current.status not in {OfferStatus.APPROVED, OfferStatus.SENT} or current.revision != body.expected_revision:
            raise HTTPException(status_code=409, detail="HIRING_OFFER_NOT_CURRENTLY_SIGNABLE")
        database = get_database()
        if database is None:
            raise HTTPException(status_code=503, detail="CANDIDATE_EVIDENCE_DATABASE_UNAVAILABLE")
        evidence_registry = CandidateEvidenceRegistry(
            database[CANDIDATE_EVIDENCE_COLLECTION],
            database[CANDIDATE_EVIDENCE_EVENT_COLLECTION],
        )
        try:
            signed_offer = evidence_registry.get(
                tenant_id=context.tenant_id, candidate_id=current.candidate_id,
                evidence_id=body.evidence_reference,
                evidence_version_id=body.evidence_version_id, session=tx,
            )
        except CandidateEvidenceRegistryNotFound as error:
            raise HTTPException(status_code=409, detail="HIRING_SIGNED_OFFER_CUSTODY_REQUIRED") from error
        if (
            signed_offer.evidence_kind is not CandidateEvidenceKind.SIGNED_OFFER
            or signed_offer.offer_id != offer_id
            or signed_offer.content_digest_sha3_512 != body.evidence_fingerprint
            or signed_offer.media_type != "application/pdf"
        ):
            raise HTTPException(status_code=409, detail="HIRING_SIGNED_OFFER_EVIDENCE_INVALID")
        return signed_offer

    metadata = _transaction(query)
    bucket = os.getenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_BUCKET", "").strip()
    region = os.getenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_REGION", "").strip()
    kms_key_id = os.getenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_KMS_KEY_ID", "").strip()
    if not bucket or not region or not kms_key_id:
        raise HTTPException(status_code=503, detail="CANDIDATE_EVIDENCE_PROVIDER_NOT_CONFIGURED")
    try:
        storage = CandidateEvidenceS3StorageAdapter(
            CandidateEvidenceS3Configuration(bucket=bucket, region=region, kms_key_id=kms_key_id),
            client=boto3.client("s3", region_name=region),
        )
        spool = storage.read_verified_object(metadata)
    except CandidateEvidenceS3Error as error:
        raise HTTPException(status_code=503, detail=error.code) from error
    except Exception as error:
        raise HTTPException(status_code=503, detail="CANDIDATE_EVIDENCE_SIGNING_DOCUMENT_UNAVAILABLE") from error

    def chunks():
        try:
            while True:
                chunk = spool.read(8 * 1024 * 1024)
                if not chunk:
                    break
                yield chunk
        finally:
            spool.close()

    return StreamingResponse(
        chunks(),
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="wilsy-signed-offer.pdf"',
            "Content-Length": str(metadata.byte_length),
            "Cache-Control": "private, no-store",
            "X-Wilsy-Evidence-Version": metadata.evidence_version_id,
            "X-Wilsy-Content-Digest-SHA3-512": metadata.content_digest_sha3_512,
        },
    )


@router.post("/offers/{offer_id}/signature-manifest")
async def get_offer_signature_manifest(
    offer_id: str,
    body: OfferSignatureManifestRequest,
    context: TenantAuthorizationContext = Depends(_OFFER_SIGN),
):
    """Return the canonical signature manifest for exact approved offer evidence."""
    if context.tenant_id != INSTITUTIONAL_TENANT_ID:
        raise HTTPException(status_code=403, detail="INSTITUTIONAL_PKI_TENANT_SCOPE_INVALID")

    def query(registry, tx):
        current = registry.get_offer(tenant_id=context.tenant_id, offer_id=offer_id, session=tx)
        if current.status not in {OfferStatus.APPROVED, OfferStatus.SENT} or current.revision != body.expected_revision:
            raise HTTPException(status_code=409, detail="HIRING_OFFER_NOT_CURRENTLY_SIGNABLE")
        database = get_database()
        if database is None:
            raise HTTPException(status_code=503, detail="CANDIDATE_EVIDENCE_DATABASE_UNAVAILABLE")
        evidence_registry = CandidateEvidenceRegistry(
            database[CANDIDATE_EVIDENCE_COLLECTION],
            database[CANDIDATE_EVIDENCE_EVENT_COLLECTION],
        )
        try:
            signed_offer = evidence_registry.get(
                tenant_id=context.tenant_id, candidate_id=current.candidate_id,
                evidence_id=body.evidence_reference,
                evidence_version_id=body.evidence_version_id, session=tx,
            )
        except CandidateEvidenceRegistryNotFound as error:
            raise HTTPException(status_code=409, detail="HIRING_SIGNED_OFFER_CUSTODY_REQUIRED") from error
        if (
            signed_offer.evidence_kind is not CandidateEvidenceKind.SIGNED_OFFER
            or signed_offer.offer_id != offer_id
            or signed_offer.content_digest_sha3_512 != body.evidence_fingerprint
        ):
            raise HTTPException(status_code=409, detail="HIRING_SIGNED_OFFER_EVIDENCE_INVALID")
        manifest = _signed_offer_manifest(
            tenant_id=context.tenant_id, offer=current, evidence=signed_offer,
        )
        return {
            "manifest_base64": base64.b64encode(manifest).decode("ascii"),
            "manifest_sha3_512": hashlib.sha3_512(manifest).hexdigest(),
            "offer_id": current.offer_id,
            "offer_revision": current.revision,
            "evidence_id": signed_offer.evidence_id,
            "evidence_version_id": signed_offer.evidence_version_id,
            "evidence_digest_sha3_512": signed_offer.content_digest_sha3_512,
        }

    return _transaction(query)


@router.post("/offers/{offer_id}/accept", status_code=503)
async def accept_offer(
    offer_id: str, body: OfferAcceptanceRequest, request: Request,
    idempotency_key: str = Header(alias="Idempotency-Key", min_length=1, max_length=160),
    context: TenantAuthorizationContext = Depends(_OFFER_ACCEPT),
):
    """Fail closed until a governed source binds the candidate identity to the signer.

    Authorization still runs through the existing exact-tenant EOS capability.
    The handler deliberately performs no offer/evidence lookup, PKI verification,
    audit write, lifecycle transition, or employee/IAM mutation because current
    institutional signatory enrollment is not proof of candidate identity.
    """
    raise HTTPException(
        status_code=503,
        detail="CANDIDATE_IDENTITY_BINDING_UNAVAILABLE",
    )


# Candidate-only sessions use independent enrollment and cryptographic offer custody,
# never the human HR/Owner offer-accept permission namespace.
router.include_router(candidate_offer_portal_router)
# Finance authority routes remain separately EOS-IAM gated by operation/capacity.
router.include_router(offer_finance_router)
# Independent HR operation permissions are enforced by the mounted router.
router.include_router(offer_bulk_preflight_router)
router.include_router(offer_pre_dispatch_withdrawal_router)
router.include_router(offer_reconciled_expiration_router)
router.include_router(offer_post_dispatch_rescission_router)
router.include_router(interview_session_router)
router.include_router(interview_calendar_oauth_router)
router.include_router(interview_assessment_plan_router)
router.include_router(interview_candidate_portal_router)

__all__ = ["VERSION", "router"]


# ARTIFACT: tools/eos/api/hiring_lifecycle_router.py
# VERSION: v2.32.0-REVISION-BOUND-OWNER-OFFER-DECISION
# AUTHORITY BOUNDARY: Existing exact-tenant EOS capabilities authorize each route; employer pairs are canonical-WILSY-only, while customer HR also requires active HR entitlement.
# TENANT POSTURE: Read and command context is authenticated; tenant inputs are not caller-controlled.
# FAIL-CLOSED POSTURE: Candidate create requires approved headcount and exact-tenant encrypted profile custody; offer acceptance remains disabled pending candidate identity proof.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment or settlement route is exposed.
# END OF WILSY OS SOVEREIGN ARTIFACT
