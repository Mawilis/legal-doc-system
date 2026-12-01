"""TITLE: WILSY HR18 candidate signing custody and response real-Mongo certification.
VERSION: v1.2.0-SIGNED-DECLINE-REAL-MONGO-FUNDING-RELEASE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify independently approved signer, protected response bytes, exact tenant and signed accept/decline persisted EOS event.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_candidate_signing_custody_real_mongo.py
COLLABORATION / OWNERSHIP: HR18 signing custody, canonical offer registry, signed candidate response command and real replica-set CI.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.2.0-SIGNED-DECLINE-REAL-MONGO-FUNDING-RELEASE tests signed candidate decline and source-funded FTE and money release in the same Mongo majority transaction, and no release on acceptance or unauthorized Owner.
HISTORICAL CHANGELOG: v1.1.0-COMPOSED-CANDIDATE-CUSTODY-CERT verifies the candidate-capacity enrollment and protected signer artifact in the SAME real Mongo transaction as canonical offer accept/decline and event persistence.\nHISTORICAL CHANGELOG: v1.0.2-SIGNER-FIXTURE-SCOPE fixes ephemeral signer fixture scope.\nHISTORICAL CHANGELOG: v1.0.1-BOTH-SIGNED-DECISIONS-CERT certifies both signed response decisions.\nHISTORICAL CHANGELOG: v1.0.0-SIGNING-CUSTODY-TRANSACTION-CERT established signer trust, tenant and object digest checks.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; ECT Act.
SECURITY / PRIVACY POSTURE: Ephemeral keys; no production emails, identity records, external signing provider or candidate signatures.
TENANT BOUNDARY: Exact tenant, offer revision, candidate principal, signer source and protected response artifact digest.
AUTHORITY BOUNDARY: Synthetic issuer approval and in-memory object reader are not actual provider, AWS or candidate admission.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from dataclasses import asdict, replace
from datetime import datetime, timedelta, timezone
from hashlib import sha3_512
from uuid import uuid4
import base64
import os
import runpy

from pymongo import MongoClient
from cryptography.hazmat.primitives import serialization
import pytest

from tools.eos.saas.hr.offer_candidate_signing_custody import (
    CandidateSigningCustodyError, CandidateSigningCustodyResolver,
)
from tools.eos.saas.hr.offer_candidate_response_orchestration import apply_custodied_candidate_response
from tools.eos.saas.hr.offer_candidate_session_admission import CandidatePortalSessionAdmission, CandidatePortalSessionError
from tools.eos.auth.identity import SovereignIdentity
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.saas.hr.hiring_lifecycle_registry import (
    CANDIDATE_COLLECTION, OFFER_COLLECTION, EVENT_COLLECTION, HiringLifecycleRegistry,
)
from tools.eos.saas.hr.offer_candidate_portal_invitation import OfferPortalInvitationRegistry
from tools.eos.saas.hr import offer_candidate_response_command as response_module
from tools.eos.saas.hr.offer_finance_commitments import (
    OfferFinanceCommitmentRegistry, ALLOCATIONS, RESERVATIONS, EVENTS as FINANCE_EVENTS,
)

HELPERS = runpy.run_path("tests/unit/test_hr18_offer_candidate_response_command.py")
NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)
URI = os.getenv("HIRING_TEST_MONGODB_URI", "")
ARTIFACT = b"SYNTHETIC-VERIFIED-SIGNING-ARTIFACT-V1: no real customer signature"
DIGEST = sha3_512(ARTIFACT).hexdigest()
REFERENCE = "protected-signing://synthetic-accept-1"


@pytest.fixture
def custody():
    """A disposable Mongo replica set scope and externally simulated encrypted bytes."""
    if not URI:
        pytest.skip("HIRING_TEST_MONGODB_URI required for signer-custody certification")
    client = MongoClient(URI, serverSelectionTimeoutMS=4000)
    database = client["hr18_signing_custody_" + uuid4().hex[:16]]
    synthetic, _, source, response, signer, _ = HELPERS["case"]()
    response = replace(response, signature_evidence_sha3_512=DIGEST)
    signature = base64.b64encode(signer.sign(response.signed_payload())).decode()
    key = signer.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    trust = {
        "tenant_id": source.tenant_id,
        "issuer_id": response.signer_issuer_id, "key_id": response.signer_key_id,
        "approval_status": "APPROVED", "revoked_at": None,
        "approved_by_principal_id": "PRINCIPAL-COMPLIANCE-CHECKER",
        "enrolled_by_principal_id": "PRINCIPAL-SIGNER-MAKER",
        "approved_at": NOW - timedelta(days=2),
        "valid_from": NOW - timedelta(days=2),
        "valid_until": NOW + timedelta(days=3),
        "public_key_base64": base64.b64encode(key).decode(),
    }
    record = {
        "tenant_id": source.tenant_id, "offer_id": source.offer_id,
        "offer_revision": source.offer_revision, "candidate_id": source.candidate_id,
        "authenticated_candidate_principal_id": source.authenticated_candidate_principal_id,
        "offer_fingerprint": source.offer_fingerprint,
        "document_sha3_512": source.signed_document_sha3_512,
        "signature_evidence_reference": response.signature_evidence_reference,
        "signature_evidence_sha3_512": DIGEST,
        "state": "VERIFIED", "revoked_at": None,
        "provider_verification": "VERIFIED",
        "protected_object_state": "IMMUTABLE",
        "storage_reference": "protected:immutable:artifact-v1",
        "signed_response": asdict(response),
        "response_signature_base64": signature,
    }
    current = database[CandidateSigningCustodyResolver.RECORD_COLLECTION]
    approved = database[CandidateSigningCustodyResolver.TRUST_COLLECTION]
    current.create_index(
        [("tenant_id", 1), ("offer_id", 1),
         ("offer_revision", 1), ("signature_evidence_reference", 1)], unique=True,
    )
    current.insert_one(record)
    approved.insert_one(trust)
    enrollments = database[CandidatePortalSessionAdmission.COLLECTION]
    CandidatePortalSessionAdmission.ensure_indexes(enrollments)
    enrollments.insert_one({
        "tenant_id": source.tenant_id, "candidate_id": source.candidate_id,
        "principal_id": source.authenticated_candidate_principal_id,
        "role": "CANDIDATE", "state": "ACTIVE", "approval_state": "APPROVED",
        "enrolled_by_principal_id": "PRINCIPAL-ENROLLMENT-MAKER",
        "approved_by_principal_id": "PRINCIPAL-ENROLLMENT-CHECKER",
        "enrollment_evidence_sha3_512": "c" * 128,
        "subject_binding_sha3_512": source.subject_binding_sha3_512,
        "valid_from": NOW - timedelta(days=2),
        "valid_until": NOW + timedelta(days=2),
        "revoked_at": None,
    })
    HiringLifecycleRegistry.ensure_indexes(
        database[CANDIDATE_COLLECTION], database[OFFER_COLLECTION],
        database[EVENT_COLLECTION],
    )
    registry = HiringLifecycleRegistry(
        database[CANDIDATE_COLLECTION], database[OFFER_COLLECTION],
        database[EVENT_COLLECTION],
    )
    with client.start_session() as session:
        session.with_transaction(lambda tx: registry.create_offer(
            synthetic.current, actor_principal_id=synthetic.current.prepared_by_principal_id,
            occurred_at=NOW, session=tx,
            idempotency_key="synthetic-signer-custody-create-0001",
        ))
    artifact = {"value": ARTIFACT}
    def read_bytes(tenant, offer, evidence_reference, storage_reference):
        assert (tenant, offer, evidence_reference, storage_reference) == (
            source.tenant_id, source.offer_id, REFERENCE, "protected:immutable:artifact-v1"
        )
        return artifact["value"]
    resolver = CandidateSigningCustodyResolver(
        records=current, signer_trust=approved, read_protected_bytes=read_bytes,
    )
    try:
        yield client, database, source, registry, resolver, artifact, signer
    finally:
        client.drop_database(database.name)
        client.close()


def candidate_identity(source, *, role="CANDIDATE", workspace="CANDIDATE_PORTAL"):
    """Synthetic authenticated EOS current projection, not a JWT or credential."""
    return SovereignIdentity(
        identity_id=source.authenticated_candidate_principal_id,
        tenant_id=source.tenant_id,
        auth_method="JWT", status=PrincipalStatus.ACTIVE,
        session_reference="synthetic-current-candidate-session",
        roles=[role], workspace_id=workspace,
        principal_scope="GLOBAL",
        membership_revision=1, capacity_revision=1,
    )


def read(custody, source_override=None, *, principal=None, reference=REFERENCE, now=NOW):
    client, database, source, registry, resolver, artifact, signer = custody
    with client.start_session() as session:
        return session.with_transaction(lambda tx: resolver.resolve(
            source=source_override or source,
            authenticated_candidate_principal_id=principal or source.authenticated_candidate_principal_id,
            evidence_reference=reference,
            now=now, session=tx,
        ))


@pytest.mark.parametrize("decision", ["ACCEPT", "DECLINE"])
def test_signed_provider_custody_certifies_canonical_transaction(custody, monkeypatch, decision):
    client, database, source, registry, resolver, artifact, signer = custody
    record = database[CandidateSigningCustodyResolver.RECORD_COLLECTION]
    if decision == "DECLINE":
        row = record.find_one({
            "tenant_id": source.tenant_id, "offer_id": source.offer_id,
        })
        original = dict(row["signed_response"])
        original["signed_at"] = NOW - timedelta(minutes=1)
        from tools.eos.saas.hr.offer_candidate_response_command import SignedCandidateResponse
        independent = SignedCandidateResponse(**{**original, "decision": "DECLINE"})
        new_signature = base64.b64encode(signer.sign(independent.signed_payload())).decode()
        record.update_one(
            {"tenant_id": source.tenant_id, "offer_id": source.offer_id},
            {"$set": {
                "signed_response.decision": "DECLINE",
                "response_signature_base64": new_signature,
            }},
        )
    evidence = read(custody)
    assert evidence.artifact_sha3_512 == DIGEST
    assert evidence.response.decision == decision
    monkeypatch.setattr(response_module, "authorize_candidate_offer_review",
        lambda **kwargs: {"review_admitted": True, "candidate_id": source.candidate_id})
    # Decline must release a genuine currently RESERVED funding encumbrance.
    # Synthetic Finance records are deliberately scoped to this disposable DB;
    # no real company budget or IAM is created.
    finance = OfferFinanceCommitmentRegistry(database)
    finance.ensure_indexes()
    if decision == "DECLINE":
        database[ALLOCATIONS].insert_one({
            "tenant_id": source.tenant_id,
            "allocation_id": "ALLOC-SIGNER-CUSTODY",
            "requisition_id": "REQ-SIGNER-CUSTODY",
            "approved_budget_minor": 12000, "authorized_fte": 1,
            "available_minor": 0, "available_fte": 0, "revision": 1,
            "status": "APPROVED",
        })
        database[RESERVATIONS].insert_one({
            "tenant_id": source.tenant_id, "offer_id": source.offer_id,
            "allocation_id": "ALLOC-SIGNER-CUSTODY",
            "requisition_id": "REQ-SIGNER-CUSTODY",
            "offer_revision": source.offer_revision - 1,
            "currency": "ZAR", "reserved_total_minor": 12000,
            "reserved_fte": 1, "status": "RESERVED", "revision": 1,
        })
    invitations = OfferPortalInvitationRegistry(
        database[OfferPortalInvitationRegistry.COLLECTION],
    )
    with client.start_session() as session:
        changed = session.with_transaction(lambda tx: apply_custodied_candidate_response(
            identity=candidate_identity(source),
            source=source,
            enrollment=CandidatePortalSessionAdmission(
                database[CandidatePortalSessionAdmission.COLLECTION],
            ),
            signer_custody=resolver,
            registry=registry, finance_commitment_registry=finance,
            invitation_registry=invitations,
            invitation_token="SYNTHETIC-NO-AUTH-TOKEN-000000001",
            signing_evidence_reference=REFERENCE,
            independent_identity_attestation={},
            independent_identity_signature_base64="",
            approved_identity_issuer_trust={},
            idempotency_key="synthetic-signer-custody-response-0001",
            now=NOW, session=tx,
        ))
    assert changed.status.value == ("ACCEPTED" if decision == "ACCEPT" else "DECLINED")
    stored = database[OFFER_COLLECTION].find_one({
        "tenant_id": source.tenant_id, "offer_id": source.offer_id,
    })
    assert stored["status"] == ("ACCEPTED" if decision == "ACCEPT" else "DECLINED")
    payload = stored["acceptance"] if decision == "ACCEPT" else stored["decline_evidence"]
    assert payload["evidence_fingerprint"] == DIGEST
    if decision == "DECLINE":
        assert database[RESERVATIONS].find_one({
            "tenant_id": source.tenant_id, "offer_id": source.offer_id,
        })["status"] == "RELEASED"
        assert database[ALLOCATIONS].find_one({
            "tenant_id": source.tenant_id,
        })["available_minor"] == 12000
        assert database[ALLOCATIONS].find_one({
            "tenant_id": source.tenant_id,
        })["available_fte"] == 1
        assert database[FINANCE_EVENTS].count_documents({
            "tenant_id": source.tenant_id, "action": "RELEASED",
        }) == 1
    else:
        assert database[RESERVATIONS].count_documents({
            "tenant_id": source.tenant_id,
        }) == 0
    assert database[EVENT_COLLECTION].count_documents({
        "tenant_id": source.tenant_id, "aggregate_id": source.offer_id,
        "action": "OFFER_ACCEPTED" if decision == "ACCEPT" else "OFFER_DECLINED",
    }) == 1


def test_foreign_tenant_and_wrong_principal_fail_before_artifact_read(custody):
    client, database, source, registry, resolver, artifact, signer = custody
    foreign = replace(source, tenant_id="TENANT-HR18-FOREIGN-B")
    with pytest.raises(CandidateSigningCustodyError, match="CUSTODY_NOT_ADMITTED"):
        read(custody, foreign)
    with pytest.raises(CandidateSigningCustodyError, match="CANDIDATE_SESSION_DENIED"):
        read(custody, principal="PRINCIPAL-OTHER-CANDIDATE")


def test_tampered_artifact_and_revoked_custody_fail_closed(custody):
    client, database, source, registry, resolver, artifact, signer = custody
    artifact["value"] = ARTIFACT + b"-TAMPER"
    with pytest.raises(CandidateSigningCustodyError, match="ARTIFACT_DIGEST_MISMATCH"):
        read(custody)
    artifact["value"] = ARTIFACT
    database[CandidateSigningCustodyResolver.RECORD_COLLECTION].update_one(
        {"tenant_id": source.tenant_id, "offer_id": source.offer_id},
        {"$set": {"revoked_at": NOW}},
    )
    with pytest.raises(CandidateSigningCustodyError, match="CUSTODY_NOT_ADMITTED"):
        read(custody)


def test_invalid_or_expired_signer_approval_cannot_certify(custody):
    client, database, source, registry, resolver, artifact, signer = custody
    trust = database[CandidateSigningCustodyResolver.TRUST_COLLECTION]
    key = {"tenant_id": source.tenant_id}
    trust.update_one(key, {"$set": {"approved_by_principal_id": "PRINCIPAL-SIGNER-MAKER"}})
    with pytest.raises(CandidateSigningCustodyError, match="TRUST_MAKER_CHECKER_INVALID"):
        read(custody)
    trust.update_one(key, {"$set": {
        "approved_by_principal_id": "PRINCIPAL-COMPLIANCE-CHECKER",
        "valid_until": NOW,
    }})
    with pytest.raises(CandidateSigningCustodyError, match="TRUST_NOT_CURRENT"):
        read(custody)


def test_missing_immutable_object_cannot_certify(custody):
    client, database, source, registry, resolver, artifact, signer = custody
    artifact["value"] = None
    with pytest.raises(CandidateSigningCustodyError, match="ARTIFACT_UNAVAILABLE"):
        read(custody)




def test_owner_capacity_is_denied_even_with_valid_signer_and_enrollment(custody, monkeypatch):
    client, database, source, registry, resolver, artifact, signer = custody
    monkeypatch.setattr(response_module, "authorize_candidate_offer_review",
        lambda **kwargs: {"review_admitted": True, "candidate_id": source.candidate_id})
    with client.start_session() as session:
        with pytest.raises(CandidatePortalSessionError, match="AUTHENTICATED_SESSION_REQUIRED"):
            session.with_transaction(lambda tx: apply_custodied_candidate_response(
                identity=candidate_identity(source, role="TENANT_OWNER", workspace="HEADQUARTERS"),
                source=source,
                enrollment=CandidatePortalSessionAdmission(
                    database[CandidatePortalSessionAdmission.COLLECTION],
                ),
                signer_custody=resolver,
                registry=registry,
                finance_commitment_registry=OfferFinanceCommitmentRegistry(database),
                invitation_registry=OfferPortalInvitationRegistry(
                    database[OfferPortalInvitationRegistry.COLLECTION],
                ),
                invitation_token="SYNTHETIC-NO-AUTH-TOKEN-000000001",
                signing_evidence_reference=REFERENCE,
                independent_identity_attestation={},
                independent_identity_signature_base64="",
                approved_identity_issuer_trust={},
                idempotency_key="synthetic-owner-impersonation-denied",
                now=NOW, session=tx,
            ))
    assert database[EVENT_COLLECTION].count_documents({
        "tenant_id": source.tenant_id, "aggregate_id": source.offer_id,
        "action": "OFFER_ACCEPTED",
    }) == 0

# ARTIFACT: tests/integration/test_hr18_candidate_signing_custody_real_mongo.py
# VERSION: v1.2.0-SIGNED-DECLINE-REAL-MONGO-FUNDING-RELEASE
# AUTHORITY BOUNDARY: Synthetic keys and artifact bytes do not represent an admitted external signer or real candidate.
# TENANT POSTURE: Foreign tenant and candidate principal denied; response source and immutable bytes exact-match.
# FAIL-CLOSED POSTURE: Tampered/revoked/missing evidence or expired/self-approved trust never admits signing.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
