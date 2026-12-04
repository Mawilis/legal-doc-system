"""TITLE: WILSY HR17 Founder Employment Instruction HTTP Certification
VERSION: v1.5.1-LEGACY-AUDIT-CREATION-REGRESSION
AUTHORITY: Synthetic exact tenant/IAM harness; no employee or agreement truth.
EPITOME: Verify audited instruction persistence, source drift, maker authority,
idempotency, no employee admission and readback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr17_founder_employment_instruction_http.py
COLLABORATION / OWNERSHIP: Founder employment instruction EOS router.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.5.1-LEGACY-AUDIT-CREATION-REGRESSION certifies historical revision-implicit creation evidence with preserved signed source coordinates, revision-two history and tamper denial without fabricating employee admission.
HISTORICAL CHANGELOG: v1.5.0-HR23-FOUNDER-MY-WORK-PARITY-CERT tests exact-principal FEI work projection, amendment revision parity, cancellation removal and audit failure.\nHISTORICAL CHANGELOG: v1.4.0-HR23-AGREEMENT-READINESS-CERT exercises the exact FEI/revision audited agreement readiness route, false execution/admission flags, source drift and immutable-event tamper denials.\nHISTORICAL CHANGELOG: v1.3.0-HR17-INSTRUCTION-LIFECYCLE-CERT covers revisioned dates, soft cancellation, immutable events, stale/racing commands and legacy records.\nHISTORICAL CHANGELOG: v1.2.0-HR17-POST-AUDIT-CERT certifies exact decision preflight, execution-correlation event and event readback including tamper denial.\nHISTORICAL CHANGELOG: v1.1.0-HR17-REASON-PROPOSAL-CERT tests real source-bound proposal, invalid and revision-drift denials without state mutation.\nHISTORICAL CHANGELOG: v1.0.0-HR17-INSTRUCTION-HTTP-CERT tests transaction-scoped instructions.
COMPLIANCE: AGENTS.md, POPIA section 19.
SECURITY / PRIVACY POSTURE: No real PII or contracts.
TENANT BOUNDARY: Exact WILSY synthetic Founder only.
AUTHORITY BOUNDARY: These tests never override real deployed IAM.
FINANCIAL AUTHORITY BOUNDARY: No salary or payments.
"""
from __future__ import annotations
from datetime import date, timedelta
from types import SimpleNamespace
from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from tools.eos.api import founder_employment_instruction_router as subject

TENANT = subject.TENANT
ACTOR = "founder-principal"
LINK_ID = "FAL-" + "A" * 32
LINK = {"tenant_id": TENANT, "principal_id": ACTOR, "link_id": LINK_ID,
        "position_id": "POS-SENIOR-ARCHITECT", "requisition_id": "REQ-" + "B" * 24,
        "position_revision": 3, "requisition_revision": 4}
POSITION = {"tenant_id": TENANT, "record_id": "POS-SENIOR-ARCHITECT", "kind": "POSITION",
            "status": "APPROVED", "revision": 3, "name": "Senior Architect",
            "department_id": "DEP-OPERATIONS", "capacity": 1, "effective_from": "2026-01-01"}
REQUISITION = {"tenant_id": TENANT, "requisition_id": LINK["requisition_id"],
               "status": "APPROVED", "revision": 4, "position_title": "Senior Architect",
               "department_id": "DEP-OPERATIONS", "headcount": 1}


class Rows:
    def __init__(self, initial=()):
        self.rows = [dict(row) for row in initial]
    def find_one(self, query, *, session):
        return next((r for r in self.rows if all(r.get(k) == v for k,v in query.items())), None)
    def insert_one(self, record, *, session):
        self.rows.append(dict(record))
        return SimpleNamespace(inserted_id="synthetic")
    def find(self, query, projection, *, session):
        rows = [r for r in self.rows if all(r.get(k)==v for k,v in query.items())]
        class Cursor:
            def __init__(self, items): self.items = items
            def sort(self, *args): return self
            def limit(self, n): self.items = self.items[:n]; return self
            def __iter__(self): return iter(self.items)
        return Cursor(rows)
    def update_one(self, query, update, *, session):
        def matches(row):
            for key, value in query.items():
                if isinstance(value, dict) and "$exists" in value:
                    if (key in row) != value["$exists"]:
                        return False
                elif row.get(key) != value:
                    return False
            return True
        row = next((item for item in self.rows if matches(item)), None)
        if row is None:
            return SimpleNamespace(modified_count=0)
        row.update(update["$set"])
        return SimpleNamespace(modified_count=1)
    def create_index(self, *args, **kwargs): return None


