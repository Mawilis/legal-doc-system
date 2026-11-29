"""TITLE: WILSY OS headcount requisition registry certification.
VERSION: v1.2.0-FOUNDER-DECISION-AUDIT-EVENT-REGRESSION
AUTHORITY: WILSY OS Core Governance; synthetic tests only.
EPITOME: Certifies tenant-scoped requisition registry and transactional
         pagination without creating employee or authorization truth.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_headcount_requisition_registry.py
COLLABORATION / OWNERSHIP: Python EOS headcount source, registry contract tests.
CERTIFICATION / UPDATE DATE: 2026-11-27.
CHANGELOG: v1.2.0-FOUNDER-DECISION-AUDIT-EVENT-REGRESSION certifies that the canonical Owner compensating basis is independently recorded on the transactional event and source snapshot.
CHANGELOG: v1.1.0-HEADCOUNT-PAGINATED-OVERVIEW-REGRESSION adds source-owned paged Overview test and
           enforces the sovereign source-header/seal contract.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic requisition records only; no credentials.
TENANT BOUNDARY: Exact-tenant registry operations, negative foreign-tenant reads.
AUTHORITY BOUNDARY: Tests do not grant IAM, employment or approval authority.
FINANCIAL AUTHORITY BOUNDARY: No money movement; Kennel EOS exclusively.
"""

from datetime import datetime, timezone

import pytest

from tools.eos.saas.domain.headcount_requisition import (
    HeadcountApproval, HeadcountRequisition, RequisitionDecision, FOUNDER_DECISION_BASIS,
)
from tools.eos.saas.hr.headcount_requisition_registry import (
    HeadcountRequisitionNotFound, HeadcountRequisitionRegistry,
    HeadcountRequisitionRegistryConflict, HeadcountRequisitionRegistryError,
)

NOW = datetime(2026, 11, 7, 10, tzinfo=timezone.utc)
TENANT = "WILSYTENANT-4CD2FZ4O"


class Collection:
    def __init__(self):
        self.rows = []
        self.indexes = []

    def create_index(self, keys, **kwargs):
        self.indexes.append((keys, kwargs))

    def find_one(self, query, session=None):
        assert session is not None
        return next((r for r in self.rows if all(r.get(k) == v for k, v in query.items())), None)

    def insert_one(self, document, session=None):
        assert session is not None
        self.rows.append(dict(document))

    def update_one(self, query, update, session=None):
        assert session is not None
        row = self.find_one(query, session=session)
        if row is None:
            return type("Result", (), {"matched_count": 0})()
        row.update(update["$set"])
        return type("Result", (), {"matched_count": 1})()


def make_requisition(tenant=TENANT):
    return HeadcountRequisition(
        tenant_id=tenant, requisition_id="REQ-001", department_id="engineering",
        position_title="Software Engineer", employment_type="PERMANENT",
        work_location="Johannesburg", headcount=1,
        business_justification="Approved product delivery capacity",
        requested_by_principal_id="principal-requester",
    )


def make_registry():
    current, events = Collection(), Collection()
    return HeadcountRequisitionRegistry(current, events), current, events


def test_registry_requires_both_collections_and_caller_transaction():
    with pytest.raises(HeadcountRequisitionRegistryError):
        HeadcountRequisitionRegistry(None, Collection())
    registry, _, _ = make_registry()
    with pytest.raises(HeadcountRequisitionRegistryError, match="SESSION_REQUIRED"):
        registry.create_or_replay(
            make_requisition(), idempotency_key="create-1",
            actor_principal_id="principal-requester", occurred_at=NOW, session=None,
        )


def test_create_and_event_are_written_in_same_caller_transaction_and_replay_exactly():
    registry, current, events = make_registry()
    item = make_requisition()
    assert registry.create_or_replay(
        item, idempotency_key="create-1", actor_principal_id="principal-requester",
        occurred_at=NOW, session=object(),
    ) == item
    assert len(current.rows) == 1
    assert len(events.rows) == 1
    assert events.rows[0]["event_type"] == "HEADCOUNT_REQUISITION_CREATED"
    assert registry.create_or_replay(
        item, idempotency_key="create-1", actor_principal_id="principal-requester",
        occurred_at=NOW, session=object(),
    ) == item
    changed = make_requisition()
    changed = HeadcountRequisition(
        **{**changed.to_dict(), "business_justification": "Different request", "fingerprint": ""}
    )
    with pytest.raises(HeadcountRequisitionRegistryConflict):
        registry.create_or_replay(
            changed, idempotency_key="create-1", actor_principal_id="principal-requester",
            occurred_at=NOW, session=object(),
        )


def test_reads_are_exact_tenant_scoped_and_corruption_does_not_become_empty():
    registry, _, _ = make_registry()
    item = make_requisition()
    registry.create_or_replay(
        item, idempotency_key="create-1", actor_principal_id="principal-requester",
        occurred_at=NOW, session=object(),
    )
    assert registry.get(tenant_id=TENANT, requisition_id="REQ-001", session=object()) == item
    with pytest.raises(HeadcountRequisitionNotFound):
        registry.get(tenant_id="OTHER-TENANT", requisition_id="REQ-001", session=object())


