"""TITLE: WILSY OS Unified My Work Source Projection Certificate
VERSION: v1.25.0-SOURCE-OVERDUE-COUNTS-CERT
AUTHORITY: Synthetic read-only EOS source composition and denial tests.
EPITOME: Verify independently admitted Legal, Operations, Intelligence, CRM,
         HR and Projects work shapes, cross-tenant rejection and blocked work.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_unified_my_work_projection.py
COLLABORATION / OWNERSHIP: unified_my_work_projection composes only sources
         already admitted by the canonical authenticated My Work router.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.25.0-SOURCE-OVERDUE-COUNTS-CERT rejects foreign, stale and malformed workspace provenance independently of work purpose.
HISTORICAL CHANGELOG: v1.13.0-PROJECT-DEPARTMENT-PROJECTION-CERT verifies current department, reassignment, absence and malformed evidence independently of purpose.
HISTORICAL CHANGELOG: v1.12.0-P0-DELEGATED-WORK-PROVENANCE-CERT rejects foreign module creator without valid positive source assignment revision, verifies legitimate reassignment and rejects invalid revision types.
HISTORICAL CHANGELOG: v1.11.0-P0-CRM-OWNER-ISOLATION-CERT rejects foreign CRM task owner from the same tenant at the final My Work read-projection boundary, preserving source-specific command and IAM ownership.
HISTORICAL CHANGELOG: v1.10.0-P0-AGREEMENT-WORK-IDENTITY-CERT adds exact tenant HR agreement-work owner, revision, pending status and malformed source rejection, and locates the sovereign end seal after all executable tests.
HISTORICAL CHANGELOG: v1.9.0-P0-WORKER-OWNERSHIP-CERT denies foreign-worker
         Operations and Intelligence task projection even in the same tenant.
HISTORICAL CHANGELOG: v1.8.0-HR23-LEGAL-REVIEW-WORK-CUSTODY verifies
         independently assigned Legal template review identity and revision.\nHISTORICAL CHANGELOG: v1.7.0-HR23-FUNDING-WORK-REVISION-CUSTODY verifies exact reserve/release task principal and CAS revision independently of other HR/Finance work.\nHISTORICAL CHANGELOG: v1.6.0-HR23-FINANCE-DOSSIER-REVISION-CUSTODY verifies exact Finance Controller dossier task ID, reviewer principal and revision, including cross-principal rejection.\nHISTORICAL CHANGELOG: v1.5.0-HR23-FOUNDER-FEI-SOURCE-CUSTODY verifies exact FEI source key, immutable-audit evidence envelope, Founder principal, revision, and foreign/stale denials.\nHISTORICAL CHANGELOG: v1.4.0-HR18-CROSS-PRINCIPAL-FINANCE-DENIAL verifies server rejects cross-principal Finance review tasks rather than rendering them with missing revision.
HISTORICAL CHANGELOG: v1.3.0-HR18-FINANCE-TASK-REVISION-CERT asserts exact Finance task revision/owner propagation without inventing audience classification.
HISTORICAL CHANGELOG: v1.2.0-PREDECESSOR-EVIDENCE-CERT verifies
         exact-source predecessor readiness and denial of conflicting counts.
CHANGELOG: v1.1.1-LEGACY-SOURCE-AUDIENCE-COMPATIBILITY-CERT
         preserves previously admitted source rows carrying an unrelated
         zero-based source revision when no category evidence is present.
CHANGELOG: v1.1.0-SOURCE-WORK-AUDIENCE-ENVELOPE-CERT proves
         work rows remain visible and UNCLASSIFIED without classification
         evidence, accepts exact revision-attested audience metadata and
         fails closed on stale or foreign audience assertions.
CHANGELOG: v1.0.0-PROJECTS-DAILY-ATTENTION-PROJECTION-CERT adds Projects
         delegated/blocked task tests and seals the complete existing artifact.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic opaque identifiers only, no real users.
TENANT BOUNDARY: All source envelopes and rows require an exact tenant.
AUTHORITY BOUNDARY: Source-specific commands, IAM and approval stay separate.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from datetime import datetime, timedelta, timezone

import pytest

from tools.eos.workspaces.service.unified_my_work_projection import (
    SCHEMA,
    UnifiedMyWorkProjectionError,
    build_unified_my_work,
)


NOW = datetime(2026, 11, 6, 12, 0, tzinfo=timezone.utc)
TENANT = "WILSYTENANT-4CD2FZ4O"
PRINCIPAL = "principal-1"


def item(work_item_id="task-1", *, title="Prepare report", status="OPEN",
         priority="NORMAL", due_at=None):
    return {
        "work_item_id": work_item_id,
        "title": title,
        "status": status,
        "priority": priority,
        "due_at": due_at,
        "created_by_principal_id": PRINCIPAL,
        "owner_principal_id": PRINCIPAL,
    }


def test_m01_work_audience_is_visible_unclassified_until_source_attests():
    """M01 source owned taxonomy cannot guess a classification from title."""
    row = item("operating-looking-item", title="Weekly operations review")
    result = build_unified_my_work(
        tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
        operations={"tenant_id": TENANT, "items": [row]},
    )
    assert result["summary"]["active_count"] == 1
    assert result["items"][0]["audience"] == "UNCLASSIFIED"
    assert result["items"][0]["critical_gate"] is False
    assert result["items"][0]["audience_evidence_ref"] is None


def test_legacy_zero_based_source_revision_without_audience_remains_visible():
    """An unrelated version-zero work source is not made inaccessible by M01."""
    row = {**item("legacy-zero"), "revision": 0}
    snapshot = build_unified_my_work(
        tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
        crm={"tenant_id": TENANT, "items": [row]},
    )
    assert snapshot["summary"]["active_count"] == 1
    assert snapshot["items"][0]["audience"] == "UNCLASSIFIED"


def test_m01_current_source_audience_proof_and_foreign_revision_denial():
    """Only the admitted source's exact item and revision can tag work."""
    row = item("source-item", title="Source classification is not a title regex")
    row["revision"] = 3
    row["audience_evidence"] = {
        "tenant_id": TENANT, "source": "OPERATIONS", "record_id": "source-item",
        "source_revision": 3, "audience": "OPERATING", "source_verified": True,
        "evidence_ref": "source-audit-3", "critical_gate": False,
        "critical_gate_evidence_ref": None,
    }
    result = build_unified_my_work(
        tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
        operations={"tenant_id": TENANT, "items": [row]},
    )
    assert result["items"][0]["audience"] == "OPERATING"
    assert result["items"][0]["audience_source_revision"] == 3
    for field, value in (("tenant_id", "FOREIGN"), ("source_revision", 2)):
        malicious = {**row, "audience_evidence": {**row["audience_evidence"], field: value}}
        with pytest.raises(ValueError):
            build_unified_my_work(
                tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
                operations={"tenant_id": TENANT, "items": [malicious]},
            )


