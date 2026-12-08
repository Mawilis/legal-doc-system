"""TITLE: WILSY OS protected candidate activation challenge custody.
VERSION: v1.0.0-HR19-SINGLE-USE-PORTAL-ACTIVATION
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Persist short-lived, single-use candidate portal activation challenges
    against a current HR access request without granting any account privileges.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_portal_activation_challenge.py
COLLABORATION / OWNERSHIP: HR candidate access source, protected applicant
    contact, principal credential admission, KMS delivery worker and EOS audit.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v1.0.0-HR19-SINGLE-USE-PORTAL-ACTIVATION establishes atomic issuance,
    one-use redemption, TTL, replay denial and separate contact/approval state.
COMPLIANCE: AGENTS.md; sovereign semantic status colour mandate; POPIA s19;
    GDPR Article 32.
SECURITY / PRIVACY POSTURE: Only SHA3-512 digest of random bearer material is
    persisted; raw token is never logged, returned in Mongo or in exceptions.
TENANT BOUNDARY: Every command/read exact tenant, candidate, interview, revision.
AUTHORITY BOUNDARY: The caller MUST separately authorize issuance, verify the
    protected recipient and current access request before calling issue. A
    challenge redemption alone MUST NOT admit a global principal, consent
    to interview contact or imply SES acceptance/delivery.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
TRANSACTION BOUNDARY: Mongo session must be active; caller owns majority
    snapshot transaction for source validation and this custody.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from hashlib import sha3_512
import hmac
import secrets
from typing import Any, Mapping

from pymongo import ASCENDING, ReturnDocument
from pymongo.errors import DuplicateKeyError, PyMongoError

VERSION = "v1.0.0-HR19-SINGLE-USE-PORTAL-ACTIVATION"
COLLECTION = "wilsy_hr_candidate_activation_challenges"
EVENT_COLLECTION = "wilsy_hr_candidate_activation_challenge_events"
PURPOSE = "CANDIDATE_PORTAL_ACTIVATION"
LIFETIME_SECONDS = 900


class CandidateActivationError(RuntimeError):
    """Code-only protected-source denial without token or candidate contact."""

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class CandidateActivationIssue:
    """Single-delivery secret returned only to independently approved issuer."""

    challenge_id: str
    expires_at: datetime
    token: str = field(repr=False)


def _identifier(value: object, name: str) -> str:
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > 240:
        raise CandidateActivationError("CANDIDATE_ACTIVATION_" + name + "_INVALID")
    return value


def _time(value: datetime | None) -> datetime:
    now = value or datetime.now(timezone.utc)
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise CandidateActivationError("CANDIDATE_ACTIVATION_CLOCK_INVALID")
    return now.astimezone(timezone.utc)


def _tx(session: Any) -> None:
    active = getattr(session, "in_transaction", False)
    if callable(active):
        active = active()
    if active is not True:
        raise CandidateActivationError("CANDIDATE_ACTIVATION_TRANSACTION_REQUIRED")


def _digest(token: str) -> str:
    return sha3_512(token.encode("utf-8")).hexdigest()


class CandidatePortalActivationChallenge:
    """Isolated digest-only invitation proof with atomic consumed-at transition."""

    def __init__(self, challenges: Any, events: Any):
        if challenges is None or events is None:
            raise CandidateActivationError("CANDIDATE_ACTIVATION_SOURCE_UNAVAILABLE")
        self.challenges = challenges
        self.events = events

    @staticmethod
    def ensure_indexes(challenges: Any, events: Any) -> None:
        """Enforce one issuance per exact access request and unique proof token."""
        challenges.create_index([("tenant_id", ASCENDING),
            ("access_request_id", ASCENDING)], unique=True,
            name="uq_activation_access_request")
        challenges.create_index([("token_sha3_512", ASCENDING)], unique=True,
            name="uq_activation_digest")
        challenges.create_index([("expires_at", ASCENDING)],
            expireAfterSeconds=0, name="ttl_activation_expiry")
        events.create_index([("tenant_id", ASCENDING),
            ("challenge_id", ASCENDING), ("action", ASCENDING)],
            unique=True, name="uq_activation_event_action")

    def issue(self, *, tenant_id: str, candidate_id: str, interview_id: str,
              interview_revision: int, access_request_id: str,
              issuer_principal_id: str, source_fingerprint: str,
              approved_contact_fingerprint: str, approved_sender_domain: str,
              session: Any, now: datetime | None = None) -> CandidateActivationIssue:
        """Issue a random token only after independent caller-owned source checks.

        Domain verification must be externally established before worker sends;
        storing a domain does not certify DNS/SES readiness.
        """
        _tx(session)
        tenant = _identifier(tenant_id, "TENANT")
        candidate = _identifier(candidate_id, "CANDIDATE")
        interview = _identifier(interview_id, "INTERVIEW")
        access = _identifier(access_request_id, "REQUEST")
        issuer = _identifier(issuer_principal_id, "ISSUER")
        if type(interview_revision) is not int or interview_revision < 1:
            raise CandidateActivationError("CANDIDATE_ACTIVATION_REVISION_INVALID")
        for name, val in (("SOURCE_PROOF", source_fingerprint),
                          ("CONTACT_PROOF", approved_contact_fingerprint)):
            if (not isinstance(val, str) or len(val) != 128 or
                any(c not in "0123456789abcdef" for c in val)):
                raise CandidateActivationError("CANDIDATE_ACTIVATION_"+name+"_INVALID")
        if approved_sender_domain != "wilsyos.co.za":
            raise CandidateActivationError("CANDIDATE_ACTIVATION_PLATFORM_DOMAIN_DENIED")
        instant = _time(now)
        token = secrets.token_urlsafe(48)
        challenge_id = "CAC-" + secrets.token_hex(16).upper()
        expires_at = instant + timedelta(seconds=LIFETIME_SECONDS)
        record = {
            "schema": "wilsy.hr.candidate_portal_activation.v1",
            "tenant_id": tenant, "candidate_id": candidate,
            "interview_id": interview, "interview_revision": interview_revision,
            "access_request_id": access, "challenge_id": challenge_id,
            "issuer_principal_id": issuer,
            "source_fingerprint": source_fingerprint,
            "contact_fingerprint": approved_contact_fingerprint,
            "sender_domain": approved_sender_domain,
            "purpose": PURPOSE, "token_sha3_512": _digest(token),
            "issued_at": instant, "expires_at": expires_at,
            "state": "ISSUED", "consumed_at": None, "revoked_at": None,
        }
        try:
            self.challenges.insert_one(record, session=session)
            self.events.insert_one({
                "tenant_id": tenant, "challenge_id": challenge_id,
                "action": "ISSUED", "occurred_at": instant,
                "source_fingerprint": source_fingerprint,
            }, session=session)
        except DuplicateKeyError as exc:
            raise CandidateActivationError("CANDIDATE_ACTIVATION_ALREADY_ISSUED") from exc
        except PyMongoError as exc:
            raise CandidateActivationError("CANDIDATE_ACTIVATION_WRITE_UNAVAILABLE") from exc
        return CandidateActivationIssue(challenge_id, expires_at, token)

    def redeem(self, *, token: str, tenant_id: str, candidate_id: str,
               interview_id: str, interview_revision: int,
               access_request_id: str, verified_contact_fingerprint: str,
               session: Any, now: datetime | None = None) -> Mapping[str, object]:
        """Consume only a current matching contact proof; never authenticate by itself.

        Caller must independently perform candidate proof-of-possession,
        credential admission and maker-checker approval. A redeemed challenge
        provides no authorization to update enrollment or consent.
        """
        _tx(session)
        tenant = _identifier(tenant_id, "TENANT")
        candidate = _identifier(candidate_id, "CANDIDATE")
        interview = _identifier(interview_id, "INTERVIEW")
        access = _identifier(access_request_id, "REQUEST")
        if type(interview_revision) is not int or interview_revision < 1:
            raise CandidateActivationError("CANDIDATE_ACTIVATION_REVISION_INVALID")
        if not isinstance(token, str) or len(token) < 32 or len(token) > 512:
            raise CandidateActivationError("CANDIDATE_ACTIVATION_TOKEN_INVALID")
        if (not isinstance(verified_contact_fingerprint, str) or
            len(verified_contact_fingerprint) != 128 or
            any(c not in "0123456789abcdef" for c in verified_contact_fingerprint)):
            raise CandidateActivationError("CANDIDATE_ACTIVATION_CONTACT_PROOF_INVALID")
        instant = _time(now)
        selector = {
            "tenant_id": tenant, "candidate_id": candidate,
            "interview_id": interview, "interview_revision": interview_revision,
            "access_request_id": access, "purpose": PURPOSE,
            "token_sha3_512": _digest(token),
            "contact_fingerprint": verified_contact_fingerprint,
            "state": "ISSUED", "consumed_at": None, "revoked_at": None,
            "expires_at": {"$gt": instant},
        }
        try:
            updated = self.challenges.find_one_and_update(
                selector, {"$set": {"state": "REDEEMED", "consumed_at": instant}},
                return_document=ReturnDocument.AFTER, session=session,
            )
            if updated is None:
                raise CandidateActivationError("CANDIDATE_ACTIVATION_NOT_REDEEMABLE")
            self.events.insert_one({
                "tenant_id": tenant, "challenge_id": updated["challenge_id"],
                "action": "REDEEMED", "occurred_at": instant,
                "source_fingerprint": updated["source_fingerprint"],
            }, session=session)
        except CandidateActivationError:
            raise
        except DuplicateKeyError as exc:
            raise CandidateActivationError("CANDIDATE_ACTIVATION_REPLAY_DENIED") from exc
        except PyMongoError as exc:
            raise CandidateActivationError("CANDIDATE_ACTIVATION_REDEMPTION_UNAVAILABLE") from exc
        return {
            "tenant_id": tenant, "candidate_id": candidate,
            "interview_id": interview,
            "interview_revision": interview_revision,
            "access_request_id": access,
            "challenge_id": updated["challenge_id"],
            "state": "REDEEMED",
            "identity_status": "INDEPENDENT_ADMISSION_REQUIRED",
            "consent_status": "NOT_GRANTED",
            "email_delivery_status": "NOT_INFERRED",
        }


# ARTIFACT: tools/eos/saas/hr/candidate_portal_activation_challenge.py
# VERSION: v1.0.0-HR19-SINGLE-USE-PORTAL-ACTIVATION
# AUTHORITY BOUNDARY: Token redemption alone grants no session, consent or email.
# TENANT POSTURE: Exact tenant and current candidate/interview revision.
# FAIL-CLOSED POSTURE: Digest only, short expiry, atomic CAS and replay denial.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
