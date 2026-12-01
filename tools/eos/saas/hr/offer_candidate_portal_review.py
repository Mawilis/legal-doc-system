"""TITLE: WILSY EOS HR18 independently verified candidate offer review admission.
VERSION: v1.0.0-CRYPTO-BOUND-CANDIDATE-REVIEW
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Compose signed offer custody, exact-tenant portal invitation and independently signed candidate identity before admitting protected document review.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_candidate_portal_review.py
COLLABORATION / OWNERSHIP: Canonical candidate authentication, protected applicant identity source, approved third-party issuer trust, offer custody and portal invitation registry.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-CRYPTO-BOUND-CANDIDATE-REVIEW enforces independent identity, exact live signed offer, protected custody and invitation proof without granting acceptance.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: Do not persist bearer token or biometric evidence; this function reveals only protected custody metadata after source verification.
TENANT BOUNDARY: Tenant, offer, candidate, principal, revision, fingerprint, PDF digest and source subject binding are all exact-match.
AUTHORITY BOUNDARY: Caller independently resolves trusted EOS candidate session, approved issuer trust, and live signed document; proof does not create candidate identity, accept offers or grant IAM.
FINANCIAL AUTHORITY BOUNDARY: No financial execution.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import re
from typing import Any, Mapping

from tools.eos.saas.hr.offer_candidate_identity_attestation import (
    verify_candidate_identity_attestation,
)
from tools.eos.saas.hr.offer_candidate_portal_invitation import (
    OfferPortalInvitationRegistry,
)


class CandidateOfferReviewError(ValueError):
    """Deny a missing, stale or unapproved independent source without leaking protected identifiers."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class VerifiedCandidateReviewSource:
    """Trusted protected EOS readback, never constructed from a browser request.

    Its issuer trust and source subject binding must be independently resolved
    by the authorized caller using the same tenant and database transaction.
    An instance alone does not grant authorization.
    """

    tenant_id: str
    offer_id: str
    offer_revision: int
    offer_fingerprint: str
    offer_state: str
    candidate_id: str
    candidate_profile_reference: str
    authenticated_candidate_principal_id: str
    subject_binding_sha3_512: str
    signed_document_sha3_512: str
    signed_document_custody_reference: str
    signed_document_state: str


def authorize_candidate_offer_review(
    *, source: VerifiedCandidateReviewSource,
    invitation_registry: OfferPortalInvitationRegistry,
    invitation_token: str,
    authenticated_session_principal_id: str,
    issuer_attestation: Mapping[str, Any],
    issuer_signature_base64: str,
    approved_issuer_trust: Mapping[str, Any],
    now: datetime,
    session: Any,
) -> dict[str, Any]:
    """Admit only metadata for protected document viewing after two distinct proofs.

    The caller MUST independently authenticate the candidate session and load
    live offer, signed employer document custody, issuer trust and identity source
    through its protected EOS authorization service. Neither an email link nor a
    claimed principal is a credential. The caller must revalidate authority and
    custody when streaming PDF bytes; this method never returns bytes, a token,
    a presigned URL, an acceptance command or a signature capability.

    No mutation occurs: there is no offer acceptance, audit completion, employee
    record, recruitment decision or IAM grant. Session ownership stays with caller.
    """
    if session is None:
        raise CandidateOfferReviewError("HR18_REVIEW_TRANSACTION_REQUIRED")
    if not isinstance(source, VerifiedCandidateReviewSource):
        raise CandidateOfferReviewError("HR18_REVIEW_PROTECTED_SOURCE_REQUIRED")
    if not isinstance(invitation_registry, OfferPortalInvitationRegistry):
        raise CandidateOfferReviewError("HR18_REVIEW_INVITATION_REGISTRY_REQUIRED")
    if (source.offer_state != "SENT"
        or source.signed_document_state != "SIGNED_CUSTODY_VERIFIED"):
        raise CandidateOfferReviewError("HR18_REVIEW_OFFER_OR_CUSTODY_NOT_ADMITTED")
    if (not isinstance(authenticated_session_principal_id, str)
        or authenticated_session_principal_id != source.authenticated_candidate_principal_id
        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}", authenticated_session_principal_id)):
        raise CandidateOfferReviewError("HR18_REVIEW_CANDIDATE_SESSION_MISMATCH")
    if (type(source.offer_revision) is not int or source.offer_revision < 1
        or not isinstance(source.signed_document_custody_reference, str)
        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}", source.signed_document_custody_reference)):
        raise CandidateOfferReviewError("HR18_REVIEW_SOURCE_REVISION_OR_CUSTODY_INVALID")
    if not isinstance(issuer_attestation, Mapping) or not isinstance(approved_issuer_trust, Mapping):
        raise CandidateOfferReviewError("HR18_REVIEW_INDEPENDENT_ISSUER_EVIDENCE_REQUIRED")

    identity = verify_candidate_identity_attestation(
        attestation=issuer_attestation,
        signature_base64=issuer_signature_base64,
        trust=approved_issuer_trust,
        tenant_id=source.tenant_id,
        offer_id=source.offer_id,
        offer_revision=source.offer_revision,
        offer_fingerprint=source.offer_fingerprint,
        candidate_id=source.candidate_id,
        candidate_profile_reference=source.candidate_profile_reference,
        candidate_authenticated_principal_id=authenticated_session_principal_id,
        document_sha3_512=source.signed_document_sha3_512,
        expected_subject_binding_sha3_512=source.subject_binding_sha3_512,
        now=now,
    )
    document = invitation_registry.authorize_view(
        tenant_id=source.tenant_id,
        offer_id=source.offer_id,
        offer_revision=source.offer_revision,
        authenticated_candidate_principal_id=authenticated_session_principal_id,
        invitation_token=invitation_token,
        signed_document_sha3_512=source.signed_document_sha3_512,
        now=now,
        session=session,
    )
    if (document["candidate_id"] != source.candidate_id
        or document["signed_custody_reference"] != source.signed_document_custody_reference):
        raise CandidateOfferReviewError("HR18_REVIEW_PROTECTED_SOURCE_CONFLICT")
    return {
        "tenant_id": source.tenant_id,
        "offer_id": source.offer_id,
        "candidate_id": source.candidate_id,
        "offer_revision": source.offer_revision,
        "signed_document_sha3_512": source.signed_document_sha3_512,
        "signed_document_custody_reference": source.signed_document_custody_reference,
        "independent_issuer_signature_verified": identity["independent_issuer_signature_verified"],
        "identity_attestation_sha3_512": identity["attestation_sha3_512"],
        "review_admitted": True,
        "candidate_accepted": False,
        "employee_admitted": False,
    }


# ARTIFACT: tools/eos/saas/hr/offer_candidate_portal_review.py
# VERSION: v1.0.0-CRYPTO-BOUND-CANDIDATE-REVIEW
# AUTHORITY BOUNDARY: Protected EOS source, authenticated candidate and approved issuer trust remain independently governed; no acceptance or employee grant.
# TENANT POSTURE: Offer, source profile, authenticated principal, document revision/digest and portal invitation must match one exact tenant.
# FAIL-CLOSED POSTURE: Unverified custody, forged attestation, stale revision or wrong session refuses review; no token, PDF bytes or acceptance action is returned.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
