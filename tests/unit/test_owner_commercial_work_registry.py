"""TITLE: WILSY OS CRM Owner Work Registry Regression Certificate
VERSION: v1.9.1-PYLANCE-COMMAND-TYPE-SAFETY
AUTHORITY: WILSY OS source-owned CRM persistence certification.
EPITOME: Verify exact-tenant create/replay, completion compare-and-set,
         persisted readback and absence of foreign-tenant disclosure.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_owner_commercial_work_registry.py
COLLABORATION / OWNERSHIP: CRM work item domain and registry; Python EOS
         owner workspace service and authenticated API.
CERTIFICATION / UPDATE DATE: 2026-12-18
CHANGELOG: v1.9.1-PYLANCE-COMMAND-TYPE-SAFETY gives registry command fixtures
    explicit TypedDict contracts and removes the incompatible list cursor override.
HISTORICAL CHANGELOG: v1.6.1-P0-MONGO-IN-FAITHFUL-QUERY-CERT implements Mongo $in semantics in the existing isolated query test double so recipient queue migration is checked against the real indexed status filter, rather than erroneously reporting an empty personal queue.
HISTORICAL CHANGELOG: v1.6.0-P0-REASSIGN-IMMUTABLE-SOURCE-AUDIT-CERT certifies exact tenant, actor, revision, recipient and reason in transactional REASSIGN audit, source owner readback, replay, wrong-tenant denial and concurrent or altered command rejection.
HISTORICAL CHANGELOG: v1.5.0-P0-IMMUTABLE-COMPLETION-AUDIT-CERT verifies source-owned completion records one immutable actor/time/before/after event, exact replay, divergent command denial, no event on non-owner, and no unaudited completion when event custody is unavailable.
HISTORICAL CHANGELOG: v1.4.2-P0-ACTIONABLE-STATUS-INDEX-CERT certifies that the per-owner index includes source status before due sorting, allowing terminal and draft records to be removed before the bounded active queue while retaining the source-only audit history.
HISTORICAL CHANGELOG: v1.4.1-P0-OWNER-INDEX-ORDER-CERT requires exact tenant/owner/due/created CRM personal-queue index before pagination, alongside prior non-TTL tenant indexes.
HISTORICAL CHANGELOG: v1.4.0-DIRECT-DRAFT-CREATION-CERT ensures new drafts
           persist without entering active attention and cannot complete
           before an independently audited activation transition.
CHANGELOG: v1.3.0-DRAFT-PROGRESS-STATUS-CERT verifies exact-owner
           persisted draft exclusion and retrieval, In Progress admission,
           immutable audit replay and foreign/stale/terminal denials.
CHANGELOG: v1.2.0-AUDITED-OWNER-CANCELLATION-CERT certifies
           owner-only terminal cancellation with CAS, exact audit, retries,
           stale revision, wrong actor and foreign tenant denial.
CHANGELOG: v1.1.0-AUDITED-CRM-TASK-EDIT-CERT exercises active-work
           compare-and-set, durable audit receipt, exact-key replay, stale,
           divergent, terminal, foreign and missing-audit-store denial.
CHANGELOG: v1.0.0-COMPLETED-CRM-RECORD-READBACK-CERT preserves existing source registry tests
           and certifies completed evidence remains retrievable from its
           owning exact-tenant record while foreign tenant reads deny.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic data only; no live records.
TENANT BOUNDARY: All fixtures verify tenant-first persistence coordinates.
AUTHORITY BOUNDARY: No test grants IAM or authorizes a production command.
FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS exclusively.
FAIL-CLOSED POSTURE: Missing, foreign, divergent or stale source rows reject.
"""

from datetime import datetime, timedelta, timezone
from dataclasses import replace
from typing import Any, TypedDict, cast

import pytest

from tools.eos.crm.domain.owner_commercial_work_item import (
    OwnerCommercialWorkItem, OwnerWorkStatus, OwnerWorkPriority, OwnerWorkItemError,
)
from tools.eos.crm.persistence.owner_commercial_work_registry import (
    OwnerCommercialWorkRegistry, OwnerWorkRegistryConflict,
    OwnerWorkRegistryNotFound, OwnerWorkRegistryError, EVENTS_COLLECTION, ensure_indexes,
)

NOW = datetime(2026, 11, 3, 8, tzinfo=timezone.utc)
TENANT = "WILSYTENANT-4CD2FZ4O"


