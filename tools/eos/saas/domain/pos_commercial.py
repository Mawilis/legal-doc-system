"""WILSY OS canonical POS commercial and cashier-shift domain.

TITLE: POS Commercial and Cashier Shift Domain
VERSION: v1.2.1-RETAIL-SALE-SNAPSHOT
AUTHORITY: Wilsy OS Core Governance; commercial and drawer evidence only.
EPITOME: Tenant/location-scoped sale, tender, return, refund-intent and cashier-shift contracts.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/domain/pos_commercial.py
COLLABORATION / OWNERSHIP: Python EOS POS domain; persistence, IAM and API callers remain separate authorities.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG:
- v1.2.1-RETAIL-SALE-SNAPSHOT adds immutable cashier-shift, cash-evidence reference and cash-up variance contracts.
- v1.0.0-M9 establishes cart, sale, tender-intent, and return contracts.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Immutable value objects; no credentials, provider secrets or inferred execution state.
TENANT BOUNDARY: Every sale, evidence reference and shift binds tenant_id and location_id.
AUTHORITY BOUNDARY: Domain validation only; callers must independently enforce EOS permissions, entitlement and location assignment.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns electronic financial execution; no paid or settled state exists here.
TRANSACTION BOUNDARY: Persistence callers own Mongo sessions and transactions.
FAIL-CLOSED DECLARATION: Invalid identity, arithmetic, chronology, evidence provenance or divergent cash-up rejects.

Cashier-shift cash-up is a commercial drawer reconciliation, not a bank
reconciliation or payment-settlement assertion. Only verified cash-tender
evidence may contribute to expected drawer cash. Refund intents and electronic
tender intents do not change the drawer balance.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import hashlib
import json
import json
from typing import Any


def _canonical_digest(value: dict[str, Any]) -> str:
    """Return deterministic SHA3-512 for a canonical domain payload."""
    encoded = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha3_512(encoded).hexdigest()


def _minor_units(value: Any, code: str) -> None:
    """Require a non-negative integer minor-unit amount; bool is not an integer here."""
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError(code)


def _timestamp(value: str, code: str) -> datetime:
    """Parse an ISO-8601 timestamp and reject naive or malformed timestamps."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(code)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError(code) from error
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(code)
    return parsed


class POSStatus(str, Enum):
    """Canonical commercial sale lifecycle; values do not assert payment."""
    DRAFT = "DRAFT"
    OPEN = "OPEN"
    COMPLETED_COMMERCIAL = "COMPLETED_COMMERCIAL"
    VOIDED = "VOIDED"


class POSTenderType(str, Enum):
    """Commercial tender category; never a provider execution status."""
    CASH = "CASH"
    CARD = "CARD"
    BANK = "BANK"
    WALLET = "WALLET"
    VOUCHER = "VOUCHER"
    STORE_CREDIT = "STORE_CREDIT"


class POSCashierShiftStatus(str, Enum):
    """Cashier shift lifecycle, independent of sale and payment lifecycle."""
    OPEN = "OPEN"
    CLOSED = "CLOSED"


@dataclass(frozen=True)
class POSTenderIntent:
    """Tenant/location-bound tender request; not execution or settlement evidence."""
    tenant_id: str
    location_id: str
    sale_id: str
    tender_type: POSTenderType
    requested_amount_minor: int
    currency: str
    idempotency_key: str

    def __post_init__(self) -> None:
        if (
            not isinstance(self.requested_amount_minor, int)
            or isinstance(self.requested_amount_minor, bool)
            or self.requested_amount_minor <= 0
            or not all((self.tenant_id, self.location_id, self.sale_id,
                        self.idempotency_key, self.currency))
        ):
            raise ValueError("M9_TENDER_INVALID")

    def to_dict(self) -> dict[str, Any]:
        """Serialize commercial tender intent without execution claims."""
        return {**self.__dict__, "tender_type": self.tender_type.value}


