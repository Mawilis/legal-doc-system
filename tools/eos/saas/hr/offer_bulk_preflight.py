"""TITLE: WILSY EOS HR18 exact-tenant governed bulk-offer preflight.
VERSION: v1.0.0-IMMUTABLE-BATCH-ADMISSION-SNAPSHOT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Validate a bounded batch of canonical offer references, statuses, revisions and independent reviewer exclusions in a single caller-owned MongoDB transaction; never execute decisions or delivery.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_bulk_preflight.py
COLLABORATION / OWNERSHIP: Canonical HiringLifecycleRegistry, tenant-authorized HR18 commands, independent maker-checker and future per-item durable execution/outcome ledger.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-IMMUTABLE-BATCH-ADMISSION-SNAPSHOT introduces a bounded read-only, revision-bound, tenant-isolated offer bulk preflight with canonical SHA3-512 evidence and fail-closed mixed-state denial.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Exact canonical offer references only; no candidate contact PII, signatures or API credentials. Returns no raw offer documents.
TENANT BOUNDARY: Every offer read is exact tenant; the same ID in another tenant never satisfies a missing local record.
AUTHORITY BOUNDARY: Call only AFTER independent EOS tenant+operation IAM authorization; preflight creates neither capability nor permission and cannot execute bulk actions.
FINANCIAL AUTHORITY BOUNDARY: Employment compensation read does not authorize payroll, banking or financial execution.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha3_512
import json
import re

from tools.eos.saas.domain.hiring_lifecycle import OfferStatus
from tools.eos.saas.hr.hiring_lifecycle_registry import (
    HiringLifecycleRegistry, HiringLifecycleNotFound,
)


class OfferBulkPreflightError(PermissionError):
    """No tenant-enumerating details; nothing is committed or sent on preflight failure."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class OfferBulkExpectedRevision:
    """One exact existing offer identity and source revision, never a client grant."""

    offer_id: str
    expected_revision: int


@dataclass(frozen=True, slots=True)
class AdmittedOfferBatchSnapshot:
    """Read-only immutable preflight evidence, NOT an executable or approved command."""

    tenant_id: str
    requested_action: str
    actor_principal_id: str
    offer_count: int
    ordered_offer_ids: tuple[str, ...]
    expected_revisions: tuple[int, ...]
    source_fingerprints: tuple[str, ...]
    snapshot_sha3_512: str
    checked_at: datetime
    execution_authorized: bool = False


_ALLOWED_ACTIONS = {"SUBMIT", "DECIDE", "QUEUE_DISPATCH"}
_REQUIRED_STATE = {
    "SUBMIT": OfferStatus.DRAFT,
    "DECIDE": OfferStatus.SUBMITTED,
    "QUEUE_DISPATCH": OfferStatus.APPROVED,
}
_SCOPE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}\Z")
_MAX_BATCH = 25


