"""Canonical purchase-order and goods-receipt lifecycle contracts for POS retail.

TITLE: WILSY OS POS Procurement Domain
VERSION: v1.0.3-POS-PROCUREMENT-DOMAIN
AUTHORITY: WILSY OS Core Governance; retail procurement and receiving semantics.
EPITOME: Vendor-linked purchase orders, maker-checker approval and immutable goods-receipt facts.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/domain/pos_procurement.py
COLLABORATION / OWNERSHIP: Vendor identity remains owned by VendorRegistry; product identity by POS retail catalogue; this domain owns PO/receipt semantics.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.3-POS-PROCUREMENT-DOMAIN validates the description on each PO line rather than reading a nonexistent PO-level field. v1.0.2-POS-PROCUREMENT-DOMAIN repairs escaped newline characters in the source helper declarations. v1.0.1-POS-PROCUREMENT-DOMAIN permits human-readable product descriptions while preserving strict identifiers, approval separation, partial receiving and receipt contracts. v1.0.0-POS-PROCUREMENT-DOMAIN establishes initial purchase-order and receipt contracts.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Business purchasing facts only; no customer identity, payment credentials or bank destination data.
TENANT BOUNDARY: Every PO and receipt is bound to one tenant, vendor and receiving location.
AUTHORITY BOUNDARY: Pure lifecycle contracts; approval authority, vendor validity, product validity and persistence are independently enforced by caller registries and EOS IAM.
FINANCIAL AUTHORITY BOUNDARY: A PO or receipt is not a vendor bill, payment instruction, release authorization or settlement; Kennel EOS exclusively executes funds.
TRANSACTION BOUNDARY: Procurement and inventory persistence must share caller-owned Mongo transaction/session when posting a receipt.
FAIL-CLOSED DECLARATION: Invalid quantities, product revisions, currency, approval provenance, duplicate lines or receipt scope reject.

A purchase order does not increase stock. Only a posted goods receipt creates
physical inventory movements, and those movements must be committed atomically
with receipt evidence and cumulative received-quantity state.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import re
from typing import Any


_IDENTIFIER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,159}$")
_CURRENCY = re.compile(r"^[A-Z]{3}$")


def _identifier(value: str, code: str) -> None:
    if not isinstance(value, str) or not _IDENTIFIER.fullmatch(value):
        raise ValueError(code)


def _required_text(value: str, code: str, *, maximum: int = 500) -> None:
    if not isinstance(value, str) or not value.strip() or len(value) > maximum:
        raise ValueError(code)


def _aware(value: str, code: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(code)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError(code) from error
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(code)
    return parsed


class POSPurchaseOrderStatus(str, Enum):
    """Purchase-order lifecycle, separate from supplier invoice/payment lifecycle."""
    DRAFT = "DRAFT"
    APPROVED = "APPROVED"
    PARTIALLY_RECEIVED = "PARTIALLY_RECEIVED"
    RECEIVED = "RECEIVED"
    CANCELLED = "CANCELLED"


@dataclass(frozen=True, slots=True)
class POSPurchaseOrderLine:
    """Immutable order-line product and commercial terms snapshot."""
    line_id: str
    product_id: str
    product_revision: int
    sku_snapshot: str
    description_snapshot: str
    quantity_ordered: int
    unit_cost_minor: int
    unit: str

    def __post_init__(self) -> None:
        for value, code in (
            (self.line_id, "POS_PO_LINE_ID_INVALID"),
            (self.product_id, "POS_PO_PRODUCT_ID_INVALID"),
            (self.sku_snapshot, "POS_PO_SKU_REQUIRED"),
            (self.unit, "POS_PO_UNIT_REQUIRED"),
        ):
            _identifier(value, code)
        _required_text(self.description_snapshot, "POS_PO_DESCRIPTION_REQUIRED")
        if (
            not isinstance(self.product_revision, int)
            or isinstance(self.product_revision, bool)
            or self.product_revision < 1
        ):
            raise ValueError("POS_PO_PRODUCT_REVISION_INVALID")
        if (
            not isinstance(self.quantity_ordered, int)
            or isinstance(self.quantity_ordered, bool)
            or self.quantity_ordered <= 0
        ):
            raise ValueError("POS_PO_QUANTITY_INVALID")
        if (
            not isinstance(self.unit_cost_minor, int)
            or isinstance(self.unit_cost_minor, bool)
            or self.unit_cost_minor < 0
        ):
            raise ValueError("POS_PO_UNIT_COST_INVALID")

    def to_dict(self) -> dict[str, Any]:
        """Serialize immutable product and commercial terms for the PO."""
        return {
            "line_id": self.line_id,
            "product_id": self.product_id,
            "product_revision": self.product_revision,
            "sku_snapshot": self.sku_snapshot,
            "description_snapshot": self.description_snapshot,
            "quantity_ordered": self.quantity_ordered,
            "unit_cost_minor": self.unit_cost_minor,
            "unit": self.unit,
        }


@dataclass(frozen=True, slots=True)
class POSPurchaseOrder:
    """Tenant-scoped purchase order with immutable lines and approval provenance."""
    tenant_id: str
    purchase_order_id: str
    vendor_id: str
    receiving_location_id: str
    currency: str
    lines: tuple[POSPurchaseOrderLine, ...]
    status: POSPurchaseOrderStatus
    revision: int
    created_by_principal_id: str
    created_at: str
    approved_by_principal_id: str | None = None
    approved_at: str | None = None
    cancelled_by_principal_id: str | None = None
    cancelled_at: str | None = None

    def __post_init__(self) -> None:
        for value, code in (
            (self.tenant_id, "POS_PO_TENANT_REQUIRED"),
            (self.purchase_order_id, "POS_PO_ID_INVALID"),
            (self.vendor_id, "POS_PO_VENDOR_REQUIRED"),
            (self.receiving_location_id, "POS_PO_LOCATION_REQUIRED"),
            (self.created_by_principal_id, "POS_PO_CREATOR_REQUIRED"),
        ):
            _identifier(value, code)
        if not isinstance(self.currency, str) or not _CURRENCY.fullmatch(self.currency):
            raise ValueError("POS_PO_CURRENCY_INVALID")
        if not isinstance(self.lines, tuple) or not self.lines or any(
            not isinstance(line, POSPurchaseOrderLine) for line in self.lines
        ):
            raise ValueError("POS_PO_LINES_INVALID")
        line_ids = [line.line_id for line in self.lines]
        if len(line_ids) != len(set(line_ids)):
            raise ValueError("POS_PO_DUPLICATE_LINE")
        if (
            not isinstance(self.revision, int)
            or isinstance(self.revision, bool)
            or self.revision < 1
        ):
            raise ValueError("POS_PO_REVISION_INVALID")
        if not isinstance(self.status, POSPurchaseOrderStatus):
            raise ValueError("POS_PO_STATUS_INVALID")
        _aware(self.created_at, "POS_PO_CREATED_AT_INVALID")
        if self.status in {
            POSPurchaseOrderStatus.APPROVED,
            POSPurchaseOrderStatus.PARTIALLY_RECEIVED,
            POSPurchaseOrderStatus.RECEIVED,
        }:
            _identifier(self.approved_by_principal_id or "", "POS_PO_APPROVER_REQUIRED")
            _aware(self.approved_at or "", "POS_PO_APPROVED_AT_REQUIRED")
            if self.approved_by_principal_id == self.created_by_principal_id:
                raise ValueError("POS_PO_MAKER_CHECKER_SEPARATION_REQUIRED")
        if self.status is POSPurchaseOrderStatus.CANCELLED:
            _identifier(self.cancelled_by_principal_id or "", "POS_PO_CANCELLER_REQUIRED")
            _aware(self.cancelled_at or "", "POS_PO_CANCELLED_AT_REQUIRED")
            if self.cancelled_by_principal_id == self.created_by_principal_id:
                raise ValueError("POS_PO_CANCEL_MAKER_CHECKER_SEPARATION_REQUIRED")

    @property
    def ordered_total_minor(self) -> int:
        """Return the PO's exact line extension total in currency minor units."""
        return sum(line.quantity_ordered * line.unit_cost_minor for line in self.lines)

    def to_dict(self) -> dict[str, Any]:
        """Serialize PO lifecycle and immutable commercial line snapshots."""
        return {
            "tenant_id": self.tenant_id,
            "purchase_order_id": self.purchase_order_id,
            "vendor_id": self.vendor_id,
            "receiving_location_id": self.receiving_location_id,
            "currency": self.currency,
            "lines": [line.to_dict() for line in self.lines],
            "status": self.status.value,
            "revision": self.revision,
            "created_by_principal_id": self.created_by_principal_id,
            "created_at": self.created_at,
            "approved_by_principal_id": self.approved_by_principal_id,
            "approved_at": self.approved_at,
            "cancelled_by_principal_id": self.cancelled_by_principal_id,
            "cancelled_at": self.cancelled_at,
            "ordered_total_minor": self.ordered_total_minor,
        }


