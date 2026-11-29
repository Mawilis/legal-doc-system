"""TITLE: WILSY EOS immutable candidate interview scorecard registry.
VERSION: v1.2.0-BOUNDED-SCORECARD-PAGES
AUTHORITY: WILSY OS Core Governance.
EPITOME: Persist rubric-bound numeric interview assessments against an existing
         exact-tenant candidate with immutable event evidence and safe readback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_scorecard_registry.py
COLLABORATION / OWNERSHIP: Hiring lifecycle router admits authorized actors,
    checks candidate stage/revision and verified candidate evidence in the same
    MongoDB transaction; this registry owns scorecard persistence only.
CERTIFICATION / UPDATE DATE: 2026-11-29.
CHANGELOG:
  v1.2.0-BOUNDED-SCORECARD-PAGES — Adds deterministic tenant-first paginated reads and direct immutable scorecard lookup to prevent page-local results masquerading as complete history.
  v1.1.0-MONGO-TIMESTAMP-FINGERPRINT — Normalizes event time to MongoDB millisecond storage precision before fingerprinting so durable readback remains cryptographically consistent.
  v1.0.0-HR09-IMMUTABLE-SCORECARDS — Adds non-narrative rubric scores, source
  revision binding, exact-tenant immutable events and replay reconciliation.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No applicant names, contacts, free-text reviewer
    notes or identity documents in scorecards; evidence lives in the existing
    KMS-backed candidate evidence custody plane.
TENANT BOUNDARY: Every write, lookup and replay includes authenticated tenant.
AUTHORITY BOUNDARY: Router owns IAM and candidate-stage checks. Assessment
    is informational evidence, not a hiring decision or admission command.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, settlement or entitlement.
TRANSACTION BOUNDARY: Caller supplies the MongoDB snapshot transaction; no
    implicit sessions or out-of-transaction background writes.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import hmac
import json
import re
import secrets
from typing import Any, Mapping

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

VERSION = "v1.2.0-BOUNDED-SCORECARD-PAGES"
COLLECTION = "wilsy_hr_interview_scorecards"
EVENT_COLLECTION = "wilsy_hr_interview_scorecard_events"
SCHEMA = "wilsy.hr.interview_scorecard.v1"
_RUBRIC = ("role_competence", "problem_solving", "communication", "professional_conduct")
_SCORECARD_ID = re.compile(r"^ISC-[A-F0-9]{32}$")
_DIGEST = re.compile(r"^[a-f0-9]{128}$")
_EVIDENCE = re.compile(r"^candidate-evidence://[A-Za-z0-9][A-Za-z0-9._:-]{0,255}/[A-Za-z0-9][A-Za-z0-9._:-]{0,255}$")


class InterviewScorecardError(RuntimeError):
    """Stable non-personal-data contract error."""

    def __init__(self, code: str) -> None:
        """Expose only a code without applicant or interview content."""
        self.code = code
        super().__init__(code)


class InterviewScorecardConflict(InterviewScorecardError):
    """Reject divergent commands or duplicate reviewer/revision assessments."""


class InterviewScorecardNotFound(InterviewScorecardError):
    """Hide unauthorized or absent scorecard identity behind one code."""


def _scope(value: object, code: str) -> str:
    """Require canonical, nonempty authority identity."""
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > 240:
        raise InterviewScorecardError(code)
    return value


def _tx(session: object) -> object:
    """Disallow unowned transaction work."""
    if session is None:
        raise InterviewScorecardError("INTERVIEW_TRANSACTION_REQUIRED")
    return session


def _canonical(payload: Mapping[str, object]) -> bytes:
    """Canonical JSON bytes for immutable assessment fingerprinting."""
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _validate_scores(scores: object) -> dict[str, int]:
    """Permit only complete rubric scores, never unencrypted comments."""
    if not isinstance(scores, dict) or set(scores) != set(_RUBRIC):
        raise InterviewScorecardError("INTERVIEW_RUBRIC_INCOMPLETE")
    if any(type(scores[field]) is not int or not 1 <= scores[field] <= 5 for field in _RUBRIC):
        raise InterviewScorecardError("INTERVIEW_RUBRIC_SCORE_INVALID")
    return {field: scores[field] for field in _RUBRIC}


class InterviewScorecardRegistry:
    """Tenant-scoped, immutable, one-reviewer-per-candidate-revision evidence.

    A scorecard can never change candidate stage or decide an offer. The caller
    must separately authenticate the reviewer and verify evidence custody.
    """

    __slots__ = ("_records", "_events")

    def __init__(self, records: Any, events: Any) -> None:
        """Bind existing collections without changing transaction ownership."""
        if records is None or events is None:
            raise InterviewScorecardError("INTERVIEW_DEPENDENCY_UNAVAILABLE")
        self._records = records
        self._events = events

    @staticmethod
    def ensure_indexes(records: Any, events: Any) -> None:
        """Create tenant-first uniqueness for exact revision and replay."""
        try:
            records.create_index(
                [("tenant_id", ASCENDING), ("scorecard_id", ASCENDING)],
                unique=True, name="uq_interview_scorecard_scope",
            )
            records.create_index(
                [("tenant_id", ASCENDING), ("candidate_id", ASCENDING),
                 ("candidate_revision", ASCENDING), ("reviewer_principal_id", ASCENDING)],
                unique=True, name="uq_interview_reviewer_candidate_revision",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)],
                unique=True, name="uq_interview_scorecard_idempotency",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("scorecard_id", ASCENDING)],
                unique=True, name="uq_interview_scorecard_event",
            )
        except PyMongoError as error:
            raise InterviewScorecardError("INTERVIEW_INDEX_UNAVAILABLE") from error

    def record(
        self, *, tenant_id: str, candidate_id: str, candidate_revision: int,
        reviewer_principal_id: str, idempotency_key: str, scores: dict[str, int],
        evidence_reference: str, evidence_fingerprint: str, session: object,
    ) -> dict[str, object]:
        """Persist one immutable interview assessment and its event atomically.

        Exact same-key payload replay returns the original certified record.
        Distinct payload or actor for the same key rejects. A second review by
        the same reviewer for the same candidate revision also rejects; later
        assessments require a new, authorized candidate revision.
        """
        tx = _tx(session)
        tenant = _scope(tenant_id, "INTERVIEW_TENANT_INVALID")
        candidate = _scope(candidate_id, "INTERVIEW_CANDIDATE_INVALID")
        reviewer = _scope(reviewer_principal_id, "INTERVIEW_REVIEWER_INVALID")
        key = _scope(idempotency_key, "INTERVIEW_IDEMPOTENCY_KEY_INVALID")
        if type(candidate_revision) is not int or candidate_revision < 1:
            raise InterviewScorecardError("INTERVIEW_CANDIDATE_REVISION_INVALID")
        validated = _validate_scores(scores)
        if not isinstance(evidence_reference, str) or _EVIDENCE.fullmatch(evidence_reference) is None:
            raise InterviewScorecardError("INTERVIEW_EVIDENCE_REFERENCE_INVALID")
        if not isinstance(evidence_fingerprint, str) or _DIGEST.fullmatch(evidence_fingerprint) is None:
            raise InterviewScorecardError("INTERVIEW_EVIDENCE_DIGEST_INVALID")
        semantic = {
            "tenant_id": tenant, "candidate_id": candidate,
            "candidate_revision": candidate_revision, "reviewer_principal_id": reviewer,
            "rubric": "WILSY-INTERVIEW-RUBRIC/V1", "scores": validated,
            "evidence_reference": evidence_reference,
            "evidence_fingerprint": evidence_fingerprint,
        }
        semantic_digest = sha3_512(_canonical(semantic)).hexdigest()
        try:
            prior = self._events.find_one(
                {"tenant_id": tenant, "idempotency_key": key}, session=tx,
            )
            if prior is not None:
                if (
                    prior.get("semantic_digest") != semantic_digest
                    or prior.get("reviewer_principal_id") != reviewer
                    or prior.get("candidate_id") != candidate
                ):
                    raise InterviewScorecardConflict("INTERVIEW_DIVERGENT_REPLAY")
                original = self._records.find_one(
                    {"tenant_id": tenant, "scorecard_id": prior.get("scorecard_id")},
                    session=tx,
                )
                if original is None or original.get("fingerprint") != prior.get("fingerprint"):
                    raise InterviewScorecardError("INTERVIEW_EVENT_INCONSISTENT")
                original.pop("_id", None)
                return self._verify(original)
            scorecard_id = "ISC-" + secrets.token_hex(16).upper()
            source_now = datetime.now(timezone.utc)
            occurred_at = source_now.replace(microsecond=(source_now.microsecond // 1000) * 1000)
            record = {
                **semantic, "scorecard_id": scorecard_id,
                "created_at": occurred_at, "schema": SCHEMA, "version": VERSION,
                "semantic_digest": semantic_digest,
            }
            record["fingerprint"] = sha3_512(_canonical({
                **record, "created_at": occurred_at.isoformat(),
            })).hexdigest()
            self._records.insert_one(dict(record), session=tx)
            self._events.insert_one({
                "tenant_id": tenant, "scorecard_id": scorecard_id,
                "candidate_id": candidate, "candidate_revision": candidate_revision,
                "reviewer_principal_id": reviewer, "idempotency_key": key,
                "semantic_digest": semantic_digest, "fingerprint": record["fingerprint"],
                "action": "INTERVIEW_SCORECARD_RECORDED", "occurred_at": occurred_at,
                "schema": SCHEMA,
            }, session=tx)
            return self._verify(record)
        except InterviewScorecardError:
            raise
        except DuplicateKeyError as error:
            raise InterviewScorecardConflict("INTERVIEW_REVIEWER_ALREADY_RECORDED") from error
        except PyMongoError as error:
            raise InterviewScorecardError("INTERVIEW_WRITE_UNAVAILABLE") from error

    @staticmethod
    def _verify(row: dict[str, Any]) -> dict[str, object]:
        """Reject malformed or tampered source rows before any projection."""
        if not isinstance(row, dict) or set(row) != {
            "tenant_id", "candidate_id", "candidate_revision", "reviewer_principal_id",
            "rubric", "scores", "evidence_reference", "evidence_fingerprint",
            "scorecard_id", "created_at", "schema", "version", "semantic_digest",
            "fingerprint",
        } or row.get("schema") != SCHEMA or row.get("version") != VERSION:
            raise InterviewScorecardError("INTERVIEW_RECORD_CORRUPT")
        if not isinstance(row.get("scorecard_id"), str) or _SCORECARD_ID.fullmatch(row["scorecard_id"]) is None:
            raise InterviewScorecardError("INTERVIEW_RECORD_CORRUPT")
        if not isinstance(row.get("created_at"), datetime):
            raise InterviewScorecardError("INTERVIEW_RECORD_CORRUPT")
        created = row["created_at"]
        if created.tzinfo is None:
            # MongoDB returns naive UTC datetimes by default. Interpret only
            # the verified stored UTC timestamp, never a local wall clock.
            created = created.replace(tzinfo=timezone.utc)
        values = {k: v for k, v in row.items() if k != "fingerprint"}
        values["created_at"] = created.isoformat()
        actual = sha3_512(_canonical(values)).hexdigest()
        if not isinstance(row.get("fingerprint"), str) or not hmac.compare_digest(row["fingerprint"], actual):
            raise InterviewScorecardError("INTERVIEW_RECORD_FINGERPRINT_MISMATCH")
        _validate_scores(row["scores"])
        return {**row, "created_at": created.isoformat()}

    def get(
        self, *, tenant_id: str, candidate_id: str, scorecard_id: str,
        session: object,
    ) -> dict[str, object]:
        """Verify one immutable scorecard by exact tenant, candidate and ID."""
        tx = _tx(session)
        tenant = _scope(tenant_id, "INTERVIEW_TENANT_INVALID")
        candidate = _scope(candidate_id, "INTERVIEW_CANDIDATE_INVALID")
        identifier = _scope(scorecard_id, "INTERVIEW_SCORECARD_ID_INVALID")
        if _SCORECARD_ID.fullmatch(identifier) is None:
            raise InterviewScorecardError("INTERVIEW_SCORECARD_ID_INVALID")
        try:
            row = self._records.find_one(
                {"tenant_id": tenant, "candidate_id": candidate, "scorecard_id": identifier},
                session=tx,
            )
        except PyMongoError as error:
            raise InterviewScorecardError("INTERVIEW_READ_UNAVAILABLE") from error
        if row is None:
            raise InterviewScorecardNotFound("INTERVIEW_SCORECARD_NOT_FOUND")
        row.pop("_id", None)
        return self._verify(row)

    def list_candidate(
        self, *, tenant_id: str, candidate_id: str, limit: int, offset: int,
        session: object,
    ) -> tuple[list[dict[str, object]], int]:
        """Return snapshot-consistent bounded pages and authoritative total."""
        tx = _tx(session)
        tenant = _scope(tenant_id, "INTERVIEW_TENANT_INVALID")
        candidate = _scope(candidate_id, "INTERVIEW_CANDIDATE_INVALID")
        if type(limit) is not int or not 1 <= limit <= 100:
            raise InterviewScorecardError("INTERVIEW_PAGE_LIMIT_INVALID")
        if type(offset) is not int or not 0 <= offset <= 1_000_000:
            raise InterviewScorecardError("INTERVIEW_PAGE_OFFSET_INVALID")
        scope = {"tenant_id": tenant, "candidate_id": candidate}
        try:
            total = self._records.count_documents(scope, session=tx)
            rows = list(self._records.find(
                scope, projection={"_id": False}, session=tx,
            ).sort([("created_at", ASCENDING), ("scorecard_id", ASCENDING)]).skip(offset).limit(limit))
        except PyMongoError as error:
            raise InterviewScorecardError("INTERVIEW_READ_UNAVAILABLE") from error
        return [self._verify(row) for row in rows], total


__all__ = [
    "VERSION", "COLLECTION", "EVENT_COLLECTION", "InterviewScorecardRegistry",
    "InterviewScorecardError", "InterviewScorecardConflict", "InterviewScorecardNotFound",
]


# ARTIFACT: tools/eos/saas/hr/interview_scorecard_registry.py
# VERSION: v1.2.0-BOUNDED-SCORECARD-PAGES
# AUTHORITY BOUNDARY: Router authenticates actor, verifies candidate stage and evidence.
# TENANT POSTURE: Tenant-first immutable registry, event and idempotency predicates.
# FAIL-CLOSED POSTURE: Missing scope, evidence, payload integrity, and replays reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS only; no financial mutation.
# END OF WILSY OS SOVEREIGN ARTIFACT
