"""Disposable Mongo replica-set certificate for POS purchase orders and goods receipts.

TITLE: POS Procurement Real Mongo Certificate
VERSION: v1.0.1-POS-PROCUREMENT-PER-TEST-ISOLATION
AUTHORITY: Test-only; procurement registry owns PO/GRN persistence and inventory posting.
EPITOME: Proves maker-checker approval, partial/full receipt, exact replay and atomic inventory ledger posting.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_pos_procurement_real_mongo.py
COLLABORATION / OWNERSHIP: Vendor identity, retail catalogue, procurement and inventory domains.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.1-POS-PROCUREMENT-PER-TEST-ISOLATION gives each procurement replica-set certificate a fresh UUID database so receipt and stock rollback assertions are isolated.  adds disposable replica-set tests for PO lifecycle, partial receipt, over-receipt and stock posting.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic vendor/product fixtures only; isolated temporary database.
TENANT BOUNDARY: All PO, receipt, progress and inventory records are tenant/location fenced.
AUTHORITY BOUNDARY: Registry persistence certificate only; no route IAM, supplier validation or sale finalization claim.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
TRANSACTION BOUNDARY: Every mutation uses explicit caller-owned Mongo transaction/session.
FAIL-CLOSED DECLARATION: Maker-checker violation, over-receipt, divergent replay and insufficient stock reject with rollback.
"""
from __future__ import annotations

import os
import uuid

import pytest
from pymongo import MongoClient

from tools.eos.saas.billing.pos_inventory_movement_registry import POSInventoryMovementRegistry
from tools.eos.saas.billing.pos_procurement_registry import (
    POSProcurementRegistry,
    POSProcurementRegistryError,
)
from tools.eos.saas.domain.pos_inventory_movement import POSInventoryMovementType
from tools.eos.saas.domain.pos_procurement import (
    POSGoodsReceipt,
    POSGoodsReceiptLine,
    POSPurchaseOrder,
    POSPurchaseOrderLine,
    POSPurchaseOrderStatus,
)


URI = os.environ.get("TEST_VENDOR_MONGO_URI", "").strip()


@pytest.fixture
def runtime():
    if not URI:
        raise RuntimeError("TEST_VENDOR_MONGO_URI is required")
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")
    database = client[f"pos_procurement_{uuid.uuid4().hex}"]
    orders, events = database["orders"], database["events"]
    receipts, progress = database["receipts"], database["progress"]
    movements, positions = database["movements"], database["positions"]
    POSProcurementRegistry.ensure_indexes(orders, events, receipts, progress)
    POSInventoryMovementRegistry.ensure_indexes(movements, positions)
    yield client, orders, events, receipts, progress, movements, positions
    client.drop_database(database.name)
    client.close()


def make_order(*, quantity=10, tenant="tenant-a", po_id=None):
    return POSPurchaseOrder(
        tenant_id=tenant,
        purchase_order_id=po_id or f"po-{uuid.uuid4().hex}",
        vendor_id="vendor-synthetic-001",
        receiving_location_id="shop-01",
        currency="ZAR",
        lines=(
            POSPurchaseOrderLine(
                line_id="line-001",
                product_id="product-001",
                product_revision=1,
                sku_snapshot="SKU-001",
                description_snapshot="Synthetic Coffee 250g",
                quantity_ordered=quantity,
                unit_cost_minor=1200,
                unit="EACH",
            ),
        ),
        status=POSPurchaseOrderStatus.DRAFT,
        revision=1,
        created_by_principal_id="maker-001",
        created_at="2026-12-19T10:00:00+02:00",
    )


def run(client, callback):
    with client.start_session() as session:
        return session.with_transaction(lambda active: callback(active))


def create_and_approve(runtime, *, quantity=10):
    client, orders, events, receipts, progress, movements, positions = runtime
    order = make_order(quantity=quantity)
    run(client, lambda session: POSProcurementRegistry.create_order(
        order, f"create:{order.purchase_order_id}", orders, events, progress,
        session=session,
    ))
    approved = run(client, lambda session: POSProcurementRegistry.approve_order(
        order.tenant_id, order.purchase_order_id, 1, "checker-001",
        "2026-12-19T10:30:00+02:00", f"approve:{order.purchase_order_id}",
        orders, events, session=session,
    ))
    return order, approved


def make_receipt(order, *, quantity, receipt_id=None, key=None):
    return POSGoodsReceipt(
        tenant_id=order.tenant_id,
        goods_receipt_id=receipt_id or f"grn-{uuid.uuid4().hex}",
        purchase_order_id=order.purchase_order_id,
        vendor_id=order.vendor_id,
        location_id=order.receiving_location_id,
        received_by_principal_id="receiver-001",
        received_at="2026-12-19T11:00:00+02:00",
        idempotency_key=key or f"grn-key-{uuid.uuid4().hex}",
        lines=(
            POSGoodsReceiptLine(
                purchase_order_line_id="line-001",
                product_id="product-001",
                product_revision=1,
                quantity_received=quantity,
                unit="EACH",
            ),
        ),
    )