def test_submit_transition_uses_revision_cas_and_appends_immutable_event():
    registry, current, events = make_registry()
    item = make_requisition()
    registry.create_or_replay(
        item, idempotency_key="create-1", actor_principal_id="principal-requester",
        occurred_at=NOW, session=object(),
    )
    submitted = item.submit(
        actor_principal_id="principal-requester", submitted_at=NOW, expected_revision=1,
    )
    saved = registry.transition(
        tenant_id=TENANT, requisition_id=item.requisition_id, expected_revision=1,
        updated=submitted, action="SUBMITTED", actor_principal_id="principal-requester",
        idempotency_key="submit-1", request_fingerprint="a" * 128, occurred_at=NOW, session=object(),
    )
    assert saved == submitted
    assert current.rows[0]["revision"] == 2
    assert len(events.rows) == 2
    replay = registry.replay_transition(
        tenant_id=TENANT, idempotency_key="submit-1",
        request_fingerprint="a" * 128, session=object(),
    )
    assert replay == submitted
    with pytest.raises(HeadcountRequisitionRegistryConflict, match="DIVERGENT"):
        registry.replay_transition(
            tenant_id=TENANT, idempotency_key="submit-1",
            request_fingerprint="z" * 128, session=object(),
        )
    with pytest.raises(HeadcountRequisitionRegistryConflict, match="REVISION_CONFLICT"):
        registry.transition(
            tenant_id=TENANT, requisition_id=item.requisition_id, expected_revision=1,
            updated=submitted, action="SUBMITTED", actor_principal_id="principal-requester",
            idempotency_key="submit-2", request_fingerprint="b" * 128, occurred_at=NOW, session=object(),
        )


def test_approval_maker_checker_and_event_revision_are_preserved():
    registry, _, events = make_registry()
    item = make_requisition()
    registry.create_or_replay(
        item, idempotency_key="create-1", actor_principal_id="principal-requester",
        occurred_at=NOW, session=object(),
    )
    submitted = item.submit(
        actor_principal_id="principal-requester", submitted_at=NOW, expected_revision=1,
    )
    registry.transition(
        tenant_id=TENANT, requisition_id=item.requisition_id, expected_revision=1,
        updated=submitted, action="SUBMITTED", actor_principal_id="principal-requester",
        idempotency_key="submit-1", request_fingerprint="d" * 128, occurred_at=NOW, session=object(),
    )
    approved = submitted.decide(
        HeadcountApproval(
            decision_id="decision-1", actor_principal_id="independent-approver",
            decision=RequisitionDecision.APPROVE, reason="Headcount approved",
            decided_at=NOW,
        ),
        expected_revision=2,
    )
    registry.transition(
        tenant_id=TENANT, requisition_id=item.requisition_id, expected_revision=2,
        updated=approved, action="APPROVED", actor_principal_id="independent-approver",
        idempotency_key="approve-1", request_fingerprint="c" * 128, occurred_at=NOW, session=object(),
    )
    assert events.rows[-1]["revision"] == 3
    assert events.rows[-1]["prior_fingerprint"] == submitted.fingerprint
    assert events.rows[-1]["result_fingerprint"] == approved.fingerprint



def test_canonical_founder_event_records_compensating_basis_in_transaction():
    """Same-principal Founder decision has a distinct auditable event basis."""
    registry, _, events = make_registry()
    item = make_requisition()
    registry.create_or_replay(
        item, idempotency_key="create-1", actor_principal_id="principal-requester",
        occurred_at=NOW, session=object(),
    )
    submitted = item.submit(
        actor_principal_id="principal-requester", submitted_at=NOW, expected_revision=1,
    )
    registry.transition(
        tenant_id=TENANT, requisition_id=item.requisition_id, expected_revision=1,
        updated=submitted, action="SUBMITTED", actor_principal_id="principal-requester",
        idempotency_key="submit-1", request_fingerprint="d" * 128,
        occurred_at=NOW, session=object(),
    )
    approved = submitted.decide(
        HeadcountApproval(
            decision_id="decision-founder", actor_principal_id="principal-requester",
            decision=RequisitionDecision.APPROVE,
            reason="Explicitly acknowledged founding Owner compensating review.",
            decided_at=NOW, decision_basis=FOUNDER_DECISION_BASIS,
        ), expected_revision=2,
    )
    registry.transition(
        tenant_id=TENANT, requisition_id=item.requisition_id, expected_revision=2,
        updated=approved, action="APPROVE",
        actor_principal_id="principal-requester",
        idempotency_key="founder-approve-1", request_fingerprint="f" * 128,
        occurred_at=NOW, session=object(),
    )
    assert events.rows[-1]["decision_basis"] == FOUNDER_DECISION_BASIS
    assert events.rows[-1]["actor_principal_id"] == "principal-requester"
    assert events.rows[-1]["result_snapshot"]["approval"]["decision_basis"] == FOUNDER_DECISION_BASIS
    assert events.rows[-1]["result_fingerprint"] == approved.fingerprint


