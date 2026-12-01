"""TITLE: WILSY HR18 independently IAM-governed withdrawal HTTP negative certification.
VERSION: v1.1.0-FINANCE-RELEASE-HTTP-CONTRACT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Require independently authorized EOS withdrawal for one approved undelivered offer; reject injected tenant and counterfeit delivery evidence without invoking transition.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_offer_pre_dispatch_withdrawal_http.py
COLLABORATION / OWNERSHIP: offer_pre_dispatch_withdrawal_router, mounted hiring router, canonical authenticated context and transactional exception service.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-FINANCE-RELEASE-HTTP-CONTRACT asserts Finance release after terminal transition and no release on source conflict.
HISTORICAL CHANGELOG: v1.0.0-EXACT-AUTH-WITHDRAW-HTTP-CERT checks 403 independent withdraw permission, reason/revision/body/idempotency rejection, no live provider side effects, and source-denied/unsafe-state HTTP mapping.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic candidate-less offer fixture and no real principal, storage or external service.
TENANT BOUNDARY: Only EOS tenant context reaches command, never request-provided context.
AUTHORITY BOUNDARY: Dependency overrides test mechanics only, not issuance of an IAM grant.
FINANCIAL AUTHORITY BOUNDARY: No payment, employee or payroll command.
"""
from datetime import datetime, timezone
from types import SimpleNamespace

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
import pytest

from tools.eos.api import offer_pre_dispatch_withdrawal_router as route
from tools.eos.api.hiring_lifecycle_router import router as hiring_router
from tools.eos.saas.domain.hiring_lifecycle import OfferStatus
from tools.eos.saas.hr.offer_pre_dispatch_withdrawal import (
    OfferWithdrawalError, OfferWithdrawalReceipt,
)

TENANT = "TENANT-HR18-HTTP-WITHDRAW"
ACTOR = "PRINCIPAL-HR18-AUTH-WITHDRAW"
OFFER = "OFFER-HR18-HTTP-WITHDRAW"
PATH = f"/hr/hiring/offers/{OFFER}/withdraw"
KEY = "synthetic-withdraw-idempotency-20261130"
NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)
BODY = {
    "expected_revision": 3,
    "reason": "Offer approved but withdrawn before delivery for documented budget review.",
}


class Session:
    """In-process isolated transaction test double."""

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def with_transaction(self, callback, **_):
        return callback(self)


class Client:
    """No external Mongo connection in unit HTTP tests."""

    def start_session(self):
        return Session()


@pytest.fixture
def http(monkeypatch):
    app = FastAPI()
    app.include_router(hiring_router)
    app.dependency_overrides[route._WITHDRAW] = lambda: SimpleNamespace(
        tenant_id=TENANT, identity=SimpleNamespace(identity_id=ACTOR),
    )
    monkeypatch.setattr(route, "get_database", lambda: {
        "hr18_offer_withdrawal_audit": object(),
        "wilsy_hr_candidate_applications": object(),
        "wilsy_hr_employment_offers": object(),
        "wilsy_hr_hiring_lifecycle_events": object(),
        "hr_offer_delivery_outbox": object(),
        "hr_offer_delivery_events": object(),
        "hr_offer_candidate_portal_invitations": object(),
    })
    # HTTP contract double asserts release follows only the canonical transition.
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
    monkeypatch.setattr(route, "ensure_offer_withdrawal_indexes", lambda *_: None)
    seen = []

    def fake_command(**kwargs):
        seen.append(kwargs)
        return (
            SimpleNamespace(
                offer_id=OFFER, revision=4, status=OfferStatus.WITHDRAWN,
            ),
            OfferWithdrawalReceipt(
                tenant_id=kwargs["tenant_id"],
                offer_id=kwargs["offer_id"],
                actor_principal_id=kwargs["actor_principal_id"],
                source_revision=3, withdrawn_revision=4,
                command_sha3_512="a"*128, occurred_at=NOW,
            ),
        )
    monkeypatch.setattr(route, "withdraw_approved_undispatched_offer", fake_command)
    with TestClient(app) as client:
        yield client, app, seen, monkeypatch


def post(client, *, body=None):
    """Submit strict reason-only request with controlled idempotency header."""
    return client.post(
        PATH, json=BODY if body is None else body,
        headers={"Idempotency-Key": KEY},
    )


def test_independent_withdraw_authority_binds_exact_tenant_actor_and_no_send(http):
    client, app, seen, monkeypatch = http
    assert route._WITHDRAW.permission_id == "hr:hiring_offer:withdraw"
    response = post(client)
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "WITHDRAWN"
    assert response.json()["revision"] == 4
    assert response.json()["delivery_cancelled"] is False
    assert response.json()["employee_admitted"] is False
    assert response.json()["candidate_accepted"] is False
    assert seen[0]["tenant_id"] == TENANT
    assert seen[0]["actor_principal_id"] == ACTOR
    assert seen[0]["expected_revision"] == 3
    assert seen[0]["reason"] == BODY["reason"]
    assert seen[0]["idempotency_key"] == KEY
    assert seen[0]["session"] is not None
    assert route._test_finance_release_calls == [(TENANT, OFFER)]


def test_no_permission_returns_403_without_source_read(http):
    client, app, seen, monkeypatch = http
    def deny():
        raise HTTPException(403, "TENANT_WITHDRAW_DENIED")
    app.dependency_overrides[route._WITHDRAW] = deny
    response = post(client)
    assert response.status_code == 403
    assert not seen


@pytest.mark.parametrize("extra", [
    {"tenant_id": "TENANT-OTHER"},
    {"actor_principal_id": "PRINCIPAL-OWNER"},
    {"candidate_accepted": True},
    {"delivery_cancelled": True},
    {"employee_admitted": True},
])
def test_caller_cannot_inject_authority_or_delivery_truth(http, extra):
    client, app, seen, monkeypatch = http
    response = post(client, body={**BODY, **extra})
    assert response.status_code == 422
    assert not seen


@pytest.mark.parametrize("body", [
    {"expected_revision": 3, "reason": "short"},
    {"expected_revision": 0, "reason": BODY["reason"]},
    {"expected_revision": True, "reason": BODY["reason"]},
    {"expected_revision": 3},
])
def test_invalid_revision_reason_blocks_transaction(http, body):
    client, app, seen, monkeypatch = http
    response = post(client, body=body)
    assert response.status_code == 422
    assert not seen


def test_dispatch_or_invitation_conflict_not_a_success(http, monkeypatch):
    client, app, seen, patched = http
    def reject(**_):
        raise OfferWithdrawalError("HR18_WITHDRAW_DELIVERY_ALREADY_EXISTS")
    monkeypatch.setattr(route, "withdraw_approved_undispatched_offer", reject)
    response = post(client)
    assert response.status_code == 409
    assert response.json()["detail"] == "HR18_WITHDRAW_NOT_SAFE"
    assert route._test_finance_release_calls == []


# ARTIFACT: tests/unit/test_hr18_offer_pre_dispatch_withdrawal_http.py
# VERSION: v1.1.0-FINANCE-RELEASE-HTTP-CONTRACT
# AUTHORITY BOUNDARY: Unit test dependency overrides never establish real IAM rights or production exceptional authority.
# TENANT POSTURE: Only server-projected tenant/principal passed to strict command.
# FAIL-CLOSED POSTURE: No authority or stale/invalid source never transitions, cancels delivery or admits employment.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
