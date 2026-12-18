"""TITLE: WILSY HR18 candidate P-256 single-use challenge real-Mongo certification.
VERSION: v1.0.0-HR18-CANDIDATE-P256-SINGLE-USE-CHALLENGE-CERT
AUTHORITY: Wilsy OS Core Governance and canonical HR18 signing challenge authority.
EPITOME: Certify exact offer binding, signature verification, expiry, revocation,
         supersession, replay denial and concurrent one-time consumption.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_candidate_signing_challenge_real_mongo.py
COLLABORATION / OWNERSHIP: HR18 candidate challenge authority and disposable Mongo replica-set certification.
CERTIFICATION / UPDATE DATE: 2026-12-18
CHANGELOG: v1.0.0-HR18-CANDIDATE-P256-SINGLE-USE-CHALLENGE-CERT certifies durable
         challenge lifecycle without offer acceptance, employee admission or IAM grant.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; ECTA.
SECURITY / PRIVACY POSTURE: Synthetic opaque identifiers and ephemeral P-256 keys only.
TENANT BOUNDARY: Every challenge and event is exact tenant, candidate, principal, offer and revision scoped.
AUTHORITY BOUNDARY: Candidate session and checker authority are fixtures; no production authentication is claimed.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

import base64
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import hashlib
import os
from uuid import uuid4

import pytest
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
from pymongo import MongoClient

from tools.eos.saas.hr.candidate_offer_signing_authority import (
    CREDENTIALS, EVENTS, PROPOSALS, CandidateP256SigningCredentialAuthority,
    CandidateSigningCredentialScope,
)
from tools.eos.saas.hr.candidate_offer_signing_challenge import (
    CHALLENGES, EVENTS as CHALLENGE_EVENTS, CandidateOfferChallengeScope,
    CandidateOfferSigningChallengeAuthority, CandidateSigningChallengeError,
)


NOW = datetime(2026, 12, 18, 12, tzinfo=timezone.utc)
URI = os.environ.get("HIRING_TEST_MONGODB_URI", "")
TENANT = "TENANT-HR18-CHALLENGE-A"
CANDIDATE = "CANDIDATE-HR18-CHALLENGE-A"
PRINCIPAL = "PRINCIPAL-HR18-CHALLENGE-A"
OFFER = "OFFER-HR18-CHALLENGE-A"
OFFER_FP = "a" * 128
DOCUMENT_FP = "b" * 128


def _scope(credential_id: str = "CRED-HR18-CHALLENGE-A") -> CandidateOfferChallengeScope:
    return CandidateOfferChallengeScope(
        TENANT, CANDIDATE, PRINCIPAL, credential_id, OFFER, 4, OFFER_FP, DOCUMENT_FP,
    )


def _enroll(service, scope: CandidateOfferChallengeScope, session):
    key = ec.generate_private_key(ec.SECP256R1())
    public_der = key.public_key().public_bytes(
        serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    public_text = base64.urlsafe_b64encode(public_der).decode("ascii").rstrip("=")
    credential_scope = CandidateSigningCredentialScope(
        scope.tenant_id, scope.candidate_id, scope.principal_id, scope.credential_id,
    )
    fingerprint = hashlib.sha3_512(public_der).hexdigest()
    claim = service.enrollment_claim(
        scope=credential_scope, public_key_spki=public_text,
        public_key_sha3_512=fingerprint,
    )
    der_signature = key.sign(claim, ec.ECDSA(hashes.SHA256()))
    r, s = decode_dss_signature(der_signature)
    proof = base64.urlsafe_b64encode(r.to_bytes(32, "big") + s.to_bytes(32, "big")).decode("ascii").rstrip("=")
    proposal = service.propose(
        scope=credential_scope, public_key_spki_base64url=public_text,
        proof_signature_base64url=proof, enrolled_at=NOW, session=session,
    )
    approved = service.approve(
        tenant_id=scope.tenant_id, proposal_id=proposal["proposal_id"],
        approver_principal_id="HR18-CHECKER", expected_revision=1,
        approved_at=NOW, session=session,
    )
    return key, approved


@pytest.fixture
def challenge_authority():
    if not URI:
        pytest.skip("HIRING_TEST_MONGODB_URI required for HR18 challenge certification")
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    database = client["hr18_candidate_challenge_" + uuid4().hex[:16]]
    credentials = CandidateP256SigningCredentialAuthority(
        proposals=database[PROPOSALS], credentials=database[CREDENTIALS], events=database[EVENTS],
    )
    credentials.ensure_indexes()
    service = CandidateOfferSigningChallengeAuthority(
        challenges=database[CHALLENGES], events=database[CHALLENGE_EVENTS],
        credential_authority=credentials,
    )
    service.ensure_indexes()
    try:
        yield client, database, credentials, service
    finally:
        client.drop_database(database.name)
        client.close()


def _transaction(client, callback):
    with client.start_session() as session:
        return session.with_transaction(callback)


def _issued(client, credentials, service, scope=None, ttl=300):
    scope = scope or _scope()
    key = _transaction(client, lambda tx: _enroll(credentials, scope, tx))[0]
    challenge = _transaction(client, lambda tx: service.issue(scope=scope, issued_at=NOW,
                                                               ttl_seconds=ttl, session=tx))
    return scope, key, challenge


def _signature(key, challenge):
    der = key.sign(base64.urlsafe_b64decode(challenge["payload_base64url"] + "=="), ec.ECDSA(hashes.SHA256()))
    r, s = decode_dss_signature(der)
    return base64.urlsafe_b64encode(r.to_bytes(32, "big") + s.to_bytes(32, "big")).decode("ascii").rstrip("=")


def test_issue_consume_and_readback_are_exactly_bound(challenge_authority):
    client, database, credentials, service = challenge_authority
    scope, key, challenge = _issued(client, credentials, service)
    result = _transaction(client, lambda tx: service.consume(
        scope=scope, challenge_id=challenge["challenge_id"],
        payload_base64url=challenge["payload_base64url"], signature_base64url=_signature(key, challenge),
        consumed_at=NOW + timedelta(seconds=1), session=tx,
    ))
    assert result["status"] == "CONSUMED"
    stored = database[CHALLENGES].find_one({"tenant_id": TENANT, "challenge_id": challenge["challenge_id"]})
    assert stored["consumed_at"] is not None
    assert database[CHALLENGE_EVENTS].count_documents({"challenge_id": challenge["challenge_id"], "event_type": "CONSUMED"}) == 1


def test_replay_and_foreign_offer_scope_are_denied(challenge_authority):
    client, _database, credentials, service = challenge_authority
    scope, key, challenge = _issued(client, credentials, service)
    signature = _signature(key, challenge)
    consume = lambda: _transaction(client, lambda tx: service.consume(
        scope=scope, challenge_id=challenge["challenge_id"],
        payload_base64url=challenge["payload_base64url"], signature_base64url=signature,
        consumed_at=NOW + timedelta(seconds=1), session=tx,
    ))
    consume()
    with pytest.raises(CandidateSigningChallengeError, match="NOT_CURRENT"):
        consume()
    foreign = CandidateOfferChallengeScope(TENANT, CANDIDATE, PRINCIPAL, scope.credential_id,
                                           "OFFER-HR18-FOREIGN", 4, OFFER_FP, DOCUMENT_FP)
    with pytest.raises(CandidateSigningChallengeError, match="NOT_CURRENT"):
        _transaction(client, lambda tx: service.consume(
            scope=foreign, challenge_id=challenge["challenge_id"],
            payload_base64url=challenge["payload_base64url"], signature_base64url=signature,
            consumed_at=NOW + timedelta(seconds=1), session=tx,
        ))


def test_expired_revoked_and_superseded_credentials_deny(challenge_authority):
    client, _database, credentials, service = challenge_authority
    scope, key, challenge = _issued(client, credentials, service, ttl=1)
    with pytest.raises(CandidateSigningChallengeError, match="EXPIRED"):
        _transaction(client, lambda tx: service.consume(
            scope=scope, challenge_id=challenge["challenge_id"],
            payload_base64url=challenge["payload_base64url"], signature_base64url=_signature(key, challenge),
            consumed_at=NOW + timedelta(seconds=2), session=tx,
        ))
    old_scope, old_key, old_challenge = _issued(
        client, credentials, service, scope=_scope("CRED-HR18-CHALLENGE-SUPERSEDED-1"),
    )
    _issued(client, credentials, service, scope=_scope("CRED-HR18-CHALLENGE-SUPERSEDED-2"))
    with pytest.raises(CandidateSigningChallengeError, match="CREDENTIAL_NOT_CURRENT"):
        _transaction(client, lambda tx: service.consume(
            scope=old_scope, challenge_id=old_challenge["challenge_id"],
            payload_base64url=old_challenge["payload_base64url"], signature_base64url=_signature(old_key, old_challenge),
            consumed_at=NOW + timedelta(seconds=1), session=tx,
        ))
    scope2, key2, challenge2 = _issued(client, credentials, service, scope=_scope("CRED-HR18-CHALLENGE-B"))
    _transaction(client, lambda tx: credentials.revoke(
        scope=CandidateSigningCredentialScope(scope2.tenant_id, scope2.candidate_id, scope2.principal_id, scope2.credential_id),
        actor_principal_id="HR18-REVOKER", expected_revision=1,
        revoked_at=NOW, reason="Candidate credential revoked for certification", session=tx,
    ))
    with pytest.raises(CandidateSigningChallengeError, match="CREDENTIAL_NOT_CURRENT"):
        _transaction(client, lambda tx: service.consume(
            scope=scope2, challenge_id=challenge2["challenge_id"],
            payload_base64url=challenge2["payload_base64url"], signature_base64url=_signature(key2, challenge2),
            consumed_at=NOW + timedelta(seconds=1), session=tx,
        ))


def test_concurrent_consumption_allows_exactly_one_success(challenge_authority):
    client, database, credentials, service = challenge_authority
    scope, key, challenge = _issued(client, credentials, service)
    signature = _signature(key, challenge)

    def consume():
        try:
            return "CONSUMED", _transaction(client, lambda tx: service.consume(
                scope=scope, challenge_id=challenge["challenge_id"],
                payload_base64url=challenge["payload_base64url"], signature_base64url=signature,
                consumed_at=NOW + timedelta(seconds=1), session=tx,
            ))
        except Exception as exc:
            return "DENIED", type(exc).__name__

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(lambda _unused: consume(), (1, 2)))
    assert [status for status, _value in outcomes].count("CONSUMED") == 1
    assert database[CHALLENGE_EVENTS].count_documents({"challenge_id": challenge["challenge_id"], "event_type": "CONSUMED"}) == 1


# ARTIFACT: tests/integration/test_hr18_candidate_signing_challenge_real_mongo.py
# VERSION: v1.0.0-HR18-CANDIDATE-P256-SINGLE-USE-CHALLENGE-CERT
# AUTHORITY BOUNDARY: Challenge proof only; no offer acceptance, employee admission or IAM.
# TENANT POSTURE: Exact tenant, candidate, principal, credential, offer and revision binding.
# FAIL-CLOSED POSTURE: Expiry, revocation, supersession, mismatch, replay and concurrency deny.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
