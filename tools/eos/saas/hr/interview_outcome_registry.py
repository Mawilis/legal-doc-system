"""TITLE: WILSY EOS independent interview recommendations and selection ledger.
VERSION: v1.4.0-REFERENCE-EVIDENCE-BOUND-SELECTION
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Persist scorecard-bound independent reviewer recommendations and a
    separate maker-checker selection verdict without advancing candidates.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_outcome_registry.py
COLLABORATION / OWNERSHIP: Authenticated interview HTTP router, scorecard registry,
    canonical candidate stage transition and offer admission.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.4.0-REFERENCE-EVIDENCE-BOUND-SELECTION binds every HR Director selection receipt to the exact current reference-check evidence reference and SHA3-512 fingerprint; legacy decisions remain readable but cannot authorize a later candidate-stage transition without that binding.
CHANGELOG: v1.3.0-HR-GOVERNANCE-AWARE-SELECTION records the verified tenant office-holder basis for each selection, permits a sole active HR Director to decide despite reviewer/creator overlap, preserves strict distinct-person checking when multiple directors hold office, and keeps historical v1 decisions readable.
CHANGELOG: v1.2.0-HR19-DECISION-INTEGRITY-READBACK recalculates selection and reviewer semantic fingerprints, verifies immutable source events, and rejects tampered or incomplete readback.
HISTORICAL CHANGELOG: v1.1.0-HR19-SCORECARD-NONREUSE makes each immutable scorecard belong to one exact-tenant interview recommendation, preventing recycling a prior interview assessment.
HISTORICAL CHANGELOG: v1.0.0-HR19-SEPARATED-OUTCOMES defines tenant/revision-bound
    reviewer and selector evidence, immutable decisions, source fingerprint,
    reviewer disagreement and cross-principal maker-checker enforcement.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No applicant PII, free-text notes, panel profile
    or raw interview recordings; reason identifiers only.
TENANT BOUNDARY: All writes, queries, replay and evidence are exact tenant.
AUTHORITY BOUNDARY: Router must verify current principal IAM, active interview,
    approved requisition, scorecard digest and candidate revision. Registry never
    selects a candidate, approves an offer, grants employment or assigns a role.
FINANCIAL AUTHORITY BOUNDARY: No financial approval; Kennel EOS exclusive.
TRANSACTION BOUNDARY: Caller owns the majority/snapshot Mongo transaction.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import hmac
import json
import secrets
from typing import Any, Mapping

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

VERSION = "v1.4.0-REFERENCE-EVIDENCE-BOUND-SELECTION"
LEGACY_VERSION = "v1.2.0-HR19-DECISION-INTEGRITY-READBACK"
PREVIOUS_VERSION = "v1.3.0-HR-GOVERNANCE-AWARE-SELECTION"
REVIEW_COLLECTION = "wilsy_hr_interview_recommendations"
SELECTION_COLLECTION = "wilsy_hr_interview_selection_decisions"
EVENT_COLLECTION = "wilsy_hr_interview_outcome_events"
SCHEMA = "wilsy.hr.interview_outcome.v2"
LEGACY_SCHEMA = "wilsy.hr.interview_outcome.v1"
_RECOMMENDATIONS = frozenset(("ADVANCE", "HOLD", "DECLINE"))
_SELECTIONS = frozenset(("APPROVE", "REJECT"))
_HASH = "0123456789abcdef"


class InterviewOutcomeError(RuntimeError):
    """Stable non-PII error from exact-tenant interview evidence."""

    def __init__(self, code: str) -> None:
        """Expose only code, not candidate, reviewer or protected notes."""
        self.code = code
        super().__init__(code)


class InterviewOutcomeConflict(InterviewOutcomeError):
    """Divergent replay, duplicate reviewer or maker-checker conflict."""


class InterviewOutcomeNotFound(InterviewOutcomeError):
    """Hidden or unavailable outcome reference in exact tenant."""


def _exact(value: object, code: str, limit: int = 240) -> str:
    """Refuse missing, untrimmed or unbounded source identities."""
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > limit:
        raise InterviewOutcomeError(code)
    return value


def _positive(value: object, code: str) -> int:
    """Require real positive revision integers, rejecting Python bool."""
    if type(value) is not int or value < 1:
        raise InterviewOutcomeError(code)
    return value


def _digest(data: Mapping[str, object]) -> str:
    """Fingerprint the exact semantic command with stable JSON serialization."""
    return sha3_512(json.dumps(
        data, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")).hexdigest()


def _instant() -> datetime:
    """Use canonical UTC millisecond persistence precision."""
    now = datetime.now(timezone.utc)
    return now.replace(microsecond=(now.microsecond // 1000) * 1000)


def _projection(row: Mapping[str, object]) -> dict[str, object]:
    """Hide Mongo internals while retaining signed semantic receipt fields."""
    result = {k: v for k, v in row.items() if k != "_id"}
    if isinstance(result.get("created_at"), datetime):
        value = result["created_at"]
        result["created_at"] = (value.replace(tzinfo=timezone.utc)
                                if value.tzinfo is None else value.astimezone(timezone.utc)).isoformat()
    return result


class InterviewOutcomeRegistry:
    """Immutable review and selection sources with distinct command ownership.

    The review stage is evidence, not an employment or candidate-stage decision.
    A checker verdict cannot be authored by a panel reviewer, and a selection
    cannot imply that any external party received a notification.
    """

    def __init__(self, reviews: Any, selections: Any, events: Any) -> None:
        """Use the existing caller-owned transaction, never start one."""
        if reviews is None or selections is None or events is None:
            raise InterviewOutcomeError("INTERVIEW_OUTCOME_COLLECTION_REQUIRED")
        self.reviews, self.selections, self.events = reviews, selections, events

    @staticmethod
    def ensure_indexes(reviews: Any, selections: Any, events: Any) -> None:
        """Index exact-tenant interview review, selection and replay identities."""
        try:
            reviews.create_index(
                [("tenant_id", ASCENDING), ("interview_id", ASCENDING),
                 ("reviewer_principal_id", ASCENDING)], unique=True,
                name="uq_hr19_interview_reviewer_outcome",
            )
            reviews.create_index(
                [("tenant_id", ASCENDING), ("candidate_id", ASCENDING),
                 ("scorecard_id", ASCENDING)], unique=True,
                name="uq_hr19_interview_scorecard_once",
            )
            selections.create_index(
                [("tenant_id", ASCENDING), ("interview_id", ASCENDING)],
                unique=True, name="uq_hr19_interview_selection",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)],
                unique=True, name="uq_hr19_interview_outcome_idempotency",
            )
        except PyMongoError as error:
            raise InterviewOutcomeError("INTERVIEW_OUTCOME_INDEX_UNAVAILABLE") from error

    def _replay(self, tenant: str, key: str, fingerprint: str, session: object) -> dict[str, object] | None:
        """Return exact previous receipt, never reconstructed current state."""
        row = self.events.find_one(
            {"tenant_id": tenant, "idempotency_key": key}, session=session,
        )
        if row is None:
            return None
        if row.get("command_fingerprint") != fingerprint:
            raise InterviewOutcomeConflict("INTERVIEW_OUTCOME_DIVERGENT_REPLAY")
        receipt = row.get("receipt")
        if not isinstance(receipt, dict) or receipt.get("fingerprint") != fingerprint:
            raise InterviewOutcomeError("INTERVIEW_OUTCOME_EVENT_CORRUPT")
        return dict(receipt)

    def _event(self, tenant: str, key: str, fingerprint: str,
               action: str, record: dict[str, object], session: object) -> dict[str, object]:
        """Persist immutable event and exact historically issued receipt."""
        receipt = _projection(record)
        self.events.insert_one({
            "tenant_id": tenant, "idempotency_key": key,
            "command_fingerprint": fingerprint, "action": action,
            "interview_id": record["interview_id"],
            "receipt": receipt, "occurred_at": _instant(), "schema": SCHEMA,
        }, session=session)
        return receipt

    def recommend(
        self, *, tenant_id: str, interview_id: str, candidate_id: str,
        interview_revision: int, candidate_revision: int,
        reviewer_principal_id: str, scorecard_id: str,
        scorecard_fingerprint: str, recommendation: str, reason_code: str,
        idempotency_key: str, session: object,
    ) -> dict[str, object]:
        """Write one independent reviewer judgment bound to verified scorecard.

        Caller must first confirm reviewer is on current panel, authorized,
        and the immutable scorecard belongs to this candidate and revision.
        """
        if session is None:
            raise InterviewOutcomeError("INTERVIEW_OUTCOME_TRANSACTION_REQUIRED")
        tenant = _exact(tenant_id, "INTERVIEW_OUTCOME_TENANT_INVALID")
        interview = _exact(interview_id, "INTERVIEW_OUTCOME_INTERVIEW_INVALID")
        candidate = _exact(candidate_id, "INTERVIEW_OUTCOME_CANDIDATE_INVALID")
        reviewer = _exact(reviewer_principal_id, "INTERVIEW_OUTCOME_REVIEWER_INVALID")
        scorecard = _exact(scorecard_id, "INTERVIEW_OUTCOME_SCORECARD_INVALID")
        evidence = _exact(scorecard_fingerprint, "INTERVIEW_OUTCOME_SCORECARD_DIGEST_INVALID", 128)
        if len(evidence) != 128 or any(c not in _HASH for c in evidence):
            raise InterviewOutcomeError("INTERVIEW_OUTCOME_SCORECARD_DIGEST_INVALID")
        reason = _exact(reason_code, "INTERVIEW_OUTCOME_REASON_INVALID", 120)
        key = _exact(idempotency_key, "INTERVIEW_OUTCOME_KEY_INVALID", 160)
        if recommendation not in _RECOMMENDATIONS:
            raise InterviewOutcomeError("INTERVIEW_OUTCOME_RECOMMENDATION_INVALID")
        source = {
            "tenant_id": tenant, "interview_id": interview, "candidate_id": candidate,
            "interview_revision": _positive(interview_revision, "INTERVIEW_OUTCOME_REVISION_INVALID"),
            "candidate_revision": _positive(candidate_revision, "INTERVIEW_OUTCOME_CANDIDATE_REVISION_INVALID"),
            "reviewer_principal_id": reviewer, "scorecard_id": scorecard,
            "scorecard_fingerprint": evidence, "recommendation": recommendation,
            "reason_code": reason,
        }
        fingerprint = _digest({"action": "RECOMMEND", **source})
        try:
            replay = self._replay(tenant, key, fingerprint, session)
            if replay is not None:
                return replay
            if self.reviews.find_one({
                "tenant_id": tenant, "interview_id": interview,
                "reviewer_principal_id": reviewer,
            }, session=session) is not None:
                raise InterviewOutcomeConflict("INTERVIEW_REVIEWER_ALREADY_RECOMMENDED")
            if self.reviews.find_one({
                "tenant_id": tenant, "candidate_id": candidate,
                "scorecard_id": scorecard,
            }, session=session) is not None:
                raise InterviewOutcomeConflict("INTERVIEW_SCORECARD_ALREADY_BOUND")
            row = {
                **source, "recommendation_id": "IRV-" + secrets.token_hex(16).upper(),
                "fingerprint": fingerprint, "created_at": _instant(),
                "schema": SCHEMA, "version": VERSION,
            }
            self.reviews.insert_one(dict(row), session=session)
            return self._event(tenant, key, fingerprint, "RECOMMEND", row, session)
        except InterviewOutcomeError:
            raise
        except DuplicateKeyError as error:
            raise InterviewOutcomeConflict("INTERVIEW_RECOMMENDATION_CONFLICT") from error
        except PyMongoError as error:
            raise InterviewOutcomeError("INTERVIEW_RECOMMENDATION_WRITE_UNAVAILABLE") from error

    def _verify(self, row: Mapping[str, object], action: str, session: object) -> dict[str, object]:
        """Verify immutable source-event receipt and full semantic fingerprint."""
        if action == "RECOMMEND":
            fields = (
                "tenant_id", "interview_id", "candidate_id", "interview_revision",
                "candidate_revision", "reviewer_principal_id", "scorecard_id",
                "scorecard_fingerprint", "recommendation", "reason_code",
            )
            compatible = (
                (row.get("schema") == LEGACY_SCHEMA and row.get("version") == LEGACY_VERSION)
                or (row.get("schema") == SCHEMA and row.get("version") == VERSION)
            )
        elif row.get("schema") == LEGACY_SCHEMA and row.get("version") == LEGACY_VERSION:
            fields = (
                "tenant_id", "interview_id", "candidate_id", "candidate_revision",
                "selector_principal_id", "panel_basis", "panel_disagreement",
                "decision", "reason_code",
            )
            compatible = True
        elif row.get("schema") == SCHEMA and row.get("version") == PREVIOUS_VERSION:
            fields = (
                "tenant_id", "interview_id", "candidate_id", "candidate_revision",
                "selector_principal_id", "panel_basis", "panel_disagreement",
                "authority_basis", "decision", "reason_code",
            )
            compatible = True
        else:
            fields = (
                "tenant_id", "interview_id", "candidate_id", "candidate_revision",
                "selector_principal_id", "panel_basis", "panel_disagreement",
                "authority_basis", "selection_evidence_reference",
                "selection_evidence_fingerprint", "decision", "reason_code",
            )
            compatible = row.get("schema") == SCHEMA and row.get("version") == VERSION
        if (any(field not in row for field in fields)
            or not compatible or not isinstance(row.get("fingerprint"), str)):
            raise InterviewOutcomeError("INTERVIEW_OUTCOME_SOURCE_CORRUPT")
        expected = _digest({"action": action, **{field: row[field] for field in fields}})
        if not hmac.compare_digest(expected, row["fingerprint"]):
            raise InterviewOutcomeError("INTERVIEW_OUTCOME_FINGERPRINT_MISMATCH")
        event = self.events.find_one({
            "tenant_id": row["tenant_id"], "interview_id": row["interview_id"],
            "action": action, "command_fingerprint": expected,
        }, session=session)
        if (event is None or not isinstance(event.get("receipt"), dict)
            or event["receipt"].get("fingerprint") != expected):
            raise InterviewOutcomeError("INTERVIEW_OUTCOME_EVENT_MISMATCH")
        return _projection(row)

    def panel(self, *, tenant_id: str, interview_id: str, session: object) -> list[dict[str, object]]:
        """Return all source-stored reviewer recommendations for one interview."""
        tenant = _exact(tenant_id, "INTERVIEW_OUTCOME_TENANT_INVALID")
        interview = _exact(interview_id, "INTERVIEW_OUTCOME_INTERVIEW_INVALID")
        if session is None:
            raise InterviewOutcomeError("INTERVIEW_OUTCOME_TRANSACTION_REQUIRED")
        try:
            return [self._verify(row, "RECOMMEND", session) for row in self.reviews.find(
                {"tenant_id": tenant, "interview_id": interview}, session=session,
            )]
        except PyMongoError as error:
            raise InterviewOutcomeError("INTERVIEW_REVIEW_SOURCE_UNAVAILABLE") from error

    def decide(
        self, *, tenant_id: str, interview_id: str, candidate_id: str,
        candidate_revision: int, selector_principal_id: str,
        panel_principal_ids: list[str], decision: str, reason_code: str,
        authority_basis: str = "INDEPENDENT_HR_DIRECTOR",
        selection_evidence_reference: str,
        selection_evidence_fingerprint: str,
        idempotency_key: str, session: object,
    ) -> dict[str, object]:
        """Commit independent decision only with all current reviewer judgments.

        The caller verifies the exact tenant's current HR Director office-holder
        records and chooses SOLE_HR_DIRECTOR only when exactly one active director
        exists. Multiple-director tenants retain distinct selector/reviewer and
        creator/selector separation. The decision never advances the candidate.
        """
        if session is None:
            raise InterviewOutcomeError("INTERVIEW_OUTCOME_TRANSACTION_REQUIRED")
        tenant = _exact(tenant_id, "INTERVIEW_OUTCOME_TENANT_INVALID")
        interview = _exact(interview_id, "INTERVIEW_OUTCOME_INTERVIEW_INVALID")
        candidate = _exact(candidate_id, "INTERVIEW_OUTCOME_CANDIDATE_INVALID")
        selector = _exact(selector_principal_id, "INTERVIEW_OUTCOME_SELECTOR_INVALID")
        reason = _exact(reason_code, "INTERVIEW_OUTCOME_REASON_INVALID", 120)
        evidence_reference = _exact(
            selection_evidence_reference, "INTERVIEW_SELECTION_EVIDENCE_REFERENCE_INVALID", 240,
        )
        evidence_fingerprint = _exact(
            selection_evidence_fingerprint, "INTERVIEW_SELECTION_EVIDENCE_FINGERPRINT_INVALID", 128,
        )
        if len(evidence_fingerprint) != 128 or any(c not in _HASH for c in evidence_fingerprint):
            raise InterviewOutcomeError("INTERVIEW_SELECTION_EVIDENCE_FINGERPRINT_INVALID")
        key = _exact(idempotency_key, "INTERVIEW_OUTCOME_KEY_INVALID", 160)
        revision = _positive(candidate_revision, "INTERVIEW_OUTCOME_CANDIDATE_REVISION_INVALID")
        if (decision not in _SELECTIONS or authority_basis not in {
                "SOLE_HR_DIRECTOR", "INDEPENDENT_HR_DIRECTOR",
            } or not isinstance(panel_principal_ids, list) or not panel_principal_ids
            or len(set(panel_principal_ids)) != len(panel_principal_ids)
            or (authority_basis != "SOLE_HR_DIRECTOR" and selector in panel_principal_ids)):
            raise InterviewOutcomeConflict("INTERVIEW_SELECTION_GOVERNANCE_INDEPENDENCE_REQUIRED")
        evidence = self.panel(tenant_id=tenant, interview_id=interview, session=session)
        by_reviewer = {row["reviewer_principal_id"]: row for row in evidence}
        if set(by_reviewer) != set(panel_principal_ids) or len(evidence) != len(panel_principal_ids):
            raise InterviewOutcomeConflict("INTERVIEW_PANEL_RECOMMENDATIONS_INCOMPLETE")
        if any(row["candidate_id"] != candidate for row in evidence):
            raise InterviewOutcomeError("INTERVIEW_PANEL_CANDIDATE_MISMATCH")
        disagreement = len({row["recommendation"] for row in evidence}) > 1
        basis = sorted((row["reviewer_principal_id"], row["fingerprint"]) for row in evidence)
        source = {
            "tenant_id": tenant, "interview_id": interview, "candidate_id": candidate,
            "candidate_revision": revision, "selector_principal_id": selector,
            "panel_basis": basis, "panel_disagreement": disagreement,
            "authority_basis": authority_basis,
            "selection_evidence_reference": evidence_reference,
            "selection_evidence_fingerprint": evidence_fingerprint,
            "decision": decision, "reason_code": reason,
        }
        fingerprint = _digest({"action": "DECIDE", **source})
        try:
            replay = self._replay(tenant, key, fingerprint, session)
            if replay is not None:
                return replay
            if self.selections.find_one(
                {"tenant_id": tenant, "interview_id": interview}, session=session,
            ) is not None:
                raise InterviewOutcomeConflict("INTERVIEW_SELECTION_ALREADY_RECORDED")
            row = {
                **source, "decision_id": "ISD-" + secrets.token_hex(16).upper(),
                "fingerprint": fingerprint, "created_at": _instant(),
                "schema": SCHEMA, "version": VERSION,
            }
            self.selections.insert_one(dict(row), session=session)
            return self._event(tenant, key, fingerprint, "DECIDE", row, session)
        except InterviewOutcomeError:
            raise
        except DuplicateKeyError as error:
            raise InterviewOutcomeConflict("INTERVIEW_SELECTION_CONFLICT") from error
        except PyMongoError as error:
            raise InterviewOutcomeError("INTERVIEW_SELECTION_WRITE_UNAVAILABLE") from error

    def get_selection(self, *, tenant_id: str, interview_id: str,
                      session: object) -> dict[str, object]:
        """Read one exact tenant/candidate selection; never infer from score."""
        tenant = _exact(tenant_id, "INTERVIEW_OUTCOME_TENANT_INVALID")
        interview = _exact(interview_id, "INTERVIEW_OUTCOME_INTERVIEW_INVALID")
        if session is None:
            raise InterviewOutcomeError("INTERVIEW_OUTCOME_TRANSACTION_REQUIRED")
        try:
            row = self.selections.find_one(
                {"tenant_id": tenant, "interview_id": interview}, session=session,
            )
            if row is None:
                raise InterviewOutcomeNotFound("INTERVIEW_SELECTION_NOT_FOUND")
            return self._verify(row, "DECIDE", session)
        except InterviewOutcomeError:
            raise
        except PyMongoError as error:
            raise InterviewOutcomeError("INTERVIEW_SELECTION_READ_UNAVAILABLE") from error


# ARTIFACT: tools/eos/saas/hr/interview_outcome_registry.py
# VERSION: v1.4.0-REFERENCE-EVIDENCE-BOUND-SELECTION
# AUTHORITY BOUNDARY: Tenant office-holder policy determines single-office-holder versus distinct-selector admission; immutable panel evidence remains required.
# TENANT POSTURE: Exact-tenant, reviewer/decision identity, immutable event keys.
# FAIL-CLOSED POSTURE: No incomplete panel, self-checking or fabricated offer authority.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