@dataclass(frozen=True)
class POSCashTender:
    """Cash tender evidence for one completed sale, before drawer aggregation."""
    tenant_id: str
    location_id: str
    sale_id: str
    currency: str
    amount_due_minor: int
    cash_received_minor: int
    operator_id: str
    recorded_at: str

    def __post_init__(self) -> None:
        if (
            not isinstance(self.amount_due_minor, int)
            or isinstance(self.amount_due_minor, bool)
            or not isinstance(self.cash_received_minor, int)
            or isinstance(self.cash_received_minor, bool)
            or self.cash_received_minor < self.amount_due_minor
            or self.amount_due_minor <= 0
            or not all((self.tenant_id, self.location_id, self.sale_id,
                        self.currency, self.operator_id, self.recorded_at))
        ):
            raise ValueError("M9_CASH_INSUFFICIENT")
        _timestamp(self.recorded_at, "M9_CASH_TIMESTAMP_INVALID")

    @property
    def change_due_minor(self) -> int:
        """Return change due; this is not independent proof that change was handed over."""
        return self.cash_received_minor - self.amount_due_minor

    def to_dict(self) -> dict[str, Any]:
        """Serialize tender evidence and its arithmetic change amount."""
        return {**self.__dict__, "change_due_minor": self.change_due_minor}


@dataclass(frozen=True)
class POSReturnIntent:
    """Bounded return request; it is not proof of stock receipt or refund."""
    tenant_id: str
    location_id: str
    return_id: str
    original_sale_id: str
    sku: str
    quantity: int
    reason: str
    idempotency_key: str

    def __post_init__(self) -> None:
        if (
            not isinstance(self.quantity, int) or isinstance(self.quantity, bool)
            or self.quantity <= 0
            or not all((self.tenant_id, self.location_id, self.return_id,
                        self.original_sale_id, self.sku, self.reason,
                        self.idempotency_key))
        ):
            raise ValueError("M9_RETURN_INVALID")

    def to_dict(self) -> dict[str, Any]:
        """Serialize the immutable return intent."""
        return self.__dict__.copy()


@dataclass(frozen=True)
class POSRefundIntent:
    """Bounded refund request; it is not a cash payout or payment execution."""
    tenant_id: str
    location_id: str
    refund_intent_id: str
    sale_id: str
    amount_minor: int
    currency: str
    basis: str
    idempotency_key: str

    def __post_init__(self) -> None:
        if (
            not isinstance(self.amount_minor, int)
            or isinstance(self.amount_minor, bool)
            or self.amount_minor <= 0
            or not all((self.tenant_id, self.location_id,
                        self.refund_intent_id, self.sale_id, self.basis,
                        self.idempotency_key, self.currency))
        ):
            raise ValueError("M9_REFUND_INVALID")

    def to_dict(self) -> dict[str, Any]:
        """Serialize the immutable refund intent without payout truth."""
        return self.__dict__.copy()


@dataclass(frozen=True)
class POSLineItem:
    """Immutable sale line using integer minor units and one currency."""
    product_id: str
    sku: str
    description: str
    quantity: int
    unit_price_minor: int
    discount_minor: int
    tax_minor: int
    currency: str
    retail_snapshot_json: str | None = None

    def __post_init__(self) -> None:
        integer_values = (
            self.quantity, self.unit_price_minor,
            self.discount_minor, self.tax_minor,
        )
        if any(not isinstance(value, int) or isinstance(value, bool)
               for value in integer_values):
            raise ValueError("M9_INTEGER_REQUIRED")
        if (
            not self.product_id or not self.sku or not self.currency
            or self.quantity <= 0 or self.unit_price_minor < 0
            or self.discount_minor < 0 or self.tax_minor < 0
            or self.discount_minor > self.quantity * self.unit_price_minor
        ):
            raise ValueError("M9_LINE_INVALID")
        if self.retail_snapshot_json is not None:
            try:
                snapshot = json.loads(self.retail_snapshot_json)
            except (TypeError, ValueError) as error:
                raise ValueError("M9_RETAIL_SNAPSHOT_INVALID") from error
            if not isinstance(snapshot, dict) or any(
                snapshot.get(key) != expected for key, expected in (
                    ("product_id", self.product_id), ("sku", self.sku),
                    ("description", self.description), ("quantity", self.quantity),
                    ("currency", self.currency), ("gross_total_minor", self.line_total_minor),
                )
            ):
                raise ValueError("M9_RETAIL_SNAPSHOT_MISMATCH")

    @property
    def line_total_minor(self) -> int:
        """Return line total in currency minor units."""
        return self.quantity * self.unit_price_minor - self.discount_minor + self.tax_minor

    def to_dict(self) -> dict[str, Any]:
        """Serialize the sale-line snapshot."""
        value = {
            "product_id": self.product_id, "sku": self.sku,
            "description": self.description, "quantity": self.quantity,
            "unit_price_minor": self.unit_price_minor,
            "discount_minor": self.discount_minor, "tax_minor": self.tax_minor,
            "currency": self.currency,
        }
        if self.retail_snapshot_json is not None:
            value["retail_snapshot_json"] = self.retail_snapshot_json
        return value


