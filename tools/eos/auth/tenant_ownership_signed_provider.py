"""TITLE: WILSY EOS Independently Signed Founder Ownership Provider
VERSION: v1.0.0
AUTHORITY: Independently enrolled issuer and recovery roots; authenticated source.
EPITOME: Convert two real, independently scoped signatures and exact current
claims into the existing opaque ownership evidence contract. Configuration,
AWS key creation and Founder designation cannot produce a positive result.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/tenant_ownership_signed_provider.py
COLLABORATION / OWNERSHIP: Existing ownership verifier/lifecycle, trust registry,
key-status ports, HTTPS source and solo-Founder mandate. No parallel ledger.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0 adds strict signed-claims parsing, exact mandate/principal
binding, two root/key-purpose checks and a bounded HTTPS source transport.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Opaque references/fingerprints only; bearer source
credentials remain in process secrets; no PII, claims or provider errors logged.
TENANT BOUNDARY: Only the exact historical WILSY tenant and existing principal.
AUTHORITY BOUNDARY: Verifies already independently issued assertions, never
creates adjudication, source facts, trust roots or signatures. One human mandate
is sufficient under existing policy; separate technical roots are not approvers.
TRANSACTION BOUNDARY: All source and cryptographic work precedes caller writes.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from hashlib import sha256, sha3_512
import json
import logging
import os
import re
from typing import Any, Callable, Literal, Mapping, Protocol
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StrictBool, ValidationError

from tools.eos.auth.tenant_ownership_evidence_validation import KeyStatusProvider
from tools.eos.auth.tenant_ownership_trust_root_registry import (
    ROOT_SCOPE, RECOVERY_SCOPE, SOLO_FOUNDER_TENANT,
    SOLO_FOUNDER_RECOVERY_DECISION, SOLO_FOUNDER_MANDATE_SHA256, TrustRootRecord,
)
from tools.eos.auth.tenant_ownership_verifier import (
    TenantOwnershipOperation, TenantOwnershipVerificationError,
    TenantOwnershipVerificationRequest, VerifiedTenantOwnershipEvidence,
)

VERSION = "v1.0.0"
FOUNDER_PRINCIPAL = "695e423c9d355c0675c6835d"
COMPANY_REGISTRATION = "2024/617944/07"
_DOMAIN = b"WILSY:TENANT-OWNERSHIP:SIGNED-CLAIMS:v1\0"
_MAX_BYTES = 65536
logger = logging.getLogger("WilsyOS.Ownership.Provider")


class _Record(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class _Entity(_Record):
    tenant_id: str
    legal_entity_reference: str
    jurisdiction: Literal["ZA"]
    entity_type: str = Field(min_length=1, max_length=128)
    registration_reference: Literal["2024/617944/07"]
    source_record_fingerprint: str = Field(pattern=r"^(?:[0-9a-f]{64}|[0-9a-f]{128})$")
    valid_at: AwareDatetime


class _Control(_Record):
    tenant_id: str
    legal_entity_reference: str
    evidence_reference: str = Field(min_length=1, max_length=256)
    evidence_fingerprint: str = Field(pattern=r"^(?:[0-9a-f]{64}|[0-9a-f]{128})$")
    effective_from: AwareDatetime
    effective_until: AwareDatetime
    current: StrictBool


class _Principal(_Record):
    principal_id: str
    verified_subject_reference: str = Field(min_length=1, max_length=256)
    identity_evidence_reference: str = Field(min_length=1, max_length=256)
    identity_evidence_fingerprint: str = Field(pattern=r"^(?:[0-9a-f]{64}|[0-9a-f]{128})$")
    valid_at: AwareDatetime
    not_revoked: StrictBool


class _Mandate(_Record):
    tenant_id: str
    legal_entity_reference: str
    principal_id: str
    permitted_operation: TenantOwnershipOperation
    mandate_reference: Literal["WILSY-IAM-OWNER-RECOVERY-20261129"]
    mandate_fingerprint: Literal["03fb5bd13f994a660487db07b0b83c0f09b0c941c9405ce624891b90b6e24890"]
    effective_from: AwareDatetime
    effective_until: AwareDatetime
    not_revoked: StrictBool


class _Claims(_Record):
    schema_id: Literal["WILSY-OWNERSHIP-RECOVERY-CLAIMS/V1"]
    tenant_id: str
    legal_entity_reference: str
    principal_id: str
    operation: TenantOwnershipOperation
    issued_at: AwareDatetime
    valid_until: AwareDatetime
    issuer_root_reference: str
    issuer_key_revision: int = Field(ge=1)
    recovery_root_reference: str
    recovery_key_revision: int = Field(ge=1)
    recovery_case_reference: Literal["WILSY-IAM-OWNER-RECOVERY-20261129"]
    recovery_case_fingerprint: Literal["03fb5bd13f994a660487db07b0b83c0f09b0c941c9405ce624891b90b6e24890"]
    recovery_decision_reference: str = Field(min_length=1, max_length=256)
    source_references: tuple[str, ...] = Field(min_length=1, max_length=24)
    nonce: str = Field(pattern=r"^[A-Za-z0-9._:-]{16,128}$")
    legal_entity: _Entity
    ownership_control: _Control
    principal_identity: _Principal
    representation_mandate: _Mandate


class _Envelope(_Record):
    claims: _Claims
    issuer_signature: str = Field(pattern=r"^[0-9a-f]{128}$")
    recovery_signature: str = Field(pattern=r"^[0-9a-f]{128}$")


@dataclass(frozen=True, slots=True)
class _Issuer:
    issuer_identity: str
    authority_scope: str
    trust_root_reference: str
    trust_root_fingerprint: str
    key_id: str
    key_revision: int
    valid_at: datetime
    not_revoked: bool = True


@dataclass(frozen=True, slots=True)
class _Recovery:
    tenant_id: str
    legal_entity_reference: str
    recovery_case_reference: str
    recovery_case_fingerprint: str
    recovery_authority_identity: str
    authority_scope: str
    trust_root_reference: str
    trust_root_fingerprint: str
    decision_reference: str
    decision_fingerprint: str
    authorized_successor_principal_id: str
    valid_at: datetime
    not_revoked: bool = True
    independent_of_current_owner: bool = True


@dataclass(frozen=True, slots=True)
class _Provenance:
    verifier_id: str
    verifier_version: str
    evaluated_at: datetime
    source_references: tuple[str, ...]
    semantic_fingerprint: str


class OwnershipClaimsSource(Protocol):
    """Read an already issued independently signed decision; never issue it.

    Implementations return bounded JSON bytes with two signatures over the same
    canonical claims. References are locators; only enrolled roots grant trust.
    """

    def fetch(self, request: TenantOwnershipVerificationRequest) -> bytes:
        """Read exact-scope source evidence outside all Mongo write transactions."""
        ...


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate property")
        result[key] = value
    return result


def _message(claims: _Claims) -> bytes:
    return _DOMAIN + json.dumps(claims.model_dump(mode="json"), sort_keys=True,
                                separators=(",", ":"), ensure_ascii=True).encode("ascii")


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise TenantOwnershipVerificationError("OWNERSHIP_PROVIDER_REDIRECT_DENIED")


class HTTPSOwnershipClaimsSource:
    """Read signed claims through explicit TLS transport with bounded responses.

    TLS uses system certificate verification; redirects, URI credentials, query
    strings and fragments are forbidden. The token is a provider credential,
    never an EOS principal session. The source must already be appointed and
    enrolled; configuring this transport cannot perform that appointment.
    """

    def __init__(self, *, endpoint: str, token: str) -> None:
        """Bind one exact authenticated endpoint without contacting the provider."""
        parsed = urlsplit(endpoint)
        if not (
            parsed.scheme == "https" and parsed.hostname and parsed.path
            and parsed.username is None and parsed.password is None
            and not parsed.query and not parsed.fragment
            and type(token) is str and 16 <= len(token) <= 4096
            and re.fullmatch(r"[\x21-\x7e]+", token)
        ):
            raise TenantOwnershipVerificationError("OWNERSHIP_PROVIDER_CONFIGURATION_INVALID")
        self._endpoint = endpoint
        self._token = token

    @classmethod
    def from_environment(cls, environment: Mapping[str, str] | None = None):
        """Load the existing deployment secret/config channels; no guessed URL/token."""
        env = os.environ if environment is None else environment
        return cls(endpoint=env.get("WILSY_OWNERSHIP_CLAIMS_ENDPOINT", ""),
                   token=env.get("WILSY_OWNERSHIP_CLAIMS_TOKEN", ""))

    def fetch(self, request: TenantOwnershipVerificationRequest) -> bytes:
        """Read two signed assertions; never transmit documents or EOS credentials."""
        if (type(request) is not TenantOwnershipVerificationRequest
                or request.tenant_id != SOLO_FOUNDER_TENANT
                or request.principal_id != FOUNDER_PRINCIPAL
                or request.legal_entity_reference != COMPANY_REGISTRATION
                or request.operation is not TenantOwnershipOperation.GOVERNED_RECOVERY):
            raise TenantOwnershipVerificationError("OWNERSHIP_PROVIDER_REQUEST_SCOPE_DENIED")
        body = json.dumps({"tenant_id": request.tenant_id,
                           "principal_id": request.principal_id,
                           "legal_entity_reference": request.legal_entity_reference,
                           "governance_reference": SOLO_FOUNDER_RECOVERY_DECISION,
                           "mandate_sha256": SOLO_FOUNDER_MANDATE_SHA256},
                          sort_keys=True, separators=(",", ":")).encode("ascii")
        try:
            req = Request(self._endpoint, data=body, method="POST", headers={
                "Authorization": "Bearer " + self._token,
                "Content-Type": "application/json", "Accept": "application/json",
            })
            with build_opener(_NoRedirect()).open(req, timeout=5) as response:
                if response.status != 200 or response.headers.get_content_type() != "application/json":
                    raise TenantOwnershipVerificationError("OWNERSHIP_PROVIDER_RESPONSE_INVALID")
                result = response.read(_MAX_BYTES + 1)
            if len(result) > _MAX_BYTES:
                raise TenantOwnershipVerificationError("OWNERSHIP_PROVIDER_RESPONSE_TOO_LARGE")
            return result
        except TenantOwnershipVerificationError:
            raise
        except Exception as error:
            logger.error("OWNERSHIP_PROVIDER_SOURCE_UNAVAILABLE")
            raise TenantOwnershipVerificationError("OWNERSHIP_PROVIDER_SOURCE_UNAVAILABLE") from error


class SignedTenantOwnershipEvidenceVerifier:
    """Issue the existing opaque result only after two independently rooted proofs.

    Both signatures cover all source, identity, mandate, case, nonce, scope and
    validity fields. Enrolled roots must identify distinct issuer/recovery
    services and keys. A single human Founder mandate is preserved; this class
    adds no second-human approval requirement or self-enrollment path.
    """

    def __init__(self, *, source: OwnershipClaimsSource,
                 issuer_keys: KeyStatusProvider, recovery_keys: KeyStatusProvider,
                 trust_root_reader: Callable[[str, datetime], TrustRootRecord | None],
                 issuer_root_reference: str, recovery_root_reference: str,
                 clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc)):
        """Bind deployed read-only providers and exact independently enrolled roots."""
        if (source is None or issuer_keys is None or recovery_keys is None
                or not callable(trust_root_reader) or not callable(clock)
                or issuer_root_reference == recovery_root_reference
                or not all(type(ref) is str and ref.startswith(SOLO_FOUNDER_TENANT + ":")
                           for ref in (issuer_root_reference, recovery_root_reference))):
            raise TenantOwnershipVerificationError("OWNERSHIP_PROVIDER_DEPENDENCIES_REQUIRED")
        self._source = source
        self._issuer_keys = issuer_keys
        self._recovery_keys = recovery_keys
        self._roots = trust_root_reader
        self._issuer_ref = issuer_root_reference
        self._recovery_ref = recovery_root_reference
        self._clock = clock

    def verify(self, request: TenantOwnershipVerificationRequest) -> VerifiedTenantOwnershipEvidence:
        """Verify exact claims/current roots/signatures; no writes or self-issued proof.

        Provider and root outages deny with content-free codes. Historical,
        malformed, conflicting, wrong-principal and cross-tenant assertions are
        never normalized into successful evidence. No signature is fabricated.
        """
        if (type(request) is not TenantOwnershipVerificationRequest
                or request.tenant_id != SOLO_FOUNDER_TENANT
                or request.principal_id != FOUNDER_PRINCIPAL
                or request.legal_entity_reference != COMPANY_REGISTRATION
                or request.operation is not TenantOwnershipOperation.GOVERNED_RECOVERY):
            raise TenantOwnershipVerificationError("OWNERSHIP_PROVIDER_REQUEST_SCOPE_DENIED")
        try:
            raw = self._source.fetch(request)
            if type(raw) is not bytes or len(raw) > _MAX_BYTES:
                raise ValueError("response bounds")
            decoded = json.loads(raw, object_pairs_hook=_unique_pairs)
            # JSON mode permits ISO timestamps and arrays; strict schema rejects
            # extra fields, Boolean coercion, unknown operations and omissions.
            envelope = _Envelope.model_validate_json(json.dumps(decoded))
            claims = envelope.claims
            now = self._clock()
            if now.tzinfo is None or now.utcoffset() is None:
                raise ValueError("untrusted clock")
            now = now.astimezone(timezone.utc)
            if not (
                timedelta(0) <= now - request.evaluated_at <= timedelta(minutes=2)
                and claims.issued_at <= request.evaluated_at <= now < claims.valid_until
                and claims.valid_until - claims.issued_at <= timedelta(minutes=5)
                and claims.valid_until >= request.evaluated_at + timedelta(minutes=2)
                and claims.tenant_id == request.tenant_id
                and claims.principal_id == request.principal_id
                and claims.legal_entity_reference == request.legal_entity_reference
                and claims.operation is request.operation
                and claims.issuer_root_reference == self._issuer_ref
                and claims.recovery_root_reference == self._recovery_ref
            ):
                raise ValueError("scope or validity")
            entity, control = claims.legal_entity, claims.ownership_control
            principal, mandate = claims.principal_identity, claims.representation_mandate
            if not (
                all(item.tenant_id == request.tenant_id and
                    item.legal_entity_reference == request.legal_entity_reference
                    for item in (entity, control, mandate))
                and principal.principal_id == mandate.principal_id == request.principal_id
                and control.current is True and principal.not_revoked is True
                and mandate.not_revoked is True
                and mandate.permitted_operation is request.operation
                and claims.issued_at <= entity.valid_at <= request.evaluated_at
                and claims.issued_at <= principal.valid_at <= request.evaluated_at
                and control.effective_from <= request.evaluated_at < control.effective_until
                and mandate.effective_from <= request.evaluated_at < mandate.effective_until
                and now < min(control.effective_until, mandate.effective_until)
                and all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/@+-]{0,255}", ref)
                        for ref in claims.source_references)
            ):
                raise ValueError("claim cross binding")
            issuer = self._roots(self._issuer_ref, now)
            recovery = self._roots(self._recovery_ref, now)
            if not (
                type(issuer) is TrustRootRecord and type(recovery) is TrustRootRecord
                and issuer.authority_scope == ROOT_SCOPE
                and recovery.authority_scope == RECOVERY_SCOPE
                and issuer.trust_root_reference == self._issuer_ref
                and recovery.trust_root_reference == self._recovery_ref
                and issuer.key_revision == claims.issuer_key_revision
                and recovery.key_revision == claims.recovery_key_revision
                and issuer.key_id != recovery.key_id
                and issuer.issuer_identity != recovery.issuer_identity
                and issuer.jurisdiction == recovery.jurisdiction == "ZA"
                and issuer.valid_from <= now < issuer.valid_until
                and recovery.valid_from <= now < recovery.valid_until
                and recovery.governance_decision_reference == SOLO_FOUNDER_RECOVERY_DECISION
                and recovery.governance_decision_fingerprint == SOLO_FOUNDER_MANDATE_SHA256
            ):
                raise TenantOwnershipVerificationError("OWNERSHIP_PROVIDER_ENROLLED_ROOTS_REQUIRED")
            message = _message(claims)
            for root, keys, signature in (
                (issuer, self._issuer_keys, envelope.issuer_signature),
                (recovery, self._recovery_keys, envelope.recovery_signature),
            ):
                if keys.key_status(root.key_id, root.key_revision, now) != "ACTIVE":
                    raise TenantOwnershipVerificationError("OWNERSHIP_PROVIDER_KEY_NOT_CURRENT")
                key = keys.public_key(root.key_id, root.key_revision)
                public_fingerprint = sha256(key.public_bytes(
                    serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo,
                )).hexdigest()
                if public_fingerprint != root.fingerprint:
                    raise TenantOwnershipVerificationError("OWNERSHIP_PROVIDER_ENROLLED_KEY_MISMATCH")
                key.verify(bytes.fromhex(signature), message)
            fingerprint = sha3_512(message).hexdigest()
            # The sole positive construction site is reached only after both
            # independently enrolled signatures and every typed binding pass.
            result = object.__new__(VerifiedTenantOwnershipEvidence)
            values = {
                "request": request, "legal_entity": entity, "ownership_control": control,
                "principal_identity": principal, "representation_mandate": mandate,
                "issuer_authority": _Issuer(issuer.issuer_identity, ROOT_SCOPE,
                    issuer.trust_root_reference, issuer.fingerprint,
                    issuer.key_id, issuer.key_revision, request.evaluated_at),
                "recovery_authorization": _Recovery(request.tenant_id,
                    request.legal_entity_reference, claims.recovery_case_reference,
                    claims.recovery_case_fingerprint, recovery.issuer_identity, RECOVERY_SCOPE,
                    recovery.trust_root_reference, recovery.fingerprint,
                    claims.recovery_decision_reference, fingerprint,
                    request.principal_id, request.evaluated_at),
                "provenance": _Provenance("WILSY-SIGNED-OWNERSHIP-VERIFIER", VERSION,
                    request.evaluated_at, claims.source_references, fingerprint),
                "successor_acceptance": None,
            }
            for name, value in values.items():
                object.__setattr__(result, name, value)
            return result
        except TenantOwnershipVerificationError:
            raise
        except (ValidationError, ValueError, TypeError, KeyError, InvalidSignature) as error:
            raise TenantOwnershipVerificationError("OWNERSHIP_PROVIDER_EVIDENCE_INVALID") from error
        except Exception as error:
            logger.error("OWNERSHIP_PROVIDER_VERIFICATION_UNAVAILABLE")
            raise TenantOwnershipVerificationError("OWNERSHIP_PROVIDER_VERIFICATION_UNAVAILABLE") from error


__all__ = ["VERSION", "FOUNDER_PRINCIPAL", "COMPANY_REGISTRATION",
           "OwnershipClaimsSource", "HTTPSOwnershipClaimsSource", "SignedTenantOwnershipEvidenceVerifier"]

# ARTIFACT: tools/eos/auth/tenant_ownership_signed_provider.py
# VERSION: v1.0.0
# AUTHORITY BOUNDARY: Independently enrolled, distinct issuer/recovery signatures only.
# TENANT POSTURE: Exact canonical WILSY tenant, existing Founder and pinned mandate.
# FAIL-CLOSED POSTURE: No configured source/roots, invalid signatures, stale/mismatched claims deny.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
