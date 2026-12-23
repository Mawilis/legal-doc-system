"""Disposable Mongo replica-set certificate for authoritative retail sale composition.

TITLE: POS Retail Sale Service Real Mongo Certificate
VERSION: v1.0.6-POS-MISSING-PROFILE-ISOLATION
AUTHORITY: Test-only; retail sale service owns source resolution and sale-line composition.
EPITOME: Proves browser-independent product, effective price, location currency/jurisdiction, tax and immutable sale snapshot persistence.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_pos_retail_sale_service_real_mongo.py
COLLABORATION / OWNERSHIP: POS workspace admission, retail catalogue, location profile, tax policy and commercial sale registry.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.6-POS-MISSING-PROFILE-ISOLATION seeds a valid active product in the missing-location-profile case so the assertion reaches profile resolution instead of failing earlier on product lookup.  gives each sale-service replica-set certificate a fresh UUID database and aligns the synthetic product and tax snapshot to the valid ZA-STANDARD code.  isolates missing-profile rejection from the synthetic admission stub. v1.0.0-POS-RETAIL-SALE-SERVICE-REAL-MONGO adds real-Mongo sale creation from canonical product, price and tax snapshots.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic tenant/product fixtures only; no customer data or provider credentials.
TENANT BOUNDARY: All source snapshots and sale records are tenant/location scoped.
AUTHORITY BOUNDARY: Service integration certificate with synthetic admission stub; live IAM/browser admission remains separately certified.
FINANCIAL AUTHORITY BOUNDARY: No payment execution or settlement; Kennel EOS remains exclusive.
TRANSACTION BOUNDARY: Source resolution and sale persistence use one caller-owned Mongo transaction.
FAIL-CLOSED DECLARATION: Missing profile, product, price or tax policy rejects; sale preserves immutable source snapshots.
"""
from __future__ import annotations

import os
import uuid

import pytest
from pymongo import MongoClient

from tools.eos.saas.billing.pos_commercial_registry import POSSaleRegistry
from tools.eos.saas.billing.pos_inventory_movement_registry import POSInventoryMovementRegistry
from tools.eos.saas.domain.pos_inventory_movement import POSInventoryMovement, POSInventoryMovementType
from tools.eos.saas.billing.pos_retail_catalogue_registry import POSRetailCatalogueRegistry
from tools.eos.saas.billing.pos_retail_location_profile_registry import POSRetailLocationProfileRegistry
from tools.eos.saas.billing.pos_retail_sale_service import POSRetailSaleService
from tools.eos.saas.billing.pos_retail_tax_registry import POSRetailTaxRegistry
from tools.eos.saas.domain.pos_retail_catalogue import (
    POSProductStatus,
    POSRetailPriceSnapshot,
    POSRetailProduct,
)
from tools.eos.saas.domain.pos_retail_location_profile import POSRetailLocationProfile
from tools.eos.saas.domain.pos_retail_tax import (
    POSRetailTaxRounding,
    POSRetailTaxSnapshot,
    POSRetailTaxTreatment,
)


URI = os.environ.get("TEST_VENDOR_MONGO_URI", "").strip()
AT = "2026-12-19T12:00:00+02:00"


class AdmittedWorkspace:
    """Synthetic test double; production service uses EOS POSWorkspaceService."""
    def _admit(self, *, tenant_id, principal_id, location_id, session):
        assert tenant_id == "tenant-a"
        assert principal_id == "cashier-001"
        assert session is not None and not session.has_ended


@pytest.fixture
def runtime():
    if not URI:
        raise RuntimeError("TEST_VENDOR_MONGO_URI is required")
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")
    database = client[f"pos_retail_sale_{uuid.uuid4().hex}"]
    products, prices = database["products"], database["prices"]
    taxes, profiles, sales = database["taxes"], database["profiles"], database["sales"]
    movements, positions = database["movements"], database["positions"]
    POSRetailCatalogueRegistry.ensure_indexes(products, prices)
    POSRetailTaxRegistry.ensure_indexes(taxes)
    POSRetailLocationProfileRegistry.ensure_indexes(profiles)
    POSSaleRegistry.ensure_indexes(sales)
    POSInventoryMovementRegistry.ensure_indexes(movements, positions)
    yield client, products, prices, taxes, profiles, sales, movements, positions
    client.drop_database(database.name)
    client.close()