class ReassignCommand(TypedDict):
    tenant_id: str
    work_item_id: str
    actor_principal_id: str
    recipient_principal_id: str
    expected_updated_at: datetime
    reason: str
    idempotency_key: str
    now: datetime
    session: object


class CompletionAuditCommand(TypedDict):
    tenant_id: str
    work_item_id: str
    actor_principal_id: str
    completion_note: str
    now: datetime
    session: object


class RevisionCommand(TypedDict):
    tenant_id: str
    work_item_id: str
    actor_principal_id: str
    title: str
    description: str
    priority: OwnerWorkPriority
    due_at: datetime | None
    expected_updated_at: datetime
    idempotency_key: str
    now: datetime
    session: object


class CancelCommand(TypedDict):
    tenant_id: str
    work_item_id: str
    actor_principal_id: str
    reason: str
    expected_updated_at: datetime
    idempotency_key: str
    now: datetime
    session: object


class StatusCommand(TypedDict):
    tenant_id: str
    work_item_id: str
    actor_principal_id: str
    target_status: OwnerWorkStatus
    expected_updated_at: datetime
    idempotency_key: str
    now: datetime
    session: object


class Cursor:
    def __init__(self, rows):
        self.rows = list(rows)

    def sort(self, *_args, **_kwargs):
        return self

    def limit(self, _value):
        return self

    def __iter__(self):
        return iter(self.rows)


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

    def find(self, query, projection=None, session=None):
        assert session is not None
        def matches(row):
            for key, wanted in query.items():
                if isinstance(wanted, dict) and set(wanted) == {"$in"}:
                    if row.get(key) not in wanted["$in"]:
                        return False
                elif row.get(key) != wanted:
                    return False
            return True
        rows = (row for row in self.rows if matches(row))
        if projection:
            rows = ({k: v for k, v in row.items() if projection.get(k) != 0} for row in rows)
        return Cursor(rows)

    def update_one(self, query, update, session=None):
        assert session is not None
        row = next((row for row in self.rows if all(row.get(k) == v for k, v in query.items())), None)
        if row is None:
            return type("Result", (), {"matched_count": 0})()
        row.update(update["$set"])
        return type("Result", (), {"matched_count": 1})()


def make_item(tenant=TENANT):
    return OwnerCommercialWorkItem.create(
        tenant_id=tenant, title="Prepare client follow-up",
        owner_principal_id="principal-1", now=NOW,
    )


def test_registry_requires_collection_and_caller_session():
    with pytest.raises(OwnerWorkRegistryError):
        OwnerCommercialWorkRegistry(None)
    registry = OwnerCommercialWorkRegistry(Collection())
    with pytest.raises(OwnerWorkRegistryError, match="SESSION_REQUIRED"):
        registry.create_or_replay(make_item(), idempotency_key="cmd-1", session=None)


def test_create_replay_is_exact_and_divergent_reuse_denies():
    registry = OwnerCommercialWorkRegistry(Collection())
    item = make_item()
    assert registry.create_or_replay(item, idempotency_key="cmd-1", session=object()) == item
    assert registry.create_or_replay(item, idempotency_key="cmd-1", session=object()) == item
    changed = make_item()
    changed = replace(changed, title="Different command")
    with pytest.raises(OwnerWorkRegistryConflict):
        registry.create_or_replay(changed, idempotency_key="cmd-1", session=object())


def test_get_and_list_are_exact_tenant_scoped():
    registry = OwnerCommercialWorkRegistry(Collection())
    item = make_item()
    registry.create_or_replay(item, idempotency_key="cmd-1", session=object())
    assert registry.get(tenant_id=TENANT, work_item_id=item.work_item_id, session=object()) == item
    with pytest.raises(OwnerWorkRegistryNotFound):
        registry.get(tenant_id="OTHER-TENANT", work_item_id=item.work_item_id, session=object())
    assert registry.list_for_tenant(tenant_id="OTHER-TENANT", session=object()) == ()


