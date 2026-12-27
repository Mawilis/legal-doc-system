"""Authenticated POS procurement commands using existing EOS admission.

TITLE: WILSY OS POS Procurement Service
VERSION: v1.1.1-NORMALIZED-INVENTORY-REFERENCE
AUTHORITY: WILSY OS Core Governance; tenant procurement commands and inventory receipt posting.
EPITOME: Composes POS entitlement/location admission, vendor/product resolution, maker-checker PO and atomic goods receipt.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/billing/pos_procurement_service.py
COLLABORATION / OWNERSHIP: POSWorkspaceService owns tenant entitlement/location admission; VendorRegistry owns vendor identity; retail catalogue owns products; procurement registry owns PO/GRN; inventory registry owns stock.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.1.1-NORMALIZED-INVENTORY-REFERENCE trims scanner whitespace before tenant product ID or GS1 barcode inventory resolution. v1.1.0-POS-PROCUREMENT-SERVICE resolves inventory by product ID or barcode.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No browser-supplied tenant/principal/product description/stock direction; all are server-resolved from authenticated context and canonical registries.
TENANT BOUNDARY: Every command is admitted against authenticated tenant/principal/location and every registry read binds tenant.
AUTHORITY BOUNDARY: Service orchestration only; HTTP layer must enforce exact procurement IAM; vendor and product registries remain source authorities.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement; purchase orders and goods receipts do not pay vendors.
TRANSACTION BOUNDARY: Caller owns one Mongo transaction/session across admission, PO/receipt/progress and inventory ledger.
FAIL-CLOSED DECLARATION: Missing vendor/product, stale revision, invalid location, maker-checker violation, over-receipt and stock conflict reject.

Cashiers do not inherit procurement approval or goods-receipt authority. The
service requires the caller to be independently admitted by EOS and the HTTP
route to require its exact procurement operation permission.
"""
from __future__ import annotations

from typing import Any

from tools.eos.saas.billing.pos_workspace_service import POSWorkspaceService, POSWorkspaceServiceError
from tools.eos.saas.billing.vendor_registry import VendorRegistry, VendorNotFoundError
from tools.eos.saas.billing.pos_retail_catalogue_registry import (
    POSRetailCatalogueRegistry,
    POSRetailCatalogueRegistryError,
)
from tools.eos.saas.billing.pos_procurement_registry import (
    POSProcurementRegistry,
    POSProcurementRegistryError,
)
from tools.eos.saas.billing.pos_inventory_movement_registry import (
    POSInventoryMovementRegistry, POSInventoryMovementRegistryError,
)
from tools.eos.saas.domain.pos_procurement import (
    POSGoodsReceipt,
    POSGoodsReceiptLine,
    POSPurchaseOrder,
    POSPurchaseOrderLine,
    POSPurchaseOrderStatus,
)
from tools.eos.saas.domain.pos_retail_catalogue import POSProductStatus


