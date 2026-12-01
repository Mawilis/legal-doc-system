"""TITLE: WILSY EOS HR18 authenticated candidate signing-to-offer decision orchestrator.
VERSION: v1.1.0-CANDIDATE-DECLINE-FUNDING-RECONCILIATION
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Compose current candidate session enrollment, independently verified protected signer custody, signed-offer review and canonical accept/decline in one authenticated tenant transaction.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_candidate_response_orchestration.py
COLLABORATION / OWNERSHIP: EOS candidate session authority, offer_candidate_signing_custody, candidate portal review, HiringLifecycleRegistry and external signing trust admission.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-CANDIDATE-DECLINE-FUNDING-RECONCILIATION requires canonical Finance registry in custodied response orchestration and releases funding on verified signed decline in the same transaction, never on acceptance.
HISTORICAL CHANGELOG: v1.0.0-CANDIDATE-CUSTODY-COMPOSED-DECISION couples exact candidate capacity, independently approved enrollment, real signing artifact readback and canonical signed offer response without exposing production acceptance.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; ECT Act.
SECURITY / PRIVACY POSTURE: No browser-supplied signer trust, response body or candidate principal can substitute for independently retrieved EOS source; no protected artifact bytes returned.
TENANT BOUNDARY: Authenticated tenant/role/workspace, approved candidate enrollment, signed offer, provider artifact and immutable event are exact-source bound.
AUTHORITY BOUNDARY: Called only after canonical EOS authentication and protected server-only offer/issuer source resolution; no route or candidate role enrollment is created.
FINANCIAL AUTHORITY BOUNDARY: No employment admission, IAM, compensation execution, payroll or payment.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Mapping

from tools.eos.auth.identity import SovereignIdentity
from tools.eos.saas.domain.hiring_lifecycle import EmploymentOffer
from tools.eos.saas.hr.hiring_lifecycle_registry import HiringLifecycleRegistry
from tools.eos.saas.hr.offer_candidate_portal_invitation import OfferPortalInvitationRegistry
from tools.eos.saas.hr.offer_candidate_portal_review import VerifiedCandidateReviewSource
from tools.eos.saas.hr.offer_candidate_session_admission import CandidatePortalSessionAdmission
from tools.eos.saas.hr.offer_candidate_signing_custody import CandidateSigningCustodyResolver
from tools.eos.saas.hr.offer_candidate_response_command import apply_verified_candidate_response
from tools.eos.saas.hr.offer_finance_commitments import OfferFinanceCommitmentRegistry


class CandidateResponseOrchestrationError(PermissionError):
    """Fail closed if the caller attempts to bypass the authenticated private source."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def apply_custodied_candidate_response(
    *, identity: SovereignIdentity, source: VerifiedCandidateReviewSource,
    enrollment: CandidatePortalSessionAdmission,
    signer_custody: CandidateSigningCustodyResolver,
    registry: HiringLifecycleRegistry,
    finance_commitment_registry: OfferFinanceCommitmentRegistry,
    invitation_registry: OfferPortalInvitationRegistry,
    invitation_token: str,
    signing_evidence_reference: str,
    independent_identity_attestation: Mapping[str, Any],
    independent_identity_signature_base64: str,
    approved_identity_issuer_trust: Mapping[str, Any],
    idempotency_key: str,
    now: datetime, session: Any,
) -> EmploymentOffer:
    """Apply a verified response only after exact candidate + protected custody admission.

    The private controller MUST obtain identity from EOS get_current_identity,
    source and identity attestation from protected tenant-scoped registries,
    signer custody from protected immutable storage, and approved identity
    issuer trust from a separately authorized authority. No browser input
    except the opaque invitation and evidence reference is authoritative.

    The caller MUST own one MongoDB transaction covering all EOS source,
    enrollment, provider custody and offer/event read/write operations. This
    function does not begin/commit transactions and never bypasses maker-
    checker, identity proof, or independent candidate signing. An offer
    response is never employee or role admission.
    """
    if session is None:
        raise CandidateResponseOrchestrationError("HR18_RESPONSE_TRANSACTION_REQUIRED")
    if not isinstance(identity, SovereignIdentity) or not isinstance(source, VerifiedCandidateReviewSource):
        raise CandidateResponseOrchestrationError("HR18_RESPONSE_CURRENT_IDENTITY_OR_SOURCE_REQUIRED")
    if (identity.tenant_id != source.tenant_id
        or identity.identity_id != source.authenticated_candidate_principal_id):
        raise CandidateResponseOrchestrationError("HR18_RESPONSE_EXACT_PRINCIPAL_DENIED")
    if (not isinstance(enrollment, CandidatePortalSessionAdmission)
        or not isinstance(signer_custody, CandidateSigningCustodyResolver)
        or not isinstance(registry, HiringLifecycleRegistry)
        or not isinstance(finance_commitment_registry, OfferFinanceCommitmentRegistry)
        or not isinstance(invitation_registry, OfferPortalInvitationRegistry)):
        raise CandidateResponseOrchestrationError("HR18_RESPONSE_CANONICAL_SERVICES_REQUIRED")
    admitted = enrollment.authorize(
        identity=identity,
        tenant_id=source.tenant_id,
        candidate_id=source.candidate_id,
        expected_subject_binding_sha3_512=source.subject_binding_sha3_512,
        now=now, session=session,
    )
    if (admitted["authenticated_candidate_principal_id"] != identity.identity_id
        or admitted["subject_binding_sha3_512"] != source.subject_binding_sha3_512):
        raise CandidateResponseOrchestrationError("HR18_RESPONSE_ENROLLMENT_CONFLICT")
    signing = signer_custody.resolve(
        source=source,
        authenticated_candidate_principal_id=identity.identity_id,
        evidence_reference=signing_evidence_reference,
        now=now, session=session,
    )
    if signing.response.signature_evidence_sha3_512 != signing.artifact_sha3_512:
        raise CandidateResponseOrchestrationError("HR18_RESPONSE_CUSTODY_DIGEST_CONFLICT")
    persisted = apply_verified_candidate_response(
        registry=registry,
        invitation_registry=invitation_registry,
        source=source,
        authenticated_session_principal_id=identity.identity_id,
        invitation_token=invitation_token,
        identity_attestation=independent_identity_attestation,
        identity_signature_base64=independent_identity_signature_base64,
        approved_identity_issuer_trust=approved_identity_issuer_trust,
        response=signing.response,
        response_signature_base64=signing.response_signature_base64,
        approved_signer_trust=signing.approved_signer_trust,
        idempotency_key=idempotency_key,
        now=now, session=session,
    )
    if persisted.status.value == "DECLINED":
        # This is the SAME caller-owned majority transaction as the exact
        # candidate response and immutable offer transition. A failed release
        # aborts the entire response; an identical replay is release-idempotent.
        finance_commitment_registry.release(
            tenant_id=source.tenant_id, offer_id=source.offer_id,
            occurred_at=now, session=session,
        )
    return persisted


# ARTIFACT: tools/eos/saas/hr/offer_candidate_response_orchestration.py
# VERSION: v1.1.0-CANDIDATE-DECLINE-FUNDING-RECONCILIATION
# AUTHORITY BOUNDARY: Private authenticated EOS composition; unadmitted external signer or candidate sessions cannot enter production.
# TENANT POSTURE: Candidate capacity, enrolled principal, document source, custody bytes and immutable offer event are exact tenant matched.
# FAIL-CLOSED POSTURE: Missing/stale/revoked enrollment, fake signed artifact, incorrect principal or signer blocks transition.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