def test_unifies_authorized_source_reads_and_preserves_source_ownership():
    result = build_unified_my_work(
        tenant_id=TENANT,
        principal_id=PRINCIPAL,
        now=NOW,
        legal={
            "tenant_id": TENANT,
            "assigned_work_items": [item("legal-1", priority="HIGH")],
            "supervised_work_items": [item("legal-1", priority="HIGH")],
        },
        operations={"tenant_id": TENANT, "items": [item("ops-1")]},
        intelligence={"tenant_id": TENANT, "items": [item("intel-1")]},
        crm={"tenant_id": TENANT, "items": [item("crm-1")]},
    )

    assert result["schema"] == SCHEMA
    assert result["summary"]["active_count"] == 4
    assert result["summary"]["source_counts"] == {
        "LEGAL": 1, "OPERATIONS": 1, "INTELLIGENCE": 1, "CRM": 1,
    }
    assert result["summary"]["source_overdue_counts"] == {
        "LEGAL": 0, "OPERATIONS": 0, "INTELLIGENCE": 0, "CRM": 0,
    }
    legal = next(row for row in result["items"] if row["source"] == "LEGAL")
    assert legal["visibility_provenance"] == ["LEGAL_ASSIGNED", "LEGAL_SUPERVISED"]
    assert legal["action_authority"] == "SOURCE_SERVICE_ONLY"
    assert legal["completion_route"] is None
    assert result["authority"]["permits_completion"] is False
    assert result["authority"]["permits_approval"] is False


