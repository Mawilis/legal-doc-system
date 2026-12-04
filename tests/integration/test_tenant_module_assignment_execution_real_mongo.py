"""TITLE: WILSY OS Operations Module Assignment Execution Real Mongo Certificate
VERSION: v1.6.1-P0-CANONICAL-W3B-PERSIST-REVISION
AUTHORITY: Disposable transaction, IAM and workforce source integration evidence.
EPITOME: Assign actual work with admitted worker, verify source owner and queue,
         prohibit unadmitted worker, and deny completion after IAM revocation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_tenant_module_assignment_execution_real_mongo.py
COLLABORATION / OWNERSHIP: EOS module source, canonical workforce, product entitlement,
         assignment lineage and eventual authenticated HTTP certification.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.6.1-P0-CANONICAL-W3B-PERSIST-REVISION imports and calls the actual immutable W3B workforce registry persist_revision operation under the same caller-owned Mongo session, preserving live revocation/cross-principal assertions.
HISTORICAL CHANGELOG: v1.6.0-P0-ROLE-REVOKED-READ-AND-EXECUTION-MONGO adds real-Mongo verification that revoked worker loses personal queue visibility and completion rights while manager history remains intact.
HISTORICAL CHANGELOG: v1.5.1-P0-RECOVERED-WORKER-COMPLETION-CERT proves newly admitted replacement completes recovered work with revision-3 independent immutable Mongo event, while revoked worker remains excluded.
HISTORICAL CHANGELOG: v1.5.0-P0-REVOKED-TASK-REAL-MONGO-RECOVERY verifies revoked task reassignment to a separately admitted replacement while previous worker remains excluded and stale restoration fails.
HISTORICAL CHANGELOG: v1.4.0-P0-SUPERVISOR-AUDIT-REVIEW-REAL-MONGO reads actual completed worker task from supervisor source audit without falsely asserting external immutable custody.
HISTORICAL CHANGELOG: v1.3.0-P0-MODULE-COMPLETION-ATOMIC-ROLLBACK verifies that event persistence failure aborts the source COMPLETED update within one real Mongo transaction.
HISTORICAL CHANGELOG: v1.2.0-P0-AUDITED-REAL-MONGO-COMPLETION requires one persisted completion event and independent worker-only verified replay readback.
HISTORICAL CHANGELOG: v1.1.0-P0-COMPLETION-AND-IAM-REVOCATION-CERT proves worker task completion before revocation and rejects current role-revoked completion without mutating source work.
HISTORICAL CHANGELOG: v1.0.1-P0-TRANSACTIONAL-ASSIGNEE-REVOKE-TEST ensures post-revocation reads and completion deny execute inside explicitly owned transactions.
HISTORICAL CHANGELOG: v1.0.0-P0-MODULE-OWNER-HANDOFF-REVOCATION-MONGO binds real
           Mongo workload owner CAS with live workforce/role currentness.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic principals and disposable Mongo database.
TENANT BOUNDARY: Exact tenant, task, module, actor and worker source.
AUTHORITY BOUNDARY: Does not substitute for separately tested HTTP manager IAM.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from tools.eos.api import tenant_module_workspace_router as module_api
from tools.eos.auth.principal_authority_repository import PrincipalAuthorityRepository
from tools.eos.auth.principal_authority import PrincipalAuthority
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_membership_repository import TenantMembershipRepository
from tools.eos.auth.tenant_membership import TenantMembershipAuthority, TenantMembershipStatus
from tools.eos.auth.tenant_business_role_repository import TenantBusinessRoleRepository
from tools.eos.auth.tenant_business_role import TenantBusinessRoleAuthority, TenantBusinessRoleStatus
from tools.eos.auth.role_assignment_repository import RoleAssignmentRepository
from tools.eos.auth.role_assignment import RoleAssignmentAuthority, RoleAssignmentStatus
from tools.eos.saas.entitlement.product_catalogue import TenantProductId
from tools.eos.saas.entitlement.tenant_product_entitlement_composer import (
    derive_tenant_product_entitlement_id,
)
from tools.eos.saas.entitlement import tenant_product_entitlement_registry as entitlement
from tools.eos.saas.domain.tenant_product_entitlement import (
    TenantProductEntitlementState, create_tenant_product_entitlement,
)
from tools.eos.workspaces.persistence.tenant_module_work_registry import (
    ModuleWorkRegistryNotFound, ensure_indexes as ensure_task_indexes,
)
from tools.eos.workspaces.persistence.tenant_module_completion_audit_registry import (
    COLLECTION as COMPLETION_EVENTS,
    ModuleCompletionAuditError, ModuleCompletionAuditRegistry,
)
from tools.eos.workspaces.persistence.tenant_module_assignment_registry import (
    ModuleAssignmentConflict, CURRENT_COLLECTION, EVENT_COLLECTION,
    ensure_indexes as ensure_assignment_indexes,
)
from tools.eos.workspaces.service.tenant_module_work_recipient_admission import (
    ModuleRecipientAdmissionDenied,
)
from tools.eos.workspaces.domain.tenant_module_work_item import (
    ModuleWorkKind, ModuleWorkPriority, ModuleWorkStatus,
)
from tools.eos.workforce.domain.workforce_relationship import (
    WorkforceRelationship, WorkforceRelationshipType,
    WorkforceRelationshipStatus, WorkforceScopeKind,
)
from tools.eos.workforce.registry.workforce_relationship_registry import (
    ensure_indexes as ensure_relationship_indexes, persist_revision,
)

URI = os.getenv("TEST_VENDOR_MONGO_URI")
pytestmark = pytest.mark.skipif(not URI, reason="TEST_VENDOR_MONGO_URI is not configured")
NOW = datetime(2026, 12, 3, 12, tzinfo=timezone.utc)
TENANT = "WILSYTENANT-P0-MODULE-ASSIGNMENT"


def activate(client, database):
    product = TenantProductId.OPERATIONS
    entitlement_id = derive_tenant_product_entitlement_id(TENANT, product)
    proposed = create_tenant_product_entitlement(
        tenant_id=TENANT, entitlement_id=entitlement_id,
        product_id=product, source_evidence_reference="module-operating-license",
        source_evidence_fingerprint="a" * 128,
    )
    history = database[entitlement.HISTORY_COLLECTION]
    current = database[entitlement.CURRENT_COLLECTION]
    with client.start_session() as session:
        def write(tx):
            entitlement.create_or_replay(proposed, history, current, session=tx)
            entitlement.transition(
                tenant_id=TENANT, entitlement_id=entitlement_id,
                target_state=TenantProductEntitlementState.ACTIVE,
                expected_revision=0, evidence_reference="module-activation",
                evidence_fingerprint="b" * 128, occurred_at=NOW,
                history_collection=history, current_collection=current, session=tx,
            )
        session.with_transaction(write)


def admit_iam(database, principal_id):
    principal = database["principal_authorities"]
    member = database["tenant_memberships"]
    capacity = database["tenant_business_roles"]
    assigned = database["role_assignments"]
    PrincipalAuthorityRepository.ensure_indexes(principal)
    TenantMembershipRepository.ensure_indexes(member)
    TenantBusinessRoleRepository.ensure_indexes(capacity)
    RoleAssignmentRepository.ensure_indexes(assigned)
    PrincipalAuthorityRepository.create(
        PrincipalAuthority(principal_id, PrincipalStatus.ACTIVE, 0), principal,
    )
    TenantMembershipRepository.insert(
        TenantMembershipAuthority(principal_id, TENANT, TenantMembershipStatus.ACTIVE, 0),
        member,
    )
    TenantBusinessRoleRepository.insert(
        TenantBusinessRoleAuthority(
            principal_id, TENANT, "tenant_owner", TenantBusinessRoleStatus.ACTIVE,
            0, NOW - timedelta(days=1), None,
        ),
        capacity,
    )
    RoleAssignmentRepository.insert(
        RoleAssignmentAuthority(
            principal_id, TENANT, "TENANT_OWNER", RoleAssignmentStatus.ACTIVE, 0,
        ),
        assigned,
    )


def admit_worker(client, database, principal_id):
    records = database["workforce_relationship_history"]
    ensure_relationship_indexes(records)
    relation = WorkforceRelationship(
        relationship_id=f"module-worker-{principal_id}",
        revision=1, scope_kind=WorkforceScopeKind.TENANT,
        scope_id=TENANT, principal_id=principal_id,
        relationship_type=WorkforceRelationshipType.CONTRACTOR,
        status=WorkforceRelationshipStatus.ACTIVE,
        effective_from=NOW - timedelta(days=1), effective_until=None,
        status_effective_at=NOW - timedelta(days=1),
        reason_reference="synthetic:independent-module-worker-admission",
        supersedes_fingerprint=None,
    )
    with client.start_session() as session:
        session.with_transaction(
            lambda tx: persist_revision(
                relation, collection=records, session=tx,
            )
        )


def test_real_mongo_admission_assignment_queue_replay_and_revoked_completion():
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    name = "module_execution_" + uuid4().hex
    database = client[name]
    manager, worker = "module-manager", "module-worker"
    try:
        activate(client, database)
        admit_iam(database, manager)
        admit_iam(database, worker)
        ensure_task_indexes(database[module_api._PRODUCTS["operations"][2]])
        ensure_assignment_indexes(database[CURRENT_COLLECTION], database[EVENT_COLLECTION])
        service = module_api._service(
            database, TenantProductId.OPERATIONS,
            module_api._PRODUCTS["operations"][2],
        )
        with client.start_session() as session:
            created = session.with_transaction(lambda tx: service.create(
                tenant_id=TENANT, principal_id=manager,
                title="Verify daily client operations", description="Evidence-backed task",
                kind=ModuleWorkKind.TASK, priority=ModuleWorkPriority.HIGH,
                due_at=NOW + timedelta(hours=3), source_type=None, source_id=None,
                idempotency_key="module-create-1", now=NOW, session=tx,
            ))
            assignment = dict(
                tenant_id=TENANT, work_item_id=created.work_item_id,
                actor_principal_id=manager, expected_assignee_principal_id=None,
                recipient_principal_id=worker, expected_revision=0,
                idempotency_key="module-assign-1",
                reason="Assign independently admitted Operations worker",
                now=NOW + timedelta(minutes=1),
            )
            with pytest.raises(ModuleRecipientAdmissionDenied):
                session.with_transaction(
                    lambda tx: service.transfer_work_assignment(**assignment, session=tx)
                )
            assert database[CURRENT_COLLECTION].count_documents({}) == 0
            assert database[EVENT_COLLECTION].count_documents({}) == 0
            assert database[module_api._PRODUCTS["operations"][2]].find_one({
                "tenant_id": TENANT, "work_item_id": created.work_item_id,
            })["owner_principal_id"] == manager

        admit_worker(client, database, worker)
        with client.start_session() as session:
            assigned = session.with_transaction(
                lambda tx: service.transfer_work_assignment(**assignment, session=tx)
            )
            replay = session.with_transaction(
                lambda tx: service.transfer_work_assignment(**assignment, session=tx)
            )
            assert assigned == replay
            manager_queue = session.with_transaction(
                lambda tx: service.daily_queue_for_principal(
                    tenant_id=TENANT, principal_id=manager,
                    now=NOW + timedelta(minutes=2), session=tx,
                )
            )
            worker_queue = session.with_transaction(
                lambda tx: service.daily_queue_for_principal(
                    tenant_id=TENANT, principal_id=worker,
                    now=NOW + timedelta(minutes=2), session=tx,
                )
            )
            assert manager_queue == ()
            assert [task["work_item_id"] for task in worker_queue] == [created.work_item_id]
            assert worker_queue[0]["owner_principal_id"] == worker
            assert worker_queue[0]["created_by_principal_id"] == manager
            with pytest.raises(ModuleWorkRegistryNotFound):
                session.with_transaction(lambda tx: service.complete(
                    tenant_id=TENANT, work_item_id=created.work_item_id,
                    principal_id=manager, completion_note="Unauthorized creator completion",
                    now=NOW + timedelta(minutes=3), session=tx,
                ))
            changed = session.with_transaction(lambda tx: service.transfer_work_assignment(
                tenant_id=TENANT, work_item_id=created.work_item_id,
                actor_principal_id=manager, expected_assignee_principal_id=worker,
                recipient_principal_id=None, expected_revision=1,
                idempotency_key="module-revoke-2",
                reason="Independently revoke prior worker ownership",
                now=NOW + timedelta(minutes=4), session=tx,
            ))
            assert changed["status"] == "REVOKED"
            assert session.with_transaction(lambda tx: service.daily_queue_for_principal(
                tenant_id=TENANT, principal_id=worker,
                now=NOW + timedelta(minutes=5), session=tx,
            )) == ()
            with pytest.raises(ModuleWorkRegistryNotFound):
                session.with_transaction(lambda tx: service.complete(
                    tenant_id=TENANT, work_item_id=created.work_item_id,
                    principal_id=worker, completion_note="Revoked",
                    now=NOW + timedelta(minutes=5), session=tx,
                ))
        replacement = "module-replacement-worker"
        admit_iam(database, replacement)
        admit_worker(client, database, replacement)
        with client.start_session() as session:
            recovered = session.with_transaction(
                lambda tx: service.transfer_work_assignment(
                    tenant_id=TENANT, work_item_id=created.work_item_id,
                    actor_principal_id=manager,
                    expected_assignee_principal_id=None,
                    recipient_principal_id=replacement, expected_revision=2,
                    idempotency_key="module-restore-3",
                    reason="Recover revoked Operations task for independent worker",
                    now=NOW + timedelta(minutes=5, seconds=10),
                    session=tx,
                )
            )
            assert recovered["revision"] == 3
            assert recovered["status"] == "ACTIVE"
            assert recovered["assignee_principal_id"] == replacement
            assert session.with_transaction(lambda tx: service.daily_queue_for_principal(
                tenant_id=TENANT, principal_id=worker,
                now=NOW + timedelta(minutes=5, seconds=20), session=tx,
            )) == ()
            replacement_queue = session.with_transaction(
                lambda tx: service.daily_queue_for_principal(
                    tenant_id=TENANT, principal_id=replacement,
                    now=NOW + timedelta(minutes=5, seconds=20), session=tx,
                )
            )
            assert [entry["work_item_id"] for entry in replacement_queue] == [created.work_item_id]
            assert replacement_queue[0]["assignment_revision"] == 3
            with pytest.raises(ModuleAssignmentConflict):
                session.with_transaction(
                    lambda tx: service.transfer_work_assignment(
                        tenant_id=TENANT, work_item_id=created.work_item_id,
                        actor_principal_id=manager,
                        expected_assignee_principal_id=None,
                        recipient_principal_id=worker, expected_revision=2,
                        idempotency_key="module-stale-restore",
                        reason="Deny stale recovery after another assignee",
                        now=NOW + timedelta(minutes=5, seconds=30), session=tx,
                    )
                )
            recovered_completion = session.with_transaction(
                lambda tx: service.complete(
                    tenant_id=TENANT, work_item_id=created.work_item_id,
                    principal_id=replacement,
                    completion_note="Recovered task completed by replacement",
                    now=NOW + timedelta(minutes=5, seconds=40), session=tx,
                )
            )
            assert recovered_completion.status is ModuleWorkStatus.COMPLETED
            recovered_evidence = session.with_transaction(
                lambda tx: service.completion_evidence(
                    tenant_id=TENANT, work_item_id=created.work_item_id,
                    principal_id=replacement, session=tx,
                )
            )
            assert recovered_evidence["verified"] is True
            assert recovered_evidence["event"]["actor_principal_id"] == replacement
            assert recovered_evidence["event"]["assignment_revision"] == 3
        with client.start_session() as session:
            completed_task = session.with_transaction(lambda tx: service.create(
                tenant_id=TENANT, principal_id=manager,
                title="Complete independently assigned daily duty",
                description="Prove actual source completion by current assignee",
                kind=ModuleWorkKind.TASK, priority=ModuleWorkPriority.NORMAL,
                due_at=None, source_type=None, source_id=None,
                idempotency_key="module-positive-task",
                now=NOW + timedelta(minutes=6), session=tx,
            ))
            session.with_transaction(lambda tx: service.transfer_work_assignment(
                tenant_id=TENANT, work_item_id=completed_task.work_item_id,
                actor_principal_id=manager, expected_assignee_principal_id=None,
                recipient_principal_id=worker, expected_revision=0,
                idempotency_key="module-positive-assign",
                reason="Transfer actual duty to admitted worker",
                now=NOW + timedelta(minutes=7), session=tx,
            ))
            executed = session.with_transaction(lambda tx: service.complete(
                tenant_id=TENANT, work_item_id=completed_task.work_item_id,
                principal_id=worker, completion_note="Verified real source completion",
                now=NOW + timedelta(minutes=8), session=tx,
            ))
            assert executed.status is ModuleWorkStatus.COMPLETED
            audit_receipt = session.with_transaction(lambda tx: service.completion_evidence(
                tenant_id=TENANT, work_item_id=completed_task.work_item_id,
                principal_id=worker, session=tx,
            ))
            assert audit_receipt["verified"] is True
            assert audit_receipt["task"]["status"] == "COMPLETED"
            assert audit_receipt["event"]["operation"] == "COMPLETE"
            assert audit_receipt["event"]["actor_principal_id"] == worker
            assert audit_receipt["event"]["assignment_revision"] == 1
            assert audit_receipt["event"]["completion_note"] == "Verified real source completion"
            manager_review = session.with_transaction(
                lambda tx: service.supervisor_completion_review(
                    tenant_id=TENANT, work_item_id=completed_task.work_item_id,
                    session=tx,
                )
            )
            assert manager_review["verified"] is True
            assert manager_review["event"]["actor_principal_id"] == worker
            assert manager_review["owner_principal_id"] == worker
            assert manager_review["assignment_revision"] == 1
            assert manager_review["custody_scope"] == "TRANSACTIONAL_MONGO_AUDIT"
            assert manager_review["external_immutable_custody_verified"] is False

            with pytest.raises(ModuleWorkRegistryNotFound):
                session.with_transaction(lambda tx: service.completion_evidence(
                    tenant_id=TENANT, work_item_id=completed_task.work_item_id,
                    principal_id=manager, session=tx,
                ))
            replayed = session.with_transaction(lambda tx: service.complete(
                tenant_id=TENANT, work_item_id=completed_task.work_item_id,
                principal_id=worker, completion_note="Verified real source completion",
                now=NOW + timedelta(minutes=8, seconds=20), session=tx,
            ))
            assert replayed == executed

            role_revocation_task = session.with_transaction(lambda tx: service.create(
                tenant_id=TENANT, principal_id=manager,
                title="Protect task when worker role revoked",
                description="Must remain open after role revocation",
                kind=ModuleWorkKind.TASK, priority=ModuleWorkPriority.HIGH,
                due_at=None, source_type=None, source_id=None,
                idempotency_key="module-role-revoke-task",
                now=NOW + timedelta(minutes=9), session=tx,
            ))
            session.with_transaction(lambda tx: service.transfer_work_assignment(
                tenant_id=TENANT, work_item_id=role_revocation_task.work_item_id,
                actor_principal_id=manager, expected_assignee_principal_id=None,
                recipient_principal_id=worker, expected_revision=0,
                idempotency_key="module-role-revoke-assign",
                reason="Assign before independent IAM revocation",
                now=NOW + timedelta(minutes=10), session=tx,
            ))
            session.with_transaction(lambda tx: RoleAssignmentRepository.compare_and_swap(
                RoleAssignmentAuthority(
                    worker, TENANT, "TENANT_OWNER", RoleAssignmentStatus.REVOKED, 1,
                ),
                expected_revision=0,
                collection=database["role_assignments"], session=tx,
            ))
            with pytest.raises(ModuleRecipientAdmissionDenied):
                session.with_transaction(lambda tx: service.complete(
                    tenant_id=TENANT, work_item_id=role_revocation_task.work_item_id,
                    principal_id=worker, completion_note="Denied after IAM revocation",
                    now=NOW + timedelta(minutes=11), session=tx,
                ))
            with pytest.raises(ModuleRecipientAdmissionDenied):
                session.with_transaction(lambda tx: service.daily_queue_for_principal(
                    tenant_id=TENANT, principal_id=worker,
                    now=NOW + timedelta(minutes=11), session=tx,
                ))
            # A revoked assignee cannot see delegated personal work, but
            # authority-owned task history remains available to the manager.
            manager_inventory = session.with_transaction(
                lambda tx: service.daily_queue(
                    tenant_id=TENANT, now=NOW + timedelta(minutes=11),
                    session=tx,
                )
            )
            held = next(
                item for item in manager_inventory
                if item["work_item_id"] == role_revocation_task.work_item_id
            )
            assert held["owner_principal_id"] == worker
            assert held["assignment_revision"] == 1
            assert held["status"] == "OPEN"

            assert database[module_api._PRODUCTS["operations"][2]].find_one({
                "tenant_id": TENANT, "work_item_id": role_revocation_task.work_item_id,
            })["status"] == ModuleWorkStatus.OPEN.value

        # If immutable event custody fails, the source COMPLETED write must
        # roll back with the same Mongo session transaction; never report success.
        with client.start_session() as session:
            rollback_task = session.with_transaction(lambda tx: service.create(
                tenant_id=TENANT, principal_id=manager,
                title="Prevent unverified completion on audit outage",
                description="Source status and audit must commit together",
                kind=ModuleWorkKind.TASK, priority=ModuleWorkPriority.NORMAL,
                due_at=None, source_type=None, source_id=None,
                idempotency_key="module-audit-outage",
                now=NOW + timedelta(minutes=12), session=tx,
            ))

            class RefusingAuditEvents:
                def find_one(self, query, *, session):
                    return None

                def insert_one(self, document, *, session):
                    raise PyMongoError("synthetic audit custody outage")

            authoritative_audit = service._completion_audit
            service._completion_audit = ModuleCompletionAuditRegistry(RefusingAuditEvents())
            try:
                with pytest.raises(ModuleCompletionAuditError, match="WRITE_UNAVAILABLE"):
                    session.with_transaction(lambda tx: service.complete(
                        tenant_id=TENANT, work_item_id=rollback_task.work_item_id,
                        principal_id=manager, completion_note="Cannot persist evidence",
                        now=NOW + timedelta(minutes=13), session=tx,
                    ))
            finally:
                service._completion_audit = authoritative_audit

            persisted = database[module_api._PRODUCTS["operations"][2]].find_one({
                "tenant_id": TENANT, "work_item_id": rollback_task.work_item_id,
            })
            assert persisted["status"] == ModuleWorkStatus.OPEN.value
            assert persisted["completed_at"] is None
            assert database[COMPLETION_EVENTS].count_documents({
                "tenant_id": TENANT,
                "work_item_id": rollback_task.work_item_id,
            }) == 0

        assert database[EVENT_COLLECTION].count_documents({}) == 5
        assert database[COMPLETION_EVENTS].count_documents({
            "tenant_id": TENANT, "module": "operations",
            "work_item_id": completed_task.work_item_id,
        }) == 1
        assert database[module_api._PRODUCTS["operations"][2]].find_one({
            "tenant_id": TENANT, "work_item_id": created.work_item_id,
        })["status"] == ModuleWorkStatus.COMPLETED.value
    finally:
        client.drop_database(name)
        client.close()


# ARTIFACT: tests/integration/test_tenant_module_assignment_execution_real_mongo.py
# VERSION: v1.6.1-P0-CANONICAL-W3B-PERSIST-REVISION
# AUTHORITY BOUNDARY: Real Mongo source and recipient; HTTP manager IAM separate.
# TENANT POSTURE: Exact tenant, worker and source task.
# FAIL-CLOSED POSTURE: Absent relation and revoked assignment deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
