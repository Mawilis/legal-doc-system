"""TITLE: WILSY HR19 legacy unapproved scorecard write retirement tests.
VERSION: v2.0.0-HR19-LEGACY-ROUND-SCORING-RETIREMENT
AUTHORITY: WILSY OS Core Governance.
EPITOME: No new candidate-revision-only scorecard can bypass approved role plan.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr19_scorecard_panel_write.py
COLLABORATION / OWNERSHIP: Legacy hiring scorecard HTTP and new interview round API.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v2.0.0-HR19-LEGACY-ROUND-SCORING-RETIREMENT replaces prior legacy
    write-admission tests with fail-closed HTTP 410 denial after v2 cutover.
HISTORICAL CHANGELOG: v1.0.0-HR19-PANEL-WRITE-AUTHORITY-REGRESSION guarded
    candidate scorecard creation with exact session/revision and reviewer panel.
COMPLIANCE: AGENTS.md; POPIA section 19; Employment Equity Act.
SECURITY / PRIVACY POSTURE: Synthetic ID; no real applicant information.
TENANT BOUNDARY: No tenant, scorecard or private data is loaded after retirement.
AUTHORITY BOUNDARY: Historical scorecards remain read-only, not an alternate write.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

import asyncio
from types import SimpleNamespace

from fastapi import HTTPException
import pytest

from tools.eos.api import hiring_lifecycle_router as route


def test_legacy_write_closed_without_db_or_candidate_lookups(monkeypatch):
    """Unapproved legacy score POST denies before any persistence or source reads."""
    def unexpected_db():
        """Fail if retired scorecard endpoint touches actual data source."""
        raise AssertionError("LEGACY_SCORING_MUST_NOT_ACCESS_DB")

    monkeypatch.setattr(route, "get_database", unexpected_db)
    body=route.InterviewScorecardCreate(
        expected_candidate_revision=3,
        interview_id="IVS-"+"A"*32,
        expected_interview_revision=4,
        scores={
            "role_competence":4,"problem_solving":3,
            "communication":4,"professional_conduct":3,
        },
        evidence_reference="candidate-evidence://ev/one",
        evidence_fingerprint="a"*128,
    )
    context=SimpleNamespace(
        tenant_id="tenant-A",identity=SimpleNamespace(identity_id="reviewer-A"),
    )
    with pytest.raises(HTTPException) as error:
        asyncio.run(route.record_interview_scorecard(
            candidate_id="CND-A",body=body,idempotency_key="retired-A",
            context=context,
        ))
    assert error.value.status_code==410
    assert error.value.detail=="INTERVIEW_APPROVED_ROUND_SCORECARD_REQUIRED"


def test_legacy_body_cannot_omit_source_interview():
    """Old browser contracts cannot silently downgrade required session context."""
    with pytest.raises(Exception):
        route.InterviewScorecardCreate(
            expected_candidate_revision=3,
            scores={
                "role_competence":4,"problem_solving":3,
                "communication":4,"professional_conduct":3,
            },
            evidence_reference="candidate-evidence://ev/one",
            evidence_fingerprint="a"*128,
        )


# ARTIFACT: tests/unit/test_hr19_scorecard_panel_write.py
# VERSION: v2.0.0-HR19-LEGACY-ROUND-SCORING-RETIREMENT
# AUTHORITY BOUNDARY: No alternate V1 scoring write bypass.
# TENANT POSTURE: No legacy source read on 410.
# FAIL-CLOSED POSTURE: Only independently approved round scoring may create.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
