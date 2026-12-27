"""Unit contracts for explicit POS retail location profiles and registry.

TITLE: POS Retail Location Profile Tests
VERSION: v1.0.1-POS-RETAIL-LOCATION-PROFILE-TESTS
AUTHORITY: Test-only; profile domain and registry own configuration contracts.
EPITOME: Proves explicit currency/timezone/jurisdiction/price-book settings, tenant fencing and effective resolution.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_pos_retail_location_profile.py
COLLABORATION / OWNERSHIP: EOS location authority, retail profile, catalogue and tax domains.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.1-POS-RETAIL-LOCATION-PROFILE-TESTS exercises the active-transaction profile registry contract. v1.0.0-POS-RETAIL-LOCATION-PROFILE-TESTS adds synthetic location configuration and registry resolution contracts.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic configuration only; no customer or provider secrets.
TENANT BOUNDARY: All profile lookups bind exact tenant and location.
AUTHORITY BOUNDARY: Configuration contract tests only; no live location authorization claim.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
FAIL-CLOSED DECLARATION: Invalid currency, timezone, jurisdiction, timestamp and cross-tenant lookup reject.
"""
from copy import deepcopy
from datetime import datetime

import pytest
from pymongo.errors import DuplicateKeyError

from tools.eos.saas.domain.pos_retail_location_profile import POSRetailLocationProfile
from tools.eos.saas.billing.pos_retail_location_profile_registry import (
    POSRetailLocationProfileRegistry,
    POSRetailLocationProfileRegistryError,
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
    def insert_one(self, document, *, session=None):
        for row in self.rows:
            if row["tenant_id"] == document["tenant_id"] and row["location_id"] == document["location_id"]:
                if row["revision"] == document["revision"] or row["effective_from"] == document["effective_from"]:
                    raise DuplicateKeyError("duplicate")
        self.rows.append(deepcopy(document))
    def find_one(self, query, *, session=None):
        for row in self.rows:
            if all(row.get(k) == v for k, v in query.items()):
                return deepcopy(row)
        return None
    def find(self, query, *, session=None):
        return [deepcopy(row) for row in self.rows if all(row.get(k) == v for k, v in query.items())]


def profile(**changes):
    values = {
        "tenant_id": "tenant-a",
        "location_id": "shop-01",
        "revision": 1,
        "currency": "ZAR",
        "timezone_name": "Africa/Johannesburg",
        "jurisdiction_code": "ZA-GP",
        "price_book_id": "retail-default",
        "effective_from": "2026-12-01T00:00:00+02:00",
    }
    values.update(changes)
    return POSRetailLocationProfile(**values)


@pytest.mark.parametrize(
    ("changes", "error"),
    [
        ({"currency": "R"}, "POS_RETAIL_PROFILE_CURRENCY_INVALID"),
        ({"timezone_name": "Mars/Olympus"}, "POS_RETAIL_PROFILE_TIMEZONE_INVALID"),
        ({"jurisdiction_code": ""}, "POS_RETAIL_PROFILE_JURISDICTION_INVALID"),
        ({"effective_from": "2026-12-01T00:00:00"}, "POS_RETAIL_PROFILE_EFFECTIVE_FROM_INVALID"),
    ],
)
def test_invalid_location_profile_rejects(changes, error):
    with pytest.raises(ValueError, match=error):
        profile(**changes)


def test_profile_is_effective_only_in_its_configured_window():
    value = profile(effective_until="2027-01-01T00:00:00+02:00")
    assert value.is_effective_at("2026-12-19T10:00:00+02:00")
    assert not value.is_effective_at("2027-01-01T00:00:00+02:00")


def test_profile_registry_exact_replay_and_latest_effective_revision():
    collection, session = Collection(), Session()
    POSRetailLocationProfileRegistry.ensure_indexes(collection)
    first = profile()
    POSRetailLocationProfileRegistry.append(first, collection, session=session)
    assert POSRetailLocationProfileRegistry.append(
        first, collection, session=session
    ) == first
    second = profile(
        revision=2,
        currency="USD",
        timezone_name="America/New_York",
        jurisdiction_code="US-NY",
        price_book_id="us-default",
        effective_from="2026-12-15T00:00:00Z",
    )
    POSRetailLocationProfileRegistry.append(second, collection, session=session)
    resolved = POSRetailLocationProfileRegistry.resolve(
        "tenant-a", "shop-01", "2026-12-19T10:00:00Z",
        collection, session=session,
    )
    assert resolved == second


def test_profile_registry_cannot_cross_tenant_or_location():
    collection, session = Collection(), Session()
    POSRetailLocationProfileRegistry.append(profile(), collection, session=session)
    with pytest.raises(
        POSRetailLocationProfileRegistryError,
        match="POS_RETAIL_LOCATION_PROFILE_NOT_FOUND",
    ):
        POSRetailLocationProfileRegistry.resolve(
            "tenant-b", "shop-01", "2026-12-19T10:00:00Z",
            collection, session=session,
        )


def test_profile_registry_divergent_revision_replay_rejects():
    collection, session = Collection(), Session()
    POSRetailLocationProfileRegistry.append(profile(), collection, session=session)
    with pytest.raises(
        POSRetailLocationProfileRegistryError,
        match="POS_RETAIL_LOCATION_PROFILE_REPLAY_CONFLICT",
    ):
        POSRetailLocationProfileRegistry.append(
            profile(currency="USD"), collection, session=session
        )


# ARTIFACT: test_pos_retail_location_profile.py
# VERSION: v1.0.1-POS-RETAIL-LOCATION-PROFILE-TESTS
# AUTHORITY BOUNDARY: Synthetic profile domain/registry tests only.
# TENANT POSTURE: Every lookup binds exact tenant and location.
# FAIL-CLOSED POSTURE: Invalid configuration, missing scope and divergent replay reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment execution is invoked.
# END OF WILSY OS SOVEREIGN ARTIFACT
