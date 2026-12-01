"""TITLE: WILSY HR18 post-dispatch offer rescission independently authorized HTTP contract test.
VERSION: v1.0.1-HR18-RESCISSION-CANONICAL-STATUS-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Reject forged tenant, principal, provider receipt, candidate and rescission facts before any authenticated post-dispatch command.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_offer_post_dispatch_rescission_http.py
COLLABORATION / OWNERSHIP: Mounted hiring_lifecycle_router, offer_post_dispatch_rescission_router and canonical EOS authority identity.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.1-HR18-RESCISSION-CANONICAL-STATUS-CERT verifies the canonical WITHDRAWN response, independent rescission permission, strict body and no delivery recall.\nHISTORICAL CHANGELOG: v1.0.0-HR18-RESCISSION-HTTP-BOUNDARY-CERT checks separate rescission IAM, strict body, denied caller, provider uncertainty mapping and non-recalled external receipt truth.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No real candidate, IAM, SES receipt or legal provider; synthetic in-process transport only.
TENANT BOUNDARY: Exact EOS session tenant is the sole source, never JSON or URL.
AUTHORITY BOUNDARY: Test-level dependency overrides simulate proof but do not grant a live rescission operation.
FINANCIAL AUTHORITY BOUNDARY: No employee, payroll or payment admission.
"""
from datetime import datetime, timezone
from types import SimpleNamespace

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
import pytest

from tools.eos.api import offer_post_dispatch_rescission_router as route
from tools.eos.api.hiring_lifecycle_router import router as hiring_router
from tools.eos.saas.domain.hiring_lifecycle import OfferStatus
from tools.eos.saas.hr.offer_post_dispatch_rescission import (
    OfferRescissionError, OfferRescissionReceipt,
)

TENANT = "TENANT-HR18-RESCIND-HTTP"
ACTOR = "PRINCIPAL-HR18-RESCIND-AUTH"
OFFER = "OFFER-HR18-RESCIND-HTTP"
PATH = f"/hr/hiring/offers/{OFFER}/rescind"
KEY = "synthetic-reconciled-rescission-001"
NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)
BODY = {"expected_revision": 4, "reason": "Authorized institutional post-dispatch rescission"}


class Session:
    """No-network synthetic transaction boundary."""

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def with_transaction(self, callback, **_):
        return callback(self)


class Client:
    """No real MongoDB connection for isolated HTTP contract tests."""

    def start_session(self):
        return Session()


@pytest.fixture
def http(monkeypatch):
    app = FastAPI()
    app.include_router(hiring_router)
    app.dependency_overrides[route._RESCIND] = lambda: SimpleNamespace(
        tenant_id=TENANT, identity=SimpleNamespace(identity_id=ACTOR),
    )
    monkeypatch.setattr(route, "get_client", lambda: Client())
    monkeypatch.setattr(route, "get_database", lambda: {
        "hr18_offer_post_dispatch_rescission_audit": object(),
        "wilsy_hr_candidate_applications": object(),
        "wilsy_hr_employment_offers": object(),
        "wilsy_hr_hiring_lifecycle_events": object(),
        "hr_offer_delivery_outbox": object(),
        "hr_offer_delivery_events": object(),
        "hr_offer_candidate_portal_invitations": object(),
    })
    monkeypatch.setattr(route, "ensure_offer_rescission_indexes", lambda *_: None)
    seen = []
    def admitted(**kwargs):
        seen.append(kwargs)
        return (
            SimpleNamespace(
                offer_id=OFFER, status=OfferStatus.WITHDRAWN, revision=5,
            ),
            OfferRescissionReceipt(
                tenant_id=TENANT, offer_id=OFFER,
                source_revision=4, rescinded_revision=5,
                delivery_outcome="DELIVERED",
                portal_invitation_revoked=True,
                command_sha3_512="a"*128, occurred_at=NOW,
            ),
        )
    monkeypatch.setattr(route, "rescind_reconciled_sent_offer", admitted)
    with TestClient(app) as client:
        yield client, app, monkeypatch, seen


def post(client, *, body=None):
    """Exact revision and reason only, idempotency in protected HTTP header."""
    return client.post(
        PATH, json=BODY if body is None else body,
        headers={"Idempotency-Key": KEY},
    )


def test_rescission_requires_independent_permission_and_returns_nonrecall_truth(http):
    client, app, monkeypatch, seen = http
    assert route._RESCIND.permission_id == "hr:hiring_offer:rescind"
    response = post(client)
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["status"] == "WITHDRAWN"
    assert data["revision"] == 5
    assert data["portal_invitation_revoked"] is True
    assert data["recipient_delivery_recalled"] is False
    assert data["legal_notice_delivered"] is False
    assert data["candidate_accepted"] is False
    assert data["employee_admitted"] is False
    assert seen[0]["tenant_id"] == TENANT
    assert seen[0]["actor_principal_id"] == ACTOR
    assert seen[0]["expected_revision"] == 4
    assert seen[0]["reason"] == BODY["reason"]
    assert seen[0]["session"] is not None


def test_denied_caller_never_reads_source(http):
    client, app, monkeypatch, seen = http
    def deny():
        raise HTTPException(403, detail="RESCIND_NOT_GRANTED")
    app.dependency_overrides[route._RESCIND] = deny
    response = post(client)
    assert response.status_code == 403
    assert not seen


@pytest.mark.parametrize("extra", [
    {"tenant_id": "FOREIGN"},
    {"actor_principal_id": "PRINCIPAL-OWNER"},
    {"delivery_state": "DELIVERED"},
    {"receipt_verified": True},
    {"candidate_accepted": True},
    {"employee_admitted": True},
])
def test_browser_cannot_inject_provider_or_iam_truth(http, extra):
    client, app, monkeypatch, seen = http
    response = post(client, body={**BODY, **extra})
    assert response.status_code == 422
    assert not seen


@pytest.mark.parametrize("body", [
    {"expected_revision": 0},
    {"expected_revision": True, "reason": "Some real reason"},
    {"expected_revision": -1, "reason": "Some real reason"},
    {},
    {"expected_revision": 4},
    {"expected_revision": 4, "reason": "short"},
])
def test_invalid_revision_fails_before_transition(http, body):
    client, app, monkeypatch, seen = http
    response = post(client, body=body)
    assert response.status_code == 422
    assert not seen


def test_uncertain_provider_outcome_returns_conflict_not_rescinded(http):
    client, app, monkeypatch, seen = http
    def reject(**_):
        raise OfferRescissionError("HR18_RESCIND_TRANSPORT_NOT_RECONCILED")
    monkeypatch.setattr(route, "rescind_reconciled_sent_offer", reject)
    response = post(client)
    assert response.status_code == 409
    assert response.json()["detail"] == "HR18_RESCIND_NOT_RECONCILED"


# ARTIFACT: tests/unit/test_hr18_offer_post_dispatch_rescission_http.py
# VERSION: v1.0.1-HR18-RESCISSION-CANONICAL-STATUS-CERT
# AUTHORITY BOUNDARY: Synthetic dependency override cannot grant a rescission/receipt/identity permission in production.
# TENANT POSTURE: Current EOS identity only; no browser tenant override.
# FAIL-CLOSED POSTURE: Unauthorized principal or uncertain provider outcome denies before any offer transition.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
