"""Tenant-fenced persistence for versioned POS retail location profiles.

TITLE: WILSY OS POS Retail Location Profile Registry
VERSION: v1.0.2-POS-LOCATION-PROFILE-PREINSERT-REPLAY
AUTHORITY: WILSY OS Core Governance; retail location operating configuration persistence.
EPITOME: Append-only, fingerprinted effective-dated currency, timezone, jurisdiction and price-book profiles.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/billing/pos_retail_location_profile_registry.py
COLLABORATION / OWNERSHIP: EOS owns location admission; this registry owns profile persistence; catalogue and tax registries own price/tax facts.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.2-POS-LOCATION-PROFILE-PREINSERT-REPLAY checks both tenant/location/revision and tenant/location/effective-from unique keys inside the caller's active transaction before insert; exact replay returns persisted state, divergence rejects without aborting the transaction, and a concurrent unique-key race returns a retry-required error instead of reading in an aborted transaction.  requires an active Mongo transaction for every profile read and write. v1.0.0-POS-RETAIL-LOCATION-PROFILE-REGISTRY adds tenant/location scoped profile snapshots, exact replay and effective-time resolution.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Operating configuration only; no personal data or provider credentials.
TENANT BOUNDARY: Every query binds tenant_id and location_id.
AUTHORITY BOUNDARY: Configuration persistence only; no location IAM, tax inference or price authority.
FINANCIAL AUTHORITY BOUNDARY: No payment execution, settlement, tax filing or remittance.
TRANSACTION BOUNDARY: Caller owns the active Mongo session and transaction.
FAIL-CLOSED DECLARATION: Missing, corrupt, duplicate, future or expired location profile rejects.

Profiles are append-only. Resolution selects the highest effective revision only
within the exact tenant and location scope; no global defaults are inherited.
"""
from __future__ import annotations

from datetime import datetime
from hashlib import sha3_512
import json
from typing import Any

from pymongo.errors import DuplicateKeyError

from tools.eos.saas.domain.pos_retail_location_profile import POSRetailLocationProfile


