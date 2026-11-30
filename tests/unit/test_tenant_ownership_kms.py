"""TITLE: WILSY Ownership KMS Capability Certificate
VERSION: v1.0.0
AUTHORITY: Isolated cryptographic/provider contract tests, never production keys.
EPITOME: Prove exact purpose/root, real-message signing verification and denial
before provider commands when independent authority is absent or revoked.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_ownership_kms.py
COLLABORATION / OWNERSHIP: EOS ownership provider and validation contracts.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0 certifies the new AWS KMS adapter against synthetic keys only.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No real account, credentials or corporate evidence.
TENANT BOUNDARY: Fixed tenant constant tested without real authority records.
AUTHORITY BOUNDARY: Test doubles cannot enroll roots or grant IAM authority.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from typing import Any

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import pytest

from tools.eos.auth.tenant_ownership_evidence_validation import verify_signing_receipt
from tools.eos.auth.tenant_ownership_kms import (
    OwnershipKMSConfiguration, OwnershipKMSError, OwnershipKMSSigningProvider,
)
from tools.eos.auth.tenant_ownership_provider_ports import SigningRequest
from tools.eos.auth.tenant_ownership_trust_root_registry import (
    ROOT_SCOPE, RECOVERY_SCOPE, SOLO_FOUNDER_TENANT, TrustRootRecord,
)

ARN = "arn:aws:kms:af-south-1:000000000001:key/00000000-0000-0000-0000-000000000001"
ROOT = SOLO_FOUNDER_TENANT + ":synthetic-root"
NOW = datetime(2026, 11, 30, tzinfo=timezone.utc)


class KMS:
    """Test-only KMS facade; private key never used by production adapter."""

    def __init__(self) -> None:
        self.key = Ed25519PrivateKey.generate()
        self.purpose = ROOT_SCOPE
        self.sign_calls = 0
        self.corrupt = False
        self.unknown_outcome = False

    def describe_key(self, **kwargs: Any) -> dict[str, Any]:
        assert kwargs == {"KeyId": ARN}
        return {"KeyMetadata": {"Arn": ARN, "KeyState": "Enabled", "Enabled": True,
                "KeySpec": "ECC_NIST_EDWARDS25519", "KeyUsage": "SIGN_VERIFY",
                "Origin": "AWS_KMS", "MultiRegion": False}}

    def list_resource_tags(self, **kwargs: Any) -> dict[str, Any]:
        assert kwargs == {"KeyId": ARN}
        return {"Tags": [{"TagKey": k, "TagValue": v} for k, v in {
            "Application": "WILSY-EOS", "Purpose": self.purpose,
            "Tenant": SOLO_FOUNDER_TENANT,
        }.items()]}

    def get_public_key(self, **kwargs: Any) -> dict[str, Any]:
        assert kwargs == {"KeyId": ARN}
        return {"KeyId": ARN, "KeySpec": "ECC_NIST_EDWARDS25519",
                "KeyUsage": "SIGN_VERIFY", "SigningAlgorithms": ["ED25519_SHA_512"],
                "PublicKey": self.key.public_key().public_bytes(
                    serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)}

    def sign(self, **kwargs: Any) -> dict[str, Any]:
        self.sign_calls += 1
        assert kwargs["KeyId"] == ARN
        assert kwargs["MessageType"] == "RAW"
        assert kwargs["SigningAlgorithm"] == "ED25519_SHA_512"
        if self.unknown_outcome:
            raise TimeoutError("synthetic unknown outcome")
        return {"KeyId": ARN, "SigningAlgorithm": "ED25519_SHA_512",
                "Signature": b"x" * 64 if self.corrupt else self.key.sign(kwargs["Message"]),
                "ResponseMetadata": {"RequestId": "synthetic-aws-request-1"}}


def fixture():
    """Build synthetic independently enrolled root and explicit capability."""
    kms = KMS()
    root = TrustRootRecord(
        trust_root_reference=ROOT,
        fingerprint=sha256(kms.get_public_key(KeyId=ARN)["PublicKey"]).hexdigest(),
        jurisdiction="ZA", authority_scope=ROOT_SCOPE, issuer_identity="synthetic-issuer",
        key_id=ARN, key_revision=1, valid_from=NOW - timedelta(minutes=1),
        valid_until=NOW + timedelta(hours=1), governance_decision_reference="test-governance",
        governance_decision_fingerprint="test-fingerprint", approver_subjects=("test-human",),
        required_approvals=1, governance_verifier_id="test-verifier",
        governance_verifier_version="test-v1", governance_proof_fingerprint="test-proof",
        enrolled_at=NOW - timedelta(minutes=1), revision=1,
    )
    roots: list[TrustRootRecord | None] = [root]
    def read(reference: str, at: datetime) -> TrustRootRecord | None:
        assert reference == ROOT
        assert at.tzinfo is not None
        return roots[0]
    provider = OwnershipKMSSigningProvider(
        configuration=OwnershipKMSConfiguration(ARN, "af-south-1", ROOT, ROOT_SCOPE),
        kms_client=kms, trust_root_reader=read, clock=lambda: NOW,
    )
    request = SigningRequest("a" * 64, "sha256", ARN, 1, "GOVERNED_RECOVERY",
                             SOLO_FOUNDER_TENANT, NOW)
    return kms, roots, provider, request


def test_real_ed25519_message_verification_and_actual_request_provenance():
    kms, _, provider, request = fixture()
    receipt = provider.sign_digest(request)
    verify_signing_receipt(request, receipt, provider)
    assert receipt.audit_reference == "AWS-KMS:synthetic-aws-request-1"
    assert receipt.custody_authority_id == "synthetic-issuer"
    assert len(receipt.custody_proof_fingerprint) == 64
    assert kms.sign_calls == 1


@pytest.mark.parametrize("field,value", [
    ("tenant_id", "another-tenant"), ("purpose", "TENANT_GENESIS"),
    ("key_reference", ARN.replace("000000000001:key", "000000000002:key")),
    ("key_revision", 2), ("evaluated_at", NOW - timedelta(minutes=3)),
    ("evaluated_at", NOW + timedelta(seconds=1)),
])
def test_scope_substitution_never_signs(field, value):
    kms, _, provider, request = fixture()
    with pytest.raises(OwnershipKMSError):
        provider.sign_digest(replace(request, **{field: value}))
    assert kms.sign_calls == 0


def test_missing_independently_enrolled_root_never_calls_sign():
    kms, roots, provider, request = fixture()
    roots[0] = None
    with pytest.raises(OwnershipKMSError, match="ENROLLED_ROOT_REQUIRED"):
        provider.sign_digest(request)
    assert kms.sign_calls == 0


@pytest.mark.parametrize("purpose", ["GLOBAL_PRINCIPAL_TOTP", "Institutional-Subordinate-CA", RECOVERY_SCOPE])
def test_other_key_purposes_never_sign(purpose):
    kms, _, provider, request = fixture()
    kms.purpose = purpose
    with pytest.raises(OwnershipKMSError, match="KEY_PURPOSE_DENIED"):
        provider.sign_digest(request)
    assert kms.sign_calls == 0


def test_wrong_enrolled_public_key_fingerprint_never_signs():
    kms, roots, provider, request = fixture()
    assert roots[0] is not None
    roots[0] = replace(roots[0], fingerprint="b" * 64)
    with pytest.raises(OwnershipKMSError, match="ENROLLED_KEY_MISMATCH"):
        provider.sign_digest(request)
    assert kms.sign_calls == 0


def test_corrupt_aws_signature_fails_local_verification():
    kms, _, provider, request = fixture()
    kms.corrupt = True
    with pytest.raises(OwnershipKMSError, match="SIGNATURE_INVALID"):
        provider.sign_digest(request)
    assert kms.sign_calls == 1


def test_unknown_signing_outcome_is_never_automatically_replayed():
    kms, _, provider, request = fixture()
    kms.unknown_outcome = True
    with pytest.raises(OwnershipKMSError, match="SIGN_OUTCOME_UNAVAILABLE"):
        provider.sign_digest(request)
    assert kms.sign_calls == 1


def test_revoked_root_cannot_be_reused_by_cached_key():
    _, roots, provider, request = fixture()
    assert provider.key_status(ARN, 1, NOW) == "ACTIVE"
    roots[0] = None
    with pytest.raises(OwnershipKMSError, match="ENROLLED_ROOT_REQUIRED"):
        provider.key_status(ARN, 1, NOW)


@pytest.mark.parametrize("env", [{}, {"WILSY_OWNERSHIP_KMS_PROVIDER": "AWS_KMS"}])
def test_unconfigured_provider_never_invents_key_or_trust(env):
    with pytest.raises(OwnershipKMSError):
        OwnershipKMSConfiguration.from_environment(env)


def test_recovery_key_cannot_impersonate_the_issuer():
    _, _, provider, _ = fixture()
    with pytest.raises(OwnershipKMSError, match="RECOVERY_AUTHORITY_DENIED"):
        provider.recovery_key_status("synthetic-issuer", ROOT, "a" * 64, ARN, 1, NOW)


# ARTIFACT: tests/unit/test_tenant_ownership_kms.py
# VERSION: v1.0.0
# AUTHORITY BOUNDARY: Synthetic cryptography only; no production root or IAM grant.
# TENANT POSTURE: Cross-tenant substitution denied before signing.
# FAIL-CLOSED POSTURE: No root, wrong purpose/key, uncertainty and corrupt signature deny.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT

