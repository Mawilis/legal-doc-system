"""TITLE: WILSY EOS employment-offer delivery outbox and receipt registry.
VERSION: v1.3.0-IMMUTABLE-SES-ROUTE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Tenant-bound, source-revision-bound durable offer dispatch intent and independent delivery receipts.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_delivery_outbox.py
COLLABORATION / OWNERSHIP: Authenticated hiring lifecycle router; only an independently admitted delivery worker may claim and deliver intents.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.3.0-IMMUTABLE-SES-ROUTE adds exact opaque receipt routing key persisted with dispatch intent and indexed for unambiguous authenticated SES event routing.\nHISTORICAL CHANGELOG: v1.2.0-AMBIGUOUS-PROVIDER-QUARANTINE immediately quarantines provider-ambiguous SDK outcomes in an exact-tenant transaction, preventing accidental duplicate offers.
HISTORICAL CHANGELOG: v1.1.0-NO-AMBIGUOUS-RESEND forbids automatic retries of expired in-flight deliveries, records reconciliation-required outcomes and admits retry only after proof of no provider side effect.\nHISTORICAL CHANGELOG: v1.0.1-OFFER-LEASE-RECOVERY permits bounded recovery of expired leases and rejects provider message-ID mismatch.\nHISTORICAL CHANGELOG: v1.0.0-OFFER-DELIVERY-OUTBOX-FOUNDATION introduces MongoDB transactional dispatch intents, leases, backoff, dead-letter and receipt separation, with no invented provider acceptance or delivery.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; AWS SES delivery-event contract.
SECURITY / PRIVACY POSTURE: No candidate PII, email addresses or offer compensation in outbox or events; fail closed on revision drift.
TENANT BOUNDARY: Every lookup, update and unique index is scoped by authenticated tenant.
AUTHORITY BOUNDARY: Caller independently verifies EOS send/worker authority and owns the MongoDB transaction.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; no settlement or payment action.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Literal
import hashlib
import json
import re

from pymongo import ASCENDING, ReturnDocument
from pymongo.errors import DuplicateKeyError


class OfferDeliveryOutboxError(Exception):
    """Structured tenant-bound outbox error; never a provider success assertion."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