@dataclass(frozen=True)
class POSSale:
    """Immutable commercial sale; completion does not assert tender settlement."""
    tenant_id: str
    location_id: str
    sale_id: str
    currency: str
    lines: tuple[POSLineItem, ...]
    status: POSStatus = POSStatus.DRAFT
    idempotency_key: str = ""

    def __post_init__(self) -> None:
        if (
            not self.tenant_id or not self.location_id or not self.sale_id
            or not self.idempotency_key or not self.lines
        ):
            raise ValueError("M9_IDENTITY_REQUIRED")
        if any(line.currency != self.currency for line in self.lines):
            raise ValueError("M9_MIXED_CURRENCY")

    @property
    def total_minor(self) -> int:
        """Return the immutable sale total in currency minor units."""
        return sum(line.line_total_minor for line in self.lines)

    def to_dict(self) -> dict[str, Any]:
        """Serialize canonical sale fields and integrity fingerprint."""
        return {
            "tenant_id": self.tenant_id, "location_id": self.location_id,
            "sale_id": self.sale_id, "currency": self.currency,
            "lines": [line.to_dict() for line in self.lines],
            "status": self.status.value, "idempotency_key": self.idempotency_key,
            "total_minor": self.total_minor, "fingerprint": self.fingerprint,
        }

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> POSSale:
        """Hydrate a sale from its persisted canonical representation."""
        lines = tuple(POSLineItem(**line) for line in value["lines"])
        return cls(
            value["tenant_id"], value["location_id"], value["sale_id"],
            value["currency"], lines, POSStatus(value["status"]),
            value["idempotency_key"],
        )

    @property
    def fingerprint(self) -> str:
        """Return deterministic SHA3-512 over the semantic sale payload."""
        payload = {
            "tenant_id": self.tenant_id, "location_id": self.location_id,
            "sale_id": self.sale_id, "currency": self.currency,
            "lines": [line.to_dict() for line in self.lines],
            "idempotency_key": self.idempotency_key,
            "total_minor": self.total_minor,
        }
        return _canonical_digest(payload)


