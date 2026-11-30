"""TITLE: WILSY HR18 signed candidate response real MongoDB lifecycle certification.
VERSION: v1.0.2-MODULE-SCOPED-EVENT-CONTRACT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify signed synthetic accept/decline event, revision, replay and tenant isolation in transactional canonical MongoDB.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_offer_candidate_response_real_mongo.py
COLLABORATION / OWNERSHIP: Canonical HiringLifecycleRegistry and HR18 signed candidate response command.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.2-MODULE-SCOPED-EVENT-CONTRACT exports the canonical event collection constant into module scope so transactional readback assertions execute.\nHISTORICAL CHANGELOG: v1.0.1-EXACT-COLLECTION-READBACK corrects canonical test collection and fixture import.\nHISTORICAL CHANGELOG: v1.0.0-RESPONSE-MONGO-READBACK-CERT validates signed synthetic responses, replay and exact-tenant isolation.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Ephemeral synthetic issuer keys and candidate records; no real communications, identity or employment.
TENANT BOUNDARY: Independent canonical tenant scope, revision and event idempotency.
AUTHORITY BOUNDARY: Synthetic authorization test double is not live candidate authentication or signature provider enrollment.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from datetime import datetime, timezone
from uuid import uuid4
import runpy
import os

import pytest
from pymongo import MongoClient

from tools.eos.saas.domain.hiring_lifecycle import OfferStatus
from tools.eos.saas.hr.hiring_lifecycle_registry import (
    HiringLifecycleRegistry, HiringLifecycleNotFound,
    CANDIDATE_COLLECTION, OFFER_COLLECTION, EVENT_COLLECTION,
)
from tools.eos.saas.hr.offer_candidate_portal_invitation import OfferPortalInvitationRegistry
from tools.eos.saas.hr import offer_candidate_response_command as command
case = runpy.run_path("tests/unit/test_hr18_offer_candidate_response_command.py")["case"]

URI = os.getenv("HIRING_TEST_MONGODB_URI", "")
NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)


@pytest.fixture
def exact_store():
    """Own a disposable real Mongo database and exact-current source collections."""
    if not URI:
        pytest.skip("HIRING_TEST_MONGODB_URI required for real-Mongo certification")
    client = MongoClient(URI, serverSelectionTimeoutMS=4000)
    db_name = "hr18_candidate_response_" + uuid4().hex[:18]
    db = client[db_name]
    HiringLifecycleRegistry.ensure_indexes(
        db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION], db[EVENT_COLLECTION],
    )
    reg = HiringLifecycleRegistry(
        db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION], db[EVENT_COLLECTION],
    )
    OfferPortalInvitationRegistry.ensure_indexes(
        db[OfferPortalInvitationRegistry.COLLECTION],
    )
    try:
        yield client, db, reg
    finally:
        client.drop_database(db_name)
        client.close()


@pytest.mark.parametrize("decision,target", [
    ("ACCEPT", OfferStatus.ACCEPTED), ("DECLINE", OfferStatus.DECLINED),
])
def test_signed_candidate_outcome_persists_once_and_replays(exact_store, monkeypatch, decision, target):
    """The same signed synthetic event may not produce two lifecycle mutations."""
    client, db, registry = exact_store
    synthetic_registry, invitations, source, signed, signer, trust = case(decision)
    signature = __import__("base64").b64encode(signer.sign(signed.signed_payload())).decode()
    monkeypatch.setattr(command, "authorize_candidate_offer_review",
                        lambda **kwargs: {"review_admitted": True, "candidate_id": source.candidate_id})
    with client.start_session() as session:
        session.with_transaction(lambda tx: registry.create_offer(
            synthetic_registry.current, actor_principal_id=synthetic_registry.current.prepared_by_principal_id,
            occurred_at=NOW, session=tx,
            idempotency_key="synthetic-response-create-idempotency",
        ))
    def apply(tx):
        return command.apply_verified_candidate_response(
            registry=registry, invitation_registry=invitations,
            source=source, authenticated_session_principal_id="PRINCIPAL-CAND-A",
            invitation_token="SYNTHETIC-TEST-TOKEN-NO-AUTHORITY",
            identity_attestation={}, identity_signature_base64="",
            approved_identity_issuer_trust={}, response=signed,
            response_signature_base64=signature,
            approved_signer_trust=trust,
            idempotency_key="synthetic-response-final-command",
            now=NOW, session=tx,
        )
    with client.start_session() as session:
        changed = session.with_transaction(apply)
    with client.start_session() as session:
        persisted = session.with_transaction(lambda tx: registry.get_offer(
            tenant_id=source.tenant_id, offer_id=source.offer_id, session=tx,
        ))
    assert changed.status is target and persisted.status is target
    assert persisted.revision == source.offer_revision + 1
    if decision == "ACCEPT":
        assert persisted.acceptance is not None and persisted.decline_evidence is None
    else:
        assert persisted.decline_evidence is not None and persisted.acceptance is None
    assert db[EVENT_COLLECTION].count_documents({
        "tenant_id": source.tenant_id, "aggregate_id": source.offer_id,
        "action": "OFFER_ACCEPTED" if decision == "ACCEPT" else "OFFER_DECLINED",
    }) == 1
    with client.start_session() as session:
        replay = session.with_transaction(apply)
    assert replay.fingerprint == persisted.fingerprint
    assert db[EVENT_COLLECTION].count_documents({
        "tenant_id": source.tenant_id, "aggregate_id": source.offer_id,
        "action": "OFFER_ACCEPTED" if decision == "ACCEPT" else "OFFER_DECLINED",
    }) == 1
    with client.start_session() as session:
        with pytest.raises(HiringLifecycleNotFound):
            session.with_transaction(lambda tx: registry.get_offer(
                tenant_id="TENANT-HR18-FOREIGN", offer_id=source.offer_id, session=tx,
            ))


# ARTIFACT: tests/integration/test_hr18_offer_candidate_response_real_mongo.py
# VERSION: v1.0.2-MODULE-SCOPED-EVENT-CONTRACT
# AUTHORITY BOUNDARY: Synthetic proof doubles do not confer live candidate IAM or actual signer custody.
# TENANT POSTURE: Exact-tenant current offer and immutable events with transactional replay.
# FAIL-CLOSED POSTURE: Foreign tenant cannot read decision; source revision and evidence remain immutable.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
