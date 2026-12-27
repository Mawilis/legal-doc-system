"""Canonical append-only retail inventory movement contracts.

TITLE: WILSY OS POS Inventory Movement Domain
VERSION: v1.0.1-POS-INVENTORY-MOVEMENT-DOMAIN
AUTHORITY: WILSY OS Core Governance; tenant retail inventory movement semantics.
EPITOME: Signed, source-linked and immutable stock movement facts with deterministic fingerprints.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/domain/pos_inventory_movement.py
COLLABORATION / OWNERSHIP: Retail inventory domain owns movement semantics; registry owns persistence; purchase and POS commands own authorized source events.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.1-POS-INVENTORY-MOVEMENT-DOMAIN requires explicit reasons for stock adjustments. v1.0.0-POS-INVENTORY-MOVEMENT-DOMAIN defines receipt, sale, return, transfer and controlled adjustment stock movement facts.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No customer personal data, credentials, provider data or payment secrets.
TENANT BOUNDARY: Every movement is scoped to one tenant, location and canonical product identity.
AUTHORITY BOUNDARY: Pure immutable domain contract; no authorization, persistence, purchase approval or sale finalization authority.
FINANCIAL AUTHORITY BOUNDARY: No payment execution, settlement, accounting posting or tax remittance authority.
TRANSACTION BOUNDARY: Persistence callers own Mongo sessions and transaction boundaries.
FAIL-CLOSED DECLARATION: Invalid quantity, source, actor, scope, transfer pairing, timestamp or movement identity rejects.

A movement records a physical stock event. It is not inferred from a sale,
tender, refund, purchase order, authorization or settlement state.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import re
from typing import Any


_IDENTIFIER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,159}$")


class POSInventoryMovementType(str, Enum):
    """Physical stock event class and its canonical quantity direction."""
    RECEIPT = "RECEIPT"
    SALE = "SALE"
    CUSTOMER_RETURN = "CUSTOMER_RETURN"
    SUPPLIER_RETURN = "SUPPLIER_RETURN"
    TRANSFER_IN = "TRANSFER_IN"
    TRANSFER_OUT = "TRANSFER_OUT"
    ADJUSTMENT_INCREASE = "ADJUSTMENT_INCREASE"
    ADJUSTMENT_DECREASE = "ADJUSTMENT_DECREASE"


_INCREASE_TYPES = frozenset({
    POSInventoryMovementType.RECEIPT,
    POSInventoryMovementType.CUSTOMER_RETURN,
    POSInventoryMovementType.TRANSFER_IN,
    POSInventoryMovementType.ADJUSTMENT_INCREASE,
})
_DECREASE_TYPES = frozenset({
    POSInventoryMovementType.SALE,
    POSInventoryMovementType.SUPPLIER_RETURN,
    POSInventoryMovementType.TRANSFER_OUT,
    POSInventoryMovementType.ADJUSTMENT_DECREASE,
})


def _identifier(value: str, code: str) -> None:
    if not isinstance(value, str) or not _IDENTIFIER.fullmatch(value):
        raise ValueError(code)


def _timestamp(value: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("POS_INVENTORY_TIMESTAMP_INVALID")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError("POS_INVENTORY_TIMESTAMP_INVALID") from error
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("POS_INVENTORY_TIMESTAMP_INVALID")
    return parsed


@dataclass(frozen=True, slots=True)
class POSInventoryMovement:
    """Immutable physical quantity event for one tenant/location/product."""

    tenant_id: str
    location_id: str
    movement_id: str
    product_id: str
    product_revision: int
    movement_type: POSInventoryMovementType
    quantity: int
    unit: str
    source_type: str
    source_id: str
    idempotency_key: str
    occurred_at: str
    recorded_by_principal_id: str
    reason: str | None = None
    transfer_id: str | None = None

    def __post_init__(self) -> None:
        for value, code in (
            (self.tenant_id, "POS_INVENTORY_TENANT_REQUIRED"),
            (self.location_id, "POS_INVENTORY_LOCATION_REQUIRED"),
            (self.movement_id, "POS_INVENTORY_MOVEMENT_ID_INVALID"),
            (self.product_id, "POS_INVENTORY_PRODUCT_ID_INVALID"),
            (self.unit, "POS_INVENTORY_UNIT_REQUIRED"),
            (self.source_type, "POS_INVENTORY_SOURCE_TYPE_REQUIRED"),
            (self.source_id, "POS_INVENTORY_SOURCE_ID_REQUIRED"),
            (self.idempotency_key, "POS_INVENTORY_IDEMPOTENCY_KEY_REQUIRED"),
            (self.recorded_by_principal_id, "POS_INVENTORY_ACTOR_REQUIRED"),
        ):
            _identifier(value, code)
        if (
            not isinstance(self.product_revision, int)
            or isinstance(self.product_revision, bool)
            or self.product_revision < 1
        ):
            raise ValueError("POS_INVENTORY_PRODUCT_REVISION_INVALID")
        if not isinstance(self.movement_type, POSInventoryMovementType):
            raise ValueError("POS_INVENTORY_MOVEMENT_TYPE_INVALID")
        if not isinstance(self.quantity, int) or isinstance(self.quantity, bool) or self.quantity <= 0:
            raise ValueError("POS_INVENTORY_QUANTITY_INVALID")
        _timestamp(self.occurred_at)
        if self.reason is not None and (
            not isinstance(self.reason, str) or not self.reason.strip() or len(self.reason) > 500
        ):
            raise ValueError("POS_INVENTORY_REASON_INVALID")
        if self.movement_type in {
            POSInventoryMovementType.ADJUSTMENT_INCREASE,
            POSInventoryMovementType.ADJUSTMENT_DECREASE,
        } and self.reason is None:
            raise ValueError("POS_INVENTORY_ADJUSTMENT_REASON_REQUIRED")
        if self.movement_type in {
            POSInventoryMovementType.TRANSFER_IN,
            POSInventoryMovementType.TRANSFER_OUT,
        }:
            _identifier(self.transfer_id or "", "POS_INVENTORY_TRANSFER_ID_REQUIRED")
        elif self.transfer_id is not None:
            raise ValueError("POS_INVENTORY_TRANSFER_ID_UNEXPECTED")

    @property
    def quantity_delta(self) -> int:
        """Return the signed physical quantity delta for this movement."""
        if self.movement_type in _INCREASE_TYPES:
            return self.quantity
        if self.movement_type in _DECREASE_TYPES:
            return -self.quantity
        raise ValueError("POS_INVENTORY_MOVEMENT_DIRECTION_INVALID")

    def to_dict(self) -> dict[str, Any]:
        """Return canonical movement data; derived delta is included in its fingerprint."""
        return {
            "tenant_id": self.tenant_id,
            "location_id": self.location_id,
            "movement_id": self.movement_id,
            "product_id": self.product_id,
            "product_revision": self.product_revision,
            "movement_type": self.movement_type.value,
            "quantity": self.quantity,
            "quantity_delta": self.quantity_delta,
            "unit": self.unit,
            "source_type": self.source_type,
            "source_id": self.source_id,
            "idempotency_key": self.idempotency_key,
            "occurred_at": self.occurred_at,
            "recorded_by_principal_id": self.recorded_by_principal_id,
            "reason": self.reason,
            "transfer_id": self.transfer_id,
        }


# ARTIFACT: pos_inventory_movement.py
# VERSION: v1.0.1-POS-INVENTORY-MOVEMENT-DOMAIN
# AUTHORITY BOUNDARY: Immutable stock-event semantics only; no authorization or persistence.
# TENANT POSTURE: Every movement binds one tenant, location and canonical product.
# FAIL-CLOSED POSTURE: Invalid source, actor, scope, timestamp, quantity or transfer identity rejects.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no financial execution is represented.
# END OF WILSY OS SOVEREIGN ARTIFACT