def test_queue_is_deterministic_and_orders_overdue_before_other_work():
    result = build_unified_my_work(
        tenant_id=TENANT,
        principal_id=PRINCIPAL,
        now=NOW,
        operations={
            "tenant_id": TENANT,
            "items": [
                item("later", priority="CRITICAL", due_at=(NOW + timedelta(days=1)).isoformat()),
                item("overdue", priority="LOW", due_at=(NOW - timedelta(days=1)).isoformat()),
            ],
        },
    )
    assert [row["work_item_id"] for row in result["items"]] == ["overdue", "later"]
    assert result["summary"]["overdue_count"] == 1
    assert result["summary"]["source_overdue_counts"] == {"OPERATIONS": 1}


def test_same_work_item_id_in_different_sources_does_not_collide():
    result = build_unified_my_work(
        tenant_id=TENANT,
        principal_id=PRINCIPAL,
        now=NOW,
        operations={"tenant_id": TENANT, "items": [item("same")]},
        crm={"tenant_id": TENANT, "items": [item("same")]},
    )
    assert len(result["items"]) == 2
    assert {row["source_key"] for row in result["items"]} == {
        "OPERATIONS:same", "CRM:same",
    }


def test_rejects_foreign_tenant_source_before_projection():
    with pytest.raises(UnifiedMyWorkProjectionError, match="SOURCE_TENANT_MISMATCH"):
        build_unified_my_work(
            tenant_id=TENANT,
            principal_id=PRINCIPAL,
            now=NOW,
            operations={"tenant_id": "FOREIGN-TENANT", "items": [item()]},
        )


def test_rejects_item_level_foreign_tenant_even_when_source_envelope_matches():
    foreign = {**item(), "tenant_id": "FOREIGN-TENANT"}
    with pytest.raises(UnifiedMyWorkProjectionError, match="SOURCE_ITEM_TENANT_MISMATCH"):
        build_unified_my_work(
            tenant_id=TENANT,
            principal_id=PRINCIPAL,
            now=NOW,
            operations={"tenant_id": TENANT, "items": [foreign]},
        )


def test_rejects_divergent_duplicate_from_same_authorized_source():
    with pytest.raises(UnifiedMyWorkProjectionError, match="SOURCE_ITEM_DIVERGENCE"):
        build_unified_my_work(
            tenant_id=TENANT,
            principal_id=PRINCIPAL,
            now=NOW,
            legal={
                "tenant_id": TENANT,
                "assigned_work_items": [item("legal-1", title="Original")],
                "supervised_work_items": [item("legal-1", title="Changed")],
            },
        )


def test_excludes_terminal_items_without_rewriting_source_records():
    result = build_unified_my_work(
        tenant_id=TENANT,
        principal_id=PRINCIPAL,
        now=NOW,
        crm={
            "tenant_id": TENANT,
            "items": [item("done", status="COMPLETED"), item("cancelled", status="CANCELLED")],
        },
    )
    assert result["items"] == []
    assert result["summary"]["active_count"] == 0


def test_rejects_naive_or_malformed_due_dates():
    for due_at in ("2026-11-06T12:00:00", "not-a-date"):
        with pytest.raises(UnifiedMyWorkProjectionError, match="SOURCE_DUE_AT_INVALID"):
            build_unified_my_work(
                tenant_id=TENANT,
                principal_id=PRINCIPAL,
                now=NOW,
                operations={"tenant_id": TENANT, "items": [item(due_at=due_at)]},
            )


def test_project_tasks_join_daily_attention_without_inherited_authority():
    """Only independently admitted delegated and blocked project source rows count."""
    project_id = "prj-" + "a" * 48
    result = build_unified_my_work(
        tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
        projects={"tenant_id": TENANT, "items": [
            {**item("ptk-" + "b" * 48, title="Deliver current module", status="OPEN"),
             "tenant_id": TENANT, "project_id": project_id,
             "due_date": "2026-11-20", "owner_principal_id": PRINCIPAL,
             "dependency_total": 1, "dependency_remaining": 1,
             "dependency_readiness": "WAITING"},
            {**item("ptk-" + "c" * 48, title="Blocked dependency", status="BLOCKED"),
             "tenant_id": TENANT, "project_id": project_id,
             "due_date": None, "owner_principal_id": PRINCIPAL,
             "dependency_total": 0, "dependency_remaining": 0,
             "dependency_readiness": "READY"},
        ]},
    )
    assert result["summary"]["active_count"] == 2
    assert result["summary"]["source_counts"] == {"PROJECTS": 2}
    assert result["summary"]["source_overdue_counts"] == {"PROJECTS": 0}
    rows = result["items"]
    assert {row["source_key"] for row in rows} == {
        "PROJECTS:ptk-" + "b" * 48, "PROJECTS:ptk-" + "c" * 48,
    }
    assert any(row["status"] == "BLOCKED" for row in rows)
    assert all(row["completion_route"] is None for row in rows)
    assert all(row["action_authority"] == "SOURCE_SERVICE_ONLY" for row in rows)
    assert rows[0]["project_id"] == project_id
    assert result["authority"]["permits_completion"] is False


