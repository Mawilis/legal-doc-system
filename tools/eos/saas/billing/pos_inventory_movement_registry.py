"""Tenant-fenced append-only POS inventory ledger and atomic on-hand projection.

TITLE: WILSY OS POS Inventory Movement Registry
VERSION: v1.0.2-POS-INVENTORY-MOVEMENT-REGISTRY
AUTHORITY: WILSY OS Core Governance; retail inventory persistence and stock projection.
EPITOME: Idempotent immutable movement ledger with transaction-bound non-negative stock position updates.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/billing/pos_inventory_movement_registry.py
COLLABORATION / OWNERSHIP: Inventory domain owns event semantics; this registry owns persistence; authorized POS/procurement commands own source events.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.2-POS-INVENTORY-MOVEMENT-REGISTRY fixes the source import, requires an active transaction and makes transfers an atomic paired movement. v1.0.1-POS-INVENTORY-MOVEMENT-REGISTRY corrects persisted enum reconstruction. v1.0.0-POS-INVENTORY-MOVEMENT-REGISTRY establishes the initial ledger and stock projection.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic or authorized business stock data only; every query is tenant and location fenced.
TENANT BOUNDARY: Every movement and position lookup includes tenant_id, location_id and product_id.
AUTHORITY BOUNDARY: Persistence only; no IAM, purchase approval, sale admission, tax, payment or settlement authority.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
TRANSACTION BOUNDARY: Caller must supply an active Mongo session and own the transaction; ledger and position update commit or roll back together.
FAIL-CLOSED DECLARATION: Negative stock, unit mismatch, duplicate identity, divergent replay and corrupt fingerprints reject.

The append-only movement ledger is the audit source. The on-hand collection is a
transactionally maintained projection, not an independent stock authority.
"""
from __future__ import annotations

from hashlib import sha3_512
import json
from typing import Any

from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from tools.eos.saas.domain.pos_inventory_movement import (
    POSInventoryMovement, POSInventoryMovementType,
)