def harness(monkeypatch, tenant=TENANT, role="tenant_owner", actor=ACTOR):
    app = FastAPI()
    app.include_router(subject.router)
    context = SimpleNamespace(tenant_id=tenant, identity=SimpleNamespace(identity_id=actor),
                              decision=SimpleNamespace(business_role=role))
    for dependency in (subject.link_source._ORG_DECIDE, subject.link_source._HC_DECIDE,
                       subject.link_source._ORG_READ, subject.link_source._HC_READ):
        app.dependency_overrides[dependency] = lambda: context
    positions, requisitions, links = Rows([POSITION]), Rows([REQUISITION]), Rows([LINK])
    instructions, events = Rows(), Rows()
    monkeypatch.setattr(subject, "_sources", lambda: (
        object(), positions, requisitions, links, instructions, events))
    monkeypatch.setattr(subject, "_run", lambda client, fn: fn("ACTIVE_TRANSACTION"))
    monkeypatch.setattr(subject, "_require_canonical_founder_designation",
                        lambda **kwargs: None)
    return TestClient(app), positions, requisitions, links, instructions, events


def body(**overrides):
    payload = {"link_id": LINK_ID,
               "intended_start_date": (date.today()+timedelta(days=21)).isoformat(),
               "founder_acknowledged": True,
               "reason": "Prepare the existing Senior Architect role for a separate signed agreement and identity-bound employment admission."}
    return {**payload, **overrides}


def post(client, payload=None, key="founder-senior-architect-employment-001"):
    return client.post("/api/hr/founder/employment-instructions",
                       json=payload if payload is not None else body(),
                       headers={"Idempotency-Key": key})


def test_reason_proposal_is_source_bound_reviewable_and_not_persisted(monkeypatch):
    client, _, _, _, instructions, events = harness(monkeypatch)
    response = client.get("/api/hr/founder/employment-instructions/reason-proposal",
                          params={"link_id": LINK_ID})
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["schema"] == "WILSY-FOUNDER-EMPLOYMENT-REASON-PROPOSAL/V1"
    assert data["link_id"] == LINK_ID
    assert data["position_revision"] == 3
    assert data["requisition_revision"] == 4
    assert data["generated_by"] == "SOURCE_BOUND_RULES"
    assert data["requires_human_review"] is True
    assert data["employment_admitted"] is False
    assert LINK_ID in data["reason"]
    assert LINK["requisition_id"] in data["reason"]
    assert not instructions.rows and not events.rows


def test_reason_proposal_denied_for_invalid_or_stale_link(monkeypatch):
    client, positions, _, _, instructions, events = harness(monkeypatch)
    assert client.get("/api/hr/founder/employment-instructions/reason-proposal",
                      params={"link_id": "INVALID"}).status_code == 422
    positions.rows[0]["revision"] += 1
    response = client.get("/api/hr/founder/employment-instructions/reason-proposal",
                          params={"link_id": LINK_ID})
    assert response.status_code == 409
    assert not instructions.rows and not events.rows


def test_submission_preflight_requires_exact_source_and_no_write(monkeypatch):
    client, _, _, _, instructions, events = harness(monkeypatch)
    response = client.get("/api/hr/founder/employment-instructions/submission-preflight",
                          params={"link_id": LINK_ID})
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["decision_authorizations_admitted"] is True
    assert data["current_staffing_sources"] is True
    assert data["instruction_committed"] is False
    assert data["employee_admitted"] is False
    assert data["position_revision"] == 3
    assert not instructions.rows and not events.rows