@dataclass(frozen=True)
class POSCashierShiftCashEntry:
    """Verified cash-tender reference attached to exactly one cashier shift.

    The reference is not the tender evidence itself. A persistence service must
    resolve evidence_id in the exact tenant/location scope, verify its persisted
    fingerprint and actor, then attach this immutable reference transactionally.
    """
    tenant_id: str
    location_id: str
    currency: str
    evidence_id: str
    sale_id: str
    recorded_by_principal_id: str
    recorded_at: str
    amount_due_minor: int
    cash_received_minor: int
    change_due_minor: int
    evidence_fingerprint: str

    def __post_init__(self) -> None:
        _minor_units(self.amount_due_minor, "POS_SHIFT_ENTRY_AMOUNT_INVALID")
        _minor_units(self.cash_received_minor, "POS_SHIFT_ENTRY_CASH_INVALID")
        _minor_units(self.change_due_minor, "POS_SHIFT_ENTRY_CHANGE_INVALID")
        if (
            not self.tenant_id or not self.location_id or not self.currency
            or not self.evidence_id or not self.sale_id
            or not self.recorded_by_principal_id
            or not self.evidence_fingerprint
            or self.cash_received_minor < self.amount_due_minor
            or self.change_due_minor != self.cash_received_minor - self.amount_due_minor
            or len(self.evidence_fingerprint) != 128
            or any(character not in "0123456789abcdef" for character in self.evidence_fingerprint)
        ):
            raise ValueError("POS_SHIFT_ENTRY_PROVENANCE_INVALID")
        _timestamp(self.recorded_at, "POS_SHIFT_ENTRY_TIMESTAMP_INVALID")

    @property
    def drawer_contribution_minor(self) -> int:
        """Return cash retained after change; never gross cash handed over."""
        return self.cash_received_minor - self.change_due_minor

    def to_dict(self) -> dict[str, Any]:
        """Serialize the evidence reference and verified arithmetic snapshot."""
        return {
            "tenant_id": self.tenant_id, "location_id": self.location_id,
            "currency": self.currency,
            "evidence_id": self.evidence_id, "sale_id": self.sale_id,
            "recorded_by_principal_id": self.recorded_by_principal_id,
            "recorded_at": self.recorded_at,
            "amount_due_minor": self.amount_due_minor,
            "cash_received_minor": self.cash_received_minor,
            "change_due_minor": self.change_due_minor,
            "evidence_fingerprint": self.evidence_fingerprint,
        }


