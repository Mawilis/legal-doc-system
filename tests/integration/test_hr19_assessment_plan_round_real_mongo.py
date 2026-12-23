"""TITLE: WILSY HR19 real Mongo approved-plan multiple interview rounds.
VERSION: v1.0.0-HR19-REAL-ROLE-PLAN-ROUND-TRANSACTIONS
AUTHORITY: WILSY OS Core Governance.
EPITOME: Certify source-frozen maker-checker policy and immutable independent
    scorecards for multiple interview sessions in a real Mongo replica set.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr19_assessment_plan_round_real_mongo.py
COLLABORATION / OWNERSHIP: HR19 plan registry, round ledger, Mongo replica CI.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR19-REAL-ROLE-PLAN-ROUND-TRANSACTIONS tests persisted
    approval/revision/replay, two distinct interview rounds and cross-tenant denial.
COMPLIANCE: AGENTS.md; POPIA section 19; South African employment fairness.
SECURITY / PRIVACY POSTURE: Synthetic codes only, disposable database.
TENANT BOUNDARY: Exact tenant-first indexes, actor and source readback.
AUTHORITY BOUNDARY: Real IAM and candidate evidence tested independently.
FINANCIAL AUTHORITY BOUNDARY: No compensation or payment execution.
"""
from __future__ import annotations

import os
import uuid

from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern
import pytest

from tools.eos.saas.hr.interview_assessment_plan_registry import (
    COLLECTION as PLAN_COLLECTION, EVENT_COLLECTION as PLAN_EVENTS,
    InterviewAssessmentPlanRegistry, InterviewPlanConflict, InterviewPlanNotFound,
)
from tools.eos.saas.hr.interview_round_scorecard_registry import (
    COLLECTION as SCORE_COLLECTION, EVENT_COLLECTION as SCORE_EVENTS,
    InterviewRoundScorecardRegistry, InterviewRoundScorecardConflict,
    InterviewRoundScorecardNotFound,
)

URI=os.getenv("HIRING_TEST_MONGODB_URI")
pytestmark=pytest.mark.skipif(not URI,reason="HIRING_TEST_MONGODB_URI not configured")


def criteria():
    """Return four synthetic job-related anchored assessment competencies."""
    return [{
        "code":code,
        "question":f"Describe a workplace example of {code} for this role.",
        "anchors":{
            "1":"No relevant job-related evidence demonstrated.",
            "3":"Adequate role-related evidence demonstrated.",
            "5":"Strong and consistent job-related behaviour demonstrated.",
        },
        "weight_basis_points":2500,
    } for code in (
        "role_competence","problem_solving","communication","professional_conduct",
    )]


