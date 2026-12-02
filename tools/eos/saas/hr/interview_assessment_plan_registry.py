"""TITLE: WILSY EOS governed role-specific interview assessment plan registry.
VERSION: v1.2.0-WILSY-FOUNDER-PLAN-RISK-ACCEPTANCE
AUTHORITY: WILSY OS Core Governance.
EPITOME: Versioned, independently approved requisition-specific structured
    interview questions, behaviour anchors and weighting policy.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_assessment_plan_registry.py
COLLABORATION / OWNERSHIP: HR Manager prepares plan; independent HR Director
    approves only against a current approved requisition in EOS.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.2.0-WILSY-FOUNDER-PLAN-RISK-ACCEPTANCE introduces explicit canonical-WILSY Founder assessment risk acceptance with immutable decision mode/reference, revision and idempotency integrity while retaining regular cross-principal checker denial.
HISTORICAL CHANGELOG: v1.1.0-HR-DIRECTOR-SUBMITTED-QUEUE adds bounded exact-tenant SUBMITTED assessment source read for Director decision queue without treating it as independent checker admission.\nHISTORICAL CHANGELOG: v1.0.1-HR19-UNIQUE-ROLE-PLAN-VERSION — Requires exact tenant/requisition/version unique index so concurrent plans cannot reuse an approved revision.\nHISTORICAL CHANGELOG: v1.0.0-HR19-ROLE-ASSESSMENT-PLAN-REGISTRY — Creates
    source-issued plan, frozen rubric fingerprint, strict four-competency
    job-linked questions and anchors, maker-checker revisioned decision events.
COMPLIANCE: AGENTS.md; POPIA sections 14/19; Employment Equity Act.
SECURITY / PRIVACY POSTURE: No candidate PII, interview responses or unprotected
    applicant notes; applicant assessment records held separately.
TENANT BOUNDARY: Exact tenant on every operation, index and event.
AUTHORITY BOUNDARY: Router independently authenticates creator and checker.
    No plan self-approval, implicit panel admission, hiring or offer decision.
FINANCIAL AUTHORITY BOUNDARY: No financial execution or reserved headcount.
TRANSACTION BOUNDARY: Caller-owned snapshot/majority MongoDB session.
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

VERSION = "v1.0.1-HR19-UNIQUE-ROLE-PLAN-VERSION"
SCHEMA = "wilsy.hr.interview_assessment_plan.v1"
COLLECTION = "wilsy_hr_interview_assessment_plans"
EVENT_COLLECTION = "wilsy_hr_interview_assessment_plan_events"
COMPETENCIES = (
    "role_competence", "problem_solving", "communication", "professional_conduct",
)
PLAN_ID = re.compile(r"^IAP-[A-F0-9]{32}$")
STATUSES = frozenset({"DRAFT", "SUBMITTED", "APPROVED", "REJECTED"})


class InterviewPlanError(RuntimeError):
    """Fail-closed plan error with no applicant information."""

    def __init__(self, code: str) -> None:
        """Expose a stable non-disclosing error contract."""
        self.code = code
        super().__init__(code)


class InterviewPlanConflict(InterviewPlanError):
    """Revision, replay or independent-decision conflict."""


class InterviewPlanNotFound(InterviewPlanError):
    """Non-enumerating missing or unauthorized plan identity."""


def _text(value: object, code: str, minimum: int = 1, maximum: int = 240) -> str:
    """Validate exact source text without silently modifying its semantics."""
    if (not isinstance(value, str) or len(value) < minimum or len(value) > maximum
        or value != value.strip() or any(ord(c) < 32 for c in value)):
        raise InterviewPlanError(code)
    return value


def _clock() -> datetime:
    """Return a source-issued UTC timestamp compatible with Mongo precision."""
    now = datetime.now(timezone.utc)
    return now.replace(microsecond=(now.microsecond // 1000) * 1000)


def _digest(payload: Mapping[str, object]) -> str:
    """Hash canonical semantic source without retaining raw interview answers."""
    return sha3_512(json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode()).hexdigest()


def _rubric(value: object) -> list[dict[str, object]]:
    """Validate all four job-specific questions, anchors and exact 100% weights.

    A 1–5 score is not a validated assessment by itself. Each criterion must
    have a job-related question, a documented behavioural description for 1/3/5
    and a source-approved weighting. No auto-hiring thresholds are inferred.
    """
    if not isinstance(value, list) or len(value) != len(COMPETENCIES):
        raise InterviewPlanError("INTERVIEW_PLAN_CRITERIA_INCOMPLETE")
    validated = []
    weight_total = 0
    for entry in value:
        if not isinstance(entry, Mapping) or set(entry) != {
            "code", "question", "anchors", "weight_basis_points",
        }:
            raise InterviewPlanError("INTERVIEW_PLAN_CRITERION_INVALID")
        code = _text(entry["code"], "INTERVIEW_PLAN_CRITERION_INVALID", 2, 64)
        if code not in COMPETENCIES or code in [c["code"] for c in validated]:
            raise InterviewPlanError("INTERVIEW_PLAN_CRITERION_DUPLICATE")
        question = _text(entry["question"], "INTERVIEW_PLAN_QUESTION_INVALID", 20, 600)
        anchors = entry["anchors"]
        if not isinstance(anchors, Mapping) or set(anchors) != {"1", "3", "5"}:
            raise InterviewPlanError("INTERVIEW_PLAN_ANCHORS_REQUIRED")
        anchored = {
            label: _text(anchors[label], "INTERVIEW_PLAN_ANCHOR_INVALID", 12, 350)
            for label in ("1", "3", "5")
        }
        if len(set(anchored.values())) != 3:
            raise InterviewPlanError("INTERVIEW_PLAN_ANCHORS_NOT_DISTINCT")
        weight = entry["weight_basis_points"]
        if type(weight) is not int or not 100 <= weight <= 9700:
            raise InterviewPlanError("INTERVIEW_PLAN_WEIGHT_INVALID")
        weight_total += weight
        validated.append({
            "code": code, "question": question, "anchors": anchored,
            "weight_basis_points": weight,
        })
    if set(c["code"] for c in validated) != set(COMPETENCIES):
        raise InterviewPlanError("INTERVIEW_PLAN_CRITERIA_INCOMPLETE")
    if weight_total != 10000:
        raise InterviewPlanError("INTERVIEW_PLAN_WEIGHTS_NOT_100_PERCENT")
    return [next(c for c in validated if c["code"] == code) for code in COMPETENCIES]


def _public(row: Mapping[str, object]) -> dict[str, object]:
    """Verify source fingerprint and project approved interview-plan evidence."""
    fields = (
        "tenant_id", "requisition_id", "plan_id", "plan_version", "job_analysis_reference",
        "criteria", "rubric_fingerprint", "status", "revision",
        "created_by_principal_id", "decided_by_principal_id", "decision_reason",
        "created_at", "updated_at", "schema", "version",
    )
    if any(field not in row for field in fields) or row["schema"] != SCHEMA or row["version"] != VERSION:
        raise InterviewPlanError("INTERVIEW_PLAN_SOURCE_CORRUPT")
    if row["status"] not in STATUSES or type(row["revision"]) is not int:
        raise InterviewPlanError("INTERVIEW_PLAN_SOURCE_CORRUPT")
    criteria = _rubric(row["criteria"])
    expected = _digest({
        "tenant_id": row["tenant_id"], "requisition_id": row["requisition_id"],
        "plan_id": row["plan_id"], "plan_version": row["plan_version"],
        "job_analysis_reference": row["job_analysis_reference"], "criteria": criteria,
    })
    if not isinstance(row["rubric_fingerprint"], str) or not hmac.compare_digest(
        row["rubric_fingerprint"], expected,
    ):
        raise InterviewPlanError("INTERVIEW_PLAN_FINGERPRINT_MISMATCH")
    public = {k: row[k] for k in fields}
    # Backward-compatible additional custody fields exist only on explicit
    # Founder risk-accepted decisions, never inferred for historical rows.
    for key in ("decision_control_mode", "founder_designation_ref",
                "control_risk_acknowledged"):
        if key in row:
            public[key] = row[key]
    for key in ("created_at", "updated_at"):
        stamp = public[key]
        if not isinstance(stamp, datetime):
            raise InterviewPlanError("INTERVIEW_PLAN_TIMESTAMP_CORRUPT")
        public[key] = (stamp.replace(tzinfo=timezone.utc) if stamp.tzinfo is None
                       else stamp.astimezone(timezone.utc)).isoformat()
    return public


class InterviewAssessmentPlanRegistry:
    """Own a source-linked rubric, not panel assignment or candidate scores."""

    def __init__(self, records: Any, events: Any) -> None:
        """Bind Mongo sources without opening a transaction or bypassing IAM."""
        if records is None or events is None:
            raise InterviewPlanError("INTERVIEW_PLAN_COLLECTION_UNAVAILABLE")
        self.records, self.events = records, events

    @staticmethod
    def ensure_indexes(records: Any, events: Any) -> None:
        """Create tenant-first identity, plan page and idempotent event indexes."""
        try:
            records.create_index(
                [("tenant_id", ASCENDING), ("plan_id", ASCENDING)],
                unique=True, name="uq_hr19_plan_scope",
            )
            records.create_index(
                [("tenant_id", ASCENDING), ("requisition_id", ASCENDING),
                 ("plan_version", ASCENDING)],
                unique=True, name="uq_hr19_plan_requisition_version",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)],
                unique=True, name="uq_hr19_plan_command",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("plan_id", ASCENDING),
                 ("revision", ASCENDING)],
                unique=True, name="uq_hr19_plan_revision_event",
            )
        except PyMongoError as error:
            raise InterviewPlanError("INTERVIEW_PLAN_INDEX_UNAVAILABLE") from error

    def _replay(self, tenant: str, key: str, fingerprint: str, session: object):
        """Return the original event receipt on replay; reject divergent writes."""
        prior = self.events.find_one(
            {"tenant_id": tenant, "idempotency_key": key}, session=session,
        )
        if prior is None:
            return None
        if prior.get("command_fingerprint") != fingerprint:
            raise InterviewPlanConflict("INTERVIEW_PLAN_DIVERGENT_REPLAY")
        receipt = prior.get("receipt")
        if not isinstance(receipt, dict):
            raise InterviewPlanError("INTERVIEW_PLAN_EVENT_CORRUPT")
        return dict(receipt)

    def _event(self, *, tenant: str, plan: str, revision: int, key: str,
               digest: str, actor: str, action: str, row: Mapping[str, object],
               session: object) -> dict[str, object]:
        """Append durable immutable receipt in caller-owned transaction."""
        receipt = _public(row)
        self.events.insert_one({
            "tenant_id": tenant, "plan_id": plan, "revision": revision,
            "idempotency_key": key, "command_fingerprint": digest,
            "actor_principal_id": actor, "action": action,
            "receipt": receipt, "occurred_at": _clock(), "schema": SCHEMA,
        }, session=session)
        return receipt

    def create(self, *, tenant_id: str, requisition_id: str, plan_version: int,
               job_analysis_reference: str, criteria: list[dict[str, object]],
               actor_principal_id: str, idempotency_key: str,
               session: object) -> dict[str, object]:
        """Prepare a DRAFT for an independently verified approved requisition."""
        if session is None:
            raise InterviewPlanError("INTERVIEW_PLAN_TRANSACTION_REQUIRED")
        tenant = _text(tenant_id, "INTERVIEW_PLAN_TENANT_REQUIRED")
        req = _text(requisition_id, "INTERVIEW_PLAN_REQUISITION_REQUIRED")
        actor = _text(actor_principal_id, "INTERVIEW_PLAN_ACTOR_REQUIRED")
        key = _text(idempotency_key, "INTERVIEW_PLAN_IDEMPOTENCY_REQUIRED", 1, 160)
        reference = _text(job_analysis_reference, "INTERVIEW_PLAN_JOB_ANALYSIS_REQUIRED", 10, 250)
        if type(plan_version) is not int or plan_version < 1:
            raise InterviewPlanError("INTERVIEW_PLAN_VERSION_INVALID")
        rubric = _rubric(criteria)
        command_hash = _digest({
            "action": "CREATE", "tenant_id": tenant,
            "requisition_id": req, "plan_version": plan_version,
            "job_analysis_reference": reference, "criteria": rubric, "actor": actor,
        })
        try:
            previous = self._replay(tenant, key, command_hash, session)
            if previous is not None:
                return previous
            identifier = "IAP-" + secrets.token_hex(16).upper()
            now = _clock()
            row = {
                "tenant_id": tenant, "requisition_id": req,
                "plan_id": identifier, "plan_version": plan_version,
                "job_analysis_reference": reference, "criteria": rubric,
                "rubric_fingerprint": _digest({
                    "tenant_id": tenant, "requisition_id": req,
                    "plan_id": identifier, "plan_version": plan_version,
                    "job_analysis_reference": reference, "criteria": rubric,
                }),
                "status": "DRAFT", "revision": 1,
                "created_by_principal_id": actor,
                "decided_by_principal_id": None, "decision_reason": None,
                "created_at": now, "updated_at": now,
                "schema": SCHEMA, "version": VERSION,
            }
            self.records.insert_one(dict(row), session=session)
            return self._event(
                tenant=tenant, plan=identifier, revision=1,
                key=key, digest=command_hash, actor=actor, action="CREATE",
                row=row, session=session,
            )
        except InterviewPlanError:
            raise
        except DuplicateKeyError as error:
            raise InterviewPlanConflict("INTERVIEW_PLAN_CREATE_CONFLICT") from error
        except PyMongoError as error:
            raise InterviewPlanError("INTERVIEW_PLAN_WRITE_UNAVAILABLE") from error

    def transition(self, *, tenant_id: str, plan_id: str, expected_revision: int,
                   action: str, actor_principal_id: str, reason_code: str,
                   idempotency_key: str, session: object,
                   founder_compensating_control: bool = False,
                   founder_designation_ref: str | None = None,
                   control_risk_acknowledged: bool = False) -> dict[str, object]:
        """Independent check, or separately admitted WILSY Founder risk acceptance."""
        if session is None:
            raise InterviewPlanError("INTERVIEW_PLAN_TRANSACTION_REQUIRED")
        tenant = _text(tenant_id, "INTERVIEW_PLAN_TENANT_REQUIRED")
        plan = _text(plan_id, "INTERVIEW_PLAN_ID_INVALID")
        actor = _text(actor_principal_id, "INTERVIEW_PLAN_ACTOR_REQUIRED")
        reason = _text(reason_code, "INTERVIEW_PLAN_REASON_REQUIRED", 4, 120)
        key = _text(idempotency_key, "INTERVIEW_PLAN_IDEMPOTENCY_REQUIRED", 1, 160)
        if PLAN_ID.fullmatch(plan) is None or type(expected_revision) is not int or expected_revision < 1:
            raise InterviewPlanError("INTERVIEW_PLAN_REVISION_INVALID")
        if action not in ("SUBMIT", "APPROVE", "REJECT"):
            raise InterviewPlanError("INTERVIEW_PLAN_ACTION_INVALID")
        if founder_compensating_control:
            if (tenant != "WILSYTENANT-4CD2FZ4O" or action not in ("APPROVE", "REJECT")
                    or control_risk_acknowledged is not True):
                raise InterviewPlanConflict("INTERVIEW_PLAN_FOUNDER_CONTROL_DENIED")
            designation_ref = _text(
                founder_designation_ref, "INTERVIEW_PLAN_FOUNDER_EVIDENCE_REQUIRED",
                10, 160,
            )
        else:
            if founder_designation_ref is not None or control_risk_acknowledged:
                raise InterviewPlanConflict("INTERVIEW_PLAN_FOUNDER_CONTROL_DENIED")
            designation_ref = None
        digest_basis = {
            "action": action, "tenant": tenant, "plan_id": plan,
            "expected_revision": expected_revision, "actor": actor, "reason": reason,
        }
        if founder_compensating_control:
            digest_basis.update({
                "control_mode": "FOUNDER_COMPENSATING_CONTROL",
                "founder_designation_ref": designation_ref,
                "control_risk_acknowledged": True,
            })
        digest = _digest(digest_basis)
        try:
            replay = self._replay(tenant, key, digest, session)
            if replay is not None:
                return replay
            current = self.records.find_one(
                {"tenant_id": tenant, "plan_id": plan}, session=session,
            )
            if current is None:
                raise InterviewPlanNotFound("INTERVIEW_PLAN_NOT_FOUND")
            _public(current)
            if current["revision"] != expected_revision:
                raise InterviewPlanConflict("INTERVIEW_PLAN_STALE_REVISION")
            if action == "SUBMIT":
                if current["status"] != "DRAFT" or actor != current["created_by_principal_id"]:
                    raise InterviewPlanConflict("INTERVIEW_PLAN_SUBMIT_AUTHORITY_DENIED")
                status = "SUBMITTED"
            else:
                if current["status"] != "SUBMITTED":
                    raise InterviewPlanConflict("INTERVIEW_PLAN_INDEPENDENT_CHECKER_REQUIRED")
                if actor == current["created_by_principal_id"] and not founder_compensating_control:
                    raise InterviewPlanConflict("INTERVIEW_PLAN_INDEPENDENT_CHECKER_REQUIRED")
                status = "APPROVED" if action == "APPROVE" else "REJECTED"
            changes: dict[str, object] = {
                "revision": expected_revision + 1, "status": status,
                "updated_at": _clock(),
            }
            if action != "SUBMIT":
                changes["decided_by_principal_id"] = actor
                changes["decision_reason"] = reason
                if founder_compensating_control:
                    changes["decision_control_mode"] = "FOUNDER_COMPENSATING_CONTROL"
                    changes["founder_designation_ref"] = designation_ref
                    changes["control_risk_acknowledged"] = True
            updated = dict(current)
            updated.update(changes)
            matched = self.records.update_one(
                {"tenant_id": tenant, "plan_id": plan,
                 "revision": expected_revision, "status": current["status"]},
                {"$set": changes}, session=session,
            )
            if matched.matched_count != 1:
                raise InterviewPlanConflict("INTERVIEW_PLAN_CONCURRENT_CHANGE")
            return self._event(
                tenant=tenant, plan=plan, revision=expected_revision + 1,
                key=key, digest=digest, actor=actor, action=action,
                row=updated, session=session,
            )
        except InterviewPlanError:
            raise
        except DuplicateKeyError as error:
            raise InterviewPlanConflict("INTERVIEW_PLAN_REVISION_CONFLICT") from error
        except PyMongoError as error:
            raise InterviewPlanError("INTERVIEW_PLAN_WRITE_UNAVAILABLE") from error

    def get(self, *, tenant_id: str, plan_id: str, session: object) -> dict[str, object]:
        """Read one fingerprint-verified exact-tenant assessment policy."""
        tenant = _text(tenant_id, "INTERVIEW_PLAN_TENANT_REQUIRED")
        plan = _text(plan_id, "INTERVIEW_PLAN_ID_INVALID")
        if session is None or PLAN_ID.fullmatch(plan) is None:
            raise InterviewPlanError("INTERVIEW_PLAN_READ_INVALID")
        try:
            row = self.records.find_one(
                {"tenant_id": tenant, "plan_id": plan}, session=session,
            )
            if row is None:
                raise InterviewPlanNotFound("INTERVIEW_PLAN_NOT_FOUND")
            return _public(row)
        except InterviewPlanError:
            raise
        except PyMongoError as error:
            raise InterviewPlanError("INTERVIEW_PLAN_READ_UNAVAILABLE") from error

    def list_submitted(self, *, tenant_id: str, limit: int,
                       session: object) -> dict[str,object]:
        """Bound complete-source query of submitted role plans for checker queue.

        A result contains no candidate personal data, and does not grant
        authority to decide: the independent checker command still verifies
        live requisition and maker-checker source before changing status.
        """
        tenant=_text(tenant_id,"INTERVIEW_PLAN_TENANT_REQUIRED")
        if session is None or type(limit) is not int or not 1<=limit<=20:
            raise InterviewPlanError("INTERVIEW_PLAN_PAGE_INVALID")
        try:
            rows=list(self.records.find(
                {"tenant_id":tenant,"status":"SUBMITTED"},session=session,
            ).sort([("updated_at",-1),("plan_id",1)]).limit(limit+1))
            return {"items":[_public(row) for row in rows[:limit]],
                    "limit":limit,"has_more":len(rows)>limit}
        except InterviewPlanError:
            raise
        except PyMongoError as error:
            raise InterviewPlanError("INTERVIEW_PLAN_READ_UNAVAILABLE") from error

    def list_requisition(self, *, tenant_id: str, requisition_id: str,
                         limit: int, session: object) -> list[dict[str, object]]:
        """Bound authorized requisition plan history without implying approval."""
        tenant = _text(tenant_id, "INTERVIEW_PLAN_TENANT_REQUIRED")
        req = _text(requisition_id, "INTERVIEW_PLAN_REQUISITION_REQUIRED")
        if session is None or type(limit) is not int or not 1 <= limit <= 100:
            raise InterviewPlanError("INTERVIEW_PLAN_PAGE_INVALID")
        try:
            return [_public(row) for row in self.records.find(
                {"tenant_id": tenant, "requisition_id": req}, session=session,
            ).sort([("plan_version", -1), ("plan_id", 1)]).limit(limit)]
        except InterviewPlanError:
            raise
        except PyMongoError as error:
            raise InterviewPlanError("INTERVIEW_PLAN_READ_UNAVAILABLE") from error


# ARTIFACT: tools/eos/saas/hr/interview_assessment_plan_registry.py
# VERSION: v1.2.0-WILSY-FOUNDER-PLAN-RISK-ACCEPTANCE
# AUTHORITY BOUNDARY: Maker/checker commands separated by independently authenticated API.
# TENANT POSTURE: Exact tenant, approved requisition checked by caller, immutable rubric.
# FAIL-CLOSED POSTURE: No approved policy inferred from draft or client.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
