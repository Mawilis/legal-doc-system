"""Disposable Mongo replica-set certificate for POS inventory movement persistence.

TITLE: POS Inventory Movement Real Mongo Certificate
VERSION: v1.2.1-POS-INVENTORY-PER-TEST-ISOLATION
AUTHORITY: Test-only; inventory registry owns append-only ledger persistence semantics.
EPITOME: Proves tenant/location uniqueness, replay, atomic stock projection, negative-stock guard and transaction rollback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_pos_inventory_movement_real_mongo.py
COLLABORATION / OWNERSHIP: POS inventory domain, registry and disposable Mongo replica-set certification.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.2.1-POS-INVENTORY-PER-TEST-ISOLATION gives each replica-set certificate a fresh UUID database so ledger and stock assertions cannot inherit another test's movements.  isolates each test's default idempotency key to prevent cross-test collisions. v1.1.0-POS-INVENTORY-MOVEMENT-REAL-MONGO certifies active-transaction reads and atomic paired transfers. v1.0.0-POS-INVENTORY-MOVEMENT-REAL-MONGO adds real Mongo receipt, sale, replay, tenant isolation and rollback scenarios.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic tenant/product fixtures only; unique disposable database per test module.
TENANT BOUNDARY: Every query and unique key is tenant/location scoped.
AUTHORITY BOUNDARY: Registry persistence certificate only; no POS route, purchase approval or sale finalization claim.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
TRANSACTION BOUNDARY: Tests use explicit caller-owned Mongo sessions and transactions.
FAIL-CLOSED DECLARATION: Missing replica set, divergent replay, negative stock, unit mismatch and corrupt fingerprints fail explicitly.
"""
from __future__ import annotations

import os
import uuid

import pytest
from pymongo import MongoClient

from tools.eos.saas.billing.pos_inventory_movement_registry import (
    POSInventoryMovementRegistry,
    POSInventoryMovementRegistryError,
)
from tools.eos.saas.domain.pos_inventory_movement import (
    POSInventoryMovement,
    POSInventoryMovementType,
)


URI = os.environ.get("TEST_VENDOR_MONGO_URI", "").strip()


@pytest.fixture
def runtime():
    if not URI:
        raise RuntimeError("TEST_VENDOR_MONGO_URI is required")
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")
    database = client[f"pos_inventory_movement_{uuid.uuid4().hex}"]
    movements, positions = database["movements"], database["positions"]
    POSInventoryMovementRegistry.ensure_indexes(movements, positions)
    yield client, movements, positions
    client.drop_database(database.name)
    client.close()


def event(
    *, tenant="tenant-a", location="shop-01", movement_id=None,
    movement_type=POSInventoryMovementType.RECEIPT, quantity=12,
    unit="EACH", source_type="GOODS_RECEIPT", source_id="receipt-001",
    idempotency_key=None, product_id="product-001",
):
    return POSInventoryMovement(
        tenant_id=tenant,
        location_id=location,
        movement_id=movement_id or f"movement-{uuid.uuid4().hex}",
        product_id=product_id,
        product_revision=1,
        movement_type=movement_type,
        quantity=quantity,
        unit=unit,
        source_type=source_type,
        source_id=source_id,
        idempotency_key=idempotency_key or f"idem-{uuid.uuid4().hex}",
        occurred_at="2026-12-19T10:00:00+02:00",
        recorded_by_principal_id="synthetic-cashier-001",
    )


def append(client, movement, movements, positions):
    with client.start_session() as session:
        return session.with_transaction(
            lambda active: POSInventoryMovementRegistry.append(
                movement, movements, positions, session=active
            )
        )


def test_real_mongo_receipt_sale_and_exact_idempotency_replay(runtime):
    client, movements, positions = runtime
    receipt = event()
    append(client, receipt, movements, positions)
    append(client, receipt, movements, positions)
    sale = event(
        movement_type=POSInventoryMovementType.SALE,
        quantity=5,
        source_type="POS_SALE",
        source_id="sale-001",
        idempotency_key="sale-line-001",
    )
    append(client, sale, movements, positions)
    position = positions.find_one({
        "tenant_id": "tenant-a", "location_id": "shop-01", "product_id": "product-001"
    })
    assert position["on_hand"] == 7
    assert position["version"] == 2
    assert movements.count_documents({"tenant_id": "tenant-a"}) == 2


def test_real_mongo_divergent_replay_and_negative_stock_roll_back(runtime):
    client, movements, positions = runtime
    receipt = event()
    append(client, receipt, movements, positions)
    changed = event(
        movement_id=receipt.movement_id,
        quantity=13,
        idempotency_key=receipt.idempotency_key,
    )
    with client.start_session() as session:
        with pytest.raises(POSInventoryMovementRegistryError, match="POS_INVENTORY_REPLAY_CONFLICT"):
            session.with_transaction(
                lambda active: POSInventoryMovementRegistry.append(
                    changed, movements, positions, session=active
                )
            )
    excessive_sale = event(
        movement_type=POSInventoryMovementType.SALE,
        quantity=13,
        source_type="POS_SALE",
        source_id="sale-too-large",
        idempotency_key="sale-too-large-line",
    )
    with client.start_session() as session:
        with pytest.raises(
            POSInventoryMovementRegistryError,
            match="POS_INVENTORY_INSUFFICIENT_STOCK_OR_UNIT_MISMATCH",
        ):
            session.with_transaction(
                lambda active: POSInventoryMovementRegistry.append(
                    excessive_sale, movements, positions, session=active
                )
            )
    assert movements.count_documents({"tenant_id": "tenant-a"}) == 1
    assert positions.find_one({"tenant_id": "tenant-a"})["on_hand"] == 12


