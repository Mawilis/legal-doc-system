"""HR03 source-owned approval projection through the existing My Work pipeline."""
from __future__ import annotations

from types import SimpleNamespace
from datetime import datetime, timezone

from tools.eos.api import unified_my_work_router as mw
from tools.eos.workspaces.service.unified_my_work_projection import build_unified_my_work

TENANT = "WILSYTENANT-4CD2FZ4O"
PRINCIPAL = "principal-owner"
WORK = "approval:apw_123456"


def test_approved_source_role_projection_has_stable_identity(monkeypatch):
    fake_db = object()
    monkeypatch.setattr(mw, "get_database", lambda: fake_db)
    def read_pending(db, *, tenant, capacity, limit):
        assert db is fake_db
        assert (tenant, capacity, limit) == (TENANT, "tenant_owner", 100)
        return {"schema": "WILSY-HR-APPROVAL-WORK-GRAPH/V1",
                "tenant_id": tenant, "count": 1, "items": [{
                    "approval_id": "apw_123456", "kind": "DEPARTMENT",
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
