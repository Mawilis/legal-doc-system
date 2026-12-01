"""TITLE: WILSY HR18 offer bulk preflight HTTP authority segregation certification.
VERSION: v1.0.1-CANONICAL-TEST-COLLECTION
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify isolated submit/decision/dispatch offer batch preview routes use their own EOS tenant permission and reject authority fields, malformed revisions and absent authorization.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_offer_bulk_preflight_router.py
COLLABORATION / OWNERSHIP: hiring_lifecycle_router and offer_bulk_preflight_router with synthetic principal and isolated fake no-network transaction.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.1-CANONICAL-TEST-COLLECTION uses the actual canonical candidate collection and verifies all three independent permission pairs.\nHISTORICAL CHANGELOG: v1.0.0-HR18-BULK-HTTP-IAM-NEGATIVE-CERT covers distinct IAM, strict body and read-only preview.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic context and no candidate/contact PII; all tests use in-process TestClient.
TENANT BOUNDARY: Exact backend-projected tenant/principal only; browser cannot inject tenant, actor or requested operation.
AUTHORITY BOUNDARY: Dependency overrides are TEST-ONLY and never create a production permission.
FINANCIAL AUTHORITY BOUNDARY: No execution or employee admission.
"""

from datetime import datetime, timezone
from types import SimpleNamespace

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
import pytest

from tools.eos.api import offer_bulk_preflight_router as bulk
from tools.eos.api.hiring_lifecycle_router import router as hiring_router
from tools.eos.saas.hr.offer_bulk_preflight import (
    AdmittedOfferBatchSnapshot, OfferBulkPreflightError,
)

TENANT = "TENANT-HR18-HTTP-BULK-A"
ACTOR = "PRINCIPAL-HR18-HTTP-SYNTH"
BASE = "/hr/hiring/offers/bulk"
NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)
BODY = {"offers": [{"offer_id": "OFFER-SYNTH-01", "expected_revision": 1}]}


class Session:
    """Deterministic read-only test transaction, no server grant."""

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def with_transaction(self, callback, **_):
        return callback(self)


class Client:
    """No network test client, only a transaction boundary."""

    def start_session(self):
        return Session()


@pytest.fixture
def web(monkeypatch):
    app = FastAPI()
    app.include_router(hiring_router)
    context = SimpleNamespace(
        tenant_id=TENANT,
        identity=SimpleNamespace(identity_id=ACTOR),
    )
    for admission in (bulk._SUBMIT, bulk._DECIDE, bulk._DISPATCH):
        app.dependency_overrides[admission] = lambda: context
    monkeypatch.setattr(bulk, "get_database", lambda: {
        "wilsy_hr_candidate_applications": object(),
        "wilsy_hr_employment_offers": object(),
        "wilsy_hr_hiring_lifecycle_events": object(),
    })
    monkeypatch.setattr(bulk, "get_client", lambda: Client())
    seen = []
    def record(**kwargs):
        seen.append(kwargs)
        action = kwargs["requested_action"]
        return AdmittedOfferBatchSnapshot(
            tenant_id=kwargs["tenant_id"],
            requested_action=action,
            actor_principal_id=kwargs["actor_principal_id"],
            offer_count=1,
            ordered_offer_ids=("OFFER-SYNTH-01",),
            expected_revisions=(1,),
            source_fingerprints=("a" * 128,),
            snapshot_sha3_512="b" * 128,
            checked_at=NOW,
        )
    monkeypatch.setattr(bulk, "preflight_offer_batch", record)
    with TestClient(app) as client:
        yield client, app, seen


@pytest.mark.parametrize("suffix,action", [
    ("submit", "SUBMIT"), ("decision", "DECIDE"), ("dispatch", "QUEUE_DISPATCH"),
])
def test_distinct_operations_use_exact_authenticated_context_and_are_read_only(web, suffix, action):
    client, app, seen = web
    response = client.post(f"{BASE}/{suffix}/preflight", json=BODY)
    assert response.status_code == 200, response.text
    assert response.json()["operation"] == action
    assert response.json()["execution_authorized"] is False
    assert response.json()["mutations_committed"] == 0
    assert response.json()["candidate_accepted"] is False
    assert response.json()["employee_admitted"] is False
    assert seen[-1]["tenant_id"] == TENANT
    assert seen[-1]["actor_principal_id"] == ACTOR
    assert seen[-1]["session"] is not None


def test_bulk_operations_have_independent_auth_dependencies():
    assert bulk._SUBMIT is not bulk._DECIDE
    assert bulk._SUBMIT is not bulk._DISPATCH
    assert bulk._DECIDE is not bulk._DISPATCH
    assert bulk._SUBMIT.permission_id == "hr:hiring_offer:submit"
    assert bulk._DECIDE.permission_id == "hr:hiring_offer:decide"
    assert bulk._DISPATCH.permission_id == "hr:hiring_offer:send"


@pytest.mark.parametrize("extra", [
    {"tenant_id": "TENANT-FOREIGN"},
    {"actor_principal_id": "PRINCIPAL-OWNER"},
    {"requested_action": "QUEUE_DISPATCH"},
    {"approved": True},
])
def test_body_cannot_inject_tenant_actor_or_action(web, extra):
    client, app, seen = web
    response = client.post(f"{BASE}/decision/preflight", json={**BODY, **extra})
    assert response.status_code == 422
    assert not seen


@pytest.mark.parametrize("offers", [
    [],
    [{"offer_id": "OFFER-A", "expected_revision": 0}],
    [{"offer_id": "OFFER-A", "expected_revision": True}],
    [{"offer_id": "OFFER-A", "expected_revision": 1, "actor": "OWNER"}],
    [{"offer_id": "OFFER-A", "expected_revision": 1}] * 26,
])
def test_invalid_snapshot_payload_denied_without_source_access(web, offers):
    client, app, seen = web
    response = client.post(f"{BASE}/submit/preflight", json={"offers": offers})
    assert response.status_code == 422
    assert not seen


def test_separate_authorization_denial_ends_before_snapshot_read(web):
    client, app, seen = web
    def deny():
        raise HTTPException(403, detail="TENANT_OPERATION_DENIED")
    app.dependency_overrides[bulk._DECIDE] = deny
    response = client.post(f"{BASE}/decision/preflight", json=BODY)
    assert response.status_code == 403
    assert not seen


def test_foreign_or_missing_offer_has_non_enumerating_denial(web, monkeypatch):
    client, app, seen = web
    def reject(**_):
        raise OfferBulkPreflightError("HR18_BULK_OFFER_NOT_ADMITTED")
    monkeypatch.setattr(bulk, "preflight_offer_batch", reject)
    response = client.post(f"{BASE}/submit/preflight", json=BODY)
    assert response.status_code == 403
    assert response.json()["detail"] == "HR18_BULK_NOT_ADMITTED"
    assert "OFFER-SYNTH-01" not in response.text


# ARTIFACT: tests/unit/test_hr18_offer_bulk_preflight_router.py
# VERSION: v1.0.1-CANONICAL-TEST-COLLECTION
# AUTHORITY BOUNDARY: HTTP synthetic mocks never represent real IAM, checker grants or execution authorization.
# TENANT POSTURE: Context-only tenant and principal, strict body extras forbidden.
# FAIL-CLOSED POSTURE: Unknown operation, injected authority, invalid rows or denied identity never produces an executable action.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