@pytest.mark.parametrize("changes", [
    {"owner_principal_id": "other-principal"},
    {"project_id": "wrong"},
    {"status": "DONE"}, {"status": "CANCELLED"},
    {"due_date": 42},
])
def test_project_attention_rejects_forged_work_source(changes):
    """Cannot populate user queue from foreign/terminal or malformed project work."""
    source = {
        **item("ptk-" + "d" * 48, status="BLOCKED"),
        "tenant_id": TENANT, "project_id": "prj-" + "e" * 48,
        "owner_principal_id": PRINCIPAL, "due_date": None,
        "dependency_total": 0, "dependency_remaining": 0,
        "dependency_readiness": "READY",
        **changes,
    }
    with pytest.raises(UnifiedMyWorkProjectionError, match="PROJECTS_SOURCE_ITEM_INVALID"):
        build_unified_my_work(
            tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
            projects={"tenant_id": TENANT, "items": [source]},
        )


@pytest.mark.parametrize("bad", [
    {"dependency_readiness": "READY", "dependency_total": 1, "dependency_remaining": 1},
    {"dependency_total": 1, "dependency_remaining": 2},
    {"dependency_total": True},
])
def test_project_dependency_readiness_rejects_forged_evidence(bad):
    row = {
        **item("ptk-" + "b" * 48, status="OPEN"),
        "tenant_id": TENANT, "project_id": "prj-" + "a" * 48,
        "owner_principal_id": PRINCIPAL,
        "dependency_total": 1, "dependency_remaining": 1,
        "dependency_readiness": "WAITING",
        **bad,
    }
    with pytest.raises(UnifiedMyWorkProjectionError, match="PROJECTS_DEPENDENCY_EVIDENCE_INVALID"):
        build_unified_my_work(
            tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
            projects={"tenant_id": TENANT, "items": [row]},
        )


def test_project_department_projection_preserves_current_source_without_purpose():
    department = {"department_id": "dept-" + "d" * 32, "name": "Engineering",
                  "revision": 2, "status": "ACTIVE"}
    row = {
        **item("ptk-" + "b" * 48, status="OPEN"),
        "tenant_id": TENANT, "project_id": "prj-" + "a" * 48,
        "owner_principal_id": PRINCIPAL, "dependency_total": 0,
        "dependency_remaining": 0, "dependency_readiness": "READY",
        "project_department": department,
    }
    def project(value):
        return build_unified_my_work(
            tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
            projects={"tenant_id": TENANT, "items": [{**row, "project_department": value}]},
        )["items"][0]
    evidence = {"tenant_id": TENANT, "project_id": row["project_id"], "project_revision": 3,
                "department_id": department["department_id"], "department_revision": 2,
                "workspace": "ENGINEERING", "evidence_ref": "a" * 128}
    def provenance(value):
        return build_unified_my_work(tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
            projects={"tenant_id": TENANT, "items": [{**row, "project_department_evidence": value}]})["items"][0]
    assert provenance(evidence)["project_department_evidence"] == evidence
    assert provenance(evidence)["audience"] == "UNCLASSIFIED"
    for change in ({"tenant_id": "foreign"}, {"project_id": "foreign"},
                   {"department_id": "foreign"}, {"department_revision": 1},
                   {"project_revision": True}, {"workspace": "UNKNOWN"}, {"evidence_ref": None}):
        with pytest.raises(UnifiedMyWorkProjectionError, match="PROJECT_DEPARTMENT_PROVENANCE_INVALID"):
            provenance({**evidence, **change})
    assert project(department)["project_department"] == department
    assert project(department)["audience"] == "UNCLASSIFIED"
    assert project(None)["project_department"] is None
    changed = {**department, "department_id": "dept-" + "e" * 32}
    assert project(changed)["project_department"] == changed
    for change in ({"status": "INACTIVE"}, {"revision": True},
                   {"department_id": "foreign"}, {"tenant_id": "foreign"}):
        with pytest.raises(UnifiedMyWorkProjectionError, match="PROJECT_DEPARTMENT_EVIDENCE_INVALID"):
            project({**department, **change})


