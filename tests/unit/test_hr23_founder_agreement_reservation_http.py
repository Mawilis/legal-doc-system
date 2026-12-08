"""TITLE: WILSY HR23 Finance Agreement Reservation HTTP Certification
VERSION: v1.1.0-HR23-SOURCE-FUNDING-WORK-CERT
AUTHORITY: Synthetic EOS Finance Controller / source / Mongo CAS harness.
EPITOME: Certify allocation budget/FTE encumbrance, replay and cancellation-only release.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr23_founder_agreement_reservation_http.py
COLLABORATION / OWNERSHIP: HR23 reservation API, HR18 allocations and FEI cancellation.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.1.0-HR23-SOURCE-FUNDING-WORK-CERT validates source-owned funding reserve/release tasks, exact revision, cancellation custody and principal separation.\nHISTORICAL CHANGELOG: v1.0.0-HR23-RESERVE-RELEASE-CERT covers funding race, replay, wrong
capacity, source tampering, release after cancellation and duplicate-denial.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic numbers, no real salary commitments.
TENANT BOUNDARY: Exact WILSY and current controller only.
AUTHORITY BOUNDARY: Tests cannot sign or admit.
FINANCIAL AUTHORITY BOUNDARY: Budget/FTE reservation only; Kennel EOS remains exclusive payment and settlement authority.
"""
from __future__ import annotations

from datetime import datetime, timezone, timedelta
from types import SimpleNamespace
from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from tools.eos.api import founder_agreement_reservation_router as subject
from tools.eos.api import founder_employment_agreement_router as agreements
from tools.eos.api import founder_employment_instruction_router as instructions

TENANT = subject.TENANT
FAG = "FAG-" + "A" * 32
FEI = "FEI-" + "B" * 32
REQ = "REQ-" + "C" * 24
OWNER = "owner-principal"
CONTROLLER = "finance-principal"
NOW = datetime.now(timezone.utc)
POLICY = "p" * 128


class Rows:
    """In-memory Mongo-style CAS support with exact predicates."""
    def __init__(self, rows=()):
        self.rows = [dict(row) for row in rows]
    def create_index(self, *args, **kwargs):
        return None
    def _matches(self, row, query):
        for key, condition in query.items():
            if isinstance(condition, dict) and "$gte" in condition:
                if row.get(key, float("-inf")) < condition["$gte"]:
                    return False
            elif row.get(key) != condition:
                return False
        return True
    def find_one(self, query, *args, session=None, **kwargs):
        return next((r for r in self.rows if self._matches(r, query)), None)
    def insert_one(self, row, *, session=None):
        self.rows.append(dict(row))
        return SimpleNamespace(inserted_id="synthetic")
    def find(self, query, projection=None, *, session=None):
        data = [dict(row) for row in self.rows if self._matches(row, query)]
        class Cursor:
            def __init__(self, values): self.values=values
            def sort(self, fields): return self
            def limit(self, size): self.values=self.values[:size]; return self
            def __iter__(self): return iter(self.values)
        return Cursor(data)
    def update_one(self, query, update, *, session=None):
        row = self.find_one(query, session=session)
        if row is None:
            return SimpleNamespace(modified_count=0)
        for key, value in update.get("$inc", {}).items():
            row[key] += value
        row.update(update.get("$set", {}))
        return SimpleNamespace(modified_count=1)


