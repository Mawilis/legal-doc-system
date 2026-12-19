"""Tenant-scoped purchase-order and goods-receipt persistence.

TITLE: WILSY OS POS Procurement Registry
VERSION: v1.0.3-POS-PROCUREMENT-REGISTRY
AUTHORITY: WILSY OS Core Governance; procurement lifecycle persistence.
EPITOME: Maker-checker purchase-order transitions and atomic goods receipt to inventory ledger.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/billing/pos_procurement_registry.py
COLLABORATION / OWNERSHIP: VendorRegistry owns vendor identity; retail catalogue owns products; inventory registry owns stock movements; this registry owns PO/GRN lifecycle.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.3-POS-PROCUREMENT-REGISTRY makes exact PO-create and maker-checker approval replays stable while rejecting divergent idempotency reuse. v1.0.2-POS-PROCUREMENT-REGISTRY requires a genuinely active Mongo transaction for every read and mutation. v1.0.1-POS-PROCUREMENT-REGISTRY preserves original creation idempotency evidence across revisions and returns exact PO-create replay without duplicating progress or events. v1.0.0-POS-PROCUREMENT-REGISTRY establishes tenant-fenced PO/GRN and atomic inventory posting.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Business procurement data only; no customer or payment destination data.
TENANT BOUNDARY: All order, event, receipt and received-quantity operations bind tenant_id.
AUTHORITY BOUNDARY: Persistence and lifecycle transition enforcement only; route IAM and entitlement admission remain EOS-owned.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement; receipt never marks an invoice paid.
TRANSACTION BOUNDARY: Every mutation requires caller-owned active Mongo transaction; PO, GRN, progress and inventory ledger commit or roll back together.
FAIL-CLOSED DECLARATION: Stale revision, maker-checker violation, over-receipt, divergent replay, missing product line and inventory conflict reject.

Purchase orders do not increase stock. Only goods-receipt posting emits inventory
movement events, atomically with immutable receipt evidence and PO line progress.
"""
from __future__ import annotations

from dataclasses import replace
from hashlib import sha3_512
import json
from typing import Any

from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from tools.eos.saas.domain.pos_procurement import (
    POSGoodsReceipt,
    POSGoodsReceiptLine,
    POSPurchaseOrder,
    POSPurchaseOrderLine,
    POSPurchaseOrderStatus,
)
from tools.eos.saas.domain.pos_inventory_movement import (
    POSInventoryMovement,
    POSInventoryMovementType,
)
from tools.eos.saas.billing.pos_inventory_movement_registry import (
    POSInventoryMovementRegistry,
    POSInventoryMovementRegistryError,
)


