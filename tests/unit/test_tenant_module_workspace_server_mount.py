# TITLE: WILSY EOS Tenant Module Workspace API and Transport Contract Tests
# VERSION: v1.0.5-NINE-MODULE-ROUTE-AUTHORITY-CERT
# AUTHORITY: Static and in-process Python EOS route/transport certification only.
# EPITOME: Verify authenticated Operations and Intelligence workspace routes, tenant-authority input rejection, canonical Python EOS mounting, fixed loopback proxy defaults, isolated browser-runner rewriting, distinct module persistence, and permission-operation separation.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_module_workspace_server_mount.py
# COLLABORATION / OWNERSHIP: Wilsy OS Core Engineering; Python EOS owns tenant module workspace API and durable work authority.
# CERTIFICATION OR UPDATE DATE: 2026-11-10
# CHANGELOG:
#   v1.0.5-NINE-MODULE-ROUTE-AUTHORITY-CERT asserts all nine independently authorized endpoints for each module (18 exact routes) including assignment and evidence, preserving strict one-mount and dependency proof.
#   HISTORICAL v1.0.4-APIR0UTE-STATIC-CERTIFICATION narrows Starlette BaseRoute values to
#   FastAPI APIRoute before reading path, methods or dependency metadata so
#   Pyright checks the existing route assertions without changing their scope.
#   v1.0.3-CANONICAL-DEV-TRANSPORT removes assertions for unused alternate
#   frontend/EOS environment overrides and verifies the single 5173/9095
#   baseline plus the browser runner's disposable EOS-target rewrite.
#   v1.0.2-VALIDATED-LOOPBACK-EOS-PROXY aligns the transport assertion with
#   Vite's validated shared EOS target and verifies its canonical defaults.
#   v1.0.1-EOS-TENANT-MODULE-WORKSPACE-PYTHON-TRANSPORT replaces the retired
#   Node BFF source assertion with verification of the canonical Python EOS
#   router mount and Vite's direct /api/tenant-modules proxy to port 9095.
#   This preserves the transport boundary and removes a stale test dependency;
#   no application runtime behavior or authorization contract is changed.
#   v1.0.0 established route, request, module and permission contract tests.
# COMPLIANCE: AGENTS.md v1.2.0-SOVEREIGN-LEGAL-OPERATIONS-CONSTITUTION.
# SECURITY / PRIVACY POSTURE: Tests use source/config inspection and in-process route metadata; no credentials or live tenant records.
# TENANT BOUNDARY: Request models reject browser-supplied tenant, product and principal authority; no tenant data is mutated.
# AUTHORITY BOUNDARY: Tests verify authenticated EOS-owned routes and frontend transport only; browser/Vite code grants no business authority.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution authority; Kennel EOS remains the exclusive financial execution authority.

"""Contract tests for canonical Python EOS tenant-module workspace transport.

The retired Node BFF is intentionally absent. The browser development proxy
forwards the canonical API path to Python EOS at loopback port 9095; the
normal frontend listens at port 5173. Browser certification uses its own
throwaway Vite config and selected loopback EOS port, not a second permanent
application runtime.
"""

import inspect
from pathlib import Path
from typing import cast

import pytest
from fastapi.routing import APIRoute
from pydantic import ValidationError

from tools.eos.api import server
from tools.eos.api.tenant_module_workspace_router import (
    ModuleWorkCompleteRequest,
    ModuleWorkCreateRequest,
    _PRODUCTS,
    router,
)
from tools.eos.api.tenant_authorization_http import RequireTenantAuthorization


def test_operations_and_intelligence_workspace_routes_are_distinct_and_mounted_once():
    """Both modules expose distinct authenticated routes mounted once by EOS."""
    routes = {
        (route.path, tuple(sorted(route.methods or ()))): route
        for route in router.routes
        if isinstance(route, APIRoute)
    }
    # All nine source endpoints per module are required. A newly added
    # endpoint must have independent tenant-IAM admission and be added here,
    # not silently dropped to preserve an obsolete six-route whitelist.
    expected = set()
    for module in ("operations", "intelligence"):
        prefix = f"/tenant-modules/{module}/workspace"
        expected.update({
            (prefix, ("GET",)),
            (f"{prefix}/work-items", ("POST",)),
            (f"{prefix}/work-items/{{work_item_id}}/complete", ("POST",)),
            (f"{prefix}/work-items/{{work_item_id}}/completion-evidence", ("GET",)),
            (f"{prefix}/work-items/{{work_item_id}}/completion-review", ("GET",)),
            (f"{prefix}/eligible-recipients", ("GET",)),
            (f"{prefix}/work-items/{{work_item_id}}/assign", ("POST",)),
            (f"{prefix}/work-items/{{work_item_id}}/reassign", ("POST",)),
            (f"{prefix}/work-items/{{work_item_id}}/revoke", ("POST",)),
        })
    assert set(routes) == expected
    for route in routes.values():
        dependencies = route.dependant.dependencies
        assert len(dependencies) == 1
        assert isinstance(dependencies[0].call, RequireTenantAuthorization)

    source = inspect.getsource(server)
    assert (
        source.count(
            'app.include_router(tenant_module_workspace_router, prefix="/api")'
        )
        == 1
    )
    assert (
        "from .tenant_module_workspace_router import "
        "router as tenant_module_workspace_router"
    ) in source


