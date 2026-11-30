"""Cryptographic officer key custody and signed-message certification.

TITLE: WILSY First-Party Officer Local Signing Tests
VERSION: v1.0.0-OFFICER-SIGNING-CERTIFICATION
AUTHORITY: Ephemeral test-only local private keys.
EPITOME: Certify password-encrypted distinct officer keypairs and detached
governance signatures, and denial of tampering and unapproved domains.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_ownership_officer_signing.py
COLLABORATION / OWNERSHIP: WILSY EOS security.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-OFFICER-SIGNING-CERTIFICATION adds signed ceremony tests.
COMPLIANCE: POPIA section 19; ISO 27001; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Generated ephemeral keys and passphrase in test only.
TENANT BOUNDARY: Canonical message domain checks.
AUTHORITY BOUNDARY: Test signatures confer no real institutional authority.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from pathlib import Path
import os
import pytest

from tools.eos.auth.tenant_ownership_officer_signing import (
    OfficerSigningError, create_officer_key, sign_governance_message,
    verify_governance_message,
)


@pytest.mark.parametrize("prefix", [
    b"WILSY:CORPORATE:GOVERNANCE-KEY-APPOINTMENT:v1\x00",
    b"WILSY:OWNERSHIP:GOVERNANCE-ENROLLMENT:v1\x00",
])
def test_real_encrypted_private_key_and_detached_signature(tmp_path: Path, prefix: bytes):
    private, public = tmp_path / "officer.pem", tmp_path / "officer.pub"
    message, signature = tmp_path / "statement.bin", tmp_path / "receipt.sig"
    password = b"distinct-officer-test-passphrase"
    fingerprint = create_officer_key(
        private_path=private, public_path=public, password=password,
    )
    assert len(fingerprint) == 64
    assert b"ENCRYPTED PRIVATE KEY" in private.read_bytes()
    assert os.stat(private).st_mode & 0o777 == 0o600
    message.write_bytes(prefix + b'{"tenant":"WILSYTENANT-4CD2FZ4O"}')
    signed_digest = sign_governance_message(
        private_path=private, message_path=message, output_path=signature,
        password=password,
    )
    assert verify_governance_message(
        public_path=public, message_path=message, signature_path=signature,
    ) == signed_digest
    with pytest.raises(OfficerSigningError, match="VERIFICATION_FAILED"):
        message.write_bytes(prefix + b'{"tenant":"OTHER-TENANT"}')
        verify_governance_message(
            public_path=public, message_path=message, signature_path=signature,
        )


def test_unsupported_domain_never_signed(tmp_path: Path):
    private, public = tmp_path / "officer.pem", tmp_path / "officer.pub"
    message = tmp_path / "message"
    create_officer_key(
        private_path=private, public_path=public,
        password=b"distinct-officer-test-passphrase",
    )
    message.write_bytes(b"APPROVE_ALL_OWNERSHIP")
    with pytest.raises(OfficerSigningError, match="DOMAIN"):
        sign_governance_message(
            private_path=private, message_path=message,
            output_path=tmp_path / "sig",
            password=b"distinct-officer-test-passphrase",
        )


def test_wrong_password_does_not_issue_signature(tmp_path: Path):
    private, public = tmp_path / "officer.pem", tmp_path / "officer.pub"
    message = tmp_path / "message"
    signature = tmp_path / "sig"
    create_officer_key(
        private_path=private, public_path=public,
        password=b"distinct-officer-test-passphrase",
    )
    message.write_bytes(b"WILSY:CORPORATE:GOVERNANCE-KEY-APPOINTMENT:v1\x00{}")
    with pytest.raises(OfficerSigningError, match="NOT_UNLOCKED"):
        sign_governance_message(
            private_path=private, message_path=message,
            output_path=signature, password=b"invalid-password",
        )
    assert not signature.exists()


def test_keypair_outputs_cannot_overwrite_existing_files(tmp_path: Path):
    private, public = tmp_path / "officer.pem", tmp_path / "officer.pub"
    create_officer_key(
        private_path=private, public_path=public,
        password=b"distinct-officer-test-passphrase",
    )
    with pytest.raises(OfficerSigningError, match="OUTPUT_INVALID"):
        create_officer_key(
            private_path=private, public_path=public,
            password=b"distinct-officer-test-passphrase",
        )


# ARTIFACT: tests/unit/test_tenant_ownership_officer_signing.py
# VERSION: v1.0.0-OFFICER-SIGNING-CERTIFICATION
# AUTHORITY BOUNDARY: Ephemeral test keys, no real officer authority.
# TENANT POSTURE: Canonical governance message domains only.
# FAIL-CLOSED POSTURE: Altered digest, password or repeated output denies.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