def test_submission_preflight_rejects_changed_source(monkeypatch):
    client, positions, _, _, instructions, events = harness(monkeypatch)
    positions.rows[0]["revision"] += 1
    response = client.get("/api/hr/founder/employment-instructions/submission-preflight",
                          params={"link_id": LINK_ID})
    assert response.status_code == 409, response.text
    assert not instructions.rows and not events.rows


def test_post_receipt_has_matching_immutable_execution_audit(monkeypatch):
    client, _, _, _, instructions, events = harness(monkeypatch)
    response = post(client)
    assert response.status_code == 201, response.text
    record = response.json()["record"]
    assert record["instruction_id"].startswith("FEI-")
    assert record["execution_id"].startswith("EXEC-")
    assert len(instructions.rows) == len(events.rows) == 1
    assert instructions.rows[0]["execution_id"] == events.rows[0]["execution_id"]
    read = client.get("/api/hr/founder/employment-instructions")
    assert read.status_code == 200
    assert read.json()["items"][0]["execution_id"] == record["execution_id"]
    audit = client.get(
        "/api/hr/founder/employment-instructions/"+record["instruction_id"]+"/audit")
    assert audit.status_code == 200, audit.text
    proof = audit.json()
    assert proof["execution_id"] == record["execution_id"]
    assert proof["event_persisted"] is True
    assert proof["instruction_persisted"] is True
    assert proof["employee_admitted"] is False


def test_missing_or_tampered_audit_denies_certification(monkeypatch):
    client, _, _, _, _, events = harness(monkeypatch)
    record = post(client).json()["record"]
    events.rows[0]["command_fingerprint"] = "INVALID"
    response = client.get(
        "/api/hr/founder/employment-instructions/"+record["instruction_id"]+"/audit")
    assert response.status_code == 409, response.text
    assert response.json()["detail"] == "FOUNDER_EMPLOYMENT_INSTRUCTION_AUDIT_UNVERIFIED"


def test_persisted_instruction_readback_is_not_employee(monkeypatch):
    client, _, _, _, instructions, events = harness(monkeypatch)
    response = post(client)
    assert response.status_code == 201, response.text
    data = response.json()
    assert data["record"]["status"] == "PREPARED_AGREEMENT_REQUIRED"
    assert data["record"]["agreement_executed"] is False
    assert data["record"]["identity_acceptance_verified"] is False
    assert data["record"]["employee_admitted"] is False
    assert data["record"]["identity_granted"] is False
    assert len(instructions.rows) == 1
    assert len(events.rows) == 1
    assert events.rows[0]["event_type"] == "FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED"
    read = client.get("/api/hr/founder/employment-instructions")
    assert read.status_code == 200, read.text
    assert read.json()["count"] == 1
    assert read.json()["items"][0]["instruction_id"] == data["record"]["instruction_id"]
    assert read.json()["employee_admitted"] is False
    assert "founder-principal" not in read.text
    assert "reason" not in read.text


def test_replay_is_idempotent_and_changed_payload_is_conflict(monkeypatch):
    client, _, _, _, instructions, events = harness(monkeypatch)
    assert post(client).status_code == 201
    replay = post(client)
    assert replay.status_code == 201
    assert replay.json()["replayed"] is True
    assert post(client, body(reason=body()["reason"]+" Changed.")).status_code == 409
    assert len(instructions.rows) == len(events.rows) == 1


@pytest.mark.parametrize("tenant,role,actor", [
    ("OTHER-TENANT","tenant_owner",ACTOR),
    (TENANT,"tenant_hr_director",ACTOR),
    (TENANT,"tenant_owner",""),
])
def test_wrong_tenant_role_or_actor_denied(monkeypatch,tenant,role,actor):
    client, _, _, _, instructions, events = harness(monkeypatch,tenant,role,actor)
    assert post(client).status_code == 403
    assert client.get("/api/hr/founder/employment-instructions").status_code == 403
    assert not instructions.rows and not events.rows


