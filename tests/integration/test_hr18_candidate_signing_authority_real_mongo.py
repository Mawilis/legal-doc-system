"""TITLE: WILSY HR18 candidate P-256 credential authority real-Mongo certification.
VERSION: v1.0.1-HR18-CANDIDATE-P256-REAL-MONGO-CERT
AUTHORITY: Wilsy OS Core Governance and canonical HR18 candidate signing authority.
EPITOME: Certify durable candidate-owned P-256 enrollment, independent approval,
          atomic replacement, revocation, replay denial and tenant isolation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_candidate_signing_authority_real_mongo.py
COLLABORATION / OWNERSHIP: HR18 candidate signing authority and disposable Mongo replica-set certification.
CERTIFICATION / UPDATE DATE: 2026-12-17
CHANGELOG: v1.0.1-HR18-CANDIDATE-P256-REAL-MONGO-CERT uses real PyMongo session
          semantics for durable post-transaction readback; no browser signing, offer acceptance,
          employee admission or IAM grant is introduced.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; ECTA.
SECURITY / PRIVACY POSTURE: Ephemeral public keys and opaque identifiers only.
TENANT BOUNDARY: Every read, write, lifecycle event and current lookup is exact-tenant and exact-candidate scoped.
AUTHORITY BOUNDARY: Synthetic candidate session and checker identities are test fixtures, not production authority.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

import base64
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import os
from uuid import uuid4

import pytest
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
from pymongo import MongoClient

from tools.eos.saas.hr.candidate_offer_signing_authority import (
    CREDENTIALS,
    EVENTS,
    PROPOSALS,
    CandidateP256SigningCredentialAuthority,
    CandidateSigningCredentialError,
    CandidateSigningCredentialScope,
)


NOW = datetime(2026, 12, 17, 12, tzinfo=timezone.utc)
URI = os.environ.get("HIRING_TEST_MONGODB_URI", "")


def _credential(authority: CandidateP256SigningCredentialAuthority, *, tenant: str,
                candidate: str, principal: str, credential: str, session: object) -> dict:
    scope = CandidateSigningCredentialScope(tenant, candidate, principal, credential)
    key = ec.generate_private_key(ec.SECP256R1())
    public_der = key.public_key().public_bytes(
        serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    public_text = base64.urlsafe_b64encode(public_der).decode("ascii").rstrip("=")
    fingerprint = hashlib.sha3_512(public_der).hexdigest()
    claim = authority.enrollment_claim(
        scope=scope, public_key_spki=public_text,
        public_key_sha3_512=fingerprint,
    )
    der_signature = key.sign(claim, ec.ECDSA(hashes.SHA256()))
    r, s = decode_dss_signature(der_signature)
    raw_signature = r.to_bytes(32, "big") + s.to_bytes(32, "big")
    proof = base64.urlsafe_b64encode(raw_signature).decode("ascii").rstrip("=")
    return authority.propose(
        scope=scope, public_key_spki_base64url=public_text,
        proof_signature_base64url=proof, enrolled_at=NOW, session=session,
    )


@pytest.fixture
def authority():
    if not URI:
        pytest.skip("HIRING_TEST_MONGODB_URI required for HR18 P-256 Mongo certification")
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    database = client["hr18_candidate_p256_" + uuid4().hex[:16]]
    service = CandidateP256SigningCredentialAuthority(
        proposals=database[PROPOSALS], credentials=database[CREDENTIALS],
        events=database[EVENTS],
    )
    service.ensure_indexes()
    try:
        yield client, database, service
    finally:
        client.drop_database(database.name)
        client.close()


def _transaction(client, callback):
    with client.start_session() as session:
        return session.with_transaction(callback)


def test_enrollment_and_independent_approval_persist(authority):
    client, database, service = authority
    scope = CandidateSigningCredentialScope("TENANT-HR18-A", "CANDIDATE-A", "PRINCIPAL-A", "CRED-A")
    proposal = _transaction(client, lambda tx: _credential(service, tenant=scope.tenant_id,
                                                           candidate=scope.candidate_id,
                                                           principal=scope.principal_id,
                                                           credential=scope.credential_id,
                                                           session=tx))
    assert database[PROPOSALS].find_one({"proposal_id": proposal["proposal_id"]})["status"] == "SUBMITTED"
    approved = _transaction(client, lambda tx: service.approve(
        tenant_id=scope.tenant_id, proposal_id=proposal["proposal_id"],
        approver_principal_id="HR-CHECKER-A", expected_revision=1,
        approved_at=NOW, session=tx,
    ))
    assert approved["status"] == "APPROVED"
    stored = database[CREDENTIALS].find_one({"credential_id": scope.credential_id})
    assert stored["status"] == "APPROVED"
    assert stored["tenant_id"] == scope.tenant_id
    assert database[EVENTS].count_documents({
        "tenant_id": scope.tenant_id, "credential_id": scope.credential_id,
        "event_type": "APPROVED",
    }) == 1


def test_replacement_supersedes_previous_and_cross_scope_reads_deny(authority):
    client, database, service = authority
    first = CandidateSigningCredentialScope("TENANT-HR18-B", "CANDIDATE-B", "PRINCIPAL-B", "CRED-B1")
    second = CandidateSigningCredentialScope("TENANT-HR18-B", "CANDIDATE-B", "PRINCIPAL-B", "CRED-B2")
    for scope in (first, second):
        proposal = _transaction(client, lambda tx, s=scope: _credential(
            service, tenant=s.tenant_id, candidate=s.candidate_id,
            principal=s.principal_id, credential=s.credential_id, session=tx,
        ))
        _transaction(client, lambda tx, p=proposal: service.approve(
            tenant_id=first.tenant_id, proposal_id=p["proposal_id"],
            approver_principal_id="HR-CHECKER-B", expected_revision=1,
            approved_at=NOW, session=tx,
        ))
    assert database[CREDENTIALS].count_documents({
        "tenant_id": first.tenant_id, "candidate_id": first.candidate_id,
        "principal_id": first.principal_id, "status": "APPROVED",
    }) == 1
    assert database[CREDENTIALS].find_one({"credential_id": first.credential_id})["status"] == "SUPERSEDED"
    assert service.current(scope=second, session=None)["credential_id"] == second.credential_id
    foreign = CandidateSigningCredentialScope("TENANT-HR18-FOREIGN", "CANDIDATE-B", "PRINCIPAL-B", "CRED-B2")
    with pytest.raises(CandidateSigningCredentialError, match="CREDENTIAL_NOT_CURRENT"):
        service.current(scope=foreign, session=None)


def test_revocation_is_durable_and_replay_denied(authority):
    client, database, service = authority
    scope = CandidateSigningCredentialScope("TENANT-HR18-C", "CANDIDATE-C", "PRINCIPAL-C", "CRED-C")
    proposal = _transaction(client, lambda tx: _credential(
        service, tenant=scope.tenant_id, candidate=scope.candidate_id,
        principal=scope.principal_id, credential=scope.credential_id, session=tx,
    ))
    _transaction(client, lambda tx: service.approve(
        tenant_id=scope.tenant_id, proposal_id=proposal["proposal_id"],
        approver_principal_id="HR-CHECKER-C", expected_revision=1,
        approved_at=NOW, session=tx,
    ))
    with pytest.raises(CandidateSigningCredentialError, match="PROPOSAL_NOT_CURRENT"):
        _transaction(client, lambda tx: service.approve(
            tenant_id=scope.tenant_id, proposal_id=proposal["proposal_id"],
            approver_principal_id="HR-CHECKER-C", expected_revision=1,
            approved_at=NOW, session=tx,
        ))
    revoked = _transaction(client, lambda tx: service.revoke(
        scope=scope, actor_principal_id="HR-REVOKER-C", expected_revision=1,
        revoked_at=NOW, reason="Withdraw compromised candidate credential", session=tx,
    ))
    assert revoked["status"] == "REVOKED"
    assert database[EVENTS].count_documents({
        "tenant_id": scope.tenant_id, "credential_id": scope.credential_id,
        "event_type": "REVOKED",
    }) == 1
    with pytest.raises(CandidateSigningCredentialError, match="CREDENTIAL_NOT_CURRENT"):
        service.current(scope=scope, session=None)


def test_competing_approvals_leave_one_current_credential(authority):
    client, database, service = authority
    scopes = [CandidateSigningCredentialScope("TENANT-HR18-D", "CANDIDATE-D", "PRINCIPAL-D", f"CRED-D{i}") for i in (1, 2)]
    proposals = [_transaction(client, lambda tx, s=scope: _credential(
        service, tenant=s.tenant_id, candidate=s.candidate_id,
        principal=s.principal_id, credential=s.credential_id, session=tx,
    )) for scope in scopes]

    def approve(proposal):
        try:
            return ("APPROVED", _transaction(client, lambda tx: service.approve(
                tenant_id="TENANT-HR18-D", proposal_id=proposal["proposal_id"],
                approver_principal_id="HR-CHECKER-D", expected_revision=1,
                approved_at=NOW, session=tx,
            )))
        except Exception as exc:  # Mongo may abort one competing transaction.
            return ("REJECTED", type(exc).__name__)

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(approve, proposals))
    assert len(outcomes) == 2
    assert any(status == "APPROVED" for status, _ in outcomes)
    assert database[CREDENTIALS].count_documents({
        "tenant_id": "TENANT-HR18-D", "candidate_id": "CANDIDATE-D",
        "principal_id": "PRINCIPAL-D", "status": "APPROVED",
    }) == 1


# ARTIFACT: tests/integration/test_hr18_candidate_signing_authority_real_mongo.py
# VERSION: v1.0.1-HR18-CANDIDATE-P256-REAL-MONGO-CERT
# AUTHORITY BOUNDARY: Synthetic candidate/checker identities; no offer or IAM authority.
# TENANT POSTURE: Durable exact-scope isolation and currentness checks.
# FAIL-CLOSED POSTURE: Missing replica set skips certification; lifecycle conflicts deny.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
