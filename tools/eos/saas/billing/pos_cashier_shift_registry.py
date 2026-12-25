"""WILSY OS durable cashier-shift and cash-up registry.

TITLE: POS Cashier Shift Registry
VERSION: v1.1.1-CASHIER-SHIFT-REGISTRY
AUTHORITY: WILSY OS Core Governance; durable commercial drawer evidence only.
EPITOME: Tenant/location-scoped cashier shift opening, cash-evidence attachment, closeout and replay reconciliation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/billing/pos_cashier_shift_registry.py
COLLABORATION / OWNERSHIP: POS domain owns immutable shift contracts; authenticated service owns admission and caller transaction; API owns HTTP transport.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.1.1-CASHIER-SHIFT-REGISTRY excludes server-generated opened_at/closed_at timestamps from idempotency fingerprints while preserving cashier, currency, opening float, closing count and actor identity. v1.0.0-CASHIER-SHIFT-REGISTRY introduces durable cashier shift persistence, one-open-shift enforcement, evidence references, closeout replay and corruption detection.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Explicit collections and caller-owned sessions; no credentials, provider secrets or external payment calls.
TENANT BOUNDARY: Every lookup and mutation binds tenant_id, location_id and shift_id; unique indexes preserve scoped identity.
AUTHORITY BOUNDARY: Persistence only; registry never grants cashier, supervisor or closeout permission.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns financial execution and settlement; this registry records physical cash drawer evidence only.
TRANSACTION BOUNDARY: Caller owns Mongo session and transaction; all participating reads and writes receive the same session.
FAIL-CLOSED DECLARATION: Divergent replay, duplicate open shift, stale revision, malformed evidence, corruption and scope mismatch reject.

The registry stores a cashier shift as an immutable domain snapshot plus a
monotonic persistence revision and bounded idempotency metadata. The caller
must verify the source POSCashTender evidence in the same tenant/location
scope and transaction before attaching its reference. The registry does not
infer cash evidence from a sale, refund intent, tender intent or provider state.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from pymongo.errors import DuplicateKeyError, PyMongoError

from tools.eos.saas.domain.pos_commercial import (
    POSCashierShift,
    POSCashierShiftCashEntry,
    POSCashierShiftStatus,
)


COLLECTION = "pos_cashier_shifts"


class POSCashierShiftRegistryError(RuntimeError):
    """Structured persistence failure without cross-tenant existence disclosure."""

    def __init__(self, code: str) -> None:
        """Create a stable machine-readable registry error code."""
        self.code = code
        super().__init__(code)


def _fingerprint(payload: dict[str, Any]) -> str:
    """Fingerprint canonical JSON with SHA3-512 for durable command replay."""
    encoded = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha3_512(encoded).hexdigest()


def _document(shift: POSCashierShift, *, revision: int,
              open_idempotency_key: str, open_command_fingerprint: str,
              close_command: dict[str, Any] | None = None) -> dict[str, Any]:
    """Build the persisted aggregate document without mutating the domain value."""
    return {
        **shift.to_dict(),
        "revision": revision,
        "open_idempotency_key": open_idempotency_key,
        "open_command_fingerprint": open_command_fingerprint,
        "close_command": close_command,
    }


def _hydrate(document: dict[str, Any]) -> POSCashierShift:
    """Hydrate and integrity-check the canonical domain snapshot."""
    try:
        shift = POSCashierShift.from_dict(document)
        revision = document.get("revision")
        if not isinstance(revision, int) or isinstance(revision, bool) or revision < 0:
            raise ValueError("POS_SHIFT_REVISION_INVALID")
        if not document.get("open_idempotency_key"):
            raise ValueError("POS_SHIFT_OPEN_RECEIPT_MISSING")
        if len(document.get("open_command_fingerprint", "")) != 128:
            raise ValueError("POS_SHIFT_OPEN_FINGERPRINT_INVALID")
        close_command = document.get("close_command")
        if shift.status is POSCashierShiftStatus.OPEN and close_command is not None:
            raise ValueError("POS_SHIFT_OPEN_HAS_CLOSE_RECEIPT")
        if shift.status is POSCashierShiftStatus.CLOSED:
            if not isinstance(close_command, dict):
                raise ValueError("POS_SHIFT_CLOSE_RECEIPT_MISSING")
            if len(close_command.get("fingerprint", "")) != 128:
                raise ValueError("POS_SHIFT_CLOSE_FINGERPRINT_INVALID")
            if close_command.get("idempotency_key") is None:
                raise ValueError("POS_SHIFT_CLOSE_IDEMPOTENCY_MISSING")
        return shift
    except (KeyError, TypeError, ValueError) as error:
        raise POSCashierShiftRegistryError("POS_SHIFT_CORRUPT") from error


class POSCashierShiftRegistry:
    """Persist immutable cashier shifts with tenant-scoped replay protection.

    All methods require explicit collection and optional caller-owned session.
    The registry never starts, commits or aborts a transaction and never
    performs authorization. Callers must verify the authenticated principal,
    active POS entitlement, current location assignment and source cash-tender
    evidence before mutation.
    """

    @staticmethod
    def ensure_indexes(collection: Any) -> None:
        """Create deterministic uniqueness indexes for shifts and cash evidence.

        The partial unique index permits historical closed shifts while
        enforcing one OPEN shift per tenant/location/cashier. Index bootstrap
        belongs to server startup and must complete before route readiness.
        """
        try:
            collection.create_index(
                [("tenant_id", 1), ("location_id", 1), ("shift_id", 1)],
                unique=True, name="uq_pos_shift_identity",
            )
            collection.create_index(
                [("tenant_id", 1), ("location_id", 1), ("open_idempotency_key", 1)],
                unique=True, name="uq_pos_shift_open_idempotency",
            )
            collection.create_index(
                [("tenant_id", 1), ("location_id", 1), ("cashier_principal_id", 1)],
                unique=True, name="uq_pos_one_open_shift_per_cashier_location",
                partialFilterExpression={"status": POSCashierShiftStatus.OPEN.value},
            )
            collection.create_index(
                [("tenant_id", 1), ("location_id", 1), ("cash_entries.evidence_id", 1)],
                unique=True, name="uq_pos_shift_cash_evidence_reference",
                sparse=True,
            )
        except PyMongoError as error:
            raise POSCashierShiftRegistryError("POS_SHIFT_INDEX_BOOTSTRAP_FAILED") from error

    @staticmethod
    def open(shift: POSCashierShift, collection: Any, *,
             idempotency_key: str, session: Any = None) -> POSCashierShift:
        """Persist a new OPEN shift or return an exact tenant-scoped replay.

        The domain value must be OPEN and have no cash entries. A duplicate
        cashier/location open shift or divergent idempotency replay rejects.
        The caller owns the transaction and must independently authorize open.
        """
        if shift.status is not POSCashierShiftStatus.OPEN or shift.cash_entries:
            raise POSCashierShiftRegistryError("POS_SHIFT_OPEN_COMMAND_INVALID")
        if not idempotency_key:
            raise POSCashierShiftRegistryError("POS_SHIFT_IDEMPOTENCY_REQUIRED")
        command_fingerprint = _fingerprint({
            "tenant_id": shift.tenant_id,
            "location_id": shift.location_id,
            "shift_id": shift.shift_id,
            "cashier_principal_id": shift.cashier_principal_id,
            "currency": shift.currency,
            "opening_float_minor": shift.opening_float_minor,
        })
        scope = {
            "tenant_id": shift.tenant_id,
            "location_id": shift.location_id,
        }
        try:
            existing = collection.find_one(
                {**scope, "open_idempotency_key": idempotency_key},
                session=session,
            )
            if existing is not None:
                if existing.get("open_command_fingerprint") != command_fingerprint:
                    raise POSCashierShiftRegistryError("POS_SHIFT_OPEN_REPLAY_CONFLICT")
                return _hydrate(existing)
            document = _document(
                shift, revision=0, open_idempotency_key=idempotency_key,
                open_command_fingerprint=command_fingerprint,
            )
            collection.insert_one(document, session=session)
            return _hydrate(document)
        except POSCashierShiftRegistryError:
            raise
        except DuplicateKeyError as error:
            raise POSCashierShiftRegistryError(
                "POS_SHIFT_ALREADY_OPEN_OR_RETRY_REQUIRED",
            ) from error
        except PyMongoError as error:
            raise POSCashierShiftRegistryError("POS_SHIFT_OPEN_PERSISTENCE_UNAVAILABLE") from error

    @staticmethod
    def get(tenant_id: str, location_id: str, shift_id: str,
            collection: Any, *, session: Any = None) -> POSCashierShift:
        """Read one shift by exact tenant/location identity without disclosure."""
        if not all((tenant_id, location_id, shift_id)):
            raise POSCashierShiftRegistryError("POS_SHIFT_SCOPE_REQUIRED")
        try:
            document = collection.find_one(
                {
                    "tenant_id": tenant_id,
                    "location_id": location_id,
                    "shift_id": shift_id,
                },
                session=session,
            )
        except PyMongoError as error:
            raise POSCashierShiftRegistryError("POS_SHIFT_READ_UNAVAILABLE") from error
        if document is None:
            raise POSCashierShiftRegistryError("POS_SHIFT_NOT_FOUND")
        return _hydrate(document)

    @staticmethod
    def attach_cash_evidence(*, tenant_id: str, location_id: str,
                             shift_id: str, entry: POSCashierShiftCashEntry,
                             collection: Any, session: Any = None) -> POSCashierShift:
        """Attach one already-verified cash-tender reference using revision CAS.

        The service must read the original POSCashTender record, verify its
        tenant/location/sale/operator/fingerprint and bind the evidence to this
        shift in the same caller transaction. Exact evidence replay is safe;
        divergent reuse or a stale concurrent update rejects.
        """
        if (
            entry.tenant_id != tenant_id
            or entry.location_id != location_id
        ):
            raise POSCashierShiftRegistryError("POS_SHIFT_EVIDENCE_SCOPE_MISMATCH")
        try:
            document = collection.find_one(
                {
                    "tenant_id": tenant_id,
                    "location_id": location_id,
                    "shift_id": shift_id,
                },
                session=session,
            )
            if document is None:
                raise POSCashierShiftRegistryError("POS_SHIFT_NOT_FOUND")
            current = _hydrate(document)
            if current.status is not POSCashierShiftStatus.OPEN:
                raise POSCashierShiftRegistryError("POS_SHIFT_NOT_OPEN")
            for existing in current.cash_entries:
                if existing.evidence_id == entry.evidence_id:
                    if existing == entry:
                        return current
                    raise POSCashierShiftRegistryError("POS_SHIFT_EVIDENCE_REPLAY_CONFLICT")
            updated = current.attach_cash_evidence(entry)
            replacement = _document(
                updated, revision=document["revision"] + 1,
                open_idempotency_key=document["open_idempotency_key"],
                open_command_fingerprint=document["open_command_fingerprint"],
            )
            result = collection.replace_one(
                {
                    "tenant_id": tenant_id,
                    "location_id": location_id,
                    "shift_id": shift_id,
                    "status": POSCashierShiftStatus.OPEN.value,
                    "revision": document["revision"],
                },
                replacement,
                session=session,
            )
            if result.matched_count != 1:
                raise POSCashierShiftRegistryError("POS_SHIFT_CONCURRENT_MODIFICATION")
            return updated
        except POSCashierShiftRegistryError:
            raise
        except DuplicateKeyError as error:
            raise POSCashierShiftRegistryError("POS_SHIFT_EVIDENCE_ALREADY_ATTACHED") from error
        except PyMongoError as error:
            raise POSCashierShiftRegistryError("POS_SHIFT_EVIDENCE_PERSISTENCE_UNAVAILABLE") from error

    @staticmethod
    def close(*, tenant_id: str, location_id: str, shift_id: str,
              closed_at: str, closed_by_principal_id: str,
              closing_counted_cash_minor: int, idempotency_key: str,
              collection: Any, session: Any = None) -> POSCashierShift:
        """Close a shift with immutable cash-up evidence and exact replay.

        Closing count is physical cash count supplied by an authorized caller.
        The variance is counted minus expected drawer cash. This operation
        records reconciliation only; it does not move money or settle payments.
        """
        if not idempotency_key:
            raise POSCashierShiftRegistryError("POS_SHIFT_CLOSE_IDEMPOTENCY_REQUIRED")
        try:
            document = collection.find_one(
                {
                    "tenant_id": tenant_id,
                    "location_id": location_id,
                    "shift_id": shift_id,
                },
                session=session,
            )
            if document is None:
                raise POSCashierShiftRegistryError("POS_SHIFT_NOT_FOUND")
            current = _hydrate(document)
            requested_close = {
                "closed_at": closed_at,
                "closed_by_principal_id": closed_by_principal_id,
                "closing_counted_cash_minor": closing_counted_cash_minor,
            }
            close_fingerprint = _fingerprint({
                "tenant_id": tenant_id, "location_id": location_id,
                "shift_id": shift_id,
                "closed_by_principal_id": closed_by_principal_id,
                "closing_counted_cash_minor": closing_counted_cash_minor,
            })
            if current.status is POSCashierShiftStatus.CLOSED:
                receipt = document.get("close_command") or {}
                if (
                    receipt.get("idempotency_key") == idempotency_key
                    and receipt.get("fingerprint") == close_fingerprint
                ):
                    return current
                raise POSCashierShiftRegistryError("POS_SHIFT_ALREADY_CLOSED")
            closed = current.close(
                closed_at=closed_at,
                closed_by_principal_id=closed_by_principal_id,
                closing_counted_cash_minor=closing_counted_cash_minor,
            )
            replacement = _document(
                closed, revision=document["revision"] + 1,
                open_idempotency_key=document["open_idempotency_key"],
                open_command_fingerprint=document["open_command_fingerprint"],
                close_command={
                    "idempotency_key": idempotency_key,
                    "fingerprint": close_fingerprint,
                },
            )
            result = collection.replace_one(
                {
                    "tenant_id": tenant_id,
                    "location_id": location_id,
                    "shift_id": shift_id,
                    "status": POSCashierShiftStatus.OPEN.value,
                    "revision": document["revision"],
                },
                replacement,
                session=session,
            )
            if result.matched_count != 1:
                raise POSCashierShiftRegistryError("POS_SHIFT_CONCURRENT_MODIFICATION")
            return closed
        except POSCashierShiftRegistryError:
            raise
        except DuplicateKeyError as error:
            raise POSCashierShiftRegistryError("POS_SHIFT_CLOSE_REPLAY_CONFLICT") from error
        except (TypeError, ValueError) as error:
            raise POSCashierShiftRegistryError("POS_SHIFT_CLOSE_INVALID") from error
        except PyMongoError as error:
            raise POSCashierShiftRegistryError("POS_SHIFT_CLOSE_PERSISTENCE_UNAVAILABLE") from error


# ARTIFACT: tools/eos/saas/billing/pos_cashier_shift_registry.py
# VERSION: v1.1.1-CASHIER-SHIFT-REGISTRY
# AUTHORITY BOUNDARY: Persistence only; EOS service and IAM authorize all commands.
# TENANT POSTURE: Every operation scopes tenant, location and shift; no cross-tenant disclosure.
# FAIL-CLOSED POSTURE: Unique constraints, replay fingerprints, revision CAS and corruption checks reject ambiguity.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; this registry records drawer evidence only.
# END OF WILSY OS SOVEREIGN ARTIFACT
