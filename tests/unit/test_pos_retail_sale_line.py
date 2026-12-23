"""Unit contracts for canonical POS retail sale-line snapshot composition.

TITLE: POS Retail Sale Line Resolver Tests
VERSION: v1.1.0-POS-RETAIL-SALE-LINE-TESTS
AUTHORITY: Test-only; resolver owns cross-snapshot consistency and line arithmetic.
EPITOME: Proves product/price/tax provenance, inclusive/exclusive calculations and fail-closed scope mismatch.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_pos_retail_sale_line.py
COLLABORATION / OWNERSHIP: POS retail catalogue, tax domain and sale-line resolver.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.1.0-POS-RETAIL-SALE-LINE-TESTS proves exact product ID/barcode input is preserved in immutable sale snapshots.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic product and policy records only.
TENANT BOUNDARY: Every snapshot must match tenant, location, product revision, currency and jurisdiction.
AUTHORITY BOUNDARY: Pure resolver tests only; no route, registry or runtime admission claim.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
FAIL-CLOSED DECLARATION: Any mismatched or ineffective source snapshot rejects.
"""
import pytest

from tools.eos.saas.domain.pos_retail_catalogue import (
    POSProductStatus,
    POSRetailPriceSnapshot,
    POSRetailProduct,
)
from tools.eos.saas.domain.pos_retail_tax import (
    POSRetailTaxRounding,
    POSRetailTaxSnapshot,
    POSRetailTaxTreatment,
)
from tools.eos.saas.domain.pos_retail_sale_line import (
    POSRetailSaleLineResolutionError,
    resolve_pos_retail_sale_line,
)


def sources(*, tax_inclusive=True, location=None, tenant="tenant-a", revision=1):
    product = POSRetailProduct(
        tenant_id=tenant, product_id="product-001", sku="SKU-001",
        name="Synthetic Coffee", base_unit="EACH",
        tax_category_id="STANDARD", revision=revision,
        status=POSProductStatus.ACTIVE,
    )
    price = POSRetailPriceSnapshot(
        tenant_id=tenant, product_id="product-001",
        product_revision=revision, price_book_id="retail-default",
        currency="ZAR", unit_price_minor=11500,
        tax_inclusive=tax_inclusive,
        effective_from="2026-04-01T00:00:00+02:00",
        location_id=location,
    )
    tax = POSRetailTaxSnapshot(
        tenant_id=tenant, tax_policy_id="za-standard-v1",
        revision=1, jurisdiction_code="ZA-GP",
        tax_category_id="STANDARD",
        treatment=POSRetailTaxTreatment.TAXABLE,
        rate_basis_points=1500, tax_inclusive=tax_inclusive,
        rounding=POSRetailTaxRounding.HALF_UP,
        effective_from="2026-04-01T00:00:00+02:00",
    )
    return product, price, tax


def resolve(product, price, tax, **overrides):
    values = {
        "tenant_id": "tenant-a",
        "location_id": "shop-01",
        "jurisdiction_code": "ZA-GP",
        "currency": "ZAR",
        "quantity": 2,
        "effective_at": "2026-12-19T10:00:00+02:00",
    }
    values.update(overrides)
    return resolve_pos_retail_sale_line(
        product=product, price=price, tax=tax, **values
    )


def test_resolves_tax_inclusive_product_price_with_exact_provenance():
    product, price, tax = sources()
    line = resolve(product, price, tax)
    assert line.net_unit_price_minor == 10000
    assert line.tax_per_unit_minor == 1500
    assert line.tax_total_minor == 3000
    assert line.gross_total_minor == 23000
    assert line.product_revision == 1
    assert line.price_book_id == "retail-default"
    assert line.tax_policy_id == "za-standard-v1"
    assert len(line.price_snapshot_fingerprint) == 128
    assert len(line.tax_snapshot_fingerprint) == 128


