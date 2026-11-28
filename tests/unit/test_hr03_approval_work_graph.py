"""TITLE: WILSY OS Approval work-graph source atomicity, revision conflicts and tenant isolation
VERSION: v1.0.0-HR03-DURABLE-GRAPH-CERT
AUTHORITY: WILSY OS Core Governance — regression certification only.
EPITOME: Approval work-graph source atomicity, revision conflicts and tenant isolation without creating production IAM, tenant or state.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr03_approval_work_graph.py
COLLABORATION / OWNERSHIP: Python EOS HR03 approval graph and its source consumers.
CERTIFICATION / UPDATE DATE: 2026-11-28
CHANGELOG: v1.0.0-HR03-DURABLE-GRAPH-CERT establishes source-owned, fail-closed approval certification.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic principals, database doubles and no secrets.
TENANT BOUNDARY: Explicit canonical and hostile tenant fixtures.
AUTHORITY BOUNDARY: Tests never create an authenticated business grant.
FINANCIAL AUTHORITY BOUNDARY: No execution, payroll or settlement authority.
FAIL-CLOSED POSTURE: Divergent, denied and stale decisions are asserted as errors.
"""
from __future__ import annotations

from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from tools.eos.api import hr_approval_work_graph as graph
from tools.eos.api.hr_approval_work_graph_router import _capacity


class Collection:
    def __init__(self, name: str, db: "Database"):
        self.name, self.database = name, db
        self.rows: list[dict] = []

    def create_index(self, *args, **kwargs):
        return "certified-index"

    @staticmethod
    def matches(row, filt):
        return all(row.get(key) == value for key, value in filt.items())

    def find_one(self, filt, projection=None, session=None):
        for row in self.rows:
            if self.matches(row, filt):
                if projection:
                    return {k: value for k, value in row.items()
                            if projection.get(k, 1) != 0}
                return dict(row)
        return None

    def insert_one(self, row, session=None):
        self.rows.append(dict(row))
        return SimpleNamespace(inserted_id=len(self.rows))

    def update_one(self, filt, update, session=None):
        for row in self.rows:
            if self.matches(row, filt):
                row.update(update.get("$set", {}))
                return SimpleNamespace(matched_count=1)
        return SimpleNamespace(matched_count=0)

    def find(self, filt, projection=None):
        rows = [dict(row) for row in self.rows if self.matches(row, filt)]
        if projection:
            rows = [{k: v for k, v in row.items()
                     if projection.get(k, 1) != 0} for row in rows]
        return Cursor(rows)


class Cursor:
    def __init__(self, rows):
        self.rows = rows

    def sort(self, *args):
        return self

    def limit(self, count):
        return self.rows[:count]


class Database:
    def __init__(self):
        self.cache = {}

    def get_collection(self, name, **kwargs):
        if name not in self.cache:
            self.cache[name] = Collection(name, self)
        return self.cache[name]


TENANT = "WILSYTENANT-4CD2FZ4O"
SUBJECT = "DEP-INFRASTRUCTURE-OPERATIONS"


def test_stable_approval_identity_is_tenant_and_subject_scoped():
    left = graph.approval_id(TENANT, "DEPARTMENT", SUBJECT)
    assert left == graph.approval_id(TENANT, "DEPARTMENT", SUBJECT)
    assert left != graph.approval_id("ANOTHER-TENANT", "DEPARTMENT", SUBJECT)
    assert left != graph.approval_id(TENANT, "POSITION", SUBJECT)
    assert left.startswith("apw_")
    with pytest.raises(ValueError):
        graph.approval_id(TENANT, "FINANCIAL_SETTLEMENT", SUBJECT)


def test_submit_creates_one_step_one_edge_and_source_event():
    db = Database()
    graph.ensure_indexes(db)
    aid = graph.submitted(
        db, None, tenant=TENANT, kind="DEPARTMENT", subject=SUBJECT,
        revision=2, actor="principal-maker", title="Infrastructure & Operations",
        summary="Organization approval",
    )
    assert len(db.get_collection(graph.COLLECTION).rows) == 1
    assert len(db.get_collection(graph.STEPS).rows) == 1
    assert len(db.get_collection(graph.EDGES).rows) == 1
    assert len(db.get_collection(graph.EVENTS).rows) == 1
    row = db.get_collection(graph.COLLECTION).rows[0]
    assert row["approval_id"] == aid
    assert row["work_id"] == "approval:" + aid
    assert row["status"] == "PENDING"
    assert row["policy_id"] == graph.POLICY_VERSION
    assert row["approver_capacity"] == "tenant_owner"
    with pytest.raises(HTTPException) as conflict:
        graph.submitted(db, None, tenant=TENANT, kind="DEPARTMENT",
                        subject=SUBJECT, revision=2, actor="principal-maker",
                        title="Infrastructure & Operations", summary="Duplicate")
    assert conflict.value.status_code == 409


