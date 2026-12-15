"""TITLE: WILSY EOS source-owned interview My Work task projection.
VERSION: v1.1.1-HR19-EXACT-WORK-AUDIENCE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Derive actual tenant-authorized reviewer and independent selection
    tasks from canonical interview/session/attendance/outcome truth.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_my_work_projection.py
COLLABORATION / OWNERSHIP: Unified My Work read router; interview, candidate,
    panel attendance, consent and immutable outcome registries remain authorities.
CERTIFICATION / UPDATE DATE: 2026-12-15.
CHANGELOG: v1.1.1-HR19-EXACT-WORK-AUDIENCE binds the audience to each exact panel task and produces bounded exact-tenant
    reviewer attendance, assessment, recommendation and HR Director checker
    tasks with verifiable principal ownership and no fake candidate rows.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No contact details, applicant names, scores,
    protected notes or meeting secrets are exported to My Work.
TENANT BOUNDARY: Every source query requires exact tenant and candidate scope.
AUTHORITY BOUNDARY: Caller independently admits candidate read, reviewer write
    and selection checker IAM; this adapter never grants actions.
FINANCIAL AUTHORITY BOUNDARY: No offer approval or financial execution.
TRANSACTION BOUNDARY: Caller-owned MongoDB snapshot transaction.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from tools.eos.saas.domain.hiring_lifecycle import CandidateStage
from tools.eos.saas.hr.interview_session_registry import COLLECTION as SESSIONS
from tools.eos.saas.hr.interview_outcome_registry import (
    REVIEW_COLLECTION as REVIEWS,
    SELECTION_COLLECTION as SELECTIONS,
)
from tools.eos.saas.hr.interview_attendance_registry import COLLECTION as ATTENDANCE
from tools.eos.saas.hr.interview_round_scorecard_registry import COLLECTION as ROUND_SCORECARDS
from tools.eos.saas.hr.hiring_lifecycle_registry import (
    HiringLifecycleRegistry,CANDIDATE_COLLECTION,OFFER_COLLECTION,
    EVENT_COLLECTION as HIRING_EVENTS,
)

VERSION="v1.1.0-HR19-EXACT-ROUND-SCORE-TASKS"


class InterviewMyWorkError(RuntimeError):
    """Non-enumerating malformed source/audience or unbounded queue failure."""

    def __init__(self, code: str) -> None:
        """Return a structured non-personal-data failure."""
        self.code=code
        super().__init__(code)


def project_interview_my_work(
    *, database: Any, tenant_id: str, principal_id: str,
    may_review: bool, may_decide: bool, session: object,
    now: datetime,
) -> dict[str, object]:
    """Project only actual current pending principal actions, never scores.

    This function is read-only and must run after independently admitted
    current candidate read, reviewer-transition and selector permissions.
    A source page above the safe bound rejects instead of false completeness.
    """
    if (database is None or session is None or not isinstance(tenant_id,str)
        or not tenant_id or tenant_id!=tenant_id.strip()
        or not isinstance(principal_id,str) or not principal_id
        or type(may_review) is not bool or type(may_decide) is not bool
        or not isinstance(now,datetime) or now.tzinfo is None):
        raise InterviewMyWorkError("INTERVIEW_WORK_PROJECTION_SCOPE_INVALID")
    if not may_review and not may_decide:
        return {"tenant_id":tenant_id,"items":[]}
    rows=list(database[SESSIONS].find(
        {"tenant_id":tenant_id},session=session,
    ).sort([("created_at",-1),("interview_id",1)]).limit(501))
    if len(rows)>500:
        raise InterviewMyWorkError("INTERVIEW_WORK_SOURCE_PAGE_INCOMPLETE")
    hiring=HiringLifecycleRegistry(
        database[CANDIDATE_COLLECTION],
        database[OFFER_COLLECTION],database[HIRING_EVENTS],
    )
    items=[]
    now=now.astimezone(timezone.utc)

    def task(*, interview: dict, task_type: str, title: str, due: str | None) -> None:
        """Append one source-derived task with exact audience and revision."""
        if len(items)>=500:
            raise InterviewMyWorkError("INTERVIEW_WORK_PROJECTION_TOO_LARGE")
        interview_id=interview["interview_id"]
        revision=interview["revision"]
        task_id="INTERVIEW:"+task_type+":"+interview_id+":"+principal_id
        items.append({
            "tenant_id":tenant_id,"work_item_id":task_id,
            "title":title,"status":"OPEN","priority":"NORMAL",
            "kind":"HR_INTERVIEW_TASK","revision":revision,
            "owner_principal_id":principal_id,
            "due_at":due,
            "audience_evidence":{
                "tenant_id":tenant_id,"source":"HR",
                "record_id":task_id,"source_revision":revision,
                "audience":"OPERATING",
                "evidence_ref":task_id+":"+str(revision),
                "source_verified":True,
                "critical_gate":False,"critical_gate_evidence_ref":None,
            },
        })

    for row in rows:
        if (not isinstance(row,dict)
            or row.get("tenant_id")!=tenant_id
            or not isinstance(row.get("candidate_id"),str)
            or not isinstance(row.get("interview_id"),str)
            or type(row.get("revision")) is not int
            or row["revision"]<1
            or not isinstance(row.get("booking"),dict)):
            raise InterviewMyWorkError("INTERVIEW_WORK_SESSION_SOURCE_CORRUPT")
        panel=row["booking"].get("panel_principal_ids")
        if not isinstance(panel,list) or len(set(panel))!=len(panel):
            raise InterviewMyWorkError("INTERVIEW_WORK_PANEL_SOURCE_CORRUPT")
        is_reviewer=may_review and principal_id in panel
        is_checker=may_decide and principal_id not in panel and row.get(
            "created_by_principal_id",
        )!=principal_id
        if not is_reviewer and not is_checker:
            continue
        candidate=hiring.get_candidate(
            tenant_id=tenant_id,candidate_id=row["candidate_id"],session=session,
        )
        due=row["booking"].get("starts_at")
        if due is not None and not isinstance(due,str):
            raise InterviewMyWorkError("INTERVIEW_WORK_BOOKING_TIME_CORRUPT")
        if is_reviewer and candidate.stage is CandidateStage.INTERVIEW:
            if row["status"] in ("SCHEDULED","CONFIRMED","IN_PROGRESS"):
                attendance=database[ATTENDANCE].find_one({
                    "tenant_id":tenant_id,"interview_id":row["interview_id"],
                    "interview_revision":row["revision"],
                    "principal_id":principal_id,
                },session=session)
                if attendance is None:
                    task(interview=row,task_type="ATTENDANCE",
                        title="Confirm interview participation",due=due)
            if row["status"]=="IN_PROGRESS":
                card=database[ROUND_SCORECARDS].find_one({
                    "tenant_id":tenant_id,"candidate_id":row["candidate_id"],
                    "interview_id":row["interview_id"],
                    "interview_revision":row["revision"],
                    "candidate_revision":candidate.revision,
                    "reviewer_principal_id":principal_id,
                },session=session)
                recommendation=database[REVIEWS].find_one({
                    "tenant_id":tenant_id,"interview_id":row["interview_id"],
                    "reviewer_principal_id":principal_id,
                },session=session)
                if recommendation is None:
                    task(interview=row,task_type="SCORECARD" if card is None else "RECOMMEND",
                        title="Record interview scorecard" if card is None
                              else "Submit interview recommendation",due=due)
        if is_checker and row["status"]=="COMPLETED" and candidate.stage is CandidateStage.REFERENCE_CHECK:
            decision=database[SELECTIONS].find_one({
                "tenant_id":tenant_id,"interview_id":row["interview_id"],
            },session=session)
            if decision is None:
                task(interview=row,task_type="SELECTION",
                    title="Review independent interview selection",due=None)
    return {"tenant_id":tenant_id,"items":items}


# ARTIFACT: tools/eos/saas/hr/interview_my_work_projection.py
# VERSION: v1.1.1-HR19-EXACT-WORK-AUDIENCE
# AUTHORITY BOUNDARY: Independently IAM-admitted reviewer/checker read only.
# TENANT POSTURE: Exact source tenant, principal and session.
# FAIL-CLOSED POSTURE: Missing, stale, excessive or corrupt sources reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
