"""TITLE: WILSY EOS candidate activation notice authority registry.
VERSION: v1.0.1-CANDIDATE-ACTIVATION-NOTICE-AUTHORITY
AUTHORITY: Purpose-specific activation notice authorization and approved OS sender-policy resolution.
EPITOME: Resolve current, tenant-bound notice authority without granting the worker applicant-profile decryption.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_activation_notice_authority.py
COLLABORATION / OWNERSHIP: WILSY EOS HR candidate activation, privacy, IAM and AWS security owners.
CERTIFICATION / UPDATE DATE: 2026-12-24.
CHANGELOG: v1.0.1-CANDIDATE-ACTIVATION-NOTICE-AUTHORITY normalizes Mongo UTC timestamps and requires verified OS SES production-sending approval.
COMPLIANCE: POPIA section 19; GDPR Article 32; AWS SES/KMS.
SECURITY / PRIVACY POSTURE: Missing, revoked, expired, mismatched or unverified records deny dispatch.
TENANT BOUNDARY: Exact tenant/candidate/principal/profile and versioned sender-policy binding.
TENANT BOUNDARY / POSTURE: No cross-tenant, stale or unapproved authority is accepted.
AUTHORITY BOUNDARY: Read-only resolver; record creation and approval remain separately governed.
FINANCIAL AUTHORITY BOUNDARY: None.
FINANCIAL EXECUTION AUTHORITY: None.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
from datetime import datetime, timezone
import re
from typing import Any, Mapping

from pymongo import ASCENDING
from pymongo.errors import PyMongoError

AUTHORIZATION_COLLECTION = "hr_candidate_activation_notice_authorizations"
SENDER_POLICY_COLLECTION = "hr_candidate_activation_sender_policies"
NOTICE_PURPOSE = "CANDIDATE_ACCOUNT_ACTIVATION"


class CandidateActivationNoticeAuthorityError(RuntimeError):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def _required(value: Any, label: str, maximum: int = 240) -> str:
    if not isinstance(value, str) or not value or value != value.strip() or len(value) > maximum:
        raise CandidateActivationNoticeAuthorityError(
            f"CANDIDATE_ACTIVATION_NOTICE_{label}_INVALID"
        )
    return value


def _instant(value: Any, label: str) -> datetime:
    if not isinstance(value, datetime):
        raise CandidateActivationNoticeAuthorityError(
            f"CANDIDATE_ACTIVATION_NOTICE_{label}_INVALID"
        )
    # PyMongo's default BSON decoder returns naive UTC datetimes.
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


@dataclass(frozen=True, slots=True)
class ResolvedCandidateActivationNoticeAuthority:
    tenant_id: str
    candidate_id: str
    principal_id: str
    profile_reference: str
    authorization_id: str
    authorization_version: int
    legal_basis: str
    authorization_evidence_reference: str
    recipient_email_sha3_512: str
    contact_source_reference: str
    sender_policy_id: str
    sender_policy_version: int
    sender_email: str
    ses_identity_arn: str
    configuration_set: str
    activation_hostname: str


class CandidateActivationNoticeAuthorityRegistry:
    """Read-only authority resolver; record creation is a separately authorized command."""

    def __init__(self, authorizations: Any, sender_policies: Any):
        if authorizations is None or sender_policies is None:
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_AUTHORITY_SOURCE_REQUIRED"
            )
        self.authorizations = authorizations
        self.sender_policies = sender_policies

    @staticmethod
    def ensure_indexes(authorizations: Any, sender_policies: Any) -> None:
        authorizations.create_index(
            [("tenant_id", ASCENDING), ("authorization_id", ASCENDING)],
            unique=True, name="uq_candidate_activation_notice_authorization",
        )
        sender_policies.create_index(
            [("tenant_id", ASCENDING), ("sender_policy_id", ASCENDING)],
            unique=True, name="uq_candidate_activation_sender_policy",
        )

    def resolve(
        self, *, tenant_id: str, candidate_id: str, principal_id: str,
        profile_reference: str, recipient_email: str,
        authorization_id: str, authorization_version: int,
        sender_policy_id: str, sender_policy_version: int, now: datetime,
        session: Any,
    ) -> ResolvedCandidateActivationNoticeAuthority:
        tenant = _required(tenant_id, "TENANT")
        candidate = _required(candidate_id, "CANDIDATE")
        principal = _required(principal_id, "PRINCIPAL")
        profile = _required(profile_reference, "PROFILE_REFERENCE")
        recipient = _required(recipient_email, "RECIPIENT_EMAIL", 254)
        recipient_digest = hashlib.sha3_512(recipient.lower().encode("utf-8")).hexdigest()
        auth_id = _required(authorization_id, "AUTHORIZATION_ID")
        policy_id = _required(sender_policy_id, "SENDER_POLICY_ID")
        instant = _instant(now, "CLOCK")
        if not isinstance(authorization_version, int) or isinstance(authorization_version, bool) or authorization_version < 1:
            raise CandidateActivationNoticeAuthorityError("CANDIDATE_ACTIVATION_NOTICE_AUTHORIZATION_VERSION_INVALID")
        if not isinstance(sender_policy_version, int) or isinstance(sender_policy_version, bool) or sender_policy_version < 1:
            raise CandidateActivationNoticeAuthorityError("CANDIDATE_ACTIVATION_NOTICE_SENDER_POLICY_VERSION_INVALID")
        try:
            authorization = self.authorizations.find_one({
                "tenant_id": tenant, "authorization_id": auth_id,
                "version": authorization_version,
            }, session=session)
            policy = self.sender_policies.find_one({
                "tenant_id": tenant, "sender_policy_id": policy_id,
                "version": sender_policy_version,
            }, session=session)
        except PyMongoError as error:
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_AUTHORITY_READ_FAILED"
            ) from error
        if not isinstance(authorization, Mapping):
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_AUTHORIZATION_NOT_FOUND"
            )
        if not isinstance(policy, Mapping):
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_SENDER_POLICY_NOT_FOUND"
            )
        if (
            authorization.get("purpose") != NOTICE_PURPOSE
            or authorization.get("tenant_id") != tenant
            or authorization.get("candidate_id") != candidate
            or authorization.get("principal_id") != principal
            or authorization.get("profile_reference") != profile
        ):
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_AUTHORIZATION_BINDING_MISMATCH"
            )
        if authorization.get("state") != "ACTIVE" or authorization.get("revoked_at") is not None:
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_AUTHORIZATION_REVOKED_OR_INACTIVE"
            )
        auth_start = _instant(authorization.get("valid_from"), "AUTHORIZATION_VALID_FROM")
        auth_end = _instant(authorization.get("valid_until"), "AUTHORIZATION_VALID_UNTIL")
        if not auth_start <= instant < auth_end:
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_AUTHORIZATION_EXPIRED_OR_NOT_YET_VALID"
            )
        legal_basis = _required(authorization.get("legal_basis"), "LEGAL_BASIS", 80)
        evidence = _required(
            authorization.get("evidence_reference"), "AUTHORIZATION_EVIDENCE", 240
        )
        _required(authorization.get("authorized_by"), "AUTHORIZED_BY", 180)
        recorded_recipient_digest = _required(
            authorization.get("recipient_email_sha3_512"), "RECIPIENT_BINDING", 128
        )
        if recorded_recipient_digest != recipient_digest:
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_RECIPIENT_BINDING_MISMATCH"
            )
        contact_source_reference = _required(
            authorization.get("contact_source_reference"), "CONTACT_SOURCE_REFERENCE", 240
        )
        if authorization.get("contact_source_verified") is not True:
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_CONTACT_SOURCE_NOT_VERIFIED"
            )
        if (
            policy.get("tenant_id") != tenant
            or policy.get("sender_policy_id") != policy_id
            or policy.get("version") != sender_policy_version
        ):
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_SENDER_POLICY_BINDING_MISMATCH"
            )
        if policy.get("state") != "ACTIVE" or policy.get("revoked_at") is not None:
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_SENDER_POLICY_INACTIVE"
            )
        if (policy.get("ses_identity_verified") is not True
            or policy.get("approval_verified") is not True
            or policy.get("production_access_approved") is not True):
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_SENDER_POLICY_NOT_VERIFIED"
            )
        policy_start = _instant(policy.get("valid_from"), "SENDER_POLICY_VALID_FROM")
        policy_end = _instant(policy.get("valid_until"), "SENDER_POLICY_VALID_UNTIL")
        if not policy_start <= instant < policy_end:
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_SENDER_POLICY_EXPIRED_OR_NOT_YET_VALID"
            )
        sender = _required(policy.get("sender_email"), "SENDER_EMAIL", 254)
        if re.fullmatch(r"[^\s@]+@wilsyos\.co\.za", sender, re.IGNORECASE) is None:
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_SENDER_DOMAIN_DENIED"
            )
        identity_arn = _required(policy.get("ses_identity_arn"), "SES_IDENTITY_ARN", 512)
        if identity_arn != "arn:aws:ses:af-south-1:121014832643:identity/wilsyos.co.za":
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_SES_IDENTITY_MISMATCH"
            )
        config = _required(policy.get("configuration_set"), "CONFIGURATION_SET", 64)
        if config != "wilsy-candidate-activation-production":
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_CONFIGURATION_SET_MISMATCH"
            )
        hostname = _required(policy.get("activation_hostname"), "ACTIVATION_HOSTNAME", 255).lower()
        if hostname != "wilsyos.co.za" and not hostname.endswith(".wilsyos.co.za"):
            raise CandidateActivationNoticeAuthorityError(
                "CANDIDATE_ACTIVATION_NOTICE_HOSTNAME_DENIED"
            )
        _required(policy.get("approval_evidence_reference"), "SENDER_APPROVAL_EVIDENCE", 240)
        return ResolvedCandidateActivationNoticeAuthority(
            tenant, candidate, principal, profile, auth_id, authorization_version,
            legal_basis, evidence, recorded_recipient_digest, contact_source_reference,
            policy_id, sender_policy_version, sender, identity_arn, config, hostname,
        )


__all__ = [
    "AUTHORIZATION_COLLECTION", "SENDER_POLICY_COLLECTION", "NOTICE_PURPOSE",
    "CandidateActivationNoticeAuthorityError",
    "ResolvedCandidateActivationNoticeAuthority",
    "CandidateActivationNoticeAuthorityRegistry",
]
# ARTIFACT: tools/eos/saas/hr/candidate_activation_notice_authority.py
# VERSION: v1.0.1-CANDIDATE-ACTIVATION-NOTICE-AUTHORITY
# TENANT POSTURE: Exact tenant/candidate/principal/profile and sender-policy version binding; cross-tenant resolution is denied.
# AUTHORITY BOUNDARY: Purpose-specific authority and approved sender policy only.
# FAIL-CLOSED POSTURE: Missing, revoked, expired or mismatched records deny notice resolution.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
