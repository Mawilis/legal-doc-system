"""TITLE: WILSY EOS source-owned candidate portal access request registry.
VERSION: v1.0.0-HR19-CANDIDATE-ACCESS-REQUEST
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Persist only an HR-requested candidate onboarding work item; never
    infer candidate identity enrollment, activation email or interview consent.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_portal_access_registry.py
COLLABORATION / OWNERSHIP: Canonical interview session source, HR IAM,
    independent candidate admission and future dedicated activation worker.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v1.0.0-HR19-CANDIDATE-ACCESS-REQUEST adds majority transaction-scoped
    idempotent candidate access requests, source fingerprints and audit events
    without minting principals, contact consent, tokens or delivery receipts.
COMPLIANCE: AGENTS.md; WILSY-OS-SEMANTIC-STATUS-COLOUR-MANDATE;
    POPIA sections 11, 13 and 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No email, bearer material, applicant names or
    credentials persisted in access work. Access request is NOT a sent email.
TENANT BOUNDARY: Exact tenant/candidate/interview and revision in every read.
AUTHORITY BOUNDARY: EOS router authenticates actor, requisition and interview;
    this registry records only the requested next governed action.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
TRANSACTION BOUNDARY: Caller-owned Mongo snapshot/majority transaction.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json
import secrets
from typing import Any

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

VERSION = "v1.0.0-HR19-CANDIDATE-ACCESS-REQUEST"
COLLECTION = "wilsy_hr_candidate_portal_access_requests"
EVENT_COLLECTION = "wilsy_hr_candidate_portal_access_events"
SCHEMA = "wilsy.hr.candidate_portal_access_request.v1"


class CandidatePortalAccessError(RuntimeError):
    """Stable code-only failure; never contain candidate protected contact."""

    def __init__(self, code: str) -> None:
        """Store a bounded non-sensitive registry classification."""
        self.code = code
        super().__init__(code)


class CandidatePortalAccessConflict(CandidatePortalAccessError):
    """Source changed or an idempotent command fingerprint diverged."""


def _exact(value: object, label: str) -> str:
    """Require an opaque non-empty authority selector without canonicalization."""
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > 240:
        raise CandidatePortalAccessError("CANDIDATE_ACCESS_" + label + "_INVALID")
    return value


def _digest(value: dict[str, object]) -> str:
    """Fingerprint the complete scoped command using canonical SHA3-512."""
    return sha3_512(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _public(row: dict[str, Any]) -> dict[str, object]:
    """Return a strict contact-free projection; an HR request is never a send."""
    if row.get("schema") != SCHEMA or row.get("status") != "REQUESTED":
        raise CandidatePortalAccessError("CANDIDATE_ACCESS_SOURCE_CORRUPT")
    return {
        "tenant_id": row["tenant_id"],
        "candidate_id": row["candidate_id"],
        "interview_id": row["interview_id"],
        "interview_revision": row["interview_revision"],
        "request_id": row["request_id"],
        "status": "REQUESTED",
        "actor_principal_id": row["actor_principal_id"],
        "activation_email_status": "NOT_ISSUED",
        "identity_status": "INDEPENDENT_ENROLLMENT_REQUIRED",
        "requested_at": row["requested_at"].replace(
            tzinfo=timezone.utc,
        ).isoformat() if row["requested_at"].tzinfo is None else row["requested_at"].astimezone(
            timezone.utc,
        ).isoformat(),
    }


class CandidatePortalAccessRegistry:
    """Own pending onboarding work, not activation identities or SES provider state."""

    def __init__(self, requests: Any, events: Any) -> None:
        """Bind caller-owned exact-tenant Mongo collections."""
        if requests is None or events is None:
            raise CandidatePortalAccessError("CANDIDATE_ACCESS_COLLECTION_UNAVAILABLE")
        self.requests, self.events = requests, events

    @staticmethod
    def ensure_indexes(requests: Any, events: Any) -> None:
        """Create unique current-revision request and event replay constraints."""
        requests.create_index(
            [("tenant_id", ASCENDING), ("candidate_id", ASCENDING),
             ("interview_id", ASCENDING), ("interview_revision", ASCENDING)],
            unique=True, name="uq_candidate_access_interview_revision",
        )
        events.create_index(
            [("tenant_id", ASCENDING), ("actor_principal_id", ASCENDING),
             ("idempotency_key", ASCENDING)],
            unique=True, name="uq_candidate_access_command_replay",
        )

    def get(
        self, *, tenant_id: str, candidate_id: str,
        interview_id: str, interview_revision: int, session: Any,
    ) -> dict[str, object] | None:
        """Read an exact current source request; never widen candidate scope."""
        tenant = _exact(tenant_id, "TENANT")
        candidate = _exact(candidate_id, "CANDIDATE")
        interview = _exact(interview_id, "INTERVIEW")
        if type(interview_revision) is not int or interview_revision < 1:
            raise CandidatePortalAccessError("CANDIDATE_ACCESS_REVISION_INVALID")
        if session is None:
            raise CandidatePortalAccessError("CANDIDATE_ACCESS_TRANSACTION_REQUIRED")
        try:
            row = self.requests.find_one({
                "tenant_id": tenant, "candidate_id": candidate,
                "interview_id": interview, "interview_revision": interview_revision,
            }, session=session)
        except PyMongoError as error:
            raise CandidatePortalAccessError("CANDIDATE_ACCESS_READ_UNAVAILABLE") from error
        return _public(row) if isinstance(row, dict) else None

    def request(
        self, *, tenant_id: str, candidate_id: str,
        interview_id: str, interview_revision: int, source_fingerprint: str,
        actor_principal_id: str, idempotency_key: str, session: Any,
    ) -> dict[str, object]:
        """Persist one HR work request only; enforce exact durable replay.

        This method intentionally does not issue, generate or dispatch activation
        credentials or invitation links. The independently authorized identity
        and sender workflows must run later and prove their own source truth.
        """
        tenant = _exact(tenant_id, "TENANT")
        candidate = _exact(candidate_id, "CANDIDATE")
        interview = _exact(interview_id, "INTERVIEW")
        actor = _exact(actor_principal_id, "ACTOR")
        key = _exact(idempotency_key, "IDEMPOTENCY_KEY")
        if len(key) > 160:
            raise CandidatePortalAccessError("CANDIDATE_ACCESS_IDEMPOTENCY_KEY_INVALID")
        if type(interview_revision) is not int or interview_revision < 1:
            raise CandidatePortalAccessError("CANDIDATE_ACCESS_REVISION_INVALID")
        if (not isinstance(source_fingerprint, str) or len(source_fingerprint) != 128
            or any(c not in "0123456789abcdef" for c in source_fingerprint)):
            raise CandidatePortalAccessError("CANDIDATE_ACCESS_SOURCE_PROOF_INVALID")
        if session is None:
            raise CandidatePortalAccessError("CANDIDATE_ACCESS_TRANSACTION_REQUIRED")
        payload = {
            "tenant_id": tenant, "candidate_id": candidate,
            "interview_id": interview, "interview_revision": interview_revision,
            "actor_principal_id": actor, "source_fingerprint": source_fingerprint,
        }
        fingerprint = _digest(payload)
        try:
            old = self.events.find_one({
                "tenant_id": tenant, "actor_principal_id": actor,
                "idempotency_key": key,
            }, session=session)
            if old is not None:
                if old.get("fingerprint") != fingerprint:
                    raise CandidatePortalAccessConflict("CANDIDATE_ACCESS_REPLAY_CONFLICT")
                existing = self.requests.find_one({
                    "tenant_id": tenant, "candidate_id": candidate,
                    "interview_id": interview, "interview_revision": interview_revision,
                }, session=session)
                if existing is None or existing.get("request_id") != old.get("request_id"):
                    raise CandidatePortalAccessConflict("CANDIDATE_ACCESS_REPLAY_SOURCE_MISSING")
                return _public(existing)
            current = self.requests.find_one({
                "tenant_id": tenant, "candidate_id": candidate,
                "interview_id": interview, "interview_revision": interview_revision,
            }, session=session)
            if current is not None:
                raise CandidatePortalAccessConflict("CANDIDATE_ACCESS_ALREADY_REQUESTED")
            now = datetime.now(timezone.utc).replace(
                microsecond=(datetime.now(timezone.utc).microsecond // 1000) * 1000,
            )
            record = {
                **payload, "fingerprint": fingerprint,
                "request_id": "CPA-" + secrets.token_hex(16).upper(),
                "status": "REQUESTED", "schema": SCHEMA, "version": VERSION,
                "requested_at": now,
            }
            self.requests.insert_one(dict(record), session=session)
            self.events.insert_one({
                "tenant_id": tenant, "actor_principal_id": actor,
                "idempotency_key": key, "fingerprint": fingerprint,
                "request_id": record["request_id"], "action": "REQUEST",
                "occurred_at": now, "schema": SCHEMA,
            }, session=session)
            return _public(record)
        except CandidatePortalAccessError:
            raise
        except DuplicateKeyError as error:
            raise CandidatePortalAccessConflict("CANDIDATE_ACCESS_CONCURRENT_REQUEST") from error
        except PyMongoError as error:
            raise CandidatePortalAccessError("CANDIDATE_ACCESS_WRITE_UNAVAILABLE") from error


# ARTIFACT: tools/eos/saas/hr/candidate_portal_access_registry.py
# VERSION: v1.0.0-HR19-CANDIDATE-ACCESS-REQUEST
# AUTHORITY BOUNDARY: HR request is not identity enrollment, activation or email.
# TENANT POSTURE: Exact tenant candidate interview and source revision.
# FAIL-CLOSED POSTURE: No source-currentness bypass, no invented delivery.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
