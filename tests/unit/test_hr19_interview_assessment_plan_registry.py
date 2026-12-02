"""TITLE: WILSY HR19 structured assessment plan registry regression.
VERSION: v1.1.0-HR21-FOUNDER-CONTROL-REGRESSION
AUTHORITY: WILSY OS Core Governance.
EPITOME: Certify role-specific anchor, weights, independence, revision and replay.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_interview_assessment_plan_registry.py
COLLABORATION / OWNERSHIP: Canonical plan registry and authenticated plan router.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-HR21-FOUNDER-CONTROL-REGRESSION certifies WILSY-only risk-acknowledged Founder decision receipts, independent checker denial, paying-tenant isolation and exact replay.
HISTORICAL CHANGELOG: v1.0.0-HR19-PLAN-MAKER-CHECKER-REGRESSION — Synthetic draft,
    submit, independent approval and source-readback integrity tests.
COMPLIANCE: AGENTS.md; POPIA section 19; South African employment fairness.
SECURITY / PRIVACY POSTURE: No candidate PII; all questions synthetic.
TENANT BOUNDARY: Tenant isolation at each read, replay and event.
AUTHORITY BOUNDARY: Independent checker required; no hidden plan approval.
FINANCIAL AUTHORITY BOUNDARY: No pay/headcount execution.
"""
from __future__ import annotations

from copy import deepcopy
from types import SimpleNamespace

import pytest

from tools.eos.saas.hr.interview_assessment_plan_registry import (
    InterviewAssessmentPlanRegistry, InterviewPlanError,
    InterviewPlanConflict, InterviewPlanNotFound,
)


class Collection:
    """Small deterministic Mongo-like source for source-history contracts."""

    def __init__(self):
        """Own rows and index definitions without external side effects."""
        self.rows = []
        self.indexes = []

    def create_index(self, fields, **kwargs):
        """Record unique index claims before writing."""
        self.indexes.append((fields,kwargs))

    def find_one(self, predicate, *, session):
        """Read a deep copy from only matching source-scoped rows."""
        assert session is not None
        return next((deepcopy(r) for r in self.rows if all(
            r.get(k)==v for k,v in predicate.items()
        )),None)

    def insert_one(self,row,*,session):
        """Persist a new immutable test source row."""
        assert session is not None
        self.rows.append(deepcopy(row))
        return SimpleNamespace(inserted_id=len(self.rows))

    def update_one(self,predicate,changes,*,session):
        """Implement revision-checked atomic source updates for test fixtures."""
        assert session is not None
        for row in self.rows:
            if all(row.get(k)==v for k,v in predicate.items()):
                row.update(deepcopy(changes["$set"]))
                return SimpleNamespace(matched_count=1)
        return SimpleNamespace(matched_count=0)

    def find(self,predicate,*,session):
        """Return exact-scope sorted page for source-retrieval testing."""
        assert session is not None
        return Cursor([deepcopy(r) for r in self.rows if all(
            r.get(k)==v for k,v in predicate.items()
        )])


class Cursor:
    """Bounded synthetic source query result."""

    def __init__(self,rows):
        """Own the isolated query projection."""
        self.rows=rows

    def sort(self,fields):
        """Apply Mongo-compatible stable plan version sorting."""
        for name,direction in reversed(fields):
            self.rows.sort(key=lambda row:row[name],reverse=direction<0)
        return self

    def limit(self,value):
        """Return at most the bounded requested count."""
        self.rows=self.rows[:value]
        return self

    def __iter__(self):
        """Allow list materialization in plan source readback."""
        return iter(self.rows)


def rubric():
    """Build four realistic but synthetic role-specific anchored criteria."""
    return [{
        "code":code,
        "question":f"For this approved job, describe an example demonstrating {code}.",
        "anchors":{
            "1":"No job-related behaviour was demonstrated.",
            "3":"Relevant job-related behaviour was demonstrated.",
            "5":"Consistent and independent evidence of strong job behaviour.",
        },
        "weight_basis_points":2500,
    } for code in (
        "role_competence","problem_solving","communication","professional_conduct",
    )]


def source():
    """Build isolated exact-tenant registry and caller session reference."""
    records,events=Collection(),Collection()
    InterviewAssessmentPlanRegistry.ensure_indexes(records,events)
    return InterviewAssessmentPlanRegistry(records,events),records,events,object()


