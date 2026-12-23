"""Canonical resolver for product, price and tax evidence on a retail sale line.

TITLE: WILSY OS POS Retail Sale Line Resolver
VERSION: v1.1.0-POS-RETAIL-SALE-LINE-RESOLVER
AUTHORITY: WILSY OS Core Governance; retail sale-line snapshot composition.
EPITOME: Resolve a sale line only from matching tenant product, effective price and jurisdiction tax snapshots.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/domain/pos_retail_sale_line.py
COLLABORATION / OWNERSHIP: Product, price and tax domains own their source facts; this resolver owns cross-snapshot consistency and sale-line arithmetic.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.1.0-POS-RETAIL-SALE-LINE-RESOLVER records the exact scanned product reference (catalogue ID or barcode) alongside the canonical product ID in the immutable sale snapshot.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Product and policy snapshots only; no customer identity or payment secrets.
TENANT BOUNDARY: Product, price and tax snapshots must share the exact tenant; price location and tax jurisdiction are explicit.
AUTHORITY BOUNDARY: Pure snapshot composition only; caller must resolve authoritative location, price book and jurisdiction and enforce EOS admission.
FINANCIAL AUTHORITY BOUNDARY: No payment execution, settlement, inventory movement or accounting posting.
TRANSACTION BOUNDARY: Caller resolves all source snapshots inside its active transaction.
FAIL-CLOSED DECLARATION: Tenant, revision, currency, location, jurisdiction, tax category, tax basis or effective-time mismatch rejects.

This resolver deliberately has no browser input path and performs no source lookup.
The caller supplies already-resolved canonical records from tenant-fenced registries.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha3_512
import json

from tools.eos.saas.domain.pos_retail_catalogue import (
    POSProductStatus,
    POSRetailPriceSnapshot,
    POSRetailProduct,
)
from tools.eos.saas.domain.pos_retail_tax import POSRetailTaxSnapshot


class POSRetailSaleLineResolutionError(ValueError):
    """Stable retail sale-line source mismatch or calculation failure."""


def _fingerprint(value: dict[str, object]) -> str:
    encoded = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")
    return sha3_512(encoded).hexdigest()


@dataclass(frozen=True, slots=True)
class POSRetailSaleLineSnapshot:
    """Sale-line calculation with immutable product, price and tax provenance."""
    tenant_id: str
    location_id: str
    product_id: str
    sku: str
    description: str
    product_revision: int
    price_book_id: str
    price_snapshot_fingerprint: str
    tax_policy_id: str
    tax_policy_revision: int
    jurisdiction_code: str
    tax_snapshot_fingerprint: str
    currency: str
    quantity: int
    configured_unit_price_minor: int
    net_unit_price_minor: int
    tax_per_unit_minor: int
    tax_total_minor: int
    gross_total_minor: int
    product_reference: str | None = None

    def to_dict(self) -> dict[str, object]:
        """Serialize the exact sale-time product/price/tax basis."""
        return {
            "tenant_id": self.tenant_id,
            "location_id": self.location_id,
            "product_id": self.product_id,
            "product_reference": self.product_reference or self.product_id,
            "sku": self.sku,
            "description": self.description,
            "product_revision": self.product_revision,
            "price_book_id": self.price_book_id,
            "price_snapshot_fingerprint": self.price_snapshot_fingerprint,
            "tax_policy_id": self.tax_policy_id,
            "tax_policy_revision": self.tax_policy_revision,
            "jurisdiction_code": self.jurisdiction_code,
            "tax_snapshot_fingerprint": self.tax_snapshot_fingerprint,
            "currency": self.currency,
            "quantity": self.quantity,
            "configured_unit_price_minor": self.configured_unit_price_minor,
            "net_unit_price_minor": self.net_unit_price_minor,
            "tax_per_unit_minor": self.tax_per_unit_minor,
            "tax_total_minor": self.tax_total_minor,
            "gross_total_minor": self.gross_total_minor,
        }


def resolve_pos_retail_sale_line(
    *,
    product: POSRetailProduct,
    price: POSRetailPriceSnapshot,
    tax: POSRetailTaxSnapshot,
    tenant_id: str,
    location_id: str,
    jurisdiction_code: str,
    currency: str,
    quantity: int,
    effective_at: str,
    product_reference: str | None = None,
) -> POSRetailSaleLineSnapshot:
    """Resolve a sale line from three exact source snapshots or reject."""
    if not isinstance(product, POSRetailProduct) or not isinstance(price, POSRetailPriceSnapshot) or not isinstance(tax, POSRetailTaxSnapshot):
        raise POSRetailSaleLineResolutionError("POS_RETAIL_SALE_SOURCE_INVALID")
    if product.status is not POSProductStatus.ACTIVE:
        raise POSRetailSaleLineResolutionError("POS_RETAIL_PRODUCT_NOT_SELLABLE")
    if not all((tenant_id, location_id, jurisdiction_code, currency)):
        raise POSRetailSaleLineResolutionError("POS_RETAIL_SALE_SCOPE_REQUIRED")
    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        raise POSRetailSaleLineResolutionError("POS_RETAIL_SALE_QUANTITY_INVALID")
    if not (
        product.tenant_id == price.tenant_id == tax.tenant_id == tenant_id
        and product.product_id == price.product_id
        and product.revision == price.product_revision
        and product.tax_category_id == tax.tax_category_id
        and tax.jurisdiction_code == jurisdiction_code
        and price.currency == currency
        and price.location_id in (None, location_id)
        and price.tax_inclusive == tax.tax_inclusive
    ):
        raise POSRetailSaleLineResolutionError("POS_RETAIL_SALE_SOURCE_MISMATCH")
    if not price.is_effective_at(effective_at, location_id=location_id):
        raise POSRetailSaleLineResolutionError("POS_RETAIL_PRICE_NOT_EFFECTIVE")
    if not tax.is_effective_at(effective_at):
        raise POSRetailSaleLineResolutionError("POS_RETAIL_TAX_NOT_EFFECTIVE")
    try:
        net_unit, tax_unit, gross_unit = tax.calculate_unit(price.unit_price_minor)
    except ValueError as error:
        raise POSRetailSaleLineResolutionError("POS_RETAIL_TAX_CALCULATION_INVALID") from error
    return POSRetailSaleLineSnapshot(
        tenant_id=tenant_id,
        location_id=location_id,
        product_id=product.product_id,
        product_reference=product_reference or product.product_id,
        sku=product.sku,
        description=product.name,
        product_revision=product.revision,
        price_book_id=price.price_book_id,
        price_snapshot_fingerprint=_fingerprint(price.to_dict()),
        tax_policy_id=tax.tax_policy_id,
        tax_policy_revision=tax.revision,
        jurisdiction_code=tax.jurisdiction_code,
        tax_snapshot_fingerprint=_fingerprint(tax.to_dict()),
        currency=currency,
        quantity=quantity,
        configured_unit_price_minor=price.unit_price_minor,
        net_unit_price_minor=net_unit,
        tax_per_unit_minor=tax_unit,
        tax_total_minor=tax_unit * quantity,
        gross_total_minor=gross_unit * quantity,
    )


# ARTIFACT: pos_retail_sale_line.py
# VERSION: v1.1.0-POS-RETAIL-SALE-LINE-RESOLVER
# AUTHORITY BOUNDARY: Pure source-snapshot composition; no lookup, admission or persistence.
# TENANT POSTURE: Exact tenant, location, jurisdiction, currency and product revision must match.
# FAIL-CLOSED POSTURE: Any source mismatch, stale price/tax or invalid quantity rejects.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment or settlement execution occurs.
# END OF WILSY OS SOVEREIGN ARTIFACT