@dataclass(frozen=True, slots=True)
class POSGoodsReceiptLine:
    """Immutable received quantity tied to one exact PO line and product revision."""
    purchase_order_line_id: str
    product_id: str
    product_revision: int
    quantity_received: int
    unit: str

    def __post_init__(self) -> None:
        for value, code in (
            (self.purchase_order_line_id, "POS_GRN_PO_LINE_REQUIRED"),
            (self.product_id, "POS_GRN_PRODUCT_REQUIRED"),
            (self.unit, "POS_GRN_UNIT_REQUIRED"),
        ):
            _identifier(value, code)
        if (
            not isinstance(self.product_revision, int)
            or isinstance(self.product_revision, bool)
            or self.product_revision < 1
        ):
            raise ValueError("POS_GRN_PRODUCT_REVISION_INVALID")
        if (
            not isinstance(self.quantity_received, int)
            or isinstance(self.quantity_received, bool)
            or self.quantity_received <= 0
        ):
            raise ValueError("POS_GRN_QUANTITY_INVALID")

    def to_dict(self) -> dict[str, Any]:
        """Serialize the exact received quantity and PO/product linkage."""
        return {
            "purchase_order_line_id": self.purchase_order_line_id,
            "product_id": self.product_id,
            "product_revision": self.product_revision,
            "quantity_received": self.quantity_received,
            "unit": self.unit,
        }