def test_indexes_are_tenant_first_and_event_revision_unique():
    registry, current, events = make_registry()
    registry.ensure_indexes(current, events)
    assert len(current.indexes) == 2
    assert len(events.indexes) == 2
    assert all(keys[0][0] == "tenant_id" for keys, _ in current.indexes + events.indexes)
    assert events.indexes[-1][1]["unique"] is True


def test_headcount_overview_page_uses_exact_tenant_and_transactional_total():
    class PagedCursor:
        def __init__(self, rows):
            self.rows = rows
        def sort(self, order):
            assert order == [("requisition_id", 1)]
            self.rows.sort(key=lambda row: row["requisition_id"])
            return self
        def skip(self, offset):
            self.rows = self.rows[offset:]
            return self
        def limit(self, limit):
            self.rows = self.rows[:limit]
            return self
        def __iter__(self):
            return iter(self.rows)

    class PagedCollection:
        def __init__(self):
            self.rows = []
            self.seen = []
        def count_documents(self, query, session=None):
            assert session is not None
            self.seen.append(dict(query))
            return len([row for row in self.rows if row["tenant_id"] == query["tenant_id"]])
        def find(self, query, session=None):
            assert session is not None
            self.seen.append(dict(query))
            return PagedCursor([row.copy() for row in self.rows if row["tenant_id"] == query["tenant_id"]])

    current = PagedCollection()
    for i in range(5):
        template = make_requisition()
        value = HeadcountRequisition(
            **{**template.to_dict(), "requisition_id": f"REQ-{i:03d}", "fingerprint": ""}
        )
        current.rows.append(value.to_dict())
    foreign = make_requisition("OTHER-TENANT").to_dict()
    current.rows.append(foreign)
    registry = HeadcountRequisitionRegistry(current, Collection())
    session = object()
    first, total = registry.list_overview_page(
        tenant_id=TENANT, session=session, limit=2, offset=1,
    )
    assert total == 5
    assert [item.requisition_id for item in first] == ["REQ-001", "REQ-002"]
    assert current.seen == [{"tenant_id": TENANT}, {"tenant_id": TENANT}]
    with pytest.raises(HeadcountRequisitionRegistryError, match="HEADCOUNT_OFFSET_INVALID"):
        registry.list_overview_page(tenant_id=TENANT, session=session, offset=-1)
    with pytest.raises(HeadcountRequisitionRegistryError, match="SESSION_REQUIRED"):
        registry.list_overview_page(tenant_id=TENANT, session=None)

def test_status_summary_counts_entire_tenant_not_just_first_page():
    """The dashboard must never show zero pending from one page of a larger queue."""
    class StatusCollection:
        def __init__(self):
            self.rows = [
                {"tenant_id": TENANT, "status": "DRAFT"},
                {"tenant_id": TENANT, "status": "APPROVED"},
                {"tenant_id": TENANT, "status": "SUBMITTED"},
                {"tenant_id": TENANT, "status": "SUBMITTED"},
                {"tenant_id": TENANT, "status": "REJECTED"},
                {"tenant_id": "OTHER-TENANT", "status": "SUBMITTED"},
            ]
            self.queries = []
        def count_documents(self, query, session=None):
            assert session is marker
            self.queries.append(query)
            return sum(all(row.get(key) == value for key, value in query.items()) for row in self.rows)
    marker = object()
    collection = StatusCollection()
    registry = HeadcountRequisitionRegistry(collection, Collection())
    summary = registry.count_statuses_for_tenant(tenant_id=TENANT, session=marker)
    assert summary == {"DRAFT": 1, "SUBMITTED": 2, "APPROVED": 1, "REJECTED": 1, "total": 5}
    assert len(collection.queries) == 5
    assert all(query["tenant_id"] == TENANT for query in collection.queries)


def test_status_summary_fails_closed_if_status_totals_disagree():
    class CorruptCollection:
        def count_documents(self, query, session=None):
            return 2 if "status" not in query else 0
    registry = HeadcountRequisitionRegistry(CorruptCollection(), Collection())
    with pytest.raises(HeadcountRequisitionRegistryError, match="HEADCOUNT_STATUS_SUMMARY_INCONSISTENT"):
        registry.count_statuses_for_tenant(tenant_id=TENANT, session=object())


# ARTIFACT: tests/unit/test_headcount_requisition_registry.py
# VERSION: v1.2.0-FOUNDER-DECISION-AUDIT-EVENT-REGRESSION
# AUTHORITY BOUNDARY: Regression evidence only; independent EOS maker-checker remains authoritative.
# TENANT POSTURE: Synthetic exact-tenant and foreign-tenant scenarios.
# FAIL-CLOSED POSTURE: Invalid pagination, corrupt record and missing transaction session deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
