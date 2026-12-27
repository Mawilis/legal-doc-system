"""Effective-dated jurisdictional tax policy and deterministic retail tax math.

TITLE: WILSY OS POS Retail Tax Domain
VERSION: v1.0.0-POS-RETAIL-TAX-DOMAIN
AUTHORITY: WILSY OS Core Governance; retail tax-policy snapshot semantics.
EPITOME: Explicit jurisdiction/category tax policy with integer minor-unit rounding.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/domain/pos_retail_tax.py
COLLABORATION / OWNERSHIP: Retail tax domain owns deterministic calculation; policy registries own source snapshots; jurisdiction authorities own policy evidence.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.0-POS-RETAIL-TAX-DOMAIN introduces effective-dated taxable/exempt/zero-rated policy and inclusive/exclusive integer tax calculation.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Policy metadata only; no customer tax identifiers or personal data.
TENANT BOUNDARY: Tax snapshots are tenant-owned and bind jurisdiction, category and effective interval.
AUTHORITY BOUNDARY: Deterministic policy and arithmetic only; no official tax-rate publication, filing or remittance authority is asserted.
FINANCIAL AUTHORITY BOUNDARY: No payment execution, settlement or accounting posting.
TRANSACTION BOUNDARY: Persistence callers own sessions and transactions.
FAIL-CLOSED DECLARATION: Missing jurisdiction/category, invalid rates, timestamps, rounding and tax basis reject.

Rates are explicit integer basis points. A rate is never guessed from a country,
shop address or product name. The caller must resolve an authoritative,
effective-dated policy snapshot before a sale can calculate tax.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import re


_CODE = re.compile(r"^[A-Z0-9][A-Z0-9-]{1,31}$")


class POSRetailTaxTreatment(str, Enum):
    """Explicit retail tax treatment."""
    TAXABLE = "TAXABLE"
    EXEMPT = "EXEMPT"
    ZERO_RATED = "ZERO_RATED"


class POSRetailTaxRounding(str, Enum):
    """Explicit minor-unit rounding; no binary floating-point math."""
    HALF_UP = "HALF_UP"
    DOWN = "DOWN"


@dataclass(frozen=True, slots=True)
class POSRetailTaxSnapshot:
    """Immutable effective-dated tax rule for one tenant/jurisdiction/category."""
    tenant_id: str
    tax_policy_id: str
    revision: int
    jurisdiction_code: str
    tax_category_id: str
    treatment: POSRetailTaxTreatment
    rate_basis_points: int | None
    tax_inclusive: bool
    rounding: POSRetailTaxRounding
    effective_from: str
    effective_until: str | None = None

    def __post_init__(self) -> None:
        for value, code in (
            (self.tenant_id, "POS_RETAIL_TAX_TENANT_REQUIRED"),
            (self.tax_policy_id, "POS_RETAIL_TAX_POLICY_ID_REQUIRED"),
            (self.jurisdiction_code, "POS_RETAIL_TAX_JURISDICTION_REQUIRED"),
            (self.tax_category_id, "POS_RETAIL_TAX_CATEGORY_REQUIRED"),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(code)
        if not _CODE.fullmatch(self.jurisdiction_code) or not _CODE.fullmatch(self.tax_category_id):
            raise ValueError("POS_RETAIL_TAX_CODE_INVALID")
        if not isinstance(self.revision, int) or isinstance(self.revision, bool) or self.revision < 1:
            raise ValueError("POS_RETAIL_TAX_REVISION_INVALID")
        if not isinstance(self.treatment, POSRetailTaxTreatment):
            raise ValueError("POS_RETAIL_TAX_TREATMENT_INVALID")
        if not isinstance(self.rounding, POSRetailTaxRounding):
            raise ValueError("POS_RETAIL_TAX_ROUNDING_INVALID")
        if not isinstance(self.tax_inclusive, bool):
            raise ValueError("POS_RETAIL_TAX_BASIS_INVALID")
        if self.treatment is POSRetailTaxTreatment.TAXABLE:
            if (
                not isinstance(self.rate_basis_points, int)
                or isinstance(self.rate_basis_points, bool)
                or self.rate_basis_points < 0
                or self.rate_basis_points > 100000
            ):
                raise ValueError("POS_RETAIL_TAX_RATE_INVALID")
        elif self.rate_basis_points is not None:
            raise ValueError("POS_RETAIL_TAX_RATE_NOT_APPLICABLE")
        start = self._parse_timestamp(self.effective_from, "POS_RETAIL_TAX_EFFECTIVE_FROM_INVALID")
        if self.effective_until is not None:
            end = self._parse_timestamp(self.effective_until, "POS_RETAIL_TAX_EFFECTIVE_UNTIL_INVALID")
            if end <= start:
                raise ValueError("POS_RETAIL_TAX_EFFECTIVE_INTERVAL_INVALID")

    @staticmethod
    def _parse_timestamp(value: str, code: str) -> datetime:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(code)
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as error:
            raise ValueError(code) from error
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError(code)
        return parsed

    def is_effective_at(self, instant: str) -> bool:
        """Return whether this policy revision is effective at an aware instant."""
        at = self._parse_timestamp(instant, "POS_RETAIL_TAX_LOOKUP_TIMESTAMP_INVALID")
        start = self._parse_timestamp(self.effective_from, "POS_RETAIL_TAX_EFFECTIVE_FROM_INVALID")
        if at < start:
            return False
        if self.effective_until is None:
            return True
        end = self._parse_timestamp(self.effective_until, "POS_RETAIL_TAX_EFFECTIVE_UNTIL_INVALID")
        return at < end

    def calculate_unit(self, configured_unit_price_minor: int) -> tuple[int, int, int]:
        """Return (net unit, tax unit, gross unit) using integer minor units."""
        if (
            not isinstance(configured_unit_price_minor, int)
            or isinstance(configured_unit_price_minor, bool)
            or configured_unit_price_minor < 0
        ):
            raise ValueError("POS_RETAIL_TAX_AMOUNT_INVALID")
        if self.treatment is not POSRetailTaxTreatment.TAXABLE or self.rate_basis_points == 0:
            return configured_unit_price_minor, 0, configured_unit_price_minor
        rate = self.rate_basis_points
        if self.tax_inclusive:
            denominator = 10000 + rate
            numerator = configured_unit_price_minor * rate
            tax = self._round(numerator, denominator)
            net = configured_unit_price_minor - tax
            return net, tax, configured_unit_price_minor
        numerator = configured_unit_price_minor * rate
        tax = self._round(numerator, 10000)
        return configured_unit_price_minor, tax, configured_unit_price_minor + tax

    def _round(self, numerator: int, denominator: int) -> int:
        if self.rounding is POSRetailTaxRounding.HALF_UP:
            return (numerator + denominator // 2) // denominator
        return numerator // denominator

    def to_dict(self) -> dict[str, object]:
        """Serialize the exact immutable tax policy snapshot."""
        return {
            "tenant_id": self.tenant_id,
            "tax_policy_id": self.tax_policy_id,
            "revision": self.revision,
            "jurisdiction_code": self.jurisdiction_code,
            "tax_category_id": self.tax_category_id,
            "treatment": self.treatment.value,
            "rate_basis_points": self.rate_basis_points,
            "tax_inclusive": self.tax_inclusive,
            "rounding": self.rounding.value,
            "effective_from": self.effective_from,
            "effective_until": self.effective_until,
        }


# ARTIFACT: pos_retail_tax.py
# VERSION: v1.0.0-POS-RETAIL-TAX-DOMAIN
# AUTHORITY BOUNDARY: Explicit tax policy and deterministic arithmetic only; no filing or remittance authority.
# TENANT POSTURE: Tenant/jurisdiction/category and effective-time scope are mandatory.
# FAIL-CLOSED POSTURE: Missing or invalid policy, rate, timestamp, amount and rounding reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; this domain does not execute or settle funds.
# END OF WILSY OS SOVEREIGN ARTIFACT
