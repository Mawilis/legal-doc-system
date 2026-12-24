"""TITLE: Candidate activation notice authority registry unit certification.
VERSION: v1.0.1-CANDIDATE-ACTIVATION-NOTICE-AUTHORITY-TEST
AUTHORITY: Synthetic authorization and sender-policy records only.
EPITOME: Prove missing, revoked, expired and mismatched authority cannot pass the notice gate.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_activation_notice_authority.py
COLLABORATION / OWNERSHIP: WILSY EOS candidate activation, IAM and privacy owners.
CERTIFICATION / UPDATE DATE: 2026-12-24.
CHANGELOG: v1.0.1-CANDIDATE-ACTIVATION-NOTICE-AUTHORITY-TEST adds sender-policy production-access, recipient/contact binding and Mongo UTC timestamp cases.
COMPLIANCE: POPIA section 19; GDPR Article 32; AWS SES/KMS.
SECURITY / PRIVACY POSTURE: Synthetic records only; no live sender or recipient data.
TENANT BOUNDARY: Exact tenant/candidate/principal/profile and policy version binding.
AUTHORITY BOUNDARY: Synthetic registry records only; no live activation authority.
TENANT BOUNDARY / POSTURE: No cross-tenant or stale authority is accepted.
FINANCIAL AUTHORITY BOUNDARY: None.
FINANCIAL EXECUTION AUTHORITY: None.
"""

from copy import deepcopy
import hashlib
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

import pytest

from tools.eos.saas.hr.candidate_activation_notice_authority import (
    CandidateActivationNoticeAuthorityError,
    CandidateActivationNoticeAuthorityRegistry,
)

NOW = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)
AUTH = {
    "tenant_id": "tenant-A", "authorization_id": "auth-A", "version": 2,
    "purpose": "CANDIDATE_ACCOUNT_ACTIVATION", "candidate_id": "candidate-A",
    "principal_id": "principal-A", "profile_reference": "profile-A",
    "state": "ACTIVE", "revoked_at": None, "valid_from": NOW - timedelta(days=1),
    "valid_until": NOW + timedelta(days=1), "legal_basis": "RECORDED_BASIS",
    "evidence_reference": "evidence://authorization/123", "authorized_by": "principal-actor",
    "recipient_email_sha3_512": hashlib.sha3_512(b"candidate@example.com").hexdigest(),
    "contact_source_verified": True, "contact_source_reference": "contact-source-A",
}
POLICY = {
    "tenant_id": "tenant-A", "sender_policy_id": "sender-A", "version": 4,
    "state": "ACTIVE", "revoked_at": None, "valid_from": NOW - timedelta(days=1),
    "valid_until": NOW + timedelta(days=1), "ses_identity_verified": True,
    "approval_verified": True, "sender_email": "approved-sender@wilsyos.co.za",
    "ses_identity_arn": "arn:aws:ses:af-south-1:121014832643:identity/wilsyos.co.za",
    "configuration_set": "wilsy-candidate-activation-production",
    "production_access_approved": True,
    "activation_hostname": "activate.wilsyos.co.za",
    "approval_evidence_reference": "evidence://sender-policy/456",
}


def registry(auth=None, policy=None):
    a, p = Mock(), Mock()
    a.find_one.return_value = deepcopy(AUTH if auth is None else auth)
    p.find_one.return_value = deepcopy(POLICY if policy is None else policy)
    return CandidateActivationNoticeAuthorityRegistry(a, p)


def resolve(subject=None, policy=None):
    return registry(subject, policy).resolve(
        tenant_id="tenant-A", candidate_id="candidate-A", principal_id="principal-A",
        profile_reference="profile-A", recipient_email="candidate@example.com",
        authorization_id="auth-A", authorization_version=2,
        sender_policy_id="sender-A", sender_policy_version=4, now=NOW, session=object(),
    )


def test_resolves_only_exact_current_authority_and_sender_policy():
    result = resolve()
    assert result.legal_basis == "RECORDED_BASIS"
    assert result.authorization_version == 2
    assert result.sender_policy_version == 4
    assert result.sender_email == "approved-sender@wilsyos.co.za"
    assert result.activation_hostname == "activate.wilsyos.co.za"


@pytest.mark.parametrize("field,value,code", [
    ("state", "REVOKED", "AUTHORIZATION_REVOKED_OR_INACTIVE"),
    ("revoked_at", NOW, "AUTHORIZATION_REVOKED_OR_INACTIVE"),
    ("candidate_id", "other-candidate", "AUTHORIZATION_BINDING_MISMATCH"),
    ("principal_id", "other-principal", "AUTHORIZATION_BINDING_MISMATCH"),
    ("profile_reference", "other-profile", "AUTHORIZATION_BINDING_MISMATCH"),
    ("valid_until", NOW - timedelta(seconds=1), "AUTHORIZATION_EXPIRED_OR_NOT_YET_VALID"),
    ("legal_basis", "", "LEGAL_BASIS_INVALID"),
    ("evidence_reference", "", "AUTHORIZATION_EVIDENCE_INVALID"),
    ("recipient_email_sha3_512", "0" * 128, "RECIPIENT_BINDING_MISMATCH"),
    ("contact_source_verified", False, "CONTACT_SOURCE_NOT_VERIFIED"),
    ("contact_source_reference", "", "CONTACT_SOURCE_REFERENCE_INVALID"),
])
def test_missing_revoked_expired_or_mismatched_authority_denies(field, value, code):
    record = deepcopy(AUTH)
    record[field] = value
    with pytest.raises(CandidateActivationNoticeAuthorityError, match=code):
        resolve(subject=record)


