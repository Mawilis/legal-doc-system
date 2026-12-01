"""TITLE: WILSY HR18 verified candidate decline Finance reconciliation test.
VERSION: v1.0.0-CANDIDATE-DECLINE-FINANCE-BOUNDARY-CERT
AUTHORITY: WILSY OS Core Governance.
EPITOME: The protected candidate response orchestrator must release a current
         Finance reservation for DECLINED only, in the caller transaction.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_candidate_finance_reconciliation.py
COLLABORATION / OWNERSHIP: offer_candidate_response_orchestration and independently
                         certified real-Mongo Finance reservation registry.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-CANDIDATE-DECLINE-FINANCE-BOUNDARY-CERT verifies decline release,
           acceptance never releases, wrong principal denied and failed release
           cannot be represented as a successful protected response.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic identities only, no candidate documents.
TENANT BOUNDARY: Exact candidate identity and source scope required.
AUTHORITY BOUNDARY: Test doubles do not issue real EOS principal access.
FINANCIAL AUTHORITY BOUNDARY: No payments, payroll or employee/IAM grants.
"""
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

import tools.eos.saas.hr.offer_candidate_response_orchestration as entry


class Identity:
    def __init__(self, tenant="TENANT-A", principal="CANDIDATE-A"):
        self.tenant_id = tenant
        self.identity_id = principal


class Source:
    tenant_id = "TENANT-A"
    candidate_id = "CAN-A"
    offer_id = "OFFER-A"
    authenticated_candidate_principal_id = "CANDIDATE-A"
    subject_binding_sha3_512 = "digest"


class Enrollment:
    def authorize(self, **kwargs):
        assert kwargs["tenant_id"] == "TENANT-A"
        return {
            "authenticated_candidate_principal_id": "CANDIDATE-A",
            "subject_binding_sha3_512": "digest",
        }


class Signing:
    def resolve(self, **kwargs):
        return SimpleNamespace(
            response=SimpleNamespace(signature_evidence_sha3_512="signed-sha"),
            artifact_sha3_512="signed-sha",
            response_signature_base64="synthetic-signer-proof",
            approved_signer_trust={"status": "APPROVED"},
        )


class Registry:
    pass


class Invitations:
    pass


class Finance:
    def __init__(self, *, deny=False):
        self.calls = []
        self.deny = deny

    def release(self, **kwargs):
        assert kwargs["tenant_id"] == "TENANT-A"
        assert kwargs["offer_id"] == "OFFER-A"
        assert kwargs["session"] is TRANSACTION
        self.calls.append(kwargs)
        if self.deny:
            raise RuntimeError("OFFER_FINANCE_RELEASE_UNAVAILABLE")
        return {"status": "RELEASED"}


TRANSACTION = object()
NOW = datetime(2026, 12, 1, 5, tzinfo=timezone.utc)


def _exercise(monkeypatch, *, decision="DECLINED", identity=None, finance=None):
    for name, value in (
        ("SovereignIdentity", Identity),
        ("VerifiedCandidateReviewSource", Source),
        ("CandidatePortalSessionAdmission", Enrollment),
        ("CandidateSigningCustodyResolver", Signing),
        ("HiringLifecycleRegistry", Registry),
        ("OfferPortalInvitationRegistry", Invitations),
        ("OfferFinanceCommitmentRegistry", Finance),
    ):
        monkeypatch.setattr(entry, name, value)
    monkeypatch.setattr(entry, "apply_verified_candidate_response", lambda **kwargs: SimpleNamespace(
        status=SimpleNamespace(value=decision)
    ))
    finance = finance or Finance()
    result = entry.apply_custodied_candidate_response(
        identity=identity or Identity(), source=Source(),
        enrollment=Enrollment(), signer_custody=Signing(),
        registry=Registry(), finance_commitment_registry=finance,
        invitation_registry=Invitations(),
        invitation_token="synthetic-invitation",
        signing_evidence_reference="synthetic-signer-custody",
        independent_identity_attestation={"synthetic": True},
        independent_identity_signature_base64="synthetic-issuer-signature",
        approved_identity_issuer_trust={"status": "APPROVED"},
        idempotency_key="synthetic-decision-key",
        now=NOW, session=TRANSACTION,
    )
    return result, finance


def test_verified_decline_releases_exact_offer_in_caller_transaction(monkeypatch):
    result, finance = _exercise(monkeypatch, decision="DECLINED")
    assert result.status.value == "DECLINED"
    assert len(finance.calls) == 1
    assert finance.calls[0]["occurred_at"] == NOW


def test_verified_acceptance_does_not_release_fte_or_admit_employee(monkeypatch):
    result, finance = _exercise(monkeypatch, decision="ACCEPTED")
    assert result.status.value == "ACCEPTED"
    assert finance.calls == []


def test_source_cannot_cross_principal_or_tenant(monkeypatch):
    with pytest.raises(entry.CandidateResponseOrchestrationError,
                       match="HR18_RESPONSE_EXACT_PRINCIPAL_DENIED"):
        _exercise(monkeypatch, identity=Identity(principal="FOREIGN-CANDIDATE"))
    with pytest.raises(entry.CandidateResponseOrchestrationError,
                       match="HR18_RESPONSE_EXACT_PRINCIPAL_DENIED"):
        _exercise(monkeypatch, identity=Identity(tenant="FOREIGN-TENANT"))


def test_finance_release_failure_prevents_successful_decline(monkeypatch):
    finance = Finance(deny=True)
    with pytest.raises(RuntimeError, match="OFFER_FINANCE_RELEASE_UNAVAILABLE"):
        _exercise(monkeypatch, finance=finance)
    assert len(finance.calls) == 1


# ARTIFACT: tests/unit/test_hr18_candidate_finance_reconciliation.py
# VERSION: v1.0.0-CANDIDATE-DECLINE-FINANCE-BOUNDARY-CERT
# AUTHORITY BOUNDARY: No bypass of production candidate issuer or signing trust.
# TENANT POSTURE: Only source-bound exact tenant and principal can reach release.
# FAIL-CLOSED POSTURE: Release failure denies returned declined state.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
