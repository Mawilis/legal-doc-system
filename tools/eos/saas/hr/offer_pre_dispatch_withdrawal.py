"""TITLE: WILSY HR18 pre-dispatch approved offer withdrawal command.
VERSION: v1.0.1-HR18-BSON-UTC-REPLAY
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Atomically withdraw only an independently approved, undispatched offer, with exact revision and durable reason/actor evidence, never revoke after provider handoff.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_pre_dispatch_withdrawal.py
COLLABORATION / OWNERSHIP: Authenticated EOS offer exception API, HiringLifecycleRegistry, OfferDeliveryOutbox, OfferPortalInvitationRegistry, immutable offer event chain and withdrawal reason audit.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.1-HR18-BSON-UTC-REPLAY normalizes Mongo UTC BSON replay timestamps and denies malformed audit clocks; forbids a suspicious pre-sent source before withdrawal.\nHISTORICAL CHANGELOG: v1.0.0-APPROVED-OFFER-WITHDRAWAL-GOVERNANCE implements reason-bound pre-dispatch withdrawal.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC2 CC7.2.
SECURITY / PRIVACY POSTURE: No candidate contact or PII; approved reason stored only inside protected tenant-scoped audit collection, never provider output.
TENANT BOUNDARY: Every canonical offer, invitation, outbox and audit record remains exact-tenant scoped; absence in another tenant is not disclosed.
AUTHORITY BOUNDARY: Invoker MUST independently authorize a dedicated withdraw operation before this command. No Owner/HR Director fallback; no send, acceptance, employment, IAM or financial authority.
FINANCIAL AUTHORITY BOUNDARY: Compensation terms remain untouched. No payroll/payment action.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timezone
from hashlib import sha3_512
import hmac
import json
import re
from typing import Any

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

from tools.eos.saas.domain.hiring_lifecycle import EmploymentOffer, OfferStatus
from tools.eos.saas.hr.hiring_lifecycle_registry import HiringLifecycleRegistry
from tools.eos.saas.hr.offer_delivery_outbox import OfferDeliveryOutbox
from tools.eos.saas.hr.offer_candidate_portal_invitation import OfferPortalInvitationRegistry


class OfferWithdrawalError(PermissionError):
    """Structured denial for a missing, stale or already-dispatched offer."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class OfferWithdrawalReceipt:
    """Persisted EOS withdrawal evidence; does not prove externally revoked delivery."""

    tenant_id: str
    offer_id: str
    actor_principal_id: str
    source_revision: int
    withdrawn_revision: int
    command_sha3_512: str
    occurred_at: datetime
    delivery_cancelled: bool = False
    candidate_accepted: bool = False
    employee_admitted: bool = False


_AUDIT_COLLECTION = "hr18_offer_withdrawal_audit"
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}\Z")


