"""TITLE: WILSY EOS protected applicant profile custody registry.
VERSION: v1.5.0-RECOVERY-PROFILE-BINDING
AUTHORITY: WILSY OS Core Governance.
EPITOME: Store encrypted applicant identity/contact records with exact-tenant
         transaction and immutable non-PII command evidence.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/protected_applicant_profile_registry.py
COLLABORATION / OWNERSHIP: Python EOS hiring lifecycle router owns authentication,
    authorization, approved-headcount admission and command transaction.
CERTIFICATION / UPDATE DATE: 2026-12-11.
CHANGELOG:
  v1.5.0-RECOVERY-PROFILE-BINDING — Refuses normal binding of a reserved practice recovery profile; only an approved exact-candidate recovery binding can pass verification.
  v1.4.0-REQUISITION-BOUND-PROTECTED-IDENTITY-READ — Requires an optional exact requisition match before protected-name decryption; existing create/replay behavior is unchanged.
  v1.1.0-CRYPTOGRAPHIC-BINDING-CERT — Requires KMS decrypt and canonical payload validation before binding a profile to a candidate; hashes tenant/profile identifiers in KMS context to avoid exposing raw scope metadata in CloudTrail.
  v1.0.0-ENCRYPTED-APPLICANT-CUSTODY — Introduces KMS-encrypted applicant profile
  custody and exact-tenant, event-backed idempotent creation and binding reads.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: KMS encryption context binds tenant and profile;
    database and immutable events contain no plaintext name, email, or phone.
    Decryption is explicit and must be exposed only through authorized callers.
TENANT BOUNDARY: All profile and replay queries require exact tenant_id.
AUTHORITY BOUNDARY: Persistence/custody only. Does not verify legal identity,
    admit employees, create principals, memberships, offer approvals, or grants.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment or settlement authority.
TRANSACTION BOUNDARY: The caller supplies a live MongoDB session; KMS work
    occurs outside the caller's database transaction wherever possible.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import hmac
import json
import re
import secrets
from typing import Any

from botocore.exceptions import BotoCoreError, ClientError
from bson.binary import Binary
from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

VERSION = "v1.5.0-RECOVERY-PROFILE-BINDING"
PROFILE_COLLECTION = "wilsy_hr_protected_applicant_profiles"
PROFILE_EVENT_COLLECTION = "wilsy_hr_protected_applicant_profile_events"
SCHEMA = "wilsy.hr.applicant_profile.v1"
REFERENCE_PREFIX = "applicant-profile://"
_MAX_PLAINTEXT_BYTES = 4096
_REFERENCE_RE = re.compile(r"^applicant-profile://[a-f0-9]{32}$")
_ALLOWED_FIELDS = frozenset({"legal_given_name", "legal_family_name", "contact_email", "contact_phone"})
_REQUIRED_FIELDS = frozenset({"legal_given_name", "legal_family_name", "contact_email"})


class ApplicantProfileError(RuntimeError):
    """Structured, non-PII failure at the protected profile custody boundary."""

    def __init__(self, code: str) -> None:
        """Expose only a stable institutional error code."""
        self.code = code
        super().__init__(code)


class ApplicantProfileConflict(ApplicantProfileError):
    """Signal a divergent replay or identity collision within one tenant."""


class ApplicantProfileNotFound(ApplicantProfileError):
    """Signal absence without revealing any other tenant's applicant records."""


def _scope(value: object, error_code: str) -> str:
    """Accept a nonempty, whitespace-stable authority or identity component."""
    if not isinstance(value, str) or not value or value != value.strip():
        raise ApplicantProfileError(error_code)
    return value


def _transaction(session: object) -> object:
    """Require a caller-owned MongoDB transaction session for every registry operation."""
    if session is None:
        raise ApplicantProfileError("APPLICANT_PROFILE_TRANSACTION_REQUIRED")
    return session


