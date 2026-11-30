"""TITLE: WILSY HR18 sent-offer expiry and candidate invitation revocation.
VERSION: v1.0.0-EXACT-DELIVERY-TERMINAL-OFFER-EXPIRY
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Atomically expire an already-sent offer only once its original dispatch outcome is fully reconciled and its active candidate invitation is revoked.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_reconciled_expiration.py
COLLABORATION / OWNERSHIP: Authenticated EOS offer expiry command, canonical HiringLifecycleRegistry, OfferDeliveryOutbox, OfferPortalInvitationRegistry and immutable expiry audit.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-EXACT-DELIVERY-TERMINAL-OFFER-EXPIRY guards sent-offer expiration on exact source-revision terminal delivery receipt, document invitation revocation, idempotency and tenant-bound reason/time audit.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No provider message IDs or candidate tokens returned to user; ledger keeps source evidence with no candidate PII.
TENANT BOUNDARY: Offer, delivery source, invitation, events and audit all exact tenant; no foreign lookup fallbacks.
AUTHORITY BOUNDARY: Caller must have separately admitted expiry operation; not a signer, provider receipt, employment, IAM or legal rescission authority.
FINANCIAL AUTHORITY BOUNDARY: No funds, payroll, compensation changes or admission.
"""
from __future__ import annotations

from dataclasses import dataclass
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


