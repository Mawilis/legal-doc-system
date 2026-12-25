"""Real Mongo replica-set certificate for the POS retail catalogue registry.

TITLE: POS Retail Catalogue Real Mongo Certificate
VERSION: v1.0.2-POS-RETAIL-STANDARD-CATEGORY
AUTHORITY: Test-only; registry and domain own product/price persistence contracts.
EPITOME: Proves tenant uniqueness, barcode lookup, immutable price resolution and transaction rollback against MongoDB.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_pos_retail_catalogue_real_mongo.py
COLLABORATION / OWNERSHIP: POS retail domain, registry and disposable replica-set certification.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.2-POS-RETAIL-STANDARD-CATEGORY aligns the synthetic product's category identifier with the canonical hyphenated ZA-STANDARD tax-policy code.  gives each catalogue replica-set certificate a fresh UUID database so tenant SKU and product identities cannot leak across tests.  adds isolated real-Mongo tenant, barcode, price and rollback scenarios.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic tenant/product fixtures only; isolated disposable database.
TENANT BOUNDARY: Unique constraints and every lookup are tenant-scoped.
AUTHORITY BOUNDARY: Registry persistence certificate only; no runtime IAM, entitlement or sale admission claim.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
TRANSACTION BOUNDARY: Explicit Mongo session; rollback scenario proves caller-owned transaction behavior.
FAIL-CLOSED DECLARATION: Missing Mongo URI, duplicate identity, corrupt fingerprint and stale product revision fail explicitly.
"""
from __future__ import annotations

import os
import uuid

import pytest
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError

from tools.eos.saas.billing.pos_retail_catalogue_registry import (
    POSRetailCatalogueRegistry,
    POSRetailCatalogueRegistryError,
)
from tools.eos.saas.domain.pos_retail_catalogue import (
    POSProductStatus,
    POSRetailBarcode,
    POSRetailPriceSnapshot,
    POSRetailProduct,
)


URI = os.environ.get("TEST_VENDOR_MONGO_URI", "").strip()


@pytest.fixture
def runtime():
    if not URI:
        raise RuntimeError("TEST_VENDOR_MONGO_URI is required")
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")
    database = client[f"pos_retail_catalogue_{uuid.uuid4().hex}"]
    products, prices = database["products"], database["price_snapshots"]
    POSRetailCatalogueRegistry.ensure_indexes(products, prices)
    yield client, products, prices
    client.drop_database(database.name)
    client.close()


def make_product(tenant="tenant-a", product_id=None, sku="SKU-001", barcode="4006381333931"):
    return POSRetailProduct(
        tenant_id=tenant,
        product_id=product_id or f"product-{uuid.uuid4().hex}",
        sku=sku,
        name="Synthetic Coffee 250g",
        base_unit="EACH",
        tax_category_id="ZA-STANDARD",
        revision=1,
        status=POSProductStatus.ACTIVE,
        barcodes=(POSRetailBarcode(barcode),),
    )


def make_price(product, *, location=None, amount=2599, start="2026-12-01T00:00:00+02:00"):
    return POSRetailPriceSnapshot(
        tenant_id=product.tenant_id,
        product_id=product.product_id,
        product_revision=product.revision,
        price_book_id="retail-default",
        currency="ZAR",
        unit_price_minor=amount,
        tax_inclusive=True,
        effective_from=start,
        location_id=location,
    )


def test_real_mongo_tenant_product_and_barcode_uniqueness(runtime):
    _, products, _ = runtime
    product = make_product()
    POSRetailCatalogueRegistry.create_product(product, products)
    resolved = POSRetailCatalogueRegistry.resolve_barcode(
        product.tenant_id, "4006381333931", products
    )
    assert resolved == product
    with pytest.raises(POSRetailCatalogueRegistryError, match="POS_RETAIL_PRODUCT_IDENTITY_CONFLICT"):
        POSRetailCatalogueRegistry.create_product(
            make_product(product_id="other-product", sku="SKU-OTHER"), products
        )
    other_tenant = make_product(tenant="tenant-b", product_id="same-gtin-other-tenant")
    POSRetailCatalogueRegistry.create_product(other_tenant, products)
    assert products.count_documents({"tenant_id": "tenant-a"}) >= 1
    assert products.count_documents({"tenant_id": "tenant-b"}) == 1


