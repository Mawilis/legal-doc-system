"""Authenticated POS cashier-shift service.

TITLE: WILSY OS POS Cashier Shift Service
VERSION: v1.1.1-CASHIER-SHIFT-SERVICE
AUTHORITY: WILSY OS Core Governance; authenticated POS commercial operations.
EPITOME: Composes active POS entitlement, exact location assignment, persisted cash-tender evidence and durable cashier shift/cash-up records.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/billing/pos_cashier_shift_service.py
COLLABORATION / OWNERSHIP: POSWorkspaceService owns shared tenant/entitlement/location admission; POSCashierShiftRegistry owns durable shift persistence; HTTP router owns exact IAM command permissions.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.1.1-CASHIER-SHIFT-SERVICE derives shift currency from the effective tenant/location profile and generates opened_at/closed_at server-side; browser-supplied currency and timestamps are ignored. v1.0.0-CASHIER-SHIFT-SERVICE introduces self-owned cashier shift open/read/cash-evidence attachment/close operations.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No browser-supplied tenant or principal identity; source cash evidence is re-read and fingerprint-verified before attachment.
TENANT BOUNDARY: Every command is admitted against authenticated tenant, principal and active location assignment; evidence and shift reads bind tenant/location.
AUTHORITY BOUNDARY: Service enforces cashier ownership and business admission; HTTP dependencies must independently enforce exact EOS IAM permissions.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns financial execution and settlement; physical drawer reconciliation is not payment settlement.
TRANSACTION BOUNDARY: Caller owns one Mongo session and transaction across admission, source evidence read and shift mutation.
FAIL-CLOSED DECLARATION: Unassigned location, foreign cashier, missing/non-cash/corrupt evidence, duplicate shift, stale mutation and divergent replay reject.

This service intentionally supports a cashier opening, operating and closing
their own shift only. Supervisor overrides, cross-cashier closeout, till
transfer, float adjustment and paid-out operations are not inferred or exposed.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from tools.eos.saas.domain.pos_commercial import (
    POSCashierShift,
    POSCashierShiftCashEntry,
    POSCashierShiftStatus,
)
from tools.eos.saas.billing.pos_workspace_service import (
    POSWorkspaceService,
    POSWorkspaceServiceError,
)
from tools.eos.saas.billing.pos_cashier_shift_registry import (
    POSCashierShiftRegistry,
    POSCashierShiftRegistryError,
)
from tools.eos.saas.billing.pos_commercial_evidence_registry import (
    POSCommercialEvidenceRegistry,
    POSCommercialEvidenceRegistryError,
)
from tools.eos.saas.billing.pos_retail_location_profile_registry import (
    POSRetailLocationProfileRegistry, POSRetailLocationProfileRegistryError,
)


class POSCashierShiftServiceError(RuntimeError):
    """Structured cashier-shift admission, evidence or lifecycle failure."""

    def __init__(self, code: str) -> None:
        """Create a stable machine-readable service error."""
        self.code = code
        super().__init__(code)


class POSCashierShiftService(POSWorkspaceService):
    """Authenticated POS workspace with self-owned cashier shift operations.

    Inherits the canonical POS entitlement and active location admission
    implementation. The caller must still bind each method to the exact EOS
    permission dependency and an active caller-owned transaction.
    """

    __slots__ = ("_shifts", "_retail_profiles")

    def __init__(self, *, shifts_collection: Any, retail_location_profiles_collection: Any, **workspace_dependencies: Any) -> None:
        """Compose the existing POS workspace dependencies and shift collection."""
        if shifts_collection is None or retail_location_profiles_collection is None:
            raise POSCashierShiftServiceError("POS_SHIFT_DEPENDENCY_REQUIRED")
        super().__init__(**workspace_dependencies)
        self._shifts = shifts_collection
        self._retail_profiles = retail_location_profiles_collection

    def open_shift(self, *, tenant_id: str, principal_id: str,
                   location_id: str, shift_id: str, currency: str,
                   opened_at: str, opening_float_minor: int,
                   idempotency_key: str, session: Any) -> dict[str, Any]:
        """Open one cashier-owned shift after live entitlement/location admission.

        The registry enforces one open shift per cashier/location and exact
        idempotency. The HTTP caller must enforce the dedicated open permission.
        """
        self._admit(
            tenant_id=tenant_id, principal_id=principal_id,
            location_id=location_id, session=session,
        )
        try:
            opened_at = datetime.now(timezone.utc).isoformat()
            profile = POSRetailLocationProfileRegistry.resolve(
                tenant_id, location_id, opened_at, self._retail_profiles,
                session=session,
            )
            shift = POSCashierShift(
                tenant_id=tenant_id, location_id=location_id,
                shift_id=shift_id, cashier_principal_id=principal_id,
                currency=profile.currency, opened_at=opened_at,
                opening_float_minor=opening_float_minor,
            )
            persisted = POSCashierShiftRegistry.open(
                shift, self._shifts, idempotency_key=idempotency_key,
                session=session,
            )
            return persisted.to_dict()
        except POSRetailLocationProfileRegistryError as error:
            raise POSCashierShiftServiceError(error.code) from error
        except (ValueError, TypeError) as error:
            raise POSCashierShiftServiceError("POS_SHIFT_OPEN_INVALID") from error
        except POSCashierShiftRegistryError as error:
            raise POSCashierShiftServiceError(error.code) from error

    def read_shift(self, *, tenant_id: str, principal_id: str,
                   location_id: str, shift_id: str, session: Any) -> dict[str, Any]:
        """Read only the authenticated cashier's own tenant/location shift."""
        self._admit(
            tenant_id=tenant_id, principal_id=principal_id,
            location_id=location_id, session=session,
        )
        try:
            shift = POSCashierShiftRegistry.get(
                tenant_id, location_id, shift_id, self._shifts,
                session=session,
            )
        except POSCashierShiftRegistryError as error:
            raise POSCashierShiftServiceError(error.code) from error
        if shift.cashier_principal_id != principal_id:
            raise POSCashierShiftServiceError("POS_SHIFT_NOT_FOUND")
        return shift.to_dict()

    def attach_cash_tender(self, *, tenant_id: str, principal_id: str,
                           location_id: str, shift_id: str, sale_id: str,
                           evidence_id: str, session: Any) -> dict[str, Any]:
        """Attach verified cash-tender evidence to the cashier's open shift.

        The evidence registry verifies the stored record fingerprint on read.
        The service additionally checks its canonical type, tenant/location,
        sale, actor, currency and cash arithmetic before creating a reference.
        Refund and electronic tender intents can never enter drawer cash.
        """
        self._admit(
            tenant_id=tenant_id, principal_id=principal_id,
            location_id=location_id, session=session,
        )
        try:
            shift = POSCashierShiftRegistry.get(
                tenant_id, location_id, shift_id, self._shifts,
                session=session,
            )
            if shift.cashier_principal_id != principal_id:
                raise POSCashierShiftServiceError("POS_SHIFT_NOT_FOUND")
            if shift.status is not POSCashierShiftStatus.OPEN:
                raise POSCashierShiftServiceError("POS_SHIFT_NOT_OPEN")
            sale = self._sale(
                tenant_id=tenant_id, principal_id=principal_id,
                location_id=location_id, sale_id=sale_id, session=session,
            )
            rows = POSCommercialEvidenceRegistry.list_sale_evidence(
                tenant_id=tenant_id, location_id=location_id,
                sale_id=sale_id, collection=self._evidence, session=session,
            )
            row = next((item for item in rows if item.get("evidence_id") == evidence_id), None)
            if row is None:
                raise POSCashierShiftServiceError("POS_SHIFT_CASH_EVIDENCE_NOT_FOUND")
            if (
                row.get("evidence_type") != "CASH_TENDER"
                or row.get("tenant_id") != tenant_id
                or row.get("location_id") != location_id
                or row.get("sale_id") != sale_id
                or row.get("sale_fingerprint") != sale.fingerprint
                or row.get("recorded_by_principal_id") != principal_id
            ):
                raise POSCashierShiftServiceError("POS_SHIFT_CASH_EVIDENCE_PROVENANCE_INVALID")
            evidence = row.get("evidence")
            if not isinstance(evidence, dict):
                raise POSCashierShiftServiceError("POS_SHIFT_CASH_EVIDENCE_CORRUPT")
            if evidence.get("operator_id") != principal_id:
                raise POSCashierShiftServiceError("POS_SHIFT_CASH_EVIDENCE_PROVENANCE_INVALID")
            entry = POSCashierShiftCashEntry(
                tenant_id=tenant_id,
                location_id=location_id,
                currency=evidence["currency"],
                evidence_id=evidence_id,
                sale_id=sale_id,
                recorded_by_principal_id=principal_id,
                recorded_at=evidence["recorded_at"],
                amount_due_minor=evidence["amount_due_minor"],
                cash_received_minor=evidence["cash_received_minor"],
                change_due_minor=evidence["change_due_minor"],
                evidence_fingerprint=row["fingerprint"],
            )
            if entry.currency != shift.currency:
                raise POSCashierShiftServiceError("POS_SHIFT_CURRENCY_MISMATCH")
            updated = POSCashierShiftRegistry.attach_cash_evidence(
                tenant_id=tenant_id, location_id=location_id,
                shift_id=shift_id, entry=entry,
                collection=self._shifts, session=session,
            )
            return updated.to_dict()
        except POSCashierShiftServiceError:
            raise
        except POSCashierShiftRegistryError as error:
            raise POSCashierShiftServiceError(error.code) from error
        except POSCommercialEvidenceRegistryError as error:
            raise POSCashierShiftServiceError("POS_SHIFT_CASH_EVIDENCE_UNAVAILABLE") from error
        except (KeyError, TypeError, ValueError) as error:
            raise POSCashierShiftServiceError("POS_SHIFT_CASH_EVIDENCE_CORRUPT") from error

    def close_shift(self, *, tenant_id: str, principal_id: str,
                    location_id: str, shift_id: str, closed_at: str,
                    closing_counted_cash_minor: int, idempotency_key: str,
                    session: Any) -> dict[str, Any]:
        """Close the authenticated cashier's own shift with counted cash evidence.

        Closing does not execute a refund, deposit cash, reconcile a bank or
        assert payment settlement. The exact IAM close permission is owned by
        the router and is not inferred by this service.
        """
        self._admit(
            tenant_id=tenant_id, principal_id=principal_id,
            location_id=location_id, session=session,
        )
        try:
            shift = POSCashierShiftRegistry.get(
                tenant_id, location_id, shift_id, self._shifts,
                session=session,
            )
            if shift.cashier_principal_id != principal_id:
                raise POSCashierShiftServiceError("POS_SHIFT_NOT_FOUND")
            closed = POSCashierShiftRegistry.close(
                tenant_id=tenant_id, location_id=location_id,
                shift_id=shift_id, closed_at=datetime.now(timezone.utc).isoformat(),
                closed_by_principal_id=principal_id,
                closing_counted_cash_minor=closing_counted_cash_minor,
                idempotency_key=idempotency_key,
                collection=self._shifts, session=session,
            )
            return closed.to_dict()
        except POSCashierShiftServiceError:
            raise
        except POSCashierShiftRegistryError as error:
            raise POSCashierShiftServiceError(error.code) from error
        except (ValueError, TypeError) as error:
            raise POSCashierShiftServiceError("POS_SHIFT_CLOSE_INVALID") from error


__all__ = ["POSCashierShiftService", "POSCashierShiftServiceError"]


# ARTIFACT: tools/eos/saas/billing/pos_cashier_shift_service.py
# VERSION: v1.1.1-CASHIER-SHIFT-SERVICE
# AUTHORITY BOUNDARY: Exact EOS IAM permission is required at the HTTP router; service rechecks tenant entitlement and location assignment.
# TENANT POSTURE: Authenticated tenant/principal/location only; shift ownership and cash evidence scope are verified.
# FAIL-CLOSED POSTURE: Missing, foreign, non-cash, corrupt, duplicate or stale evidence rejects.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment execution or settlement is asserted.
# END OF WILSY OS SOVEREIGN ARTIFACT