def test_source_revision_drift_denies_new_instruction(monkeypatch):
    client, positions, _, _, instructions, events = harness(monkeypatch)
    positions.rows[0]["revision"] += 1
    response = post(client)
    assert response.status_code == 409, response.text
    assert not instructions.rows and not events.rows


def test_readback_marks_changed_source_as_not_ready(monkeypatch):
    client, _, requisitions, _, instructions, _ = harness(monkeypatch)
    assert post(client).status_code == 201
    requisitions.rows[0]["status"] = "REJECTED"
    response = client.get("/api/hr/founder/employment-instructions")
    assert response.status_code == 200
    assert response.json()["items"][0]["status"] == "SOURCE_CHANGED"
    assert response.json()["employee_admitted"] is False
    assert len(instructions.rows) == 1


def test_amend_start_date_preserves_identity_and_appends_audit(monkeypatch):
    client, _, _, _, instructions, events = harness(monkeypatch)
    original = post(client).json()["record"]
    changed = (date.today() + timedelta(days=44)).isoformat()
    endpoint = "/api/hr/founder/employment-instructions/" + original["instruction_id"]
    amendment = client.patch(endpoint + "/start-date", json={
        "expected_revision": 1, "new_start_date": changed,
        "founder_acknowledged": True,
    })
    assert amendment.status_code == 200, amendment.text
    current = amendment.json()["record"]
    assert current["revision"] == 2
    assert current["instruction_id"] == original["instruction_id"]
    assert current["execution_id"] == original["execution_id"]
    assert current["intended_start_date"] == changed
    assert current["employee_admitted"] is False
    assert len(instructions.rows) == 1
    assert len(events.rows) == 2
    assert events.rows[0]["event_type"] == "FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED"
    assert events.rows[1]["event_type"] == "FOUNDER_EMPLOYMENT_START_DATE_CHANGED_R2"
    assert events.rows[1]["previous_revision"] == 1
    assert "from " + original["intended_start_date"] + " to " + changed in events.rows[1]["reason"]
    read = client.get("/api/hr/founder/employment-instructions")
    assert read.status_code == 200
    assert read.json()["items"][0]["revision"] == 2
    assert read.json()["items"][0]["intended_start_date"] == changed
    audit = client.get(endpoint + "/audit")
    assert audit.status_code == 200, audit.text
    assert audit.json()["revision"] == 2
    assert audit.json()["event_type"] == "FOUNDER_EMPLOYMENT_START_DATE_CHANGED_R2"
    assert len(audit.json()["history"]) == 2
    assert [step["revision"] for step in audit.json()["history"]] == [1, 2]
    assert audit.json()["event_persisted"] is True
    assert audit.json()["employee_admitted"] is False


def test_stale_duplicate_and_past_date_amendment_rejected(monkeypatch):
    client, _, _, _, _, events = harness(monkeypatch)
    original = post(client).json()["record"]
    endpoint = "/api/hr/founder/employment-instructions/" + original["instruction_id"]
    changed = (date.today() + timedelta(days=45)).isoformat()
    payload = {"expected_revision": 1, "new_start_date": changed,
               "founder_acknowledged": True}
    assert client.patch(endpoint + "/start-date", json=payload).status_code == 200
    assert client.patch(endpoint + "/start-date", json=payload).status_code == 409
    assert client.patch(endpoint + "/start-date", json={**payload, "expected_revision": 2}).status_code == 409
    assert client.patch(endpoint + "/start-date", json={
        **payload, "expected_revision": 2, "new_start_date": "2020-01-01"
    }).status_code == 422
    assert client.patch(endpoint + "/start-date", json={
        **payload, "expected_revision": 2, "timestamp": "2026-01-01"
    }).status_code == 422
    assert len(events.rows) == 2