@dataclass(frozen=True, slots=True)
class POSGoodsReceipt:
    """Immutable posted receipt event; does not represent invoice/payment settlement."""
    tenant_id: str
    goods_receipt_id: str
    purchase_order_id: str
    vendor_id: str
    location_id: str
    received_by_principal_id: str
    received_at: str
    idempotency_key: str
    lines: tuple[POSGoodsReceiptLine, ...]

    def __post_init__(self) -> None:
        for value, code in (
            (self.tenant_id, "POS_GRN_TENANT_REQUIRED"),
            (self.goods_receipt_id, "POS_GRN_ID_INVALID"),
            (self.purchase_order_id, "POS_GRN_PO_REQUIRED"),
            (self.vendor_id, "POS_GRN_VENDOR_REQUIRED"),
            (self.location_id, "POS_GRN_LOCATION_REQUIRED"),
            (self.received_by_principal_id, "POS_GRN_RECEIVER_REQUIRED"),
            (self.idempotency_key, "POS_GRN_IDEMPOTENCY_REQUIRED"),
        ):
            _identifier(value, code)
        _aware(self.received_at, "POS_GRN_RECEIVED_AT_INVALID")
        if not isinstance(self.lines, tuple) or not self.lines or any(
            not isinstance(line, POSGoodsReceiptLine) for line in self.lines
        ):
            raise ValueError("POS_GRN_LINES_INVALID")
        line_ids = [line.purchase_order_line_id for line in self.lines]
        if len(line_ids) != len(set(line_ids)):
            raise ValueError("POS_GRN_DUPLICATE_PO_LINE")

    def to_dict(self) -> dict[str, Any]:
        """Serialize immutable receipt provenance and received quantities."""
        return {
            "tenant_id": self.tenant_id,
            "goods_receipt_id": self.goods_receipt_id,
            "purchase_order_id": self.purchase_order_id,
            "vendor_id": self.vendor_id,
            "location_id": self.location_id,
            "received_by_principal_id": self.received_by_principal_id,
            "received_at": self.received_at,
            "idempotency_key": self.idempotency_key,
            "lines": [line.to_dict() for line in self.lines],
        }


# ARTIFACT: pos_procurement.py
# VERSION: v1.0.3-POS-PROCUREMENT-DOMAIN
# AUTHORITY BOUNDARY: Purchase-order and goods-receipt lifecycle semantics only.
# TENANT POSTURE: Every order and receipt binds tenant, vendor and receiving location.
# FAIL-CLOSED POSTURE: Invalid source lines, approval provenance, maker-checker and receipt scope reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; purchase/receipt never executes or settles funds.
# END OF WILSY OS SOVEREIGN ARTIFACT
