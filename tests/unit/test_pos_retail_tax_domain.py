"""Unit contracts for POS retail jurisdiction tax policy and arithmetic.

TITLE: POS Retail Tax Domain Tests
VERSION: v1.0.1-POS-RETAIL-TAX-DOMAIN-TESTS
AUTHORITY: Test-only; retail tax domain owns deterministic policy arithmetic.
EPITOME: Proves explicit jurisdiction, effective intervals, inclusive/exclusive tax and minor-unit rounding.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_pos_retail_tax_domain.py
COLLABORATION / OWNERSHIP: POS retail tax domain and EOS certification.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.1-POS-RETAIL-TAX-DOMAIN-TESTS corrects the half-up inclusive-tax boundary fixture to a 4-minor-unit amount. v1.0.0-POS-RETAIL-TAX-DOMAIN-TESTS adds synthetic taxable, exempt, zero-rated and invalid-policy tests.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic policy snapshots only; no live tax accounts or customer data.
TENANT BOUNDARY: Every tax policy is bound to one tenant, jurisdiction and category.
AUTHORITY BOUNDARY: Arithmetic tests only; no official tax-rate verification or filing authority is asserted.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
FAIL-CLOSED DECLARATION: Invalid tax treatment, rate, currency-like jurisdiction code and time interval reject.
"""
import pytest

from tools.eos.saas.domain.pos_retail_tax import (
    POSRetailTaxRounding,
    POSRetailTaxSnapshot,
    POSRetailTaxTreatment,
)


def policy(**overrides):
    values = {
        "tenant_id": "tenant-a",
        "tax_policy_id": "za-standard-v1",
        "revision": 1,
        "jurisdiction_code": "ZA-GP",
        "tax_category_id": "STANDARD",
        "treatment": POSRetailTaxTreatment.TAXABLE,
        "rate_basis_points": 1500,
        "tax_inclusive": True,
        "rounding": POSRetailTaxRounding.HALF_UP,
        "effective_from": "2026-04-01T00:00:00+02:00",
    }
    values.update(overrides)
    return POSRetailTaxSnapshot(**values)


def test_tax_inclusive_price_extracts_tax_without_changing_gross():
    net, tax, gross = policy().calculate_unit(11500)
    assert (net, tax, gross) == (10000, 1500, 11500)


def test_tax_exclusive_price_adds_tax_using_basis_points():
    net, tax, gross = policy(tax_inclusive=False).calculate_unit(10000)
    assert (net, tax, gross) == (10000, 1500, 11500)


def test_tax_inclusive_rounding_is_explicit_half_up():
    net, tax, gross = policy().calculate_unit(4)
    assert (net, tax, gross) == (3, 1, 4)


def test_tax_rounding_down_is_explicit():
    net, tax, gross = policy(rounding=POSRetailTaxRounding.DOWN).calculate_unit(1)
    assert (net, tax, gross) == (1, 0, 1)


@pytest.mark.parametrize("treatment", [
    POSRetailTaxTreatment.EXEMPT,
    POSRetailTaxTreatment.ZERO_RATED,
])
def test_exempt_and_zero_rated_products_have_no_tax(treatment):
    net, tax, gross = policy(
        treatment=treatment, rate_basis_points=None
    ).calculate_unit(11500)
    assert (net, tax, gross) == (11500, 0, 11500)


def test_policy_effective_interval_is_half_open():
    snapshot = policy(effective_until="2027-04-01T00:00:00+02:00")
    assert snapshot.is_effective_at("2026-12-19T12:00:00+02:00")
    assert not snapshot.is_effective_at("2027-04-01T00:00:00+02:00")
    assert not snapshot.is_effective_at("2026-03-31T23:59:59+02:00")


@pytest.mark.parametrize(
    ("overrides", "error"),
    [
        ({"jurisdiction_code": "South Africa"}, "POS_RETAIL_TAX_CODE_INVALID"),
        ({"tax_category_id": " "}, "POS_RETAIL_TAX_CATEGORY_REQUIRED"),
        ({"rate_basis_points": -1}, "POS_RETAIL_TAX_RATE_INVALID"),
        ({"rate_basis_points": True}, "POS_RETAIL_TAX_RATE_INVALID"),
        ({"treatment": POSRetailTaxTreatment.EXEMPT, "rate_basis_points": 1500}, "POS_RETAIL_TAX_RATE_NOT_APPLICABLE"),
        ({"effective_from": "2026-04-01T00:00:00"}, "POS_RETAIL_TAX_EFFECTIVE_FROM_INVALID"),
    ],
)
def test_invalid_tax_policy_rejects(overrides, error):
    with pytest.raises(ValueError, match=error):
        policy(**overrides)


@pytest.mark.parametrize("amount", [-1, True, 1.25])
def test_invalid_tax_amount_rejects(amount):
    with pytest.raises(ValueError, match="POS_RETAIL_TAX_AMOUNT_INVALID"):
        policy().calculate_unit(amount)


# ARTIFACT: test_pos_retail_tax_domain.py
# VERSION: v1.0.1-POS-RETAIL-TAX-DOMAIN-TESTS
# AUTHORITY BOUNDARY: Synthetic tax arithmetic tests only; no official rate or filing certification.
# TENANT POSTURE: Synthetic tenant and jurisdiction policy only.
# FAIL-CLOSED POSTURE: Invalid policy and amount inputs reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment execution occurs.
# END OF WILSY OS SOVEREIGN ARTIFACT