def test_real_mongo_tenant_and_location_fencing(runtime):
    client, movements, positions = runtime
    receipt = event()
    append(client, receipt, movements, positions)
    with client.start_session() as session:
        with session.start_transaction():
            with pytest.raises(POSInventoryMovementRegistryError, match="POS_INVENTORY_MOVEMENT_NOT_FOUND"):
                POSInventoryMovementRegistry.get_movement(
                    "tenant-b", "shop-01", receipt.movement_id, movements, session=session
                )
            missing = POSInventoryMovementRegistry.read_position(
                "tenant-a", "shop-02", "product-001", positions, session=session
            )
    assert missing["exists"] is False
    assert missing["on_hand"] == 0


def test_real_mongo_transfer_pair_is_atomic_and_replay_safe(runtime):
    client, movements, positions = runtime
    seed = event(movement_id="transfer-seed", idempotency_key="transfer-seed-idem")
    append(client, seed, movements, positions)
    transfer_id = f"transfer-{uuid.uuid4().hex}"
    outgoing = POSInventoryMovement(
        tenant_id="tenant-a", location_id="shop-01",
        movement_id=f"out-{transfer_id}", product_id="product-001",
        product_revision=1, movement_type=POSInventoryMovementType.TRANSFER_OUT,
        quantity=4, unit="EACH", source_type="INVENTORY_TRANSFER",
        source_id=transfer_id, idempotency_key=f"out-idem-{transfer_id}",
        occurred_at="2026-12-19T11:00:00+02:00",
        recorded_by_principal_id="synthetic-cashier-001", transfer_id=transfer_id,
    )
    incoming = POSInventoryMovement(
        tenant_id="tenant-a", location_id="shop-02",
        movement_id=f"in-{transfer_id}", product_id="product-001",
        product_revision=1, movement_type=POSInventoryMovementType.TRANSFER_IN,
        quantity=4, unit="EACH", source_type="INVENTORY_TRANSFER",
        source_id=transfer_id, idempotency_key=f"in-idem-{transfer_id}",
        occurred_at="2026-12-19T11:00:00+02:00",
        recorded_by_principal_id="synthetic-cashier-001", transfer_id=transfer_id,
    )
    with client.start_session() as session:
        with session.start_transaction():
            with pytest.raises(POSInventoryMovementRegistryError, match="POS_INVENTORY_TRANSFER_PAIR_REQUIRED"):
                POSInventoryMovementRegistry.append(outgoing, movements, positions, session=session)
            result = POSInventoryMovementRegistry.append_transfer_pair(
                outgoing, incoming, movements, positions, session=session,
            )
            assert result == (outgoing, incoming)
    with client.start_session() as session:
        with session.start_transaction():
            replay = POSInventoryMovementRegistry.append_transfer_pair(
                outgoing, incoming, movements, positions, session=session,
            )
            assert replay == result
    source = positions.find_one({
        "tenant_id": "tenant-a", "location_id": "shop-01", "product_id": "product-001",
    })
    destination = positions.find_one({
        "tenant_id": "tenant-a", "location_id": "shop-02", "product_id": "product-001",
    })
    assert source["on_hand"] == 8
    assert destination["on_hand"] == 4


def test_real_mongo_unit_mismatch_and_corrupt_fingerprint_reject(runtime):
    client, movements, positions = runtime
    receipt = event()
    append(client, receipt, movements, positions)
    wrong_unit = event(
        movement_type=POSInventoryMovementType.RECEIPT,
        quantity=1,
        unit="KG",
        source_id="receipt-kg",
        idempotency_key="receipt-kg-line",
    )
    with client.start_session() as session:
        with pytest.raises(
            POSInventoryMovementRegistryError,
            match="POS_INVENTORY_UNIT_OR_POSITION_CONFLICT",
        ):
            session.with_transaction(
                lambda active: POSInventoryMovementRegistry.append(
                    wrong_unit, movements, positions, session=active
                )
            )
    movements.update_one(
        {"tenant_id": "tenant-a", "location_id": "shop-01", "movement_id": receipt.movement_id},
        {"$set": {"quantity": 999}},
    )
    with client.start_session() as session:
        with session.start_transaction():
            with pytest.raises(POSInventoryMovementRegistryError, match="POS_INVENTORY_MOVEMENT_CORRUPT"):
                POSInventoryMovementRegistry.get_movement(
                    "tenant-a", "shop-01", receipt.movement_id, movements, session=session
                )


# ARTIFACT: test_pos_inventory_movement_real_mongo.py
# VERSION: v1.2.1-POS-INVENTORY-PER-TEST-ISOLATION
# AUTHORITY BOUNDARY: Disposable real-Mongo inventory persistence certificate only.
# TENANT POSTURE: All fixtures and queries use synthetic tenant/location scope.
# FAIL-CLOSED POSTURE: Divergent replay, insufficient stock, unit mismatch and corruption reject; failed transactions roll back.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment or settlement execution is invoked.
# END OF WILSY OS SOVEREIGN ARTIFACT
