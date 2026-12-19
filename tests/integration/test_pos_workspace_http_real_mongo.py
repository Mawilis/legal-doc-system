"""Real-replica-set HTTP-to-POS persistence certificate.

TITLE: POS Workspace HTTP Real Mongo Certificate
VERSION: v1.5.2-POS-STANDARD-TAX-CATEGORY
AUTHORITY: Test-only transport/persistence certificate after injected authenticated context.
EPITOME: Prove HTTP sale create, exact replay, divergent replay, location denial and persisted readback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_pos_workspace_http_real_mongo.py
COLLABORATION / OWNERSHIP: POS API and Mongo transaction certification.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.5.2-POS-STANDARD-TAX-CATEGORY aligns the synthetic product and tax snapshot to ZA-STANDARD with an explicit taxable inclusive 1500-basis-point policy; keeps gross fixture pricing unchanged.  proves exact open replay remains stable when server-generated timestamps differ between attempts. v1.5.0-STRICT-SHIFT-REQUEST-REAL-MONGO proves shift HTTP schemas reject client-supplied currency and audit timestamps.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic opaque identifiers only; no external provider or real shop.
TENANT BOUNDARY: Random per-test tenant; current POS entitlement and location assignment are durable and exact.
AUTHORITY BOUNDARY: Test injects the result of the separately certified tenant IAM dependency; it does not certify token authentication or permission issuance.
FINANCIAL AUTHORITY BOUNDARY: No provider invoked; no paid or settled state; Kennel EOS remains exclusive.
TRANSACTION BOUNDARY: Test owns isolated database and replica-set sessions.
FAIL-CLOSED DECLARATION: Missing replica set skips; denied location and divergent replay reject.
"""
from __future__ import annotations

from datetime import datetime, timezone
import os
from types import SimpleNamespace
import uuid
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from tools.eos.api import pos_workspace_router as pos_api
from tools.eos.saas.domain.pos_commercial import POSStatus
from tools.eos.saas.domain.pos_inventory_movement import POSInventoryMovement, POSInventoryMovementType
from tools.eos.saas.billing.pos_inventory_movement_registry import POSInventoryMovementRegistry
from tools.eos.saas.domain.pos_retail_catalogue import (
    POSProductStatus, POSRetailBarcode, POSRetailPriceSnapshot, POSRetailProduct,
)
from tools.eos.saas.domain.pos_retail_tax import (
    POSRetailTaxRounding, POSRetailTaxSnapshot, POSRetailTaxTreatment,
)
from tools.eos.saas.domain.pos_retail_location_profile import POSRetailLocationProfile
from tools.eos.saas.billing.pos_retail_catalogue_registry import POSRetailCatalogueRegistry
from tools.eos.saas.billing.pos_retail_tax_registry import POSRetailTaxRegistry
from tools.eos.saas.billing.pos_retail_location_profile_registry import POSRetailLocationProfileRegistry
from tools.eos.saas.domain.pos_location_assignment import (
    POSLocationAssignment, POSLocationAssignmentStatus,
)
from tools.eos.saas.domain.tenant_product_entitlement import (
    TenantProductEntitlementState, create_tenant_product_entitlement,
)
from tools.eos.saas.billing.pos_location_assignment_registry import (
    CURRENT_COLLECTION as LOCATION_CURRENT,
    HISTORY_COLLECTION as LOCATION_HISTORY,
    POSLocationAssignmentRegistry,
)
from tools.eos.saas.entitlement.product_catalogue import TenantProductId
from tools.eos.saas.entitlement.tenant_product_entitlement_composer import (
    derive_tenant_product_entitlement_id,
)
from tools.eos.saas.entitlement.tenant_product_entitlement_registry import (
    CURRENT_COLLECTION as ENTITLEMENT_CURRENT,
    HISTORY_COLLECTION as ENTITLEMENT_HISTORY,
    create_or_replay,
    ensure_indexes as ensure_entitlement_indexes,
    transition as transition_entitlement,
)


