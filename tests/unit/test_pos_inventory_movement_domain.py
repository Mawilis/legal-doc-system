"""Unit contracts for canonical POS inventory movement semantics.

TITLE: POS Inventory Movement Domain Tests
VERSION: v1.0.1-POS-ADJUSTMENT-REASON-POSITIVE-CASES
AUTHORITY: Test-only; inventory movement domain owns physical event semantics.
EPITOME: Proves signed movement direction, immutable facts, tenant scope and transfer constraints.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_pos_inventory_movement_domain.py
COLLABORATION / OWNERSHIP: POS inventory domain and EOS certification.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.1-POS-ADJUSTMENT-REASON-POSITIVE-CASES supplies an explicit synthetic reason to positive adjustment direction cases under the current domain contract.  adds synthetic receipt, sale, return, adjustment and transfer contract tests.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic stock movements only; no live tenant or customer data.
TENANT BOUNDARY: Every fixture binds a tenant, location and canonical product identity.
AUTHORITY BOUNDARY: Domain semantics only; no persistence, authorization or sale finalization claim.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
FAIL-CLOSED DECLARATION: Invalid quantity, timestamp, source, actor and transfer identity reject.
"""
from dataclasses import FrozenInstanceError

import pytest

from tools.eos.saas.domain.pos_inventory_movement import (
    POSInventoryMovement,
    POSInventoryMovementType,
)


def movement(**overrides):
    values = {
        "tenant_id": "tenant-a",
        "location_id": "shop-01",
        "movement_id": "move-001",
        "product_id": "product-001",
        "product_revision": 1,
        "movement_type": POSInventoryMovementType.RECEIPT,
        "quantity": 12,
        "unit": "EACH",
        "source_type": "GOODS_RECEIPT",
        "source_id": "receipt-001",
        "idempotency_key": "receipt-line-001",
        "occurred_at": "2026-12-19T10:00:00+02:00",
        "recorded_by_principal_id": "principal-001",
    }
    values.update(overrides)
    return POSInventoryMovement(**values)


@pytest.mark.parametrize(
    ("movement_type", "expected"),
    [
        (POSInventoryMovementType.RECEIPT, 12),
        (POSInventoryMovementType.CUSTOMER_RETURN, 12),
        (POSInventoryMovementType.TRANSFER_IN, 12),
        (POSInventoryMovementType.ADJUSTMENT_INCREASE, 12),
        (POSInventoryMovementType.SALE, -12),
        (POSInventoryMovementType.SUPPLIER_RETURN, -12),
        (POSInventoryMovementType.TRANSFER_OUT, -12),
        (POSInventoryMovementType.ADJUSTMENT_DECREASE, -12),
    ],
)
def test_movement_type_has_canonical_signed_quantity(movement_type, expected):
    extra = {"transfer_id": "transfer-001"} if movement_type in {
        POSInventoryMovementType.TRANSFER_IN, POSInventoryMovementType.TRANSFER_OUT
    } else {}
    if movement_type in {POSInventoryMovementType.ADJUSTMENT_INCREASE, POSInventoryMovementType.ADJUSTMENT_DECREASE}:
        extra["reason"] = "Synthetic signed-quantity adjustment test"
    assert movement(movement_type=movement_type, **extra).quantity_delta == expected


def test_movement_serializes_tenant_location_product_and_source_provenance():
    value = movement()
    serialized = value.to_dict()
    assert serialized["tenant_id"] == "tenant-a"
    assert serialized["location_id"] == "shop-01"
    assert serialized["product_id"] == "product-001"
    assert serialized["source_type"] == "GOODS_RECEIPT"
    assert serialized["quantity_delta"] == 12


def test_movement_is_immutable():
    value = movement()
    with pytest.raises(FrozenInstanceError):
        value.quantity = 100


@pytest.mark.parametrize(
    ("overrides", "error"),
    [
        ({"quantity": 0}, "POS_INVENTORY_QUANTITY_INVALID"),
        ({"quantity": True}, "POS_INVENTORY_QUANTITY_INVALID"),
        ({"product_revision": 0}, "POS_INVENTORY_PRODUCT_REVISION_INVALID"),
        ({"occurred_at": "2026-12-19T10:00:00"}, "POS_INVENTORY_TIMESTAMP_INVALID"),
        ({"source_id": ""}, "POS_INVENTORY_SOURCE_ID_REQUIRED"),
        ({"recorded_by_principal_id": ""}, "POS_INVENTORY_ACTOR_REQUIRED"),
        ({"movement_type": "SALE"}, "POS_INVENTORY_MOVEMENT_TYPE_INVALID"),
    ],
)
def test_invalid_movement_facts_fail_closed(overrides, error):
    with pytest.raises(ValueError, match=error):
        movement(**overrides)


def test_transfer_requires_transfer_identity_and_non_transfer_rejects_it():
    with pytest.raises(ValueError, match="POS_INVENTORY_TRANSFER_ID_REQUIRED"):
        movement(movement_type=POSInventoryMovementType.TRANSFER_OUT)
    with pytest.raises(ValueError, match="POS_INVENTORY_TRANSFER_ID_UNEXPECTED"):
        movement(transfer_id="transfer-001")


# ARTIFACT: test_pos_inventory_movement_domain.py
# VERSION: v1.0.1-POS-ADJUSTMENT-REASON-POSITIVE-CASES
# AUTHORITY BOUNDARY: Synthetic domain tests only; no persistence or runtime authorization claim.
# TENANT POSTURE: Every test binds tenant, location and product scope.
# FAIL-CLOSED POSTURE: Invalid event facts and transfer pairing reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no financial execution is invoked.
# END OF WILSY OS SOVEREIGN ARTIFACT
