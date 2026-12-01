"""TITLE: WILSY HR18 candidate-only session admission real MongoDB certification.
VERSION: v1.1.1-EARLY-TENANT-SESSION-DENIAL
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify exact authenticated principal, independent enrollment approval, tenant isolation, expiry and revocation without real candidate identities.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_candidate_session_admission_real_mongo.py
COLLABORATION / OWNERSHIP: Canonical authentication projection and protected candidate enrollment registry.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.1.1-EARLY-TENANT-SESSION-DENIAL asserts foreign tenant is denied at authenticated session boundary, before candidate enrollment lookup.\nHISTORICAL CHANGELOG: v1.1.0-CANDIDATE-CAPACITY-NEGATIVE-CERT rejects Owner/HR capacity or workspace reuse.\nHISTORICAL CHANGELOG: v1.0.0-CANDIDATE-ENROLLMENT-MONGO-CERT covers tenant, principal, source, expiry, maker-checker and revocation denials.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic candidate and principal IDs; no emails, tokens, passports or biometric records.
TENANT BOUNDARY: Exact tenant, candidate, authenticated principal and opaque subject binding in indexed Mongo read.
AUTHORITY BOUNDARY: Synthetic global-principal session is not a live token or approved candidate enrollment.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from datetime import datetime, timedelta, timezone
from uuid import uuid4
import os

import pytest
from pymongo import MongoClient

from tools.eos.auth.identity import SovereignIdentity
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.saas.hr.offer_candidate_session_admission import (
    CandidatePortalSessionAdmission, CandidatePortalSessionError,
)

NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)
TENANT = "TENANT-HR18-CANDSESSION-A"
CANDIDATE = "CAND-HR18-SESSION-A"
PRINCIPAL = "PRINCIPAL-APPLICANT-A"
SUBJECT = "a" * 128


@pytest.fixture
def enrollment():
    uri = os.getenv("HIRING_TEST_MONGODB_URI")
    if not uri:
        pytest.skip("HIRING_TEST_MONGODB_URI required for exact Mongo certificate")
    client = MongoClient(uri, serverSelectionTimeoutMS=4000)
    dbname = "hr18_candidate_session_" + uuid4().hex[:16]
    db = client[dbname]
    service = CandidatePortalSessionAdmission(db[CandidatePortalSessionAdmission.COLLECTION])
    CandidatePortalSessionAdmission.ensure_indexes(service.current)
    service.current.insert_one({
        "tenant_id": TENANT, "candidate_id": CANDIDATE,
        "principal_id": PRINCIPAL, "role": "CANDIDATE",
        "state": "ACTIVE", "approval_state": "APPROVED",
        "enrolled_by_principal_id": "PRINCIPAL-ENROLLMENT-MAKER",
        "approved_by_principal_id": "PRINCIPAL-ENROLLMENT-CHECKER",
        "enrollment_evidence_sha3_512": "b" * 128,
        "subject_binding_sha3_512": SUBJECT,
        "valid_from": NOW - timedelta(days=2),
        "valid_until": NOW + timedelta(days=2),
        "revoked_at": None,
    })
    try:
        yield client, service
    finally:
        client.drop_database(dbname)
        client.close()


def identity(principal=PRINCIPAL, status=PrincipalStatus.ACTIVE,
             session_reference="synthetic-current-session-001"):
    """Build an authentication projection, not a credential or IAM assignment."""
    return SovereignIdentity(
        identity_id=principal, tenant_id=TENANT,
        auth_method="GLOBAL_SESSION", status=status,
        session_reference=session_reference, principal_scope="GLOBAL",
        roles=["CANDIDATE"], workspace_id="CANDIDATE_PORTAL",
        membership_revision=1, capacity_revision=1,
    )


def admitted(client, service, principal=PRINCIPAL, now=NOW, tenant=TENANT, candidate=CANDIDATE,
             subject=SUBJECT, principal_status=PrincipalStatus.ACTIVE,
             session_reference="synthetic-current-session-001"):
    with client.start_session() as session:
        return session.with_transaction(lambda tx: service.authorize(
            identity=identity(principal, principal_status, session_reference),
            tenant_id=tenant, candidate_id=candidate,
            expected_subject_binding_sha3_512=subject, now=now, session=tx,
        ))


def test_independently_approved_candidate_admitted_not_hired(enrollment):
    client, service = enrollment
    result = admitted(client, service)
    assert result["candidate_portal_authorized"] == "true"
    assert result["authenticated_candidate_principal_id"] == PRINCIPAL
    assert result["offer_accepted"] == "false"
    assert result["employee_admitted"] == "false"


@pytest.mark.parametrize("different", [
    {"principal": "PRINCIPAL-OWNER-NOT-CANDIDATE"},
    {"candidate": "CAND-HR18-SESSION-B"},
    {"subject": "c" * 128},
    {"now": NOW + timedelta(days=3)},
])
def test_wrong_principal_tenant_candidate_subject_or_expiry_denied(enrollment, different):
    client, service = enrollment
    with pytest.raises(CandidatePortalSessionError, match="ENROLLMENT_NOT_ADMITTED"):
        admitted(client, service, **different)


def test_foreign_tenant_rejected_before_enrollment_lookup(enrollment):
    client, service = enrollment
    with pytest.raises(CandidatePortalSessionError, match="AUTHENTICATED_SESSION_REQUIRED"):
        admitted(client, service, tenant="TENANT-HR18-CANDSESSION-B")


def test_suspended_principal_or_missing_authenticated_session_denied(enrollment):
    client, service = enrollment
    with pytest.raises(CandidatePortalSessionError, match="AUTHENTICATED_SESSION_REQUIRED"):
        admitted(client, service, principal_status=PrincipalStatus.SUSPENDED)
    with pytest.raises(CandidatePortalSessionError, match="AUTHENTICATED_SESSION_REQUIRED"):
        admitted(client, service, session_reference="")


def test_revocation_and_maker_checker_not_bypassed(enrollment):
    client, service = enrollment
    key = {"tenant_id": TENANT, "candidate_id": CANDIDATE, "principal_id": PRINCIPAL}
    service.current.update_one(key, {"$set": {
        "approved_by_principal_id": "PRINCIPAL-ENROLLMENT-MAKER",
    }})
    with pytest.raises(CandidatePortalSessionError, match="GOVERNANCE_INVALID"):
        admitted(client, service)
    service.current.update_one(key, {"$set": {
        "approved_by_principal_id": "PRINCIPAL-ENROLLMENT-CHECKER",
        "revoked_at": NOW,
    }})
    with pytest.raises(CandidatePortalSessionError, match="ENROLLMENT_NOT_ADMITTED"):
        admitted(client, service)




def test_owner_or_hr_capacity_cannot_reuse_candidate_enrollment(enrollment):
    client, service = enrollment
    for role, workspace in (
        ("TENANT_OWNER", "HEADQUARTERS"),
        ("HR_DIRECTOR", "PEOPLE"),
        ("HR_MANAGER", "PEOPLE"),
    ):
        ordinary = identity().model_copy(update={"roles": [role], "workspace_id": workspace})
        with client.start_session() as session:
            with pytest.raises(CandidatePortalSessionError, match="AUTHENTICATED_SESSION_REQUIRED"):
                session.with_transaction(lambda tx: service.authorize(
                    identity=ordinary, tenant_id=TENANT,
                    candidate_id=CANDIDATE, expected_subject_binding_sha3_512=SUBJECT,
                    now=NOW, session=tx,
                ))

# ARTIFACT: tests/integration/test_hr18_candidate_session_admission_real_mongo.py
# VERSION: v1.1.1-EARLY-TENANT-SESSION-DENIAL
# AUTHORITY BOUNDARY: A generated SovereignIdentity projection is not a live authenticated EOS principal.
# TENANT POSTURE: No tenant or principal existence leakage on mismatched enrollment.
# FAIL-CLOSED POSTURE: Revoked, expired, self-approved, suspended or absent sessions deny.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