def preflight_offer_batch(
    *, registry: HiringLifecycleRegistry,
    tenant_id: str, actor_principal_id: str,
    requested_action: str,
    expected_offers: tuple[OfferBulkExpectedRevision, ...],
    now: datetime, session: object,
) -> AdmittedOfferBatchSnapshot:
    """Produce a deterministic, exact-tenant batch snapshot without any mutation.

    The invoking EOS controller MUST separately authorize the actor for the
    corresponding operation and tenant before calling this function. This
    preflight DOES NOT imply grant, checker approval, offer send authority,
    provider dispatch, or future execution. A subsequent governed executor
    MUST re-read and revalidate EVERY offer revision in a new transactional
    command and persist each outcome, including retries/partial failures.
    """
    if session is None:
        raise OfferBulkPreflightError("HR18_BULK_TRANSACTION_REQUIRED")
    if not isinstance(registry, HiringLifecycleRegistry):
        raise OfferBulkPreflightError("HR18_BULK_CANONICAL_REGISTRY_REQUIRED")
    if (
        not isinstance(tenant_id, str)
        or _SCOPE.fullmatch(tenant_id) is None
        or not isinstance(actor_principal_id, str)
        or _SCOPE.fullmatch(actor_principal_id) is None
        or requested_action not in _ALLOWED_ACTIONS
    ):
        raise OfferBulkPreflightError("HR18_BULK_AUTHORITY_OR_SCOPE_INVALID")
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise OfferBulkPreflightError("HR18_BULK_CLOCK_INVALID")
    if (
        not isinstance(expected_offers, tuple)
        or not 1 <= len(expected_offers) <= _MAX_BATCH
    ):
        raise OfferBulkPreflightError("HR18_BULK_SIZE_INVALID")
    seen: set[str] = set()
    for item in expected_offers:
        if (
            not isinstance(item, OfferBulkExpectedRevision)
            or not isinstance(item.offer_id, str)
            or _SCOPE.fullmatch(item.offer_id) is None
            or type(item.expected_revision) is not int
            or not 1 <= item.expected_revision <= 2_147_483_647
            or item.offer_id in seen
        ):
            raise OfferBulkPreflightError("HR18_BULK_REFERENCE_INVALID")
        seen.add(item.offer_id)
    # Sorting canonical references means requested order cannot alter the
    # semantic batch fingerprint, while the list remains explicitly bounded.
    ordered = tuple(sorted(expected_offers, key=lambda item: item.offer_id))
    fingerprints: list[str] = []
    revisions: list[int] = []
    instant = now.astimezone(timezone.utc)
    for requested in ordered:
        try:
            offer = registry.get_offer(
                tenant_id=tenant_id, offer_id=requested.offer_id, session=session,
            )
        except HiringLifecycleNotFound as exc:
            raise OfferBulkPreflightError("HR18_BULK_OFFER_NOT_ADMITTED") from exc
        if (
            offer.tenant_id != tenant_id
            or offer.offer_id != requested.offer_id
            or offer.revision != requested.expected_revision
        ):
            raise OfferBulkPreflightError("HR18_BULK_REVISION_OR_SOURCE_STALE")
        if offer.status is not _REQUIRED_STATE[requested_action]:
            raise OfferBulkPreflightError("HR18_BULK_STATE_NOT_ADMITTED")
        if instant >= offer.terms.expires_at:
            raise OfferBulkPreflightError("HR18_BULK_OFFER_EXPIRED")
        if requested_action == "DECIDE" and offer.prepared_by_principal_id == actor_principal_id:
            raise OfferBulkPreflightError("HR18_BULK_MAKER_CHECKER_DENIED")
        if requested_action == "QUEUE_DISPATCH" and (
            offer.decision is None or not offer.decision.approved
        ):
            raise OfferBulkPreflightError("HR18_BULK_APPROVAL_EVIDENCE_REQUIRED")
        if not isinstance(offer.fingerprint, str) or not re.fullmatch(r"[0-9a-f]{128}", offer.fingerprint):
            raise OfferBulkPreflightError("HR18_BULK_SOURCE_FINGERPRINT_INVALID")
        fingerprints.append(offer.fingerprint)
        revisions.append(offer.revision)
    proof = {
        "action": requested_action,
        "actor": actor_principal_id,
        "items": [
            {"offer_id": item.offer_id, "revision": rev, "fingerprint": fingerprint}
            for item, rev, fingerprint in zip(ordered, revisions, fingerprints)
        ],
        "tenant": tenant_id,
        "version": "hr18-bulk-preflight-v1",
    }
    digest = sha3_512(json.dumps(
        proof, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    ).encode("utf-8")).hexdigest()
    return AdmittedOfferBatchSnapshot(
        tenant_id=tenant_id,
        requested_action=requested_action,
        actor_principal_id=actor_principal_id,
        offer_count=len(ordered),
        ordered_offer_ids=tuple(item.offer_id for item in ordered),
        expected_revisions=tuple(revisions),
        source_fingerprints=tuple(fingerprints),
        snapshot_sha3_512=digest,
        checked_at=instant,
    )


# ARTIFACT: tools/eos/saas/hr/offer_bulk_preflight.py
# VERSION: v1.0.0-IMMUTABLE-BATCH-ADMISSION-SNAPSHOT
# AUTHORITY BOUNDARY: Read-only; mandatory prior EOS tenant and per-operation IAM authorization; no batch grant, approval, send or employee action.
# TENANT POSTURE: Every source read exact scoped to tenant, with revision, status and independent checker constraints.
# FAIL-CLOSED POSTURE: Missing/foreign/stale/expired/duplicate/mixed-state data rejects whole preflight with zero writes.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
