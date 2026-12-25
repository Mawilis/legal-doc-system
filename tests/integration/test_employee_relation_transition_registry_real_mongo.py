"""Real-Mongo transaction certificate for employee-relation lifecycle revisions.

TITLE: Employee Relation Transition Real-Mongo Certificate
VERSION: v1.0.0-P0-HR-RELATION-TRANSITION-MONGO-CERT
AUTHORITY: Wilsy OS EOS integration-test authority; synthetic tenant only.
EPITOME: Verify append-only relation revisions, event hash-chain readback,
         transaction persistence, stale CAS rejection and cross-tenant isolation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_employee_relation_transition_registry_real_mongo.py
COLLABORATION / OWNERSHIP: Python EOS HR domain, service and registry certification.
CERTIFICATION / UPDATE DATE: 2026-12-25
CHANGELOG: v1.0.0-P0-HR-RELATION-TRANSITION-MONGO-CERT verifies a complete
           transition chain on a replica-set MongoDB, including majority
           transactional writes, post-commit readback, stale revision conflict
           and tenant-scoped non-disclosure.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic identifiers and isolated ephemeral database.
TENANT BOUNDARY: Unique test database per run; all queries carry tenant_id.
AUTHORITY BOUNDARY: Fake employee registry only; no IAM, production HR or admission.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, release or settlement.
"""

from __future__ import annotations

from datetime import date, datetime, timezone
import os
from typing import Any, Iterator
import uuid

import pytest
from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.write_concern import WriteConcern

from tools.eos.saas.domain.hr_operations import (
    EmployeeRelation,
    EmployeeRelationActionType,
    EmployeeRelationStatus,
)
from tools.eos.saas.hr import employee_relation_registry
from tools.eos.saas.hr import employee_relation_transition_registry
from tools.eos.saas.hr.employee_relation_service import (
    EmployeeRelationServiceConflictError,
    apply_employee_relation_transition,
    record_employee_relation,
)


MONGO_URI = os.getenv(
    "TEST_VENDOR_MONGO_URI",
    "mongodb://127.0.0.1:27027/?replicaSet=wilsyVendorCertRS",
)
EXPECTED_REPLICA_SET = "wilsyVendorCertRS"
TENANT = "tenant-relation-transition-cert"
EMPLOYEE_ID = "employee-001"


class FakeEmployee:
    employeeId = EMPLOYEE_ID
    tenantId = TENANT


class FakeEmployeeRegistry:
    def get_employee_by_id(self, employee_id: str, tenant_id: str) -> Any:
        if employee_id != EMPLOYEE_ID or tenant_id != TENANT:
            return None
        return FakeEmployee()


@pytest.fixture
def mongo_context() -> Iterator[tuple[MongoClient[Any], Any, Any, Any, Any]]:
    client: MongoClient[Any] = MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=3000,
        connectTimeoutMS=3000,
        retryWrites=True,
        tz_aware=True,
    )
    database: Any = None
    try:
        hello = client.admin.command("hello")
        assert hello.get("setName") == EXPECTED_REPLICA_SET
        assert hello.get("isWritablePrimary", hello.get("ismaster")) is True
        assert hello.get("logicalSessionTimeoutMinutes") is not None

        database_name = "wilsy_hr_relation_transition_" + uuid.uuid4().hex[:8]
        database = client[database_name]
        options = {
            "write_concern": WriteConcern(w="majority", j=True),
            "read_concern": ReadConcern("majority"),
        }
        relations = database.get_collection(
            employee_relation_registry.COLLECTION, **options
        )
        revisions = database.get_collection(
            employee_relation_transition_registry.REVISION_COLLECTION, **options
        )
        events = database.get_collection(
            employee_relation_transition_registry.EVENT_COLLECTION, **options
        )
        employee_relation_registry.ensure_indexes(relations)
        employee_relation_transition_registry.ensure_indexes(revisions, events)
        yield client, database, relations, revisions, events
    finally:
        if database is not None:
            client.drop_database(database.name)
        client.close()


def _relation() -> EmployeeRelation:
    return EmployeeRelation(
        tenant_id=TENANT,
        relation_id="relation-001",
        employee_id=EMPLOYEE_ID,
        action_type=EmployeeRelationActionType.WRITTEN_WARNING,
        status=EmployeeRelationStatus.DRAFT,
        incident_date=date(2026, 10, 1),
        policy_breach="Attendance policy",
        incident_summary="Documented attendance exception.",
        corrective_action="Written warning and review.",
    )


