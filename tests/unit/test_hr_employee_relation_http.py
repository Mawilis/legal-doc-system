"""WILSY OS authenticated EmployeeRelation HTTP contract certificate.

TITLE: Employee Relation HTTP Router Unit Certificate
VERSION: v1.3.0-P0-HR-RELATION-HTTP-UNIT-CERT
AUTHORITY: Wilsy OS EOS unit-test authority; no runtime permissions granted.
EPITOME: Certify exact HTTP route surface, request schema, tenant/principal
         dependencies, canonical write permission and readback projection.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr_employee_relation_http.py
COLLABORATION / OWNERSHIP: Python EOS HR HTTP and IAM certification.
CERTIFICATION / UPDATE DATE: 2026-12-25
CHANGELOG: v1.3.0-P0-HR-RELATION-HTTP-UNIT-CERT verifies the transition-only
           route, exact operation/permission binding, strict command schema,
           tenant/principal/repository composition, denied-request fail-closed
           behavior, process-only target restrictions and hearing-date
           evidence binding; no unauthorized read, creation or sanction routes.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic identities and request values only.
TENANT BOUNDARY: Static contract tests only; runtime tenant isolation requires
                 HTTP authorization and real-Mongo integration certificates.
AUTHORITY BOUNDARY: Tests do not grant HR capacity, Founder elevation or IAM.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, release or settlement.
"""

from __future__ import annotations

import asyncio
import importlib
import inspect
from datetime import date
from types import SimpleNamespace

from fastapi import HTTPException
from fastapi.routing import APIRoute
from pydantic import ValidationError
import pytest

from tools.eos.saas.domain.hr_operations import EmployeeRelationStatus


MODULE_NAME = "tools.eos.api.hr_employee_relation_router"
EXPECTED_PATH = "/api/hr/employee-relations/{relation_id}/transitions"


def _module():
    return importlib.import_module(MODULE_NAME)


def _route_pairs(module):
    return {
        (method, route.path)
        for route in module.router.routes
        if isinstance(route, APIRoute)
        for method in (route.methods or set())
        if method not in {"HEAD", "OPTIONS"}
    }


def _command(**overrides):
    values = {
        "target_status": EmployeeRelationStatus.ISSUED,
        "expected_revision": 1,
        "expected_fingerprint": "a" * 128,
        "event_id": "event-001",
        "reason": "Recorded after review of the current case evidence.",
    }
    values.update(overrides)
    return values


def test_router_exposes_only_the_authenticated_transition_command() -> None:
    module = _module()
    assert _route_pairs(module) == {("POST", EXPECTED_PATH)}


def test_route_uses_exact_existing_employee_relation_write_authority() -> None:
    module = _module()
    assert module.OPERATION == "hr_employee_relation_write"
    assert module._PERMISSION == "hr:employee_relation:write"
    assert "RequireTenantAuthorization" in inspect.getsource(module._authorize)
    assert "get_principal_authority_repository" in inspect.getsource(module._authorize)
    assert "get_tenant_membership_repository" in inspect.getsource(module._authorize)
    assert "get_role_assignment_repository" in inspect.getsource(module._authorize)


def test_transition_command_is_strict_and_requires_compare_and_swap() -> None:
    module = _module()
    valid = module.EmployeeRelationTransitionCommand.model_validate(_command())
    assert valid.expected_revision == 1
    assert valid.target_status is EmployeeRelationStatus.ISSUED

    with pytest.raises(ValidationError):
        module.EmployeeRelationTransitionCommand.model_validate(
            _command(expected_revision=0)
        )
    with pytest.raises(ValidationError):
        module.EmployeeRelationTransitionCommand.model_validate(
            _command(unrecognized_authority=True)
        )
    with pytest.raises(ValidationError):
        module.EmployeeRelationTransitionCommand.model_validate(
            _command(expected_fingerprint="not-a-fingerprint")
        )


def test_hearing_command_carries_required_schedule_evidence() -> None:
    module = _module()
    hearing = module.EmployeeRelationTransitionCommand.model_validate(
        _command(
            target_status=EmployeeRelationStatus.HEARING_SCHEDULED,
            hearing_date="2027-01-05",
        )
    )
    assert hearing.hearing_date is not None


