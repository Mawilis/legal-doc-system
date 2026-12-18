"""TITLE: WILSY OS Unified My Work replica-set integration certification.
VERSION: v1.20.2-PYLANCE-REAL-MONGO-TYPE-SAFETY
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Proves authenticated My Work source aggregation against an isolated,
         writable MongoDB replica set without canonical tenant mutation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_unified_my_work_real_mongo.py
COLLABORATION / OWNERSHIP: unified_my_work_router and owner-bound registries.
CERTIFICATION / UPDATE DATE: 2026-12-18.
CHANGELOG: v1.20.2-PYLANCE-REAL-MONGO-TYPE-SAFETY gives synthetic identities,
    CRM reassignment commands and Founder projections explicit test-boundary types.
HISTORICAL CHANGELOG: v1.20.0-CUSTOMER-SUCCESS-OPTIONAL-MONGO-ISOLATION kept the actual Mongo Operations and Intelligence authenticated HTTP test isolated from unrelated unseeded optional Customer Success IAM; live source authorization and Mongo custody were unchanged.
HISTORICAL CHANGELOG: v1.19.0-P0-MODULE-COMPLETION-HTTP-REAL-MONGO-CERT retained previous source ownership and independent authorization contracts.
HISTORICAL CHANGELOG: v1.18.0-P0-RECIPIENT-PICKER-REAL-MONGO-CERT proves real-Mongo eligible-worker picker omits unadmitted and revoked principals, then exposes the exact admitted worker under independent delegated IAM; no browser-side invented directory.
HISTORICAL CHANGELOG: v1.17.0-P0-CRM-REASSIGNMENT-AUTHENTICATED-HTTP exercises actual authenticated CRM reassign HTTP, denied unadmitted worker, exact tenant IAM and source history readback against the same real-Mongo transaction used for direct service acceptance.
HISTORICAL CHANGELOG: v1.16.0-P0-CRM-WORKFORCE-REASSIGNMENT-REAL-MONGO certifies source-owned CRM reassignment against a real transactional Mongo replica set with recipient workforce/IAM denial, immutable actor/owner history, new-worker My Work visibility and revocation freeze.
HISTORICAL CHANGELOG: v1.15.1-P0-HISTORICAL-QUEUE-BOUND-TRUTH records the actual legacy tenant-wide queue limitation under 260 older completed records (no fabricated active truth), contrasting the source-indexed personal active queue that remains complete.
HISTORICAL CHANGELOG: v1.15.0-P0-COMPLETION-EVIDENCE-HTTP-READBACK certifies authenticated CRM completion → immutable actor/before/after audit → exact source history HTTP readback → exact replay and divergent retry denial before role revocation, while the separate original task stays OPEN after revocation.
HISTORICAL CHANGELOG: v1.14.0-P0-TERMINAL-HISTORY-QUEUE-EXCLUSION inserts 260 older source-valid completed tasks for the *same* owner, plus 260 foreign active tasks, proving terminal history and other workers cannot displace one genuine active task from the bounded source-backed My Work read.
HISTORICAL CHANGELOG: v1.13.0-P0-CRM-FOREIGN-ACTOR-COMPLETION-DENIAL certifies that a still-authorized tenant principal cannot complete a different worker's CRM work item; after role revocation the owner also loses completion, preserving immutable source truth.
HISTORICAL CHANGELOG: v1.12.0-P0-CRM-IAM-REVOKED-EXECUTION-CERT additionally revokes the canonical tenant role and proves authenticated CRM completion/My Work denied while task source truth persists.
HISTORICAL CHANGELOG: v1.11.0-P0-CRM-PERSONAL-QUEUE-BOUND-CERT verifies source-indexed owner read before the 250-record limit using 260 synthetic foreign tasks whose earlier sort order would otherwise starve personal My Work.
HISTORICAL CHANGELOG: v1.10.0-P0-CRM-PERSONAL-QUEUE-ISOLATION-MONGO seeds foreign-principal CRM work under the same tenant and proves authenticated My Work cannot disclose it while retaining the creator's own work and independently admitted module tasks.
HISTORICAL CHANGELOG: v1.9.0-P0-AUDITED-AGREEMENT-RETIREMENT-MONGO checks tenant-preparation revision, source fingerprint and immutable audit ownership under real snapshot transactions; foreign and altered records deny retirement.
HISTORICAL CHANGELOG: v1.8.0-P0-OPTIONAL-SOURCE-ISOLATED-MONGO isolates the real-Mongo operations test from unrelated optional HR23 IAM sources without changing live tenant/Legal authorization.
HISTORICAL CHANGELOG: v1.9.0-P0-AUDITED-AGREEMENT-RETIREMENT-MONGO certifies majority-transacted FEI dossier creation, source revision and independent Finance compensation review against isolated live replica-set Mongo.\nHISTORICAL CHANGELOG: v1.6.0-HR23-FOUNDER-AGREEMENT-MONGO-PARITY verifies the exact Founder FEI source work projection against isolated majority Mongo, source-revision drift, and tampered immutable evidence denial.\nHISTORICAL CHANGELOG: v1.5.0-HR18-FINANCE-OPTIONAL-SOURCE-TEST independently denies Finance reviewer admission in Operations-only synthetic HTTP fixture.
HISTORICAL CHANGELOG: v1.4.0-HR03-OPTIONAL-APPROVAL-SOURCE-CERT explicitly excludes independently IAM-gated Organization approvals from Operations-only My Work HTTP fixture without weakening live source authorization.
CHANGELOG: v1.5.0-HR18-FINANCE-OPTIONAL-SOURCE-TEST explicitly
           disables independently gated Projects IAM in the Operations-only
           synthetic HTTP fixture, preserving real Projects source admission
           for authenticated participants in the separate route certificate.
CHANGELOG: v1.5.0-HR18-FINANCE-OPTIONAL-SOURCE-TEST gives the synthetic
           source-integration subscription both legal.core and crm.core
           because the fixture creates real CRM tasks. It does not alter
           canonical customer or Founder records or weaken IAM.
CHANGELOG: v1.1.0-HR-DEPENDENCY-ISOLATION-CERT explicitly denies new HR
           dependencies in the existing Operations replica-set fixture and
           proves a real owner-transaction HR projection releases only generic
           action metadata. v1.0.0 established the proof.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Disposable synthetic database and opaque fixtures only.
TENANT BOUNDARY: Every fixture asserts an exact tenant-scoped source read.
AUTHORITY BOUNDARY: Synthetic IAM role CAS is revoked; denied CRM command does not mutate task.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
import os
import uuid
from typing import Any, Iterator, TypedDict, cast
from urllib.parse import parse_qs, urlparse

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from pymongo.read_concern import ReadConcern
from pymongo.write_concern import WriteConcern

from tools.eos.api import unified_my_work_router as my_work
from tools.eos.api import headcount_requisition_router as headcount_source
from tools.eos.api import hiring_lifecycle_router as hiring_source
from tools.eos.api.errors import register_error_handlers
from tools.eos.auth.identity import SovereignIdentity
from tools.eos.auth.principal_status import PrincipalStatus

import tools.eos.auth.authentication as authentication
import tools.eos.auth.tenant_access as tenant_access
import tools.eos.api.tenant_authorization_http as authorization_http
from tools.eos.auth.principal_authority import PrincipalAuthority
from tools.eos.auth.principal_authority_repository import PrincipalAuthorityRepository
from tools.eos.auth.tenant_membership import TenantMembershipAuthority, TenantMembershipStatus
from tools.eos.auth.tenant_membership_repository import TenantMembershipRepository
from tools.eos.auth.tenant_business_role import TenantBusinessRoleAuthority, TenantBusinessRoleStatus
from tools.eos.auth.tenant_business_role_repository import TenantBusinessRoleRepository
from tools.eos.auth.role_assignment import RoleAssignmentAuthority, RoleAssignmentStatus
from tools.eos.auth.role_assignment_repository import RoleAssignmentRepository, RoleAssignmentNotFoundError
from tools.eos.auth.tenant_authority_policy import TENANT_ROLES
from tools.eos.legal_operations.domain.legal_work_assignment import LegalWorkAssignment
from tools.eos.legal_operations.domain.legal_work_item import LegalWorkItem
from tools.eos.legal_operations.registry.legal_work_assignment_registry import LegalWorkAssignmentRegistry
from tools.eos.legal_operations.registry.legal_work_item_registry import LegalWorkItemRegistry
from tools.eos.crm.service.owner_commercial_work_recipient_admission import (
    CRMRecipientAdmissionDenied,
)
from tools.eos.workforce.domain.workforce_relationship import (
    WorkforceRelationship, WorkforceScopeKind, WorkforceRelationshipType,
    WorkforceRelationshipStatus,
)
from tools.eos.workforce.registry.workforce_relationship_registry import (
    ensure_indexes as ensure_relationship_indexes,
    persist_revision as persist_workforce_relationship,
)
from tools.eos.crm.domain.owner_commercial_work_item import (
    OwnerCommercialWorkItem, OwnerWorkKind, OwnerWorkPriority, OwnerWorkStatus,
)
import tools.eos.kernel.db as kernel_db
import tools.eos.saas.billing.plan_registry as plan_registry_module
import tools.eos.saas.billing.subscription_registry as subscription_registry_module
import tools.eos.saas.billing.subscription_active_entitlement_composition_service as subscription_composition_module
from tools.eos.saas.billing.plan_registry import PlanRegistry
from tools.eos.saas.billing.subscription_active_entitlement_composition_service import SubscriptionActiveEntitlementCompositionService
from tools.eos.saas.entitlement.tenant_product_entitlement_registry import ensure_indexes as ensure_entitlement_indexes
from tools.eos.saas.domain.tenant_product_entitlement import (
    TenantProductEntitlementState,
    create_tenant_product_entitlement,
)
from tools.eos.saas.entitlement import tenant_product_entitlement_registry as entitlement_registry
from tools.eos.saas.entitlement.product_catalogue import TenantProductId
from tools.eos.saas.entitlement.tenant_product_entitlement_composer import (
    derive_tenant_product_entitlement_id,
)
from tools.eos.workspaces.domain.tenant_module_work_item import (
    ModuleWorkKind,
    ModuleWorkPriority,
)
from tools.eos.saas.domain.headcount_requisition import HeadcountRequisition
from tools.eos.saas.domain.hiring_lifecycle import EmploymentOffer, OfferTerms

URI = os.getenv("TEST_VENDOR_MONGO_URI")
EXPECTED_REPLICA_SET = parse_qs(urlparse(URI or "").query).get("replicaSet", [None])[0]
TENANT = "WILSYTENANT-4CD2FZ4O"
PRINCIPAL = "my-work-real-mongo-principal"
NOW = datetime(2026, 11, 6, 10, tzinfo=timezone.utc)
FINGERPRINT = "b" * 128


class ReassignCommand(TypedDict):
    """Exact source-command shape for the CRM reassignment certification."""

    tenant_id: str
    work_item_id: str
    actor_principal_id: str
    recipient_principal_id: str
    expected_updated_at: datetime
    reason: str
    idempotency_key: str
    now: datetime
    database: Any


@pytest.fixture
def mongo_context() -> Iterator[tuple[MongoClient[Any], Any]]:
    if not URI:
        pytest.skip("TEST_VENDOR_MONGO_URI is not configured")
    client: MongoClient[Any] = MongoClient(
        URI,
        serverSelectionTimeoutMS=3000,
        connectTimeoutMS=3000,
        retryWrites=True,
        tz_aware=True,
    )
    database = None
    try:
        try:
            hello = client.admin.command("hello")
        except PyMongoError as error:
            pytest.skip(f"My Work Mongo unavailable before yield: {type(error).__name__}")
        if not EXPECTED_REPLICA_SET or hello.get("setName") != EXPECTED_REPLICA_SET:
            pytest.skip(f"wrong My Work replica set: {hello.get('setName')!r}")
        if hello.get("isWritablePrimary", hello.get("ismaster")) is not True:
            pytest.skip("My Work replica set has no writable primary")
        database = client[f"unified_my_work_{uuid.uuid4().hex}"]
        history = database.get_collection(
            entitlement_registry.HISTORY_COLLECTION,
            write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        )
        current = database.get_collection(
            entitlement_registry.CURRENT_COLLECTION,
            write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        )
        entitlement_registry.ensure_indexes(history, current)
        yield client, database
    finally:
        if database is not None:
            client.drop_database(database.name)
        client.close()


def _activate_operations(
    client: MongoClient[Any],
    database: Any,
    product_id: TenantProductId = TenantProductId.OPERATIONS,
    tenant_id: str = TENANT,
) -> None:
    entitlement_id = derive_tenant_product_entitlement_id(tenant_id, product_id)
    pending = create_tenant_product_entitlement(
        tenant_id=tenant_id,
        entitlement_id=entitlement_id,
        product_id=product_id,
        source_evidence_reference=f"my-work-{product_id.value.lower()}-entitlement",
        source_evidence_fingerprint=FINGERPRINT,
    )
    history = database.get_collection(entitlement_registry.HISTORY_COLLECTION)
    current = database.get_collection(entitlement_registry.CURRENT_COLLECTION)
    with client.start_session() as session:
        def activate(active: Any) -> None:
            entitlement_registry.create_or_replay(pending, history, current, session=active)
            entitlement_registry.transition(
                tenant_id=tenant_id,
                entitlement_id=entitlement_id,
                target_state=TenantProductEntitlementState.ACTIVE,
                expected_revision=0,
                evidence_reference=f"my-work-{product_id.value.lower()}-active",
                evidence_fingerprint=FINGERPRINT,
                occurred_at=NOW,
                history_collection=history,
                current_collection=current,
                session=active,
            )
        session.with_transaction(activate)


def _context() -> Any:
    return type(
        "AuthorizedSourceContext",
        (),
        {"tenant_id": TENANT, "identity": type("Identity", (), {"identity_id": PRINCIPAL})()},
    )()


def test_module_completion_http_requires_persisted_actor_audit_and_current_iam(
    mongo_context, monkeypatch: Any,
) -> None:
    """Authenticated completion and independent readback on real Mongo custody."""
    client, database = mongo_context
    tenant = TENANT + "-module-completion-audit"
    worker = PRINCIPAL + "-module-completion-worker"
    _seed_live_owner_iam(database, worker, tenant)
    _activate_operations(client, database, TenantProductId.OPERATIONS, tenant_id=tenant)

    source = my_work.module_source
    monkeypatch.setattr(source, "get_client", lambda: client)
    monkeypatch.setattr(source, "get_database", lambda: database)
    product, _workspace, collection, _prefix = source._PRODUCTS["operations"]
    service = source._service(database, product, collection)
    with client.start_session() as session:
        created = session.with_transaction(lambda tx: service.create(
            tenant_id=tenant, principal_id=worker,
            title="Perform real source-authorized operating duty",
            description="Independent immutable completion readback",
            kind=ModuleWorkKind.TASK, priority=ModuleWorkPriority.NORMAL,
            due_at=None, source_type=None, source_id=None,
            idempotency_key="module-audit-http-work",
            now=NOW, session=tx,
        ))

    identity = SovereignIdentity(
        identity_id=worker, tenant_id="untrusted-token-tenant",
        username="module-worker", email="module-worker@example.test",
        roles=["tenant_owner"], permissions=[], auth_method="TEST",
        status=PrincipalStatus.ACTIVE, session_reference=None,
    )
    app = FastAPI()
    register_error_handlers(app, debug=False)
    app.include_router(source.router, prefix="/api")
    app.dependency_overrides[my_work.get_current_identity] = lambda: identity
    app.dependency_overrides[authentication.get_principal_authority_repository] = (
        lambda: _LivePrincipalReader(database["principal_authorities"])
    )
    app.dependency_overrides[tenant_access.get_tenant_membership_repository] = (
        lambda: _LiveMembershipReader(database["tenant_memberships"])
    )
    app.dependency_overrides[authorization_http.get_role_assignment_repository] = (
        lambda: _LiveRoleReader(
            database["role_assignments"], database["tenant_business_roles"],
        )
    )
    route = (
        f"/api/tenant-modules/operations/workspace/work-items/{created.work_item_id}"
    )
    headers = {"X-Tenant-ID": tenant}
    with TestClient(app) as api:
        not_completed = api.get(route + "/completion-evidence", headers=headers)
        completed = api.post(
            route + "/complete",
            json={"completion_note": "Source evidence confirmed"}, headers=headers,
        )
        evidence = api.get(route + "/completion-evidence", headers=headers)
        replay = api.post(
            route + "/complete",
            json={"completion_note": "Source evidence confirmed"}, headers=headers,
        )
        divergent = api.post(
            route + "/complete",
            json={"completion_note": "Different evidence"}, headers=headers,
        )
        foreign = api.get(
            route + "/completion-evidence",
            headers={"X-Tenant-ID": tenant + "-foreign"},
        )
    assert not_completed.status_code == 404
    assert completed.status_code == 200, completed.text
    assert completed.json()["status"] == "COMPLETED"
    assert evidence.status_code == 200, evidence.text
    verified = evidence.json()
    assert verified["verified"] is True
    assert verified["schema"] == "WILSY-MODULE-COMPLETION-READBACK/V1"
    assert verified["task"]["completed_at"] == completed.json()["completed_at"]
    assert verified["event"]["actor_principal_id"] == worker
    assert verified["event"]["owner_principal_id"] == worker
    assert verified["event"]["assignment_revision"] == 0
    assert verified["event"]["completion_note"] == "Source evidence confirmed"
    assert replay.status_code == 200 and replay.json() == completed.json()
    assert divergent.status_code == 409
    assert foreign.status_code == 403
    from tools.eos.workspaces.persistence.tenant_module_completion_audit_registry import (
        COLLECTION as COMPLETION_EVENTS,
    )
    assert database[COMPLETION_EVENTS].count_documents({
        "tenant_id": tenant, "module": "operations",
        "work_item_id": created.work_item_id,
    }) == 1

    with client.start_session() as session:
        session.with_transaction(lambda tx: RoleAssignmentRepository.compare_and_swap(
            RoleAssignmentAuthority(
                worker, tenant, "TENANT_OWNER", RoleAssignmentStatus.REVOKED, 1,
            ),
            expected_revision=0,
            collection=database["role_assignments"], session=tx,
        ))
    with TestClient(app) as api:
        revoked = api.get(route + "/completion-evidence", headers=headers)
        revoked_complete = api.post(
            route + "/complete",
            json={"completion_note": "Source evidence confirmed"}, headers=headers,
        )
    assert revoked.status_code == 403
    assert revoked_complete.status_code == 403
    assert database[COMPLETION_EVENTS].count_documents({
        "tenant_id": tenant, "module": "operations",
        "work_item_id": created.work_item_id,
    }) == 1


def test_authenticated_my_work_http_reads_real_operations_queue_inside_owner_transaction(
    mongo_context,
    monkeypatch: Any,
) -> None:
    client, database = mongo_context
    _activate_operations(client, database, TenantProductId.OPERATIONS)
    _activate_operations(client, database, TenantProductId.INTELLIGENCE)

    module_source = my_work.module_source
    monkeypatch.setattr(module_source, "get_client", lambda: client)
    monkeypatch.setattr(module_source, "get_database", lambda: database)

    product_id, _workspace_key, collection_name, _operation_prefix = module_source._PRODUCTS["operations"]
    service = module_source._service(database, product_id, collection_name)
    with client.start_session() as session:
        created = session.with_transaction(lambda active: service.create(
            tenant_id=TENANT,
            principal_id=PRINCIPAL,
            title="Prepare verified daily operating report",
            description="Use the current source-of-truth operating figures.",
            kind=ModuleWorkKind.TASK,
            priority=ModuleWorkPriority.HIGH,
            due_at=None,
            source_type=None,
            source_id=None,
            idempotency_key="my-work-real-mongo-operations-1",
            now=NOW,
            session=active,
        ))

    intelligence_product, intelligence_workspace, intelligence_collection, _ = module_source._PRODUCTS["intelligence"]
    intelligence_service = module_source._service(database, intelligence_product, intelligence_collection)
    with client.start_session() as session:
        intelligence_created = session.with_transaction(lambda active: intelligence_service.create(
            tenant_id=TENANT,
            principal_id=PRINCIPAL,
            title="Validate independent intelligence source queue",
            description="Read from its own registry and entitlement.",
            kind=ModuleWorkKind.TASK,
            priority=ModuleWorkPriority.NORMAL,
            due_at=None,
            source_type=None,
            source_id=None,
            idempotency_key="my-work-real-mongo-intelligence-1",
            now=NOW,
            session=active,
        ))

    app = FastAPI()
    register_error_handlers(app, debug=False)
    app.include_router(my_work.router, prefix="/api")
    identity = SovereignIdentity(
        identity_id=PRINCIPAL,
        tenant_id="non-authoritative-token-tenant",
        username="my-work-operator",
        email="my-work-operator@example.test",
        roles=["tenant_owner"],
        permissions=[],
        auth_method="TEST",
        status=PrincipalStatus.ACTIVE, session_reference=None,
    )
    app.dependency_overrides[my_work.get_current_identity] = lambda: identity
    # This fixture certifies only Operations and Intelligence. Enrollment is
    # an independently admitted HR source and must be explicitly unadmitted
    # here rather than forcing unrelated candidate IAM into this test.
    app.dependency_overrides[my_work.enrollment_source.MAY_PROPOSE] = lambda: None
    app.dependency_overrides[my_work.enrollment_source.MAY_READ_PROFILE] = lambda: None
    app.dependency_overrides[my_work._LEGAL_READ] = lambda: None
    app.dependency_overrides[my_work._OPERATIONS_READ] = _context
    app.dependency_overrides[my_work._INTELLIGENCE_READ] = _context
    app.dependency_overrides[my_work._CRM_READ] = lambda: None
    # This is a real-Mongo Operations/Intelligence-only journey. An unrelated
    # Customer Success IAM gate requires its own fixtures and is deliberately
    # unadmitted; do not bypass current runtime source authorization.
    app.dependency_overrides[my_work._CUSTOMER_SUCCESS_READ] = lambda: None
    app.dependency_overrides[my_work._PROJECTS_READ] = lambda: None
    app.dependency_overrides[my_work._HEADCOUNT_READ] = lambda: None
    app.dependency_overrides[my_work._HEADCOUNT_SUBMIT] = lambda: None
    app.dependency_overrides[my_work._HEADCOUNT_DECIDE] = lambda: None
    app.dependency_overrides[my_work._OFFER_READ] = lambda: None
    app.dependency_overrides[my_work._OFFER_SUBMIT] = lambda: None
    app.dependency_overrides[my_work._OFFER_DECIDE] = lambda: None
    app.dependency_overrides[my_work._OFFER_SEND] = lambda: None
    app.dependency_overrides[my_work._OFFER_PREPARE] = lambda: None
    app.dependency_overrides[my_work._CANDIDATE_SOURCE_READ] = lambda: None
    app.dependency_overrides[my_work._LEGAL_TEMPLATE_WRITE] = lambda: None
    app.dependency_overrides[my_work._INTERVIEW_READ] = lambda: None
    app.dependency_overrides[my_work._INTERVIEW_REVIEW] = lambda: None
    app.dependency_overrides[my_work._INTERVIEW_SELECTION] = lambda: None
    app.dependency_overrides[my_work._FINANCE_REVIEW] = lambda: None
    app.dependency_overrides[my_work._ORGANIZATION_READ] = lambda: None
    app.dependency_overrides[my_work._ORGANIZATION_DECIDE] = lambda: None

    with TestClient(app) as browser:
        response = browser.get("/api/my-work", headers={"X-Tenant-ID": TENANT})

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["sources_included"] == ["OPERATIONS", "INTELLIGENCE"]
    assert payload["summary"]["active_count"] == 2
    assert {item["work_item_id"] for item in payload["items"]} == {created.work_item_id, intelligence_created.work_item_id}
    assert {item["source"] for item in payload["items"]} == {"OPERATIONS", "INTELLIGENCE"}
    assert payload["items"][0]["action_authority"] == "SOURCE_SERVICE_ONLY"
    assert payload["authority"]["permits_completion"] is False


def test_hr_my_work_projection_reads_only_sanitized_action_metadata_from_owner_transactions(
    mongo_context,
    monkeypatch: Any,
) -> None:
    """Use real owner transactions while proving no HR record fields escape."""
    client, database = mongo_context
    monkeypatch.setattr(headcount_source, "get_client", lambda: client)
    monkeypatch.setattr(headcount_source, "get_database", lambda: database)
    monkeypatch.setattr(hiring_source, "get_client", lambda: client)
    monkeypatch.setattr(hiring_source, "get_database", lambda: database)

    requisition = HeadcountRequisition(
        tenant_id=TENANT,
        requisition_id="REQ-HR-MY-WORK-1",
        department_id="INTERNAL-DEPARTMENT",
        position_title="INTERNAL-POSITION",
        employment_type="PERMANENT",
        work_location="INTERNAL-LOCATION",
        headcount=1,
        business_justification="INTERNAL-RESTRICTED-JUSTIFICATION",
        requested_by_principal_id=PRINCIPAL,
    )
    headcount_source._transaction(
        lambda registry, session: registry.create_or_replay(
            requisition,
            idempotency_key="hr-my-work-headcount-create",
            actor_principal_id=PRINCIPAL,
            occurred_at=NOW,
            session=session,
        )
    )
    draft_offer = EmploymentOffer(
        tenant_id=TENANT,
        offer_id="OFFER-HR-MY-WORK-1",
        requisition_id="REQ-HR-MY-WORK-1",
        candidate_id="INTERNAL-CANDIDATE",
        terms=OfferTerms(
            position_title="INTERNAL-POSITION",
            employment_type="PERMANENT",
            work_location="INTERNAL-LOCATION",
            currency="ZAR",
            gross_compensation_minor=123456,
            pay_frequency="MONTHLY",
            start_date=date(2026, 12, 1),
            expires_at=NOW + timedelta(days=7),
        ),
        prepared_by_principal_id="other-hr-principal",
        created_at=NOW,
    )
    submitted_offer = draft_offer.submit(
        actor_principal_id="other-hr-principal",
        submitted_at=NOW + timedelta(minutes=1),
        expected_revision=1,
    )

    def seed_offer(registry: Any, session: Any) -> None:
        registry.create_offer(
            draft_offer,
            actor_principal_id="other-hr-principal",
            occurred_at=NOW,
            session=session,
            idempotency_key="hr-my-work-offer-create",
        )
        registry.transition_offer(
            current=draft_offer,
            updated=submitted_offer,
            actor_principal_id="other-hr-principal",
            action="OFFER_SUBMITTED",
            occurred_at=NOW + timedelta(minutes=1),
            expected_revision=1,
            session=session,
            idempotency_key="hr-my-work-offer-submit",
            command_fingerprint="c" * 128,
        )

    hiring_source._transaction(seed_offer)
    payload = my_work._read_hr(
        tenant_id=TENANT,
        principal_id=PRINCIPAL,
        headcount_read=_context(),
        headcount_submit=_context(),
        headcount_decide=None,
        offer_read=_context(),
        offer_submit=None,
        offer_decide=_context(),
        offer_send=None,
    )

    assert payload == {
        "tenant_id": TENANT,
        "items": [
            {
                "work_item_id": "HEADCOUNT:REQ-HR-MY-WORK-1:SUBMIT",
                "title": "Submit headcount requisition",
                "status": "PENDING_ACTION",
                "priority": "NORMAL",
                "kind": "HR_HEADCOUNT_SUBMIT",
            },
            {
                "work_item_id": "OFFER:OFFER-HR-MY-WORK-1:DECIDE",
                "title": "Independently decide employment offer",
                "status": "PENDING_ACTION",
                "priority": "HIGH",
                "kind": "HR_OFFER_DECISION",
            },
        ],
    }


class _LivePrincipalReader:
    def __init__(self, collection: Any) -> None:
        self.collection = collection

    def resolve(self, principal_id: str, *, session: Any = None) -> Any:
        return PrincipalAuthorityRepository.get(principal_id, self.collection, session=session)


class _LiveMembershipReader:
    def __init__(self, collection: Any) -> None:
        self.collection = collection

    def resolve(self, principal_id: str, tenant_id: str, *, session: Any = None) -> Any:
        return TenantMembershipRepository.resolve(principal_id, tenant_id, self.collection, session=session)


class _LiveRoleReader:
    def __init__(self, role_collection: Any, business_collection: Any) -> None:
        self.role_collection = role_collection
        self.business_collection = business_collection

    def resolve(self, principal_id: str, tenant_id: str, role_id: str, *, session: Any = None) -> Any:
        if role_id in TENANT_ROLES:
            try:
                value = TenantBusinessRoleRepository.resolve(
                    principal_id, tenant_id, self.business_collection, session=session
                )
            except Exception as error:
                from tools.eos.auth.tenant_business_role_repository import TenantBusinessRoleNotFoundError
                if isinstance(error, TenantBusinessRoleNotFoundError):
                    raise RoleAssignmentNotFoundError("TENANT_BUSINESS_ROLE_NOT_FOUND") from error
                raise
            if value.business_role != role_id:
                raise RoleAssignmentNotFoundError("TENANT_BUSINESS_ROLE_NOT_FOUND")
            return value
        return RoleAssignmentRepository.resolve(
            principal_id, tenant_id, role_id, self.role_collection, session=session
        )


def _seed_live_owner_iam(database: Any, principal_id: str, tenant_id: str) -> None:
    principal = database["principal_authorities"]
    membership = database["tenant_memberships"]
    business = database["tenant_business_roles"]
    assignments = database["role_assignments"]
    PrincipalAuthorityRepository.ensure_indexes(principal)
    TenantMembershipRepository.ensure_indexes(membership)
    TenantBusinessRoleRepository.ensure_indexes(business)
    RoleAssignmentRepository.ensure_indexes(assignments)
    PrincipalAuthorityRepository.create(PrincipalAuthority(principal_id, PrincipalStatus.ACTIVE, 0), principal)
    TenantMembershipRepository.insert(
        TenantMembershipAuthority(principal_id, tenant_id, TenantMembershipStatus.ACTIVE, 0), membership
    )
    TenantBusinessRoleRepository.insert(
        TenantBusinessRoleAuthority(
            principal_id, tenant_id, "tenant_owner", TenantBusinessRoleStatus.ACTIVE, 0, NOW, None
        ), business
    )
    RoleAssignmentRepository.insert(
        RoleAssignmentAuthority(principal_id, tenant_id, "TENANT_OWNER", RoleAssignmentStatus.ACTIVE, 0),
        assignments,
    )





def _seed_live_legal_partner_iam(database: Any, tenant_id: str, principal_id: str) -> None:
    PrincipalAuthorityRepository.create(
        PrincipalAuthority(principal_id, PrincipalStatus.ACTIVE, 0),
        database["principal_authorities"],
    )
    TenantMembershipRepository.insert(
        TenantMembershipAuthority(principal_id, tenant_id, TenantMembershipStatus.ACTIVE, 0),
        database["tenant_memberships"],
    )
    TenantBusinessRoleRepository.insert(
        TenantBusinessRoleAuthority(
            principal_id, tenant_id, "tenant_legal_attorney",
            TenantBusinessRoleStatus.ACTIVE, 0, NOW, None,
        ),
        database["tenant_business_roles"],
    )
    RoleAssignmentRepository.insert(
        RoleAssignmentAuthority(principal_id, tenant_id, "LEGAL_ATTORNEY", RoleAssignmentStatus.ACTIVE, 0),
        database["role_assignments"],
    )


def _seed_live_legal_work(client: MongoClient[Any], database: Any, tenant_id: str, principal_id: str) -> str:
    work = LegalWorkItem(
        work_item_id="my-work-live-legal-assigned-1",
        tenant_id=tenant_id,
        case_matter_id="my-work-live-legal-matter-1",
        title="Prepare evidence-backed Legal filing",
        source_kind="LEGAL_WORKFLOW_STAGE",
        source_reference="stage:my-work-live-legal-1",
        source_evidence_fingerprint="a" * 128,
        status="OPEN",
        created_at=NOW,
        due_at=None,
        completion_evidence_reference=None,
        completion_evidence_fingerprint=None,
        completed_at=None,
        cancellation_reason_reference=None,
        cancelled_at=None,
    )
    assignment = LegalWorkAssignment(
        assignment_id="my-work-live-legal-assignment-1",
        tenant_id=tenant_id,
        case_matter_id="my-work-live-legal-matter-1",
        work_item_id="my-work-live-legal-assigned-1",
        assignee_principal_id=principal_id,
        assigned_by_principal_id="my-work-live-legal-assigner",
        assigned_at=NOW,
        assignment_reason_reference="reason:my-work-live-legal",
        authorization_evidence_reference="authz:my-work-live-legal",
        supersedes_assignment_id=None,
    )
    work_registry = LegalWorkItemRegistry(
        database[my_work.legal_source.LEGAL_WORK_ITEM_COLLECTION]
    )
    assignment_registry = LegalWorkAssignmentRegistry(
        database[my_work.legal_source.LEGAL_WORK_ASSIGNMENT_COLLECTION]
    )
    work_registry.ensure_indexes()
    assignment_registry.ensure_indexes()
    with client.start_session() as session:
        with session.start_transaction():
            work_registry.create_or_replay(work, session=session)
            assignment_registry.persist(assignment, session=session)
    return work.work_item_id


def _seed_live_commercial_issuer(database: Any, tenant_id: str, principal_id: str) -> None:
    principals = database["principal_authorities"]
    memberships = database["tenant_memberships"]
    business = database["tenant_business_roles"]
    assignments = database["role_assignments"]
    PrincipalAuthorityRepository.create(
        PrincipalAuthority(principal_id, PrincipalStatus.ACTIVE, 0), principals
    )
    TenantMembershipRepository.insert(
        TenantMembershipAuthority(principal_id, tenant_id, TenantMembershipStatus.ACTIVE, 0),
        memberships,
    )
    TenantBusinessRoleRepository.insert(
        TenantBusinessRoleAuthority(
            principal_id, tenant_id, "tenant_owner", TenantBusinessRoleStatus.ACTIVE, 0, NOW, None
        ),
        business,
    )
    RoleAssignmentRepository.insert(
        RoleAssignmentAuthority(principal_id, tenant_id, "ENTERPRISE_ADMIN", RoleAssignmentStatus.ACTIVE, 0),
        assignments,
    )


def _seed_live_legal_subscription(
    client: MongoClient[Any], database: Any, tenant_id: str, issuer_principal_id: str,
    monkeypatch: Any,
) -> None:
    subscriptions = database["subscriptions"]
    plans = database["plans"]
    monkeypatch.setattr(subscription_registry_module, "subscriptions_collection", subscriptions)
    monkeypatch.setattr(plan_registry_module, "plans_collection", plans)
    monkeypatch.setattr(kernel_db, "get_client", lambda: client)
    monkeypatch.setattr(kernel_db, "get_database", lambda: database)
    monkeypatch.setattr(subscription_composition_module, "get_client", lambda: client)
    monkeypatch.setattr(subscription_composition_module, "get_database", lambda: database)
    PlanRegistry.provision_indexes()
    subscription_registry_module._ensure_indexes()
    subscription_composition_module._authorization_registry(database).ensure_indexes()
    ensure_entitlement_indexes(
        database[entitlement_registry.HISTORY_COLLECTION],
        database[entitlement_registry.CURRENT_COLLECTION],
    )
    plan = PlanRegistry.create({
        "name": "WILSY My Work Certification Legal Enterprise",
        "price": 14400.0,
        "currency": "ZAR",
        "billingFrequency": "annual",
        "planType": "ENTERPRISE",
        "idempotencyKey": f"my-work-plan-{tenant_id}",
        "active": True,
        "features": ["legal.core", "crm.core"],
        "metadata": {"certificate": "MY-WORK-CRM-REAL-MONGO"},
        "tags": ["my-work-real-mongo"],
        "user": "MY-WORK-REAL-MONGO-CERT",
    })
    assert plan["success"] is True
    identity = SovereignIdentity(
        identity_id=issuer_principal_id,
        tenant_id=tenant_id,
        username=None,
        email=None,
        roles=[],
        permissions=[],
        auth_method="MY-WORK-REAL-MONGO-CERT",
        status=PrincipalStatus.ACTIVE, session_reference=None,
    )
    result = SubscriptionActiveEntitlementCompositionService.create(
        {
            "tenantId": tenant_id,
            "planId": plan["plan"].plan_id,
            "startDate": NOW.isoformat(),
            "idempotencyKey": f"my-work-subscription-{tenant_id}",
            "billingMode": "PLATFORM",
            "onboardingRef": f"MY-WORK-{tenant_id}",
            "metadata": {"certificate": "MY-WORK-CRM-REAL-MONGO"},
        },
        identity,
    )
    assert result.legal_entitlement_applicable is True
    assert result.entitlement_issuance_result is not None


def test_authenticated_my_work_uses_live_mongo_iam_and_rejects_foreign_scope(
    mongo_context, monkeypatch: Any
) -> None:
    client, database = mongo_context
    tenant_id = TENANT + "-live-iam"
    foreign_tenant = TENANT + "-foreign"
    principal_id = PRINCIPAL + "-live-iam"
    _seed_live_owner_iam(database, principal_id, tenant_id)
    issuer_principal_id = principal_id + "-commercial-issuer"
    _seed_live_commercial_issuer(database, tenant_id, issuer_principal_id)
    _activate_operations(client, database, TenantProductId.OPERATIONS, tenant_id=tenant_id)
    _activate_operations(client, database, TenantProductId.INTELLIGENCE, tenant_id=tenant_id)

    module_source = my_work.module_source
    monkeypatch.setattr(module_source, "get_client", lambda: client)
    monkeypatch.setattr(module_source, "get_database", lambda: database)
    monkeypatch.setattr(my_work.crm_source, "get_client", lambda: client)
    monkeypatch.setattr(my_work.crm_source, "get_database", lambda: database)
    _seed_live_legal_subscription(client, database, tenant_id, issuer_principal_id, monkeypatch)
    monkeypatch.setattr(
        my_work.crm_source.subscription_registry_module,
        "subscriptions_collection",
        database["subscriptions"],
    )

    crm_service = my_work.crm_source._service(database)
    with client.start_session() as session:
        own_crm_item = session.with_transaction(lambda active: crm_service.create(
            tenant_id=tenant_id,
            principal_id=principal_id,
            title="Live IAM CRM owner follow-up",
            description="Persisted in the CRM-owned registry.",
            kind=OwnerWorkKind.TASK,
            priority=OwnerWorkPriority.HIGH,
            due_at=None,
            source_type=None,
            source_id=None,
            idempotency_key="live-iam-crm",
            now=NOW,
            session=active,
        ))
        foreign_crm_item = session.with_transaction(lambda active: crm_service.create(
            tenant_id=tenant_id,
            principal_id=principal_id + "-other-worker",
            title="Foreign principal CRM private task",
            description="Must remain outside the authenticated My Work projection.",
            kind=OwnerWorkKind.TASK,
            priority=OwnerWorkPriority.HIGH,
            due_at=None,
            source_type=None,
            source_id=None,
            idempotency_key="live-iam-crm-other-worker",
            now=NOW,
            session=active,
        ))

    with client.start_session() as session:
        completion_work = session.with_transaction(lambda active: crm_service.create(
            tenant_id=tenant_id, principal_id=principal_id,
            title="CRM source-audited completion",
            description="Separate task for actor-bound completion certification.",
            kind=OwnerWorkKind.TASK,
            priority=OwnerWorkPriority.NORMAL,
            due_at=None, source_type=None, source_id=None,
            idempotency_key="crm-completion-audit-journey",
            now=NOW, session=active, initial_status=OwnerWorkStatus.OPEN,
        ))

    # The tenant-wide bounded CRM read can start with 260 other-worker tasks.
    # Source-indexed personal selection must happen BEFORE the 250-item bound.
    def seed_foreign_queue(tx):
        for index in range(260):
            record = OwnerCommercialWorkItem.create(
                tenant_id=tenant_id, owner_principal_id=principal_id + "-other-worker",
                title=f"Foreign CRM queue item {index}", description="Synthetic older work",
                kind=OwnerWorkKind.TASK, priority=OwnerWorkPriority.HIGH,
                due_at=None, now=NOW - timedelta(days=1),
            )
            crm_service._registry.create_or_replay(
                record, idempotency_key=f"foreign-queue-prelimit-{index}",
                session=tx,
            )
            historical = OwnerCommercialWorkItem.create(
                tenant_id=tenant_id, owner_principal_id=principal_id,
                title=f"Completed synthetic CRM task {index}",
                description="Historical evidence remains in source, not today's queue",
                kind=OwnerWorkKind.TASK, priority=OwnerWorkPriority.HIGH,
                due_at=None, now=NOW - timedelta(days=3),
            )
            historical = replace(
                historical, status=OwnerWorkStatus.COMPLETED,
                updated_at=NOW - timedelta(days=2),
                completed_at=NOW - timedelta(days=2),
                completion_note="Synthetic historical completion",
            )
            crm_service._registry.create_or_replay(
                historical, idempotency_key=f"completed-history-{index}",
                session=tx,
            )
    with client.start_session() as session:
        session.with_transaction(seed_foreign_queue)
    with client.start_session() as session:
        def read_queues(tx):
            tenant_queue = crm_service.daily_queue(tenant_id=tenant_id, now=NOW, session=tx)
            personal_queue = crm_service.daily_queue_for_owner(
                tenant_id=tenant_id, owner_principal_id=principal_id, now=NOW, session=tx,
            )
            # Legacy tenant-wide bounded read selects older completed rows
            # before its post-query active filter; this is NOT a personal queue.
            assert tenant_queue == ()
            assert len(personal_queue) == 2
            assert {row["title"] for row in personal_queue} == {
                "Live IAM CRM owner follow-up", "CRM source-audited completion",
            }
            assert all(row["owner_principal_id"] == principal_id for row in personal_queue)
        session.with_transaction(read_queues)

    for slug in ("operations", "intelligence"):
        product_id, _workspace, collection_name, _prefix = module_source._PRODUCTS[slug]
        service = module_source._service(database, product_id, collection_name)
        with client.start_session() as session:
            session.with_transaction(lambda active, service=service, slug=slug: service.create(
                tenant_id=tenant_id,
                principal_id=principal_id,
                title=f"Live IAM {slug} source task",
                description="Created in its own durable source registry.",
                kind=ModuleWorkKind.TASK,
                priority=ModuleWorkPriority.NORMAL,
                due_at=None,
                source_type=None,
                source_id=None,
                idempotency_key=f"live-iam-{slug}",
                now=NOW,
                session=active,
            ))

    app = FastAPI()
    register_error_handlers(app, debug=False)
    app.include_router(my_work.router, prefix="/api")
    app.include_router(my_work.crm_source.router, prefix="/api")
    identity = SovereignIdentity(
        identity_id=principal_id,
        tenant_id="untrusted-token-tenant",
        username="live-iam-owner",
        email="live-iam-owner@example.test",
        roles=["tenant_owner"],
        permissions=[],
        auth_method="TEST",
        status=PrincipalStatus.ACTIVE, session_reference=None,
    )
    app.dependency_overrides[my_work.get_current_identity] = lambda: identity
    app.dependency_overrides[authentication.get_principal_authority_repository] = (
        lambda: _LivePrincipalReader(database["principal_authorities"])
    )
    app.dependency_overrides[tenant_access.get_tenant_membership_repository] = (
        lambda: _LiveMembershipReader(database["tenant_memberships"])
    )
    app.dependency_overrides[authorization_http.get_role_assignment_repository] = (
        lambda: _LiveRoleReader(database["role_assignments"], database["tenant_business_roles"])
    )
    # CRM uses the same live IAM dependencies and its canonical Legal
    # subscription / entitlement conjunction in the CRM-owned transaction.
    with TestClient(app) as api:
        admitted = api.get("/api/my-work", headers={"X-Tenant-ID": tenant_id})
        foreign = api.get("/api/my-work", headers={"X-Tenant-ID": foreign_tenant})
        denied_foreign_owner_completion = api.post(
            f"/api/crm/owner-workspace/work-items/{foreign_crm_item.work_item_id}/complete",
            json={"completion_note": "Cannot complete coworker work"},
            headers={"X-Tenant-ID": tenant_id},
        )
        completed_response = api.post(
            f"/api/crm/owner-workspace/work-items/{completion_work.work_item_id}/complete",
            json={"completion_note": "Verified customer task outcome"},
            headers={"X-Tenant-ID": tenant_id},
        )
        completed_replay = api.post(
            f"/api/crm/owner-workspace/work-items/{completion_work.work_item_id}/complete",
            json={"completion_note": "Verified customer task outcome"},
            headers={"X-Tenant-ID": tenant_id},
        )
        divergent_replay = api.post(
            f"/api/crm/owner-workspace/work-items/{completion_work.work_item_id}/complete",
            json={"completion_note": "Different completion outcome"},
            headers={"X-Tenant-ID": tenant_id},
        )
        completed_history = api.get(
            f"/api/crm/owner-workspace/work-items/{completion_work.work_item_id}/history",
            headers={"X-Tenant-ID": tenant_id},
        )
        with client.start_session() as session:
            session.with_transaction(lambda tx: RoleAssignmentRepository.compare_and_swap(
                RoleAssignmentAuthority(
                    principal_id, tenant_id, "TENANT_OWNER",
                    RoleAssignmentStatus.REVOKED, 1,
                ), expected_revision=0, collection=database["role_assignments"],
                session=tx,
            ))
        revoked_work = api.get("/api/my-work", headers={"X-Tenant-ID": tenant_id})
        denied_completion = api.post(
            f"/api/crm/owner-workspace/work-items/{own_crm_item.work_item_id}/complete",
            json={"completion_note": "Must not complete after IAM revocation"},
            headers={"X-Tenant-ID": tenant_id},
        )

    assert admitted.status_code == 200, admitted.text
    payload = admitted.json()
    assert payload["tenant_id"] == tenant_id
    assert payload["sources_included"] == ["OPERATIONS", "INTELLIGENCE", "CRM"]
    assert payload["summary"]["active_count"] == 4
    assert {row["source"] for row in payload["items"]} == {"OPERATIONS", "INTELLIGENCE", "CRM"}
    assert any(row["title"] == "Live IAM CRM owner follow-up" for row in payload["items"])
    assert all(row["title"] != "Foreign principal CRM private task" for row in payload["items"])
    assert database["owner_commercial_work_items"].count_documents({"tenant_id": tenant_id}) == 523
    assert foreign.status_code == 403
    assert foreign.json()["detail"] == "MY_WORK_NO_AUTHORIZED_SOURCE"
    assert denied_foreign_owner_completion.status_code == 404
    assert completed_response.status_code == 200, completed_response.text
    assert completed_response.json()["status"] == "COMPLETED"
    assert completed_replay.status_code == 200, completed_replay.text
    assert completed_replay.json() == completed_response.json()
    assert divergent_replay.status_code == 409
    assert completed_history.status_code == 200, completed_history.text
    audit_events = completed_history.json()["events"]
    assert len(audit_events) == 1
    assert audit_events[0]["operation"] == "COMPLETE"
    assert audit_events[0]["actor_principal_id"] == principal_id
    assert audit_events[0]["before"]["status"] == "OPEN"
    assert audit_events[0]["after"]["status"] == "COMPLETED"
    assert database["owner_commercial_work_events"].count_documents({
        "tenant_id": tenant_id, "work_item_id": completion_work.work_item_id,
    }) == 1
    assert revoked_work.status_code == 403
    assert denied_completion.status_code == 403
    assert database["owner_commercial_work_items"].find_one({
        "tenant_id": tenant_id, "work_item_id": own_crm_item.work_item_id,
    })["status"] == "OPEN"


def test_crm_reassignment_requires_live_worker_currentness_and_audits_owner_handoff(
    mongo_context, monkeypatch: Any,
) -> None:
    """Actual replica-set source CAS, workforce custody, replay and IAM revocation."""
    client, database = mongo_context
    tenant_id = TENANT + "-crm-reassignment"
    manager_id = PRINCIPAL + "-crm-manager"
    worker_id = PRINCIPAL + "-crm-worker"
    issuer_id = PRINCIPAL + "-crm-issuer"
    _seed_live_owner_iam(database, manager_id, tenant_id)
    _seed_live_owner_iam(database, worker_id, tenant_id)
    _seed_live_commercial_issuer(database, tenant_id, issuer_id)
    _seed_live_legal_subscription(client, database, tenant_id, issuer_id, monkeypatch)
    monkeypatch.setattr(
        my_work.crm_source.subscription_registry_module,
        "subscriptions_collection", database["subscriptions"],
    )
    crm_service = my_work.crm_source._service(database)
    with client.start_session() as session:
        created = session.with_transaction(lambda tx: crm_service.create(
            tenant_id=tenant_id, principal_id=manager_id,
            title="Assign owned customer response",
            description="Work exists in CRM, not a browser task list",
            kind=OwnerWorkKind.TASK, priority=OwnerWorkPriority.HIGH,
            due_at=None, source_type=None, source_id=None,
            idempotency_key="crm-reassign-source-work",
            now=NOW, session=tx,
        ))
    command = ReassignCommand(
        tenant_id=tenant_id, work_item_id=created.work_item_id,
        actor_principal_id=manager_id,
        recipient_principal_id=worker_id,
        expected_updated_at=created.updated_at,
        reason="Worker admitted and scheduled for customer response",
        idempotency_key="crm-reassignment-001",
        now=NOW + timedelta(minutes=3), database=database,
    )
    monkeypatch.setattr(my_work.crm_source, "get_client", lambda: client)
    monkeypatch.setattr(my_work.crm_source, "get_database", lambda: database)
    app = FastAPI()
    register_error_handlers(app, debug=False)
    app.include_router(my_work.crm_source.router, prefix="/api")
    identity = SovereignIdentity(
        identity_id=manager_id,
        tenant_id="untrusted-token-tenant",
        username="live-crm-manager",
        email="live-crm-manager@example.test",
        roles=["tenant_owner"], permissions=[], auth_method="TEST",
        status=PrincipalStatus.ACTIVE, session_reference=None,
    )
    app.dependency_overrides[my_work.get_current_identity] = lambda: identity
    app.dependency_overrides[authentication.get_principal_authority_repository] = (
        lambda: _LivePrincipalReader(database["principal_authorities"])
    )
    app.dependency_overrides[tenant_access.get_tenant_membership_repository] = (
        lambda: _LiveMembershipReader(database["tenant_memberships"])
    )
    app.dependency_overrides[authorization_http.get_role_assignment_repository] = (
        lambda: _LiveRoleReader(database["role_assignments"], database["tenant_business_roles"])
    )
    reassign_url = (
        f"/api/crm/owner-workspace/work-items/{created.work_item_id}/reassign"
    )
    reassign_headers = {
        "X-Tenant-ID": tenant_id, "Idempotency-Key": command["idempotency_key"],
    }
    reassign_payload = {
        "recipient_principal_id": worker_id,
        "expected_updated_at": created.updated_at.isoformat(),
        "reason": command["reason"],
    }
    with TestClient(app) as api:
        pre_admission_picker = api.get(
            "/api/crm/owner-workspace/eligible-recipients",
            headers={"X-Tenant-ID": tenant_id},
        )
        unadmitted_http = api.post(
            reassign_url, json=reassign_payload, headers=reassign_headers,
        )
        foreign_scope = api.post(
            reassign_url, json=reassign_payload,
            headers={**reassign_headers, "X-Tenant-ID": TENANT + "-foreign"},
        )
    assert pre_admission_picker.status_code == 200, pre_admission_picker.text
    assert pre_admission_picker.json()["items"] == []
    assert unadmitted_http.status_code == 403, unadmitted_http.text
    assert foreign_scope.status_code == 403
    with client.start_session() as session:
        with pytest.raises(CRMRecipientAdmissionDenied):
            session.with_transaction(
                lambda tx: crm_service.reassign(**command, session=tx)
            )
    assert database["owner_commercial_work_items"].find_one({
        "tenant_id": tenant_id, "work_item_id": created.work_item_id,
    })["owner_principal_id"] == manager_id
    assert database["owner_commercial_work_events"].count_documents({
        "tenant_id": tenant_id, "work_item_id": created.work_item_id,
    }) == 0

    relationships = database["workforce_relationship_history"]
    ensure_relationship_indexes(relationships)
    relationship = WorkforceRelationship(
        relationship_id="crm-worker-contract-001",
        revision=1, scope_kind=WorkforceScopeKind.TENANT, scope_id=tenant_id,
        principal_id=worker_id,
        relationship_type=WorkforceRelationshipType.CONTRACTOR,
        status=WorkforceRelationshipStatus.ACTIVE,
        effective_from=NOW - timedelta(days=1),
        effective_until=None,
        status_effective_at=NOW - timedelta(days=1),
        reason_reference="synthetic:independent-contractor-admission",
        supersedes_fingerprint=None,
    )
    with client.start_session() as session:
        session.with_transaction(lambda tx: persist_workforce_relationship(
            relationship, collection=relationships, session=tx,
        ))
    with TestClient(app) as api:
        eligible_picker = api.get(
            "/api/crm/owner-workspace/eligible-recipients",
            headers={"X-Tenant-ID": tenant_id},
        )
    assert eligible_picker.status_code == 200, eligible_picker.text
    assert eligible_picker.json()["schema"] == "WILSY-CRM-ELIGIBLE-WORK-RECIPIENTS/V1"
    assert eligible_picker.json()["items"] == [{
        "principal_id": worker_id, "admission": "CURRENT",
    }]
    with client.start_session() as session:
        transferred = session.with_transaction(lambda tx: crm_service.reassign(
            **command, session=tx,
        ))
        same_replay = session.with_transaction(lambda tx: crm_service.reassign(
            **command, session=tx,
        ))
        manager_queue = session.with_transaction(lambda tx: crm_service.daily_queue_for_owner(
            tenant_id=tenant_id, owner_principal_id=manager_id,
            now=NOW + timedelta(minutes=4), session=tx,
        ))
        worker_queue = session.with_transaction(lambda tx: crm_service.daily_queue_for_owner(
            tenant_id=tenant_id, owner_principal_id=worker_id,
            now=NOW + timedelta(minutes=4), session=tx,
        ))
    with TestClient(app) as api:
        admitted_http_replay = api.post(
            reassign_url, json=reassign_payload, headers=reassign_headers,
        )
        owner_history = api.get(
            f"/api/crm/owner-workspace/work-items/{created.work_item_id}/history",
            headers={"X-Tenant-ID": tenant_id},
        )
    assert admitted_http_replay.status_code == 200, admitted_http_replay.text
    assert admitted_http_replay.json()["owner_principal_id"] == worker_id
    assert owner_history.status_code == 200, owner_history.text
    assert owner_history.json()["events"][0]["operation"] == "REASSIGN"
    assert owner_history.json()["events"][0]["actor_principal_id"] == manager_id
    assert transferred == same_replay
    assert transferred.owner_principal_id == worker_id
    assert manager_queue == ()
    assert [row["work_item_id"] for row in worker_queue] == [created.work_item_id]
    event = database["owner_commercial_work_events"].find_one({
        "tenant_id": tenant_id, "work_item_id": created.work_item_id,
        "operation": "REASSIGN",
    })
    assert event is not None
    assert event["actor_principal_id"] == manager_id
    assert event["recipient_principal_id"] == worker_id
    assert event["before"]["owner_principal_id"] == manager_id
    assert event["after"]["owner_principal_id"] == worker_id
    assert database["owner_commercial_work_events"].count_documents({
        "tenant_id": tenant_id, "work_item_id": created.work_item_id,
    }) == 1
    with client.start_session() as session:
        session.with_transaction(lambda tx: RoleAssignmentRepository.compare_and_swap(
            RoleAssignmentAuthority(
                worker_id, tenant_id, "TENANT_OWNER",
                RoleAssignmentStatus.REVOKED, 1,
            ), expected_revision=0,
            collection=database["role_assignments"], session=tx,
        ))
    with client.start_session() as session:
        with pytest.raises(CRMRecipientAdmissionDenied):
            session.with_transaction(lambda tx: crm_service.reassign(
                **{
                    **command, "actor_principal_id": manager_id,
                    "work_item_id": created.work_item_id,
                    "recipient_principal_id": worker_id,
                    "idempotency_key": "crm-reassign-after-revocation",
                    "expected_updated_at": transferred.updated_at,
                    "now": NOW + timedelta(minutes=5),
                }, session=tx,
            ))
    with TestClient(app) as api:
        revoked_picker = api.get(
            "/api/crm/owner-workspace/eligible-recipients",
            headers={"X-Tenant-ID": tenant_id},
        )
    assert revoked_picker.status_code == 200, revoked_picker.text
    assert revoked_picker.json()["items"] == []
    assert database["owner_commercial_work_items"].find_one({
        "tenant_id": tenant_id, "work_item_id": created.work_item_id,
    })["owner_principal_id"] == worker_id


def test_legal_partner_my_work_reads_live_assigned_legal_work_from_replica_set(
    mongo_context, monkeypatch: Any
) -> None:
    client, database = mongo_context
    tenant_id = TENANT + "-legal-partner"
    principal_id = PRINCIPAL + "-legal-partner"
    _seed_live_legal_partner_iam(database, tenant_id, principal_id)
    expected_work_item_id = _seed_live_legal_work(client, database, tenant_id, principal_id)
    monkeypatch.setattr(
        my_work.legal_source,
        "_db_handles",
        lambda: (client, database),
    )

    app = FastAPI()
    register_error_handlers(app, debug=False)
    app.include_router(my_work.router, prefix="/api")
    identity = SovereignIdentity(
        identity_id=principal_id,
        tenant_id="untrusted-token-tenant",
        username="live-legal-partner",
        email="live-legal-partner@example.test",
        roles=["tenant_legal_attorney"],
        permissions=[],
        auth_method="TEST",
        status=PrincipalStatus.ACTIVE, session_reference=None,
    )
    app.dependency_overrides[my_work.get_current_identity] = lambda: identity
    app.dependency_overrides[authentication.get_principal_authority_repository] = (
        lambda: _LivePrincipalReader(database["principal_authorities"])
    )
    app.dependency_overrides[tenant_access.get_tenant_membership_repository] = (
        lambda: _LiveMembershipReader(database["tenant_memberships"])
    )
    app.dependency_overrides[authorization_http.get_role_assignment_repository] = (
        lambda: _LiveRoleReader(database["role_assignments"], database["tenant_business_roles"])
    )

    with TestClient(app) as api:
        response = api.get("/api/my-work", headers={"X-Tenant-ID": tenant_id})

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["tenant_id"] == tenant_id
    assert payload["sources_included"] == ["LEGAL"]
    assert [row["work_item_id"] for row in payload["items"]] == [expected_work_item_id]
    assert payload["items"][0]["source"] == "LEGAL"
    assert payload["items"][0]["visibility_provenance"] == ["LEGAL_ASSIGNED"]
    assert payload["authority"]["permits_completion"] is False



def test_founder_agreement_my_work_is_source_verified_in_isolated_replica_set(
    mongo_context, monkeypatch: Any,
) -> None:
    """Real session/majority proof, with a synthetic Founder designation only."""
    from tools.eos.api import founder_employment_instruction_router as founder
    from fastapi import HTTPException
    client, database = mongo_context
    actor = PRINCIPAL + "-founder-agreement"
    link_id = "FAL-" + "A" * 32
    instruction_id = "FEI-" + "B" * 32
    execution_id = "EXEC-" + "C" * 32
    requisition_id = "REQ-" + "D" * 24
    created_at = datetime.now(timezone.utc)
    position = database["founder_agreement_test_positions"]
    requisitions = database["founder_agreement_test_headcount"]
    links = database["founder_agreement_test_links"]
    instructions = database["founder_agreement_test_instructions"]
    events = database["founder_agreement_test_events"]
    position.insert_one({
        "tenant_id": TENANT, "record_id": "POS-SENIOR-ARCHITECT",
        "kind": "POSITION", "name": "Senior Architect", "status": "APPROVED",
        "revision": 3, "capacity": 1, "department_id": "DEP-OPERATIONS",
        "effective_from": "2026-01-01",
    })
    requisitions.insert_one({
        "tenant_id": TENANT, "requisition_id": requisition_id,
        "status": "APPROVED", "revision": 4,
        "position_title": "Senior Architect", "headcount": 1,
        "department_id": "DEP-OPERATIONS",
    })
    links.insert_one({
        "tenant_id": TENANT, "principal_id": actor, "link_id": link_id,
        "position_id": "POS-SENIOR-ARCHITECT", "requisition_id": requisition_id,
        "position_revision": 3, "requisition_revision": 4,
    })
    instructions.insert_one({
        "tenant_id": TENANT, "principal_id": actor, "link_id": link_id,
        "instruction_id": instruction_id, "execution_id": execution_id,
        "position_id": "POS-SENIOR-ARCHITECT", "requisition_id": requisition_id,
        "position_revision": 3, "requisition_revision": 4,
        "created_at": created_at, "revision": 1,
        "command_fingerprint": "a" * 128,
        "intended_start_date": "2026-12-10",
        "status": "PREPARED_AGREEMENT_REQUIRED",
    })
    events.insert_one({
        "tenant_id": TENANT, "instruction_id": instruction_id,
        "execution_id": execution_id, "link_id": link_id,
        "revision": 1, "actor_principal_id": actor,
        "command_fingerprint": "a" * 128,
        "event_type": "FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED",
        "occurred_at": created_at,
    })
    monkeypatch.setattr(founder, "_sources", lambda: (
        client, position, requisitions, links, instructions, events,
    ))
    monkeypatch.setattr(founder, "_require_canonical_founder_designation",
                        lambda **kwargs: None)
    source = cast(dict[str, Any], founder._project_my_work(
        tenant_id=TENANT, principal_id=actor,
    ))
    assert source["tenant_id"] == TENANT
    assert len(source["items"]) == 1
    assert source["items"][0]["work_item_id"] == (
        "FOUNDER_AGREEMENT:" + instruction_id + ":EXECUTE"
    )
    assert source["items"][0]["revision"] == 1
    assert source["items"][0]["audience_evidence"]["source_verified"] is True
    position.update_one({"record_id": "POS-SENIOR-ARCHITECT"}, {"$set": {"revision": 4}})
    changed = cast(dict[str, Any], founder._project_my_work(
        tenant_id=TENANT, principal_id=actor,
    ))
    assert changed["items"][0]["title"] == "Review Senior Architect staffing before agreement"
    events.delete_one({"tenant_id": TENANT, "instruction_id": instruction_id})
    with pytest.raises(HTTPException) as exc:
        founder._project_my_work(tenant_id=TENANT, principal_id=actor)
    assert exc.value.status_code == 409
    assert exc.value.detail == "FOUNDER_EMPLOYMENT_INSTRUCTION_AUDIT_UNVERIFIED"



def test_founder_employment_agreement_finance_review_real_replica_set(
    mongo_context, monkeypatch: Any,
) -> None:
    """Real transactional dossier and Finance source; only synthetic IAM mocks."""
    from tools.eos.api import founder_employment_agreement_router as agreements
    from tools.eos.api import founder_employment_instruction_router as founder
    from tools.eos.api import offer_finance_router as finance
    from types import SimpleNamespace
    from datetime import timedelta
    client, database = mongo_context
    actor = PRINCIPAL + "-hr23-owner"
    controller = PRINCIPAL + "-hr23-controller"
    fei = "FEI-" + "A" * 32
    link = "FAL-" + "B" * 32
    execution = "EXEC-" + "C" * 32
    requisition = "REQ-" + "D" * 24
    allocation_id = "FBUD-HR23-TEST"
    policy_ref = "E" * 128
    now = datetime.now(timezone.utc)
    instruction_rows = database["hr23_real_instructions"]
    instruction_events = database["hr23_real_instruction_events"]
    instruction_rows.insert_one({
        "tenant_id": TENANT, "principal_id": actor,
        "instruction_id": fei, "link_id": link, "execution_id": execution,
        "requisition_id": requisition, "revision": 1,
        "command_fingerprint": "f" * 128, "created_at": now,
        "status": "PREPARED_AGREEMENT_REQUIRED",
    })
    instruction_events.insert_one({
        "tenant_id": TENANT, "instruction_id": fei,
        "link_id": link, "execution_id": execution,
        "revision": 1, "actor_principal_id": actor,
        "command_fingerprint": "f" * 128,
        "event_type": "FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED",
    })
    database[finance.ALLOCATIONS].insert_one({
        "tenant_id": TENANT, "allocation_id": allocation_id,
        "requisition_id": requisition, "status": "APPROVED",
        "currency": "ZAR", "policy_version": policy_ref,
        "revision": 2, "decision_by_principal_id": controller,
        "valid_until": now + timedelta(days=40),
        "available_minor": 100000000, "available_fte": 1,
        "compensation_policy": {
            "base_annual_min_minor": 4000000, "base_annual_max_minor": 20000000,
            "annual_allowances_minor": 0, "annual_benefits_minor": 0,
            "one_time_hiring_minor": 0, "employer_contributions_bps": 0,
        },
    })
    monkeypatch.setattr(agreements, "get_database", lambda: database)
    monkeypatch.setattr(agreements, "get_client", lambda: client)
    monkeypatch.setattr(agreements, "_require_canonical_founder_designation",
                        lambda **kwargs: None)
    monkeypatch.setattr(founder, "_sources", lambda: (
        client, None, None, None, instruction_rows, instruction_events,
    ))
    monkeypatch.setattr(founder, "_current_link", lambda **kwargs: {"link_id": link})
    app = FastAPI()
    app.include_router(agreements.router)
    owner = SimpleNamespace(tenant_id=TENANT,
        identity=SimpleNamespace(identity_id=actor),
        decision=SimpleNamespace(business_role="tenant_owner"))
    reviewer = SimpleNamespace(tenant_id=TENANT,
        identity=SimpleNamespace(identity_id=controller),
        decision=SimpleNamespace(business_role="tenant_offer_finance_controller"))
    for dep in (agreements.link_source._ORG_READ, agreements.link_source._HC_READ,
                agreements.link_source._ORG_DECIDE, agreements.link_source._HC_DECIDE):
        app.dependency_overrides[dep] = lambda: owner
    app.dependency_overrides[finance._FINANCE_REVIEW] = lambda: reviewer
    body = {
        "instruction_id": fei, "expected_instruction_revision": 1,
        "founder_acknowledged": True,
        "reason": "Prepare a verified Senior Architect draft under current headcount for independent legal and Finance review.",
        "particulars": {
            "employer_legal_name": "Wilsy (Pty) Ltd",
            "workplace": "Johannesburg, South Africa", "occupation": "Senior Architect",
            "role_description_reference": "ROLE-SA-1",
            "work_days": "Monday to Friday", "ordinary_hours_per_week": 40,
            "remuneration_period": "MONTHLY",
            "remuneration_authority_reference": allocation_id,
            "approved_policy_reference": policy_ref,
            "leave_policy_reference": "LEAVE-SOURCE-1",
            "notice_policy_reference": "NOTICE-SOURCE-1",
            "deductions_policy_reference": "DEDUCTIONS-SOURCE-1",
            "legal_template_reference": "LEGAL-TEMPLATE-SOURCE-1",
            "bargaining_council_basis": "Requires independent legal verification",
            "other_documents_reference": "EMPLOYMENT-ANNEXURES-1",
        },
    }
    with TestClient(app) as api:
        created = api.post("/api/hr/founder/employment-agreements/drafts", json=body,
            headers={"Idempotency-Key": "test-hr23-real-mongo-001"})
        assert created.status_code == 201, created.text
        id = created.json()["record"]["dossier_id"]
        case = api.get("/api/hr/founder/employment-agreements/instructions/" + fei + "/dossier")
        assert case.status_code == 200, case.text
        assert case.json()["case"]["dossier"]["dossier_id"] == id
        review_task = agreements._project_finance_my_work(
            tenant_id=TENANT, principal_id=controller)
        assert [v["work_item_id"] for v in review_task["items"]] == [
            "FOUNDER_AGREEMENT_FINANCE:" + id + ":REVIEW"
        ]
        finance_read = api.get("/api/hr/founder/employment-agreements/drafts/" + id
            + "/finance-readiness")
        assert finance_read.status_code == 200, finance_read.text
        reviewed = api.post("/api/hr/founder/employment-agreements/drafts/" + id
            + "/finance-review", json={
                "expected_revision": 1, "expected_allocation_revision": 2,
                "gross_compensation_minor": 500000,
                "reason": "Independent policy-approved salary review inside Finance source; no budget or FTE commitment.",
            })
        assert reviewed.status_code == 200, reviewed.text
        assert reviewed.json()["budget_reserved"] is False
        assert reviewed.json()["dossier_revision"] == 2
        assert agreements._project_finance_my_work(
            tenant_id=TENANT, principal_id=controller)["items"] == []
        readback = api.get("/api/hr/founder/employment-agreements/drafts/" + id)
        assert readback.status_code == 200, readback.text
        assert readback.json()["record"]["finance_terms_review_recorded"] is True
        assert readback.json()["record"]["agreement_executed"] is False
        assert readback.json()["record"]["employee_admitted"] is False
        assert len(list(database[agreements.EVENTS].find({"tenant_id": TENANT}))) == 2



def test_tenant_agreement_preparation_audit_currentness_real_replica_set(mongo_context):
    """An unrelated or corrupt receipt cannot retire a tenant work item."""
    from types import SimpleNamespace
    from fastapi import HTTPException
    from tools.eos.api import tenant_employment_agreement_router as agreements

    client,database=mongo_context
    tenant=TENANT+"-agreement-audit"
    offer_id="OFF-AUDIT-1234"
    candidate_id="CAN-AUDIT-1234"
    requisition_id="REQ-AUDIT-1234"
    preparation_id="EAP-"+"B"*32
    fingerprint="a"*128
    rows=database[agreements.PREPARATIONS]
    events=database[agreements.PREPARATION_EVENTS]
    offer=SimpleNamespace(offer_id=offer_id,revision=3)
    candidate=SimpleNamespace(candidate_id=candidate_id,revision=2)
    requisition=SimpleNamespace(requisition_id=requisition_id,revision=4)
    rows.insert_one({
        "tenant_id":tenant,"offer_id":offer_id,"offer_revision":3,
        "candidate_id":candidate_id,"candidate_revision":2,
        "requisition_id":requisition_id,"requisition_revision":4,
        "preparation_id":preparation_id,"source_sha3_512":fingerprint,
        "status":"PREPARATION_AWAITING_INDEPENDENT_APPROVALS",
        "prepared_by_principal_id":"synthetic-hr-maker",
    })
    events.insert_one({
        "tenant_id":tenant,"preparation_id":preparation_id,"revision":1,
        "event_type":"AGREEMENT_PREPARATION_STARTED",
        "offer_id":offer_id,"source_sha3_512":fingerprint,
        "actor_principal_id":"synthetic-hr-maker",
    })
    def inspect(session):
        row=rows.find_one({"tenant_id":tenant,"offer_id":offer_id},session=session)
        return agreements._require_current_preparation(
            record=row,events=events,tenant=tenant,offer=offer,
            candidate=candidate,requisition=requisition,
            source_digest=fingerprint,session=session)
    with client.start_session() as session:
        proof=session.with_transaction(inspect)
    assert proof["preparation_id"]==preparation_id

    # A second tenant's similarly named record is not sufficient.
    with client.start_session() as session:
        with pytest.raises(HTTPException,match="HR23_AGREEMENT_PREPARATION_SOURCE_OR_AUDIT_CHANGED"):
            session.with_transaction(lambda current: agreements._require_current_preparation(
                record=proof,events=events,tenant=tenant+"-foreign",
                offer=offer,candidate=candidate,requisition=requisition,
                source_digest=fingerprint,session=current))

    events.update_one({"tenant_id":tenant,"preparation_id":preparation_id},
                      {"$set":{"actor_principal_id":"foreign-maker"}})
    with client.start_session() as session:
        with pytest.raises(HTTPException,match="HR23_AGREEMENT_PREPARATION_SOURCE_OR_AUDIT_CHANGED"):
            session.with_transaction(inspect)
    events.update_one({"tenant_id":tenant,"preparation_id":preparation_id},
                      {"$set":{"actor_principal_id":"synthetic-hr-maker"}})
    rows.update_one({"tenant_id":tenant,"offer_id":offer_id},
                    {"$set":{"source_sha3_512":"0"*128}})
    with client.start_session() as session:
        with pytest.raises(HTTPException,match="HR23_AGREEMENT_PREPARATION_SOURCE_OR_AUDIT_CHANGED"):
            session.with_transaction(inspect)



# ARTIFACT: test_unified_my_work_real_mongo.py
# VERSION: v1.20.2-PYLANCE-REAL-MONGO-TYPE-SAFETY
# AUTHORITY BOUNDARY: Isolated authenticated source-read certification only.
# TENANT POSTURE: Disposable exact-tenant fixtures; no canonical mutation.
# FAIL-CLOSED POSTURE: Dependency errors cannot become verified empty queues.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
