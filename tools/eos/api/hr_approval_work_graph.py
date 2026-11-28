"""TITLE: WILSY OS Python EOS — Source-Owned Organization Approval Work Graph
VERSION: v1.1.0-HR03-VERIFIABLE-SOURCE-TIME
AUTHORITY: Existing EOS source-owned organization create/decide IAM.
EPITOME: Durable single-step approval requests, auditable decisions and
          capacity-routed work edges bound atomically to business transitions.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/hr_approval_work_graph.py
COLLABORATION / OWNERSHIP: Python EOS Organization business source routers,
          My Work aggregation and governed Owner approval client.
CERTIFICATION / UPDATE DATE: 2026-11-28
CHANGELOG: v1.1.0-HR03-VERIFIABLE-SOURCE-TIME distinguishes source-submission time from legacy graph reconciliation time; never invents an old submission date.
CHANGELOG: v1.0.0-HR03-DURABLE-APPROVAL-GRAPH creates stable source identity, transaction-bound
           routing/step/event evidence and revision-checked read projections.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No implicit IAM grants, no cross-tenant record
          disclosure, no misleading claim of an assigned physical reviewer.
TENANT BOUNDARY: Tenant identity and actor originate exclusively from the
          verified EOS transaction, never from browser-supplied request fields.
AUTHORITY BOUNDARY: Source routers retain sole submit/decide authority; the
          graph does not create a second command or employee admission path.
FINANCIAL AUTHORITY BOUNDARY: No payroll, release, execution or settlement.
FAIL-CLOSED POSTURE: Missing, divergent or concurrently mutated source
          evidence must not become approved work truth.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any

from fastapi import HTTPException
from pymongo.read_concern import ReadConcern
from pymongo.write_concern import WriteConcern

COLLECTION = "hr_approval_requests"
STEPS = "hr_approval_steps"
EDGES = "hr_approval_work_edges"
EVENTS = "hr_approval_graph_events"
POLICY_VERSION = "WILSY_ORGANIZATION_SINGLE_STEP_V1"
KINDS = frozenset(("DEPARTMENT", "POSITION", "BUSINESS_ACTIVITY"))
TERMINAL = frozenset(("APPROVED", "REJECTED"))
SCHEMA = "WILSY-HR-APPROVAL-WORK-GRAPH/V1"


def approval_id(tenant: str, kind: str, subject: str) -> str:
    """Deterministic stable identity, independent of retries or browser tabs."""
    if kind not in KINDS or not tenant or not subject:
        raise ValueError("INVALID_APPROVAL_IDENTITY")
    raw = json.dumps([tenant, kind, subject], separators=(",", ":"), ensure_ascii=True)
    return "apw_" + hashlib.sha256(raw.encode()).hexdigest()[:40]


def collections(db: Any) -> tuple[Any, Any, Any, Any]:
    return tuple(
        db.get_collection(name, read_concern=ReadConcern("majority"),
                          write_concern=WriteConcern(w="majority", j=True))
        for name in (COLLECTION, STEPS, EDGES, EVENTS)
    )


def ensure_indexes(db: Any) -> None:
    """Run before transactions; no DDL inside snapshot transactions."""
    requests, steps, edges, events = collections(db)
    requests.create_index([("tenant_id", 1), ("approval_id", 1)], unique=True)
    requests.create_index([("tenant_id", 1), ("status", 1), ("approver_capacity", 1)])
    steps.create_index([("tenant_id", 1), ("approval_id", 1), ("step_index", 1)], unique=True)
    edges.create_index([("tenant_id", 1), ("approval_id", 1), ("capacity", 1)], unique=True)
    events.create_index([("tenant_id", 1), ("approval_id", 1), ("event_key", 1)], unique=True)


def submitted(
    db: Any, session: Any, *, tenant: str, kind: str, subject: str,
    revision: int, actor: str, title: str, summary: str,
    origin: str = "SOURCE_SUBMISSION",
    source_submitted_at: str | None = None,
) -> str:
    """Add routing + work edge atomically with the owning SUBMITTED transition.

    Policy resolves to canonical company Owner capacity for that tenant only.
    Noncanonical tenants retain independent HR checker policy; no user or
    permission is granted by the edge.
    """
    from tools.eos.auth.workspace_bootstrap_projection import WILSY_COMPANY_TENANT_ID

    if kind not in KINDS or type(revision) is not int or revision < 2:
        raise HTTPException(503, "APPROVAL_GRAPH_SOURCE_INVALID")
    if not all(isinstance(x, str) and x.strip() for x in (tenant, subject, actor, title)):
        raise HTTPException(503, "APPROVAL_GRAPH_SOURCE_INVALID")
    capacity = "tenant_owner" if tenant == WILSY_COMPANY_TENANT_ID else "tenant_hr_director"
    aid = approval_id(tenant, kind, subject)
    requests, steps, edges, events = collections(db)
    now = datetime.now(timezone.utc).isoformat()
    request = {
        "tenant_id": tenant, "approval_id": aid, "kind": kind,
        "subject_ref": subject, "title": title[:180], "summary": summary[:500],
        "revision": revision, "status": "PENDING", "submitted_by": actor,
        "submitted_at": now if origin == "SOURCE_SUBMISSION" else source_submitted_at,
        "recorded_at": now, "policy_id": POLICY_VERSION,
        "approver_capacity": capacity, "step_index": 0,
        "step_count": 1, "applied": False,
        "work_id": "approval:" + aid,
        "origin": origin,
    }
    if requests.find_one({"tenant_id": tenant, "approval_id": aid}, session=session):
        raise HTTPException(409, "APPROVAL_GRAPH_ALREADY_SUBMITTED")
    requests.insert_one(request, session=session)
    steps.insert_one({
        "tenant_id": tenant, "approval_id": aid, "step_index": 0,
        "capacity": capacity, "mode": "any", "status": "PENDING",
        "assigned_at": now,
    }, session=session)
    edges.insert_one({
        "tenant_id": tenant, "approval_id": aid,
        "work_id": request["work_id"], "capacity": capacity,
        "status": "ACTIVE", "audience": "OPERATING",
    }, session=session)
    events.insert_one({
        "tenant_id": tenant, "approval_id": aid,
        "event_key": "submitted:" + str(revision),
        "action": "approval.submitted", "actor_id": actor,
        "source_revision": revision, "timestamp": now,
        "policy_id": POLICY_VERSION, "origin": origin,
    }, session=session)
    return aid


def decided(
    db: Any, session: Any, *, tenant: str, kind: str, subject: str,
    source_revision: int, actor: str, decision: str, reason: str,
    authority_basis: str,
    submitted_by: str | None = None,
    title: str | None = None,
) -> None:
    """Finalize graph and edge in the exact same transaction as source CAS.

    Existing pre-graph submissions are not silently rewritten or invented:
    they remain actionable in the source registry and are labeled legacy
    until explicitly reconciled.
    """
    if decision not in ("APPROVE", "REJECT"):
        raise HTTPException(422, "APPROVAL_GRAPH_DECISION_INVALID")
    aid = approval_id(tenant, kind, subject)
    requests, steps, edges, events = collections(db)
    current = requests.find_one({"tenant_id": tenant, "approval_id": aid}, session=session)
    if current is None:
        # Existing submissions predate this graph. When their *existing*
        # authoritative source decision is being committed, adopt the exact
        # prior revision in that same source transaction and immediately
        # finalize it. No separate pending history or side effect is faked.
        if not submitted_by or not title:
            raise HTTPException(503, "APPROVAL_GRAPH_LEGACY_SOURCE_REQUIRED")
        submitted(
            db, session, tenant=tenant, kind=kind, subject=subject,
            revision=source_revision - 1, actor=submitted_by,
            title=title, summary="Legacy proposal reconciled during source decision",
            origin="LEGACY_RECONCILED_ON_DECISION",
        )
        current = requests.find_one(
            {"tenant_id": tenant, "approval_id": aid}, session=session,
        )
    if (current.get("status") != "PENDING" or
            current.get("revision") != source_revision - 1):
        raise HTTPException(409, "APPROVAL_GRAPH_SOURCE_REVISION_CONFLICT")
    now = datetime.now(timezone.utc).isoformat()
    result = "APPROVED" if decision == "APPROVE" else "REJECTED"
    step = steps.update_one(
        {"tenant_id": tenant, "approval_id": aid, "step_index": 0, "status": "PENDING"},
        {"$set": {"status": result, "decided_by": actor,
                  "decided_at": now, "reason": reason,
                  "authority_basis": authority_basis}}, session=session)
    record = requests.update_one(
        {"tenant_id": tenant, "approval_id": aid, "status": "PENDING",
         "revision": source_revision - 1},
        {"$set": {"status": result, "revision": source_revision,
                  "decided_by": actor, "decided_at": now,
                  "applied": decision == "APPROVE",
                  "authority_basis": authority_basis}}, session=session)
    edge = edges.update_one(
        {"tenant_id": tenant, "approval_id": aid, "status": "ACTIVE"},
        {"$set": {"status": "COMPLETED" if decision == "APPROVE" else "CANCELLED"}},
        session=session)
    if not (step.matched_count == record.matched_count == edge.matched_count == 1):
        raise HTTPException(409, "APPROVAL_GRAPH_CONCURRENT_DECISION")
    events.insert_one({
        "tenant_id": tenant, "approval_id": aid,
        "event_key": "decided:" + str(source_revision), "action":
            "approval.step_approved" if decision == "APPROVE" else "approval.step_rejected",
        "actor_id": actor, "timestamp": now,
        "source_revision": source_revision,
        "authority_basis": authority_basis,
        "reason_sha256": hashlib.sha256(reason.encode()).hexdigest(),
    }, session=session)


def read_pending(db: Any, *, tenant: str, capacity: str, limit: int = 100) -> dict[str, Any]:
    """Bounded role-candidate projection; requires prior authenticated read IAM."""
    if capacity not in ("tenant_owner", "tenant_hr_director"):
        raise HTTPException(403, "APPROVAL_GRAPH_CAPACITY_DENIED")
    if type(limit) is not int or limit < 1 or limit > 100:
        raise HTTPException(422, "APPROVAL_GRAPH_LIMIT_INVALID")
    requests, _, edges, _ = collections(db)
    rows = list(requests.find(
        {"tenant_id": tenant, "status": "PENDING", "approver_capacity": capacity},
        {"_id": 0, "tenant_id": 0, "submitted_by": 0, "decided_by": 0},
    ).sort([("submitted_at", 1), ("approval_id", 1)]).limit(limit + 1))
    if len(rows) > limit:
        raise HTTPException(503, "APPROVAL_GRAPH_RESULT_BOUND_EXCEEDED")
    result = []
    for row in rows:
        edge = edges.find_one({"tenant_id": tenant, "approval_id": row["approval_id"],
                               "capacity": capacity, "status": "ACTIVE"}, {"_id": 0})
        if edge is None:
            raise HTTPException(503, "APPROVAL_GRAPH_EDGE_INCONSISTENT")
        # Verify graph state against the actual source status and revision.
        if row["kind"] == "BUSINESS_ACTIVITY":
            source = db.get_collection("hr_business_activity_proposals").find_one({
                "tenant_id": tenant, "proposal_id": row["subject_ref"],
            }, {"_id": 0, "status": 1, "revision": 1})
        else:
            source = db.get_collection("hr_organization_records").find_one({
                "tenant_id": tenant, "kind": row["kind"],
                "record_id": row["subject_ref"],
            }, {"_id": 0, "status": 1, "revision": 1})
        if (source is None or source.get("status") != "SUBMITTED"
                or source.get("revision") != row["revision"]):
            raise HTTPException(503, "APPROVAL_GRAPH_SOURCE_DIVERGED")
        result.append({key: row[key] for key in (
            "approval_id", "kind", "subject_ref", "title", "summary", "revision",
            "status", "submitted_at", "recorded_at", "origin",
            "policy_id", "approver_capacity", "work_id",
        )})
    return {"schema": SCHEMA, "tenant_id": tenant, "count": len(result),
            "items": result, "source": "EOS_HR_APPROVAL_WORK_GRAPH"}


# ARTIFACT: tools/eos/api/hr_approval_work_graph.py
# VERSION: v1.1.0-HR03-VERIFIABLE-SOURCE-TIME
# AUTHORITY BOUNDARY: EOS source owners keep all approval mutations.
# TENANT POSTURE: Exact authorized tenant and current IAM only.
# FAIL-CLOSED POSTURE: Source divergence and invalid commands reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no settlement truth.
# END OF WILSY OS SOVEREIGN ARTIFACT