def _apply(
    client: MongoClient[Any],
    relations: Any,
    revisions: Any,
    events: Any,
    current: EmployeeRelation,
    revision: int,
    target: EmployeeRelationStatus,
    event_id: str,
) -> tuple[EmployeeRelation, int]:
    return apply_employee_relation_transition(
        TENANT,
        current.relation_id,
        target_status=target,
        expected_revision=revision,
        expected_fingerprint=current.fingerprint,
        event_id=event_id,
        actor_principal_id="principal-hr-001",
        reason="Recorded after review of the current case evidence.",
        occurred_at=datetime(2026, 12, 25, 10, 0, tzinfo=timezone.utc),
        employee_registry=FakeEmployeeRegistry(),
        relation_collection=relations,
        revision_collection=revisions,
        event_collection=events,
        mongo_client=client,
    )


def test_real_mongo_persists_and_reads_back_hash_linked_transition_chain(
    mongo_context: tuple[MongoClient[Any], Any, Any, Any, Any],
) -> None:
    client, _, relations, revisions, events = mongo_context
    initial = _relation()
    persisted = record_employee_relation(
        initial,
        employee_registry=FakeEmployeeRegistry(),
        relation_collection=relations,
        mongo_client=client,
    )
    assert persisted.fingerprint == initial.fingerprint

    issued, issued_revision = _apply(
        client,
        relations,
        revisions,
        events,
        persisted,
        1,
        EmployeeRelationStatus.ISSUED,
        "event-issued-001",
    )
    assert issued.status is EmployeeRelationStatus.ISSUED
    assert issued_revision == 2

    pending, pending_revision = _apply(
        client,
        relations,
        revisions,
        events,
        issued,
        issued_revision,
        EmployeeRelationStatus.EMPLOYEE_RESPONSE_PENDING,
        "event-response-requested-001",
    )
    assert pending.status is EmployeeRelationStatus.EMPLOYEE_RESPONSE_PENDING
    assert pending_revision == 3

    with client.start_session() as session:
        session.start_transaction()
        current, current_revision = employee_relation_transition_registry.get_current_relation(
            TENANT,
            initial.relation_id,
            relations,
            revisions,
            events,
            session=session,
        )
        session.commit_transaction()

    assert current_revision == 3
    assert current.fingerprint == pending.fingerprint
    assert revisions.count_documents({"tenant_id": TENANT, "relation_id": initial.relation_id}) == 2
    assert events.count_documents({"tenant_id": TENANT, "relation_id": initial.relation_id}) == 2


def test_real_mongo_rejects_stale_revision_without_mutating_chain(
    mongo_context: tuple[MongoClient[Any], Any, Any, Any, Any],
) -> None:
    client, _, relations, revisions, events = mongo_context
    initial = _relation()
    record_employee_relation(
        initial,
        employee_registry=FakeEmployeeRegistry(),
        relation_collection=relations,
        mongo_client=client,
    )
    _apply(
        client,
        relations,
        revisions,
        events,
        initial,
        1,
        EmployeeRelationStatus.ISSUED,
        "event-issued-cas-001",
    )
    with pytest.raises(EmployeeRelationServiceConflictError):
        _apply(
            client,
            relations,
            revisions,
            events,
            initial,
            1,
            EmployeeRelationStatus.ISSUED,
            "event-issued-cas-002",
        )
    assert revisions.count_documents({"tenant_id": TENANT}) == 1
    assert events.count_documents({"tenant_id": TENANT}) == 1


def test_real_mongo_cross_tenant_read_is_indistinguishable_from_absence(
    mongo_context: tuple[MongoClient[Any], Any, Any, Any, Any],
) -> None:
    client, _, relations, revisions, events = mongo_context
    initial = _relation()
    record_employee_relation(
        initial,
        employee_registry=FakeEmployeeRegistry(),
        relation_collection=relations,
        mongo_client=client,
    )
    with client.start_session() as session:
        session.start_transaction()
        with pytest.raises(
            employee_relation_transition_registry.EmployeeRelationTransitionRegistryNotFoundError
        ):
            employee_relation_transition_registry.get_current_relation(
                "tenant-other",
                initial.relation_id,
                relations,
                revisions,
                events,
                session=session,
            )
        session.abort_transaction()


# ARTIFACT: WILSY OS EMPLOYEE RELATION TRANSITION REAL-MONGO CERTIFICATE
# VERSION: v1.0.0-P0-HR-RELATION-TRANSITION-MONGO-CERT
# AUTHORITY BOUNDARY: Integration evidence only; no production authority.
# TENANT POSTURE: Isolated synthetic tenant and ephemeral database.
# FAIL-CLOSED POSTURE: Stale revisions and cross-tenant lookups are rejected.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
# END OF WILSY OS SOVEREIGN ARTIFACT