class POSInventoryMovementRegistryError(RuntimeError):
    """Stable failure at the inventory ledger persistence boundary."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class POSInventoryMovementRegistry:
    """Append-only ledger and transaction-bound on-hand projection."""

    @staticmethod
    def ensure_indexes(movements: Any, positions: Any) -> None:
        """Create deterministic tenant/location uniqueness and projection indexes."""
        movements.create_index(
            [("tenant_id", 1), ("location_id", 1), ("movement_id", 1)],
            unique=True, name="uq_pos_inventory_movement",
        )
        movements.create_index(
            [("tenant_id", 1), ("location_id", 1), ("idempotency_key", 1)],
            unique=True, name="uq_pos_inventory_idempotency",
        )
        movements.create_index(
            [("tenant_id", 1), ("location_id", 1), ("product_id", 1), ("occurred_at", 1)],
            name="ix_pos_inventory_product_history",
        )
        positions.create_index(
            [("tenant_id", 1), ("location_id", 1), ("product_id", 1)],
            unique=True, name="uq_pos_inventory_position",
        )

    @staticmethod
    def _canonical(value: dict[str, Any]) -> str:
        return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

    @staticmethod
    def _fingerprint(value: dict[str, Any]) -> str:
        return sha3_512(POSInventoryMovementRegistry._canonical(value).encode("utf-8")).hexdigest()

    @staticmethod
    def _from_document(document: dict[str, Any]) -> POSInventoryMovement:
        try:
            movement = POSInventoryMovement(
                tenant_id=document["tenant_id"],
                location_id=document["location_id"],
                movement_id=document["movement_id"],
                product_id=document["product_id"],
                product_revision=document["product_revision"],
                movement_type=POSInventoryMovementType(document["movement_type"]),
                quantity=document["quantity"],
                unit=document["unit"],
                source_type=document["source_type"],
                source_id=document["source_id"],
                idempotency_key=document["idempotency_key"],
                occurred_at=document["occurred_at"],
                recorded_by_principal_id=document["recorded_by_principal_id"],
                reason=document.get("reason"),
                transfer_id=document.get("transfer_id"),
            )
        except (KeyError, TypeError, ValueError) as error:
            raise POSInventoryMovementRegistryError("POS_INVENTORY_MOVEMENT_CORRUPT") from error
        if document.get("fingerprint") != POSInventoryMovementRegistry._fingerprint(movement.to_dict()):
            raise POSInventoryMovementRegistryError("POS_INVENTORY_MOVEMENT_CORRUPT")
        return movement

    @staticmethod
    def _require_session(session: Any) -> None:
        if (
            session is None
            or not callable(getattr(session, "with_transaction", None))
            or getattr(session, "has_ended", True)
            or getattr(session, "in_transaction", False) is not True
        ):
            raise POSInventoryMovementRegistryError("POS_INVENTORY_ACTIVE_TRANSACTION_REQUIRED")

    @staticmethod
    def append(
        movement: POSInventoryMovement,
        movements: Any,
        positions: Any,
        *,
        session: Any,
    ) -> POSInventoryMovement:
        """Append one non-transfer movement; transfers must use the paired command."""
        if movement.movement_type in {
            POSInventoryMovementType.TRANSFER_IN,
            POSInventoryMovementType.TRANSFER_OUT,
        }:
            raise POSInventoryMovementRegistryError("POS_INVENTORY_TRANSFER_PAIR_REQUIRED")
        return POSInventoryMovementRegistry._append(
            movement, movements, positions, session=session,
        )

    @staticmethod
    def append_transfer_pair(
        transfer_out: POSInventoryMovement,
        transfer_in: POSInventoryMovement,
        movements: Any,
        positions: Any,
        *,
        session: Any,
    ) -> tuple[POSInventoryMovement, POSInventoryMovement]:
        """Move stock between two shops atomically with paired immutable events."""
        POSInventoryMovementRegistry._require_session(session)
        if not isinstance(transfer_out, POSInventoryMovement) or not isinstance(transfer_in, POSInventoryMovement):
            raise POSInventoryMovementRegistryError("POS_INVENTORY_TRANSFER_PAIR_INVALID")
        same_transfer = (
            transfer_out.movement_type is POSInventoryMovementType.TRANSFER_OUT
            and transfer_in.movement_type is POSInventoryMovementType.TRANSFER_IN
            and transfer_out.transfer_id == transfer_in.transfer_id
            and transfer_out.transfer_id is not None
            and transfer_out.tenant_id == transfer_in.tenant_id
            and transfer_out.location_id != transfer_in.location_id
            and transfer_out.product_id == transfer_in.product_id
            and transfer_out.product_revision == transfer_in.product_revision
            and transfer_out.quantity == transfer_in.quantity
            and transfer_out.unit == transfer_in.unit
            and transfer_out.source_type == transfer_in.source_type
            and transfer_out.source_id == transfer_in.source_id
            and transfer_out.occurred_at == transfer_in.occurred_at
            and transfer_out.recorded_by_principal_id == transfer_in.recorded_by_principal_id
        )
        if not same_transfer:
            raise POSInventoryMovementRegistryError("POS_INVENTORY_TRANSFER_PAIR_MISMATCH")
        existing_out = movements.find_one(
            {"tenant_id": transfer_out.tenant_id, "location_id": transfer_out.location_id,
             "idempotency_key": transfer_out.idempotency_key}, session=session,
        )
        existing_in = movements.find_one(
            {"tenant_id": transfer_in.tenant_id, "location_id": transfer_in.location_id,
             "idempotency_key": transfer_in.idempotency_key}, session=session,
        )
        if (existing_out is None) != (existing_in is None):
            raise POSInventoryMovementRegistryError("POS_INVENTORY_TRANSFER_PARTIAL_REPLAY_CONFLICT")
        if existing_out is not None and existing_in is not None:
            persisted_out = POSInventoryMovementRegistry._from_document(existing_out)
            persisted_in = POSInventoryMovementRegistry._from_document(existing_in)
            if persisted_out.to_dict() != transfer_out.to_dict() or persisted_in.to_dict() != transfer_in.to_dict():
                raise POSInventoryMovementRegistryError("POS_INVENTORY_TRANSFER_REPLAY_CONFLICT")
            return persisted_out, persisted_in
        appended_out = POSInventoryMovementRegistry._append(
            transfer_out, movements, positions, session=session,
        )
        appended_in = POSInventoryMovementRegistry._append(
            transfer_in, movements, positions, session=session,
        )
        return appended_out, appended_in

    @staticmethod
    def _append(
        movement: POSInventoryMovement,
        movements: Any,
        positions: Any,
        *,
        session: Any,
    ) -> POSInventoryMovement:
        """Append and project one movement inside the caller's active transaction."""
        POSInventoryMovementRegistry._require_session(session)
        if not isinstance(movement, POSInventoryMovement):
            raise POSInventoryMovementRegistryError("POS_INVENTORY_MOVEMENT_INVALID")
        selector = {
            "tenant_id": movement.tenant_id,
            "location_id": movement.location_id,
            "idempotency_key": movement.idempotency_key,
        }
        existing = movements.find_one(selector, session=session)
        if existing is not None:
            persisted = POSInventoryMovementRegistry._from_document(existing)
            if persisted.to_dict() != movement.to_dict():
                raise POSInventoryMovementRegistryError("POS_INVENTORY_REPLAY_CONFLICT")
            return persisted

        payload = movement.to_dict()
        payload["fingerprint"] = POSInventoryMovementRegistry._fingerprint(movement.to_dict())
        try:
            movements.insert_one(payload, session=session)
        except DuplicateKeyError as error:
            raise POSInventoryMovementRegistryError("POS_INVENTORY_MOVEMENT_IDENTITY_CONFLICT") from error

        position_selector = {
            "tenant_id": movement.tenant_id,
            "location_id": movement.location_id,
            "product_id": movement.product_id,
            "unit": movement.unit,
        }
        delta = movement.quantity_delta
        try:
            if delta > 0:
                position = positions.find_one_and_update(
                    position_selector,
                    {
                        "$inc": {"on_hand": delta, "version": 1},
                        "$set": {"last_movement_id": movement.movement_id,
                                 "last_movement_at": movement.occurred_at,
                                 "product_revision": movement.product_revision},
                        "$setOnInsert": {"tenant_id": movement.tenant_id,
                                         "location_id": movement.location_id,
                                         "product_id": movement.product_id,
                                         "unit": movement.unit},
                    },
                    upsert=True, return_document=ReturnDocument.AFTER, session=session,
                )
            else:
                position = positions.find_one_and_update(
                    {**position_selector, "on_hand": {"$gte": movement.quantity}},
                    {
                        "$inc": {"on_hand": delta, "version": 1},
                        "$set": {"last_movement_id": movement.movement_id,
                                 "last_movement_at": movement.occurred_at,
                                 "product_revision": movement.product_revision},
                    },
                    upsert=False, return_document=ReturnDocument.AFTER, session=session,
                )
        except DuplicateKeyError as error:
            raise POSInventoryMovementRegistryError("POS_INVENTORY_UNIT_OR_POSITION_CONFLICT") from error
        if position is None:
            raise POSInventoryMovementRegistryError("POS_INVENTORY_INSUFFICIENT_STOCK_OR_UNIT_MISMATCH")
        return movement

    @staticmethod
    def get_movement(
        tenant_id: str, location_id: str, movement_id: str, movements: Any, *,
        session: Any,
    ) -> POSInventoryMovement:
        """Read one exact tenant/location movement and verify its fingerprint."""
        POSInventoryMovementRegistry._require_session(session)
        document = movements.find_one(
            {"tenant_id": tenant_id, "location_id": location_id, "movement_id": movement_id},
            session=session,
        )
        if document is None:
            raise POSInventoryMovementRegistryError("POS_INVENTORY_MOVEMENT_NOT_FOUND")
        return POSInventoryMovementRegistry._from_document(document)

    @staticmethod
    def read_position(
        tenant_id: str, location_id: str, product_id: str, positions: Any, *,
        session: Any,
    ) -> dict[str, Any]:
        """Read the current transactionally maintained on-hand projection."""
        POSInventoryMovementRegistry._require_session(session)
        document = positions.find_one(
            {"tenant_id": tenant_id, "location_id": location_id, "product_id": product_id},
            session=session,
        )
        if document is None:
            return {
                "tenant_id": tenant_id, "location_id": location_id,
                "product_id": product_id, "on_hand": 0, "version": 0,
                "exists": False,
            }
        return {
            "tenant_id": tenant_id, "location_id": location_id,
            "product_id": product_id, "on_hand": document["on_hand"],
            "unit": document["unit"], "version": document["version"],
            "last_movement_id": document["last_movement_id"], "exists": True,
        }


# ARTIFACT: pos_inventory_movement_registry.py
# VERSION: v1.0.2-POS-INVENTORY-MOVEMENT-REGISTRY
# AUTHORITY BOUNDARY: Tenant-fenced append-only ledger and stock projection persistence only.
# TENANT POSTURE: All reads and writes bind tenant, location and product identity.
# FAIL-CLOSED POSTURE: Divergent replay, unit mismatch, corruption and insufficient stock reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment or settlement execution occurs here.
# END OF WILSY OS SOVEREIGN ARTIFACT
