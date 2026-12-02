"""TITLE: WILSY HR21 privileged calendar dispatch unit certification.
VERSION: v1.0.0-HR21-BOUNDED-DISPATCH-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Prove exact-tenant bounded dispatch, no uncertain replay and no
    cross-tenant provider execution using non-network synthetic sources.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_calendar_worker_runner.py
COLLABORATION / OWNERSHIP: interview_calendar_worker_runner; EOS worker and
    outbox remain independently certified by existing Mongo integration tests.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR21-BOUNDED-DISPATCH-CERT adds bounded tenant,
    uncertain, negative configuration and source isolation regressions.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No credentials, network, candidate data or tokens.
TENANT BOUNDARY: Exact tenant queue selection; no other tenant dispatched.
AUTHORITY BOUNDARY: Synthetic worker checks dispatch, not live IAM grants.
FINANCIAL AUTHORITY BOUNDARY: No monetary authority.
"""
from __future__ import annotations

import pytest

from tools.eos.saas.hr.interview_calendar_worker_runner import (
    CalendarDispatchError, dispatch_pending,
)


class FakeCursor:
    """Bounded in-memory cursor implementing the actual runner chain."""
    def __init__(self, rows):
        self.rows = rows

    def sort(self, ordering):
        assert ordering == [("created_at", 1), ("job_id", 1)]
        return self

    def limit(self, size):
        assert 1 <= size <= 20
        return self.rows[:size]


class FakeJobs:
    """Record tenant/status predicates without granting implicit scope."""
    def __init__(self, rows):
        self.rows = rows
        self.query = None

    def find(self, query, projection):
        self.query = query
        assert projection == {"_id": 0, "tenant_id": 1, "job_id": 1}
        return FakeCursor([
            row for row in self.rows
            if row["tenant_id"] == query["tenant_id"]
            and row["status"] == query["status"]
        ])


class FakeDatabase:
    """Expose only the calendar queue collection."""
    def __init__(self, rows):
        self.jobs = FakeJobs(rows)

    def __getitem__(self, name):
        assert name == "wilsy_hr_interview_calendar_events"
        return self.jobs


def test_exact_tenant_batch_and_uncertain_state_never_claimed_success():
    """Only QUEUED jobs from the selected tenant are ever sent to worker."""
    rows = [
        {"tenant_id": "tenant-A", "status": "QUEUED", "job_id": "job-1"},
        {"tenant_id": "tenant-B", "status": "QUEUED", "job_id": "job-other"},
        {"tenant_id": "tenant-A", "status": "UNCERTAIN", "job_id": "job-old"},
        {"tenant_id": "tenant-A", "status": "QUEUED", "job_id": "job-2"},
    ]
    db = FakeDatabase(rows)
    calls = []

    class Worker:
        def __init__(self, **kwargs):
            assert kwargs["database"] is db

        def execute(self, **kwargs):
            calls.append(kwargs)
            return {"status": "PROVIDER_VERIFIED" if kwargs["job_id"] == "job-1"
                    else "UNCERTAIN"}

    result = dispatch_pending(
        tenant_id="tenant-A", client=object(), database=db,
        kms_client=object(), kms_key_id="alias/hr21",
        worker_factory=Worker,
    )
    assert result == {
        "selected": 2, "provider_verified": 1, "uncertain": 1, "failed": 0,
    }
    assert calls == [
        {"tenant_id": "tenant-A", "job_id": "job-1"},
        {"tenant_id": "tenant-A", "job_id": "job-2"},
    ]
    assert db.jobs.query == {"tenant_id": "tenant-A", "status": "QUEUED"}


@pytest.mark.parametrize("tenant,limit,key", [
    ("", 10, "alias/hr21"),
    ("tenant-A", 0, "alias/hr21"),
    ("tenant-A", 21, "alias/hr21"),
    ("tenant-A", True, "alias/hr21"),
    ("tenant-A", 10, ""),
])
def test_missing_or_invalid_dispatch_authority_fails_closed(tenant, limit, key):
    """No malformed tenant, batch or key is allowed to select queue work."""
    with pytest.raises(CalendarDispatchError):
        dispatch_pending(
            tenant_id=tenant, client=object(),
            database=FakeDatabase([]), kms_client=object(),
            kms_key_id=key, limit=limit,
        )


def test_bounded_batch_and_unavailable_worker_are_never_verified():
    """A failed worker invocation is counted without second dispatch."""
    db = FakeDatabase([
        {"tenant_id": "tenant-A", "status": "QUEUED", "job_id": "job-1"},
        {"tenant_id": "tenant-A", "status": "QUEUED", "job_id": "job-2"},
    ])
    calls = []

    class Worker:
        def __init__(self, **kwargs):
            pass

        def execute(self, **kwargs):
            calls.append(kwargs["job_id"])
            raise RuntimeError("Synthetic provider unavailable")

    result = dispatch_pending(
        tenant_id="tenant-A", client=object(), database=db,
        kms_client=object(), kms_key_id="alias/hr21", limit=1,
        worker_factory=Worker,
    )
    assert result == {
        "selected": 1, "provider_verified": 0, "uncertain": 0, "failed": 1,
    }
    assert calls == ["job-1"]


# ARTIFACT: tests/unit/test_hr21_calendar_worker_runner.py
# VERSION: v1.0.0-HR21-BOUNDED-DISPATCH-CERT
# AUTHORITY BOUNDARY: Synthetic dispatch only; original worker owns real IAM.
# TENANT POSTURE: Exact-tenant QUEUED rows only.
# FAIL-CLOSED POSTURE: Exceptions and UNCERTAIN are not verified events.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
