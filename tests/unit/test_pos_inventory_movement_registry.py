"""Unit contracts for tenant-fenced POS inventory ledger and stock projection.

TITLE: POS Inventory Movement Registry Tests
VERSION: v1.1.0-POS-INVENTORY-MOVEMENT-REGISTRY-TESTS
AUTHORITY: Test-only; inventory registry owns ledger and projection persistence semantics.
EPITOME: Proves tenant/location fencing, immutable fingerprints, replay and non-negative on-hand updates.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_pos_inventory_movement_registry.py
COLLABORATION / OWNERSHIP: POS inventory domain, registry and EOS certification.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.1.0-POS-INVENTORY-MOVEMENT-REGISTRY-TESTS proves active-transaction enforcement and atomic paired transfer behavior. v1.0.0-POS-INVENTORY-MOVEMENT-REGISTRY-TESTS adds synthetic ledger, exact replay, divergent replay, stock and corruption tests.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic tenant/product fixtures only.
TENANT BOUNDARY: Every read and write is asserted against tenant and location selectors.
AUTHORITY BOUNDARY: Registry persistence tests only; no route admission, purchase approval or sale integration claim.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
TRANSACTION BOUNDARY: Synthetic session double; real replica-set transaction certification is separate.
FAIL-CLOSED DECLARATION: Divergent replay, unit mismatch, insufficient stock and corrupt fingerprints reject.
"""
from copy import deepcopy

import pytest

from tools.eos.saas.billing.pos_inventory_movement_registry import (
    POSInventoryMovementRegistry,
    POSInventoryMovementRegistryError,
)
from tools.eos.saas.domain.pos_inventory_movement import (
    POSInventoryMovement,
    POSInventoryMovementType,
)


class Session:
    has_ended = False
    in_transaction = True

    def with_transaction(self, callback):
        return callback(self)


class Collection:
    def __init__(self):
        self.rows = []
        self.indexes = []

    def create_index(self, keys, **options):
        self.indexes.append((keys, options))
        return options.get("name", "synthetic-index")

    @staticmethod
    def _matches(row, query):
        for key, expected in query.items():
            actual = row
            for part in key.split("."):
                actual = actual.get(part) if isinstance(actual, dict) else None
            if isinstance(expected, dict):
                if "$gte" in expected and not (actual is not None and actual >= expected["$gte"]):
                    return False
            elif actual != expected:
                return False
        return True

    def find_one(self, query, *, session=None):
        for row in self.rows:
            if self._matches(row, query):
                return deepcopy(row)
        return None

    def insert_one(self, document, *, session=None):
        self.rows.append(deepcopy(document))

    def find_one_and_update(
        self, query, update, *, upsert=False, return_document=None, session=None,
    ):
        for row in self.rows:
            if self._matches(row, query):
                row.update(deepcopy(update.get("$set", {})))
                for key, value in update.get("$inc", {}).items():
                    row[key] = row.get(key, 0) + value
                return deepcopy(row)
        if not upsert:
            return None
        row = {
            key: value for key, value in query.items()
            if not isinstance(value, dict)
        }
        row.update(deepcopy(update.get("$setOnInsert", {})))
        row.update(deepcopy(update.get("$set", {})))
        for key, value in update.get("$inc", {}).items():
            row[key] = row.get(key, 0) + value
        self.rows.append(row)
        return deepcopy(row)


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


def test_registry_indexes_scope_ledger_and_positions():
    movements, positions = Collection(), Collection()
    POSInventoryMovementRegistry.ensure_indexes(movements, positions)
    names = {options["name"] for _, options in movements.indexes + positions.indexes}
    assert "uq_pos_inventory_movement" in names
    assert "uq_pos_inventory_idempotency" in names
    assert "uq_pos_inventory_position" in names


