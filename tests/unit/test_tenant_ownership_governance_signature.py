"""Signed governance enrollment verifier synthetic cryptographic certification.

TITLE: WILSY Signed Governance Enrollment Verification Tests
VERSION: v1.0.0-EXTERNAL-GOVERNANCE-ENROLLMENT-CERT
AUTHORITY: Unit-only synthetic external appointment and signature evidence.
EPITOME: Verify exact detached signature, root scope, authority separation,
case quorum, expiry, and the absence of production enrollment/mutation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_ownership_governance_signature.py
COLLABORATION / OWNERSHIP: WILSY Core Engineering
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-EXTERNAL-GOVERNANCE-ENROLLMENT-CERT certifies detached
external Ed25519 governance proof without production trust.
COMPLIANCE: POPIA section 19; GDPR article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Generated ephemeral test-only keys, never external secrets.
TENANT BOUNDARY: Exact canonical WILSY-only enrollment.
AUTHORITY BOUNDARY: Synthetic test proofs have no production authority.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from tools.eos.auth.tenant_ownership_governance_signature import (
    GovernanceSignatureError,
    IndependentGovernanceAnchor,
    SignedEnrollmentDecision,
    SignedGovernanceEnrollmentVerifier,
    enrollment_signing_message,
)
from tools.eos.auth.tenant_ownership_trust_root_registry import (
    ROOT_SCOPE,
    RECOVERY_SCOPE,
    SOLO_FOUNDER_RECOVERY_DECISION,
    SOLO_FOUNDER_MANDATE_SHA256,
    SOLO_FOUNDER_TENANT,
    TrustRootEnrollmentRequest,
)


class _ApprovedTestAnchor:
    def __init__(self, anchor: IndependentGovernanceAnchor) -> None:
        self.anchor = anchor

    def resolve(self, key_reference: str, at: datetime) -> IndependentGovernanceAnchor:
        assert key_reference == "external-appointment-key-1"
        assert at.tzinfo is not None
        return self.anchor


def _fixture(scope: str = ROOT_SCOPE):
    now = datetime.now(timezone.utc)
    solo = scope == RECOVERY_SCOPE
    request = TrustRootEnrollmentRequest(
        trust_root_reference=SOLO_FOUNDER_TENANT + ":test-governed-" + scope,
        fingerprint="f" * 64,
        jurisdiction="ZA",
        authority_scope=scope,
        issuer_identity="independent-claims-issuer",
        key_id="arn:aws:kms:af-south-1:121014832643:key/b0fa8801-e517-46fd-b0b5-3b7e6986636c",
        key_revision=1,
        valid_from=now-timedelta(minutes=10),
        valid_until=now+timedelta(days=2),
        governance_decision_reference=(
            SOLO_FOUNDER_RECOVERY_DECISION if solo else "ISSUER-APPOINTMENT-TEST"
        ),
        governance_decision_fingerprint=(
            SOLO_FOUNDER_MANDATE_SHA256 if solo else "a" * 64
        ),
        approver_subjects=(
            ("founder-principal",) if solo else ("approver-1", "approver-2")
        ),
        required_approvals=1 if solo else 2,
    )
    private = Ed25519PrivateKey.generate()
    anchor = IndependentGovernanceAnchor(
        verifier_identity="independent-governance-verifier",
        key_reference="external-appointment-key-1",
        public_key_raw=private.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        ),
        authority_scope="TENANT_OWNERSHIP_GOVERNANCE_ENROLLMENT",
        jurisdiction="ZA",
        tenant_id=SOLO_FOUNDER_TENANT,
        effective_from=now-timedelta(days=1),
        effective_until=now+timedelta(days=1),
        appointment_fingerprint="b" * 64,
    )
    unsigned = SignedEnrollmentDecision(
        request=request,
        key_reference=anchor.key_reference,
        governance_verifier_id=anchor.verifier_identity,
        governance_verifier_version="v1",
        verified_at=now,
        signature_hex="0"*128,
    )
    evidence = replace(
        unsigned,
        signature_hex=private.sign(enrollment_signing_message(unsigned)).hex(),
    )
    return request, evidence, anchor


@pytest.mark.parametrize("scope", [ROOT_SCOPE, RECOVERY_SCOPE])
def test_valid_distinct_external_governance_signature_is_locally_verified(scope: str) -> None:
    request, evidence, anchor = _fixture(scope)
    verified = SignedGovernanceEnrollmentVerifier(
        decision=evidence, authority=_ApprovedTestAnchor(anchor)
    ).verify(request)
    assert verified.request == request
    assert verified.governance_verifier_id == anchor.verifier_identity
    assert len(verified.governance_proof_fingerprint) == 64


def test_modified_enrollment_request_is_denied() -> None:
    request, evidence, anchor = _fixture()
    verifier = SignedGovernanceEnrollmentVerifier(
        decision=evidence, authority=_ApprovedTestAnchor(anchor)
    )
    with pytest.raises(GovernanceSignatureError, match="REQUEST_MISMATCH"):
        verifier.verify(replace(request, fingerprint="1"*64))


def test_tampered_external_signature_denied() -> None:
    request, evidence, anchor = _fixture()
    tampered = replace(evidence, signature_hex="0"*128)
    with pytest.raises(GovernanceSignatureError, match="SIGNATURE_INVALID"):
        SignedGovernanceEnrollmentVerifier(
            decision=tampered, authority=_ApprovedTestAnchor(anchor)
        ).verify(request)


def test_unappointed_or_self_issuing_governance_anchor_denied() -> None:
    request, evidence, anchor = _fixture()
    for modified in (
        replace(anchor, verifier_identity=request.issuer_identity),
        replace(anchor, authority_scope=ROOT_SCOPE),
        replace(anchor, tenant_id="other-tenant"),
    ):
        with pytest.raises(GovernanceSignatureError, match="ANCHOR_SCOPE_INVALID"):
            SignedGovernanceEnrollmentVerifier(
                decision=evidence, authority=_ApprovedTestAnchor(modified)
            ).verify(request)


def test_wrong_quorum_denied_even_when_proof_is_structurally_valid() -> None:
    request, evidence, anchor = _fixture()
    changed = replace(request, required_approvals=1, approver_subjects=("approver-1",))
    with pytest.raises(GovernanceSignatureError, match="QUORUM_INVALID"):
        SignedGovernanceEnrollmentVerifier(
            decision=replace(evidence, request=changed),
            authority=_ApprovedTestAnchor(anchor),
        ).verify(changed)


def test_stale_decision_denied() -> None:
    request, evidence, anchor = _fixture()
    with pytest.raises(GovernanceSignatureError, match="EXPIRED"):
        SignedGovernanceEnrollmentVerifier(
            decision=replace(evidence, verified_at=datetime.now(timezone.utc)-timedelta(hours=1)),
            authority=_ApprovedTestAnchor(anchor),
        ).verify(request)


def test_missing_governance_anchor_denied() -> None:
    request, evidence, anchor = _fixture()

    class Unavailable:
        def resolve(self, key_reference: str, at: datetime):
            raise RuntimeError("No external appointment")

    with pytest.raises(GovernanceSignatureError, match="ANCHOR_UNAVAILABLE"):
        SignedGovernanceEnrollmentVerifier(
            decision=evidence, authority=Unavailable()
        ).verify(request)


# ARTIFACT: tests/unit/test_tenant_ownership_governance_signature.py
# VERSION: v1.0.0-EXTERNAL-GOVERNANCE-ENROLLMENT-CERT
# AUTHORITY BOUNDARY: Only synthetic, non-production cryptographic fixtures.
# TENANT POSTURE: Exact WILSY enrollment-only tests.
# FAIL-CLOSED POSTURE: Scope, signature, quorum and stale authority deny.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