def test_rejects_malformed_source_item_instead_of_silently_dropping_it():
    with pytest.raises(UnifiedMyWorkProjectionError, match="SOURCE_ITEM_IDENTITY_INVALID"):
        build_unified_my_work(
            tenant_id=TENANT,
            principal_id=PRINCIPAL,
            now=NOW,
            operations={"tenant_id": TENANT, "items": [{"title": "No source id", "status": "OPEN"}]},
        )

def test_finance_work_preserves_only_exact_source_revision_and_assignee():
    """Source-backed Finance task revision must reach the decision composer."""
    row = {
        **item("FINANCE:BUDGET:FBUD-1", title="Review hiring budget",
               status="PENDING_ACTION", priority="HIGH"),
        "kind": "HR_FINANCE_BUDGET_DECISION",
        "owner_principal_id": PRINCIPAL,
        "revision": 3,
    }
    payload = build_unified_my_work(
        tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
        hr={"tenant_id": TENANT, "items": [row]},
    )
    assert payload["items"][0]["revision"] == 3
    assert payload["items"][0]["owner_principal_id"] == PRINCIPAL
    assert payload["items"][0]["kind"] == "HR_FINANCE_BUDGET_DECISION"
    assert payload["items"][0]["audience"] == "UNCLASSIFIED"
    wrong = {**row, "owner_principal_id": "foreign-principal"}
    with pytest.raises(UnifiedMyWorkProjectionError, match="HR_FINANCE_SOURCE_IDENTITY_INVALID"):
        build_unified_my_work(
            tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
            hr={"tenant_id": TENANT, "items": [wrong]},
        )



def test_founder_agreement_work_retains_exact_source_revision_and_identity():
    fei = "FEI-" + "A" * 32
    key = "FOUNDER_AGREEMENT:" + fei + ":EXECUTE"
    task = {
        "tenant_id": TENANT, "work_item_id": key,
        "title": "Complete Senior Architect employment agreement",
        "description": "Separate signing and acceptance required",
        "kind": "HR_FOUNDER_AGREEMENT_EXECUTION",
        "status": "PENDING_ACTION", "priority": "HIGH",
        "revision": 2, "owner_principal_id": PRINCIPAL,
        "audience_evidence": {
            "tenant_id": TENANT, "source": "HR",
            "record_id": key, "source_revision": 2,
            "audience": "OPERATING",
            "evidence_ref": "EXEC-opaque:revision:2", "source_verified": True,
            "critical_gate": False, "critical_gate_evidence_ref": None,
        },
    }
    payload = build_unified_my_work(
        tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
        hr={"tenant_id": TENANT, "items": [task]},
    )
    assert len(payload["items"]) == 1
    row = payload["items"][0]
    assert row["source_key"] == "HR:" + key
    assert row["revision"] == 2
    assert row["owner_principal_id"] == PRINCIPAL
    assert row["kind"] == "HR_FOUNDER_AGREEMENT_EXECUTION"
    assert row["audience"] == "OPERATING"
    assert row["audience_source_revision"] == 2
    for bad in (
        {**task, "owner_principal_id": "foreign"},
        {**task, "revision": 0},
        {**task, "work_item_id": "FOUNDER_AGREEMENT:FEI-INVALID:EXECUTE"},
    ):
        with pytest.raises(UnifiedMyWorkProjectionError,
                           match="HR_FOUNDER_AGREEMENT_SOURCE_IDENTITY_INVALID"):
            build_unified_my_work(
                tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
                hr={"tenant_id": TENANT, "items": [bad]},
            )
    stale = {**task, "revision": 3}
    with pytest.raises(UnifiedMyWorkProjectionError,
                       match="WORK_AUDIENCE_REVISION_MISMATCH"):
        build_unified_my_work(
            tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
            hr={"tenant_id": TENANT, "items": [stale]},
        )



