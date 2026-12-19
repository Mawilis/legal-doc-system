"""Unit contracts for POS purchase orders and goods receipts.

TITLE: POS Procurement Domain Tests
VERSION: v1.0.1-POS-PROCUREMENT-DOMAIN-TESTS
AUTHORITY: Test-only; procurement domain owns PO and GRN semantics.
EPITOME: Proves immutable PO snapshots, maker-checker approval, currency and receipt line constraints.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_pos_procurement_domain.py
COLLABORATION / OWNERSHIP: Vendor identity, retail catalogue, procurement and inventory domains.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.1-POS-PROCUREMENT-DOMAIN-TESTS corrects slotted dataclass and timestamp rejection cases; v1.0.0-POS-PROCUREMENT-DOMAIN-TESTS adds synthetic PO approval and partial receipt contract tests.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic vendor/product fixtures only.
TENANT BOUNDARY: All order and receipt fixtures are tenant and location scoped.
AUTHORITY BOUNDARY: Domain contracts only; no approval IAM, vendor validation or persistence certification.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
FAIL-CLOSED DECLARATION: Invalid maker-checker provenance, duplicate lines, amounts, timestamps and receipt scope reject.
"""
from dataclasses import FrozenInstanceError

import pytest

from tools.eos.saas.domain.pos_procurement import (
    POSGoodsReceipt,
    POSGoodsReceiptLine,
    POSPurchaseOrder,
    POSPurchaseOrderLine,
    POSPurchaseOrderStatus,
)


def line(**changes):
    values = {
        "line_id": "line-001",
        "product_id": "product-001",
        "product_revision": 1,
        "sku_snapshot": "SKU-001",
        "description_snapshot": "Synthetic Coffee 250g",
        "quantity_ordered": 10,
        "unit_cost_minor": 1200,
        "unit": "EACH",
    }
    values.update(changes)
    return POSPurchaseOrderLine(**values)


def order(**changes):
    values = {
        "tenant_id": "tenant-a",
        "purchase_order_id": "po-001",
        "vendor_id": "vendor-001",
        "receiving_location_id": "shop-01",
        "currency": "ZAR",
        "lines": (line(),),
        "status": POSPurchaseOrderStatus.DRAFT,
        "revision": 1,
        "created_by_principal_id": "maker-001",
        "created_at": "2026-12-19T10:00:00+02:00",
    }
    values.update(changes)
    return POSPurchaseOrder(**values)


def receipt(**changes):
    values = {
        "tenant_id": "tenant-a",
        "goods_receipt_id": "grn-001",
        "purchase_order_id": "po-001",
        "vendor_id": "vendor-001",
        "location_id": "shop-01",
        "received_by_principal_id": "receiver-001",
        "received_at": "2026-12-19T11:00:00+02:00",
        "idempotency_key": "grn-key-001",
        "lines": (
            POSGoodsReceiptLine(
                purchase_order_line_id="line-001",
                product_id="product-001",
                product_revision=1,
                quantity_received=4,
                unit="EACH",
            ),
        ),
    }
    values.update(changes)
    return POSGoodsReceipt(**values)


def test_purchase_order_snapshots_product_terms_and_minor_unit_total():
    value = order()
    assert value.ordered_total_minor == 12000
    assert value.to_dict()["lines"][0]["description_snapshot"] == "Synthetic Coffee 250g"


def test_approved_purchase_order_requires_independent_checker():
    with pytest.raises(ValueError, match="POS_PO_MAKER_CHECKER_SEPARATION_REQUIRED"):
        order(
            status=POSPurchaseOrderStatus.APPROVED,
            approved_by_principal_id="maker-001",
            approved_at="2026-12-19T10:30:00+02:00",
        )
    approved = order(
        status=POSPurchaseOrderStatus.APPROVED,
        revision=2,
        approved_by_principal_id="checker-001",
        approved_at="2026-12-19T10:30:00+02:00",
    )
    assert approved.status is POSPurchaseOrderStatus.APPROVED


def test_purchase_order_and_receipt_are_immutable():
    value = order()
    with pytest.raises(FrozenInstanceError):
        value.vendor_id = "other"
    grn = receipt()
    with pytest.raises(FrozenInstanceError):
        grn.goods_receipt_id = "other"


def test_rejects_duplicate_purchase_order_lines():
    with pytest.raises(ValueError, match="POS_PO_DUPLICATE_LINE"):
        order(lines=(line(), line()))


@pytest.mark.parametrize(
    ("changes", "error"),
    [
        ({"currency": "R"}, "POS_PO_CURRENCY_INVALID"),
        ({"quantity_ordered": 0}, "POS_PO_QUANTITY_INVALID"),
        ({"unit_cost_minor": -1}, "POS_PO_UNIT_COST_INVALID"),
        ({"created_at": "2026-12-19T10:00:00"}, "POS_PO_CREATED_AT_INVALID"),
    ],
)
def test_invalid_purchase_order_terms_reject(changes, error):
    if "quantity_ordered" in changes or "unit_cost_minor" in changes:
        existing = line()
        values = {key: getattr(existing, key) for key in existing.__dataclass_fields__}
        values.update(changes)
        with pytest.raises(ValueError, match=error):
            POSPurchaseOrderLine(**values)
    else:
        with pytest.raises(ValueError, match=error):
            order(**changes)


def test_goods_receipt_is_partial_and_binds_po_line_and_location():
    value = receipt()
    assert value.lines[0].quantity_received == 4
    assert value.location_id == "shop-01"


@pytest.mark.parametrize(
    ("changes", "error"),
    [
        ({"quantity_received": 0}, "POS_GRN_QUANTITY_INVALID"),
        ({"product_revision": 0}, "POS_GRN_PRODUCT_REVISION_INVALID"),
    ],
)
def test_invalid_goods_receipt_line_rejects(changes, error):
    line_changes = {"quantity_received": 4, "product_revision": 1}
    line_changes.update(changes)
    with pytest.raises(ValueError, match=error):
        POSGoodsReceiptLine(
            purchase_order_line_id="line-001",
            product_id="product-001",
            unit="EACH",
            **line_changes,
        )


def test_goods_receipt_rejects_naive_timestamp():
    with pytest.raises(ValueError, match="POS_GRN_RECEIVED_AT_INVALID"):
        receipt(received_at="2026-12-19T11:00:00")


# ARTIFACT: test_pos_procurement_domain.py
# VERSION: v1.0.1-POS-PROCUREMENT-DOMAIN-TESTS
# AUTHORITY BOUNDARY: Synthetic PO/GRN domain tests only; no runtime approval authority.
# TENANT POSTURE: All fixtures bind exact tenant, vendor and location.
# FAIL-CLOSED POSTURE: Invalid approval provenance, quantities, currency and timestamps reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment execution is invoked.
# END OF WILSY OS SOVEREIGN ARTIFACT