def test_http_route_blocks_sanction_issuance_and_case_closure() -> None:
    module = _module()
    for target in (
        EmployeeRelationStatus.ISSUED,
        EmployeeRelationStatus.CLOSED,
    ):
        with pytest.raises(HTTPException) as error:
            module._validate_http_transition_target(target, None)
        assert error.value.status_code == 403

    module._validate_http_transition_target(
        EmployeeRelationStatus.EMPLOYEE_RESPONSE_PENDING,
        None,
    )
    module._validate_http_transition_target(
        EmployeeRelationStatus.HEARING_SCHEDULED,
        date(2027, 1, 5),
    )
    with pytest.raises(HTTPException) as missing_hearing_date:
        module._validate_http_transition_target(
            EmployeeRelationStatus.HEARING_SCHEDULED,
            None,
        )
    assert missing_hearing_date.value.status_code == 422
    with pytest.raises(HTTPException) as misplaced_hearing_date:
        module._validate_http_transition_target(
            EmployeeRelationStatus.EMPLOYEE_RESPONSE_PENDING,
            date(2027, 1, 5),
        )
    assert misplaced_hearing_date.value.status_code == 422


def test_route_uses_current_identity_and_explicit_tenant_header() -> None:
    module = _module()
    route = next(
        route
        for route in module.router.routes
        if isinstance(route, APIRoute) and route.path == EXPECTED_PATH
    )
    parameters = inspect.signature(route.endpoint).parameters
    assert "identity" in parameters
    assert "tenant_id" in parameters
    assert "Depends" in inspect.getsource(route.endpoint)


def test_transition_response_never_infers_admission_or_iam() -> None:
    source = inspect.getsource(_module().transition_employee_relation_http)
    assert '"audit_readback_verified": True' in source
    assert '"employee_admitted": False' in source
    assert '"iam_granted": False' in source


def test_authorization_composes_exact_permission_principal_tenant_and_repositories(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()
    identity = SimpleNamespace(identity_id="principal-hr-001")
    request = SimpleNamespace()
    captured = {}

    class CapturingDependency:
        def __init__(self, permission, operation):
            captured["permission"] = permission
            captured["operation"] = operation

        async def __call__(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(
                tenant_id="tenant-acme",
                identity=identity,
                decision=SimpleNamespace(business_role="tenant_employee_relations_manager"),
            )

    monkeypatch.setattr(
        module,
        "permission_for_business_role_operation",
        lambda operation: "hr:employee_relation:write",
    )
    monkeypatch.setattr(module, "RequireTenantAuthorization", CapturingDependency)
    monkeypatch.setattr(module, "get_principal_authority_repository", lambda: "principal-repo")
    monkeypatch.setattr(module, "get_tenant_membership_repository", lambda: "membership-repo")
    monkeypatch.setattr(module, "get_role_assignment_repository", lambda: "role-repo")

    result = asyncio.run(
        module._authorize(request=request, identity=identity, tenant_id="tenant-acme")
    )
    assert result.tenant_id == "tenant-acme"
    assert captured["permission"] == "hr:employee_relation:write"
    assert captured["operation"] == "hr_employee_relation_write"
    assert captured["request"] is request
    assert captured["identity"] is identity
    assert captured["tenant_id"] == "tenant-acme"
    assert captured["principal_repository"] == "principal-repo"
    assert captured["membership_repository"] == "membership-repo"
    assert captured["role_assignment_repository"] == "role-repo"


def test_authorization_denial_is_http_403_and_fails_closed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module = _module()

    class Denied(Exception):
        pass

    class DenyingDependency:
        def __init__(self, permission, operation):
            assert permission == "hr:employee_relation:write"
            assert operation == "hr_employee_relation_write"

        async def __call__(self, **kwargs):
            raise Denied("denied")

    monkeypatch.setattr(module, "ForbiddenOperationException", Denied)
    monkeypatch.setattr(
        module,
        "permission_for_business_role_operation",
        lambda operation: "hr:employee_relation:write",
    )
    monkeypatch.setattr(module, "RequireTenantAuthorization", DenyingDependency)

    with pytest.raises(HTTPException) as error:
        asyncio.run(
            module._authorize(
                request=SimpleNamespace(),
                identity=SimpleNamespace(identity_id="principal-denied"),
                tenant_id="tenant-acme",
            )
        )
    assert error.value.status_code == 403


# ARTIFACT: WILSY OS EMPLOYEE RELATION HTTP ROUTER UNIT CERTIFICATE
# VERSION: v1.3.0-P0-HR-RELATION-HTTP-UNIT-CERT
# AUTHORITY BOUNDARY: Test evidence only; no production authority.
# TENANT POSTURE: Synthetic static contract checks only.
# FAIL-CLOSED POSTURE: Invalid routes, schema or IAM bindings fail certification.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
# END OF WILSY OS SOVEREIGN ARTIFACT
