"""Real Mongo replica-set certificate for immutable POS retail tax snapshots.

TITLE: POS Retail Tax Real Mongo Certificate
VERSION: v1.0.1-POS-RETAIL-TAX-PER-TEST-ISOLATION
AUTHORITY: Test-only; retail tax registry owns persisted policy snapshots.
EPITOME: Proves tenant-scoped uniqueness, effective revision resolution, corruption detection and transaction rollback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_pos_retail_tax_real_mongo.py
COLLABORATION / OWNERSHIP: POS retail tax domain, registry and disposable replica-set certification.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.1-POS-RETAIL-TAX-PER-TEST-ISOLATION gives each tax-policy replica-set certificate a fresh UUID database so effective snapshots and duplicate-policy checks cannot leak across tests.  adds isolated Mongo policy persistence, effective resolution and rollback scenarios.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic tenant and policy fixtures only.
TENANT BOUNDARY: Every policy query binds tenant, jurisdiction and category.
AUTHORITY BOUNDARY: Registry persistence only; no official tax-rate or filing authority is asserted.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns payment execution and settlement.
TRANSACTION BOUNDARY: Caller-owned replica-set session and transaction.
FAIL-CLOSED DECLARATION: Missing Mongo URI, duplicate policy, corrupt snapshot and rollback errors fail explicitly.
"""
from __future__ import annotations

import os
import uuid

import pytest
from pymongo import MongoClient

from tools.eos.saas.billing.pos_retail_tax_registry import (
    POSRetailTaxRegistry,
    POSRetailTaxRegistryError,
)
from tools.eos.saas.domain.pos_retail_tax import (
    POSRetailTaxRounding,
    POSRetailTaxSnapshot,
    POSRetailTaxTreatment,
)


URI = os.environ.get("TEST_VENDOR_MONGO_URI", "").strip()


@pytest.fixture
def runtime():
    if not URI:
        raise RuntimeError("TEST_VENDOR_MONGO_URI is required")
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")
    database = client[f"pos_retail_tax_{uuid.uuid4().hex}"]
    policies = database["tax_policies"]
    POSRetailTaxRegistry.ensure_indexes(policies)
    yield client, policies
    client.drop_database(database.name)
    client.close()


def policy(*, tenant="tenant-a", jurisdiction="ZA-GP", category="STANDARD", revision=1, start="2026-04-01T00:00:00+02:00", rate=1500):
    return POSRetailTaxSnapshot(
        tenant_id=tenant,
        tax_policy_id=f"tax-{jurisdiction}-{category}-v{revision}",
        revision=revision,
        jurisdiction_code=jurisdiction,
        tax_category_id=category,
        treatment=POSRetailTaxTreatment.TAXABLE,
        rate_basis_points=rate,
        tax_inclusive=True,
        rounding=POSRetailTaxRounding.HALF_UP,
        effective_from=start,
    )


def test_real_mongo_tax_policy_effective_revision_and_tenant_scope(runtime):
    _, policies = runtime
    first = policy()
    second = policy(revision=2, start="2026-10-01T00:00:00+02:00", rate=1600)
    POSRetailTaxRegistry.append(first, policies)
    POSRetailTaxRegistry.append(second, policies)
    resolved = POSRetailTaxRegistry.resolve(
        "tenant-a", "ZA-GP", "STANDARD",
        "2026-12-19T10:00:00+02:00", policies,
    )
    assert resolved == second
    with pytest.raises(POSRetailTaxRegistryError, match="POS_RETAIL_TAX_POLICY_NOT_FOUND"):
        POSRetailTaxRegistry.resolve(
            "tenant-b", "ZA-GP", "STANDARD",
            "2026-12-19T10:00:00+02:00", policies,
        )


def test_real_mongo_duplicate_effective_policy_rejects(runtime):
    _, policies = runtime
    original = policy()
    POSRetailTaxRegistry.append(original, policies)
    with pytest.raises(POSRetailTaxRegistryError, match="POS_RETAIL_TAX_POLICY_REPLAY_CONFLICT"):
        POSRetailTaxRegistry.append(original, policies)


def test_real_mongo_corrupt_tax_policy_fingerprint_rejects(runtime):
    _, policies = runtime
    original = policy()
    POSRetailTaxRegistry.append(original, policies)
    policies.update_one(
        {
            "tenant_id": original.tenant_id,
            "jurisdiction_code": original.jurisdiction_code,
            "tax_category_id": original.tax_category_id,
        },
        {"$set": {"rate_basis_points": 9999}},
    )
    with pytest.raises(POSRetailTaxRegistryError, match="POS_RETAIL_TAX_POLICY_CORRUPT"):
        POSRetailTaxRegistry.resolve(
            original.tenant_id, original.jurisdiction_code,
            original.tax_category_id, "2026-12-19T10:00:00+02:00", policies,
        )


def test_real_mongo_caller_transaction_rolls_back_policy(runtime):
    client, policies = runtime
    candidate = policy(tenant=f"rollback-{uuid.uuid4().hex}")
    with client.start_session() as session:
        with pytest.raises(RuntimeError, match="synthetic rollback"):
            def operation(active_session):
                POSRetailTaxRegistry.append(candidate, policies, session=active_session)
                raise RuntimeError("synthetic rollback")
            session.with_transaction(operation)
    assert policies.count_documents(
        {
            "tenant_id": candidate.tenant_id,
            "jurisdiction_code": candidate.jurisdiction_code,
            "tax_category_id": candidate.tax_category_id,
        }
    ) == 0


# ARTIFACT: test_pos_retail_tax_real_mongo.py
# VERSION: v1.0.1-POS-RETAIL-TAX-PER-TEST-ISOLATION
# AUTHORITY BOUNDARY: Disposable Mongo persistence certificate only; no tax filing authority.
# TENANT POSTURE: Synthetic tenant and jurisdiction policy fixtures only.
# FAIL-CLOSED POSTURE: Duplicate, corrupt and rolled-back policy snapshots cannot be treated as persisted.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment execution is invoked.
# END OF WILSY OS SOVEREIGN ARTIFACT