class POSRetailLocationProfileRegistryError(RuntimeError):
    """Stable location retail profile persistence and resolution failure."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class POSRetailLocationProfileRegistry:
    """Append-only tenant/location retail operating profile registry."""

    @staticmethod
    def ensure_indexes(collection: Any) -> None:
        """Create unique effective revision and exact-scope resolution indexes."""
        collection.create_index(
            [("tenant_id", 1), ("location_id", 1), ("revision", 1)],
            unique=True, name="uq_pos_retail_location_profile_revision",
        )
        collection.create_index(
            [("tenant_id", 1), ("location_id", 1), ("effective_from", 1)],
            unique=True, name="uq_pos_retail_location_profile_effective_from",
        )
        collection.create_index(
            [("tenant_id", 1), ("location_id", 1), ("revision", -1)],
            name="ix_pos_retail_location_profile_resolution",
        )

    @staticmethod
    def _fingerprint(value: dict[str, Any]) -> str:
        encoded = json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        ).encode("utf-8")
        return sha3_512(encoded).hexdigest()

    @staticmethod
    def _from_document(document: dict[str, Any]) -> POSRetailLocationProfile:
        try:
            profile = POSRetailLocationProfile(
                tenant_id=document["tenant_id"],
                location_id=document["location_id"],
                revision=document["revision"],
                currency=document["currency"],
                timezone_name=document["timezone_name"],
                jurisdiction_code=document["jurisdiction_code"],
                price_book_id=document["price_book_id"],
                effective_from=document["effective_from"],
                effective_until=document.get("effective_until"),
            )
        except (KeyError, TypeError, ValueError) as error:
            raise POSRetailLocationProfileRegistryError(
                "POS_RETAIL_LOCATION_PROFILE_CORRUPT"
            ) from error
        if document.get("fingerprint") != POSRetailLocationProfileRegistry._fingerprint(
            profile.to_dict()
        ):
            raise POSRetailLocationProfileRegistryError(
                "POS_RETAIL_LOCATION_PROFILE_CORRUPT"
            )
        return profile

    @staticmethod
    def _require_session(session: Any) -> None:
        if (
            session is None
            or not callable(getattr(session, "with_transaction", None))
            or getattr(session, "has_ended", True)
            or getattr(session, "in_transaction", False) is not True
        ):
            raise POSRetailLocationProfileRegistryError(
                "POS_RETAIL_LOCATION_PROFILE_ACTIVE_TRANSACTION_REQUIRED"
            )

    @staticmethod
    def append(
        profile: POSRetailLocationProfile, collection: Any, *, session: Any,
    ) -> POSRetailLocationProfile:
        """Append immutably after checking both unique replay keys in the active transaction."""
        POSRetailLocationProfileRegistry._require_session(session)
        if not isinstance(profile, POSRetailLocationProfile):
            raise POSRetailLocationProfileRegistryError(
                "POS_RETAIL_LOCATION_PROFILE_INVALID"
            )
        revision_selector = {
            "tenant_id": profile.tenant_id,
            "location_id": profile.location_id,
            "revision": profile.revision,
        }
        effective_selector = {
            "tenant_id": profile.tenant_id,
            "location_id": profile.location_id,
            "effective_from": profile.effective_from,
        }
        existing_documents = [
            document
            for document in (
                collection.find_one(revision_selector, session=session),
                collection.find_one(effective_selector, session=session),
            )
            if document is not None
        ]
        if existing_documents:
            persisted_profiles = [
                POSRetailLocationProfileRegistry._from_document(document)
                for document in existing_documents
            ]
            if all(
                persisted.to_dict() == profile.to_dict()
                for persisted in persisted_profiles
            ):
                return persisted_profiles[0]
            raise POSRetailLocationProfileRegistryError(
                "POS_RETAIL_LOCATION_PROFILE_REPLAY_CONFLICT"
            )

        payload = profile.to_dict()
        payload["fingerprint"] = POSRetailLocationProfileRegistry._fingerprint(
            profile.to_dict()
        )
        try:
            collection.insert_one(payload, session=session)
        except DuplicateKeyError as error:
            # MongoDB aborts the transaction on duplicate-key writes. Do not query
            # through the now-aborted caller session; the caller must retry the
            # whole transaction from fresh state before reconciling the winner.
            raise POSRetailLocationProfileRegistryError(
                "POS_RETAIL_LOCATION_PROFILE_CONCURRENT_WRITE_REQUIRES_RETRY"
            ) from error
        return profile

    @staticmethod
    def resolve(
        tenant_id: str, location_id: str, at: str, collection: Any, *,
        session: Any,
    ) -> POSRetailLocationProfile:
        """Resolve latest effective profile within the exact tenant/location."""
        POSRetailLocationProfileRegistry._require_session(session)
        documents = collection.find(
            {"tenant_id": tenant_id, "location_id": location_id},
            session=session,
        )
        candidates: list[POSRetailLocationProfile] = []
        for document in documents:
            profile = POSRetailLocationProfileRegistry._from_document(document)
            if profile.is_effective_at(at):
                candidates.append(profile)
        if not candidates:
            raise POSRetailLocationProfileRegistryError(
                "POS_RETAIL_LOCATION_PROFILE_NOT_FOUND"
            )
        candidates.sort(
            key=lambda item: (
                item.revision,
                datetime.fromisoformat(item.effective_from.replace("Z", "+00:00")),
            ),
            reverse=True,
        )
        return candidates[0]


# ARTIFACT: pos_retail_location_profile_registry.py
# VERSION: v1.0.2-POS-LOCATION-PROFILE-PREINSERT-REPLAY
# AUTHORITY BOUNDARY: Tenant-fenced immutable location profile persistence only.
# TENANT POSTURE: Every query binds exact tenant and location; no global fallback.
# FAIL-CLOSED POSTURE: Missing, corrupt, future or expired operating profile rejects.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment or settlement execution occurs.
# END OF WILSY OS SOVEREIGN ARTIFACT
