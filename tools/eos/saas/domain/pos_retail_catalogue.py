"""Canonical tenant retail product identity and sale-price snapshot contracts.

TITLE: WILSY OS POS Retail Catalogue Domain
VERSION: v1.0.0-POS-RETAIL-CATALOGUE-DOMAIN
AUTHORITY: WILSY OS Core Governance; tenant retail product identity.
EPITOME: Immutable product, validated retail barcode and effective-dated price snapshot contracts.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/domain/pos_retail_catalogue.py
COLLABORATION / OWNERSHIP: POS retail domain owns product identity and price snapshot semantics; registries own persistence; EOS owns admission and authorization.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.0-POS-RETAIL-CATALOGUE-DOMAIN establishes tenant-scoped product identity, GS1 GTIN validation and immutable currency-bound price snapshots.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No customer personal data, credentials, provider data or payment secrets.
TENANT BOUNDARY: Product and price snapshots are tenant-owned; location-specific prices are explicitly scoped and never inferred across locations.
AUTHORITY BOUNDARY: Pure domain validation only; no persistence, route admission, IAM or entitlement authority.
FINANCIAL AUTHORITY BOUNDARY: No payment execution, settlement, accounting posting or tax remittance authority.
TRANSACTION BOUNDARY: Persistence callers own Mongo sessions and transactions.
FAIL-CLOSED DECLARATION: Invalid GTIN, currency, amount, effective interval, identity or divergent product revision rejects.

Retail prices are represented in integer minor units and bound to a currency.
A sale must persist the resolved product and price snapshot; a browser-provided
price is never authoritative. This domain does not create stock movements.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import re
from typing import Any


_CURRENCY = re.compile(r"^[A-Z]{3}$")
_IDENTIFIER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,159}$")
_GTIN_LENGTHS = frozenset({8, 12, 13, 14})


def _required(value: str, code: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(code)


def _minor_units(value: int, code: str) -> None:
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError(code)


def _aware_timestamp(value: str, code: str) -> datetime:
    _required(value, code)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError(code) from error
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(code)
    return parsed


def is_valid_gtin(value: str) -> bool:
    """Validate a GS1 GTIN-8/12/13/14 including its check digit."""
    if not isinstance(value, str) or len(value) not in _GTIN_LENGTHS or not value.isdigit():
        return False
    digits = [int(character) for character in value]
    check_digit = digits.pop()
    weighted_sum = sum(
        digit * (3 if (len(digits) - index) % 2 == 1 else 1)
        for index, digit in enumerate(digits)
    )
    return (10 - weighted_sum % 10) % 10 == check_digit


class POSProductStatus(str, Enum):
    """Commercial product availability; not inventory availability."""
    ACTIVE = "ACTIVE"
    ARCHIVED = "ARCHIVED"


@dataclass(frozen=True, slots=True)
class POSRetailBarcode:
    """A tenant product's globally validated GS1 trade-item identifier."""
    value: str
    symbology: str = "GS1"

    def __post_init__(self) -> None:
        if not is_valid_gtin(self.value):
            raise ValueError("POS_RETAIL_GTIN_INVALID")
        if self.symbology != "GS1":
            raise ValueError("POS_RETAIL_BARCODE_SYMBOLOGY_UNSUPPORTED")

    def to_dict(self) -> dict[str, str]:
        return {"value": self.value, "symbology": self.symbology}


@dataclass(frozen=True, slots=True)
class POSRetailProduct:
    """Immutable-revision tenant retail product master record."""
    tenant_id: str
    product_id: str
    sku: str
    name: str
    base_unit: str
    tax_category_id: str
    revision: int
    status: POSProductStatus
    barcodes: tuple[POSRetailBarcode, ...] = ()

    def __post_init__(self) -> None:
        for value, code in (
            (self.tenant_id, "POS_RETAIL_TENANT_REQUIRED"),
            (self.product_id, "POS_RETAIL_PRODUCT_ID_REQUIRED"),
            (self.sku, "POS_RETAIL_SKU_REQUIRED"),
            (self.name, "POS_RETAIL_NAME_REQUIRED"),
            (self.base_unit, "POS_RETAIL_BASE_UNIT_REQUIRED"),
            (self.tax_category_id, "POS_RETAIL_TAX_CATEGORY_REQUIRED"),
        ):
            _required(value, code)
        if not _IDENTIFIER.fullmatch(self.product_id) or not _IDENTIFIER.fullmatch(self.sku):
            raise ValueError("POS_RETAIL_IDENTIFIER_INVALID")
        if not isinstance(self.revision, int) or isinstance(self.revision, bool) or self.revision < 1:
            raise ValueError("POS_RETAIL_REVISION_INVALID")
        if not isinstance(self.status, POSProductStatus):
            raise ValueError("POS_RETAIL_STATUS_INVALID")
        if not isinstance(self.barcodes, tuple) or any(
            not isinstance(barcode, POSRetailBarcode) for barcode in self.barcodes
        ):
            raise ValueError("POS_RETAIL_BARCODES_INVALID")
        values = [barcode.value for barcode in self.barcodes]
        if len(values) != len(set(values)):
            raise ValueError("POS_RETAIL_BARCODE_DUPLICATE")

    def to_dict(self) -> dict[str, Any]:
        """Return canonical persistence-ready product identity."""
        return {
            "tenant_id": self.tenant_id,
            "product_id": self.product_id,
            "sku": self.sku,
            "name": self.name,
            "base_unit": self.base_unit,
            "tax_category_id": self.tax_category_id,
            "revision": self.revision,
            "status": self.status.value,
            "barcodes": [barcode.to_dict() for barcode in self.barcodes],
        }


@dataclass(frozen=True, slots=True)
class POSRetailPriceSnapshot:
    """Immutable price authority snapshot resolved for one tenant and currency."""
    tenant_id: str
    product_id: str
    product_revision: int
    price_book_id: str
    currency: str
    unit_price_minor: int
    tax_inclusive: bool
    effective_from: str
    effective_until: str | None = None
    location_id: str | None = None

    def __post_init__(self) -> None:
        for value, code in (
            (self.tenant_id, "POS_RETAIL_TENANT_REQUIRED"),
            (self.product_id, "POS_RETAIL_PRODUCT_ID_REQUIRED"),
            (self.price_book_id, "POS_RETAIL_PRICE_BOOK_REQUIRED"),
        ):
            _required(value, code)
        if not _CURRENCY.fullmatch(self.currency):
            raise ValueError("POS_RETAIL_CURRENCY_INVALID")
        if (
            not isinstance(self.product_revision, int)
            or isinstance(self.product_revision, bool)
            or self.product_revision < 1
        ):
            raise ValueError("POS_RETAIL_PRODUCT_REVISION_INVALID")
        _minor_units(self.unit_price_minor, "POS_RETAIL_PRICE_INVALID")
        if not isinstance(self.tax_inclusive, bool):
            raise ValueError("POS_RETAIL_TAX_BASIS_INVALID")
        start = _aware_timestamp(self.effective_from, "POS_RETAIL_EFFECTIVE_FROM_INVALID")
        if self.effective_until is not None:
            end = _aware_timestamp(self.effective_until, "POS_RETAIL_EFFECTIVE_UNTIL_INVALID")
            if end <= start:
                raise ValueError("POS_RETAIL_EFFECTIVE_INTERVAL_INVALID")
        if self.location_id is not None:
            _required(self.location_id, "POS_RETAIL_LOCATION_INVALID")

    def is_effective_at(self, instant: str, *, location_id: str | None = None) -> bool:
        """Return whether this snapshot is effective for the exact requested scope."""
        at = _aware_timestamp(instant, "POS_RETAIL_LOOKUP_TIMESTAMP_INVALID")
        start = _aware_timestamp(self.effective_from, "POS_RETAIL_EFFECTIVE_FROM_INVALID")
        if at < start:
            return False
        if self.effective_until is not None:
            end = _aware_timestamp(self.effective_until, "POS_RETAIL_EFFECTIVE_UNTIL_INVALID")
            if at >= end:
                return False
        return self.location_id is None or self.location_id == location_id

    def to_dict(self) -> dict[str, Any]:
        """Return canonical immutable sale-price evidence."""
        return {
            "tenant_id": self.tenant_id,
            "product_id": self.product_id,
            "product_revision": self.product_revision,
            "price_book_id": self.price_book_id,
            "currency": self.currency,
            "unit_price_minor": self.unit_price_minor,
            "tax_inclusive": self.tax_inclusive,
            "effective_from": self.effective_from,
            "effective_until": self.effective_until,
            "location_id": self.location_id,
        }


# ARTIFACT: pos_retail_catalogue.py
# VERSION: v1.0.0-POS-RETAIL-CATALOGUE-DOMAIN
# AUTHORITY BOUNDARY: Pure retail identity and price-snapshot domain contracts only.
# TENANT POSTURE: Product and price snapshots are tenant-scoped; location scope is explicit.
# FAIL-CLOSED POSTURE: Invalid GS1 GTIN, revision, currency, amount and effective interval reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; this module never executes or settles funds.
# END OF WILSY OS SOVEREIGN ARTIFACT