MONGO_URI = os.getenv(
    "TEST_VENDOR_MONGO_URI",
    "mongodb://127.0.0.1:27027/?replicaSet=wilsyVendorCertRS",
)
EXPECTED_REPLICA_SET = "wilsyVendorCertRS"
NOW = datetime(2026, 12, 19, 10, 0, tzinfo=timezone.utc)


@pytest.fixture
def runtime(monkeypatch: Any):
    client = MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=3000,
        retryWrites=True,
    )
    database = None
    try:
        try:
            hello = client.admin.command("hello")
        except PyMongoError as error:
            pytest.skip(f"host Mongo unavailable during hello: {type(error).__name__}")
        if hello.get("setName") != EXPECTED_REPLICA_SET or not hello.get("isWritablePrimary"):
            pytest.skip("expected writable wilsyVendorCertRS replica set")
        database = client[f"pos_http_{uuid.uuid4().hex}"]
        pos_api.ensure_pos_workspace_indexes(database)
        history = database.get_collection(ENTITLEMENT_HISTORY)
        current = database.get_collection(ENTITLEMENT_CURRENT)
        ensure_entitlement_indexes(history, current)

        tenant = f"synthetic-tenant-{uuid.uuid4().hex}"
        principal = f"synthetic-cashier-{uuid.uuid4().hex}"
        location = f"synthetic-shop-{uuid.uuid4().hex}"
        entitlement_id = derive_tenant_product_entitlement_id(
            tenant, TenantProductId.POS,
        )
        pending = create_tenant_product_entitlement(
            tenant_id=tenant,
            entitlement_id=entitlement_id,
            product_id=TenantProductId.POS,
            source_evidence_reference="synthetic-pos-product-source",
            source_evidence_fingerprint="1" * 128,
        )
        location_history = database.get_collection(LOCATION_HISTORY)
        location_current = database.get_collection(LOCATION_CURRENT)
        POSLocationAssignmentRegistry.ensure_indexes(
            location_history, location_current,
        )

        def seed(session: Any) -> None:
            create_or_replay(
                pending, history, current, session=session,
            )
            transition_entitlement(
                tenant_id=tenant,
                entitlement_id=entitlement_id,
                target_state=TenantProductEntitlementState.ACTIVE,
                expected_revision=0,
                evidence_reference="synthetic-pos-product-activation",
                evidence_fingerprint="2" * 128,
                occurred_at=NOW,
                history_collection=history,
                current_collection=current,
                session=session,
            )
            assignment = POSLocationAssignment(
                tenant_id=tenant,
                location_id=location,
                principal_id=principal,
                assignment_id=f"assignment-{uuid.uuid4().hex}",
                revision=0,
                status=POSLocationAssignmentStatus.ACTIVE,
                authority_reference="synthetic-owner-location-assignment",
                authority_fingerprint="3" * 128,
                idempotency_key=f"assignment-{uuid.uuid4().hex}",
                occurred_at=NOW,
                changed_by_principal_id="synthetic-owner",
            )
            POSLocationAssignmentRegistry.issue(
                assignment, location_history, location_current,
                session=session,
            )
            product = POSRetailProduct(
                tenant_id=tenant, product_id="synthetic-product-001",
                sku="SYN-001", name="Synthetic bread", base_unit="EACH",
                tax_category_id="ZA-STANDARD", revision=1,
                status=POSProductStatus.ACTIVE,
            )
            POSRetailCatalogueRegistry.create_product(
                product, database.get_collection("pos_retail_products"),
                session=session,
            )
            POSRetailCatalogueRegistry.append_price_snapshot(
                POSRetailPriceSnapshot(
                    tenant_id=tenant, product_id=product.product_id,
                    product_revision=1, price_book_id="za-retail",
                    currency="ZAR", unit_price_minor=1250,
                    tax_inclusive=True, effective_from="2026-12-01T00:00:00+02:00",
                ),
                database.get_collection("pos_retail_products"),
                database.get_collection("pos_retail_price_snapshots"),
                session=session,
            )
            POSRetailTaxRegistry.append(
                POSRetailTaxSnapshot(
                    tenant_id=tenant, tax_policy_id="synthetic-standard-vat",
                    revision=1, jurisdiction_code="ZA-GP",
                    tax_category_id="ZA-STANDARD",
                    treatment=POSRetailTaxTreatment.TAXABLE,
                    rate_basis_points=1500, tax_inclusive=True,
                    rounding=POSRetailTaxRounding.HALF_UP,
                    effective_from="2026-12-01T00:00:00+02:00",
                ),
                database.get_collection("pos_retail_tax_snapshots"),
                session=session,
            )
            POSRetailLocationProfileRegistry.append(
                POSRetailLocationProfile(
                    tenant_id=tenant, location_id=location, revision=1,
                    currency="ZAR", timezone_name="Africa/Johannesburg",
                    jurisdiction_code="ZA-GP", price_book_id="za-retail",
                    effective_from="2026-12-01T00:00:00+02:00",
                ),
                database.get_collection("pos_retail_location_profiles"),
                session=session,
            )
            POSInventoryMovementRegistry.append(
                POSInventoryMovement(
                    tenant_id=tenant, location_id=location,
                    movement_id="synthetic-opening-stock-001",
                    product_id="synthetic-product-001", product_revision=1,
                    movement_type=POSInventoryMovementType.ADJUSTMENT_INCREASE,
                    quantity=100, unit="EACH", source_type="SYNTHETIC_OPENING_BALANCE",
                    source_id="synthetic-opening-stock-001",
                    idempotency_key="synthetic-opening-stock-key-001",
                    occurred_at="2026-12-01T00:00:00+02:00",
                    recorded_by_principal_id="synthetic-inventory-admin",
                    reason="Disposable real-Mongo POS test opening stock",
                ),
                database.get_collection("pos_inventory_movements"),
                database.get_collection("pos_inventory_positions"),
                session=session,
            )

        with client.start_session() as session:
            session.with_transaction(seed)

        monkeypatch.setattr(pos_api, "get_client", lambda: client)
        monkeypatch.setattr(pos_api, "get_database", lambda: database)

        application = FastAPI()
        application.state.pos_workspace_indexes_ready = True
        application.include_router(pos_api.router, prefix="/api")
        context = SimpleNamespace(
            tenant_id=tenant,
            identity=SimpleNamespace(identity_id=principal),
            decision=SimpleNamespace(
                business_role="tenant_pos_operator",
                authorization_role="POS_OPERATOR",
            ),
        )
        application.dependency_overrides[pos_api._CREATE] = lambda: context
        application.dependency_overrides[pos_api._READ] = lambda: context
        application.dependency_overrides[pos_api._CASH] = lambda: context
        application.dependency_overrides[pos_api._SHIFT_OPEN] = lambda: context
        application.dependency_overrides[pos_api._SHIFT_READ] = lambda: context
        application.dependency_overrides[pos_api._SHIFT_CLOSE] = lambda: context

        yield TestClient(application), client, database, tenant, principal, location
    finally:
        if database is not None:
            client.drop_database(database.name)
        client.close()


