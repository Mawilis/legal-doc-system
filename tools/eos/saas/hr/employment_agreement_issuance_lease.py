"""TITLE: WILSY OS HR23 Protected Document Issuance Worker Lease
VERSION: v1.0.1-SOVEREIGN-LEASE-HEADER
AUTHORITY: EOS internal worker lease coordinator; no direct HTTP issuance.
EPITOME: CAS-based lease claim and fencing after uncertain PDF worker execution.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/employment_agreement_issuance_lease.py
COLLABORATION / OWNERSHIP: HR23 issuance intent, durable worker and recovery tests.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.1-SOVEREIGN-LEASE-HEADER adds required institutional source
metadata without changing lease state, predicate, fencing or recovery behavior.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Claim is not PDF issuance, custody or signature.
TENANT BOUNDARY: Exact caller-provided tenant and intent bound to claim.
AUTHORITY BOUNDARY: External worker IAM is mandatory; lease confers no permission.
TRANSACTION / IDEMPOTENCY BOUNDARY: Atomic CAS lease and expiry; recovered attempts
must reconcile provider write history before retry.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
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

# ARTIFACT: tools/eos/saas/hr/employment_agreement_issuance_lease.py
# VERSION: v1.0.1-SOVEREIGN-LEASE-HEADER
# AUTHORITY BOUNDARY: Internal lease only, no document issuance authority.
# TENANT POSTURE: Exact tenant/intent write predicate.
# FAIL-CLOSED POSTURE: Stale workers fenced; provider retry requires reconciliation.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
