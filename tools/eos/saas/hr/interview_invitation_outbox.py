"""TITLE: WILSY EOS protected interview invitation and RSVP outbox.
VERSION: v1.3.0-HR19-EXACT-OUTBOX-CORRELATION
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Persist source-bound interview invitation dispatch intents and distinguish
    provider acceptance, recipient delivery, candidate RSVP and cancellation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_invitation_outbox.py
COLLABORATION / OWNERSHIP: Authenticated interview-session EOS router and
    separately admitted invitation worker/verified candidate portal.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.3.0-HR19-EXACT-OUTBOX-CORRELATION aligns the opaque SES correlation identifier with the immutable source-issued invitation ID used in dispatch tags.\nHISTORICAL CHANGELOG: v1.2.0-HR19-SES-OPAQUE-RECEIPT-ROUTING indexes source-generated opaque SES correlation and provider message ID after accepted receipt, enabling non-enumerating worker-only receipt routing.\nHISTORICAL CHANGELOG: v1.1.0-HR19-NO-DUPLICATE-DISPATCH adds an immutable worker-owned IN_FLIGHT lease gate, blocking duplicate provider submits and quarantining uncertain send outcomes.\nHISTORICAL CHANGELOG: v1.0.0-HR19-INVITATION-RECEIPT-CHAIN establishes tenant-scoped
    idempotent dispatch intent, immutable status evidence, externally sourced
    delivery and candidate confirmation receipts, with monotonic trust boundaries.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No candidate PII or email in outbox, no invitation
    tokens, meeting secrets or scores; provider evidence requires verified worker.
TENANT BOUNDARY: Every record, source/replay and receipt is exact tenant bound.
AUTHORITY BOUNDARY: This registry does not send messages or verify external
    identities. Caller MUST authenticate worker/verified candidate portal,
    check source interview revision, consent and contact before receipt writes.
FINANCIAL AUTHORITY BOUNDARY: No offer approval or payment; Kennel EOS exclusive.
TRANSACTION BOUNDARY: Caller-owned MongoDB majority snapshot transactions.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json
import re
import secrets
from typing import Any, Mapping

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

VERSION = "v1.3.0-HR19-EXACT-OUTBOX-CORRELATION"
COLLECTION = "wilsy_hr_interview_invitation_outbox"
EVENT_COLLECTION = "wilsy_hr_interview_invitation_events"
SCHEMA = "wilsy.hr.interview_invitation.v1"
_ID = re.compile(r"^IVI-[A-F0-9]{32}$")
_DIGEST = re.compile(r"^[0-9a-f]{128}$")
_ALLOWED = {
    "QUEUED": frozenset({"IN_FLIGHT", "CANCELLED"}),
    "IN_FLIGHT": frozenset({"PROVIDER_ACCEPTED", "DELIVERY_FAILED", "RECONCILIATION_REQUIRED"}),
    "PROVIDER_ACCEPTED": frozenset({"RECIPIENT_DELIVERED", "DELIVERY_FAILED", "CANCELLED", "RECONCILIATION_REQUIRED"}),
    "RECIPIENT_DELIVERED": frozenset({"CANDIDATE_CONFIRMED", "CANDIDATE_DECLINED", "CANCELLED"}),
    "DELIVERY_FAILED": frozenset(),
    "RECONCILIATION_REQUIRED": frozenset(),
    "CANDIDATE_CONFIRMED": frozenset({"CANCELLED"}),
    "CANDIDATE_DECLINED": frozenset(),
    "CANCELLED": frozenset(),
}
_PROOF_SOURCE = {
    "IN_FLIGHT": "VERIFIED_WORKER",
    "PROVIDER_ACCEPTED": "VERIFIED_PROVIDER",
    "RECIPIENT_DELIVERED": "VERIFIED_PROVIDER",
    "DELIVERY_FAILED": "VERIFIED_PROVIDER",
    "RECONCILIATION_REQUIRED": "VERIFIED_WORKER",
    "CANDIDATE_CONFIRMED": "VERIFIED_CANDIDATE_PORTAL",
    "CANDIDATE_DECLINED": "VERIFIED_CANDIDATE_PORTAL",
    "CANCELLED": "AUTHORIZED_HR",
}


class InterviewInvitationError(RuntimeError):
    """Stable non-PII errors for invitation authority and persistence failures."""

    def __init__(self, code: str) -> None:
        """Keep only bounded diagnostic code, never recipient/source content."""
        self.code = code
        super().__init__(code)


class InterviewInvitationConflict(InterviewInvitationError):
    """Reject revision/replay and mismatched external-source receipt conflict."""


class InterviewInvitationNotFound(InterviewInvitationError):
    """Hide nonexistent and cross-tenant invitation identities equally."""


def _exact(value: object, code: str, max_length: int = 240) -> str:
    """Validate opaque identity without silently modifying caller semantics."""
    if not isinstance(value, str) or not value or value.strip() != value or len(value) > max_length:
        raise InterviewInvitationError(code)
    return value


def _tx(session: object) -> object:
    """Require caller transaction and never open independent sessions."""
    if session is None:
        raise InterviewInvitationError("INVITATION_TRANSACTION_REQUIRED")
    return session


def _hash(payload: Mapping[str, object]) -> str:
    """Hash a canonical semantic payload, never PII or transport credentials."""
    return sha3_512(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def _now() -> datetime:
    """Use MongoDB-compatible millisecond UTC for persistently equal receipts."""
    now = datetime.now(timezone.utc)
    return now.replace(microsecond=(now.microsecond // 1000) * 1000)


def _public(row: Mapping[str, object]) -> dict[str, object]:
    """Project an exact source record with UTC timestamps and no Mongo _id."""
    names = ("tenant_id", "invitation_id", "interview_id", "candidate_id",
             "interview_revision", "source_fingerprint", "status", "revision",
             "created_at", "updated_at", "schema", "version")
    if any(k not in row for k in names) or row["schema"] != SCHEMA or row["status"] not in _ALLOWED:
        raise InterviewInvitationError("INVITATION_SOURCE_CORRUPT")
    result = {name: row[name] for name in names}
    for field in ("created_at", "updated_at"):
        stamp = result[field]
        if not isinstance(stamp, datetime):
            raise InterviewInvitationError("INVITATION_TIMESTAMP_CORRUPT")
        result[field] = (stamp.replace(tzinfo=timezone.utc) if stamp.tzinfo is None
                         else stamp.astimezone(timezone.utc)).isoformat()
    return result


class InterviewInvitationOutbox:
    """Persist only internal intent and separately verified external receipts.

    QUEUED is never an email-send claim. Receipt methods are persistence
    primitives, not authenticated endpoints. Only separately authenticated
    workers or candidate-portal identity adapters may supply receipt facts.
    """

    def __init__(self, records: Any, events: Any) -> None:
        """Bind tenant-scoped canonical collections without owning session."""
        if records is None or events is None:
            raise InterviewInvitationError("INVITATION_COLLECTION_REQUIRED")
        self.records, self.events = records, events

    @staticmethod
    def ensure_indexes(records: Any, events: Any) -> None:
        """Enforce source uniqueness and durable idempotency before transactions."""
        try:
            records.create_index([("tenant_id", ASCENDING), ("invitation_id", ASCENDING)],
                                 unique=True, name="uq_hr19_invitation_identity")
            records.create_index([("tenant_id", ASCENDING), ("interview_id", ASCENDING),
                                  ("interview_revision", ASCENDING)], unique=True,
                                 name="uq_hr19_interview_revision_invitation")
            records.create_index(
                [("receipt_correlation", ASCENDING)], unique=True,
                partialFilterExpression={"receipt_correlation":{"$type":"string"}},
                name="uq_hr19_invitation_opaque_receipt_route",
            )
            records.create_index(
                [("receipt_correlation", ASCENDING),("provider_message_id",ASCENDING)],
                name="ix_hr19_invitation_provider_receipt",
            )
            events.create_index([("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)],
                                unique=True, name="uq_hr19_invitation_replay")
            events.create_index([("tenant_id", ASCENDING), ("invitation_id", ASCENDING),
                                 ("revision", ASCENDING)], unique=True,
                                name="uq_hr19_invitation_event_revision")
        except PyMongoError as error:
            raise InterviewInvitationError("INVITATION_INDEX_UNAVAILABLE") from error

    def _replay(self, *, tenant: str, key: str, digest: str, tx: object) -> dict[str, object] | None:
        """Replay the exact historic event receipt, never the later live state."""
        prior = self.events.find_one({"tenant_id": tenant, "idempotency_key": key}, session=tx)
        if prior is None:
            return None
        if prior.get("command_fingerprint") != digest:
            raise InterviewInvitationConflict("INVITATION_DIVERGENT_REPLAY")
        receipt = prior.get("receipt")
        if not isinstance(receipt, dict) or prior.get("revision") != receipt.get("revision"):
            raise InterviewInvitationError("INVITATION_REPLAY_INCONSISTENT")
        return dict(receipt)

    def _event(self, *, tenant: str, key: str, digest: str,
               action: str, actor: str, record: Mapping[str, object],
               receipt_reference: str | None, tx: object) -> dict[str, object]:
        """Append an immutable, reason/proof-scoped command event atomically."""
        receipt = _public(record)
        self.events.insert_one({
            "tenant_id": tenant, "invitation_id": receipt["invitation_id"],
            "interview_id": receipt["interview_id"], "revision": receipt["revision"],
            "action": action, "actor_reference": actor, "idempotency_key": key,
            "command_fingerprint": digest, "receipt_reference": receipt_reference,
            "receipt": receipt, "occurred_at": _now(), "schema": SCHEMA,
        }, session=tx)
        return receipt

    def queue(self, *, tenant_id: str, interview_id: str, candidate_id: str,
              interview_revision: int, source_fingerprint: str,
              actor_principal_id: str, idempotency_key: str, session: object) -> dict[str, object]:
        """Queue one exact verified interview revision without claiming send.

        The caller must first confirm contact consent, approved requisition,
        verified interview source and required HR command permission.
        """
        tx = _tx(session)
        tenant = _exact(tenant_id, "INVITATION_TENANT_INVALID")
        interview = _exact(interview_id, "INVITATION_INTERVIEW_INVALID")
        candidate = _exact(candidate_id, "INVITATION_CANDIDATE_INVALID")
        actor = _exact(actor_principal_id, "INVITATION_ACTOR_INVALID")
        key = _exact(idempotency_key, "INVITATION_KEY_INVALID", 160)
        if type(interview_revision) is not int or interview_revision < 1:
            raise InterviewInvitationError("INVITATION_REVISION_INVALID")
        if not isinstance(source_fingerprint, str) or not _DIGEST.fullmatch(source_fingerprint):
            raise InterviewInvitationError("INVITATION_DIGEST_INVALID")
        semantic = {
            "action": "QUEUE", "tenant_id": tenant, "interview_id": interview,
            "candidate_id": candidate, "interview_revision": interview_revision,
            "source_fingerprint": source_fingerprint, "actor": actor,
        }
        digest = _hash(semantic)
        try:
            prior = self._replay(tenant=tenant, key=key, digest=digest, tx=tx)
            if prior is not None:
                return prior
            existing = self.records.find_one({
                "tenant_id": tenant, "interview_id": interview,
                "interview_revision": interview_revision,
            }, session=tx)
            if existing is not None:
                raise InterviewInvitationConflict("INVITATION_ALREADY_QUEUED_FOR_REVISION")
            now = _now()
            invitation_id = "IVI-" + secrets.token_hex(16).upper()
            record = {
                "tenant_id": tenant, "invitation_id": invitation_id,
                "interview_id": interview, "candidate_id": candidate,
                "interview_revision": interview_revision,
                "source_fingerprint": source_fingerprint, "status": "QUEUED",
                "receipt_correlation": sha3_512(
                    (tenant + "|" + invitation_id).encode(),
                ).hexdigest()[:32],
                "provider_message_id": None,
                "revision": 1, "created_at": now, "updated_at": now,
                "schema": SCHEMA, "version": VERSION,
            }
            self.records.insert_one(dict(record), session=tx)
            return self._event(tenant=tenant, key=key, digest=digest,
                               action="QUEUE", actor=actor, record=record,
                               receipt_reference=None, tx=tx)
        except InterviewInvitationError:
            raise
        except DuplicateKeyError as error:
            raise InterviewInvitationConflict("INVITATION_CONCURRENT_CONFLICT") from error
        except PyMongoError as error:
            raise InterviewInvitationError("INVITATION_QUEUE_UNAVAILABLE") from error

    def claim_for_delivery(
        self, *, tenant_id: str, invitation_id: str,
        verified_worker_reference: str, session: object,
    ) -> dict[str, object] | None:
        """Claim a unique queued invitation in a caller-owned transaction.

        No automatic retry exists after a provider call is possible. An
        abandoned in-flight claim requires explicit independent reconciliation,
        not a second SES send. Caller must verify dedicated worker IAM before
        invoking this method.
        """
        tenant = _exact(tenant_id, "INVITATION_TENANT_INVALID")
        identifier = _exact(invitation_id, "INVITATION_ID_INVALID")
        worker = _exact(verified_worker_reference, "INVITATION_WORKER_INVALID")
        tx = _tx(session)
        try:
            record = self.records.find_one({
                "tenant_id": tenant, "invitation_id": identifier,
            }, session=tx)
            if record is None:
                raise InterviewInvitationNotFound("INVITATION_NOT_FOUND")
            if record.get("status") != "QUEUED":
                return None
            claim_key = "dispatch-" + record["invitation_id"] + "-" + str(record["revision"])
            return self.record_receipt(
                tenant_id=tenant, invitation_id=identifier,
                expected_revision=record["revision"], target_status="IN_FLIGHT",
                verified_source="VERIFIED_WORKER",
                verified_actor_reference=worker,
                receipt_reference=claim_key,
                idempotency_key=claim_key, session=tx,
            )
        except InterviewInvitationError:
            raise
        except PyMongoError as error:
            raise InterviewInvitationError("INVITATION_CLAIM_UNAVAILABLE") from error

    def record_receipt(self, *, tenant_id: str, invitation_id: str,
                       expected_revision: int, target_status: str,
                       verified_source: str, verified_actor_reference: str,
                       receipt_reference: str, idempotency_key: str,
                       session: object) -> dict[str, object]:
        """Persist a verified external/authorized receipt; never verify it here.

        Caller MUST independently verify provider message authenticity and
        routing OR candidate session + identity binding; merely specifying a
        verified_source string is not sufficient. This method has no public
        HTTP exposure and does not grant a worker or candidate any authority.
        """
        tx = _tx(session)
        tenant = _exact(tenant_id, "INVITATION_TENANT_INVALID")
        identifier = _exact(invitation_id, "INVITATION_ID_INVALID")
        if not _ID.fullmatch(identifier):
            raise InterviewInvitationError("INVITATION_ID_INVALID")
        actor = _exact(verified_actor_reference, "INVITATION_RECEIPT_ACTOR_INVALID")
        receipt_ref = _exact(receipt_reference, "INVITATION_RECEIPT_REFERENCE_INVALID")
        key = _exact(idempotency_key, "INVITATION_KEY_INVALID", 160)
        if type(expected_revision) is not int or expected_revision < 1:
            raise InterviewInvitationError("INVITATION_REVISION_INVALID")
        if _PROOF_SOURCE.get(target_status) != verified_source:
            raise InterviewInvitationError("INVITATION_PROOF_CLASS_INVALID")
        digest = _hash({"action": "RECEIPT", "tenant_id": tenant,
                        "invitation_id": identifier, "revision": expected_revision,
                        "target": target_status, "actor": actor,
                        "source": verified_source, "receipt": receipt_ref})
        try:
            prior = self._replay(tenant=tenant, key=key, digest=digest, tx=tx)
            if prior is not None:
                return prior
            current = self.records.find_one({
                "tenant_id": tenant, "invitation_id": identifier,
            }, session=tx)
            if current is None:
                raise InterviewInvitationNotFound("INVITATION_NOT_FOUND")
            if current.get("revision") != expected_revision:
                raise InterviewInvitationConflict("INVITATION_STALE_REVISION")
            if target_status not in _ALLOWED.get(current.get("status"), frozenset()):
                raise InterviewInvitationConflict("INVITATION_STATE_TRANSITION_FORBIDDEN")
            now = _now()
            changed = {"status": target_status, "revision": expected_revision + 1,
                       "updated_at": now}
            if target_status == "PROVIDER_ACCEPTED":
                if not isinstance(receipt_ref, str) or not 4 <= len(receipt_ref) <= 255:
                    raise InterviewInvitationError("INVITATION_PROVIDER_MESSAGE_INVALID")
                changed["provider_message_id"] = receipt_ref
            result = self.records.update_one(
                {"tenant_id": tenant, "invitation_id": identifier,
                 "status": current["status"], "revision": expected_revision},
                {"$set": changed}, session=tx,
            )
            if result.matched_count != 1:
                raise InterviewInvitationConflict("INVITATION_CONCURRENT_CHANGE")
            saved = {**current, **changed}
            return self._event(tenant=tenant, key=key, digest=digest,
                               action=target_status, actor=actor, record=saved,
                               receipt_reference=receipt_ref, tx=tx)
        except InterviewInvitationError:
            raise
        except DuplicateKeyError as error:
            raise InterviewInvitationConflict("INVITATION_RECEIPT_CONFLICT") from error
        except PyMongoError as error:
            raise InterviewInvitationError("INVITATION_RECEIPT_UNAVAILABLE") from error

    def get(self, *, tenant_id: str, invitation_id: str,
            session: object) -> dict[str, object]:
        """Read one exact-tenant source invitation; absence is non-enumerating."""
        tenant = _exact(tenant_id, "INVITATION_TENANT_INVALID")
        identifier = _exact(invitation_id, "INVITATION_ID_INVALID")
        tx = _tx(session)
        try:
            row = self.records.find_one({
                "tenant_id": tenant, "invitation_id": identifier,
            }, session=tx)
            if row is None:
                raise InterviewInvitationNotFound("INVITATION_NOT_FOUND")
            return _public(row)
        except InterviewInvitationError:
            raise
        except PyMongoError as error:
            raise InterviewInvitationError("INVITATION_READ_UNAVAILABLE") from error

    def get_for_revision(self, *, tenant_id: str, interview_id: str,
                         interview_revision: int, session: object) -> dict[str, object] | None:
        """Read an exact interview-revision invitation without status inference."""
        tenant = _exact(tenant_id, "INVITATION_TENANT_INVALID")
        interview = _exact(interview_id, "INVITATION_INTERVIEW_INVALID")
        tx = _tx(session)
        if type(interview_revision) is not int or interview_revision < 1:
            raise InterviewInvitationError("INVITATION_REVISION_INVALID")
        try:
            row = self.records.find_one({
                "tenant_id": tenant, "interview_id": interview,
                "interview_revision": interview_revision,
            }, session=tx)
            return _public(row) if row is not None else None
        except InterviewInvitationError:
            raise
        except PyMongoError as error:
            raise InterviewInvitationError("INVITATION_READ_UNAVAILABLE") from error


# ARTIFACT: tools/eos/saas/hr/interview_invitation_outbox.py
# VERSION: v1.3.0-HR19-EXACT-OUTBOX-CORRELATION
# AUTHORITY BOUNDARY: Trusted EOS worker/portal caller must independently admit receipts.
# TENANT POSTURE: Exact tenant sources, indexes, events and idempotent replay.
# FAIL-CLOSED POSTURE: QUEUED is not sent; no unverified delivery or RSVP.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
