"""TITLE: WILSY HR18 candidate-only authenticated HTTP portal real MongoDB journey.
VERSION: v1.1.0-P256-CHALLENGE-HTTP-ISSUANCE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify synthetic candidate session, current offer, signed PDF custody, independent issuer proof and invitation through the mounted FastAPI review route.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_candidate_offer_portal_http_real_mongo.py
COLLABORATION / OWNERSHIP: Mounted HR18 candidate portal, canonical candidate/offer registry, evidence custody, candidate enrollment, issuer trust and invitation registry.
CERTIFICATION / UPDATE DATE: 2026-12-18.
CHANGELOG: v1.1.0-P256-CHALLENGE-HTTP-ISSUANCE adds real-Mongo authenticated HTTP proof that challenge issuance resolves the current candidate-owned P-256 credential and exact offer/document scope.\nHISTORICAL CHANGELOG: v1.0.1-CANONICAL-SOURCE-DIAGNOSTICS separately asserts exact source verification inside the real Mongo transaction before the HTTP projection.\nHISTORICAL CHANGELOG: v1.0.0-EXACT-HTTP-SOURCE-READBACK-CERT covers synthetic HTTP positive, cross-tenant and revoked-document denial.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Ephemeral Ed25519 issuer proof, synthetic BSON documents, no real user identities, DNS, SES or signed PDF storage.
TENANT BOUNDARY: All source reads share a real replica-set transaction and exact tenant, candidate, principal, offer revision and document digest.
AUTHORITY BOUNDARY: Mocked current EOS JWT and independently approved synthetic provider trust do not authorize production candidate sessions.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from datetime import datetime, timedelta, timezone
from uuid import uuid4
import os
import runpy

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest
from pymongo import MongoClient
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature, encode_dss_signature
import base64
import hashlib

from tools.eos.auth.authentication import get_current_identity
from tools.eos.auth.identity import SovereignIdentity
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.api import candidate_offer_portal_router as portal
from tools.eos.api.hiring_lifecycle_router import router as hiring_router
from tools.eos.saas.domain.hiring_lifecycle import CandidateApplication
from tools.eos.saas.domain.candidate_evidence import (
    CandidateEvidenceKind, CandidateEvidenceObjectMetadata,
)
from tools.eos.saas.hr.hiring_lifecycle_registry import CANDIDATE_COLLECTION, OFFER_COLLECTION
from tools.eos.saas.hr.candidate_evidence_registry import COLLECTION as EVIDENCE_COLLECTION
from tools.eos.saas.hr.offer_candidate_session_admission import CandidatePortalSessionAdmission
from tools.eos.saas.hr.offer_candidate_portal_invitation import OfferPortalInvitationRegistry
from tools.eos.saas.hr.candidate_offer_signing_authority import (
    CandidateP256SigningCredentialAuthority, CREDENTIALS, EVENTS, PROPOSALS,
)
from tools.eos.saas.hr.offer_candidate_response_s3_custody import (
    OfferCandidateResponseCustody, VersionedKmsCandidateResponseCustody,
)


class FakeVersionedResponseCustody(VersionedKmsCandidateResponseCustody):
    """Controlled custody double; real AWS certification remains separate."""

    def __init__(self, **_kwargs):
        self.body = None
        type(self).last = self

    def store_protected_response(self, *, scope, response_bytes, response_sha3_512):
        self.body = response_bytes
        return OfferCandidateResponseCustody(
            provider="aws_s3", storage_reference="fake-p256-custody-reference",
            storage_key="fake/p256-response.bin", object_version_id="fake-version-1",
            tenant_id=scope.tenant_id, offer_id=scope.offer_id,
            candidate_id=scope.candidate_id, offer_revision=scope.offer_revision,
            offer_fingerprint=scope.offer_fingerprint,
            document_sha3_512=scope.document_sha3_512,
            evidence_reference=scope.evidence_reference,
            response_sha3_512=response_sha3_512, byte_length=len(response_bytes),
            immutable=True,
        )

    def read_protected_bytes_for_scope(self, _scope, _reference):
        assert self.body is not None
        return self.body

    last = None


NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)
HELPERS = runpy.run_path("tests/unit/test_hr18_offer_candidate_response_command.py")
PROOF = runpy.run_path("tests/unit/test_hr18_offer_candidate_portal_review.py")["proof"]
URI = os.getenv("HIRING_TEST_MONGODB_URI", "")


def identity(principal, tenant):
    """Synthetic identity projection, not a valid login or candidate grant."""
    return SovereignIdentity(
        identity_id=principal, tenant_id=tenant,
        auth_method="JWT", status=PrincipalStatus.ACTIVE,
        roles=["CANDIDATE"], principal_scope="GLOBAL",
        workspace_id="CANDIDATE_PORTAL",
        membership_revision=1, capacity_revision=1,
        session_reference="synthetic-current-jwt-session",
    )


@pytest.fixture
def browser(monkeypatch):
    """Populate all isolated protected EOS reads in a disposable real Mongo database."""
    if not URI:
        pytest.skip("HIRING_TEST_MONGODB_URI required for HTTP Mongo certification")
    client = MongoClient(URI, serverSelectionTimeoutMS=4000)
    name = "hr18_portal_browser_" + uuid4().hex[:16]
    db = client[name]
    offer = HELPERS["offer"]()
    source = HELPERS["source_for"](offer)
    candidate = CandidateApplication(
        tenant_id=source.tenant_id, candidate_id=source.candidate_id,
        requisition_id=offer.requisition_id,
        candidate_profile_reference=source.candidate_profile_reference,
        source="SYNTHETIC", created_by_principal_id="PRINCIPAL-HR-MAKER",
        created_at=NOW - timedelta(days=1),
    )
    evidence = CandidateEvidenceObjectMetadata(
        tenant_id=source.tenant_id, candidate_id=source.candidate_id,
        evidence_id="EVID-HR18-PORTAL", evidence_version_id="EVID-VERSION-1",
        evidence_kind=CandidateEvidenceKind.SIGNED_OFFER,
        media_type="application/pdf", original_filename="synthetic-offer.pdf",
        byte_length=1200, content_digest_sha3_512=source.signed_document_sha3_512,
        storage_provider_id="S3-SYNTHETIC",
        storage_object_reference="synthetic:protected:object",
        object_version_reference="object-version-synthetic",
        provider_integrity_reference="synthetic-integrity-verified",
        ingestion_reference="INGEST-HR18-PORTAL",
        created_at=NOW - timedelta(hours=2),
        created_by_principal_id="PRINCIPAL-HR-CUSTODIAN",
        offer_id=source.offer_id,
        signature_verification_reference="synthetic-institutional-signer",
    )
    trust, claim, signature = PROOF(source)
    signing_key = ec.generate_private_key(ec.SECP256R1())
    signing_spki = signing_key.public_key().public_bytes(
        serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    signing_spki_b64 = base64.urlsafe_b64encode(signing_spki).decode().rstrip("=")
    credential_id = "H18CRED-PORTAL-1"
    signing_credentials = CandidateP256SigningCredentialAuthority(
        proposals=db[PROPOSALS], credentials=db[CREDENTIALS], events=db[EVENTS],
    )
    signing_credentials.ensure_indexes()
    db[CANDIDATE_COLLECTION].insert_one(candidate.to_dict())
    db[OFFER_COLLECTION].insert_one(offer.to_dict())
    db[EVIDENCE_COLLECTION].insert_one(evidence.to_dict())
    db["hr_offer_candidate_protected_review_sources"].insert_one({
        "tenant_id": source.tenant_id, "offer_id": source.offer_id,
        "candidate_id": source.candidate_id,
        "offer_revision": source.offer_revision, "status": "VERIFIED",
        "offer_fingerprint": offer.fingerprint,
        "candidate_profile_reference": source.candidate_profile_reference,
        "subject_binding_sha3_512": source.subject_binding_sha3_512,
        "evidence_id": evidence.evidence_id,
        "evidence_version_id": evidence.evidence_version_id,
        "signed_document_sha3_512": evidence.content_digest_sha3_512,
        "signed_document_custody_reference": source.signed_document_custody_reference,
    })
    enrollments = db[CandidatePortalSessionAdmission.COLLECTION]
    CandidatePortalSessionAdmission.ensure_indexes(enrollments)
    enrollments.insert_one({
        "tenant_id": source.tenant_id, "candidate_id": source.candidate_id,
        "principal_id": source.authenticated_candidate_principal_id,
        "role": "CANDIDATE", "state": "ACTIVE", "approval_state": "APPROVED",
        "enrolled_by_principal_id": "PRINCIPAL-ENROLLMENT-MAKER",
        "approved_by_principal_id": "PRINCIPAL-ENROLLMENT-CHECKER",
        "subject_binding_sha3_512": source.subject_binding_sha3_512,
        "enrollment_evidence_sha3_512": "c" * 128,
        "valid_from": NOW - timedelta(days=1),
        "valid_until": NOW + timedelta(days=1),
        "revoked_at": None,
    })
    db["hr_offer_candidate_identity_attestations"].insert_one({
        "tenant_id": source.tenant_id, "offer_id": source.offer_id,
        "candidate_id": source.candidate_id,
        "offer_revision": source.offer_revision,
        "candidate_principal_id": source.authenticated_candidate_principal_id,
        "claim": claim, "signature_base64": signature,
    })
    db["hr_offer_candidate_identity_issuer_trust"].insert_one(trust)
    db[CREDENTIALS].insert_one({
        "tenant_id": source.tenant_id, "candidate_id": source.candidate_id,
        "principal_id": source.authenticated_candidate_principal_id,
        "credential_id": credential_id, "public_key_spki": signing_spki_b64,
        "public_key_sha3_512": hashlib.sha3_512(signing_spki).hexdigest(),
        "status": "APPROVED", "revision": 1,
        "approved_at": NOW - timedelta(hours=1),
        "approved_by_principal_id": "PRINCIPAL-SIGNING-CHECKER",
        "revoked_at": None, "superseded_by_credential_id": None,
    })
    invitations = OfferPortalInvitationRegistry(db[OfferPortalInvitationRegistry.COLLECTION])
    OfferPortalInvitationRegistry.ensure_indexes(invitations.current)
    with client.start_session() as session:
        issued = session.with_transaction(lambda tx: invitations.issue(
            tenant_id=source.tenant_id, offer_id=source.offer_id,
            candidate_id=source.candidate_id,
            authenticated_candidate_principal_id=source.authenticated_candidate_principal_id,
            offer_revision=source.offer_revision,
            signed_document_sha3_512=source.signed_document_sha3_512,
            signed_custody_reference=source.signed_document_custody_reference,
            issuer_actor_id="PRINCIPAL-HR-DECIDER",
            expires_at=NOW + timedelta(hours=8), now=NOW, session=tx,
        ))
    app = FastAPI()
    app.include_router(hiring_router)
    app.dependency_overrides[get_current_identity] = lambda: identity(
        source.authenticated_candidate_principal_id, source.tenant_id,
    )
    monkeypatch.setattr(portal, "get_client", lambda: client)
    monkeypatch.setattr(portal, "get_database", lambda: db)
    class FixedClock:
        @staticmethod
        def now(tz):
            return NOW
    monkeypatch.setattr(portal, "datetime", FixedClock)
    try:
        with TestClient(app) as test_client:
            yield test_client, client, db, source, issued["invitation_token"], app
    finally:
        client.drop_database(name)
        client.close()


def path(source):
    """Canonical mounted candidate-only review route."""
    return f"/hr/hiring/candidate-portal/offers/{source.offer_id}/review"


def post(test_client, source, token, tenant=None):
    return test_client.post(
        path(source),
        headers={"X-Tenant-ID": tenant or source.tenant_id},
        json={"invitation_token": token},
    )


def challenge_post(test_client, source, token, decision="ACCEPT"):
    return test_client.post(
        f"/hr/hiring/candidate-portal/offers/{source.offer_id}/response-challenge",
        headers={"X-Tenant-ID": source.tenant_id},
        json={"invitation_token": token, "decision": decision},
    )


def test_synthetic_authorized_candidate_reads_signed_custody_only(browser):
    test_client, client, db, source, token, app = browser
    with client.start_session() as session:
        source_truth = session.with_transaction(lambda tx: portal._admit_review(
            db=db, tenant_id=source.tenant_id, offer_id=source.offer_id,
            identity=identity(source.authenticated_candidate_principal_id, source.tenant_id),
            token=token, now=NOW, session=tx,
        ))
    assert source_truth["review_admitted"] is True
    response = post(test_client, source, token)
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["review_admitted"] is True
    assert result["identity_verified"] is True
    assert result["document_sha3_512"] == source.signed_document_sha3_512
    assert result["offer_revision"] == source.offer_revision
    assert result["candidate_accepted"] is False
    assert result["employee_admitted"] is False
    assert "invitation_token" not in result
    assert "signed_document_custody_reference" not in result


def test_real_mongo_source_denies_foreign_tenant_and_candidate_principal(browser):
    test_client, client, db, source, token, app = browser
    other_tenant = post(test_client, source, token, tenant="TENANT-HR18-FOREIGN")
    assert other_tenant.status_code == 403
    app.dependency_overrides[get_current_identity] = lambda: identity(
        "PRINCIPAL-HR-OWNER", source.tenant_id,
    )
    other_principal = post(test_client, source, token)
    assert other_principal.status_code == 403


def test_revoked_invitation_and_stale_document_source_denied(browser):
    test_client, client, db, source, token, app = browser
    db[OfferPortalInvitationRegistry.COLLECTION].update_one(
        {"tenant_id": source.tenant_id, "offer_id": source.offer_id},
        {"$set": {"revoked_at": NOW}},
    )
    assert post(test_client, source, token).status_code == 403
    db[OfferPortalInvitationRegistry.COLLECTION].update_one(
        {"tenant_id": source.tenant_id, "offer_id": source.offer_id},
        {"$set": {"revoked_at": None}},
    )
    db["hr_offer_candidate_protected_review_sources"].update_one(
        {"tenant_id": source.tenant_id, "offer_id": source.offer_id},
        {"$set": {"signed_document_sha3_512": "f" * 128}},
    )
    assert post(test_client, source, token).status_code == 403


def test_real_mongo_authenticated_http_issues_exact_p256_challenge(browser):
    test_client, client, db, source, token, app = browser
    response = challenge_post(test_client, source, token)
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["algorithm"] == "ECDSA_P256_SHA256_WEBCRYPTO_P1363"
    assert result["offer_id"] == source.offer_id
    assert result["offer_revision"] == source.offer_revision
    assert result["document_sha3_512"] == source.signed_document_sha3_512
    assert result["decision"] == "ACCEPT"
    row = db[portal.SIGNING_CHALLENGES].find_one({
        "tenant_id": source.tenant_id, "challenge_id": result["challenge_id"],
    })
    assert row is not None
    assert row["candidate_id"] == source.candidate_id
    assert row["principal_id"] == source.authenticated_candidate_principal_id
    assert row["credential_id"] == "H18CRED-PORTAL-1"
    assert row["consumed_at"] is None


def test_real_mongo_authenticated_http_accepts_only_after_p256_custody_readback(browser, monkeypatch):
    test_client, client, db, source, token, app = browser
    private_key = ec.generate_private_key(ec.SECP256R1())
    spki = private_key.public_key().public_bytes(
        serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    db[CREDENTIALS].update_one(
        {"tenant_id": source.tenant_id, "candidate_id": source.candidate_id,
         "credential_id": "H18CRED-PORTAL-1"},
        {"$set": {"public_key_spki": base64.urlsafe_b64encode(spki).decode().rstrip("="),
                  "public_key_sha3_512": hashlib.sha3_512(spki).hexdigest()}},
    )
    monkeypatch.setenv("WILSY_HR18_RESPONSE_S3_BUCKET", "synthetic-response-bucket")
    monkeypatch.setenv(
        "WILSY_HR18_RESPONSE_KMS_KEY_ARN",
        "arn:aws:kms:af-south-1:123456789012:key/12345678-1234-1234-1234-123456789012",
    )
    monkeypatch.setattr(portal, "VersionedKmsCandidateResponseCustody", FakeVersionedResponseCustody)
    challenge = challenge_post(test_client, source, token)
    assert challenge.status_code == 200, challenge.text
    issued = challenge.json()
    payload = base64.urlsafe_b64decode(issued["payload_base64url"] + "==")
    signature_der = private_key.sign(payload, ec.ECDSA(hashes.SHA256()))
    r, s = decode_dss_signature(signature_der)
    raw_signature = r.to_bytes(32, "big") + s.to_bytes(32, "big")
    response = test_client.post(
        f"/hr/hiring/candidate-portal/offers/{source.offer_id}/respond",
        headers={"X-Tenant-ID": source.tenant_id, "Idempotency-Key": "p256-accept-portal-001"},
        json={
            "invitation_token": token, "challenge_id": issued["challenge_id"],
            "challenge_payload_base64url": issued["payload_base64url"],
            "challenge_signature_base64url": base64.urlsafe_b64encode(raw_signature).decode().rstrip("="),
            "decision": "ACCEPT",
        },
    )
    assert response.status_code == 200, response.text
    result = response.json()
    assert result["candidate_accepted"] is True
    assert result["employee_admitted"] is False
    assert result["iam_granted"] is False
    offer = db[OFFER_COLLECTION].find_one({"tenant_id": source.tenant_id, "offer_id": source.offer_id})
    assert offer["status"] == "ACCEPTED"
    assert FakeVersionedResponseCustody.last is not None
    assert FakeVersionedResponseCustody.last.body.startswith(b"{")


# ARTIFACT: tests/integration/test_hr18_candidate_offer_portal_http_real_mongo.py
# VERSION: v1.1.0-P256-CHALLENGE-HTTP-ISSUANCE
# AUTHORITY BOUNDARY: Synthetic trust-seeded MongoDB TestClient is not admitted live signer or candidate identity authority.
# TENANT POSTURE: Real transaction, exact offer, protected PDF, issuer trust, principal, revision and invitation all required.
# FAIL-CLOSED POSTURE: Revoked token, changed digest, foreign principal and tenant deny; challenge issuance is exact-scope and unconsumed.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
