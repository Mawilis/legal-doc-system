"""TITLE: WILSY EOS pre-offer candidate interview contact consent registry.
VERSION: v1.0.0-HR19-IDENTITY-BOUND-CONTACT-CONSENT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Persist explicit interview-notice consent from an independently admitted
    exact-tenant candidate portal principal, with revocation and durable proof.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_contact_consent_registry.py
COLLABORATION / OWNERSHIP: Authenticated candidate-only portal and HR19
    invitation composer; candidate identity enrollment owned separately.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR19-IDENTITY-BOUND-CONTACT-CONSENT introduces tenant/candidate/
    principal-source bound opt-in, explicit revocation and atomic immutable events.
COMPLIANCE: AGENTS.md; POPIA sections 11, 13, 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No email, phone, plaintext identity or token recorded.
TENANT BOUNDARY: Every event and read scoped to one tenant, candidate and principal.
AUTHORITY BOUNDARY: Caller must authenticate the separate CANDIDATE portal
    session and verify independently governed active enrollment. HR browser
    users cannot consent on behalf of applicants.
FINANCIAL AUTHORITY BOUNDARY: No offer, employee or payment authority.
TRANSACTION BOUNDARY: Caller owns majority snapshot transaction.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json
import secrets
from typing import Any

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

VERSION = "v1.0.0-HR19-IDENTITY-BOUND-CONTACT-CONSENT"
COLLECTION = "wilsy_hr_interview_contact_consents"
EVENT_COLLECTION = "wilsy_hr_interview_contact_consent_events"
SCHEMA = "wilsy.hr.interview_contact_consent.v1"


class InterviewConsentError(RuntimeError):
    """Stable contact consent source error with no applicant personal data."""

    def __init__(self, code: str) -> None:
        """Avoid exposing contact details and candidate subject information."""
        self.code = code
        super().__init__(code)


class InterviewConsentConflict(InterviewConsentError):
    """Consent source/revision/replay conflict without implicit preference change."""


def _scope(value: object, code: str) -> str:
    """Validate the exact immutable identity or authority reference."""
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > 240:
        raise InterviewConsentError(code)
    return value


def _now() -> datetime:
    """Return MongoDB millisecond-preserving UTC timestamp."""
    observed = datetime.now(timezone.utc)
    return observed.replace(microsecond=(observed.microsecond//1000)*1000)


def _public(row: dict[str, object]) -> dict[str, object]:
    """Return safe source receipt without Mongo internal fields."""
    fields = (
        "tenant_id", "candidate_id", "principal_id", "status", "revision",
        "consent_reference", "source_subject_sha3_512", "recorded_at",
        "schema", "version",
    )
    if any(x not in row for x in fields) or row["schema"] != SCHEMA:
        raise InterviewConsentError("INTERVIEW_CONSENT_SOURCE_CORRUPT")
    result = {x: row[x] for x in fields}
    stamp = result["recorded_at"]
    if not isinstance(stamp, datetime):
        raise InterviewConsentError("INTERVIEW_CONSENT_TIME_CORRUPT")
    result["recorded_at"] = (stamp.replace(tzinfo=timezone.utc)
        if stamp.tzinfo is None else stamp.astimezone(timezone.utc)).isoformat()
    return result


class InterviewContactConsentRegistry:
    """Store explicit candidate-only consent, never infer it from applicant intake.

    A contact address is a protected identity field, not proof of permission
    to dispatch an interview invitation. Consent is current only when source
    status is OPTED_IN and independently verified candidate identity persists.
    """

    def __init__(self, current: Any, events: Any) -> None:
        """Bind isolated exact-tenant canonical Mongo collections."""
        if current is None or events is None:
            raise InterviewConsentError("INTERVIEW_CONSENT_SOURCE_UNAVAILABLE")
        self.current, self.events = current, events

    @staticmethod
    def ensure_indexes(current: Any, events: Any) -> None:
        """Index one current source per exact candidate and unique command replay."""
        try:
            current.create_index(
                [("tenant_id", ASCENDING), ("candidate_id", ASCENDING)],
                unique=True, name="uq_hr19_interview_consent_candidate",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)],
                unique=True, name="uq_hr19_interview_consent_command",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("candidate_id", ASCENDING),
                 ("revision", ASCENDING)], unique=True,
                name="uq_hr19_interview_consent_revision",
            )
        except PyMongoError as error:
            raise InterviewConsentError("INTERVIEW_CONSENT_INDEX_UNAVAILABLE") from error

    def record(
        self, *, tenant_id: str, candidate_id: str, principal_id: str,
        source_subject_sha3_512: str, expected_revision: int | None,
        consent: bool, idempotency_key: str, session: object,
    ) -> dict[str, object]:
        """Persist a candidate-authored opt-in or revocation, never HR consent.

        The caller MUST independently verify current candidate portal identity
        with an approved issuer/subject binding before calling this method.
        """
        if session is None:
            raise InterviewConsentError("INTERVIEW_CONSENT_TRANSACTION_REQUIRED")
        tenant = _scope(tenant_id, "INTERVIEW_CONSENT_TENANT_INVALID")
        candidate = _scope(candidate_id, "INTERVIEW_CONSENT_CANDIDATE_INVALID")
        principal = _scope(principal_id, "INTERVIEW_CONSENT_PRINCIPAL_INVALID")
        key = _scope(idempotency_key, "INTERVIEW_CONSENT_IDEMPOTENCY_INVALID")
        if (not isinstance(source_subject_sha3_512, str)
            or len(source_subject_sha3_512) != 128
            or any(c not in "0123456789abcdef" for c in source_subject_sha3_512)):
            raise InterviewConsentError("INTERVIEW_CONSENT_SUBJECT_DIGEST_INVALID")
        if type(consent) is not bool or (expected_revision is not None
            and (type(expected_revision) is not int or expected_revision < 1)):
            raise InterviewConsentError("INTERVIEW_CONSENT_REVISION_INVALID")
        digest = sha3_512(json.dumps({
            "tenant_id": tenant, "candidate_id": candidate, "principal_id": principal,
            "subject": source_subject_sha3_512, "expected_revision": expected_revision,
            "consent": consent,
        },sort_keys=True,separators=(",", ":")).encode()).hexdigest()
        try:
            prior = self.events.find_one({
                "tenant_id": tenant,"idempotency_key": key,
            },session=session)
            if prior is not None:
                if prior.get("fingerprint") != digest or not isinstance(prior.get("receipt"),dict):
                    raise InterviewConsentConflict("INTERVIEW_CONSENT_DIVERGENT_REPLAY")
                return dict(prior["receipt"])
            existing = self.current.find_one({
                "tenant_id": tenant,"candidate_id": candidate,
            },session=session)
            if existing is None:
                if expected_revision is not None or not consent:
                    raise InterviewConsentConflict("INTERVIEW_CONSENT_NO_ACTIVE_SOURCE")
                version = 1
                consent_reference = "ICS-" + secrets.token_hex(16).upper()
            else:
                if existing.get("revision") != expected_revision:
                    raise InterviewConsentConflict("INTERVIEW_CONSENT_STALE_REVISION")
                if (existing.get("principal_id") != principal
                    or existing.get("source_subject_sha3_512") != source_subject_sha3_512):
                    raise InterviewConsentConflict("INTERVIEW_CONSENT_IDENTITY_CHANGED")
                if (existing.get("status") == "OPTED_IN") == consent:
                    raise InterviewConsentConflict("INTERVIEW_CONSENT_NO_CHANGE")
                version = expected_revision+1
                consent_reference = existing["consent_reference"]
            record = {
                "tenant_id": tenant,"candidate_id": candidate,"principal_id": principal,
                "status": "OPTED_IN" if consent else "WITHDRAWN","revision": version,
                "consent_reference": consent_reference,
                "source_subject_sha3_512": source_subject_sha3_512,
                "recorded_at": _now(),"schema": SCHEMA,"version": VERSION,
            }
            if existing is None:
                self.current.insert_one(dict(record),session=session)
            else:
                result = self.current.update_one({
                    "tenant_id": tenant,"candidate_id": candidate,
                    "principal_id": principal,"revision": expected_revision,
                },{"$set":record},session=session)
                if result.matched_count!=1:
                    raise InterviewConsentConflict("INTERVIEW_CONSENT_CONCURRENT_CHANGE")
            receipt = _public(record)
            self.events.insert_one({
                "tenant_id": tenant,"candidate_id": candidate,
                "idempotency_key": key,"revision": version,
                "fingerprint": digest,"receipt": receipt,
                "action": "OPT_IN" if consent else "WITHDRAW",
                "occurred_at": record["recorded_at"],"schema": SCHEMA,
            },session=session)
            return receipt
        except InterviewConsentError:
            raise
        except DuplicateKeyError as error:
            raise InterviewConsentConflict("INTERVIEW_CONSENT_UNIQUE_CONFLICT") from error
        except PyMongoError as error:
            raise InterviewConsentError("INTERVIEW_CONSENT_WRITE_UNAVAILABLE") from error

    def get(self, *, tenant_id: str, candidate_id: str, session: object) -> dict[str, object] | None:
        """Read actual consent only within the exact tenant and candidate scope."""
        tenant = _scope(tenant_id,"INTERVIEW_CONSENT_TENANT_INVALID")
        candidate = _scope(candidate_id,"INTERVIEW_CONSENT_CANDIDATE_INVALID")
        if session is None:
            raise InterviewConsentError("INTERVIEW_CONSENT_TRANSACTION_REQUIRED")
        try:
            result = self.current.find_one({
                "tenant_id": tenant,"candidate_id": candidate,
            },session=session)
        except PyMongoError as error:
            raise InterviewConsentError("INTERVIEW_CONSENT_READ_UNAVAILABLE") from error
        return _public(result) if result is not None else None


# ARTIFACT: tools/eos/saas/hr/interview_contact_consent_registry.py
# VERSION: v1.0.0-HR19-IDENTITY-BOUND-CONTACT-CONSENT
# AUTHORITY BOUNDARY: Candidate-only consent; no send or identity proof claim.
# TENANT POSTURE: Exact tenant candidate principal and revision.
# FAIL-CLOSED POSTURE: No consent inferred from contact custody or HR assertions.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