def test_browser_commands_cannot_author_tenant_product_principal_or_source_authority():
    """Browser payloads cannot supply server-owned tenant or principal context."""
    with pytest.raises(ValidationError):
        ModuleWorkCreateRequest.model_validate(
            {"title": "Prepare operations plan", "tenant_id": "FORGED-TENANT"}
        )
    with pytest.raises(ValidationError):
        ModuleWorkCreateRequest.model_validate(
            {"title": "Prepare operations plan", "product_id": "INTELLIGENCE"}
        )
    with pytest.raises(ValidationError):
        ModuleWorkCreateRequest.model_validate(
            {
                "title": "Prepare operations plan",
                "created_by_principal_id": "FORGED-PRINCIPAL",
            }
        )
    with pytest.raises(ValidationError):
        ModuleWorkCompleteRequest.model_validate(
            {
                "completion_note": "Done",
                "tenant_id": "FORGED-TENANT",
                "product_id": "OPERATIONS",
            }
        )


def test_module_workspace_transport_uses_one_canonical_dev_pair_and_isolated_runner():
    """Vite uses one local default; browser certification owns temporary isolation."""
    eos_source = inspect.getsource(server)
    vite = Path("client/vite.config.js").read_text(encoding="utf-8")
    browser_runner = Path("tests/e2e/run-browser-cert.mjs").read_text(encoding="utf-8")

    assert (
        eos_source.count(
            'app.include_router(tenant_module_workspace_router, prefix="/api")'
        )
        == 1
    )
    assert "port: 5173" in vite
    assert "process.env.WILSY_EOS_DEV_TARGET" not in vite
    assert "process.env.WILSY_VITE_PORT" not in vite
    assert "target: 'http://127.0.0.1:9095'" in vite

    proxy_start = vite.index("      '/api/tenant-modules': {")
    proxy_end = vite.index("      },", proxy_start)
    proxy_block = vite[proxy_start:proxy_end]

    assert "target: 'http://127.0.0.1:9095'" in proxy_block
    assert "changeOrigin: true" in proxy_block
    assert "rewrite:" not in proxy_block
    assert "replaceAll('http://127.0.0.1:9095', eosBaseUrl)" in browser_runner
    assert "BROWSER_CERT_BASE_URL: 'http://127.0.0.1:' + vitePort" in browser_runner


def test_module_products_have_distinct_workspace_keys_and_persistence_collections():
    """Operations and Intelligence retain separate product and persistence scopes."""
    operations = _PRODUCTS["operations"]
    intelligence = _PRODUCTS["intelligence"]
    assert operations[0].value == "OPERATIONS"
    assert intelligence[0].value == "INTELLIGENCE"
    assert operations[1] == "OPERATIONS_DASHBOARD"
    assert intelligence[1] == "INTELLIGENCE_DASHBOARD"
    assert operations[2] == "tenant_operations_work_items"
    assert intelligence[2] == "tenant_intelligence_work_items"
    assert operations[2] != intelligence[2]


def test_each_module_command_has_separate_permission_operation_pair():
    """Every module route uses its own exact permission and operation identity."""
    routes = {
        route.path: route for route in router.routes if isinstance(route, APIRoute)
    }
    cases = {}
    for module in ("operations", "intelligence"):
        prefix = f"/tenant-modules/{module}/workspace"
        for suffix, permission, operation in (
            ("", "read", "read"),
            ("/work-items", "create", "create"),
            ("/work-items/{work_item_id}/complete", "complete", "complete"),
            ("/work-items/{work_item_id}/completion-evidence", "read", "read"),
            ("/work-items/{work_item_id}/completion-review", "reassign", "reassign"),
            ("/eligible-recipients", "reassign", "reassign"),
            ("/work-items/{work_item_id}/assign", "assign", "assign"),
            ("/work-items/{work_item_id}/reassign", "reassign", "reassign"),
            ("/work-items/{work_item_id}/revoke", "revoke", "revoke"),
        ):
            cases[prefix + suffix] = (
                f"{module}:work_item:{permission}",
                f"{module}_work_item_{operation}",
            )
    assert len(cases) == len(routes) == 18
    for path, expected in cases.items():
        dependency = cast(
            RequireTenantAuthorization,
            routes[path].dependant.dependencies[0].call,
        )
        assert (dependency.permission_id, dependency.operation) == expected


# ARTIFACT: tests/unit/test_tenant_module_workspace_server_mount.py
# VERSION: v1.0.5-NINE-MODULE-ROUTE-AUTHORITY-CERT
# AUTHORITY BOUNDARY: In-process API and frontend development transport tests only.
# TENANT POSTURE: Forged tenant/principal inputs are rejected; no tenant records are mutated.
# FAIL-CLOSED POSTURE: Missing EOS route mounts, invalid request boundaries or proxy drift fail the focused suite.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
