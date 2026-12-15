"""TITLE: WILSY OS governed historical recruitment evidence ledger.
VERSION: v1.0.2-HISTORICAL-EVIDENCE-FINGERPRINT-CURRENTNESS
AUTHORITY: WILSY OS Core Governance and tenant-scoped HR IAM.
EPITOME: Owns immutable preparation, submission and approval evidence for a
         historical recruitment document without changing candidate lifecycle
         state or replacing the canonical candidate-evidence custody registry.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/historical_recruitment_evidence_registry.py
COLLABORATION / OWNERSHIP: Historical recruitment evidence HTTP routes consume
    this registry; candidate lifecycle and binary custody remain separate.
CERTIFICATION / UPDATE DATE: 2026-12-15.
CHANGELOG: v1.0.1-HISTORICAL-EVIDENCE-PYRIGHT-CERT preserves the immutable
    historical workflow while narrowing timestamp and revision types for the
    approved static checker.
CHANGELOG: v1.0.2-HISTORICAL-EVIDENCE-FINGERPRINT-CURRENTNESS normalizes
    persisted and in-memory UTC timestamp representations before semantic
    fingerprint comparison, preserving immutable replay across Mongo readback.
CHANGELOG: v1.0.0-HISTORICAL-EVIDENCE-SUPPLEMENTATION adds tenant-scoped,
    reason-bound, revision-pinned historical supplementation/correction with
    immutable event receipts and maker-checker transitions.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: This registry stores no applicant PII or binary
    bytes. Every read and write is tenant-scoped and source-revision bound.
TENANT BOUNDARY: Tenant, candidate, predecessor evidence and event keys are
    exact-scope fields on every query and mutation.
AUTHORITY BOUNDARY: The caller supplies current IAM and custody proof. This
    ledger never approves a hiring decision, changes a candidate stage, or
    grants protected identity access.
FINANCIAL AUTHORITY BOUNDARY: No financial execution or settlement authority.
TRANSACTION BOUNDARY: Caller-owned MongoDB snapshot/majority transaction.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from hashlib import sha3_512
import json
import re
from typing import Any, Mapping, cast

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

VERSION = "v1.0.2-HISTORICAL-EVIDENCE-FINGERPRINT-CURRENTNESS"
SCHEMA = "wilsy.hr.historical_recruitment_evidence.v1"
COLLECTION = "wilsy_hr_historical_recruitment_evidence"
EVENT_COLLECTION = "wilsy_hr_historical_recruitment_evidence_events"
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,255}$")
_AMENDMENT = re.compile(r"^HRE-[A-F0-9]{32}$")
_EVIDENCE = re.compile(r"^EVD-[A-F0-9]{32}$")
_VERSION = re.compile(r"^VER-[A-F0-9]{32}$")
STATUSES = frozenset({"DRAFT", "SUBMITTED", "APPROVED", "REJECTED"})
OPERATIONS = frozenset({"SUPPLEMENT", "CORRECT", "SUPERSEDE"})


class HistoricalEvidenceError(RuntimeError):
    """Stable fail-closed historical-evidence error."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class HistoricalEvidenceConflict(HistoricalEvidenceError):
    """Replay, stale-source or maker-checker conflict."""


class HistoricalEvidenceNotFound(HistoricalEvidenceError):
    """Non-enumerating missing exact-tenant historical record."""


def _text(value: object, code: str, minimum: int = 1, maximum: int = 240) -> str:
    if (not isinstance(value, str) or not minimum <= len(value) <= maximum
            or value != value.strip() or any(ord(c) < 32 for c in value)):
        raise HistoricalEvidenceError(code)
    return value


def _id(value: object, code: str, pattern: re.Pattern[str] = _ID) -> str:
    value = _text(value, code)
    if pattern.fullmatch(value) is None:
        raise HistoricalEvidenceError(code)
    return value


