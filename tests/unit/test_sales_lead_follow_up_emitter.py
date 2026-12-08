"""TITLE: WILSY OS Sales Lead Source-Owned Daily Work Emission Certification
VERSION: v1.3.2-P0-EMITTER-CERT-SEAL-ALIGNMENT
AUTHORITY: Synthetic CRM Lead domain and existing source work service.
EPITOME: Exact owner and tenant, domain-event provenance, once-only replay,
         persisted work and source completion coordinates.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_sales_lead_follow_up_emitter.py
COLLABORATION / OWNERSHIP: CRM Lead registry and commercial work service.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.3.2-P0-EMITTER-CERT-SEAL-ALIGNMENT aligns the terminal sovereign seal with current adversarial replay tests without removing or changing coverage.
HISTORICAL CHANGELOG: v1.3.1-P0-MONGO-UTC-REPLAY-CERT verifies canonical UTC BSON-naive timestamp replay preserves one task and source evidence.
HISTORICAL CHANGELOG: v1.3.0-P0-SALES-REPLAY-PROVENANCE-NEGATIVE-CERT covers five altered persisted emission source fields and insists no duplicate task is created.
HISTORICAL CHANGELOG: v1.2.0-P0-SALES-IMMUTABLE-COMPLETION-CUSTODY-CERT denies status-only completion without source event, verifies exact actor/time/before-after and SHA3-512; tampering fails closed.
HISTORICAL CHANGELOG: v1.1.0-P0-SALES-LEAD-READBACK-OWNERSHIP-CERT verifies post-refresh completed work readback, no work on GET and revoked/former owner privacy after reassignment.
HISTORICAL CHANGELOG: v1.0.0-P0-SALES-LEAD-TO-MY-WORK-UNIT proves no fabricated lead,
           duplicate, incorrect owner, or unscheduled seller task.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque identities; no customer contact data.
TENANT BOUNDARY: Exact lead tenant and current owner.
AUTHORITY BOUNDARY: Unit test expects independent HTTP IAM and entitlement.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from hashlib import sha3_512
import json
from types import SimpleNamespace

import pytest

from tools.eos.crm.domain.crm_lead import CrmLeadStatus, CrmLeadPriority
from tools.eos.crm.service.sales_lead_follow_up_emitter import (
    SOURCE_EVENT, WORK_TYPE, SalesLeadWorkEmissionDenied,
    emit_sales_lead_follow_up, read_sales_lead_follow_up,
)

NOW = datetime(2026, 12, 4, 12, tzinfo=timezone.utc)


class LeadRegistry:
    def __init__(self, row):
        self.row = row
        self.calls = []

    def get(self, *, tenant_id, lead_id, session):
        self.calls.append((tenant_id, lead_id, session))
        return self.row


class Emissions:
    def __init__(self):
        self.rows = []

    def find_one(self, query, *, session):
        return next((row for row in self.rows if all(
            row.get(k) == v for k, v in query.items()
        )), None)

    def insert_one(self, row, *, session):
        self.rows.append(row)


class Work:
    def __init__(self):
        self.created = []
        self.stored = {}

    def create(self, **kwargs):
        self.created.append(kwargs)
        item = SimpleNamespace(
            work_item_id="owk_actual-source-record",
            tenant_id=kwargs["tenant_id"],
            owner_principal_id=kwargs["principal_id"],
            source_type=kwargs["source_type"], source_id=kwargs["source_id"],
            status=SimpleNamespace(value="OPEN"),
            completed_at=None, completion_note=None,
        )
        self.stored[item.work_item_id] = item
        return item

    def read_work_item(self, *, tenant_id, work_item_id, session):
        return self.stored[work_item_id]


def setup():
    lead = SimpleNamespace(
        tenant_id="tenant-A", lead_id="lead-A", owner_id="worker-A",
        status=CrmLeadStatus.NEW, priority=CrmLeadPriority.HIGH,
        due_at=NOW + timedelta(days=1), created_at=NOW - timedelta(hours=1),
    )
    return LeadRegistry(lead), Work(), Emissions()


def emit(lead, work, emissions, **overrides):
    params = dict(
        tenant_id="tenant-A", actor_principal_id="worker-A",
        lead_id="lead-A", lead_registry=lead, work_service=work,
        emissions=emissions, session=object(), observed_at=NOW,
    )
    params.update(overrides)
    return emit_sales_lead_follow_up(**params)


def test_real_source_lead_emits_one_owner_follow_up_with_durable_lineage():
    leads, work, emissions = setup()
    first = emit(leads, work, emissions)
    assert first["work_type"] == WORK_TYPE
    assert first["source_event"] == SOURCE_EVENT
    assert first["work_item_id"] == "owk_actual-source-record"
    assert first["owner_principal_id"] == "worker-A"
    assert first["replayed"] is False
    assert len(emissions.rows) == len(work.created) == 1
    assert work.created[0]["source_type"] == "CRM_LEAD"
    assert work.created[0]["source_id"] == "lead-A"
    assert work.created[0]["principal_id"] == "worker-A"
    assert work.created[0]["kind"].value == "FOLLOW_UP"
    again = emit(leads, work, emissions)
    assert again["replayed"] is True
    assert again["work_item_id"] == first["work_item_id"]
    assert len(work.created) == len(emissions.rows) == 1


@pytest.mark.parametrize("change,reason", [
    ({"owner_id": "other-worker"}, "SALES_LEAD_NOT_CURRENT_OWNER"),
    ({"status": CrmLeadStatus.CONTACTED}, "SALES_LEAD_FOLLOW_UP_NOT_ACTIONABLE"),
    ({"due_at": None}, "SALES_LEAD_DUE_DATE_REQUIRED"),
    ({"tenant_id": "foreign-tenant"}, "SALES_LEAD_SOURCE_MISMATCH"),
    ({"lead_id": "different-lead"}, "SALES_LEAD_SOURCE_MISMATCH"),
])
def test_no_synthetic_owner_or_nonactionable_lead_emission(change, reason):
    leads, work, emissions = setup()
    for k, v in change.items():
        setattr(leads.row, k, v)
    with pytest.raises(SalesLeadWorkEmissionDenied, match=reason):
        emit(leads, work, emissions)
    assert work.created == []
    assert emissions.rows == []


def test_replay_detects_source_work_owner_or_coordinate_divergence():
    leads, work, emissions = setup()
    emit(leads, work, emissions)
    work.stored["owk_actual-source-record"].source_id = "another-lead"
    with pytest.raises(SalesLeadWorkEmissionDenied,
                       match="SALES_LEAD_WORK_SOURCE_DIVERGED"):
        emit(leads, work, emissions)
    assert len(work.created) == 1



@pytest.mark.parametrize("field,invalid", [
    ("schema", "WRONG-SCHEMA"),
    ("source_verified", False),
    ("source_event", "CRM_LEAD_UPDATED"),
    ("source_occurred_at", NOW + timedelta(minutes=5)),
    ("source_status", "CONTACTED"),
])
def test_replay_refuses_tampered_source_emission_provenance(field, invalid):
    leads, work, emissions = setup()
    emit(leads, work, emissions)
    emissions.rows[0][field] = invalid
    with pytest.raises(
        SalesLeadWorkEmissionDenied, match="SALES_LEAD_EMISSION_CONFLICT"
    ):
        emit(leads, work, emissions)
    assert len(work.created) == len(emissions.rows) == 1



def test_replay_accepts_exact_mongo_utc_naive_bson_datetime():
    leads, work, emissions = setup()
    first = emit(leads, work, emissions)
    emissions.rows[0]["source_occurred_at"] = leads.row.created_at.replace(
        tzinfo=None
    )
    replay = emit(leads, work, emissions)
    assert replay["replayed"] is True
    assert replay["work_item_id"] == first["work_item_id"]
    assert len(work.created) == len(emissions.rows) == 1


def test_readback_reconciles_actual_completed_source_without_creating_work():
    leads, work, emissions = setup()
    created = emit(leads, work, emissions)
    params = dict(
        tenant_id="tenant-A", actor_principal_id="worker-A",
        lead_id="lead-A", lead_registry=leads, work_service=work,
        emissions=emissions, session=object(),
    )
    read = read_sales_lead_follow_up(**params)
    assert read["work_item_id"] == created["work_item_id"]
    assert read["work_status"] == "OPEN"
    assert len(work.created) == 1
    work.stored[created["work_item_id"]].status = SimpleNamespace(value="COMPLETED")
    work.stored[created["work_item_id"]].completed_at = NOW
    work.stored[created["work_item_id"]].completion_note = "Recorded result"
    item = work.stored[created["work_item_id"]]
    item.to_dict = lambda: {
        "status": "COMPLETED", "work_item_id": item.work_item_id,
        "tenant_id": "tenant-A", "owner_principal_id": "worker-A",
        "source_type": "CRM_LEAD", "source_id": "lead-A",
    }
    command = {
        "operation": "COMPLETE", "tenant_id": "tenant-A",
        "work_item_id": item.work_item_id, "actor_principal_id": "worker-A",
        "completion_note": item.completion_note,
    }
    digest = sha3_512(json.dumps(
        command, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")).hexdigest()
    audit = {
        "operation": "COMPLETE", "actor_principal_id": "worker-A",
        "recorded_at": NOW.isoformat(), "fingerprint": digest,
        "before": {"status": "OPEN", "tenant_id": "tenant-A",
                   "work_item_id": item.work_item_id,
                   "owner_principal_id": "worker-A"},
        "after": item.to_dict(),
    }
    events = SimpleNamespace(find_one=lambda query, session: audit)
    with pytest.raises(SalesLeadWorkEmissionDenied,
                       match="SALES_COMPLETION_AUDIT_UNAVAILABLE"):
        read_sales_lead_follow_up(**params)
    read = read_sales_lead_follow_up(**params, completion_events=events)
    assert read["completion_audit_verified"] is True
    assert read["completion_audit_fingerprint"] == digest
    audit["fingerprint"] = "b" * 128
    with pytest.raises(SalesLeadWorkEmissionDenied,
                       match="SALES_COMPLETION_AUDIT_DRIFT"):
        read_sales_lead_follow_up(**params, completion_events=events)
    audit["fingerprint"] = digest
    read = read_sales_lead_follow_up(**params, completion_events=events)
    assert read["work_status"] == "COMPLETED"
    assert read["completion_note_present"] is True
    assert len(work.created) == 1


def test_former_assignee_cannot_read_reassigned_task_source():
    leads, work, emissions = setup()
    emit(leads, work, emissions)
    work.stored["owk_actual-source-record"].owner_principal_id = "worker-B"
    with pytest.raises(SalesLeadWorkEmissionDenied,
                       match="SALES_LEAD_WORK_NOT_OWNED"):
        read_sales_lead_follow_up(
            tenant_id="tenant-A", actor_principal_id="worker-A",
            lead_id="lead-A", lead_registry=leads, work_service=work,
            emissions=emissions, session=object(),
        )


def test_actor_can_never_select_another_principal():
    leads, work, emissions = setup()
    with pytest.raises(SalesLeadWorkEmissionDenied,
                       match="SALES_LEAD_NOT_CURRENT_OWNER"):
        emit(leads, work, emissions, actor_principal_id="other-worker")
    assert emissions.rows == []


# ARTIFACT: tests/unit/test_sales_lead_follow_up_emitter.py
# VERSION: v1.3.2-P0-EMITTER-CERT-SEAL-ALIGNMENT
# AUTHORITY BOUNDARY: Synthetic test; not real authenticated production task.
# TENANT POSTURE: Exact source owner, lead and tenant.
# FAIL-CLOSED POSTURE: No source, consent assumptions, guessed actor or task.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
