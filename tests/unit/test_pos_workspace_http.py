"""HTTP contract certificate for the authenticated POS workspace transport.

TITLE: POS Workspace HTTP Command Contract Tests
VERSION: v1.1.0-POS-RETAIL-SALE-TRANSPORT-CONTRACT
AUTHORITY: Test-only transport contract; canonical IAM and service own runtime authority.
EPITOME: Exercise HTTP request validation, dependency composition and service delegation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_pos_workspace_http.py
COLLABORATION / OWNERSHIP: POS API certification.
CERTIFICATION / UPDATE DATE: 2026-12-19
CHANGELOG: v1.1.0-POS-RETAIL-SALE-TRANSPORT-CONTRACT certifies that the legacy sale transport forwards only canonical product identity and quantity to the retail sale service, while browser prices, tax and currency are not authoritative.  adds TestClient coverage for synthetic sale create/read transport.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic fixtures only; no credentials or external provider.
TENANT BOUNDARY: Context is injected by the test; handlers must use authenticated context, never body identity.
AUTHORITY BOUNDARY: Test proves transport composition only; it does not certify IAM implementation.
FINANCIAL AUTHORITY BOUNDARY: No provider execution or settlement; Kennel EOS remains exclusive.
FAIL-CLOSED DECLARATION: Invalid browser authority fields and unready startup are rejected.
"""
from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient

from tools.eos.api import pos_workspace_router as pos_api
from tools.eos.saas.domain.pos_commercial import (
    POSLineItem,
    POSSale,
    POSStatus,
)


TENANT = "synthetic-pos-tenant"
PRINCIPAL = "synthetic-pos-cashier"
LOCATION = "synthetic-pos-location"
SALE_ID = "synthetic-pos-sale"


def _context() -> Any:
    """Return one synthetic result of the separately governed IAM dependency."""
    return SimpleNamespace(
        tenant_id=TENANT,
        identity=SimpleNamespace(identity_id=PRINCIPAL),
        decision=SimpleNamespace(
            business_role="tenant_pos_operator",
            authorization_role="POS_OPERATOR",
        ),
    )


class _Service:
    """Transport spy returning canonical domain values without persistence claims."""

    def __init__(self) -> None:
        self.created: dict[str, Any] | None = None
        self.sale: POSSale | None = None

    def create_sale(self, **kwargs: Any) -> POSSale:
        self.created = kwargs
        self.sale = POSSale(
            tenant_id=kwargs["tenant_id"],
            location_id=kwargs["location_id"],
            sale_id=kwargs["sale_id"],
            currency="ZAR",
            lines=tuple(POSLineItem(
                product_id=line["product_id"], sku="SYN-001",
                description="Synthetic bread", quantity=line["quantity"],
                unit_price_minor=1250, discount_minor=0, tax_minor=0, currency="ZAR",
            ) for line in kwargs["line_inputs"]),
            status=POSStatus.COMPLETED_COMMERCIAL,
            idempotency_key=kwargs["idempotency_key"],
        )
        return self.sale

    def read_sale(self, **kwargs: Any) -> dict[str, Any]:
        assert self.sale is not None
        assert kwargs["tenant_id"] == self.sale.tenant_id
        assert kwargs["location_id"] == self.sale.location_id
        assert kwargs["sale_id"] == self.sale.sale_id
        return {
            "tenant_id": self.sale.tenant_id,
            "location_id": self.sale.location_id,
            "sale": self.sale.to_dict(),
            "commercial_evidence": [],
            "financial_state": "NOT_ASSERTED_BY_POS",
        }


