"""TITLE: WILSY EOS HR18 P-256 candidate response envelope and custody adapter.
VERSION: v1.1.0-HR18-P256-RESPONSE-CUSTODY
AUTHORITY: Wilsy OS Core Governance and canonical HR18 candidate response boundary.
EPITOME: Convert one already-consumed, exact-scope P-256 challenge proof into a
         deterministic signed-response envelope and protect it through the
         existing immutable S3/KMS/Object Lock custody contract.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_offer_response_p256.py
COLLABORATION / OWNERSHIP: CandidateOfferSigningChallengeAuthority supplies
         the consumed proof; CandidateP256SigningCredentialAuthority supplies
         the approved public key; VersionedKmsCandidateResponseCustody supplies
         protected storage; the canonical HR18 lifecycle consumes only verified
         custody readback.
CERTIFICATION / UPDATE DATE: 2026-12-18
CHANGELOG: v1.1.0-HR18-P256-RESPONSE-CUSTODY adds exact-key response reconciliation after ambiguous custody acknowledgement.\nHISTORICAL CHANGELOG: v1.0.0-HR18-P256-RESPONSE-CUSTODY establishes deterministic
         P-256 response envelopes, exact challenge-scope verification and an
         immutable protected-custody adapter without modifying Ed25519 custody.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; ECTA.
SECURITY / PRIVACY POSTURE: Browser bytes are accepted only as challenge proof,
         verified against the current approved P-256 public key, then persisted
         as a deterministic envelope and independently read back from custody.
TENANT BOUNDARY: Tenant, candidate, principal, credential, offer, revision,
         fingerprint, document digest, challenge and decision are exact-bound.
AUTHORITY BOUNDARY: Proof and custody only; this module cannot authenticate a
         session, accept an offer, admit an employee or grant IAM access.
FINANCIAL AUTHORITY BOUNDARY: No finance release, payment or settlement authority.
FAIL-CLOSED DECLARATION: Invalid payload, signature, scope, credential,
         timestamp, custody reference or readback rejects without lifecycle mutation.
"""

from __future__ import annotations

import base64
import binascii
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
from typing import Any, Literal, Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature

from tools.eos.saas.hr.candidate_offer_signing_challenge import (
    ALGORITHM as CHALLENGE_ALGORITHM,
    SCHEMA as CHALLENGE_SCHEMA,
    CandidateOfferChallengeScope,
)
from tools.eos.saas.hr.offer_candidate_response_s3_custody import (
    OfferCandidateResponseCustody,
    OfferCandidateResponseCustodyScope,
    VersionedKmsCandidateResponseCustody,
)


VERSION = "v1.1.0-HR18-P256-RESPONSE-CUSTODY"
ENVELOPE_SCHEMA = "WILSY-HR18-CANDIDATE-OFFER-P256-RESPONSE/V1"
Decision = Literal["ACCEPT", "DECLINE"]