def test_real_mongo_price_resolution_prefers_location_and_currency_scope(runtime):
    _, products, prices = runtime
    product = make_product()
    POSRetailCatalogueRegistry.create_product(product, products)
    POSRetailCatalogueRegistry.append_price_snapshot(
        make_price(product, amount=2599), products, prices
    )
    POSRetailCatalogueRegistry.append_price_snapshot(
        make_price(product, location="shop-01", amount=2799), products, prices
    )
    shop_one = POSRetailCatalogueRegistry.resolve_price(
        product.tenant_id, product.product_id, "retail-default", "ZAR",
        "2026-12-19T10:00:00+02:00", products, prices, location_id="shop-01",
    )
    shop_two = POSRetailCatalogueRegistry.resolve_price(
        product.tenant_id, product.product_id, "retail-default", "ZAR",
        "2026-12-19T10:00:00+02:00", products, prices, location_id="shop-02",
    )
    assert shop_one.unit_price_minor == 2799
    assert shop_two.unit_price_minor == 2599
    with pytest.raises(POSRetailCatalogueRegistryError, match="POS_RETAIL_PRICE_NOT_FOUND"):
        POSRetailCatalogueRegistry.resolve_price(
            product.tenant_id, product.product_id, "retail-default", "USD",
            "2026-12-19T10:00:00+02:00", products, prices, location_id="shop-01",
        )


def test_real_mongo_stale_revision_and_divergent_price_replay_reject(runtime):
    _, products, prices = runtime
    product = make_product()
    POSRetailCatalogueRegistry.create_product(product, products)
    snapshot = make_price(product)
    POSRetailCatalogueRegistry.append_price_snapshot(snapshot, products, prices)
    with pytest.raises(POSRetailCatalogueRegistryError, match="POS_RETAIL_PRICE_REPLAY_CONFLICT"):
        POSRetailCatalogueRegistry.append_price_snapshot(
            make_price(product, amount=3000), products, prices
        )
    stale = POSRetailPriceSnapshot(
        tenant_id=product.tenant_id,
        product_id=product.product_id,
        product_revision=2,
        price_book_id="retail-default",
        currency="ZAR",
        unit_price_minor=3000,
        tax_inclusive=True,
        effective_from="2026-12-02T00:00:00+02:00",
    )
    with pytest.raises(POSRetailCatalogueRegistryError, match="POS_RETAIL_PRODUCT_REVISION_STALE"):
        POSRetailCatalogueRegistry.append_price_snapshot(stale, products, prices)


def test_real_mongo_product_fingerprint_corruption_rejects(runtime):
    _, products, _ = runtime
    product = make_product()
    POSRetailCatalogueRegistry.create_product(product, products)
    products.update_one(
        {"tenant_id": product.tenant_id, "product_id": product.product_id},
        {"$set": {"name": "Tampered product"}},
    )
    with pytest.raises(POSRetailCatalogueRegistryError, match="POS_RETAIL_PRODUCT_CORRUPT"):
        POSRetailCatalogueRegistry.get_product(product.tenant_id, product.product_id, products)


def test_real_mongo_caller_transaction_rolls_back_product_and_price(runtime):
    client, products, prices = runtime
    product = make_product()
    with client.start_session() as session:
        with pytest.raises(RuntimeError, match="synthetic rollback"):
            def operation(active_session):
                POSRetailCatalogueRegistry.create_product(
                    product, products, session=active_session
                )
                POSRetailCatalogueRegistry.append_price_snapshot(
                    make_price(product), products, prices, session=active_session
                )
                raise RuntimeError("synthetic rollback")
            session.with_transaction(operation)
    assert products.count_documents(
        {"tenant_id": product.tenant_id, "product_id": product.product_id}
    ) == 0
    assert prices.count_documents(
        {"tenant_id": product.tenant_id, "product_id": product.product_id}
    ) == 0


# ARTIFACT: test_pos_retail_catalogue_real_mongo.py
# VERSION: v1.0.2-POS-RETAIL-STANDARD-CATEGORY
# AUTHORITY BOUNDARY: Disposable real-Mongo registry persistence certificate only.
# TENANT POSTURE: Every fixture and query uses synthetic tenant scope.
# FAIL-CLOSED POSTURE: Duplicate identities, stale prices and corrupted records reject; transaction rollback leaves no records.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment execution is invoked.
# END OF WILSY OS SOVEREIGN ARTIFACT
