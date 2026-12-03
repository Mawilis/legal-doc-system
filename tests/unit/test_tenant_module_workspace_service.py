"""TITLE: WILSY OS Module Work Actor-Bound Service Unit Certification
VERSION: v1.3.0-P0-VERIFIED-MODULE-WORKER-PICKER-CERT
AUTHORITY: Synthetic test fixture; never production IAM, payroll or employment.
EPITOME: Verify authenticated tenant/module creator scope and prohibit
foreign-principal completion or replay without a governed assignment.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_module_workspace_service.py
COLLABORATION / OWNERSHIP: Module work domain/registry/service, EOS API,
My Work source consumer, and disposable test Mongo when configured.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.3.0-P0-VERIFIED-MODULE-WORKER-PICKER-CERT confirms no unadmitted worker enters module recipient picker, cursor and tenant validation fail closed.
HISTORICAL CHANGELOG: v1.2.1-P0-MODULE-QUEUE-FAKE-MONGO-PARITY supplies Mongo $in/$or/$exists query semantics for unit queue and custody readback.
HISTORICAL CHANGELOG: v1.2.0-P0-IMMUTABLE-COMPLETION-CUSTODY-UNIT requires event custody and source owner CAS in completion fixture.
HISTORICAL CHANGELOG: v1.1.0-P0-PRINCIPAL-OWNERSHIP-CERT binds completion tests to exact principal and adds
cross-worker denial checks without introducing role or delegated authority.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic tenants/principals only; no real staff data.
TENANT BOUNDARY: Exact tenant and original creator must match.
AUTHORITY BOUNDARY: Source IAM plus original creator, not manager reassignment.
FINANCIAL AUTHORITY BOUNDARY: No financial execution.
"""
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from tools.eos.saas.entitlement.product_catalogue import TenantProductId
from tools.eos.saas.entitlement.tenant_product_entitlement_composer import derive_tenant_product_entitlement_id
from tools.eos.saas.domain.tenant_product_entitlement import TenantProductEntitlementState
from tools.eos.workspaces.persistence.tenant_module_work_registry import TenantModuleWorkRegistry
from tools.eos.workspaces.persistence.tenant_module_completion_audit_registry import ModuleCompletionAuditRegistry
from tools.eos.workspaces.service import tenant_module_workspace_service as service_module

NOW = datetime(2026, 11, 6, 10, tzinfo=timezone.utc)
TENANT = "WILSYTENANT-4CD2FZ4O"


class Cursor(list):
    def sort(self, *_args, **_kwargs):
        return self

    def limit(self, _value):
        return self


class Collection:
    def __init__(self):
        self.rows = []

    def find_one(self, query, session=None):
        assert session is not None
        def matches(row):
            return all(
                (key in row) is value["$exists"]
                if isinstance(value, dict) and "$exists" in value
                else row.get(key) == value
                for key, value in query.items()
            )
        return next((row for row in self.rows if matches(row)), None)

    def insert_one(self, document, session=None):
        assert session is not None
        self.rows.append(dict(document))

    def find(self, query, session=None):
        assert session is not None
        def matches(row, criteria):
            for key, value in criteria.items():
                if key == "$or":
                    if not any(matches(row, clause) for clause in value):
                        return False
                elif isinstance(value, dict) and "$in" in value:
                    if row.get(key) not in value["$in"]:
                        return False
                elif isinstance(value, dict) and "$exists" in value:
                    if (key in row) is not value["$exists"]:
                        return False
                elif row.get(key) != value:
                    return False
            return True
        return Cursor(row for row in self.rows if matches(row, query))

    def update_one(self, query, update, session=None):
        assert session is not None
        row = self.find_one(query, session=session)
        if row is None:
            return SimpleNamespace(matched_count=0)
        row.update(update["$set"])
        return SimpleNamespace(matched_count=1)


def active_entitlement(tenant_id, product_id):
    return SimpleNamespace(
        tenant_id=tenant_id,
        entitlement_id=derive_tenant_product_entitlement_id(tenant_id, product_id),
        product_id=product_id,
        lifecycle_state=TenantProductEntitlementState.ACTIVE,
        lifecycle_revision=2,
        fingerprint="c" * 128,
    )


def build_service(product_id, collection, monkeypatch, entitlements):
    monkeypatch.setattr(
        service_module,
        "get_current",
        lambda tenant, entitlement_id, *_args, **_kwargs: entitlements.get(entitlement_id),
    )
    return service_module.TenantModuleWorkspaceService(
        TenantModuleWorkRegistry(collection),
        product_id,
        object(),
        object(),
        completion_audit=ModuleCompletionAuditRegistry(Collection()),
    )


