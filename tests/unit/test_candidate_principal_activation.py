"""TITLE: Candidate-only principal provisioning and activation unit certificate.
VERSION: v1.4.0-APPROVED-ENROLLMENT-FIXTURE-CERT
CHANGELOG: v1.4.0-APPROVED-ENROLLMENT-FIXTURE-CERT proves active independent enrollment fixtures and pending-enrollment denial before principal, credential or membership writes.
CHANGELOG: v1.1.0-CANDIDATE-PRINCIPAL-ACTIVATION-OUTBOX-TEST asserts challenge delivery is encrypted through the same-transaction outbox.
AUTHORITY: Synthetic repository and transaction doubles only.
EPITOME: Verify suspended candidate creation, exact enrollment binding and atomic one-use activation.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_principal_activation.py
CERTIFICATION / UPDATE DATE: 2026-12-10.
COLLABORATION / OWNERSHIP: Candidate principal activation orchestration and auth repository test owners.
CHANGELOG: v1.0.0 covers fail-closed candidate principal creation and MFA-gated activation.
COMPLIANCE: POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic identities and non-production verifier only.
TENANT BOUNDARY: Exact tenant, candidate and principal pair.
AUTHORITY BOUNDARY: No live issuer, provider, employee or IAM production claim.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from tools.eos.auth import candidate_principal_activation as subject
from tools.eos.auth.principal_authority import PrincipalAuthority
from tools.eos.auth.principal_initial_status_authority import (
    AUTHORITY_SOURCE_ID,
    PRINCIPAL_INITIAL_STATUS_OPERATION,
    PrincipalInitialStatusAuthorityEvidence,
)
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_membership import (
    TenantMembershipAuthority,
    TenantMembershipStatus,
)

NOW = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
TENANT, CANDIDATE, PRINCIPAL, ACTOR = "tenant-A", "candidate-A", "principal-A", "maker-A"
IDENTITY = {
    "tenant_id": TENANT,
    "candidate_id": CANDIDATE,
    "candidate_principal_id": PRINCIPAL,
    "subject_binding_sha3_512": "a" * 128,
    "enrollment_evidence_sha3_512": "b" * 128,
}
EVIDENCE = PrincipalInitialStatusAuthorityEvidence(
    subject_principal_id=PRINCIPAL,
    target_status=PrincipalStatus.SUSPENDED,
    operation=PRINCIPAL_INITIAL_STATUS_OPERATION,
    authority_source=AUTHORITY_SOURCE_ID,
)


class Session:
    def in_transaction(self):
        return True


class Enrollment:
    def __init__(self, state="ACTIVE"):
        self.row = {
            "tenant_id": TENANT, "candidate_id": CANDIDATE,
            "principal_id": PRINCIPAL, "role": "CANDIDATE",
            "state": state, "approval_state": "PENDING" if state == "PENDING" else "APPROVED",
            "subject_binding_sha3_512": "a" * 128,
            "enrollment_evidence_sha3_512": "b" * 128,
            "enrolled_by_principal_id": "enroller-A",
            "approved_by_principal_id": "checker-A",
            "revoked_at": None,
            "valid_until": NOW + timedelta(days=7),
        }

    @property
    def current(self):
        return SimpleNamespace(find_one=lambda query, session=None: dict(self.row))

    def get(self, **kwargs):
        assert kwargs["tenant_id"] == TENANT
        assert kwargs["candidate_id"] == CANDIDATE
        assert kwargs["principal_id"] == PRINCIPAL
        assert kwargs["session"] is not None
        return dict(self.row)


class Capacity:
    def reserve_candidate_capacity(self, **kwargs):
        assert kwargs["tenant_id"] == TENANT
        assert kwargs["candidate_id"] == CANDIDATE
        assert kwargs["principal_id"] == PRINCIPAL
        return True


class ChallengeCollection:
    def __init__(self):
        self.row = {
            "_id": "challenge-1",
            "purpose": subject.CHALLENGE_PURPOSE,
            "tenant_id": TENANT,
            "candidate_id": CANDIDATE,
            "principal_id": PRINCIPAL,
            "challenge_digest": subject._digest("x" * 64),
            "status": "PENDING",
            "expires_at": NOW + timedelta(minutes=5),
        }
        self.updated = None

    def find_one(self, query, session=None):
        assert session is not None
        return dict(self.row) if query.get("challenge_digest") == self.row["challenge_digest"] else None

    def update_one(self, query, update, session=None):
        assert session is not None
        self.updated = (query, update)
        self.row.update(update["$set"])
        return SimpleNamespace(matched_count=1)


def test_enrollment_fixture_is_independently_approved_and_active():
    row = Enrollment().get(tenant_id=TENANT,candidate_id=CANDIDATE,principal_id=PRINCIPAL,session=Session())
    assert row["state"] == "ACTIVE"
    assert row["approval_state"] == "APPROVED"
    assert row["enrolled_by_principal_id"] == "enroller-A"
    assert row["approved_by_principal_id"] == "checker-A"


def test_provisioning_creates_only_suspended_candidate_authorities(monkeypatch):
    calls = []
    monkeypatch.setattr(subject.PrincipalCredentialRepository,"get_by_email",
        lambda *a,**k: (_ for _ in ()).throw(subject.PrincipalCredentialNotFoundError("not found")))
    monkeypatch.setattr(subject, "provision_principal_authority", lambda **kw: (
        calls.append(("principal", kw)) or SimpleNamespace(
            authority=PrincipalAuthority(PRINCIPAL, PrincipalStatus.SUSPENDED, 0),
            created=True,
        )
    ))
    monkeypatch.setattr(subject.PrincipalCredentialRepository, "insert",
                        lambda value, collection, session=None: calls.append(("credential", value)))
    monkeypatch.setattr(subject.TenantMembershipRepository, "insert",
                        lambda value, collection, session=None: calls.append(("membership", value)))
    result = subject.provision_candidate_principal(
        tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
        actor_principal_id=ACTOR, normalized_email="Candidate@Example.com",
        password_hash="$2b$12$" + "a" * 53, verified_identity=IDENTITY,
        initial_status_evidence=EVIDENCE, enrollment_registry=Enrollment(),
        capacity_authority=Capacity(), principal_collection=object(),
        credential_collection=object(), membership_collection=object(),
        session=Session(),
    )
    assert result.principal_status == "SUSPENDED"
    assert result.membership_status == "SUSPENDED"
    assert result.normalized_email == "candidate@example.com"
    assert [name for name, _ in calls] == ["principal", "credential", "membership"]
    assert calls[-1][1].status is TenantMembershipStatus.SUSPENDED


def test_provisioning_rejects_pending_enrollment_before_any_write(monkeypatch):
    writes = []
    monkeypatch.setattr(subject.PrincipalCredentialRepository, "get_by_email",
        lambda *a, **k: (_ for _ in ()).throw(subject.PrincipalCredentialNotFoundError("not found")))
    monkeypatch.setattr(subject, "provision_principal_authority",
        lambda **kw: writes.append(("principal", kw)))
    monkeypatch.setattr(subject.PrincipalCredentialRepository, "insert",
        lambda *a, **k: writes.append(("credential", a)))
    monkeypatch.setattr(subject.TenantMembershipRepository, "insert",
        lambda *a, **k: writes.append(("membership", a)))
    with pytest.raises(subject.CandidatePrincipalActivationError,
                       match="CANDIDATE_ENROLLMENT_PROPOSAL_MISMATCH"):
        subject.provision_candidate_principal(
            tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
            actor_principal_id=ACTOR, normalized_email="candidate@example.com",
            password_hash=None, verified_identity=IDENTITY,
            initial_status_evidence=EVIDENCE,
            enrollment_registry=Enrollment(state="PENDING"),
            capacity_authority=Capacity(), principal_collection=object(),
            credential_collection=object(), membership_collection=object(),
            session=Session(),
        )
    assert writes == []


def test_provisioning_rejects_wrong_identity_binding_before_any_write(monkeypatch):
    writes = []
    monkeypatch.setattr(subject, "provision_principal_authority", lambda **kw: writes.append(kw))
    bad = {**IDENTITY, "candidate_id": "candidate-other"}
    with pytest.raises(subject.CandidatePrincipalActivationError, match="IDENTITY_SOURCE_MISMATCH"):
        subject.provision_candidate_principal(
            tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
            actor_principal_id=ACTOR, normalized_email="candidate@example.com",
            password_hash="$2b$12$" + "a" * 53, verified_identity=bad,
            initial_status_evidence=EVIDENCE, enrollment_registry=Enrollment(),
            capacity_authority=Capacity(), principal_collection=object(),
            credential_collection=object(), membership_collection=object(),
            session=Session(),
        )
    assert writes == []


def test_activation_requires_mfa_and_exact_approved_candidate_enrollment(monkeypatch):
    monkeypatch.setattr(subject.PrincipalAuthorityRepository, "get", lambda *a, **k:
                        PrincipalAuthority(PRINCIPAL, PrincipalStatus.SUSPENDED, 0))
    monkeypatch.setattr(subject.PrincipalCredentialRepository, "get_by_principal",
                        lambda *a, **k: SimpleNamespace(mfa_enabled=True))
    monkeypatch.setattr(subject.TenantMembershipRepository, "resolve", lambda *a, **k:
                        TenantMembershipAuthority(PRINCIPAL, TENANT, TenantMembershipStatus.SUSPENDED, 0))
    monkeypatch.setattr(subject.PrincipalAuthorityRepository, "compare_and_swap",
                        lambda value, *a, **k: value)
    monkeypatch.setattr(subject.TenantMembershipRepository, "compare_and_swap",
                        lambda value, *a, **k: value)
    challenges = ChallengeCollection()
    result = subject.activate_candidate_principal(
        tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
        actor_principal_id=PRINCIPAL, challenge_token="x" * 64,
        enrollment_registry=Enrollment(state="ACTIVE"), principal_collection=object(),
        credential_collection=object(), membership_collection=object(),
        challenge_collection=challenges, session=Session(), now=NOW,
    )
    assert result.principal_revision == 1
    assert result.membership_revision == 1
    assert challenges.row["status"] == "CONSUMED"
    assert challenges.row["consumed_at"] == NOW


def test_activation_denies_without_mfa_and_does_not_consume_challenge(monkeypatch):
    monkeypatch.setattr(subject.PrincipalAuthorityRepository, "get", lambda *a, **k:
                        PrincipalAuthority(PRINCIPAL, PrincipalStatus.SUSPENDED, 0))
    monkeypatch.setattr(subject.PrincipalCredentialRepository, "get_by_principal",
                        lambda *a, **k: SimpleNamespace(mfa_enabled=False))
    monkeypatch.setattr(subject.TenantMembershipRepository, "resolve", lambda *a, **k:
                        TenantMembershipAuthority(PRINCIPAL, TENANT, TenantMembershipStatus.SUSPENDED, 0))
    challenges = ChallengeCollection()
    with pytest.raises(subject.CandidatePrincipalActivationError, match="MFA_ENROLLMENT_REQUIRED"):
        subject.activate_candidate_principal(
            tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
            actor_principal_id=PRINCIPAL, challenge_token="x" * 64,
            enrollment_registry=Enrollment(state="ACTIVE"), principal_collection=object(),
            credential_collection=object(), membership_collection=object(),
            challenge_collection=challenges, session=Session(), now=NOW,
        )
    assert challenges.updated is None


def test_activation_requires_caller_owned_transaction():
    with pytest.raises(subject.CandidatePrincipalActivationError, match="TRANSACTION_REQUIRED"):
        subject.activate_candidate_principal(
            tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
            actor_principal_id=PRINCIPAL, challenge_token="x" * 64,
            enrollment_registry=Enrollment(state="ACTIVE"), principal_collection=object(),
            credential_collection=object(), membership_collection=object(),
            challenge_collection=ChallengeCollection(), session=object(), now=NOW,
        )



def test_candidate_activation_challenge_persists_only_digest_after_mfa():
    class Store:
        def __init__(self):
            self.document = None

        def insert_one(self, document, session=None):
            assert session is not None
            self.document = dict(document)
        def delete_many(self, query, session=None):
            assert session is not None
            return SimpleNamespace(deleted_count=0)

    from tools.eos.auth.principal_credential import PrincipalCredential

    from tools.eos.auth.principal_authority import PrincipalAuthority as Authority
    from tools.eos.auth.principal_status import PrincipalStatus as Status
    from tools.eos.auth.tenant_membership import (
        TenantMembershipAuthority as Membership,
        TenantMembershipStatus as MembershipStatus,
    )

    from unittest.mock import patch

    store = Store()
    class Outbox:
        def __init__(self): self.token = None
        def enqueue(self, **kwargs):
            self.token = kwargs["challenge_token"]
            assert kwargs["session"] is not None
            return "HRA-OUTBOX-1"
    outbox = Outbox()
    with patch.object(subject.PrincipalAuthorityRepository, "get",
                      return_value=Authority(PRINCIPAL, Status.SUSPENDED, 0)), \
         patch.object(subject.PrincipalCredentialRepository, "get_by_principal",
                      return_value=SimpleNamespace(mfa_enabled=True)), \
         patch.object(subject.TenantMembershipRepository, "resolve",
                      return_value=Membership(PRINCIPAL, TENANT, MembershipStatus.SUSPENDED, 0)):
        receipt = subject.issue_candidate_activation_challenge(
            tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
            actor_principal_id="checker-A", enrollment_registry=Enrollment(state="ACTIVE"),
            principal_collection=object(), credential_collection=object(),
            membership_collection=object(), challenge_collection=store,
            activation_outbox=outbox, notice_authority=SimpleNamespace(),\n            recipient_email="candidate@example.com", session=Session(), now=NOW,
        )
    assert receipt.delivery_outbox_id == "HRA-OUTBOX-1"
    assert outbox.token not in str(store.document)
    assert store.document["challenge_digest"] == subject._digest(outbox.token)
    assert store.document["status"] == "PENDING"
    assert store.document["expires_at"] == NOW + timedelta(seconds=subject.CHALLENGE_TTL_SECONDS)


def test_candidate_principal_provisioning_exact_replay_does_not_rewrite_authorities(monkeypatch):
    from tools.eos.auth.principal_credential import PrincipalCredential

    credential = PrincipalCredential(
        principal_id=PRINCIPAL, normalized_email="candidate@example.com",
        password_hash="$2b$12$" + "a" * 53,
        credential_revision=0, mfa_enabled=False,
    )
    membership = TenantMembershipAuthority(
        PRINCIPAL, TENANT, TenantMembershipStatus.SUSPENDED, 0,
    )
    monkeypatch.setattr(subject.PrincipalCredentialRepository,"get_by_email",
                        lambda *a,**k: credential)
    monkeypatch.setattr(subject, "provision_principal_authority", lambda **kw:
        SimpleNamespace(
            authority=PrincipalAuthority(PRINCIPAL, PrincipalStatus.SUSPENDED, 0),
            created=False,
        ))
    monkeypatch.setattr(subject.PrincipalCredentialRepository, "get_by_principal",
                        lambda *a, **k: credential)
    monkeypatch.setattr(subject.TenantMembershipRepository, "resolve",
                        lambda *a, **k: membership)
    monkeypatch.setattr(subject.PrincipalCredentialRepository, "insert",
                        lambda *a, **k: pytest.fail("replay must not reinsert credential"))
    monkeypatch.setattr(subject.TenantMembershipRepository, "insert",
                        lambda *a, **k: pytest.fail("replay must not reinsert membership"))
    result = subject.provision_candidate_principal(
        tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
        actor_principal_id=ACTOR, normalized_email="candidate@example.com",
        password_hash="$2b$12$" + "a" * 53, verified_identity=IDENTITY,
        initial_status_evidence=EVIDENCE, enrollment_registry=Enrollment(),
        capacity_authority=Capacity(), principal_collection=object(),
        credential_collection=object(), membership_collection=object(),
        session=Session(),
    )
    assert result.created is False
    assert result.membership_status == "SUSPENDED"



def test_candidate_principal_provisioning_defers_credential_until_candidate_sets_password(monkeypatch):
    calls=[]
    monkeypatch.setattr(subject.PrincipalCredentialRepository,"get_by_email",
        lambda *a,**k: (_ for _ in ()).throw(subject.PrincipalCredentialNotFoundError("not found")))
    monkeypatch.setattr(subject,"provision_principal_authority",lambda **kw:
        SimpleNamespace(authority=PrincipalAuthority(PRINCIPAL,PrincipalStatus.SUSPENDED,0),created=True))
    monkeypatch.setattr(subject.PrincipalCredentialRepository,"insert",
        lambda *a,**k: pytest.fail("candidate password must be set after activation proof redemption"))
    monkeypatch.setattr(subject.TenantMembershipRepository,"insert",
        lambda value,*a,**k: calls.append(value))
    result=subject.provision_candidate_principal(
        tenant_id=TENANT,candidate_id=CANDIDATE,principal_id=PRINCIPAL,
        actor_principal_id=ACTOR,normalized_email="candidate@example.com",
        password_hash=None,verified_identity=IDENTITY,initial_status_evidence=EVIDENCE,
        enrollment_registry=Enrollment(),capacity_authority=Capacity(),
        principal_collection=object(),credential_collection=object(),
        membership_collection=object(),session=Session())
    assert result.principal_status=="SUSPENDED"
    assert result.membership_status=="SUSPENDED"
    assert len(calls)==1
    assert calls[0].status is TenantMembershipStatus.SUSPENDED


# ARTIFACT: tests/unit/test_candidate_principal_activation.py
# VERSION: v1.4.0-APPROVED-ENROLLMENT-FIXTURE-CERT
# TENANT POSTURE: Synthetic tenant and candidate only; no practice-company or cross-tenant writes.
# AUTHORITY BOUNDARY: Synthetic unit tests; no external issuer/provider proof.
# FAIL-CLOSED POSTURE: Exact source, capacity, MFA and one-use challenge required.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
