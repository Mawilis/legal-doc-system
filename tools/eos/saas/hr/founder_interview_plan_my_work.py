"""TITLE: WILSY source-owned Founder interview standard My Work projection.
VERSION: v1.0.1-HR21-REQUISITION-IDENTIFIED-WORK
AUTHORITY: WILSY OS Core Governance.
EPITOME: Discover submitted interview plans requiring the exact WILSY Founder
decision without creating assignments, approvals, or candidate visibility.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/founder_interview_plan_my_work.py
COLLABORATION / OWNERSHIP: Interview assessment registry owns statuses and revisions;
unified My Work owns authenticated source aggregation.
CERTIFICATION / UPDATE DATE: 2026-12-02.
CHANGELOG: v1.0.1-HR21-REQUISITION-IDENTIFIED-WORK includes the verified requisition reference in the task title so multiple pending standards are distinguishable without exposing applicants.
HISTORICAL CHANGELOG: v1.0.0-HR21-FOUNDER-ASSESSMENT-WORK-READ projects only exact-principal
submitted plans after independently admitted Owner IAM and unique active Founder
designation, preserving source identity and bounded snapshot reads.
COMPLIANCE: AGENTS.md; POPIA section 19; COSO alternative control evidence.
SECURITY / PRIVACY POSTURE: No applicant profiles, interview responses or secrets.
TENANT BOUNDARY: Canonical WILSY company only; principal equality mandatory.
AUTHORITY BOUNDARY: No command, owner assignment or implicit Founder grant.
FINANCIAL AUTHORITY BOUNDARY: No monetary execution.
TRANSACTION BOUNDARY: Caller-owned read-only MongoDB snapshot.
"""
from __future__ import annotations

import re
from typing import Any

from tools.eos.saas.hr.interview_assessment_plan_registry import COLLECTION as PLANS

VERSION = "v1.0.1-HR21-REQUISITION-IDENTIFIED-WORK"
WILSY_TENANT = "WILSYTENANT-4CD2FZ4O"
FOUNDERS = "institutional_principal_designations"
_PLAN = re.compile(r"IAP-[A-F0-9]{32}\Z")
_REQ = re.compile(r"REQ-[A-F0-9]{24,64}\Z")


class FounderPlanWorkError(RuntimeError):
    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def project_founder_interview_plan_work(
    *, database: Any, tenant_id: str, principal_id: str, session: Any,
) -> dict[str, object]:
    """Project exact-source Founder work after separate Owner IAM admission.

    This is a discoverability projection only. The mutation route always
    re-verifies Owner IAM, institutional Founder status, revision and evidence.
    """
    if (database is None or session is None or tenant_id != WILSY_TENANT
            or not isinstance(principal_id, str) or not principal_id
            or principal_id != principal_id.strip()):
        raise FounderPlanWorkError("FOUNDER_PLAN_WORK_SCOPE_INVALID")
    founders = list(database[FOUNDERS].find(
        {"tenant_id": WILSY_TENANT, "designation": "Founder",
         "business_role": "tenant_owner", "state": "ACTIVE",
         "grants_permissions": False},
        {"principal_id": 1, "decision": 1}, session=session,
    ).limit(2))
    if (len(founders) != 1
            or founders[0].get("principal_id") != principal_id
            or not isinstance(founders[0].get("decision"), str)
            or not founders[0]["decision"].startswith(
                "WILSY-INSTITUTIONAL-FOUNDER-DESIGNATION-")):
        # No inferred Founder work when independent source proof fails.
        return {"tenant_id": tenant_id, "items": []}
    rows = list(database[PLANS].find(
        {"tenant_id": tenant_id, "status": "SUBMITTED",
         "created_by_principal_id": principal_id},
        {"_id": 0, "plan_id": 1, "requisition_id": 1,
         "revision": 1, "status": 1, "tenant_id": 1,
         "created_by_principal_id": 1},
        session=session,
    ).limit(101))
    if len(rows) > 100:
        raise FounderPlanWorkError("FOUNDER_PLAN_WORK_PAGE_INCOMPLETE")
    tasks: list[dict[str, object]] = []
    for plan in rows:
        if not isinstance(plan, dict):
            raise FounderPlanWorkError("FOUNDER_PLAN_WORK_SOURCE_INVALID")
        plan_id, req_id, revision = (
            plan.get("plan_id"), plan.get("requisition_id"),
            plan.get("revision"),
        )
        if (plan.get("tenant_id") != tenant_id
            or plan.get("created_by_principal_id") != principal_id
            or plan.get("status") != "SUBMITTED"
            or not isinstance(plan_id, str) or not _PLAN.fullmatch(plan_id)
            or not isinstance(req_id, str) or not _REQ.fullmatch(req_id)
            or type(revision) is not int or revision < 2):
            raise FounderPlanWorkError("FOUNDER_PLAN_WORK_SOURCE_INVALID")
        work_id = "FOUNDER_PLAN:" + plan_id + ":" + req_id
        tasks.append({
            "tenant_id": tenant_id,
            "work_item_id": work_id,
            "kind": "HR_FOUNDER_INTERVIEW_PLAN_DECISION",
            "title": "Founder interview standard · " + req_id,
            "description": "Review submitted role criteria and accept or reject with recorded control evidence.",
            "status": "OPEN", "priority": "HIGH",
            "revision": revision, "owner_principal_id": principal_id,
            "audience_evidence": {
                "tenant_id": tenant_id, "source": "HR",
                "record_id": work_id, "source_revision": revision,
                "audience": "OPERATING",
                "evidence_ref": work_id + ":submitted:" + str(revision),
                "source_verified": True, "critical_gate": False,
                "critical_gate_evidence_ref": None,
            },
        })
    return {"tenant_id": tenant_id, "items": tasks}


# ARTIFACT: tools/eos/saas/hr/founder_interview_plan_my_work.py
# VERSION: v1.0.0-HR21-FOUNDER-ASSESSMENT-WORK-READ
# AUTHORITY BOUNDARY: EOS source read only; decision remains separate.
# TENANT POSTURE: Canonical Wilsy and source-verifiable Founder principal only.
# FAIL-CLOSED POSTURE: Ambiguous/malformed source never yields actionable tasks.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
