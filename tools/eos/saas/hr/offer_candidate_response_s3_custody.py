"""TITLE: WILSY OS HR18 Protected Candidate Response Custody
VERSION: v1.2.0-HR18-ACK-LOSS-RECONCILIATION
AUTHORITY: Protected provider custody for candidate offer responses.
EPITOME: Store the exact signer-response bytes as an immutable, versioned,
SSE-KMS object and prove the retrieved bytes still match the exact tenant,
offer, candidate, revision and evidence scope before acceptance can proceed.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_candidate_response_s3_custody.py
COLLABORATION / OWNERSHIP: HR18 candidate-response orchestration and
CandidateSigningCustodyResolver consume this provider; EOS remains the
acceptance and IAM authority.
CERTIFICATION / UPDATE DATE: 2026-12-17
CHANGELOG: v1.2.0-HR18-ACK-LOSS-RECONCILIATION adds exact-key version reconciliation after an ambiguous write acknowledgement without overwrite.\nHISTORICAL CHANGELOG: v1.1.0-HR18-FULL-SCOPE-READBACK requires the complete independently
verified candidate-response scope during protected-byte readback; the opaque
reference remains unsigned and is never treated as authorization.
HISTORICAL CHANGELOG: v1.0.0-HR18-IMMUTABLE-SIGNER-RESPONSE-CUSTODY establishes a
dedicated immutable protected-response namespace, opaque version references,
Object Lock COMPLIANCE verification, exact scope metadata and independent
SHA3-512 byte readback. The acceptance route remains fail-closed until this
provider is wired and certified against real protected storage.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Protected response bytes are never logged or
returned as metadata; browser-supplied bytes and digest claims are not trusted.
TENANT BOUNDARY: Exact tenant, offer, candidate, revision and evidence scope
are required; cross-tenant or superseded objects fail closed.
AUTHORITY BOUNDARY: Custody evidence only. This provider does not verify
candidate identity, approve an offer, admit an employee or grant IAM access.
FINANCIAL AUTHORITY BOUNDARY: No finance release, payment or settlement.
"""
from __future__ import annotations

from base64 import urlsafe_b64decode, urlsafe_b64encode
import binascii
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha3_256, sha3_512
import json
import os
import re
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError


VERSION = "v1.2.0-HR18-ACK-LOSS-RECONCILIATION"
RECORD_COLLECTION = "hr_offer_candidate_signed_response_custody"
_BUCKET = re.compile(r"^[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$")
_REGION = re.compile(r"^af-south-1$")
_KMS_ARN = re.compile(r"^arn:aws:kms:af-south-1:[0-9]{12}:key/[a-fA-F0-9-]{36}$")
_TENANT = re.compile(r"^WILSYTENANT-[A-Z0-9]+$")
_TOKEN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,255}$")
_DIGEST = re.compile(r"^[a-f0-9]{128}$")
_VERSION = re.compile(r"^[A-Za-z0-9+/=_-]{1,512}$")
_MAX_BYTES = 10_000_000


