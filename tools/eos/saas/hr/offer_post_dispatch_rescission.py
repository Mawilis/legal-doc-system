"""TITLE: WILSY HR18 independently governed post-dispatch offer rescission.
VERSION: v1.0.0-RECONCILED-POST-DISPATCH-RESCISSION
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Atomically rescind a sent but unanswered offer only after terminal transport reconciliation, retaining historical delivery and revoking current portal access.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_post_dispatch_rescission.py
COLLABORATION / OWNERSHIP: HiringLifecycleRegistry, OfferDeliveryOutbox, OfferPortalInvitationRegistry, post-dispatch rescission audit and separately authorized EOS router.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-RECONCILED-POST-DISPATCH-RESCISSION introduces terminal-receipt and exact-source guarded reason-bound rescission, revocation, immutable SHA3-512 audit and exact replay.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Audit is protected and tenant-scoped; no candidate credentials, provider message ID or personal information leave this command.
TENANT BOUNDARY: Offer, transport, invitation, replay and audit always share caller-owned exact-tenant transaction.
AUTHORITY BOUNDARY: A separately admitted rescind permission is required upstream; operation is not legal notice delivery, provider email recall, acceptance, admission or IAM.
FINANCIAL AUTHORITY BOUNDARY: No payroll, compensation or financial execution.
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


class OfferRescissionError(PermissionError):
    """Structured rejection; no ambiguous transport may be administratively rescinded."""

    def __init__(self, code: str) -> None:
        """Preserve one PII-free error code for the authorized HTTP boundary."""
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class OfferRescissionReceipt:
    """Persisted administrative offer rescission, not proof of legal notice or email recall."""

    tenant_id: str
    offer_id: str
    source_revision: int
    rescinded_revision: int
    delivery_outcome: str
    portal_invitation_revoked: bool
    command_sha3_512: str
    occurred_at: datetime
    recipient_delivery_recalled: bool = False
    legal_notice_delivered: bool = False
    candidate_accepted: bool = False
    employee_admitted: bool = False


AUDIT_COLLECTION = "hr18_offer_post_dispatch_rescission_audit"
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}\Z")
_TERMINAL = frozenset({"DELIVERED", "BOUNCED", "COMPLAINED", "DEAD_LETTER"})


def ensure_offer_rescission_indexes(audits: Any) -> None:
    """Provision exact-tenant unique keys before commands, never inside a transaction."""
    audits.create_index(
        [("tenant_id", ASCENDING), ("offer_id", ASCENDING)],
        unique=True, name="hr18_post_dispatch_rescission_once",
    )
    audits.create_index(
        [("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)],
        unique=True, name="hr18_post_dispatch_rescission_key",
    )


def rescind_reconciled_sent_offer(
    *, registry: HiringLifecycleRegistry, outbox: OfferDeliveryOutbox,
    invitations: OfferPortalInvitationRegistry, audit_collection: Any,
    tenant_id: str, offer_id: str, actor_principal_id: str,
    expected_revision: int, reason: str, idempotency_key: str,
    now: datetime, session: Any,
) -> tuple[EmploymentOffer, OfferRescissionReceipt]:
    """Rescind only an unanswered, still-current SENT offer in one caller-owned transaction.

    Authorization is a separate upstream EOS capability and never inferred
    from maker/checker/sender/Owner. Requiring a reconciled terminal provider
    event prevents uncertain delivery from masquerading as recall. Retain
    original SENT evidence and make no assertion that a notice reached a
    recipient; legal notification requires a separate certified service.
    Exact replay requires both the canonical OFFER_RESCINDED event and audit.
    """
    if session is None:
        raise OfferRescissionError("HR18_RESCIND_TRANSACTION_REQUIRED")
    if (not isinstance(registry, HiringLifecycleRegistry)
        or not isinstance(outbox, OfferDeliveryOutbox)
        or not isinstance(invitations, OfferPortalInvitationRegistry)
        or audit_collection is None):
        raise OfferRescissionError("HR18_RESCIND_CANONICAL_SERVICES_REQUIRED")
    if not all(isinstance(value, str) and _ID.fullmatch(value)
               for value in (tenant_id, offer_id, actor_principal_id, idempotency_key)):
        raise OfferRescissionError("HR18_RESCIND_SCOPE_INVALID")
    if type(expected_revision) is not int or expected_revision < 1:
        raise OfferRescissionError("HR18_RESCIND_REVISION_INVALID")
    if (not isinstance(reason, str) or reason != reason.strip()
        or not 8 <= len(reason) <= 2000 or not any(c.isalnum() for c in reason)):
        raise OfferRescissionError("HR18_RESCIND_REASON_REQUIRED")
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise OfferRescissionError("HR18_RESCIND_CLOCK_INVALID")
    occurred_at = now.astimezone(timezone.utc)
    semantic = {
        "actor_principal_id": actor_principal_id,
        "expected_revision": expected_revision,
        "offer_id": offer_id, "reason": reason,
        "tenant_id": tenant_id,
        "version": "hr18-post-dispatch-rescission-v1",
    }
    digest = sha3_512(json.dumps(
        semantic, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
    ).encode()).hexdigest()
    try:
        replay = registry.get_transition_replay(
            tenant_id=tenant_id, aggregate_type="OFFER", aggregate_id=offer_id,
            action="OFFER_RESCINDED", idempotency_key=idempotency_key,
            command_fingerprint=digest, session=session,
        )
        if replay is not None:
            audit = audit_collection.find_one({
                "tenant_id": tenant_id, "offer_id": offer_id,
                "idempotency_key": idempotency_key,
            }, session=session)
            if (replay.status is not OfferStatus.WITHDRAWN or audit is None
                or audit.get("rescinded_revision") != replay.revision
                or audit.get("source_revision") != expected_revision
                or not hmac.compare_digest(str(audit.get("command_sha3_512", "")), digest)
                or audit.get("recipient_delivery_recalled") is not False
                or audit.get("legal_notice_delivered") is not False):
                raise OfferRescissionError("HR18_RESCIND_REPLAY_EVIDENCE_INVALID")
            recorded = audit.get("occurred_at")
            if not isinstance(recorded, datetime):
                raise OfferRescissionError("HR18_RESCIND_REPLAY_CLOCK_INVALID")
            clock = recorded.replace(tzinfo=timezone.utc) if recorded.tzinfo is None else recorded.astimezone(timezone.utc)
            return replay, OfferRescissionReceipt(
                tenant_id=tenant_id, offer_id=offer_id,
                source_revision=expected_revision, rescinded_revision=replay.revision,
                delivery_outcome=audit["delivery_outcome"],
                portal_invitation_revoked=bool(audit["portal_invitation_revoked"]),
                command_sha3_512=digest, occurred_at=clock,
            )

        current = registry.get_offer(tenant_id=tenant_id, offer_id=offer_id, session=session)
        if current.revision != expected_revision:
            raise OfferRescissionError("HR18_RESCIND_SOURCE_STALE")
        if (current.status is not OfferStatus.SENT or current.sent_at is None
            or current.acceptance is not None or current.decline_evidence is not None
            or current.decision is None or not current.decision.approved):
            raise OfferRescissionError("HR18_RESCIND_STATE_NOT_ADMITTED")
        if occurred_at >= current.terms.expires_at:
            raise OfferRescissionError("HR18_RESCIND_OFFER_ALREADY_EXPIRED")
        delivery = outbox.read(tenant_id=tenant_id, offer_id=offer_id, session=session)
        if delivery is None or delivery.get("state") not in _TERMINAL:
            raise OfferRescissionError("HR18_RESCIND_TRANSPORT_NOT_RECONCILED")
        if (delivery.get("source_revision") != expected_revision
            or delivery.get("source_fingerprint") != current.fingerprint
            or delivery.get("candidate_id") != current.candidate_id):
            raise OfferRescissionError("HR18_RESCIND_DELIVERY_SOURCE_MISMATCH")
        if delivery["state"] == "DELIVERED" and not isinstance(delivery.get("recipient_delivered_at"), datetime):
            raise OfferRescissionError("HR18_RESCIND_RECIPIENT_RECEIPT_MISSING")
        invitation = invitations.current.find_one(
            {"tenant_id": tenant_id, "offer_id": offer_id}, session=session,
        )
        revoked = False
        if invitation is not None:
            if invitation.get("offer_revision") != expected_revision or invitation.get("candidate_id") != current.candidate_id:
                raise OfferRescissionError("HR18_RESCIND_INVITATION_SOURCE_MISMATCH")
            if invitation.get("revoked_at") is None:
                invitations.revoke(
                    tenant_id=tenant_id, offer_id=offer_id,
                    offer_revision=expected_revision,
                    authorized_actor_id=actor_principal_id,
                    now=occurred_at, session=session,
                )
                revoked = True
        updated = replace(
            current, status=OfferStatus.WITHDRAWN,
            revision=current.revision + 1, fingerprint="",
        )
        persisted = registry.transition_offer(
            current=current, updated=updated, actor_principal_id=actor_principal_id,
            action="OFFER_RESCINDED", occurred_at=occurred_at,
            expected_revision=expected_revision, session=session,
            idempotency_key=idempotency_key, command_fingerprint=digest,
        )
        audit_collection.insert_one({
            "tenant_id": tenant_id, "offer_id": offer_id,
            "source_revision": expected_revision,
            "rescinded_revision": persisted.revision,
            "actor_principal_id": actor_principal_id, "reason": reason,
            "delivery_outcome": delivery["state"],
            "source_fingerprint": current.fingerprint,
            "rescinded_fingerprint": persisted.fingerprint,
            "portal_invitation_revoked": revoked,
            "recipient_delivery_recalled": False,
            "legal_notice_delivered": False,
            "candidate_accepted": False, "employee_admitted": False,
            "idempotency_key": idempotency_key,
            "command_sha3_512": digest, "occurred_at": occurred_at,
        }, session=session)
    except DuplicateKeyError as exc:
        raise OfferRescissionError("HR18_RESCIND_CONCURRENT_CONFLICT") from exc
    except PyMongoError as exc:
        raise OfferRescissionError("HR18_RESCIND_CUSTODY_UNAVAILABLE") from exc
    return persisted, OfferRescissionReceipt(
        tenant_id=tenant_id, offer_id=offer_id,
        source_revision=expected_revision, rescinded_revision=persisted.revision,
        delivery_outcome=delivery["state"], portal_invitation_revoked=revoked,
        command_sha3_512=digest, occurred_at=occurred_at,
    )


# ARTIFACT: tools/eos/saas/hr/offer_post_dispatch_rescission.py
# VERSION: v1.0.0-RECONCILED-POST-DISPATCH-RESCISSION
# AUTHORITY BOUNDARY: Independent rescission IAM required; no provider recall, legal notice, admission or IAM grant.
# TENANT POSTURE: Canonical offer, terminal outbox, active invitation and audit share exact tenant and session.
# FAIL-CLOSED POSTURE: Uncertain transport, stale source, expired offer, candidate response or audit mismatch deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
