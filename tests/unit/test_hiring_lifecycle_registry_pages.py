"""TITLE: WILSY EOS hiring registry tenant-scoped page regressions.
VERSION: v1.1.1-HR20-IMMUTABLE-CANDIDATE-FIXTURE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Proves candidate and offer list reads remain tenant-scoped,
         deterministic, bounded, transaction-bound, and fail closed.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hiring_lifecycle_registry_pages.py
COLLABORATION / OWNERSHIP: Direct regression coverage for hiring_lifecycle_registry.py.
CERTIFICATION / UPDATE DATE: 2026-11-12.
CHANGELOG: v1.1.1-HR20-IMMUTABLE-CANDIDATE-FIXTURE preserves frozen canonical candidate fixture integrity while testing negative stage matches.
HISTORICAL CHANGELOG: v1.1.0-HR20-TENANT-FILTERS-EVENT-READ-CERT certifies exact tenant candidate identity/stage filters and PII-redacted immutable activity reads using caller-owned transactions.
HISTORICAL CHANGELOG: v1.0.1-BOUNDED-TENANT-PAGES-CERT aligns the first certified header, changelog and seal versions; test assertions are unchanged. v1.0.0-BOUNDED-TENANT-PAGES establishes page isolation, order, bounds, corruption, and database-failure tests.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic tenant and aggregate identifiers only; no network or database writes.
TENANT BOUNDARY: Each page must filter by one exact tenant and ignore other-tenant records.
AUTHORITY BOUNDARY: Tests persistence reads only; the HTTP caller remains responsible for authorization.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, execution, or settlement authority.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import Any

import pytest
from pymongo import ASCENDING, DESCENDING
from pymongo.errors import PyMongoError

from tools.eos.saas.domain.hiring_lifecycle import (
    CandidateApplication,
    EmploymentOffer,
    OfferTerms,
)
from tools.eos.saas.hr.hiring_lifecycle_registry import (
    HiringLifecycleRegistry,
    HiringLifecycleRegistryError,
)

NOW = datetime(2026, 11, 12, 10, tzinfo=timezone.utc)


class _Cursor:
    """Small deterministic cursor double for read-only page behavior."""

    def __init__(self, rows: list[dict[str, Any]]) -> None:
        self._rows = rows

    def sort(self, ordering: list[tuple[str, int]]) -> _Cursor:
        for field, direction in reversed(ordering):
            self._rows.sort(
                key=lambda row: row[field],
                reverse=direction == DESCENDING,
            )
        return self

    def skip(self, count: int) -> _Cursor:
        self._rows = self._rows[count:]
        return self

    def limit(self, count: int) -> _Cursor:
        self._rows = self._rows[:count]
        return self

    def __iter__(self):
        return iter(self._rows)


class _Collection:
    """Tenant-filtering collection double with observable session use."""

    def __init__(self, rows: list[dict[str, Any]] | None = None,
                 *, fail_count: bool = False) -> None:
        self.rows = rows or []
        self.fail_count = fail_count
        self.calls: list[tuple[str, dict[str, object], object]] = []

    def count_documents(self, query: dict[str, object], *, session: object) -> int:
        self.calls.append(("count", query, session))
        if self.fail_count:
            raise PyMongoError("test database unavailable")
        return sum(all(row.get(key) == value for key, value in query.items()) for row in self.rows)

    def find(self, query: dict[str, object],
             projection: dict[str, int] | None = None,
             *, session: object) -> _Cursor:
        self.calls.append(("find", query, session))
        matched = [
            dict(row) for row in self.rows
            if all(row.get(key) == value for key, value in query.items())
        ]
        if projection is not None:
            included = {key for key, keep in projection.items() if keep == 1}
            matched = [{key: value for key, value in row.items() if key in included}
                       for row in matched]
        return _Cursor(matched)

    def find_one(self, query: dict[str, object], *, session: object) -> dict[str, Any] | None:
        self.calls.append(("find_one", query, session))
        return next((dict(row) for row in self.rows
                     if all(row.get(key) == value for key, value in query.items())), None)


def _candidate(tenant_id: str, candidate_id: str, created_at: datetime) -> CandidateApplication:
    """Build one synthetic candidate with source-valid canonical fields."""
    return CandidateApplication(
        tenant_id=tenant_id,
        candidate_id=candidate_id,
        requisition_id="REQ-TEST-1",
        candidate_profile_reference=f"candidate-profile://opaque/{candidate_id}",
        source="TEST_FIXTURE",
        created_by_principal_id="principal-test-hr",
        created_at=created_at,
    )


def _offer(tenant_id: str, offer_id: str, created_at: datetime) -> EmploymentOffer:
    """Build one synthetic offer without transmitting personal data."""
    return EmploymentOffer(
        tenant_id=tenant_id,
        offer_id=offer_id,
        requisition_id="REQ-TEST-1",
        candidate_id="CAN-TEST-1",
        terms=OfferTerms(
            position_title="Test Engineer",
            employment_type="PERMANENT",
            work_location="Johannesburg",
            currency="ZAR",
            gross_compensation_minor=100000,
            pay_frequency="MONTHLY",
            start_date=date(2027, 1, 1),
            expires_at=created_at + timedelta(days=21),
        ),
        prepared_by_principal_id="principal-test-hr",
        created_at=created_at,
    )


def _registry(candidates: _Collection | None = None,
              offers: _Collection | None = None) -> HiringLifecycleRegistry:
    """Compose registry against read-only test doubles."""
    return HiringLifecycleRegistry(
        candidates or _Collection(),
        offers or _Collection(),
        _Collection(),
    )


def test_candidate_pages_filter_exact_tenant_and_sort_stably_with_caller_session() -> None:
    """Candidate pages exclude other tenants and share the supplied read session."""
    tenant = "tenant-hiring-page-a"
    session = object()
    older = _candidate(tenant, "CAN-OLDER", NOW - timedelta(hours=1))
    newer = _candidate(tenant, "CAN-NEWER", NOW)
    other = _candidate("tenant-hiring-page-b", "CAN-OTHER", NOW + timedelta(hours=1))
    collection = _Collection([older.to_dict(), newer.to_dict(), other.to_dict()])
    registry = _registry(candidates=collection)

    first, total = registry.list_candidates(
        tenant_id=tenant, limit=1, offset=0, session=session,
    )
    second, second_total = registry.list_candidates(
        tenant_id=tenant, limit=1, offset=1, session=session,
    )

    assert first == [newer]
    assert second == [older]
    assert total == second_total == 2
    assert collection.calls == [
        ("count", {"tenant_id": tenant}, session),
        ("find", {"tenant_id": tenant}, session),
        ("count", {"tenant_id": tenant}, session),
        ("find", {"tenant_id": tenant}, session),
    ]


def test_offer_pages_filter_exact_tenant_and_do_not_expose_other_tenant_terms() -> None:
    """Offer pages return only the requested tenant's source-owned records."""
    tenant = "tenant-offer-page-a"
    session = object()
    current = _offer(tenant, "OFFER-CURRENT", NOW)
    other = _offer("tenant-offer-page-b", "OFFER-OTHER", NOW + timedelta(days=1))
    collection = _Collection([other.to_dict(), current.to_dict()])
    registry = _registry(offers=collection)

    values, total = registry.list_offers(
        tenant_id=tenant, limit=20, offset=0, session=session,
    )

    assert values == [current]
    assert total == 1
    assert collection.calls == [
        ("count", {"tenant_id": tenant}, session),
        ("find", {"tenant_id": tenant}, session),
    ]


