"""TITLE: WILSY HR23 Founder Agreement Dossier HTTP Certification
VERSION: v1.6.1-MONGO-LEGACY-CUSTODY-FIXTURE-CERT
AUTHORITY: Synthetic exact Founder admission and transactional registry tests.
EPITOME: Verify BCEA particulars draft, immutable hash evidence, CAS and denial.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr23_founder_agreement_dossier_http.py
COLLABORATION / OWNERSHIP: Founder employment agreement router and HR17 source.
CERTIFICATION / UPDATE DATE: 2026-12-02
CHANGELOG: v1.6.1-MONGO-LEGACY-CUSTODY-FIXTURE-CERT teaches the synthetic Rows source to evaluate Mongo $in without relaxing immutable instruction identity checks.\nHISTORICAL CHANGELOG: v1.6.0-HR23-LEGAL-TEMPLATE-CASE-CERT verifies independent approved Legal template status in source-bound Founder readback without signature assumptions.\nHISTORICAL CHANGELOG: v1.5.0-HR23-FUNDING-CASE-PARITY-CERT verifies Founder funding source readback, protected draft amendment lock and reference truth without granting Finance writes.\nHISTORICAL CHANGELOG: v1.4.1-HR23-CANCELLED-FEI-TASK-ISOLATION-CERT verifies cancelled Founder instruction removes only its own Finance review task without suppressing other source work.\nHISTORICAL CHANGELOG: v1.4.0-HR23-FINANCE-WORK-TASK-LIFECYCLE-CERT proves audit-backed Finance My Work task appears before review, disappears after source-certified review and is rejected for tampering.\nHISTORICAL CHANGELOG: v1.3.0-HR23-FINANCE-COMPENSATION-REVIEW-CERT certifies the independent Controller's source-cost review and its exact ledger revision, explicit unreserved result, replay denial and draft amendment invalidation.\nHISTORICAL CHANGELOG: v1.2.1-HR23-IMMUTABLE-REVISION-CHAIN-CERT verifies intermediate dossier audit loss denies rather than validating only its terminal event.\nHISTORICAL CHANGELOG: v1.2.0-HR23-INSTRUCTION-DOSSIER-CASE-CERT asserts one exact FEI case status, authentic draft readback and tamper/stale denial across Headquarters.\nHISTORICAL CHANGELOG: v1.1.0-HR23-DOSSIER-FINANCE-READBACK-CERT binds the requisition into the draft dossier and independently tests Finance Controller source approval, mismatch and forbidden capacity.\nHISTORICAL CHANGELOG: v1.0.0-HR23-DOSSIER-MONGO-BOUNDARY-CERT establishes test-only
source-linked drafting, replay, revision drift, evidence tamper and IAM denials.
COMPLIANCE: AGENTS.md; POPIA section 19; BCEA section 29.
SECURITY / PRIVACY POSTURE: Synthetic references only, no real compensation.
TENANT BOUNDARY: Explicit tenant and current Owner context required.
AUTHORITY BOUNDARY: No signature or employee admission asserted.
FINANCIAL AUTHORITY BOUNDARY: No financial execution.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from tools.eos.api import founder_employment_agreement_router as agreement
from tools.eos.api import founder_employment_instruction_router as instruction

TENANT = agreement.TENANT
ACTOR = "test-founder"
FEI = "FEI-" + "A" * 32
LINK = "FAL-" + "B" * 32
EXEC = "EXEC-" + "C" * 32
NOW = datetime.now(timezone.utc)


class Rows:
    """Synthetic session-bound Mongo operations; no production collections."""
    def __init__(self, initial=()):
        self.rows = [dict(v) for v in initial]

    def find_one(self, query, *, session):
        """Match exact values and Mongo's $in operator for legacy creation custody.

        A missing stored revision is treated as null only for the explicit
        $in predicate; all other immutable identity fields still match exactly.
        """
        def matches(row):
            for field, expected in query.items():
                if isinstance(expected, dict) and set(expected) == {"$in"}:
                    if row.get(field) not in expected["$in"]:
                        return False
                elif row.get(field) != expected:
                    return False
            return True
        return next((row for row in self.rows if matches(row)), None)

    def insert_one(self, value, *, session):
        self.rows.append(dict(value))
        return SimpleNamespace(inserted_id="test")
    def find(self, query, projection, *, session):
        rows=[dict(v) for v in self.rows if all(v.get(k)==x for k,x in query.items())]
        class Cursor:
            def __init__(self, values): self.values=values
            def sort(self, fields): return self
            def limit(self, number): self.values=self.values[:number]; return self
            def __iter__(self): return iter(self.values)
        return Cursor(rows)

    def update_one(self, query, value, *, session):
        row = self.find_one(query, session=session)
        if row is None:
            return SimpleNamespace(modified_count=0)
        row.update(value["$set"])
        return SimpleNamespace(modified_count=1)

    def create_index(self, *args, **kwargs):
        return None


def harness(monkeypatch, *, tenant=TENANT, role="tenant_owner", actor=ACTOR):
    """Override only synthetic dependencies; retain production admission logic."""
    app = FastAPI()
    app.include_router(agreement.router)
    ctx = SimpleNamespace(
        tenant_id=tenant, identity=SimpleNamespace(identity_id=actor),
        decision=SimpleNamespace(business_role=role),
    )
    for dependency in (agreement.link_source._ORG_READ,
                       agreement.link_source._HC_READ,
                       agreement.link_source._ORG_DECIDE,
                       agreement.link_source._HC_DECIDE):
        app.dependency_overrides[dependency] = lambda: ctx
    dossiers, events = Rows(), Rows()
    instruction_rows = Rows([{
        "tenant_id": TENANT, "principal_id": ACTOR,
        "instruction_id": FEI, "link_id": LINK,
        "requisition_id": "REQ-" + "E" * 24,
        "execution_id": EXEC, "revision": 1,
        "command_fingerprint": "d" * 128,
        "created_at": NOW, "status": "PREPARED_AGREEMENT_REQUIRED",
    }])
    instruction_events = Rows([{
        "tenant_id": TENANT, "instruction_id": FEI, "link_id": LINK,
        "execution_id": EXEC, "revision": 1,
        "actor_principal_id": ACTOR, "command_fingerprint": "d" * 128,
        "event_type": "FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED",
    }])
    monkeypatch.setattr(agreement, "_sources", lambda: (object(), dossiers, events))
    monkeypatch.setattr(agreement, "_run", lambda client, fn: fn("TEST_TRANSACTION"))
    monkeypatch.setattr(agreement, "_funding_state", lambda row, session: False)
    monkeypatch.setattr(agreement, "_legal_state", lambda row, session: False)
    monkeypatch.setattr(agreement, "_require_canonical_founder_designation",
                        lambda **kwargs: None)
    monkeypatch.setattr(instruction, "_sources", lambda: (
        object(), object(), object(), object(), instruction_rows, instruction_events,
    ))
    monkeypatch.setattr(instruction, "_current_link",
                        lambda **kwargs: {"link_id": LINK})
    return TestClient(app), dossiers, events, instruction_rows, instruction_events


def particulars():
    return {
        "employer_legal_name": "Wilsy (Pty) Ltd",
        "workplace": "Johannesburg, Gauteng, South Africa",
        "occupation": "Senior Architect",
        "role_description_reference": "ROLE-SENIOR-ARCHITECT-1",
        "work_days": "Monday through Friday",
        "ordinary_hours_per_week": 40,
        "remuneration_period": "MONTHLY",
        "remuneration_authority_reference": "FINANCE-ALLOCATION-UNVERIFIED",
        "approved_policy_reference": "COMPENSATION-POLICY-UNVERIFIED",
        "leave_policy_reference": "LEAVE-POLICY-UNVERIFIED",
        "notice_policy_reference": "NOTICE-POLICY-UNVERIFIED",
        "deductions_policy_reference": "DEDUCTIONS-POLICY-UNVERIFIED",
        "legal_template_reference": "SA-BCEA-LEGAL-TEMPLATE-UNVERIFIED",
        "bargaining_council_basis": "Requires independent statutory review",
        "other_documents_reference": "EMPLOYMENT-ANNEXURES-UNVERIFIED",
    }


def draft():
    return {
        "instruction_id": FEI, "expected_instruction_revision": 1,
        "particulars": particulars(), "founder_acknowledged": True,
        "reason": "Prepare this draft only; obtain independent Finance and legal verification before any contract execution.",
    }


def test_dossier_creation_exact_audit_and_authority_gaps(monkeypatch):
    client, dossiers, events, _, _ = harness(monkeypatch)
    route = "/api/hr/founder/employment-agreements/drafts"
    headers = {"Idempotency-Key": "synthetic-agreement-custody-001"}
    response = client.post(route, json=draft(), headers=headers)
    assert response.status_code == 201, response.text
    row = response.json()["record"]
    assert row["dossier_id"].startswith("FAG-")
    assert row["instruction_id"] == FEI and row["revision"] == 1
    assert row["status"] == "DRAFT_REQUIRES_INDEPENDENT_VERIFICATION"
    assert row["agreement_executed"] is False
    assert row["employer_signature_verified"] is False
    assert row["employee_signature_verified"] is False
    assert row["employee_admitted"] is False
    assert row["legal_template_approved"] is False
    assert row["compensation_authorized"] is False
    assert len(events.rows) == 1 and len(dossiers.rows) == 1
    assert events.rows[0]["content_sha3_512"] == row["content_sha3_512"]
    assert len(row["content_sha3_512"]) == 128
    assert client.post(route, json=draft(), headers=headers).json()["replayed"] is True
    assert len(events.rows) == 1
    assert client.get(route + "/" + row["dossier_id"]).status_code == 200
    assert "FINANCE-ALLOCATION-UNVERIFIED" not in response.text


def test_dossier_cas_revision_and_tamper_denial(monkeypatch):
    client, dossiers, events, _, _ = harness(monkeypatch)
    headers = {"Idempotency-Key": "synthetic-agreement-custody-002"}
    record = client.post("/api/hr/founder/employment-agreements/drafts",
                         json=draft(), headers=headers).json()["record"]
    route = "/api/hr/founder/employment-agreements/drafts/" + record["dossier_id"]
    change = {
        "expected_revision": 1, "expected_instruction_revision": 1,
        "particulars": {**particulars(), "workplace": "Pretoria, Gauteng, South Africa"},
        "founder_acknowledged": True,
        "reason": "The requested working location has changed; legal verification must run again before any signature.",
    }
    updated = client.put(route, json=change)
    assert updated.status_code == 200, updated.text
    assert updated.json()["record"]["revision"] == 2
    assert len(events.rows) == 2
    assert client.put(route, json=change).status_code == 409
    events.rows[-1]["content_sha3_512"] = "0" * 128
    assert client.get(route).status_code == 409
    assert dossiers.rows[0]["revision"] == 2


def test_dossier_rejects_stale_instruction_missing_audit_and_foreign_scope(monkeypatch):
    client, dossiers, events, source, audit = harness(monkeypatch)
    endpoint = "/api/hr/founder/employment-agreements/drafts"
    source.rows[0]["revision"] = 2
    assert client.post(endpoint, json=draft(),
        headers={"Idempotency-Key": "synthetic-agreement-custody-003"}).status_code == 409
    source.rows[0]["revision"] = 1
    audit.rows.clear()
    assert client.post(endpoint, json=draft(),
        headers={"Idempotency-Key": "synthetic-agreement-custody-003"}).status_code == 409
    assert dossiers.rows == [] and events.rows == []

    foreign, _, _, _, _ = harness(monkeypatch, tenant="FOREIGN-TENANT")
    assert foreign.post(endpoint, json=draft(),
        headers={"Idempotency-Key": "synthetic-agreement-custody-004"}).status_code == 403
    assert foreign.get(endpoint + "/FAG-" + "A" * 32).status_code == 403


def test_dossier_rejects_unacknowledged_and_unknown_extra_fields(monkeypatch):
    client, dossiers, events, _, _ = harness(monkeypatch)
    endpoint = "/api/hr/founder/employment-agreements/drafts"
    assert client.post(endpoint, json={**draft(), "founder_acknowledged": False},
        headers={"Idempotency-Key": "synthetic-agreement-custody-005"}).status_code == 422
    assert client.post(endpoint, json={**draft(), "employee_admitted": True},
        headers={"Idempotency-Key": "synthetic-agreement-custody-005"}).status_code == 422
    assert client.post(endpoint, json={**draft(), "particulars": {
        **particulars(), "occupation": "Director"}},
        headers={"Idempotency-Key": "synthetic-agreement-custody-005"}).status_code == 422
    assert dossiers.rows == [] and events.rows == []



def test_finance_readback_requires_independent_source_and_blocks_contract(monkeypatch):
    client, dossiers, events, _, _ = harness(monkeypatch)
    created = client.post("/api/hr/founder/employment-agreements/drafts",
        json=draft(), headers={"Idempotency-Key": "synthetic-agreement-finance-001"})
    assert created.status_code == 201, created.text
    id = created.json()["record"]["dossier_id"]
    finance_context = SimpleNamespace(
        tenant_id=TENANT, identity=SimpleNamespace(identity_id="independent-finance"),
        decision=SimpleNamespace(business_role="tenant_offer_finance_controller"),
    )
    client.app.dependency_overrides[agreement.finance_source._FINANCE_REVIEW] = lambda: finance_context
    class FinanceDB:
        def __getitem__(self, name):
            assert name == agreement.finance_source.ALLOCATIONS
            return Rows([{
                "tenant_id": TENANT,
                "allocation_id": particulars()["remuneration_authority_reference"],
                "requisition_id": "REQ-" + "E" * 24, "status": "APPROVED",
                "policy_version": particulars()["approved_policy_reference"],
                "currency": "ZAR", "decision_by_principal_id": "independent-finance",
                "revision": 2, "available_fte": 1, "available_minor": 100,
                "valid_until": NOW + timedelta(days=90),
            }])
    monkeypatch.setattr(agreement, "get_database", lambda: FinanceDB())
    route = "/api/hr/founder/employment-agreements/drafts/" + id + "/finance-readiness"
    verified = client.get(route)
    assert verified.status_code == 200, verified.text
    assert verified.json()["approved_allocation_verified"] is True
    assert verified.json()["salary_affordability_verified"] is False
    assert verified.json()["agreement_executed"] is False
    finance_context.decision.business_role = "tenant_owner"
    assert client.get(route).status_code == 403



def test_instruction_case_reconciles_missing_then_persisted_dossier(monkeypatch):
    client, dossiers, events, instruction_rows, _ = harness(monkeypatch)
    route = "/api/hr/founder/employment-agreements/instructions/" + FEI + "/dossier"
    absent = client.get(route)
    assert absent.status_code == 200, absent.text
    case = absent.json()["case"]
    assert case["instruction_id"] == FEI
    assert case["instruction_revision"] == 1
    assert case["status"] == "DRAFT_NOT_PREPARED"
    assert case["dossier"] is None
    assert case["agreement_executed"] is False
    created = client.post("/api/hr/founder/employment-agreements/drafts",
        json=draft(), headers={"Idempotency-Key": "synthetic-agreement-case-001"})
    assert created.status_code == 201, created.text
    returned = client.get(route)
    assert returned.status_code == 200, returned.text
    case = returned.json()["case"]
    assert case["dossier"]["dossier_id"] == created.json()["record"]["dossier_id"]
    assert case["status"] == "DRAFT_REQUIRES_INDEPENDENT_VERIFICATION"
    assert case["dossier"]["employee_admitted"] is False
    events.rows.clear()
    assert client.get(route).status_code == 409
    assert len(dossiers.rows) == 1


def test_instruction_case_rejects_stale_source_revision(monkeypatch):
    client, _, _, instruction_rows, _ = harness(monkeypatch)
    created = client.post("/api/hr/founder/employment-agreements/drafts",
        json=draft(), headers={"Idempotency-Key": "synthetic-agreement-case-002"})
    assert created.status_code == 201, created.text
    instruction_rows.rows[0]["revision"] = 2
    route = "/api/hr/founder/employment-agreements/instructions/" + FEI + "/dossier"
    assert client.get(route).status_code == 409


def test_dossier_audit_rejects_missing_first_event_after_valid_revision(monkeypatch):
    client, _, events, _, _ = harness(monkeypatch)
    created = client.post("/api/hr/founder/employment-agreements/drafts",
        json=draft(), headers={"Idempotency-Key": "synthetic-agreement-chain-001"})
    assert created.status_code == 201, created.text
    route = "/api/hr/founder/employment-agreements/drafts/" + created.json()["record"]["dossier_id"]
    changed = client.put(route, json={
        "expected_revision": 1, "expected_instruction_revision": 1,
        "particulars": {**particulars(), "work_days": "Tuesday to Saturday"},
        "founder_acknowledged": True,
        "reason": "Update the proposed roster before legal and Finance approval.",
    })
    assert changed.status_code == 200, changed.text
    assert len(events.rows) == 2
    events.rows.pop(0)
    assert client.get(route).status_code == 409


def test_finance_controller_records_policy_cost_without_budget_reservation(monkeypatch):
    client, dossiers, events, _, _ = harness(monkeypatch)
    submitted = client.post("/api/hr/founder/employment-agreements/drafts",
        json=draft(), headers={"Idempotency-Key": "synthetic-agreement-pay-001"})
    assert submitted.status_code == 201, submitted.text
    id = submitted.json()["record"]["dossier_id"]
    reviewer = SimpleNamespace(
        tenant_id=TENANT, identity=SimpleNamespace(identity_id="independent-controller"),
        decision=SimpleNamespace(business_role="tenant_offer_finance_controller"),
    )
    client.app.dependency_overrides[agreement.finance_source._FINANCE_REVIEW] = lambda: reviewer
    allocation = {
        "tenant_id": TENANT, "requisition_id": "REQ-" + "E" * 24,
        "allocation_id": particulars()["remuneration_authority_reference"],
        "status": "APPROVED", "revision": 2,
        "policy_version": particulars()["approved_policy_reference"],
        "currency": "ZAR", "decision_by_principal_id": "independent-controller",
        "available_fte": 1, "available_minor": 100000000,
        "valid_until": NOW + timedelta(days=90),
        "compensation_policy": {
            "base_annual_min_minor": 4000000,
            "base_annual_max_minor": 10000000,
            "annual_allowances_minor": 0, "annual_benefits_minor": 0,
            "one_time_hiring_minor": 0, "employer_contributions_bps": 0,
        },
    }
    class FinanceDB:
        def __getitem__(self, collection):
            assert collection == agreement.finance_source.ALLOCATIONS
            return Rows([allocation])
    monkeypatch.setattr(agreement, "get_database", lambda: FinanceDB())
    route = "/api/hr/founder/employment-agreements/drafts/" + id
    body = {
        "expected_revision": 1, "expected_allocation_revision": 2,
        "gross_compensation_minor": 500000,
        "reason": "Finance independently confirms a proposed salary inside this approved policy; no funds are reserved.",
    }
    response = client.post(route + "/finance-review", json=body)
    assert response.status_code == 200, response.text
    value = response.json()
    assert value["finance_review_recorded"] is True
    assert value["budget_reserved"] is False
    assert value["agreement_executed"] is False
    assert value["dossier_revision"] == 2
    assert len(events.rows) == 2
    assert dossiers.rows[0]["finance_review"]["annual_base_minor"] == 6000000
    assert dossiers.rows[0]["finance_review"]["state"] == "REVIEWED_NOT_RESERVED"
    assert client.post(route + "/finance-review", json=body).status_code == 409
    read = client.get(route)
    assert read.status_code == 200, read.text
    assert read.json()["record"]["finance_terms_review_recorded"] is True
    assert read.json()["record"]["compensation_authorized"] is False
    amended = client.put(route, json={
        "expected_revision": 2, "expected_instruction_revision": 1,
        "particulars": {**particulars(), "work_days": "Tuesday to Saturday"},
        "founder_acknowledged": True,
        "reason": "Changing the schedule invalidates the earlier independent Finance review and requires fresh approval.",
    })
    # Founder authority is unchanged by the Finance Controller dependency.
    assert amended.status_code == 200, amended.text
    assert dossiers.rows[0].get("finance_review") is None
    assert client.get(route).json()["record"]["finance_terms_review_recorded"] is False


def test_finance_controller_denies_out_of_band_proposal(monkeypatch):
    client, dossiers, events, _, _ = harness(monkeypatch)
    created = client.post("/api/hr/founder/employment-agreements/drafts",
        json=draft(), headers={"Idempotency-Key": "synthetic-agreement-pay-002"})
    assert created.status_code == 201
    id = created.json()["record"]["dossier_id"]
    reviewer = SimpleNamespace(
        tenant_id=TENANT, identity=SimpleNamespace(identity_id="independent-controller"),
        decision=SimpleNamespace(business_role="tenant_offer_finance_controller"),
    )
    client.app.dependency_overrides[agreement.finance_source._FINANCE_REVIEW] = lambda: reviewer
    class FinanceDB:
        def __getitem__(self, collection):
            return Rows([{
                "tenant_id": TENANT,
                "allocation_id": particulars()["remuneration_authority_reference"],
                "requisition_id": "REQ-" + "E" * 24, "status": "APPROVED",
                "revision": 2, "policy_version": particulars()["approved_policy_reference"],
                "currency": "ZAR",
                "decision_by_principal_id": "independent-controller",
                "available_minor": 100000000, "available_fte": 1,
                "valid_until": NOW + timedelta(days=90),
                "compensation_policy": {
                    "base_annual_min_minor": 4000000, "base_annual_max_minor": 10000000,
                    "annual_allowances_minor": 0, "annual_benefits_minor": 0,
                    "one_time_hiring_minor": 0, "employer_contributions_bps": 0,
                },
            }])
    monkeypatch.setattr(agreement, "get_database", lambda: FinanceDB())
    endpoint = "/api/hr/founder/employment-agreements/drafts/" + id + "/finance-review"
    result = client.post(endpoint, json={
        "expected_revision": 1, "expected_allocation_revision": 2,
        "gross_compensation_minor": 10000000,
        "reason": "This proposed amount exceeds the approved compensation band and must be denied.",
    })
    assert result.status_code == 409, result.text
    assert len(events.rows) == 1
    assert dossiers.rows[0]["revision"] == 1



def test_finance_work_source_task_has_exact_revision_and_audit(monkeypatch):
    client, dossiers, events, _, _ = harness(monkeypatch)
    created = client.post("/api/hr/founder/employment-agreements/drafts",
        json=draft(), headers={"Idempotency-Key": "synthetic-agreement-finance-task-001"})
    assert created.status_code == 201, created.text
    id = created.json()["record"]["dossier_id"]
    source = agreement._project_finance_my_work(
        tenant_id=TENANT, principal_id="independent-controller",
    )
    assert len(source["items"]) == 1
    task = source["items"][0]
    assert task["work_item_id"] == "FOUNDER_AGREEMENT_FINANCE:" + id + ":REVIEW"
    assert task["kind"] == "HR_FOUNDER_AGREEMENT_FINANCE_REVIEW"
    assert task["revision"] == 1
    assert task["owner_principal_id"] == "independent-controller"
    assert task["audience_evidence"]["source_revision"] == 1
    assert source["tenant_id"] == TENANT
    assert agreement._project_finance_my_work(
        tenant_id=TENANT, principal_id=ACTOR)["items"] == []
    with pytest.raises(agreement.HTTPException) as error:
        agreement._project_finance_my_work(
            tenant_id="FOREIGN", principal_id="independent-controller")
    assert error.value.status_code == 403
    events.rows[0]["content_sha3_512"] = "0" * 128
    with pytest.raises(agreement.HTTPException) as error:
        agreement._project_finance_my_work(
            tenant_id=TENANT, principal_id="independent-controller")
    assert error.value.status_code == 409


def test_cancelled_founder_instruction_omits_finance_review_without_false_completion(monkeypatch):
    client, dossiers, events, instructions, _ = harness(monkeypatch)
    created = client.post("/api/hr/founder/employment-agreements/drafts",
        json=draft(), headers={"Idempotency-Key": "synthetic-agreement-finance-cancel-001"})
    assert created.status_code == 201, created.text
    assert len(agreement._project_finance_my_work(
        tenant_id=TENANT, principal_id="independent-controller")["items"]) == 1
    instructions.rows[0]["status"] = "CANCELLED"
    assert agreement._project_finance_my_work(
        tenant_id=TENANT, principal_id="independent-controller")["items"] == []
    assert len(dossiers.rows) == 1 and len(events.rows) == 1
    assert dossiers.rows[0].get("finance_review") is None



def test_funded_agreement_refuses_source_draft_amendment(monkeypatch):
    client, dossiers, events, _, _ = harness(monkeypatch)
    created = client.post("/api/hr/founder/employment-agreements/drafts",
        json=draft(), headers={"Idempotency-Key": "synthetic-agreement-funded-001"})
    assert created.status_code == 201, created.text
    dossier_id = created.json()["record"]["dossier_id"]
    monkeypatch.setattr(agreement, "_funding_state", lambda row, session: True)
    read = client.get("/api/hr/founder/employment-agreements/drafts/" + dossier_id)
    assert read.status_code == 200, read.text
    assert read.json()["record"]["finance_reserved"] is True
    url = "/api/hr/founder/employment-agreements/drafts/" + dossier_id
    changed = client.put(url, json={
        "expected_revision": 1, "expected_instruction_revision": 1,
        "particulars": {**particulars(), "workplace": "Pretoria, South Africa"},
        "founder_acknowledged": True,
        "reason": "A reserved contract cannot be altered without independent Finance reconciliation and release.",
    })
    assert changed.status_code == 409
    assert changed.json()["detail"] == "HR23_AGREEMENT_DRAFT_LOCKED_BY_FUNDING"
    assert dossiers.rows[0]["revision"] == 1
    assert len(events.rows) == 1



def test_approved_legal_template_readback_does_not_claim_signature(monkeypatch):
    client, _, _, _, _ = harness(monkeypatch)
    created=client.post("/api/hr/founder/employment-agreements/drafts",
        json=draft(), headers={"Idempotency-Key":"synthetic-agreement-legal-001"})
    assert created.status_code==201,created.text
    dossier_id=created.json()["record"]["dossier_id"]
    monkeypatch.setattr(agreement, "_legal_state", lambda row, session: True)
    read=client.get("/api/hr/founder/employment-agreements/drafts/"+dossier_id)
    assert read.status_code==200,read.text
    row=read.json()["record"]
    assert row["legal_template_approved"] is True
    assert row["agreement_executed"] is False
    assert row["employer_signature_verified"] is False
    assert row["employee_signature_verified"] is False
    assert row["employee_admitted"] is False


# ARTIFACT: tests/unit/test_hr23_founder_agreement_dossier_http.py
# VERSION: v1.6.1-MONGO-LEGACY-CUSTODY-FIXTURE-CERT
# AUTHORITY BOUNDARY: Synthetic drafting only; no signature or admission.
# TENANT POSTURE: Explicit exact test-only canonical Founder.
# FAIL-CLOSED POSTURE: Tampered audit and stale sources are rejected.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