def test_real_mongo_sale_resolves_price_tax_and_persists_immutable_snapshot(runtime):
    client, products, prices, taxes, profiles, sales, movements, positions = runtime
    product = POSRetailProduct(
        tenant_id="tenant-a",
        product_id="coffee-250",
        sku="COFFEE-250",
        name="Synthetic Coffee 250g",
        base_unit="EACH",
        tax_category_id="ZA-STANDARD",
        revision=1,
        status=POSProductStatus.ACTIVE,
    )
    price = POSRetailPriceSnapshot(
        tenant_id="tenant-a",
        product_id="coffee-250",
        product_revision=1,
        price_book_id="za-retail",
        currency="ZAR",
        unit_price_minor=1150,
        tax_inclusive=True,
        effective_from="2026-12-01T00:00:00+02:00",
    )
    tax = POSRetailTaxSnapshot(
        tenant_id="tenant-a",
        tax_policy_id="za-standard-vat",
        revision=1,
        jurisdiction_code="ZA-GP",
        tax_category_id="ZA-STANDARD",
        treatment=POSRetailTaxTreatment.TAXABLE,
        rate_basis_points=1500,
        tax_inclusive=True,
        rounding=POSRetailTaxRounding.HALF_UP,
        effective_from="2026-12-01T00:00:00+02:00",
    )
    profile = POSRetailLocationProfile(
        tenant_id="tenant-a",
        location_id="shop-01",
        revision=1,
        currency="ZAR",
        timezone_name="Africa/Johannesburg",
        jurisdiction_code="ZA-GP",
        price_book_id="za-retail",
        effective_from="2026-12-01T00:00:00+02:00",
    )
    with client.start_session() as session:
        def seed(active):
            POSRetailCatalogueRegistry.create_product(product, products, session=active)
            POSRetailCatalogueRegistry.append_price_snapshot(price, products, prices, session=active)
            POSRetailTaxRegistry.append(tax, taxes, session=active)
            POSRetailLocationProfileRegistry.append(profile, profiles, session=active)
        session.with_transaction(seed)
    with client.start_session() as session:
        session.with_transaction(lambda active: POSInventoryMovementRegistry.append(
            POSInventoryMovement(
                tenant_id="tenant-a", location_id="shop-01",
                movement_id="opening-coffee-250", product_id="coffee-250",
                product_revision=1, movement_type=POSInventoryMovementType.ADJUSTMENT_INCREASE,
                quantity=10, unit="EACH", source_type="SYNTHETIC_OPENING_BALANCE",
                source_id="opening-stock-001", idempotency_key="opening-stock-key-001",
                occurred_at=AT, recorded_by_principal_id="inventory-admin-001",
                reason="Synthetic real-Mongo sale test opening balance",
            ), movements, positions, session=active,
        ))
    service = POSRetailSaleService(
        workspace=AdmittedWorkspace(), products=products, prices=prices,
        taxes=taxes, profiles=profiles, sales=sales,
        movements=movements, positions=positions,
    )
    with client.start_session() as session:
        sale = session.with_transaction(lambda active: service.create_sale(
            tenant_id="tenant-a",
            principal_id="cashier-001",
            location_id="shop-01",
            sale_id="sale-retail-001",
            line_inputs=({"product_id": "coffee-250", "quantity": 2},),
            idempotency_key="sale-retail-key-001",
            occurred_at=AT,
            session=active,
        ))
    assert sale["currency"] == "ZAR"
    assert sale["total_minor"] == 2300
    line = sale["lines"][0]
    assert line["unit_price_minor"] == 1000
    assert line["tax_minor"] == 300
    assert line["retail_snapshot_json"]
    assert positions.find_one({"tenant_id": "tenant-a", "location_id": "shop-01", "product_id": "coffee-250"})["on_hand"] == 8
    import json
    snapshot = json.loads(line["retail_snapshot_json"])
    assert snapshot["configured_unit_price_minor"] == 1150
    assert snapshot["tax_policy_id"] == "za-standard-vat"
    assert snapshot["price_book_id"] == "za-retail"
    persisted = POSSaleRegistry.get(
        "tenant-a", "shop-01", "sale-retail-001", sales
    )
    assert persisted.to_dict() == sale

    # Effective retail price changes after the original sale. An exact command
    # replay must return the persisted original snapshot, not recalculate price.
    with client.start_session() as session:
        session.with_transaction(lambda active: POSRetailCatalogueRegistry.append_price_snapshot(
            POSRetailPriceSnapshot(
                tenant_id="tenant-a", product_id="coffee-250", product_revision=1,
                price_book_id="za-retail", currency="ZAR", unit_price_minor=1300,
                tax_inclusive=True, effective_from="2026-12-19T13:00:00+02:00",
            ),
            products, prices, session=active,
        ))
    with client.start_session() as session:
        replay = session.with_transaction(lambda active: service.create_sale(
            tenant_id="tenant-a", principal_id="cashier-001",
            location_id="shop-01", sale_id="sale-retail-001",
            line_inputs=({"product_id": "coffee-250", "quantity": 2},),
            idempotency_key="sale-retail-key-001",
            occurred_at="2026-12-19T14:00:00+02:00", session=active,
        ))
    assert replay == sale
    assert positions.find_one({"tenant_id": "tenant-a", "location_id": "shop-01", "product_id": "coffee-250"})["on_hand"] == 8
    with client.start_session() as session:
        with pytest.raises(Exception, match="POS_RETAIL_SALE_REPLAY_CONFLICT"):
            session.with_transaction(lambda active: service.create_sale(
                tenant_id="tenant-a", principal_id="cashier-001",
                location_id="shop-01", sale_id="sale-retail-001",
                line_inputs=({"product_id": "coffee-250", "quantity": 3},),
                idempotency_key="sale-retail-key-001",
                occurred_at="2026-12-19T14:00:00+02:00", session=active,
            ))
    with client.start_session() as session:
        with pytest.raises(Exception, match="POS_INVENTORY_INSUFFICIENT_STOCK_OR_UNIT_MISMATCH"):
            session.with_transaction(lambda active: service.create_sale(
                tenant_id="tenant-a", principal_id="cashier-001",
                location_id="shop-01", sale_id="sale-overdrawn-001",
                line_inputs=({"product_id": "coffee-250", "quantity": 20},),
                idempotency_key="sale-overdrawn-key-001",
                occurred_at="2026-12-19T14:00:00+02:00", session=active,
            ))
    assert sales.find_one({
        "tenant_id": "tenant-a", "location_id": "shop-01", "sale_id": "sale-overdrawn-001"
    }) is None
    assert positions.find_one({
        "tenant_id": "tenant-a", "location_id": "shop-01", "product_id": "coffee-250"
    })["on_hand"] == 8