def test_owner_source_filter_runs_before_queue_limit_and_cannot_starve_sales():
    registry = OwnerCommercialWorkRegistry(Collection())
    for index in range(5):
        unrelated = replace(
            make_item(), source_type="CRM_ACTIVITY", source_id=f"activity-{index}",
        )
        registry.create_or_replay(
            unrelated, idempotency_key=f"other-{index}", session=object(),
        )
    sale = replace(make_item(), source_type="CRM_LEAD", source_id="lead-a")
    registry.create_or_replay(sale, idempotency_key="sales-1", session=object())
    personal = registry.daily_queue_for_owner(
        tenant_id=TENANT, owner_principal_id="principal-1", now=NOW,
        session=object(), source_type="CRM_LEAD", limit=1,
    )
    assert [row["work_item_id"] for row in personal] == [sale.work_item_id]
    assert personal[0]["source_type"] == "CRM_LEAD"


def test_daily_queue_projection_is_tenant_scoped():
    registry = OwnerCommercialWorkRegistry(Collection())
    item = make_item()
    registry.create_or_replay(item, idempotency_key="cmd-1", session=object())
    queue = registry.daily_queue(tenant_id=TENANT, now=NOW, session=object())
    assert len(queue) == 1
    assert queue[0]["work_item_id"] == item.work_item_id


def test_index_set_is_tenant_first_and_has_no_ttl():
    collection = Collection()
    ensure_indexes(collection)
    assert len(collection.indexes) == 5
    assert all(keys[0][0] == "tenant_id" for keys, _ in collection.indexes)
    assert any(
        [field for field, _direction in keys] == [
            "tenant_id", "owner_principal_id", "status", "due_at", "created_at"
        ] and kwargs.get("name") == "owner_work_tenant_owner_due"
        for keys, kwargs in collection.indexes
    )
    assert all(kwargs.get("expireAfterSeconds") is None for _, kwargs in collection.indexes)
    assert any(
        [key for key, _ in keys][:3] ==
        ["tenant_id", "owner_principal_id", "source_type"]
        for keys, _ in collection.indexes
    )


def test_manager_reassigns_existing_active_crm_work_with_immutable_audit():
    records, events = Collection(), Collection()
    ensure_indexes(records, events)
    registry = OwnerCommercialWorkRegistry(records, events)
    item = make_item()
    registry.create_or_replay(
        item, idempotency_key="initial-owner", session=object(),
    )
    command = ReassignCommand(
        tenant_id=TENANT, work_item_id=item.work_item_id,
        actor_principal_id="manager-principal",
        recipient_principal_id="principal-2",
        expected_updated_at=item.updated_at,
        reason="Transfer customer follow-up to the assigned worker",
        idempotency_key="reassign-customer-follow-up",
        now=NOW + timedelta(minutes=1), session=object(),
    )
    with pytest.raises(OwnerWorkRegistryNotFound):
        registry.reassign(**{**command, "tenant_id": "OTHER-TENANT"})
    assert events.rows == []
    updated = registry.reassign(**command)
    assert updated.owner_principal_id == "principal-2"
    assert updated.status is OwnerWorkStatus.OPEN
    assert len(events.rows) == 1
    event = events.rows[0]
    assert event["operation"] == "REASSIGN"
    assert event["actor_principal_id"] == "manager-principal"
    assert event["recipient_principal_id"] == "principal-2"
    assert event["reason"] == command["reason"]
    assert event["before"]["owner_principal_id"] == "principal-1"
    assert event["after"]["owner_principal_id"] == "principal-2"
    assert event["before"]["updated_at"] == item.updated_at.isoformat()
    assert registry.get(
        tenant_id=TENANT, work_item_id=item.work_item_id, session=object(),
    ) == updated
    assert registry.reassign(**command) == updated
    assert len(events.rows) == 1
    assert registry.daily_queue_for_owner(
        tenant_id=TENANT, owner_principal_id="principal-1",
        now=NOW + timedelta(minutes=2), session=object(),
    ) == ()
    assert len(registry.daily_queue_for_owner(
        tenant_id=TENANT, owner_principal_id="principal-2",
        now=NOW + timedelta(minutes=2), session=object(),
    )) == 1
    with pytest.raises(OwnerWorkRegistryConflict, match="DIVERGENT_REASSIGN_REPLAY"):
        registry.reassign(**{**command, "reason": "Changed manager instruction"})
    with pytest.raises(OwnerWorkRegistryConflict, match="STALE_REVISION"):
        registry.reassign(**{
            **command, "idempotency_key": "another-manager-command",
        })
    with pytest.raises(OwnerWorkRegistryConflict, match="REASSIGN_ALREADY_OWNED"):
        registry.reassign(**{
            **command, "idempotency_key": "repeat-with-new-key",
            "recipient_principal_id": "principal-2",
            "expected_updated_at": updated.updated_at,
            "now": NOW + timedelta(minutes=2),
        })
    assert len(events.rows) == 1