class POSProcurementServiceError(RuntimeError):
    """Stable authenticated POS procurement service failure."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class POSProcurementService:
    """Authenticated tenant/location procurement command orchestration."""

    __slots__ = (
        "_workspace", "_vendors", "_products", "_orders", "_events",
        "_receipts", "_progress", "_movements", "_positions",
    )

    def __init__(
        self, *, workspace: POSWorkspaceService, vendors: Any, products: Any,
        orders: Any, events: Any, receipts: Any, progress: Any,
        movements: Any, positions: Any,
    ) -> None:
        dependencies = (
            workspace, vendors, products, orders, events, receipts,
            progress, movements, positions,
        )
        if any(value is None for value in dependencies):
            raise POSProcurementServiceError("POS_PROCUREMENT_DEPENDENCIES_REQUIRED")
        self._workspace = workspace
        self._vendors = vendors
        self._products = products
        self._orders = orders
        self._events = events
        self._receipts = receipts
        self._progress = progress
        self._movements = movements
        self._positions = positions

    def _admit(self, tenant_id: str, principal_id: str, location_id: str, session: Any) -> None:
        """Revalidate current POS entitlement and exact active location assignment."""
        try:
            self._workspace._admit(
                tenant_id=tenant_id, principal_id=principal_id,
                location_id=location_id, session=session,
            )
        except POSWorkspaceServiceError as error:
            raise POSProcurementServiceError(error.code) from error

    def create_order(
        self, *, tenant_id: str, principal_id: str, location_id: str,
        purchase_order_id: str, vendor_id: str, currency: str,
        line_inputs: tuple[dict[str, Any], ...], created_at: str,
        idempotency_key: str, session: Any,
    ) -> dict[str, Any]:
        """Create a DRAFT PO using canonical tenant product snapshots."""
        self._admit(tenant_id, principal_id, location_id, session)
        try:
            VendorRegistry.get(tenant_id, vendor_id, self._vendors)
        except VendorNotFoundError as error:
            raise POSProcurementServiceError("POS_PROCUREMENT_VENDOR_NOT_FOUND") from error
        lines: list[POSPurchaseOrderLine] = []
        for item in line_inputs:
            try:
                product = POSRetailCatalogueRegistry.get_product(
                    tenant_id, item["product_id"], self._products, session=session,
                )
            except POSRetailCatalogueRegistryError as error:
                raise POSProcurementServiceError(error.code) from error
            if product.status is not POSProductStatus.ACTIVE:
                raise POSProcurementServiceError("POS_PROCUREMENT_PRODUCT_NOT_ACTIVE")
            if product.base_unit != item["unit"]:
                raise POSProcurementServiceError("POS_PROCUREMENT_PRODUCT_UNIT_MISMATCH")
            lines.append(POSPurchaseOrderLine(
                line_id=item["line_id"],
                product_id=product.product_id,
                product_revision=product.revision,
                sku_snapshot=product.sku,
                description_snapshot=product.name,
                quantity_ordered=item["quantity_ordered"],
                unit_cost_minor=item["unit_cost_minor"],
                unit=product.base_unit,
            ))
        try:
            order = POSPurchaseOrder(
                tenant_id=tenant_id,
                purchase_order_id=purchase_order_id,
                vendor_id=vendor_id,
                receiving_location_id=location_id,
                currency=currency,
                lines=tuple(lines),
                status=POSPurchaseOrderStatus.DRAFT,
                revision=1,
                created_by_principal_id=principal_id,
                created_at=created_at,
            )
            return POSProcurementRegistry.create_order(
                order, idempotency_key, self._orders, self._events,
                self._progress, session=session,
            ).to_dict()
        except (ValueError, TypeError) as error:
            raise POSProcurementServiceError("POS_PROCUREMENT_ORDER_INVALID") from error
        except POSProcurementRegistryError as error:
            raise POSProcurementServiceError(error.code) from error

    def approve_order(
        self, *, tenant_id: str, principal_id: str, location_id: str,
        purchase_order_id: str, expected_revision: int, approved_at: str,
        idempotency_key: str, session: Any,
    ) -> dict[str, Any]:
        """Approve an order only through maker-checker registry transition."""
        self._admit(tenant_id, principal_id, location_id, session)
        try:
            return POSProcurementRegistry.approve_order(
                tenant_id, purchase_order_id, expected_revision, principal_id,
                approved_at, idempotency_key, self._orders, self._events,
                session=session,
            ).to_dict()
        except POSProcurementRegistryError as error:
            raise POSProcurementServiceError(error.code) from error

    def post_goods_receipt(
        self, *, tenant_id: str, principal_id: str, location_id: str,
        purchase_order_id: str, goods_receipt_id: str, received_at: str,
        lines_input: tuple[dict[str, Any], ...], idempotency_key: str,
        session: Any,
    ) -> dict[str, Any]:
        """Post only PO-matched received quantities to immutable inventory ledger."""
        self._admit(tenant_id, principal_id, location_id, session)
        try:
            order = POSProcurementRegistry.get_order(
                tenant_id, purchase_order_id, self._orders, session=session,
            )
            if order.receiving_location_id != location_id:
                raise POSProcurementServiceError("POS_PROCUREMENT_LOCATION_MISMATCH")
            order_lines = {line.line_id: line for line in order.lines}
            receipt_lines: list[POSGoodsReceiptLine] = []
            for item in lines_input:
                ordered = order_lines.get(item["purchase_order_line_id"])
                if ordered is None:
                    raise POSProcurementServiceError("POS_PROCUREMENT_PO_LINE_NOT_FOUND")
                receipt_lines.append(POSGoodsReceiptLine(
                    purchase_order_line_id=ordered.line_id,
                    product_id=ordered.product_id,
                    product_revision=ordered.product_revision,
                    quantity_received=item["quantity_received"],
                    unit=ordered.unit,
                ))
            receipt = POSGoodsReceipt(
                tenant_id=tenant_id,
                goods_receipt_id=goods_receipt_id,
                purchase_order_id=order.purchase_order_id,
                vendor_id=order.vendor_id,
                location_id=location_id,
                received_by_principal_id=principal_id,
                received_at=received_at,
                idempotency_key=idempotency_key,
                lines=tuple(receipt_lines),
            )
            persisted = POSProcurementRegistry.post_goods_receipt(
                receipt, self._orders, self._receipts, self._progress,
                self._events, self._movements, self._positions, session=session,
            )
            return persisted.to_dict()
        except POSProcurementServiceError:
            raise
        except (ValueError, TypeError) as error:
            raise POSProcurementServiceError("POS_PROCUREMENT_RECEIPT_INVALID") from error
        except POSProcurementRegistryError as error:
            raise POSProcurementServiceError(error.code) from error

    def read_inventory(
        self, *, tenant_id: str, principal_id: str, location_id: str,
        product_id: str, session: Any,
    ) -> dict[str, Any]:
        """Read the exact tenant/location on-hand projection after POS admission."""
        self._admit(tenant_id, principal_id, location_id, session)
        try:
            product_reference = product_id.strip()
            try:
                product = POSRetailCatalogueRegistry.get_product(
                    tenant_id, product_reference, self._products, session=session,
                )
            except POSRetailCatalogueRegistryError as lookup_error:
                if lookup_error.code != "POS_RETAIL_PRODUCT_NOT_FOUND":
                    raise
                product = POSRetailCatalogueRegistry.resolve_barcode(
                    tenant_id, product_reference, self._products, session=session,
                )
            return POSInventoryMovementRegistry.read_position(
                tenant_id, location_id, product.product_id, self._positions, session=session,
            )
        except (POSInventoryMovementRegistryError, POSRetailCatalogueRegistryError) as error:
            raise POSProcurementServiceError(error.code) from error


# ARTIFACT: pos_procurement_service.py
# VERSION: v1.1.1-NORMALIZED-INVENTORY-REFERENCE
# AUTHORITY BOUNDARY: Authenticated POS procurement orchestration; no IAM or payment execution.
# TENANT POSTURE: Every command requires exact tenant, principal and location admission.
# FAIL-CLOSED POSTURE: Missing vendor/product, mismatched PO line, maker-checker and over-receipt reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no vendor payment or settlement is executed.
# END OF WILSY OS SOVEREIGN ARTIFACT