def _client(monkeypatch: Any, service: _Service, *, ready: bool = True) -> TestClient:
    """Compose the actual router with an injected IAM result and test service."""
    application = FastAPI()
    application.state.pos_workspace_indexes_ready = ready
    application.include_router(pos_api.router, prefix="/api")
    context = _context()
    application.dependency_overrides[pos_api._CREATE] = lambda: context
    application.dependency_overrides[pos_api._READ] = lambda: context
    monkeypatch.setattr(pos_api, "_service", lambda _collections: service)
    monkeypatch.setattr(pos_api, "_retail_sale_service", lambda _collections: service)
    monkeypatch.setattr(
        pos_api,
        "_transaction",
        lambda callback: callback({}, object()),
    )
    return TestClient(application)


def test_http_create_and_read_sale_uses_authenticated_context_and_canonical_service(
    monkeypatch: Any,
) -> None:
    service = _Service()
    client = _client(monkeypatch, service)
    response = client.post(
        f"/api/pos/locations/{LOCATION}/sales",
        headers={
            "X-Tenant-ID": TENANT,
            "Idempotency-Key": "synthetic-sale-command-001",
        },
        json={
            "sale_id": SALE_ID,
            "currency": "ZAR",
            "lines": [
                {
                    "product_id": "synthetic-product-001",
                    "sku": "SYN-001",
                    "description": "Synthetic bread",
                    "quantity": 2,
                    "unit_price_minor": 1250,
                    "discount_minor": 0,
                    "tax_minor": 0,
                    "currency": "ZAR",
                }
            ],
        },
    )

    assert response.status_code == 201
    assert service.created is not None
    assert service.created["tenant_id"] == TENANT
    assert service.created["principal_id"] == PRINCIPAL
    assert service.created["location_id"] == LOCATION
    assert service.created["idempotency_key"] == "synthetic-sale-command-001"
    assert service.created["line_inputs"] == ({"product_id": "synthetic-product-001", "quantity": 2},)
    assert "currency" not in service.created
    assert "unit_price_minor" not in service.created
    assert "tax_minor" not in service.created
    assert response.json()["tenant_id"] == TENANT
    assert response.json()["location_id"] == LOCATION
    assert response.json()["status"] == POSStatus.COMPLETED_COMMERCIAL.value

    readback = client.get(
        f"/api/pos/locations/{LOCATION}/sales/{SALE_ID}",
        headers={"X-Tenant-ID": TENANT},
    )
    assert readback.status_code == 200
    assert readback.json()["sale"]["sale_id"] == SALE_ID
    assert readback.json()["financial_state"] == "NOT_ASSERTED_BY_POS"


def test_http_rejects_browser_supplied_tenant_and_actor_authority(
    monkeypatch: Any,
) -> None:
    client = _client(monkeypatch, _Service())
    response = client.post(
        f"/api/pos/locations/{LOCATION}/sales",
        headers={
            "X-Tenant-ID": TENANT,
            "Idempotency-Key": "synthetic-sale-command-002",
        },
        json={
            "tenant_id": "attacker-selected-tenant",
            "principal_id": "attacker-selected-principal",
            "sale_id": SALE_ID,
            "currency": "ZAR",
            "lines": [],
        },
    )
    assert response.status_code == 422


def test_http_refuses_all_pos_routes_until_startup_indexes_are_ready(
    monkeypatch: Any,
) -> None:
    client = _client(monkeypatch, _Service(), ready=False)
    response = client.get(
        "/api/pos/locations",
        headers={"X-Tenant-ID": TENANT},
    )
    assert response.status_code == 503
    assert response.json()["detail"] == "POS_WORKSPACE_INDEXES_NOT_READY"


# ARTIFACT: test_pos_workspace_http.py
# VERSION: v1.1.0-POS-RETAIL-SALE-TRANSPORT-CONTRACT
# AUTHORITY BOUNDARY: Test-only transport proof; IAM and POS service remain authoritative.
# TENANT POSTURE: Synthetic exact-tenant context; no browser actor or tenant authority.
# FAIL-CLOSED POSTURE: Invalid authority fields and unready startup reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no provider invoked.
# END OF WILSY OS SOVEREIGN ARTIFACT
