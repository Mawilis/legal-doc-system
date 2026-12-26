"""Disposable Mongo replica-set certificate for tenant POS retail location profiles.

TITLE: POS Retail Location Profile Real Mongo Certificate
VERSION: v1.1.1-POS-RETAIL-PROFILE-PER-TEST-ISOLATION
AUTHORITY: Test-only; profile registry owns immutable location configuration persistence.
EPITOME: Proves exact-scope profile persistence, exact replay and effective revision resolution.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_pos_retail_location_profile_real_mongo.py
COLLABORATION / OWNERSHIP: EOS location authority, retail profile, price catalogue and tax policy.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.1.1-POS-RETAIL-PROFILE-PER-TEST-ISOLATION gives each location-profile replica-set certificate a fresh UUID database so effective revisions and transactions remain test-isolated.  runs all profile reads inside explicit active Mongo transactions. v1.0.0-POS-RETAIL-LOCATION-PROFILE-REAL-MONGO adds replica-set certification for multi-currency, timezone and jurisdiction profile revisions.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic tenant/location configuration only; isolated disposable database.
TENANT BOUNDARY: Every read/write is fenced by tenant and location.
AUTHORITY BOUNDARY: Persistence certificate only; no location authorization or tax determination claim.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
TRANSACTION BOUNDARY: Explicit caller-owned Mongo sessions and transactions.
FAIL-CLOSED DECLARATION: Missing profile, corrupt fingerprint, divergent replay and cross-tenant lookup reject.
"""
from __future__ import annotations

import os
import uuid

import pytest
from pymongo import MongoClient

from tools.eos.saas.domain.pos_retail_location_profile import POSRetailLocationProfile
from tools.eos.saas.billing.pos_retail_location_profile_registry import (
    POSRetailLocationProfileRegistry,
    POSRetailLocationProfileRegistryError,
)


URI = os.environ.get("TEST_VENDOR_MONGO_URI", "").strip()


@pytest.fixture
def runtime():
    if not URI:
        raise RuntimeError("TEST_VENDOR_MONGO_URI is required")
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")
    database = client[f"pos_location_profile_{uuid.uuid4().hex}"]
    collection = database["profiles"]
    POSRetailLocationProfileRegistry.ensure_indexes(collection)
    yield client, collection
    client.drop_database(database.name)
    client.close()


def make_profile(tenant="tenant-a", location="shop-01", revision=1, currency="ZAR",
                 timezone_name="Africa/Johannesburg", jurisdiction="ZA-GP",
                 price_book="za-retail", start="2026-12-01T00:00:00+02:00"):
    return POSRetailLocationProfile(
        tenant_id=tenant,
        location_id=location,
        revision=revision,
        currency=currency,
        timezone_name=timezone_name,
        jurisdiction_code=jurisdiction,
        price_book_id=price_book,
        effective_from=start,
    )


def append(client, profile, collection):
    with client.start_session() as session:
        return session.with_transaction(
            lambda active: POSRetailLocationProfileRegistry.append(
                profile, collection, session=active
            )
        )


def test_real_mongo_exact_profile_replay_and_effective_revision(runtime):
    client, collection = runtime
    first = make_profile()
    append(client, first, collection)
    append(client, first, collection)
    second = make_profile(
        revision=2, currency="USD", timezone_name="America/New_York",
        jurisdiction="US-NY", price_book="us-retail",
        start="2026-12-15T00:00:00Z",
    )
    append(client, second, collection)
    with client.start_session() as session:
        with session.start_transaction():
            resolved = POSRetailLocationProfileRegistry.resolve(
                "tenant-a", "shop-01", "2026-12-19T10:00:00Z",
                collection, session=session,
            )
    assert resolved == second
    assert collection.count_documents({"tenant_id": "tenant-a"}) == 2


def test_real_mongo_profile_isolation_and_divergent_replay(runtime):
    client, collection = runtime
    profile = make_profile()
    append(client, profile, collection)
    with client.start_session() as session:
        with session.start_transaction():
            with pytest.raises(
                POSRetailLocationProfileRegistryError,
                match="POS_RETAIL_LOCATION_PROFILE_NOT_FOUND",
            ):
                POSRetailLocationProfileRegistry.resolve(
                    "tenant-other", "shop-01", "2026-12-19T10:00:00Z",
                    collection, session=session,
                )
    changed = make_profile(currency="USD")
    with pytest.raises(
        POSRetailLocationProfileRegistryError,
        match="POS_RETAIL_LOCATION_PROFILE_REPLAY_CONFLICT",
    ):
        append(client, changed, collection)


# ARTIFACT: test_pos_retail_location_profile_real_mongo.py
# VERSION: v1.1.1-POS-RETAIL-PROFILE-PER-TEST-ISOLATION
# AUTHORITY BOUNDARY: Disposable real-Mongo location profile persistence certificate only.
# TENANT POSTURE: Synthetic tenant/location profiles only.
# FAIL-CLOSED POSTURE: Cross-tenant lookup, missing profile and divergent replay reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment or settlement execution is invoked.
# END OF WILSY OS SOVEREIGN ARTIFACT