def test_source_audited_completion_preserves_actor_history_and_exact_replay():
    records, events = Collection(), Collection()
    ensure_indexes(records, events)
    registry = OwnerCommercialWorkRegistry(records, events)
    item = make_item()
    registry.create_or_replay(item, idempotency_key="create-audited-completion",
                              session=object())
    command = CompletionAuditCommand(
        tenant_id=TENANT, work_item_id=item.work_item_id,
        actor_principal_id=item.owner_principal_id,
        completion_note="Verified customer follow-up result",
        now=NOW + timedelta(minutes=1), session=object(),
    )
    with pytest.raises(OwnerWorkRegistryNotFound):
        registry.complete_with_audit(
            **{**command, "actor_principal_id": "other-worker"},
        )
    assert registry.get(tenant_id=TENANT, work_item_id=item.work_item_id,
                        session=object()).status is OwnerWorkStatus.OPEN
    assert events.rows == []
    completed = registry.complete_with_audit(**command)
    assert completed.status is OwnerWorkStatus.COMPLETED
    assert len(events.rows) == 1
    evidence = events.rows[0]
    assert evidence["operation"] == "COMPLETE"
    assert evidence["tenant_id"] == TENANT
    assert evidence["actor_principal_id"] == item.owner_principal_id
    assert evidence["before"]["status"] == "OPEN"
    assert evidence["after"]["status"] == "COMPLETED"
    assert evidence["recorded_at"] == command["now"].isoformat()
    assert registry.complete_with_audit(**command) == completed
    assert len(events.rows) == 1
    with pytest.raises(OwnerWorkRegistryConflict, match="DIVERGENT_COMPLETION_REPLAY"):
        registry.complete_with_audit(**{**command, "completion_note": "Altered result"})
    with pytest.raises(OwnerWorkRegistryConflict, match="DIVERGENT_COMPLETION_REPLAY"):
        registry.complete_with_audit(**{**command, "actor_principal_id": "other-worker"})
    assert len(events.rows) == 1


def test_source_completion_never_succeeds_without_immutable_event_store():
    records = Collection()
    registry = OwnerCommercialWorkRegistry(records)
    item = make_item()
    registry.create_or_replay(item, idempotency_key="create-no-audit",
                              session=object())
    with pytest.raises(OwnerWorkRegistryError, match="OWNER_WORK_AUDIT_STORE_REQUIRED"):
        registry.complete_with_audit(
            tenant_id=TENANT, work_item_id=item.work_item_id,
            actor_principal_id=item.owner_principal_id,
            completion_note="Cannot certify without event custody",
            now=NOW + timedelta(minutes=1), session=object(),
        )
    assert registry.get(tenant_id=TENANT, work_item_id=item.work_item_id,
                        session=object()).status is OwnerWorkStatus.OPEN


def test_terminal_work_item_not_in_daily_queue():
    registry = OwnerCommercialWorkRegistry(Collection())
    item = make_item()
    completed = replace(
        item, status=OwnerWorkStatus.COMPLETED,
        completed_at=NOW, updated_at=NOW,
    )
    # Completed records are excluded from actionable queue even when hydrated
    # from a source snapshot; registry creation remains an immutable insert.
    from tools.eos.crm.domain.owner_commercial_work_item import build_daily_queue
    assert build_daily_queue([completed], tenant_id=TENANT, now=NOW) == ()


def test_completion_is_tenant_scoped_compare_and_set_and_exact_replay():
    registry = OwnerCommercialWorkRegistry(Collection())
    item = make_item()
    registry.create_or_replay(item, idempotency_key="cmd-1", session=object())
    completed = registry.complete(
        tenant_id=TENANT, work_item_id=item.work_item_id,
        completion_note="Confirmed completed", now=NOW, session=object(),
    )
    assert completed.status is OwnerWorkStatus.COMPLETED
    assert registry.complete(
        tenant_id=TENANT, work_item_id=item.work_item_id,
        completion_note="Confirmed completed", now=NOW, session=object(),
    ) == completed
    with pytest.raises(OwnerWorkRegistryConflict):
        registry.complete(
            tenant_id=TENANT, work_item_id=item.work_item_id,
            completion_note="Different evidence", now=NOW, session=object(),
        )
    with pytest.raises(OwnerWorkRegistryNotFound):
        registry.complete(
            tenant_id="OTHER-TENANT", work_item_id=item.work_item_id,
            completion_note="Confirmed completed", now=NOW, session=object(),
        )



