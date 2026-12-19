"""Mongo persistence for tenant-scoped POS retail products and immutable prices.

TITLE: WILSY OS POS Retail Catalogue Registry
VERSION: v1.0.1-POS-RETAIL-CATALOGUE-REGISTRY
AUTHORITY: WILSY OS Core Governance; tenant retail catalogue persistence.
EPITOME: Transaction-bound product, GS1 barcode and append-only price snapshot registry.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/billing/pos_retail_catalogue_registry.py
COLLABORATION / OWNERSHIP: POS retail domain owns validation; this registry owns Mongo persistence and uniqueness; EOS callers own admission and transactions.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.1-POS-RETAIL-CATALOGUE-REGISTRY returns exact immutable price-snapshot replay while rejecting divergent reuse of the same tenant/product/price-book/currency/location/effective-time key. v1.0.0-POS-RETAIL-CATALOGUE-REGISTRY establishes tenant-scoped product, SKU, barcode and immutable effective-dated price persistence.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Every read and write includes tenant_id; no customer or provider secrets are stored.
TENANT BOUNDARY: Unique product, SKU and GTIN constraints are tenant-scoped; price resolution never crosses tenant or location.
AUTHORITY BOUNDARY: Persistence only; no IAM, entitlement, route admission, tax calculation or stock movement authority.
FINANCIAL AUTHORITY BOUNDARY: No payment execution, settlement or accounting posting.
TRANSACTION BOUNDARY: Caller supplies and owns the Mongo session and transaction.
FAIL-CLOSED DECLARATION: Missing product, archived product, stale revision, corrupt record and divergent replay reject.

This registry never accepts browser-provided prices as authoritative. Price snapshots
are appended and resolved against an active product revision in the caller's scope.
"""
from __future__ import annotations

from datetime import datetime
from hashlib import sha3_512
import json
from typing import Any

from pymongo.errors import DuplicateKeyError

from tools.eos.saas.domain.pos_retail_catalogue import (
    POSProductStatus,
    POSRetailBarcode,
    POSRetailPriceSnapshot,
    POSRetailProduct,
)


