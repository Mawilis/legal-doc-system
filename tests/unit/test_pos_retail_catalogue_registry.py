"""Unit contracts for the tenant-fenced POS retail catalogue registry.

TITLE: POS Retail Catalogue Registry Tests
VERSION: v1.0.3-POS-UNIQUE-INDEX-DOUBLE
AUTHORITY: Test-only; POS retail registry owns tenant-fenced persistence semantics.
EPITOME: Proves tenant scope, identity uniqueness, record fingerprints and location-aware price resolution.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_pos_retail_catalogue_registry.py
COLLABORATION / OWNERSHIP: POS retail domain, registry and EOS certification.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.3-POS-UNIQUE-INDEX-DOUBLE makes the Mongo contract double enforce declared unique indexes so exact price replay and divergent replay exercise the registry's real duplicate-key branch.  uses the canonical hyphenated ZA-STANDARD tax-category identifier in the synthetic catalogue product.  adds exact price-snapshot replay and divergent replay assertions. v1.0.0-POS-RETAIL-CATALOGUE-REGISTRY-TESTS adds synthetic registry, uniqueness, corruption and price-resolution tests.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic collections and identities only; no live tenant data.
TENANT BOUNDARY: All registry operations are asserted against exact tenant selectors.
AUTHORITY BOUNDARY: Registry contract tests only; no runtime IAM or admission claim.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
FAIL-CLOSED DECLARATION: Duplicate identities, corrupt records, stale product revisions and missing prices reject.
"""
from copy import deepcopy

import pytest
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


class Collection:
    """Small Mongo-compatible contract double; real persistence is separately certified."""

    def __init__(self):
        self.rows = []
        self.indexes = []

    def create_index(self, keys, **options):
        self.indexes.append((keys, options))
        return options.get("name", "synthetic-index")

    @staticmethod
    def _value(document, key):
        value = document
        for part in key.split("."):
            if isinstance(value, list):
                return [item.get(part) for item in value if isinstance(item, dict)]
            if not isinstance(value, dict):
                return None
            value = value.get(part)
        return value

    def find_one(self, query, *, session=None):
        for row in self.rows:
            if all(
                expected in (actual if isinstance(actual, list) else [actual])
                for key, expected in query.items()
                for actual in [self._value(row, key)]
            ):
                return deepcopy(row)
        return None

    def find(self, query, *, session=None):
        return [
            deepcopy(row) for row in self.rows
            if all(
                expected in (actual if isinstance(actual, list) else [actual])
                for key, expected in query.items()
                for actual in [self._value(row, key)]
            )
        ]

    def insert_one(self, document, *, session=None):
        for keys, options in self.indexes:
            if not options.get("unique"):
                continue
            fields = [field for field, _direction in keys]
            candidate = tuple(self._value(document, field) for field in fields)
            for existing in self.rows:
                persisted = tuple(self._value(existing, field) for field in fields)
                if candidate == persisted:
                    raise DuplicateKeyError(
                        f"E11000 duplicate key error synthetic index {options.get('name', 'unnamed')}"
                    )
        self.rows.append(deepcopy(document))


def make_product(*, tenant="tenant-a", sku="SKU-001", product_id="product-001"):
    return POSRetailProduct(
        tenant_id=tenant,
        product_id=product_id,
        sku=sku,
        name="Synthetic Coffee 250g",
        base_unit="EACH",
        tax_category_id="ZA-STANDARD",
        revision=1,
        status=POSProductStatus.ACTIVE,
        barcodes=(POSRetailBarcode("4006381333931"),),
    )


def make_price(*, location=None, price=2599, effective="2026-12-01T00:00:00+02:00"):
    return POSRetailPriceSnapshot(
        tenant_id="tenant-a",
        product_id="product-001",
        product_revision=1,
        price_book_id="retail-default",
        currency="ZAR",
        unit_price_minor=price,
        tax_inclusive=True,
        effective_from=effective,
        location_id=location,
    )


def test_registry_indexes_are_tenant_scoped_and_named():
    products, prices = Collection(), Collection()
    POSRetailCatalogueRegistry.ensure_indexes(products, prices)
    names = {options["name"] for _, options in products.indexes + prices.indexes}
    assert "uq_pos_retail_product" in names
    assert "uq_pos_retail_sku" in names
    assert "uq_pos_retail_gtin" in names
    assert "uq_pos_retail_price_snapshot" in names


def test_create_and_read_product_preserves_tenant_identity():
    products = Collection()
    created = POSRetailCatalogueRegistry.create_product(make_product(), products)
    read = POSRetailCatalogueRegistry.get_product("tenant-a", "product-001", products)
    assert created == read
    assert read.to_dict()["tenant_id"] == "tenant-a"


