"""TITLE: WILSY OS Source-Owned Module Assignment Real Mongo Certification
VERSION: v1.0.0-P0-ASSIGNMENT-TRANSACTION-REAL-MONGO
AUTHORITY: Disposable replica-set integration evidence only.
EPITOME: Verify actual atomic source lineage, exact revision, replay, owner
         conflict and tenant/module isolation under Mongo transactions.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_tenant_module_assignment_real_mongo.py
COLLABORATION / OWNERSHIP: Module assignment registry and exact-head CI.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.0-P0-ASSIGNMENT-TRANSACTION-REAL-MONGO proves source
           storage only, not recipient IAM or live delegation.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic actors; disposable test database.
TENANT BOUNDARY: Exact tenant, module and source-task references.
AUTHORITY BOUNDARY: Never represents live worker admission or permission.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import os
from datetime import datetime, timezone
from uuid import uuid4

import pytest
from pymongo import MongoClient

from tools.eos.workspaces.persistence.tenant_module_assignment_registry import (
    ModuleAssignmentConflict, ModuleAssignmentRegistry, ensure_indexes,
    CURRENT_COLLECTION, EVENT_COLLECTION,
)

URI = os.environ.get("TEST_VENDOR_MONGO_URI")
pytestmark = pytest.mark.skipif(not URI, reason="TEST_VENDOR_MONGO_URI not configured")
NOW = datetime(2026, 12, 3, 13, tzinfo=timezone.utc)


def test_real_mongo_lineage_atomic_reassignment_revocation_and_replay():
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    database_name = "module_assignment_cert_" + uuid4().hex
    database = client[database_name]
    current = database[CURRENT_COLLECTION]
    events = database[EVENT_COLLECTION]
    ensure_indexes(current, events)
    registry = ModuleAssignmentRegistry(current, events)
    command = {
        "tenant_id": "TENANT-A", "module": "operations",
        "work_item_id": "TASK-1", "actor_principal_id": "manager-A",
        "expected_assignee_principal_id": None,
        "recipient_principal_id": "worker-A", "expected_revision": 0,
        "idempotency_key": "assign-1", "reason": "Assign approved work",
        "observed_at": NOW,
    }
    try:
        with client.start_session() as session:
            first = session.with_transaction(
                lambda tx: registry.transition(**command, session=tx)
            )
            replay = session.with_transaction(
                lambda tx: registry.transition(**command, session=tx)
            )
            assert replay == first
            assert "_id" not in replay
            assert len(list(events.find({"tenant_id": "TENANT-A"}))) == 1
            with pytest.raises(ModuleAssignmentConflict, match="DIVERGENT_REPLAY"):
                session.with_transaction(
                    lambda tx: registry.transition(**{
                        **command, "recipient_principal_id": "worker-Z",
                    }, session=tx)
                )
            second = session.with_transaction(
                lambda tx: registry.transition(**{
                    **command, "expected_revision": 1,
                    "expected_assignee_principal_id": "worker-A",
                    "recipient_principal_id": "worker-B",
                    "idempotency_key": "reassign-2",
                }, session=tx)
            )
            assert second["revision"] == 2
            with pytest.raises(ModuleAssignmentConflict, match="STALE_REVISION"):
                session.with_transaction(
                    lambda tx: registry.transition(**{
                        **command, "expected_revision": 1,
                        "expected_assignee_principal_id": "worker-A",
                        "recipient_principal_id": None,
                        "idempotency_key": "stale-revoke",
                    }, session=tx)
                )
            revoked = session.with_transaction(
                lambda tx: registry.transition(**{
                    **command, "expected_revision": 2,
                    "expected_assignee_principal_id": "worker-B",
                    "recipient_principal_id": None,
                    "idempotency_key": "revoke-3",
                    "reason": "Revoke task ownership after relationship change",
                }, session=tx)
            )
            assert revoked["status"] == "REVOKED"
            history = session.with_transaction(
                lambda tx: registry.history(
                    tenant_id="TENANT-A", module="operations",
                    work_item_id="TASK-1", session=tx,
                )
            )
            assert [entry["revision"] for entry in history] == [1, 2, 3]
            assert all("_id" not in entry for entry in history)
            assert session.with_transaction(lambda tx: registry.current(
                tenant_id="TENANT-B", module="operations",
                work_item_id="TASK-1", session=tx,
            )) is None
            assert session.with_transaction(lambda tx: registry.current(
                tenant_id="TENANT-A", module="intelligence",
                work_item_id="TASK-1", session=tx,
            )) is None
            assert current.count_documents({}) == 1
            assert events.count_documents({}) == 3
    finally:
        client.drop_database(database_name)
        client.close()


# ARTIFACT: tests/integration/test_tenant_module_assignment_real_mongo.py
# VERSION: v1.0.0-P0-ASSIGNMENT-TRANSACTION-REAL-MONGO
# AUTHORITY BOUNDARY: Mongo lineage test; no IAM grant or live worker execution.
# TENANT POSTURE: Exact tenant/module identity and actor-scoped replay.
# FAIL-CLOSED POSTURE: Stale, divergent or cross-scope commands deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
