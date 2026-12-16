"""WILSY encrypted dependent-custody envelope contract.

TITLE: HR cryptographic recovery envelope tests
VERSION: v1.0.0-ENCRYPTED-DEPENDENT-CUSTODY-CERT
AUTHORITY: Local Engineering unit verification only.
EPITOME: Prove passphrase, tamper, scope and restart-safe envelope boundaries.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr_crypto_recovery_envelope.py
COLLABORATION / OWNERSHIP: Engineering checkpoint capture/restoration.
SECURITY / PRIVACY POSTURE: Synthetic bytes only; no production keys or PII.
TENANT BOUNDARY: Exact disposable tenant/database binding.
AUTHORITY BOUNDARY: Tests grant no IAM or lifecycle authority.
FINANCIAL AUTHORITY BOUNDARY: None.
CERTIFICATION / UPDATE DATE: 2026-12-16
CHANGELOG: v1.0.0-ENCRYPTED-DEPENDENT-CUSTODY-CERT covers authenticated
    encryption, incorrect passphrases, tampering, cross-tenant substitution and
    restart persistence.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
"""
import pytest

from tools.eos.engineering.hr_crypto_recovery_envelope import (
    RecoveryBinding, RecoveryEnvelopeError, open_envelope, seal,
)


def _binding() -> RecoveryBinding:
    return RecoveryBinding(
        tenant_id="browser-tenant-4a0dd5530e8f485594164053e534c0df",
        database_name="wilsy_l8_8m_r3_engineering_ac76fab9213f0b8ac5ac",
        source_revision="a" * 40,
    )


def test_envelope_round_trip_keeps_custody_encrypted_and_restart_safe():
    blob = seal(_binding(), {"applicant_key": b"a" * 32, "evidence_key": b"b" * 32,
                            "issuer_proof": "synthetic-proof"}, "correct horse battery staple")
    assert b"applicant_key" not in blob
    assert open_envelope(blob, _binding(), "correct horse battery staple")["custody"]["issuer_proof"] == "synthetic-proof"
    assert open_envelope(bytes(blob), _binding(), "correct horse battery staple")["database_name"] == _binding().database_name


def test_envelope_rejects_wrong_passphrase_and_tamper():
    blob = seal(_binding(), {"applicant_key": b"a" * 32}, "correct horse battery staple")
    with pytest.raises(RecoveryEnvelopeError, match="HR_RECOVERY_AUTHENTICATION_FAILED"):
        open_envelope(blob, _binding(), "wrong passphrase entirely")
    tampered = bytearray(blob)
    tampered[-1] ^= 1
    with pytest.raises(RecoveryEnvelopeError, match="HR_RECOVERY_ENVELOPE_TAMPERED"):
        open_envelope(bytes(tampered), _binding(), "correct horse battery staple")


def test_envelope_rejects_cross_tenant_or_database_substitution():
    blob = seal(_binding(), {"applicant_key": b"a" * 32}, "correct horse battery staple")
    other = RecoveryBinding(
        tenant_id="browser-tenant-82919a1e072c4516a98a73a46609c61b",
        database_name="wilsy_l8_8m_r3_engineering_7d3b9e4a0c62f815bd29",
        source_revision="a" * 40,
    )
    with pytest.raises(RecoveryEnvelopeError, match="HR_RECOVERY_SCOPE_MISMATCH"):
        open_envelope(blob, other, "correct horse battery staple")


# ARTIFACT: tests/unit/test_hr_crypto_recovery_envelope.py
# VERSION: v1.0.0-ENCRYPTED-DEPENDENT-CUSTODY-CERT
# AUTHORITY BOUNDARY: Unit evidence only; no IAM or business authority.
# TENANT POSTURE: Synthetic exact-scope fixtures.
# FAIL-CLOSED POSTURE: Envelope boundary failures are expected denials.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
