"""WILSY HR23 durable document-issuance worker lease coordination.

This is an internal worker-only boundary, not an HTTP route or a PDF receipt.
A claim is not proof of PDF generation, S3 custody, signature or employment.
Every protected source must still be independently reverified before writing
provider bytes. Lease tokens fence stale workers after uncertain execution.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from pymongo import ReturnDocument

WAITING = "WAITING_PROTECTED_SOURCE_BINDINGS"
RUNNING = "ISSUANCE_WORKER_CLAIMED"
MAX_LEASE_SECONDS = 300


class IssuanceLeaseError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class IssuanceLease:
    intent_id: str
    token: str
    expires_at: datetime
    attempt: int


def _now(value=None):
    value = value if value is not None else datetime.now(timezone.utc)
    if not isinstance(value, datetime) or value.tzinfo is None:
        raise IssuanceLeaseError("HR23_ISSUANCE_WORKER_CLOCK_INVALID")
    return value.astimezone(timezone.utc)


def claim_issuance(*, intents, tenant_id, intent_id, worker_id,
                   now=None, lease_seconds=120):
    """Atomically claim a waiting intent or recover an expired lease.

    Only execution principals with separately enforced worker IAM may call
    this internal function. An expired lease is not evidence that a previous
    S3 write never occurred: reconciliation is mandatory before any retry.
    """
    at = _now(now)
    if (not isinstance(worker_id, str) or not 3 <= len(worker_id) <= 128
        or not isinstance(tenant_id, str) or not tenant_id
        or not isinstance(intent_id, str) or not intent_id.startswith("FAI-")
        or type(lease_seconds) is not int
        or not 15 <= lease_seconds <= MAX_LEASE_SECONDS):
        raise IssuanceLeaseError("HR23_ISSUANCE_WORKER_CLAIM_INVALID")
    token = uuid4().hex
    until = at + timedelta(seconds=lease_seconds)
    row = intents.find_one_and_update(
        {"tenant_id": tenant_id, "intent_id": intent_id,
         "$or": [
             {"status": WAITING},
             {"status": RUNNING, "lease_expires_at": {"$lte": at}},
         ]},
        {"$set": {
            "status": RUNNING,
            "lease_token": token,
            "lease_owner": worker_id,
            "lease_expires_at": until,
            "updated_at": at,
        },
         "$inc": {"lease_attempt": 1}},
        return_document=ReturnDocument.AFTER,
    )
    if row is None:
        raise IssuanceLeaseError("HR23_ISSUANCE_WORKER_NOT_CLAIMABLE")
    return IssuanceLease(
        intent_id=intent_id, token=token, expires_at=until,
        attempt=row["lease_attempt"],
    )


def assert_current_lease(*, intents, tenant_id, lease, now=None):
    """Fence a stale worker before and after external provider operations."""
    at = _now(now)
    if not isinstance(lease, IssuanceLease):
        raise IssuanceLeaseError("HR23_ISSUANCE_WORKER_LEASE_INVALID")
    row = intents.find_one({
        "tenant_id": tenant_id,
        "intent_id": lease.intent_id,
        "status": RUNNING,
        "lease_token": lease.token,
        "lease_attempt": lease.attempt,
        "lease_expires_at": {"$gt": at},
    })
    if row is None:
        raise IssuanceLeaseError("HR23_ISSUANCE_WORKER_LEASE_STALE")
    return row


def require_reconciliation_before_write(*, lease, recorded_attempt):
    """A recovered claim must reconcile S3 version history before a new put."""
    if not isinstance(lease, IssuanceLease):
        raise IssuanceLeaseError("HR23_ISSUANCE_WORKER_LEASE_INVALID")
    if type(recorded_attempt) is not int or recorded_attempt != lease.attempt:
        raise IssuanceLeaseError("HR23_ISSUANCE_WORKER_ATTEMPT_INVALID")
    if lease.attempt > 1:
        raise IssuanceLeaseError("HR23_ISSUANCE_PROVIDER_RECONCILIATION_REQUIRED")
    return True


__all__ = [
    "IssuanceLease", "IssuanceLeaseError", "claim_issuance",
    "assert_current_lease", "require_reconciliation_before_write",
]