def _sale_payload(price_minor: int = 1250) -> dict[str, Any]:
    return {
        "sale_id": "synthetic-sale-001",
        "currency": "ZAR",
        "lines": [
            {
                "product_id": "synthetic-product-001",
                "sku": "SYN-001",
                "description": "Synthetic bread",
                "quantity": 2,
                "unit_price_minor": price_minor,
                "discount_minor": 0,
                "tax_minor": 0,
                "currency": "ZAR",
            }
        ],
    }


def test_real_http_create_replay_readback_and_location_denial(runtime: Any) -> None:
    client, _mongo, database, tenant, _principal, location = runtime
    headers = {
        "X-Tenant-ID": tenant,
        "Idempotency-Key": "synthetic-pos-sale-idem-001",
    }
    path = f"/api/pos/locations/{location}/sales"

    created = client.post(path, headers=headers, json=_sale_payload())
    assert created.status_code == 201
    assert created.json()["tenant_id"] == tenant
    assert created.json()["location_id"] == location
    assert created.json()["status"] == POSStatus.COMPLETED_COMMERCIAL.value
    assert created.json()["total_minor"] == 2500
    assert created.json()["lines"][0]["retail_snapshot_json"]
    assert database.get_collection("pos_inventory_positions").find_one({
        "tenant_id": tenant, "location_id": location, "product_id": "synthetic-product-001",
    })["on_hand"] == 98

    replay = client.post(path, headers=headers, json=_sale_payload())
    assert replay.status_code == 201
    assert replay.json() == created.json()

    readback = client.get(
        f"{path}/synthetic-sale-001",
        headers={"X-Tenant-ID": tenant},
    )
    assert readback.status_code == 200
    assert readback.json()["sale"] == created.json()
    assert readback.json()["financial_state"] == "NOT_ASSERTED_BY_POS"

    sales = database.get_collection("pos_sales")
    assert sales.count_documents({
        "tenant_id": tenant,
        "location_id": location,
        "sale_id": "synthetic-sale-001",
    }) == 1

    divergent_payload = _sale_payload()
    divergent_payload["lines"][0]["quantity"] = 3
    divergent = client.post(path, headers=headers, json=divergent_payload)
    assert divergent.status_code == 409

    denied = client.post(
        "/api/pos/locations/unassigned-synthetic-location/sales",
        headers={
            "X-Tenant-ID": tenant,
            "Idempotency-Key": "synthetic-pos-sale-idem-denied",
        },
        json=_sale_payload(),
    )
    assert denied.status_code == 403

    assert sales.count_documents({"tenant_id": tenant}) == 1
    assert database.get_collection("pos_commercial_evidence").count_documents(
        {"tenant_id": tenant}
    ) == 0