def ensure_offer_withdrawal_indexes(audits: Any) -> None:
    """Index immutable exact-tenant withdrawal decision and durable command key.

    Provision before entering MongoDB transactions. This never grants authority
    and does not modify any offer or delivery state.
    """
    audits.create_index(
        [("tenant_id", ASCENDING), ("offer_id", ASCENDING)],
        unique=True, name="hr18_withdrawal_once_per_offer",
    )
    audits.create_index(
        [("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)],
        unique=True, name="hr18_withdrawal_exact_command",
    )


def withdraw_approved_undispatched_offer(
    *, registry: HiringLifecycleRegistry,
    delivery_outbox: OfferDeliveryOutbox,
    invitations: OfferPortalInvitationRegistry,
    audit_collection: Any,
    tenant_id: str, offer_id: str, actor_principal_id: str,
    expected_revision: int, reason: str, idempotency_key: str,
    now: datetime, session: Any,
) -> tuple[EmploymentOffer, OfferWithdrawalReceipt]:
    """Apply one authorized approved-offer withdrawal within the caller's transaction.

    Caller MUST already possess a separately admitted exact-tenant withdraw
    capability. This command only admits an APPROVED offer with independent
    approval evidence; it rejects *any* dispatch record or invitation for any
    revision. Once a send intent exists, no withdrawal is allowed here:
    post-dispatch rescission requires a separately governed delivery/portal
    reconciliation protocol. Source revision, reason, actor and idempotency key
    are hashed into the canonical event fingerprint and separately persisted
    in the tenant-protected audit collection. Whole-transaction rollback is
    required on any error, including audit custody failure.
    """
    if session is None:
        raise OfferWithdrawalError("HR18_WITHDRAW_TRANSACTION_REQUIRED")
    if not isinstance(registry, HiringLifecycleRegistry) or not isinstance(delivery_outbox, OfferDeliveryOutbox) or not isinstance(invitations, OfferPortalInvitationRegistry) or audit_collection is None:
        raise OfferWithdrawalError("HR18_WITHDRAW_CANONICAL_SERVICES_REQUIRED")
    if not all(isinstance(x, str) and _ID.fullmatch(x) for x in (tenant_id, offer_id, actor_principal_id, idempotency_key)):
        raise OfferWithdrawalError("HR18_WITHDRAW_SCOPE_INVALID")
    if type(expected_revision) is not int or expected_revision < 1:
        raise OfferWithdrawalError("HR18_WITHDRAW_REVISION_INVALID")
    if not isinstance(reason, str) or reason != reason.strip() or not 8 <= len(reason) <= 2000 or not any(char.isalnum() for char in reason):
        raise OfferWithdrawalError("HR18_WITHDRAW_REASON_REQUIRED")
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise OfferWithdrawalError("HR18_WITHDRAW_CLOCK_INVALID")
    occurred_at = now.astimezone(timezone.utc)
    canonical = {
        "actor_principal_id": actor_principal_id,
        "expected_revision": expected_revision,
        "offer_id": offer_id,
        "reason": reason,
        "tenant_id": tenant_id,
        "version": "hr18-withdrawal-command-v1",
    }
    digest = sha3_512(json.dumps(canonical, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    try:
        replay = registry.get_transition_replay(
            tenant_id=tenant_id, aggregate_type="OFFER", aggregate_id=offer_id,
            action="OFFER_WITHDRAWN", idempotency_key=idempotency_key,
            command_fingerprint=digest, session=session,
        )
        if replay is not None:
            audit = audit_collection.find_one(
                {"tenant_id": tenant_id, "offer_id": offer_id,
                 "idempotency_key": idempotency_key}, session=session,
            )
            if (
                replay.status is not OfferStatus.WITHDRAWN or audit is None
                or audit.get("withdrawn_revision") != replay.revision
                or not hmac.compare_digest(str(audit.get("command_sha3_512", "")), digest)
            ):
                raise OfferWithdrawalError("HR18_WITHDRAW_REPLAY_EVIDENCE_INVALID")
            audit_when = audit.get("occurred_at")
            if not isinstance(audit_when, datetime):
                raise OfferWithdrawalError("HR18_WITHDRAW_REPLAY_CLOCK_INVALID")
            # MongoDB stores BSON Date as UTC and PyMongo decodes it as naive
            # UTC unless tz_aware is configured. Preserve its actual instant;
            # never manufacture the original issue time.
            replay_utc = (audit_when.replace(tzinfo=timezone.utc)
                          if audit_when.tzinfo is None
                          else audit_when.astimezone(timezone.utc))
            return replay, OfferWithdrawalReceipt(
                tenant_id=tenant_id, offer_id=offer_id,
                actor_principal_id=actor_principal_id,
                source_revision=expected_revision,
                withdrawn_revision=replay.revision,
                command_sha3_512=digest, occurred_at=replay_utc,
            )

        current = registry.get_offer(tenant_id=tenant_id, offer_id=offer_id, session=session)
        if current.revision != expected_revision:
            raise OfferWithdrawalError("HR18_WITHDRAW_SOURCE_STALE")
        if current.sent_at is not None or current.acceptance is not None or current.decline_evidence is not None:
            raise OfferWithdrawalError("HR18_WITHDRAW_SOURCE_ALREADY_EXPOSED")
        if current.status is not OfferStatus.APPROVED or current.decision is None or not current.decision.approved:
            raise OfferWithdrawalError("HR18_WITHDRAW_STATE_NOT_ADMITTED")
        if current.decision.actor_principal_id == current.prepared_by_principal_id:
            raise OfferWithdrawalError("HR18_WITHDRAW_APPROVAL_INVALID")
        if delivery_outbox.read(tenant_id=tenant_id, offer_id=offer_id, session=session) is not None:
            raise OfferWithdrawalError("HR18_WITHDRAW_DELIVERY_ALREADY_EXISTS")
        # No inviting a candidate first and then silently changing offer
        # meaning: any issued invitation requires a separately governed
        # revocation path, even if the invitation itself was later revoked.
        if invitations.current.find_one(
            {"tenant_id": tenant_id, "offer_id": offer_id}, session=session,
        ) is not None:
            raise OfferWithdrawalError("HR18_WITHDRAW_PORTAL_INVITATION_EXISTS")
        updated = replace(
            current, status=OfferStatus.WITHDRAWN,
            revision=current.revision + 1, fingerprint="",
        )
        persisted = registry.transition_offer(
            current=current, updated=updated,
            actor_principal_id=actor_principal_id,
            action="OFFER_WITHDRAWN", occurred_at=occurred_at,
            expected_revision=expected_revision, session=session,
            idempotency_key=idempotency_key, command_fingerprint=digest,
        )
        audit_collection.insert_one({
            "tenant_id": tenant_id, "offer_id": offer_id,
            "actor_principal_id": actor_principal_id,
            "source_revision": expected_revision,
            "withdrawn_revision": persisted.revision,
            "reason": reason, "command_sha3_512": digest,
            "idempotency_key": idempotency_key, "occurred_at": occurred_at,
            "source_fingerprint": current.fingerprint,
            "withdrawn_fingerprint": persisted.fingerprint,
            "state": "WITHDRAWN_BEFORE_DISPATCH",
            "provider_delivery_cancelled": False,
            "candidate_accepted": False, "employee_admitted": False,
        }, session=session)
    except DuplicateKeyError as exc:
        raise OfferWithdrawalError("HR18_WITHDRAW_CONCURRENT_CONFLICT") from exc
    except PyMongoError as exc:
        raise OfferWithdrawalError("HR18_WITHDRAW_CUSTODY_UNAVAILABLE") from exc
    return persisted, OfferWithdrawalReceipt(
        tenant_id=tenant_id, offer_id=offer_id,
        actor_principal_id=actor_principal_id, source_revision=expected_revision,
        withdrawn_revision=persisted.revision, command_sha3_512=digest,
        occurred_at=occurred_at,
    )


# ARTIFACT: tools/eos/saas/hr/offer_pre_dispatch_withdrawal.py
# VERSION: v1.0.1-HR18-BSON-UTC-REPLAY
# AUTHORITY BOUNDARY: Dedicated EOS withdraw IAM required; service cannot create a grant or withdraw after delivery or invitation.
# TENANT POSTURE: Canonical offer, outbox, portal and audit all use exact tenant and caller-owned Mongo session.
# FAIL-CLOSED POSTURE: Any dispatch or invitation, stale revision, missing reason/audit or replay drift rejects transaction.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