def test_decision_finalizes_source_owned_graph_once_and_dedupes_edges():
    db = Database()
    aid = graph.submitted(
        db, None, tenant=TENANT, kind="DEPARTMENT", subject=SUBJECT,
        revision=2, actor="maker", title="Infrastructure & Operations",
        summary="Organization approval",
    )
    graph.decided(
        db, None, tenant=TENANT, kind="DEPARTMENT", subject=SUBJECT,
        source_revision=3, actor="founder", decision="APPROVE",
        reason="Documented Founder compensating approval", authority_basis="OWNER_EXPLICIT",
    )
    request = db.get_collection(graph.COLLECTION).rows[0]
    assert request["approval_id"] == aid
    assert request["status"] == "APPROVED"
    assert request["revision"] == 3 and request["applied"] is True
    assert db.get_collection(graph.STEPS).rows[0]["status"] == "APPROVED"
    assert db.get_collection(graph.EDGES).rows[0]["status"] == "COMPLETED"
    assert len(db.get_collection(graph.EVENTS).rows) == 2
    with pytest.raises(HTTPException) as error:
        graph.decided(
            db, None, tenant=TENANT, kind="DEPARTMENT", subject=SUBJECT,
            source_revision=3, actor="founder", decision="APPROVE",
            reason="Documented Founder compensating approval", authority_basis="OWNER_EXPLICIT",
        )
    assert error.value.status_code == 409


def test_source_mismatch_rejects_stale_pending_work():
    db = Database()
    graph.submitted(
        db, None, tenant=TENANT, kind="DEPARTMENT", subject=SUBJECT,
        revision=2, actor="maker", title="Infrastructure & Operations",
        summary="Organization approval",
    )
    db.get_collection("hr_organization_records").insert_one({
        "tenant_id": TENANT, "kind": "DEPARTMENT", "record_id": SUBJECT,
        "status": "SUBMITTED", "revision": 2,
    })
    graph_items = graph.read_pending(db, tenant=TENANT, capacity="tenant_owner")
    assert graph_items["count"] == 1
    assert graph_items["items"][0]["subject_ref"] == SUBJECT
    db.get_collection("hr_organization_records").rows[0]["revision"] = 3
    with pytest.raises(HTTPException) as error:
        graph.read_pending(db, tenant=TENANT, capacity="tenant_owner")
    assert error.value.status_code == 503
    assert error.value.detail == "APPROVAL_GRAPH_SOURCE_DIVERGED"


def test_separately_admitted_capacity_and_tenant_required():
    good = SimpleNamespace(
        tenant_id=TENANT,
        decision=SimpleNamespace(business_role="tenant_owner"),
    )
    assert _capacity(good) == "tenant_owner"
    with pytest.raises(HTTPException):
        _capacity(SimpleNamespace(
            tenant_id="OTHER", decision=SimpleNamespace(business_role="tenant_owner")
        ))
    with pytest.raises(HTTPException):
        _capacity(SimpleNamespace(
            tenant_id=TENANT, decision=SimpleNamespace(business_role="tenant_hr_manager")
        ))


def test_pregraph_approval_is_atomically_reconciled_from_existing_source():
    db = Database()
    graph.decided(
        db, None, tenant=TENANT, kind="DEPARTMENT", subject=SUBJECT,
        source_revision=3, actor="founder", decision="APPROVE",
        reason="Existing original source predated graph", authority_basis="OWNER_EXPLICIT",
        submitted_by="original-maker", title="Infrastructure & Operations",
    )
    row = db.get_collection(graph.COLLECTION).rows[0]
    assert row["origin"] == "LEGACY_RECONCILED_ON_DECISION"
    assert row["status"] == "APPROVED"
    assert row["revision"] == 3
    assert db.get_collection(graph.EVENTS).rows[0]["origin"] == "LEGACY_RECONCILED_ON_DECISION"
    assert db.get_collection(graph.EDGES).rows[0]["status"] == "COMPLETED"


def test_pregraph_missing_source_maker_is_not_silently_fabricated():
    db = Database()
    with pytest.raises(HTTPException) as err:
        graph.decided(
            db, None, tenant=TENANT, kind="DEPARTMENT", subject=SUBJECT,
            source_revision=3, actor="founder", decision="APPROVE",
            reason="Existing original source predated graph",
            authority_basis="OWNER_EXPLICIT",
        )
    assert err.value.status_code == 503

# ARTIFACT: tests/unit/test_hr03_approval_work_graph.py
# VERSION: v1.0.0-HR03-DURABLE-GRAPH-CERT
# AUTHORITY BOUNDARY: Regression evidence, no permissions or business grants.
# TENANT POSTURE: Exact authenticated source scope; hostile scope denied.
# FAIL-CLOSED POSTURE: No synthetic approval success on malformed evidence.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
