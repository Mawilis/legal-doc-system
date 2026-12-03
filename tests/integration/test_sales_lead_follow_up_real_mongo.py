"""TITLE: WILSY OS Sales Lead-to-My Work Real Mongo Acceptance
VERSION: v1.4.0-P0-ATOMIC-SALES-INTAKE-REAL-MONGO
AUTHORITY: Disposable Mongo replica set and exact existing source CRM registries.
EPITOME: Persist canonical lead, atomically emit owner follow-up, independently
         read personal queue, complete with source audit, reject foreign owner.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_sales_lead_follow_up_real_mongo.py
COLLABORATION / OWNERSHIP: CRM LeadRegistry, OwnerCommercialWorkRegistry,
         SalesLeadFollowUpEmitter and unified My Work source.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.4.0-P0-ATOMIC-SALES-INTAKE-REAL-MONGO proves actual source lead, follow-up and receipt commit atomically with replay and divergence denials.
HISTORICAL CHANGELOG: v1.3.0-P0-INDEPENDENT-SALES-AUDIT-READBACK-MONGO requires independent persisted immutable COMPLETE audit actor/time/fingerprint before passing Sales completion real Mongo readback.
HISTORICAL CHANGELOG: v1.2.0-P0-INDEXED-SELLER-SOURCE-PRIVACY-MONGO verifies exact owner-indexed lead discovery before emission and foreign principal receives empty own lead list.
HISTORICAL CHANGELOG: v1.1.0-P0-INDEPENDENT-SALES-COMPLETION-MONGO reads back exact persisted source completion after CRM transaction and verifies no parallel Sales task.
HISTORICAL CHANGELOG: v1.0.0-P0-SALES-LEAD-SOURCE-EMISSION-MONGO proves real source
           emission, replay, owner personal queue and source completion custody.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic lead, no real customer contacted.
TENANT BOUNDARY: Exact tenant+principal within caller-owned transactions.
AUTHORITY BOUNDARY: Integration exercises source; authenticated HTTP IAM
                    and running browser remain separate acceptance gates.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from pymongo import MongoClient

from tools.eos.crm.domain.crm_lead import (
    CrmLead, CrmLeadStatus, CrmLeadPriority,
    CrmLeadConsentBasis, CrmLeadSourceChannel,
)
from tools.eos.crm.domain.owner_commercial_work_item import (
    OwnerCommercialWorkItem, OwnerWorkKind, OwnerWorkStatus,
    OwnerWorkPriority,
)
from tools.eos.crm.persistence.crm_lead_registry import (
    CrmLeadRegistry, COLLECTION as LEADS,
    ensure_indexes as ensure_lead_indexes,
)
from tools.eos.crm.persistence.owner_commercial_work_registry import (
    OwnerCommercialWorkRegistry, COLLECTION as WORK,
    EVENTS_COLLECTION as WORK_EVENTS, ensure_indexes as ensure_work_indexes,
)
from tools.eos.crm.service.sales_lead_follow_up_emitter import (
    COLLECTION as EMISSIONS, ensure_sales_lead_emission_indexes,
    emit_sales_lead_follow_up, read_sales_lead_follow_up,
    SalesLeadWorkEmissionDenied,
)

URI = os.environ.get("TEST_VENDOR_MONGO_URI")
pytestmark = pytest.mark.skipif(
    not URI, reason="TEST_VENDOR_MONGO_URI unavailable",
)
NOW = datetime(2026, 12, 4, 12, tzinfo=timezone.utc)


class SourceWork:
    """Uses existing CRM work registry, not an alternate Sales todo table."""

    def __init__(self, registry):
        self.registry = registry

    def create(self, *, tenant_id, principal_id, title, description, kind,
               priority, due_at, source_type, source_id, idempotency_key,
               now, session):
        item = OwnerCommercialWorkItem.create(
            tenant_id=tenant_id, title=title, description=description,
            kind=kind, priority=priority, owner_principal_id=principal_id,
            due_at=due_at, source_type=source_type, source_id=source_id,
            now=now,
        )
        return self.registry.create_or_replay(
            item, idempotency_key=idempotency_key, session=session,
        )

    def read_work_item(self, *, tenant_id, work_item_id, session):
        return self.registry.get(
            tenant_id=tenant_id, work_item_id=work_item_id, session=session,
        )


def test_source_lead_event_emits_personal_work_then_completes_with_audit():
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    name = "wilsy_sales_work_" + uuid4().hex
    db = client[name]
    tenant = "tenant-sales-test"
    try:
        leads = CrmLeadRegistry(db[LEADS])
        works = OwnerCommercialWorkRegistry(db[WORK], db[WORK_EVENTS])
        events = db[EMISSIONS]
        ensure_lead_indexes(db[LEADS])
        ensure_work_indexes(db[WORK], db[WORK_EVENTS])
        ensure_sales_lead_emission_indexes(events)
        lead = CrmLead.create(
            tenant_id=tenant, full_name="Synthetic Customer",
            company_name="Synthetic Company", email="example@example.invalid",
            phone="", mobile="", status=CrmLeadStatus.NEW,
            owner_id="sales-worker-a",
            source_channel=CrmLeadSourceChannel.MANUAL,
            priority=CrmLeadPriority.HIGH,
            consent_basis=CrmLeadConsentBasis.CONSENT,
            score=50, industry="", due_at=NOW + timedelta(days=1),
            notes="", created_at=NOW,
        )
        with client.start_session() as session:
            session.with_transaction(lambda tx: leads.create_or_replay(
                lead, idempotency_key="synthetic-lead-event-01", session=tx,
            ))
            owned = session.with_transaction(
                lambda tx: leads.list_actionable_for_owner(
                    tenant_id=tenant, owner_principal_id="sales-worker-a",
                    session=tx,
                )
            )
            foreign = session.with_transaction(
                lambda tx: leads.list_actionable_for_owner(
                    tenant_id=tenant, owner_principal_id="other-worker",
                    session=tx,
                )
            )
            assert [row.lead_id for row in owned] == [lead.lead_id]
            assert foreign == ()
            with pytest.raises(SalesLeadWorkEmissionDenied,
                               match="SALES_LEAD_NOT_CURRENT_OWNER"):
                session.with_transaction(lambda tx: emit_sales_lead_follow_up(
                    tenant_id=tenant, actor_principal_id="other-worker",
                    lead_id=lead.lead_id, lead_registry=leads,
                    work_service=SourceWork(works), emissions=events,
                    session=tx, observed_at=NOW,
                ))
            def emit(tx):
                return emit_sales_lead_follow_up(
                    tenant_id=tenant, actor_principal_id="sales-worker-a",
                    lead_id=lead.lead_id, lead_registry=leads,
                    work_service=SourceWork(works), emissions=events,
                    session=tx, observed_at=NOW,
                )
            created = session.with_transaction(emit)
            replay = session.with_transaction(emit)
            assert replay["replayed"] is True
            assert created["work_item_id"] == replay["work_item_id"]
            assert events.count_documents({
                "tenant_id": tenant, "lead_id": lead.lead_id,
            }, session=session) == 1
            queue = session.with_transaction(lambda tx: works.daily_queue_for_owner(
                tenant_id=tenant, owner_principal_id="sales-worker-a",
                now=NOW, session=tx,
            ))
            assert len(queue) == 1
            assert queue[0]["work_item_id"] == created["work_item_id"]
            assert queue[0]["source_type"] == "CRM_LEAD"
            assert queue[0]["source_id"] == lead.lead_id
            completed = session.with_transaction(lambda tx: works.complete_with_audit(
                tenant_id=tenant,
                work_item_id=created["work_item_id"],
                actor_principal_id="sales-worker-a",
                completion_note="Follow-up outcome logged in source work",
                now=NOW + timedelta(hours=1), session=tx,
            ))
            assert completed is not None
            readback = session.with_transaction(lambda tx: works.get(
                tenant_id=tenant, work_item_id=created["work_item_id"],
                session=tx,
            ))
            assert readback.status is OwnerWorkStatus.COMPLETED
            assert readback.owner_principal_id == "sales-worker-a"
            assert readback.source_id == lead.lead_id
            independent = session.with_transaction(
                lambda tx: read_sales_lead_follow_up(
                    tenant_id=tenant, actor_principal_id="sales-worker-a",
                    lead_id=lead.lead_id, lead_registry=leads,
                    work_service=SourceWork(works), emissions=events,
                    completion_events=db[WORK_EVENTS], session=tx,
                )
            )
            assert independent["work_status"] == "COMPLETED"
            assert independent["completion_note_present"] is True
            assert independent["completion_audit_verified"] is True
            assert len(independent["completion_audit_fingerprint"]) == 128
            assert independent["work_item_id"] == created["work_item_id"]

            assert db[WORK_EVENTS].count_documents({
                "tenant_id": tenant, "work_item_id": created["work_item_id"],
            }, session=session) >= 1
    finally:
        client.drop_database(name)
        client.close()


def test_atomic_http_source_intake_commits_canonical_lead_work_and_receipt(monkeypatch):
    """Exercise actual Mongo source writes through the authenticated command body.

    HTTP dependency admission itself remains an independently tested boundary;
    the command accepts only synthetic dual-authority contexts in this test.
    """
    import asyncio
    from types import SimpleNamespace
    from tools.eos.api import owner_commercial_workspace_router as api

    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    database_name = "wilsy_sales_atomic_" + uuid4().hex
    db = client[database_name]
    try:
        ensure_lead_indexes(db[LEADS])
        ensure_work_indexes(db[WORK], db[WORK_EVENTS])
        ensure_sales_lead_emission_indexes(db[EMISSIONS])
        class SourceService:
            def __init__(self):
                self.work = SourceWork(
                    OwnerCommercialWorkRegistry(db[WORK], db[WORK_EVENTS])
                )
            def _require_entitlement(self, tenant, session):
                assert tenant == "tenant-sales-atomic"
                assert session is not None
            def create(self, **kwargs):
                self._require_entitlement(kwargs["tenant_id"], kwargs["session"])
                return self.work.create(**kwargs)
            def read_work_item(self, **kwargs):
                self._require_entitlement(kwargs["tenant_id"], kwargs["session"])
                return self.work.read_work_item(**kwargs)
        def transaction(callback):
            with client.start_session() as session:
                return session.with_transaction(
                    lambda tx: callback(SourceService(), tx),
                )
        monkeypatch.setattr(api, "get_database", lambda: db)
        monkeypatch.setattr(api, "_transaction", transaction)
        monkeypatch.setattr(api, "require_current_crm_recipient",
                            lambda **kwargs: None)
        context = SimpleNamespace(
            tenant_id="tenant-sales-atomic",
            identity=SimpleNamespace(identity_id="seller-atomic"),
        )
        payload = api.AtomicSalesLeadIntakeRequest(
            full_name="Synthetic Lead", company_name="Synthetic Account",
            email="lead@example.invalid", source_channel="manual",
            priority="HIGH", consent_basis="CONSENT", score=50,
            due_at=NOW + timedelta(days=2),
        )
        first = asyncio.run(api.intake_sales_lead_with_follow_up(
            payload, "atomic-request-key", context, context,
        ))
        assert first["source_verified"] is True
        assert first["replayed"] is False
        assert db[LEADS].count_documents({"tenant_id": "tenant-sales-atomic"}) == 1
        assert db[WORK].count_documents({"tenant_id": "tenant-sales-atomic"}) == 1
        assert db[EMISSIONS].count_documents({"tenant_id": "tenant-sales-atomic"}) == 1
        assert db["crm_sales_lead_intake_receipts"].count_documents({
            "tenant_id": "tenant-sales-atomic",
        }) == 1
        replay = asyncio.run(api.intake_sales_lead_with_follow_up(
            payload, "atomic-request-key", context, context,
        ))
        assert replay["replayed"] is True
        assert replay["lead_id"] == first["lead_id"]
        assert replay["work_item_id"] == first["work_item_id"]
        assert db[LEADS].count_documents({"tenant_id": "tenant-sales-atomic"}) == 1
        assert db[WORK].count_documents({"tenant_id": "tenant-sales-atomic"}) == 1
        assert db[EMISSIONS].count_documents({"tenant_id": "tenant-sales-atomic"}) == 1
        changed = payload.model_copy(update={"company_name": "Different"})
        with pytest.raises(api.HTTPException) as conflict:
            asyncio.run(api.intake_sales_lead_with_follow_up(
                changed, "atomic-request-key", context, context,
            ))
        assert conflict.value.status_code == 409
        assert db[LEADS].count_documents({"tenant_id": "tenant-sales-atomic"}) == 1
    finally:
        client.drop_database(database_name)
        client.close()


# ARTIFACT: tests/integration/test_sales_lead_follow_up_real_mongo.py
# VERSION: v1.4.0-P0-ATOMIC-SALES-INTAKE-REAL-MONGO
# AUTHORITY BOUNDARY: Synthetic source certificate only, not live sales session.
# TENANT POSTURE: Exact tenant+worker+lead and source work ledger.
# FAIL-CLOSED POSTURE: Unauthorized actor cannot materialize follow-up.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