def harness(monkeypatch, *, tenant=TENANT, capacity="tenant_offer_finance_controller",
            allocation_minor=50000000, fte=1):
    """Inject a real agreement audit digest and isolated synthetic Finance ledger."""
    particulars = {
        "occupation": "Senior Architect",
        "remuneration_authority_reference": "ALLOC-001",
        "approved_policy_reference": POLICY,
    }
    review = {
        "state": "REVIEWED_NOT_RESERVED", "allocation_id": "ALLOC-001",
        "allocation_revision": 2, "policy_version": POLICY,
        "gross_monthly_minor": 250000,
        "annual_base_minor": 3000000, "annual_employer_cost_minor": 3200000,
        "reviewer_principal_id": CONTROLLER,
    }
    dossier = {
        "tenant_id": TENANT, "dossier_id": FAG, "principal_id": OWNER,
        "instruction_id": FEI, "instruction_revision": 1,
        "requisition_id": REQ, "revision": 2, "created_at": NOW,
        "updated_at": NOW, "particulars": particulars,
        "content_sha3_512": agreements._digest(particulars), "finance_review": review,
    }
    finance_hash = agreements._digest({
        "allocation_id": review["allocation_id"],
        "allocation_revision": review["allocation_revision"],
        "policy_version": review["policy_version"],
        "annual_base_minor": review["annual_base_minor"],
        "annual_employer_cost_minor": review["annual_employer_cost_minor"],
        "reviewer_principal_id": review["reviewer_principal_id"],
    })
    dossier_events = Rows([
        {"tenant_id": TENANT, "dossier_id": FAG, "instruction_id": FEI,
         "revision": 1, "event_type": "FOUNDER_AGREEMENT_DRAFT_RECORDED",
         "content_sha3_512": dossier["content_sha3_512"],
         "event_id": "E1", "actor_principal_id": OWNER},
        {"tenant_id": TENANT, "dossier_id": FAG, "instruction_id": FEI,
         "revision": 2, "previous_revision": 1,
         "event_type": "FOUNDER_AGREEMENT_FINANCE_TERMS_REVIEWED",
         "content_sha3_512": dossier["content_sha3_512"],
         "finance_review_digest": finance_hash, "event_id": "E2",
         "actor_principal_id": CONTROLLER},
    ])
    dossiers = Rows([dossier])
    allocations = Rows([{
        "tenant_id": TENANT, "allocation_id": "ALLOC-001",
        "requisition_id": REQ, "status": "APPROVED",
        "revision": 2, "available_minor": allocation_minor, "available_fte": fte,
        "valid_until": NOW + timedelta(days=60), "currency": "ZAR",
        "policy_version": POLICY, "decision_by_principal_id": CONTROLLER,
    }])
    reservations, events = Rows(), Rows()
    founder = Rows([{
        "tenant_id": TENANT, "principal_id": OWNER, "instruction_id": FEI,
        "status": "PREPARED_AGREEMENT_REQUIRED",
        "revision": 1, "link_id": "FAL-" + "D" * 32,
        "execution_id": "EXEC-" + "E" * 32, "command_fingerprint": "f" * 128,
    }])
    fei_events = Rows([{
        "tenant_id": TENANT, "instruction_id": FEI, "revision": 1,
        "event_type": "FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED",
        "actor_principal_id": OWNER, "command_fingerprint": "f" * 128,
        "link_id": founder.rows[0]["link_id"],
        "execution_id": founder.rows[0]["execution_id"],
    }])
    db = {agreements.DOSSIERS: dossiers,
          subject.finance_source.ALLOCATIONS: allocations}
    monkeypatch.setattr(subject, "_records", lambda: (db, reservations, events))
    monkeypatch.setattr(agreements, "_sources",
                        lambda: (object(), dossiers, dossier_events))
    monkeypatch.setattr(agreements, "_run", lambda client, work: work("SESSION"))
    monkeypatch.setattr(agreements, "_instruction", lambda *a, **k: True)
    monkeypatch.setattr(instructions, "_sources",
                        lambda: (object(), None, None, None, founder, fei_events))
    app = FastAPI()
    app.include_router(subject.router)
    context = SimpleNamespace(
        tenant_id=tenant, identity=SimpleNamespace(identity_id=CONTROLLER),
        decision=SimpleNamespace(business_role=capacity),
    )
    app.dependency_overrides[subject.finance_source._FINANCE_REVIEW] = lambda: context
    return TestClient(app), allocations, reservations, events, dossier_events, founder, fei_events


def reserve_body():
    return {
        "expected_dossier_revision": 2,
        "expected_allocation_revision": 2,
        "reason": "Independently reserve the budget and FTE for this source-verified agreement only.",
    }


def test_reserve_replay_and_ledger_cas(monkeypatch):
    api, allocations, records, events, _, _, _ = harness(monkeypatch)
    url = "/api/hr/founder/agreement-reservations/dossiers/" + FAG
    saved = api.post(url, json=reserve_body())
    assert saved.status_code == 201, saved.text
    row = saved.json()["record"]
    assert row["budget_reserved"] is True
    assert row["fte_reserved"] is True
    assert row["agreement_executed"] is False
    assert row["employee_admitted"] is False
    assert allocations.rows[0]["available_minor"] == 46800000
    assert allocations.rows[0]["available_fte"] == 0
    assert allocations.rows[0]["revision"] == 3
    assert len(records.rows) == len(events.rows) == 1
    replay = api.post(url, json=reserve_body())
    assert replay.status_code == 201 and replay.json()["replayed"] is True
    assert allocations.rows[0]["available_minor"] == 46800000
    assert api.get(url).json()["record"]["state"] == "RESERVED"
    assert api.post(url, json={**reserve_body(), "expected_allocation_revision": 3}).status_code == 409


def test_reservation_denied_without_funds_or_current_audit(monkeypatch):
    api, allocations, records, events, dossier_events, _, _ = harness(
        monkeypatch, allocation_minor=1000,
    )
    url = "/api/hr/founder/agreement-reservations/dossiers/" + FAG
    assert api.post(url, json=reserve_body()).status_code == 409
    assert len(records.rows) == len(events.rows) == 0
    assert allocations.rows[0]["available_minor"] == 1000
    allocations.rows[0]["available_minor"] = 50000000
    dossier_events.rows[0]["content_sha3_512"] = "0" * 128
    assert api.post(url, json=reserve_body()).status_code == 409
    assert allocations.rows[0]["available_minor"] == 50000000


def test_reservation_denies_wrong_capacity_and_cross_tenant(monkeypatch):
    api, _, _, _, _, _, _ = harness(monkeypatch, capacity="tenant_owner")
    url = "/api/hr/founder/agreement-reservations/dossiers/" + FAG
    assert api.post(url, json=reserve_body()).status_code == 403
    api, _, _, _, _, _, _ = harness(monkeypatch, tenant="OTHER")
    assert api.post(url, json=reserve_body()).status_code == 403
    assert api.get(url).status_code == 403