class CandidateP256ResponseError(ValueError):
    """Stable fail-closed P-256 envelope and custody error."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _b64url(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _decode_b64url(label: str, value: object) -> bytes:
    if not isinstance(value, str) or not value:
        raise CandidateP256ResponseError(f"HR18_P256_RESPONSE_{label.upper()}_INVALID")
    try:
        return base64.b64decode(value + "=" * (-len(value) % 4), altchars=b"-_", validate=True)
    except (ValueError, TypeError, binascii.Error) as exc:
        raise CandidateP256ResponseError(f"HR18_P256_RESPONSE_{label.upper()}_INVALID") from exc


def _utc(label: str, value: object) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise CandidateP256ResponseError(f"HR18_P256_RESPONSE_{label.upper()}_TIME_INVALID")
    return value.astimezone(timezone.utc)


@dataclass(frozen=True, slots=True)
class CandidateP256ResponseEnvelope:
    """Deterministic, verified candidate response statement."""

    tenant_id: str
    candidate_id: str
    principal_id: str
    credential_id: str
    algorithm: str
    offer_id: str
    offer_revision: int
    offer_fingerprint: str
    document_sha3_512: str
    decision: Decision
    challenge_id: str
    nonce_base64url: str
    challenge_payload_sha3_512: str
    signature_base64url: str
    signed_at: datetime
    verified_at: datetime

    def signed_payload(self) -> bytes:
        """Return the exact challenge payload digest-bound by this envelope."""
        return self._canonical(include_signature=False)

    def to_bytes(self) -> bytes:
        """Return deterministic protected bytes for S3/KMS custody."""
        return self._canonical(include_signature=True)

    def response_sha3_512(self) -> str:
        """Return the digest of the exact protected envelope bytes."""
        return hashlib.sha3_512(self.to_bytes()).hexdigest()

    def _canonical(self, *, include_signature: bool) -> bytes:
        body: dict[str, Any] = {
            "schema": ENVELOPE_SCHEMA, "version": VERSION,
            "tenant_id": self.tenant_id, "candidate_id": self.candidate_id,
            "principal_id": self.principal_id, "credential_id": self.credential_id,
            "algorithm": self.algorithm, "offer_id": self.offer_id,
            "offer_revision": self.offer_revision,
            "offer_fingerprint": self.offer_fingerprint,
            "document_sha3_512": self.document_sha3_512,
            "decision": self.decision, "challenge_id": self.challenge_id,
            "nonce_base64url": self.nonce_base64url,
            "challenge_payload_sha3_512": self.challenge_payload_sha3_512,
            "signed_at": _utc("signed", self.signed_at).isoformat(),
            "verified_at": _utc("verified", self.verified_at).isoformat(),
        }
        if include_signature:
            body["signature_base64url"] = self.signature_base64url
        return json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

    @classmethod
    def verify_challenge(
        cls, *, scope: CandidateOfferChallengeScope, credential: Mapping[str, Any],
        challenge_id: str, payload_base64url: str, signature_base64url: str,
        signed_at: datetime, verified_at: datetime,
    ) -> "CandidateP256ResponseEnvelope":
        """Verify exact challenge scope and P-256 proof before envelope creation."""
        try:
            scope.validate()
            payload = _decode_b64url("payload", payload_base64url)
            signature = _decode_b64url("signature", signature_base64url)
            spki = _decode_b64url("public_key_spki", credential["public_key_spki"])
            key = serialization.load_der_public_key(spki)
            decoded = json.loads(payload.decode("utf-8"))
            if (
                not isinstance(key, ec.EllipticCurvePublicKey)
                or not isinstance(key.curve, ec.SECP256R1)
                or len(signature) != 64
                or credential.get("credential_id") != scope.credential_id
                or credential.get("status") != "APPROVED"
                or credential.get("revoked_at") is not None
                or credential.get("public_key_sha3_512") != hashlib.sha3_512(spki).hexdigest()
                or decoded.get("schema") != CHALLENGE_SCHEMA
                or decoded.get("algorithm") != CHALLENGE_ALGORITHM
                or decoded.get("challenge_id") != challenge_id
                or decoded.get("tenant_id") != scope.tenant_id
                or decoded.get("candidate_id") != scope.candidate_id
                or decoded.get("principal_id") != scope.principal_id
                or decoded.get("credential_id") != scope.credential_id
                or decoded.get("offer_id") != scope.offer_id
                or decoded.get("offer_revision") != scope.offer_revision
                or decoded.get("offer_fingerprint") != scope.offer_fingerprint
                or decoded.get("document_sha3_512") != scope.document_sha3_512
                or decoded.get("decision") != scope.decision
            ):
                raise ValueError("scope")
            nonce = decoded.get("nonce_base64url")
            if not isinstance(nonce, str) or not nonce:
                raise ValueError("nonce")
            r, s = int.from_bytes(signature[:32], "big"), int.from_bytes(signature[32:], "big")
            key.verify(encode_dss_signature(r, s), payload, ec.ECDSA(hashes.SHA256()))
            signed = _utc("signed", signed_at)
            verified = _utc("verified", verified_at)
            if signed > verified:
                raise ValueError("time")
            return cls(
                tenant_id=scope.tenant_id, candidate_id=scope.candidate_id,
                principal_id=scope.principal_id, credential_id=scope.credential_id,
                algorithm=CHALLENGE_ALGORITHM, offer_id=scope.offer_id,
                offer_revision=scope.offer_revision, offer_fingerprint=scope.offer_fingerprint,
                document_sha3_512=scope.document_sha3_512, decision=scope.decision,
                challenge_id=challenge_id, nonce_base64url=nonce,
                challenge_payload_sha3_512=hashlib.sha3_512(payload).hexdigest(),
                signature_base64url=signature_base64url, signed_at=signed, verified_at=verified,
            )
        except CandidateP256ResponseError:
            raise
        except (KeyError, TypeError, ValueError, UnicodeDecodeError, json.JSONDecodeError,
                binascii.Error, InvalidSignature) as exc:
            raise CandidateP256ResponseError("HR18_P256_RESPONSE_PROOF_INVALID") from exc


class CandidateP256ResponseCustodyAdapter:
    """Store and read back one verified P-256 response envelope."""

    def __init__(self, provider: VersionedKmsCandidateResponseCustody) -> None:
        if not isinstance(provider, VersionedKmsCandidateResponseCustody):
            raise CandidateP256ResponseError("HR18_P256_RESPONSE_PROVIDER_REQUIRED")
        self.provider = provider

    @staticmethod
    def scope_for(envelope: CandidateP256ResponseEnvelope) -> OfferCandidateResponseCustodyScope:
        """Derive the immutable custody scope from server-verified envelope data."""
        return OfferCandidateResponseCustodyScope(
            tenant_id=envelope.tenant_id, offer_id=envelope.offer_id,
            candidate_id=envelope.candidate_id, offer_revision=envelope.offer_revision,
            offer_fingerprint=envelope.offer_fingerprint,
            document_sha3_512=envelope.document_sha3_512,
            evidence_reference=f"H18P256-{envelope.challenge_id}",
        )

    def store_and_verify(self, envelope: CandidateP256ResponseEnvelope) -> OfferCandidateResponseCustody:
        """Conditionally create custody, then verify exact version and envelope bytes."""
        scope = self.scope_for(envelope)
        blob = envelope.to_bytes()
        custody = self.provider.store_protected_response(
            scope=scope, response_bytes=blob,
            response_sha3_512=hashlib.sha3_512(blob).hexdigest(),
        )
        self.verify_readback(envelope, custody)
        return custody

    def verify_readback(
        self, envelope: CandidateP256ResponseEnvelope,
        custody: OfferCandidateResponseCustody,
    ) -> None:
        """Reject altered, cross-scope or non-identical protected object bytes."""
        scope = self.scope_for(envelope)
        if custody.evidence_reference != scope.evidence_reference:
            raise CandidateP256ResponseError("HR18_P256_RESPONSE_CUSTODY_SCOPE_MISMATCH")
        blob = self.provider.read_protected_bytes_for_scope(scope, custody.storage_reference)
        if blob != envelope.to_bytes():
            raise CandidateP256ResponseError("HR18_P256_RESPONSE_CUSTODY_READBACK_MISMATCH")

    def reconcile_and_verify(
        self, envelope: CandidateP256ResponseEnvelope,
    ) -> OfferCandidateResponseCustody:
        """Recover exact custody after an ambiguous write without rewriting."""
        scope = self.scope_for(envelope)
        try:
            custody = self.provider.reconcile_protected_response(
                scope=scope, response_bytes=envelope.to_bytes(),
                response_sha3_512=envelope.response_sha3_512(),
            )
        except AttributeError as exc:
            raise CandidateP256ResponseError(
                "HR18_P256_RESPONSE_RECONCILIATION_UNSUPPORTED"
            ) from exc
        self.verify_readback(envelope, custody)
        return custody


# ARTIFACT: tools/eos/saas/hr/candidate_offer_response_p256.py
# VERSION: v1.1.0-HR18-P256-RESPONSE-CUSTODY
# AUTHORITY BOUNDARY: P-256 proof and protected custody only; no lifecycle transition or IAM.
# TENANT POSTURE: Exact tenant, candidate, principal, credential, offer and document scope.
# FAIL-CLOSED POSTURE: Invalid proof, altered bytes, cross-scope custody or readback mismatch rejects.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