def _profile_bytes(fields: object) -> bytes:
    """Validate applicant PII and serialize it canonically, without logging data."""
    if not isinstance(fields, dict) or not _REQUIRED_FIELDS.issubset(fields):
        raise ApplicantProfileError("APPLICANT_PROFILE_FIELDS_INVALID")
    if not fields.keys() <= _ALLOWED_FIELDS:
        raise ApplicantProfileError("APPLICANT_PROFILE_FIELDS_INVALID")
    for name, value in fields.items():
        if not isinstance(value, str) or not value or value != value.strip() or len(value) > 240:
            raise ApplicantProfileError("APPLICANT_PROFILE_FIELDS_INVALID")
        if any(ord(character) < 32 for character in value):
            raise ApplicantProfileError("APPLICANT_PROFILE_FIELDS_INVALID")
    # When a telephone is supplied, all clients must send canonical E.164.
    # No country/identity is inferred and an omitted phone remains valid.
    if "contact_phone" in fields and re.fullmatch(r"\+[1-9]\d{1,14}", fields["contact_phone"]) is None:
        raise ApplicantProfileError("APPLICANT_PROFILE_PHONE_E164_REQUIRED")
    email = fields["contact_email"]
    if (
        len(email) > 254 or "@" not in email or
        email.count("@") != 1 or not email.split("@")[0] or
        "." not in email.split("@")[1] or " " in email
    ):
        raise ApplicantProfileError("APPLICANT_PROFILE_EMAIL_INVALID")
    data = json.dumps(fields, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if len(data) > _MAX_PLAINTEXT_BYTES:
        raise ApplicantProfileError("APPLICANT_PROFILE_TOO_LARGE")
    return data


def _reference(value: object) -> str:
    """Validate an opaque, server-issued profile reference without tenant inference."""
    if not isinstance(value, str) or _REFERENCE_RE.fullmatch(value) is None:
        raise ApplicantProfileError("APPLICANT_PROFILE_REFERENCE_INVALID")
    return value


def _context(tenant_id: str, profile_reference: str, requisition_id: str) -> dict[str, str]:
    """Bind KMS operations cryptographically to tenant, profile and schema."""
    return {
        "tenant_scope_sha3_512": sha3_512(tenant_id.encode("utf-8")).hexdigest(),
        "profile_scope_sha3_512": sha3_512(profile_reference.encode("utf-8")).hexdigest(),
        "requisition_scope_sha3_512": sha3_512(requisition_id.encode("utf-8")).hexdigest(),
        "schema": SCHEMA,
    }


class ProtectedApplicantProfileRegistry:
    """Encrypt/decrypt applicant fields and persist exact-tenant custody evidence.

    Authenticated EOS callers must independently admit read/create authority.
    This registry never returns plaintext from create or bind operations. The
    read_profile method intentionally performs decryption only for callers that
    have already passed a dedicated protected-profile read authorization.
    """

    __slots__ = ("_profiles", "_events", "_kms", "_key_id")

    def __init__(self, profiles: Any, events: Any, *, kms_client: Any, kms_key_id: str) -> None:
        """Bind collections and an explicitly configured KMS key; fail closed on gaps."""
        if profiles is None or events is None or kms_client is None:
            raise ApplicantProfileError("APPLICANT_PROFILE_DEPENDENCY_UNAVAILABLE")
        self._key_id = _scope(kms_key_id, "APPLICANT_PROFILE_KMS_KEY_REQUIRED")
        self._profiles = profiles
        self._events = events
        self._kms = kms_client

    @staticmethod
    def ensure_indexes(profiles: Any, events: Any) -> None:
        """Create tenant-first unique profile and immutable command indexes."""
        try:
            profiles.create_index(
                [("tenant_id", ASCENDING), ("profile_reference", ASCENDING)],
                unique=True, name="uq_applicant_profile_tenant_reference",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("idempotency_key", ASCENDING)],
                unique=True, name="uq_applicant_profile_tenant_idempotency",
            )
            events.create_index(
                [("tenant_id", ASCENDING), ("profile_reference", ASCENDING)],
                unique=True, name="uq_applicant_profile_tenant_created_event",
            )
        except PyMongoError as error:
            raise ApplicantProfileError("APPLICANT_PROFILE_INDEX_UNAVAILABLE") from error

    def _encrypt(self, *, tenant_id: str, profile_reference: str, requisition_id: str, plaintext: bytes) -> bytes:
        """Encrypt applicant data through configured AWS KMS with scope-bound context."""
        try:
            response = self._kms.encrypt(
                KeyId=self._key_id, Plaintext=plaintext,
                EncryptionContext=_context(tenant_id, profile_reference, requisition_id),
            )
            result = response.get("CiphertextBlob")
            if not isinstance(result, bytes) or not result:
                raise ApplicantProfileError("APPLICANT_PROFILE_ENCRYPTION_UNAVAILABLE")
            return result
        except (BotoCoreError, ClientError) as error:
            raise ApplicantProfileError("APPLICANT_PROFILE_ENCRYPTION_UNAVAILABLE") from error

    def _decrypt(self, *, tenant_id: str, profile_reference: str, row: dict[str, Any]) -> bytes:
        """Decrypt only a tenant-matched, structurally verified record."""
        blob = row.get("ciphertext")
        if not isinstance(blob, (bytes, Binary)) or not blob:
            raise ApplicantProfileError("APPLICANT_PROFILE_CIPHERTEXT_INVALID")
        if row.get("schema") != SCHEMA:
            raise ApplicantProfileError("APPLICANT_PROFILE_SCHEMA_INVALID")
        requisition = _scope(row.get("requisition_id"), "APPLICANT_PROFILE_REQUISITION_INVALID")
        try:
            response = self._kms.decrypt(
                CiphertextBlob=bytes(blob),
                EncryptionContext=_context(tenant_id, profile_reference, requisition),
            )
            plaintext = response.get("Plaintext")
            if not isinstance(plaintext, bytes) or not plaintext:
                raise ApplicantProfileError("APPLICANT_PROFILE_DECRYPTION_UNAVAILABLE")
            return plaintext
        except (BotoCoreError, ClientError) as error:
            raise ApplicantProfileError("APPLICANT_PROFILE_DECRYPTION_UNAVAILABLE") from error

    def create_profile(
        self, *, tenant_id: str, requisition_id: str, actor_principal_id: str, idempotency_key: str,
        fields: dict[str, str], session: object,
    ) -> str:
        """Persist encrypted identity and one non-PII creation event atomically.

        Exact replay returns its prior reference after decrypting and comparing
        the original semantic payload using constant-time comparison. A
        divergent replay or another actor's replay fails closed. All MongoDB
        reads and writes use the caller's transaction.
        """
        tenant = _scope(tenant_id, "APPLICANT_PROFILE_TENANT_INVALID")
        requisition = _scope(requisition_id, "APPLICANT_PROFILE_REQUISITION_INVALID")
        actor = _scope(actor_principal_id, "APPLICANT_PROFILE_ACTOR_INVALID")
        key = _scope(idempotency_key, "APPLICANT_PROFILE_IDEMPOTENCY_INVALID")
        tx = _transaction(session)
        plaintext = _profile_bytes(fields)
        try:
            prior = self._events.find_one(
                {"tenant_id": tenant, "idempotency_key": key}, session=tx,
            )
            if prior is not None:
                ref = _reference(prior.get("profile_reference"))
                if (prior.get("actor_principal_id") != actor or prior.get("action") != "APPLICANT_PROFILE_CREATED"
                    or prior.get("requisition_id") != requisition):
                    raise ApplicantProfileConflict("APPLICANT_PROFILE_DIVERGENT_REPLAY")
                row = self._profiles.find_one(
                    {"tenant_id": tenant, "profile_reference": ref}, session=tx,
                )
                if row is None or row.get("requisition_id") != requisition:
                    raise ApplicantProfileError("APPLICANT_PROFILE_EVENT_INCONSISTENT")
                prior_bytes = self._decrypt(tenant_id=tenant, profile_reference=ref, row=row)
                if not hmac.compare_digest(prior_bytes, plaintext):
                    raise ApplicantProfileConflict("APPLICANT_PROFILE_DIVERGENT_REPLAY")
                return ref

            ref = REFERENCE_PREFIX + secrets.token_hex(16)
            ciphertext = self._encrypt(
                tenant_id=tenant, profile_reference=ref, requisition_id=requisition, plaintext=plaintext,
            )
            now = datetime.now(timezone.utc)
            self._profiles.insert_one({
                "tenant_id": tenant, "profile_reference": ref, "requisition_id": requisition,
                "schema": SCHEMA, "ciphertext": Binary(ciphertext), "kms_key_id": self._key_id,
                "created_by_principal_id": actor, "created_at": now,
            }, session=tx)
            self._events.insert_one({
                "tenant_id": tenant, "profile_reference": ref, "requisition_id": requisition,
                "action": "APPLICANT_PROFILE_CREATED",
                "actor_principal_id": actor, "idempotency_key": key,
                "created_at": now, "schema": SCHEMA,
            }, session=tx)
            return ref
        except ApplicantProfileError:
            raise
        except DuplicateKeyError as error:
            raise ApplicantProfileConflict("APPLICANT_PROFILE_CONCURRENT_CREATE") from error
        except PyMongoError as error:
            raise ApplicantProfileError("APPLICANT_PROFILE_WRITE_UNAVAILABLE") from error

    def verify_reference(self, *, tenant_id: str, requisition_id: str, profile_reference: str,
                         session: object, recovery_candidate_id: str | None = None) -> None:
        """Validate durable, encrypted, exact-tenant profile custody before binding.

        This is an existence-and-structure check, not legal-identity proof.
        Neither a stale uncommitted reference nor another tenant's reference
        can pass this check. A reserved recovery profile can be used only for
        its separately approved, exact candidate; normal intake cannot bind it.
        """
        tenant = _scope(tenant_id, "APPLICANT_PROFILE_TENANT_INVALID")
        ref = _reference(profile_reference)
        requisition = _scope(requisition_id, "APPLICANT_PROFILE_REQUISITION_INVALID")
        tx = _transaction(session)
        try:
            row = self._profiles.find_one(
                {"tenant_id": tenant, "profile_reference": ref}, session=tx,
            )
        except PyMongoError as error:
            raise ApplicantProfileError("APPLICANT_PROFILE_READ_UNAVAILABLE") from error
        if row is None or row.get("requisition_id") != requisition:
            raise ApplicantProfileNotFound("APPLICANT_PROFILE_NOT_FOUND")
        if "practice_recovery" in row:
            binding = row["practice_recovery"]
            if (not isinstance(binding, dict) or binding.get("status") != "APPROVED"
                    or not recovery_candidate_id
                    or binding.get("candidate_id") != recovery_candidate_id):
                raise ApplicantProfileConflict("APPLICANT_PROFILE_RECOVERY_BINDING_REQUIRED")
        if (
            row.get("schema") != SCHEMA or
            not isinstance(row.get("ciphertext"), (bytes, Binary)) or
            not row.get("ciphertext") or
            not isinstance(row.get("kms_key_id"), str) or
            not row.get("kms_key_id")
        ):
            raise ApplicantProfileError("APPLICANT_PROFILE_RECORD_CORRUPT")
        plaintext = self._decrypt(tenant_id=tenant, profile_reference=ref, row=row)
        try:
            decoded = json.loads(plaintext)
            validated = _profile_bytes(decoded)
        except (ValueError, TypeError, UnicodeDecodeError, ApplicantProfileError) as error:
            raise ApplicantProfileError("APPLICANT_PROFILE_PAYLOAD_CORRUPT") from error
        if not hmac.compare_digest(validated, plaintext):
            raise ApplicantProfileError("APPLICANT_PROFILE_PAYLOAD_CORRUPT")

    def read_profile(
        self, *, tenant_id: str, profile_reference: str, session: object,
        expected_requisition_id: str | None = None,
    ) -> dict[str, str]:
        """Decrypt applicant PII for a separately authorized protected-data reader.

        Must never be used for My Work, list projections, AI context, general
        hiring summaries, audit events, or unauthenticated responses.
        """
        tenant = _scope(tenant_id, "APPLICANT_PROFILE_TENANT_INVALID")
        ref = _reference(profile_reference)
        tx = _transaction(session)
        try:
            row = self._profiles.find_one(
                {"tenant_id": tenant, "profile_reference": ref}, session=tx,
            )
        except PyMongoError as error:
            raise ApplicantProfileError("APPLICANT_PROFILE_READ_UNAVAILABLE") from error
        if row is None:
            raise ApplicantProfileNotFound("APPLICANT_PROFILE_NOT_FOUND")
        if expected_requisition_id is not None:
            expected = _scope(
                expected_requisition_id, "APPLICANT_PROFILE_REQUISITION_INVALID",
            )
            if row.get("requisition_id") != expected:
                # Never return the decrypted name of a profile belonging to a
                # different approved requisition, even within the same tenant.
                raise ApplicantProfileError("APPLICANT_PROFILE_REQUISITION_BINDING_MISMATCH")
        plaintext = self._decrypt(tenant_id=tenant, profile_reference=ref, row=row)
        try:
            decoded = json.loads(plaintext)
        except (ValueError, TypeError, UnicodeDecodeError) as error:
            raise ApplicantProfileError("APPLICANT_PROFILE_PAYLOAD_CORRUPT") from error
        if not isinstance(decoded, dict):
            raise ApplicantProfileError("APPLICANT_PROFILE_PAYLOAD_CORRUPT")
        validated = _profile_bytes(decoded)
        if not hmac.compare_digest(validated, plaintext):
            raise ApplicantProfileError("APPLICANT_PROFILE_PAYLOAD_CORRUPT")
        return decoded


__all__ = [
    "VERSION", "PROFILE_COLLECTION", "PROFILE_EVENT_COLLECTION", "REFERENCE_PREFIX",
    "ApplicantProfileError", "ApplicantProfileConflict", "ApplicantProfileNotFound",
    "ProtectedApplicantProfileRegistry",
]


# ARTIFACT: tools/eos/saas/hr/protected_applicant_profile_registry.py
# VERSION: v1.5.0-RECOVERY-PROFILE-BINDING
# AUTHORITY BOUNDARY: Caller-owned EOS IAM and transaction; registry never grants access.
# TENANT POSTURE: Exact-tenant idempotent writes, reads, KMS context and binding checks.
# FAIL-CLOSED POSTURE: Missing KMS, malformed ciphertext, diverging replays or absent custody reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS only; no financial mutation here.
# END OF WILSY OS SOVEREIGN ARTIFACT