class OfferCandidateResponseCustodyError(RuntimeError):
    """Stable fail-closed provider error without protected payload disclosure."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class OfferCandidateResponseCustodyScope:
    """Exact source identity that the protected object is permitted to bind."""

    tenant_id: str
    offer_id: str
    candidate_id: str
    offer_revision: int
    offer_fingerprint: str
    document_sha3_512: str
    evidence_reference: str


@dataclass(frozen=True)
class OfferCandidateResponseCustody:
    """Opaque version identity and digest returned after verified storage."""

    provider: str
    storage_reference: str
    storage_key: str
    object_version_id: str
    tenant_id: str
    offer_id: str
    candidate_id: str
    offer_revision: int
    offer_fingerprint: str
    document_sha3_512: str
    evidence_reference: str
    response_sha3_512: str
    byte_length: int
    immutable: bool
    superseded: bool = False


def _validate_scope(scope: OfferCandidateResponseCustodyScope) -> None:
    if type(scope) is not OfferCandidateResponseCustodyScope:
        raise OfferCandidateResponseCustodyError("HR18_RESPONSE_CUSTODY_SCOPE_INVALID")
    if (
        not _TENANT.fullmatch(scope.tenant_id)
        or not _TOKEN.fullmatch(scope.offer_id)
        or not _TOKEN.fullmatch(scope.candidate_id)
        or type(scope.offer_revision) is not int
        or scope.offer_revision < 1
        or not _TOKEN.fullmatch(scope.offer_fingerprint)
        or not _DIGEST.fullmatch(scope.document_sha3_512)
        or not _TOKEN.fullmatch(scope.evidence_reference)
    ):
        raise OfferCandidateResponseCustodyError("HR18_RESPONSE_CUSTODY_SCOPE_INVALID")


def _scope_hash(value: str) -> str:
    return sha3_256(value.encode("utf-8")).hexdigest()


class VersionedKmsCandidateResponseCustody:
    """Canonical protected-byte adapter for candidate signer responses.

    The caller must provide independently verified response bytes. This class
    proves provider custody and exact readback only. It intentionally exposes
    no browser upload endpoint and cannot authorize an offer transition.
    """

    def __init__(
        self,
        *,
        bucket: str,
        kms_key_arn: str,
        region: str = "af-south-1",
        client: Any | None = None,
    ) -> None:
        if (
            not isinstance(bucket, str)
            or not _BUCKET.fullmatch(bucket)
            or not isinstance(region, str)
            or not _REGION.fullmatch(region)
            or not isinstance(kms_key_arn, str)
            or not _KMS_ARN.fullmatch(kms_key_arn)
        ):
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_CONFIGURATION_INVALID"
            )
        self.bucket = bucket
        self.kms_key_arn = kms_key_arn
        self.region = region
        self.client = client or boto3.client("s3", region_name=region)

    @classmethod
    def from_environment(cls) -> "VersionedKmsCandidateResponseCustody":
        """Load mandatory provider configuration without an insecure fallback."""
        bucket = os.environ.get("WILSY_HR18_RESPONSE_S3_BUCKET")
        kms_key_arn = os.environ.get("WILSY_HR18_RESPONSE_KMS_KEY_ARN")
        if not bucket or not kms_key_arn:
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_PROVIDER_NOT_CONFIGURED"
            )
        return cls(bucket=bucket, kms_key_arn=kms_key_arn)

    @staticmethod
    def _key(scope: OfferCandidateResponseCustodyScope) -> str:
        _validate_scope(scope)
        return (
            "hr-offer-candidate-response/v1/tenant/"
            + _scope_hash(scope.tenant_id)
            + "/offer/"
            + _scope_hash(scope.offer_id)
            + "/candidate/"
            + _scope_hash(scope.candidate_id)
            + "/revision/"
            + str(scope.offer_revision)
            + "/evidence/"
            + _scope_hash(scope.evidence_reference)
            + ".bin"
        )

    @staticmethod
    def _metadata(
        scope: OfferCandidateResponseCustodyScope, response_sha3_512: str
    ) -> dict[str, str]:
        return {
            "wilsy-custody-contract": "hr_offer_candidate_signed_response_custody/v1",
            "wilsy-state": "ACTIVE",
            "wilsy-immutable": "true",
            "wilsy-superseded": "false",
            "wilsy-tenant-sha3-256": _scope_hash(scope.tenant_id),
            "wilsy-offer-sha3-256": _scope_hash(scope.offer_id),
            "wilsy-candidate-sha3-256": _scope_hash(scope.candidate_id),
            "wilsy-offer-revision": str(scope.offer_revision),
            "wilsy-offer-fingerprint": scope.offer_fingerprint,
            "wilsy-document-sha3-512": scope.document_sha3_512,
            "wilsy-evidence-sha3-256": _scope_hash(scope.evidence_reference),
            "wilsy-response-sha3-512": response_sha3_512,
        }

    def _verify_bucket(self) -> None:
        try:
            versioning = self.client.get_bucket_versioning(Bucket=self.bucket)
            lock = self.client.get_object_lock_configuration(Bucket=self.bucket)
        except (ClientError, BotoCoreError) as error:
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_BUCKET_POLICY_UNAVAILABLE"
            ) from error
        if versioning.get("Status") != "Enabled":
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_VERSIONING_REQUIRED"
            )
        config = lock.get("ObjectLockConfiguration") or {}
        retention = (config.get("Rule") or {}).get("DefaultRetention") or {}
        duration = retention.get("Days", retention.get("Years", 0))
        if (
            config.get("ObjectLockEnabled") != "Enabled"
            or retention.get("Mode") != "COMPLIANCE"
            or type(duration) is not int
            or duration < 1
        ):
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_WORM_REQUIRED"
            )

    @staticmethod
    def _encode_reference(
        scope: OfferCandidateResponseCustodyScope,
        key: str,
        version_id: str,
        response_sha3_512: str,
    ) -> str:
        payload = {
            "v": 1,
            "provider": "aws_s3",
            "key": key,
            "version": version_id,
            "tenant": _scope_hash(scope.tenant_id),
            "offer": _scope_hash(scope.offer_id),
            "candidate": _scope_hash(scope.candidate_id),
            "revision": scope.offer_revision,
            "fingerprint": scope.offer_fingerprint,
            "evidence": _scope_hash(scope.evidence_reference),
            "document": scope.document_sha3_512,
            "response": response_sha3_512,
        }
        raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
        return urlsafe_b64encode(raw).decode().rstrip("=")

    @staticmethod
    def _decode_reference(storage_reference: str) -> dict[str, Any]:
        if not isinstance(storage_reference, str) or not storage_reference:
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_REFERENCE_INVALID"
            )
        if not re.fullmatch(r"[A-Za-z0-9_-]+", storage_reference):
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_REFERENCE_INVALID"
            )
        try:
            padded = storage_reference + "=" * (-len(storage_reference) % 4)
            payload = json.loads(urlsafe_b64decode(padded.encode()).decode())
        except (ValueError, UnicodeDecodeError, binascii.Error) as error:
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_REFERENCE_INVALID"
            ) from error
        if (
            not isinstance(payload, dict)
            or payload.get("v") != 1
            or payload.get("provider") != "aws_s3"
            or not isinstance(payload.get("key"), str)
            or not isinstance(payload.get("version"), str)
            or not _VERSION.fullmatch(payload["version"])
            or type(payload.get("revision")) is not int
            or not _DIGEST.fullmatch(payload.get("document", ""))
            or not _DIGEST.fullmatch(payload.get("response", ""))
        ):
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_REFERENCE_INVALID"
            )
        return payload

    def store_protected_response(
        self,
        *,
        scope: OfferCandidateResponseCustodyScope,
        response_bytes: bytes,
        response_sha3_512: str,
    ) -> OfferCandidateResponseCustody:
        """Create one immutable object and verify its actual provider readback."""
        _validate_scope(scope)
        if (
            type(response_bytes) is not bytes
            or not 1 <= len(response_bytes) <= _MAX_BYTES
            or not isinstance(response_sha3_512, str)
            or not _DIGEST.fullmatch(response_sha3_512)
            or sha3_512(response_bytes).hexdigest() != response_sha3_512
        ):
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_RESPONSE_BYTES_INVALID"
            )
        self._verify_bucket()
        key = self._key(scope)
        metadata = self._metadata(scope, response_sha3_512)
        try:
            write = self.client.put_object(
                Bucket=self.bucket,
                Key=key,
                Body=response_bytes,
                ContentType="application/octet-stream",
                ServerSideEncryption="aws:kms",
                SSEKMSKeyId=self.kms_key_arn,
                Metadata=metadata,
                IfNoneMatch="*",
            )
        except (ClientError, BotoCoreError) as error:
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_WRITE_FAILED"
            ) from error
        version_id = write.get("VersionId")
        if not isinstance(version_id, str) or not _VERSION.fullmatch(version_id):
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_OBJECT_VERSION_REQUIRED"
            )
        reference = self._encode_reference(scope, key, version_id, response_sha3_512)
        custody = OfferCandidateResponseCustody(
            provider="aws_s3",
            storage_reference=reference,
            storage_key=key,
            object_version_id=version_id,
            tenant_id=scope.tenant_id,
            offer_id=scope.offer_id,
            candidate_id=scope.candidate_id,
            offer_revision=scope.offer_revision,
            offer_fingerprint=scope.offer_fingerprint,
            document_sha3_512=scope.document_sha3_512,
            evidence_reference=scope.evidence_reference,
            response_sha3_512=response_sha3_512,
            byte_length=len(response_bytes),
            immutable=True,
        )
        self.verify_readback(custody)
        return custody

    def read_protected_bytes_for_scope(
        self,
        scope: OfferCandidateResponseCustodyScope,
        storage_reference: str,
    ) -> bytes:
        """Read exact protected bytes and independently verify provider truth.

        This is the callback contract required by
        ``CandidateSigningCustodyResolver``. The resolver supplies the full
        server-verified scope; this provider independently rejects any opaque
        reference whose candidate, revision, fingerprint, document, tenant,
        offer or evidence fields do not match it.
        """
        _validate_scope(scope)
        tenant_id = scope.tenant_id
        offer_id = scope.offer_id
        evidence_reference = scope.evidence_reference
        if (
            not _TENANT.fullmatch(tenant_id)
            or not _TOKEN.fullmatch(offer_id)
            or not _TOKEN.fullmatch(evidence_reference)
        ):
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_READ_SCOPE_INVALID"
            )
        payload = self._decode_reference(storage_reference)
        if (
            payload.get("tenant") != _scope_hash(tenant_id)
            or payload.get("offer") != _scope_hash(offer_id)
            or payload.get("candidate") != _scope_hash(scope.candidate_id)
            or payload.get("revision") != scope.offer_revision
            or payload.get("fingerprint") != scope.offer_fingerprint
            or payload.get("evidence") != _scope_hash(evidence_reference)
            or payload.get("document") != scope.document_sha3_512
        ):
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_CROSS_SCOPE_REJECTED"
            )
        try:
            response = self.client.get_object(
                Bucket=self.bucket,
                Key=payload["key"],
                VersionId=payload["version"],
            )
            body = response.get("Body")
            if body is None or not hasattr(body, "read"):
                raise OfferCandidateResponseCustodyError(
                    "HR18_RESPONSE_CUSTODY_BODY_MISSING"
                )
            blob = body.read(_MAX_BYTES + 1)
        except (ClientError, BotoCoreError) as error:
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_READ_FAILED"
            ) from error
        metadata = response.get("Metadata") or {}
        if (
            response.get("VersionId") != payload["version"]
            or response.get("ContentType") != "application/octet-stream"
            or response.get("ServerSideEncryption") != "aws:kms"
            or response.get("SSEKMSKeyId") != self.kms_key_arn
            or metadata.get("wilsy-custody-contract")
            != "hr_offer_candidate_signed_response_custody/v1"
            or metadata.get("wilsy-state") != "ACTIVE"
            or metadata.get("wilsy-immutable") != "true"
            or metadata.get("wilsy-superseded") != "false"
            or metadata.get("wilsy-tenant-sha3-256") != payload["tenant"]
            or metadata.get("wilsy-offer-sha3-256") != payload["offer"]
            or metadata.get("wilsy-candidate-sha3-256") != payload["candidate"]
            or metadata.get("wilsy-evidence-sha3-256") != payload["evidence"]
            or metadata.get("wilsy-offer-revision") != str(payload["revision"])
            or metadata.get("wilsy-offer-fingerprint") != scope.offer_fingerprint
            or metadata.get("wilsy-document-sha3-512") != payload["document"]
            or metadata.get("wilsy-response-sha3-512") != payload["response"]
            or not isinstance(blob, bytes)
            or not 1 <= len(blob) <= _MAX_BYTES
            or response.get("ContentLength") != len(blob)
            or sha3_512(blob).hexdigest() != payload["response"]
        ):
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_READBACK_MISMATCH"
            )
        self._verify_retention(payload["key"], payload["version"])
        return blob

    def read_protected_bytes(
        self,
        tenant_id: str,
        offer_id: str,
        evidence_reference: str,
        storage_reference: str,
    ) -> bytes:
        """Reject legacy partial-scope reads instead of weakening custody.

        The resolver retains this callable for compatibility with synthetic
        tests, but production integration must use ``read_protected_bytes_for_scope``.
        A partial callback cannot authenticate candidate, revision, fingerprint
        or document scope and therefore is never allowed to read bytes.
        """
        raise OfferCandidateResponseCustodyError(
            "HR18_RESPONSE_CUSTODY_FULL_SCOPE_REQUIRED"
        )

    def reconcile_protected_response(
        self, *, scope: OfferCandidateResponseCustodyScope,
        response_bytes: bytes, response_sha3_512: str,
    ) -> OfferCandidateResponseCustody:
        """Reconcile an ambiguous write without attempting an overwrite."""
        _validate_scope(scope)
        if (
            type(response_bytes) is not bytes
            or not 1 <= len(response_bytes) <= _MAX_BYTES
            or not _DIGEST.fullmatch(response_sha3_512)
            or sha3_512(response_bytes).hexdigest() != response_sha3_512
        ):
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_RESPONSE_BYTES_INVALID"
            )
        self._verify_bucket()
        key = self._key(scope)
        try:
            listed = self.client.list_object_versions(Bucket=self.bucket, Prefix=key)
        except (ClientError, BotoCoreError) as error:
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_RECONCILIATION_UNAVAILABLE"
            ) from error
        versions = [
            item for item in (listed.get("Versions") or [])
            if item.get("Key") == key and isinstance(item.get("VersionId"), str)
        ]
        if not versions:
            raise OfferCandidateResponseCustodyError("HR18_RESPONSE_CUSTODY_NOT_WRITTEN")
        matches: list[OfferCandidateResponseCustody] = []
        for item in versions:
            version_id = item["VersionId"]
            custody = OfferCandidateResponseCustody(
                provider="aws_s3", storage_reference=self._encode_reference(
                    scope, key, version_id, response_sha3_512,
                ), storage_key=key, object_version_id=version_id,
                tenant_id=scope.tenant_id, offer_id=scope.offer_id,
                candidate_id=scope.candidate_id, offer_revision=scope.offer_revision,
                offer_fingerprint=scope.offer_fingerprint,
                document_sha3_512=scope.document_sha3_512,
                evidence_reference=scope.evidence_reference,
                response_sha3_512=response_sha3_512,
                byte_length=len(response_bytes), immutable=True,
            )
            try:
                self.verify_readback(custody)
                if self.read_protected_bytes_for_scope(
                    scope, custody.storage_reference,
                ) == response_bytes:
                    matches.append(custody)
            except OfferCandidateResponseCustodyError:
                continue
        if len(matches) == 1 and len(versions) == 1:
            return matches[0]
        raise OfferCandidateResponseCustodyError("HR18_RESPONSE_CUSTODY_CONFLICT")

    def _verify_retention(self, key: str, version_id: str) -> None:
        try:
            retention = self.client.get_object_retention(
                Bucket=self.bucket, Key=key, VersionId=version_id
            ).get("Retention") or {}
        except (ClientError, BotoCoreError) as error:
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_RETENTION_READ_FAILED"
            ) from error
        until = retention.get("RetainUntilDate")
        if (
            retention.get("Mode") != "COMPLIANCE"
            or not isinstance(until, datetime)
            or until.tzinfo is None
            or until.astimezone(timezone.utc) <= datetime.now(timezone.utc)
        ):
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_VERSION_RETENTION_INVALID"
            )

    def verify_readback(self, custody: OfferCandidateResponseCustody) -> None:
        """Verify an exact stored version, metadata, retention and digest."""
        if (
            type(custody) is not OfferCandidateResponseCustody
            or custody.provider != "aws_s3"
            or custody.immutable is not True
            or custody.superseded is not False
            or custody.storage_reference
            != self._encode_reference(
                OfferCandidateResponseCustodyScope(
                    tenant_id=custody.tenant_id,
                    offer_id=custody.offer_id,
                    candidate_id=custody.candidate_id,
                    offer_revision=custody.offer_revision,
                    offer_fingerprint=custody.offer_fingerprint,
                    document_sha3_512=custody.document_sha3_512,
                    evidence_reference=custody.evidence_reference,
                ),
                custody.storage_key,
                custody.object_version_id,
                custody.response_sha3_512,
            )
        ):
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_EVIDENCE_SCOPE_INVALID"
            )
        scope = OfferCandidateResponseCustodyScope(
            tenant_id=custody.tenant_id,
            offer_id=custody.offer_id,
            candidate_id=custody.candidate_id,
            offer_revision=custody.offer_revision,
            offer_fingerprint=custody.offer_fingerprint,
            document_sha3_512=custody.document_sha3_512,
            evidence_reference=custody.evidence_reference,
        )
        if custody.storage_key != self._key(scope):
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_KEY_SCOPE_INVALID"
            )
        blob = self.read_protected_bytes_for_scope(scope, custody.storage_reference)
        if len(blob) != custody.byte_length:
            raise OfferCandidateResponseCustodyError(
                "HR18_RESPONSE_CUSTODY_LENGTH_MISMATCH"
            )


__all__ = [
    "VERSION",
    "RECORD_COLLECTION",
    "OfferCandidateResponseCustodyError",
    "OfferCandidateResponseCustodyScope",
    "OfferCandidateResponseCustody",
    "VersionedKmsCandidateResponseCustody",
]

# ARTIFACT: tools/eos/saas/hr/offer_candidate_response_s3_custody.py
# VERSION: v1.2.0-HR18-ACK-LOSS-RECONCILIATION
# AUTHORITY BOUNDARY: Protected signer-response custody only; no offer/IAM decision.
# TENANT POSTURE: Exact tenant, offer, candidate, revision and evidence binding.
# FAIL-CLOSED POSTURE: Missing, altered, cross-scope or superseded objects denied.
# FINANCIAL EXECUTION AUTHORITY: No finance release, payment or settlement.
# END OF WILSY OS SOVEREIGN ARTIFACT
