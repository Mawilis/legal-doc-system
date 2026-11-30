"""Governed issuer trust-root enrollment registry for tenant ownership.

The registry persists governance-verified trust-root metadata only. A tightly
scoped canonical WILSY solo-Founder recovery decision admits one human approver,
only with independent governance verification and a separately identified issuer.
It stores no
private keys and grants no authority by itself. Enrollment verification is an
injected independent governance adapter; deployments without one remain closed.
All writes require the caller's active Mongo transaction.
"""
# TITLE: WILSY EOS Governed Tenant Ownership Trust Root Registry
# VERSION: v1.3.1-READ-ONLY-RUNTIME-CURRENTNESS
# AUTHORITY: Independent governance verifier and audited trust-root lifecycle
# EPITOME: Enroll/rotate/revoke issuer and recovery roots; bounded one-human
# canonical WILSY Founder recovery with mandatory external verification.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/tenant_ownership_trust_root_registry.py
# COLLABORATION / OWNERSHIP: WILSY Core Engineering
# CERTIFICATION / UPDATE DATE: 2026-11-30
# CHANGELOG: v1.3.1-READ-ONLY-RUNTIME-CURRENTNESS permits explicitly read-only
# runtime composition without an enrollment verifier; every write remains denied.
# HISTORICAL CHANGELOG: v1.3.0-WILSY-SOLO-FOUNDER-RECOVERY-ENROLLMENT narrows exceptional recovery quorum to the
# exact uploaded Founder mandate fingerprint and separate issuer only; external
# independent verifier, transaction and replay denial remain mandatory.
# COMPLIANCE: POPIA section 19, GDPR article 32, ISO 27001.
# SECURITY / PRIVACY POSTURE: No secret keys or raw identity documents persisted.
# TENANT BOUNDARY: Singular canonical WILSY decision exception, no general tenant bypass.
# AUTHORITY BOUNDARY: Mandate fingerprint is not independent signature; verifier must
# validate subject identity/MFA and true governance issuance, without self-trust.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS exclusively.
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Final, Protocol

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

VERSION: Final[str] = "v1.3.1-READ-ONLY-RUNTIME-CURRENTNESS"
COLLECTION: Final[str] = "tenant_ownership_governed_trust_roots"
EVENTS: Final[str] = "tenant_ownership_trust_root_events"
ROOT_SCOPE: Final[str] = "TENANT_OWNERSHIP_ISSUER"
RECOVERY_SCOPE: Final[str] = "TENANT_OWNERSHIP_GOVERNED_RECOVERY"
MAX_GOVERNANCE_VERIFICATION_AGE: Final[timedelta] = timedelta(minutes=5)
SOLO_FOUNDER_TENANT: Final[str] = "WILSYTENANT-4CD2FZ4O"
SOLO_FOUNDER_RECOVERY_DECISION: Final[str] = "WILSY-IAM-OWNER-RECOVERY-20261129"
SOLO_FOUNDER_MANDATE_SHA256: Final[str] = "03fb5bd13f994a660487db07b0b83c0f09b0c941c9405ce624891b90b6e24890"


class TrustRootError(RuntimeError):
    """Bounded trust-root enrollment or persistence denial."""


class TrustRootTransactionRequired(TrustRootError):
    """An active caller-owned transaction is required."""


@dataclass(frozen=True, slots=True)
class TrustRootEnrollmentRequest:
    """Exact enrollment coordinates; unverified input, never key custody or governance proof."""
    trust_root_reference: str
    fingerprint: str
    jurisdiction: str
    authority_scope: str
    issuer_identity: str
    key_id: str
    key_revision: int
    valid_from: datetime
    valid_until: datetime
    governance_decision_reference: str
    governance_decision_fingerprint: str
    approver_subjects: tuple[str, ...]
    required_approvals: int


@dataclass(frozen=True, slots=True)
class VerifiedTrustRootEnrollment:
    """Output of an independently governed enrollment verifier."""

    request: TrustRootEnrollmentRequest
    verified_at: datetime
    governance_verifier_id: str
    governance_verifier_version: str
    governance_proof_fingerprint: str


