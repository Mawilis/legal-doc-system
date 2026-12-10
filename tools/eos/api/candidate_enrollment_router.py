"""TITLE: WILSY EOS authenticated candidate enrollment and policy HTTP authority.
VERSION: v1.0.0-CANDIDATE-ENROLLMENT-HTTP
AUTHORITY: Exact-tenant HR maker/checker plus independently trusted issuer proof.
EPITOME: Wire candidate profile, global principal, external identity issuer,
    tenant enrollment policy and CandidateEnrollmentRegistry in one snapshot.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/candidate_enrollment_router.py
COLLABORATION / OWNERSHIP: Hiring lifecycle, Global Principal IAM, candidate portal and accredited identity issuer.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: v1.0.0 mounts authenticated candidate enrollment proposal, decision, renewal, revocation and tenant policy maker/checker commands; no browser-supplied principal or digest is authoritative.
COMPLIANCE: POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No raw identity document, credential, email or provider token returned.
TENANT BOUNDARY: Exact authenticated tenant, candidate, profile, principal and issuer.
AUTHORITY BOUNDARY: Enrollment does not create a principal, credential, membership, role, consent, delivery or employee record.
FINANCIAL AUTHORITY BOUNDARY: No financial execution authority is granted.
FINANCIAL EXECUTION AUTHORITY: None.
TRANSACTION BOUNDARY: Majority snapshot Mongo transaction.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization, TenantAuthorizationContext,
)
from tools.eos.auth.principal_authority_repository import (
    PrincipalAuthorityRepository, PrincipalAuthorityRepositoryError,
    PrincipalAuthorityNotFoundError,
)
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.principal_credential_repository import (
    PrincipalCredentialRepository, PrincipalCredentialNotFoundError,
    PrincipalCredentialRepositoryError,
)
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.hr.candidate_enrollment_registry import (
    CandidateEnrollmentRegistry, CandidateEnrollmentConflict,
)
from tools.eos.saas.hr.candidate_enrollment_policy_registry import (
    CandidateEnrollmentPolicyRegistry, CandidateEnrollmentPolicyError,
    CandidateEnrollmentPolicyConflict,
)
from tools.eos.saas.hr.candidate_enrollment_identity_attestation import (
    CandidateEnrollmentIdentityProofError,
    verify_candidate_enrollment_identity_attestation,
)
from tools.eos.workforce.service.identity_issuer_accreditation_currentness import (
    require_current_identity_issuer_accreditation,
    IdentityIssuerAccreditationDenied,
)

VERSION = "v1.0.0-CANDIDATE-ENROLLMENT-HTTP"
router = APIRouter(prefix="/hr/candidate-enrollments", tags=["Candidate Enrollment"])

_MAKER = RequireTenantAuthorization(
    "hr:hiring_candidate:create", "hr_hiring_candidate_create",
    platform_employer_permission_id="platform_employer:hiring_candidate:create",
    platform_employer_operation="platform_employer_hiring_candidate_create",
)
_CHECKER = RequireTenantAuthorization(
    "hr:organization:decide", "hr_organization_decide",
)
_READER = RequireTenantAuthorization(
    "hr:hiring_candidate:read", "hr_hiring_candidate_read",
    platform_employer_permission_id="platform_employer:hiring_candidate:read",
    platform_employer_operation="platform_employer_hiring_candidate_read",
)


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class IdentityProof(StrictModel):
    """Signed claim from an independently approved identity issuer."""
    attestation: dict[str, Any]
    signature_base64: str = Field(min_length=80, max_length=128)


class EnrollmentProposal(StrictModel):
    proof: IdentityProof


class EnrollmentDecision(StrictModel):
    expected_revision: int = Field(strict=True, ge=1)
    decision: Literal["APPROVE", "REJECT"]
    reason: str = Field(min_length=12, max_length=1000)
    valid_until: datetime | None = None
    proof: IdentityProof | None = None


class EnrollmentRenewal(StrictModel):
    expected_revision: int = Field(strict=True, ge=2)
    valid_until: datetime
    proof: IdentityProof


class EnrollmentRevocation(StrictModel):
    expected_revision: int = Field(strict=True, ge=1)
    reason: str = Field(min_length=12, max_length=1000)


class PolicyProposal(StrictModel):
    max_validity_days: int = Field(strict=True, ge=1, le=3650)
    valid_from: datetime
    valid_until: datetime
    reason: str = Field(min_length=12, max_length=1000)
    expected_revision: int | None = Field(default=None, strict=True, ge=1)


class PolicyDecision(StrictModel):
    expected_revision: int = Field(strict=True, ge=1)
    decision: Literal["APPROVE", "REJECT"]
    reason: str = Field(min_length=12, max_length=1000)


def _collections(db: Any) -> tuple[CandidateEnrollmentRegistry, CandidateEnrollmentPolicyRegistry]:
    return (
        CandidateEnrollmentRegistry(
            db[CandidateEnrollmentRegistry.COLLECTION],
            db[CandidateEnrollmentRegistry.EVENTS],
        ),
        CandidateEnrollmentPolicyRegistry(
            db[CandidateEnrollmentPolicyRegistry.COLLECTION],
            db[CandidateEnrollmentPolicyRegistry.EVENT_COLLECTION],
        ),
    )


def _transaction(callback: Any, *, mutate: bool) -> Any:
    client, db = get_client(), get_database()
    if client is None or db is None:
        raise HTTPException(503, "CANDIDATE_ENROLLMENT_DATABASE_UNAVAILABLE")
    try:
        enrollment, policy = _collections(db)
        if mutate:
            CandidateEnrollmentRegistry.ensure_indexes(
                db[CandidateEnrollmentRegistry.COLLECTION],
                db[CandidateEnrollmentRegistry.EVENTS],
            )
            CandidateEnrollmentPolicyRegistry.ensure_indexes(
                db[CandidateEnrollmentPolicyRegistry.COLLECTION],
                db[CandidateEnrollmentPolicyRegistry.EVENT_COLLECTION],
            )
        with client.start_session() as session:
            return session.with_transaction(
                lambda tx: callback(db, enrollment, policy, tx),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except CandidateEnrollmentPolicyConflict as error:
        raise HTTPException(409, error.code) from error
    except CandidateEnrollmentPolicyError as error:
        raise HTTPException(503, error.code) from error
    except CandidateEnrollmentConflict as error:
        raise HTTPException(409, error.code) from error
    except (PrincipalAuthorityNotFoundError, PrincipalCredentialNotFoundError):
        raise HTTPException(409, "CANDIDATE_GLOBAL_PRINCIPAL_NOT_CURRENT") from None
    except (PrincipalAuthorityRepositoryError, PrincipalCredentialRepositoryError):
        raise HTTPException(503, "CANDIDATE_GLOBAL_PRINCIPAL_SOURCE_UNAVAILABLE") from None
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(503, "CANDIDATE_ENROLLMENT_TRANSACTION_UNAVAILABLE") from error


def _candidate_source(db: Any, *, tenant: str, candidate_id: str, session: Any):
    """Resolve candidate and verify the protected encrypted profile source."""
    from tools.eos.saas.hr.hiring_lifecycle_registry import (
        CANDIDATE_COLLECTION, OFFER_COLLECTION, EVENT_COLLECTION,
        HiringLifecycleRegistry,
    )
    from tools.eos.api.hiring_lifecycle_router import _profile_registry, _verify_profile
    lifecycle = HiringLifecycleRegistry(
        db[CANDIDATE_COLLECTION], db[OFFER_COLLECTION], db[EVENT_COLLECTION],
    )
    try:
        candidate = lifecycle.get_candidate(
            tenant_id=tenant, candidate_id=candidate_id, session=session,
        )
    except Exception as error:
        raise HTTPException(404, "CANDIDATE_ENROLLMENT_CANDIDATE_NOT_FOUND") from error
    custody = _profile_registry(db, initialize_indexes=False)
    _verify_profile(
        custody, tenant_id=tenant, requisition_id=candidate.requisition_id,
        profile_reference=candidate.candidate_profile_reference, session=session,
    )
    return candidate


def _verified_proof(db: Any, *, tenant: str, candidate_id: str,
                    proof: IdentityProof, actor_id: str, session: Any,
                    require_active_principal: bool = True) -> dict[str, str]:
    """Re-read exact profile, global principal, issuer trust and accreditation."""
    candidate = _candidate_source(
        db, tenant=tenant, candidate_id=candidate_id, session=session,
    )
    claims = dict(proof.attestation)
    principal_id = claims.get("candidate_principal_id") if isinstance(claims, dict) else None
    issuer_id = claims.get("issuer_id") if isinstance(claims, dict) else None
    key_id = claims.get("trust_key_id") if isinstance(claims, dict) else None
    if not all(isinstance(value, str) and value for value in (principal_id, issuer_id, key_id)):
        raise HTTPException(422, "CANDIDATE_IDENTITY_CLAIM_SCHEMA_INVALID")
    if principal_id == actor_id:
        raise HTTPException(403, "CANDIDATE_ENROLLMENT_SELF_ENROLLMENT_DENIED")
    if require_active_principal:
        principal = PrincipalAuthorityRepository.resolve(
            principal_id, collection=db["principal_authorities"], session=session,
        )
        if principal.status is not PrincipalStatus.ACTIVE:
            raise HTTPException(409, "CANDIDATE_GLOBAL_PRINCIPAL_NOT_ACTIVE")
        PrincipalCredentialRepository.get_by_principal(
            principal_id, collection=db["principal_credentials"], session=session,
        )
    # Initial enrollment may precede principal creation. The signed issuer claim,
    # current accreditation and protected profile are authoritative in that phase.
    trust = db["hr_employee_identity_issuer_trust"].find_one({
        "tenant_id": tenant, "issuer_id": issuer_id,
        "trust_key_id": key_id, "status": "APPROVED",
    }, session=session)
    if not isinstance(trust, dict):
        raise HTTPException(409, "CANDIDATE_IDENTITY_ISSUER_TRUST_NOT_APPROVED")
    now = datetime.now(timezone.utc)
    trust = dict(trust)
    for timestamp_field in ("approved_at", "effective_from", "expires_at"):
        timestamp = trust.get(timestamp_field)
        if isinstance(timestamp, datetime) and timestamp.tzinfo is None:
            trust[timestamp_field] = timestamp.replace(tzinfo=timezone.utc)
    try:
        require_current_identity_issuer_accreditation(
            database=db, session=session, tenant_id=tenant, trust=trust,
            observed_at=now, prohibited_principals=(actor_id, principal_id),
        )
    except IdentityIssuerAccreditationDenied as error:
        raise HTTPException(409, "CANDIDATE_IDENTITY_ISSUER_ACCREDITATION_NOT_CURRENT") from error
    try:
        return verify_candidate_enrollment_identity_attestation(
            attestation=claims, signature_base64=proof.signature_base64,
            trust=trust, tenant_id=tenant, candidate_id=candidate_id,
            candidate_profile_reference=candidate.candidate_profile_reference,
            candidate_principal_id=principal_id, now=now,
        )
    except CandidateEnrollmentIdentityProofError as error:
        raise HTTPException(409, error.code) from error


def _public_enrollment(row: dict[str, Any]) -> dict[str, Any]:
    """Return a minimal enrollment status without identity or evidence digests."""
    return {
        key: row.get(key) for key in (
            "tenant_id", "candidate_id", "role", "state", "approval_state",
            "revision", "valid_from", "valid_until", "enrolled_by_principal_id",
            "approved_by_principal_id", "rejected_by_principal_id",
            "revoked_at", "revoked_by_principal_id", "renewed_at",
            "renewed_by_principal_id",
        ) if key in row
    }


@router.post("/candidates/{candidate_id}/proposals", status_code=201)
def propose_candidate_enrollment(
    candidate_id: str, body: EnrollmentProposal,
    context: TenantAuthorizationContext = Depends(_MAKER),
) -> dict[str, Any]:
    """Create a non-admissible proposal from signed, current identity proof."""
    tenant, actor = context.tenant_id, context.identity.identity_id
    def command(db, enrollment, policy, tx):
        proof = _verified_proof(
            db, tenant=tenant, candidate_id=candidate_id,
            proof=body.proof, actor_id=actor, session=tx,
            require_active_principal=False,
        )
        row = enrollment.propose(
            tenant_id=tenant, candidate_id=candidate_id,
            principal_id=proof["candidate_principal_id"], actor_id=actor,
            subject_binding_sha3_512=proof["subject_binding_sha3_512"],
            enrollment_evidence_sha3_512=proof["enrollment_evidence_sha3_512"],
            session=tx,
        )
        return _public_enrollment(row)
    return _transaction(command, mutate=True)


@router.post("/candidates/{candidate_id}/decision")
def decide_candidate_enrollment(
    candidate_id: str, body: EnrollmentDecision,
    context: TenantAuthorizationContext = Depends(_CHECKER),
) -> dict[str, Any]:
    """Approve/reject with independent checker and currently approved tenant policy."""
    tenant, actor = context.tenant_id, context.identity.identity_id
    def command(db, enrollment, policy, tx):
        current = db[CandidateEnrollmentRegistry.COLLECTION].find_one({
            "tenant_id": tenant, "candidate_id": candidate_id,
            "revision": body.expected_revision, "state": "PENDING",
            "approval_state": "PENDING", "revoked_at": None,
        }, session=tx)
        if not isinstance(current, dict):
            raise HTTPException(409, "CANDIDATE_ENROLLMENT_DECISION_STALE")
        if body.decision == "REJECT":
            return _public_enrollment(enrollment.reject(
                tenant_id=tenant, candidate_id=candidate_id,
                principal_id=current["principal_id"], actor_id=actor,
                expected_revision=body.expected_revision, session=tx,
            ))
        if body.proof is None or body.valid_until is None:
            raise HTTPException(422, "CANDIDATE_ENROLLMENT_APPROVAL_PROOF_AND_VALIDITY_REQUIRED")
        proof = _verified_proof(
            db, tenant=tenant, candidate_id=candidate_id,
            proof=body.proof, actor_id=actor, session=tx,
            require_active_principal=False,
        )
        if (proof["candidate_principal_id"] != current["principal_id"]
            or proof["subject_binding_sha3_512"] != current["subject_binding_sha3_512"]
            or proof["enrollment_evidence_sha3_512"] != current["enrollment_evidence_sha3_512"]):
            raise HTTPException(409, "CANDIDATE_ENROLLMENT_PROOF_CHANGED")
        active_policy = policy.current(tenant_id=tenant, session=tx)
        now = datetime.now(timezone.utc)
        policy_bound = min(
            now + timedelta(days=active_policy["max_validity_days"]),
            active_policy["policy_valid_until"],
        )
        row = enrollment.approve(
            tenant_id=tenant, candidate_id=candidate_id,
            principal_id=current["principal_id"], actor_id=actor,
            expected_revision=body.expected_revision,
            verified_subject_binding_sha3_512=proof["subject_binding_sha3_512"],
            verified_enrollment_evidence_sha3_512=proof["enrollment_evidence_sha3_512"],
            valid_until=body.valid_until, policy_max_valid_until=policy_bound,
            session=tx,
        )
        return _public_enrollment(row)
    return _transaction(command, mutate=True)


@router.post("/candidates/{candidate_id}/renew")
def renew_candidate_enrollment(
    candidate_id: str, body: EnrollmentRenewal,
    context: TenantAuthorizationContext = Depends(_CHECKER),
) -> dict[str, Any]:
    """Renew only with fresh issuer proof and the current approved tenant policy."""
    tenant, actor = context.tenant_id, context.identity.identity_id
    def command(db, enrollment, policy, tx):
        proof = _verified_proof(
            db, tenant=tenant, candidate_id=candidate_id,
            proof=body.proof, actor_id=actor, session=tx,
        )
        current = enrollment.get(
            tenant_id=tenant, candidate_id=candidate_id,
            principal_id=proof["candidate_principal_id"], actor_id=actor, session=tx,
        )
        if (proof["subject_binding_sha3_512"] != current["subject_binding_sha3_512"]
            or proof["enrollment_evidence_sha3_512"] != current["enrollment_evidence_sha3_512"]):
            raise HTTPException(409, "CANDIDATE_ENROLLMENT_PROOF_CHANGED")
        active_policy = policy.current(tenant_id=tenant, session=tx)
        now = datetime.now(timezone.utc)
        policy_bound = min(
            now + timedelta(days=active_policy["max_validity_days"]),
            active_policy["policy_valid_until"],
        )
        row = enrollment.renew(
            tenant_id=tenant, candidate_id=candidate_id,
            principal_id=proof["candidate_principal_id"], actor_id=actor,
            expected_revision=body.expected_revision,
            valid_until=body.valid_until, policy_max_valid_until=policy_bound,
            session=tx,
        )
        return _public_enrollment(row)
    return _transaction(command, mutate=True)


@router.post("/candidates/{candidate_id}/revoke")
def revoke_candidate_enrollment(
    candidate_id: str, body: EnrollmentRevocation,
    context: TenantAuthorizationContext = Depends(_CHECKER),
) -> dict[str, Any]:
    """Revoke exact current candidate portal admission with independent checker."""
    tenant, actor = context.tenant_id, context.identity.identity_id
    def command(db, enrollment, policy, tx):
        row = db[CandidateEnrollmentRegistry.COLLECTION].find_one({
            "tenant_id": tenant, "candidate_id": candidate_id,
        }, session=tx)
        if not isinstance(row, dict):
            raise HTTPException(404, "CANDIDATE_ENROLLMENT_NOT_FOUND")
        result = enrollment.revoke(
            tenant_id=tenant, candidate_id=candidate_id,
            principal_id=row["principal_id"], actor_id=actor,
            expected_revision=body.expected_revision, reason=body.reason, session=tx,
        )
        return _public_enrollment(result)
    return _transaction(command, mutate=True)


@router.get("/candidates/{candidate_id}")
def read_candidate_enrollment(
    candidate_id: str,
    context: TenantAuthorizationContext = Depends(_READER),
) -> dict[str, Any]:
    """Read a bounded exact-tenant enrollment status projection."""
    tenant, actor = context.tenant_id, context.identity.identity_id
    def query(db, enrollment, policy, tx):
        row = db[CandidateEnrollmentRegistry.COLLECTION].find_one({
            "tenant_id": tenant, "candidate_id": candidate_id,
        }, session=tx)
        if not isinstance(row, dict):
            raise HTTPException(404, "CANDIDATE_ENROLLMENT_NOT_FOUND")
        return _public_enrollment(row)
    return _transaction(query, mutate=False)


@router.post("/policy/proposals", status_code=201)
def propose_candidate_enrollment_policy(
    body: PolicyProposal,
    context: TenantAuthorizationContext = Depends(_MAKER),
) -> dict[str, Any]:
    """Propose tenant-specific maximum enrollment validity; not active until checked."""
    tenant, actor = context.tenant_id, context.identity.identity_id
    def command(db, enrollment, policy, tx):
        row = policy.propose(
            tenant_id=tenant, actor_id=actor,
            max_validity_days=body.max_validity_days,
            policy_valid_from=body.valid_from,
            policy_valid_until=body.valid_until, reason=body.reason,
            expected_revision=body.expected_revision, session=tx,
        )
        return {
            "tenant_id": row["tenant_id"], "revision": row["revision"],
            "pending": row["pending"], "active": row["active"],
            "policy_active": False,
        }
    return _transaction(command, mutate=True)


@router.post("/policy/decision")
def decide_candidate_enrollment_policy(
    body: PolicyDecision,
    context: TenantAuthorizationContext = Depends(_CHECKER),
) -> dict[str, Any]:
    """Approve/reject the exact policy proposal using a distinct checker."""
    tenant, actor = context.tenant_id, context.identity.identity_id
    def command(db, enrollment, policy, tx):
        row = policy.approve(
            tenant_id=tenant, actor_id=actor,
            expected_revision=body.expected_revision,
            decision=body.decision, reason=body.reason, session=tx,
        )
        return {
            "tenant_id": row["tenant_id"], "revision": row["revision"],
            "last_decision": row.get("last_decision"),
            "policy_active": isinstance(row.get("active"), dict),
        }
    return _transaction(command, mutate=True)


@router.get("/policy/current")
def read_candidate_enrollment_policy(
    context: TenantAuthorizationContext = Depends(_READER),
) -> dict[str, Any]:
    """Read only the current approved tenant enrollment policy."""
    tenant = context.tenant_id
    def query(db, enrollment, policy, tx):
        current = policy.current(tenant_id=tenant, session=tx)
        return {
            "tenant_id": tenant, "revision": current["revision"],
            "max_validity_days": current["max_validity_days"],
            "policy_valid_until": current["policy_valid_until"],
            "approved_by_principal_id": current["approved_by_principal_id"],
        }
    return _transaction(query, mutate=False)


# ARTIFACT: tools/eos/api/candidate_enrollment_router.py
# VERSION: v1.0.0-CANDIDATE-ENROLLMENT-HTTP
# AUTHORITY BOUNDARY: HR maker/checker, current issuer proof and policy required; no account creation.
# TENANT POSTURE: Every source, proof, policy and registry operation uses the authenticated tenant.
# FAIL-CLOSED POSTURE: Missing profile, principal, trust, accreditation or active policy denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
