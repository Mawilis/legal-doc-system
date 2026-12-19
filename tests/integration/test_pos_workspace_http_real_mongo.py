"""Real-replica-set HTTP-to-POS persistence certificate.

TITLE: POS Workspace HTTP Real Mongo Certificate
VERSION: v1.0.0-POS-WORKSPACE-HTTP-REAL-MONGO
AUTHORITY: Test-only transport/persistence certificate after injected authenticated context.
EPITOME: Prove HTTP sale create, exact replay, divergent replay, location denial and persisted readback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_pos_workspace_http_real_mongo.py
COLLABORATION / OWNERSHIP: POS API and Mongo transaction certification.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.0.0-POS-WORKSPACE-HTTP-REAL-MONGO adds a synthetic FastAPI-to-real-replica-set POS sale vertical test.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic opaque identifiers only; no external provider or real shop.
TENANT BOUNDARY: Random per-test tenant; current POS entitlement and location assignment are durable and exact.
AUTHORITY BOUNDARY: Test injects the result of the separately certified tenant IAM dependency; it does not certify token authentication or permission issuance.
FINANCIAL AUTHORITY BOUNDARY: No provider invoked; no paid or settled state; Kennel EOS remains exclusive.
TRANSACTION BOUNDARY: Test owns isolated database and replica-set sessions.
FAIL-CLOSED DECLARATION: Missing replica set skips; denied location and divergent replay reject.
"""
from __future__ import annotations

from datetime import datetime, timezone
import os
from types import SimpleNamespace
import uuid
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from tools.eos.api import pos_workspace_router as pos_api
from tools.eos.saas.domain.pos_commercial import POSStatus
from tools.eos.saas.domain.pos_location_assignment import (
    POSLocationAssignment, POSLocationAssignmentStatus,
)
from tools.eos.saas.domain.tenant_product_entitlement import (
    TenantProductEntitlementState, create_tenant_product_entitlement,
)
from tools.eos.saas.billing.pos_location_assignment_registry import (
    CURRENT_COLLECTION as LOCATION_CURRENT,
    HISTORY_COLLECTION as LOCATION_HISTORY,
    POSLocationAssignmentRegistry,
)
from tools.eos.saas.entitlement.product_catalogue import TenantProductId
from tools.eos.saas.entitlement.tenant_product_entitlement_composer import (
    derive_tenant_product_entitlement_id,
)
from tools.eos.saas.entitlement.tenant_product_entitlement_registry import (
    CURRENT_COLLECTION as ENTITLEMENT_CURRENT,
    HISTORY_COLLECTION as ENTITLEMENT_HISTORY,
    create_or_replay,
    ensure_indexes as ensure_entitlement_indexes,
    transition as transition_entitlement,
)


MONGO_URI = os.getenv(
    "TEST_VENDOR_MONGO_URI",
    "mongodb://127.0.0.1:27027/?replicaSet=wilsyVendorCertRS",
)
EXPECTED_REPLICA_SET = "wilsyVendorCertRS"
NOW = datetime(2026, 12, 19, 10, 0, tzinfo=timezone.utc)


