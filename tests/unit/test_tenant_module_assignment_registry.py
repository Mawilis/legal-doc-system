"""TITLE: WILSY OS Module Assignment Lineage Certification
VERSION: v1.1.0-P0-REVOKED-ASSIGNMENT-RESTORATION-CERT
AUTHORITY: Synthetic source persistence adversarial certification only.
EPITOME: Proves audited assign, reassign, revoke, stale revision, scope, replay,
         immutable creator-independent source lineage and absence of grants.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_module_assignment_registry.py
COLLABORATION / OWNERSHIP: Module assignment source registry and future
         authorized Operations/Intelligence command adapters.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.1.0-P0-REVOKED-ASSIGNMENT-RESTORATION-CERT proves revoked owner recovered only through correct revision and RESTORE event, with stale duplicate denied.
HISTORICAL CHANGELOG: v1.0.0-P0-MODULE-ASSIGNMENT-REVISION-REPLAY-TESTS verifies exact
           persistence invariants without pretending to certify runtime IAM.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque principal IDs only.
TENANT BOUNDARY: Every lookup and command scoped to tenant and module.
AUTHORITY BOUNDARY: No workflow admission, API or employee relationship issued.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from tools.eos.workspaces.persistence.tenant_module_assignment_registry import (
    ModuleAssignmentConflict, ModuleAssignmentError, ModuleAssignmentRegistry,
    ensure_indexes,
)

NOW = datetime(2026, 12, 3, 12, tzinfo=timezone.utc)


class Cursor(list):
    def sort(self, key, direction):
        return Cursor(sorted(self, key=lambda item: item[key]))


class Collection:
    def __init__(self):
        self.rows = []
        self.indexes = []

    def create_index(self, fields, **options):
        self.indexes.append((fields, options))

    def find_one(self, query, *, session):
        assert session is not None
        return next((r.copy() for r in self.rows
                     if all(r.get(k) == v for k, v in query.items())), None)

    def find(self, query, *, session):
        assert session is not None
        return Cursor(r.copy() for r in self.rows
                      if all(r.get(k) == v for k, v in query.items()))

    def insert_one(self, document, *, session):
        assert session is not None
        self.rows.append(dict(document))
        return SimpleNamespace(inserted_id=len(self.rows))

    def update_one(self, query, update, *, session):
        assert session is not None
        for row in self.rows:
            if all(row.get(k) == v for k, v in query.items()):
                row.update(update["$set"])
                return SimpleNamespace(matched_count=1)
        return SimpleNamespace(matched_count=0)


def command(**overrides):
    data = dict(
        tenant_id="tenant-A", module="operations", work_item_id="task-1",
        actor_principal_id="manager-A", expected_assignee_principal_id=None,
        recipient_principal_id="worker-A", expected_revision=0,
        idempotency_key="assign-1", reason="Assign approved operational duty",
        observed_at=NOW, session=object(),
    )
    data.update(overrides)
    return data


def test_source_lineage_assign_reassign_revoke_and_exact_history():
    current, events = Collection(), Collection()
    ensure_indexes(current, events)
    registry = ModuleAssignmentRegistry(current, events)
    first = registry.transition(**command())
    assert first["revision"] == 1
    assert first["assignee_principal_id"] == "worker-A"
    assert first["status"] == "ACTIVE"
    assert registry.transition(**command()) == first
    assert len(events.rows) == 1

    second = registry.transition(**command(
        expected_revision=1, expected_assignee_principal_id="worker-A",
        recipient_principal_id="worker-B", idempotency_key="reassign-2",
    ))
    assert second["revision"] == 2
    assert second["assignee_principal_id"] == "worker-B"
    assert len(events.rows) == 2

    revoked = registry.transition(**command(
        expected_revision=2, expected_assignee_principal_id="worker-B",
        recipient_principal_id=None, idempotency_key="revoke-3",
        reason="Recipient authority revoked following change",
    ))
    assert revoked["revision"] == 3
    assert revoked["assignee_principal_id"] is None
    assert revoked["status"] == "REVOKED"
    assert [row["operation"] for row in registry.history(
        tenant_id="tenant-A", module="operations",
        work_item_id="task-1", session=object(),
    )] == ["ASSIGN", "REASSIGN", "REVOKE"]
    assert registry.history(
        tenant_id="tenant-B", module="operations",
        work_item_id="task-1", session=object(),
    ) == ()
    assert registry.current(
        tenant_id="tenant-A", module="intelligence",
        work_item_id="task-1", session=object(),
    ) is None
    assert len(current.rows) == 1
    assert len(events.rows) == 3
    recovered = registry.transition(**command(
        expected_revision=3, expected_assignee_principal_id=None,
        recipient_principal_id="worker-C", idempotency_key="restore-4",
        reason="Reassign after verified workforce revocation",
    ))
    assert recovered["revision"] == 4
    assert recovered["status"] == "ACTIVE"
    assert recovered["assignee_principal_id"] == "worker-C"
    assert registry.transition(**command(
        expected_revision=3, expected_assignee_principal_id=None,
        recipient_principal_id="worker-C", idempotency_key="restore-4",
        reason="Reassign after verified workforce revocation",
    )) == recovered
    assert len(events.rows) == 4
    with pytest.raises(ModuleAssignmentConflict, match="STALE_REVISION"):
        registry.transition(**command(
            expected_revision=3, expected_assignee_principal_id=None,
            recipient_principal_id="worker-D", idempotency_key="restore-stale",
        ))
    assert registry.history(
        tenant_id="tenant-A", module="operations",
        work_item_id="task-1", session=object(),
    )[-1]["operation"] == "RESTORE"


def test_replay_divergence_stale_revision_and_superseded_replay_deny():
    registry = ModuleAssignmentRegistry(Collection(), Collection())
    registry.transition(**command())
    with pytest.raises(ModuleAssignmentConflict, match="DIVERGENT_REPLAY"):
        registry.transition(**command(recipient_principal_id="worker-C"))
    with pytest.raises(ModuleAssignmentConflict, match="ALREADY_INITIALIZED"):
        registry.transition(**command(idempotency_key="other-initial"))
    with pytest.raises(ModuleAssignmentConflict, match="STALE_REVISION"):
        registry.transition(**command(
            expected_revision=7, expected_assignee_principal_id="worker-A",
            recipient_principal_id="worker-B", idempotency_key="stale",
        ))
    registry.transition(**command(
        expected_revision=1, expected_assignee_principal_id="worker-A",
        recipient_principal_id="worker-B", idempotency_key="new",
    ))
    with pytest.raises(ModuleAssignmentConflict, match="REPLAY_SUPERSEDED"):
        registry.transition(**command())
    with pytest.raises(ModuleAssignmentConflict, match="STALE_REVISION"):
        registry.transition(**command(
            expected_revision=1, expected_assignee_principal_id="worker-A",
            recipient_principal_id=None, idempotency_key="stale-revoke",
        ))


@pytest.mark.parametrize("change", [
    {"module": "legal"},
    {"module": "hr"},
    {"module": "projects"},
    {"tenant_id": " tenant-A"},
    {"actor_principal_id": ""},
    {"idempotency_key": ""},
    {"reason": " "},
    {"recipient_principal_id": None},
    {"expected_revision": -1},
    {"expected_revision": True},
    {"session": None},
    {"observed_at": datetime(2026, 12, 3)},
    {"expected_revision": 1, "expected_assignee_principal_id": None},
])
def test_invalid_or_unadmitted_boundary_never_writes(change):
    current, events = Collection(), Collection()
    registry = ModuleAssignmentRegistry(current, events)
    with pytest.raises(ModuleAssignmentError):
        registry.transition(**command(**change))
    assert current.rows == []
    assert events.rows == []


def test_source_collection_indexes_are_exact_tenant_first():
    current, events = Collection(), Collection()
    ensure_indexes(current, events)
    assert len(current.indexes) == 2
    assert len(events.indexes) == 2
    assert all(fields[0] == ("tenant_id", 1) for fields, _ in
               [*current.indexes, *events.indexes])
    assert all(options.get("expireAfterSeconds") is None
               for _, options in [*current.indexes, *events.indexes])


# ARTIFACT: tests/unit/test_tenant_module_assignment_registry.py
# VERSION: v1.1.0-P0-REVOKED-ASSIGNMENT-RESTORATION-CERT
# AUTHORITY BOUNDARY: Source-lineage storage tests, not IAM admission.
# TENANT POSTURE: Exact tenant/module/task/actor coordinates.
# FAIL-CLOSED POSTURE: Missing, stale or conflicting assignment fails.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
