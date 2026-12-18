"""TITLE: WILSY EOS HR18 candidate offer P-256 single-use challenge authority.
VERSION: v1.1.0-HR18-CANDIDATE-P256-DECISION-BOUND-CHALLENGE
AUTHORITY: Wilsy OS Core Governance and canonical HR18 candidate signing boundary.
EPITOME: Issue and atomically consume a short-lived, exact-scope candidate offer
         signing challenge without accepting an offer or granting employment access.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_offer_signing_challenge.py
COLLABORATION / OWNERSHIP: Candidate session admission supplies authenticated scope;
         CandidateP256SigningCredentialAuthority supplies current approved keys;
         the HR18 response route consumes the verified result before custody/orchestration.
CERTIFICATION / UPDATE DATE: 2026-12-18
CHANGELOG: v1.1.0-HR18-CANDIDATE-P256-DECISION-BOUND-CHALLENGE binds the signed
         challenge to ACCEPT or DECLINE so proof cannot be redirected between decisions.
HISTORICAL CHANGELOG: v1.0.0-HR18-CANDIDATE-P256-SINGLE-USE-CHALLENGE establishes exact offer
         binding, WebCrypto P-256 verification, atomic Mongo consumption and audit events.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; ECTA.
SECURITY / PRIVACY POSTURE: Nonce material is returned only at issuance; Mongo stores
         its digest and signed-payload digest, never a private key or bearer secret.
TENANT BOUNDARY: Every challenge read, credential resolution, mutation and event is exact-tenant,
         candidate, principal, credential, offer, revision, fingerprint and document scoped.
AUTHORITY BOUNDARY: This module proves possession of an approved candidate key only;
         it does not authenticate sessions, accept offers, admit employees or grant IAM.
FINANCIAL AUTHORITY BOUNDARY: No finance release, payment or settlement authority.
TRANSACTION BOUNDARY: Issue and consume mutations require a caller-owned Mongo transaction.
FAIL-CLOSED DECLARATION: Missing current credential, scope mismatch, expiry, revocation,
         supersession, malformed signature, replay or concurrent consumption denies.
"""
from __future__ import annotations

import base64
import binascii
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import json
import re
import secrets
from typing import Any, Final, Mapping
from uuid import uuid4

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature
from pymongo.errors import PyMongoError

from tools.eos.saas.hr.candidate_offer_signing_authority import (
    CandidateP256SigningCredentialAuthority,
    CandidateSigningCredentialError,
    CandidateSigningCredentialScope,
)


VERSION: Final[str] = "v1.1.0-HR18-CANDIDATE-P256-DECISION-BOUND-CHALLENGE"
SCHEMA: Final[str] = "WILSY-HR18-CANDIDATE-OFFER-P256-CHALLENGE/V1"
ALGORITHM: Final[str] = "ECDSA_P256_SHA256_WEBCRYPTO_P1363"
CHALLENGES: Final[str] = "hr_offer_candidate_signing_challenges"
EVENTS: Final[str] = "hr_offer_candidate_signing_challenge_events"
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,191}$")
_HEX128 = re.compile(r"^[0-9a-f]{128}$")
_B64URL = re.compile(r"^[A-Za-z0-9_-]+$")
_SIGNATURE_BYTES = 64
_MAX_TTL_SECONDS = 300


class CandidateSigningChallengeError(ValueError):
    """Stable fail-closed HR18 challenge error."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _id(label: str, value: object) -> str:
    if not isinstance(value, str) or _ID.fullmatch(value) is None:
        raise CandidateSigningChallengeError(f"HR18_CANDIDATE_CHALLENGE_{label.upper()}_INVALID")
    return value


def _time(label: str, value: object) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise CandidateSigningChallengeError(f"HR18_CANDIDATE_CHALLENGE_{label.upper()}_TIME_INVALID")
    return value.astimezone(timezone.utc)


def _stored_time(label: str, value: object) -> datetime:
    """Normalize PyMongo's default naive UTC readback without accepting local time."""
    if not isinstance(value, datetime):
        raise CandidateSigningChallengeError(f"HR18_CANDIDATE_CHALLENGE_{label.upper()}_TIME_INVALID")
    if value.tzinfo is None or value.utcoffset() is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _digest(label: str, value: object) -> str:
    if not isinstance(value, str) or _HEX128.fullmatch(value) is None:
        raise CandidateSigningChallengeError(f"HR18_CANDIDATE_CHALLENGE_{label.upper()}_DIGEST_INVALID")
    return value


