"""TITLE: WILSY EOS HR18 protected candidate offer-portal invitation registry.
VERSION: v1.0.0-IDENTITY-BOUND-PORTAL-CUSTODY
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Persist expiring, revocable, exact-tenant invitation tokens gated by an independently admitted candidate principal.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_candidate_portal_invitation.py
COLLABORATION / OWNERSHIP: Protected candidate profile registry, signed offer custody, portal authentication gateway, offer-dispatch source resolver.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-IDENTITY-BOUND-PORTAL-CUSTODY introduces revision-bound portal invitations, exact-principal validation, revocation and token digest storage.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA service boundary.
SECURITY / PRIVACY POSTURE: Only SHA3-512 token digest is stored, no recipient email or raw personal identity evidence; invitation token is not authentication.
TENANT BOUNDARY: All mutations and reads are tenant, offer, revision and independently authenticated candidate principal scoped.
AUTHORITY BOUNDARY: Caller must separately authorize issuance/revocation and verify signed source custody; this registry cannot accept offers or admit employees.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from hashlib import sha3_512
import re
import secrets
from typing import Any

from pymongo import ASCENDING, ReturnDocument
from pymongo.errors import DuplicateKeyError


class OfferPortalInvitationError(ValueError):
    """Stable fail-closed invitation admission or conflicting revision."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class OfferPortalInvitationRegistry:
    """Hold one immutable candidate-principal-bound invitation per offer revision.

    This registry does not discover candidate identities or signed document
    custody. Caller independently verifies EOS offer state, approved employer
    signature, source hash, candidate authentication enrollment, consent and
    maker-checker authorization before issuance. Token possession never
    satisfies the independently authenticated candidate principal requirement.
    """

    COLLECTION = "hr_offer_candidate_portal_invitations"

    def __init__(self, collection: Any) -> None:
        self.current = collection

    @staticmethod
    def ensure_indexes(collection: Any) -> None:
        """Create durable tenant-scoped revision and opaque token unique indexes."""
        collection.create_index(
            [("tenant_id", ASCENDING), ("offer_id", ASCENDING), ("offer_revision", ASCENDING)],
            unique=True, name="offer_portal_exact_revision",
        )
        collection.create_index(
            [("token_sha3_512", ASCENDING)], unique=True, name="offer_portal_token_digest",
        )
        collection.create_index(
            [("expires_at", ASCENDING)], name="offer_portal_expiry_audit",
        )

    @staticmethod
    def _ident(value: Any, label: str) -> str:
        """Admit a bounded, canonical ID, never arbitrary user display text."""
        if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}", value):
            raise OfferPortalInvitationError("OFFER_PORTAL_" + label + "_INVALID")
        return value

    @staticmethod
    def _clock(value: Any) -> datetime:
        """Reject naive or non-datetime timestamps at an authority boundary."""
        if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
            raise OfferPortalInvitationError("OFFER_PORTAL_CLOCK_INVALID")
        return value.astimezone(timezone.utc)

    @staticmethod
    def _digest(value: Any) -> str:
        """Demand an exact SHA3-512 fingerprint of signed source PDF evidence."""
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{128}", value):
            raise OfferPortalInvitationError("OFFER_PORTAL_DOCUMENT_DIGEST_INVALID")
        return value

    def issue(
        self, *, tenant_id: str, offer_id: str, candidate_id: str,
        authenticated_candidate_principal_id: str, offer_revision: int,
        signed_document_sha3_512: str, signed_custody_reference: str,
        issuer_actor_id: str, expires_at: datetime, now: datetime, session: Any,
    ) -> dict[str, Any]:
        """Create one invitation after independently verified governance and signed custody.

        Returns the bearer token once to the *authorized internal delivery*
        caller, not a frontend or employee admission command. An existing
        revision must be revoked and independently reauthorized for any new
        invitation; duplicate issuance never discloses the original token.
        """
        if session is None:
            raise OfferPortalInvitationError("OFFER_PORTAL_TRANSACTION_REQUIRED")
        tenant_id = self._ident(tenant_id, "TENANT")
        offer_id = self._ident(offer_id, "OFFER")
        candidate_id = self._ident(candidate_id, "CANDIDATE")
        principal = self._ident(authenticated_candidate_principal_id, "PRINCIPAL")
        actor = self._ident(issuer_actor_id, "ACTOR")
        custody = self._ident(signed_custody_reference, "CUSTODY_REFERENCE")
        digest = self._digest(signed_document_sha3_512)
        now = self._clock(now)
        expires_at = self._clock(expires_at)
        if type(offer_revision) is not int or offer_revision < 1:
            raise OfferPortalInvitationError("OFFER_PORTAL_REVISION_INVALID")
        if not now < expires_at <= now + timedelta(days=7):
            raise OfferPortalInvitationError("OFFER_PORTAL_EXPIRY_INVALID")
        if principal == actor:
            raise OfferPortalInvitationError("OFFER_PORTAL_SELF_ISSUANCE_DENIED")
        token = secrets.token_urlsafe(48)
        token_digest = sha3_512(token.encode()).hexdigest()
        record = {
            "tenant_id": tenant_id, "offer_id": offer_id, "candidate_id": candidate_id,
            "authenticated_candidate_principal_id": principal,
            "offer_revision": offer_revision,
            "signed_document_sha3_512": digest,
            "signed_custody_reference": custody,
            "token_sha3_512": token_digest,
            "issued_by_principal_id": actor, "issued_at": now,
            "expires_at": expires_at, "revoked_at": None,
            "revoked_by_principal_id": None,
        }
        try:
            self.current.insert_one(record, session=session)
        except DuplicateKeyError as exc:
            raise OfferPortalInvitationError("OFFER_PORTAL_REVISION_ALREADY_ISSUED") from exc
        return {
            "tenant_id": tenant_id, "offer_id": offer_id, "offer_revision": offer_revision,
            "invitation_token": token, "expires_at": expires_at,
            "candidate_accepted": False, "employee_admitted": False,
        }

    def authorize_view(
        self, *, tenant_id: str, offer_id: str, offer_revision: int,
        authenticated_candidate_principal_id: str, invitation_token: str,
        signed_document_sha3_512: str, now: datetime, session: Any,
    ) -> dict[str, Any]:
        """Admit document viewing only for the separately authenticated candidate.

        The caller must provide the trusted session principal, not one copied
        from an invitation link. This does NOT approve terms or authenticate
        the legal signature. Never return signed PDF bytes or the raw token.
        """
        if session is None:
            raise OfferPortalInvitationError("OFFER_PORTAL_TRANSACTION_REQUIRED")
        tenant_id = self._ident(tenant_id, "TENANT")
        offer_id = self._ident(offer_id, "OFFER")
        principal = self._ident(authenticated_candidate_principal_id, "PRINCIPAL")
        now = self._clock(now)
        digest = self._digest(signed_document_sha3_512)
        if type(offer_revision) is not int or offer_revision < 1:
            raise OfferPortalInvitationError("OFFER_PORTAL_REVISION_INVALID")
        if (not isinstance(invitation_token, str)
            or not 32 <= len(invitation_token) <= 256
            or not re.fullmatch(r"[A-Za-z0-9_-]+", invitation_token)):
            raise OfferPortalInvitationError("OFFER_PORTAL_TOKEN_INVALID")
        record = self.current.find_one({
            "tenant_id": tenant_id, "offer_id": offer_id,
            "offer_revision": offer_revision,
            "authenticated_candidate_principal_id": principal,
            "signed_document_sha3_512": digest,
            "token_sha3_512": sha3_512(invitation_token.encode()).hexdigest(),
            "revoked_at": None,
            "expires_at": {"$gt": now},
        }, session=session)
        if record is None:
            raise OfferPortalInvitationError("OFFER_PORTAL_INVITATION_NOT_ADMITTED")
        return {
            "tenant_id": tenant_id, "offer_id": offer_id,
            "candidate_id": record["candidate_id"],
            "offer_revision": offer_revision,
            "signed_document_sha3_512": record["signed_document_sha3_512"],
            "signed_custody_reference": record["signed_custody_reference"],
            "candidate_accepted": False, "employee_admitted": False,
        }

    def revoke(
        self, *, tenant_id: str, offer_id: str, offer_revision: int,
        authorized_actor_id: str, now: datetime, session: Any,
    ) -> dict[str, Any]:
        """Revoke one exact revision after independent authorized EOS command.

        Repeated revocation is denied rather than mutating an already
        finalized invitation; issuer role authorization belongs to caller.
        """
        if session is None:
            raise OfferPortalInvitationError("OFFER_PORTAL_TRANSACTION_REQUIRED")
        tenant_id = self._ident(tenant_id, "TENANT")
        offer_id = self._ident(offer_id, "OFFER")
        actor = self._ident(authorized_actor_id, "ACTOR")
        now = self._clock(now)
        if type(offer_revision) is not int or offer_revision < 1:
            raise OfferPortalInvitationError("OFFER_PORTAL_REVISION_INVALID")
        record = self.current.find_one_and_update({
            "tenant_id": tenant_id, "offer_id": offer_id,
            "offer_revision": offer_revision, "revoked_at": None,
        }, {"$set": {"revoked_at": now, "revoked_by_principal_id": actor}},
            return_document=ReturnDocument.AFTER, session=session)
        if record is None:
            raise OfferPortalInvitationError("OFFER_PORTAL_REVISION_NOT_ACTIVE")
        return {
            "tenant_id": tenant_id, "offer_id": offer_id,
            "offer_revision": offer_revision, "state": "REVOKED",
            "candidate_accepted": False, "employee_admitted": False,
        }


# ARTIFACT: tools/eos/saas/hr/offer_candidate_portal_invitation.py
# VERSION: v1.0.0-IDENTITY-BOUND-PORTAL-CUSTODY
# AUTHORITY BOUNDARY: Invitation storage is not candidate authentication, signer enrollment, acceptance, or employment.
# TENANT POSTURE: Exact tenant/offer/revision/principal/document required for view.
# FAIL-CLOSED POSTURE: No expired, revoked, stale revision, wrong principal or token-only admission.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
