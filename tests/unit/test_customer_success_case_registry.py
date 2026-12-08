"""TITLE: WILSY OS Customer Success Case Registry Custody Tests
VERSION: v1.0.1-CUSTOMER-CASE-BSON-UTC-TEST
AUTHORITY: Source persistence unit certification only.
EPITOME: Validate exact session, tenant, original idempotency, case CAS and audit writes.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_customer_success_case_registry.py
COLLABORATION / OWNERSHIP: Customer Success domain, persistence and EOS future source router.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.0.1-CUSTOMER-CASE-BSON-UTC-TEST tests trusted BSON UTC-naive decode to exact UTC domain state while preserving external timestamp validation.
HISTORICAL CHANGELOG: v1.0.0-CUSTOMER-CASE-REGISTRY-TEST covered indexed Mongo CAS, transaction and audit custody.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic identifiers, no customer PII.
TENANT BOUNDARY: Every selector uses exact tenant and principal.
AUTHORITY BOUNDARY: Mock source tests do not establish current IAM.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from pymongo.errors import DuplicateKeyError

from tools.eos.customer_success.domain.customer_case import (
    CustomerCase, CaseAction, CasePriority, CaseStatus, advance_customer_case, SCHEMA,
)
from tools.eos.customer_success.persistence.customer_case_registry import (
    CustomerCaseRegistry, CustomerCaseRegistryError,
    CustomerCaseRegistryConflict, CustomerCaseRegistryNotFound, ensure_case_indexes,
)

NOW = datetime(2026, 12, 4, 8, 0, tzinfo=timezone.utc)


def _source() -> CustomerCase:
    """Valid synthetic source case."""
    return CustomerCase(
        tenant_id="TENANT-A", case_id="CASE-A", customer_ref="CUSTOMER-A",
        owner_principal_id="ACTOR-A", status=CaseStatus.OPEN,
        priority=CasePriority.NORMAL, revision=1, created_at=NOW,
        updated_at=NOW, response_due_at=NOW + timedelta(hours=2),
        resolution_due_at=NOW + timedelta(hours=8),
    )


def _registry() -> tuple[CustomerCaseRegistry, MagicMock, MagicMock]:
    """Minimal Mongo protocol seam; does not impersonate real Mongo durability."""
    cases = MagicMock()
    events = MagicMock()
    return CustomerCaseRegistry(cases, events), cases, events


def _session() -> SimpleNamespace:
    """Authorized caller-owned transaction witness."""
    return SimpleNamespace(in_transaction=True)


def test_initial_creation_inserts_source_and_audit_in_same_session() -> None:
    """One source create and one audit insert share exact transaction."""
    registry, cases, events = _registry()
    cases.find_one.return_value = None
    item = _source()
    result = registry.create(item, idempotency_key="CMD-1", session=_session())
    assert result == item
    case_payload = cases.insert_one.call_args.args[0]
    assert case_payload["tenant_id"] == "TENANT-A"
    assert len(case_payload["create_fingerprint"]) == 128
    receipt = events.insert_one.call_args.args[0]
    assert receipt["revision"] == 1 and receipt["action"] == "CREATED"
    assert cases.insert_one.call_args.kwargs["session"] is events.insert_one.call_args.kwargs["session"]


def test_transaction_required_before_any_database_access() -> None:
    """No opportunistic non-transactional event-only or case-only mutation."""
    registry, cases, events = _registry()
    with pytest.raises(CustomerCaseRegistryError, match="CUSTOMER_CASE_TRANSACTION_REQUIRED"):
        registry.create(_source(), idempotency_key="CMD-1", session=None)
    with pytest.raises(CustomerCaseRegistryError, match="CUSTOMER_CASE_TRANSACTION_REQUIRED"):
        registry.get(tenant_id="TENANT-A", case_id="CASE-A", session=SimpleNamespace(in_transaction=False))
    cases.assert_not_called()
    events.assert_not_called()


def test_foreign_tenant_lookup_does_not_fall_back_to_global_case() -> None:
    """A missing tenant/case is not an authorization hint about other tenants."""
    registry, cases, _ = _registry()
    cases.find_one.return_value = None
    with pytest.raises(CustomerCaseRegistryNotFound, match="CUSTOMER_CASE_NOT_FOUND"):
        registry.get(tenant_id="TENANT-OTHER", case_id="CASE-A", session=_session())
    query = cases.find_one.call_args.args[0]
    assert query == {"tenant_id": "TENANT-OTHER", "case_id": "CASE-A"}


def test_trusted_bson_utc_is_restored_before_domain_validation() -> None:
    """Known Mongo BSON UTC-naive decoder output must not erase valid case truth."""
    registry, cases, _ = _registry()
    item = _source()
    cases.find_one.return_value = {
        **asdict(item), "schema": SCHEMA,
        "status": item.status.value, "priority": item.priority.value,
        "created_at": item.created_at.replace(tzinfo=None),
        "updated_at": item.updated_at.replace(tzinfo=None),
        "response_due_at": item.response_due_at.replace(tzinfo=None),
        "resolution_due_at": item.resolution_due_at.replace(tzinfo=None),
    }
    result = registry.get(
        tenant_id="TENANT-A", case_id="CASE-A", session=_session(),
    )
    assert result.created_at.tzinfo is timezone.utc
    assert result.resolution_due_at.tzinfo is timezone.utc
    assert result == item


def test_source_create_same_key_divergent_content_is_rejected() -> None:
    """A replay may succeed only with the original command fingerprint."""
    registry, cases, events = _registry()
    cases.find_one.return_value = {
        "tenant_id": "TENANT-A", "case_id": "CASE-A",
        "create_fingerprint": "f" * 128,
    }
    with pytest.raises(CustomerCaseRegistryConflict, match="CUSTOMER_CASE_DIVERGENT_REPLAY"):
        registry.create(_source(), idempotency_key="CMD-1", session=_session())
    cases.insert_one.assert_not_called()
    events.insert_one.assert_not_called()


def test_revision_cas_and_immutable_event_share_session() -> None:
    """The audit and persisted state derive from the same domain transition."""
    registry, cases, events = _registry()
    source = _source()
    next_case, event = advance_customer_case(
        source, tenant_id="TENANT-A", expected_revision=1,
        action=CaseAction.START, actor_principal_id="ACTOR-A",
        reason="Synthetic verified transition", occurred_at=NOW + timedelta(minutes=1),
    )
    cases.find_one.return_value = {
        "idempotency_key": "CMD-1", "create_fingerprint": "a" * 128,
    }
    cases.replace_one.return_value = SimpleNamespace(matched_count=1)
    result = registry.commit_transition(
        before=source, after=next_case, event=event, session=_session(),
    )
    assert result.status is CaseStatus.IN_PROGRESS
    selector = cases.replace_one.call_args.args[0]
    assert selector == {
        "tenant_id": "TENANT-A", "case_id": "CASE-A",
        "revision": 1, "status": "OPEN", "owner_principal_id": "ACTOR-A",
    }
    assert events.insert_one.call_args.args[0]["fingerprint_sha3_512"] == event.fingerprint_sha3_512
    assert cases.replace_one.call_args.kwargs["session"] is events.insert_one.call_args.kwargs["session"]


def test_cas_conflict_does_not_write_immutable_event() -> None:
    """Lost race denies success and never inserts a false completion event."""
    registry, cases, events = _registry()
    source = _source()
    updated, event = advance_customer_case(
        source, tenant_id="TENANT-A", expected_revision=1,
        action=CaseAction.START, actor_principal_id="ACTOR-A",
        reason="Synthetic verified transition", occurred_at=NOW + timedelta(minutes=1),
    )
    cases.find_one.return_value = {
        "idempotency_key": "CMD-1", "create_fingerprint": "a" * 128,
    }
    cases.replace_one.return_value = SimpleNamespace(matched_count=0)
    with pytest.raises(CustomerCaseRegistryConflict, match="CUSTOMER_CASE_REVISION_CONFLICT"):
        registry.commit_transition(before=source, after=updated, event=event, session=_session())
    events.insert_one.assert_not_called()


def test_duplicate_event_rejects_transaction_and_requires_abort() -> None:
    """Event uniqueness failure never becomes accepted case-completion evidence."""
    registry, cases, events = _registry()
    source = _source()
    updated, event = advance_customer_case(
        source, tenant_id="TENANT-A", expected_revision=1,
        action=CaseAction.START, actor_principal_id="ACTOR-A",
        reason="Synthetic verified transition", occurred_at=NOW + timedelta(minutes=1),
    )
    cases.find_one.return_value = {
        "idempotency_key": "CMD-1", "create_fingerprint": "a" * 128,
    }
    cases.replace_one.return_value = SimpleNamespace(matched_count=1)
    events.insert_one.side_effect = DuplicateKeyError("synthetic duplicate")
    with pytest.raises(CustomerCaseRegistryConflict, match="CUSTOMER_CASE_EVENT_DUPLICATE"):
        registry.commit_transition(before=source, after=updated, event=event, session=_session())


def test_index_ownership_is_explicit_and_tenant_scoped() -> None:
    """Case and event indexes cover distinct tenant, identity, owner and revisions."""
    cases, events = MagicMock(), MagicMock()
    ensure_case_indexes(cases, events)
    assert cases.create_index.call_count == 3
    assert events.create_index.call_count == 2
    assert cases.create_index.call_args_list[0].kwargs["unique"] is True
    assert events.create_index.call_args_list[0].kwargs["unique"] is True


# ARTIFACT: tests/unit/test_customer_success_case_registry.py
# VERSION: v1.0.1-CUSTOMER-CASE-BSON-UTC-TEST
# AUTHORITY BOUNDARY: Mock custody assertions, real Mongo/authorization separate.
# TENANT POSTURE: Exact tenant selectors and principal-owner index inspected.
# FAIL-CLOSED POSTURE: No mocked persistence failure reports verified success.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
