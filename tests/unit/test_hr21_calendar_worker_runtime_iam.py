"""HR21 calendar worker runtime IAM and non-destructive polling contracts."""
from types import SimpleNamespace

import pytest

from tools.eos.saas.hr.interview_calendar_event_worker import (
    InterviewCalendarEventWorker, CalendarWorkerError,
)

ROLE = "arn:aws:iam::123456789012:role/WilsyCalendarEventWorker"


class STS:
    def __init__(self, account="123456789012", arn=None, failure=None):
        self.meta = SimpleNamespace(region_name="af-south-1")
        self.account = account
        self.arn = arn or "arn:aws:sts::123456789012:assumed-role/WilsyCalendarEventWorker/session-A"
        self.failure = failure
        self.calls = 0

    def get_caller_identity(self):
        self.calls += 1
        if self.failure:
            raise self.failure
        return {"Account": self.account, "Arn": self.arn}


class NoReadDatabase:
    def __getitem__(self, key):
        raise AssertionError("worker read the queue before IAM admission")


def make_worker(*, sts=None, region="af-south-1", kms_region="af-south-1", database=None):
    kms = SimpleNamespace(meta=SimpleNamespace(region_name=kms_region))
    return InterviewCalendarEventWorker(
        client=object(), database=database or NoReadDatabase(), kms_client=kms,
        sts_client=sts or STS(), kms_key_id="alias/hr21-calendar",
        expected_role_arn=ROLE, region=region, worker_id="calendar-worker-A",
    )


def test_worker_requires_exact_assumed_role_before_database_access():
    wrong = STS(arn="arn:aws:sts::123456789012:assumed-role/OtherRole/session-A")
    worker = make_worker(sts=wrong)
    with pytest.raises(CalendarWorkerError, match="IAM_REGION_DENIED"):
        worker.execute(tenant_id="tenant-A", job_id="CJ-" + "A" * 32)
    assert wrong.calls == 1


def test_worker_rejects_same_role_name_under_wrong_iam_path():
    wrong = STS(arn="arn:aws:sts::123456789012:assumed-role/other/WilsyCalendarEventWorker/session-A")
    with pytest.raises(CalendarWorkerError, match="IAM_REGION_DENIED"):
        make_worker(sts=wrong).execute(
            tenant_id="tenant-A", job_id="CJ-" + "A" * 32,
        )


def test_worker_rejects_wrong_aws_account_before_database_access():
    wrong = STS(account="999999999999",
                arn="arn:aws:sts::999999999999:assumed-role/WilsyCalendarEventWorker/session-A")
    with pytest.raises(CalendarWorkerError, match="IAM_REGION_DENIED"):
        make_worker(sts=wrong).execute(
            tenant_id="tenant-A", job_id="CJ-" + "A" * 32,
        )


def test_worker_rejects_sts_region_drift_before_database_access():
    sts = STS()
    sts.meta.region_name = "us-east-1"
    with pytest.raises(CalendarWorkerError, match="IAM_REGION_DENIED"):
        make_worker(sts=sts).execute(
            tenant_id="tenant-A", job_id="CJ-" + "A" * 32,
        )


def test_worker_rejects_kms_region_drift_before_database_access():
    with pytest.raises(CalendarWorkerError, match="IAM_REGION_DENIED"):
        make_worker(kms_region="us-east-1").execute(
            tenant_id="tenant-A", job_id="CJ-" + "A" * 32,
        )


def test_worker_sts_outage_fails_closed_before_database_access():
    sts = STS(failure=RuntimeError("synthetic STS outage"))
    with pytest.raises(CalendarWorkerError, match="STS_UNAVAILABLE"):
        make_worker(sts=sts).execute(
            tenant_id="tenant-A", job_id="CJ-" + "A" * 32,
        )


def test_worker_rejects_legacy_microsoft_job_before_claim(monkeypatch):
    class Jobs:
        def find_one(self, query, session=None):
            return {"tenant_id":"tenant-A","job_id":"CJ-"+"A"*32,
                    "status":"QUEUED","action":"CREATE","provider":"MICROSOFT"}

    class Database:
        def __getitem__(self, key):
            if key == "wilsy_hr_interview_calendar_events":
                return Jobs()
            raise AssertionError("Microsoft job must be denied before other reads")

    worker = make_worker(sts=STS(), database=Database())
    worker._tx = lambda fn: fn(object())
    with pytest.raises(CalendarWorkerError, match="PROVIDER_NOT_SUPPORTED"):
        worker.execute(tenant_id="tenant-A",job_id="CJ-"+"A"*32)


def test_empty_calendar_queue_is_a_verified_noop_after_worker_iam():
    class Queue:
        def find_one(self, query, projection, sort):
            assert query == {"status": "QUEUED", "action": "CREATE", "provider": "GOOGLE"}
            assert sort == [("created_at", 1)]
            return None

    class Database:
        def __getitem__(self, key):
            assert key == "wilsy_hr_interview_calendar_events"
            return Queue()

    sts = STS()
    result = make_worker(sts=sts, database=Database()).process_next()
    assert result == {"status": "EMPTY", "provider_verified": False}
    assert sts.calls == 1
