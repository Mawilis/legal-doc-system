"""TITLE: WILSY EOS candidate-only global principal provisioning and activation.
VERSION: v1.1.1-CANDIDATE-CHALLENGE-REDEMPTION
CHANGELOG: v1.1.1-CANDIDATE-CHALLENGE-REDEMPTION verifies the candidate as challenge holder, independently of maker authority.
HISTORICAL CHANGELOG: v1.1.1-CANDIDATE-CHALLENGE-REDEMPTION requires same-transaction encrypted delivery outbox and returns only its opaque receipt identifier.
AUTHORITY: Candidate-scoped identity lifecycle orchestration; no employee authority.
EPITOME: Provision a suspended candidate principal and activate it only after independent enrollment, MFA, and one-use challenge proof.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/candidate_principal_activation.py
COLLABORATION / OWNERSHIP: Candidate enrollment, global principal, credential, membership and activation outbox owners.
CERTIFICATION / UPDATE DATE: 2026-12-15.
CHANGELOG: v1.0.0 adds transaction-bound candidate-only principal provisioning and challenge-gated activation without employee-role admission.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No raw password, identity document, MFA secret, or activation token is persisted by this module.
TENANT BOUNDARY: Exact tenant/candidate/principal binding in every enrollment and membership operation.
AUTHORITY BOUNDARY: Caller must supply server-verified identity, explicit initial-status evidence, current capacity authority and authenticated employer command authorization.
FINANCIAL AUTHORITY BOUNDARY: No payroll, payment, banking, or financial execution.
TRANSACTION BOUNDARY: Every mutation uses the caller-owned active Mongo transaction.
FAIL-CLOSED POSTURE: Missing proof, capacity, approved enrollment, MFA, challenge, or exact current state denies.

The activation challenge receipt is an internal secret. The caller must place it
in an encrypted, durable delivery outbox in the SAME transaction before commit.
This module never sends email and never treats provider submission as delivery.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import secrets
from typing import Any, Mapping

from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

from tools.eos.auth.principal_authority import PrincipalAuthority
from tools.eos.auth.principal_authority_provisioning import (
    PrincipalAuthorityProvisioningError,
    provision_principal_authority,
)
from tools.eos.auth.principal_credential import (
    PrincipalCredential,
    normalize_principal_email,
)
from tools.eos.auth.principal_credential_repository import (
    PrincipalCredentialAlreadyExistsError,
    PrincipalCredentialNotFoundError,
    PrincipalCredentialRepository,
    PrincipalCredentialRepositoryError,
)
from tools.eos.auth.principal_initial_status_authority import (
    PrincipalInitialStatusAuthorityEvidence,
)
from tools.eos.auth.principal_lifecycle_policy import (
    PrincipalLifecycleTransitionError,
    require_transition,
)
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.principal_authority_repository import (
    PrincipalAuthorityNotFoundError,
    PrincipalAuthorityRepository,
    PrincipalAuthorityRepositoryError,
)
from tools.eos.auth.tenant_membership import (
    TenantMembershipAuthority,
    TenantMembershipStatus,
)
from tools.eos.auth.tenant_membership_repository import (
    TenantMembershipAlreadyExistsError,
    TenantMembershipNotFoundError,
    TenantMembershipRepository,
    TenantMembershipRepositoryError,
    TenantMembershipRevisionConflictError,
)

VERSION = "v1.1.1-CANDIDATE-CHALLENGE-REDEMPTION"
CHALLENGE_COLLECTION = "hr_candidate_principal_activation_challenges"
CHALLENGE_PURPOSE = "CANDIDATE_PRINCIPAL_ACTIVATION"
CHALLENGE_TTL_SECONDS = 900


class CandidatePrincipalActivationError(RuntimeError):
    """Stable fail-closed candidate principal lifecycle refusal."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class CandidatePrincipalProvisioningReceipt:
    """Suspended principal and membership readback. No session or delivery authority."""
    tenant_id: str
    candidate_id: str
    principal_id: str
    normalized_email: str
    principal_status: str
    membership_status: str
    created: bool


@dataclass(frozen=True, slots=True)
class CandidateActivationChallengeReceipt:
    """Encrypted intent locator without plaintext activation material."""
    tenant_id: str
    candidate_id: str
    principal_id: str
    expires_at: datetime
    delivery_outbox_id: str


