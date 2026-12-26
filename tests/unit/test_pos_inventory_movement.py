"""Unit contracts for canonical append-only POS inventory movements.

TITLE: POS Inventory Movement Domain Tests
VERSION: v1.0.2-POS-ADJUSTMENT-REASON-POSITIVE-CASES
AUTHORITY: Test-only; inventory domain owns physical movement semantics.
EPITOME: Proves signed quantity direction, tenant/source identity, transfer pairing requirements and fail-closed validation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_pos_inventory_movement.py
COLLABORATION / OWNERSHIP: POS inventory movement domain and EOS certification.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.2-POS-ADJUSTMENT-REASON-POSITIVE-CASES supplies an explicit synthetic reason to positive signed-quantity adjustment cases while retaining the negative missing-reason assertion.  asserts adjustment reasons are mandatory. v1.0.0-POS-INVENTORY-MOVEMENT-TESTS adds synthetic receipt, sale, return, adjustment and transfer contract tests.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic product, location and principal identifiers only.
TENANT BOUNDARY: Every movement binds exact tenant, location and product identity.
AUTHORITY BOUNDARY: Domain tests only; no registry persistence or authorization claim.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
FAIL-CLOSED DECLARATION: Invalid identity, actor, source, quantity, timestamp and transfer pairing rejects.
"""
import pytest

from tools.eos.saas.domain.pos_inventory_movement import (
    POSInventoryMovement,
    POSInventoryMovementType,
)


def movement(kind=POSInventoryMovementType.RECEIPT, **overrides):
    values = {
        "tenant_id": "tenant-a",
        "location_id": "shop-01",
        "movement_id": "movement-001",
        "product_id": "product-001",
        "product_revision": 1,
        "movement_type": kind,
        "quantity": 5,
        "unit": "EACH",
        "source_type": "GOODS_RECEIPT",
        "source_id": "receipt-001",
        "idempotency_key": "movement-idem-001",
        "occurred_at": "2026-12-19T10:00:00+02:00",
        "recorded_by_principal_id": "principal-cashier",
    }
    values.update(overrides)
    return POSInventoryMovement(**values)


@pytest.mark.parametrize(
    ("kind", "expected"),
    [
        (POSInventoryMovementType.RECEIPT, 5),
        (POSInventoryMovementType.CUSTOMER_RETURN, 5),
        (POSInventoryMovementType.TRANSFER_IN, 5),
        (POSInventoryMovementType.ADJUSTMENT_INCREASE, 5),
        (POSInventoryMovementType.SALE, -5),
        (POSInventoryMovementType.SUPPLIER_RETURN, -5),
        (POSInventoryMovementType.TRANSFER_OUT, -5),
        (POSInventoryMovementType.ADJUSTMENT_DECREASE, -5),
    ],
)
def test_movement_type_has_canonical_signed_quantity(kind, expected):
    extra = {"transfer_id": "transfer-001"} if kind in {
        POSInventoryMovementType.TRANSFER_IN,
        POSInventoryMovementType.TRANSFER_OUT,
    } else {}
    if kind in {POSInventoryMovementType.ADJUSTMENT_INCREASE, POSInventoryMovementType.ADJUSTMENT_DECREASE}:
        extra["reason"] = "Synthetic signed-quantity adjustment test"
    value = movement(kind, **extra)
    assert value.quantity_delta == expected
    assert value.to_dict()["quantity_delta"] == expected


@pytest.mark.parametrize(
    ("overrides", "error"),
    [
        ({"quantity": 0}, "POS_INVENTORY_QUANTITY_INVALID"),
        ({"quantity": True}, "POS_INVENTORY_QUANTITY_INVALID"),
        ({"product_revision": 0}, "POS_INVENTORY_PRODUCT_REVISION_INVALID"),
        ({"recorded_by_principal_id": ""}, "POS_INVENTORY_ACTOR_REQUIRED"),
        ({"source_id": ""}, "POS_INVENTORY_SOURCE_ID_REQUIRED"),
        ({"occurred_at": "2026-12-19T10:00:00"}, "POS_INVENTORY_TIMESTAMP_INVALID"),
        ({"movement_id": "not a valid id"}, "POS_INVENTORY_MOVEMENT_ID_INVALID"),
    ],
)
def test_invalid_movement_contract_rejects(overrides, error):
    with pytest.raises(ValueError, match=error):
        movement(**overrides)


def test_transfer_requires_transfer_id():
    with pytest.raises(ValueError, match="POS_INVENTORY_TRANSFER_ID_REQUIRED"):
        movement(POSInventoryMovementType.TRANSFER_OUT)


def test_non_transfer_rejects_unexpected_transfer_id():
    with pytest.raises(ValueError, match="POS_INVENTORY_TRANSFER_ID_UNEXPECTED"):
        movement(transfer_id="transfer-001")


def test_adjustment_carries_explicit_reason():
    value = movement(
        POSInventoryMovementType.ADJUSTMENT_DECREASE,
        reason="Approved physical stocktake variance",
    )
    assert value.reason == "Approved physical stocktake variance"


def test_adjustment_without_reason_rejects():
    with pytest.raises(ValueError, match="POS_INVENTORY_ADJUSTMENT_REASON_REQUIRED"):
        movement(POSInventoryMovementType.ADJUSTMENT_INCREASE)


def test_movement_is_immutable():
    value = movement()
    with pytest.raises((AttributeError, TypeError)):
        value.quantity = 100


# ARTIFACT: test_pos_inventory_movement.py
# VERSION: v1.0.2-POS-ADJUSTMENT-REASON-POSITIVE-CASES
# AUTHORITY BOUNDARY: Synthetic inventory domain tests only; no persistence or authorization claim.
# TENANT POSTURE: Every test uses explicit synthetic tenant, shop and product scope.
# FAIL-CLOSED POSTURE: Invalid movement, actor, source, quantity and transfer metadata reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no funds are executed or settled.
# END OF WILSY OS SOVEREIGN ARTIFACT
