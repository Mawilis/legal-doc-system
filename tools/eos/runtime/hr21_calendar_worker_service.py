"""Supervised HR21 calendar sidecar worker on the canonical EOS runtime.

The sidecar is opt-in and inert until the canonical EOS task role assumes the
separate, narrowly scoped calendar worker role. The worker role has only
schema-bound KMS decrypt access; it cannot write S3, read SSM, or encrypt keys.
"""
from __future__ import annotations

import asyncio
import logging
import os
import re
from datetime import datetime, timedelta, timezone
from typing import Any

import boto3

from tools.eos.saas.hr.interview_calendar_event_worker import (
    InterviewCalendarEventWorker,
    CalendarWorkerError,
)

logger = logging.getLogger("WilsyOS.Runtime.HR21CalendarWorker")
_ROLE_ARN = re.compile(r"^arn:aws:iam::[0-9]{12}:role/WilsyCalendarEventWorker$")
_SESSION_NAME = re.compile(r"[^A-Za-z0-9_+=,.@-]")


def _enabled() -> bool:
    return os.environ.get("WILSY_HR21_CALENDAR_WORKER_ENABLED", "").strip().lower() in {"1", "true", "yes", "on"}


def _assume_worker_role(*, role_arn: str, region: str, worker_id: str):
    """Assume the dedicated role using only the canonical EOS task identity."""
    if not _ROLE_ARN.fullmatch(role_arn):
        raise RuntimeError("CALENDAR_WORKER_ROLE_ARN_INVALID")
    base_sts = boto3.client("sts", region_name=region)
    session_name = _SESSION_NAME.sub("-", worker_id)[:64]
    if len(session_name) < 2:
        session_name = "hr21-calendar"
    response = base_sts.assume_role(
        RoleArn=role_arn,
        RoleSessionName=session_name,
        DurationSeconds=900,
    )
    credentials = response.get("Credentials")
    if not isinstance(credentials, dict):
        raise RuntimeError("CALENDAR_WORKER_ASSUME_ROLE_INVALID")
    required = ("AccessKeyId", "SecretAccessKey", "SessionToken", "Expiration")
    if any(not credentials.get(key) for key in required):
        raise RuntimeError("CALENDAR_WORKER_ASSUME_ROLE_INVALID")
    session = boto3.Session(
        aws_access_key_id=credentials["AccessKeyId"],
        aws_secret_access_key=credentials["SecretAccessKey"],
        aws_session_token=credentials["SessionToken"],
    )
    return (
        session.client("kms", region_name=region),
        session.client("sts", region_name=region),
        credentials["Expiration"],
    )


async def _wait_or_stop(stop_event: asyncio.Event, seconds: float) -> None:
    try:
        await asyncio.wait_for(stop_event.wait(), timeout=seconds)
    except asyncio.TimeoutError:
        pass


async def run_interview_calendar_worker_service(
    *,
    database: Any,
    mongo_client: Any,
    worker_id: str,
    stop_event: asyncio.Event,
    idle_poll_seconds: float = 1.0,
) -> None:
    """Run one source-fenced calendar worker under refreshable assumed credentials."""
    if not _enabled():
        return
    if (
        not isinstance(idle_poll_seconds, (int, float))
        or isinstance(idle_poll_seconds, bool)
        or idle_poll_seconds <= 0
        or idle_poll_seconds > 60
    ):
        raise RuntimeError("CALENDAR_WORKER_POLL_INTERVAL_INVALID")
    if (
        database is None
        or mongo_client is None
        or getattr(database, "client", None) is not mongo_client
    ):
        raise RuntimeError("CALENDAR_WORKER_DATABASE_SOURCE_INVALID")
    role_arn = os.environ.get("WILSY_HR21_CALENDAR_WORKER_ROLE_ARN", "")
    key_id = os.environ.get("WILSY_HR21_CALENDAR_KMS_KEY_ID", "")
    region = os.environ.get("AWS_REGION") or os.environ.get("AWS_DEFAULT_REGION", "")
    if not role_arn or not key_id or not region or not worker_id:
        raise RuntimeError("CALENDAR_WORKER_RUNTIME_CONFIGURATION_REQUIRED")
    if not _ROLE_ARN.fullmatch(role_arn):
        raise RuntimeError("CALENDAR_WORKER_ROLE_ARN_INVALID")

    worker = None
    refresh_at = None
    while not stop_event.is_set():
        now = datetime.now(timezone.utc)
        if worker is None or refresh_at is None or now >= refresh_at:
            try:
                kms, sts, expiration = _assume_worker_role(
                    role_arn=role_arn, region=region, worker_id=worker_id,
                )
                worker = InterviewCalendarEventWorker(
                    client=mongo_client,
                    database=database,
                    kms_client=kms,
                    sts_client=sts,
                    kms_key_id=key_id,
                    expected_role_arn=role_arn,
                    region=region,
                    worker_id=worker_id,
                )
                if not isinstance(expiration, datetime):
                    raise RuntimeError("CALENDAR_WORKER_ASSUME_ROLE_INVALID")
                if expiration.tzinfo is None:
                    expiration = expiration.replace(tzinfo=timezone.utc)
                refresh_at = expiration.astimezone(timezone.utc) - timedelta(minutes=2)
            except Exception:
                # No role credentials, token data, or AWS exception text in logs.
                worker = None
                refresh_at = None
                logger.warning("HR21 calendar worker role assumption unavailable")
                await _wait_or_stop(stop_event, idle_poll_seconds)
                continue
        try:
            result = await asyncio.to_thread(worker.process_next)
            if result.get("status") == "EMPTY":
                await _wait_or_stop(stop_event, idle_poll_seconds)
        except CalendarWorkerError as error:
            logger.warning("HR21 calendar worker failed closed: %s", error.code)
            await _wait_or_stop(stop_event, idle_poll_seconds)
        except Exception:
            logger.warning("HR21 calendar worker source unavailable")
            await _wait_or_stop(stop_event, idle_poll_seconds)


__all__ = ["run_interview_calendar_worker_service", "_assume_worker_role"]
