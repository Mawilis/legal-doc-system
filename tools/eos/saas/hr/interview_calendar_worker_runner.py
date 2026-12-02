"""TITLE: WILSY EOS HR21 privileged calendar outbox dispatch entrypoint.
VERSION: v1.0.0-HR21-BOUNDED-TENANT-DISPATCH
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Consume a bounded batch of exact-tenant queued calendar jobs through
    the existing source-authorized worker, without public routes or blind retries.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_calendar_worker_runner.py
COLLABORATION / OWNERSHIP: EOS Mongo kernel, calendar event outbox,
    interview_calendar_event_worker, and privileged external scheduler.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR21-BOUNDED-TENANT-DISPATCH adds an explicit tenant-bound
    one-shot worker process with bounded polling, least-disclosure counters and
    a nonzero failure result; no implicit task service or provider readiness claim.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Trusted server-only invocation; no token, candidate,
    provider event, connection ID or exception content in process output.
TENANT BOUNDARY: Mandatory tenant ID; no cross-tenant enumeration or fallback.
AUTHORITY BOUNDARY: Worker itself rechecks canonical interviews, panel authority,
    consent and revision; scheduler identity does not bypass those checks.
TRANSACTION BOUNDARY: Worker owns each job transaction and provider I/O separation.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns execution.
"""
from __future__ import annotations

import os
from typing import Any

import boto3

from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.hr.interview_calendar_event_outbox import COLLECTION
from tools.eos.saas.hr.interview_calendar_event_worker import (
    CalendarWorkerError,
    InterviewCalendarEventWorker,
)

_MAX_BATCH = 20


class CalendarDispatchError(RuntimeError):
    """Non-sensitive runner configuration or availability failure code."""


def dispatch_pending(
    *,
    tenant_id: str,
    client: Any,
    database: Any,
    kms_client: Any,
    kms_key_id: str,
    limit: int = 10,
    worker_factory: Any = InterviewCalendarEventWorker,
) -> dict[str, int]:
    """Dispatch at most one bounded tenant batch through the canonical worker.

    A process may be invoked repeatedly by an externally governed scheduler.
    It does not self-assign IAM, retry uncertain writes, reclaim in-flight work,
    or treat an accepted provider event as an invitation or RSVP. All job claims
    and result writes remain inside the existing worker and Mongo transactions.
    """
    if not isinstance(tenant_id, str) or not 1 <= len(tenant_id) <= 240 or (
        tenant_id.strip() != tenant_id
    ):
        raise CalendarDispatchError("CALENDAR_DISPATCH_TENANT_REQUIRED")
    if type(limit) is not int or not 1 <= limit <= _MAX_BATCH:
        raise CalendarDispatchError("CALENDAR_DISPATCH_LIMIT_INVALID")
    if not isinstance(kms_key_id, str) or not kms_key_id.strip():
        raise CalendarDispatchError("CALENDAR_DISPATCH_KMS_KEY_REQUIRED")
    if any(value is None for value in (client, database, kms_client)):
        raise CalendarDispatchError("CALENDAR_DISPATCH_SOURCE_UNAVAILABLE")
    if not callable(worker_factory):
        raise CalendarDispatchError("CALENDAR_DISPATCH_WORKER_INVALID")

    worker = worker_factory(
        client=client,
        database=database,
        kms_client=kms_client,
        kms_key_id=kms_key_id,
    )
    # Only never-attempted jobs. IN_FLIGHT and UNCERTAIN need independent
    # reconciliation to prevent duplicate external calendar writes.
    rows = list(
        database[COLLECTION].find(
            {"tenant_id": tenant_id, "status": "QUEUED"},
            {"_id": 0, "tenant_id": 1, "job_id": 1},
        ).sort([("created_at", 1), ("job_id", 1)]).limit(limit)
    )
    completed = 0
    uncertain = 0
    failed = 0
    for row in rows:
        if row.get("tenant_id") != tenant_id or not isinstance(row.get("job_id"), str):
            failed += 1
            continue
        try:
            result = worker.execute(tenant_id=tenant_id, job_id=row["job_id"])
            if result.get("status") == "PROVIDER_VERIFIED":
                completed += 1
            elif result.get("status") == "UNCERTAIN":
                uncertain += 1
            else:
                failed += 1
        except CalendarWorkerError:
            failed += 1
        except Exception:
            # A malformed source, Mongo outage or provider error is never
            # represented as a completed event or silently retried.
            failed += 1
    return {
        "selected": len(rows),
        "provider_verified": completed,
        "uncertain": uncertain,
        "failed": failed,
    }


def main() -> int:
    """Run one fail-closed batch with runtime identity and environment custody.

    Return success only if the bounded dispatch had no failures or ambiguous
    provider outcomes. The scheduler must own cadence, process isolation and
    operational alerts; this command never deploys or assumes such a scheduler.
    """
    tenant_id = os.environ.get("WILSY_HR21_CALENDAR_WORKER_TENANT_ID", "")
    key_id = os.environ.get("WILSY_HR21_CALENDAR_KMS_KEY_ID", "")
    try:
        limit = int(os.environ.get("WILSY_HR21_CALENDAR_WORKER_BATCH_LIMIT", "10"))
        result = dispatch_pending(
            tenant_id=tenant_id,
            client=get_client(),
            database=get_database(),
            kms_client=boto3.client("kms"),
            kms_key_id=key_id,
            limit=limit,
        )
    except Exception:
        print("HR21 calendar dispatch unavailable; no provider result certified.")
        return 1
    print(
        "HR21 calendar dispatch: selected={selected} provider_verified={provider_verified} "
        "uncertain={uncertain} failed={failed}".format(**result)
    )
    return 0 if result["uncertain"] == result["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())


# ARTIFACT: tools/eos/saas/hr/interview_calendar_worker_runner.py
# VERSION: v1.0.0-HR21-BOUNDED-TENANT-DISPATCH
# AUTHORITY BOUNDARY: Privileged external scheduler and existing EOS worker IAM.
# TENANT POSTURE: Mandatory exact-tenant queue selection and worker revalidation.
# FAIL-CLOSED POSTURE: Ambiguous writes and exceptions are not provider success.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