def test_audited_edit_commits_exact_source_changes_and_replays_without_duplication():
    records, events = Collection(), Collection()
    ensure_indexes(records, events)
    assert len(events.indexes) == 1
    assert events.indexes[0][0][0][0] == "tenant_id"
    registry = OwnerCommercialWorkRegistry(records, events)
    item = make_item()
    registry.create_or_replay(item, idempotency_key="create-1", session=object())
    arguments = RevisionCommand(
        tenant_id=TENANT, work_item_id=item.work_item_id,
        actor_principal_id="principal-editor", title="Updated client follow-up",
        description="Evidence-backed next action", priority=OwnerWorkPriority.HIGH,
        due_at=NOW + timedelta(days=1), expected_updated_at=NOW,
        idempotency_key="edit-1", now=NOW + timedelta(minutes=1),
        session=object(),
    )
    updated = registry.revise(**arguments)
    assert updated.title == arguments["title"]
    assert updated.updated_at == arguments["now"]
    assert updated.owner_principal_id == item.owner_principal_id
    assert registry.revise(**arguments) == updated
    assert len(events.rows) == 1
    history = cast(tuple[dict[str, Any], ...], registry.revision_history(
        tenant_id=TENANT, work_item_id=item.work_item_id, session=object(),
    ))
    assert len(history) == 1
    assert history[0]["actor_principal_id"] == "principal-editor"
    assert history[0]["before"]["title"] == item.title
    assert history[0]["after"]["title"] == updated.title
    assert "idempotency_key" not in history[0]
    assert "fingerprint" not in history[0]
    with pytest.raises(OwnerWorkRegistryNotFound):
        registry.revision_history(
            tenant_id="FOREIGN-TENANT", work_item_id=item.work_item_id,
            session=object(),
        )
    with pytest.raises(OwnerWorkRegistryConflict, match="DIVERGENT_EDIT_REPLAY"):
        registry.revise(**{**arguments, "title": "Divergent replay"})
    with pytest.raises(OwnerWorkRegistryConflict, match="STALE_REVISION"):
        registry.revise(**{**arguments, "idempotency_key": "edit-2"})
    assert len(events.rows) == 1


def test_audited_edit_rejects_terminal_work_and_missing_audit_store():
    records, events = Collection(), Collection()
    registry = OwnerCommercialWorkRegistry(records, events)
    item = make_item()
    registry.create_or_replay(item, idempotency_key="create-1", session=object())
    registry.complete(
        tenant_id=TENANT, work_item_id=item.work_item_id,
        completion_note="Source complete", now=NOW, session=object(),
    )
    arguments = RevisionCommand(
        tenant_id=TENANT, work_item_id=item.work_item_id,
        actor_principal_id="principal-editor", title="Do not revise",
        description="", priority=OwnerWorkPriority.HIGH, due_at=None,
        expected_updated_at=NOW, idempotency_key="edit-terminal",
        now=NOW + timedelta(minutes=1), session=object(),
    )
    with pytest.raises(OwnerWorkRegistryConflict, match="TERMINAL_STATE"):
        registry.revise(**arguments)
    with pytest.raises(OwnerWorkRegistryError, match="AUDIT_STORE_REQUIRED"):
        OwnerCommercialWorkRegistry(records).revise(**arguments)
    with pytest.raises(OwnerWorkRegistryNotFound):
        registry.revise(**{**arguments, "tenant_id": "FOREIGN-TENANT"})
    assert events.rows == []


def test_completed_record_retains_source_evidence_under_exact_tenant() -> None:
    """Completed work remains readable without becoming active or cross-tenant."""
    registry = OwnerCommercialWorkRegistry(Collection())
    item = make_item()
    registry.create_or_replay(item, idempotency_key="cmd-detail", session=object())
    completed = registry.complete(
        tenant_id=TENANT, work_item_id=item.work_item_id,
        completion_note="Reviewed and verified evidence",
        now=NOW, session=object(),
    )
    persisted = registry.get(
        tenant_id=TENANT, work_item_id=item.work_item_id, session=object(),
    )
    assert persisted == completed
    assert persisted.status is OwnerWorkStatus.COMPLETED
    assert persisted.completion_note == "Reviewed and verified evidence"
    assert persisted.completed_at == NOW
    assert registry.daily_queue(
        tenant_id=TENANT, now=NOW, session=object(),
    ) == ()
    with pytest.raises(OwnerWorkRegistryNotFound):
        registry.get(
            tenant_id="OTHER-TENANT",
            work_item_id=item.work_item_id, session=object(),
        )



