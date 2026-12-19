"""Mongo persistence for explicit tenant/jurisdiction retail tax snapshots.

TITLE: WILSY OS POS Retail Tax Registry
VERSION: v1.0.0-POS-RETAIL-TAX-REGISTRY
AUTHORITY: WILSY OS Core Governance; retail tax-policy snapshot persistence.
EPITOME: Append-only, fingerprinted, effective-dated jurisdiction/category tax policy registry.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/billing/pos_retail_tax_registry.py
COLLABORATION / OWNERSHIP: POS retail tax domain owns policy semantics; registry owns persistence; accredited jurisdiction evidence remains an external prerequisite.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.0-POS-RETAIL-TAX-REGISTRY adds tenant-scoped immutable tax snapshot persistence and effective-time resolution.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Policy metadata only; no tax account credentials or customer identifiers.
TENANT BOUNDARY: Every lookup binds tenant, jurisdiction and tax category.
AUTHORITY BOUNDARY: Persistence only; no tax-rate inference, official publication verification, tax filing or remittance.
FINANCIAL AUTHORITY BOUNDARY: No payment execution, settlement or accounting posting.
TRANSACTION BOUNDARY: Caller owns the Mongo session and transaction.
FAIL-CLOSED DECLARATION: Missing, corrupt, duplicate, future or expired tax policy rejects.

The registry stores exact supplied policy snapshots. It does not decide which
jurisdiction applies or invent a rate; the caller must provide the jurisdiction
selected by separately governed retail-location and tax-determination logic.
"""
from __future__ import annotations

from datetime import datetime
from hashlib import sha3_512
import json
from typing import Any

from pymongo.errors import DuplicateKeyError

from tools.eos.saas.domain.pos_retail_tax import (
    POSRetailTaxRounding,
    POSRetailTaxSnapshot,
    POSRetailTaxTreatment,
)


class POSRetailTaxRegistryError(RuntimeError):
    """Stable retail tax policy persistence and resolution failure."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class POSRetailTaxRegistry:
    """Append-only tenant-fenced tax snapshot registry."""

    @staticmethod
    def ensure_indexes(collection: Any) -> None:
        """Create tenant/jurisdiction/category revision and lookup indexes."""
        collection.create_index(
            [
                ("tenant_id", 1), ("jurisdiction_code", 1),
                ("tax_category_id", 1), ("effective_from", 1),
            ],
            unique=True,
            name="uq_pos_retail_tax_effective_snapshot",
        )
        collection.create_index(
            [
                ("tenant_id", 1), ("jurisdiction_code", 1),
                ("tax_category_id", 1), ("revision", -1),
            ],
            name="ix_pos_retail_tax_resolution",
        )

    @staticmethod
    def _fingerprint(value: dict[str, object]) -> str:
        encoded = json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        ).encode("utf-8")
        return sha3_512(encoded).hexdigest()

    @staticmethod
    def _from_document(document: dict[str, Any]) -> POSRetailTaxSnapshot:
        try:
            snapshot = POSRetailTaxSnapshot(
                tenant_id=document["tenant_id"],
                tax_policy_id=document["tax_policy_id"],
                revision=document["revision"],
                jurisdiction_code=document["jurisdiction_code"],
                tax_category_id=document["tax_category_id"],
                treatment=POSRetailTaxTreatment(document["treatment"]),
                rate_basis_points=document.get("rate_basis_points"),
                tax_inclusive=document["tax_inclusive"],
                rounding=POSRetailTaxRounding(document["rounding"]),
                effective_from=document["effective_from"],
                effective_until=document.get("effective_until"),
            )
        except (KeyError, TypeError, ValueError) as error:
            raise POSRetailTaxRegistryError("POS_RETAIL_TAX_POLICY_CORRUPT") from error
        if document.get("fingerprint") != POSRetailTaxRegistry._fingerprint(snapshot.to_dict()):
            raise POSRetailTaxRegistryError("POS_RETAIL_TAX_POLICY_CORRUPT")
        return snapshot

    @staticmethod
    def append(
        snapshot: POSRetailTaxSnapshot, collection: Any, *, session: Any = None,
    ) -> POSRetailTaxSnapshot:
        """Append one exact immutable tax policy revision."""
        if not isinstance(snapshot, POSRetailTaxSnapshot):
            raise POSRetailTaxRegistryError("POS_RETAIL_TAX_POLICY_INVALID")
        payload = snapshot.to_dict()
        payload["fingerprint"] = POSRetailTaxRegistry._fingerprint(snapshot.to_dict())
        try:
            collection.insert_one(payload, session=session)
        except DuplicateKeyError as error:
            raise POSRetailTaxRegistryError("POS_RETAIL_TAX_POLICY_REPLAY_CONFLICT") from error
        return snapshot

    @staticmethod
    def resolve(
        tenant_id: str, jurisdiction_code: str, tax_category_id: str,
        at: str, collection: Any, *, session: Any = None,
    ) -> POSRetailTaxSnapshot:
        """Resolve the latest effective snapshot within the exact tenant scope."""
        documents = collection.find(
            {
                "tenant_id": tenant_id,
                "jurisdiction_code": jurisdiction_code,
                "tax_category_id": tax_category_id,
            },
            session=session,
        )
        candidates: list[POSRetailTaxSnapshot] = []
        for document in documents:
            snapshot = POSRetailTaxRegistry._from_document(document)
            if snapshot.is_effective_at(at):
                candidates.append(snapshot)
        if not candidates:
            raise POSRetailTaxRegistryError("POS_RETAIL_TAX_POLICY_NOT_FOUND")
        candidates.sort(
            key=lambda item: datetime.fromisoformat(item.effective_from.replace("Z", "+00:00")),
            reverse=True,
        )
        return candidates[0]


# ARTIFACT: pos_retail_tax_registry.py
# VERSION: v1.0.0-POS-RETAIL-TAX-REGISTRY
# AUTHORITY BOUNDARY: Tax policy snapshot persistence only; no tax determination or filing.
# TENANT POSTURE: Every query binds exact tenant, jurisdiction and category.
# FAIL-CLOSED POSTURE: Missing, corrupt, duplicate and ineffective tax snapshots reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no funds are executed or settled.
# END OF WILSY OS SOVEREIGN ARTIFACT