@pytest.mark.parametrize(
    ("limit", "offset", "code"),
    [
        (0, 0, "HIRING_PAGE_LIMIT_INVALID"),
        (101, 0, "HIRING_PAGE_LIMIT_INVALID"),
        (True, 0, "HIRING_PAGE_LIMIT_INVALID"),
        (10, -1, "HIRING_PAGE_OFFSET_INVALID"),
        (10, 1_000_001, "HIRING_PAGE_OFFSET_INVALID"),
    ],
)
def test_candidate_pages_reject_invalid_bounds_before_database_access(
    limit: int, offset: int, code: str,
) -> None:
    """Invalid pagination cannot cause unbounded or ambiguous reads."""
    collection = _Collection()
    with pytest.raises(HiringLifecycleRegistryError) as captured:
        _registry(candidates=collection).list_candidates(
            tenant_id="tenant-hiring-page-a",
            limit=limit,
            offset=offset,
            session=object(),
        )
    assert captured.value.code == code
    assert collection.calls == []


def test_candidate_pages_fail_closed_on_corrupt_records_and_database_errors() -> None:
    """Invalid persisted fingerprints and Mongo read failures stay unavailable."""
    tenant = "tenant-hiring-page-a"
    session = object()
    corrupt = _candidate(tenant, "CAN-CORRUPT", NOW).to_dict()
    corrupt["fingerprint"] = "0" * 128
    with pytest.raises(HiringLifecycleRegistryError) as corrupt_error:
        _registry(candidates=_Collection([corrupt])).list_candidates(
            tenant_id=tenant, limit=10, offset=0, session=session,
        )
    assert corrupt_error.value.code == "HIRING_CANDIDATE_DOCUMENT_CORRUPT"

    with pytest.raises(HiringLifecycleRegistryError) as read_error:
        _registry(candidates=_Collection(fail_count=True)).list_candidates(
            tenant_id=tenant, limit=10, offset=0, session=session,
        )
    assert read_error.value.code == "HIRING_LIST_READ_UNAVAILABLE"


