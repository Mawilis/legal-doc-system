"""Supervised HR21 calendar sidecar worker on the canonical EOS runtime.

The sidecar is opt-in and inert until a dedicated assumed role, region and
KMS key are configured. It polls only the indexed calendar event outbox,
revalidates current interview/panel/connection sources, and never sends
candidate invitations or mutates the canonical interview booking.
"""
from __future__ import annotations

import asyncio
import logging
import os
from typing import Any

import boto3

from tools.eos.saas.hr.interview_calendar_event_worker import (
    InterviewCalendarEventWorker,
    CalendarWorkerError,
)

logger = logging.getLogger("WilsyOS.Runtime.HR21CalendarWorker")


def _enabled() -> bool:
    return os.environ.get("WILSY_HR21_CALENDAR_WORKER_ENABLED", "").strip().lower() == "true"


async def run_interview_calendar_worker_service(
    *, database: Any, mongo_client: Any, worker_id: str,
    stop_event: asyncio.Event, idle_poll_seconds: float = 1.0,
) -> None:
    """Run the non-destructive calendar sidecar only under explicit deployment config."""
    if not _enabled():
        return
    if (not isinstance(idle_poll_seconds,(int,float)) or isinstance(idle_poll_seconds,bool)
        or idle_poll_seconds <= 0 or idle_poll_seconds > 60):
        raise RuntimeError("CALENDAR_WORKER_POLL_INTERVAL_INVALID")
    if database is None or mongo_client is None or getattr(database, "client", None) is not mongo_client:
        raise RuntimeError("CALENDAR_WORKER_DATABASE_SOURCE_INVALID")
    role_arn = os.environ.get("WILSY_HR21_CALENDAR_WORKER_ROLE_ARN", "")
    key_id = os.environ.get("WILSY_HR21_CALENDAR_KMS_KEY_ID", "")
    region = os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION", "")
    if not role_arn or not key_id or not region or not worker_id:
        raise RuntimeError("CALENDAR_WORKER_RUNTIME_CONFIGURATION_REQUIRED")
    try:
        kms = boto3.client("kms", region_name=region)
        sts = boto3.client("sts", region_name=region)
    except Exception as error:
        raise RuntimeError("CALENDAR_WORKER_AWS_CLIENT_UNAVAILABLE") from error
    worker = InterviewCalendarEventWorker(
        client=mongo_client, database=database, kms_client=kms, sts_client=sts,
        kms_key_id=key_id, expected_role_arn=role_arn, region=region,
        worker_id=worker_id,
    )
    while not stop_event.is_set():
        try:
            result = await asyncio.to_thread(worker.process_next)
            if result.get("status") == "EMPTY":
                await asyncio.wait_for(stop_event.wait(), timeout=idle_poll_seconds)
        except asyncio.TimeoutError:
            continue
        except CalendarWorkerError as error:
            # Stable error codes only; never log provider bodies or credentials.
            logger.warning("HR21 calendar worker failed closed: %s", error.code)
            try:
                await asyncio.wait_for(stop_event.wait(), timeout=idle_poll_seconds)
            except asyncio.TimeoutError:
                pass
        except Exception:
            # Keep the supervisor alive on database/network outages without
            # leaking exception payloads, tokens or provider response bodies.
            logger.warning("HR21 calendar worker source unavailable")
            try:
                await asyncio.wait_for(stop_event.wait(), timeout=idle_poll_seconds)
            except asyncio.TimeoutError:
                pass


__all__ = ["run_interview_calendar_worker_service"]