def _b64url(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _decode_b64url(label: str, value: object) -> bytes:
    if not isinstance(value, str) or not value or _B64URL.fullmatch(value) is None:
        raise CandidateSigningChallengeError(f"HR18_CANDIDATE_CHALLENGE_{label.upper()}_INVALID")
    try:
        return base64.b64decode(value + "=" * (-len(value) % 4), altchars=b"-_", validate=True)
    except (ValueError, TypeError, binascii.Error) as exc:
        raise CandidateSigningChallengeError(f"HR18_CANDIDATE_CHALLENGE_{label.upper()}_INVALID") from exc


@dataclass(frozen=True, slots=True)
class CandidateOfferChallengeScope:
    """Exact authenticated candidate and canonical offer source scope."""

    tenant_id: str
    candidate_id: str
    principal_id: str
    credential_id: str
    offer_id: str
    offer_revision: int
    offer_fingerprint: str
    document_sha3_512: str
    decision: str = "ACCEPT"

    def validate(self) -> None:
        for label, value in (
            ("tenant_id", self.tenant_id), ("candidate_id", self.candidate_id),
            ("principal_id", self.principal_id), ("credential_id", self.credential_id),
            ("offer_id", self.offer_id),
        ):
            _id(label, value)
        if type(self.offer_revision) is not int or self.offer_revision < 1:
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_OFFER_REVISION_INVALID")
        _digest("offer_fingerprint", self.offer_fingerprint)
        _digest("document", self.document_sha3_512)
        if self.decision not in ("ACCEPT", "DECLINE"):
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_DECISION_INVALID")


class CandidateOfferSigningChallengeAuthority:
    """Canonical Mongo-backed challenge issue and one-time consumption authority."""

    def __init__(self, *, challenges: Any, events: Any,
                 credential_authority: CandidateP256SigningCredentialAuthority) -> None:
        if challenges is None or events is None or not isinstance(
            credential_authority, CandidateP256SigningCredentialAuthority
        ):
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_DEPENDENCIES_REQUIRED")
        self.challenges, self.events = challenges, events
        self.credentials = credential_authority

    def ensure_indexes(self) -> None:
        """Create deterministic tenant-scoped challenge and event indexes."""
        self.challenges.create_index(
            [("tenant_id", 1), ("challenge_id", 1)], unique=True,
            name="hr18_candidate_challenge_unique",
        )
        self.challenges.create_index(
            [("tenant_id", 1), ("candidate_id", 1), ("offer_id", 1), ("expires_at", 1)],
            name="hr18_candidate_challenge_scope_expiry",
        )
        self.events.create_index(
            [("tenant_id", 1), ("event_id", 1)], unique=True,
            name="hr18_candidate_challenge_event_unique",
        )

    @staticmethod
    def _payload(*, challenge_id: str, nonce: bytes, scope: CandidateOfferChallengeScope,
                 issued_at: datetime, expires_at: datetime) -> bytes:
        return json.dumps({
            "schema": SCHEMA, "version": VERSION, "algorithm": ALGORITHM,
            "purpose": "CANDIDATE_OFFER_RESPONSE_SIGNATURE",
            "challenge_id": challenge_id, "nonce_base64url": _b64url(nonce),
            "tenant_id": scope.tenant_id, "candidate_id": scope.candidate_id,
            "principal_id": scope.principal_id, "credential_id": scope.credential_id,
            "offer_id": scope.offer_id, "offer_revision": scope.offer_revision,
            "offer_fingerprint": scope.offer_fingerprint,
            "document_sha3_512": scope.document_sha3_512,
            "decision": scope.decision,
            "issued_at": issued_at.isoformat(), "expires_at": expires_at.isoformat(),
        }, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

    def issue(self, *, scope: CandidateOfferChallengeScope, issued_at: datetime,
              ttl_seconds: int = 300, session: Any) -> Mapping[str, Any]:
        """Issue a short-lived challenge only after current credential resolution."""
        if session is None:
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_TRANSACTION_REQUIRED")
        scope.validate()
        issued = _time("issued", issued_at)
        if type(ttl_seconds) is not int or ttl_seconds < 1 or ttl_seconds > _MAX_TTL_SECONDS:
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_TTL_INVALID")
        credential_scope = CandidateSigningCredentialScope(
            scope.tenant_id, scope.candidate_id, scope.principal_id, scope.credential_id,
        )
        try:
            current = self.credentials.current(scope=credential_scope, session=session)
        except CandidateSigningCredentialError as exc:
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_CREDENTIAL_NOT_CURRENT") from exc
        if current.get("credential_id") != scope.credential_id:
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_CREDENTIAL_SCOPE_MISMATCH")
        expires = issued + timedelta(seconds=ttl_seconds)
        challenge_id = "H18CH-" + uuid4().hex.upper()
        nonce = secrets.token_bytes(32)
        payload = self._payload(
            challenge_id=challenge_id, nonce=nonce, scope=scope,
            issued_at=issued, expires_at=expires,
        )
        row = {
            "tenant_id": scope.tenant_id, "challenge_id": challenge_id,
            "candidate_id": scope.candidate_id, "principal_id": scope.principal_id,
            "credential_id": scope.credential_id, "offer_id": scope.offer_id,
            "offer_revision": scope.offer_revision, "offer_fingerprint": scope.offer_fingerprint,
            "document_sha3_512": scope.document_sha3_512,
            "decision": scope.decision,
            "algorithm": ALGORITHM, "payload_sha3_512": hashlib.sha3_512(payload).hexdigest(),
            "nonce_sha3_512": hashlib.sha3_512(nonce).hexdigest(),
            "issued_at": issued, "expires_at": expires, "consumed_at": None,
        }
        try:
            self.challenges.insert_one(row, session=session)
        except PyMongoError as exc:
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_WRITE_FAILED") from exc
        return {
            "challenge_id": challenge_id, "algorithm": ALGORITHM,
            "payload_base64url": _b64url(payload), "expires_at": expires,
            "credential_id": scope.credential_id,
        }

    def consume(self, *, scope: CandidateOfferChallengeScope, challenge_id: str,
                payload_base64url: str, signature_base64url: str,
                consumed_at: datetime, session: Any) -> Mapping[str, Any]:
        """Verify P-256 proof and atomically consume exactly one challenge."""
        if session is None:
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_TRANSACTION_REQUIRED")
        scope.validate(); _id("challenge_id", challenge_id)
        now = _time("consumed", consumed_at)
        signature = _decode_b64url("signature", signature_base64url)
        if len(signature) != _SIGNATURE_BYTES:
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_SIGNATURE_INVALID")
        row = self.challenges.find_one({
            "tenant_id": scope.tenant_id, "challenge_id": challenge_id,
            "candidate_id": scope.candidate_id, "principal_id": scope.principal_id,
            "credential_id": scope.credential_id, "offer_id": scope.offer_id,
            "offer_revision": scope.offer_revision, "offer_fingerprint": scope.offer_fingerprint,
            "document_sha3_512": scope.document_sha3_512, "consumed_at": None,
        }, session=session)
        if not isinstance(row, Mapping):
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_NOT_CURRENT")
        try:
            expires_at = _stored_time("expires", row["expires_at"])
        except CandidateSigningChallengeError as exc:
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_EXPIRY_INVALID") from exc
        if now >= expires_at:
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_EXPIRED")
        credential_scope = CandidateSigningCredentialScope(
            scope.tenant_id, scope.candidate_id, scope.principal_id, scope.credential_id,
        )
        try:
            credential = self.credentials.current(scope=credential_scope, session=session)
        except CandidateSigningCredentialError as exc:
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_CREDENTIAL_NOT_CURRENT") from exc
        if credential.get("credential_id") != row.get("credential_id"):
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_CREDENTIAL_SCOPE_MISMATCH")
        payload_digest = row.get("payload_sha3_512")
        if not isinstance(payload_digest, str) or not _HEX128.fullmatch(payload_digest):
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_PAYLOAD_INVALID")
        nonce_digest = row.get("nonce_sha3_512")
        if not isinstance(nonce_digest, str) or not _HEX128.fullmatch(nonce_digest):
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_NONCE_INVALID")
        payload = _decode_b64url("payload", payload_base64url)
        if hashlib.sha3_512(payload).hexdigest() != payload_digest:
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_PAYLOAD_MISMATCH")
        try:
            decoded = json.loads(payload.decode("utf-8"))
            if (decoded.get("schema") != SCHEMA or decoded.get("version") != VERSION
                or decoded.get("algorithm") != ALGORITHM
                or decoded.get("purpose") != "CANDIDATE_OFFER_RESPONSE_SIGNATURE"
                or decoded.get("challenge_id") != challenge_id
                or decoded.get("tenant_id") != scope.tenant_id
                or decoded.get("candidate_id") != scope.candidate_id
                or decoded.get("principal_id") != scope.principal_id
                or decoded.get("credential_id") != scope.credential_id
                or decoded.get("offer_id") != scope.offer_id
                or decoded.get("offer_revision") != scope.offer_revision
                or decoded.get("offer_fingerprint") != scope.offer_fingerprint
                or decoded.get("document_sha3_512") != scope.document_sha3_512
                or decoded.get("decision") != scope.decision):
                raise ValueError("scope")
            nonce = _decode_b64url("nonce", decoded["nonce_base64url"])
            if hashlib.sha3_512(nonce).hexdigest() != nonce_digest:
                raise ValueError("nonce")
        except (UnicodeDecodeError, TypeError, KeyError, ValueError, json.JSONDecodeError) as exc:
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_PAYLOAD_INVALID") from exc
        try:
            public_key = _decode_b64url("public_key", credential["public_key_spki"])
            key = serialization.load_der_public_key(public_key)
            if not isinstance(key, ec.EllipticCurvePublicKey) or not isinstance(key.curve, ec.SECP256R1):
                raise ValueError("p256")
            r, s = int.from_bytes(signature[:32], "big"), int.from_bytes(signature[32:], "big")
            key.verify(encode_dss_signature(r, s), payload, ec.ECDSA(hashes.SHA256()))
        except (KeyError, TypeError, ValueError, InvalidSignature, binascii.Error) as exc:
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_SIGNATURE_INVALID") from exc
        try:
            changed = self.challenges.update_one(
                {"tenant_id": scope.tenant_id, "challenge_id": challenge_id,
                 "consumed_at": None, "expires_at": {"$gt": now}},
                {"$set": {"consumed_at": now}}, session=session,
            )
            if getattr(changed, "modified_count", 0) != 1:
                raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_REPLAY_OR_CONCURRENT_USE")
            self.events.insert_one({
                "tenant_id": scope.tenant_id,
                "event_id": "H18CHE-" + uuid4().hex.upper(),
                "event_type": "CONSUMED", "challenge_id": challenge_id,
                "candidate_id": scope.candidate_id, "principal_id": scope.principal_id,
                "credential_id": scope.credential_id, "offer_id": scope.offer_id,
                "offer_revision": scope.offer_revision, "occurred_at": now,
            }, session=session)
        except CandidateSigningChallengeError:
            raise
        except PyMongoError as exc:
            raise CandidateSigningChallengeError("HR18_CANDIDATE_CHALLENGE_CONSUME_WRITE_FAILED") from exc
        return {"challenge_id": challenge_id, "status": "CONSUMED", "consumed_at": now,
                "tenant_id": scope.tenant_id, "candidate_id": scope.candidate_id,
                "principal_id": scope.principal_id, "credential_id": scope.credential_id,
                "offer_id": scope.offer_id, "offer_revision": scope.offer_revision}


# ARTIFACT: tools/eos/saas/hr/candidate_offer_signing_challenge.py
# VERSION: v1.1.0-HR18-CANDIDATE-P256-DECISION-BOUND-CHALLENGE
# AUTHORITY BOUNDARY: Proof of candidate key possession only; no offer acceptance or IAM.
# TENANT POSTURE: Exact authenticated candidate and offer scope on every operation.
# FAIL-CLOSED POSTURE: Missing, expired, superseded, revoked, mismatched or replayed challenges deny.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