def test_candidate_exact_identity_and_stage_filters_are_tenant_bound() -> None:
    """Even matching IDs in another tenant cannot affect exact candidate searches."""
    tenant = "tenant-hiring-page-a"
    session = object()
    applied = _candidate(tenant, "CAN-APPLIED", NOW)
    screened = _candidate(tenant, "CAN-SCREENED", NOW - timedelta(minutes=5))
    other = _candidate("tenant-hiring-page-b", "CAN-APPLIED", NOW)
    collection = _Collection([applied.to_dict(), screened.to_dict(), other.to_dict()])
    registry = _registry(candidates=collection)

    results, total = registry.list_candidates(
        tenant_id=tenant, limit=20, offset=0, session=session,
        candidate_id="CAN-APPLIED", stage="APPLIED", requisition_id="REQ-TEST-1",
    )
    assert results == [applied]
    assert total == 1
    expected = {"tenant_id": tenant, "candidate_id": "CAN-APPLIED",
                "requisition_id": "REQ-TEST-1", "stage": "APPLIED"}
    assert collection.calls == [
        ("count", expected, session), ("find", expected, session),
    ]
    unmatched, unmatched_total = registry.list_candidates(
        tenant_id=tenant, limit=20, offset=0, session=session,
        stage="SCREENING",
    )
    assert unmatched == []
    assert unmatched_total == 0


@pytest.mark.parametrize(("candidate_id", "stage", "code"), [
    ("", None, "HIRING_CANDIDATE_ID_FILTER_INVALID"),
    (" CAN-TEST ", None, "HIRING_CANDIDATE_ID_FILTER_INVALID"),
    (None, "UNKNOWN", "HIRING_CANDIDATE_STAGE_FILTER_INVALID"),
])
def test_candidate_filters_reject_malformed_values_before_read(
    candidate_id: str | None, stage: str | None, code: str,
) -> None:
    """Malformed candidate filters never broaden the tenant query."""
    collection = _Collection()
    with pytest.raises(HiringLifecycleRegistryError) as raised:
        _registry(candidates=collection).list_candidates(
            tenant_id="tenant-hiring-page-a", limit=20, offset=0, session=object(),
            candidate_id=candidate_id, stage=stage,
        )
    assert raised.value.code == code
    assert collection.calls == []


def test_immutable_candidate_activity_redacts_snapshot_and_stays_tenant_scoped() -> None:
    """The activity reader verifies a same-tenant candidate and projects no private data."""
    tenant = "tenant-hiring-page-a"
    session = object()
    selected = _candidate(tenant, "CAN-TRACE", NOW)
    other = _candidate("tenant-hiring-page-b", "CAN-TRACE", NOW)
    candidates = _Collection([selected.to_dict(), other.to_dict()])
    events = _Collection([
        {"tenant_id": tenant, "aggregate_type": "CANDIDATE",
         "aggregate_id": selected.candidate_id, "revision": 1,
         "action": "CANDIDATE_CREATED", "event_id": "E1",
         "occurred_at": NOW, "fingerprint": "a"*128,
         "snapshot": {"contact_email": "must-not-leak@example.test"},
         "idempotency_key": "secret-command"},
        {"tenant_id": "tenant-hiring-page-b", "aggregate_type": "CANDIDATE",
         "aggregate_id": selected.candidate_id, "revision": 2,
         "action": "CANDIDATE_SCREENING", "event_id": "E2",
         "occurred_at": NOW, "fingerprint": "b"*128,
         "snapshot": {"contact_email": "cross-tenant@example.test"}},
    ])
    registry = HiringLifecycleRegistry(candidates, _Collection(), events)
    rows, total = registry.list_candidate_activity(
        tenant_id=tenant, candidate_id="CAN-TRACE", limit=20,
        offset=0, session=session,
    )
    assert total == 1
    assert len(rows) == 1
    assert rows[0]["event_id"] == "E1"
    assert "snapshot" not in rows[0]
    assert "idempotency_key" not in rows[0]
    assert all("email" not in key for key in rows[0])
    assert candidates.calls == [("find_one", {"tenant_id": tenant,
                                              "candidate_id": "CAN-TRACE"}, session)]
    assert events.calls == [
        ("count", {"tenant_id": tenant, "aggregate_type": "CANDIDATE",
                   "aggregate_id": "CAN-TRACE"}, session),
        ("find", {"tenant_id": tenant, "aggregate_type": "CANDIDATE",
                  "aggregate_id": "CAN-TRACE"}, session),
    ]


def test_immutable_activity_rejects_cross_tenant_candidate_before_event_read() -> None:
    """An absent candidate cannot reveal whether another tenant has activity."""
    session = object()
    candidates = _Collection([_candidate("tenant-b", "CAN-HIDDEN", NOW).to_dict()])
    events = _Collection()
    registry = HiringLifecycleRegistry(candidates, _Collection(), events)
    with pytest.raises(Exception):
        registry.list_candidate_activity(
            tenant_id="tenant-a", candidate_id="CAN-HIDDEN",
            limit=10, offset=0, session=session,
        )
    assert events.calls == []


# ARTIFACT: tests/unit/test_hiring_lifecycle_registry_pages.py
# VERSION: v1.1.1-HR20-IMMUTABLE-CANDIDATE-FIXTURE
# AUTHORITY BOUNDARY: Registry page behavior only; HTTP authorization is outside this test.
# TENANT POSTURE: Synthetic exact-tenant scope and records only.
# FAIL-CLOSED POSTURE: Invalid bounds, corrupt records, and database errors reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