class OfferExpirationError(PermissionError):
    """Reconciled expiry is not admitted; no source state changes are authorized."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class OfferExpirationReceipt:
    """Exact canonical expiry readback without implying reversal of prior delivery."""

    tenant_id: str
    offer_id: str
    expired_revision: int
    source_revision: int
    provider_delivery_outcome: str
    portal_invitation_revoked: bool
    command_sha3_512: str
    occurred_at: datetime
    recipient_delivery_recalled: bool = False
    candidate_accepted: bool = False
    employee_admitted: bool = False


_AUDIT_COLLECTION = "hr18_offer_expiration_audit"
_IDENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}\Z")
_TERMINAL_DELIVERY = frozenset({"DELIVERED", "BOUNCED", "COMPLAINED", "DEAD_LETTER"})


def ensure_offer_expiration_indexes(audits: Any) -> None:
    """Provision exact tenant+offer and idempotency indexes before transactions."""
    audits.create_index(
        [("tenant_id", ASCENDING), ("offer_id", ASCENDING)],
        unique=True, name="hr18_expiration_once_per_offer",
    )
    audits.create_index(
        [("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)],
        unique=True, name="hr18_expiration_exact_key",
    )


def expire_reconciled_sent_offer(
    *, registry: HiringLifecycleRegistry,
    outbox: OfferDeliveryOutbox,
    invitations: OfferPortalInvitationRegistry,
    audit_collection: Any,
    tenant_id: str, offer_id: str, actor_principal_id: str,
    expected_revision: int, idempotency_key: str,
    now: datetime, session: Any,
) -> tuple[EmploymentOffer, OfferExpirationReceipt]:
    """Expire only an actual SENT offer at or after its original terms expiry.

    Requires a distinct EOS-authorized expiry operation from the caller.
    The original exact-source transport must be terminal and reconciled.
    In-flight, provider-accepted-but-unconfirmed, retry-due, and uncertain
    outcomes are rejected: expiry must never imply a cancelled delivery.
    Active invitations matching current source revision are revoked inside
    the same caller-owned transaction as the canonical offer transition,
    immutable revision event and expiry audit. Candidate response races must
    fail via current offer revision. Never creates employee or changes IAM.
    """
    if session is None:
        raise OfferExpirationError("HR18_EXPIRY_TRANSACTION_REQUIRED")
    if not isinstance(registry, HiringLifecycleRegistry) or not isinstance(outbox, OfferDeliveryOutbox) or not isinstance(invitations, OfferPortalInvitationRegistry) or audit_collection is None:
        raise OfferExpirationError("HR18_EXPIRY_CANONICAL_SERVICES_REQUIRED")
    if not all(isinstance(value, str) and _IDENT.fullmatch(value)
               for value in (tenant_id, offer_id, actor_principal_id, idempotency_key)):
        raise OfferExpirationError("HR18_EXPIRY_SCOPE_INVALID")
    if type(expected_revision) is not int or expected_revision < 1:
        raise OfferExpirationError("HR18_EXPIRY_REVISION_INVALID")
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise OfferExpirationError("HR18_EXPIRY_CLOCK_INVALID")
    current_time = now.astimezone(timezone.utc)
    semantic = {
        "actor": actor_principal_id,
        "offer_id": offer_id,
        "revision": expected_revision,
        "tenant_id": tenant_id,
        "version": "hr18-expiry-command-v1",
    }
    digest = sha3_512(json.dumps(semantic, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    try:
        replay = registry.get_transition_replay(
            tenant_id=tenant_id, aggregate_type="OFFER", aggregate_id=offer_id,
            action="OFFER_EXPIRED", idempotency_key=idempotency_key,
            command_fingerprint=digest, session=session,
        )
        if replay is not None:
            audit = audit_collection.find_one({
                "tenant_id": tenant_id, "offer_id": offer_id,
                "idempotency_key": idempotency_key,
            }, session=session)
            if (replay.status is not OfferStatus.EXPIRED or audit is None
                or audit.get("expired_revision") != replay.revision
                or not hmac.compare_digest(str(audit.get("command_sha3_512", "")), digest)):
                raise OfferExpirationError("HR18_EXPIRY_REPLAY_EVIDENCE_INVALID")
            recorded = audit.get("occurred_at")
            if not isinstance(recorded, datetime):
                raise OfferExpirationError("HR18_EXPIRY_REPLAY_CLOCK_INVALID")
            replay_clock = recorded.replace(tzinfo=timezone.utc) if recorded.tzinfo is None else recorded.astimezone(timezone.utc)
            return replay, OfferExpirationReceipt(
                tenant_id=tenant_id, offer_id=offer_id,
                expired_revision=replay.revision, source_revision=expected_revision,
                provider_delivery_outcome=audit["provider_delivery_outcome"],
                portal_invitation_revoked=bool(audit["portal_invitation_revoked"]),
                command_sha3_512=digest, occurred_at=replay_clock,
            )
        current = registry.get_offer(
            tenant_id=tenant_id, offer_id=offer_id, session=session,
        )
        if current.revision != expected_revision:
            raise OfferExpirationError("HR18_EXPIRY_SOURCE_STALE")
        if current.status is not OfferStatus.SENT:
            raise OfferExpirationError("HR18_EXPIRY_STATE_NOT_ADMITTED")
        if current_time < current.terms.expires_at:
            raise OfferExpirationError("HR18_EXPIRY_TOO_EARLY")
        delivery = outbox.read(tenant_id=tenant_id, offer_id=offer_id, session=session)
        if delivery is None or delivery.get("state") not in _TERMINAL_DELIVERY:
            raise OfferExpirationError("HR18_EXPIRY_TRANSPORT_NOT_RECONCILED")
        if (delivery.get("source_revision") != expected_revision
            or delivery.get("source_fingerprint") != current.fingerprint
            or delivery.get("candidate_id") != current.candidate_id):
            raise OfferExpirationError("HR18_EXPIRY_DELIVERY_SOURCE_MISMATCH")
        if delivery["state"] == "DELIVERED" and not isinstance(delivery.get("recipient_delivered_at"), datetime):
            raise OfferExpirationError("HR18_EXPIRY_RECIPIENT_RECEIPT_MISSING")
        invitation = invitations.current.find_one(
            {"tenant_id": tenant_id, "offer_id": offer_id}, session=session,
        )
        had_active_invitation = False
        if invitation is not None:
            if invitation.get("offer_revision") != expected_revision:
                raise OfferExpirationError("HR18_EXPIRY_PORTAL_SOURCE_STALE")
            if invitation.get("revoked_at") is None:
                invitations.revoke(
                    tenant_id=tenant_id, offer_id=offer_id,
                    offer_revision=expected_revision,
                    authorized_actor_id=actor_principal_id,
                    now=current_time, session=session,
                )
                had_active_invitation = True
        updated = current.expire(
            occurred_at=current_time, expected_revision=expected_revision,
        )
        persisted = registry.transition_offer(
            current=current, updated=updated,
            actor_principal_id=actor_principal_id,
            action="OFFER_EXPIRED", occurred_at=current_time,
            expected_revision=expected_revision, session=session,
            idempotency_key=idempotency_key, command_fingerprint=digest,
        )
        audit_collection.insert_one({
            "tenant_id": tenant_id, "offer_id": offer_id,
            "actor_principal_id": actor_principal_id,
            "source_revision": expected_revision,
            "expired_revision": persisted.revision,
            "provider_delivery_outcome": delivery["state"],
            "portal_invitation_revoked": had_active_invitation,
            "source_fingerprint": current.fingerprint,
            "expired_fingerprint": persisted.fingerprint,
            "command_sha3_512": digest,
            "idempotency_key": idempotency_key,
            "occurred_at": current_time,
            "recipient_delivery_recalled": False,
            "candidate_accepted": False,
            "employee_admitted": False,
        }, session=session)
    except DuplicateKeyError as exc:
        raise OfferExpirationError("HR18_EXPIRY_CONCURRENT_CONFLICT") from exc
    except PyMongoError as exc:
        raise OfferExpirationError("HR18_EXPIRY_CUSTODY_UNAVAILABLE") from exc
    return persisted, OfferExpirationReceipt(
        tenant_id=tenant_id, offer_id=offer_id,
        expired_revision=persisted.revision, source_revision=expected_revision,
        provider_delivery_outcome=delivery["state"],
        portal_invitation_revoked=had_active_invitation,
        command_sha3_512=digest, occurred_at=current_time,
    )


# ARTIFACT: tools/eos/saas/hr/offer_reconciled_expiration.py
# VERSION: v1.0.0-EXACT-DELIVERY-TERMINAL-OFFER-EXPIRY
# AUTHORITY BOUNDARY: Requires independently authorized EOS expiry operation, not a claim of external delivery recall.
# TENANT POSTURE: Source, outbox, invitation and expiry audit all exact-tenant and caller-session bound.
# FAIL-CLOSED POSTURE: Any uncertain/nonterminal transport, stale portal, early expiry, replay drift or audit failure denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
