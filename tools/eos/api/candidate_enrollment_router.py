"""TITLE: WILSY EOS authenticated candidate enrollment and policy HTTP authority.
VERSION: v1.2.0-CURRENT-PROFILE-ENROLLMENT-STALE
 * CHANGELOG: v1.2.0-CURRENT-PROFILE-ENROLLMENT-STALE Marks enrollment bound to a superseded candidate profile stale and excludes it from actionable My Work projections.
CHANGELOG: v1.1.0-ENROLLMENT-WORKFLOW Reconciles the scoped access request, immutable review receipt and durable activation event for People and My Work.
AUTHORITY: Exact-tenant HR maker/checker plus independently trusted issuer proof.
EPITOME: Wire candidate profile, global principal, external identity issuer,
    tenant enrollment policy and CandidateEnrollmentRegistry in one snapshot.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/candidate_enrollment_router.py
COLLABORATION / OWNERSHIP: Hiring lifecycle, Global Principal IAM, candidate portal and accredited identity issuer.
CERTIFICATION / UPDATE DATE: 2026-12-15.
CHANGELOG: v1.1.0-ENROLLMENT-WORKFLOW uses class-declared collection constants and code-bearing conflicts so live proposal and decision paths remain runtime and type safe.
HISTORICAL CHANGELOG: v1.0.0 mounts authenticated candidate enrollment proposal, decision, renewal, revocation and tenant policy maker/checker commands; no browser-supplied principal or digest is authoritative.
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
from hashlib import sha3_512
import json
from tools.eos.saas.hr.candidate_portal_access_registry import COLLECTION as REQUESTS, EVENT_COLLECTION as REQUEST_EVENTS, SCHEMA
from tools.eos.saas.hr.interview_session_registry import COLLECTION as INTERVIEWS
from tools.eos.saas.hr.hiring_lifecycle_registry import CANDIDATE_COLLECTION
from tools.eos.saas.hr.candidate_activation_delivery_outbox import COLLECTION as OUTBOX, EVENTS as ACTIVATION_EVENTS
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization, TenantAuthorizationContext, OptionalTenantAuthorization,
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
    candidate_subject_binding,
    verify_candidate_enrollment_identity_attestation,
)
from tools.eos.workforce.service.identity_issuer_accreditation_currentness import (
    require_current_identity_issuer_accreditation,
    IdentityIssuerAccreditationDenied,
)

VERSION = "v1.2.0-CURRENT-PROFILE-ENROLLMENT-STALE"
router = APIRouter(prefix="/hr/candidate-enrollments", tags=["Candidate Enrollment"])

_MAKER = RequireTenantAuthorization(
    "hr:hiring_candidate:create", "hr_hiring_candidate_create",
    platform_employer_permission_id="platform_employer:hiring_candidate:create",
    platform_employer_operation="platform_employer_hiring_candidate_create",
)
_CHECKER = RequireTenantAuthorization(
    "hr:organization:decide", "hr_organization_decide",
    platform_employer_permission_id="platform_employer:organization:decide",
    platform_employer_operation="platform_employer_organization_decide",
)
_READER = RequireTenantAuthorization(
    "hr:hiring_candidate:read", "hr_hiring_candidate_read",
    platform_employer_permission_id="platform_employer:hiring_candidate:read",
    platform_employer_operation="platform_employer_hiring_candidate_read",
)


def _optional(required: RequireTenantAuthorization) -> OptionalTenantAuthorization:
    return OptionalTenantAuthorization(required.permission_id, required.operation,
        platform_employer_permission_id=required.platform_employer_permission_id,
        platform_employer_operation=required.platform_employer_operation)


MAY_PROPOSE = _optional(_MAKER)
MAY_DECIDE = _optional(_CHECKER)
MAY_READ_PROFILE = OptionalTenantAuthorization(
    "hr:hiring_candidate:profile_read", "hr_hiring_candidate_profile_read",
    platform_employer_permission_id="platform_employer:hiring_candidate:profile_read",
    platform_employer_operation="platform_employer_hiring_candidate_profile_read",
)


class StrictModel(BaseModel):
    """Reject unknown authority, subject and trace fields in command bodies."""
    model_config = ConfigDict(extra="forbid")


class IdentityProof(StrictModel):
    """Signed claim from an independently approved identity issuer."""
    attestation: dict[str, Any]
    signature_base64: str = Field(min_length=80, max_length=128)


class EnrollmentProposal(StrictModel):
    """Issuer proof only. The authenticated session supplies the maker."""
    proof: IdentityProof


class EnrollmentDecision(StrictModel):
    """Exact pending revision with a reason and fresh proof for approval."""
    expected_revision: int = Field(strict=True, ge=1)
    decision: Literal["APPROVE", "REJECT"]
    reason: str = Field(min_length=12, max_length=1000)
    valid_until: datetime | None = None
    proof: IdentityProof | None = None


class EnrollmentRenewal(StrictModel):
    """Renew a current subject against signed proof and the tenant validity ceiling."""
    expected_revision: int = Field(strict=True, ge=2)
    valid_until: datetime
    proof: IdentityProof


class EnrollmentRevocation(StrictModel):
    """Revoke only a current revision with an auditable reason."""
    expected_revision: int = Field(strict=True, ge=1)
    reason: str = Field(min_length=12, max_length=1000)


class PolicyProposal(StrictModel):
    """Tenant validity window awaiting independent review."""
    max_validity_days: int = Field(strict=True, ge=1, le=3650)
    valid_from: datetime
    valid_until: datetime
    reason: str = Field(min_length=12, max_length=1000)
    expected_revision: int | None = Field(default=None, strict=True, ge=1)


class PolicyDecision(StrictModel):
    """Separate checker decision on the pending validity revision."""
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
    if (not isinstance(principal_id, str) or not principal_id
            or not isinstance(issuer_id, str) or not issuer_id
            or not isinstance(key_id, str) or not key_id):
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
                expected_revision=body.expected_revision, reason=body.reason, session=tx,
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
            reason=body.reason, session=tx,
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


def _workflow(db, tx, tenant, actor, candidate, maker, checker, profile):
    """Read contact-free current status and reconcile the exact immutable event."""
    scope = {"tenant_id":tenant, "candidate_id":candidate}
    row = db[CandidateEnrollmentRegistry.COLLECTION].find_one(scope, session=tx)
    result = {**scope, "step":"PROPOSAL", "authorized":maker, "revision":0, "receipt":None}
    if row is None:
        return result
    revision = row["revision"]
    candidate_source = db[CANDIDATE_COLLECTION].find_one(scope, session=tx)
    if not isinstance(candidate_source, dict) or not isinstance(candidate_source.get("candidate_profile_reference"), str):
        raise HTTPException(503, "CANDIDATE_ENROLLMENT_CANDIDATE_SOURCE_INVALID")
    current_subject = candidate_subject_binding(
        tenant_id=tenant, candidate_id=candidate,
        candidate_profile_reference=candidate_source["candidate_profile_reference"],
    )
    subject = {**scope, "principal_id":row["principal_id"]}
    event = db[CandidateEnrollmentRegistry.EVENTS].find_one({**subject, "revision":revision}, session=tx)
    if not event or row.get("role") != "CANDIDATE" or any(
        event.get(key) != row.get(key) for key in ("state","approval_state","subject_binding_sha3_512","enrollment_evidence_sha3_512")
    ):
        raise HTTPException(503,"CANDIDATE_ENROLLMENT_RECEIPT_MISMATCH")
    expected_actor = {"PROPOSE":"enrolled_by_principal_id","APPROVE":"approved_by_principal_id",
        "REJECT":"rejected_by_principal_id","REVOKE":"revoked_by_principal_id","RENEW":"renewed_by_principal_id"}
    actor_field = expected_actor.get(event.get("action"))
    if not actor_field or not row.get(actor_field) or event.get("actor_principal_id") != row[actor_field]:
        raise HTTPException(503,"CANDIDATE_ENROLLMENT_AUDIT_ACTOR_MISMATCH")
    payload = {k:v for k,v in event.items() if k not in {"_id","fingerprint","occurred_at"}}
    if sha3_512(json.dumps(payload,sort_keys=True,separators=(",",":")).encode()).hexdigest()!=event.get("fingerprint"):
        raise HTTPException(503,"CANDIDATE_ENROLLMENT_RECEIPT_INVALID")
    result.update(revision=revision, receipt={"action":event["action"], "revision":revision,
        "occurred_at":event["occurred_at"], "fingerprint":event["fingerprint"]}, authorized=False)
    if row.get("subject_binding_sha3_512") != current_subject:
        result.update(step="STALE", stale_reason="CANDIDATE_PROFILE_REBOUND")
        return result
    if row["state"]=="PENDING" and row["approval_state"]=="PENDING":
        result.update(step="REVIEW",authorized=checker and actor not in (row["principal_id"],row["enrolled_by_principal_id"]))
    elif row["state"] in ("REJECTED","REVOKED"):
        result.update(step=row["state"])
    elif row["state"]=="ACTIVE" and row["approval_state"]=="APPROVED" and not row.get("revoked_at"):
        now = datetime.now(timezone.utc)
        if not row["valid_from"].replace(tzinfo=timezone.utc)<=now<row["valid_until"].replace(tzinfo=timezone.utc):
            result.update(step="EXPIRED")
        elif db[ACTIVATION_EVENTS].find_one({**subject,"event_id":"ACTIVATED:"+candidate,
            "kind":"CANDIDATE_ACTIVATED"},session=tx):
            result.update(step="ACTIVATED")
        elif outbox := db[OUTBOX].find_one({**subject,"state":{"$in":["PENDING_DISPATCH","IN_FLIGHT","PROVIDER_ACCEPTED"]},
                                   "expires_at":{"$gt":now}}, session=tx):
            if not db[ACTIVATION_EVENTS].find_one({**subject,"kind":"ACTIVATION_INTENT_ENCRYPTED",
                "event_id":outbox["outbox_id"],"challenge_digest":outbox["challenge_digest"]}, session=tx):
                raise HTTPException(503,"CANDIDATE_ACTIVATION_INTENT_UNVERIFIED")
            result.update(step="ACTIVATION",outbox_id=outbox["outbox_id"])
        else:
            result.update(step="PROVISION",authorized=maker and profile and actor!=row["approved_by_principal_id"])
    else:
        raise HTTPException(503,"CANDIDATE_ENROLLMENT_STATE_INVALID")
    return result


@router.get("/candidates/{candidate_id}/workflow")
def enrollment_workflow(candidate_id:str, context:TenantAuthorizationContext=Depends(_READER),
                        maker:TenantAuthorizationContext|None=Depends(MAY_PROPOSE),
                        checker:TenantAuthorizationContext|None=Depends(MAY_DECIDE),
                        profile:TenantAuthorizationContext|None=Depends(MAY_READ_PROFILE)):
    """Project a tenant-authorized next action. Each command independently reauthorizes."""
    tenant, actor=context.tenant_id, context.identity.identity_id
    for grant in (maker,checker,profile):
        if grant and (grant.tenant_id!=tenant or grant.identity.identity_id!=actor):
            raise HTTPException(403,"CANDIDATE_ENROLLMENT_CONTEXT_MISMATCH")
    def query(db, enrollment, policy, tx):
        if not db[CANDIDATE_COLLECTION].find_one({"tenant_id":tenant,"candidate_id":candidate_id}, {"_id":1},session=tx):
            raise HTTPException(404,"CANDIDATE_ENROLLMENT_CANDIDATE_NOT_FOUND")
        return _workflow(db,tx,tenant,actor,candidate_id,bool(maker),bool(checker),bool(profile))
    return _transaction(query,mutate=False)


def project_enrollment_work(tenant, actor, *, maker, checker, profile):
    """Project only current, audited access requests. A reschedule invalidates the prior request."""
    def query(db, enrollment, policy, tx):
        items = []
        seen = set()
        requests = db[REQUESTS].find({"tenant_id":tenant,"schema":SCHEMA,"status":"REQUESTED"},session=tx)
        for request in requests:
            candidate = request["candidate_id"]
            if candidate in seen:
                continue
            scope = {"tenant_id":tenant,"candidate_id":candidate}
            interview = db[INTERVIEWS].find_one({**scope,"interview_id":request["interview_id"],
                "status":"SCHEDULED","revision":request["interview_revision"],
                "created_by_principal_id":request["actor_principal_id"]},session=tx)
            if not interview:
                continue
            source = db[CANDIDATE_COLLECTION].find_one({**scope,"stage":"INTERVIEW",
                "requisition_id":interview["requisition_id"],"revision":interview["candidate_revision"]},session=tx)
            if not source:
                continue
            binding = {**scope,"interview_id":interview["interview_id"],"interview_revision":interview["revision"],
                "candidate_profile_reference":source["candidate_profile_reference"],
                "candidate_revision":source["revision"],"requisition_id":source["requisition_id"]}
            fingerprint = sha3_512(json.dumps(binding,sort_keys=True,separators=(",",":")).encode()).hexdigest()
            request_payload = {key:request[key] for key in ("tenant_id","candidate_id","interview_id",
                "interview_revision","actor_principal_id","source_fingerprint")}
            command_digest = sha3_512(json.dumps(request_payload,sort_keys=True,separators=(",",":")).encode()).hexdigest()
            if fingerprint!=request["source_fingerprint"] or command_digest!=request["fingerprint"]:
                raise HTTPException(503,"CANDIDATE_ACCESS_REQUEST_PROOF_INVALID")
            if not db[REQUEST_EVENTS].find_one({
                "tenant_id":tenant,"request_id":request["request_id"],"action":"REQUEST",
                "actor_principal_id":request["actor_principal_id"],"fingerprint":request["fingerprint"]},session=tx):
                raise HTTPException(503,"CANDIDATE_ACCESS_REQUEST_PROOF_INVALID")
            seen.add(candidate)
            workflow=_workflow(db,tx,tenant,actor,candidate,maker,checker,profile)
            if not workflow["authorized"]:
                continue
            step=workflow["step"]
            # The old enrollment is explicitly stale after profile recovery.
            # Do not project a non-actionable identity into My Work as if it
            # were a current proposal/review/provision task.
            if step == "STALE":
                continue
            title={"PROPOSAL":"Prepare candidate identity enrollment","REVIEW":"Review candidate identity enrollment",
                   "PROVISION":"Prepare secure candidate activation"}[step]
            work_id=f"CANDIDATE_ENROLLMENT:{step}:{candidate}"
            revision=workflow["revision"] or interview["revision"]
            items.append({"tenant_id":tenant,"work_item_id":work_id,"title":title,"status":"OPEN",
                "priority":"HIGH","kind":"HR_CANDIDATE_ENROLLMENT","revision":revision,"owner_principal_id":actor,
                "audience_evidence":{"tenant_id":tenant,"source":"HR","record_id":work_id,"source_revision":revision,
                "audience":"OPERATING","evidence_ref":request["request_id"]+":"+str(revision),
                "source_verified":True,"critical_gate":False,"critical_gate_evidence_ref":None}})
        return {"tenant_id":tenant,"items":items}
    return _transaction(query,mutate=False)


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
# VERSION: v1.2.0-CURRENT-PROFILE-ENROLLMENT-STALE
# AUTHORITY BOUNDARY: HR maker/checker, current issuer proof and policy required; no account creation.
# TENANT POSTURE: Every source, proof, policy and registry operation uses the authenticated tenant.
# FAIL-CLOSED POSTURE: Missing profile, principal, trust, accreditation or active policy denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