@pytest.mark.parametrize("field,value,code", [
    ("state", "REVOKED", "SENDER_POLICY_INACTIVE"),
    ("revoked_at", NOW, "SENDER_POLICY_INACTIVE"),
    ("ses_identity_verified", False, "SENDER_POLICY_NOT_VERIFIED"),
    ("approval_verified", False, "SENDER_POLICY_NOT_VERIFIED"),
    ("production_access_approved", False, "SENDER_POLICY_NOT_VERIFIED"),
    ("valid_until", NOW - timedelta(seconds=1), "SENDER_POLICY_EXPIRED_OR_NOT_YET_VALID"),
    ("sender_email", "no-reply@wilsy.co.za", "SENDER_DOMAIN_DENIED"),
    ("activation_hostname", "wilsy.co.za.attacker.example", "HOSTNAME_DENIED"),
])
def test_missing_revoked_expired_or_unverified_sender_policy_denies(field, value, code):
    record = deepcopy(POLICY)
    record[field] = value
    with pytest.raises(CandidateActivationNoticeAuthorityError, match=code):
        resolve(policy=record)


def test_registry_requires_both_authoritative_sources():
    with pytest.raises(CandidateActivationNoticeAuthorityError, match="SOURCE_REQUIRED"):
        CandidateActivationNoticeAuthorityRegistry(None, Mock())


# ARTIFACT: tests/unit/test_candidate_activation_notice_authority.py
# AUTHORITY BOUNDARY: Synthetic authority records only; no production sender approval.
# FAIL-CLOSED POSTURE: No SES dispatch is performed by these tests.
# END OF WILSY OS SOVEREIGN ARTIFACT

@pytest.mark.parametrize("authority_field,authority_value,policy_field,policy_value", [
    ("state", "REVOKED", None, None),
    ("valid_until", NOW - timedelta(seconds=1), None, None),
    ("candidate_id", "different-candidate", None, None),
    (None, None, "approval_verified", False),
    (None, None, "ses_identity_verified", False),
    (None, None, "valid_until", NOW - timedelta(seconds=1)),
])
def test_denied_authority_never_reaches_ses_call(
    authority_field, authority_value, policy_field, policy_value,
):
    authority = deepcopy(AUTH)
    sender_policy = deepcopy(POLICY)
    if authority_field:
        authority[authority_field] = authority_value
    if policy_field:
        sender_policy[policy_field] = policy_value
    ses = Mock()
    source_registry = registry(authority, sender_policy)
    with pytest.raises(CandidateActivationNoticeAuthorityError):
        resolved = source_registry.resolve(
            tenant_id="tenant-A", candidate_id="candidate-A", principal_id="principal-A",
            profile_reference="profile-A", recipient_email="candidate@example.com", authorization_id="auth-A", authorization_version=2,
            sender_policy_id="sender-A", sender_policy_version=4, now=NOW, session=object(),
        )
        # The transport invocation is deliberately sequenced after successful resolution.
        ses.send_email(FromEmailAddress=resolved.sender_email)
    ses.send_email.assert_not_called()


def test_absent_authorization_record_never_reaches_ses_call():
    source_registry = registry()
    source_registry.authorizations.find_one.return_value = None
    ses = Mock()
    with pytest.raises(CandidateActivationNoticeAuthorityError, match="AUTHORIZATION_NOT_FOUND"):
        resolved = source_registry.resolve(
            tenant_id="tenant-A", candidate_id="candidate-A", principal_id="principal-A",
            profile_reference="profile-A", recipient_email="candidate@example.com", authorization_id="auth-A", authorization_version=2,
            sender_policy_id="sender-A", sender_policy_version=4, now=NOW, session=object(),
        )
        ses.send_email(FromEmailAddress=resolved.sender_email)
    ses.send_email.assert_not_called()

def test_absent_sender_policy_denies_before_any_provider_action():
    source_registry = registry()
    source_registry.sender_policies.find_one.return_value = None
    with pytest.raises(CandidateActivationNoticeAuthorityError, match="SENDER_POLICY_NOT_FOUND"):
        source_registry.resolve(
            tenant_id="tenant-A", candidate_id="candidate-A", principal_id="principal-A",
            profile_reference="profile-A", recipient_email="candidate@example.com", authorization_id="auth-A", authorization_version=2,
            sender_policy_id="sender-A", sender_policy_version=4, now=NOW, session=object(),
        )


def test_mongodb_naive_utc_validity_timestamps_are_interpreted_as_utc():
    authorization = deepcopy(AUTH)
    sender_policy = deepcopy(POLICY)
    for record in (authorization, sender_policy):
        record["valid_from"] = (NOW - timedelta(days=1)).replace(tzinfo=None)
        record["valid_until"] = (NOW + timedelta(days=1)).replace(tzinfo=None)
    result = resolve(subject=authorization, policy=sender_policy)
    assert result.authorization_id == "auth-A"
    assert result.sender_policy_id == "sender-A"

# ARTIFACT: Candidate activation notice authority registry unit certification.
# VERSION: v1.0.1-CANDIDATE-ACTIVATION-NOTICE-AUTHORITY-TEST
# AUTHORITY BOUNDARY: Synthetic authorization and sender-policy records only; no live activation authority.
# TENANT POSTURE: Exact tenant/candidate/principal/profile and policy-version binding; no cross-tenant authority.
# FAIL-CLOSED POSTURE: Missing, revoked, expired, mismatched or stale authority is denied before provider action.
# FINANCIAL AUTHORITY BOUNDARY: None.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