def test_append_updates_position_and_exact_replay_does_not_double_count():
    movements, positions, session = Collection(), Collection(), Session()
    event = movement()
    appended = POSInventoryMovementRegistry.append(
        event, movements, positions, session=session
    )
    replayed = POSInventoryMovementRegistry.append(
        event, movements, positions, session=session
    )
    position = POSInventoryMovementRegistry.read_position(
        "tenant-a", "shop-01", "product-001", positions, session=session
    )
    assert appended == replayed == event
    assert position["on_hand"] == 12
    assert position["version"] == 1
    assert len(movements.rows) == 1


def test_divergent_idempotency_replay_rejects():
    movements, positions, session = Collection(), Collection(), Session()
    POSInventoryMovementRegistry.append(movement(), movements, positions, session=session)
    with pytest.raises(POSInventoryMovementRegistryError, match="POS_INVENTORY_REPLAY_CONFLICT"):
        POSInventoryMovementRegistry.append(
            movement(quantity=13), movements, positions, session=session
        )


def test_sale_movement_decrements_stock_and_cannot_make_it_negative():
    movements, positions, session = Collection(), Collection(), Session()
    POSInventoryMovementRegistry.append(
        movement(), movements, positions, session=session
    )
    sale = movement(
        movement_id="move-002",
        movement_type=POSInventoryMovementType.SALE,
        quantity=5,
        source_type="POS_SALE",
        source_id="sale-001",
        idempotency_key="sale-line-001",
    )
    POSInventoryMovementRegistry.append(sale, movements, positions, session=session)
    position = POSInventoryMovementRegistry.read_position(
        "tenant-a", "shop-01", "product-001", positions, session=session
    )
    assert position["on_hand"] == 7
    excessive = movement(
        movement_id="move-003",
        movement_type=POSInventoryMovementType.SALE,
        quantity=8,
        source_type="POS_SALE",
        source_id="sale-002",
        idempotency_key="sale-line-002",
    )
    with pytest.raises(
        POSInventoryMovementRegistryError,
        match="POS_INVENTORY_INSUFFICIENT_STOCK_OR_UNIT_MISMATCH",
    ):
        POSInventoryMovementRegistry.append(
            excessive, movements, positions, session=session
        )


def test_tenant_and_location_reads_do_not_cross_scope():
    movements, positions, session = Collection(), Collection(), Session()
    POSInventoryMovementRegistry.append(
        movement(), movements, positions, session=session
    )
    with pytest.raises(POSInventoryMovementRegistryError, match="POS_INVENTORY_MOVEMENT_NOT_FOUND"):
        POSInventoryMovementRegistry.get_movement(
            "tenant-b", "shop-01", "move-001", movements, session=session
        )
    missing = POSInventoryMovementRegistry.read_position(
        "tenant-a", "shop-02", "product-001", positions, session=session
    )
    assert missing["on_hand"] == 0
    assert missing["exists"] is False


def test_corrupt_movement_fingerprint_rejects():
    movements, positions, session = Collection(), Collection(), Session()
    POSInventoryMovementRegistry.append(
        movement(), movements, positions, session=session
    )
    movements.rows[0]["quantity"] = 999
    with pytest.raises(POSInventoryMovementRegistryError, match="POS_INVENTORY_MOVEMENT_CORRUPT"):
        POSInventoryMovementRegistry.get_movement(
            "tenant-a", "shop-01", "move-001", movements, session=session
        )


def test_inventory_write_requires_active_transaction():
    with pytest.raises(
        POSInventoryMovementRegistryError,
        match="POS_INVENTORY_ACTIVE_TRANSACTION_REQUIRED",
    ):
        POSInventoryMovementRegistry.append(
            movement(), Collection(), Collection(), session=None
        )
    inactive = Session()
    inactive.in_transaction = False
    with pytest.raises(
        POSInventoryMovementRegistryError,
        match="POS_INVENTORY_ACTIVE_TRANSACTION_REQUIRED",
    ):
        POSInventoryMovementRegistry.append(
            movement(), Collection(), Collection(), session=inactive
        )