def test_product_lookup_cannot_cross_tenant():
    products = Collection()
    POSRetailCatalogueRegistry.create_product(make_product(), products)
    with pytest.raises(POSRetailCatalogueRegistryError, match="POS_RETAIL_PRODUCT_NOT_FOUND"):
        POSRetailCatalogueRegistry.get_product("tenant-b", "product-001", products)
    with pytest.raises(POSRetailCatalogueRegistryError, match="POS_RETAIL_BARCODE_NOT_FOUND"):
        POSRetailCatalogueRegistry.resolve_barcode("tenant-b", "4006381333931", products)


def test_barcode_resolves_only_exact_tenant_product():
    products = Collection()
    POSRetailCatalogueRegistry.create_product(make_product(), products)
    assert POSRetailCatalogueRegistry.resolve_barcode(
        "tenant-a", "4006381333931", products
    ).product_id == "product-001"


def test_corrupt_product_fingerprint_fails_closed():
    products = Collection()
    POSRetailCatalogueRegistry.create_product(make_product(), products)
    products.rows[0]["name"] = "Tampered"
    with pytest.raises(POSRetailCatalogueRegistryError, match="POS_RETAIL_PRODUCT_CORRUPT"):
        POSRetailCatalogueRegistry.get_product("tenant-a", "product-001", products)


def test_price_snapshot_appends_and_resolves_for_tenant():
    products, prices = Collection(), Collection()
    POSRetailCatalogueRegistry.create_product(make_product(), products)
    snapshot = make_price()
    POSRetailCatalogueRegistry.append_price_snapshot(snapshot, products, prices)
    resolved = POSRetailCatalogueRegistry.resolve_price(
        "tenant-a", "product-001", "retail-default", "ZAR",
        "2026-12-19T10:00:00+02:00", products, prices,
    )
    assert resolved == snapshot


def test_price_snapshot_exact_replay_is_stable_and_divergent_replay_rejects():
    products, prices = Collection(), Collection()
    product = make_product()
    POSRetailCatalogueRegistry.create_product(product, products)
    snapshot = make_price()
    first = POSRetailCatalogueRegistry.append_price_snapshot(
        snapshot, products, prices
    )
    replay = POSRetailCatalogueRegistry.append_price_snapshot(
        snapshot, products, prices
    )
    assert first == replay
    changed = make_price(price=3000)
    with pytest.raises(
        POSRetailCatalogueRegistryError,
        match="POS_RETAIL_PRICE_REPLAY_CONFLICT",
    ):
        POSRetailCatalogueRegistry.append_price_snapshot(
            changed, products, prices
        )


def test_location_price_overrides_global_without_leaking_to_other_shop():
    products, prices = Collection(), Collection()
    POSRetailCatalogueRegistry.create_product(make_product(), products)
    POSRetailCatalogueRegistry.append_price_snapshot(make_price(price=2599), products, prices)
    POSRetailCatalogueRegistry.append_price_snapshot(
        make_price(location="shop-01", price=2799), products, prices
    )
    shop_one = POSRetailCatalogueRegistry.resolve_price(
        "tenant-a", "product-001", "retail-default", "ZAR",
        "2026-12-19T10:00:00+02:00", products, prices, location_id="shop-01",
    )
    shop_two = POSRetailCatalogueRegistry.resolve_price(
        "tenant-a", "product-001", "retail-default", "ZAR",
        "2026-12-19T10:00:00+02:00", products, prices, location_id="shop-02",
    )
    assert shop_one.unit_price_minor == 2799
    assert shop_two.unit_price_minor == 2599


def test_stale_product_revision_cannot_receive_a_price_snapshot():
    products, prices = Collection(), Collection()
    POSRetailCatalogueRegistry.create_product(make_product(), products)
    stale = make_price()
    object.__setattr__(stale, "product_revision", 2)
    with pytest.raises(POSRetailCatalogueRegistryError, match="POS_RETAIL_PRODUCT_REVISION_STALE"):
        POSRetailCatalogueRegistry.append_price_snapshot(stale, products, prices)


def test_missing_price_fails_closed():
    products, prices = Collection(), Collection()
    POSRetailCatalogueRegistry.create_product(make_product(), products)
    with pytest.raises(POSRetailCatalogueRegistryError, match="POS_RETAIL_PRICE_NOT_FOUND"):
        POSRetailCatalogueRegistry.resolve_price(
            "tenant-a", "product-001", "retail-default", "ZAR",
            "2026-12-19T10:00:00+02:00", products, prices,
        )


# ARTIFACT: test_pos_retail_catalogue_registry.py
# VERSION: v1.0.3-POS-UNIQUE-INDEX-DOUBLE
# AUTHORITY BOUNDARY: Synthetic registry contract tests only; real Mongo certification is separate.
# TENANT POSTURE: Every test binds exact synthetic tenant identifiers.
# FAIL-CLOSED POSTURE: Corrupt records, cross-tenant reads and stale prices reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no funds are executed or settled.
# END OF WILSY OS SOVEREIGN ARTIFACT