@dataclass(frozen=True)
class POSCashierShift:
    """Immutable cashier shift and cash-up snapshot.

    This value object enforces arithmetic and chronology only. EOS service and
    registry callers must enforce active cashier authority, one-open-shift
    policy, evidence provenance, idempotency, tenant isolation and transaction
    ownership before persisting any transition.
    """
    tenant_id: str
    location_id: str
    shift_id: str
    cashier_principal_id: str
    currency: str
    opened_at: str
    opening_float_minor: int
    cash_entries: tuple[POSCashierShiftCashEntry, ...] = ()
    status: POSCashierShiftStatus = POSCashierShiftStatus.OPEN
    closed_at: str | None = None
    closed_by_principal_id: str | None = None
    closing_counted_cash_minor: int | None = None
    cash_up_fingerprint: str | None = None

    def __post_init__(self) -> None:
        if not all((self.tenant_id, self.location_id, self.shift_id,
                    self.cashier_principal_id, self.currency)):
            raise ValueError("POS_SHIFT_IDENTITY_REQUIRED")
        _minor_units(self.opening_float_minor, "POS_SHIFT_OPENING_FLOAT_INVALID")
        opened = _timestamp(self.opened_at, "POS_SHIFT_OPEN_TIMESTAMP_INVALID")
        seen_evidence: set[str] = set()
        for entry in self.cash_entries:
            if type(entry) is not POSCashierShiftCashEntry:
                raise ValueError("POS_SHIFT_ENTRY_CANONICAL_TYPE_REQUIRED")
            if entry.evidence_id in seen_evidence:
                raise ValueError("POS_SHIFT_DUPLICATE_CASH_EVIDENCE")
            seen_evidence.add(entry.evidence_id)
            if (
                entry.tenant_id != self.tenant_id
                or entry.location_id != self.location_id
                or entry.currency != self.currency
            ):
                raise ValueError("POS_SHIFT_ENTRY_SCOPE_MISMATCH")
            if entry.recorded_by_principal_id != self.cashier_principal_id:
                raise ValueError("POS_SHIFT_CASHIER_MISMATCH")
            occurred = _timestamp(entry.recorded_at, "POS_SHIFT_ENTRY_TIMESTAMP_INVALID")
            if occurred < opened:
                raise ValueError("POS_SHIFT_ENTRY_BEFORE_OPEN")
            if self.closed_at is not None and occurred > _timestamp(
                self.closed_at, "POS_SHIFT_CLOSE_TIMESTAMP_INVALID",
            ):
                raise ValueError("POS_SHIFT_ENTRY_AFTER_CLOSE")
        if self.status is POSCashierShiftStatus.OPEN:
            if any(value is not None for value in (
                self.closed_at, self.closed_by_principal_id,
                self.closing_counted_cash_minor, self.cash_up_fingerprint,
            )):
                raise ValueError("POS_SHIFT_OPEN_HAS_CLOSE_EVIDENCE")
        elif self.status is POSCashierShiftStatus.CLOSED:
            if (
                self.closed_at is None or not self.closed_by_principal_id
                or self.closing_counted_cash_minor is None
                or self.cash_up_fingerprint is None
            ):
                raise ValueError("POS_SHIFT_CLOSE_EVIDENCE_REQUIRED")
            closed = _timestamp(self.closed_at, "POS_SHIFT_CLOSE_TIMESTAMP_INVALID")
            if closed < opened:
                raise ValueError("POS_SHIFT_CLOSE_BEFORE_OPEN")
            _minor_units(self.closing_counted_cash_minor, "POS_SHIFT_COUNT_INVALID")
            if self.cash_up_fingerprint != self._cash_up_digest():
                raise ValueError("POS_SHIFT_CASH_UP_FINGERPRINT_INVALID")
        else:
            raise ValueError("POS_SHIFT_STATUS_INVALID")

    @property
    def expected_drawer_balance_minor(self) -> int:
        """Opening float plus verified cash retained from attached cash tenders."""
        return self.opening_float_minor + sum(
            entry.drawer_contribution_minor for entry in self.cash_entries
        )

    @property
    def closing_variance_minor(self) -> int | None:
        """Counted minus expected cash; negative means a short drawer."""
        if self.status is not POSCashierShiftStatus.CLOSED:
            return None
        assert self.closing_counted_cash_minor is not None
        return self.closing_counted_cash_minor - self.expected_drawer_balance_minor

    def _cash_up_payload(self, closed_at: str, closed_by: str,
                         counted_cash_minor: int) -> dict[str, Any]:
        """Build the exact cash-up semantic payload, excluding its digest."""
        return {
            "tenant_id": self.tenant_id, "location_id": self.location_id,
            "shift_id": self.shift_id, "cashier_principal_id": self.cashier_principal_id,
            "currency": self.currency, "opened_at": self.opened_at,
            "opening_float_minor": self.opening_float_minor,
            "cash_entries": [entry.to_dict() for entry in self.cash_entries],
            "closed_at": closed_at, "closed_by_principal_id": closed_by,
            "closing_counted_cash_minor": counted_cash_minor,
            "expected_drawer_balance_minor": self.expected_drawer_balance_minor,
            "closing_variance_minor": counted_cash_minor - self.expected_drawer_balance_minor,
        }

    def _cash_up_digest(self) -> str:
        """Recompute the closed shift's deterministic cash-up fingerprint."""
        assert self.closed_at is not None
        assert self.closed_by_principal_id is not None
        assert self.closing_counted_cash_minor is not None
        return _canonical_digest(self._cash_up_payload(
            self.closed_at, self.closed_by_principal_id,
            self.closing_counted_cash_minor,
        ))

    def attach_cash_evidence(self, entry: POSCashierShiftCashEntry) -> POSCashierShift:
        """Return a new open-shift snapshot with one verified cash evidence reference.

        The caller must verify the underlying persisted evidence in the same
        tenant/location transaction before invoking and persisting this result.
        """
        if self.status is not POSCashierShiftStatus.OPEN:
            raise ValueError("POS_SHIFT_NOT_OPEN")
        if type(entry) is not POSCashierShiftCashEntry:
            raise ValueError("POS_SHIFT_ENTRY_CANONICAL_TYPE_REQUIRED")
        if any(existing.evidence_id == entry.evidence_id for existing in self.cash_entries):
            raise ValueError("POS_SHIFT_DUPLICATE_CASH_EVIDENCE")
        return POSCashierShift(
            tenant_id=self.tenant_id, location_id=self.location_id,
            shift_id=self.shift_id, cashier_principal_id=self.cashier_principal_id,
            currency=self.currency, opened_at=self.opened_at,
            opening_float_minor=self.opening_float_minor,
            cash_entries=(*self.cash_entries, entry),
        )

    def close(self, *, closed_at: str, closed_by_principal_id: str,
              closing_counted_cash_minor: int) -> POSCashierShift:
        """Return a closed cash-up snapshot; caller must independently authorize close."""
        if self.status is not POSCashierShiftStatus.OPEN:
            raise ValueError("POS_SHIFT_ALREADY_CLOSED")
        if not closed_by_principal_id:
            raise ValueError("POS_SHIFT_CLOSER_REQUIRED")
        _minor_units(closing_counted_cash_minor, "POS_SHIFT_COUNT_INVALID")
        payload = self._cash_up_payload(
            closed_at, closed_by_principal_id, closing_counted_cash_minor,
        )
        digest = _canonical_digest(payload)
        return POSCashierShift(
            tenant_id=self.tenant_id, location_id=self.location_id,
            shift_id=self.shift_id, cashier_principal_id=self.cashier_principal_id,
            currency=self.currency, opened_at=self.opened_at,
            opening_float_minor=self.opening_float_minor,
            cash_entries=self.cash_entries, status=POSCashierShiftStatus.CLOSED,
            closed_at=closed_at, closed_by_principal_id=closed_by_principal_id,
            closing_counted_cash_minor=closing_counted_cash_minor,
            cash_up_fingerprint=digest,
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize the shift and cash-up read model with explicit arithmetic."""
        return {
            "schema": "WILSY-POS-CASHIER-SHIFT/V1",
            "tenant_id": self.tenant_id, "location_id": self.location_id,
            "shift_id": self.shift_id,
            "cashier_principal_id": self.cashier_principal_id,
            "currency": self.currency, "opened_at": self.opened_at,
            "opening_float_minor": self.opening_float_minor,
            "cash_entries": [entry.to_dict() for entry in self.cash_entries],
            "status": self.status.value,
            "expected_drawer_balance_minor": self.expected_drawer_balance_minor,
            "closed_at": self.closed_at,
            "closed_by_principal_id": self.closed_by_principal_id,
            "closing_counted_cash_minor": self.closing_counted_cash_minor,
            "closing_variance_minor": self.closing_variance_minor,
            "cash_up_fingerprint": self.cash_up_fingerprint,
        }

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> POSCashierShift:
        """Hydrate and revalidate a persisted shift and all embedded references."""
        if value.get("schema") != "WILSY-POS-CASHIER-SHIFT/V1":
            raise ValueError("POS_SHIFT_SCHEMA_UNSUPPORTED")
        shift = cls(
            tenant_id=value["tenant_id"], location_id=value["location_id"],
            shift_id=value["shift_id"],
            cashier_principal_id=value["cashier_principal_id"],
            currency=value["currency"], opened_at=value["opened_at"],
            opening_float_minor=value["opening_float_minor"],
            cash_entries=tuple(
                POSCashierShiftCashEntry(**entry)
                for entry in value.get("cash_entries", ())
            ),
            status=POSCashierShiftStatus(value["status"]),
            closed_at=value.get("closed_at"),
            closed_by_principal_id=value.get("closed_by_principal_id"),
            closing_counted_cash_minor=value.get("closing_counted_cash_minor"),
            cash_up_fingerprint=value.get("cash_up_fingerprint"),
        )
        if (
            value.get("expected_drawer_balance_minor") != shift.expected_drawer_balance_minor
            or value.get("closing_variance_minor") != shift.closing_variance_minor
        ):
            raise ValueError("POS_SHIFT_PERSISTED_ARITHMETIC_MISMATCH")
        return shift


# ARTIFACT: tools/eos/saas/domain/pos_commercial.py
# VERSION: v1.2.1-RETAIL-SALE-SNAPSHOT
# AUTHORITY BOUNDARY: Domain validation only; EOS IAM and service authorize all commands.
# TENANT POSTURE: Every aggregate and evidence reference is tenant/location scoped.
# FAIL-CLOSED POSTURE: Invalid arithmetic, chronology, provenance and cash-up fingerprints reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no execution or settlement truth.
# END OF WILSY OS SOVEREIGN ARTIFACT
