"""TITLE: WILSY OS Module Work Actor-Owned Registry Unit Certification
VERSION: v1.5.0-P0-REVOKED-OWNER-RECOVERY-SOURCE-CERT
AUTHORITY: Synthetic test fixture; never production IAM, payroll or employment.
EPITOME: Verify authenticated tenant/module creator scope and prohibit
foreign-principal completion or replay without a governed assignment.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_module_work_registry.py
COLLABORATION / OWNERSHIP: Module work domain/registry/service, EOS API,
My Work source consumer, and disposable test Mongo when configured.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.5.0-P0-REVOKED-OWNER-RECOVERY-SOURCE-CERT confirms only exact null-owner revoked revision may be recovered, old worker stays excluded and stale recovery denies.
HISTORICAL CHANGELOG: v1.4.1-P0-MONGO-EXISTS-CAS-FAKE-PARITY implements Mongo $exists CAS matching in disposable unit collection; preserves all owner and revocation assertions.
HISTORICAL CHANGELOG: v1.4.0-P0-OWNER-HANDOFF-AND-REVOCATION-CERT verifies source owner differs from immutable creator and revoked owner cannot execute, with manager inventory readback.
HISTORICAL CHANGELOG: v1.3.0-P0-SOURCE-OWNER-CAS-AND-INDEX-CERT adds owner-index and real Mongo $or/$exists fake query parity; creator identity remains immutable.
HISTORICAL CHANGELOG: v1.2.0-P0-INDEXED-PERSONAL-QUEUE-CERT verifies indexed creator scope, actionable status and 260-foreign-worker non-starvation.
HISTORICAL CHANGELOG: v1.1.0-P0-PRINCIPAL-OWNERSHIP-CERT binds completion tests to exact principal and adds
cross-worker denial checks without introducing role or delegated authority.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic tenants/principals only; no real staff data.
TENANT BOUNDARY: Exact tenant and original creator must match.
AUTHORITY BOUNDARY: Source IAM plus original creator, not manager reassignment.
FINANCIAL AUTHORITY BOUNDARY: No financial execution.
"""
from datetime import datetime, timedelta, timezone
from dataclasses import replace

import pytest

from tools.eos.workspaces.domain.tenant_module_work_item import (
    TenantModuleWorkItem, ModuleWorkStatus,
)
from tools.eos.workspaces.persistence.tenant_module_work_registry import (
    TenantModuleWorkRegistry, ModuleWorkRegistryConflict,
    ModuleWorkRegistryNotFound, ModuleWorkRegistryError, ensure_indexes,
)

NOW = datetime(2026, 11, 3, 8, tzinfo=timezone.utc)
TENANT = "WILSYTENANT-4CD2FZ4O"


class Cursor(list):
    def sort(self, *_args, **_kwargs):
        return self

    def limit(self, _value):
        return self


class Collection:
    def __init__(self):
        self.rows = []
        self.indexes = []

    def create_index(self, keys, **kwargs):
        self.indexes.append((keys, kwargs))

    def find_one(self, query, session=None):
        assert session is not None
        return next((row for row in self.rows if all(row.get(k) == v for k, v in query.items())), None)

    def insert_one(self, document, session=None):
        assert session is not None
        self.rows.append(dict(document))

    def find(self, query, session=None):
        assert session is not None
        def matches(row, criteria):
            for key, value in criteria.items():
                if key == "$or":
                    if not any(matches(row, clause) for clause in value):
                        return False
                elif isinstance(value, dict) and "$in" in value:
                    if row.get(key) not in value["$in"]:
                        return False
                elif isinstance(value, dict) and "$exists" in value:
                    if (key in row) is not value["$exists"]:
                        return False
                elif row.get(key) != value:
                    return False
            return True
        return Cursor(row for row in self.rows if matches(row, query))

    def update_one(self, query, update, session=None):
        assert session is not None
        def matches(row, criteria):
            for key, value in criteria.items():
                if isinstance(value, dict) and "$exists" in value:
                    if (key in row) is not value["$exists"]:
                        return False
                elif row.get(key) != value:
                    return False
            return True
        row = next((row for row in self.rows if matches(row, query)), None)
        if row is None:
            return type("Result", (), {"matched_count": 0})()
        row.update(update["$set"])
        return type("Result", (), {"matched_count": 1})()


def make_item(tenant=TENANT):
    return TenantModuleWorkItem.create(
        tenant_id=tenant, title="Prepare client follow-up",
        created_by_principal_id="principal-1", now=NOW,
    )


def test_registry_requires_collection_and_caller_session():
    with pytest.raises(ModuleWorkRegistryError):
        TenantModuleWorkRegistry(None)
    registry = TenantModuleWorkRegistry(Collection())
    with pytest.raises(ModuleWorkRegistryError, match="SESSION_REQUIRED"):
        registry.create_or_replay(make_item(), idempotency_key="cmd-1", session=None)