def test_plan_checker_and_round_source_real_replica_set():
    """Persist distinct exact-round source scorecards under same candidate revision."""
    client=MongoClient(URI,serverSelectionTimeoutMS=5000)
    database_name="hr19_round_"+uuid.uuid4().hex
    db=client[database_name]
    try:
        hello=client.admin.command("hello")
        assert hello.get("setName") and hello.get("isWritablePrimary")
        opts={
            "write_concern":WriteConcern(w="majority",j=True),
            "read_concern":ReadConcern("majority"),
        }
        plan_records=db.get_collection(PLAN_COLLECTION,**opts)
        plan_events=db.get_collection(PLAN_EVENTS,**opts)
        round_records=db.get_collection(SCORE_COLLECTION,**opts)
        round_events=db.get_collection(SCORE_EVENTS,**opts)
        InterviewAssessmentPlanRegistry.ensure_indexes(plan_records,plan_events)
        InterviewRoundScorecardRegistry.ensure_indexes(round_records,round_events)
        plans=InterviewAssessmentPlanRegistry(plan_records,plan_events)
        scores=InterviewRoundScorecardRegistry(round_records,round_events)

        def tx(command):
            """Run a caller-owned source transaction at majority/snapshot."""
            with client.start_session() as session:
                return session.with_transaction(
                    command,read_concern=ReadConcern("snapshot"),
                    write_concern=WriteConcern(w="majority",j=True),
                    read_preference=ReadPreference.PRIMARY,
                )

        args={
            "tenant_id":"TENANT-A","requisition_id":"REQ-A","plan_version":1,
            "job_analysis_reference":"job-analysis://approved-source-REQ-A",
            "criteria":criteria(),"actor_principal_id":"HR-MANAGER",
            "idempotency_key":"plan-prepare-A",
        }
        draft=tx(lambda session:plans.create(**args,session=session))
        assert draft["status"]=="DRAFT" and draft["revision"]==1
        submitted=tx(lambda session:plans.transition(
            tenant_id="TENANT-A",plan_id=draft["plan_id"],expected_revision=1,
            action="SUBMIT",actor_principal_id="HR-MANAGER",
            reason_code="requisition relevant criteria",
            idempotency_key="plan-submit-A",session=session,
        ))
        assert submitted["status"]=="SUBMITTED"
        with pytest.raises(InterviewPlanConflict,match="INDEPENDENT_CHECKER"):
            tx(lambda session:plans.transition(
                tenant_id="TENANT-A",plan_id=draft["plan_id"],expected_revision=2,
                action="APPROVE",actor_principal_id="HR-MANAGER",
                reason_code="unauthorized self approval",
                idempotency_key="self-approval-A",session=session,
            ))
        approved=tx(lambda session:plans.transition(
            tenant_id="TENANT-A",plan_id=draft["plan_id"],expected_revision=2,
            action="APPROVE",actor_principal_id="HR-DIRECTOR",
            reason_code="calibrated role requirements",
            idempotency_key="plan-approve-A",session=session,
        ))
        assert approved["status"]=="APPROVED" and approved["revision"]==3
        assert tx(lambda session:plans.get(
            tenant_id="TENANT-A",plan_id=draft["plan_id"],session=session,
        ))==approved
        assert tx(lambda session:plans.transition(
            tenant_id="TENANT-A",plan_id=draft["plan_id"],expected_revision=2,
            action="APPROVE",actor_principal_id="HR-DIRECTOR",
            reason_code="calibrated role requirements",
            idempotency_key="plan-approve-A",session=session,
        ))==approved
        with pytest.raises(InterviewPlanNotFound):
            tx(lambda session:plans.get(
                tenant_id="TENANT-B",plan_id=draft["plan_id"],session=session,
            ))

        basis={
            "tenant_id":"TENANT-A","candidate_id":"CND-A","requisition_id":"REQ-A",
            "candidate_revision":3,"interview_revision":4,
            "reviewer_principal_id":"HR-MANAGER","approved_plan":approved,
            "scores":{
                "role_competence":4,"problem_solving":3,
                "communication":4,"professional_conduct":3,
            },
            "observations":{
                "role_competence":"Explained an architecture decision and its trade-offs.",
                "problem_solving":"Worked through the scenario and tested two viable approaches.",
                "communication":"Clarified assumptions and communicated the reasoning clearly.",
                "professional_conduct":"Acknowledged uncertainty and identified validation steps.",
            },
        }
        first=tx(lambda session:scores.record(
            **basis,interview_id="IVS-"+"A"*32,
            idempotency_key="round-first",session=session,
        ))
        second=tx(lambda session:scores.record(
            **basis,interview_id="IVS-"+"B"*32,
            idempotency_key="round-second",session=session,
        ))
        assert first["scorecard_id"]!=second["scorecard_id"]
        assert first["plan_id"]==second["plan_id"]==approved["plan_id"]
        assert first["candidate_revision"]==second["candidate_revision"]==3
        assert tx(lambda session:scores.record(
            **basis,interview_id="IVS-"+"A"*32,
            idempotency_key="round-first",session=session,
        ))==first
        assert tx(lambda session:scores.get(
            tenant_id="TENANT-A",candidate_id="CND-A",
            scorecard_id=first["scorecard_id"],session=session,
        ))==first
        page=tx(lambda session:scores.list_candidate(
            tenant_id="TENANT-A",candidate_id="CND-A",
            limit=10,offset=0,session=session,
        ))
        assert page["total"]==2
        assert page["hasMore"] is False
        assert round_records.count_documents({"tenant_id":"TENANT-A"})==2
        assert round_events.count_documents({"tenant_id":"TENANT-A"})==2
        with pytest.raises(InterviewRoundScorecardConflict,match="REVIEWER_ALREADY_SCORED"):
            tx(lambda session:scores.record(
                **basis,interview_id="IVS-"+"A"*32,
                idempotency_key="duplicate-same-round",session=session,
            ))
        with pytest.raises(InterviewRoundScorecardNotFound):
            tx(lambda session:scores.get(
                tenant_id="TENANT-B",candidate_id="CND-A",
                scorecard_id=first["scorecard_id"],session=session,
            ))
        assert round_records.count_documents({"tenant_id":"TENANT-A"})==2
    finally:
        client.drop_database(database_name)
        client.close()


# ARTIFACT: tests/integration/test_hr19_assessment_plan_round_real_mongo.py
# VERSION: v1.0.0-HR19-REAL-ROLE-PLAN-ROUND-TRANSACTIONS
# AUTHORITY BOUNDARY: Test registry and real Mongo; authenticated IAM separate.
# TENANT POSTURE: Exact tenant/round and independent checker readback.
# FAIL-CLOSED POSTURE: No real employee, candidate or external provider claim.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