def test_real_http_cashier_shift_sale_cash_up_and_immutable_readback(runtime: Any) -> None:
    """Prove the full cashier drawer lifecycle against the disposable replica set."""
    client, _mongo, database, tenant, principal, location = runtime
    headers = {"X-Tenant-ID": tenant}
    shift_id = "synthetic-shift-vertical-001"
    sale_id = "synthetic-sale-shift-001"

    rejected_client_authority = client.post(
        f"/api/pos/locations/{location}/shifts",
        headers={**headers, "Idempotency-Key": "shift-open-untrusted-fields"},
        json={
            "shift_id": f"{shift_id}-untrusted",
            "currency": "USD",
            "opened_at": "2099-12-19T08:00:00+02:00",
            "opening_float_minor": 50000,
        },
    )
    assert rejected_client_authority.status_code == 422

    opened = client.post(
        f"/api/pos/locations/{location}/shifts",
        headers={**headers, "Idempotency-Key": "shift-open-vertical-001"},
        json={"shift_id": shift_id, "opening_float_minor": 50000},
    )
    assert opened.status_code == 201, opened.text
    assert opened.json()["status"] == "OPEN"
    assert opened.json()["cashier_principal_id"] == principal
    assert opened.json()["currency"] == "ZAR"
    assert opened.json()["opened_at"]
    assert opened.json()["expected_drawer_balance_minor"] == 50000
    open_replay = client.post(
        f"/api/pos/locations/{location}/shifts",
        headers={**headers, "Idempotency-Key": "shift-open-vertical-001"},
        json={"shift_id": shift_id, "opening_float_minor": 50000},
    )
    assert open_replay.status_code == 201
    assert open_replay.json() == opened.json()

    rejected_open = client.post(
        f"/api/pos/locations/{location}/shifts",
        headers={**headers, "Idempotency-Key": "shift-open-forged-001"},
        json={
            "shift_id": "forged-shift", "currency": "USD",
            "opened_at": "2099-12-19T08:00:00+02:00",
            "opening_float_minor": 50000,
        },
    )
    assert rejected_open.status_code == 422

    sale_path = f"/api/pos/locations/{location}/sales"
    sale = client.post(
        sale_path,
        headers={**headers, "Idempotency-Key": "sale-shift-vertical-001"},
        json={**_sale_payload(), "sale_id": sale_id},
    )
    assert sale.status_code == 201, sale.text
    assert sale.json()["total_minor"] == 2500

    cash = client.post(
        f"{sale_path}/{sale_id}/cash-tenders",
        headers={**headers, "Idempotency-Key": "cash-shift-vertical-001"},
        json={"cash_received_minor": 2500, "evidence_id": "cash-shift-evidence-001"},
    )
    assert cash.status_code == 201, cash.text
    assert cash.json()["evidence_type"] == "CASH_TENDER"
    assert cash.json()["evidence"]["change_due_minor"] == 0

    attached = client.post(
        f"/api/pos/locations/{location}/shifts/{shift_id}/cash-evidence",
        headers=headers,
        json={"sale_id": sale_id, "evidence_id": "cash-shift-evidence-001"},
    )
    assert attached.status_code == 200, attached.text
    assert attached.json()["expected_drawer_balance_minor"] == 52500
    assert len(attached.json()["cash_entries"]) == 1

    shift_path = f"/api/pos/locations/{location}/shifts/{shift_id}"
    open_readback = client.get(shift_path, headers=headers)
    assert open_readback.status_code == 200
    assert open_readback.json()["expected_drawer_balance_minor"] == 52500

    close_payload = {"closing_counted_cash_minor": 52400}
    close_headers = {**headers, "Idempotency-Key": "shift-close-vertical-001"}
    closed = client.post(f"{shift_path}/close", headers=close_headers, json=close_payload)
    assert closed.status_code == 200, closed.text
    closed_record = closed.json()
    assert closed_record["status"] == "CLOSED"
    assert closed_record["closed_at"]
    rejected_close = client.post(
        f"{shift_path}/close",
        headers={**headers, "Idempotency-Key": "shift-close-forged-001"},
        json={
            "closed_at": "2099-12-19T17:00:00+02:00",
            "closing_counted_cash_minor": 52400,
        },
    )
    assert rejected_close.status_code == 422
    assert closed_record["expected_drawer_balance_minor"] == 52500
    assert closed_record["closing_variance_minor"] == -100
    assert closed_record["closed_by_principal_id"] == principal

    exact_replay = client.post(f"{shift_path}/close", headers=close_headers, json=close_payload)
    assert exact_replay.status_code == 200
    assert exact_replay.json() == closed_record

    divergent_replay = client.post(
        f"{shift_path}/close",
        headers=close_headers,
        json={**close_payload, "closing_counted_cash_minor": 53000},
    )
    assert divergent_replay.status_code == 409

    historical = client.get(shift_path, headers=headers)
    assert historical.status_code == 200
    assert historical.json() == closed_record
    persisted = database.get_collection("pos_cashier_shifts").find_one({
        "tenant_id": tenant, "location_id": location, "shift_id": shift_id,
    })
    assert persisted is not None
    assert persisted["status"] == "CLOSED"
    assert persisted["closing_variance_minor"] == -100
    assert persisted["cash_up_fingerprint"]
    assert len(persisted["cash_entries"]) == 1
    assert persisted["cash_entries"][0]["evidence_id"] == "cash-shift-evidence-001"
    assert database.get_collection("pos_cashier_shifts").count_documents({
        "tenant_id": tenant, "location_id": location,
    }) == 1


# ARTIFACT: test_pos_workspace_http_real_mongo.py
# VERSION: v1.5.2-POS-STANDARD-TAX-CATEGORY
# AUTHORITY BOUNDARY: Synthetic HTTP-to-real-replica-set proof after injected authenticated IAM context.
# TENANT POSTURE: Random disposable tenant, cashier, POS entitlement and assigned shop.
# FAIL-CLOSED POSTURE: Exact close replay is stable; divergent replay rejects; closed readback is immutable.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; drawer cash-up does not settle or move funds.
# END OF WILSY OS SOVEREIGN ARTIFACT

