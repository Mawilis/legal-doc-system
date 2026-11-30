"""Issue #300 signed two-root preflight integration certification.

TITLE: WILSY Signed Governed Trust Root Pair Certification
VERSION: v1.0.0-ROOT-PAIR-PREFLIGHT-CERTIFICATION
AUTHORITY: Synthetic private keys, never live officer credentials.
EPITOME: Test two independent officer signatures and exact issuer/recovery
root signatures before any persistence or Owner IAM mutation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_ownership_root_pair_apply.py
COLLABORATION / OWNERSHIP: EOS Auth Engineering.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-ROOT-PAIR-PREFLIGHT-CERTIFICATION tests valid and rejected roots.
COMPLIANCE: POPIA section 19; ISO 27001; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Ephemeral test-only generated Ed25519 keys.
TENANT BOUNDARY: Exact canonical WILSY tenant only.
AUTHORITY BOUNDARY: Synthetic records cannot confer actual Owner privileges.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from tools.eos.auth.tenant_ownership_company_appointment_store import (
    OfficerSignature, SignedCompanyAppointment, company_appointment_signing_message,
)
from tools.eos.auth.tenant_ownership_governance_signature import (
    IndependentGovernanceAnchor, SignedEnrollmentDecision, enrollment_signing_message,
)
from tools.eos.auth.tenant_ownership_root_pair_apply import (
    ISSUER_KMS_ARN, RECOVERY_KMS_ARN,
    ISSUER_FINGERPRINT, RECOVERY_FINGERPRINT,
    RootPairApplyError, _preflight,
)
from tools.eos.auth.tenant_ownership_trust_root_registry import (
    ROOT_SCOPE, RECOVERY_SCOPE, SOLO_FOUNDER_TENANT,
    SOLO_FOUNDER_RECOVERY_DECISION, SOLO_FOUNDER_MANDATE_SHA256,
    TrustRootEnrollmentRequest,
)


def _raw(private: Ed25519PrivateKey) -> bytes:
    return private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )


def _fixture():
    now = datetime.now(timezone.utc)
    officer_one, officer_two, governance = (
        Ed25519PrivateKey.generate(),
        Ed25519PrivateKey.generate(),
        Ed25519PrivateKey.generate(),
    )
    anchor = IndependentGovernanceAnchor(
        verifier_identity="governance-verification-service",
        key_reference="WILSYTENANT-4CD2FZ4O:governance-officer-key",
        public_key_raw=_raw(governance),
        authority_scope="TENANT_OWNERSHIP_GOVERNANCE_ENROLLMENT",
        jurisdiction="ZA",
        tenant_id=SOLO_FOUNDER_TENANT,
        effective_from=now-timedelta(days=1),
        effective_until=now+timedelta(days=1),
        appointment_fingerprint="a"*64,
    )
    unsigned = SignedCompanyAppointment(
        anchor=anchor, resolution_document_sha256="b"*64,
        three_signer_certificate_sha256="c"*64,
        appointment_verified_at=now, officer_signatures=(),
    )
    appointment_message = company_appointment_signing_message(unsigned)
    appointment = replace(unsigned, officer_signatures=(
        OfficerSignature("officer-one", officer_one.sign(appointment_message).hex()),
        OfficerSignature("officer-two", officer_two.sign(appointment_message).hex()),
    ))
    issuer_request = TrustRootEnrollmentRequest(
        trust_root_reference=SOLO_FOUNDER_TENANT+":issuer:v1",
        fingerprint=ISSUER_FINGERPRINT, jurisdiction="ZA",
        authority_scope=ROOT_SCOPE,
        issuer_identity="wilsy-issuer-service",
        key_id=ISSUER_KMS_ARN, key_revision=1,
        valid_from=now-timedelta(hours=1), valid_until=now+timedelta(days=5),
        governance_decision_reference="WILSY-ISSUER-ROOT-ENROLLMENT-20261130",
        governance_decision_fingerprint="d"*64,
        approver_subjects=("officer-one", "officer-two"),
        required_approvals=2,
    )
    recovery_request = replace(
        issuer_request,
        trust_root_reference=SOLO_FOUNDER_TENANT+":recovery:v1",
        fingerprint=RECOVERY_FINGERPRINT, authority_scope=RECOVERY_SCOPE,
        issuer_identity="wilsy-recovery-service",
        key_id=RECOVERY_KMS_ARN,
        governance_decision_reference=SOLO_FOUNDER_RECOVERY_DECISION,
        governance_decision_fingerprint=SOLO_FOUNDER_MANDATE_SHA256,
        approver_subjects=("founder",), required_approvals=1,
    )
    def signed(request):
        unsigned_decision = SignedEnrollmentDecision(
            request=request, key_reference=anchor.key_reference,
            governance_verifier_id=anchor.verifier_identity,
            governance_verifier_version="v1",
            verified_at=now, signature_hex="0"*128,
        )
        return replace(
            unsigned_decision,
            signature_hex=governance.sign(
                enrollment_signing_message(unsigned_decision)
            ).hex(),
        )
    pins = {"officer-one":_raw(officer_one), "officer-two":_raw(officer_two)}
    return appointment, pins, signed(issuer_request), signed(recovery_request)


def _verify(appointment, pins, issuer, recovery):
    return _preflight(
        appointment=appointment,
        officer_pins=pins,
        revoked_officers=frozenset(),
        issuer_decision=issuer,
        recovery_decision=recovery,
    )


def test_company_operated_officer_signatures_verify_both_real_crypto_decisions():
    appointment, pins, issuer, recovery = _fixture()
    verifier_a, verifier_b = _verify(appointment, pins, issuer, recovery)
    assert verifier_a.verify(issuer.request).request == issuer.request
    assert verifier_b.verify(recovery.request).request == recovery.request


def test_root_fingerprint_substitution_denied_before_any_write():
    appointment, pins, issuer, recovery = _fixture()
    with pytest.raises(RootPairApplyError, match="ROOT_PAIR_SCOPE_DENIED"):
        _verify(
            appointment, pins,
            replace(issuer, request=replace(issuer.request, fingerprint="0"*64)),
            recovery,
        )


def test_root_self_issuer_or_shared_key_denied_before_any_write():
    appointment, pins, issuer, recovery = _fixture()
    with pytest.raises(RootPairApplyError, match="ROOT_PAIR_SCOPE_DENIED"):
        _verify(appointment, pins, issuer, replace(
            recovery, request=replace(
                recovery.request, issuer_identity=issuer.request.issuer_identity,
            ),
        ))


def test_missing_officer_attestation_not_converted_into_authority():
    appointment, pins, issuer, recovery = _fixture()
    with pytest.raises(Exception):
        _verify(
            replace(appointment, officer_signatures=appointment.officer_signatures[:1]),
            pins, issuer, recovery,
        )


def test_modified_root_decision_signature_denied():
    appointment, pins, issuer, recovery = _fixture()
    with pytest.raises(Exception):
        _verify(
            appointment, pins, replace(issuer, signature_hex="0"*128), recovery,
        )


# ARTIFACT: tests/unit/test_tenant_ownership_root_pair_apply.py
# VERSION: v1.0.0-ROOT-PAIR-PREFLIGHT-CERTIFICATION
# AUTHORITY BOUNDARY: Synthetic signatures only; no role-grant assertion.
# TENANT POSTURE: Canonical root pair and recovery-case only.
# FAIL-CLOSED POSTURE: Tampering or missing custody denies both roots.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
