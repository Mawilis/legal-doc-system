"""TITLE: WILSY HR18 candidate-only protected signed PDF HTTP certification.
VERSION: v1.0.0-HR18-PDF-DUAL-READ-ADMISSION-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify candidate-only POST PDF readback never returns public object keys and rechecks current authenticated offer/identity after protected storage read.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_candidate_offer_document_router.py
COLLABORATION / OWNERSHIP: Mounted candidate portal, canonical EOS current identity, encrypted S3 custody reader and immutable signed offer source.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-HR18-PDF-DUAL-READ-ADMISSION-CERT verifies guarded PDF response, no-store, revoked snapshot denial, missing KMS config, malformed body and session denial using synthetic bytes.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: Synthetic PDF bytes, fake protected reader and no actual AWS, candidate or signer access.
TENANT BOUNDARY: Both authorization snapshots receive exact authenticated candidate scope and invitation; no public URL or user-supplied storage path.
AUTHORITY BOUNDARY: Test identity override never represents live JWT, trust issuer, real employee or provider signature.
FINANCIAL AUTHORITY BOUNDARY: No execution or payroll.
"""

from io import BytesIO
from types import SimpleNamespace

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
import pytest

from tools.eos.auth.authentication import get_current_identity
from tools.eos.auth.identity import SovereignIdentity
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.api import candidate_offer_portal_router as portal
from tools.eos.api.hiring_lifecycle_router import router as hiring_router

TENANT = "TENANT-HR18-PDF-SYNTHETIC"
OFFER = "OFFER-HR18-PDF-SYNTHETIC"
PATH = f"/hr/hiring/candidate-portal/offers/{OFFER}/document"
TOKEN = "SYNTHETIC-INVITATION-TOKEN-NOT-A-CREDENTIAL-001"
PDF = b"%PDF-1.4\n1 0 obj <</Type /Catalog>>\nendobj\n%%EOF"


class Session:
    """Fake current snapshot owner; no network mutation."""

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def with_transaction(self, callback, **_):
        return callback(self)


class Client:
    """No-network simulated transaction client."""

    def start_session(self):
        return Session()


def identity():
    """Synthetic identity projection, no candidate credential."""
    return SovereignIdentity(
        identity_id="PRINCIPAL-CANDIDATE-PDF",
        tenant_id=TENANT, auth_method="GLOBAL_SESSION",
        status=PrincipalStatus.ACTIVE,
        principal_scope="GLOBAL", roles=["CANDIDATE"],
        workspace_id="CANDIDATE_PORTAL",
        membership_revision=1, capacity_revision=1,
        session_reference="synthetic-current-session",
    )


@pytest.fixture
def browser(monkeypatch):
    app = FastAPI()
    app.include_router(hiring_router)
    app.dependency_overrides[get_current_identity] = identity
    monkeypatch.setattr(portal, "get_client", lambda: Client())
    monkeypatch.setattr(portal, "get_database", lambda: {"synthetic": True})
    monkeypatch.setenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_BUCKET", "synthetic-evidence-bucket")
    monkeypatch.setenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_REGION", "af-south-1")
    monkeypatch.setenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_KMS_KEY_ID", "synthetic-kms-id")
    seen = []
    custody = SimpleNamespace(
        evidence_id="EVID-HR18-PDF", evidence_version_id="VERSION-HR18-1",
        content_digest_sha3_512="a" * 128,
    )
    def admitted(**kwargs):
        seen.append(kwargs)
        assert kwargs["tenant_id"] == TENANT
        assert kwargs["offer_id"] == OFFER
        assert kwargs["identity"].identity_id == "PRINCIPAL-CANDIDATE-PDF"
        assert kwargs["token"] == TOKEN
        return custody
    monkeypatch.setattr(portal, "_authorized_document_metadata", admitted)

    spools = []
    class Storage:
        def __init__(self, config):
            assert config.region == "af-south-1"
        def read_verified_object(self, metadata):
            assert metadata is custody
            spool = BytesIO(PDF)
            spools.append(spool)
            return spool
    monkeypatch.setattr(portal, "CandidateEvidenceS3StorageAdapter", Storage)
    with TestClient(app) as client:
        yield client, app, monkeypatch, seen, spools


def post(client):
    """Call protected POST with token only in JSON body."""
    return client.post(
        PATH, headers={"X-Tenant-ID": TENANT},
        json={"invitation_token": TOKEN},
    )


def test_candidate_gets_protected_pdf_only_after_two_current_source_reads(browser):
    client, app, monkeypatch, seen, spools = browser
    response = post(client)
    assert response.status_code == 200, response.text
    assert response.content == PDF
    assert response.headers["content-type"].startswith("application/pdf")
    assert "no-store" in response.headers["cache-control"]
    assert response.headers["x-content-type-options"] == "nosniff"
    assert "WILSY-Offer.pdf" in response.headers["content-disposition"]
    assert len(seen) == 2
    assert spools[0].closed
    assert TOKEN not in response.text


def test_revocation_after_object_read_denies_and_closes_protected_spool(browser):
    client, app, monkeypatch, seen, spools = browser
    original = portal._authorized_document_metadata
    def revoked(**kwargs):
        if seen:
            raise HTTPException(status_code=403, detail="HR18_CANDIDATE_REVIEW_NOT_ADMITTED")
        return original(**kwargs)
    monkeypatch.setattr(portal, "_authorized_document_metadata", revoked)
    response = post(client)
    assert response.status_code == 403
    assert len(seen) == 1
    assert spools and spools[0].closed


def test_missing_config_denies_before_any_source_or_provider_read(browser, monkeypatch):
    client, app, patched, seen, spools = browser
    monkeypatch.delenv("WILSY_HR_CANDIDATE_EVIDENCE_S3_KMS_KEY_ID")
    response = post(client)
    assert response.status_code == 503
    assert not seen
    assert not spools


def test_non_candidate_current_session_denies_at_auth_boundary(browser):
    client, app, monkeypatch, seen, spools = browser
    def deny():
        raise HTTPException(status_code=401, detail="AUTHENTICATION_REQUIRED")
    app.dependency_overrides[get_current_identity] = deny
    response = post(client)
    assert response.status_code == 401
    assert not seen
    assert not spools


def test_body_cannot_supply_storage_ref_or_principal(browser):
    client, app, monkeypatch, seen, spools = browser
    response = client.post(
        PATH, headers={"X-Tenant-ID": TENANT},
        json={"invitation_token": TOKEN,
              "storage_object_reference": "s3://foreign/private",
              "authenticated_principal_id": "PRINCIPAL-OWNER"},
    )
    assert response.status_code == 422
    assert not seen


# ARTIFACT: tests/unit/test_hr18_candidate_offer_document_router.py
# VERSION: v1.0.0-HR18-PDF-DUAL-READ-ADMISSION-CERT
# AUTHORITY BOUNDARY: All access and storage adapters are synthetic test doubles; no real issuer or signer approved.
# TENANT POSTURE: No browser-provided storage path, principal, candidate or document versions.
# FAIL-CLOSED POSTURE: Invalid session, missing KMS, changed authorization or forged fields never stream a PDF.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