@pytest.fixture
def runtime(monkeypatch: Any):
    client = MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=3000,
        retryWrites=True,
    )
    database = None
    try:
        try:
            hello = client.admin.command("hello")
        except PyMongoError as error:
            pytest.skip(f"host Mongo unavailable during hello: {type(error).__name__}")
        if hello.get("setName") != EXPECTED_REPLICA_SET or not hello.get("isWritablePrimary"):
            pytest.skip("expected writable wilsyVendorCertRS replica set")
        database = client[f"pos_http_{uuid.uuid4().hex}"]
        pos_api.ensure_pos_workspace_indexes(database)
        history = database.get_collection(ENTITLEMENT_HISTORY)
        current = database.get_collection(ENTITLEMENT_CURRENT)
        ensure_entitlement_indexes(history, current)

        tenant = f"synthetic-tenant-{uuid.uuid4().hex}"
        principal = f"synthetic-cashier-{uuid.uuid4().hex}"
        location = f"synthetic-shop-{uuid.uuid4().hex}"
        entitlement_id = derive_tenant_product_entitlement_id(
            tenant, TenantProductId.POS,
        )
        pending = create_tenant_product_entitlement(
            tenant_id=tenant,
            entitlement_id=entitlement_id,
            product_id=TenantProductId.POS,
            source_evidence_reference="synthetic-pos-product-source",
            source_evidence_fingerprint="1" * 128,
        )
        location_history = database.get_collection(LOCATION_HISTORY)
        location_current = database.get_collection(LOCATION_CURRENT)
        POSLocationAssignmentRegistry.ensure_indexes(
            location_history, location_current,
        )

        def seed(session: Any) -> None:
            create_or_replay(
                pending, history, current, session=session,
            )
            transition_entitlement(
                tenant_id=tenant,
                entitlement_id=entitlement_id,
                target_state=TenantProductEntitlementState.ACTIVE,
                expected_revision=0,
                evidence_reference="synthetic-pos-product-activation",
                evidence_fingerprint="2" * 128,
                occurred_at=NOW,
                history_collection=history,
                current_collection=current,
                session=session,
            )
            assignment = POSLocationAssignment(
                tenant_id=tenant,
                location_id=location,
                principal_id=principal,
                assignment_id=f"assignment-{uuid.uuid4().hex}",
                revision=0,
                status=POSLocationAssignmentStatus.ACTIVE,
                authority_reference="synthetic-owner-location-assignment",
                authority_fingerprint="3" * 128,
                idempotency_key=f"assignment-{uuid.uuid4().hex}",
                occurred_at=NOW,
                changed_by_principal_id="synthetic-owner",
            )
            POSLocationAssignmentRegistry.issue(
                assignment, location_history, location_current,
                session=session,
            )

        with client.start_session() as session:
            session.with_transaction(seed)

        monkeypatch.setattr(pos_api, "get_client", lambda: client)
        monkeypatch.setattr(pos_api, "get_database", lambda: database)

        application = FastAPI()
        application.state.pos_workspace_indexes_ready = True
        application.include_router(pos_api.router, prefix="/api")
        context = SimpleNamespace(
            tenant_id=tenant,
            identity=SimpleNamespace(identity_id=principal),
            decision=SimpleNamespace(
                business_role="tenant_pos_operator",
                authorization_role="POS_OPERATOR",
            ),
        )
        application.dependency_overrides[pos_api._CREATE] = lambda: context
        application.dependency_overrides[pos_api._READ] = lambda: context

        yield TestClient(application), client, database, tenant, principal, location
    finally:
        if database is not None:
            client.drop_database(database.name)
        client.close()


def _sale_payload(price_minor: int = 1250) -> dict[str, Any]:
    return {
        "sale_id": "synthetic-sale-001",
        "currency": "ZAR",
        "lines": [
            {
                "product_id": "synthetic-product-001",
                "sku": "SYN-001",
                "description": "Synthetic bread",
                "quantity": 2,
                "unit_price_minor": price_minor,
                "discount_minor": 0,
                "tax_minor": 0,
                "currency": "ZAR",
            }
        ],
    }


def test_real_http_create_replay_readback_and_location_denial(runtime: Any) -> None:
    client, _mongo, database, tenant, _principal, location = runtime
    headers = {
        "X-Tenant-ID": tenant,
        "Idempotency-Key": "synthetic-pos-sale-idem-001",
    }
    path = f"/api/pos/locations/{location}/sales"

    created = client.post(path, headers=headers, json=_sale_payload())
    assert created.status_code == 201
    assert created.json()["tenant_id"] == tenant
    assert created.json()["location_id"] == location
    assert created.json()["status"] == POSStatus.COMPLETED_COMMERCIAL.value

    replay = client.post(path, headers=headers, json=_sale_payload())
    assert replay.status_code == 201
    assert replay.json() == created.json()

    readback = client.get(
        f"{path}/synthetic-sale-001",
        headers={"X-Tenant-ID": tenant},
    )
    assert readback.status_code == 200
    assert readback.json()["sale"] == created.json()
    assert readback.json()["financial_state"] == "NOT_ASSERTED_BY_POS"

    sales = database.get_collection("pos_sales")
    assert sales.count_documents({
        "tenant_id": tenant,
        "location_id": location,
        "sale_id": "synthetic-sale-001",
    }) == 1

    divergent = client.post(path, headers=headers, json=_sale_payload(1299))
    assert divergent.status_code == 409

    denied = client.post(
        "/api/pos/locations/unassigned-synthetic-location/sales",
        headers={
            "X-Tenant-ID": tenant,
            "Idempotency-Key": "synthetic-pos-sale-idem-denied",
        },
        json=_sale_payload(),
    )
    assert denied.status_code == 403

    assert sales.count_documents({"tenant_id": tenant}) == 1
    assert database.get_collection("pos_commercial_evidence").count_documents(
        {"tenant_id": tenant}
    ) == 0


# ARTIFACT: test_pos_workspace_http_real_mongo.py
# VERSION: v1.0.0-POS-WORKSPACE-HTTP-REAL-MONGO
# AUTHORITY BOUNDARY: HTTP-to-persistence proof after injected IAM context; no IAM grant.
# TENANT POSTURE: Random synthetic tenant; current POS entitlement and location assignment.
# FAIL-CLOSED POSTURE: Divergent replay and unassigned location reject without extra sale.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no provider execution.
# END OF WILSY OS SOVEREIGN ARTIFACT