def test_cancel_is_soft_delete_and_cannot_be_repeated(monkeypatch):
    client, _, _, _, instructions, events = harness(monkeypatch)
    original = post(client).json()["record"]
    endpoint = "/api/hr/founder/employment-instructions/" + original["instruction_id"]
    cancellation = client.post(endpoint + "/cancel", json={
        "expected_revision": 1, "founder_acknowledged": True,
    })
    assert cancellation.status_code == 200, cancellation.text
    assert cancellation.json()["record"]["status"] == "CANCELLED"
    assert cancellation.json()["record"]["revision"] == 2
    assert cancellation.json()["record"]["employee_admitted"] is False
    assert len(instructions.rows) == 1 and len(events.rows) == 2
    assert client.post(endpoint + "/cancel", json={
        "expected_revision": 2, "founder_acknowledged": True,
    }).status_code == 409
    assert client.patch(endpoint + "/start-date", json={
        "expected_revision": 2, "new_start_date": (date.today()+timedelta(days=60)).isoformat(),
        "founder_acknowledged": True,
    }).status_code == 409
    read = client.get("/api/hr/founder/employment-instructions")
    assert read.status_code == 200
    assert read.json()["items"][0]["status"] == "CANCELLED"
    audit = client.get(endpoint + "/audit")
    assert audit.status_code == 200
    assert audit.json()["event_type"] == "FOUNDER_EMPLOYMENT_PREPARATION_CANCELLED"


def test_cancel_stale_source_but_never_amend_it(monkeypatch):
    client, positions, _, _, _, events = harness(monkeypatch)
    original = post(client).json()["record"]
    positions.rows[0]["revision"] += 1
    endpoint = "/api/hr/founder/employment-instructions/" + original["instruction_id"]
    denied = client.patch(endpoint + "/start-date", json={
        "expected_revision": 1, "new_start_date": (date.today()+timedelta(days=40)).isoformat(),
        "founder_acknowledged": True,
    })
    assert denied.status_code == 409
    cancelled = client.post(endpoint + "/cancel", json={
        "expected_revision": 1, "founder_acknowledged": True,
    })
    assert cancelled.status_code == 200, cancelled.text
    assert cancelled.json()["record"]["status"] == "CANCELLED"
    assert events.rows[-1]["event_type"] == "FOUNDER_EMPLOYMENT_PREPARATION_CANCELLED"
    assert client.get(endpoint + "/audit").json()["event_persisted"] is True


def test_legacy_revision_one_instruction_can_be_amended(monkeypatch):
    client, _, _, _, instructions, events = harness(monkeypatch)
    original = post(client).json()["record"]
    instructions.rows[0].pop("revision")
    instructions.rows[0].pop("updated_at", None)
    instructions.rows[0].pop("last_event_type")
    changed = (date.today()+timedelta(days=60)).isoformat()
    result = client.patch(
        "/api/hr/founder/employment-instructions/"+original["instruction_id"]+"/start-date",
        json={"expected_revision": 1, "new_start_date": changed,
              "founder_acknowledged": True},
    )
    assert result.status_code == 200, result.text
    assert result.json()["record"]["revision"] == 2
    assert len(events.rows) == 2


def test_audit_history_fails_closed_when_intermediate_event_missing(monkeypatch):
    client, _, _, _, _, events = harness(monkeypatch)
    record = post(client).json()["record"]
    endpoint = "/api/hr/founder/employment-instructions/" + record["instruction_id"]
    for revision, days in ((1, 42), (2, 43)):
        assert client.patch(endpoint + "/start-date", json={
            "expected_revision": revision,
            "new_start_date": (date.today()+timedelta(days=days)).isoformat(),
            "founder_acknowledged": True,
        }).status_code == 200
    assert len(client.get(endpoint + "/audit").json()["history"]) == 3
    events.rows[:] = [e for e in events.rows if e.get("revision") != 2]
    assert client.get(endpoint + "/audit").status_code == 409


def test_lifecycle_requires_founder_acknowledgement_and_valid_revision(monkeypatch):
    client, _, _, _, _, events = harness(monkeypatch)
    original = post(client).json()["record"]
    endpoint = "/api/hr/founder/employment-instructions/" + original["instruction_id"]
    assert client.patch(endpoint + "/start-date", json={
        "expected_revision": 1, "new_start_date": (date.today()+timedelta(days=60)).isoformat(),
        "founder_acknowledged": False,
    }).status_code == 422
    assert client.post(endpoint + "/cancel", json={
        "expected_revision": 1, "founder_acknowledged": False,
    }).status_code == 422
    assert client.post(endpoint + "/cancel", json={
        "expected_revision": 0, "founder_acknowledged": True,
    }).status_code == 422
    assert len(events.rows) == 1


