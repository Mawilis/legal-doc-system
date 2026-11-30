"""TITLE: WILSY HR18 authenticated candidate offer review HTTP boundary certification.
VERSION: v1.0.2-UNIFORM-EXISTENCE-DENIAL
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify mounted candidate-only HTTPS-compatible POST review contract, independent authentication and no acceptance side effect.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_candidate_offer_portal_router.py
COLLABORATION / OWNERSHIP: Hiring lifecycle router, candidate portal auth dependency and authenticated EOS principal context.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.2-UNIFORM-EXISTENCE-DENIAL certifies missing protected source uses uniform 403 and does not disclose tenant offer existence.\nHISTORICAL CHANGELOG: v1.0.1-SELECTED-CANDIDATE-CAPACITY models selected candidate workspace and currentness revisions.\nHISTORICAL CHANGELOG: v1.0.0-CANDIDATE-ONLY-HTTP-REVIEW-CERT covers authentication and route mounting.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: No actual JWT, emails, domain, candidate PII or signed document bytes.
TENANT BOUNDARY: Route requires tenant ID but protected source separately validates exact enrollment and issuer proof.
AUTHORITY BOUNDARY: Dependency override uses synthetic principal; production authentication remains EOS get_current_identity.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from types import SimpleNamespace

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
import pytest

from tools.eos.auth.authentication import get_current_identity
from tools.eos.auth.identity import SovereignIdentity
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.api import candidate_offer_portal_router as portal
from tools.eos.api.hiring_lifecycle_router import router as hiring_router


TENANT = "TENANT-HR18-HTTP-SYNTHETIC"
OFFER = "OFFER-HR18-HTTP-SYNTHETIC"
PATH = f"/hr/hiring/candidate-portal/offers/{OFFER}/review"
TOKEN = "SYNTHETIC-CANDIDATE-PORTAL-TOKEN-NOT-AN-IDENTITY-0001"


def current_identity():
    """Synthetic current principal for API wiring; no credential issued."""
    return SovereignIdentity(
        identity_id="PRINCIPAL-SYNTHETIC-CANDIDATE",
        tenant_id=TENANT, auth_method="GLOBAL_SESSION",
        status=PrincipalStatus.ACTIVE,
        session_reference="synthetic-auth-session",
        principal_scope="GLOBAL", roles=["CANDIDATE"],
        workspace_id="CANDIDATE_PORTAL", membership_revision=1, capacity_revision=1,
    )


class Session:
    """Deterministic no-network transaction owner."""

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def with_transaction(self, callback, **kwargs):
        return callback(self)


class Client:
    """Isolated fake EOS Mongo client; no persistence or external side effects."""

    def start_session(self):
        return Session()


@pytest.fixture
def web(monkeypatch):
    """Mount the real hiring router with only the identity and database overridden."""
    app = FastAPI()
    app.include_router(hiring_router)
    app.dependency_overrides[get_current_identity] = current_identity
    monkeypatch.setattr(portal, "get_client", lambda: Client())
    monkeypatch.setattr(portal, "get_database", lambda: {"synthetic": True})
    with TestClient(app) as client:
        yield client


def test_authenticated_candidate_route_mounted_without_offer_acceptance(web, monkeypatch):
    observed = {}
    def verify(**kwargs):
        observed.update(kwargs)
        assert kwargs["tenant_id"] == TENANT
        assert kwargs["offer_id"] == OFFER
        assert kwargs["identity"].identity_id == "PRINCIPAL-SYNTHETIC-CANDIDATE"
        assert kwargs["token"] == TOKEN
        return {"tenant_id": TENANT, "offer_id": OFFER, "offer_revision": 4,
                "document_sha3_512": "a" * 128,
                "identity_verified": True, "review_admitted": True,
                "candidate_accepted": False, "employee_admitted": False}
    monkeypatch.setattr(portal, "_admit_review", verify)
    response = web.post(PATH, headers={"X-Tenant-ID": TENANT},
                        json={"invitation_token": TOKEN})
    assert response.status_code == 200
    assert response.json()["review_admitted"] is True
    assert response.json()["candidate_accepted"] is False
    assert response.json()["employee_admitted"] is False
    assert "invitation_token" not in response.json()
    assert "pdf" not in response.json()
    assert observed["session"] is not None


def test_client_cannot_supply_candidate_identity_or_issuer_trust(web):
    response = web.post(PATH, headers={"X-Tenant-ID": TENANT},
                        json={"invitation_token": TOKEN,
                              "authenticated_candidate_principal_id": "PRINCIPAL-OWNER",
                              "approved_issuer_trust": {"approval_status": "APPROVED"}})
    assert response.status_code == 422


def test_missing_tenant_or_short_bearer_is_rejected(web):
    assert web.post(PATH, json={"invitation_token": TOKEN}).status_code == 422
    assert web.post(PATH, headers={"X-Tenant-ID": TENANT},
                    json={"invitation_token": "short"}).status_code == 422


def test_missing_governed_source_never_claims_review(web, monkeypatch):
    def unavailable(**kwargs):
        raise HTTPException(403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED")
    monkeypatch.setattr(portal, "_admit_review", unavailable)
    response = web.post(PATH, headers={"X-Tenant-ID": TENANT},
                        json={"invitation_token": TOKEN})
    assert response.status_code == 403
    assert response.json()["detail"] == "HR18_CANDIDATE_REVIEW_NOT_ADMITTED"


def test_no_current_authenticated_session_denies_before_source(web, monkeypatch):
    app = web.app
    def deny():
        raise HTTPException(status_code=401, detail="AUTHENTICATION_REQUIRED")
    app.dependency_overrides[get_current_identity] = deny
    def never(**kwargs):
        raise AssertionError("Protected source must not be read without authentication")
    monkeypatch.setattr(portal, "_admit_review", never)
    response = web.post(PATH, headers={"X-Tenant-ID": TENANT},
                        json={"invitation_token": TOKEN})
    assert response.status_code == 401


# ARTIFACT: tests/unit/test_hr18_candidate_offer_portal_router.py
# VERSION: v1.0.2-UNIFORM-EXISTENCE-DENIAL
# AUTHORITY BOUNDARY: API tests override JWT authentication only in synthetic TestClient.
# TENANT POSTURE: Exact source checks remain mandatory in production helper.
# FAIL-CLOSED POSTURE: Missing authenticated session, source evidence or malformed body denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
