"""Unit contracts for the tenant-fenced POS retail tax registry.

TITLE: POS Retail Tax Registry Tests
VERSION: v1.0.0-POS-RETAIL-TAX-REGISTRY-TESTS
AUTHORITY: Test-only; tax registry owns snapshot persistence semantics.
EPITOME: Proves exact tenant/jurisdiction/category lookup, effective revision and corruption rejection.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_pos_retail_tax_registry.py
COLLABORATION / OWNERSHIP: POS retail tax domain, registry and EOS certification.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.0-POS-RETAIL-TAX-REGISTRY-TESTS adds synthetic append, resolution, tenant isolation and fingerprint tests.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic tax policy only; no customer tax identifiers.
TENANT BOUNDARY: Exact tenant, jurisdiction and tax category required for every lookup.
AUTHORITY BOUNDARY: Registry contract tests only; no official tax-rate verification or filing claim.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
FAIL-CLOSED DECLARATION: Missing, corrupt and out-of-scope policy snapshots reject.
"""
from copy import deepcopy

import pytest

from tools.eos.saas.billing.pos_retail_tax_registry import (
    POSRetailTaxRegistry,
    POSRetailTaxRegistryError,
)
from tools.eos.saas.domain.pos_retail_tax import (
    POSRetailTaxRounding,
    POSRetailTaxSnapshot,
    POSRetailTaxTreatment,
)


class Collection:
    def __init__(self):
        self.rows = []
        self.indexes = []

    def create_index(self, keys, **options):
        self.indexes.append((keys, options))
        return options.get("name", "synthetic-index")

    def insert_one(self, document, *, session=None):
        self.rows.append(deepcopy(document))

    def find(self, query, *, session=None):
        return [
            deepcopy(row) for row in self.rows
            if all(row.get(key) == value for key, value in query.items())
        ]


def snapshot(*, tenant="tenant-a", jurisdiction="ZA-GP", category="STANDARD", start="2026-04-01T00:00:00+02:00", revision=1, rate=1500):
    return POSRetailTaxSnapshot(
        tenant_id=tenant,
        tax_policy_id=f"tax-{jurisdiction}-{category}-v{revision}",
        revision=revision,
        jurisdiction_code=jurisdiction,
        tax_category_id=category,
        treatment=POSRetailTaxTreatment.TAXABLE,
        rate_basis_points=rate,
        tax_inclusive=True,
        rounding=POSRetailTaxRounding.HALF_UP,
        effective_from=start,
    )


def test_registry_indexes_bind_exact_tenant_and_tax_scope():
    collection = Collection()
    POSRetailTaxRegistry.ensure_indexes(collection)
    assert {options["name"] for _, options in collection.indexes} == {
        "uq_pos_retail_tax_effective_snapshot",
        "ix_pos_retail_tax_resolution",
    }


def test_append_and_resolve_latest_effective_policy():
    collection = Collection()
    first = snapshot()
    second = snapshot(
        start="2026-10-01T00:00:00+02:00", revision=2, rate=1600
    )
    POSRetailTaxRegistry.append(first, collection)
    POSRetailTaxRegistry.append(second, collection)
    resolved = POSRetailTaxRegistry.resolve(
        "tenant-a", "ZA-GP", "STANDARD",
        "2026-12-19T10:00:00+02:00", collection,
    )
    assert resolved == second


def test_resolution_never_crosses_tenant_jurisdiction_or_category():
    collection = Collection()
    POSRetailTaxRegistry.append(snapshot(), collection)
    for tenant, jurisdiction, category in (
        ("tenant-b", "ZA-GP", "STANDARD"),
        ("tenant-a", "ZA-WC", "STANDARD"),
        ("tenant-a", "ZA-GP", "ZERO"),
    ):
        with pytest.raises(POSRetailTaxRegistryError, match="POS_RETAIL_TAX_POLICY_NOT_FOUND"):
            POSRetailTaxRegistry.resolve(
                tenant, jurisdiction, category,
                "2026-12-19T10:00:00+02:00", collection,
            )


def test_future_policy_is_not_resolved_before_effective_time():
    collection = Collection()
    POSRetailTaxRegistry.append(
        snapshot(start="2027-01-01T00:00:00+02:00"), collection
    )
    with pytest.raises(POSRetailTaxRegistryError, match="POS_RETAIL_TAX_POLICY_NOT_FOUND"):
        POSRetailTaxRegistry.resolve(
            "tenant-a", "ZA-GP", "STANDARD",
            "2026-12-19T10:00:00+02:00", collection,
        )


def test_corrupt_policy_fingerprint_rejects():
    collection = Collection()
    POSRetailTaxRegistry.append(snapshot(), collection)
    collection.rows[0]["rate_basis_points"] = 2000
    with pytest.raises(POSRetailTaxRegistryError, match="POS_RETAIL_TAX_POLICY_CORRUPT"):
        POSRetailTaxRegistry.resolve(
            "tenant-a", "ZA-GP", "STANDARD",
            "2026-12-19T10:00:00+02:00", collection,
        )


# ARTIFACT: test_pos_retail_tax_registry.py
# VERSION: v1.0.0-POS-RETAIL-TAX-REGISTRY-TESTS
# AUTHORITY BOUNDARY: Synthetic tax registry tests only; no official rate verification.
# TENANT POSTURE: Every fixture and lookup binds exact synthetic tenant and jurisdiction.
# FAIL-CLOSED POSTURE: Missing, future and corrupted policy snapshots reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment execution occurs.
# END OF WILSY OS SOVEREIGN ARTIFACT