def _clock() -> datetime:
    now = datetime.now(timezone.utc)
    return now.replace(microsecond=(now.microsecond // 1000) * 1000)


def _date(value: object) -> str:
    if isinstance(value, date) and not isinstance(value, datetime):
        result = value.isoformat()
    elif isinstance(value, str):
        try:
            result = date.fromisoformat(value).isoformat()
        except ValueError as error:
            raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_ASSESSMENT_DATE_INVALID") from error
    else:
        raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_ASSESSMENT_DATE_INVALID")
    if date.fromisoformat(result) > _clock().date():
        raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_ASSESSMENT_DATE_FUTURE")
    return result


def _fingerprint(row: Mapping[str, object]) -> str:
    semantic = {key: row[key] for key in (
        "tenant_id", "candidate_id", "amendment_id", "evidence_id",
        "evidence_version_id", "operation", "reason",
        "historical_assessment_date", "candidate_stage", "candidate_revision",
        "predecessor_evidence_id", "predecessor_evidence_version_id",
        "prepared_by_principal_id", "prepared_at", "schema", "version",
    )}
    for key, value in tuple(semantic.items()):
        if isinstance(value, datetime):
            normalized = value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)
            semantic[key] = normalized.isoformat()
        elif key == "prepared_at" and isinstance(value, str):
            try:
                semantic[key] = datetime.fromisoformat(value).astimezone(timezone.utc).isoformat()
            except ValueError as error:
                raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_TIMESTAMP_INVALID") from error
    return sha3_512(json.dumps(semantic, sort_keys=True, separators=(",", ":"), default=str).encode()).hexdigest()


def _public(row: Mapping[str, object]) -> dict[str, object]:
    required = {
        "tenant_id", "candidate_id", "amendment_id", "evidence_id",
        "evidence_version_id", "operation", "reason", "historical_assessment_date",
        "candidate_stage", "candidate_revision", "predecessor_evidence_id",
        "predecessor_evidence_version_id", "prepared_by_principal_id", "prepared_at",
        "submitted_at", "approved_at", "authorized_by_principal_id", "decision_reason",
        "status", "schema", "version", "fingerprint",
        "revision",
    }
    if set(row) - (required | {"_id"}) or not required <= set(row):
        raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_SOURCE_CORRUPT")
    if row["schema"] != SCHEMA or row["version"] != VERSION or row["status"] not in STATUSES or row["operation"] not in OPERATIONS:
        raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_SOURCE_CORRUPT")
    if _fingerprint(row) != row["fingerprint"]:
        raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_FINGERPRINT_MISMATCH")
    for key, pattern in (("amendment_id", _AMENDMENT), ("evidence_id", _EVIDENCE), ("evidence_version_id", _VERSION)):
        _id(row[key], "HISTORICAL_EVIDENCE_ID_INVALID", pattern)
    for key in ("prepared_at", "submitted_at", "approved_at"):
        if row[key] is not None:
            if isinstance(row[key], str):
                try:
                    parsed = datetime.fromisoformat(cast(str, row[key]))
                except ValueError as error:
                    raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_TIMESTAMP_INVALID") from error
                if parsed.tzinfo is None:
                    raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_TIMESTAMP_INVALID")
            elif not isinstance(row[key], datetime):
                raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_TIMESTAMP_INVALID")
    result = {key: row[key] for key in required}
    for key in ("prepared_at", "submitted_at", "approved_at"):
        if result[key] is not None:
            stamp = result[key]
            if isinstance(stamp, str):
                stamp = datetime.fromisoformat(stamp)
            if not isinstance(stamp, datetime):
                raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_TIMESTAMP_INVALID")
            result[key] = (stamp.replace(tzinfo=timezone.utc) if stamp.tzinfo is None else stamp.astimezone(timezone.utc)).isoformat()
    return result


class HistoricalRecruitmentEvidenceRegistry:
    """Persist immutable historical-document workflow state and audit events."""

    def __init__(self, records: Any, events: Any) -> None:
        if records is None or events is None:
            raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_COLLECTION_UNAVAILABLE")
        self.records, self.events = records, events

    @staticmethod
    def ensure_indexes(records: Any, events: Any) -> None:
        try:
            records.create_index([("tenant_id", ASCENDING), ("amendment_id", ASCENDING)], unique=True, name="uq_hr_historical_evidence_scope")
            records.create_index([("tenant_id", ASCENDING), ("candidate_id", ASCENDING), ("prepared_at", ASCENDING)], name="ix_hr_historical_evidence_candidate")
            events.create_index([("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)], unique=True, name="uq_hr_historical_evidence_command")
            events.create_index([("tenant_id", ASCENDING), ("amendment_id", ASCENDING), ("revision", ASCENDING)], unique=True, name="uq_hr_historical_evidence_revision")
        except PyMongoError as error:
            raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_INDEX_UNAVAILABLE") from error

    def _replay(self, tenant: str, key: str, digest: str, session: object) -> dict[str, object] | None:
        prior = self.events.find_one({"tenant_id": tenant, "idempotency_key": key}, session=session)
        if prior is None:
            return None
        if prior.get("command_fingerprint") != digest:
            raise HistoricalEvidenceConflict("HISTORICAL_EVIDENCE_DIVERGENT_REPLAY")
        return dict(prior["receipt"])

    def _event(self, *, row: Mapping[str, object], revision: int, key: str, digest: str, actor: str, action: str, session: object) -> dict[str, object]:
        receipt = _public(row)
        self.events.insert_one({"tenant_id": row["tenant_id"], "candidate_id": row["candidate_id"], "amendment_id": row["amendment_id"], "revision": revision, "idempotency_key": key, "command_fingerprint": digest, "actor_principal_id": actor, "action": action, "receipt": receipt, "occurred_at": _clock(), "schema": SCHEMA}, session=session)
        return receipt

    def create(self, *, tenant_id: str, candidate_id: str, candidate_stage: str, candidate_revision: int, operation: str, reason: str, historical_assessment_date: object, prepared_by_principal_id: str, evidence_id: str, evidence_version_id: str, predecessor_evidence_id: str | None, predecessor_evidence_version_id: str | None, idempotency_key: str, session: object) -> dict[str, object]:
        tenant = _id(tenant_id, "HISTORICAL_EVIDENCE_TENANT_INVALID")
        candidate = _id(candidate_id, "HISTORICAL_EVIDENCE_CANDIDATE_INVALID")
        actor = _id(prepared_by_principal_id, "HISTORICAL_EVIDENCE_ACTOR_INVALID")
        key = _text(idempotency_key, "HISTORICAL_EVIDENCE_IDEMPOTENCY_REQUIRED", 1, 160)
        if operation not in OPERATIONS:
            raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_OPERATION_INVALID")
        if candidate_stage in {"APPLIED", "SCREENING"}:
            raise HistoricalEvidenceConflict("HISTORICAL_EVIDENCE_POST_SCREENING_REQUIRED")
        if type(candidate_revision) is not int or candidate_revision < 1:
            raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_CANDIDATE_REVISION_INVALID")
        reason = _text(reason, "HISTORICAL_EVIDENCE_REASON_REQUIRED", 20, 2000)
        assessed = _date(historical_assessment_date)
        evidence = _id(evidence_id, "HISTORICAL_EVIDENCE_EVIDENCE_ID_INVALID", _EVIDENCE)
        version = _id(evidence_version_id, "HISTORICAL_EVIDENCE_VERSION_ID_INVALID", _VERSION)
        if operation in {"CORRECT", "SUPERSEDE"} and not (predecessor_evidence_id and predecessor_evidence_version_id):
            raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_PREDECESSOR_REQUIRED")
        predecessor = None if predecessor_evidence_id is None else _id(predecessor_evidence_id, "HISTORICAL_EVIDENCE_PREDECESSOR_INVALID", _EVIDENCE)
        predecessor_version = None if predecessor_evidence_version_id is None else _id(predecessor_evidence_version_id, "HISTORICAL_EVIDENCE_PREDECESSOR_VERSION_INVALID", _VERSION)
        now = _clock()
        seed = sha3_512(f"{tenant}:{key}".encode()).hexdigest().upper()
        amendment = "HRE-" + seed[:32]
        evidence = "EVD-" + seed[32:64]
        version = "VER-" + seed[64:96]
        row: dict[str, object] = {"tenant_id": tenant, "candidate_id": candidate, "amendment_id": amendment, "evidence_id": evidence, "evidence_version_id": version, "operation": operation, "reason": reason, "historical_assessment_date": assessed, "candidate_stage": candidate_stage, "candidate_revision": candidate_revision, "predecessor_evidence_id": predecessor, "predecessor_evidence_version_id": predecessor_version, "prepared_by_principal_id": actor, "prepared_at": now, "submitted_at": None, "approved_at": None, "authorized_by_principal_id": None, "decision_reason": None, "status": "DRAFT", "revision": 1, "schema": SCHEMA, "version": VERSION}
        row["fingerprint"] = _fingerprint(row)
        digest = sha3_512(json.dumps({"action": "CREATE", "row": row, "actor": actor}, sort_keys=True, default=str).encode()).hexdigest()
        try:
            replay = self._replay(tenant, key, digest, session)
            if replay is not None:
                return replay
            self.records.insert_one(dict(row), session=session)
            return self._event(row=row, revision=1, key=key, digest=digest, actor=actor, action="CREATE", session=session)
        except HistoricalEvidenceError:
            raise
        except DuplicateKeyError as error:
            raise HistoricalEvidenceConflict("HISTORICAL_EVIDENCE_CREATE_CONFLICT") from error
        except PyMongoError as error:
            raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_WRITE_UNAVAILABLE") from error

    def get(self, *, tenant_id: str, candidate_id: str, amendment_id: str, session: object) -> dict[str, object]:
        tenant = _id(tenant_id, "HISTORICAL_EVIDENCE_TENANT_INVALID")
        candidate = _id(candidate_id, "HISTORICAL_EVIDENCE_CANDIDATE_INVALID")
        amendment = _id(amendment_id, "HISTORICAL_EVIDENCE_AMENDMENT_INVALID", _AMENDMENT)
        try:
            row = self.records.find_one({"tenant_id": tenant, "candidate_id": candidate, "amendment_id": amendment}, session=session)
        except PyMongoError as error:
            raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_READ_UNAVAILABLE") from error
        if row is None:
            raise HistoricalEvidenceNotFound("HISTORICAL_EVIDENCE_NOT_FOUND")
        row.pop("_id", None)
        return _public(row)

    def list_candidate(self, *, tenant_id: str, candidate_id: str, session: object) -> tuple[dict[str, object], ...]:
        tenant = _id(tenant_id, "HISTORICAL_EVIDENCE_TENANT_INVALID")
        candidate = _id(candidate_id, "HISTORICAL_EVIDENCE_CANDIDATE_INVALID")
        try:
            rows = self.records.find({"tenant_id": tenant, "candidate_id": candidate}, session=session).sort("prepared_at", ASCENDING)
            return tuple(_public({key: value for key, value in row.items() if key != "_id"}) for row in rows)
        except PyMongoError as error:
            raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_READ_UNAVAILABLE") from error

    def audit(self, *, tenant_id: str, candidate_id: str, amendment_id: str, session: object) -> tuple[dict[str, object], ...]:
        """Read append-only non-PII workflow receipts for one exact amendment."""
        tenant = _id(tenant_id, "HISTORICAL_EVIDENCE_TENANT_INVALID")
        candidate = _id(candidate_id, "HISTORICAL_EVIDENCE_CANDIDATE_INVALID")
        amendment = _id(amendment_id, "HISTORICAL_EVIDENCE_AMENDMENT_INVALID", _AMENDMENT)
        try:
            rows = self.events.find({"tenant_id": tenant, "candidate_id": candidate, "amendment_id": amendment}, session=session).sort("revision", ASCENDING)
            result = []
            for row in rows:
                stamp = row.get("occurred_at")
                if not isinstance(stamp, datetime):
                    raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_AUDIT_CORRUPT")
                result.append({"tenant_id": tenant, "candidate_id": candidate, "amendment_id": amendment, "revision": row.get("revision"), "action": row.get("action"), "actor_principal_id": row.get("actor_principal_id"), "occurred_at": (stamp.replace(tzinfo=timezone.utc) if stamp.tzinfo is None else stamp.astimezone(timezone.utc)).isoformat(), "receipt": dict(row.get("receipt") or {})})
            return tuple(result)
        except PyMongoError as error:
            raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_READ_UNAVAILABLE") from error

    def transition(self, *, tenant_id: str, candidate_id: str, amendment_id: str, action: str, expected_revision: int, actor_principal_id: str, reason: str, idempotency_key: str, current_stage: str, current_revision: int, evidence_registered: bool, session: object, founder_compensating_review: bool = False) -> dict[str, object]:
        current = self.get(tenant_id=tenant_id, candidate_id=candidate_id, amendment_id=amendment_id, session=session)
        actor = _id(actor_principal_id, "HISTORICAL_EVIDENCE_ACTOR_INVALID")
        key = _text(idempotency_key, "HISTORICAL_EVIDENCE_IDEMPOTENCY_REQUIRED", 1, 160)
        reason = _text(reason, "HISTORICAL_EVIDENCE_REASON_REQUIRED", 4, 2000)
        if expected_revision != current["revision"]:
            raise HistoricalEvidenceConflict("HISTORICAL_EVIDENCE_STALE_REVISION")
        if current["candidate_stage"] != current_stage or current["candidate_revision"] != current_revision:
            raise HistoricalEvidenceConflict("HISTORICAL_EVIDENCE_SOURCE_STALE")
        if current["status"] == "DRAFT" and action == "SUBMIT":
            if actor != current["prepared_by_principal_id"] or not evidence_registered:
                raise HistoricalEvidenceConflict("HISTORICAL_EVIDENCE_SUBMIT_AUTHORITY_DENIED")
            status, authorized = "SUBMITTED", None
        elif current["status"] == "SUBMITTED" and action in {"APPROVE", "REJECT"}:
            if actor == current["prepared_by_principal_id"] and not founder_compensating_review:
                raise HistoricalEvidenceConflict("HISTORICAL_EVIDENCE_INDEPENDENT_CHECKER_REQUIRED")
            status, authorized = ("APPROVED" if action == "APPROVE" else "REJECTED"), actor
        else:
            raise HistoricalEvidenceConflict("HISTORICAL_EVIDENCE_INVALID_TRANSITION")
        digest = sha3_512(json.dumps({"action": action, "tenant_id": tenant_id, "candidate_id": candidate_id, "amendment_id": amendment_id, "expected_revision": expected_revision, "actor": actor, "reason": reason, "founder_compensating_review": founder_compensating_review}, sort_keys=True).encode()).hexdigest()
        replay = self._replay(tenant_id, key, digest, session)
        if replay is not None:
            return replay
        stored_revision = current.get("revision", 1)
        if not isinstance(stored_revision, int):
            raise HistoricalEvidenceError("HISTORICAL_EVIDENCE_REVISION_INVALID")
        revision = stored_revision + 1
        changes = {"status": status, "submitted_at": _clock() if action == "SUBMIT" else current["submitted_at"], "approved_at": _clock() if action == "APPROVE" else current["approved_at"], "authorized_by_principal_id": authorized if action in {"APPROVE", "REJECT"} else current["authorized_by_principal_id"], "decision_reason": reason if action in {"APPROVE", "REJECT"} else current["decision_reason"], "revision": revision}
        matched = self.records.update_one({"tenant_id": tenant_id, "candidate_id": candidate_id, "amendment_id": amendment_id, "status": current["status"]}, {"$set": changes}, session=session)
        if matched.matched_count != 1:
            raise HistoricalEvidenceConflict("HISTORICAL_EVIDENCE_CONCURRENT_CHANGE")
        row = dict(current)
        row.update(changes)
        # The fingerprint covers immutable preparation semantics only.
        return self._event(row=row, revision=revision, key=key, digest=digest, actor=actor, action=action, session=session)


__all__ = ["VERSION", "SCHEMA", "COLLECTION", "EVENT_COLLECTION", "STATUSES", "OPERATIONS", "HistoricalEvidenceError", "HistoricalEvidenceConflict", "HistoricalEvidenceNotFound", "HistoricalRecruitmentEvidenceRegistry"]

# ARTIFACT: historical_recruitment_evidence_registry.py
# VERSION: v1.0.2-HISTORICAL-EVIDENCE-FINGERPRINT-CURRENTNESS
# AUTHORITY BOUNDARY: Workflow evidence only; no candidate-stage or employment decision authority.
# TENANT POSTURE: Exact tenant/candidate scope on every query and event.
# FAIL-CLOSED POSTURE: Stale source, missing custody, divergent replay and maker self-approval are denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no financial action here.
# END OF WILSY OS SOVEREIGN ARTIFACT
