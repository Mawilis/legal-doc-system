"""Purpose-bound AWS KMS capability for governed ownership evidence.

TITLE: WILSY EOS Ownership Non-Exportable Signing Adapter
VERSION: v1.0.0
AUTHORITY: Existing ownership provider contracts and independently enrolled roots.
EPITOME: Supply real Ed25519 signing and public verification without treating
AWS key creation, key tags, deployment configuration or login as ownership proof.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/tenant_ownership_kms.py
COLLABORATION / OWNERSHIP: EOS ownership composer; AWS KMS workload identity;
separately governed trust-root reader and issuer/recovery adjudication.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0 adds explicit environment configuration, exact key-purpose,
root/revision and public-key fingerprint checks, real KMS request provenance,
local signature verification and non-cached revocation/currentness reads.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No private key, static credential, raw document or
principal identity is logged; provider failures expose stable error codes only.
TENANT BOUNDARY: Fixed WILSY recovery tenant; no customer-tenant authority.
AUTHORITY BOUNDARY: Signing capability only. An independently verified enrolled
root must authorize every use; this module cannot enroll roots or issue opaque
VerifiedTenantOwnershipEvidence. The reader must close its read transaction
before returning; no AWS call participates in a Mongo transaction.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import logging
import os
import re
from typing import Any, Callable, Final, Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from tools.eos.auth.tenant_ownership_evidence_validation import signing_message
from tools.eos.auth.tenant_ownership_provider_ports import SigningReceipt, SigningRequest
from tools.eos.auth.tenant_ownership_trust_root_registry import (
    ROOT_SCOPE, RECOVERY_SCOPE, SOLO_FOUNDER_TENANT, TrustRootRecord,
)

VERSION: Final[str] = "v1.0.0"
_ALGORITHM: Final[str] = "ED25519_SHA_512"
_KEY_SPEC: Final[str] = "ECC_NIST_EDWARDS25519"
_MAX_REQUEST_AGE: Final[timedelta] = timedelta(minutes=2)
_KEY_ARN = re.compile(r"arn:aws:kms:(?P<region>[a-z]{2}-[a-z]+-\d):(?P<account>\d{12}):key/[0-9a-f-]{36}\Z")
logger = logging.getLogger("WilsyOS.Ownership.KMS")


class OwnershipKMSError(RuntimeError):
    """Stable signing/configuration denial; never carries provider error content.

    No mutation or grant is implied. A failed Sign response is not automatically
    retried by this adapter; AWS request IDs are emitted only in real receipts.
    """

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class OwnershipKMSConfiguration:
    """Deployment coordinates only, requiring independently enrolled authority.

    The ARN is exact and immutable; aliases and account-wide default keys are
    rejected. Configuration supplies no issuer appointment or root enrollment.
    """

    key_arn: str
    region: str
    trust_root_reference: str
    authority_scope: str

    def __post_init__(self) -> None:
        """Reject missing, ambiguous, cross-region or unrelated purpose inputs."""
        match = _KEY_ARN.fullmatch(self.key_arn) if type(self.key_arn) is str else None
        if match is None or match.group("region") != self.region:
            raise OwnershipKMSError("OWNERSHIP_KMS_EXACT_KEY_ARN_REQUIRED")
        if self.authority_scope not in {ROOT_SCOPE, RECOVERY_SCOPE}:
            raise OwnershipKMSError("OWNERSHIP_KMS_PURPOSE_INVALID")
        if (
            type(self.trust_root_reference) is not str
            or not self.trust_root_reference.startswith(SOLO_FOUNDER_TENANT + ":")
            or len(self.trust_root_reference) > 256
            or self.trust_root_reference != self.trust_root_reference.strip()
        ):
            raise OwnershipKMSError("OWNERSHIP_KMS_TENANT_ROOT_REQUIRED")

    @classmethod
    def from_environment(
        cls, environment: Mapping[str, str] | None = None,
    ) -> "OwnershipKMSConfiguration":
        """Read explicit server configuration; never invent a key/root or profile.

        Missing configuration fails closed before creating an AWS client. The
        ordinary AWS workload credential chain remains the credential owner.
        """
        env = os.environ if environment is None else environment
        if env.get("WILSY_OWNERSHIP_KMS_PROVIDER") != "AWS_KMS":
            raise OwnershipKMSError("OWNERSHIP_KMS_CONFIGURATION_REQUIRED")
        return cls(
            key_arn=env.get("WILSY_OWNERSHIP_KMS_KEY_ARN", ""),
            region=env.get("WILSY_OWNERSHIP_KMS_REGION", ""),
            trust_root_reference=env.get("WILSY_OWNERSHIP_KMS_TRUST_ROOT", ""),
            authority_scope=env.get("WILSY_OWNERSHIP_KMS_AUTHORITY_SCOPE", ""),
        )


def _utc(value: datetime) -> datetime:
    if type(value) is not datetime or value.tzinfo is None or value.utcoffset() is None:
        raise OwnershipKMSError("OWNERSHIP_KMS_TIME_INVALID")
    return value.astimezone(timezone.utc)


class OwnershipKMSSigningProvider:
    """Implement the existing signing/key ports with real non-exportable KMS.

    The injected root reader must use the canonical governed trust registry and
    return its actual TrustRootRecord after closing its read transaction. A key
    tag or administrator permission cannot substitute for that independent
    record. The runtime never creates keys, rewrites policies or enrolls roots.
    """

    def __init__(
        self, *, configuration: OwnershipKMSConfiguration, kms_client: Any,
        trust_root_reader: Callable[[str, datetime], TrustRootRecord | None],
        clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
    ) -> None:
        """Bind explicit capability dependencies without network or mutation."""
        if (
            type(configuration) is not OwnershipKMSConfiguration
            or kms_client is None or not callable(trust_root_reader)
            or not callable(clock)
        ):
            raise OwnershipKMSError("OWNERSHIP_KMS_DEPENDENCIES_REQUIRED")
        self._configuration = configuration
        self._kms = kms_client
        self._roots = trust_root_reader
        self._clock = clock

    @classmethod
    def from_environment(
        cls, *, trust_root_reader: Callable[[str, datetime], TrustRootRecord | None],
        environment: Mapping[str, str] | None = None,
    ) -> "OwnershipKMSSigningProvider":
        """Use ambient workload identity and bounded AWS timeouts without keys.

        boto3 is optional until this configured capability is requested. Sign
        retries are disabled because an unknown provider outcome is evidence
        uncertainty, never permission to blindly submit another signing command.
        """
        configuration = OwnershipKMSConfiguration.from_environment(environment)
        try:
            import boto3
            from botocore.config import Config
            kms = boto3.client(
                "kms", region_name=configuration.region,
                config=Config(connect_timeout=3, read_timeout=5,
                              retries={"total_max_attempts": 1}),
            )
        except Exception as error:
            logger.error("OWNERSHIP_KMS_CLIENT_UNAVAILABLE")
            raise OwnershipKMSError("OWNERSHIP_KMS_CLIENT_UNAVAILABLE") from error
        return cls(configuration=configuration, kms_client=kms,
                   trust_root_reader=trust_root_reader)

    def _authorized_key(
        self, reference: str, revision: int, at: datetime,
    ) -> tuple[Ed25519PublicKey, TrustRootRecord, str]:
        instant = _utc(at)
        cfg = self._configuration
        if reference != cfg.key_arn or type(revision) is not int or revision < 1:
            raise OwnershipKMSError("OWNERSHIP_KMS_KEY_SCOPE_DENIED")
        try:
            root = self._roots(cfg.trust_root_reference, instant)
        except Exception as error:
            logger.error("OWNERSHIP_KMS_TRUST_ROOT_UNAVAILABLE")
            raise OwnershipKMSError("OWNERSHIP_KMS_TRUST_ROOT_UNAVAILABLE") from error
        if not (
            type(root) is TrustRootRecord
            and root.trust_root_reference == cfg.trust_root_reference
            and root.authority_scope == cfg.authority_scope
            and root.key_id == reference and root.key_revision == revision
            and _utc(root.valid_from) <= instant < _utc(root.valid_until)
            and root.jurisdiction == "ZA"
        ):
            raise OwnershipKMSError("OWNERSHIP_KMS_ENROLLED_ROOT_REQUIRED")
        try:
            metadata = self._kms.describe_key(KeyId=reference)["KeyMetadata"]
            tags_response = self._kms.list_resource_tags(KeyId=reference)
            if tags_response.get("Truncated") is True:
                raise OwnershipKMSError("OWNERSHIP_KMS_PURPOSE_TAGS_AMBIGUOUS")
            tags = {item["TagKey"]: item["TagValue"] for item in tags_response["Tags"]}
            public = self._kms.get_public_key(KeyId=reference)
            if not (
                metadata.get("Arn") == reference
                and metadata.get("KeyState") == "Enabled"
                and metadata.get("Enabled") is True
                and metadata.get("KeySpec") == _KEY_SPEC
                and metadata.get("KeyUsage") == "SIGN_VERIFY"
                and metadata.get("Origin") == "AWS_KMS"
                and metadata.get("MultiRegion") is False
                and tags.get("Application") == "WILSY-EOS"
                and tags.get("Purpose") == cfg.authority_scope
                and tags.get("Tenant") == SOLO_FOUNDER_TENANT
                and public.get("KeyId") == reference
                and public.get("KeySpec") == _KEY_SPEC
                and public.get("KeyUsage") == "SIGN_VERIFY"
                and _ALGORITHM in public.get("SigningAlgorithms", ())
            ):
                raise OwnershipKMSError("OWNERSHIP_KMS_KEY_PURPOSE_DENIED")
            der = public["PublicKey"]
            fingerprint = sha256(der).hexdigest()
            key = serialization.load_der_public_key(der)
            if not isinstance(key, Ed25519PublicKey):
                raise OwnershipKMSError("OWNERSHIP_KMS_PUBLIC_KEY_INVALID")
            if fingerprint != root.fingerprint:
                raise OwnershipKMSError("OWNERSHIP_KMS_ENROLLED_KEY_MISMATCH")
        except OwnershipKMSError:
            raise
        except Exception as error:
            logger.error("OWNERSHIP_KMS_KEY_INSPECTION_UNAVAILABLE")
            raise OwnershipKMSError("OWNERSHIP_KMS_KEY_INSPECTION_UNAVAILABLE") from error
        return key, root, fingerprint

    def key_status(self, key_reference: str, revision: int, at: datetime) -> str:
        """Re-read enrolled currentness and actual key state; never cache authority.

        Invalid or unavailable reads raise a bounded denial rather than returning
        a stale ACTIVE value. This is a capability check, never an IAM decision.
        """
        self._authorized_key(key_reference, revision, at)
        return "ACTIVE"

    def public_key(self, key_reference: str, revision: int) -> Ed25519PublicKey:
        """Return only a current purpose-bound public key; no private key export."""
        return self._authorized_key(key_reference, revision, _utc(self._clock()))[0]

    def recovery_key_status(
        self, authority_id: str, trust_root_reference: str,
        trust_root_fingerprint: str, key_reference: str, revision: int, at: datetime,
    ) -> str:
        """Implement recovery trust lookup without conflating issuer/recovery scopes.

        A recovery decision must still be independently adjudicated and signed;
        this adapter checks the enrolled key, not its factual assertions.
        """
        _, root, _ = self._authorized_key(key_reference, revision, at)
        if not (
            root.authority_scope == RECOVERY_SCOPE
            and root.issuer_identity == authority_id
            and root.trust_root_reference == trust_root_reference
            and root.fingerprint == trust_root_fingerprint
        ):
            raise OwnershipKMSError("OWNERSHIP_KMS_RECOVERY_AUTHORITY_DENIED")
        return "ACTIVE"

    def sign_digest(self, request: SigningRequest) -> SigningReceipt:
        """Sign the existing domain-separated message and verify the real result.

        This method signs technical provider provenance only; it never creates
        a legal recovery decision or verified ownership result. The genuine KMS
        request ID anchors custody provenance; no synthetic audit receipt exists.
        """
        now = _utc(self._clock())
        if (
            type(request) is not SigningRequest
            or request.tenant_id != SOLO_FOUNDER_TENANT
            or request.purpose != "GOVERNED_RECOVERY"
            or self._configuration.authority_scope != ROOT_SCOPE
            or not timedelta(0) <= now - _utc(request.evaluated_at) <= _MAX_REQUEST_AGE
        ):
            raise OwnershipKMSError("OWNERSHIP_KMS_SIGNING_SCOPE_DENIED")
        key, root, fingerprint = self._authorized_key(
            request.key_reference, request.key_revision, now,
        )
        message = signing_message(request)
        try:
            response = self._kms.sign(
                KeyId=request.key_reference, Message=message,
                MessageType="RAW", SigningAlgorithm=_ALGORITHM,
            )
            signature = response["Signature"]
            request_id = response["ResponseMetadata"]["RequestId"]
            if not (
                response.get("KeyId") == request.key_reference
                and response.get("SigningAlgorithm") == _ALGORITHM
                and isinstance(signature, bytes) and len(signature) == 64
                and isinstance(request_id, str) and re.fullmatch(r"[A-Za-z0-9-]{1,128}", request_id)
            ):
                raise OwnershipKMSError("OWNERSHIP_KMS_SIGN_RESPONSE_INVALID")
            key.verify(signature, message)
        except OwnershipKMSError:
            raise
        except InvalidSignature as error:
            logger.error("OWNERSHIP_KMS_SIGNATURE_INVALID")
            raise OwnershipKMSError("OWNERSHIP_KMS_SIGNATURE_INVALID") from error
        except Exception as error:
            logger.error("OWNERSHIP_KMS_SIGN_OUTCOME_UNAVAILABLE")
            raise OwnershipKMSError("OWNERSHIP_KMS_SIGN_OUTCOME_UNAVAILABLE") from error
        signed_at = _utc(self._clock())
        # A successful signature does not override revocation during signing.
        self._authorized_key(request.key_reference, request.key_revision, signed_at)
        custody = {
            "provider": "AWS_KMS", "key_arn": request.key_reference,
            "public_key_sha256": fingerprint, "root": root.trust_root_reference,
            "revision": request.key_revision, "request_id": request_id,
            "message_sha256": sha256(message).hexdigest(),
            "signature_sha256": sha256(signature).hexdigest(),
        }
        return SigningReceipt(
            provider_id="AWS_KMS", custody_authority_id=root.issuer_identity,
            key_reference=request.key_reference, key_revision=request.key_revision,
            algorithm="Ed25519", signature=signature.hex(),
            payload_digest=request.payload_digest, purpose=request.purpose,
            signed_at=signed_at, audit_reference="AWS-KMS:" + request_id,
            custody_proof_fingerprint=sha256(json.dumps(
                custody, sort_keys=True, separators=(",", ":"),
            ).encode("utf-8")).hexdigest(),
        )


__all__ = ["VERSION", "OwnershipKMSError", "OwnershipKMSConfiguration", "OwnershipKMSSigningProvider"]

# ARTIFACT: tools/eos/auth/tenant_ownership_kms.py
# VERSION: v1.0.0
# AUTHORITY BOUNDARY: Non-exportable signing capability; independently enrolled roots required.
# TENANT POSTURE: Exact WILSY tenant and governed-recovery purpose only.
# FAIL-CLOSED POSTURE: Missing root/config, wrong purpose/key, revocation and AWS uncertainty deny.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT

