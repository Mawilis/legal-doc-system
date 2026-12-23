"""TITLE: WILSY HR19 approved-plan round scorecard HTTP contracts.
VERSION: v1.4.0-COMPLETED-EVIDENCE-RECONCILIATION
CHANGELOG: v1.4.0-COMPLETED-EVIDENCE-RECONCILIATION verifies exact-revision scorecard and recommendation repair for legacy completed interviews, including own attendance, non-overwrite, idempotent replay and authenticated identity.
AUTHORITY: WILSY OS Core Governance.
EPITOME: Deny non-panel, stale and unapproved interview scoring before custody.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_round_scorecard_http.py
COLLABORATION / OWNERSHIP: Interview session HTTP, approved plan and round registry.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.2.0-HR19-NO-POSTHOC-RUBRIC-SUBSTITUTION blocks post-booking substitution of an approved role plan or its immutable fingerprint before protected evidence read.\nHISTORICAL CHANGELOG: v1.1.0-HR19-IMMUTABLE-BOOKING-PLAN-TEST certifies scorer accepts only a plan ID/digest already frozen at scheduled interview booking.\nHISTORICAL CHANGELOG: v1.0.0-HR19-ROUND-PANEL-PLAN-AUTHORIZATION adds direct post-IAM
    tests for current panel, approved plan, custody and inactive source refusal.
COMPLIANCE: AGENTS.md; POPIA section 19; employment assessment fairness.
SECURITY / PRIVACY POSTURE: Synthetic identity and fake private evidence.
TENANT BOUNDARY: Exact tenant, candidate/requisition/round/actor requirements.
AUTHORITY BOUNDARY: Real FastAPI IAM dependencies tested by separate HTTP suite.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from tools.eos.api import interview_session_router as route
from tools.eos.saas.domain.candidate_evidence import CandidateEvidenceKind

TENANT="TENANT-A"
CID="CND-A"
IID="IVS-"+"A"*32
PLAN="IAP-"+"B"*32
ACTOR="reviewer-A"
START=datetime(2027,1,11,10,tzinfo=timezone.utc)
CONTEXT=SimpleNamespace(
    tenant_id=TENANT,identity=SimpleNamespace(identity_id=ACTOR),
)


class Session:
    """Mutable current interview source, no fake identity authority."""

    status="IN_PROGRESS"
    revision=4
    panel=[ACTOR]
    candidate_id=CID
    assessment_plan_id=PLAN
    assessment_plan_fingerprint="a"*128

    def get(self,*,tenant_id,interview_id,session):
        """Return the exact transaction-owned session identity."""
        assert tenant_id==TENANT and interview_id==IID and session is not None
        return {
            "tenant_id":TENANT,"interview_id":IID,
            "candidate_id":self.candidate_id,"requisition_id":"REQ-A",
            "candidate_revision":3,"revision":self.revision,"status":self.status,
            "booking":{
                "interview_type":"STRUCTURED","channel":"VIDEO",
                "location_reference":"approved-location",
                "starts_at":START.isoformat(),
                "ends_at":(START+timedelta(minutes=60)).isoformat(),
                "panel_principal_ids":self.panel,
                "assessment_plan_id":self.assessment_plan_id,
                "assessment_plan_fingerprint":self.assessment_plan_fingerprint,
                "competency_codes":[
                    "role_competence","problem_solving",
                    "communication","professional_conduct",
                ],
            },
        }


class Collection:
    """Expose only the exact immutable-evidence existence query used by repair."""

    existing=None

    def find_one(self,query,*,session):
        assert session is not None
        return self.existing


class DB:
    """Expose inert Mongo collections after exact source admission."""

    def __getitem__(self,key):
        """Return an opaque collection handle for mocked source registries."""
        return Collection()


class PlanRegistry:
    """Return previously approved job-specific assessment source."""

    status="APPROVED"
    gets=0

    def __init__(self,*args):
        """Bind source collection handles."""

    def get(self,*,tenant_id,plan_id,session):
        """Assert exact approved-policy identity in source transaction."""
        assert tenant_id==TENANT and plan_id==PLAN and session is not None
        PlanRegistry.gets+=1
        return {
            "tenant_id":TENANT,"requisition_id":"REQ-A",
            "plan_id":PLAN,"plan_version":1,"status":self.status,
            "rubric_fingerprint":"a"*128,
            "criteria":[{"code":code} for code in (
                "role_competence","problem_solving",
                "communication","professional_conduct",
            )],
        }


class Evidence:
    """Return protected source metadata, not applicant PII."""

    gets=0

    def __init__(self,*args):
        """Bind custody handles."""

    def get(self,*,tenant_id,candidate_id,evidence_id,evidence_version_id,session):
        """Return known exact candidate evidence reference and digest."""
        assert (tenant_id,candidate_id,evidence_id,evidence_version_id)==(
            TENANT,CID,"ev","one",
        )
        Evidence.gets+=1
        return SimpleNamespace(
            evidence_kind=CandidateEvidenceKind.CANDIDATE_PROFILE,
            content_digest_sha3_512="b"*128,
        )


class Scores:
    """Count persisted round scorecards only after all source checks pass."""

    writes=0
    recording_status=None

    def __init__(self,*args):
        """Bind immutable ledger collection handles."""

    def record(self,**kwargs):
        """Assert caller did not substitute actor or plan during transaction."""
        assert kwargs["reviewer_principal_id"]==ACTOR
        assert kwargs["interview_id"]==IID
        assert kwargs["approved_plan"]["status"]=="APPROVED"
        if Collection.existing is not None:
            raise route.InterviewRoundScorecardConflict("INTERVIEW_ROUND_REVIEWER_ALREADY_SCORED")
        Scores.recording_status=kwargs["interview_status_at_recording"]
        Scores.writes+=1
        return {
            "tenant_id":TENANT,"candidate_id":CID,"interview_id":IID,
            "scorecard_id":"IRS-"+"F"*32,
        }


class Attendance:
    """Expose only the authenticated interviewer's exact-revision self attendance."""

    rows=[{"principal_id":ACTOR,"interview_revision":4,"status":"ATTENDED"}]

    def list_panel(self,*,tenant_id,interview_id,session):
        assert tenant_id==TENANT and interview_id==IID and session is not None
        return self.rows


class Outcomes:
    """Expose immutable recommendation history for the completed-record repair gate."""

    rows=[]
    recommendation_writes=0

    def panel(self,*,tenant_id,interview_id,session):
        assert tenant_id==TENANT and interview_id==IID and session is not None
        return self.rows

    def recommend(self,**kwargs):
        if any(row.get("reviewer_principal_id")==kwargs["reviewer_principal_id"] for row in Outcomes.rows):
            raise route.InterviewOutcomeConflict("INTERVIEW_REVIEWER_ALREADY_RECOMMENDED")
        Outcomes.recommendation_writes+=1
        assert kwargs["reviewer_principal_id"]==ACTOR
        assert kwargs["interview_revision"]==4
        return {"recommendation_id":"IRV-"+"A"*32,"scorecard_id":kwargs["scorecard_id"]}


def setup(monkeypatch):
    """Create deterministic post-FastAPI IAM test boundary without source writes."""
    Session.status="IN_PROGRESS"
    Session.revision=4
    Session.panel=[ACTOR]
    Session.candidate_id=CID
    Session.assessment_plan_id=PLAN
    Session.assessment_plan_fingerprint="a"*128
    PlanRegistry.status="APPROVED"
    PlanRegistry.gets=0
    Evidence.gets=0
    Scores.writes=0
    Scores.recording_status=None
    Collection.existing=None
    Outcomes.rows=[]
    Outcomes.recommendation_writes=0
    Attendance.rows=[{"principal_id":ACTOR,"interview_revision":4,"status":"ATTENDED"}]
    monkeypatch.setattr(route,"_attendance",lambda:Attendance())
    monkeypatch.setattr(route,"_outcomes",lambda:Outcomes())
    monkeypatch.setattr(route,"get_database",lambda:DB())
    monkeypatch.setattr(route,"InterviewAssessmentPlanRegistry",PlanRegistry)
    monkeypatch.setattr(route,"CandidateEvidenceRegistry",Evidence)
    monkeypatch.setattr(route,"InterviewRoundScorecardRegistry",Scores)
    monkeypatch.setattr(route,"_admit_candidate",lambda *args,**kwargs:None)
    monkeypatch.setattr(route,"_verify_panel_current",lambda *args,**kwargs:None)
    monkeypatch.setattr(route,"_source_transaction",
                        lambda callback,*,mutate:callback(Session(),object(),object(),object()))


def body():
    """Produce strict source revision and protected digest scoring request."""
    return route.RoundScorecardCreate(
        expected_candidate_revision=3,expected_interview_revision=4,
        plan_id=PLAN,
        scores={
            "role_competence":4,"problem_solving":3,
            "communication":4,"professional_conduct":3,
        },
        observations={
            "role_competence":"Explained an architecture decision and its trade-offs.",
            "problem_solving":"Worked through the scenario and tested two viable approaches.",
            "communication":"Clarified assumptions and communicated the reasoning clearly.",
            "professional_conduct":"Acknowledged uncertainty and identified validation steps.",
        },
    )


def call():
    """Execute scoring command after injected IAM with no fake attendee state."""
    return asyncio.run(route.record_interview_round_scorecard(
        candidate_id=CID,interview_id=IID,body=body(),
        idempotency_key="round-A",context=CONTEXT,
    ))


def test_current_panel_member_can_record_approved_role_assessment(monkeypatch):
    """An active assigned reviewer with approved rubric and custody can score."""
    setup(monkeypatch)
    receipt=call()
    assert receipt["scorecard_id"].startswith("IRS-")
    assert Scores.writes==1 and Evidence.gets==0 and PlanRegistry.gets==1
    assert Scores.recording_status=="IN_PROGRESS"


def test_completed_legacy_interview_allows_only_missing_exact_reviewer_evidence(monkeypatch):
    """A completed legacy record can be repaired by its assigned reviewer with immutable status provenance."""
    setup(monkeypatch)
    Session.status="COMPLETED"
    receipt=call()
    assert receipt["scorecard_id"].startswith("IRS-")
    assert Scores.writes==1 and Scores.recording_status=="COMPLETED"



def test_completed_interview_assessment_repair_requires_own_exact_revision_attendance(monkeypatch):
    """No reviewer may backfill a completed interview they did not acknowledge attending."""
    setup(monkeypatch)
    Session.status="COMPLETED"
    Attendance.rows=[]
    with pytest.raises(HTTPException) as error:
        call()
    assert error.value.detail=="INTERVIEW_ROUND_RECONCILIATION_ATTENDANCE_REQUIRED"
    assert Scores.writes==0


def test_completed_interview_reconciliation_refuses_to_replace_existing_scorecard(monkeypatch):
    """The reconciliation path never overwrites or duplicates a reviewer's score."""
    setup(monkeypatch)
    Session.status="COMPLETED"
    Collection.existing={"scorecard_id":"IRS-"+"A"*32}
    with pytest.raises(route.InterviewRoundScorecardConflict):
        call()
    assert Scores.writes==0


@pytest.mark.parametrize(("status","revision","panel","candidate","code"),[
    ("SCHEDULED",4,[ACTOR],CID,"INTERVIEW_ROUND_SOURCE_NOT_CURRENT"),
    ("IN_PROGRESS",5,[ACTOR],CID,"INTERVIEW_ROUND_SOURCE_NOT_CURRENT"),
    ("IN_PROGRESS",4,["other-reviewer"],CID,"INTERVIEW_ROUND_REVIEWER_NOT_ASSIGNED"),
    ("IN_PROGRESS",4,[ACTOR],"other-candidate","INTERVIEW_ROUND_SESSION_NOT_FOUND"),
])
def test_stale_foreign_inactive_or_unassigned_source_denies_without_write(
    monkeypatch,status,revision,panel,candidate,code,
):
    """No policy or private evidence is accessed on denied reviewer source."""
    setup(monkeypatch)
    Session.status=status
    Session.revision=revision
    Session.panel=panel
    Session.candidate_id=candidate
    with pytest.raises(HTTPException) as error:
        call()
    assert error.value.detail==code
    assert Scores.writes==0 and Evidence.gets==0 and PlanRegistry.gets==0



def test_completed_legacy_interview_allows_assigned_reviewer_recommendation(monkeypatch):
    """A late recommendation is allowed only after the exact own scorecard is verified."""
    setup(monkeypatch)
    Session.status="COMPLETED"
    scorecard_id="IRS-"+"F"*32
    monkeypatch.setattr(route,"_verified_scorecard",lambda **kwargs:{
        "candidate_revision":3,"reviewer_principal_id":ACTOR,
        "interview_id":IID,"interview_revision":4,"requisition_id":"REQ-A",
        "fingerprint":"f"*128,
    })
    body=route.InterviewRecommendationBody(
        scorecard_id=scorecard_id,recommendation="ADVANCE",
        reason_code="INDEPENDENT_ASSESSMENT_REVIEWED",
    )
    receipt=asyncio.run(route.record_interview_recommendation(
        candidate_id=CID,interview_id=IID,body=body,
        idempotency_key="recommend-completed-A",context=CONTEXT,
    ))
    assert receipt["scorecard_id"]==scorecard_id
    assert Outcomes.recommendation_writes==1



def test_completed_interview_recommendation_repair_requires_own_exact_revision_attendance(monkeypatch):
    """A recommendation cannot be backfilled by an assigned reviewer without recorded attendance."""
    setup(monkeypatch)
    Session.status="COMPLETED"
    Attendance.rows=[]
    body=route.InterviewRecommendationBody(
        scorecard_id="IRS-"+"F"*32,recommendation="ADVANCE",
        reason_code="INDEPENDENT_ASSESSMENT_REVIEWED",
    )
    with pytest.raises(HTTPException) as error:
        asyncio.run(route.record_interview_recommendation(
            candidate_id=CID,interview_id=IID,body=body,
            idempotency_key="recommend-completed-no-attendance",context=CONTEXT,
        ))
    assert error.value.detail=="INTERVIEW_RECOMMENDATION_RECONCILIATION_ATTENDANCE_REQUIRED"
    assert Outcomes.recommendation_writes==0


def test_completed_interview_reconciliation_cannot_replace_existing_recommendation(monkeypatch):
    """A reviewer who already recommended cannot use repair to overwrite their judgment."""
    setup(monkeypatch)
    Session.status="COMPLETED"
    Outcomes.rows=[{"reviewer_principal_id":ACTOR}]
    monkeypatch.setattr(route,"_verified_scorecard",lambda **kwargs:{
        "candidate_revision":3,"reviewer_principal_id":ACTOR,
        "interview_id":IID,"interview_revision":4,"requisition_id":"REQ-A",
        "fingerprint":"f"*128,
    })
    body=route.InterviewRecommendationBody(
        scorecard_id="IRS-"+"F"*32,recommendation="ADVANCE",
        reason_code="INDEPENDENT_ASSESSMENT_REVIEWED",
    )
    with pytest.raises(route.InterviewOutcomeConflict):
        asyncio.run(route.record_interview_recommendation(
            candidate_id=CID,interview_id=IID,body=body,
            idempotency_key="recommend-completed-duplicate",context=CONTEXT,
        ))
    assert Outcomes.recommendation_writes==0

def test_external_evidence_requires_both_verified_reference_and_digest(monkeypatch):
    """An optional attachment cannot be partially asserted or skip custody verification."""
    setup(monkeypatch)
    partial = route.RoundScorecardCreate(
        expected_candidate_revision=3, expected_interview_revision=4, plan_id=PLAN,
        scores={"role_competence":4,"problem_solving":3,"communication":4,"professional_conduct":3},
        observations=body().observations,
        evidence_reference="candidate-evidence://ev/one", evidence_fingerprint=None,
    )
    with pytest.raises(HTTPException) as error:
        asyncio.run(route.record_interview_round_scorecard(
            candidate_id=CID, interview_id=IID, body=partial,
            idempotency_key="round-partial-evidence", context=CONTEXT,
        ))
    assert error.value.detail=="INTERVIEW_ROUND_EVIDENCE_INVALID"
    assert Evidence.gets==0 and Scores.writes==0


def test_session_frozen_plan_cannot_be_substituted_after_scheduling(monkeypatch):
    """A different approved plan or digest never authorizes scoring this round."""
    setup(monkeypatch)
    Session.assessment_plan_id="IAP-"+"C"*32
    with pytest.raises(HTTPException) as error:
        call()
    assert error.value.detail=="INTERVIEW_APPROVED_ROLE_PLAN_REQUIRED"
    assert Scores.writes==0 and Evidence.gets==0
    setup(monkeypatch)
    Session.assessment_plan_fingerprint="c"*128
    with pytest.raises(HTTPException) as error:
        call()
    assert error.value.detail=="INTERVIEW_APPROVED_ROLE_PLAN_REQUIRED"
    assert Scores.writes==0 and Evidence.gets==0


def test_unapproved_role_plan_fails_before_private_custody(monkeypatch):
    """A job plan draft is never accepted as authorized scoring standards."""
    setup(monkeypatch)
    PlanRegistry.status="DRAFT"
    with pytest.raises(HTTPException) as error:
        call()
    assert error.value.detail=="INTERVIEW_APPROVED_ROLE_PLAN_REQUIRED"
    assert Scores.writes==0 and Evidence.gets==0


# ARTIFACT: tests/unit/test_hr19_round_scorecard_http.py
# VERSION: v1.4.0-COMPLETED-EVIDENCE-RECONCILIATION
# AUTHORITY BOUNDARY: Source and panel bound before scoring; real IAM separate.
# TENANT POSTURE: Exact session/requisition/reviewer and source proof.
# FAIL-CLOSED POSTURE: No stale, foreign, inactive or draft-plan write.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