def test_snapshot_preserves_exact_scanned_barcode_reference():
    product, price, tax = sources()
    line = resolve(product, price, tax, product_reference="4006381333931")
    assert line.product_id == "product-001"
    assert line.to_dict()["product_reference"] == "4006381333931"


def test_resolves_tax_exclusive_product_price():
    product, price, tax = sources(tax_inclusive=False)
    line = resolve(product, price, tax)
    assert line.net_unit_price_minor == 11500
    assert line.tax_per_unit_minor == 1725
    assert line.tax_total_minor == 3450
    assert line.gross_total_minor == 26450


def test_location_specific_price_must_match_requested_shop():
    product, price, tax = sources(location="shop-02")
    with pytest.raises(POSRetailSaleLineResolutionError, match="POS_RETAIL_SALE_SOURCE_MISMATCH"):
        resolve(product, price, tax)


@pytest.mark.parametrize(
    ("overrides", "error"),
    [
        ({"tenant_id": "tenant-b"}, "POS_RETAIL_SALE_SOURCE_MISMATCH"),
        ({"currency": "USD"}, "POS_RETAIL_SALE_SOURCE_MISMATCH"),
        ({"jurisdiction_code": "ZA-WC"}, "POS_RETAIL_SALE_SOURCE_MISMATCH"),
        ({"quantity": 0}, "POS_RETAIL_SALE_QUANTITY_INVALID"),
    ],
)
def test_source_scope_and_quantity_mismatch_reject(overrides, error):
    product, price, tax = sources()
    with pytest.raises(POSRetailSaleLineResolutionError, match=error):
        resolve(product, price, tax, **overrides)


def test_tax_basis_mismatch_rejects():
    product, price, tax = sources(tax_inclusive=True)
    altered = POSRetailTaxSnapshot(
        tenant_id=tax.tenant_id, tax_policy_id=tax.tax_policy_id,
        revision=tax.revision, jurisdiction_code=tax.jurisdiction_code,
        tax_category_id=tax.tax_category_id,
        treatment=tax.treatment, rate_basis_points=tax.rate_basis_points,
        tax_inclusive=False, rounding=tax.rounding,
        effective_from=tax.effective_from,
    )
    with pytest.raises(POSRetailSaleLineResolutionError, match="POS_RETAIL_SALE_SOURCE_MISMATCH"):
        resolve(product, price, altered)


def test_expired_price_or_tax_policy_rejects():
    product, price, tax = sources()
    expired_price = POSRetailPriceSnapshot(
        tenant_id=price.tenant_id, product_id=price.product_id,
        product_revision=price.product_revision, price_book_id=price.price_book_id,
        currency=price.currency, unit_price_minor=price.unit_price_minor,
        tax_inclusive=price.tax_inclusive,
        effective_from="2026-01-01T00:00:00+02:00",
        effective_until="2026-06-01T00:00:00+02:00",
    )
    with pytest.raises(POSRetailSaleLineResolutionError, match="POS_RETAIL_PRICE_NOT_EFFECTIVE"):
        resolve(product, expired_price, tax)


def test_archived_product_rejects():
    product, price, tax = sources()
    archived = POSRetailProduct(
        tenant_id=product.tenant_id, product_id=product.product_id,
        sku=product.sku, name=product.name, base_unit=product.base_unit,
        tax_category_id=product.tax_category_id, revision=product.revision,
        status=POSProductStatus.ARCHIVED,
    )
    with pytest.raises(POSRetailSaleLineResolutionError, match="POS_RETAIL_PRODUCT_NOT_SELLABLE"):
        resolve(archived, price, tax)


# ARTIFACT: test_pos_retail_sale_line.py
# VERSION: v1.1.0-POS-RETAIL-SALE-LINE-TESTS
# AUTHORITY BOUNDARY: Synthetic sale-line composition tests only.
# TENANT POSTURE: Every test uses explicit synthetic tenant and shop scope.
# FAIL-CLOSED POSTURE: Product, price, tax and scope mismatches reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no funds are executed or settled.
# END OF WILSY OS SOVEREIGN ARTIFACT
