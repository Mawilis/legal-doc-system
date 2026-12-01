"""TITLE: HR19 source-bound interview scoring authorization contracts.
VERSION: v1.0.0-HR19-PANEL-WRITE-AUTHORITY-REGRESSION
AUTHORITY: WILSY OS Core Governance.
EPITOME: Verify legacy scoring route now refuses unassigned, inactive and stale writes.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_scorecard_panel_write.py
COLLABORATION / OWNERSHIP: hiring_lifecycle_router, interview session and panel IAM source.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR19-PANEL-WRITE-AUTHORITY-REGRESSION — Guards
    candidate scorecard creation with exact session, revision and reviewer panel.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: No PII, synthetic identifiers and mocked storage.
TENANT BOUNDARY: Exact-tenant candidate and interview source matching.
AUTHORITY BOUNDARY: Source IAM check verified; actual IAM provider certified separately.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from tools.eos.api import hiring_lifecycle_router as route
from tools.eos.saas.domain.hiring_lifecycle import CandidateStage
from tools.eos.saas.hr.candidate_evidence_registry import CandidateEvidenceKind

TENANT = "tenant-A"
CID = "CND-A"
IID = "IVS-" + "A" * 32
REF = "candidate-evidence://ev/one"
FP = "a" * 128
CONTEXT = SimpleNamespace(tenant_id=TENANT, identity=SimpleNamespace(identity_id="reviewer-A"))
START = datetime(2027, 1, 12, 10, tzinfo=timezone.utc)


class Source:
    """Return a current candidate only with exact source tenant and ID."""

    def get_candidate(self, *, tenant_id, candidate_id, session):
        """Verify current source predicates and return a synthetic candidate."""
        assert (tenant_id, candidate_id) == (TENANT, CID)
        return SimpleNamespace(
            stage=CandidateStage.INTERVIEW, revision=3, requisition_id="REQ-A",
        )


class Evidence:
    """Stub private custody which must not be accessed on panel denial."""

    reads = 0

    def __init__(self, *args):
        """Accept injected exact source collections."""
        self.reads = 0

    def get(self, *, tenant_id, candidate_id, evidence_id, evidence_version_id, session):
        """Return a matching custody digest for an authorized reviewer."""
        assert (tenant_id,candidate_id,evidence_id,evidence_version_id)==(TENANT,CID,"ev","one")
        Evidence.reads += 1
        return SimpleNamespace(
            evidence_kind=CandidateEvidenceKind.CANDIDATE_PROFILE,
            content_digest_sha3_512=FP,
        )


class Scorecards:
    """Refuse any write before all route authorizations succeed."""

    writes = 0

    def record(self, **kwargs):
        """Return a distinguishable write receipt for successful admission."""
        Scorecards.writes += 1
        assert kwargs["reviewer_principal_id"] == "reviewer-A"
        return {"tenant_id":TENANT,"candidate_id":CID,"candidate_revision":3}


class SessionSource:
    """Offer exact current session with parameter-controlled panel and status."""

    panel = ["reviewer-A"]
    status = "IN_PROGRESS"
    revision = 4

    def __init__(self, *args):
        """Bind production constructor shape but never own transactions."""

    def get(self, *, tenant_id, interview_id, session):
        """Return source fields used by the immutable scoring route."""
        assert (tenant_id,interview_id)==(TENANT,IID)
        return {
            "tenant_id":TENANT,"candidate_id":CID,"requisition_id":"REQ-A",
            "candidate_revision":3,"revision":self.revision,"status":self.status,
            "booking":{
                "interview_type":"STRUCTURED","channel":"VIDEO",
                "location_reference":"approved-office",
                "starts_at":START.isoformat(),
                "ends_at":(START+timedelta(hours=1)).isoformat(),
                "panel_principal_ids":self.panel,
                "competency_codes":["role_competence"],
            },
        }


def setup(monkeypatch):
    """Replace only storage and transaction transport, not scoring branch logic."""
    class DB:
        """Expose inert collection handles accepted by mocked registries."""

        def get_collection(self, *args, **kwargs):
            """Return an opaque collection handle to mock services."""
            return object()

    monkeypatch.setattr(route,"get_database",lambda:DB())
    monkeypatch.setattr(route,"_interview_registry",lambda db:Scorecards())
    monkeypatch.setattr(route,"InterviewSessionRegistry",SessionSource)
    monkeypatch.setattr(route,"CandidateEvidenceRegistry",Evidence)
    monkeypatch.setattr(route,"_transaction",lambda command:command(Source(),object()))
    monkeypatch.setattr(
        __import__("tools.eos.api.interview_session_router",fromlist=["_verify_panel_current"]),
        "_verify_panel_current",
        lambda booking,tenant,tx: None,
    )
    Scorecards.writes = 0
    Evidence.reads = 0
    SessionSource.panel = ["reviewer-A"]
    SessionSource.status = "IN_PROGRESS"
    SessionSource.revision = 4


def command(**changes):
    """Create a valid strict client body with explicit interview currentness."""
    data={
        "expected_candidate_revision":3,
        "interview_id":IID,"expected_interview_revision":4,
        "scores":{"role_competence":4,"problem_solving":3,
                  "communication":4,"professional_conduct":3},
        "evidence_reference":REF,"evidence_fingerprint":FP,
        **changes,
    }
    return route.InterviewScorecardCreate(**data)


def invoke(body):
    """Call the post-FastAPI-dependency route without bypassing its body checks."""
    return asyncio.run(route.record_interview_scorecard(
        candidate_id=CID,body=body,idempotency_key="score-write-A",context=CONTEXT,
    ))


def test_current_assigned_reviewer_may_submit_verified_score(monkeypatch):
    """Current interview panel and custody allow one immutable source write."""
    setup(monkeypatch)
    receipt=invoke(command())
    assert receipt["candidate_id"]==CID
    assert Scorecards.writes==1 and Evidence.reads==1


@pytest.mark.parametrize(("panel","status","revision","code"),[
    (["reviewer-B"],"IN_PROGRESS",4,"INTERVIEW_SCORING_PANEL_AUTHORITY_REQUIRED"),
    (["reviewer-A"],"SCHEDULED",4,"INTERVIEW_SCORING_SESSION_NOT_CURRENT"),
    (["reviewer-A"],"IN_PROGRESS",5,"INTERVIEW_SCORING_SESSION_NOT_CURRENT"),
])
def test_unassigned_inactive_or_stale_scorecard_is_denied(monkeypatch,panel,status,revision,code):
    """No custody read or score write occurs after source admission denial."""
    setup(monkeypatch)
    SessionSource.panel=panel
    SessionSource.status=status
    SessionSource.revision=revision
    with pytest.raises(HTTPException) as error:
        invoke(command())
    assert error.value.detail==code
    assert error.value.status_code in (403,409)
    assert Scorecards.writes==0 and Evidence.reads==0


def test_client_cannot_omit_interview_source_identity():
    """Scoring requires exact server-issued interview ID and revision."""
    with pytest.raises(Exception):
        route.InterviewScorecardCreate(
            expected_candidate_revision=3,
            scores={"role_competence":4,"problem_solving":4,
                    "communication":4,"professional_conduct":4},
            evidence_reference=REF,evidence_fingerprint=FP,
        )


# ARTIFACT: tests/unit/test_hr19_scorecard_panel_write.py
# VERSION: v1.0.0-HR19-PANEL-WRITE-AUTHORITY-REGRESSION
# AUTHORITY BOUNDARY: No general candidate-transition-only scorecard write.
# TENANT POSTURE: Exact tenant and session scope verified before custody.
# FAIL-CLOSED POSTURE: Invalid panel, state or revision makes no writes.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