def test_release_requires_audited_cancellation_and_is_idempotent(monkeypatch):
    api, allocations, records, events, _, founder, fei_events = harness(monkeypatch)
    url = "/api/hr/founder/agreement-reservations/dossiers/" + FAG
    assert api.post(url, json=reserve_body()).status_code == 201
    body = {
        "expected_reservation_revision": 1,
        "expected_allocation_revision": 3,
        "expected_cancelled_instruction_revision": 2,
        "reason": "Release the exact cancelled FEI's reserved FTE and funding after audited authorization.",
    }
    assert api.post(url + "/release", json=body).status_code == 409
    founder.rows[0].update({
        "status": "CANCELLED", "revision": 2,
        "last_event_type": "FOUNDER_EMPLOYMENT_PREPARATION_CANCELLED",
    })
    fei_events.rows.append({
        "tenant_id": TENANT, "instruction_id": FEI,
        "revision": 2, "previous_revision": 1,
        "event_type": "FOUNDER_EMPLOYMENT_PREPARATION_CANCELLED",
        "actor_principal_id": OWNER,
        "link_id": founder.rows[0]["link_id"],
        "execution_id": founder.rows[0]["execution_id"],
    })
    released = api.post(url + "/release", json=body)
    assert released.status_code == 200, released.text
    assert released.json()["record"]["state"] == "RELEASED"
    assert released.json()["record"]["budget_reserved"] is False
    assert released.json()["record"]["employee_admitted"] is False
    assert allocations.rows[0]["available_fte"] == 1
    assert allocations.rows[0]["available_minor"] == 50000000
    assert len(events.rows) == 2 and records.rows[0]["revision"] == 2
    second = api.post(url + "/release", json=body)
    assert second.status_code == 200 and second.json()["replayed"] is True
    assert allocations.rows[0]["available_minor"] == 50000000



def test_funding_my_work_switches_exact_source_task_to_release_only_after_cancellation(monkeypatch):
    api, allocations, records, events, _, founder, fei_events = harness(monkeypatch)
    url="/api/hr/founder/agreement-reservations/dossiers/" + FAG
    first=subject._project_finance_my_work(
        tenant_id=TENANT, principal_id=CONTROLLER)
    assert len(first["items"]) == 1
    assert first["items"][0]["work_item_id"] == (
        "FOUNDER_AGREEMENT_FUNDING:" + FAG + ":RESERVE")
    assert first["items"][0]["revision"] == 2
    assert first["items"][0]["kind"] == "HR_FOUNDER_AGREEMENT_FUNDING_RESERVE"
    assert subject._project_finance_my_work(
        tenant_id=TENANT, principal_id=OWNER)["items"] == []
    assert api.post(url, json=reserve_body()).status_code == 201
    assert subject._project_finance_my_work(
        tenant_id=TENANT, principal_id=CONTROLLER)["items"] == []
    founder.rows[0].update({
        "status": "CANCELLED", "revision": 2,
        "last_event_type": "FOUNDER_EMPLOYMENT_PREPARATION_CANCELLED",
    })
    fei_events.rows.append({
        "tenant_id": TENANT, "instruction_id": FEI,
        "revision": 2, "previous_revision": 1,
        "event_type": "FOUNDER_EMPLOYMENT_PREPARATION_CANCELLED",
        "actor_principal_id": OWNER,
        "link_id": founder.rows[0]["link_id"],
        "execution_id": founder.rows[0]["execution_id"],
    })
    second=subject._project_finance_my_work(
        tenant_id=TENANT, principal_id=CONTROLLER)
    assert len(second["items"]) == 1
    assert second["items"][0]["kind"] == "HR_FOUNDER_AGREEMENT_FUNDING_RELEASE"
    assert second["items"][0]["work_item_id"] == (
        "FOUNDER_AGREEMENT_FUNDING:" + FAG + ":RELEASE")
    assert second["items"][0]["revision"] == 1
    assert api.post(url+"/release",json={
        "expected_reservation_revision":1,
        "expected_allocation_revision":3,
        "expected_cancelled_instruction_revision":2,
        "reason":"Reconcile cancelled Founder employment preparation against the held Finance allocation.",
    }).status_code == 200
    assert subject._project_finance_my_work(
        tenant_id=TENANT,principal_id=CONTROLLER)["items"] == []
    assert allocations.rows[0]["available_fte"] == 1


# ARTIFACT: tests/unit/test_hr23_founder_agreement_reservation_http.py
# VERSION: v1.1.0-HR23-SOURCE-FUNDING-WORK-CERT
# AUTHORITY BOUNDARY: Synthetic Finance Controller, never employee or payment.
# TENANT POSTURE: Deny foreign tenant, wrong capacity, tampered audit and replay.
# FAIL-CLOSED POSTURE: Missing funds/FEI cancellation event cannot refund.
# FINANCIAL EXECUTION AUTHORITY: No payment or settlement.
# END OF WILSY OS SOVEREIGN ARTIFACT