def test_operations_and_intelligence_use_separate_entitlement_and_queue_authorities(monkeypatch):
    operations = active_entitlement(TENANT, TenantProductId.OPERATIONS)
    intelligence = active_entitlement(TENANT, TenantProductId.INTELLIGENCE)
    entitlements = {
        operations.entitlement_id: operations,
        intelligence.entitlement_id: intelligence,
    }
    ops_collection, intel_collection = Collection(), Collection()
    ops = build_service(TenantProductId.OPERATIONS, ops_collection, monkeypatch, entitlements)
    intel = build_service(TenantProductId.INTELLIGENCE, intel_collection, monkeypatch, entitlements)

    created = ops.create(
        tenant_id=TENANT, principal_id="principal-owner", title="Prepare operations runbook",
        description="", kind=service_module.ModuleWorkKind.TASK,
        priority=service_module.ModuleWorkPriority.HIGH, due_at=None,
        source_type=None, source_id=None, idempotency_key="ops-1", now=NOW, session=object(),
    )
    assert created.work_item_id.startswith("tmw_")
    assert ops.daily_queue(tenant_id=TENANT, now=NOW, session=object())[0]["title"] == "Prepare operations runbook"
    assert intel.daily_queue(tenant_id=TENANT, now=NOW, session=object()) == ()

    completed = ops.complete(
        tenant_id=TENANT, work_item_id=created.work_item_id,
        principal_id="principal-owner", completion_note="Runbook prepared", now=NOW, session=object(),
    )
    assert completed.status.value == "COMPLETED"
    assert ops.daily_queue(tenant_id=TENANT, now=NOW, session=object()) == ()


def test_source_verified_worker_picker_filters_unauthorized_members_and_preserves_scope(monkeypatch):
    entitlement = active_entitlement(TENANT, TenantProductId.OPERATIONS)
    service = build_service(
        TenantProductId.OPERATIONS, Collection(), monkeypatch,
        {entitlement.entitlement_id: entitlement},
    )
    scanned = []
    class Memberships:
        def find(self, query, projection, *, session):
            assert session is not None
            assert query["tenant_id"] == TENANT
            assert query["status"] == "ACTIVE"
            assert projection == {"_id": 0, "principal_id": 1}
            return Cursor([
                {"principal_id": "unadmitted-worker"},
                {"principal_id": "verified-worker"},
            ])
    service._database = {"tenant_memberships": Memberships()}
    from tools.eos.workspaces.service.tenant_module_work_recipient_admission import (
        ModuleRecipientAdmissionDenied,
    )
    def verify(**kwargs):
        scanned.append(kwargs["recipient_principal_id"])
        assert kwargs["module"] == "operations"
        assert kwargs["tenant_id"] == TENANT
        if kwargs["recipient_principal_id"] != "verified-worker":
            raise ModuleRecipientAdmissionDenied()
    monkeypatch.setattr(service_module, "require_current_module_recipient", verify)
    listing = service.eligible_assignment_recipients(
        tenant_id=TENANT, now=NOW, session=object(),
    )
    assert listing["schema"] == "WILSY-MODULE-ELIGIBLE-RECIPIENTS/V1"
    assert listing["items"] == [
        {"principal_id": "verified-worker", "admission": "CURRENT"},
    ]
    assert listing["next_cursor"] is None
    assert scanned == ["unadmitted-worker", "verified-worker"]
    with pytest.raises(service_module.TenantModuleWorkspaceError, match="CURSOR_INVALID"):
        service.eligible_assignment_recipients(
            tenant_id=TENANT, now=NOW,
            after_principal_id=" untrusted-cursor", session=object(),
        )


def test_product_entitlement_mismatch_fails_closed(monkeypatch):
    intelligence = active_entitlement(TENANT, TenantProductId.INTELLIGENCE)
    service = build_service(
        TenantProductId.OPERATIONS, Collection(), monkeypatch,
        {intelligence.entitlement_id: intelligence},
    )
    with pytest.raises(service_module.TenantModuleWorkspaceError, match="MODULE_WORK_PRODUCT_NOT_ENTITLED"):
        service.daily_queue(tenant_id=TENANT, now=NOW, session=object())


def test_only_operations_and_intelligence_are_supported_products():
    with pytest.raises(service_module.TenantModuleWorkspaceError, match="MODULE_WORK_PRODUCT_UNSUPPORTED"):
        service_module.TenantModuleWorkspaceService(
            TenantModuleWorkRegistry(Collection()), TenantProductId.CRM, object(), object(),
        )


def test_module_service_requires_original_authenticated_creator(monkeypatch):
    ent=active_entitlement(TENANT,TenantProductId.OPERATIONS)
    service=build_service(TenantProductId.OPERATIONS,Collection(),monkeypatch,
                          {ent.entitlement_id:ent})
    item=service.create(tenant_id=TENANT,principal_id="worker-a",
                        title="Review runbook",description="",
                        kind=service_module.ModuleWorkKind.TASK,
                        priority=service_module.ModuleWorkPriority.NORMAL,
                        due_at=None,source_type=None,source_id=None,
                        idempotency_key="actor-ownership-test",now=NOW,session=object())
    from tools.eos.workspaces.persistence.tenant_module_work_registry import ModuleWorkRegistryNotFound
    with pytest.raises(ModuleWorkRegistryNotFound):
        service.complete(tenant_id=TENANT,work_item_id=item.work_item_id,
                         principal_id="worker-b",completion_note="Forged",
                         now=NOW,session=object())
    assert service.complete(tenant_id=TENANT,work_item_id=item.work_item_id,
                            principal_id="worker-a",completion_note="Completed",
                            now=NOW,session=object()).status.value=="COMPLETED"

# ARTIFACT: tests/unit/test_tenant_module_workspace_service.py
# VERSION: v1.3.0-P0-VERIFIED-MODULE-WORKER-PICKER-CERT
# AUTHORITY BOUNDARY: Test-only worker/tenant completion policy evidence.
# TENANT POSTURE: Same tenant is insufficient without original creator scope.
# FAIL-CLOSED POSTURE: Foreign worker, stale state or invalid context denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