def test_no_acknowledgement_or_past_start_date(monkeypatch):
    client, _, _, _, instructions, _ = harness(monkeypatch)
    assert post(client, body(founder_acknowledged=False)).status_code == 422
    assert post(client, body(intended_start_date="2020-01-01")).status_code == 422
    assert not instructions.rows



def test_agreement_readiness_preserves_exact_case_and_blocks_unverified_authorities(monkeypatch):
    client, _, _, _, instructions, events = harness(monkeypatch)
    original = post(client).json()["record"]
    endpoint = "/api/hr/founder/employment-instructions/" + original["instruction_id"]
    before = (len(instructions.rows), len(events.rows))
    response = client.get(endpoint + "/agreement-readiness")
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["schema"] == "WILSY-FOUNDER-AGREEMENT-READINESS/V1"
    assert data["tenant_id"] == TENANT
    assert data["instruction_id"] == original["instruction_id"]
    assert data["instruction_revision"] == 1
    assert data["link_id"] == LINK_ID
    assert data["record"]["instruction_id"] == original["instruction_id"]
    assert data["checks"]["instruction_audit"] == "VERIFIED"
    assert data["checks"]["approved_staffing"] == "VERIFIED"
    for key in ("compensation_policy", "employment_legal_template",
                "employer_signing_custody", "employee_identity_acceptance"):
        assert data["checks"][key] == "NOT_VERIFIED_BY_THIS_SERVICE"
    assert data["agreement_execution_admitted"] is False
    assert data["agreement_executed"] is False
    assert data["identity_acceptance_verified"] is False
    assert data["employee_admitted"] is False
    assert data["identity_granted"] is False
    assert (len(instructions.rows), len(events.rows)) == before


def test_agreement_readiness_rejects_unknown_instruction_and_tampered_event(monkeypatch):
    client, _, _, _, _, events = harness(monkeypatch)
    base = "/api/hr/founder/employment-instructions/"
    assert client.get(base + "FEI-" + "F" * 32 + "/agreement-readiness").status_code == 404
    assert client.get(base + "bad-id/agreement-readiness").status_code == 422
    instruction = post(client).json()["record"]["instruction_id"]
    events.rows.clear()
    answer = client.get(base + instruction + "/agreement-readiness")
    assert answer.status_code == 409
    assert answer.json()["detail"] == "FOUNDER_EMPLOYMENT_INSTRUCTION_AUDIT_UNVERIFIED"


def test_agreement_readiness_detects_stale_staffing_without_signing(monkeypatch):
    client, positions, _, _, _, _ = harness(monkeypatch)
    instruction = post(client).json()["record"]["instruction_id"]
    positions.rows[0]["revision"] += 1
    answer = client.get(
        "/api/hr/founder/employment-instructions/" + instruction + "/agreement-readiness"
    )
    assert answer.status_code == 200
    state = answer.json()
    assert state["record"]["status"] == "SOURCE_CHANGED"
    assert state["checks"]["approved_staffing"] == "BLOCKED"
    assert state["next_action"] == "RESOLVE_INSTRUCTION_OR_STAFFING"
    assert state["agreement_execution_admitted"] is False



