"""TITLE: WILSY HR18 reconciled offer expiry independently authorized HTTP contract test.
VERSION: v1.1.0-FINANCE-EXPIRY-RELEASE-HTTP-CONTRACT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Reject forged tenant, principal, provider receipt, candidate and expiry facts before any sent-offer expiration read/write.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_offer_reconciled_expiration_http.py
COLLABORATION / OWNERSHIP: Mounted hiring_lifecycle_router, offer_reconciled_expiration_router and canonical EOS authority identity.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-FINANCE-EXPIRY-RELEASE-HTTP-CONTRACT verifies Finance release on reconciled terminal expiry and no release on uncertain delivery.
HISTORICAL CHANGELOG: v1.0.0-HR18-EXPIRY-HTTP-BOUNDARY-CERT checks separate expiry IAM, strict body, denied caller, provider uncertainty mapping and non-recalled external receipt truth.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No real candidate, IAM, SES receipt or legal provider; synthetic in-process transport only.
TENANT BOUNDARY: Exact EOS session tenant is the sole source, never JSON or URL.
AUTHORITY BOUNDARY: Test-level dependency overrides simulate proof but do not grant a live expiry operation.
FINANCIAL AUTHORITY BOUNDARY: No employee, payroll or payment admission.
"""
from datetime import datetime, timezone
from types import SimpleNamespace

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
import pytest

from tools.eos.api import offer_reconciled_expiration_router as route
from tools.eos.api.hiring_lifecycle_router import router as hiring_router
from tools.eos.saas.domain.hiring_lifecycle import OfferStatus
from tools.eos.saas.hr.offer_reconciled_expiration import (
    OfferExpirationError, OfferExpirationReceipt,
)

TENANT = "TENANT-HR18-EXPIRE-HTTP"
ACTOR = "PRINCIPAL-HR18-EXPIRE-AUTH"
OFFER = "OFFER-HR18-EXPIRE-HTTP"
PATH = f"/hr/hiring/offers/{OFFER}/expire"
KEY = "synthetic-reconciled-expiration-001"
NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)
BODY = {"expected_revision": 4}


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
    app.dependency_overrides[route._EXPIRE] = lambda: SimpleNamespace(
        tenant_id=TENANT, identity=SimpleNamespace(identity_id=ACTOR),
    )
    # HTTP contract double preserves Finance release (real CAS is separately tested).
    finance_calls = []
    monkeypatch.setattr(route, "_test_finance_release_calls", finance_calls, raising=False)
    class FinanceSource:
        def __init__(self, db):
            assert isinstance(db, dict)

        def ensure_indexes(self):
            return None

        def release(self, *, tenant_id, offer_id, session, occurred_at):
            assert tenant_id == TENANT and offer_id == OFFER
            assert session is not None and occurred_at.tzinfo is not None
            finance_calls.append((tenant_id, offer_id))
            return {"status": "RELEASED"}

    monkeypatch.setattr(route, "OfferFinanceCommitmentRegistry", FinanceSource)
    monkeypatch.setattr(route, "get_client", lambda: Client())
    monkeypatch.setattr(route, "get_database", lambda: {
        "hr18_offer_expiration_audit": object(),
        "wilsy_hr_candidate_applications": object(),
        "wilsy_hr_employment_offers": object(),
        "wilsy_hr_hiring_lifecycle_events": object(),
        "hr_offer_delivery_outbox": object(),
        "hr_offer_delivery_events": object(),
        "hr_offer_candidate_portal_invitations": object(),
    })
    monkeypatch.setattr(route, "ensure_offer_expiration_indexes", lambda *_: None)
    seen = []
    def admitted(**kwargs):
        seen.append(kwargs)
        return (
            SimpleNamespace(
                offer_id=OFFER, status=OfferStatus.EXPIRED, revision=5,
            ),
            OfferExpirationReceipt(
                tenant_id=TENANT, offer_id=OFFER,
                expired_revision=5, source_revision=4,
                provider_delivery_outcome="DELIVERED",
                portal_invitation_revoked=True,
                command_sha3_512="a"*128, occurred_at=NOW,
            ),
        )
    monkeypatch.setattr(route, "expire_reconciled_sent_offer", admitted)
    with TestClient(app) as client:
        yield client, app, monkeypatch, seen


def post(client, *, body=None):
    """Exact revision only, idempotency in protected HTTP header."""
    return client.post(
        PATH, json=BODY if body is None else body,
        headers={"Idempotency-Key": KEY},
    )


def test_expiry_requires_independent_permission_and_returns_nonrecall_truth(http):
    client, app, monkeypatch, seen = http
    assert route._EXPIRE.permission_id == "hr:hiring_offer:expire"
    response = post(client)
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["status"] == "EXPIRED"
    assert data["revision"] == 5
    assert data["portal_invitation_revoked"] is True
    assert data["recipient_delivery_recalled"] is False
    assert data["candidate_accepted"] is False
    assert data["employee_admitted"] is False
    assert seen[0]["tenant_id"] == TENANT
    assert seen[0]["actor_principal_id"] == ACTOR
    assert seen[0]["expected_revision"] == 4
    assert seen[0]["session"] is not None
    assert route._test_finance_release_calls == [(TENANT, OFFER)]


def test_denied_caller_never_reads_source(http):
    client, app, monkeypatch, seen = http
    def deny():
        raise HTTPException(403, detail="EXPIRE_NOT_GRANTED")
    app.dependency_overrides[route._EXPIRE] = deny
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
    {"expected_revision": True},
    {"expected_revision": -1},
    {},
])
def test_invalid_revision_fails_before_transition(http, body):
    client, app, monkeypatch, seen = http
    response = post(client, body=body)
    assert response.status_code == 422
    assert not seen


def test_uncertain_provider_outcome_returns_conflict_not_expired(http):
    client, app, monkeypatch, seen = http
    def reject(**_):
        raise OfferExpirationError("HR18_EXPIRY_TRANSPORT_NOT_RECONCILED")
    monkeypatch.setattr(route, "expire_reconciled_sent_offer", reject)
    response = post(client)
    assert response.status_code == 409
    assert response.json()["detail"] == "HR18_EXPIRY_NOT_RECONCILED"
    assert route._test_finance_release_calls == []


# ARTIFACT: tests/unit/test_hr18_offer_reconciled_expiration_http.py
# VERSION: v1.1.0-FINANCE-EXPIRY-RELEASE-HTTP-CONTRACT
# AUTHORITY BOUNDARY: Synthetic dependency override cannot grant an expiry/receipt/identity permission in production.
# TENANT POSTURE: Current EOS identity only; no browser tenant override.
# FAIL-CLOSED POSTURE: Unauthorized principal or uncertain provider outcome denies before any offer transition.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
