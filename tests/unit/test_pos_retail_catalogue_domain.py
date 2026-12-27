"""Unit contracts for canonical POS retail product identity and price snapshots.

TITLE: POS Retail Catalogue Domain Tests
VERSION: v1.0.0-POS-RETAIL-CATALOGUE-DOMAIN-TESTS
AUTHORITY: Test-only; POS retail domain owns canonical validation.
EPITOME: Proves GTIN check digits, tenant identity, immutable product revision and price scope.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_pos_retail_catalogue_domain.py
COLLABORATION / OWNERSHIP: POS retail domain and EOS certification.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.0-POS-RETAIL-CATALOGUE-DOMAIN-TESTS adds synthetic product, GTIN and effective-dated price snapshot contract tests.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic product identities only; no live tenant or customer data.
TENANT BOUNDARY: Tests assert tenant binding and explicit location-specific price behavior.
AUTHORITY BOUNDARY: Domain tests only; no IAM, persistence, entitlement or runtime admission claim.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
FAIL-CLOSED DECLARATION: Invalid GTIN, currency, amount, revision and time interval reject.
"""
from dataclasses import FrozenInstanceError

import pytest

from tools.eos.saas.domain.pos_retail_catalogue import (
    POSProductStatus,
    POSRetailBarcode,
    POSRetailPriceSnapshot,
    POSRetailProduct,
    is_valid_gtin,
)


def product(*, barcodes=()):
    return POSRetailProduct(
        tenant_id="tenant-a",
        product_id="product-001",
        sku="SKU-001",
        name="Synthetic Coffee 250g",
        base_unit="EACH",
        tax_category_id="ZA_STANDARD",
        revision=1,
        status=POSProductStatus.ACTIVE,
        barcodes=tuple(barcodes),
    )


def price(**overrides):
    values = {
        "tenant_id": "tenant-a",
        "product_id": "product-001",
        "product_revision": 1,
        "price_book_id": "retail-default",
        "currency": "ZAR",
        "unit_price_minor": 2599,
        "tax_inclusive": True,
        "effective_from": "2026-12-01T00:00:00+02:00",
    }
    values.update(overrides)
    return POSRetailPriceSnapshot(**values)


def test_validates_standard_gs1_gtin_check_digits():
    assert is_valid_gtin("4006381333931")
    assert is_valid_gtin("96385074")
    assert is_valid_gtin("036000291452")
    assert is_valid_gtin("10012345000017")


@pytest.mark.parametrize("value", ["", "4006381333930", "123", "ABCDEFGHIJKLM", "4006381333931 "])
def test_rejects_invalid_gtin(value):
    assert not is_valid_gtin(value)
    with pytest.raises(ValueError, match="POS_RETAIL_GTIN_INVALID"):
        POSRetailBarcode(value)


def test_product_serializes_tenant_identity_revision_and_barcodes():
    value = product(barcodes=(POSRetailBarcode("4006381333931"),))
    serialized = value.to_dict()
    assert serialized["tenant_id"] == "tenant-a"
    assert serialized["product_id"] == "product-001"
    assert serialized["revision"] == 1
    assert serialized["barcodes"] == [{"value": "4006381333931", "symbology": "GS1"}]


def test_product_rejects_duplicate_barcodes():
    barcode = POSRetailBarcode("4006381333931")
    with pytest.raises(ValueError, match="POS_RETAIL_BARCODE_DUPLICATE"):
        product(barcodes=(barcode, barcode))


def test_product_is_immutable():
    value = product()
    with pytest.raises(FrozenInstanceError):
        value.name = "Changed"


def test_price_snapshot_is_effective_in_its_time_window():
    snapshot = price(effective_until="2027-01-01T00:00:00+02:00")
    assert snapshot.is_effective_at("2026-12-19T10:00:00+02:00")
    assert not snapshot.is_effective_at("2027-01-01T00:00:00+02:00")
    assert not snapshot.is_effective_at("2026-11-30T23:59:59+02:00")


def test_location_price_does_not_leak_to_another_location():
    snapshot = price(location_id="shop-01")
    assert snapshot.is_effective_at(
        "2026-12-19T10:00:00+02:00", location_id="shop-01"
    )
    assert not snapshot.is_effective_at(
        "2026-12-19T10:00:00+02:00", location_id="shop-02"
    )


@pytest.mark.parametrize(
    ("overrides", "error"),
    [
        ({"currency": "R"}, "POS_RETAIL_CURRENCY_INVALID"),
        ({"unit_price_minor": -1}, "POS_RETAIL_PRICE_INVALID"),
        ({"unit_price_minor": True}, "POS_RETAIL_PRICE_INVALID"),
        ({"product_revision": 0}, "POS_RETAIL_PRODUCT_REVISION_INVALID"),
        ({"effective_from": "2026-12-01T00:00:00"}, "POS_RETAIL_EFFECTIVE_FROM_INVALID"),
        (
            {
                "effective_from": "2026-12-01T00:00:00+02:00",
                "effective_until": "2026-12-01T00:00:00+02:00",
            },
            "POS_RETAIL_EFFECTIVE_INTERVAL_INVALID",
        ),
    ],
)
def test_price_snapshot_rejects_invalid_authority_inputs(overrides, error):
    with pytest.raises(ValueError, match=error):
        price(**overrides)


def test_price_snapshot_is_immutable_and_currency_bound():
    snapshot = price()
    assert snapshot.to_dict()["currency"] == "ZAR"
    with pytest.raises(FrozenInstanceError):
        snapshot.unit_price_minor = 1


# ARTIFACT: test_pos_retail_catalogue_domain.py
# VERSION: v1.0.0-POS-RETAIL-CATALOGUE-DOMAIN-TESTS
# AUTHORITY BOUNDARY: Synthetic domain tests only; no persistence or runtime authorization claim.
# TENANT POSTURE: All fixtures are synthetic and tenant-scoped.
# FAIL-CLOSED POSTURE: Invalid product, barcode and price snapshot inputs reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no financial execution is invoked.
# END OF WILSY OS SOVEREIGN ARTIFACT
