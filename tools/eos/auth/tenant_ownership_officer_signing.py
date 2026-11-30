"""Officer-custodied local key and detached signing tool for WILSY governance.

TITLE: WILSY EOS First-Party Officer Signing Ceremony
VERSION: v1.0.0-OFFICER-LOCAL-SIGNING
AUTHORITY: Separately authenticated WILSY-appointed human officers.
EPITOME: Generate encrypted Ed25519 officer custody and sign or verify only
canonical domain-separated company appointment or governance-root messages.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/tenant_ownership_officer_signing.py
COLLABORATION / OWNERSHIP: WILSY EOS Security and authenticated company officers.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-OFFICER-LOCAL-SIGNING adds exclusive encrypted local keys
and explicit digest-confirmed detached signature issuance.
COMPLIANCE: POPIA section 19; SOC 2 CC7.2; ISO 27001.
SECURITY / PRIVACY POSTURE: Never export unencrypted private keys; no password
command arguments, environment variables, logging or network transmission.
TENANT BOUNDARY: Signed payloads must carry WILSY's exact governance domain.
AUTHORITY BOUNDARY: Signing is not appointment, identity proof or IAM admission.
The distinct appointed persons must personally operate their own credentials.
TRANSACTION BOUNDARY: Filesystem only, no Mongo or AWS mutation.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

import argparse
from getpass import getpass
from hashlib import sha256
import os
from pathlib import Path
from typing import Final, Sequence

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey, Ed25519PublicKey,
)

VERSION: Final[str] = "v1.0.0-OFFICER-LOCAL-SIGNING"
_APPOINTMENT: Final[bytes] = b"WILSY:CORPORATE:GOVERNANCE-KEY-APPOINTMENT:v1\x00"
_ENROLLMENT: Final[bytes] = b"WILSY:OWNERSHIP:GOVERNANCE-ENROLLMENT:v1\x00"
_DOMAINS: Final[tuple[bytes, ...]] = (_APPOINTMENT, _ENROLLMENT)
_MAX_MESSAGE: Final[int] = 16384


class OfficerSigningError(RuntimeError):
    """Non-disclosing signing failure, no valid approval artifact issued."""


def _read_message(path: Path) -> bytes:
    """Read bounded, explicitly domain-separated bytes without network I/O."""
    data = path.read_bytes()
    if not (0 < len(data) <= _MAX_MESSAGE and data.startswith(_DOMAINS)):
        raise OfficerSigningError("GOVERNANCE_MESSAGE_DOMAIN_OR_SIZE_INVALID")
    return data


def _exclusive_write(path: Path, payload: bytes) -> None:
    """Create a new secure artifact; refuse symlinks and existing paths."""
    if path.is_symlink():
        raise OfficerSigningError("SIGNING_OUTPUT_SYMLINK_DENIED")
    descriptor = os.open(str(path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
    except BaseException:
        path.unlink(missing_ok=True)
        raise


def create_officer_key(*, private_path: Path, public_path: Path, password: bytes) -> str:
    """Generate a fresh separately custodied encrypted key, no operator claim.

    Physical custody and officer identity must be recorded by the WILSY
    governance process; creating this key alone never grants authority.
    """
    if (
        type(password) is not bytes or len(password) < 16
        or private_path == public_path
        or private_path.exists() or public_path.exists()
        or private_path.is_symlink() or public_path.is_symlink()
    ):
        raise OfficerSigningError("OFFICER_KEY_CUSTODY_OR_OUTPUT_INVALID")
    private = Ed25519PrivateKey.generate()
    secret = private.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.BestAvailableEncryption(password),
    )
    public = private.public_key().public_bytes(
        serialization.Encoding.Raw,
        serialization.PublicFormat.Raw,
    )
    _exclusive_write(private_path, secret)
    try:
        _exclusive_write(public_path, public.hex().encode("ascii") + b"\n")
    except BaseException:
        private_path.unlink(missing_ok=True)
        raise
    return sha256(public).hexdigest()


def sign_governance_message(
    *, private_path: Path, message_path: Path, output_path: Path, password: bytes,
) -> str:
    """Issue a detached signature for manually approved exact message bytes.

    Callers must personally review canonical fields, approve the printed digest,
    and separately prove that the officer owns the key. No IAM access is granted.
    """
    payload = _read_message(message_path)
    try:
        private = serialization.load_pem_private_key(
            private_path.read_bytes(), password=password,
        )
    except (ValueError, TypeError) as error:
        raise OfficerSigningError("OFFICER_PRIVATE_KEY_NOT_UNLOCKED") from error
    if not isinstance(private, Ed25519PrivateKey):
        raise OfficerSigningError("OFFICER_KEY_ALGORITHM_INVALID")
    signature = private.sign(payload)
    _exclusive_write(output_path, signature.hex().encode("ascii") + b"\n")
    return sha256(payload).hexdigest()


def verify_governance_message(
    *, public_path: Path, message_path: Path, signature_path: Path,
) -> str:
    """Verify detached Ed25519 bytes; never claim signer identity or authority."""
    payload = _read_message(message_path)
    try:
        public = bytes.fromhex(public_path.read_text(encoding="ascii").strip())
        signature = bytes.fromhex(signature_path.read_text(encoding="ascii").strip())
        if len(public) != 32 or len(signature) != 64:
            raise ValueError("wrong signature or public key size")
        Ed25519PublicKey.from_public_bytes(public).verify(signature, payload)
    except (ValueError, InvalidSignature) as error:
        raise OfficerSigningError("OFFICER_SIGNATURE_VERIFICATION_FAILED") from error
    return sha256(payload).hexdigest()


def main(argv: Sequence[str] | None = None) -> int:
    """Run explicit local signing ceremony without implicit signing or secrets."""
    parser = argparse.ArgumentParser(
        description="WILSY officer-governed Ed25519 signing (no IAM authority)",
    )
    actions = parser.add_subparsers(dest="command", required=True)
    key = actions.add_parser("generate-key")
    key.add_argument("--private", required=True, type=Path)
    key.add_argument("--public", required=True, type=Path)
    signer = actions.add_parser("sign")
    signer.add_argument("--private", required=True, type=Path)
    signer.add_argument("--message", required=True, type=Path)
    signer.add_argument("--output", required=True, type=Path)
    verifier = actions.add_parser("verify")
    verifier.add_argument("--public", required=True, type=Path)
    verifier.add_argument("--message", required=True, type=Path)
    verifier.add_argument("--signature", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.command == "generate-key":
        secret = getpass("New officer-controlled key passphrase (minimum 16 bytes): ")
        again = getpass("Confirm passphrase: ")
        if secret != again:
            raise OfficerSigningError("OFFICER_PASSWORD_CONFIRMATION_FAILED")
        fingerprint = create_officer_key(
            private_path=args.private, public_path=args.public,
            password=secret.encode("utf-8"),
        )
        print("OFFICER_PUBLIC_KEY_SHA256=" + fingerprint)
        return 0
    if args.command == "sign":
        message_digest = sha256(_read_message(args.message)).hexdigest()
        print("CANONICAL_MESSAGE_SHA256=" + message_digest)
        if input("Officer: after independent case review, type APPROVE EXACT DIGEST: ").strip() != "APPROVE EXACT DIGEST":
            raise OfficerSigningError("OFFICER_EXPLICIT_APPROVAL_REQUIRED")
        secret = getpass("Officer-controlled signing passphrase: ")
        signed = sign_governance_message(
            private_path=args.private, message_path=args.message,
            output_path=args.output, password=secret.encode("utf-8"),
        )
        print("DETACHED_SIGNATURE_MESSAGE_SHA256=" + signed)
        return 0
    digest = verify_governance_message(
        public_path=args.public, message_path=args.message,
        signature_path=args.signature,
    )
    print("VERIFIED_MESSAGE_SHA256=" + digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = [
    "VERSION", "OfficerSigningError", "create_officer_key",
    "sign_governance_message", "verify_governance_message", "main",
]

# ARTIFACT: tools/eos/auth/tenant_ownership_officer_signing.py
# VERSION: v1.0.0-OFFICER-LOCAL-SIGNING
# AUTHORITY BOUNDARY: Officers alone sign; local keygen is not appointment proof.
# TENANT POSTURE: Domain-separated WILSY governance only.
# FAIL-CLOSED POSTURE: Missing passphrase or unsigned statement denies.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