def create(registry,tx,**changes):
    """Prepare synthetic policy without creating a candidate or employee."""
    fields={
        "tenant_id":"tenant-A","requisition_id":"REQ-A","plan_version":1,
        "job_analysis_reference":"job-analysis://approved-REQ-A",
        "criteria":rubric(),"actor_principal_id":"hr-manager-A",
        "idempotency_key":"prepare-A","session":tx,**changes,
    }
    return registry.create(**fields)


def change(registry,tx,row,action,actor,key):
    """Issue one revisioned maker/checker command."""
    return registry.transition(
        tenant_id="tenant-A",plan_id=row["plan_id"],
        expected_revision=row["revision"],action=action,
        actor_principal_id=actor,reason_code="approved job related criteria",
        idempotency_key=key,session=tx,
    )


def test_job_specific_draft_submit_independent_approval_and_replay():
    """One job-linked frozen rubric survives immutable decision readback."""
    registry,records,events,tx=source()
    draft=create(registry,tx)
    assert draft["status"]=="DRAFT" and draft["revision"]==1
    assert len(draft["criteria"])==4
    assert create(registry,tx)==draft
    submitted=change(registry,tx,draft,"SUBMIT","hr-manager-A","submit-A")
    assert submitted["status"]=="SUBMITTED"
    approved=change(registry,tx,submitted,"APPROVE","hr-director-B","approve-A")
    assert approved["status"]=="APPROVED"
    assert approved["decided_by_principal_id"]=="hr-director-B"
    assert approved["rubric_fingerprint"]==draft["rubric_fingerprint"]
    assert registry.get(tenant_id="tenant-A",plan_id=draft["plan_id"],session=tx)==approved
    assert registry.list_requisition(
        tenant_id="tenant-A",requisition_id="REQ-A",limit=10,session=tx,
    )==[approved]
    assert len(events.rows)==3
    assert change(registry,tx,submitted,"APPROVE","hr-director-B","approve-A")==approved
    with pytest.raises(InterviewPlanNotFound):
        registry.get(tenant_id="tenant-B",plan_id=draft["plan_id"],session=tx)


def test_maker_cannot_self_approve_or_diverge_replay():
    """No single actor can authorize the job standard it submitted."""
    registry,records,events,tx=source()
    draft=create(registry,tx)
    submitted=change(registry,tx,draft,"SUBMIT","hr-manager-A","submit-A")
    with pytest.raises(InterviewPlanConflict,match="INDEPENDENT_CHECKER"):
        change(registry,tx,submitted,"APPROVE","hr-manager-A","self-approve")
    with pytest.raises(InterviewPlanConflict,match="DIVERGENT_REPLAY"):
        create(registry,tx,job_analysis_reference="job-analysis://different-REQ-A")
    assert len(events.rows)==2


def test_role_questions_weights_and_anchors_are_mandatory():
    """Incomplete or arbitrary scoring descriptions cannot become approved plans."""
    registry,records,events,tx=source()
    invalid=[
        rubric()[:-1],
        [{**x,"weight_basis_points":2000} for x in rubric()],
        [{**x,"anchors":{"1":"Missing all role evidence.","3":"Role evidence present."}} for x in rubric()],
        [{**x,"question":"too short"} for x in rubric()],
    ]
    for count,criteria in enumerate(invalid):
        with pytest.raises(InterviewPlanError):
            create(registry,tx,idempotency_key=f"bad-{count}",criteria=criteria)
    assert records.rows==[] and events.rows==[]


def test_approved_rubric_tampering_is_detected():
    """A mutated source question fails cryptographic projection verification."""
    registry,records,events,tx=source()
    row=create(registry,tx)
    records.rows[0]["criteria"][0]["question"]="A different unrelated question was substituted."
    with pytest.raises(InterviewPlanError,match="FINGERPRINT_MISMATCH"):
        registry.get(tenant_id="tenant-A",plan_id=row["plan_id"],session=tx)



