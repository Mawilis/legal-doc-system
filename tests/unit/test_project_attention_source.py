"""TITLE: WILSY OS Exact-Participant Project Daily Attention Certificate
VERSION: v1.4.0-AUDITED-WORKSPACE-SOURCE-CERT
AUTHORITY: Synthetic authenticated-source isolation and projection tests.
EPITOME: Verify exact principal/tenant queue, current project participation,
         blocked work, revoked visibility and denial of inherited founder IAM.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_project_attention_source.py
COLLABORATION / OWNERSHIP: project_attention_source, Projects router, My Work.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.4.0-AUDITED-WORKSPACE-SOURCE-CERT verifies independently audited workspace provenance after project authorization and bounded per-department evidence reuse.
HISTORICAL CHANGELOG: v1.3.0-CURRENT-DEPARTMENT-SOURCE-CERT tests active, inactive and changed source department without inferring purpose.
HISTORICAL CHANGELOG: v1.2.1-COMPLETED-PREDECESSOR-CERT verifies that a
         completed predecessor exits My Work but unlocks its dependent.
CHANGELOG: v1.2.0-DEPENDENCY-READINESS-SOURCE-CERT tests independent predecessor
         status resolution and fail-closed missing records in the project snapshot.
CHANGELOG: v1.1.1-BATCH-ATTENTION-PURPOSE-CERT adjusts synthetic
         collection reads for bounded batch evidence while preserving exact
         participant admission and unclassified visibility.
CHANGELOG: v1.1.0-AUDITED-PURPOSE-SOURCE-ADAPTER-CERT certifies
         missing work-purpose evidence remains visible as UNCLASSIFIED,
         forwards exact source task revision and fails closed on tampering
         while retaining existing participant/tenant scope.
CHANGELOG: v1.0.0-PROJECT-ATTENTION-SOURCE-DENIAL-CERT certifies no cross-
         principal/tenant work, no revoked participant visibility or fake due time.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Pure synthetic identities; no live tenant records.
TENANT BOUNDARY: Work source scopes assignee and every project authorization.
AUTHORITY BOUNDARY: No inherited founder, owner, task mutation or IAM creation.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace
from typing import cast
from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext

import pytest
from fastapi import HTTPException

from tools.eos.api import project_attention_source as source
from tools.eos.saas.projects.project_task_registry import ProjectTask

TENANT = "attention-tenant"
PRINCIPAL = "participant-a"
PROJECT = "prj-" + "a" * 48
NOW = datetime(2026, 11, 18, 8, 0, tzinfo=timezone.utc)


class _Cursor:
    """Yield fake Mongo rows through the same batch_size API."""

    def __init__(self, rows):
        self.rows = rows

    def batch_size(self, count):
        assert count == 100
        return iter(self.rows)


class _Collection:
    """Check that every source read contains exact principal and tenant."""

    def __init__(self, rows):
        self.rows = rows

    def find(self, query, session):
        assert session is not None
        assert query["tenant_id"] == TENANT
        if "task_id" in query:
            assert query["project_id"] == PROJECT
            requested = set(query["task_id"]["$in"])
            return _Cursor([row for row in self.rows if row["task_id"] in requested])
        assert query["assignee_principal_id"] == PRINCIPAL
        assert set(query["status"]["$in"]) == {"TODO", "IN_PROGRESS", "BLOCKED"}
        return _Cursor([row for row in self.rows if row["assignee_principal_id"] == PRINCIPAL
                        and row["status"] in {"TODO", "IN_PROGRESS", "BLOCKED"}])


def _task(task_id, status):
    return ProjectTask(
        tenant_id=TENANT, project_id=PROJECT, task_id=task_id,
        kind="TASK", parent_task_id=None,
        title="Action required", description="Verified project work",
        status=status, assignee_principal_id=PRINCIPAL, due_date="2026-11-20",
        depends_on=(), created_by_principal_id="project-owner",
        updated_by_principal_id="project-owner", created_at=NOW, updated_at=NOW,
    )


def _context(role="PROJECTS_PARTICIPANT_CONTRIBUTOR"):
    return cast(TenantAuthorizationContext, SimpleNamespace(
        tenant_id=TENANT, identity=SimpleNamespace(identity_id=PRINCIPAL),
        decision=SimpleNamespace(authorization_role=role),
    ))


def _wire(monkeypatch, rows, *, active=True, role="CONTRIBUTOR", department_id=None, department_active=True, designated=False):
    class _AbsentPurpose:
        def find(self, query, *, session):
            assert session is not None
            assert query["tenant_id"] == TENANT
            assert set(query["task_id"]["$in"]).issubset({row["task_id"] for row in rows})
            return []
    database = {
        source.TASK_COLLECTION: _Collection(rows),
        source.PURPOSE_COLLECTION: _AbsentPurpose(),
        source.PURPOSE_EVENT_COLLECTION: _AbsentPurpose(),
    }
    monkeypatch.setattr(source.kernel_db, "get_database", lambda: database)
    def run(_context, callback):
        return callback(object(), object())
    monkeypatch.setattr(source.projects, "_transaction", run)
    calls = []
    class Assignments:
        def get(self, *, tenant_id, project_id, principal_id, session):
            assert (tenant_id, project_id, principal_id) == (TENANT, PROJECT, PRINCIPAL)
            return SimpleNamespace(role=role)
    def participation(context, registry, project_id, session):
        calls.append(project_id)
        if not active:
            raise source.projects.ProjectParticipantNotFound("NOT_FOUND")
        return SimpleNamespace(department_id=department_id, revision=3), Assignments()
    monkeypatch.setattr(source.projects, "_require_current_project_participation", participation)
    def department(database_arg, tenant_id, requested_id, session):
        assert database_arg is database and tenant_id == TENANT
        assert requested_id == department_id and session is not None
        if not department_active:
            raise HTTPException(status_code=409, detail="PROJECT_DEPARTMENT_NOT_ELIGIBLE")
        return {"department_id": requested_id, "name": "Engineering", "revision": 2, "status": "ACTIVE"}
    monkeypatch.setattr(source.projects, "_current_department", department)
    monkeypatch.setattr(source.projects, "_verified_department_designation",
        lambda *_args: {"enabled": True, "evidence_ref": "a" * 128} if designated else None)
    return calls


def test_projects_source_includes_delegated_and_blocked_work(monkeypatch):
    tasks = [
        _task("ptk-" + "b" * 48, "TODO"),
        _task("ptk-" + "c" * 48, "BLOCKED"),
    ]
    calls = _wire(monkeypatch, [task.to_dict() for task in tasks])
    result = source.read_project_attention(
        context=_context(), tenant_id=TENANT, principal_id=PRINCIPAL,
    )
    assert [row["status"] for row in result["items"]] == ["OPEN", "BLOCKED"]
    assert all(row["tenant_id"] == TENANT for row in result["items"])
    assert all(row["project_id"] == PROJECT for row in result["items"])
    assert all(row["due_at"] is None for row in result["items"])
    assert all(row["due_date"] == "2026-11-20" for row in result["items"])
    assert all(row["revision"] == 1 and row["audience_evidence"] is None
               for row in result["items"])
    assert calls == [PROJECT]  # one authorization per distinct project


@pytest.mark.parametrize("active", [True, False])
def test_department_assignment_is_current_and_separate_from_purpose(monkeypatch, active):
    task = _task("ptk-" + "b" * 48, "TODO")
    department = "dept-" + "d" * 32
    _wire(monkeypatch, [task.to_dict()], department_id=department, department_active=active)
    result = source.read_project_attention(context=_context(), tenant_id=TENANT, principal_id=PRINCIPAL)
    row = result["items"][0]
    assert row["audience_evidence"] is None
    assert row["project_department"] == (
        {"department_id": department, "name": "Engineering", "revision": 2, "status": "ACTIVE"}
        if active else None
    )
    _wire(monkeypatch, [task.to_dict()], department_id="dept-" + "e" * 32)
    changed = source.read_project_attention(context=_context(), tenant_id=TENANT, principal_id=PRINCIPAL)
    assert changed["items"][0]["project_department"]["department_id"] == "dept-" + "e" * 32


def test_only_audited_designation_enters_engineering_and_department_reads_are_cached(monkeypatch):
    """Name and work purpose cannot designate; 20 same-department tasks share lookup."""
    rows = [_task("ptk-" + format(index, "048x"), "TODO").to_dict() for index in range(1, 21)]
    department_id = "dept-" + "d" * 32
    for designated in (False, True):
        _wire(monkeypatch, rows, department_id=department_id, designated=designated)
        original = source.projects._current_department
        reads = []
        def observed(*args):
            reads.append(args)
            return original(*args)
        monkeypatch.setattr(source.projects, "_current_department", observed)
        result = source.read_project_attention(context=_context(), tenant_id=TENANT, principal_id=PRINCIPAL)
        assert len(reads) == 1
        for row in result["items"]:
            evidence = row["project_department_evidence"]
            assert evidence["tenant_id"] == TENANT and evidence["project_id"] == PROJECT
            assert evidence["project_revision"] == 3
            assert evidence["department_id"] == department_id and evidence["department_revision"] == 2
            assert evidence["workspace"] == ("ENGINEERING" if designated else "UNCLASSIFIED")
            assert evidence["evidence_ref"] == ("a" * 128 if designated else None)
            assert row["audience_evidence"] is None


def test_verified_predecessor_controls_readiness_without_exposing_identity(monkeypatch):
    predecessor = _task("ptk-" + "c" * 48, "TODO")
    dependent = _task("ptk-" + "b" * 48, "TODO")
    from dataclasses import replace
    dependent = replace(dependent, depends_on=(predecessor.task_id,), fingerprint="")
    _wire(monkeypatch, [dependent.to_dict(), predecessor.to_dict()])
    result = source.read_project_attention(
        context=_context(), tenant_id=TENANT, principal_id=PRINCIPAL,
    )
    entry = next(row for row in result["items"] if row["work_item_id"] == dependent.task_id)
    assert entry["dependency_readiness"] == "WAITING"
    assert entry["dependency_total"] == 1
    assert entry["dependency_remaining"] == 1
    assert "depends_on" not in entry
    assert "predecessor" not in entry
    assert predecessor.task_id not in repr(entry)


def test_completed_predecessor_unlocks_readiness_without_new_command(monkeypatch):
    from dataclasses import replace
    predecessor = _task("ptk-" + "c" * 48, "DONE")
    dependent = _task("ptk-" + "b" * 48, "TODO")
    dependent = replace(dependent, depends_on=(predecessor.task_id,), fingerprint="")
    _wire(monkeypatch, [dependent.to_dict(), predecessor.to_dict()])
    result = source.read_project_attention(
        context=_context(), tenant_id=TENANT, principal_id=PRINCIPAL,
    )
    assert len(result["items"]) == 1
    row = result["items"][0]
    assert row["dependency_total"] == 1
    assert row["dependency_remaining"] == 0
    assert row["dependency_readiness"] == "READY"


def test_missing_predecessor_fails_closed(monkeypatch):
    from dataclasses import replace
    dependent = _task("ptk-" + "b" * 48, "TODO")
    dependent = replace(dependent, depends_on=("ptk-" + "c" * 48,), fingerprint="")
    _wire(monkeypatch, [dependent.to_dict()])
    with pytest.raises(HTTPException) as error:
        source.read_project_attention(
            context=_context(), tenant_id=TENANT, principal_id=PRINCIPAL,
        )
    assert error.value.status_code == 503
    assert error.value.detail == "PROJECT_ATTENTION_SOURCE_INVALID"


def test_revoked_or_viewer_project_is_excluded(monkeypatch):
    task = _task("ptk-" + "b" * 48, "BLOCKED")
    for active, role in ((False, "CONTRIBUTOR"), (True, "VIEWER")):
        _wire(monkeypatch, [task.to_dict()], active=active, role=role)
        result = source.read_project_attention(
            context=_context(), tenant_id=TENANT, principal_id=PRINCIPAL,
        )
        assert result == {"tenant_id": TENANT, "items": []}


@pytest.mark.parametrize("scope", [
    {"tenant_id": "foreign-tenant", "principal_id": PRINCIPAL},
    {"tenant_id": TENANT, "principal_id": "another-principal"},
])
def test_foreign_scope_rejected_without_source_read(scope):
    with pytest.raises(HTTPException) as error:
        source.read_project_attention(context=_context(), **scope)
    assert error.value.status_code == 403


def test_founder_owner_role_does_not_inherit_project_participation():
    with pytest.raises(HTTPException) as error:
        source.read_project_attention(
            context=_context(role="PROJECTS_PLATFORM_OWNER"),
            tenant_id=TENANT, principal_id=PRINCIPAL,
        )
    assert error.value.status_code == 403


def test_corrupt_task_source_denies_complete_queue(monkeypatch):
    task = _task("ptk-" + "b" * 48, "BLOCKED")
    altered = task.to_dict()
    altered["title"] = "forged title"
    _wire(monkeypatch, [altered])
    with pytest.raises(HTTPException) as error:
        source.read_project_attention(
            context=_context(), tenant_id=TENANT, principal_id=PRINCIPAL,
        )
    assert error.value.status_code == 503
    assert error.value.detail == "PROJECT_ATTENTION_SOURCE_INVALID"


# ARTIFACT: test_project_attention_source.py
# VERSION: v1.4.0-AUDITED-WORKSPACE-SOURCE-CERT
# AUTHORITY BOUNDARY: synthetic source admission, no live tenant IAM
# TENANT POSTURE: exact principal and active-project record mandatory
# FAIL-CLOSED POSTURE: stale, forged, revoked and inherited authority denied
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
# END OF WILSY OS SOVEREIGN ARTIFACT