class POSProcurementRegistryError(RuntimeError):
    """Stable purchase-order and goods-receipt persistence failure."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class POSProcurementRegistry:
    """Tenant-fenced PO/GRN registry; caller owns authorization and transactions."""

    @staticmethod
    def ensure_indexes(orders: Any, events: Any, receipts: Any, progress: Any) -> None:
        """Create deterministic tenant-scoped PO, event, receipt and progress indexes."""
        orders.create_index(
            [("tenant_id", 1), ("purchase_order_id", 1)],
            unique=True, name="uq_pos_purchase_order",
        )
        orders.create_index(
            [("tenant_id", 1), ("create_idempotency_key", 1)],
            unique=True, name="uq_pos_purchase_order_create_idempotency",
        )
        orders.create_index(
            [("tenant_id", 1), ("vendor_id", 1), ("status", 1)],
            name="ix_pos_purchase_order_vendor_status",
        )
        events.create_index(
            [("tenant_id", 1), ("purchase_order_id", 1), ("event_id", 1)],
            unique=True, name="uq_pos_purchase_order_event",
        )
        events.create_index(
            [("tenant_id", 1), ("idempotency_key", 1)],
            unique=True, name="uq_pos_purchase_order_event_idempotency",
        )
        receipts.create_index(
            [("tenant_id", 1), ("goods_receipt_id", 1)],
            unique=True, name="uq_pos_goods_receipt",
        )
        receipts.create_index(
            [("tenant_id", 1), ("idempotency_key", 1)],
            unique=True, name="uq_pos_goods_receipt_idempotency",
        )
        progress.create_index(
            [("tenant_id", 1), ("purchase_order_id", 1), ("line_id", 1)],
            unique=True, name="uq_pos_purchase_order_line_progress",
        )

    @staticmethod
    def _fingerprint(value: dict[str, Any]) -> str:
        encoded = json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        ).encode("utf-8")
        return sha3_512(encoded).hexdigest()

    @staticmethod
    def _require_session(session: Any) -> None:
        if (
            session is None
            or not callable(getattr(session, "with_transaction", None))
            or getattr(session, "has_ended", True)
            or getattr(session, "in_transaction", False) is not True
        ):
            raise POSProcurementRegistryError("POS_PROCUREMENT_ACTIVE_TRANSACTION_REQUIRED")

    @staticmethod
    def _order_from_document(document: dict[str, Any]) -> POSPurchaseOrder:
        try:
            order = POSPurchaseOrder(
                tenant_id=document["tenant_id"],
                purchase_order_id=document["purchase_order_id"],
                vendor_id=document["vendor_id"],
                receiving_location_id=document["receiving_location_id"],
                currency=document["currency"],
                lines=tuple(POSPurchaseOrderLine(**line) for line in document["lines"]),
                status=POSPurchaseOrderStatus(document["status"]),
                revision=document["revision"],
                created_by_principal_id=document["created_by_principal_id"],
                created_at=document["created_at"],
                approved_by_principal_id=document.get("approved_by_principal_id"),
                approved_at=document.get("approved_at"),
                cancelled_by_principal_id=document.get("cancelled_by_principal_id"),
                cancelled_at=document.get("cancelled_at"),
            )
        except (KeyError, TypeError, ValueError) as error:
            raise POSProcurementRegistryError("POS_PROCUREMENT_ORDER_CORRUPT") from error
        if document.get("fingerprint") != POSProcurementRegistry._fingerprint(order.to_dict()):
            raise POSProcurementRegistryError("POS_PROCUREMENT_ORDER_CORRUPT")
        return order

    @staticmethod
    def _receipt_from_document(document: dict[str, Any]) -> POSGoodsReceipt:
        try:
            receipt = POSGoodsReceipt(
                tenant_id=document["tenant_id"],
                goods_receipt_id=document["goods_receipt_id"],
                purchase_order_id=document["purchase_order_id"],
                vendor_id=document["vendor_id"],
                location_id=document["location_id"],
                received_by_principal_id=document["received_by_principal_id"],
                received_at=document["received_at"],
                idempotency_key=document["idempotency_key"],
                lines=tuple(POSGoodsReceiptLine(**line) for line in document["lines"]),
            )
        except (KeyError, TypeError, ValueError) as error:
            raise POSProcurementRegistryError("POS_PROCUREMENT_RECEIPT_CORRUPT") from error
        if document.get("fingerprint") != POSProcurementRegistry._fingerprint(receipt.to_dict()):
            raise POSProcurementRegistryError("POS_PROCUREMENT_RECEIPT_CORRUPT")
        return receipt

    @staticmethod
    def _creation_metadata(order: POSPurchaseOrder, orders: Any, session: Any) -> dict[str, Any]:
        """Preserve immutable creation idempotency evidence across lifecycle revisions."""
        document = orders.find_one(
            {"tenant_id": order.tenant_id, "purchase_order_id": order.purchase_order_id},
            {"create_idempotency_key": 1, "create_fingerprint": 1}, session=session,
        )
        if (document is None or not document.get("create_idempotency_key")
                or not document.get("create_fingerprint")):
            raise POSProcurementRegistryError("POS_PROCUREMENT_CREATE_EVIDENCE_MISSING")
        return {
            "create_idempotency_key": document["create_idempotency_key"],
            "create_fingerprint": document["create_fingerprint"],
        }

    @staticmethod
    def _append_event(
        *, tenant_id: str, purchase_order_id: str, event_id: str,
        event_type: str, revision: int, idempotency_key: str,
        actor_id: str, occurred_at: str, payload: dict[str, Any],
        events: Any, session: Any,
    ) -> None:
        event = {
            "tenant_id": tenant_id,
            "purchase_order_id": purchase_order_id,
            "event_id": event_id,
            "event_type": event_type,
            "revision": revision,
            "idempotency_key": idempotency_key,
            "actor_id": actor_id,
            "occurred_at": occurred_at,
            "payload": payload,
        }
        event["fingerprint"] = POSProcurementRegistry._fingerprint(event)
        try:
            events.insert_one(event, session=session)
        except DuplicateKeyError as error:
            raise POSProcurementRegistryError("POS_PROCUREMENT_EVENT_CONFLICT") from error

    @staticmethod
    def create_order(
        order: POSPurchaseOrder, idempotency_key: str, orders: Any,
        events: Any, progress: Any, *, session: Any,
    ) -> POSPurchaseOrder:
        """Create one DRAFT order and initialize per-line receipt progress."""
        POSProcurementRegistry._require_session(session)
        if order.status is not POSPurchaseOrderStatus.DRAFT or order.revision != 1:
            raise POSProcurementRegistryError("POS_PROCUREMENT_INITIAL_ORDER_INVALID")
        existing = orders.find_one(
            {"tenant_id": order.tenant_id, "purchase_order_id": order.purchase_order_id},
            session=session,
        )
        if existing is not None:
            persisted = POSProcurementRegistry._order_from_document(existing)
            expected_create = POSProcurementRegistry._fingerprint({
                "order": order.to_dict(), "idempotency_key": idempotency_key,
            })
            if (existing.get("create_idempotency_key") != idempotency_key
                    or existing.get("create_fingerprint") != expected_create):
                raise POSProcurementRegistryError("POS_PROCUREMENT_ORDER_REPLAY_CONFLICT")
            return persisted
        payload = order.to_dict()
        payload["fingerprint"] = POSProcurementRegistry._fingerprint(order.to_dict())
        payload["create_idempotency_key"] = idempotency_key
        payload["create_fingerprint"] = POSProcurementRegistry._fingerprint({
            "order": order.to_dict(), "idempotency_key": idempotency_key,
        })
        try:
            orders.insert_one(payload, session=session)
            for line in order.lines:
                progress.insert_one({
                    "tenant_id": order.tenant_id,
                    "purchase_order_id": order.purchase_order_id,
                    "line_id": line.line_id,
                    "product_id": line.product_id,
                    "product_revision": line.product_revision,
                    "quantity_ordered": line.quantity_ordered,
                    "quantity_received": 0,
                    "unit": line.unit,
                    "version": 0,
                }, session=session)
        except DuplicateKeyError as error:
            raise POSProcurementRegistryError("POS_PROCUREMENT_ORDER_IDENTITY_CONFLICT") from error
        POSProcurementRegistry._append_event(
            tenant_id=order.tenant_id, purchase_order_id=order.purchase_order_id,
            event_id=f"{order.purchase_order_id}:created", event_type="CREATED",
            revision=1, idempotency_key=idempotency_key,
            actor_id=order.created_by_principal_id, occurred_at=order.created_at,
            payload=order.to_dict(), events=events, session=session,
        )
        return order

    @staticmethod
    def get_order(
        tenant_id: str, purchase_order_id: str, orders: Any, *, session: Any,
    ) -> POSPurchaseOrder:
        """Read and fingerprint-verify one exact tenant purchase order."""
        POSProcurementRegistry._require_session(session)
        document = orders.find_one(
            {"tenant_id": tenant_id, "purchase_order_id": purchase_order_id},
            session=session,
        )
        if document is None:
            raise POSProcurementRegistryError("POS_PROCUREMENT_ORDER_NOT_FOUND")
        return POSProcurementRegistry._order_from_document(document)

    @staticmethod
    def approve_order(
        tenant_id: str, purchase_order_id: str, expected_revision: int,
        approver_id: str, approved_at: str, idempotency_key: str,
        orders: Any, events: Any, *, session: Any,
    ) -> POSPurchaseOrder:
        """Approve a DRAFT order with mandatory maker-checker separation."""
        POSProcurementRegistry._require_session(session)
        existing_event = events.find_one(
            {"tenant_id": tenant_id, "idempotency_key": idempotency_key},
            session=session,
        )
        if existing_event is not None:
            event_payload = {
                key: value for key, value in existing_event.items()
                if key not in {"_id", "fingerprint"}
            }
            if (
                existing_event.get("purchase_order_id") != purchase_order_id
                or existing_event.get("event_type") != "APPROVED"
                or existing_event.get("actor_id") != approver_id
                or existing_event.get("revision") != expected_revision + 1
                or existing_event.get("occurred_at") != approved_at
                or existing_event.get("fingerprint") != POSProcurementRegistry._fingerprint(event_payload)
            ):
                raise POSProcurementRegistryError("POS_PROCUREMENT_APPROVAL_REPLAY_CONFLICT")
            return POSProcurementRegistry.get_order(
                tenant_id, purchase_order_id, orders, session=session,
            )
        order = POSProcurementRegistry.get_order(
            tenant_id, purchase_order_id, orders, session=session,
        )
        if order.revision != expected_revision:
            raise POSProcurementRegistryError("POS_PROCUREMENT_REVISION_CONFLICT")
        if order.status is not POSPurchaseOrderStatus.DRAFT:
            raise POSProcurementRegistryError("POS_PROCUREMENT_ORDER_NOT_APPROVABLE")
        try:
            updated = replace(
                order, status=POSPurchaseOrderStatus.APPROVED,
                revision=order.revision + 1,
                approved_by_principal_id=approver_id, approved_at=approved_at,
            )
        except ValueError as error:
            raise POSProcurementRegistryError(str(error)) from error
        payload = updated.to_dict()
        payload["fingerprint"] = POSProcurementRegistry._fingerprint(updated.to_dict())
        result = orders.replace_one(
            {"tenant_id": tenant_id, "purchase_order_id": purchase_order_id,
             "revision": expected_revision},
            {**payload, **POSProcurementRegistry._creation_metadata(order, orders, session)},
            session=session,
        )
        if result.modified_count != 1:
            raise POSProcurementRegistryError("POS_PROCUREMENT_REVISION_CONFLICT")
        POSProcurementRegistry._append_event(
            tenant_id=tenant_id, purchase_order_id=purchase_order_id,
            event_id=f"{purchase_order_id}:revision:{updated.revision}",
            event_type="APPROVED", revision=updated.revision,
            idempotency_key=idempotency_key, actor_id=approver_id,
            occurred_at=approved_at, payload=updated.to_dict(),
            events=events, session=session,
        )
        return updated

    @staticmethod
    def post_goods_receipt(
        receipt: POSGoodsReceipt, orders: Any, receipts: Any, progress: Any,
        events: Any, movements: Any, positions: Any, *, session: Any,
    ) -> POSGoodsReceipt:
        """Post a GRN and receipt movements atomically; prevent over-receiving.

        Exact receipt replay returns the original verified record. Every new
        receipt line must match an approved PO line and product revision.
        """
        POSProcurementRegistry._require_session(session)
        replay = receipts.find_one(
            {"tenant_id": receipt.tenant_id, "idempotency_key": receipt.idempotency_key},
            session=session,
        )
        if replay is not None:
            persisted = POSProcurementRegistry._receipt_from_document(replay)
            if persisted.to_dict() != receipt.to_dict():
                raise POSProcurementRegistryError("POS_PROCUREMENT_RECEIPT_REPLAY_CONFLICT")
            return persisted
        order = POSProcurementRegistry.get_order(
            receipt.tenant_id, receipt.purchase_order_id, orders, session=session,
        )
        if (
            order.vendor_id != receipt.vendor_id
            or order.receiving_location_id != receipt.location_id
            or order.status not in {
                POSPurchaseOrderStatus.APPROVED,
                POSPurchaseOrderStatus.PARTIALLY_RECEIVED,
            }
        ):
            raise POSProcurementRegistryError("POS_PROCUREMENT_RECEIPT_SCOPE_OR_STATUS_INVALID")
        lines_by_id = {line.line_id: line for line in order.lines}
        for line in receipt.lines:
            ordered = lines_by_id.get(line.purchase_order_line_id)
            if ordered is None or (
                ordered.product_id != line.product_id
                or ordered.product_revision != line.product_revision
                or ordered.unit != line.unit
            ):
                raise POSProcurementRegistryError("POS_PROCUREMENT_RECEIPT_LINE_MISMATCH")
            updated_progress = progress.find_one_and_update(
                {
                    "tenant_id": receipt.tenant_id,
                    "purchase_order_id": receipt.purchase_order_id,
                    "line_id": line.purchase_order_line_id,
                    "product_id": line.product_id,
                    "product_revision": line.product_revision,
                    "unit": line.unit,
                    "quantity_received": {
                        "$lte": ordered.quantity_ordered - line.quantity_received
                    },
                },
                {
                    "$inc": {
                        "quantity_received": line.quantity_received,
                        "version": 1,
                    }
                },
                upsert=False, return_document=ReturnDocument.AFTER, session=session,
            )
            if updated_progress is None:
                raise POSProcurementRegistryError("POS_PROCUREMENT_OVER_RECEIPT")
            movement = POSInventoryMovement(
                tenant_id=receipt.tenant_id,
                location_id=receipt.location_id,
                movement_id=f"{receipt.goods_receipt_id}:{line.purchase_order_line_id}",
                product_id=line.product_id,
                product_revision=line.product_revision,
                movement_type=POSInventoryMovementType.RECEIPT,
                quantity=line.quantity_received,
                unit=line.unit,
                source_type="GOODS_RECEIPT",
                source_id=receipt.goods_receipt_id,
                idempotency_key=f"{receipt.idempotency_key}:{line.purchase_order_line_id}",
                occurred_at=receipt.received_at,
                recorded_by_principal_id=receipt.received_by_principal_id,
            )
            try:
                POSInventoryMovementRegistry.append(
                    movement, movements, positions, session=session,
                )
            except POSInventoryMovementRegistryError as error:
                raise POSProcurementRegistryError(error.code) from error

        payload = receipt.to_dict()
        payload["fingerprint"] = POSProcurementRegistry._fingerprint(receipt.to_dict())
        try:
            receipts.insert_one(payload, session=session)
        except DuplicateKeyError as error:
            raise POSProcurementRegistryError("POS_PROCUREMENT_RECEIPT_IDENTITY_CONFLICT") from error

        progress_rows = list(progress.find(
            {"tenant_id": receipt.tenant_id, "purchase_order_id": receipt.purchase_order_id},
            session=session,
        ))
        all_received = all(
            row["quantity_received"] == row["quantity_ordered"] for row in progress_rows
        )
        new_status = (
            POSPurchaseOrderStatus.RECEIVED if all_received
            else POSPurchaseOrderStatus.PARTIALLY_RECEIVED
        )
        updated_order = replace(order, status=new_status, revision=order.revision + 1)
        updated_payload = updated_order.to_dict()
        updated_payload["fingerprint"] = POSProcurementRegistry._fingerprint(updated_order.to_dict())
        current = orders.replace_one(
            {"tenant_id": order.tenant_id,
             "purchase_order_id": order.purchase_order_id,
             "revision": order.revision},
            {**updated_payload,
             **POSProcurementRegistry._creation_metadata(order, orders, session)},
            session=session,
        )
        if current.modified_count != 1:
            raise POSProcurementRegistryError("POS_PROCUREMENT_REVISION_CONFLICT")
        POSProcurementRegistry._append_event(
            tenant_id=receipt.tenant_id, purchase_order_id=receipt.purchase_order_id,
            event_id=f"{receipt.goods_receipt_id}:posted", event_type="GOODS_RECEIPT_POSTED",
            revision=updated_order.revision, idempotency_key=receipt.idempotency_key,
            actor_id=receipt.received_by_principal_id, occurred_at=receipt.received_at,
            payload=receipt.to_dict(), events=events, session=session,
        )
        return receipt


# ARTIFACT: pos_procurement_registry.py
# VERSION: v1.0.3-POS-PROCUREMENT-REGISTRY
# AUTHORITY BOUNDARY: Tenant-fenced PO/GRN lifecycle persistence and inventory posting only.
# TENANT POSTURE: Every query and mutation binds exact tenant and purchase-order identity.
# FAIL-CLOSED POSTURE: Stale revisions, over-receipt, divergent replay and inventory conflicts reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment execution or settlement is asserted.
# END OF WILSY OS SOVEREIGN ARTIFACT
