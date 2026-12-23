"""TITLE: WILSY EOS immutable interview-round scorecard registry.
VERSION: v1.3.0-HR19-COMPLETED-EVIDENCE-RECONCILIATION
AUTHORITY: WILSY OS Core Governance.
EPITOME: Store one independently verified reviewer rubric per exact interview
    round and approved versioned job-specific scoring policy.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_round_scorecard_registry.py
COLLABORATION / OWNERSHIP: Interview HTTP router, approved assessment plans,
    source interview sessions, KMS-backed applicant evidence and reviewer IAM.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.2.0-HR21-STRUCTURED-OBSERVATION-LEDGER writes criterion-level observations into the immutable V3 ledger, permits no attachment or a fully custody-verified optional attachment, and retains V2 read compatibility.\nHISTORICAL CHANGELOG: v1.1.0-HR19-DUAL-SOURCE-ROUND-PROOF validates every scorecard against its immutable command event on read, page and replay, refusing orphaned or altered source rows.\nHISTORICAL CHANGELOG: v1.0.0-HR19-ROUND-PLAN-BOUND-SCORECARDS creates exact interview
    identity, plan digest, immutable score event, protected evidence reference
    and idempotent tenant-first Mongo persistence without modifying legacy V1.
COMPLIANCE: AGENTS.md; POPIA section 19; Employment Equity Act, WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: No plaintext candidate details, reviewer notes,
    sample answers or protected personal data; linked KMS custody lives elsewhere.
TENANT BOUNDARY: Tenant is mandatory for every read, event, index and replay.
AUTHORITY BOUNDARY: Router independently admits reviewer, current interview,
    approved requisition, frozen plan and actual evidence. Registry does not
    create candidates, appoint reviewers, select or employ.
FINANCIAL AUTHORITY BOUNDARY: No financial execution or offer commitment.
TRANSACTION BOUNDARY: Caller-supplied majority/snapshot Mongo transaction.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import hmac
import json
import re
import secrets
from typing import Any, Mapping

from pymongo import ASCENDING, DESCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

from tools.eos.saas.hr.interview_assessment_plan_registry import (
    COMPETENCIES, InterviewPlanError,
)

VERSION = "v1.3.0-HR19-COMPLETED-EVIDENCE-RECONCILIATION"\nPREVIOUS_VERSION = "v1.2.0-HR21-STRUCTURED-OBSERVATION-LEDGER"
LEGACY_SCHEMA = "wilsy.hr.interview_round_scorecard.v2"
SCHEMA = "wilsy.hr.interview_round_scorecard.v3"
COLLECTION = "wilsy_hr_interview_round_scorecards"
EVENT_COLLECTION = "wilsy_hr_interview_round_scorecard_events"
ID = re.compile(r"^IRS-[A-F0-9]{32}$")
INTERVIEW = re.compile(r"^IVS-[A-F0-9]{32}$")
PLAN = re.compile(r"^IAP-[A-F0-9]{32}$")
EVIDENCE = re.compile(
    r"^candidate-evidence://[A-Za-z0-9][A-Za-z0-9._:-]{0,255}/[A-Za-z0-9][A-Za-z0-9._:-]{0,255}$",
)
HASH = re.compile(r"^[a-f0-9]{128}$")


class InterviewRoundScorecardError(RuntimeError):
    """Stable non-disclosing source-scoring error."""

    def __init__(self, code: str) -> None:
        """Expose structured error without PII."""
        self.code = code
        super().__init__(code)


class InterviewRoundScorecardConflict(InterviewRoundScorecardError):
    """Duplicate reviewer, stale exact round or divergent replay."""


class InterviewRoundScorecardNotFound(InterviewRoundScorecardError):
    """Absent or inaccessible exact tenant/round scorecard."""


def _text(value: object, code: str, maximum: int = 240) -> str:
    """Reject untrusted empty or malformed scope and identity."""
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > maximum:
        raise InterviewRoundScorecardError(code)
    return value


def _num(value: object, code: str) -> int:
    """Require strict positive source revisions, not coerced input."""
    if type(value) is not int or value < 1:
        raise InterviewRoundScorecardError(code)
    return value


def _fingerprint(value: Mapping[str, object]) -> str:
    """Hash canonical semantic source fields for tamper detection."""
    return sha3_512(json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
    ).encode()).hexdigest()


def _clock() -> datetime:
    """Return MongoDB-compatible UTC millisecond source timestamp."""
    instant = datetime.now(timezone.utc)
    return instant.replace(microsecond=(instant.microsecond // 1000) * 1000)


def _scores(raw: object) -> dict[str, int]:
    """Validate the four exact policy-bound numeric competencies."""
    if not isinstance(raw, dict) or set(raw) != set(COMPETENCIES):
        raise InterviewRoundScorecardError("INTERVIEW_ROUND_RUBRIC_INCOMPLETE")
    if any(type(raw[code]) is not int or raw[code] < 1 or raw[code] > 5
           for code in COMPETENCIES):
        raise InterviewRoundScorecardError("INTERVIEW_ROUND_RATING_INVALID")
    return {code: raw[code] for code in COMPETENCIES}


def _observations(raw: object) -> dict[str, str]:
    """Require a concise, job-related factual observation for each rubric criterion."""
    if not isinstance(raw, dict) or set(raw) != set(COMPETENCIES):
        raise InterviewRoundScorecardError("INTERVIEW_ROUND_OBSERVATIONS_INCOMPLETE")
    checked: dict[str, str] = {}
    for code in COMPETENCIES:
        value = raw[code]
        if (not isinstance(value, str) or value != value.strip()
            or len(value) < 20 or len(value) > 2000
            or any(ord(char) < 32 and char not in "\\n\\t" for char in value)):
            raise InterviewRoundScorecardError("INTERVIEW_ROUND_OBSERVATION_INVALID")
        checked[code] = value
    return checked


def _plan(plan: Mapping[str, object], *, tenant: str, requisition: str) -> dict[str, object]:
    """Require exactly approved source-frozen scoring plan as assessment basis."""
    if not isinstance(plan, Mapping):
        raise InterviewRoundScorecardError("INTERVIEW_ROUND_PLAN_REQUIRED")
    if (plan.get("tenant_id") != tenant or plan.get("requisition_id") != requisition
        or plan.get("status") != "APPROVED"
        or not isinstance(plan.get("criteria"), list) or len(plan["criteria"]) != 4
        or not isinstance(plan.get("rubric_fingerprint"), str)
        or HASH.fullmatch(plan["rubric_fingerprint"]) is None
        or not isinstance(plan.get("plan_id"), str)
        or PLAN.fullmatch(plan["plan_id"]) is None):
        raise InterviewRoundScorecardError("INTERVIEW_ROUND_APPROVED_PLAN_REQUIRED")
    if set(x.get("code") for x in plan["criteria"] if isinstance(x,Mapping)) != set(COMPETENCIES):
        raise InterviewRoundScorecardError("INTERVIEW_ROUND_PLAN_CRITERIA_INVALID")
    return {
        "plan_id": plan["plan_id"], "plan_version": _num(
            plan.get("plan_version"), "INTERVIEW_ROUND_PLAN_VERSION_INVALID",
        ), "plan_fingerprint": plan["rubric_fingerprint"],
    }


def _public(row: Mapping[str, object]) -> dict[str, object]:
    """Reject altered source score facts and project a sealed candidate record."""
    legacy = row.get("schema") == LEGACY_SCHEMA
    fields = (
        "tenant_id", "requisition_id", "candidate_id", "candidate_revision",
        "interview_id", "interview_revision", "reviewer_principal_id",
        "plan_id", "plan_version", "plan_fingerprint", "scores",
        *(("evidence_reference", "evidence_fingerprint") if legacy else
          ("observations", "evidence_reference", "evidence_fingerprint")),
        *(("interview_status_at_recording",) if "interview_status_at_recording" in row else ()),
        "scorecard_id", "created_at", "schema", "version", "fingerprint",
    )
    expected_version = (
        "v1.1.0-HR19-DUAL-SOURCE-ROUND-PROOF" if legacy
        else VERSION if "interview_status_at_recording" in row
        else PREVIOUS_VERSION
    )
    if (any(name not in row for name in fields)
        or row.get("schema") not in {SCHEMA, LEGACY_SCHEMA}
        or row.get("version") != expected_version):
        raise InterviewRoundScorecardError("INTERVIEW_ROUND_SOURCE_CORRUPT")
    if not isinstance(row.get("scorecard_id"), str) or ID.fullmatch(row["scorecard_id"]) is None:
        raise InterviewRoundScorecardError("INTERVIEW_ROUND_SOURCE_CORRUPT")
    stamp = row["created_at"]
    if not isinstance(stamp, datetime):
        raise InterviewRoundScorecardError("INTERVIEW_ROUND_TIMESTAMP_CORRUPT")
    at = stamp.replace(tzinfo=timezone.utc) if stamp.tzinfo is None else stamp.astimezone(timezone.utc)
    record = {name: row[name] for name in fields}
    record["scores"] = _scores(record["scores"])
    if not legacy:
        record["observations"] = _observations(record["observations"])
    record["created_at"] = at.isoformat()
    expected = _fingerprint({name: record[name] for name in fields if name != "fingerprint"})
    if not isinstance(record["fingerprint"], str) or not hmac.compare_digest(expected, record["fingerprint"]):
        raise InterviewRoundScorecardError("INTERVIEW_ROUND_FINGERPRINT_MISMATCH")
    return record


class InterviewRoundScorecardRegistry:
    """Own evidence-only assessment records, never implicit reviewer authority."""

    def __init__(self, records: Any, events: Any) -> None:
        """Bind canonical storage without owning an IAM or MongoDB session."""
        if records is None or events is None:
            raise InterviewRoundScorecardError("INTERVIEW_ROUND_SOURCE_UNAVAILABLE")
        self.records, self.events = records, events

    @staticmethod
    def ensure_indexes(records: Any, events: Any) -> None:
        """Enforce unique independent reviewer per session revision, not candidate."""
        try:
            records.create_index(
                [("tenant_id", ASCENDING), ("scorecard_id", ASCENDING)],
                unique=True, name="uq_interview_round_scorecard_identity",
            )
            records.create_index(
                [("tenant_id", ASCENDING), ("interview_id", ASCENDING),
                 ("interview_revision", ASCENDING), ("reviewer_principal_id", ASCENDING)],
                unique=True, name="uq_interview_round_reviewer_revision",
            )
            records.create_index(
                [("tenant_id", ASCENDING), ("candidate_id", ASCENDING),
                 ("created_at", DESCENDING), ("scorecard_id", ASCENDING)],
                name="ix_interview_round_candidate_page",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)],
                unique=True, name="uq_interview_round_idempotency",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("scorecard_id", ASCENDING)],
                unique=True, name="uq_interview_round_event_identity",
            )
        except PyMongoError as error:
            raise InterviewRoundScorecardError("INTERVIEW_ROUND_INDEX_UNAVAILABLE") from error

    def record(
        self, *, tenant_id: str, candidate_id: str, requisition_id: str,
        candidate_revision: int, interview_id: str, interview_revision: int,
        reviewer_principal_id: str, approved_plan: Mapping[str, object],
        scores: dict[str, int], observations: dict[str, str],
        evidence_reference: str | None = None,
        evidence_fingerprint: str | None = None,
        idempotency_key: str, session: object,
        interview_status_at_recording: str = "IN_PROGRESS",
    ) -> dict[str, object]:
        """Persist one approved-plan-bound interview assessment and immutable event.

        The authenticated caller must first validate assigned active reviewer,
        current candidate and interview, approved job plan and protected custody.
        This method intentionally does not use the V1 candidate-revision uniqueness
        which prevents distinct interview rounds within one candidate stage.
        """
        if session is None:
            raise InterviewRoundScorecardError("INTERVIEW_ROUND_TRANSACTION_REQUIRED")
        tenant = _text(tenant_id, "INTERVIEW_ROUND_TENANT_REQUIRED")
        candidate = _text(candidate_id, "INTERVIEW_ROUND_CANDIDATE_REQUIRED")
        requisition = _text(requisition_id, "INTERVIEW_ROUND_REQUISITION_REQUIRED")
        interview = _text(interview_id, "INTERVIEW_ROUND_SESSION_REQUIRED")
        reviewer = _text(reviewer_principal_id, "INTERVIEW_ROUND_REVIEWER_REQUIRED")
        key = _text(idempotency_key, "INTERVIEW_ROUND_IDEMPOTENCY_REQUIRED", 160)
        if INTERVIEW.fullmatch(interview) is None:
            raise InterviewRoundScorecardError("INTERVIEW_ROUND_SESSION_ID_INVALID")
        if (not isinstance(interview_status_at_recording, str)
            or interview_status_at_recording not in {"IN_PROGRESS", "COMPLETED"}):
            raise InterviewRoundScorecardError("INTERVIEW_ROUND_RECORDING_STATUS_INVALID")
        source_plan = _plan(approved_plan, tenant=tenant, requisition=requisition)
        checked_scores = _scores(scores)
        checked_observations = _observations(observations)
        if (evidence_reference is None) != (evidence_fingerprint is None):
            raise InterviewRoundScorecardError("INTERVIEW_ROUND_EVIDENCE_INVALID")
        if evidence_reference is not None and (
            not isinstance(evidence_reference, str) or EVIDENCE.fullmatch(evidence_reference) is None
            or not isinstance(evidence_fingerprint, str) or HASH.fullmatch(evidence_fingerprint) is None
        ):
            raise InterviewRoundScorecardError("INTERVIEW_ROUND_EVIDENCE_INVALID")
        facts = {
            "tenant_id": tenant, "candidate_id": candidate, "requisition_id": requisition,
            "candidate_revision": _num(candidate_revision, "INTERVIEW_ROUND_CANDIDATE_REVISION_INVALID"),
            "interview_id": interview,
            "interview_revision": _num(interview_revision, "INTERVIEW_ROUND_REVISION_INVALID"),
            "reviewer_principal_id": reviewer,
            "interview_status_at_recording": interview_status_at_recording,
            **source_plan,
            "scores": checked_scores, "observations": checked_observations,
            "evidence_reference": evidence_reference,
            "evidence_fingerprint": evidence_fingerprint,
        }
        # Status-at-write is immutable audit provenance, not part of the
        # command's semantic payload. This preserves exact idempotent replay
        # if a successful IN_PROGRESS write is retried after completion.
        digest = _fingerprint({
            name: value for name, value in facts.items()
            if name != "interview_status_at_recording"
        })
        try:
            prior = self.events.find_one(
                {"tenant_id": tenant, "idempotency_key": key}, session=session,
            )
            if prior is not None:
                if prior.get("command_digest") != digest:
                    raise InterviewRoundScorecardConflict("INTERVIEW_ROUND_DIVERGENT_REPLAY")
                current = self.records.find_one(
                    {"tenant_id": tenant, "scorecard_id": prior.get("scorecard_id")},
                    session=session,
                )
                if current is None or current.get("fingerprint") != prior.get("fingerprint"):
                    raise InterviewRoundScorecardError("INTERVIEW_ROUND_REPLAY_SOURCE_MISSING")
                return self._prove_event(current, session)
            identifier = "IRS-" + secrets.token_hex(16).upper()
            now = _clock()
            row = {
                **facts, "scorecard_id": identifier, "created_at": now,
                "schema": SCHEMA, "version": VERSION,
            }
            row["fingerprint"] = _fingerprint({
                **row, "created_at": now.isoformat(),
            })
            self.records.insert_one(dict(row), session=session)
            self.events.insert_one({
                "tenant_id": tenant, "scorecard_id": identifier,
                "candidate_id": candidate, "interview_id": interview,
                "interview_revision": facts["interview_revision"],
                "reviewer_principal_id": reviewer,
                "interview_status_at_recording": interview_status_at_recording,
                "idempotency_key": key, "command_digest": digest,
                "fingerprint": row["fingerprint"], "action": "ROUND_SCORECARD_RECORDED",
                "occurred_at": now, "schema": SCHEMA,
            }, session=session)
            return self._prove_event(row, session)
        except InterviewRoundScorecardError:
            raise
        except DuplicateKeyError as error:
            raise InterviewRoundScorecardConflict("INTERVIEW_ROUND_REVIEWER_ALREADY_SCORED") from error
        except PyMongoError as error:
            raise InterviewRoundScorecardError("INTERVIEW_ROUND_WRITE_UNAVAILABLE") from error

    def _prove_event(self, row: Mapping[str, object], session: object) -> dict[str, object]:
        """Require corresponding immutable command-event receipt for each score read."""
        verified = _public(row)
        event = self.events.find_one({
            "tenant_id": verified["tenant_id"],
            "scorecard_id": verified["scorecard_id"],
        }, session=session)
        if (event is None
            or event.get("action") != "ROUND_SCORECARD_RECORDED"
            or event.get("fingerprint") != verified["fingerprint"]
            or event.get("candidate_id") != verified["candidate_id"]
            or event.get("interview_id") != verified["interview_id"]
            or event.get("interview_revision") != verified["interview_revision"]
            or event.get("reviewer_principal_id") != verified["reviewer_principal_id"]
            or (("interview_status_at_recording" in verified)
                and event.get("interview_status_at_recording") != verified["interview_status_at_recording"])):
            raise InterviewRoundScorecardError("INTERVIEW_ROUND_EVENT_PROOF_INVALID")
        return verified

    def get(
        self, *, tenant_id: str, candidate_id: str,
        scorecard_id: str, session: object,
    ) -> dict[str, object]:
        """Read one immutable verified assessment in exact candidate scope."""
        tenant = _text(tenant_id, "INTERVIEW_ROUND_TENANT_REQUIRED")
        candidate = _text(candidate_id, "INTERVIEW_ROUND_CANDIDATE_REQUIRED")
        identifier = _text(scorecard_id, "INTERVIEW_ROUND_SCORECARD_ID_REQUIRED")
        if session is None or ID.fullmatch(identifier) is None:
            raise InterviewRoundScorecardError("INTERVIEW_ROUND_READ_INVALID")
        try:
            row = self.records.find_one({
                "tenant_id": tenant, "candidate_id": candidate,
                "scorecard_id": identifier,
            }, session=session)
            if row is None:
                raise InterviewRoundScorecardNotFound("INTERVIEW_ROUND_SCORECARD_NOT_FOUND")
            return self._prove_event(row, session)
        except InterviewRoundScorecardError:
            raise
        except PyMongoError as error:
            raise InterviewRoundScorecardError("INTERVIEW_ROUND_READ_UNAVAILABLE") from error

    def list_candidate(
        self, *, tenant_id: str, candidate_id: str,
        limit: int, offset: int, session: object,
    ) -> dict[str, object]:
        """Bound independent interview-round evidence with truthful page metadata."""
        tenant = _text(tenant_id, "INTERVIEW_ROUND_TENANT_REQUIRED")
        candidate = _text(candidate_id, "INTERVIEW_ROUND_CANDIDATE_REQUIRED")
        if (session is None or type(limit) is not int or not 1 <= limit <= 100
            or type(offset) is not int or offset < 0 or offset > 1000000):
            raise InterviewRoundScorecardError("INTERVIEW_ROUND_PAGE_INVALID")
        predicate = {"tenant_id": tenant, "candidate_id": candidate}
        try:
            total = self.records.count_documents(predicate, session=session)
            rows = self.records.find(predicate, {"_id": False}, session=session).sort([
                ("created_at", DESCENDING), ("scorecard_id", ASCENDING),
            ]).skip(offset).limit(limit)
            items = [self._prove_event(row, session) for row in rows]
            return {
                "items": items, "total": total, "limit": limit,
                "offset": offset, "hasMore": offset+len(items) < total,
            }
        except InterviewRoundScorecardError:
            raise
        except PyMongoError as error:
            raise InterviewRoundScorecardError("INTERVIEW_ROUND_PAGE_UNAVAILABLE") from error


# ARTIFACT: tools/eos/saas/hr/interview_round_scorecard_registry.py
# VERSION: v1.2.0-HR21-STRUCTURED-OBSERVATION-LEDGER
# AUTHORITY BOUNDARY: Only caller-authorized, approved-plan panel assessments.
# TENANT POSTURE: Exact tenant+interview+revision reviewer uniqueness and events.
# FAIL-CLOSED POSTURE: No unapproved rubric, counterfeit score or inferred hire.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
