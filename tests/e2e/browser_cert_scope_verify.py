"""
SECURITY / PRIVACY POSTURE: No credentials or personal information exposed by this metadata repair.
TENANT BOUNDARY: Exact tenant scope, membership and entitlements remain server-governed.
AUTHORITY BOUNDARY: No new IAM, admission, session or business execution authority is created.
FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS remains exclusive.
WILSY OS Suite-scoped durable browser certification verifier.

TITLE: WILSY OS Suite-Scoped Durable Browser Certificate
VERSION: v1.8.3-HQ-VIEWPORT-SCOPED-DURABLE-CARDINALITY
AUTHORITY: Disposable certification verifier; Python EOS owns business truth.
EPITOME: Verify the durable consequences of independently selected test suites.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/browser_cert_scope_verify.py
COLLABORATION / OWNERSHIP: browser_cert_fixture.py, run-browser-cert.mjs,
                            existing Legal and SYSTEM certification suites.
CERTIFICATION / UPDATE DATE: 2026-11-13
CHANGELOG: v1.8.3-HQ-VIEWPORT-SCOPED-DURABLE-CARDINALITY verifies exactly the number of Headquarters work records produced by the explicitly selected viewport set (all four when no selection is supplied); each persisted record retains the same UUID, owner, completion and tenant-isolation checks.
CHANGELOG: v1.8.2-POS-SUITE-DURABLE-SCOPE verifies the POS-only browser journey without requiring the independent Legal human-review command; it requires the seeded screening to remain unreviewed and confirms no employee admission.
CHANGELOG: v1.8.1-ENGINEERING-CANONICAL-WORK-NEGATIVE verifies source fixture, absence of forged Legal review, work completion and employee admission for exact Engineering-only read journey.
CHANGELOG: v1.8.1-ENGINEERING-CANONICAL-WORK-NEGATIVE checks canonical Operations and module work collections, not a nonexistent projection collection; preserves zero invented work, Legal review and employee gates.
HISTORICAL CHANGELOG: v1.8.0-ENGINEERING-READ-ONLY-DURABLE-SCOPE introduced exact Engineering-only verification.
HISTORICAL CHANGELOG: v1.7.0-DOCK-DURABLE-SOURCE-CERT independently verifies the exact selected Dock browser task and archive effects.
CHANGELOG: v1.8.1-ENGINEERING-CANONICAL-WORK-NEGATIVE requires
           exactly four independently completed Headquarters browser work
           items, one from each 1440/1760/1024/390 viewport. Existing
           UUID, owner, completion and foreign-tenant checks are unchanged.
           v1.5.0-COMPANY-DOCUMENT-DURABLE-CERT adds exact company-document revision/receipt verification
           via a companion fixture; all existing scope checks are preserved.
           v1.4.0-HEADQUARTERS-DURABLE-SOURCE-CERT independently rehydrates
           both desktop/mobile Headquarters source completions, exact creator,
           UUID idempotency and evidence. Existing suite gates are unchanged.
           v1.3.0-HR-EXACT-TENANT-EMPLOYEE-NEGATIVE-CERT checks both canonical
           employee tenant field spellings so the disposable HR denial certificate
           cannot miss a record written with the existing camel-case employees schema.
           v1.2.0-HR-DENIAL-READ-SCOPE adds a read-only verifier for the
           disposable HR dashboard denial journey and confirms that no employee
           admission record was written. Existing Legal, SYSTEM and daily scopes
           retain their independent durable assertions.
           v1.1.0-REAL-UI-WORK-CREATION-EVIDENCE binds the durable
           desktop/mobile source records to real browser-generated idempotency
           UUIDs and UI-created titles; it rejects fabricated API-only
           commands while preserving exact ownership and completion evidence.
           v1.0.0-DAILY-SOURCE-PERSISTENCE-SCOPE adds strict daily-work source-owned durable cardinality,
           idempotency keys, tenant/principal binding, and completed-record
           rehydration without weakening Legal or SYSTEM verification.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Test-only UUID database; never logs row content.
TENANT BOUNDARY: Exact synthetic tenant and principal checked on every record;
                  the HR denial scope checks only its own tenant's employees.
AUTHORITY BOUNDARY: Verifier cannot issue, complete or grant any work command.
TRANSACTION BOUNDARY: Read-only snapshot, no mutations to owner registry.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""

import argparse
import json
import os
from hashlib import sha3_256
from pathlib import Path
from uuid import UUID

from pymongo import MongoClient

from tools.eos.workspaces.persistence.tenant_module_work_registry import TenantModuleWorkRegistry
from browser_cert_fixture import (
    _owned_database,
    _uri,
    LEGAL_WORKFLOW_INSTANCE_COLLECTION,
    LEGAL_WORKFLOW_TRANSITION_COLLECTION,
    LEGAL_WORK_MATERIALIZATION_RECEIPT_COLLECTION,
    LEGAL_WORK_ITEM_COLLECTION,
    LEGAL_WORK_DEPENDENCY_COLLECTION,
    LEGAL_WORK_ASSIGNMENT_COLLECTION,
)


def verify_specialist_workflows(database, state):
    """Verify canonical durable workflow, receipt, dependency and assignment lineage."""
    workflows = state.get("specialist_workflows")
    required_actors = {"partner", "attorney", "paralegal", "secretary"}
    if not isinstance(workflows, dict) or set(workflows) != required_actors:
        raise RuntimeError("BROWSER_CERT_SPECIALIST_WORKFLOW_STATE_INVALID")

    for actor_key in sorted(required_actors):
        evidence = workflows[actor_key]
        actor = state["actors"][actor_key]
        tenant_id = state["tenant_id"]
        work_ids = evidence["work_item_ids"]
        assignment_ids = evidence["assignment_ids"]
        if len(work_ids) != 2 or len(assignment_ids) != 2:
            raise RuntimeError("BROWSER_CERT_SPECIALIST_WORK_CARDINALITY_INVALID")

        instance = database[LEGAL_WORKFLOW_INSTANCE_COLLECTION].find_one({
            "tenant_id": tenant_id,
            "workflow_instance_id": evidence["workflow_instance_id"],
            "case_matter_id": evidence["matter_id"],
            "workflow_definition_id": evidence["workflow_definition_id"],
        })
        transition = database[LEGAL_WORKFLOW_TRANSITION_COLLECTION].find_one({
            "tenant_id": tenant_id,
            "transition_id": evidence["transition_id"],
            "workflow_instance_id": evidence["workflow_instance_id"],
            "target_stage_definition_id": evidence["stage_definition_id"],
        })
        receipt = database[LEGAL_WORK_MATERIALIZATION_RECEIPT_COLLECTION].find_one({
            "tenant_id": tenant_id,
            "transition_id": evidence["transition_id"],
            "receipt_id": evidence["materialization_receipt_id"],
            "fingerprint": evidence["materialization_receipt_fingerprint"],
        })
        work_rows = list(database[LEGAL_WORK_ITEM_COLLECTION].find({
            "tenant_id": tenant_id,
            "work_item_id": {"$in": work_ids},
        }))
        dependency = database[LEGAL_WORK_DEPENDENCY_COLLECTION].find_one({
            "tenant_id": tenant_id,
            "source_materialization_receipt_id": evidence["materialization_receipt_id"],
            "predecessor_work_item_id": evidence["predecessor_work_item_id"],
            "successor_work_item_id": evidence["successor_work_item_id"],
        })
        assignment_rows = list(database[LEGAL_WORK_ASSIGNMENT_COLLECTION].find({
            "tenant_id": tenant_id,
            "assignment_id": {"$in": assignment_ids},
            "work_item_id": {"$in": work_ids},
            "assignee_principal_id": actor["principal_id"],
        }))
        foreign_assignee_rows = database[LEGAL_WORK_ASSIGNMENT_COLLECTION].count_documents({
            "tenant_id": tenant_id,
            "work_item_id": {"$in": work_ids},
            "assignee_principal_id": {"$ne": actor["principal_id"]},
        })
        receipt_outputs = {
            row.get("work_item_id"): row.get("work_item_fingerprint")
            for row in (receipt or {}).get("outputs", [])
        }
        if (
            instance is None
            or transition is None
            or receipt is None
            or len(work_rows) != 2
            or dependency is None
            or len(assignment_rows) != 2
            or foreign_assignee_rows != 0
            or {row["work_item_id"] for row in assignment_rows} != set(work_ids)
            or {row["work_item_id"] for row in work_rows} != set(work_ids)
            or receipt_outputs != dict(zip(work_ids, evidence["work_item_fingerprints"]))
            or any(row.get("tenant_id") != tenant_id for row in work_rows)
        ):
            raise RuntimeError(
                "BROWSER_CERT_SPECIALIST_DURABLE_LINEAGE_INVALID:" + actor_key
            )


def verify_broad(database, state):
    verify_specialist_workflows(database, state)
    screening_count = database["legal_conflict_screenings"].count_documents(
        {"tenant_id": state["tenant_id"], "screening_id": state["screening_id"]}
    )
    review_count = database["legal_conflict_reviews"].count_documents(
        {"tenant_id": state["tenant_id"], "screening_id": state["screening_id"]}
    )
    if screening_count != 1 or review_count != 1:
        raise RuntimeError("BROWSER_CERT_DURABLE_REVIEW_CARDINALITY_INVALID")


def verify_daily(database, state):
    """Require exactly two independently completed desktop/mobile Operations tasks.

    The browser suite proves authenticated command routing and tenant denial.
    This read-only companion certifies that each result actually persisted
    under the owning Operations registry, with the expected exact principal,
    idempotency key and completion evidence. It never runs Legal review or
    SYSTEM responder assertions that were not exercised by the selected suite.
    """
    tenant_id = state["tenant_id"]
    principal_id = state["actors"]["tenant_owner"]["principal_id"]
    collection = database["tenant_operations_work_items"]
    rows = list(collection.find({
        "tenant_id": tenant_id,
        "description": "",
        "title": {"$regex": "^Calendar source work calendar-browser-"},
    }))
    if len(rows) != 2:
        raise RuntimeError("BROWSER_CERT_DAILY_WORK_CARDINALITY_INVALID")

    work_ids = {row.get("work_item_id") for row in rows}
    request_keys = {row.get("idempotency_key") for row in rows}

    def is_v4_uuid(value):
        """Require actual web-crypto UUID identifiers, not fixture constants."""
        if not isinstance(value, str):
            return False
        try:
            parsed = UUID(value)
        except (ValueError, AttributeError):
            return False
        return parsed.version == 4 and str(parsed) == value.lower()

    if (
        len(work_ids) != 2
        or not all(isinstance(value, str) and value for value in work_ids)
        or len(request_keys) != 2
        or not all(is_v4_uuid(value) for value in request_keys)
    ):
        raise RuntimeError("BROWSER_CERT_DAILY_WORK_IDENTITY_INVALID")

    reader = TenantModuleWorkRegistry(collection)
    with database.client.start_session() as session:
        session.start_transaction()
        try:
            for row in rows:
                if (
                    row.get("created_by_principal_id") != principal_id
                    or row.get("tenant_id") != tenant_id
                    or not is_v4_uuid(
                        row.get("title", "").removeprefix("Calendar source work calendar-browser-")
                    )
                ):
                    raise RuntimeError("BROWSER_CERT_DAILY_WORK_OWNER_BINDING_INVALID")
                current = reader.get(
                    tenant_id=tenant_id,
                    work_item_id=row["work_item_id"],
                    session=session,
                )
                if (
                    current.status.value != "COMPLETED"
                    or current.completion_note != "Source-owned calendar completion evidence"
                    or current.completed_at is None
                    or current.created_by_principal_id != principal_id
                    or current.tenant_id != tenant_id
                ):
                    raise RuntimeError("BROWSER_CERT_DAILY_WORK_COMPLETION_INVALID")
        finally:
            session.abort_transaction()

    if collection.count_documents({
        "tenant_id": {"$ne": tenant_id},
        "work_item_id": {"$in": sorted(work_ids)},
    }):
        raise RuntimeError("BROWSER_CERT_DAILY_WORK_FOREIGN_COPY_INVALID")


def verify_headquarters(database, state):
    """Verify each independently completed Headquarters task for selected viewports.

    A full suite must produce all four viewport records. A deliberately narrowed
    viewport run must produce exactly one record per explicitly selected viewport;
    it must not be rejected for correctly omitting unexecuted viewport journeys.
    Every produced record still receives the same owner, UUID, completion and
    foreign-tenant readback checks. No missing viewport is represented as passed.
    """
    tenant_id = state["tenant_id"]
    principal_id = state["actors"]["tenant_owner"]["principal_id"]
    collection = database["tenant_operations_work_items"]
    requested_viewports = [value.strip() for value in os.environ.get("WILSY_HQ_VIEWPORTS", "").split(",") if value.strip()]
    allowed_viewports = {"1440", "1760", "1024", "390"}
    if (len(set(requested_viewports)) != len(requested_viewports)
            or any(value not in allowed_viewports for value in requested_viewports)):
        raise RuntimeError("BROWSER_CERT_HEADQUARTERS_VIEWPORT_SCOPE_INVALID")
    expected_count = len(requested_viewports) if requested_viewports else 4
    rows = list(collection.find({
        "tenant_id": tenant_id,
        "description": "",
        "title": {"$regex": "^Headquarters source work hq-browser-"},
    }))
    if len(rows) != expected_count:
        raise RuntimeError("BROWSER_CERT_HEADQUARTERS_WORK_CARDINALITY_INVALID")

    work_ids = {row.get("work_item_id") for row in rows}
    request_keys = {row.get("idempotency_key") for row in rows}

    def is_v4_uuid(value):
        """Require actual web-crypto UUID identifiers, not fixture constants."""
        if not isinstance(value, str):
            return False
        try:
            parsed = UUID(value)
        except (ValueError, AttributeError):
            return False
        return parsed.version == 4 and str(parsed) == value.lower()

    if (
        len(work_ids) != expected_count
        or not all(isinstance(value, str) and value for value in work_ids)
        or len(request_keys) != expected_count
        or not all(is_v4_uuid(value) for value in request_keys)
    ):
        raise RuntimeError("BROWSER_CERT_HEADQUARTERS_WORK_IDENTITY_INVALID")

    reader = TenantModuleWorkRegistry(collection)
    with database.client.start_session() as session:
        session.start_transaction()
        try:
            for row in rows:
                if (
                    row.get("created_by_principal_id") != principal_id
                    or row.get("tenant_id") != tenant_id
                    or not is_v4_uuid(
                        row.get("title", "").removeprefix("Headquarters source work hq-browser-")
                    )
                ):
                    raise RuntimeError("BROWSER_CERT_HEADQUARTERS_WORK_OWNER_BINDING_INVALID")
                current = reader.get(
                    tenant_id=tenant_id,
                    work_item_id=row["work_item_id"],
                    session=session,
                )
                if (
                    current.status.value != "COMPLETED"
                    or current.completion_note != "Headquarters source-owned completion evidence"
                    or current.completed_at is None
                    or current.created_by_principal_id != principal_id
                    or current.tenant_id != tenant_id
                ):
                    raise RuntimeError("BROWSER_CERT_HEADQUARTERS_WORK_COMPLETION_INVALID")
        finally:
            session.abort_transaction()

    if collection.count_documents({
        "tenant_id": {"$ne": tenant_id},
        "work_item_id": {"$in": sorted(work_ids)},
    }):
        raise RuntimeError("BROWSER_CERT_HEADQUARTERS_WORK_FOREIGN_COPY_INVALID")


def verify_system(database, state):
    system_actors = state["system_actors"]
    system_actor_ids = [system_actors[key]["principal_id"] for key in (
        "system_requester", "system_approver", "system_executor",
    )]
    if len(set(system_actor_ids)) != 3 or set(system_actor_ids) & {
        state["actors"]["partner"]["principal_id"],
    }:
        raise RuntimeError("BROWSER_CERT_RESPONSE_ACTOR_INDEPENDENCE_INVALID")
    required_permissions = {
        "system_requester": "system_services:incident:escalate",
        "system_approver": "system_services:incident:response:decide",
        "system_executor": "system_services:incident:response:execute",
    }
    for actor_key, permission_id in required_permissions.items():
        principal_id = system_actors[actor_key]["principal_id"]
        permission = database["system_permission_assignments"].find_one({
            "principal_id": principal_id,
            "permission_id": permission_id,
            "status": "ACTIVE",
        })
        workforce = database["workforce_relationship_history"].find_one({
            "principal_id": principal_id,
            "scope_kind": "PLATFORM",
            "scope_id": state["system_workforce_scope_id"],
            "status": "ACTIVE",
        })
        if permission is None or workforce is None:
            raise RuntimeError("BROWSER_CERT_RESPONSE_ACTOR_AUTHORITY_EVIDENCE_INVALID")

    response_request_key = "browser-response-request-" + state["database_name"]
    response_decision_id = "response-" + sha3_256(
        (
            state["system_incident_id"]
            + "\\0"
            + state["system_actors"]["system_requester"]["principal_id"]
            + "\\0"
            + response_request_key
        ).encode("utf-8")
    ).hexdigest()
    decisions = database["system_security_incident_response_decisions"]
    rejection_request_key = "browser-response-rejection-request-" + state["database_name"]
    rejection_decision_id = "response-" + sha3_256(
        (
            state["system_incident_id"]
            + "\\0"
            + system_actors["system_requester"]["principal_id"]
            + "\\0"
            + rejection_request_key
        ).encode("utf-8")
    ).hexdigest()
    rejected = decisions.find_one({"decision_id": rejection_decision_id})
    if (
        rejected is None
        or rejected.get("status") != "REJECTED"
        or rejected.get("revision") != 1
        or rejected.get("requested_by_principal_id") != system_actors["system_requester"]["principal_id"]
        or rejected.get("decided_by_principal_id") != system_actors["system_approver"]["principal_id"]
    ):
        raise RuntimeError("BROWSER_CERT_RESPONSE_REJECTION_BINDING_INVALID")
    decision_events = database["system_security_incident_response_decision_events"]
    rejection_event_keys = [
        f"system-services-response-decision:{rejection_decision_id}:revision:0",
        f"system-services-response-decision:{rejection_decision_id}:revision:1",
    ]
    for revision, event_type in (
        (0, "SECURITY_INCIDENT_RESPONSE_REQUESTED"),
        (1, "SECURITY_INCIDENT_RESPONSE_REJECTED"),
    ):
        event = decision_events.find_one({"decision_id": rejection_decision_id, "revision": revision})
        if event is None or event.get("event_type") != event_type:
            raise RuntimeError("BROWSER_CERT_RESPONSE_REJECTION_EVENT_CHAIN_INVALID")
    if decision_events.count_documents({"decision_id": rejection_decision_id}) != 2:
        raise RuntimeError("BROWSER_CERT_REJECTED_DECISION_MUST_NOT_EXECUTE")
    audit = database["system_platform_audit_events"]
    outbox = database["system_platform_audit_outbox"]
    if audit.count_documents({"event_key": {"$in": rejection_event_keys}}) != 2:
        raise RuntimeError("BROWSER_CERT_RESPONSE_REJECTION_AUDIT_INVALID")
    if outbox.count_documents({
        "event_key": {"$in": rejection_event_keys},
        "status": "PENDING",
        "attempts": 0,
    }) != 2:
        raise RuntimeError("BROWSER_CERT_RESPONSE_REJECTION_OUTBOX_INVALID")

    decision = decisions.find_one({"decision_id": response_decision_id})
    if (
        decision is None
        or decision.get("status") != "APPROVED"
        or decision.get("revision") != 1
        or decision.get("target_principal_id") != state["actors"]["partner"]["principal_id"]
        or decision.get("target_assignment_id") != state["system_target_permission_assignment_id"]
        or decision.get("target_permission_id") != "privileged_activation:issue"
        or decision.get("requested_by_principal_id") != system_actors["system_requester"]["principal_id"]
        or decision.get("decided_by_principal_id") != system_actors["system_approver"]["principal_id"]
        or decision.get("requested_by_principal_id") == decision.get("decided_by_principal_id")
    ):
        raise RuntimeError("BROWSER_CERT_RESPONSE_DECISION_DURABLE_BINDING_INVALID")

    decision_events = database["system_security_incident_response_decision_events"]
    expected_events = {
        0: "SECURITY_INCIDENT_RESPONSE_REQUESTED",
        1: "SECURITY_INCIDENT_RESPONSE_APPROVED",
        2: "SECURITY_INCIDENT_RESPONSE_EXECUTED",
    }
    for revision, event_type in expected_events.items():
        event = decision_events.find_one(
            {"decision_id": response_decision_id, "revision": revision}
        )
        if event is None or event.get("event_type") != event_type:
            raise RuntimeError("BROWSER_CERT_RESPONSE_EVENT_CHAIN_INVALID")
        if revision == 2 and event.get("actor_principal_id") != system_actors["system_executor"]["principal_id"]:
            raise RuntimeError("BROWSER_CERT_RESPONSE_EXECUTOR_EVIDENCE_INVALID")

    event_keys = [
        f"system-services-response-decision:{response_decision_id}:revision:0",
        f"system-services-response-decision:{response_decision_id}:revision:1",
        f"system-services-response-execution:{response_decision_id}:revision:2",
    ]
    audit = database["system_platform_audit_events"]
    outbox = database["system_platform_audit_outbox"]
    if audit.count_documents({"event_key": {"$in": event_keys}}) != 3:
        raise RuntimeError("BROWSER_CERT_RESPONSE_AUDIT_CARDINALITY_INVALID")
    if outbox.count_documents({
        "event_key": {"$in": event_keys},
        "status": "PENDING",
        "attempts": 0,
    }) != 3:
        raise RuntimeError("BROWSER_CERT_RESPONSE_OUTBOX_NOT_PENDING")

    revoked = database["system_permission_assignments"].find_one({
        "assignment_id": state["system_target_permission_assignment_id"],
        "principal_id": state["actors"]["partner"]["principal_id"],
        "permission_id": "privileged_activation:issue",
        "status": "REVOKED",
        "revoked_by_principal_id": state["system_actors"]["system_executor"]["principal_id"],
    })
    if revoked is None:
        raise RuntimeError("BROWSER_CERT_CANONICAL_PERMISSION_REVOCATION_MISSING")


def verify_hr_denial(database, state):
    """Verify a denied HR browser read did not create an employee admission record."""
    tenant_id = state.get("tenant_id")
    if not isinstance(tenant_id, str) or not tenant_id:
        raise RuntimeError("BROWSER_CERT_HR_TENANT_SCOPE_INVALID")
    employee_count = database["employees"].count_documents({
        "$or": [
            {"tenant_id": tenant_id},
            {"tenantId": tenant_id},
        ],
    })
    if employee_count != 0:
        raise RuntimeError("BROWSER_CERT_HR_DENIAL_CREATED_EMPLOYEE")


def verify_engineering_read_only(database, state):
    """Verify scoped synthetic source evidence without claiming an unrun write command.

    This read-only test cannot satisfy broad/headquarters durable mutation
    assertions; those independent suites keep their original requirements.
    """
    tenant_id = state.get("tenant_id")
    screening_id = state.get("screening_id")
    if (not isinstance(tenant_id, str) or not tenant_id.startswith("browser-tenant-")
            or not isinstance(screening_id, str) or not screening_id.startswith("browser-screening-")):
        raise RuntimeError("BROWSER_CERT_ENGINEERING_SYNTHETIC_SOURCE_INVALID")
    if database["legal_conflict_screenings"].count_documents({
        "tenant_id": tenant_id, "screening_id": screening_id,
    }) != 1:
        raise RuntimeError("BROWSER_CERT_ENGINEERING_SOURCE_SCREENING_MISSING")
    if database["legal_conflict_reviews"].count_documents({
        "tenant_id": tenant_id, "screening_id": screening_id,
    }) != 0:
        raise RuntimeError("BROWSER_CERT_ENGINEERING_UNEXPECTED_LEGAL_REVIEW")
    for collection_name in ("tenant_operations_work_items", "tenant_module_work_items"):
        if database[collection_name].count_documents({
            "tenant_id": tenant_id,
            "title": {"$regex": "^Headquarters source work hq-browser-"},
        }) != 0:
            raise RuntimeError("BROWSER_CERT_ENGINEERING_UNEXPECTED_WORK_COMMAND")
    verify_hr_denial(database, state)


def verify_pos(database, state):
    """Verify the POS-only browser scope without asserting unrelated Legal writes.

    The shared fixture seeds one screening for authenticated source visibility.
    A POS-only run must not manufacture a human conflict review or employee
    admission; POS transaction persistence is independently read back by the
    authenticated cashier browser and real-replica integration suites.
    """
    tenant_id = state.get("tenant_id")
    screening_id = state.get("screening_id")
    if not isinstance(tenant_id, str) or not tenant_id.startswith("browser-tenant-"):
        raise RuntimeError("BROWSER_CERT_POS_TENANT_SCOPE_INVALID")
    if not isinstance(screening_id, str) or not screening_id.startswith("browser-screening-"):
        raise RuntimeError("BROWSER_CERT_POS_SCREENING_SCOPE_INVALID")
    if database["legal_conflict_screenings"].count_documents({
        "tenant_id": tenant_id, "screening_id": screening_id,
    }) != 1:
        raise RuntimeError("BROWSER_CERT_POS_SOURCE_SCREENING_MISSING")
    if database["legal_conflict_reviews"].count_documents({
        "tenant_id": tenant_id, "screening_id": screening_id,
    }) != 0:
        raise RuntimeError("BROWSER_CERT_POS_UNEXPECTED_LEGAL_REVIEW")
    verify_hr_denial(database, state)


def main():
    parser = argparse.ArgumentParser(description="Suite-scoped durable browser certificate verifier")
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--scope", choices=("system", "broad", "combined", "daily", "hr", "headquarters", "company-documents", "dock", "engineering", "pos"), default="combined")
    args = parser.parse_args()
    state = json.loads(args.state.read_text(encoding="utf-8"))
    client = MongoClient(_uri(), serverSelectionTimeoutMS=5000)
    try:
        database = _owned_database(client)
        if args.scope in ("broad", "combined"):
            verify_broad(database, state)
        if args.scope in ("system", "combined"):
            verify_system(database, state)
        if args.scope == "daily":
            verify_daily(database, state)
        if args.scope == "hr":
            verify_hr_denial(database, state)
        if args.scope == "engineering":
            verify_engineering_read_only(database, state)
        if args.scope == "pos":
            verify_pos(database, state)
        if args.scope == "company-documents":
            from company_document_cert_fixture import verify as verify_company_documents
            verify_company_documents(database, state)
        if args.scope == "dock":
            from dock_operating_cert_fixture import verify as verify_dock
            verify_dock(database, state)
        if args.scope == "headquarters":
            verify_headquarters(database, state)
    finally:
        client.close()
    print("BROWSER_CERT_DURABLE_VERIFICATION_PASSED:" + args.scope)


if __name__ == "__main__":
    main()

# ARTIFACT: tests/e2e/browser_cert_scope_verify.py
# VERSION: v1.8.3-HQ-VIEWPORT-SCOPED-DURABLE-CARDINALITY
# AUTHORITY BOUNDARY: Disposable read-only source verification only.
# TENANT POSTURE: Exact disposable tenant; HR scope confirms no employee admission.
# FAIL-CLOSED POSTURE: Missing/partial/foreign work never passes certification.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT


