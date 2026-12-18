"""TITLE: WILSY EOS HR18 Candidate Offer P-256 Signing Credential Authority.
VERSION: v1.2.0-HR18-CANDIDATE-P256-SUBJECT-RESOLUTION
AUTHORITY: Wilsy OS Core Governance and canonical HR18 candidate identity boundary.
EPITOME: Enroll one candidate-owned WebCrypto P-256 public key, independently
          approve it, and maintain an auditable tenant-scoped credential lifecycle.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_offer_signing_authority.py
COLLABORATION / OWNERSHIP: Candidate portal session admission supplies the exact
          candidate/principal; an independent HR authority approves or revokes;
          the HR18 response orchestrator consumes only current approved credentials.
CERTIFICATION / UPDATE DATE: 2026-12-17
CHANGELOG: v1.2.0-HR18-CANDIDATE-P256-SUBJECT-RESOLUTION adds fail-closed current
         credential resolution for an authenticated tenant/candidate/principal subject.
HISTORICAL CHANGELOG: v1.1.0-HR18-CANDIDATE-P256-CREDENTIAL-LIFECYCLE adds a Mongo partial
          uniqueness invariant so concurrent approvals cannot commit multiple
          current credentials for one tenant/candidate/principal scope.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; ECTA.
SECURITY / PRIVACY POSTURE: Public keys and opaque credential identifiers only;
          no private key, bearer token, identity document or biometric is stored.
TENANT BOUNDARY: Every proposal, credential, lifecycle event and current lookup
          is scoped by tenant, candidate and authenticated candidate principal.
AUTHORITY BOUNDARY: This module proves key possession and credential governance;
          it does not authenticate a session, approve an offer, accept a response,
          admit an employee or grant IAM access.
FINANCIAL AUTHORITY BOUNDARY: No finance release, payment or settlement authority.
TRANSACTION BOUNDARY: Registry mutations require a caller-owned Mongo transaction.
FAIL-CLOSED DECLARATION: Canonical P-256 SPKI, raw WebCrypto r||s signature,
          exact scope, maker-checker independence and current status are required.
"""
from __future__ import annotations

import base64
import binascii
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import re
from typing import Any, Final, Mapping
from uuid import uuid4

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature
from pymongo.errors import PyMongoError


VERSION: Final[str] = "v1.2.0-HR18-CANDIDATE-P256-SUBJECT-RESOLUTION"
SCHEMA: Final[str] = "WILSY-HR18-CANDIDATE-OFFER-P256-CREDENTIAL/V1"
ALGORITHM: Final[str] = "ECDSA_P256_SHA256_WEBCRYPTO_P1363"
PROPOSALS: Final[str] = "hr_offer_candidate_signing_key_proposals"
CREDENTIALS: Final[str] = "hr_offer_candidate_signing_credentials"
EVENTS: Final[str] = "hr_offer_candidate_signing_credential_events"
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,191}$")
_B64URL = re.compile(r"^[A-Za-z0-9_-]+$")
_MAX_PROOF_BYTES = 64