class POSRetailCatalogueRegistryError(RuntimeError):
    """Stable product and price registry failure."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class POSRetailCatalogueRegistry:
    """Tenant-fenced registry; caller owns transactions and authorization."""

    @staticmethod
    def ensure_indexes(products: Any, prices: Any) -> None:
        """Create tenant-scoped uniqueness and bounded price-resolution indexes."""
        products.create_index(
            [("tenant_id", 1), ("product_id", 1)], unique=True,
            name="uq_pos_retail_product",
        )
        products.create_index(
            [("tenant_id", 1), ("sku", 1)], unique=True,
            name="uq_pos_retail_sku",
        )
        products.create_index(
            [("tenant_id", 1), ("barcodes.value", 1)], unique=True,
            sparse=True, name="uq_pos_retail_gtin",
        )
        prices.create_index(
            [
                ("tenant_id", 1), ("product_id", 1), ("price_book_id", 1),
                ("currency", 1), ("location_scope_key", 1), ("effective_from", 1),
            ],
            unique=True,
            name="uq_pos_retail_price_snapshot",
        )
        prices.create_index(
            [("tenant_id", 1), ("product_id", 1), ("price_book_id", 1), ("currency", 1)],
            name="ix_pos_retail_price_resolution",
        )

    @staticmethod
    def _product_from_document(document: dict[str, Any]) -> POSRetailProduct:
        try:
            product = POSRetailProduct(
                tenant_id=document["tenant_id"],
                product_id=document["product_id"],
                sku=document["sku"],
                name=document["name"],
                base_unit=document["base_unit"],
                tax_category_id=document["tax_category_id"],
                revision=document["revision"],
                status=POSProductStatus(document["status"]),
                barcodes=tuple(
                    POSRetailBarcode(**barcode) for barcode in document.get("barcodes", [])
                ),
            )
        except (KeyError, TypeError, ValueError) as error:
            raise POSRetailCatalogueRegistryError("POS_RETAIL_PRODUCT_CORRUPT") from error
        if document.get("fingerprint") != POSRetailCatalogueRegistry._fingerprint(product.to_dict()):
            raise POSRetailCatalogueRegistryError("POS_RETAIL_PRODUCT_CORRUPT")
        return product

    @staticmethod
    def _price_from_document(document: dict[str, Any]) -> POSRetailPriceSnapshot:
        try:
            snapshot = POSRetailPriceSnapshot(
                tenant_id=document["tenant_id"],
                product_id=document["product_id"],
                product_revision=document["product_revision"],
                price_book_id=document["price_book_id"],
                currency=document["currency"],
                unit_price_minor=document["unit_price_minor"],
                tax_inclusive=document["tax_inclusive"],
                effective_from=document["effective_from"],
                effective_until=document.get("effective_until"),
                location_id=document.get("location_id"),
            )
        except (KeyError, TypeError, ValueError) as error:
            raise POSRetailCatalogueRegistryError("POS_RETAIL_PRICE_CORRUPT") from error
        if (
            document.get("location_scope_key") != (snapshot.location_id or "*")
            or document.get("fingerprint") != POSRetailCatalogueRegistry._fingerprint(snapshot.to_dict())
        ):
            raise POSRetailCatalogueRegistryError("POS_RETAIL_PRICE_CORRUPT")
        return snapshot

    @staticmethod
    def _fingerprint(value: dict[str, Any]) -> str:
        encoded = json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        ).encode("utf-8")
        return sha3_512(encoded).hexdigest()

    @staticmethod
    def create_product(
        product: POSRetailProduct, products: Any, *, session: Any = None,
    ) -> POSRetailProduct:
        """Create one immutable product identity; duplicate SKU/GTIN rejects."""
        if not isinstance(product, POSRetailProduct):
            raise POSRetailCatalogueRegistryError("POS_RETAIL_PRODUCT_INVALID")
        payload = product.to_dict()
        payload["fingerprint"] = POSRetailCatalogueRegistry._fingerprint(product.to_dict())
        try:
            products.insert_one(payload, session=session)
        except DuplicateKeyError as error:
            raise POSRetailCatalogueRegistryError("POS_RETAIL_PRODUCT_IDENTITY_CONFLICT") from error
        return POSRetailCatalogueRegistry.get_product(
            product.tenant_id, product.product_id, products, session=session,
        )

    @staticmethod
    def get_product(
        tenant_id: str, product_id: str, products: Any, *, session: Any = None,
    ) -> POSRetailProduct:
        """Read and fingerprint-verify one exact tenant product."""
        document = products.find_one(
            {"tenant_id": tenant_id, "product_id": product_id}, session=session,
        )
        if document is None:
            raise POSRetailCatalogueRegistryError("POS_RETAIL_PRODUCT_NOT_FOUND")
        return POSRetailCatalogueRegistry._product_from_document(document)

    @staticmethod
    def resolve_barcode(
        tenant_id: str, barcode: str, products: Any, *, session: Any = None,
    ) -> POSRetailProduct:
        """Resolve one GTIN within the exact tenant; never perform global lookup."""
        document = products.find_one(
            {"tenant_id": tenant_id, "barcodes.value": barcode}, session=session,
        )
        if document is None:
            raise POSRetailCatalogueRegistryError("POS_RETAIL_BARCODE_NOT_FOUND")
        product = POSRetailCatalogueRegistry._product_from_document(document)
        if product.status is not POSProductStatus.ACTIVE:
            raise POSRetailCatalogueRegistryError("POS_RETAIL_PRODUCT_NOT_SELLABLE")
        return product

    @staticmethod
    def append_price_snapshot(
        snapshot: POSRetailPriceSnapshot, products: Any, prices: Any, *,
        session: Any = None,
    ) -> POSRetailPriceSnapshot:
        """Append one immutable price snapshot for the active exact product revision."""
        product = POSRetailCatalogueRegistry.get_product(
            snapshot.tenant_id, snapshot.product_id, products, session=session,
        )
        if product.status is not POSProductStatus.ACTIVE:
            raise POSRetailCatalogueRegistryError("POS_RETAIL_PRODUCT_NOT_SELLABLE")
        if product.revision != snapshot.product_revision:
            raise POSRetailCatalogueRegistryError("POS_RETAIL_PRODUCT_REVISION_STALE")
        payload = snapshot.to_dict()
        payload["location_scope_key"] = snapshot.location_id or "*"
        payload["fingerprint"] = POSRetailCatalogueRegistry._fingerprint(snapshot.to_dict())
        try:
            prices.insert_one(payload, session=session)
        except DuplicateKeyError as error:
            existing = prices.find_one(
                {
                    "tenant_id": snapshot.tenant_id,
                    "product_id": snapshot.product_id,
                    "price_book_id": snapshot.price_book_id,
                    "currency": snapshot.currency,
                    "location_scope_key": snapshot.location_id or "*",
                    "effective_from": snapshot.effective_from,
                },
                session=session,
            )
            if existing is not None:
                persisted = POSRetailCatalogueRegistry._price_from_document(existing)
                if persisted.to_dict() == snapshot.to_dict():
                    return persisted
            raise POSRetailCatalogueRegistryError("POS_RETAIL_PRICE_REPLAY_CONFLICT") from error
        return snapshot

    @staticmethod
    def resolve_price(
        tenant_id: str, product_id: str, price_book_id: str, currency: str,
        at: str, products: Any, prices: Any, *, location_id: str | None = None,
        session: Any = None,
    ) -> POSRetailPriceSnapshot:
        """Resolve a current price, preferring exact-location over global price."""
        product = POSRetailCatalogueRegistry.get_product(
            tenant_id, product_id, products, session=session,
        )
        if product.status is not POSProductStatus.ACTIVE:
            raise POSRetailCatalogueRegistryError("POS_RETAIL_PRODUCT_NOT_SELLABLE")
        documents = prices.find(
            {
                "tenant_id": tenant_id,
                "product_id": product_id,
                "price_book_id": price_book_id,
                "currency": currency,
                "product_revision": product.revision,
            },
            session=session,
        )
        candidates: list[POSRetailPriceSnapshot] = []
        for document in documents:
            snapshot = POSRetailCatalogueRegistry._price_from_document(document)
            if snapshot.is_effective_at(at, location_id=location_id):
                candidates.append(snapshot)
        if not candidates:
            raise POSRetailCatalogueRegistryError("POS_RETAIL_PRICE_NOT_FOUND")
        candidates.sort(
            key=lambda item: (
                item.location_id == location_id and item.location_id is not None,
                datetime.fromisoformat(item.effective_from.replace("Z", "+00:00")),
            ),
            reverse=True,
        )
        return candidates[0]


# ARTIFACT: pos_retail_catalogue_registry.py
# VERSION: v1.0.1-POS-RETAIL-CATALOGUE-REGISTRY
# AUTHORITY BOUNDARY: Tenant-fenced Mongo persistence only; no route admission or stock mutation.
# TENANT POSTURE: Every query binds tenant_id and location-specific prices never cross locations.
# FAIL-CLOSED POSTURE: Corrupt records, duplicate identities, stale product revisions and missing prices reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment or settlement execution occurs here.
# END OF WILSY OS SOVEREIGN ARTIFACT
