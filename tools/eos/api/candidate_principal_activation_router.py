"""TITLE: WILSY EOS candidate principal activation HTTP boundary.
VERSION: v1.2.0-CANDIDATE-IAM-TRANSITION-READBACK
AUTHORITY: Employer-governed suspended principal provisioning and candidate proof-of-possession activation.
EPITOME: Provision from approved enrollment, then require activation token, candidate password and KMS-backed MFA before principal/membership activation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/candidate_principal_activation_router.py
COLLABORATION / OWNERSHIP: WILSY EOS HR lifecycle, candidate identity, IAM and security owners.
CERTIFICATION / UPDATE DATE: 2026-12-23.
CHANGELOG: v1.2.0-CANDIDATE-IAM-TRANSITION-READBACK reads back suspended principal/membership after provisioning and the credential plus pending MFA challenge after setup, in addition to active IAM readback after confirmation.
CHANGELOG: v1.1.0 verifies canonical principal and tenant-membership readback inside the activation transaction before returning ACTIVE.
CHANGELOG: v1.0.0 adds authenticated principal provisioning and candidate self-service password/MFA activation using the encrypted activation outbox.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No raw password, TOTP secret or activation token is persisted; MFA secret is KMS-enveloped.
TENANT BOUNDARY: Exact WILSY employer tenant, candidate, principal and protected profile.
AUTHORITY BOUNDARY: Employer can provision only after approved enrollment; candidate self-activation requires one-use token and confirmed MFA.
TRANSACTION BOUNDARY: Caller-owned majority snapshot transactions; external password blocklist preflight is outside Mongo transactions.
FINANCIAL AUTHORITY BOUNDARY: No payroll, compensation, banking or payment authority.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from __future__ import annotations
from datetime import datetime, timezone
from hashlib import sha3_512
from typing import Any
import os

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, StrictInt
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import RequireTenantAuthorization, TenantAuthorizationContext
from tools.eos.api.candidate_enrollment_router import (
    IdentityProof, _candidate_source, _verified_proof,
)
from tools.eos.api.hiring_lifecycle_router import _profile_registry
from tools.eos.kernel.db import get_client, get_database
from tools.eos.auth.principal_initial_status_authority import verify_principal_initial_status_authority, PrincipalInitialStatusAuthorityError
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.principal_authority_repository import PrincipalAuthorityRepository
from tools.eos.auth.principal_credential import PrincipalCredential, normalize_principal_email
from tools.eos.auth.principal_credential_repository import PrincipalCredentialRepository, PrincipalCredentialNotFoundError
from tools.eos.auth.tenant_membership_repository import TenantMembershipRepository
from tools.eos.auth.tenant_membership import TenantMembershipStatus
from tools.eos.auth.candidate_principal_activation import (
    CHALLENGE_COLLECTION, CandidatePrincipalActivationError,
    ensure_activation_challenge_indexes, provision_candidate_principal,
    issue_candidate_activation_challenge, activate_candidate_principal,
)
from tools.eos.auth.global_principal_mfa_enrollment_service import (
    CHALLENGE_COLLECTION as MFA_CHALLENGE_COLLECTION,
    GlobalPrincipalMfaEnrollmentService, GlobalPrincipalMfaEnrollmentError,
)
from tools.eos.auth.global_principal_mfa_kms_envelope import (
    AwsKmsGlobalMfaEnvelope, GlobalMfaKeyManagementError,
)
from tools.eos.saas.auth.auth_registry import AuthRegistry
from tools.eos.saas.auth.password_policy import validate_password, PasswordPolicyViolation
from tools.eos.saas.auth.password_blocklist import PwnedPasswordBlocklistChecker, PasswordBlocklistProviderError
from tools.eos.saas.hr.candidate_enrollment_registry import CandidateEnrollmentRegistry
from tools.eos.saas.hr.candidate_capacity_registry import CandidateCapacityRegistry, CandidateCapacityError
from tools.eos.saas.hr.candidate_activation_delivery_outbox import (
    CandidateActivationDeliveryOutbox, CandidateActivationOutboxError,
)
from tools.eos.saas.hr.candidate_activation_notice_authority import (
    AUTHORIZATION_COLLECTION, SENDER_POLICY_COLLECTION,
    CandidateActivationNoticeAuthorityRegistry, CandidateActivationNoticeAuthorityError,
)

router=APIRouter(prefix="/hr/candidate-principal-activation",tags=["Candidate Principal Activation"])
_PROVISION=RequireTenantAuthorization(
    "hr:hiring_candidate:create","hr_hiring_candidate_create",
    platform_employer_permission_id="platform_employer:hiring_candidate:create",
    platform_employer_operation="platform_employer_hiring_candidate_create",
)
_PROFILE_READER=RequireTenantAuthorization(
    "hr:hiring_candidate:profile_read","hr_hiring_candidate_profile_read",
    platform_employer_permission_id="platform_employer:hiring_candidate:profile_read",
    platform_employer_operation="platform_employer_hiring_candidate_profile_read",
)

class ProvisionRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    proof:IdentityProof
    activation_notice_authorization_id:str=Field(min_length=3,max_length=180)
    activation_notice_authorization_version:StrictInt=Field(ge=1)
    activation_sender_policy_id:str=Field(min_length=3,max_length=180)
    activation_sender_policy_version:StrictInt=Field(ge=1)

class MfaSetupRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    activation_token:str=Field(min_length=40,max_length=128)
    password:str|None=Field(default=None,min_length=12,max_length=256)

class MfaConfirmRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    activation_token:str=Field(min_length=40,max_length=128)
    mfa_challenge_token:str=Field(min_length=40,max_length=128)
    code:str=Field(pattern=r"^\d{6}$")

def _activation_transaction(callback:Any)->Any:
    client,db=get_client(),get_database()
    if client is None or db is None:
        raise HTTPException(status_code=503,detail="CANDIDATE_ACTIVATION_DATABASE_UNAVAILABLE")
    try:
        enrollment=CandidateEnrollmentRegistry(db[CandidateEnrollmentRegistry.COLLECTION],db[CandidateEnrollmentRegistry.EVENTS])
        CandidateEnrollmentRegistry.ensure_indexes(db[CandidateEnrollmentRegistry.COLLECTION],db[CandidateEnrollmentRegistry.EVENTS])
        PrincipalAuthorityRepository.ensure_indexes(db["principal_authorities"])
        PrincipalCredentialRepository.ensure_indexes(db["principal_credentials"])
        TenantMembershipRepository.ensure_indexes(db["tenant_memberships"])
        CandidateCapacityRegistry.ensure_indexes(db["hr_candidate_capacity_policies"],
            db["hr_candidate_capacity_reservations"],db["hr_candidate_capacity_events"])
        ensure_activation_challenge_indexes(db[CHALLENGE_COLLECTION])
        CandidateActivationDeliveryOutbox.ensure_indexes(
            db[CandidateActivationDeliveryOutbox.COLLECTION],db[CandidateActivationDeliveryOutbox.EVENTS])
        GlobalPrincipalMfaEnrollmentService.ensure_indexes(db[MFA_CHALLENGE_COLLECTION])
        CandidateActivationNoticeAuthorityRegistry.ensure_indexes(
            db[AUTHORIZATION_COLLECTION],db[SENDER_POLICY_COLLECTION])
        with client.start_session() as session:
            return session.with_transaction(
                lambda tx:callback(db,enrollment,tx),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority",j=True),
                read_preference=ReadPreference.PRIMARY)
    except HTTPException: raise
    except (CandidatePrincipalActivationError,CandidateCapacityError,CandidateActivationOutboxError,
            CandidateActivationNoticeAuthorityError,GlobalPrincipalMfaEnrollmentError) as error:
        code=getattr(error,"code",str(error))
        raise HTTPException(status_code=409 if "CONFLICT" in code or "ALREADY" in code else 422,detail=code) from error
    except Exception as error:
        raise HTTPException(status_code=503,detail="CANDIDATE_ACTIVATION_SOURCE_UNAVAILABLE") from error

def _mfa_kms()->AwsKmsGlobalMfaEnvelope:
    try:
        kms=AwsKmsGlobalMfaEnvelope.from_environment()
        if kms is None:
            raise GlobalMfaKeyManagementError("GLOBAL_MFA_KMS_CONFIGURATION_REQUIRED")
        kms.validate_access()
        return kms
    except GlobalMfaKeyManagementError as error:
        raise HTTPException(status_code=503,detail=error.args[0]) from error
    except Exception as error:
        raise HTTPException(status_code=503,detail="GLOBAL_MFA_KMS_UNAVAILABLE") from error

def _activation_challenge(db:Any,*,candidate_id:str,token:str,session:Any)->dict[str,Any]:
    digest=sha3_512(token.encode("utf-8")).hexdigest()
    row=db[CHALLENGE_COLLECTION].find_one({
        "candidate_id":candidate_id,"challenge_digest":digest,"status":"PENDING",
        "expires_at":{"$gt":datetime.now(timezone.utc)}},session=session)
    if not isinstance(row,dict):
        raise HTTPException(status_code=404,detail="CANDIDATE_ACTIVATION_CHALLENGE_INVALID_OR_EXPIRED")
    return row

@router.post("/candidates/{candidate_id}/provision",status_code=201)
def provision_principal(candidate_id:str,body:ProvisionRequest,
    context:TenantAuthorizationContext=Depends(_PROVISION),
    profile_context:TenantAuthorizationContext=Depends(_PROFILE_READER))->dict[str,Any]:
    """Provision only from an approved enrollment; credential creation is deferred to the candidate."""
    if (context.tenant_id!=profile_context.tenant_id
        or context.identity.identity_id!=profile_context.identity.identity_id):
        raise HTTPException(status_code=403,detail="CANDIDATE_PROVISIONING_AUTHORITY_CONTEXT_MISMATCH")
    tenant,actor=context.tenant_id,context.identity.identity_id
    def command(db,enrollment_registry,tx):
        proof=_verified_proof(db,tenant=tenant,candidate_id=candidate_id,
            proof=body.proof,actor_id=actor,session=tx,require_active_principal=False)
        candidate=_candidate_source(db,tenant=tenant,candidate_id=candidate_id,session=tx)
        profile=_profile_registry(db,initialize_indexes=False).read_profile(
            tenant_id=tenant,profile_reference=candidate.candidate_profile_reference,
            expected_requisition_id=candidate.requisition_id,session=tx)
        email=normalize_principal_email(profile.get("contact_email"))
        principal_id=proof["candidate_principal_id"]
        notice_authority=CandidateActivationNoticeAuthorityRegistry(
            db[AUTHORIZATION_COLLECTION],db[SENDER_POLICY_COLLECTION]).resolve(
                tenant_id=tenant,candidate_id=candidate_id,principal_id=principal_id,
                profile_reference=candidate.candidate_profile_reference,recipient_email=email,
                authorization_id=body.activation_notice_authorization_id,
                authorization_version=body.activation_notice_authorization_version,
                sender_policy_id=body.activation_sender_policy_id,
                sender_policy_version=body.activation_sender_policy_version,
                now=datetime.now(timezone.utc),session=tx)
        evidence={
            "tenant_id":tenant,"candidate_id":candidate_id,
            "candidate_principal_id":principal_id,
            "subject_binding_sha3_512":proof["subject_binding_sha3_512"],
            "enrollment_evidence_sha3_512":proof["enrollment_evidence_sha3_512"],
        }
        try:
            initial=verify_principal_initial_status_authority(
                principal_id=principal_id,target_status=PrincipalStatus.SUSPENDED)
        except PrincipalInitialStatusAuthorityError as error:
            raise HTTPException(status_code=409,detail=error.code) from error
        capacity=CandidateCapacityRegistry(db["hr_candidate_capacity_policies"],
            db["hr_candidate_capacity_reservations"],db["hr_candidate_capacity_events"])
        outbox=CandidateActivationDeliveryOutbox(
            db[CandidateActivationDeliveryOutbox.COLLECTION],
            db[CandidateActivationDeliveryOutbox.EVENTS])
        receipt=provision_candidate_principal(
            tenant_id=tenant,candidate_id=candidate_id,principal_id=principal_id,
            actor_principal_id=actor,normalized_email=email,password_hash=None,
            verified_identity=evidence,initial_status_evidence=initial,
            enrollment_registry=enrollment_registry,capacity_authority=capacity,
            principal_collection=db["principal_authorities"],
            credential_collection=db["principal_credentials"],
            membership_collection=db["tenant_memberships"],session=tx)
        principal_authority=PrincipalAuthorityRepository.get(
            principal_id,db["principal_authorities"],session=tx)
        membership_authority=TenantMembershipRepository.resolve(
            principal_id,tenant,db["tenant_memberships"],session=tx)
        if (principal_authority.status is not PrincipalStatus.SUSPENDED
            or membership_authority.status is not TenantMembershipStatus.SUSPENDED
            or receipt.principal_status != PrincipalStatus.SUSPENDED.value
            or receipt.membership_status != TenantMembershipStatus.SUSPENDED.value):
            raise HTTPException(status_code=409,detail="CANDIDATE_IAM_PROVISIONING_READBACK_MISMATCH")
        try:
            PrincipalCredentialRepository.get_by_principal(
                principal_id,db["principal_credentials"],session=tx)
        except PrincipalCredentialNotFoundError:
            pass
        else:
            raise HTTPException(status_code=409,detail="CANDIDATE_CREDENTIAL_PREMATURELY_PROVISIONED")
        challenge=issue_candidate_activation_challenge(
            tenant_id=tenant,candidate_id=candidate_id,principal_id=principal_id,
            actor_principal_id=actor,enrollment_registry=enrollment_registry,
            principal_collection=db["principal_authorities"],
            credential_collection=db["principal_credentials"],
            membership_collection=db["tenant_memberships"],
            challenge_collection=db[CHALLENGE_COLLECTION],
            activation_outbox=outbox,notice_authority=notice_authority,
            recipient_email=email,session=tx)
        return {"candidate_id":candidate_id,"principal_id":principal_id,
            "principal_status":receipt.principal_status,"membership_status":receipt.membership_status,
            "activation_outbox_id":challenge.delivery_outbox_id,
            "activation_expires_at":challenge.expires_at.isoformat(),
            "activation_delivery":"PENDING_ENCRYPTED_OUTBOX"}
    return _activation_transaction(command)

@router.post("/candidates/{candidate_id}/mfa-setup")
def begin_mfa_setup(candidate_id:str,body:MfaSetupRequest)->dict[str,Any]:
    """Candidate redeems activation proof, sets a password once, and receives a KMS-backed TOTP setup."""
    # Password intelligence is a preflight outside the Mongo transaction.
    client,db=get_client(),get_database()
    if client is None or db is None: raise HTTPException(status_code=503,detail="CANDIDATE_ACTIVATION_DATABASE_UNAVAILABLE")
    try:
        with client.start_session() as session:
            preflight=session.with_transaction(lambda tx:_activation_preflight(db,candidate_id,body.activation_token,tx),
                read_concern=ReadConcern("snapshot"),write_concern=WriteConcern(w="majority",j=True),
                read_preference=ReadPreference.PRIMARY)
    except HTTPException: raise
    except Exception as error: raise HTTPException(status_code=503,detail="CANDIDATE_ACTIVATION_PREFLIGHT_UNAVAILABLE") from error
    kms=_mfa_kms()
    password_hash=None
    if preflight["credential_exists"] is False:
        if body.password is None: raise HTTPException(status_code=422,detail="CANDIDATE_PASSWORD_REQUIRED")
        try:
            validate_password(body.password,checker=PwnedPasswordBlocklistChecker(),
                context_terms=(candidate_id,preflight["principal_id"],preflight["normalized_email"]))
            password_hash=AuthRegistry().hash_password(body.password)
        except PasswordPolicyViolation as error:
            raise HTTPException(status_code=422,detail=error.code.value) from error
        except PasswordBlocklistProviderError as error:
            raise HTTPException(status_code=503,detail=error.code.value) from error
        except Exception as error:
            raise HTTPException(status_code=503,detail="CANDIDATE_PASSWORD_POLICY_UNAVAILABLE") from error
    elif body.password is not None:
        raise HTTPException(status_code=409,detail="CANDIDATE_PASSWORD_ALREADY_SET")
    def command(db,enrollment_registry,tx):
        challenge=_activation_challenge(db,candidate_id=candidate_id,token=body.activation_token,session=tx)
        tenant,principal=challenge["tenant_id"],challenge["principal_id"]
        enrollment=db[CandidateEnrollmentRegistry.COLLECTION].find_one({
            "tenant_id":tenant,"candidate_id":candidate_id,"principal_id":principal,
            "role":"CANDIDATE","state":"ACTIVE","approval_state":"APPROVED",
            "revoked_at":None,"valid_until":{"$gt":datetime.now(timezone.utc)}},session=tx)
        if not isinstance(enrollment,dict): raise HTTPException(status_code=409,detail="CANDIDATE_ENROLLMENT_NOT_CURRENT")
        current=PrincipalAuthorityRepository.get(principal,db["principal_authorities"],session=tx)
        membership=TenantMembershipRepository.resolve(principal,tenant,db["tenant_memberships"],session=tx)
        if current.status is not PrincipalStatus.SUSPENDED or membership.status is not TenantMembershipStatus.SUSPENDED:
            raise HTTPException(status_code=409,detail="CANDIDATE_PRINCIPAL_NOT_SUSPENDED")
        profile_candidate=_candidate_source(db,tenant=tenant,candidate_id=candidate_id,session=tx)
        profile=_profile_registry(db,initialize_indexes=False).read_profile(
            tenant_id=tenant,profile_reference=profile_candidate.candidate_profile_reference,
            expected_requisition_id=profile_candidate.requisition_id,session=tx)
        email=normalize_principal_email(profile.get("contact_email"))
        try:
            credential=PrincipalCredentialRepository.get_by_principal(principal,db["principal_credentials"],session=tx)
        except PrincipalCredentialNotFoundError:
            if password_hash is None: raise HTTPException(status_code=422,detail="CANDIDATE_PASSWORD_REQUIRED")
            credential=PrincipalCredential(principal,email,password_hash,0,False)
            PrincipalCredentialRepository.insert(credential,db["principal_credentials"],session=tx)
        if credential.normalized_email!=email or credential.mfa_enabled is not False:
            raise HTTPException(status_code=409,detail="CANDIDATE_CREDENTIAL_STATE_MISMATCH")
        service=GlobalPrincipalMfaEnrollmentService(kms=kms,
            challenge_collection=db[MFA_CHALLENGE_COLLECTION],
            factor_collection=db["global_principal_mfa_factors"],
            legacy_factor_collection=db["otp_secrets"],
            credential_collection=db["principal_credentials"])
        receipt=service.issue(principal_id=principal,credential_revision=credential.credential_revision,session=tx)
        credential_readback=PrincipalCredentialRepository.get_by_principal(
            principal,db["principal_credentials"],session=tx)
        challenge_digest=sha3_512(receipt.challenge_token.encode("utf-8")).hexdigest()
        mfa_challenge=db[MFA_CHALLENGE_COLLECTION].find_one({
            "purpose":"GLOBAL_MFA_ENROLLMENT","principal_id":principal,
            "credential_revision":receipt.credential_revision,
            "challenge_digest":challenge_digest,"status":"PENDING",
            "expires_at":{"$gt":datetime.now(timezone.utc)}},session=tx)
        if (credential_readback.normalized_email != email
            or credential_readback.mfa_enabled is not False
            or credential_readback.credential_revision != receipt.credential_revision
            or not isinstance(mfa_challenge,dict)):
            raise HTTPException(status_code=409,detail="CANDIDATE_MFA_SETUP_READBACK_MISMATCH")
        return {"principal_id":principal,"provisioning_uri":receipt.provisioning_uri,
            "secret":receipt.secret,"mfa_challenge_token":receipt.challenge_token,
            "expires_at":receipt.expires_at.isoformat()}
    return _activation_transaction(command)

def _activation_preflight(db:Any,candidate_id:str,token:str,session:Any)->dict[str,Any]:
    challenge=_activation_challenge(db,candidate_id=candidate_id,token=token,session=session)
    tenant,principal=challenge["tenant_id"],challenge["principal_id"]
    candidate=_candidate_source(db,tenant=tenant,candidate_id=candidate_id,session=session)
    profile=_profile_registry(db,initialize_indexes=False).read_profile(
        tenant_id=tenant,profile_reference=candidate.candidate_profile_reference,
        expected_requisition_id=candidate.requisition_id,session=session)
    try: credential=PrincipalCredentialRepository.get_by_principal(principal,db["principal_credentials"],session=session)
    except PrincipalCredentialNotFoundError: credential=None
    return {"tenant_id":tenant,"principal_id":principal,
        "normalized_email":normalize_principal_email(profile.get("contact_email")),
        "credential_exists":credential is not None,
        "mfa_enabled":credential.mfa_enabled if credential else False}

@router.post("/candidates/{candidate_id}/mfa-confirm")
def confirm_mfa_and_activate(candidate_id:str,body:MfaConfirmRequest)->dict[str,Any]:
    """Confirm TOTP and atomically consume activation proof with principal/membership CAS."""
    # Reject an invalid/expired bearer before contacting KMS.
    client,db=get_client(),get_database()
    if client is None or db is None: raise HTTPException(status_code=503,detail="CANDIDATE_ACTIVATION_DATABASE_UNAVAILABLE")
    try:
        with client.start_session() as session:
            session.with_transaction(lambda tx:_activation_challenge(db,candidate_id=candidate_id,
                token=body.activation_token,session=tx),read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority",j=True),read_preference=ReadPreference.PRIMARY)
    except HTTPException: raise
    except Exception as error: raise HTTPException(status_code=503,detail="CANDIDATE_ACTIVATION_PREFLIGHT_UNAVAILABLE") from error
    kms=_mfa_kms()
    def command(db,enrollment_registry,tx):
        challenge=_activation_challenge(db,candidate_id=candidate_id,token=body.activation_token,session=tx)
        tenant,principal=challenge["tenant_id"],challenge["principal_id"]
        service=GlobalPrincipalMfaEnrollmentService(kms=kms,
            challenge_collection=db[MFA_CHALLENGE_COLLECTION],
            factor_collection=db["global_principal_mfa_factors"],
            legacy_factor_collection=db["otp_secrets"],
            credential_collection=db["principal_credentials"])
        service.confirm(challenge_token=body.mfa_challenge_token,code=body.code,session=tx)
        receipt=activate_candidate_principal(
            tenant_id=tenant,candidate_id=candidate_id,principal_id=principal,
            actor_principal_id=principal,challenge_token=body.activation_token,
            enrollment_registry=enrollment_registry,
            principal_collection=db["principal_authorities"],
            credential_collection=db["principal_credentials"],
            membership_collection=db["tenant_memberships"],
            challenge_collection=db[CHALLENGE_COLLECTION],session=tx)
        # Read back both canonical IAM authorities in the same transaction.
        # A command receipt alone is not sufficient to project ACTIVE.
        principal_authority=PrincipalAuthorityRepository.get(
            principal,db["principal_authorities"],session=tx)
        membership_authority=TenantMembershipRepository.resolve(
            principal,tenant,db["tenant_memberships"],session=tx)
        if (principal_authority.status is not PrincipalStatus.ACTIVE
            or membership_authority.status is not TenantMembershipStatus.ACTIVE
            or principal_authority.revision != receipt.principal_revision
            or membership_authority.revision != receipt.membership_revision):
            raise HTTPException(status_code=409,detail="CANDIDATE_IAM_ACTIVATION_READBACK_MISMATCH")
        return {"candidate_id":candidate_id,"principal_id":principal,
            "principal_status":principal_authority.status.value,
            "membership_status":membership_authority.status.value,
            "principal_revision":principal_authority.revision,
            "membership_revision":membership_authority.revision,
            "activated_at":receipt.activated_at.isoformat()}
    return _activation_transaction(command)

__all__=["router","provision_principal","begin_mfa_setup","confirm_mfa_and_activate"]
# ARTIFACT: tools/eos/api/candidate_principal_activation_router.py
# VERSION: v1.2.0-CANDIDATE-IAM-TRANSITION-READBACK
# AUTHORITY BOUNDARY: Employer provisioning and candidate proof-of-possession activation only.
# TENANT POSTURE: Exact candidate, principal and protected profile.
# FAIL-CLOSED POSTURE: Missing issuer, capacity, outbox, password policy or KMS evidence denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
