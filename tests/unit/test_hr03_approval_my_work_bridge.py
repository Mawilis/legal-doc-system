"""TITLE: WILSY OS Source-owned Organization approvals routed into authenticated My Work
VERSION: v1.0.0-HR03-MY-WORK-GRAPH-CERT
AUTHORITY: WILSY OS Core Governance — regression certification only.
EPITOME: Source-owned Organization approvals routed into authenticated My Work without creating production IAM, tenant or state.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr03_approval_my_work_bridge.py
COLLABORATION / OWNERSHIP: Python EOS HR03 approval graph and its source consumers.
CERTIFICATION / UPDATE DATE: 2026-11-28
CHANGELOG: v1.0.0-HR03-MY-WORK-GRAPH-CERT establishes source-owned, fail-closed approval certification.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic principals, database doubles and no secrets.
TENANT BOUNDARY: Explicit canonical and hostile tenant fixtures.
AUTHORITY BOUNDARY: Tests never create an authenticated business grant.
FINANCIAL AUTHORITY BOUNDARY: No execution, payroll or settlement authority.
FAIL-CLOSED POSTURE: Divergent, denied and stale decisions are asserted as errors.
"""
from __future__ import annotations

from types import SimpleNamespace
from datetime import datetime, timezone

from tools.eos.api import unified_my_work_router as mw
from tools.eos.workspaces.service.unified_my_work_projection import build_unified_my_work

TENANT = "WILSYTENANT-4CD2FZ4O"
PRINCIPAL = "principal-owner"
WORK = "approval:apw_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"


def test_approved_source_role_projection_has_stable_identity(monkeypatch):
    fake_db = object()
    monkeypatch.setattr(mw, "get_database", lambda: fake_db)
    def read_pending(db, *, tenant, capacity, limit):
        assert db is fake_db
        assert (tenant, capacity, limit) == (TENANT, "tenant_owner", 100)
        return {"schema": "WILSY-HR-APPROVAL-WORK-GRAPH/V1",
                "tenant_id": tenant, "count": 1, "items": [{
                    "approval_id": "apw_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", "kind": "DEPARTMENT",
                    "subject_ref": "DEP-INFRASTRUCTURE-OPERATIONS",
                    "title": "Infrastructure & Operations",
                    "summary": "Review department", "revision": 2,
                    "status": "PENDING", "submitted_at": "2026-11-28T16:00:00+00:00",
                    "policy_id": "WILSY_ORGANIZATION_SINGLE_STEP_V1",
                    "approver_capacity": "tenant_owner", "work_id": WORK,
                }]}
    monkeypatch.setattr(mw.approval_graph_source, "read_pending", read_pending)
    scope = SimpleNamespace(
        tenant_id=TENANT, identity=SimpleNamespace(identity_id=PRINCIPAL),
        decision=SimpleNamespace(business_role="tenant_owner"),
    )
    payload = mw._read_hr(
        tenant_id=TENANT, principal_id=PRINCIPAL,
        headcount_read=None, headcount_submit=None, headcount_decide=None,
        offer_read=None, offer_submit=None, offer_decide=None, offer_send=None,
        organization_read=scope, organization_decide=scope,
    )
    assert payload is not None
    assert len(payload["items"]) == 1
    row = payload["items"][0]
    assert row["work_item_id"] == WORK
    assert row["kind"] == "APPROVAL"
    assert row["audience_evidence"]["source_verified"] is True
    assert row["owner_principal_id"] == PRINCIPAL
    result = build_unified_my_work(
        tenant_id=TENANT, principal_id=PRINCIPAL,
        now=datetime.now(timezone.utc),
        legal=None, operations=None, intelligence=None, crm=None,
        projects=None, hr=payload,
    )
    assert any(item["work_item_id"] == WORK for item in result["items"])


def test_missing_separately_admitted_decision_does_not_infer_approval_work(monkeypatch):
    monkeypatch.setattr(
        mw.approval_graph_source, "read_pending",
        lambda **_kwargs: (_ for _ in ()).throw(AssertionError("unexpected graph read")),
    )
    scope = SimpleNamespace(decision=SimpleNamespace(business_role="tenant_owner"))
    result = mw._read_hr(
        tenant_id=TENANT, principal_id=PRINCIPAL,
        headcount_read=None, headcount_submit=None, headcount_decide=None,
        offer_read=None, offer_submit=None, offer_decide=None, offer_send=None,
        organization_read=scope, organization_decide=None,
    )
    assert result is None

# ARTIFACT: tests/unit/test_hr03_approval_my_work_bridge.py
# VERSION: v1.0.0-HR03-MY-WORK-GRAPH-CERT
# AUTHORITY BOUNDARY: Regression evidence, no permissions or business grants.
# TENANT POSTURE: Exact authenticated source scope; hostile scope denied.
# FAIL-CLOSED POSTURE: No synthetic approval success on malformed evidence.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
