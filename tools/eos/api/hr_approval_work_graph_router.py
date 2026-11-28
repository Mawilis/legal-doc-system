"""TITLE: WILSY OS — Governed Organization Approval Work Graph HTTP
VERSION: v1.2.0-HR03-EXPLICIT-LEGACY-RECONCILIATION
AUTHORITY: Canonical EOS organization read and decision authorization.
EPITOME: Authenticated, exact-tenant, capacity-scoped approval work read
         and explicit, audited adoption of source-owned pre-graph proposals.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/hr_approval_work_graph_router.py
COLLABORATION / OWNERSHIP: Python EOS Organization source and My Work consumer.
CERTIFICATION / UPDATE DATE: 2026-11-28
CHANGELOG: v1.2.0-HR03-EXPLICIT-LEGACY-RECONCILIATION additionally admits independent read AND decide IAM before presenting actionable work.
CHANGELOG: v1.0.0-HR03-APPROVAL-GRAPH-ADMISSION adds GET pending work and a strictly authorized
           bounded transactional reconciliation for submitted source records.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No principal data or grants in response; role
          capacity is verified from the current EOS authorization decision.
TENANT BOUNDARY: Exact authenticated tenant; canonical Owner exception only.
AUTHORITY BOUNDARY: Read/decide permission remains independent of eligibility;
          this router does not own or reissue approval decisions.
FINANCIAL AUTHORITY BOUNDARY: No payroll, release, execution or settlement.
FAIL-CLOSED POSTURE: Source unavailability or mismatch never yields a
          synthetic approval, empty-success result or automatic grant.
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api import hr_approval_work_graph as graph
from tools.eos.api.hr_workforce_directory_router import _ORG_DECIDE, _ORG_READ
from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.auth.workspace_bootstrap_projection import WILSY_COMPANY_TENANT_ID
from tools.eos.kernel.db import get_client, get_database

router = APIRouter(prefix="/api/hr/approval-work-graph", tags=["hr-approval-graph"])


def _capacity(context: TenantAuthorizationContext) -> str:
    role = context.decision.business_role
    if role not in ("tenant_owner", "tenant_hr_director"):
        raise HTTPException(403, "APPROVAL_GRAPH_CAPACITY_DENIED")
    if role == "tenant_owner" and context.tenant_id != WILSY_COMPANY_TENANT_ID:
        raise HTTPException(403, "APPROVAL_GRAPH_OWNER_SCOPE_DENIED")
    return role


@router.get("")
def read_approval_work_graph(
    limit: int = Query(default=100, ge=1, le=100),
    auth: TenantAuthorizationContext = Depends(_ORG_READ),
    decision_auth: TenantAuthorizationContext = Depends(_ORG_DECIDE),
) -> dict[str, Any]:
    """Only independently admitted read AND decide access yields actionable work."""
    if (auth.tenant_id != decision_auth.tenant_id
            or auth.identity.identity_id != decision_auth.identity.identity_id):
        raise HTTPException(403, "APPROVAL_GRAPH_AUTHORITY_MISMATCH")
    capacity = _capacity(decision_auth)
    db = get_database()
    if db is None:
        raise HTTPException(503, "APPROVAL_GRAPH_DATABASE_UNAVAILABLE")
    try:
        return graph.read_pending(db, tenant=auth.tenant_id, capacity=capacity, limit=limit)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(503, "APPROVAL_GRAPH_READ_UNAVAILABLE") from exc


@router.post("/reconcile")
def reconcile_existing_submissions(
    auth: TenantAuthorizationContext = Depends(_ORG_DECIDE),
) -> dict[str, Any]:
    """Explicit one-time source-backed adoption of pre-graph pending requests.

    No HTTP GET ever writes. Only separately IAM-admitted canonical Owner
    capacity can initiate; proposal status and revision remain unchanged.
    Existing graph identity is left intact. Reconciliation commits one bounded
    transaction, so any conflict fails without a partial graph.
    """
    if auth.tenant_id != WILSY_COMPANY_TENANT_ID or _capacity(auth) != "tenant_owner":
        raise HTTPException(403, "APPROVAL_GRAPH_RECONCILE_DENIED")
    client, db = get_client(), get_database()
    if client is None or db is None:
        raise HTTPException(503, "APPROVAL_GRAPH_DATABASE_UNAVAILABLE")
    try:
        graph.ensure_indexes(db)
        # This operation is deliberately bounded; more records need a
        # separate migration procedure, never a silently partial success.
        with client.start_session() as session:
            def execute(tx: Any) -> dict[str, Any]:
                source = db.get_collection("hr_organization_records")
                business = db.get_collection("hr_business_activity_proposals")
                org_rows = list(source.find(
                    {"tenant_id": auth.tenant_id, "status": "SUBMITTED"},
                    {"_id": 0}, session=tx,
                ).limit(201))
                activity_rows = list(business.find(
                    {"tenant_id": auth.tenant_id, "status": "SUBMITTED"},
                    {"_id": 0}, session=tx,
                ).limit(101))
                if len(org_rows) > 200 or len(activity_rows) > 100:
                    raise HTTPException(503, "APPROVAL_GRAPH_RECONCILE_BOUND_EXCEEDED")
                requests, _, _, _ = graph.collections(db)
                created = 0
                for record in org_rows:
                    kind, subject = record["kind"], record["record_id"]
                    aid = graph.approval_id(auth.tenant_id, kind, subject)
                    if requests.find_one({"tenant_id":auth.tenant_id,
                                          "approval_id":aid}, session=tx):
                        continue
                    graph.submitted(
                        db, tx, tenant=auth.tenant_id, kind=kind,
                        subject=subject, revision=record["revision"],
                        actor=record["submitted_by"], title=record["name"],
                        summary="Reconciled submitted " + kind.lower() + " · " + subject,
                        origin="LEGACY_RECONCILED_EXPLICIT",
                        source_submitted_at=record.get("submitted_at"),
                    )
                    created += 1
                for record in activity_rows:
                    aid = graph.approval_id(auth.tenant_id, "BUSINESS_ACTIVITY",
                                            record["proposal_id"])
                    if requests.find_one({"tenant_id":auth.tenant_id,
                                          "approval_id":aid}, session=tx):
                        continue
                    graph.submitted(
                        db, tx, tenant=auth.tenant_id, kind="BUSINESS_ACTIVITY",
                        subject=record["proposal_id"], revision=record["revision"],
                        actor=record["submitted_by"], title="Business activity classification",
                        summary="Reconciled submitted business activity",
                        origin="LEGACY_RECONCILED_EXPLICIT",
                        source_submitted_at=record.get("submitted_at"),
                    )
                    created += 1
                return {
                    "schema": "WILSY-HR-APPROVAL-RECONCILIATION/V1",
                    "tenant_id": auth.tenant_id, "created": created,
                    "examined": len(org_rows) + len(activity_rows),
                }
            return session.with_transaction(
                execute, read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(503, "APPROVAL_GRAPH_RECONCILE_UNAVAILABLE") from exc


# ARTIFACT: tools/eos/api/hr_approval_work_graph_router.py
# VERSION: v1.2.0-HR03-EXPLICIT-LEGACY-RECONCILIATION
# AUTHORITY BOUNDARY: EOS source owners keep all approval mutations.
# TENANT POSTURE: Exact authorized tenant and current IAM only.
# FAIL-CLOSED POSTURE: Source divergence and invalid commands reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no settlement truth.
# END OF WILSY OS SOVEREIGN ARTIFACT
