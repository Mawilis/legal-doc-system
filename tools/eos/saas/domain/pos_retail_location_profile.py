"""Versioned tenant retail-location configuration for global POS operations.

TITLE: WILSY OS POS Retail Location Profile Domain
VERSION: v1.0.0-POS-RETAIL-LOCATION-PROFILE
AUTHORITY: WILSY OS Core Governance; retail location currency, tax jurisdiction and price-book context.
EPITOME: Immutable effective-dated location configuration for currency, timezone, jurisdiction and price book.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/domain/pos_retail_location_profile.py
COLLABORATION / OWNERSHIP: EOS location authority owns location identity and assignment; this domain owns retail operating configuration; tax and catalogue registries own their source facts.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.0-POS-RETAIL-LOCATION-PROFILE defines tenant/location-bound effective-dated currency, timezone, jurisdiction and price-book settings.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Business configuration only; no personal data or provider credentials.
TENANT BOUNDARY: Profile is unique to exact tenant and location; no cross-tenant defaults.
AUTHORITY BOUNDARY: Configuration contract only; location admission, tax policy validity and pricing authority remain independently enforced.
FINANCIAL AUTHORITY BOUNDARY: No payment execution, settlement, tax filing or remittance.
TRANSACTION BOUNDARY: Registry caller owns Mongo session and transaction.
FAIL-CLOSED DECLARATION: Invalid currency, timezone, jurisdiction, price book or effective interval rejects.

No default country, currency, timezone, tax jurisdiction or price book is inferred.
Every operating location must carry an explicit profile before retail sale resolution.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


_CURRENCY = re.compile(r"^[A-Z]{3}$")
_JURISDICTION = re.compile(r"^[A-Z0-9][A-Z0-9._-]{1,31}$")
_IDENTIFIER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,159}$")


def _timestamp(value: str, code: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(code)
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError(code) from error
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(code)
    return parsed


@dataclass(frozen=True, slots=True)
class POSRetailLocationProfile:
    """Immutable location retail configuration, effective only in its exact scope."""

    tenant_id: str
    location_id: str
    revision: int
    currency: str
    timezone_name: str
    jurisdiction_code: str
    price_book_id: str
    effective_from: str
    effective_until: str | None = None

    def __post_init__(self) -> None:
        for value, code in (
            (self.tenant_id, "POS_RETAIL_PROFILE_TENANT_REQUIRED"),
            (self.location_id, "POS_RETAIL_PROFILE_LOCATION_REQUIRED"),
            (self.price_book_id, "POS_RETAIL_PROFILE_PRICE_BOOK_REQUIRED"),
        ):
            if not isinstance(value, str) or not _IDENTIFIER.fullmatch(value):
                raise ValueError(code)
        if not isinstance(self.currency, str) or not _CURRENCY.fullmatch(self.currency):
            raise ValueError("POS_RETAIL_PROFILE_CURRENCY_INVALID")
        if (
            not isinstance(self.jurisdiction_code, str)
            or not _JURISDICTION.fullmatch(self.jurisdiction_code)
        ):
            raise ValueError("POS_RETAIL_PROFILE_JURISDICTION_INVALID")
        if not isinstance(self.revision, int) or isinstance(self.revision, bool) or self.revision < 1:
            raise ValueError("POS_RETAIL_PROFILE_REVISION_INVALID")
        if not isinstance(self.timezone_name, str) or not self.timezone_name.strip():
            raise ValueError("POS_RETAIL_PROFILE_TIMEZONE_INVALID")
        try:
            ZoneInfo(self.timezone_name)
        except ZoneInfoNotFoundError as error:
            raise ValueError("POS_RETAIL_PROFILE_TIMEZONE_INVALID") from error
        start = _timestamp(self.effective_from, "POS_RETAIL_PROFILE_EFFECTIVE_FROM_INVALID")
        if self.effective_until is not None:
            end = _timestamp(self.effective_until, "POS_RETAIL_PROFILE_EFFECTIVE_UNTIL_INVALID")
            if end <= start:
                raise ValueError("POS_RETAIL_PROFILE_EFFECTIVE_INTERVAL_INVALID")

    def is_effective_at(self, instant: str) -> bool:
        """Return whether this exact location profile is effective at an aware instant."""
        at = _timestamp(instant, "POS_RETAIL_PROFILE_LOOKUP_TIMESTAMP_INVALID")
        start = _timestamp(self.effective_from, "POS_RETAIL_PROFILE_EFFECTIVE_FROM_INVALID")
        if at < start:
            return False
        if self.effective_until is not None:
            return at < _timestamp(
                self.effective_until, "POS_RETAIL_PROFILE_EFFECTIVE_UNTIL_INVALID"
            )
        return True

    def to_dict(self) -> dict[str, str | int | None]:
        """Serialize the explicit location-specific retail operating context."""
        return {
            "tenant_id": self.tenant_id,
            "location_id": self.location_id,
            "revision": self.revision,
            "currency": self.currency,
            "timezone_name": self.timezone_name,
            "jurisdiction_code": self.jurisdiction_code,
            "price_book_id": self.price_book_id,
            "effective_from": self.effective_from,
            "effective_until": self.effective_until,
        }


# ARTIFACT: pos_retail_location_profile.py
# VERSION: v1.0.0-POS-RETAIL-LOCATION-PROFILE
# AUTHORITY BOUNDARY: Immutable retail location configuration only; no location IAM or tax determination.
# TENANT POSTURE: Exact tenant and location identity required; no global default leakage.
# FAIL-CLOSED POSTURE: Invalid or missing operating configuration rejects sale resolution.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment or settlement execution occurs.
# END OF WILSY OS SOVEREIGN ARTIFACT
