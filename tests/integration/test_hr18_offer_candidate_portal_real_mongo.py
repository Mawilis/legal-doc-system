"""TITLE: WILSY HR18 authenticated candidate portal invitation real MongoDB certification.
VERSION: v1.0.0-PORTAL-INVITATION-REAL-MONGO
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify exact candidate principal, revision, token, expiry and revocation against actual Mongo transactions.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_offer_candidate_portal_real_mongo.py
COLLABORATION / OWNERSHIP: Protected offer portal invitation registry and HR18 release CI.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.0-PORTAL-INVITATION-REAL-MONGO certifies genuine persisted invitation lifecycle and wrong-candidate, replay, expiry and revocation denials using only synthetic records.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No real candidate profile, identity document or email contact.
TENANT BOUNDARY: Two distinct synthetic tenants; source keys and principals never cross over.
AUTHORITY BOUNDARY: Caller admission and real candidate identity trust remain external gates.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from datetime import datetime, timedelta, timezone
import os
from uuid import uuid4

import pytest
from pymongo import MongoClient

from tools.eos.saas.hr.offer_candidate_portal_invitation import (
    OfferPortalInvitationRegistry, OfferPortalInvitationError,
)

NOW = datetime(2026, 11, 30, 17, tzinfo=timezone.utc)
TENANT = "TENANT-HR18-PORTAL-A"
OFFER = "OFFER-HR18-PORTAL-A"
CANDIDATE = "CAND-HR18-PORTAL-A"
PRINCIPAL = "PRINCIPAL-CAND-A"
DIGEST = "b" * 128


@pytest.fixture
def registry():
    uri = os.getenv("HIRING_TEST_MONGODB_URI")
    if not uri:
        pytest.skip("Real MongoDB replica-set URI required")
    client = MongoClient(uri, serverSelectionTimeoutMS=4000)
    name = "hr18_portal_" + uuid4().hex[:16]
    db = client[name]
    service = OfferPortalInvitationRegistry(db[OfferPortalInvitationRegistry.COLLECTION])
    OfferPortalInvitationRegistry.ensure_indexes(service.current)
    try:
        yield client, service
    finally:
        client.drop_database(name)
        client.close()


def issue(client, service):
    with client.start_session() as session:
        return session.with_transaction(lambda tx: service.issue(
            tenant_id=TENANT, offer_id=OFFER, candidate_id=CANDIDATE,
            authenticated_candidate_principal_id=PRINCIPAL,
            offer_revision=4, signed_document_sha3_512=DIGEST,
            signed_custody_reference="protected:custody:offer-4",
            issuer_actor_id="PRINCIPAL-HR-DECIDER",
            expires_at=NOW + timedelta(days=1), now=NOW, session=tx,
        ))


def view(client, service, token, *, tenant=TENANT, principal=PRINCIPAL,
         revision=4, digest=DIGEST, now=NOW):
    with client.start_session() as session:
        return session.with_transaction(lambda tx: service.authorize_view(
            tenant_id=tenant, offer_id=OFFER, offer_revision=revision,
            authenticated_candidate_principal_id=principal,
            invitation_token=token, signed_document_sha3_512=digest,
            now=now, session=tx,
        ))


def test_portal_token_is_digest_only_and_principal_gated(registry):
    client, service = registry
    issued = issue(client, service)
    token = issued["invitation_token"]
    stored = service.current.find_one({"tenant_id": TENANT, "offer_id": OFFER})
    assert token not in repr(stored)
    assert len(stored["token_sha3_512"]) == 128
    admitted = view(client, service, token)
    assert admitted["candidate_id"] == CANDIDATE
    assert admitted["signed_document_sha3_512"] == DIGEST
    assert admitted["candidate_accepted"] is False
    assert admitted["employee_admitted"] is False


@pytest.mark.parametrize("override", [
    {"tenant": "TENANT-HR18-PORTAL-B"},
    {"principal": "PRINCIPAL-CAND-B"},
    {"revision": 5},
    {"digest": "c" * 128},
    {"now": NOW + timedelta(days=2)},
])
def test_wrong_tenant_principal_revision_document_or_expiry_denied(registry, override):
    client, service = registry
    token = issue(client, service)["invitation_token"]
    with pytest.raises(OfferPortalInvitationError, match="OFFER_PORTAL_INVITATION_NOT_ADMITTED"):
        view(client, service, token, **override)


def test_wrong_token_and_duplicate_revision_denied(registry):
    client, service = registry
    token = issue(client, service)["invitation_token"]
    with pytest.raises(OfferPortalInvitationError):
        view(client, service, token + "x")
    with pytest.raises(OfferPortalInvitationError, match="OFFER_PORTAL_REVISION_ALREADY_ISSUED"):
        issue(client, service)


def test_authorized_revocation_persists_and_disables_view(registry):
    client, service = registry
    token = issue(client, service)["invitation_token"]
    with client.start_session() as session:
        revoked = session.with_transaction(lambda tx: service.revoke(
            tenant_id=TENANT, offer_id=OFFER, offer_revision=4,
            authorized_actor_id="PRINCIPAL-HR-DECIDER",
            now=NOW + timedelta(minutes=5), session=tx,
        ))
    assert revoked["state"] == "REVOKED"
    with pytest.raises(OfferPortalInvitationError, match="OFFER_PORTAL_INVITATION_NOT_ADMITTED"):
        view(client, service, token)
    with client.start_session() as session:
        with pytest.raises(OfferPortalInvitationError, match="OFFER_PORTAL_REVISION_NOT_ACTIVE"):
            session.with_transaction(lambda tx: service.revoke(
                tenant_id=TENANT, offer_id=OFFER, offer_revision=4,
                authorized_actor_id="PRINCIPAL-HR-DECIDER",
                now=NOW + timedelta(minutes=6), session=tx,
            ))


# ARTIFACT: tests/integration/test_hr18_offer_candidate_portal_real_mongo.py
# VERSION: v1.0.0-PORTAL-INVITATION-REAL-MONGO
# AUTHORITY BOUNDARY: Invitation issuance tests do not assert external identity or legal signature.
# TENANT POSTURE: Wrong tenant, candidate principal, offer revision and document denied.
# FAIL-CLOSED POSTURE: Expiry, revocation and token mismatch block protected view.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
