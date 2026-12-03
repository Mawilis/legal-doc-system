"""TITLE: WILSY OS Module Assignment Command HTTP Authority Certification
VERSION: v1.3.0-P0-PRIVATE-WORKER-PICKER-IAM-CERT
AUTHORITY: Synthetic route and current-IAM transaction certification only.
EPITOME: Assert separate assign/reassign/revoke operation gates, actor binding,
         exact source transaction and failed IAM non-execution.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_module_assignment_http.py
COLLABORATION / OWNERSHIP: Module workspace HTTP, tenant IAM composer,
         source-owned assignment service and readback.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.3.0-P0-PRIVATE-WORKER-PICKER-IAM-CERT denies worker picker access without independent current manager reassign IAM, verifies same-source transaction.
HISTORICAL CHANGELOG: v1.2.0-P0-RECOVER-REVOKED-WORKER-CERT proves manager IAM is still required for null-owner revoked-task recovery, preserving revision in command.
HISTORICAL CHANGELOG: v1.1.0-P0-SUPERVISOR-REVIEW-IAM-TRANSACTION-CERT confirms managerial completion review requires independent current permission within source transaction and does not invent WORM custody.
HISTORICAL CHANGELOG: v1.0.0-P0-MODULE-ASSIGNMENT-HTTP-DENY-TESTS ensures independent
           operation bindings and no source call following denied current IAM.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic identities and source commands.
TENANT BOUNDARY: Exact tenant and server-provided principal only.
AUTHORITY BOUNDARY: No mocked decision grants production permission.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from tools.eos.api import tenant_module_workspace_router as module


def endpoint(name):
    return next(route.endpoint for route in module.router.routes
                if route.name == name)


def context():
    return SimpleNamespace(
        tenant_id="tenant-A",
        identity=SimpleNamespace(
            identity_id="manager-A", principal_scope="GLOBAL",
            roles=["tenant_owner"],
        ),
    )


def body(**kwargs):
    values = dict(recipient_principal_id="worker-A",
                  expected_assignee_principal_id=None, expected_revision=0,
                  reason="Independently approved task assignment")
    values.update(kwargs)
    return module.ModuleWorkTransferRequest(**values)


@pytest.mark.parametrize("slug", ["operations", "intelligence"])
@pytest.mark.parametrize("action", ["assign", "reassign", "revoke"])
def test_current_manager_iam_is_rechecked_inside_transaction(monkeypatch, slug, action):
    calls = []
    marker = object()
    service = SimpleNamespace(
        transfer_work_assignment=lambda **kwargs: calls.append(kwargs) or {"revision": 1},
    )
    monkeypatch.setattr(module, "_transaction",
                        lambda product, collection, callback: callback(service, marker))
    monkeypatch.setattr(module.tenant_iam, "get_role_assignment_repository",
                        lambda: object())
    monkeypatch.setattr(module.tenant_iam, "get_principal_authority_repository",
                        lambda: object())
    monkeypatch.setattr(module.tenant_iam, "get_tenant_membership_repository",
                        lambda: object())
    authorization = []
    def verify(**kwargs):
        authorization.append(kwargs)
        return SimpleNamespace(authorized=False)
    monkeypatch.setattr(module, "authorize_tenant_operation", verify)
    payload = (
        body() if action == "assign"
        else body(expected_revision=1, expected_assignee_principal_id="worker-A",
                  recipient_principal_id="worker-B" if action == "reassign" else None)
    )
    with pytest.raises(HTTPException) as denied:
        asyncio.run(endpoint(f"{slug}_work_item_{action}")(
            "task-1", payload, "command-1", context(),
        ))
    assert denied.value.status_code == 403
    assert calls == []
    assert len(authorization) == 1
    assert authorization[0]["permission_id"] == f"{slug}:work_item:{action}"
    assert authorization[0]["operation"] == f"{slug}_work_item_{action}"
    assert authorization[0]["principal_id"] == "manager-A"
    assert authorization[0]["tenant_id"] == "tenant-A"
    assert authorization[0]["session"] is marker
    monkeypatch.setattr(module, "authorize_tenant_operation",
                        lambda **kwargs: SimpleNamespace(authorized=True))
    outcome = asyncio.run(endpoint(f"{slug}_work_item_{action}")(
        "task-1", payload, "command-1", context(),
    ))
    assert outcome == {"revision": 1}
    assert calls[0]["actor_principal_id"] == "manager-A"
    assert calls[0]["tenant_id"] == "tenant-A"
    assert calls[0]["session"] is marker
    assert calls[0]["recipient_principal_id"] == payload.recipient_principal_id


@pytest.mark.parametrize("slug", ["operations", "intelligence"])
def test_supervisor_review_rechecks_distinct_manager_authority_inside_transaction(
    monkeypatch, slug,
):
    calls = []
    marker = object()
    expected = {
        "verified": True, "schema": "WILSY-MODULE-COMPLETION-REVIEW/V1",
        "external_immutable_custody_verified": False,
    }
    service = SimpleNamespace(
        supervisor_completion_review=lambda **kwargs: calls.append(kwargs) or expected,
    )
    monkeypatch.setattr(
        module, "_transaction",
        lambda product, collection, callback: callback(service, marker),
    )
    monkeypatch.setattr(module.tenant_iam, "get_role_assignment_repository",
                        lambda: object())
    monkeypatch.setattr(module.tenant_iam, "get_principal_authority_repository",
                        lambda: object())
    monkeypatch.setattr(module.tenant_iam, "get_tenant_membership_repository",
                        lambda: object())
    decisions = []
    def reject(**kwargs):
        decisions.append(kwargs)
        return SimpleNamespace(authorized=False)
    monkeypatch.setattr(module, "authorize_tenant_operation", reject)
    with pytest.raises(HTTPException) as error:
        asyncio.run(endpoint(f"{slug}_work_item_completion_review")(
            "task-worker", context(),
        ))
    assert error.value.status_code == 403
    assert calls == []
    assert len(decisions) == 1
    assert decisions[0]["tenant_id"] == "tenant-A"
    assert decisions[0]["principal_id"] == "manager-A"
    assert decisions[0]["permission_id"] == f"{slug}:work_item:reassign"
    assert decisions[0]["operation"] == f"{slug}_work_item_reassign"
    assert decisions[0]["session"] is marker

    monkeypatch.setattr(module, "authorize_tenant_operation",
                        lambda **kwargs: SimpleNamespace(authorized=True))
    actual = asyncio.run(endpoint(f"{slug}_work_item_completion_review")(
        "task-worker", context(),
    ))
    assert actual == expected
    assert calls == [{
        "tenant_id": "tenant-A",
        "work_item_id": "task-worker",
        "session": marker,
    }]


@pytest.mark.parametrize("slug", ["operations", "intelligence"])
def test_revoked_owner_reassignment_requires_manager_and_exact_source_revision(monkeypatch, slug):
    recorded = []
    marker = object()
    source = SimpleNamespace(
        transfer_work_assignment=lambda **kwargs: recorded.append(kwargs)
        or {"revision": 3, "status": "ACTIVE", "assignee_principal_id": "worker-B"},
    )
    monkeypatch.setattr(module, "_transaction",
                        lambda product, collection, callback: callback(source, marker))
    monkeypatch.setattr(module.tenant_iam, "get_role_assignment_repository", lambda: object())
    monkeypatch.setattr(module.tenant_iam, "get_principal_authority_repository", lambda: object())
    monkeypatch.setattr(module.tenant_iam, "get_tenant_membership_repository", lambda: object())
    monkeypatch.setattr(
        module, "authorize_tenant_operation",
        lambda **kwargs: SimpleNamespace(authorized=True),
    )
    restored = asyncio.run(endpoint(f"{slug}_work_item_reassign")(
        "revoked-task", body(expected_revision=2,
                             expected_assignee_principal_id=None,
                             recipient_principal_id="worker-B"),
        "restore-command", context(),
    ))
    assert restored["revision"] == 3
    assert recorded[0]["expected_assignee_principal_id"] is None
    assert recorded[0]["expected_revision"] == 2
    assert recorded[0]["recipient_principal_id"] == "worker-B"
    assert recorded[0]["session"] is marker


@pytest.mark.parametrize("slug", ["operations", "intelligence"])
def test_recipient_picker_requires_current_manager_iam_inside_source_transaction(
    monkeypatch, slug,
):
    called = []
    marker = object()
    listing = {
        "schema": "WILSY-MODULE-ELIGIBLE-RECIPIENTS/V1",
        "tenant_id": "tenant-A", "module": slug,
        "items": [{"principal_id": "worker-one", "admission": "CURRENT"}],
        "next_cursor": None,
    }
    service = SimpleNamespace(
        eligible_assignment_recipients=lambda **kwargs: called.append(kwargs) or listing,
    )
    monkeypatch.setattr(module, "_transaction",
                        lambda product, collection, callback: callback(service, marker))
    monkeypatch.setattr(module.tenant_iam, "get_role_assignment_repository", lambda: object())
    monkeypatch.setattr(module.tenant_iam, "get_principal_authority_repository", lambda: object())
    monkeypatch.setattr(module.tenant_iam, "get_tenant_membership_repository", lambda: object())
    decisions = []
    def deny(**kwargs):
        decisions.append(kwargs)
        return SimpleNamespace(authorized=False)
    monkeypatch.setattr(module, "authorize_tenant_operation", deny)
    with pytest.raises(HTTPException) as error:
        asyncio.run(endpoint(f"{slug}_eligible_assignment_recipients")(
            None, 50, context(),
        ))
    assert error.value.status_code == 403
    assert not called
    assert decisions[0]["operation"] == f"{slug}_work_item_reassign"
    assert decisions[0]["permission_id"] == f"{slug}:work_item:reassign"
    assert decisions[0]["session"] is marker

    monkeypatch.setattr(module, "authorize_tenant_operation",
                        lambda **kwargs: SimpleNamespace(authorized=True))
    actual = asyncio.run(endpoint(f"{slug}_eligible_assignment_recipients")(
        None, 50, context(),
    ))
    assert actual == listing
    assert called[0]["tenant_id"] == "tenant-A"
    assert called[0]["session"] is marker
    assert called[0]["limit"] == 50


@pytest.mark.parametrize("action,wrong", [
    ("assign", {"expected_revision": 2}),
    ("assign", {"recipient_principal_id": None}),
    ("reassign", {"expected_revision": 0}),
    ("reassign", {"recipient_principal_id": None,
                  "expected_revision": 1, "expected_assignee_principal_id": "worker-A"}),
    ("revoke", {"expected_revision": 0}),
    ("revoke", {"expected_revision": 1,
                "expected_assignee_principal_id": "worker-A",
                "recipient_principal_id": "worker-B"}),
])
def test_invalid_transition_is_denied_before_any_database_work(monkeypatch, action, wrong):
    called = []
    monkeypatch.setattr(module, "_transaction",
                        lambda *args: called.append(args))
    with pytest.raises(HTTPException) as denied:
        asyncio.run(endpoint(f"operations_work_item_{action}")(
            "task-1", body(**wrong), "bad-command", context(),
        ))
    assert denied.value.status_code == 422
    assert called == []


# ARTIFACT: tests/unit/test_tenant_module_assignment_http.py
# VERSION: v1.3.0-P0-PRIVATE-WORKER-PICKER-IAM-CERT
# AUTHORITY BOUNDARY: Synthetic source manager gate only.
# TENANT POSTURE: Exact tenant/principal and independent module action.
# FAIL-CLOSED POSTURE: Denied IAM and invalid actions never reach source CAS.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
