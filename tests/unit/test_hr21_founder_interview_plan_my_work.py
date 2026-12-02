"""TITLE: WILSY Founder interview assessment My Work source certification.
VERSION: v1.0.0-HR21-FOUNDER-MY-WORK-READ-CERT
AUTHORITY: WILSY OS Core Governance.
EPITOME: Verify only exact-tenant current Founder receives submitted plan work.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_founder_interview_plan_my_work.py
COLLABORATION / OWNERSHIP: Founder assessment read projection.
CERTIFICATION / UPDATE DATE: 2026-12-02.
CHANGELOG: v1.0.0-HR21-FOUNDER-MY-WORK-READ-CERT checks positive routing,
foreign Founder and tenant denial, completed removal and corrupt source failure.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic source rows only.
TENANT BOUNDARY: Exact WILSY tenant and principal.
AUTHORITY BOUNDARY: Read-only; no IAM assignments or decision commands.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
import pytest
from tools.eos.saas.hr.founder_interview_plan_my_work import (
    project_founder_interview_plan_work, FounderPlanWorkError,
    PLANS, FOUNDERS, WILSY_TENANT,
)

PRINCIPAL = "synthetic-founder"
PLAN = "IAP-" + "A" * 32
REQ = "REQ-" + "B" * 24
EVIDENCE = "WILSY-INSTITUTIONAL-FOUNDER-DESIGNATION-SYNTHETIC"


class Cursor:
    def __init__(self, rows):
        self.rows = rows

    def limit(self, maximum):
        return self.rows[:maximum]


class Source:
    def __init__(self, rows, expected):
        self.rows = rows
        self.expected = expected

    def find(self, criteria, *args, **kwargs):
        assert criteria == self.expected
        assert kwargs.get("session") is not None
        return Cursor(self.rows)


def db(*, founders=None, plans=None):
    return {
        FOUNDERS: Source(
            [{"principal_id": PRINCIPAL, "decision": EVIDENCE}]
            if founders is None else founders,
            {"tenant_id": WILSY_TENANT, "designation": "Founder",
             "business_role": "tenant_owner", "state": "ACTIVE",
             "grants_permissions": False},
        ),
        PLANS: Source(
            [{"tenant_id": WILSY_TENANT,
              "created_by_principal_id": PRINCIPAL, "status": "SUBMITTED",
              "revision": 2, "plan_id": PLAN, "requisition_id": REQ}]
            if plans is None else plans,
            {"tenant_id": WILSY_TENANT, "status": "SUBMITTED",
             "created_by_principal_id": PRINCIPAL},
        ),
    }


def test_submitted_founder_plan_is_exactly_one_source_owned_work_item():
    result = project_founder_interview_plan_work(
        database=db(), tenant_id=WILSY_TENANT,
        principal_id=PRINCIPAL, session=object())
    assert result["tenant_id"] == WILSY_TENANT
    assert len(result["items"]) == 1
    item = result["items"][0]
    assert item["work_item_id"] == "FOUNDER_PLAN:" + PLAN + ":" + REQ
    assert item["kind"] == "HR_FOUNDER_INTERVIEW_PLAN_DECISION"
    assert item["revision"] == 2
    assert item["owner_principal_id"] == PRINCIPAL
    assert item["audience_evidence"]["source_verified"] is True
    assert item["status"] == "OPEN"


def test_approved_assessment_no_longer_in_pending_queue():
    result = project_founder_interview_plan_work(
        database=db(plans=[]), tenant_id=WILSY_TENANT,
        principal_id=PRINCIPAL, session=object())
    assert result["items"] == []


@pytest.mark.parametrize("founders", [
    [],
    [{"principal_id": "another-principal", "decision": EVIDENCE}],
    [{"principal_id": PRINCIPAL, "decision": EVIDENCE},
     {"principal_id": "another-principal", "decision": EVIDENCE}],
])
def test_unverified_or_ambiguous_founder_never_receives_tasks(founders):
    result = project_founder_interview_plan_work(
        database=db(founders=founders), tenant_id=WILSY_TENANT,
        principal_id=PRINCIPAL, session=object())
    assert result["items"] == []


def test_paying_tenant_cannot_call_wilsy_founder_read():
    with pytest.raises(FounderPlanWorkError, match="SCOPE_INVALID"):
        project_founder_interview_plan_work(
            database=db(), tenant_id="PAYING-TENANT",
            principal_id=PRINCIPAL, session=object())


def test_invalid_revision_fails_closed_instead_of_creating_an_action():
    corrupt = [{"tenant_id": WILSY_TENANT,
                "created_by_principal_id": PRINCIPAL, "status": "SUBMITTED",
                "revision": "2", "plan_id": PLAN, "requisition_id": REQ}]
    with pytest.raises(FounderPlanWorkError, match="SOURCE_INVALID"):
        project_founder_interview_plan_work(
            database=db(plans=corrupt), tenant_id=WILSY_TENANT,
            principal_id=PRINCIPAL, session=object())


# ARTIFACT: tests/unit/test_hr21_founder_interview_plan_my_work.py
# VERSION: v1.0.0-HR21-FOUNDER-MY-WORK-READ-CERT
# AUTHORITY BOUNDARY: No command or new IAM.
# TENANT POSTURE: Exact WILSY only.
# FAIL-CLOSED POSTURE: Scope and source errors deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