def test_cancel_owned_task_is_terminal_audited_and_idempotent():
    """Source cancellation must survive replay and keep immutable before/after."""
    records, events = Collection(), Collection()
    store = OwnerCommercialWorkRegistry(records, events)
    item = make_item()
    session = object()
    store.create_or_replay(item, idempotency_key="create", session=session)
    values = CancelCommand(
        tenant_id=TENANT, work_item_id=item.work_item_id,
        actor_principal_id="principal-1", reason="Scope changed",
        expected_updated_at=item.updated_at, idempotency_key="cancel-1",
        now=NOW + timedelta(minutes=1), session=session,
    )
    cancelled = store.cancel(**values)
    assert cancelled.status is OwnerWorkStatus.CANCELLED
    assert store.cancel(**values) == cancelled
    assert len(events.rows) == 1
    assert events.rows[0]["operation"] == "CANCEL"
    assert events.rows[0]["reason"] == "Scope changed"
    assert events.rows[0]["before"]["status"] == "OPEN"
    assert events.rows[0]["after"]["status"] == "CANCELLED"
    assert store.daily_queue(tenant_id=TENANT, now=NOW, session=session) == ()
    history = store.revision_history(
        tenant_id=TENANT, work_item_id=item.work_item_id, session=session,
    )
    assert len(history) == 1
    assert history[0]["operation"] == "CANCEL"
    assert history[0]["actor_principal_id"] == "principal-1"
    with pytest.raises(OwnerWorkRegistryConflict, match="DIVERGENT_CANCEL_REPLAY"):
        store.cancel(**{**values, "reason": "Different reason"})
    with pytest.raises(OwnerWorkRegistryConflict, match="TERMINAL_STATE"):
        store.cancel(**{**values, "idempotency_key": "cancel-2"})


def test_cancel_denies_nonowner_foreign_and_stale_without_audit():
    """Business authority is not ownership; spoofed actor cannot cancel."""
    records, events = Collection(), Collection()
    store = OwnerCommercialWorkRegistry(records, events)
    item = make_item()
    session = object()
    store.create_or_replay(item, idempotency_key="create", session=session)
    options = CancelCommand(
        tenant_id=TENANT, work_item_id=item.work_item_id,
        actor_principal_id="principal-1", reason="No longer required",
        expected_updated_at=item.updated_at, idempotency_key="cancel-1",
        now=NOW + timedelta(minutes=1), session=session,
    )
    with pytest.raises(OwnerWorkRegistryConflict, match="CANCEL_NOT_OWNER"):
        store.cancel(**{**options, "actor_principal_id": "someone-else"})
    with pytest.raises(OwnerWorkRegistryNotFound):
        store.cancel(**{**options, "tenant_id": "OTHER-TENANT"})
    with pytest.raises(OwnerWorkRegistryConflict, match="STALE_REVISION"):
        store.cancel(**{**options, "expected_updated_at": NOW - timedelta(minutes=1)})
    with pytest.raises(OwnerWorkRegistryError, match="AUDIT_STORE_REQUIRED"):
        OwnerCommercialWorkRegistry(records).cancel(**options)
    assert events.rows == []
    assert store.get(tenant_id=TENANT, work_item_id=item.work_item_id, session=session).status is OwnerWorkStatus.OPEN