def test_real_mongo_retail_sale_fails_without_location_profile(runtime):
    client, products, prices, taxes, profiles, sales, movements, positions = runtime
    service = POSRetailSaleService(
        workspace=AdmittedWorkspace(), products=products, prices=prices,
        taxes=taxes, profiles=profiles, sales=sales,
        movements=movements, positions=positions,
    )
    product = POSRetailProduct(
        tenant_id="tenant-a", product_id="coffee-250", sku="COFFEE-250",
        name="Synthetic Coffee 250g", base_unit="EACH",
        tax_category_id="ZA-STANDARD", revision=1, status=POSProductStatus.ACTIVE,
    )
    POSRetailCatalogueRegistry.create_product(product, products)
    with client.start_session() as session:
        with pytest.raises(Exception, match="POS_RETAIL_LOCATION_PROFILE_NOT_FOUND"):
            session.with_transaction(lambda active: service.create_sale(
                tenant_id="tenant-a", principal_id="cashier-001",
                location_id="shop-missing", sale_id=f"sale-{uuid.uuid4().hex}",
                line_inputs=({"product_id": "coffee-250", "quantity": 1},),
                idempotency_key=f"key-{uuid.uuid4().hex}", occurred_at=AT,
                session=active,
            ))


# ARTIFACT: test_pos_retail_sale_service_real_mongo.py
# VERSION: v1.0.6-POS-MISSING-PROFILE-ISOLATION
# AUTHORITY BOUNDARY: Disposable real-Mongo retail sale composition certificate only.
# TENANT POSTURE: Synthetic tenant/location/product fixtures only.
# FAIL-CLOSED POSTURE: Missing location profile or source snapshots reject sale creation.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment or settlement execution is invoked.
# END OF WILSY OS SOVEREIGN ARTIFACT