def test_founder_agreement_my_work_projects_exact_pending_revision(monkeypatch):
    client, _, _, _, instructions, events = harness(monkeypatch)
    created = post(client).json()["record"]
    result = subject._project_my_work(tenant_id=TENANT, principal_id=ACTOR)
    assert result["tenant_id"] == TENANT
    assert len(result["items"]) == 1
    task = result["items"][0]
    assert task["work_item_id"] == "FOUNDER_AGREEMENT:" + created["instruction_id"] + ":EXECUTE"
    assert task["kind"] == "HR_FOUNDER_AGREEMENT_EXECUTION"
    assert task["revision"] == 1
    assert task["owner_principal_id"] == ACTOR
    assert task["status"] == "PENDING_ACTION"
    assert task["audience_evidence"]["source_revision"] == 1
    assert len(instructions.rows) == 1
    assert len(events.rows) == 1

    endpoint = "/api/hr/founder/employment-instructions/" + created["instruction_id"]
    amendment = client.patch(endpoint + "/start-date", json={
        "expected_revision": 1,
        "new_start_date": (date.today() + timedelta(days=45)).isoformat(),
        "founder_acknowledged": True,
    })
    assert amendment.status_code == 200, amendment.text
    latest = subject._project_my_work(tenant_id=TENANT, principal_id=ACTOR)
    assert latest["items"][0]["revision"] == 2
    assert latest["items"][0]["audience_evidence"]["source_revision"] == 2
    cancelled = client.post(endpoint + "/cancel", json={
        "expected_revision": 2, "founder_acknowledged": True,
    })
    assert cancelled.status_code == 200, cancelled.text
    assert subject._project_my_work(tenant_id=TENANT, principal_id=ACTOR)["items"] == []



def test_legacy_creation_event_without_revision_preserves_audited_founder_work(monkeypatch):
    """Historical creation events may omit revision; later history remains mandatory."""
    client, _, _, _, _, events = harness(monkeypatch)
    created = post(client).json()["record"]
    endpoint = "/api/hr/founder/employment-instructions/" + created["instruction_id"]
    amendment = client.patch(endpoint + "/start-date", json={
        "expected_revision": 1,
        "new_start_date": (date.today() + timedelta(days=45)).isoformat(),
        "founder_acknowledged": True,
    })
    assert amendment.status_code == 200, amendment.text
    assert len(events.rows) == 2
    creation = next(event for event in events.rows if event["event_type"] ==
                    "FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED")
    creation.pop("revision")
    work = subject._project_my_work(tenant_id=TENANT, principal_id=ACTOR)
    assert len(work["items"]) == 1
    assert work["items"][0]["revision"] == 2
    assert work["items"][0]["audience_evidence"]["source_verified"] is True
    readiness = client.get(endpoint + "/agreement-readiness")
    assert readiness.status_code == 200, readiness.text
    assert readiness.json()["audit_verified"] is True
    assert readiness.json()["agreement_executed"] is False
    assert readiness.json()["employee_admitted"] is False

    # Revision omission cannot authorize an event with a forged source fingerprint.
    creation["command_fingerprint"] = "0" * 128
    with pytest.raises(subject.HTTPException) as exc:
        subject._project_my_work(tenant_id=TENANT, principal_id=ACTOR)
    assert exc.value.status_code == 409
    assert exc.value.detail == "FOUNDER_EMPLOYMENT_INSTRUCTION_AUDIT_UNVERIFIED"
    assert client.get(endpoint + "/agreement-readiness").status_code == 409



def test_founder_agreement_my_work_rejects_foreign_scope_and_tampered_history(monkeypatch):
    client, _, _, _, _, events = harness(monkeypatch)
    record = post(client).json()["record"]
    with pytest.raises(subject.HTTPException) as error:
        subject._project_my_work(tenant_id="FOREIGN_TENANT", principal_id=ACTOR)
    assert error.value.status_code == 403
    events.rows.clear()
    with pytest.raises(subject.HTTPException) as error:
        subject._project_my_work(tenant_id=TENANT, principal_id=ACTOR)
    assert error.value.status_code == 409
    assert error.value.detail == "FOUNDER_EMPLOYMENT_INSTRUCTION_AUDIT_UNVERIFIED"


# ARTIFACT: tests/unit/test_hr17_founder_employment_instruction_http.py
# VERSION: v1.5.1-LEGACY-AUDIT-CREATION-REGRESSION
# AUTHORITY BOUNDARY: Exact Founder auth, no employment or IAM granted.
# TENANT POSTURE: Canonical tenant only.
# FAIL-CLOSED POSTURE: Stale sources, replay conflicts and missing consent deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