class TrustRootEnrollmentVerifier(Protocol):
    """Independent governance verification only; caller owns enrollment and transaction."""
    def verify(self, request: TrustRootEnrollmentRequest) -> VerifiedTrustRootEnrollment:
        """Validate authority, independent approvers, signatures and currentness."""
        ...

@dataclass(frozen=True, slots=True)
class TrustRootRevocationRequest:
    """Exact immutable revocation proposal; no revocation truth until independently verified and committed."""
    trust_root_reference: str
    fingerprint: str
    key_id: str
    key_revision: int
    authority_scope: str
    effective_at: datetime
    governance_decision_reference: str
    governance_decision_fingerprint: str
    approver_subjects: tuple[str, ...]
    required_approvals: int


@dataclass(frozen=True, slots=True)
class TrustRootRevocationProof:
    """Independent revocation provenance bound to one exact request; no transaction ownership."""
    request: TrustRootRevocationRequest
    verified_at: datetime
    governance_verifier_id: str
    governance_verifier_version: str
    governance_proof_fingerprint: str


class TrustRootRevocationVerifier(Protocol):
    """Independent revocation verification only; caller owns mutation and transaction."""
    def verify(self, request: TrustRootRevocationRequest) -> TrustRootRevocationProof:
        """Verify independently authorized revocation outside the Mongo transaction."""
        ...


@dataclass(frozen=True, slots=True, init=False)
class PreparedTrustRootRevocation:
    """Opaque result of the external governance verification preflight."""

    request: TrustRootRevocationRequest
    verified_at: datetime
    governance_verifier_id: str
    governance_verifier_version: str
    governance_proof_fingerprint: str


@dataclass(frozen=True, slots=True)
class TrustRootRecord:
    """Persisted purpose-scoped public authority metadata; contains no private keys or financial authority."""
    trust_root_reference: str
    fingerprint: str
    jurisdiction: str
    authority_scope: str
    issuer_identity: str
    key_id: str
    key_revision: int
    valid_from: datetime
    valid_until: datetime
    governance_decision_reference: str
    governance_decision_fingerprint: str
    approver_subjects: tuple[str, ...]
    required_approvals: int
    governance_verifier_id: str
    governance_verifier_version: str
    governance_proof_fingerprint: str
    enrolled_at: datetime
    revision: int


def _active(session: Any) -> None:
    marker = getattr(session, "in_transaction", None) if session is not None else None
    try:
        active = marker() if callable(marker) else marker
    except (AttributeError, TypeError) as error:
        raise TrustRootTransactionRequired("ACTIVE_TRANSACTION_REQUIRED") from error
    if active is not True:
        raise TrustRootTransactionRequired("ACTIVE_TRANSACTION_REQUIRED")


def _instant(name: str, value: object) -> datetime:
    if type(value) is not datetime or value.tzinfo is None or value.utcoffset() is None:
        raise TrustRootError(f"{name.upper()}_INVALID")
    normalized = value.astimezone(timezone.utc)
    return normalized.replace(microsecond=(normalized.microsecond // 1000) * 1000)


def _token(name: str, value: object) -> str:
    if type(value) is not str or not value or value != value.strip() or len(value) > 256:
        raise TrustRootError(f"{name.upper()}_INVALID")
    return value


class GovernedTrustRootRegistry:
    """Append-only trust-root enrollment with revision and replay protection."""

    def __init__(
        self,
        database: Any,
        verifier: TrustRootEnrollmentVerifier | None,
        *,
        read_only: bool = False,
        revocation_verifier: TrustRootRevocationVerifier | None = None,
    ) -> None:
        if database is None or (verifier is None and read_only is not True):
            raise TrustRootError("TRUST_ROOT_DEPENDENCIES_REQUIRED")
        self._roots = database[COLLECTION]
        self._events = database[EVENTS]
        self._verifier = verifier
        self._read_only = read_only
        self._revocation_verifier = revocation_verifier

    def ensure_indexes(self) -> None:
        """Provision unique indexes only from a write-capable deployment command."""
        if self._read_only:
            raise TrustRootError("TRUST_ROOT_READ_ONLY_RUNTIME")
        self._roots.create_index(
            [("trust_root_reference", ASCENDING), ("revision", ASCENDING)],
            unique=True, name="tenant_ownership_trust_root_revision_unique",
        )
        self._events.create_index(
            [("governance_decision_reference", ASCENDING)],
            unique=True, name="tenant_ownership_trust_root_decision_unique",
        )
        self._events.create_index(
            [("trust_root_reference", ASCENDING), ("key_revision", ASCENDING)],
            unique=True,
            partialFilterExpression={"event": "REVOKED"},
            name="tenant_ownership_trust_root_revocation_revision_unique",
        )

    def enroll(self, request: TrustRootEnrollmentRequest, *, session: Any) -> TrustRootRecord:
        """Enroll independently verified roots in the caller transaction; never from read-only runtime."""
        if self._read_only or self._verifier is None:
            raise TrustRootError("TRUST_ROOT_ENROLLMENT_VERIFIER_UNAVAILABLE")
        _active(session)
        if type(request) is not TrustRootEnrollmentRequest:
            raise TrustRootError("TRUST_ROOT_ENROLLMENT_REQUEST_REQUIRED")
        ref = _token("trust_root_reference", request.trust_root_reference)
        fingerprint = _token("fingerprint", request.fingerprint)
        issuer = _token("issuer_identity", request.issuer_identity)
        _token("key_id", request.key_id)
        _token("jurisdiction", request.jurisdiction)
        decision = _token("governance_decision_reference", request.governance_decision_reference)
        decision_fp = _token("governance_decision_fingerprint", request.governance_decision_fingerprint)
        scope = _token("authority_scope", request.authority_scope)
        if scope not in {ROOT_SCOPE, RECOVERY_SCOPE}:
            raise TrustRootError("TRUST_ROOT_SCOPE_INVALID")
        if type(request.key_revision) is not int or request.key_revision < 1:
            raise TrustRootError("TRUST_ROOT_KEY_REVISION_INVALID")
        # The canonical WILSY solo-Founder recovery is a single-human decision,
        # not a self-issued root. The governance adapter must STILL independently
        # validate the actual Founder mandate, identity, MFA and issuer/key
        # custody. The source-file digest is an evidence pin, NOT a signature.
        # Tenant genesis, transfers, other tenants and all other root enrollment
        # continue to require the original two-person governance quorum.
        solo_founder_recovery = (
            scope == RECOVERY_SCOPE
            and decision == SOLO_FOUNDER_RECOVERY_DECISION
            and decision_fp == SOLO_FOUNDER_MANDATE_SHA256
        )
        if solo_founder_recovery and not ref.startswith(SOLO_FOUNDER_TENANT + ":"):
            raise TrustRootError("SOLO_FOUNDER_TENANT_BOUND_ROOT_REQUIRED")
        minimum_approvals = 1 if solo_founder_recovery else 2
        if type(request.required_approvals) is not int or request.required_approvals < minimum_approvals:
            raise TrustRootError("INDEPENDENT_GOVERNANCE_QUORUM_REQUIRED")
        if solo_founder_recovery and request.required_approvals != 1:
            raise TrustRootError("SOLO_FOUNDER_APPROVAL_COUNT_INVALID")
        approvers = tuple(_token("approver_subject", item) for item in request.approver_subjects)
        if len(set(approvers)) != len(approvers) or len(approvers) < request.required_approvals:
            raise TrustRootError("INDEPENDENT_GOVERNANCE_APPROVALS_INSUFFICIENT")
        if solo_founder_recovery and len(approvers) != 1:
            raise TrustRootError("SOLO_FOUNDER_APPROVER_COUNT_INVALID")
        start = _instant("valid_from", request.valid_from)
        end = _instant("valid_until", request.valid_until)
        if end <= start:
            raise TrustRootError("TRUST_ROOT_VALIDITY_WINDOW_INVALID")
        # A trust-root is never self-approved by its issuer.
        if issuer in approvers:
            raise TrustRootError("ISSUER_CANNOT_APPROVE_OWN_TRUST_ROOT")
        try:
            prior = self._roots.find_one(
                {"trust_root_reference": ref}, sort=[("revision", -1)], session=session
            )
            if prior is not None and (
                prior.get("issuer_identity") != issuer
                or prior.get("authority_scope") != scope
                or request.key_revision <= prior.get("key_revision", 0)
            ):
                raise TrustRootError("TRUST_ROOT_REVISION_CONFLICT")
            verified = self._verifier.verify(request)
            if type(verified) is not VerifiedTrustRootEnrollment or verified.request != request:
                raise TrustRootError("GOVERNANCE_VERIFICATION_RESULT_INVALID")
            verified_at = _instant("verified_at", verified.verified_at)
            verified_now = datetime.now(timezone.utc)
            if (
                verified_at > verified_now
                or verified_at < verified_now - MAX_GOVERNANCE_VERIFICATION_AGE
                or verified_at >= end
            ):
                raise TrustRootError("TRUST_ROOT_NOT_CURRENT_AT_ENROLLMENT")
            record = TrustRootRecord(
                trust_root_reference=ref, fingerprint=fingerprint,
                jurisdiction=_token("jurisdiction", request.jurisdiction),
                authority_scope=scope, issuer_identity=issuer,
                key_id=_token("key_id", request.key_id), key_revision=request.key_revision,
                valid_from=start, valid_until=end,
                governance_decision_reference=decision,
                governance_decision_fingerprint=decision_fp,
                approver_subjects=approvers, required_approvals=request.required_approvals,
                governance_verifier_id=_token("governance_verifier_id", verified.governance_verifier_id),
                governance_verifier_version=_token("governance_verifier_version", verified.governance_verifier_version),
                governance_proof_fingerprint=_token("governance_proof_fingerprint", verified.governance_proof_fingerprint),
                enrolled_at=verified_at, revision=1 if prior is None else prior["revision"] + 1,
            )
            doc = {**record.__dict__} if hasattr(record, "__dict__") else {
                field: getattr(record, field) for field in record.__dataclass_fields__
            }
            self._roots.insert_one(doc, session=session)
            self._events.insert_one({
                "trust_root_reference": ref, "revision": record.revision,
                "key_revision": record.key_revision,
                "governance_decision_reference": decision,
                "governance_decision_fingerprint": decision_fp,
                "event": "ENROLLED", "enrolled_at": verified_at,
            }, session=session)
            return record
        except TrustRootError:
            raise
        except DuplicateKeyError as error:
            raise TrustRootError("TRUST_ROOT_REPLAY_OR_CONCURRENT_ENROLLMENT") from error
        except PyMongoError as error:
            raise TrustRootError("TRUST_ROOT_PERSISTENCE_FAILED") from error

    def current(self, trust_root_reference: str, *, at: datetime, session: Any) -> TrustRootRecord | None:
        """Read exact enrolled validity/revocation in the caller transaction; grants no authority."""
        _active(session)
        ref = _token("trust_root_reference", trust_root_reference)
        instant = _instant("evaluation_instant", at)
        row = self._roots.find_one(
            {"trust_root_reference": ref, "valid_from": {"$lte": instant}, "valid_until": {"$gt": instant}},
            sort=[("revision", -1)], session=session,
        )
        if row is None:
            return None
        # Revocation is append-only and revision-specific. A future-effective
        # revocation does not invalidate historical verification before its time.
        revoked = self._events.find_one(
            {
                "trust_root_reference": ref,
                "key_revision": row.get("key_revision"),
                "event": "REVOKED",
            },
            session=session,
        )
        if revoked is not None:
            try:
                stored_revocation_effective_at = revoked.get("effective_at")
                if type(stored_revocation_effective_at) is not datetime:
                    raise TrustRootError("REVOCATION_EFFECTIVE_AT_INVALID")
                if (
                    stored_revocation_effective_at.tzinfo is None
                    or stored_revocation_effective_at.utcoffset() is None
                ):
                    # PyMongo decodes BSON UTC datetimes as naive values by default.
                    stored_revocation_effective_at = stored_revocation_effective_at.replace(
                        tzinfo=timezone.utc
                    )
                revocation_effective_at = _instant(
                    "revocation_effective_at", stored_revocation_effective_at
                )
            except TrustRootError as error:
                raise TrustRootError("TRUST_ROOT_REVOCATION_RECORD_INVALID") from error
            if revocation_effective_at <= instant:
                return None
        try:
            values = {name: row[name] for name in TrustRootRecord.__dataclass_fields__}
            for field in ("valid_from", "valid_until", "enrolled_at"):
                stored = values[field]
                if type(stored) is not datetime:
                    raise TypeError("persisted timestamp is not datetime")
                if stored.tzinfo is None or stored.utcoffset() is None:
                    stored = stored.replace(tzinfo=timezone.utc)
                values[field] = _instant(field, stored)
            values["approver_subjects"] = tuple(values["approver_subjects"])
            return TrustRootRecord(**values)
        except (KeyError, TypeError, ValueError) as error:
            raise TrustRootError("TRUST_ROOT_PERSISTED_RECORD_INVALID") from error

    def prepare_revocation(self, request: TrustRootRevocationRequest) -> PreparedTrustRootRevocation:
        """Verify independent revocation before the caller transaction; read-only runtime denies."""
        if self._read_only:
            raise TrustRootError("TRUST_ROOT_READ_ONLY_RUNTIME")
        """Verify institutional revocation before opening the persistence transaction."""
        if self._revocation_verifier is None:
            raise TrustRootError("TRUST_ROOT_REVOCATION_AUTHORITY_UNAVAILABLE")
        if type(request) is not TrustRootRevocationRequest:
            raise TrustRootError("TRUST_ROOT_REVOCATION_REQUEST_REQUIRED")
        ref = _token("trust_root_reference", request.trust_root_reference)
        fingerprint = _token("fingerprint", request.fingerprint)
        key_id = _token("key_id", request.key_id)
        decision = _token("governance_decision_reference", request.governance_decision_reference)
        decision_fp = _token("governance_decision_fingerprint", request.governance_decision_fingerprint)
        scope = _token("authority_scope", request.authority_scope)
        if scope not in {ROOT_SCOPE, RECOVERY_SCOPE}:
            raise TrustRootError("TRUST_ROOT_SCOPE_INVALID")
        if type(request.key_revision) is not int or request.key_revision < 1:
            raise TrustRootError("TRUST_ROOT_KEY_REVISION_INVALID")
        if type(request.required_approvals) is not int or request.required_approvals < 2:
            raise TrustRootError("INDEPENDENT_GOVERNANCE_QUORUM_REQUIRED")
        approvers = tuple(_token("approver_subject", item) for item in request.approver_subjects)
        if len(set(approvers)) != len(approvers) or len(approvers) < request.required_approvals:
            raise TrustRootError("INDEPENDENT_GOVERNANCE_APPROVALS_INSUFFICIENT")
        effective_at = _instant("effective_at", request.effective_at)
        if not all((ref, fingerprint, key_id, decision, decision_fp, scope)):
            raise TrustRootError("TRUST_ROOT_REVOCATION_REQUEST_INVALID")
        try:
            proof = self._revocation_verifier.verify(request)
        except Exception as error:
            raise TrustRootError("TRUST_ROOT_REVOCATION_VERIFICATION_UNAVAILABLE") from error
        if type(proof) is not TrustRootRevocationProof or proof.request != request:
            raise TrustRootError("TRUST_ROOT_REVOCATION_PROOF_INVALID")
        verified_at = _instant("verified_at", proof.verified_at)
        verified_now = datetime.now(timezone.utc)
        if (
            verified_at > verified_now
            or verified_at < verified_now - MAX_GOVERNANCE_VERIFICATION_AGE
        ):
            raise TrustRootError("TRUST_ROOT_REVOCATION_VERIFICATION_TIME_STALE_OR_FROM_FUTURE")
        prepared = object.__new__(PreparedTrustRootRevocation)
        for name, value in {
            "request": request,
            "verified_at": verified_at,
            "governance_verifier_id": _token("governance_verifier_id", proof.governance_verifier_id),
            "governance_verifier_version": _token("governance_verifier_version", proof.governance_verifier_version),
            "governance_proof_fingerprint": _token("governance_proof_fingerprint", proof.governance_proof_fingerprint),
        }.items():
            object.__setattr__(prepared, name, value)
        return prepared

    def revoke(self, prepared: PreparedTrustRootRevocation, *, session: Any) -> None:
        """Append independently authorized revocation in the caller transaction; never delete history."""
        if self._read_only:
            raise TrustRootError("TRUST_ROOT_READ_ONLY_RUNTIME")
        """Append a verified, revision-specific revocation inside caller transaction."""
        _active(session)
        if type(prepared) is not PreparedTrustRootRevocation:
            raise TrustRootError("PREPARED_TRUST_ROOT_REVOCATION_REQUIRED")
        request = prepared.request
        ref = _token("trust_root_reference", request.trust_root_reference)
        effective_at = _instant("effective_at", request.effective_at)
        try:
            root = self._roots.find_one(
                {
                    "trust_root_reference": ref,
                    "fingerprint": request.fingerprint,
                    "key_id": request.key_id,
                    "key_revision": request.key_revision,
                    "authority_scope": request.authority_scope,
                },
                session=session,
            )
            if root is None:
                raise TrustRootError("TRUST_ROOT_REVOCATION_TARGET_MISMATCH")
            if root.get("issuer_identity") in request.approver_subjects:
                raise TrustRootError("ISSUER_CANNOT_APPROVE_OWN_REVOCATION")
            if effective_at < prepared.verified_at:
                raise TrustRootError("TRUST_ROOT_REVOCATION_CANNOT_BE_BACKDATED")
            self._events.insert_one({
                "trust_root_reference": ref,
                "key_revision": request.key_revision,
                "fingerprint": request.fingerprint,
                "key_id": request.key_id,
                "authority_scope": request.authority_scope,
                "governance_decision_reference": request.governance_decision_reference,
                "governance_decision_fingerprint": request.governance_decision_fingerprint,
                "approver_subjects": tuple(request.approver_subjects),
                "required_approvals": request.required_approvals,
                "governance_verifier_id": prepared.governance_verifier_id,
                "governance_verifier_version": prepared.governance_verifier_version,
                "governance_proof_fingerprint": prepared.governance_proof_fingerprint,
                "verified_at": prepared.verified_at,
                "effective_at": effective_at,
                "event": "REVOKED",
            }, session=session)
        except TrustRootError:
            raise
        except DuplicateKeyError as error:
            raise TrustRootError("TRUST_ROOT_REVOCATION_REPLAY_OR_ALREADY_REVOKED") from error
        except PyMongoError as error:
            raise TrustRootError("TRUST_ROOT_REVOCATION_PERSISTENCE_FAILED") from error


__all__ = [
    "COLLECTION", "EVENTS", "ROOT_SCOPE", "RECOVERY_SCOPE", "VERSION",
    "MAX_GOVERNANCE_VERIFICATION_AGE",
    "SOLO_FOUNDER_RECOVERY_DECISION", "SOLO_FOUNDER_MANDATE_SHA256",
    "SOLO_FOUNDER_TENANT",
    "GovernedTrustRootRegistry", "PreparedTrustRootRevocation",
    "TrustRootEnrollmentRequest", "TrustRootEnrollmentVerifier",
    "TrustRootError", "TrustRootRecord", "TrustRootRevocationProof",
    "TrustRootRevocationRequest", "TrustRootRevocationVerifier",
    "TrustRootTransactionRequired", "VerifiedTrustRootEnrollment",
]

# ARTIFACT: WILSY EOS Governed Tenant Ownership Trust Root Registry
# VERSION: v1.3.1-READ-ONLY-RUNTIME-CURRENTNESS
# AUTHORITY BOUNDARY: Independent verifier always required; no self-root grants.
# TENANT POSTURE: Only fixed WILSY Founder mandate may use one-human recovery.
# FAIL-CLOSED POSTURE: All other quorum, issuer, validity and replay guards retained.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