def test_create_replay_is_exact_and_divergent_reuse_denies():
    registry = TenantModuleWorkRegistry(Collection())
    item = make_item()
    assert registry.create_or_replay(item, idempotency_key="cmd-1", session=object()) == item
    assert registry.create_or_replay(item, idempotency_key="cmd-1", session=object()) == item
    changed = make_item()
    changed = replace(changed, title="Different command")
    with pytest.raises(ModuleWorkRegistryConflict):
        registry.create_or_replay(changed, idempotency_key="cmd-1", session=object())


def test_get_and_list_are_exact_tenant_scoped():
    registry = TenantModuleWorkRegistry(Collection())
    item = make_item()
    registry.create_or_replay(item, idempotency_key="cmd-1", session=object())
    assert registry.get(tenant_id=TENANT, work_item_id=item.work_item_id, session=object()) == item
    with pytest.raises(ModuleWorkRegistryNotFound):
        registry.get(tenant_id="OTHER-TENANT", work_item_id=item.work_item_id, session=object())
    assert registry.list_for_tenant(tenant_id="OTHER-TENANT", session=object()) == ()


def test_daily_queue_projection_is_tenant_scoped():
    registry = TenantModuleWorkRegistry(Collection())
    item = make_item()
    registry.create_or_replay(item, idempotency_key="cmd-1", session=object())
    queue = registry.daily_queue(tenant_id=TENANT, now=NOW, session=object())
    assert len(queue) == 1
    assert queue[0]["work_item_id"] == item.work_item_id


def test_real_source_owner_is_distinct_from_creator_and_revocation_denies_completion():
    registry = TenantModuleWorkRegistry(Collection())
    created = make_item()
    registry.create_or_replay(created, idempotency_key="created", session=object())
    assigned = registry.transfer_owner(
        tenant_id=TENANT, work_item_id=created.work_item_id,
        expected_owner_principal_id="principal-1", expected_revision=0,
        recipient_principal_id="worker-2", now=NOW + timedelta(minutes=1),
        session=object(),
    )
    assert assigned.created_by_principal_id == "principal-1"
    assert registry.daily_queue_for_principal(
        tenant_id=TENANT, principal_id="principal-1",
        now=NOW + timedelta(minutes=2), session=object(),
    ) == ()
    worker_queue = registry.daily_queue_for_principal(
        tenant_id=TENANT, principal_id="worker-2",
        now=NOW + timedelta(minutes=2), session=object(),
    )
    assert worker_queue[0]["owner_principal_id"] == "worker-2"
    assert worker_queue[0]["created_by_principal_id"] == "principal-1"
    assert worker_queue[0]["assignment_revision"] == 1
    assert registry.daily_queue(
        tenant_id=TENANT, now=NOW + timedelta(minutes=2), session=object(),
    )[0]["owner_principal_id"] == "worker-2"
    with pytest.raises(ModuleWorkRegistryNotFound):
        registry.complete(
            tenant_id=TENANT, work_item_id=created.work_item_id,
            principal_id="principal-1", completion_note="Creator bypass",
            now=NOW + timedelta(minutes=2), session=object(),
        )
    registry.transfer_owner(
        tenant_id=TENANT, work_item_id=created.work_item_id,
        expected_owner_principal_id="worker-2", expected_revision=1,
        recipient_principal_id=None, now=NOW + timedelta(minutes=3),
        session=object(),
    )
    assert registry.daily_queue_for_principal(
        tenant_id=TENANT, principal_id="worker-2",
        now=NOW + timedelta(minutes=4), session=object(),
    ) == ()
    inventory = registry.daily_queue(
        tenant_id=TENANT, now=NOW + timedelta(minutes=4), session=object(),
    )
    assert inventory[0]["owner_principal_id"] is None
    assert inventory[0]["assignment_revision"] == 2
    with pytest.raises(ModuleWorkRegistryNotFound):
        registry.complete(
            tenant_id=TENANT, work_item_id=created.work_item_id,
            principal_id="worker-2", completion_note="Revoked bypass",
            now=NOW + timedelta(minutes=4), session=object(),
        )
    registry.transfer_owner(
        tenant_id=TENANT, work_item_id=created.work_item_id,
        expected_owner_principal_id=None, expected_revision=2,
        recipient_principal_id="worker-3",
        now=NOW + timedelta(minutes=5), session=object(),
    )
    restored_queue = registry.daily_queue_for_principal(
        tenant_id=TENANT, principal_id="worker-3",
        now=NOW + timedelta(minutes=6), session=object(),
    )
    assert [row["work_item_id"] for row in restored_queue] == [created.work_item_id]
    assert restored_queue[0]["assignment_revision"] == 3
    assert registry.daily_queue_for_principal(
        tenant_id=TENANT, principal_id="worker-2",
        now=NOW + timedelta(minutes=6), session=object(),
    ) == ()
    with pytest.raises(ModuleWorkRegistryConflict):
        registry.transfer_owner(
            tenant_id=TENANT, work_item_id=created.work_item_id,
            expected_owner_principal_id=None, expected_revision=2,
            recipient_principal_id="worker-4",
            now=NOW + timedelta(minutes=6), session=object(),
        )