def post(runtime, receipt):
    client, orders, events, receipts, progress, movements, positions = runtime
    return run(client, lambda session: POSProcurementRegistry.post_goods_receipt(
        receipt, orders, receipts, progress, events, movements, positions,
        session=session,
    ))


def test_real_mongo_maker_checker_partial_receipt_exact_replay_and_completion(runtime):
    client, orders, events, receipts, progress, movements, positions = runtime
    order, approved = create_and_approve(runtime, quantity=10)
    assert approved.status is POSPurchaseOrderStatus.APPROVED
    first = make_receipt(order, quantity=4, receipt_id=f"grn-a-{uuid.uuid4().hex}")
    post(runtime, first)
    post(runtime, first)
    partial = run(client, lambda session: POSProcurementRegistry.get_order(
        order.tenant_id, order.purchase_order_id, orders, session=session
    ))
    position = positions.find_one({
        "tenant_id": order.tenant_id, "location_id": order.receiving_location_id,
        "product_id": "product-001",
    })
    assert partial.status is POSPurchaseOrderStatus.PARTIALLY_RECEIVED
    assert position["on_hand"] == 4
    assert movements.count_documents({"tenant_id": order.tenant_id}) == 1
    second = make_receipt(order, quantity=6, receipt_id=f"grn-b-{uuid.uuid4().hex}")
    post(runtime, second)
    completed = run(client, lambda session: POSProcurementRegistry.get_order(
        order.tenant_id, order.purchase_order_id, orders, session=session
    ))
    final_position = positions.find_one({
        "tenant_id": order.tenant_id, "location_id": order.receiving_location_id,
        "product_id": "product-001",
    })
    assert completed.status is POSPurchaseOrderStatus.RECEIVED
    assert final_position["on_hand"] == 10
    assert movements.count_documents({"tenant_id": order.tenant_id}) == 2


def test_real_mongo_over_receipt_rejects_and_rolls_back_every_record(runtime):
    client, orders, events, receipts, progress, movements, positions = runtime
    order, _ = create_and_approve(runtime, quantity=10)
    first = make_receipt(order, quantity=8, receipt_id=f"grn-first-{uuid.uuid4().hex}")
    post(runtime, first)
    excessive = make_receipt(order, quantity=3, receipt_id=f"grn-excess-{uuid.uuid4().hex}")
    with pytest.raises(POSProcurementRegistryError, match="POS_PROCUREMENT_OVER_RECEIPT"):
        post(runtime, excessive)
    assert receipts.count_documents({
        "tenant_id": order.tenant_id, "goods_receipt_id": excessive.goods_receipt_id
    }) == 0
    assert movements.count_documents({
        "tenant_id": order.tenant_id, "source_id": excessive.goods_receipt_id
    }) == 0
    position = positions.find_one({"tenant_id": order.tenant_id})
    assert position["on_hand"] == 8


def test_real_mongo_purchase_order_tenant_fence_and_maker_checker(runtime):
    client, orders, events, receipts, progress, movements, positions = runtime
    order = make_order()
    run(client, lambda session: POSProcurementRegistry.create_order(
        order, f"create:{order.purchase_order_id}", orders, events, progress,
        session=session,
    ))
    with pytest.raises(POSProcurementRegistryError, match="POS_PROCUREMENT_ORDER_NOT_FOUND"):
        run(client, lambda session: POSProcurementRegistry.get_order(
            "tenant-other", order.purchase_order_id, orders, session=session
        ))
    with pytest.raises(POSProcurementRegistryError, match="POS_PO_MAKER_CHECKER_SEPARATION_REQUIRED"):
        run(client, lambda session: POSProcurementRegistry.approve_order(
            order.tenant_id, order.purchase_order_id, 1, order.created_by_principal_id,
            "2026-12-19T10:30:00+02:00", f"approve:{order.purchase_order_id}",
            orders, events, session=session,
        ))


# ARTIFACT: test_pos_procurement_real_mongo.py
# VERSION: v1.0.1-POS-PROCUREMENT-PER-TEST-ISOLATION
# AUTHORITY BOUNDARY: Disposable real-Mongo procurement persistence certificate only.
# TENANT POSTURE: Synthetic vendor, product, tenant and shop fixtures only.
# FAIL-CLOSED POSTURE: Maker-checker violation and over-receipt reject; transaction rollback leaves no receipt or stock movement.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment or settlement execution is invoked.
# END OF WILSY OS SOVEREIGN ARTIFACT
