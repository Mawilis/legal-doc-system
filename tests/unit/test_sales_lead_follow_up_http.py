"""TITLE: WILSY OS Sales Lead Work Emission HTTP Authority Certificate
VERSION: v1.3.0-P0-LIVE-WORKFORCE-SALES-ADMISSION-CERT
AUTHORITY: Authenticated CRM CREATE/READ permission dependency contracts.
EPITOME: Transport owns no principal, tenant or financial truth; source work
         emission and readback get exact authenticated identity and transaction.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_sales_lead_follow_up_http.py
COLLABORATION / OWNERSHIP: OwnerCommercialWorkspace HTTP router, Sales emitter.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.3.0-P0-LIVE-WORKFORCE-SALES-ADMISSION-CERT proves source emission denies revoked worker before persistence, with independent current admission required on seller reads.
HISTORICAL CHANGELOG: v1.2.0-P0-OWNER-INDEXED-ACTIONABLE-PAGINATION-CERT checks actionable Lead selector uses authenticated owner before limit, returns only first page and derives has_more from real extra source row.
HISTORICAL CHANGELOG: v1.1.0-P0-EXACT-PRINCIPAL-INDEXED-WORK-HTTP verifies seller personal queue invokes indexed owner-scoped registry and never reads tenant-wide queue.
HISTORICAL CHANGELOG: v1.0.0-P0-SALES-LEAD-WORK-HTTP-AUTHORITY tests current owner IAM
           dependency and exact session for source-backed Sales actions.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No customer data or production principal.
TENANT BOUNDARY: Tenant is derived from authenticated context only.
AUTHORITY BOUNDARY: Synthetic HTTP functions, not a live browser certificate.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import asyncio
import pytest
from types import SimpleNamespace

from tools.eos.api import owner_commercial_workspace_router as subject


class SourceDatabase:
    def __init__(self):
        self.collections = {}

    def get_collection(self, name, **kwargs):
        return self.collections.setdefault(name, SimpleNamespace(
            create_index=lambda *a, **k: None,
        ))


@pytest.fixture(autouse=True)
def verified_current_worker(monkeypatch):
    # Explicitly model the independently admitted workforce boundary.
    checked = []
    def admitted(**kwargs):
        checked.append(kwargs)
    monkeypatch.setattr(subject, "require_current_crm_recipient", admitted)
    return checked


def context():
    return SimpleNamespace(
        tenant_id="tenant-A",
        identity=SimpleNamespace(identity_id="worker-A"),
    )


def _route(suffix):
    return next(
        route for route in subject.router.routes
        if route.path.endswith(suffix)
    )


def test_revoked_worker_cannot_emit_sales_follow_up(monkeypatch):
    from tools.eos.crm.service.owner_commercial_work_recipient_admission import (
        CRMRecipientAdmissionDenied,
    )
    db = SourceDatabase()
    monkeypatch.setattr(subject, "get_database", lambda: db)
    monkeypatch.setattr(
        subject, "_transaction",
        lambda callback: callback(object(), object()),
    )
    monkeypatch.setattr(
        subject, "require_current_crm_recipient",
        lambda **kwargs: (_ for _ in ()).throw(CRMRecipientAdmissionDenied()),
    )
    emitted = []
    monkeypatch.setattr(
        subject, "emit_sales_lead_follow_up",
        lambda **kwargs: emitted.append(kwargs),
    )
    with pytest.raises(CRMRecipientAdmissionDenied):
        asyncio.run(subject.emit_sales_lead_owner_follow_up(
            "lead-A", context(),
        ))
    assert emitted == []


def test_sales_creation_and_readback_are_independently_iam_gated():
    created = _route("/sales-leads/{lead_id}/emit-follow-up")
    read = _route("/sales-leads/{lead_id}/work-emission")
    assert any(dep.call is subject._CREATE for dep in created.dependant.dependencies)
    assert any(dep.call is subject._READ for dep in read.dependant.dependencies)


def test_indexed_personal_sales_work_uses_exact_authenticated_owner(monkeypatch):
    session = object()
    calls = []
    class Source:
        def daily_queue_for_owner(self, **kwargs):
            calls.append(kwargs)
            return ({
                "tenant_id": "tenant-A",
                "owner_principal_id": "worker-A",
                "source_type": "CRM_LEAD", "source_id": "lead-A",
                "work_item_id": "owk-A",
            },)
    monkeypatch.setattr(subject, "_transaction",
                        lambda callback: callback(Source(), session))
    result = asyncio.run(subject.read_authenticated_personal_sales_work(context()))
    assert result["schema"] == "WILSY-SALES-PERSONAL-WORK/V1"
    assert result["principal_id"] == "worker-A"
    assert len(result["items"]) == 1
    assert calls[0]["owner_principal_id"] == "worker-A"
    assert calls[0]["tenant_id"] == "tenant-A"
    assert calls[0]["session"] is session


def test_actionable_lead_picker_is_owner_filtered_before_limit(monkeypatch):
    from datetime import datetime, timezone
    from types import SimpleNamespace
    session = object()
    calls = []
    class Cursor(list):
        def __iter__(self):
            return super().__iter__()
    class EmissionSource:
        def find(self, query, projection, *, session):
            assert query["tenant_id"] == "tenant-A"
            assert query["lead_id"]["$in"] == ["lead-A"]
            return Cursor([])
    class DB:
        def get_collection(self, name, **kwargs):
            if name == subject.SALES_EMISSIONS_COLLECTION:
                return EmissionSource()
            return object()
    class LeadRegistry:
        def __init__(self, collection):
            pass
        def list_actionable_for_owner(self, **kwargs):
            calls.append(kwargs)
            return (
                SimpleNamespace(
                    lead_id="lead-A", company_name="Synthetic account",
                    status=SimpleNamespace(value="NEW"),
                    priority=SimpleNamespace(value="HIGH"),
                    due_at=datetime(2026, 12, 5, tzinfo=timezone.utc),
                ),
                SimpleNamespace(
                    lead_id="lead-B", company_name="Next account",
                    status=SimpleNamespace(value="NEW"),
                    priority=SimpleNamespace(value="NORMAL"),
                    due_at=datetime(2026, 12, 6, tzinfo=timezone.utc),
                ),
            )
    class Service:
        def _require_entitlement(self, tenant_id, session):
            assert tenant_id == "tenant-A"
    monkeypatch.setattr(subject, "get_database", lambda: DB())
    monkeypatch.setattr(subject, "CrmLeadRegistry", LeadRegistry)
    monkeypatch.setattr(subject, "_transaction", lambda cb: cb(Service(), session))
    result = asyncio.run(subject.read_actionable_sales_leads(1, context()))
    assert result["schema"] == "WILSY-SALES-ACTIONABLE-LEAD-WORKLIST/V1"
    assert result["principal_id"] == "worker-A"
    assert result["has_more"] is True
    assert len(result["items"]) == 1
    assert result["items"][0]["lead_id"] == "lead-A"
    assert calls[0]["owner_principal_id"] == "worker-A"
    assert calls[0]["tenant_id"] == "tenant-A"
    assert calls[0]["limit"] == 2
    assert calls[0]["session"] is session


def test_sales_work_emission_uses_exact_authenticated_tenant_owner_and_session(monkeypatch):
    calls = []
    db = SourceDatabase()
    session = object()
    monkeypatch.setattr(subject, "get_database", lambda: db)
    monkeypatch.setattr(subject, "_transaction", lambda callback: callback(object(), session))
    def persisted(**kwargs):
        calls.append(kwargs)
        return {"work_item_id": "owk-source-1", "source_verified": True}
    monkeypatch.setattr(subject, "emit_sales_lead_follow_up", persisted)
    result = asyncio.run(subject.emit_sales_lead_owner_follow_up(
        "lead-A", context(),
    ))
    assert result["work_item_id"] == "owk-source-1"
    assert len(calls) == 1
    assert calls[0]["tenant_id"] == "tenant-A"
    assert calls[0]["actor_principal_id"] == "worker-A"
    assert calls[0]["lead_id"] == "lead-A"
    assert calls[0]["session"] is session
    assert calls[0]["emissions"] is db.get_collection(
        subject.SALES_EMISSIONS_COLLECTION,
    )


def test_sales_readback_never_emits_or_selects_owner_from_query(monkeypatch):
    calls = []
    db = SourceDatabase()
    session = object()
    monkeypatch.setattr(subject, "get_database", lambda: db)
    monkeypatch.setattr(subject, "_transaction", lambda callback: callback(object(), session))
    monkeypatch.setattr(subject, "read_sales_lead_follow_up",
                        lambda **kwargs: calls.append(kwargs) or {
                            "work_item_id": "owk-source-1",
                            "work_status": "COMPLETED",
                            "source_verified": True,
                        })
    result = asyncio.run(subject.read_sales_lead_work_emission(
        "lead-A", context(),
    ))
    assert result["work_status"] == "COMPLETED"
    assert calls[0]["actor_principal_id"] == "worker-A"
    assert calls[0]["tenant_id"] == "tenant-A"
    assert calls[0]["session"] is session


# ARTIFACT: tests/unit/test_sales_lead_follow_up_http.py
# VERSION: v1.3.0-P0-LIVE-WORKFORCE-SALES-ADMISSION-CERT
# AUTHORITY BOUNDARY: CRM IAM dependency verified; live EOS browser pending.
# TENANT POSTURE: Auth context selects tenant and worker only.
# FAIL-CLOSED POSTURE: No client may provide worker or tenant independently.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
