"""TITLE: WILSY HR20 source-owned interview role-basis HTTP certification.
VERSION: v1.1.0-SYNC-ROLE-BASIS-THREADPOOL-CONTRACT
AUTHORITY: WILSY OS Core Governance / Python EOS.
EPITOME: Prove approved source is sole issuer of immutable interview-plan
         role-basis reference; manual job-analysis IDs cannot grant authority.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr20_approved_role_basis_http.py
COLLABORATION / OWNERSHIP: interview_assessment_plan_router and governed headcount.
CERTIFICATION / UPDATE DATE: 2026-12-07
CHANGELOG: v1.1.0-SYNC-ROLE-BASIS-THREADPOOL-CONTRACT updates direct HTTP handler calls to match FastAPI sync-threadpool transaction handlers while keeping original assertions.\nHISTORICAL CHANGELOG: v1.0.0-HR20-NO-FABRICATED-JOB-ANALYSIS verifies source-owned approved-requisition reference, rejecting invented job-analysis IDs and unapproved roles.
COMPLIANCE: AGENTS.md; POPIA; Employment Equity Act.
SECURITY / PRIVACY POSTURE: Synthetic approvals only; no candidate PII.
TENANT BOUNDARY: Exact tenant and requisition read are source-checked.
AUTHORITY BOUNDARY: This is approved requisition evidence, never independent
                    job-analysis certification or interview approval.
FINANCIAL AUTHORITY BOUNDARY: No money/employee/admission.
"""
from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from tools.eos.api import interview_assessment_plan_router as route
from tools.eos.saas.domain.headcount_requisition import RequisitionStatus


class Requisitions:
    def __init__(self, status=RequisitionStatus.APPROVED):
        self.status = status
        self.requested = []

    def get(self, *, tenant_id, requisition_id, session):
        self.requested.append((tenant_id, requisition_id))
        assert session is not None
        return SimpleNamespace(
            status=self.status,
            requisition_id=requisition_id, revision=3, fingerprint="a" * 128,
        )


class Plans:
    def __init__(self):
        self.commands = []

    def create(self, **kwargs):
        self.commands.append(kwargs)
        return kwargs


def proposal(**kwargs):
    content = {
        "plan_version": 1,
        "criteria": [
            {
                "code": code,
                "question": f"Describe a relevant job scenario using {code} competency.",
                "anchors": {
                    "1": "No observable job-related evidence.",
                    "3": "Appropriate job-related evidence.",
                    "5": "Outstanding job-related evidence.",
                },
                "weight_basis_points": 2500,
            }
            for code in (
                "role_competence", "problem_solving",
                "communication", "professional_conduct",
            )
        ],
    }
    content.update(kwargs)
    return route.PlanProposal.model_validate(content)


def setup(monkeypatch, *, status=RequisitionStatus.APPROVED):
    plans, requisitions = Plans(), Requisitions(status)
    monkeypatch.setattr(
        route, "_transaction",
        lambda command, *, mutate: command(plans, requisitions, object()),
    )
    return plans, requisitions


def identity():
    return SimpleNamespace(
        tenant_id="tenant-A",
        identity=SimpleNamespace(identity_id="hr-manager-A"),
    )


def test_plan_schema_no_longer_demands_manually_entered_job_analysis_reference():
    assert proposal().job_analysis_reference is None


def test_eos_generates_source_frozen_role_basis_for_approved_requisition(monkeypatch):
    plans, requisitions = setup(monkeypatch)
    saved = route.prepare_interview_plan(
        "REQ-A", proposal(), "command-A", identity(),
    )
    expected = "approved-requisition://REQ-A/revision/3/fingerprint/" + "a" * 128
    assert saved["job_analysis_reference"] == expected
    assert saved["actor_principal_id"] == "hr-manager-A"
    assert requisitions.requested == [("tenant-A", "REQ-A")]
    assert len(plans.commands) == 1


def test_fabricated_job_analysis_reference_is_denied_without_a_write(monkeypatch):
    plans, _ = setup(monkeypatch)
    with pytest.raises(HTTPException) as denied:
        route.prepare_interview_plan(
            "REQ-A", proposal(job_analysis_reference="job-analysis://invented-claim"),
            "command-B", identity(),
        )
    assert denied.value.status_code == 409
    assert denied.value.detail == "INTERVIEW_PLAN_UNVERIFIED_JOB_ANALYSIS_REFERENCE"
    assert plans.commands == []


def test_pending_requisition_cannot_create_role_basis(monkeypatch):
    plans, _ = setup(monkeypatch, status=RequisitionStatus.SUBMITTED)
    with pytest.raises(HTTPException) as denied:
        route.prepare_interview_plan(
            "REQ-A", proposal(), "command-C", identity(),
        )
    assert denied.value.status_code == 409
    assert plans.commands == []


def test_role_basis_read_is_tenant_scoped_and_not_separate_job_analysis(monkeypatch):
    _, requisitions = setup(monkeypatch)
    result = route.read_interview_plan_basis("REQ-A", identity())
    assert result["requisition_id"] == "REQ-A"
    assert result["source_kind"] == "APPROVED_REQUISITION"
    assert result["independent_job_analysis_verified"] is False
    assert result["source_reference"].endswith("a" * 128)
    assert requisitions.requested == [("tenant-A", "REQ-A")]


# ARTIFACT: tests/unit/test_hr20_approved_role_basis_http.py
# VERSION: v1.1.0-SYNC-ROLE-BASIS-THREADPOOL-CONTRACT
# AUTHORITY BOUNDARY: Synthetic route contracts, no IAM override.
# TENANT POSTURE: Explicit same-tenant read; no cross-tenant write.
# FAIL-CLOSED POSTURE: No source, forged evidence or pending source denies.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
