"""TITLE: WILSY HR19 multi-round scorecard registry regression.
VERSION: v1.4.0-COMPLETED-EVIDENCE-RECONCILIATION
CHANGELOG: v1.4.0-COMPLETED-EVIDENCE-RECONCILIATION verifies immutable completion-time provenance and exact idempotent replay for late evidence; retains prior event proof and corruption-denial coverage.
AUTHORITY: WILSY OS Core Governance.
EPITOME: Test independent interview rounds, immutable approved-plan evidence and replay.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_interview_round_scorecard.py
COLLABORATION / OWNERSHIP: HR19 round-scorecard and assessment plan registries.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-HR19-DUAL-RECEIPT-PROOF-TEST verifies fingerprint-matched immutable event proof on round-scorecard get and page, including corruption denial.\nHISTORICAL CHANGELOG: v1.0.0-HR19-MULTI-ROUND-APPROVED-PLAN-REGRESSION certifies
    non-candidate-scoped uniqueness and evidence/approved-plan denial.
COMPLIANCE: AGENTS.md; POPIA section 19; Employment Equity Act.
SECURITY / PRIVACY POSTURE: Opaque synthetic source; no applicant PII.
TENANT BOUNDARY: Exact tenant score/read and replay.
AUTHORITY BOUNDARY: Panel IAM/custody are authenticated upstream.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from types import SimpleNamespace
import pytest

from tools.eos.saas.hr.interview_round_scorecard_registry import (
    InterviewRoundScorecardRegistry, InterviewRoundScorecardError,
    InterviewRoundScorecardConflict, InterviewRoundScorecardNotFound,
)


class Collection:
    """Test only Mongo-like immutable scorecard and command-event semantics."""

    def __init__(self):
        """Own isolated synthetic storage."""
        self.rows=[]
        self.indexes=[]

    def create_index(self,fields,**kwargs):
        """Retain uniqueness schema assertions."""
        self.indexes.append((fields,kwargs))

    def find_one(self,where,*,session):
        """Find only exact tenant/source fields."""
        assert session is not None
        return next((deepcopy(x) for x in self.rows if all(x.get(k)==v for k,v in where.items())),None)

    def insert_one(self,row,*,session):
        """Write one in-memory immutable source row."""
        assert session is not None
        self.rows.append(deepcopy(row))
        return SimpleNamespace(inserted_id=len(self.rows))

    def count_documents(self,where,*,session):
        """Count only exact predicate source matches."""
        assert session is not None
        return sum(all(x.get(k)==v for k,v in where.items()) for x in self.rows)

    def find(self,where,projection,*,session):
        """Provide bounded page of matching records without internal IDs."""
        assert session is not None
        assert projection=={"_id":False}
        return Cursor([deepcopy(x) for x in self.rows if all(
            x.get(k)==v for k,v in where.items()
        )])


class Cursor:
    """Minimal deterministic source paging contract."""

    def __init__(self,rows):
        """Own bounded response projection."""
        self.rows=rows

    def sort(self,fields):
        """Apply ordered Mongo-compatible source sort."""
        for field,order in reversed(fields):
            self.rows.sort(key=lambda x:x[field],reverse=order<0)
        return self

    def skip(self,count):
        """Skip page offset."""
        self.rows=self.rows[count:]
        return self

    def limit(self,count):
        """Limit page result count."""
        self.rows=self.rows[:count]
        return self

    def __iter__(self):
        """Iterate verified source rows."""
        return iter(self.rows)


def registry():
    """Build isolated round-based ledger and caller transaction."""
    records,events=Collection(),Collection()
    InterviewRoundScorecardRegistry.ensure_indexes(records,events)
    return InterviewRoundScorecardRegistry(records,events),records,events,object()


def approved():
    """Represent an exact-tenant independent maker/checker approved plan."""
    return {
        "tenant_id":"TENANT-A","requisition_id":"REQ-A",
        "plan_id":"IAP-"+"B"*32,"plan_version":1,
        "status":"APPROVED","rubric_fingerprint":"a"*128,
        "criteria":[{"code":code} for code in
            ("role_competence","problem_solving","communication","professional_conduct")],
    }


def create(registry,tx,**changes):
    """Issue synthetically authorized exact-round source scoring input."""
    fields={
        "tenant_id":"TENANT-A","candidate_id":"CND-A",
        "requisition_id":"REQ-A","candidate_revision":3,
        "interview_id":"IVS-"+"A"*32,"interview_revision":4,
        "reviewer_principal_id":"reviewer-A","approved_plan":approved(),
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
        "idempotency_key":"round-1","session":tx,
        **changes,
    }
    return registry.record(**fields)


def test_two_distinct_rounds_same_reviewer_and_candidate_revision():
    """Same candidate stage supports different interview identity scoring events."""
    source,records,events,tx=registry()
    first=create(source,tx)
    second=create(source,tx,interview_id="IVS-"+"D"*32,
                  idempotency_key="round-2")
    assert first["scorecard_id"]!=second["scorecard_id"]
    assert first["candidate_revision"]==second["candidate_revision"]==3
    assert first["reviewer_principal_id"]==second["reviewer_principal_id"]
    assert len(records.rows)==len(events.rows)==2
    assert create(source,tx)==first
    page=source.list_candidate(
        tenant_id="TENANT-A",candidate_id="CND-A",
        limit=10,offset=0,session=tx,
    )
    assert page["total"]==2 and page["hasMore"] is False
    with pytest.raises(InterviewRoundScorecardNotFound):
        source.get(tenant_id="TENANT-OTHER",candidate_id="CND-A",
                   scorecard_id=first["scorecard_id"],session=tx)



def test_completed_interview_reconciliation_status_is_immutable_and_event_proven():
    """Late scorecards retain their completed-at-write provenance in both sealed row and event."""
    source,records,events,tx=registry()
    card=create(source,tx,interview_status_at_recording="COMPLETED")
    assert card["interview_status_at_recording"]=="COMPLETED"
    assert events.rows[0]["interview_status_at_recording"]=="COMPLETED"
    assert source.get(
        tenant_id="TENANT-A",candidate_id="CND-A",
        scorecard_id=card["scorecard_id"],session=tx,
    )["interview_status_at_recording"]=="COMPLETED"
    events.rows[0]["interview_status_at_recording"]="IN_PROGRESS"
    with pytest.raises(InterviewRoundScorecardError,match="EVENT_PROOF_INVALID"):
        source.get(
            tenant_id="TENANT-A",candidate_id="CND-A",
            scorecard_id=card["scorecard_id"],session=tx,
        )



def test_scorecard_retry_after_completion_returns_original_audited_receipt():
    """A retry after interview completion replays the original evidence without changing provenance."""
    source,records,events,tx=registry()
    first=create(source,tx,idempotency_key="retry-across-completion")
    replay=create(
        source,tx,idempotency_key="retry-across-completion",
        interview_status_at_recording="COMPLETED",
    )
    assert replay==first
    assert replay["interview_status_at_recording"]=="IN_PROGRESS"
    assert len(records.rows)==len(events.rows)==1


def test_optional_external_evidence_is_not_required_for_native_scorecard():
    """A complete structured scorecard persists with no external document custody."""
    source,records,events,tx=registry()
    card=create(source,tx)
    assert card["observations"]["role_competence"].startswith("Explained")
    assert card["evidence_reference"] is None and card["evidence_fingerprint"] is None
    assert len(records.rows)==len(events.rows)==1


def test_unapproved_missing_or_tampered_round_source_fails():
    """Score write rejects fake policy and subsequent tampering on readback."""
    source,records,events,tx=registry()
    with pytest.raises(InterviewRoundScorecardError,match="APPROVED_PLAN_REQUIRED"):
        create(source,tx,approved_plan={**approved(),"status":"DRAFT"})
    assert not records.rows and not events.rows
    card=create(source,tx)
    records.rows[0]["scores"]["problem_solving"]=5
    with pytest.raises(InterviewRoundScorecardError,match="FINGERPRINT_MISMATCH"):
        source.get(tenant_id="TENANT-A",candidate_id="CND-A",
                   scorecard_id=card["scorecard_id"],session=tx)


def test_round_source_requires_matching_immutable_event_receipt():
    """A source row cannot be trusted after its command event is tampered."""
    source,records,events,tx=registry()
    row=create(source,tx)
    events.rows[0]["fingerprint"]="0"*128
    with pytest.raises(InterviewRoundScorecardError,match="EVENT_PROOF_INVALID"):
        source.get(
            tenant_id="TENANT-A",candidate_id="CND-A",
            scorecard_id=row["scorecard_id"],session=tx,
        )
    with pytest.raises(InterviewRoundScorecardError,match="EVENT_PROOF_INVALID"):
        source.list_candidate(
            tenant_id="TENANT-A",candidate_id="CND-A",limit=10,offset=0,session=tx,
        )


def test_divergent_replay_denied_and_scorecasing_rejects_missing_criteria():
    """No replay key may submit contradictory protected scoring data."""
    source,records,events,tx=registry()
    create(source,tx)
    with pytest.raises(InterviewRoundScorecardConflict,match="DIVERGENT_REPLAY"):
        create(source,tx,scores={
            "role_competence":5,"problem_solving":3,
            "communication":4,"professional_conduct":3,
        })
    with pytest.raises(InterviewRoundScorecardError,match="RUBRIC_INCOMPLETE"):
        create(source,tx,idempotency_key="invalid-score",
               scores={"role_competence":4})
    assert len(records.rows)==len(events.rows)==1


# ARTIFACT: tests/unit/test_hr19_interview_round_scorecard.py
# VERSION: v1.4.0-COMPLETED-EVIDENCE-RECONCILIATION
# AUTHORITY BOUNDARY: Synthetic registry only, HTTP currentness separate.
# TENANT POSTURE: Exact interview round and tenant source.
# FAIL-CLOSED POSTURE: Bad rubric/plan/stale replay not recorded.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
