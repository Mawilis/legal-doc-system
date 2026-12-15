"""TITLE: Candidate enrollment HTTP boundary regression.
VERSION: v1.0.0-CANDIDATE-ENROLLMENT-HTTP-TEST
AUTHORITY: Synthetic route dependencies only.
EPITOME: Verify server-derived proof, independent decision and policy boundaries.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_enrollment_router.py
CERTIFICATION / UPDATE DATE: 2026-12-15.
CHANGELOG: v1.0.0-CANDIDATE-ENROLLMENT-HTTP-TEST covers proposal, rejection, approval and no-proof denial.
COLLABORATION / OWNERSHIP: EOS candidate IAM, enrollment and notification services.
COMPLIANCE: POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic identities only.
TENANT BOUNDARY: Exact tenant and candidate.
AUTHORITY BOUNDARY: No credential, membership or employee creation.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from tools.eos.api import candidate_enrollment_router as api

TENANT, CANDIDATE, PRINCIPAL = "tenant-A", "candidate-A", "candidate-principal-A"


class Collection:
    def __init__(self, row):
        self.row = row

    def find_one(self, query, session=None):
        if self.row and all(self.row.get(k) == v for k, v in query.items()):
            return dict(self.row)
        return None


class Enrollment:
    def __init__(self):
        self.calls = []
        self.row = {
            "tenant_id": TENANT, "candidate_id": CANDIDATE,
            "principal_id": PRINCIPAL, "role": "CANDIDATE",
            "state": "PENDING", "approval_state": "PENDING",
            "revision": 1, "subject_binding_sha3_512": "a" * 128,
            "enrollment_evidence_sha3_512": "b" * 128,
            "enrolled_by_principal_id": "maker-A", "revoked_at": None,
        }

    def propose(self, **kwargs):
        self.calls.append(("propose", kwargs))
        return dict(self.row)

    def reject(self, **kwargs):
        self.calls.append(("reject", kwargs))
        return {**self.row, "state": "REJECTED", "approval_state": "REJECTED"}

    def approve(self, **kwargs):
        self.calls.append(("approve", kwargs))
        return {**self.row, "state": "ACTIVE", "approval_state": "APPROVED"}

    def renew(self, **kwargs):
        self.calls.append(("renew", kwargs))
        return dict(self.row)

    def revoke(self, **kwargs):
        self.calls.append(("revoke", kwargs))
        return {**self.row, "state": "REVOKED"}


class Policy:
    def current(self, **kwargs):
        return {
            "max_validity_days": 14,
            "policy_valid_until": datetime.now(timezone.utc) + timedelta(days=90),
        }


def context(actor):
    return SimpleNamespace(tenant_id=TENANT, identity=SimpleNamespace(identity_id=actor))


def setup(monkeypatch, row=None):
    enrollment, policy = Enrollment(), Policy()
    db = {api.CandidateEnrollmentRegistry.COLLECTION: Collection(row or enrollment.row)}
    monkeypatch.setattr(api, "_transaction",
        lambda callback, *, mutate: callback(db, enrollment, policy, object()))
    monkeypatch.setattr(api, "_verified_proof", lambda *args, **kwargs: {
        "candidate_principal_id": PRINCIPAL,
        "subject_binding_sha3_512": "a" * 128,
        "enrollment_evidence_sha3_512": "b" * 128,
    })
    return enrollment


def proof():
    return api.IdentityProof(attestation={"candidate_principal_id": PRINCIPAL},
                             signature_base64="s" * 88)


def test_proposal_uses_server_verified_principal_and_returns_no_digest(monkeypatch):
    enrollment = setup(monkeypatch)
    result = api.propose_candidate_enrollment(
        CANDIDATE, api.EnrollmentProposal(proof=proof()), context("maker-A"))
    assert result["state"] == "PENDING"
    assert enrollment.calls[0][1]["principal_id"] == PRINCIPAL
    assert "subject_binding_sha3_512" not in result


def test_rejection_uses_pending_database_source_without_candidate_proof(monkeypatch):
    enrollment = setup(monkeypatch)
    body = api.EnrollmentDecision(
        expected_revision=1, decision="REJECT",
        reason="Independent review rejected the candidate identity evidence")
    result = api.decide_candidate_enrollment(CANDIDATE, body, context("checker-A"))
    assert result["state"] == "REJECTED"
    assert enrollment.calls[0][0] == "reject"
    assert enrollment.calls[0][1]["principal_id"] == PRINCIPAL


def test_approval_requires_proof_and_current_policy(monkeypatch):
    enrollment = setup(monkeypatch)
    body = api.EnrollmentDecision(
        expected_revision=1, decision="APPROVE",
        reason="Independent review accepted the signed candidate proof",
        valid_until=datetime.now(timezone.utc) + timedelta(days=7), proof=proof())
    result = api.decide_candidate_enrollment(CANDIDATE, body, context("checker-A"))
    assert result["state"] == "ACTIVE"
    assert enrollment.calls[0][0] == "approve"
    assert enrollment.calls[0][1]["policy_max_valid_until"] > datetime.now(timezone.utc)


def test_approval_without_signed_proof_or_validity_denies(monkeypatch):
    enrollment = setup(monkeypatch)
    body = api.EnrollmentDecision(
        expected_revision=1, decision="APPROVE",
        reason="Independent review accepted the signed candidate proof")
    with pytest.raises(HTTPException) as refusal:
        api.decide_candidate_enrollment(CANDIDATE, body, context("checker-A"))
    assert refusal.value.status_code == 422
    assert enrollment.calls == []


# ARTIFACT: tests/unit/test_candidate_enrollment_router.py
# VERSION: v1.0.0-CANDIDATE-ENROLLMENT-HTTP-TEST
# AUTHORITY BOUNDARY: Synthetic route fixtures only.
# FAIL-CLOSED POSTURE: No unverified identity or missing policy can enroll a candidate.
# TENANT POSTURE: Exact tenant isolation under synthetic test authority.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