class CandidateSigningCredentialError(ValueError):
    """Stable fail-closed HR18 credential error."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _id(label: str, value: object) -> str:
    if not isinstance(value, str) or _ID.fullmatch(value) is None:
        raise CandidateSigningCredentialError(f"HR18_CANDIDATE_SIGNING_{label.upper()}_INVALID")
    return value


def _time(label: str, value: object) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise CandidateSigningCredentialError(f"HR18_CANDIDATE_SIGNING_{label.upper()}_TIME_INVALID")
    return value.astimezone(timezone.utc)


def _b64url(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _decode_b64url(label: str, value: object) -> bytes:
    if not isinstance(value, str) or not value or _B64URL.fullmatch(value) is None:
        raise CandidateSigningCredentialError(f"HR18_CANDIDATE_SIGNING_{label.upper()}_INVALID")
    try:
        return base64.b64decode(value + "=" * (-len(value) % 4), altchars=b"-_", validate=True)
    except (ValueError, TypeError, binascii.Error) as exc:
        raise CandidateSigningCredentialError(f"HR18_CANDIDATE_SIGNING_{label.upper()}_INVALID") from exc


def _p256_key(spki_der: bytes) -> tuple[ec.EllipticCurvePublicKey, bytes]:
    if type(spki_der) is not bytes:
        raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_PUBLIC_KEY_INVALID")
    try:
        key = serialization.load_der_public_key(spki_der)
    except (TypeError, ValueError) as exc:
        raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_PUBLIC_KEY_INVALID") from exc
    if not isinstance(key, ec.EllipticCurvePublicKey) or not isinstance(key.curve, ec.SECP256R1):
        raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_P256_REQUIRED")
    canonical = key.public_bytes(
        serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    if canonical != spki_der:
        raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_PUBLIC_KEY_NOT_CANONICAL")
    return key, canonical


def _proof_signature(value: object) -> bytes:
    signature = _decode_b64url("proof_signature", value)
    if len(signature) != _MAX_PROOF_BYTES:
        raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_PROOF_SIGNATURE_INVALID")
    return signature


def _enrollment_payload(*, tenant_id: str, candidate_id: str, principal_id: str,
                        credential_id: str, public_key_spki: str,
                        public_key_sha3_512: str) -> bytes:
    return json.dumps({
        "schema": SCHEMA, "version": VERSION, "algorithm": ALGORITHM,
        "purpose": "CANDIDATE_OFFER_RESPONSE_SIGNING_ENROLLMENT",
        "tenant_id": tenant_id, "candidate_id": candidate_id,
        "principal_id": principal_id, "credential_id": credential_id,
        "public_key_spki": public_key_spki,
        "public_key_sha3_512": public_key_sha3_512,
    }, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


@dataclass(frozen=True, slots=True)
class CandidateSigningCredentialScope:
    """Exact source scope consumed by challenge issuance and response verification."""

    tenant_id: str
    candidate_id: str
    principal_id: str
    credential_id: str


class CandidateP256SigningCredentialAuthority:
    """Canonical HR18 P-256 credential lifecycle and currentness authority.

    Persistence methods deliberately accept a caller-owned session. The caller
    must independently enforce candidate session admission for proposals and
    IAM maker/checker authority for approval/revocation.
    """

    def __init__(self, *, proposals: Any, credentials: Any, events: Any) -> None:
        if proposals is None or credentials is None or events is None:
            raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_COLLECTIONS_REQUIRED")
        self.proposals, self.credentials, self.events = proposals, credentials, events

    def ensure_indexes(self) -> None:
        """Create deterministic tenant-scoped indexes before lifecycle use."""
        self.proposals.create_index(
            [("tenant_id", 1), ("proposal_id", 1)], unique=True,
            name="hr18_candidate_signing_proposal_unique",
        )
        self.credentials.create_index(
            [("tenant_id", 1), ("credential_id", 1)], unique=True,
            name="hr18_candidate_signing_credential_unique",
        )
        self.events.create_index(
            [("tenant_id", 1), ("event_id", 1)], unique=True,
            name="hr18_candidate_signing_event_unique",
        )
        self.credentials.create_index(
            [("tenant_id", 1), ("candidate_id", 1), ("principal_id", 1), ("status", 1)],
            name="hr18_candidate_signing_current_lookup",
        )
        self.credentials.create_index(
            [("tenant_id", 1), ("candidate_id", 1), ("principal_id", 1)],
            unique=True, partialFilterExpression={"status": "APPROVED"},
            name="hr18_candidate_signing_one_current_approved",
        )

    @staticmethod
    def enrollment_claim(*, scope: CandidateSigningCredentialScope,
                         public_key_spki: str, public_key_sha3_512: str) -> bytes:
        """Return the exact bytes a candidate WebCrypto key must sign."""
        return _enrollment_payload(
            tenant_id=_id("tenant_id", scope.tenant_id),
            candidate_id=_id("candidate_id", scope.candidate_id),
            principal_id=_id("principal_id", scope.principal_id),
            credential_id=_id("credential_id", scope.credential_id),
            public_key_spki=public_key_spki,
            public_key_sha3_512=public_key_sha3_512,
        )

    def propose(self, *, scope: CandidateSigningCredentialScope,
                public_key_spki_base64url: str, proof_signature_base64url: str,
                enrolled_at: datetime, session: Any) -> dict[str, Any]:
        """Persist a candidate proof-of-possession proposal; never approve it."""
        if session is None:
            raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_TRANSACTION_REQUIRED")
        for label, value in (("tenant_id", scope.tenant_id), ("candidate_id", scope.candidate_id),
                             ("principal_id", scope.principal_id), ("credential_id", scope.credential_id)):
            _id(label, value)
        when = _time("enrollment", enrolled_at)
        spki = _decode_b64url("public_key_spki", public_key_spki_base64url)
        key, canonical = _p256_key(spki)
        canonical_b64 = _b64url(canonical)
        fingerprint = hashlib.sha3_512(canonical).hexdigest()
        if canonical_b64 != public_key_spki_base64url:
            raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_PUBLIC_KEY_NOT_CANONICAL")
        signature = _proof_signature(proof_signature_base64url)
        try:
            r, s = int.from_bytes(signature[:32], "big"), int.from_bytes(signature[32:], "big")
            key.verify(encode_dss_signature(r, s), self.enrollment_claim(
                scope=scope, public_key_spki=canonical_b64,
                public_key_sha3_512=fingerprint,
            ), ec.ECDSA(hashes.SHA256()))
        except (InvalidSignature, ValueError) as exc:
            raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_PROOF_INVALID") from exc
        proposal = {
            "tenant_id": scope.tenant_id, "proposal_id": "H18CSP-" + uuid4().hex.upper(),
            "candidate_id": scope.candidate_id, "principal_id": scope.principal_id,
            "credential_id": scope.credential_id, "public_key_spki": canonical_b64,
            "public_key_sha3_512": fingerprint,
            "proof_signature_base64url": proof_signature_base64url,
            "status": "SUBMITTED", "revision": 1, "enrolled_at": when,
            "approved_by_principal_id": None, "revoked_at": None,
        }
        try:
            self.proposals.insert_one(proposal, session=session)
        except PyMongoError as exc:
            raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_PROPOSAL_WRITE_FAILED") from exc
        return dict(proposal)

    def approve(self, *, tenant_id: str, proposal_id: str,
                approver_principal_id: str, expected_revision: int,
                approved_at: datetime, session: Any) -> dict[str, Any]:
        """Approve a submitted key independently and supersede its prior key."""
        _id("tenant_id", tenant_id); _id("proposal_id", proposal_id); _id("approver", approver_principal_id)
        if session is None or type(expected_revision) is not int or expected_revision < 1:
            raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_APPROVAL_INPUT_INVALID")
        when = _time("approval", approved_at)
        row = self.proposals.find_one({"tenant_id": tenant_id, "proposal_id": proposal_id}, session=session)
        if not isinstance(row, Mapping) or row.get("status") != "SUBMITTED" or row.get("revision") != expected_revision:
            raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_PROPOSAL_NOT_CURRENT")
        if approver_principal_id in {row.get("principal_id"), row.get("approved_by_principal_id")}:
            raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_APPROVAL_INDEPENDENCE_REQUIRED")
        credential = {k: row[k] for k in (
            "tenant_id", "candidate_id", "principal_id", "credential_id",
            "public_key_spki", "public_key_sha3_512",
        )}
        credential.update({"status": "APPROVED", "revision": 1, "approved_at": when,
                           "approved_by_principal_id": approver_principal_id,
                           "revoked_at": None, "superseded_by_credential_id": None})
        try:
            self.credentials.update_many(
                {"tenant_id": tenant_id, "candidate_id": row["candidate_id"],
                 "principal_id": row["principal_id"], "status": "APPROVED"},
                {"$set": {"status": "SUPERSEDED", "superseded_by_credential_id": row["credential_id"],
                           "superseded_at": when}}, session=session,
            )
            self.credentials.insert_one(credential, session=session)
            changed = self.proposals.update_one(
                {"tenant_id": tenant_id, "proposal_id": proposal_id, "revision": expected_revision,
                 "status": "SUBMITTED"},
                {"$set": {"status": "APPROVED", "revision": expected_revision + 1,
                           "approved_at": when, "approved_by_principal_id": approver_principal_id}},
                session=session,
            )
            if getattr(changed, "modified_count", 0) != 1:
                raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_PROPOSAL_CONCURRENT_CONFLICT")
            self.events.insert_one({
                "tenant_id": tenant_id, "event_id": "H18CSE-" + uuid4().hex.upper(),
                "event_type": "APPROVED", "credential_id": row["credential_id"],
                "candidate_id": row["candidate_id"], "principal_id": row["principal_id"],
                "actor_principal_id": approver_principal_id, "occurred_at": when,
            }, session=session)
        except CandidateSigningCredentialError:
            raise
        except PyMongoError as exc:
            raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_APPROVAL_WRITE_FAILED") from exc
        return dict(credential)

    def revoke(self, *, scope: CandidateSigningCredentialScope,
               actor_principal_id: str, expected_revision: int,
               revoked_at: datetime, reason: str, session: Any) -> dict[str, Any]:
        """Revoke one approved credential through an independent actor."""
        _id("actor", actor_principal_id)
        if actor_principal_id == scope.principal_id:
            raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_REVOCATION_INDEPENDENCE_REQUIRED")
        if type(expected_revision) is not int or expected_revision < 1 or not isinstance(reason, str) or len(reason.strip()) < 12:
            raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_REVOCATION_INPUT_INVALID")
        when = _time("revocation", revoked_at)
        row = self.credentials.find_one({
            "tenant_id": scope.tenant_id, "candidate_id": scope.candidate_id,
            "principal_id": scope.principal_id, "credential_id": scope.credential_id,
            "status": "APPROVED", "revision": expected_revision,
        }, session=session)
        if not isinstance(row, Mapping):
            raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_CREDENTIAL_NOT_CURRENT")
        try:
            changed = self.credentials.update_one(
                {"tenant_id": scope.tenant_id, "candidate_id": scope.candidate_id,
                 "principal_id": scope.principal_id, "credential_id": scope.credential_id,
                 "status": "APPROVED", "revision": expected_revision},
                {"$set": {"status": "REVOKED", "revision": expected_revision + 1,
                           "revoked_at": when, "revoked_by_principal_id": actor_principal_id,
                           "revocation_reason": reason.strip()}}, session=session,
            )
            if getattr(changed, "modified_count", 0) != 1:
                raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_REVOCATION_CONCURRENT_CONFLICT")
            self.events.insert_one({
                "tenant_id": scope.tenant_id, "event_id": "H18CSE-" + uuid4().hex.upper(),
                "event_type": "REVOKED", "credential_id": scope.credential_id,
                "candidate_id": scope.candidate_id, "principal_id": scope.principal_id,
                "actor_principal_id": actor_principal_id, "reason": reason.strip(),
                "occurred_at": when,
            }, session=session)
        except CandidateSigningCredentialError:
            raise
        except PyMongoError as exc:
            raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_REVOCATION_WRITE_FAILED") from exc
        return {**dict(row), "status": "REVOKED", "revision": expected_revision + 1}

    def current(self, *, scope: CandidateSigningCredentialScope, session: Any) -> Mapping[str, Any]:
        """Return exactly one current approved credential or deny ambiguity."""
        rows = list(self.credentials.find({
            "tenant_id": scope.tenant_id, "candidate_id": scope.candidate_id,
            "principal_id": scope.principal_id, "credential_id": scope.credential_id,
            "status": "APPROVED", "revoked_at": None,
        }, session=session).limit(2))
        if len(rows) != 1:
            raise CandidateSigningCredentialError("HR18_CANDIDATE_SIGNING_CREDENTIAL_NOT_CURRENT")
        return rows[0]

    def current_for_subject(
        self, *, tenant_id: str, candidate_id: str, principal_id: str, session: Any,
    ) -> Mapping[str, Any]:
        """Return the one approved credential for an authenticated candidate subject.

        This read is intentionally narrower than a credential-management query:
        the caller supplies the authenticated tenant, candidate and principal,
        and ambiguity fails closed before a challenge can be issued.
        """
        _id("tenant_id", tenant_id)
        _id("candidate_id", candidate_id)
        _id("principal_id", principal_id)
        if session is None:
            raise CandidateSigningCredentialError(
                "HR18_CANDIDATE_SIGNING_TRANSACTION_REQUIRED"
            )
        rows = list(self.credentials.find({
            "tenant_id": tenant_id, "candidate_id": candidate_id,
            "principal_id": principal_id, "status": "APPROVED", "revoked_at": None,
        }, session=session).limit(2))
        if len(rows) != 1:
            raise CandidateSigningCredentialError(
                "HR18_CANDIDATE_SIGNING_CREDENTIAL_NOT_CURRENT"
            )
        return rows[0]


# ARTIFACT: tools/eos/saas/hr/candidate_offer_signing_authority.py
# VERSION: v1.2.0-HR18-CANDIDATE-P256-SUBJECT-RESOLUTION
# AUTHORITY BOUNDARY: Credential proof and lifecycle only; no offer acceptance or IAM.
# TENANT POSTURE: Exact tenant, candidate, principal and credential scope.
# FAIL-CLOSED POSTURE: Invalid proof, self-approval, stale revision, ambiguity or revocation denies.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