def test_wilsy_founder_explicit_risk_acceptance_is_distinct_from_checker():
    """Founder authority mode has immutable receipt; ordinary self-approval denies."""
    registry,records,events,tx=source()
    draft=create(registry,tx,tenant_id="WILSYTENANT-4CD2FZ4O")
    submitted=registry.transition(
        tenant_id="WILSYTENANT-4CD2FZ4O",plan_id=draft["plan_id"],
        expected_revision=1,action="SUBMIT",actor_principal_id="hr-manager-A",
        reason_code="Send scoring standard for approval",
        idempotency_key="founder-submit",session=tx,
    )
    with pytest.raises(InterviewPlanConflict,match="INDEPENDENT_CHECKER"):
        registry.transition(
            tenant_id="WILSYTENANT-4CD2FZ4O",plan_id=draft["plan_id"],
            expected_revision=2,action="APPROVE",actor_principal_id="hr-manager-A",
            reason_code="ordinary same principal disallowed",
            idempotency_key="ordinary-deny",session=tx,
        )
    with pytest.raises(InterviewPlanConflict,match="FOUNDER_CONTROL_DENIED"):
        registry.transition(
            tenant_id="WILSYTENANT-4CD2FZ4O",plan_id=draft["plan_id"],
            expected_revision=2,action="APPROVE",actor_principal_id="hr-manager-A",
            reason_code="Founder control risk accepted",
            idempotency_key="no-ack",session=tx,
            founder_compensating_control=True,
            founder_designation_ref="WILSY-INSTITUTIONAL-FOUNDER-DESIGNATION-20261120",
        )
    approved=registry.transition(
        tenant_id="WILSYTENANT-4CD2FZ4O",plan_id=draft["plan_id"],
        expected_revision=2,action="APPROVE",actor_principal_id="hr-manager-A",
        reason_code="Owner reviewed role criteria and accepts self-review risk",
        idempotency_key="explicit-founder-approve",session=tx,
        founder_compensating_control=True,control_risk_acknowledged=True,
        founder_designation_ref="WILSY-INSTITUTIONAL-FOUNDER-DESIGNATION-20261120",
    )
    assert approved["status"]=="APPROVED"
    assert approved["revision"]==3
    assert approved["decision_control_mode"]=="FOUNDER_COMPENSATING_CONTROL"
    assert approved["control_risk_acknowledged"] is True
    assert approved["decided_by_principal_id"]=="hr-manager-A"
    assert events.rows[-1]["receipt"]==approved
    assert events.rows[-1]["action"]=="APPROVE"
    assert registry.transition(
        tenant_id="WILSYTENANT-4CD2FZ4O",plan_id=draft["plan_id"],
        expected_revision=2,action="APPROVE",actor_principal_id="hr-manager-A",
        reason_code="Owner reviewed role criteria and accepts self-review risk",
        idempotency_key="explicit-founder-approve",session=tx,
        founder_compensating_control=True,control_risk_acknowledged=True,
        founder_designation_ref="WILSY-INSTITUTIONAL-FOUNDER-DESIGNATION-20261120",
    )==approved
    with pytest.raises(InterviewPlanConflict,match="DIVERGENT_REPLAY"):
        registry.transition(
            tenant_id="WILSYTENANT-4CD2FZ4O",plan_id=draft["plan_id"],
            expected_revision=2,action="APPROVE",actor_principal_id="hr-manager-A",
            reason_code="Different rationale changes command fingerprint",
            idempotency_key="explicit-founder-approve",session=tx,
            founder_compensating_control=True,control_risk_acknowledged=True,
            founder_designation_ref="WILSY-INSTITUTIONAL-FOUNDER-DESIGNATION-20261120",
        )


def test_paying_tenant_cannot_use_founder_control_even_with_acknowledgement():
    registry,records,events,tx=source()
    draft=create(registry,tx)
    submitted=change(registry,tx,draft,"SUBMIT","hr-manager-A","submit-A")
    with pytest.raises(InterviewPlanConflict,match="FOUNDER_CONTROL_DENIED"):
        registry.transition(
            tenant_id="tenant-A",plan_id=submitted["plan_id"],
            expected_revision=2,action="APPROVE",actor_principal_id="hr-manager-A",
            reason_code="Payment customer attempt to self-approve",
            idempotency_key="cross-tenant-founder-deny",session=tx,
            founder_compensating_control=True,control_risk_acknowledged=True,
            founder_designation_ref="WILSY-INSTITUTIONAL-FOUNDER-DESIGNATION-20261120",
        )
    assert events.rows[-1]["action"]=="SUBMIT"
    assert records.rows[0]["status"]=="SUBMITTED"


# ARTIFACT: tests/unit/test_hr19_interview_assessment_plan_registry.py
# VERSION: v1.1.0-HR21-FOUNDER-CONTROL-REGRESSION
# AUTHORITY BOUNDARY: Distinct source checker; API independently verifies IAM.
# TENANT POSTURE: Tenant-first immutable policy and replay.
# FAIL-CLOSED POSTURE: Unapproved, incomplete or tampered policy denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