def test_founder_agreement_finance_queue_preserves_exact_controller_and_revision():
    id = "FOUNDER_AGREEMENT_FINANCE:FAG-" + "B" * 32 + ":REVIEW"
    row = {
        "tenant_id": TENANT, "work_item_id": id, "kind": "HR_FOUNDER_AGREEMENT_FINANCE_REVIEW",
        "title": "Review Senior Architect agreement compensation",
        "status": "PENDING_ACTION", "priority": "HIGH",
        "revision": 4, "owner_principal_id": PRINCIPAL,
    }
    data = build_unified_my_work(
        tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
        hr={"tenant_id": TENANT, "items": [row]},
    )
    assert data["items"][0]["source_key"] == "HR:" + id
    assert data["items"][0]["revision"] == 4
    assert data["items"][0]["owner_principal_id"] == PRINCIPAL
    for invalid in (
        {**row, "owner_principal_id": "other-controller"},
        {**row, "revision": 0},
        {**row, "work_item_id": "FOUNDER_AGREEMENT_FINANCE:FAG-INVALID:REVIEW"},
    ):
        with pytest.raises(UnifiedMyWorkProjectionError,
                           match="HR23_FINANCE_WORK_IDENTITY_INVALID"):
            build_unified_my_work(
                tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
                hr={"tenant_id": TENANT, "items": [invalid]},
            )



@pytest.mark.parametrize("kind,action", [
    ("HR_FOUNDER_AGREEMENT_FUNDING_RESERVE", "RESERVE"),
    ("HR_FOUNDER_AGREEMENT_FUNDING_RELEASE", "RELEASE"),
])
def test_hr23_funding_work_rejects_foreign_or_stale_source(kind, action):
    work_id = "FOUNDER_AGREEMENT_FUNDING:FAG-" + "D" * 32 + ":" + action
    row = {
        "tenant_id": TENANT, "work_item_id": work_id, "kind": kind,
        "title": "Reconcile agreement funding", "status": "PENDING_ACTION",
        "priority": "HIGH", "revision": 3, "owner_principal_id": PRINCIPAL,
    }
    matched = build_unified_my_work(
        tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
        hr={"tenant_id": TENANT, "items": [row]},
    )
    assert matched["items"][0]["source_key"] == "HR:" + work_id
    assert matched["items"][0]["revision"] == 3
    for invalid in (
        {**row, "owner_principal_id": "other-controller"},
        {**row, "revision": 0},
        {**row, "work_item_id": work_id.replace("FAG-", "BAD-")},
        {**row, "work_item_id": work_id.replace(action, "OTHER")},
    ):
        with pytest.raises(UnifiedMyWorkProjectionError,
                           match="HR23_FUNDING_WORK_IDENTITY_INVALID"):
            build_unified_my_work(
                tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
                hr={"tenant_id": TENANT, "items": [invalid]},
            )



def test_independent_legal_template_review_work_identity_is_exact():
    work_id="LEGAL_TEMPLATE:ELT-"+"E"*32+":REVIEW"
    row={
        "tenant_id":TENANT,"work_item_id":work_id,
        "kind":"HR_EMPLOYMENT_LEGAL_TEMPLATE_REVIEW",
        "title":"Review employment legal template",
        "status":"PENDING_ACTION","priority":"HIGH",
        "revision":1,"owner_principal_id":PRINCIPAL,
    }
    projection=build_unified_my_work(
        tenant_id=TENANT,principal_id=PRINCIPAL,now=NOW,
        hr={"tenant_id":TENANT,"items":[row]},
    )
    assert projection["items"][0]["source_key"]=="HR:"+work_id
    assert projection["items"][0]["revision"]==1
    for bad in (
        {**row,"owner_principal_id":"other"},
        {**row,"revision":0},
        {**row,"work_item_id":work_id.replace("ELT-","BAD-")},
    ):
        with pytest.raises(UnifiedMyWorkProjectionError,
                           match="HR23_LEGAL_WORK_IDENTITY_INVALID"):
            build_unified_my_work(
                tenant_id=TENANT,principal_id=PRINCIPAL,now=NOW,
                hr={"tenant_id":TENANT,"items":[bad]},
            )