def test_index_set_is_tenant_first_and_has_no_ttl():
    collection = Collection()
    ensure_indexes(collection)
    assert len(collection.indexes) == 5
    assert any([name for name, _ in keys] == [
        "tenant_id", "created_by_principal_id", "status", "due_at", "created_at"
    ] and options.get("name") == "module_work_tenant_creator_status_due"
       for keys, options in collection.indexes)
    assert all(keys[0][0] == "tenant_id" for keys, _ in collection.indexes)
    assert any(options.get("name") == "module_work_tenant_owner_status_due" for _, options in collection.indexes)
    assert all(kwargs.get("expireAfterSeconds") is None for _, kwargs in collection.indexes)


def test_indexed_personal_queue_excludes_foreign_and_terminal_items_before_limit():
    collection = Collection()
    registry = TenantModuleWorkRegistry(collection)
    owned = make_item()
    registry.create_or_replay(owned, idempotency_key="mine", session=object())
    for i in range(260):
        foreign = replace(
            make_item(),
            work_item_id=f"foreign-{i:04d}",
            created_by_principal_id="other-worker",
        )
        registry.create_or_replay(
            foreign, idempotency_key=f"foreign-{i}", session=object(),
        )
    queue = registry.daily_queue_for_principal(
        tenant_id=TENANT, principal_id="principal-1",
        now=NOW, session=object(),
    )
    assert len(queue) == 1
    assert queue[0]["work_item_id"] == owned.work_item_id
    assert registry.daily_queue_for_principal(
        tenant_id=TENANT, principal_id="other-absent",
        now=NOW, session=object(),
    ) == ()
    assert registry.daily_queue_for_principal(
        tenant_id="OTHER-TENANT", principal_id="principal-1",
        now=NOW, session=object(),
    ) == ()
    assert collection.indexes == []


def test_terminal_work_item_not_in_daily_queue():
    registry = TenantModuleWorkRegistry(Collection())
    item = make_item()
    completed = replace(
        item, status=ModuleWorkStatus.COMPLETED,
        completed_at=NOW, updated_at=NOW,
    )
    # Completed records are excluded from actionable queue even when hydrated
    # from a source snapshot; registry creation remains an immutable insert.
    from tools.eos.workspaces.domain.tenant_module_work_item import build_daily_queue
    assert build_daily_queue([completed], tenant_id=TENANT, now=NOW) == ()


def test_completion_is_tenant_scoped_compare_and_set_and_exact_replay():
    registry = TenantModuleWorkRegistry(Collection())
    item = make_item()
    registry.create_or_replay(item, idempotency_key="cmd-1", session=object())
    completed = registry.complete(
        tenant_id=TENANT, work_item_id=item.work_item_id,
        principal_id="principal-1", completion_note="Confirmed completed", now=NOW, session=object(),
    )
    assert completed.status is ModuleWorkStatus.COMPLETED
    assert registry.complete(
        tenant_id=TENANT, work_item_id=item.work_item_id,
        principal_id="principal-1", completion_note="Confirmed completed", now=NOW, session=object(),
    ) == completed
    with pytest.raises(ModuleWorkRegistryConflict):
        registry.complete(
            tenant_id=TENANT, work_item_id=item.work_item_id,
            principal_id="principal-1", completion_note="Different evidence", now=NOW, session=object(),
        )
    with pytest.raises(ModuleWorkRegistryNotFound):
        registry.complete(
            tenant_id="OTHER-TENANT", work_item_id=item.work_item_id,
            principal_id="principal-1", completion_note="Confirmed completed", now=NOW, session=object(),
        )


def test_second_principal_cannot_complete_or_replay_same_tenant_task():
    registry = TenantModuleWorkRegistry(Collection())
    item = make_item()
    registry.create_or_replay(item, idempotency_key="owner-task", session=object())
    with pytest.raises(ModuleWorkRegistryNotFound, match="MODULE_WORK_NOT_FOUND"):
        registry.complete(
            tenant_id=TENANT, work_item_id=item.work_item_id,
            principal_id="other-worker", completion_note="Not my work",
            now=NOW, session=object(),
        )
    assert registry.get(tenant_id=TENANT, work_item_id=item.work_item_id,
                        session=object()).status is ModuleWorkStatus.OPEN
    registry.complete(tenant_id=TENANT, work_item_id=item.work_item_id,
                      principal_id="principal-1",completion_note="Done",
                      now=NOW,session=object())
    with pytest.raises(ModuleWorkRegistryNotFound):
        registry.complete(tenant_id=TENANT, work_item_id=item.work_item_id,
                          principal_id="other-worker",completion_note="Done",
                          now=NOW,session=object())

# ARTIFACT: tests/unit/test_tenant_module_work_registry.py
# VERSION: v1.5.0-P0-REVOKED-OWNER-RECOVERY-SOURCE-CERT
# AUTHORITY BOUNDARY: Test-only worker/tenant completion policy evidence.
# TENANT POSTURE: Same tenant is insufficient without original creator scope.
# FAIL-CLOSED POSTURE: Foreign worker, stale state or invalid context denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