@dataclass(frozen=True, slots=True)
class CandidatePrincipalActivationReceipt:
    """Atomically activated authority revisions, independent of login or consent."""
    tenant_id: str
    candidate_id: str
    principal_id: str
    principal_revision: int
    membership_revision: int
    activated_at: datetime


def _exact(value: object, code: str, maximum: int = 180) -> str:
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > maximum:
        raise CandidatePrincipalActivationError(code)
    return value


def _utc(value: datetime | None) -> datetime:
    instant = value if value is not None else datetime.now(timezone.utc)
    if not isinstance(instant, datetime) or instant.tzinfo is None or instant.utcoffset() is None:
        raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_TIME_INVALID")
    return instant.astimezone(timezone.utc)


def _require_transaction(session: Any) -> None:
    marker = getattr(session, "in_transaction", None) if session is not None else None
    active = marker() if callable(marker) else marker
    if active is not True:
        raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_TRANSACTION_REQUIRED")


def _digest(token: str) -> str:
    return hashlib.sha3_512(token.encode("utf-8")).hexdigest()


def ensure_activation_challenge_indexes(collection: Any) -> None:
    """Provision deterministic one-use challenge identity and expiry indexes."""
    if collection is None:
        raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_CHALLENGE_STORE_REQUIRED")
    collection.create_index(
        [("challenge_digest", ASCENDING)], unique=True,
        name="hr_candidate_activation_challenge_digest_unique",
    )
    collection.create_index(
        [("expires_at", ASCENDING)], expireAfterSeconds=0,
        name="hr_candidate_activation_challenge_expiry_ttl",
    )
    collection.create_index(
        [("tenant_id", ASCENDING), ("candidate_id", ASCENDING),
         ("principal_id", ASCENDING), ("status", ASCENDING)],
        name="hr_candidate_activation_challenge_subject_status",
    )
    collection.create_index(
        [("tenant_id", ASCENDING), ("candidate_id", ASCENDING),
         ("principal_id", ASCENDING)],
        unique=True, partialFilterExpression={"status": "PENDING"},
        name="hr_candidate_activation_one_pending_challenge",
    )


def provision_candidate_principal(
    *,
    tenant_id: str,
    candidate_id: str,
    principal_id: str,
    actor_principal_id: str,
    normalized_email: str,
    password_hash: str | None = None,
    verified_identity: Mapping[str, Any],
    initial_status_evidence: PrincipalInitialStatusAuthorityEvidence,
    enrollment_registry: Any,
    capacity_authority: Any,
    principal_collection: Any,
    credential_collection: Any,
    membership_collection: Any,
    session: Any,
) -> CandidatePrincipalProvisioningReceipt:
    """Create a suspended global principal, credential and suspended membership.

    The identity verifier, approved issuer trust and tenant policy must be
    resolved by the authenticated controller in this same transaction. The
    supplied identity result is checked for exact source binding; browser input
    is never a trusted source. The enrollment proposal must already exist and
    be independently maker/checker governed. No employee role is created.
    """
    _require_transaction(session)
    tenant = _exact(tenant_id, "CANDIDATE_TENANT_INVALID")
    candidate = _exact(candidate_id, "CANDIDATE_ID_INVALID")
    principal = _exact(principal_id, "CANDIDATE_PRINCIPAL_ID_INVALID")
    actor = _exact(actor_principal_id, "CANDIDATE_PROVISIONING_ACTOR_INVALID")
    if actor == principal:
        raise CandidatePrincipalActivationError("CANDIDATE_SELF_PROVISIONING_DENIED")
    try:
        email = normalize_principal_email(normalized_email)
        credential = None
        if password_hash is not None:
            credential = PrincipalCredential(
                principal_id=principal,
                normalized_email=email,
                password_hash=password_hash,
                credential_revision=0,
                mfa_enabled=False,
            )
    except (TypeError, ValueError) as error:
        raise CandidatePrincipalActivationError("CANDIDATE_CREDENTIAL_INPUT_INVALID") from error
    if not isinstance(verified_identity, Mapping):
        raise CandidatePrincipalActivationError("CANDIDATE_IDENTITY_PROOF_REQUIRED")
    if (
        verified_identity.get("tenant_id") != tenant
        or verified_identity.get("candidate_id") != candidate
        or verified_identity.get("candidate_principal_id") != principal
        or not isinstance(verified_identity.get("subject_binding_sha3_512"), str)
        or len(verified_identity["subject_binding_sha3_512"]) != 128
        or not isinstance(verified_identity.get("enrollment_evidence_sha3_512"), str)
        or len(verified_identity["enrollment_evidence_sha3_512"]) != 128
    ):
        raise CandidatePrincipalActivationError("CANDIDATE_IDENTITY_SOURCE_MISMATCH")
    if (
        not isinstance(initial_status_evidence, PrincipalInitialStatusAuthorityEvidence)
        or initial_status_evidence.subject_principal_id != principal
        or initial_status_evidence.target_status is not PrincipalStatus.SUSPENDED
    ):
        raise CandidatePrincipalActivationError("CANDIDATE_INITIAL_SUSPENDED_AUTHORITY_REQUIRED")
    try:
        existing_email_credential = PrincipalCredentialRepository.get_by_email(
            email, credential_collection, session=session,
        )
    except PrincipalCredentialNotFoundError:
        existing_email_credential = None
    except PrincipalCredentialRepositoryError as error:
        raise CandidatePrincipalActivationError("CANDIDATE_EMAIL_UNIQUENESS_SOURCE_UNAVAILABLE") from error
    if existing_email_credential is not None and existing_email_credential.principal_id != principal:
        raise CandidatePrincipalActivationError("CANDIDATE_EMAIL_ALREADY_BOUND_TO_ANOTHER_PRINCIPAL")
    if enrollment_registry is None or capacity_authority is None:
        raise CandidatePrincipalActivationError("CANDIDATE_ENROLLMENT_OR_CAPACITY_AUTHORITY_REQUIRED")
    try:
        enrollment = enrollment_registry.get(
            tenant_id=tenant, candidate_id=candidate, principal_id=principal,
            actor_id=actor, session=session,
        )
    except Exception as error:
        raise CandidatePrincipalActivationError("CANDIDATE_ENROLLMENT_SOURCE_UNAVAILABLE") from error
    if (
        enrollment.get("tenant_id") != tenant
        or enrollment.get("candidate_id") != candidate
        or enrollment.get("principal_id") != principal
        or enrollment.get("role") != "CANDIDATE"
        or enrollment.get("state") != "ACTIVE"
        or enrollment.get("approval_state") != "APPROVED"
        or enrollment.get("subject_binding_sha3_512") != verified_identity["subject_binding_sha3_512"]
        or enrollment.get("enrollment_evidence_sha3_512") != verified_identity["enrollment_evidence_sha3_512"]
        or enrollment.get("enrolled_by_principal_id") in (None, principal)
        or enrollment.get("approved_by_principal_id") in (None, principal, actor)
        or enrollment.get("approved_by_principal_id") == enrollment.get("enrolled_by_principal_id")
    ):
        raise CandidatePrincipalActivationError("CANDIDATE_ENROLLMENT_PROPOSAL_MISMATCH")
    reserve_capacity = getattr(capacity_authority, "reserve_candidate_capacity", None)
    if not callable(reserve_capacity):
        raise CandidatePrincipalActivationError("CANDIDATE_CAPACITY_AUTHORITY_INTERFACE_INVALID")
    try:
        capacity = reserve_capacity(
            tenant_id=tenant, candidate_id=candidate, principal_id=principal,
            session=session,
        )
    except Exception as error:
        raise CandidatePrincipalActivationError("CANDIDATE_CAPACITY_NOT_AUTHORIZED") from error
    if capacity is not True:
        raise CandidatePrincipalActivationError("CANDIDATE_CAPACITY_NOT_AUTHORIZED")
    try:
        principal_result = provision_principal_authority(
            principal_id=principal, initial_status=PrincipalStatus.SUSPENDED,
            authority_evidence=initial_status_evidence,
            collection=principal_collection, session=session,
        )
        membership = TenantMembershipAuthority(
            principal, tenant, TenantMembershipStatus.SUSPENDED, 0,
        )
        if principal_result.created:
            if credential is not None:
                PrincipalCredentialRepository.insert(
                    credential, credential_collection, session=session,
                )
            TenantMembershipRepository.insert(
                membership, membership_collection, session=session,
            )
        else:
            # Credential creation may be deferred until the candidate proves
            # possession of the activation challenge and chooses a password.
            existing_membership = TenantMembershipRepository.resolve(
                principal, tenant, membership_collection, session=session,
            )
            if existing_membership != membership:
                raise CandidatePrincipalActivationError("CANDIDATE_PRINCIPAL_REPLAY_DIVERGED")
            try:
                existing_credential = PrincipalCredentialRepository.get_by_principal(
                    principal, credential_collection, session=session,
                )
            except PrincipalCredentialNotFoundError:
                existing_credential = None
            if existing_credential != credential:
                raise CandidatePrincipalActivationError("CANDIDATE_PRINCIPAL_REPLAY_DIVERGED")
    except (PrincipalAuthorityProvisioningError,
            PrincipalCredentialAlreadyExistsError,
            PrincipalCredentialRepositoryError,
            TenantMembershipAlreadyExistsError,
            TenantMembershipRepositoryError) as error:
        raise CandidatePrincipalActivationError("CANDIDATE_PRINCIPAL_PROVISIONING_CONFLICT_OR_FAILURE") from error
    return CandidatePrincipalProvisioningReceipt(
        tenant, candidate, principal, email,
        principal_result.authority.status.value,
        membership.status.value, principal_result.created,
    )


def issue_candidate_activation_challenge(
    *,
    tenant_id: str,
    candidate_id: str,
    principal_id: str,
    actor_principal_id: str,
    enrollment_registry: Any,
    principal_collection: Any,
    credential_collection: Any,
    membership_collection: Any,
    challenge_collection: Any,
    activation_outbox: Any,
    session: Any,
    now: datetime | None = None,
) -> CandidateActivationChallengeReceipt:
    """Issue a short-lived challenge after enrollment approval and before MFA setup.

    Possession of this challenge authorizes the candidate to set a password and
    enroll MFA; principal and membership remain suspended until MFA confirmation.
    The returned raw token is transient and MUST be placed into an encrypted,
    durable provider outbox in this same transaction. Never expose this receipt
    through a public API or log it. Existing pending challenges are not replaced.
    """
    _require_transaction(session)
    instant = _utc(now)
    tenant = _exact(tenant_id, "CANDIDATE_TENANT_INVALID")
    candidate = _exact(candidate_id, "CANDIDATE_ID_INVALID")
    principal = _exact(principal_id, "CANDIDATE_PRINCIPAL_ID_INVALID")
    actor = _exact(actor_principal_id, "CANDIDATE_ACTIVATION_ACTOR_INVALID")
    if actor in (principal, ""):
        raise CandidatePrincipalActivationError("CANDIDATE_SELF_ACTIVATION_DENIED")
    if challenge_collection is None or enrollment_registry is None or not callable(getattr(activation_outbox, "enqueue", None)):
        raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_DEPENDENCY_REQUIRED")
    try:
        current = PrincipalAuthorityRepository.get(principal, principal_collection, session=session)
        membership = TenantMembershipRepository.resolve(
            principal, tenant, membership_collection, session=session,
        )
        # Candidate self-activation is not an administrative enrollment read.
        # Resolve the exact current approved record directly; no write or role
        # authority is exposed by this read-only subject binding.
        enrollment = enrollment_registry.current.find_one({
            "tenant_id": tenant, "candidate_id": candidate,
            "principal_id": principal, "role": "CANDIDATE","valid_from":{"$lte":instant},
        }, session=session)
    except Exception as error:
        raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_SOURCE_UNAVAILABLE") from error
    if current.status is not PrincipalStatus.SUSPENDED:
        raise CandidatePrincipalActivationError("CANDIDATE_PRINCIPAL_NOT_SUSPENDED")
    if membership.status is not TenantMembershipStatus.SUSPENDED:
        raise CandidatePrincipalActivationError("CANDIDATE_MEMBERSHIP_NOT_SUSPENDED")
    if (
        not isinstance(enrollment,Mapping) or enrollment.get("tenant_id") != tenant or enrollment.get("candidate_id") != candidate
        or enrollment.get("principal_id") != principal or enrollment.get("role") != "CANDIDATE"
        or enrollment.get("state") != "ACTIVE" or enrollment.get("approval_state") != "APPROVED"
        or enrollment.get("revoked_at") is not None
        or not isinstance(enrollment.get("valid_until"), datetime)
        or (enrollment["valid_until"].replace(tzinfo=timezone.utc)
            if enrollment["valid_until"].tzinfo is None else enrollment["valid_until"].astimezone(timezone.utc)) <= instant
    ):
        raise CandidatePrincipalActivationError("CANDIDATE_ENROLLMENT_NOT_CURRENT")
    # Expired PENDING rows are removed transactionally so the partial
    # unique index cannot strand a candidate while the TTL monitor catches up.
    try:
        challenge_collection.delete_many({
            "purpose": CHALLENGE_PURPOSE, "tenant_id": tenant,
            "candidate_id": candidate, "principal_id": principal,
            "status": "PENDING", "expires_at": {"$lte": instant},
        }, session=session)
    except PyMongoError as error:
        raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_CHALLENGE_CLEANUP_FAILED") from error
    token = secrets.token_urlsafe(48)
    expires = instant + timedelta(seconds=CHALLENGE_TTL_SECONDS)
    try:
        challenge_collection.insert_one({
            "purpose": CHALLENGE_PURPOSE, "tenant_id": tenant,
            "candidate_id": candidate, "principal_id": principal,
            "challenge_digest": _digest(token), "status": "PENDING",
            "created_at": instant, "expires_at": expires,
        }, session=session)
    except DuplicateKeyError as error:
        raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_CHALLENGE_ALREADY_ISSUED") from error
    except PyMongoError as error:
        raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_CHALLENGE_WRITE_FAILED") from error
    try:
        outbox_id = activation_outbox.enqueue(
            tenant_id=tenant, candidate_id=candidate, principal_id=principal,
            challenge_token=token, expires_at=expires, session=session,
        )
    except Exception as error:
        raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_OUTBOX_ENQUEUE_FAILED") from error
    return CandidateActivationChallengeReceipt(tenant, candidate, principal, expires, outbox_id)


