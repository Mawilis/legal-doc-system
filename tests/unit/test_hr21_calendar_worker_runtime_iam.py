"""TITLE: WILSY HR21 dedicated calendar worker runtime IAM certification.
VERSION: v1.1.0-DEDICATED-ROLE-ASSUMPTION-REFRESH
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify exact assumed worker role, account, path, region, and fail-closed queue admission.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_calendar_worker_runtime_iam.py
COLLABORATION / OWNERSHIP: HR21 worker service, calendar token registry, IAM and isolated Engineering suite.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: v1.1.0-DEDICATED-ROLE-ASSUMPTION-REFRESH certifies exact worker-role assumption, regional clients and role-ARN rejection.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic STS identity and credentials only; no live provider token or production access.
TENANT BOUNDARY: Worker source checks remain exact-tenant and source-first.
AUTHORITY BOUNDARY: Unit evidence only; no production runtime or provider authorization.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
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


@pytest.mark.parametrize("value", ["1", "true", "yes", "on", "TRUE"])
def test_calendar_worker_explicit_opt_in_accepts_canonical_truthy_values(monkeypatch, value):
    from tools.eos.runtime.hr21_calendar_worker_service import _enabled
    monkeypatch.setenv("WILSY_HR21_CALENDAR_WORKER_ENABLED", value)
    assert _enabled() is True


@pytest.mark.parametrize("value", ["", "false", "0", "no", "off"])
def test_calendar_worker_remains_inert_without_explicit_opt_in(monkeypatch, value):
    from tools.eos.runtime.hr21_calendar_worker_service import _enabled
    monkeypatch.setenv("WILSY_HR21_CALENDAR_WORKER_ENABLED", value)
    assert _enabled() is False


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


def test_runtime_assumes_only_dedicated_calendar_role_and_builds_regional_clients(monkeypatch):
    from datetime import datetime, timedelta, timezone
    from tools.eos.runtime import hr21_calendar_worker_service as service

    expiration = datetime.now(timezone.utc) + timedelta(minutes=15)
    calls = []

    class FakeSession:
        def __init__(self, **kwargs):
            calls.append(("session", kwargs))

        def client(self, name, region_name):
            calls.append(("client", name, region_name))
            return (name, region_name)

    class FakeSTS:
        def assume_role(self, **kwargs):
            calls.append(("assume", kwargs))
            return {"Credentials": {
                "AccessKeyId": "synthetic-access",
                "SecretAccessKey": "synthetic-secret",
                "SessionToken": "synthetic-session",
                "Expiration": expiration,
            }}

    monkeypatch.setattr(service.boto3, "client", lambda name, region_name: FakeSTS())
    monkeypatch.setattr(service.boto3, "Session", FakeSession)
    kms, sts, expiry = service._assume_worker_role(
        role_arn=ROLE,
        region="af-south-1",
        worker_id="eos-worker:hr21-calendar",
    )
    assert kms == ("kms", "af-south-1")
    assert sts == ("sts", "af-south-1")
    assert expiry == expiration
    assume = next(item[1] for item in calls if item[0] == "assume")
    assert assume["RoleArn"] == ROLE
    assert assume["DurationSeconds"] == 900
    assert assume["RoleSessionName"] == "eos-worker-hr21-calendar"


def test_runtime_rejects_noncanonical_worker_role_before_sts(monkeypatch):
    from tools.eos.runtime import hr21_calendar_worker_service as service

    calls = []
    monkeypatch.setattr(
        service.boto3, "client",
        lambda *args, **kwargs: calls.append((args, kwargs)),
    )
    with pytest.raises(RuntimeError, match="ROLE_ARN_INVALID"):
        service._assume_worker_role(
            role_arn="arn:aws:iam::123456789012:role/OtherRole",
            region="af-south-1",
            worker_id="calendar-worker-A",
        )
    assert calls == []

# ARTIFACT: tests/unit/test_hr21_calendar_worker_runtime_iam.py
# VERSION: v1.1.0-DEDICATED-ROLE-ASSUMPTION-REFRESH
# AUTHORITY BOUNDARY: Unit evidence only; no production runtime or provider authorization.
# TENANT POSTURE: Worker source checks remain exact-tenant and source-first.
# FAIL-CLOSED POSTURE: Exact worker role, account, path and region required before queue access.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
