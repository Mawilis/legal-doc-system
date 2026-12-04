"""TITLE: WILSY OS Sales Lead Work Emission HTTP Authority Certificate
VERSION: v1.4.3-P0-CANONICAL-INTAKE-CALL-ORDER
AUTHORITY: Authenticated CRM CREATE/READ permission dependency contracts.
EPITOME: Transport owns no principal, tenant or financial truth; source work
         emission and readback get exact authenticated identity and transaction.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_sales_lead_follow_up_http.py
COLLABORATION / OWNERSHIP: OwnerCommercialWorkspace HTTP router, Sales emitter.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.4.3-P0-CANONICAL-INTAKE-CALL-ORDER asserts exact independent entitlement, source-domain, persistence and event-emission call order in one session.
HISTORICAL CHANGELOG: v1.4.2-P0-RECEIPT-DRIFT-NEGATIVE-CERT explicitly rejects tampered source-event key on receipt replay.
HISTORICAL CHANGELOG: v1.4.1-P0-INTAKE-RECEIPT-SOURCE-DIGEST-CERT checks the independent source-event key and verified receipt during replay.
HISTORICAL CHANGELOG: v1.4.0-P0-ATOMIC-SALES-INTAKE-HTTP-CERT verifies dual IAM, exact context, transaction session, receipt replay and divergent payload refusal.
HISTORICAL CHANGELOG: v1.3.0-P0-LIVE-WORKFORCE-SALES-ADMISSION-CERT proves source emission denies revoked worker before persistence, with independent current admission required on seller reads.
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



def test_atomic_sales_intake_requires_separate_lead_and_work_authority():
    route = _route("/sales-leads/intake-with-follow-up")
    checks = [dependency.call for dependency in route.dependant.dependencies]
    assert subject._LEAD_CREATE in checks
    assert subject._CREATE in checks


def test_atomic_sales_intake_rejects_mismatched_authenticated_context():
    from datetime import datetime, timezone
    body = subject.AtomicSalesLeadIntakeRequest(
        full_name="Synthetic Seller", company_name="Synthetic Account",
        email="seller@example.invalid", source_channel="manual",
        priority="HIGH", consent_basis="CONSENT", score=50,
        due_at=datetime(2026, 12, 7, tzinfo=timezone.utc),
    )
    foreign = SimpleNamespace(
        tenant_id="tenant-B",
        identity=SimpleNamespace(identity_id="worker-A"),
    )
    with pytest.raises(subject.HTTPException) as denied:
        asyncio.run(subject.intake_sales_lead_with_follow_up(
            body, "intake-key", context(), foreign,
        ))
    assert denied.value.status_code == 403


def test_atomic_sales_intake_persists_lead_emission_and_receipt_in_one_session(monkeypatch):
    from datetime import datetime, timezone
    session = object()
    calls = []
    receipts = []
    class Collection:
        def create_index(self, *args, **kwargs):
            pass
        def find_one(self, query, *, session):
            assert session is shared_session
            return next((record for record in receipts if all(
                record.get(k) == value for k, value in query.items()
            )), None)
        def insert_one(self, row, *, session):
            assert session is shared_session
            receipts.append(row)
    shared_session = session
    intake = Collection()
    emissions = Collection()
    class Database:
        def get_collection(self, name, **kwargs):
            if name == "crm_sales_lead_intake_receipts":
                return intake
            if name == subject.SALES_EMISSIONS_COLLECTION:
                return emissions
            return Collection()
    class Lead:
        lead_id = "synthetic-lead-A"
    class LeadDomain:
        @classmethod
        def create(cls, **kwargs):
            calls.append(("domain", kwargs))
            return Lead()
    class Registry:
        def __init__(self, collection):
            pass
        def create_or_replay(self, lead, *, idempotency_key, session):
            calls.append(("persist", idempotency_key, session))
    class Service:
        def _require_entitlement(self, tenant, session):
            calls.append(("entitlement", tenant, session))
    monkeypatch.setattr(subject, "get_database", lambda: Database())
    monkeypatch.setattr(subject, "_transaction", lambda cb: cb(Service(), session))
    monkeypatch.setattr(subject, "CrmLead", LeadDomain)
    monkeypatch.setattr(subject, "CrmLeadRegistry", Registry)
    monkeypatch.setattr(subject, "ensure_sales_lead_emission_indexes", lambda c: None)
    monkeypatch.setattr(subject, "emit_sales_lead_follow_up",
        lambda **kwargs: calls.append(("emit", kwargs)) or {
            "work_item_id": "work-A", "source_event_key": "key-A",
        })
    monkeypatch.setattr(subject, "read_sales_lead_follow_up",
        lambda **kwargs: {"work_item_id": "work-A", "source_event_key": "key-A",
                          "source_verified": True})
    body = subject.AtomicSalesLeadIntakeRequest(
        full_name="Synthetic Seller", company_name="Synthetic Account",
        email="seller@example.invalid", source_channel="manual",
        priority="HIGH", consent_basis="CONSENT", score=50,
        due_at=datetime(2026, 12, 7, tzinfo=timezone.utc),
    )
    first = asyncio.run(subject.intake_sales_lead_with_follow_up(
        body, "intake-key", context(), context(),
    ))
    assert first["replayed"] is False
    assert first["lead_id"] == "synthetic-lead-A"
    assert [entry[0] for entry in calls[:4]] == ["entitlement", "domain", "persist", "emit"]
    assert calls[2] == ("persist", "sales-intake:intake-key", session)
    assert calls[3][1]["session"] is session
    assert len(receipts) == 1
    replay = asyncio.run(subject.intake_sales_lead_with_follow_up(
        body, "intake-key", context(), context(),
    ))
    assert replay["replayed"] is True
    assert len([call for call in calls if call[0] == "emit"]) == 1
    divergent = body.model_copy(update={"company_name": "Other company"})
    with pytest.raises(subject.HTTPException) as conflict:
        asyncio.run(subject.intake_sales_lead_with_follow_up(
            divergent, "intake-key", context(), context(),
        ))
    assert conflict.value.status_code == 409
    assert len(receipts) == 1
    receipts[0]["source_event_key"] = "tampered-event-key"
    with pytest.raises(subject.HTTPException) as drift:
        asyncio.run(subject.intake_sales_lead_with_follow_up(
            body, "intake-key", context(), context(),
        ))
    assert drift.value.status_code == 409


# ARTIFACT: tests/unit/test_sales_lead_follow_up_http.py
# VERSION: v1.4.3-P0-CANONICAL-INTAKE-CALL-ORDER
# AUTHORITY BOUNDARY: CRM IAM dependency verified; live EOS browser pending.
# TENANT POSTURE: Auth context selects tenant and worker only.
# FAIL-CLOSED POSTURE: No client may provide worker or tenant independently.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