def activate_candidate_principal(
    *,
    tenant_id: str,
    candidate_id: str,
    principal_id: str,
    actor_principal_id: str,
    challenge_token: str,
    enrollment_registry: Any,
    principal_collection: Any,
    credential_collection: Any,
    membership_collection: Any,
    challenge_collection: Any,
    session: Any,
    now: datetime | None = None,
) -> CandidatePrincipalActivationReceipt:
    """Consume one exact activation challenge and activate candidate-only access.

    Principal and membership status changes are atomic. MFA must already be
    active; the subsequent session is still issued only by the normal MFA session
    transition. This command never creates a role assignment or employee record.
    """
    _require_transaction(session)
    instant = _utc(now)
    tenant = _exact(tenant_id, "CANDIDATE_TENANT_INVALID")
    candidate = _exact(candidate_id, "CANDIDATE_ID_INVALID")
    principal = _exact(principal_id, "CANDIDATE_PRINCIPAL_ID_INVALID")
    actor = _exact(actor_principal_id, "CANDIDATE_ACTIVATION_ACTOR_INVALID")
    if actor != principal:
        raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_SUBJECT_MISMATCH")
    if not isinstance(challenge_token, str) or not 40 <= len(challenge_token) <= 128:
        raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_CHALLENGE_INVALID")
    digest = _digest(challenge_token)
    try:
        challenge = challenge_collection.find_one({
            "purpose": CHALLENGE_PURPOSE, "tenant_id": tenant,
            "candidate_id": candidate, "principal_id": principal,
            "challenge_digest": digest, "status": "PENDING",
            "expires_at": {"$gt": instant},
        }, session=session)
    except PyMongoError as error:
        raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_CHALLENGE_READ_FAILED") from error
    if not isinstance(challenge, Mapping):
        raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_CHALLENGE_INVALID_EXPIRED_OR_CONSUMED")
    try:
        current = PrincipalAuthorityRepository.get(principal, principal_collection, session=session)
        credential = PrincipalCredentialRepository.get_by_principal(
            principal, credential_collection, session=session,
        )
        membership = TenantMembershipRepository.resolve(
            principal, tenant, membership_collection, session=session,
        )
        # A candidate can redeem their own challenge, never act as an enrollment administrator.
        enrollment = enrollment_registry.current.find_one({
            "tenant_id": tenant, "candidate_id": candidate, "principal_id": principal,
            "role": "CANDIDATE", "valid_from": {"$lte": instant},
        }, session=session)
        if not isinstance(enrollment, dict):
            raise CandidatePrincipalActivationError("CANDIDATE_ENROLLMENT_NOT_CURRENT")
    except Exception as error:
        raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_SOURCE_UNAVAILABLE") from error
    if current.status is not PrincipalStatus.SUSPENDED:
        raise CandidatePrincipalActivationError("CANDIDATE_PRINCIPAL_NOT_SUSPENDED")
    if membership.status is not TenantMembershipStatus.SUSPENDED:
        raise CandidatePrincipalActivationError("CANDIDATE_MEMBERSHIP_NOT_SUSPENDED")
    if credential.mfa_enabled is not True:
        raise CandidatePrincipalActivationError("CANDIDATE_MFA_ENROLLMENT_REQUIRED")
    if (
        enrollment.get("tenant_id") != tenant or enrollment.get("candidate_id") != candidate
        or enrollment.get("principal_id") != principal or enrollment.get("role") != "CANDIDATE"
        or enrollment.get("state") != "ACTIVE" or enrollment.get("approval_state") != "APPROVED"
        or enrollment.get("revoked_at") is not None
        or not isinstance(enrollment.get("valid_until"), datetime)
        or (enrollment["valid_until"].replace(tzinfo=timezone.utc)
            if enrollment["valid_until"].tzinfo is None else enrollment["valid_until"].astimezone(timezone.utc)) <= instant
    ):
        raise CandidatePrincipalActivationError("CANDIDATE_ENROLLMENT_NOT_CURRENT")
    try:
        require_transition(current.status, PrincipalStatus.ACTIVE)
        consumed = challenge_collection.update_one({
            "_id": challenge.get("_id"), "challenge_digest": digest,
            "tenant_id": tenant, "candidate_id": candidate, "principal_id": principal,
            "status": "PENDING", "expires_at": {"$gt": instant},
        }, {"$set": {"status": "CONSUMED", "consumed_at": instant}}, session=session)
        if getattr(consumed, "matched_count", 0) != 1:
            raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_CHALLENGE_CONSUMPTION_CONFLICT")
        updated_principal = PrincipalAuthority(
            principal, PrincipalStatus.ACTIVE, current.revision + 1,
        )
        PrincipalAuthorityRepository.compare_and_swap(
            updated_principal, current.revision, principal_collection, session=session,
        )
        updated_membership = TenantMembershipAuthority(
            principal, tenant, TenantMembershipStatus.ACTIVE, membership.revision + 1,
        )
        TenantMembershipRepository.compare_and_swap(
            updated_membership, membership.revision, membership_collection, session=session,
        )
    except (PrincipalLifecycleTransitionError,
            PrincipalAuthorityRepositoryError,
            TenantMembershipRepositoryError) as error:
        raise CandidatePrincipalActivationError("CANDIDATE_ACTIVATION_TRANSITION_FAILED") from error
    return CandidatePrincipalActivationReceipt(
        tenant, candidate, principal, updated_principal.revision,
        updated_membership.revision, instant,
    )


__all__ = [
    "VERSION", "CHALLENGE_COLLECTION", "CHALLENGE_PURPOSE",
    "CandidatePrincipalActivationError", "CandidatePrincipalProvisioningReceipt",
    "CandidateActivationChallengeReceipt", "CandidatePrincipalActivationReceipt",
    "ensure_activation_challenge_indexes", "provision_candidate_principal",
    "issue_candidate_activation_challenge", "activate_candidate_principal",
]

# ARTIFACT: tools/eos/auth/candidate_principal_activation.py
# VERSION: v1.1.1-CANDIDATE-CHALLENGE-REDEMPTION
# AUTHORITY BOUNDARY: Candidate principal lifecycle only; no employee or delegated role creation.
# TENANT POSTURE: Exact tenant/candidate/principal source and membership.
# FAIL-CLOSED POSTURE: Requires independently verified identity, approved enrollment, current capacity, MFA and one-use activation.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
