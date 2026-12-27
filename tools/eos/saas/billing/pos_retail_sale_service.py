"""Authenticated retail sale creation from canonical product, price and tax snapshots.

TITLE: WILSY OS POS Retail Sale Service
VERSION: v1.3.2-BOUNDED-INVENTORY-IDENTIFIERS
AUTHORITY: WILSY OS Core Governance; retail sale pricing and tax snapshot composition.
EPITOME: Replaces browser-provided prices with tenant product, effective price, location profile and tax policy resolution.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/billing/pos_retail_sale_service.py
COLLABORATION / OWNERSHIP: POSWorkspaceService owns entitlement/location admission; catalogue, location profile and tax registries own source facts; sale registry owns durable commercial sale.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.3.2-BOUNDED-INVENTORY-IDENTIFIERS derives bounded deterministic movement IDs/idempotency keys from SHA-256 so maximum-length sale/product references cannot exceed ledger identifier limits. v1.3.1-NORMALIZED-BARCODE-REFERENCE trims scanner whitespace.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Browser supplies only product identity and quantity; tenant, location, currency, price, tax and product description are server-resolved.
TENANT BOUNDARY: Every product, price, tax and location profile lookup binds exact tenant and location/jurisdiction scope.
AUTHORITY BOUNDARY: Service orchestration only; HTTP layer enforces sale-create IAM and workspace independently enforces POS entitlement/location assignment.
FINANCIAL AUTHORITY BOUNDARY: No payment execution or settlement; Kennel EOS exclusively owns funds movement.
TRANSACTION BOUNDARY: Caller owns one Mongo transaction/session across admission, source snapshot reads and sale persistence.
FAIL-CLOSED DECLARATION: Missing profile/product/price/tax, archived product, currency mismatch, stale revision or snapshot mismatch rejects.

The service never trusts browser price, tax, discount, SKU or description fields.
The resolved sale line retains a canonical JSON snapshot for later audit and replay.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from typing import Any

from tools.eos.saas.billing.pos_workspace_service import (
    POSWorkspaceService, POSWorkspaceServiceError,
)
from tools.eos.saas.billing.pos_commercial_registry import (
    POSSaleRegistry, POSRegistryError,
)
from tools.eos.saas.billing.pos_retail_catalogue_registry import (
    POSRetailCatalogueRegistry, POSRetailCatalogueRegistryError,
)
from tools.eos.saas.billing.pos_retail_tax_registry import (
    POSRetailTaxRegistry, POSRetailTaxRegistryError,
)
from tools.eos.saas.billing.pos_inventory_movement_registry import (
    POSInventoryMovementRegistry, POSInventoryMovementRegistryError,
)
from tools.eos.saas.domain.pos_inventory_movement import (
    POSInventoryMovement, POSInventoryMovementType,
)
from tools.eos.saas.billing.pos_retail_location_profile_registry import (
    POSRetailLocationProfileRegistry, POSRetailLocationProfileRegistryError,
)
from tools.eos.saas.domain.pos_commercial import POSLineItem, POSSale, POSStatus
from tools.eos.saas.domain.pos_retail_catalogue import POSProductStatus
from tools.eos.saas.domain.pos_retail_sale_line import (
    POSRetailSaleLineResolutionError, resolve_pos_retail_sale_line,
)


class POSRetailSaleServiceError(RuntimeError):
    """Stable retail sale source resolution or persistence failure."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class POSRetailSaleService:
    """Tenant/location-admitted retail sale resolver and persistence service."""

    __slots__ = (
        "_workspace", "_products", "_prices", "_taxes", "_profiles", "_sales",
        "_movements", "_positions",
    )

    def __init__(
        self, *, workspace: POSWorkspaceService, products: Any, prices: Any,
        taxes: Any, profiles: Any, sales: Any, movements: Any, positions: Any,
    ) -> None:
        dependencies = (workspace, products, prices, taxes, profiles, sales, movements, positions)
        if any(value is None for value in dependencies):
            raise POSRetailSaleServiceError("POS_RETAIL_SALE_DEPENDENCIES_REQUIRED")
        self._workspace = workspace
        self._products = products
        self._prices = prices
        self._taxes = taxes
        self._profiles = profiles
        self._sales = sales
        self._movements = movements
        self._positions = positions

    def create_sale(
        self, *, tenant_id: str, principal_id: str, location_id: str,
        sale_id: str, line_inputs: tuple[dict[str, Any], ...],
        idempotency_key: str, session: Any, occurred_at: str | None = None,
    ) -> dict[str, Any]:
        """Create a sale from server-resolved price and tax evidence only."""
        try:
            self._workspace._admit(
                tenant_id=tenant_id, principal_id=principal_id,
                location_id=location_id, session=session,
            )
        except POSWorkspaceServiceError as error:
            raise POSRetailSaleServiceError(error.code) from error
        try:
            resolved_products = []
            resolved_references = []
            for item in line_inputs:
                reference = item.get("product_reference") or item.get("product_id") or item.get("barcode")
                if not isinstance(reference, str) or not reference.strip():
                    raise POSRetailSaleServiceError("POS_RETAIL_PRODUCT_REFERENCE_REQUIRED")
                reference = reference.strip()
                resolved_references.append(reference)
                try:
                    product = POSRetailCatalogueRegistry.get_product(
                        tenant_id, reference, self._products, session=session,
                    )
                except POSRetailCatalogueRegistryError as lookup_error:
                    if lookup_error.code != "POS_RETAIL_PRODUCT_NOT_FOUND":
                        raise
                    product = POSRetailCatalogueRegistry.resolve_barcode(
                        tenant_id, reference, self._products, session=session,
                    )
                resolved_products.append(product)
        except POSRetailSaleServiceError:
            raise
        except POSRetailCatalogueRegistryError as error:
            raise POSRetailSaleServiceError(error.code) from error

        existing = self._sales.find_one(
            {
                "tenant_id": tenant_id,
                "location_id": location_id,
                "sale_id": sale_id,
            },
            session=session,
        )
        if existing is not None:
            if existing.get("idempotency_key") != idempotency_key:
                raise POSRetailSaleServiceError("POS_RETAIL_SALE_REPLAY_CONFLICT")
            try:
                existing_command = [
                    {
                        "product_id": json.loads(line["retail_snapshot_json"])["product_id"],
                        "quantity": json.loads(line["retail_snapshot_json"])["quantity"],
                    }
                    for line in existing["lines"]
                ]
            except (KeyError, TypeError, ValueError) as error:
                raise POSRetailSaleServiceError("POS_RETAIL_SALE_REPLAY_EVIDENCE_MISSING") from error
            requested_command = [
                {"product_id": product.product_id, "quantity": item["quantity"]}
                for product, item in zip(resolved_products, line_inputs, strict=True)
            ]
            if existing_command != requested_command:
                raise POSRetailSaleServiceError("POS_RETAIL_SALE_REPLAY_CONFLICT")
            try:
                return POSSaleRegistry.get(
                    tenant_id, location_id, sale_id, self._sales, session=session,
                ).to_dict()
            except POSRegistryError as error:
                raise POSRetailSaleServiceError("POS_RETAIL_SALE_PERSISTED_RECORD_INVALID") from error

        at = occurred_at or datetime.now(timezone.utc).isoformat()
        try:
            profile = POSRetailLocationProfileRegistry.resolve(
                tenant_id, location_id, at, self._profiles, session=session,
            )
            lines: list[POSLineItem] = []
            for item, product, reference in zip(line_inputs, resolved_products, resolved_references, strict=True):
                if product.status is not POSProductStatus.ACTIVE:
                    raise POSRetailSaleServiceError("POS_RETAIL_PRODUCT_NOT_SELLABLE")
                price = POSRetailCatalogueRegistry.resolve_price(
                    tenant_id, product.product_id, profile.price_book_id,
                    profile.currency, at, self._products, self._prices,
                    location_id=location_id, session=session,
                )
                tax = POSRetailTaxRegistry.resolve(
                    tenant_id, profile.jurisdiction_code, product.tax_category_id,
                    at, self._taxes, session=session,
                )
                snapshot = resolve_pos_retail_sale_line(
                    product=product, price=price, tax=tax,
                    tenant_id=tenant_id, location_id=location_id,
                    jurisdiction_code=profile.jurisdiction_code,
                    currency=profile.currency, quantity=item["quantity"],
                    effective_at=at,
                    product_reference=reference,
                )
                snapshot_json = json.dumps(
                    snapshot.to_dict(), sort_keys=True, separators=(",", ":"),
                    ensure_ascii=False,
                )
                lines.append(POSLineItem(
                    product_id=snapshot.product_id,
                    sku=snapshot.sku,
                    description=snapshot.description,
                    quantity=snapshot.quantity,
                    unit_price_minor=snapshot.net_unit_price_minor,
                    discount_minor=0,
                    tax_minor=snapshot.tax_total_minor,
                    currency=snapshot.currency,
                    retail_snapshot_json=snapshot_json,
                ))
            sale = POSSale(
                tenant_id=tenant_id,
                location_id=location_id,
                sale_id=sale_id,
                currency=profile.currency,
                lines=tuple(lines),
                status=POSStatus.COMPLETED_COMMERCIAL,
                idempotency_key=idempotency_key,
            )
            persisted_sale = POSSaleRegistry.create(
                sale, self._sales, session=session,
            )
            stock_requirements: dict[str, tuple[int, str, int]] = {}
            for item, product in zip(line_inputs, resolved_products, strict=True):
                prior = stock_requirements.get(product.product_id)
                stock_requirements[product.product_id] = (
                    (prior[0] if prior else 0) + item["quantity"],
                    product.base_unit,
                    product.revision,
                )
            for product_id, (quantity, unit, revision) in stock_requirements.items():
                movement_digest = hashlib.sha256(
                    f"{tenant_id}:{location_id}:{idempotency_key}:{product_id}".encode("utf-8")
                ).hexdigest()
                movement = POSInventoryMovement(
                    tenant_id=tenant_id,
                    location_id=location_id,
                    movement_id=f"sale-{movement_digest}",
                    product_id=product_id,
                    product_revision=revision,
                    movement_type=POSInventoryMovementType.SALE,
                    quantity=quantity,
                    unit=unit,
                    source_type="POS_SALE",
                    source_id=sale_id,
                    idempotency_key=f"sale-idem-{movement_digest}",
                    occurred_at=at,
                    recorded_by_principal_id=principal_id,
                )
                POSInventoryMovementRegistry.append(
                    movement, self._movements, self._positions, session=session,
                )
            return persisted_sale.to_dict()
        except POSRetailSaleServiceError:
            raise
        except POSRetailCatalogueRegistryError as error:
            raise POSRetailSaleServiceError(error.code) from error
        except POSRetailTaxRegistryError as error:
            raise POSRetailSaleServiceError(error.code) from error
        except POSRetailLocationProfileRegistryError as error:
            raise POSRetailSaleServiceError(error.code) from error
        except POSRetailSaleLineResolutionError as error:
            raise POSRetailSaleServiceError(str(error)) from error
        except POSInventoryMovementRegistryError as error:
            raise POSRetailSaleServiceError(error.code) from error
        except POSRegistryError as error:
            raise POSRetailSaleServiceError("POS_RETAIL_SALE_REPLAY_CONFLICT") from error
        except (KeyError, TypeError, ValueError) as error:
            raise POSRetailSaleServiceError("POS_RETAIL_SALE_INPUT_INVALID") from error


# ARTIFACT: pos_retail_sale_service.py
# VERSION: v1.3.2-BOUNDED-INVENTORY-IDENTIFIERS
# AUTHORITY BOUNDARY: Authenticated retail sale source resolution; no IAM or payment execution.
# TENANT POSTURE: All source registries are queried within exact tenant and location/jurisdiction scope.
# FAIL-CLOSED POSTURE: Missing or mismatched product, price, tax and location configuration rejects.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no funds movement or settlement is asserted.
# END OF WILSY OS SOVEREIGN ARTIFACT