def test_tenant_agreement_preparation_preserves_owner_revision_and_denies_foreign():
    work_id="AGREEMENT_PREPARE:OFF-123456"
    row={
        "tenant_id":TENANT,"work_item_id":work_id,
        "title":"Prepare employment agreement","description":"Finance verified",
        "kind":"HR_TENANT_AGREEMENT_PREPARE","status":"PENDING_ACTION",
        "priority":"HIGH","revision":3,"owner_principal_id":PRINCIPAL,
    }
    projection=build_unified_my_work(
        tenant_id=TENANT,principal_id=PRINCIPAL,now=NOW,
        hr={"tenant_id":TENANT,"items":[row]},
    )
    assert len(projection["items"])==1
    item=projection["items"][0]
    assert item["source_key"]=="HR:"+work_id
    assert item["revision"]==3
    assert item["owner_principal_id"]==PRINCIPAL
    assert item["completion_route"] is None
    for altered in (
        {**row,"owner_principal_id":"foreign-principal"},
        {**row,"revision":0},
        {**row,"status":"COMPLETED"},
        {**row,"work_item_id":"AGREEMENT_PREPARE:@invalid"},
    ):
        with pytest.raises(UnifiedMyWorkProjectionError,
                           match="HR_TENANT_AGREEMENT_SOURCE_INVALID"):
            build_unified_my_work(
                tenant_id=TENANT,principal_id=PRINCIPAL,now=NOW,
                hr={"tenant_id":TENANT,"items":[altered]},
            )
    with pytest.raises(UnifiedMyWorkProjectionError):
        build_unified_my_work(
            tenant_id=TENANT,principal_id=PRINCIPAL,now=NOW,
            hr={"tenant_id":"foreign-tenant","items":[row]},
        )




def test_module_task_rejects_foreign_worker_even_when_tenant_matches():
    module_item=item("sensitive-work")
    for field in ("created_by_principal_id","owner_principal_id"):
        other={**module_item,field:"other-worker"}
        with pytest.raises(UnifiedMyWorkProjectionError,
                           match="MY_WORK_MODULE_PRINCIPAL_OWNERSHIP_REQUIRED"):
            build_unified_my_work(tenant_id=TENANT,principal_id=PRINCIPAL,
                                  now=NOW,operations={"tenant_id":TENANT,"items":[other]})
    # A legitimately delegated task has a source-owned positive revision.
    delegated = {**module_item, "created_by_principal_id": "prior-worker",
                 "assignment_revision": 1}
    projected = build_unified_my_work(
        tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
        operations={"tenant_id": TENANT, "items": [delegated]},
    )
    assert projected["items"][0]["owner_principal_id"] == PRINCIPAL
    assert projected["items"][0]["created_by_principal_id"] == "prior-worker"
    for bad_revision in (-1, None, True, "1"):
        with pytest.raises(UnifiedMyWorkProjectionError,
                           match="MY_WORK_MODULE_PRINCIPAL_OWNERSHIP_REQUIRED"):
            build_unified_my_work(
                tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
                operations={"tenant_id": TENANT, "items": [
                    {**delegated, "assignment_revision": bad_revision}
                ]},
            )
    with pytest.raises(UnifiedMyWorkProjectionError,
                       match="MY_WORK_MODULE_PRINCIPAL_OWNERSHIP_REQUIRED"):
        build_unified_my_work(tenant_id=TENANT,principal_id=PRINCIPAL,
                              now=NOW,intelligence={"tenant_id":TENANT,
                                                    "items":[{"work_item_id":"x",
                                                              "title":"unowned","status":"OPEN"}]})


def test_crm_work_owner_cannot_be_replaced_by_tenant_read_permission():
    """CRM tenant read may not expose another worker's personal My Work item."""
    own = item("crm-own")
    other = {**item("crm-foreign"), "owner_principal_id": "another-principal"}
    positive = build_unified_my_work(
        tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
        crm={"tenant_id": TENANT, "items": [own]},
    )
    assert [row["work_item_id"] for row in positive["items"]] == ["crm-own"]
    for foreign in (other, {**other, "owner_principal_id": None}):
        with pytest.raises(
            UnifiedMyWorkProjectionError,
            match="MY_WORK_CRM_PRINCIPAL_OWNERSHIP_REQUIRED",
        ):
            build_unified_my_work(
                tenant_id=TENANT, principal_id=PRINCIPAL, now=NOW,
                crm={"tenant_id": TENANT, "items": [foreign]},
            )

# ARTIFACT: test_unified_my_work_projection.py
# VERSION: v1.25.0-SOURCE-OVERDUE-COUNTS-CERT
# AUTHORITY BOUNDARY: pure projection checks; no IAM or source mutation
# TENANT POSTURE: exact source envelope and row validation
# FAIL-CLOSED POSTURE: malformed, forged or foreign project work denies
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
# END OF WILSY OS SOVEREIGN ARTIFACT