def test_transfer_requires_atomic_pair_and_updates_both_locations():
    movements, positions, session = Collection(), Collection(), Session()
    POSInventoryMovementRegistry.append(
        movement(), movements, positions, session=session
    )
    transfer_id = "transfer-001"
    transfer_out = movement(
        location_id="shop-01", movement_id="transfer-out-001",
        movement_type=POSInventoryMovementType.TRANSFER_OUT,
        quantity=5, source_type="INVENTORY_TRANSFER",
        source_id=transfer_id, idempotency_key="transfer-out-idem",
        transfer_id=transfer_id,
    )
    transfer_in = movement(
        location_id="shop-02", movement_id="transfer-in-001",
        movement_type=POSInventoryMovementType.TRANSFER_IN,
        quantity=5, source_type="INVENTORY_TRANSFER",
        source_id=transfer_id, idempotency_key="transfer-in-idem",
        transfer_id=transfer_id,
    )
    with pytest.raises(
        POSInventoryMovementRegistryError,
        match="POS_INVENTORY_TRANSFER_PAIR_REQUIRED",
    ):
        POSInventoryMovementRegistry.append(
            transfer_out, movements, positions, session=session
        )
    result = POSInventoryMovementRegistry.append_transfer_pair(
        transfer_out, transfer_in, movements, positions, session=session
    )
    assert result == (transfer_out, transfer_in)
    source = POSInventoryMovementRegistry.read_position(
        "tenant-a", "shop-01", "product-001", positions, session=session
    )
    destination = POSInventoryMovementRegistry.read_position(
        "tenant-a", "shop-02", "product-001", positions, session=session
    )
    assert source["on_hand"] == 7
    assert destination["on_hand"] == 5
    replay = POSInventoryMovementRegistry.append_transfer_pair(
        transfer_out, transfer_in, movements, positions, session=session
    )
    assert replay == result
    assert source["on_hand"] == 7
    assert destination["on_hand"] == 5


def test_transfer_pair_mismatch_rejects_without_mutating_stock():
    movements, positions, session = Collection(), Collection(), Session()
    POSInventoryMovementRegistry.append(
        movement(), movements, positions, session=session
    )
    out = movement(
        movement_id="transfer-out-002",
        movement_type=POSInventoryMovementType.TRANSFER_OUT,
        source_type="INVENTORY_TRANSFER", source_id="transfer-002",
        idempotency_key="transfer-out-002", transfer_id="transfer-002",
    )
    incoming = movement(
        location_id="shop-02", movement_id="transfer-in-002",
        movement_type=POSInventoryMovementType.TRANSFER_IN,
        quantity=4, source_type="INVENTORY_TRANSFER",
        source_id="transfer-002", idempotency_key="transfer-in-002",
        transfer_id="transfer-002",
    )
    with pytest.raises(
        POSInventoryMovementRegistryError,
        match="POS_INVENTORY_TRANSFER_PAIR_MISMATCH",
    ):
        POSInventoryMovementRegistry.append_transfer_pair(
            out, incoming, movements, positions, session=session
        )
    source = POSInventoryMovementRegistry.read_position(
        "tenant-a", "shop-01", "product-001", positions, session=session
    )
    assert source["on_hand"] == 12


# ARTIFACT: test_pos_inventory_movement_registry.py
# VERSION: v1.1.0-POS-INVENTORY-MOVEMENT-REGISTRY-TESTS
# AUTHORITY BOUNDARY: Synthetic registry tests only; real Mongo certification is separate.
# TENANT POSTURE: All reads and writes bind exact synthetic tenant and location identifiers.
# FAIL-CLOSED POSTURE: Replay conflicts, corruption, unit mismatch and insufficient stock reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment or settlement execution occurs.
# END OF WILSY OS SOVEREIGN ARTIFACT