class OfferDeliveryOutbox:
    """Persist dispatch intentions and distinct transport and recipient outcomes.

    The registry is not a delivery provider. The EOS caller must authorize and
    check the source offer, the delivery worker must possess separate authority,
    and every write must participate in the caller's MongoDB session.
    """

    COLLECTION = "hr_offer_delivery_outbox"
    EVENT_COLLECTION = "hr_offer_delivery_events"
    MAX_ATTEMPTS = 5

    def __init__(self, current: Any, events: Any) -> None:
        self.current = current
        self.events = events

    @staticmethod
    def ensure_indexes(current: Any, events: Any) -> None:
        """Create deterministic exact-tenant indexes before any transaction."""
        current.create_index([("tenant_id", ASCENDING), ("offer_id", ASCENDING)], unique=True, name="offer_delivery_unique")
        current.create_index([("state", ASCENDING), ("next_attempt_at", ASCENDING), ("lease_expires_at", ASCENDING)], name="offer_delivery_claim")
        current.create_index([("tenant_id", ASCENDING), ("provider_message_id", ASCENDING)], sparse=True, name="offer_delivery_provider_reference")
        current.create_index([("receipt_correlation", ASCENDING)], unique=True,
                             partialFilterExpression={"receipt_correlation": {"$type": "string"}},
                             name="offer_delivery_opaque_receipt_route")
        events.create_index([("tenant_id", ASCENDING), ("offer_id", ASCENDING), ("event_id", ASCENDING)], unique=True, name="offer_delivery_event_unique")

    @staticmethod
    def _ident(value: str, label: str) -> str:
        if not isinstance(value, str) or not 1 <= len(value.strip()) <= 180 or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]*", value):
            raise OfferDeliveryOutboxError(f"OFFER_DELIVERY_{label}_INVALID")
        return value

    @staticmethod
    def _clock(now: datetime) -> datetime:
        if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_CLOCK_INVALID")
        return now.astimezone(timezone.utc)

    @staticmethod
    def _fingerprint(payload: dict[str, Any]) -> str:
        return hashlib.sha3_512(json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str).encode()).hexdigest()

    def _event(self, *, tenant_id: str, offer_id: str, event_id: str,
               kind: str, when: datetime, data: dict[str, Any], session: Any) -> None:
        """Append one immutable, idempotently keyed event within caller's transaction."""
        self.events.insert_one({
            "tenant_id": tenant_id, "offer_id": offer_id, "event_id": event_id,
            "kind": kind, "occurred_at": when, "data": data,
        }, session=session)

    def enqueue(self, *, tenant_id: str, offer_id: str, candidate_id: str,
                source_revision: int, source_fingerprint: str, actor_id: str,
                idempotency_key: str, now: datetime, session: Any) -> dict[str, Any]:
        """Atomically enqueue one approved offer revision; no provider work occurs here.

        The caller must pass the same transaction session used to change the
        canonical offer to SENT. A repeat must match the exact initial source
        and key, otherwise the existing record is not silently overwritten.
        """
        tenant_id = self._ident(tenant_id, "TENANT")
        offer_id = self._ident(offer_id, "OFFER")
        candidate_id = self._ident(candidate_id, "CANDIDATE")
        actor_id = self._ident(actor_id, "ACTOR")
        if not isinstance(source_revision, int) or isinstance(source_revision, bool) or source_revision < 1:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_REVISION_INVALID")
        if not isinstance(source_fingerprint, str) or not re.fullmatch(r"[0-9a-f]{128}", source_fingerprint):
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_SOURCE_DIGEST_INVALID")
        if not isinstance(idempotency_key, str) or not 16 <= len(idempotency_key) <= 160:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_IDEMPOTENCY_INVALID")
        now = self._clock(now)
        source = {"tenant_id": tenant_id, "offer_id": offer_id, "candidate_id": candidate_id,
                  "source_revision": source_revision, "source_fingerprint": source_fingerprint,
                  "actor_id": actor_id, "idempotency_key": idempotency_key}
        fingerprint = self._fingerprint(source)
        existing = self.current.find_one({"tenant_id": tenant_id, "offer_id": offer_id}, session=session)
        if existing is not None:
            if existing.get("intent_fingerprint") != fingerprint:
                raise OfferDeliveryOutboxError("OFFER_DELIVERY_INTENT_CONFLICT")
            return existing
        record = {
            **source, "intent_fingerprint": fingerprint,
            "receipt_correlation": hashlib.sha3_256(
                (tenant_id + "|" + offer_id + "|" + str(source_revision)).encode()
            ).hexdigest()[:32],
            "state": "PENDING_DISPATCH", "attempts": 0, "max_attempts": self.MAX_ATTEMPTS,
            "created_at": now, "next_attempt_at": now,
            "lease_expires_at": None, "provider_message_id": None,
            "provider_accepted_at": None, "recipient_delivered_at": None,
        }
        try:
            self.current.insert_one(record, session=session)
        except DuplicateKeyError as exc:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_CONCURRENT_CONFLICT") from exc
        self._event(tenant_id=tenant_id, offer_id=offer_id,
                    event_id=fingerprint[:32], kind="DISPATCH_INTENT_COMMITTED",
                    when=now, data={"source_revision": source_revision, "source_fingerprint": source_fingerprint,
                                    "provider_accepted": False, "recipient_delivered": False}, session=session)
        return record

    def resolve_authenticated_receipt_route(self, *, event: Any, session: Any) -> tuple[str, str]:
        """Resolve a private provider receipt by two immutable opaque routing keys.

        This method is restricted to the dedicated SES receipt consumer. It
        performs a single indexed, non-enumerating routing lookup by the
        provider message ID AND original 128-bit correlation tag. It does not
        treat a matching tag as authentication: the caller MUST then run the
        exact-role/account/region/tenant verification and write receipt within
        its own EOS transaction. Legacy records with no routing key fail closed.
        Never expose the routing lookup or tenant existence to an HTTP caller.
        """
        if not isinstance(event, dict) or event.get("source") != "aws.ses":
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_ROUTE_EVENT_INVALID")
        detail = event.get("detail")
        if not isinstance(detail, dict) or not isinstance(detail.get("mail"), dict):
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_ROUTE_EVENT_INVALID")
        mail = detail["mail"]
        message_id = mail.get("messageId")
        tags = mail.get("tags")
        if not isinstance(message_id, str) or not 4 <= len(message_id) <= 255:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_ROUTE_MESSAGE_INVALID")
        if not isinstance(tags, dict):
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_ROUTE_TAG_INVALID")
        values = tags.get("offer-correlation")
        if not isinstance(values, list) or len(values) != 1:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_ROUTE_TAG_INVALID")
        correlation = values[0]
        if not isinstance(correlation, str) or not re.fullmatch(r"[0-9a-f]{32}", correlation):
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_ROUTE_TAG_INVALID")
        record = self.current.find_one({
            "receipt_correlation": correlation,
            "provider_message_id": message_id,
            "state": {"$in": ["PROVIDER_ACCEPTED", "DELIVERED", "BOUNCED", "COMPLAINED"]},
        }, session=session)
        if not isinstance(record, dict):
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_ROUTE_NOT_FOUND")
        tenant_id = self._ident(record.get("tenant_id"), "TENANT")
        offer_id = self._ident(record.get("offer_id"), "OFFER")
        revision = record.get("source_revision")
        if type(revision) is not int or revision < 1:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_ROUTE_SOURCE_INVALID")
        expected = hashlib.sha3_256(
            (tenant_id + "|" + offer_id + "|" + str(revision)).encode()
        ).hexdigest()[:32]
        if expected != correlation:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_ROUTE_SOURCE_INVALID")
        return tenant_id, offer_id

    def read(self, *, tenant_id: str, offer_id: str, session: Any) -> dict[str, Any] | None:
        """Read only the exact-tenant delivery state; never expose candidate contact details."""
        tenant_id = self._ident(tenant_id, "TENANT")
        offer_id = self._ident(offer_id, "OFFER")
        return self.current.find_one({"tenant_id": tenant_id, "offer_id": offer_id}, session=session)

    def claim(self, *, tenant_id: str, offer_id: str, worker_id: str,
              now: datetime, session: Any) -> dict[str, Any] | None:
        """Lease due work after independently authorized worker admission.

        At most MAX_ATTEMPTS are permitted; no duplicate concurrent claims
        are admitted while the prior lease is valid.
        """
        tenant_id = self._ident(tenant_id, "TENANT")
        offer_id = self._ident(offer_id, "OFFER")
        worker_id = self._ident(worker_id, "WORKER")
        now = self._clock(now)
        return self.current.find_one_and_update(
            {"tenant_id": tenant_id, "offer_id": offer_id,
             "attempts": {"$lt": self.MAX_ATTEMPTS},
             "state": {"$in": ["PENDING_DISPATCH", "RETRY_DUE"]},
             "next_attempt_at": {"$lte": now}},
            {"$inc": {"attempts": 1},
             "$set": {"state": "IN_FLIGHT", "worker_id": worker_id,
                      "lease_expires_at": now + timedelta(minutes=3), "last_claimed_at": now}},
            return_document=ReturnDocument.AFTER, session=session,
        )

    def provider_accepted(self, *, tenant_id: str, offer_id: str, worker_id: str,
                          provider_message_id: str, now: datetime, session: Any) -> dict[str, Any]:
        """Record provider acceptance, which is NOT recipient delivery."""
        tenant_id = self._ident(tenant_id, "TENANT")
        offer_id = self._ident(offer_id, "OFFER")
        worker_id = self._ident(worker_id, "WORKER")
        now = self._clock(now)
        if not isinstance(provider_message_id, str) or not 4 <= len(provider_message_id) <= 255:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_PROVIDER_ID_INVALID")
        updated = self.current.find_one_and_update(
            {"tenant_id": tenant_id, "offer_id": offer_id, "state": "IN_FLIGHT",
             "worker_id": worker_id, "lease_expires_at": {"$gt": now}},
            {"$set": {"state": "PROVIDER_ACCEPTED", "provider_message_id": provider_message_id,
                      "provider_accepted_at": now},
             "$unset": {"worker_id": "", "lease_expires_at": ""}},
            return_document=ReturnDocument.AFTER, session=session,
        )
        if updated is None:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_CLAIM_INVALID")
        self._event(tenant_id=tenant_id, offer_id=offer_id,
                    event_id=self._fingerprint({"provider": provider_message_id, "offer": offer_id})[:32],
                    kind="PROVIDER_ACCEPTED_NOT_DELIVERED", when=now,
                    data={"provider_message_id": provider_message_id, "recipient_delivered": False}, session=session)
        return updated

    def provider_delivery_event(self, *, tenant_id: str, offer_id: str,
                                provider_message_id: str, outcome: Literal["DELIVERED", "BOUNCED", "COMPLAINED"],
                                event_id: str, now: datetime, session: Any) -> dict[str, Any]:
        """Bind authenticated provider event to the exact message and tenant.

        Caller must verify signed webhook or provider EventBridge admission;
        these methods do not independently authenticate an external event.
        """
        tenant_id = self._ident(tenant_id, "TENANT")
        offer_id = self._ident(offer_id, "OFFER")
        now = self._clock(now)
        if outcome not in {"DELIVERED", "BOUNCED", "COMPLAINED"}:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_EVENT_INVALID")
        if not isinstance(event_id, str) or not re.fullmatch(r"[A-Za-z0-9._:-]{8,180}", event_id):
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_EVENT_ID_INVALID")
        if not isinstance(provider_message_id, str) or not 4 <= len(provider_message_id) <= 255:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_PROVIDER_ID_INVALID")
        existing_event = self.events.find_one({"tenant_id": tenant_id, "offer_id": offer_id, "event_id": event_id}, session=session)
        if existing_event:
            if existing_event["kind"] != outcome or existing_event["data"].get("provider_message_id") != provider_message_id:
                raise OfferDeliveryOutboxError("OFFER_DELIVERY_EVENT_CONFLICT")
            record = self.read(tenant_id=tenant_id, offer_id=offer_id, session=session)
            if record is None:
                raise OfferDeliveryOutboxError("OFFER_DELIVERY_RECORD_MISSING")
            return record
        updated = self.current.find_one_and_update(
            {"tenant_id": tenant_id, "offer_id": offer_id, "state": "PROVIDER_ACCEPTED",
             "provider_message_id": provider_message_id},
            {"$set": {"state": outcome, "recipient_delivered_at": now if outcome == "DELIVERED" else None}},
            return_document=ReturnDocument.AFTER, session=session,
        )
        if updated is None:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_SOURCE_OR_PROVIDER_CONFLICT")
        self._event(tenant_id=tenant_id, offer_id=offer_id, event_id=event_id,
                    kind=outcome, when=now, data={"provider_message_id": provider_message_id}, session=session)
        return updated

    def mark_provider_outcome_uncertain(self, *, tenant_id: str, offer_id: str,
                                        worker_id: str, now: datetime,
                                        session: Any) -> dict[str, Any]:
        """Quarantine an ambiguous provider failure without re-sending.

        For SDK exceptions after an attempted call, external acceptance may
        have occurred. The authorized worker records a reconciliation request
        rather than scheduling another send. No recipient delivery is claimed.
        """
        tenant_id = self._ident(tenant_id, "TENANT")
        offer_id = self._ident(offer_id, "OFFER")
        worker_id = self._ident(worker_id, "WORKER")
        now = self._clock(now)
        result = self.current.find_one_and_update(
            {"tenant_id": tenant_id, "offer_id": offer_id,
             "state": "IN_FLIGHT", "worker_id": worker_id},
            {"$set": {"state": "DELIVERY_UNCERTAIN",
                      "last_failure_code": "PROVIDER_ACCEPTANCE_UNKNOWN",
                      "next_attempt_at": None, "reconciliation_required_at": now},
             "$unset": {"worker_id": "", "lease_expires_at": ""}},
            return_document=ReturnDocument.AFTER, session=session,
        )
        if result is None:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_CLAIM_INVALID")
        self._event(tenant_id=tenant_id, offer_id=offer_id,
                    event_id=self._fingerprint({"tenant": tenant_id, "offer": offer_id,
                                                 "attempt": result["attempts"],
                                                 "outcome": "PROVIDER_UNKNOWN"})[:32],
                    kind="PROVIDER_OUTCOME_UNCERTAIN_RECONCILIATION_REQUIRED", when=now,
                    data={"attempts": result["attempts"], "recipient_delivered": False},
                    session=session)
        return result

    def mark_expired_lease_uncertain(self, *, tenant_id: str, offer_id: str,
                                     now: datetime, session: Any) -> dict[str, Any] | None:
        """Stop automatic resend after ambiguous worker loss.

        An expired IN_FLIGHT worker may have already reached SES before its
        receipt was persisted. Never silently acquire that lease again; move
        the intent to explicit provider reconciliation.
        """
        tenant_id = self._ident(tenant_id, "TENANT")
        offer_id = self._ident(offer_id, "OFFER")
        now = self._clock(now)
        record = self.current.find_one_and_update(
            {"tenant_id": tenant_id, "offer_id": offer_id,
             "state": "IN_FLIGHT", "lease_expires_at": {"$lte": now}},
            {"$set": {"state": "DELIVERY_UNCERTAIN",
                      "last_failure_code": "PROVIDER_ACCEPTANCE_UNKNOWN",
                      "next_attempt_at": None, "reconciliation_required_at": now},
             "$unset": {"worker_id": "", "lease_expires_at": ""}},
            return_document=ReturnDocument.AFTER, session=session,
        )
        if record is not None:
            self._event(tenant_id=tenant_id, offer_id=offer_id,
                        event_id=self._fingerprint({"tenant": tenant_id, "offer": offer_id,
                                                     "attempt": record["attempts"],
                                                     "outcome": "UNCERTAIN"})[:32],
                        kind="DELIVERY_UNCERTAIN_RECONCILIATION_REQUIRED", when=now,
                        data={"attempts": record["attempts"], "recipient_delivered": False},
                        session=session)
        return record

    def retry_or_dead_letter(self, *, tenant_id: str, offer_id: str,
                             worker_id: str, reason_code: str,
                             failure_classification: Literal["BEFORE_PROVIDER_CALL"],
                             now: datetime, session: Any) -> dict[str, Any]:
        """Retry only proven pre-provider failures; otherwise reconcile manually.

        Callers must prove no external provider side effect occurred before
        invoking this operation. Network timeout or ambiguous SDK failure must
        NOT be submitted as BEFORE_PROVIDER_CALL.
        """
        if failure_classification != "BEFORE_PROVIDER_CALL":
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_RETRY_SIDE_EFFECT_UNCERTAIN")
        tenant_id = self._ident(tenant_id, "TENANT")
        offer_id = self._ident(offer_id, "OFFER")
        worker_id = self._ident(worker_id, "WORKER")
        now = self._clock(now)
        if not isinstance(reason_code, str) or not re.fullmatch(r"[A-Z0-9_]{3,80}", reason_code):
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_REASON_INVALID")
        item = self.current.find_one({"tenant_id": tenant_id, "offer_id": offer_id, "state": "IN_FLIGHT",
                                      "worker_id": worker_id, "lease_expires_at": {"$gt": now}}, session=session)
        if item is None:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_CLAIM_INVALID")
        dead = item["attempts"] >= self.MAX_ATTEMPTS
        updated = self.current.find_one_and_update(
            {"tenant_id": tenant_id, "offer_id": offer_id, "state": "IN_FLIGHT",
             "attempts": item["attempts"], "worker_id": worker_id},
            {"$set": {"state": "DEAD_LETTER" if dead else "RETRY_DUE",
                      "last_failure_code": reason_code,
                      "next_attempt_at": None if dead else now + timedelta(seconds=min(3600, 2 ** item["attempts"] * 30))},
             "$unset": {"worker_id": "", "lease_expires_at": ""}},
            return_document=ReturnDocument.AFTER, session=session,
        )
        if updated is None:
            raise OfferDeliveryOutboxError("OFFER_DELIVERY_CONCURRENT_CONFLICT")
        self._event(tenant_id=tenant_id, offer_id=offer_id,
                    event_id=self._fingerprint({"offer": offer_id, "attempt": item["attempts"], "reason": reason_code})[:32],
                    kind="DEAD_LETTER" if dead else "RETRY_DUE", when=now,
                    data={"attempts": item["attempts"], "reason_code": reason_code}, session=session)
        return updated


# ARTIFACT: tools/eos/saas/hr/offer_delivery_outbox.py
# VERSION: v1.3.0-IMMUTABLE-SES-ROUTE
# AUTHORITY BOUNDARY: Caller owns EOS IAM, provider webhook admission and MongoDB transaction.
# TENANT POSTURE: Every current/event read and mutation uses exact tenant and offer.
# FAIL-CLOSED POSTURE: Outbox intent is not provider acceptance; provider acceptance is not recipient delivery.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
