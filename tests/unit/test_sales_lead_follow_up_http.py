"""TITLE: WILSY OS Sales Lead Work Emission HTTP Authority Certificate
VERSION: v1.1.0-P0-EXACT-PRINCIPAL-INDEXED-WORK-HTTP
AUTHORITY: Authenticated CRM CREATE/READ permission dependency contracts.
EPITOME: Transport owns no principal, tenant or financial truth; source work
         emission and readback get exact authenticated identity and transaction.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_sales_lead_follow_up_http.py
COLLABORATION / OWNERSHIP: OwnerCommercialWorkspace HTTP router, Sales emitter.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.1.0-P0-EXACT-PRINCIPAL-INDEXED-WORK-HTTP verifies seller personal queue invokes indexed owner-scoped registry and never reads tenant-wide queue.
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
from types import SimpleNamespace

from tools.eos.api import owner_commercial_workspace_router as subject


class SourceDatabase:
    def __init__(self):
        self.collections = {}

    def get_collection(self, name, **kwargs):
        return self.collections.setdefault(name, SimpleNamespace(
            create_index=lambda *a, **k: None,
        ))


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
# VERSION: v1.1.0-P0-EXACT-PRINCIPAL-INDEXED-WORK-HTTP
# AUTHORITY BOUNDARY: CRM IAM dependency verified; live EOS browser pending.
# TENANT POSTURE: Auth context selects tenant and worker only.
# FAIL-CLOSED POSTURE: No client may provide worker or tenant independently.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
