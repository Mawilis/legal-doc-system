#!/usr/bin/env python3
# TITLE: WILSY EOS Local Global Principal MFA KMS Capability Probe
# VERSION: v1.0.0-LOCAL-EOS-MFA-KMS-CAPABILITY-PROBE
# AUTHORITY: Local-development cryptographic capability verification only.
# EPITOME: Verify the dedicated assumed AWS role and perform an ephemeral synthetic KMS encrypt/decrypt round trip using the exact MFA encryption context; this probe does not implement or claim production factor-storage integration.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/global_principal_mfa_kms_probe.py
# COLLABORATION / OWNERSHIP: WILSY OS Core Engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-25.
# CHANGELOG: v1.0.0 establishes a self-contained local KMS capability probe for the current branch, whose authentication package does not contain the historical envelope adapter. It preserves exact account, role, key ARN, region and encryption-context checks without importing absent modules.
# COMPLIANCE: WILSY OS AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
# SECURITY / PRIVACY POSTURE: Uses ambient assumed-role credentials; generates synthetic ephemeral plaintext; emits no credentials, key material, plaintext, ciphertext, factor secret or database content; performs no local-key fallback.
# TENANT BOUNDARY: Synthetic probe principal only; no tenant identity, membership, MFA enrollment, factor record or session is read or changed.
# AUTHORITY BOUNDARY: Local AWS KMS capability verification only; no authentication, factor, IAM, membership, session or business authority is issued or changed.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution authority; Kennel EOS remains exclusive.

"""Verify local EOS access to the dedicated Global Principal MFA KMS key.

This is an infrastructure capability probe, not the production MFA factor
repository or envelope adapter. It performs one synthetic KMS encrypt/decrypt
round trip and never reads or writes authentication-factor persistence.
"""
from __future__ import annotations

import hmac
import os
import re
import secrets
import sys
from typing import Any

EXPECTED_ACCOUNT_ID = "121014832643"
EXPECTED_ROLE_NAME = "wilsy-eos-global-mfa-local-development"
EXPECTED_REGION = "af-south-1"
EXPECTED_PROVIDER = "AWS_KMS"
ENCRYPTION_PURPOSE = "GLOBAL_PRINCIPAL_TOTP"


def _required_configuration() -> tuple[str, str]:
    """Validate the explicit KMS provider, full key ARN and matching region."""
    provider = os.environ.get("WILSY_GLOBAL_MFA_KMS_PROVIDER", "").strip().upper()
    key_arn = os.environ.get("WILSY_GLOBAL_MFA_KMS_KEY_ID", "").strip()
    configured_region = os.environ.get("WILSY_GLOBAL_MFA_KMS_REGION", "").strip()
    aws_region = os.environ.get("AWS_REGION", "").strip()

    if provider != EXPECTED_PROVIDER:
        raise RuntimeError("LOCAL_EOS_MFA_KMS_PROVIDER_INVALID")
    if configured_region != EXPECTED_REGION or aws_region != EXPECTED_REGION:
        raise RuntimeError("LOCAL_EOS_MFA_KMS_REGION_INVALID")
    if not re.fullmatch(
        rf"arn:aws:kms:{re.escape(EXPECTED_REGION)}:{EXPECTED_ACCOUNT_ID}:key/[A-Za-z0-9-]{{12,}}",
        key_arn,
    ):
        raise RuntimeError("LOCAL_EOS_MFA_KMS_KEY_ARN_INVALID")
    return key_arn, configured_region


def _verify_identity(identity: dict[str, Any]) -> None:
    """Require the exact local-development account and assumed role."""
    expected_prefix = (
        f"arn:aws:sts::{EXPECTED_ACCOUNT_ID}:assumed-role/"
        f"{EXPECTED_ROLE_NAME}/"
    )
    caller_arn = identity.get("Arn")
    if (
        identity.get("Account") != EXPECTED_ACCOUNT_ID
        or not isinstance(caller_arn, str)
        or not caller_arn.startswith(expected_prefix)
    ):
        raise RuntimeError("LOCAL_EOS_MFA_ROLE_IDENTITY_REQUIRED")


def _verify_round_trip(client: Any, key_arn: str) -> None:
    """Prove KMS encrypt/decrypt using only an ephemeral synthetic payload."""
    plaintext = secrets.token_urlsafe(32).encode("utf-8")
    encryption_context = {
        "purpose": ENCRYPTION_PURPOSE,
        "principal_id": f"WILSY_KMS_STARTUP_PROBE:{secrets.token_hex(16)}",
        "credential_revision": "0",
    }

    encrypted = client.encrypt(
        KeyId=key_arn,
        Plaintext=plaintext,
        EncryptionContext=encryption_context,
    )
    ciphertext = encrypted.get("CiphertextBlob")
    if (
        not isinstance(ciphertext, (bytes, bytearray))
        or not ciphertext
        or encrypted.get("KeyId") != key_arn
    ):
        raise RuntimeError("LOCAL_EOS_MFA_KMS_ENCRYPTION_INVALID")

    decrypted = client.decrypt(
        CiphertextBlob=bytes(ciphertext),
        KeyId=key_arn,
        EncryptionContext=encryption_context,
    )
    recovered = decrypted.get("Plaintext")
    if (
        not isinstance(recovered, (bytes, bytearray))
        or decrypted.get("KeyId") != key_arn
        or not hmac.compare_digest(bytes(recovered), plaintext)
    ):
        raise RuntimeError("LOCAL_EOS_MFA_KMS_DECRYPTION_INVALID")


def main() -> int:
    """Return success only after exact identity and synthetic KMS round trip.

    No AWS resource, factor, tenant record, or session is created. All AWS
    access uses the process's configured assumed-role credential chain.
    """
    try:
        import boto3

        key_arn, region = _required_configuration()
        session = boto3.Session(region_name=region)
        _verify_identity(session.client("sts").get_caller_identity())
        _verify_round_trip(session.client("kms"), key_arn)
    except Exception as error:
        print(
            f"LOCAL_EOS_MFA_KMS_PROBE=FAILED ({type(error).__name__})",
            file=sys.stderr,
        )
        return 1

    print("LOCAL_EOS_MFA_ROLE=VERIFIED")
    print("LOCAL_EOS_MFA_KMS_ENCRYPT_DECRYPT=PASSED")
    print("LOCAL_EOS_MFA_KMS_STARTUP_PROBE=PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


# ARTIFACT: global_principal_mfa_kms_probe.py
# VERSION: v1.0.0-LOCAL-EOS-MFA-KMS-CAPABILITY-PROBE
# AUTHORITY BOUNDARY: Local AWS account, role and KMS capability verification only.
# TENANT POSTURE: Synthetic probe principal only; no tenant or authentication-factor records are read or mutated.
# FAIL-CLOSED POSTURE: Missing, mismatched or unavailable identity/KMS capability exits nonzero; no cryptographic fallback.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