def test_owner_draft_progress_transitions_keep_draft_out_of_attention():
    records, events = Collection(), Collection()
    store = OwnerCommercialWorkRegistry(records, events)
    item = make_item()
    session = object()
    store.create_or_replay(item, idempotency_key="create", session=session)
    command = StatusCommand(
        tenant_id=TENANT, work_item_id=item.work_item_id,
        actor_principal_id="principal-1", target_status=OwnerWorkStatus.DRAFT,
        expected_updated_at=item.updated_at, idempotency_key="draft-1",
        now=NOW + timedelta(minutes=1), session=session,
    )
    draft = store.transition_status(**command)
    assert draft.status is OwnerWorkStatus.DRAFT
    assert store.transition_status(**command) == draft
    assert store.daily_queue(tenant_id=TENANT, now=NOW, session=session) == ()
    assert store.drafts_for_owner(tenant_id=TENANT, owner_principal_id="principal-1", session=session) == (draft,)
    assert store.drafts_for_owner(tenant_id=TENANT, owner_principal_id="other", session=session) == ()
    progress = store.transition_status(**{
        **command, "target_status": OwnerWorkStatus.IN_PROGRESS,
        "expected_updated_at": draft.updated_at,
        "now": NOW + timedelta(minutes=2), "idempotency_key": "progress-1",
    })
    assert progress.status is OwnerWorkStatus.IN_PROGRESS
    assert len(store.daily_queue(tenant_id=TENANT, now=NOW, session=session)) == 1
    assert store.drafts_for_owner(tenant_id=TENANT, owner_principal_id="principal-1", session=session) == ()
    history = cast(tuple[dict[str, Any], ...], store.revision_history(
        tenant_id=TENANT, work_item_id=item.work_item_id, session=session,
    ))
    assert [event["operation"] for event in history] == ["STATUS", "STATUS"]
    assert [event["after"]["status"] for event in history] == ["DRAFT", "IN_PROGRESS"]


def test_owner_status_denies_foreign_stale_and_terminal_commands():
    records, events = Collection(), Collection()
    store = OwnerCommercialWorkRegistry(records, events)
    item = make_item()
    session = object()
    store.create_or_replay(item, idempotency_key="create", session=session)
    cmd = StatusCommand(
        tenant_id=TENANT, work_item_id=item.work_item_id,
        actor_principal_id="principal-1", target_status=OwnerWorkStatus.IN_PROGRESS,
        expected_updated_at=item.updated_at, idempotency_key="progress",
        now=NOW + timedelta(minutes=1), session=session,
    )
    with pytest.raises(OwnerWorkRegistryConflict, match="NOT_OWNER"):
        store.transition_status(**{**cmd, "actor_principal_id": "foreign"})
    with pytest.raises(OwnerWorkRegistryNotFound):
        store.transition_status(**{**cmd, "tenant_id": "OTHER-TENANT"})
    with pytest.raises(OwnerWorkRegistryConflict, match="STALE_REVISION"):
        store.transition_status(**{**cmd, "expected_updated_at": NOW - timedelta(minutes=1)})
    with pytest.raises(OwnerWorkItemError, match="STATUS_INVALID"):
        store.transition_status(**{**cmd, "target_status": OwnerWorkStatus.COMPLETED})
    assert not events.rows



def test_direct_saved_draft_creation_never_enters_active_queue_or_completes():
    """A new draft is durable but cannot masquerade as actionable work."""
    records, events = Collection(), Collection()
    store = OwnerCommercialWorkRegistry(records, events)
    draft = OwnerCommercialWorkItem.create(
        tenant_id=TENANT, title="Unpublished commercial work",
        owner_principal_id="principal-1", now=NOW,
        initial_status=OwnerWorkStatus.DRAFT,
    )
    session = object()
    stored = store.create_or_replay(draft, idempotency_key="create-draft", session=session)
    assert stored.status is OwnerWorkStatus.DRAFT
    assert store.daily_queue(tenant_id=TENANT, now=NOW, session=session) == ()
    assert store.drafts_for_owner(
        tenant_id=TENANT, owner_principal_id="principal-1", session=session,
    ) == (draft,)
    with pytest.raises(OwnerWorkRegistryConflict, match="DRAFT_STATE"):
        store.complete(tenant_id=TENANT, work_item_id=draft.work_item_id,
                       completion_note="Not published", now=NOW, session=session)
    assert store.get(
        tenant_id=TENANT, work_item_id=draft.work_item_id, session=session,
    ).status is OwnerWorkStatus.DRAFT


# ARTIFACT: tests/unit/test_owner_commercial_work_registry.py
# VERSION: v1.9.1-PYLANCE-COMMAND-TYPE-SAFETY
# AUTHORITY BOUNDARY: Synthetic registry evidence only; no IAM grants.
# TENANT POSTURE: Exact tenant, no cross-tenant existence disclosure.
# FAIL-CLOSED POSTURE: Foreign records are indistinguishable from absent.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
