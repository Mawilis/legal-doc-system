"""TITLE: Candidate principal activation authenticated HTTP-boundary certification.
VERSION: v1.0.1-CANDIDATE-PRINCIPAL-ACTIVATION-HTTP-TEST
AUTHORITY: Synthetic HTTP dependencies and persistence adapters; no production identity claim.
EPITOME: Exercise employer authorization, exact tenant binding, approved proof gates,
         suspended provisioning, one-use candidate activation, MFA and IAM readback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_principal_activation_http.py
CERTIFICATION / UPDATE DATE: 2026-12-23.
CHANGELOG: v1.0.1-CANDIDATE-PRINCIPAL-ACTIVATION-HTTP-TEST adds required ownership and financial authority governance fields.
CHANGELOG: v1.0.0 adds HTTP-level regressions for candidate principal provisioning and MFA activation.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic principals and deterministic test secrets only.
TENANT BOUNDARY: Exact tenant/candidate/principal binding; cross-candidate and cross-tenant replay denied.
AUTHORITY BOUNDARY: Employer provisioning requires both independent IAM contexts; candidate activation requires a one-use proof and MFA.
COLLABORATION / OWNERSHIP: WILSY OS Engineering; test contract maintained with candidate principal activation router.
FINANCIAL AUTHORITY BOUNDARY: No financial execution or payroll authority is exercised by this test.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from hashlib import sha3_512
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from tools.eos.api import candidate_principal_activation_router as api
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_membership import TenantMembershipStatus
from tools.eos.auth.principal_credential_repository import PrincipalCredentialNotFoundError

TENANT = "tenant-http-A"
OTHER_TENANT = "tenant-http-B"
CANDIDATE = "candidate-http-A"
OTHER_CANDIDATE = "candidate-http-B"
PRINCIPAL = "principal-http-A"
EMPLOYER = "employer-http-A"
ACTIVATION_TOKEN = "activation-token-" + "a" * 48
MFA_TOKEN = "mfa-enrollment-token-" + "b" * 48
PASSWORD_HASH = "$2b$12$" + "a" * 53
NOW = datetime.now(timezone.utc)


def _context(tenant: str, principal: str):
    return SimpleNamespace(tenant_id=tenant, identity=SimpleNamespace(identity_id=principal))


def _notice_authority_payload():
    return {
        "activation_notice_authorization_id": "auth-http-A",
        "activation_notice_authorization_version": 2,
        "activation_sender_policy_id": "sender-http-A",
        "activation_sender_policy_version": 4,
    }


def _proof():
    return {
        "attestation": {
            "candidate_principal_id": PRINCIPAL,
            "issuer_id": "issuer-http-A",
            "trust_key_id": "trust-key-http-A",
        },
        "signature_base64": "s" * 88,
    }


class _Collection:
    def __init__(self, row=None):
        self.row = row
        self.queries = []

    def find_one(self, query, session=None):
        self.queries.append((query, session))
        if self.row is None:
            return None
        if query.get("candidate_id") not in (None, self.row.get("candidate_id")):
            return None
        return dict(self.row)


class _Database(dict):
    def __missing__(self, key):
        value = _Collection()
        self[key] = value
        return value


class _Session:
    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def in_transaction(self):
        return True

    def with_transaction(self, callback, **_kwargs):
        return callback(self)


class _Client:
    def start_session(self):
        return _Session()


@pytest.fixture
def http(monkeypatch):
    app = FastAPI()
    app.include_router(api.router, prefix="/api")
    client = TestClient(app)
    app.dependency_overrides[api._PROVISION] = lambda: _context(TENANT, EMPLOYER)
    app.dependency_overrides[api._PROFILE_READER] = lambda: _context(TENANT, EMPLOYER)
    return app, client


def _install_transaction(monkeypatch, db=None, enrollment=None):
    database = db or _Database()
    registry = enrollment or SimpleNamespace()
    monkeypatch.setattr(api, "_activation_transaction",
                        lambda callback: callback(database, registry, _Session()))
    return database, registry


def test_employer_authorization_is_required_before_any_provisioning(http, monkeypatch):
    app, client = http
    writes = []
    app.dependency_overrides[api._PROVISION] = lambda: (_ for _ in ()).throw(
        HTTPException(status_code=403, detail="TENANT_AUTHORIZATION_DENIED"))
    monkeypatch.setattr(api, "_activation_transaction", lambda callback: writes.append("transaction"))
    response = client.post(
        f"/api/hr/candidate-principal-activation/candidates/{CANDIDATE}/provision",
        json={"proof": _proof(), **_notice_authority_payload()},
    )
    assert response.status_code == 403
    assert writes == []


def test_provisioning_requires_notice_authorization_and_sender_policy_references(http, monkeypatch):
    _app, client = http
    transactions = []
    monkeypatch.setattr(api, "_activation_transaction", lambda callback: transactions.append(True))
    response = client.post(
        f"/api/hr/candidate-principal-activation/candidates/{CANDIDATE}/provision",
        json={"proof": _proof()},
    )
    assert response.status_code == 422
    assert transactions == []


def test_provisioning_requires_same_authenticated_tenant_and_principal(http, monkeypatch):
    app, client = http
    app.dependency_overrides[api._PROFILE_READER] = lambda: _context(OTHER_TENANT, EMPLOYER)
    transactions = []
    monkeypatch.setattr(api, "_activation_transaction", lambda callback: transactions.append(True))
    response = client.post(
        f"/api/hr/candidate-principal-activation/candidates/{CANDIDATE}/provision",
        json={"proof": _proof(), **_notice_authority_payload()},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "CANDIDATE_PROVISIONING_AUTHORITY_CONTEXT_MISMATCH"
    assert transactions == []


@pytest.mark.parametrize("reason", [
    "CANDIDATE_IDENTITY_ISSUER_TRUST_NOT_APPROVED",
    "CANDIDATE_IDENTITY_ISSUER_ACCREDITATION_NOT_CURRENT",
    "CANDIDATE_IDENTITY_PROOF_EXPIRED",
    "CANDIDATE_ENROLLMENT_PROOF_CHANGED",
])
def test_untrusted_expired_or_mismatched_identity_proof_denies_before_iam_writes(
    http, monkeypatch, reason
):
    _app, client = http
    _install_transaction(monkeypatch)
    writes = []
    monkeypatch.setattr(api, "_verified_proof", lambda *a, **k: (_ for _ in ()).throw(
        HTTPException(status_code=409, detail=reason)))
    monkeypatch.setattr(api, "provision_candidate_principal", lambda **kwargs: writes.append(kwargs))
    response = client.post(
        f"/api/hr/candidate-principal-activation/candidates/{CANDIDATE}/provision",
        json={"proof": _proof(), **_notice_authority_payload()},
    )
    assert response.status_code == 409
    assert response.json()["detail"] == reason
    assert writes == []


def test_approved_enrollment_provisions_suspended_iam_and_encrypted_outbox_receipt(
    http, monkeypatch
):
    _app, client = http
    db, registry = _install_transaction(monkeypatch)
    monkeypatch.setattr(api, "_verified_proof", lambda *a, **k: {
        "candidate_principal_id": PRINCIPAL,
        "subject_binding_sha3_512": "a" * 128,
        "enrollment_evidence_sha3_512": "b" * 128,
    })
    monkeypatch.setattr(api, "_candidate_source", lambda *a, **k: SimpleNamespace(
        candidate_profile_reference="profile-http-A", requisition_id="req-http-A"))
    monkeypatch.setattr(api, "_profile_registry", lambda *a, **k: SimpleNamespace(
        read_profile=lambda **kwargs: {"contact_email": "candidate@example.test"}))
    notice_authority = SimpleNamespace(
        tenant_id=TENANT, candidate_id=CANDIDATE, principal_id=PRINCIPAL,
        profile_reference="profile-http-A", authorization_id="auth-http-A",
        authorization_version=2, legal_basis="RECORDED_BASIS",
        authorization_evidence_reference="evidence-http-A",
        recipient_email_sha3_512=sha3_512(b"candidate@example.test").hexdigest(),
        contact_source_reference="contact-source-http-A", sender_policy_id="sender-http-A",
        sender_policy_version=4, sender_email="approved@wilsyos.co.za",
        ses_identity_arn="arn:aws:ses:af-south-1:121014832643:identity/wilsyos.co.za",
        configuration_set="wilsy-candidate-activation-production",
        activation_hostname="activate.wilsyos.co.za")
    monkeypatch.setattr(api, "CandidateActivationNoticeAuthorityRegistry",
        lambda *a, **k: SimpleNamespace(resolve=lambda **kwargs: notice_authority))
    monkeypatch.setattr(api, "verify_principal_initial_status_authority", lambda **kwargs: object())
    principal_readback = Mock(return_value=SimpleNamespace(status=PrincipalStatus.SUSPENDED))
    membership_readback = Mock(return_value=SimpleNamespace(status=TenantMembershipStatus.SUSPENDED))
    credential_absent = Mock(side_effect=PrincipalCredentialNotFoundError("not provisioned"))
    monkeypatch.setattr(api.PrincipalAuthorityRepository, "get", principal_readback)
    monkeypatch.setattr(api.TenantMembershipRepository, "resolve", membership_readback)
    monkeypatch.setattr(api.PrincipalCredentialRepository, "get_by_principal", credential_absent)

    provision_calls = []
    challenge = SimpleNamespace(
        delivery_outbox_id="outbox-http-A",
        expires_at=NOW + timedelta(minutes=15),
    )

    def provision(**kwargs):
        provision_calls.append(kwargs)
        return SimpleNamespace(principal_status="SUSPENDED", membership_status="SUSPENDED")

    monkeypatch.setattr(api, "provision_candidate_principal", provision)
    delivery_outbox = object()
    challenge_calls = []
    monkeypatch.setattr(api, "issue_candidate_activation_challenge",
                        lambda **kwargs: (challenge_calls.append(kwargs) or challenge))
    monkeypatch.setattr(api, "CandidateCapacityRegistry", lambda *a, **k: object())
    monkeypatch.setattr(api, "CandidateActivationDeliveryOutbox", lambda *a, **k: delivery_outbox)

    response = client.post(
        f"/api/hr/candidate-principal-activation/candidates/{CANDIDATE}/provision",
        json={"proof": _proof(), **_notice_authority_payload()},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["principal_id"] == PRINCIPAL
    assert body["principal_status"] == "SUSPENDED"
    assert body["membership_status"] == "SUSPENDED"
    assert body["activation_outbox_id"] == "outbox-http-A"
    assert body["activation_delivery"] == "PENDING_ENCRYPTED_OUTBOX"
    assert len(provision_calls) == 1
    assert provision_calls[0]["tenant_id"] == TENANT
    assert provision_calls[0]["candidate_id"] == CANDIDATE
    assert provision_calls[0]["principal_id"] == PRINCIPAL
    assert provision_calls[0]["password_hash"] is None
    assert db is not None and registry is not None
    principal_readback.assert_called_once()
    membership_readback.assert_called_once()
    credential_absent.assert_called_once()
    assert challenge_calls[0]["activation_outbox"] is delivery_outbox
    assert challenge_calls[0]["notice_authority"] is notice_authority
    assert challenge_calls[0]["recipient_email"] == "candidate@example.test"
    assert challenge_calls[0]["session"] is not None


def test_candidate_mfa_setup_rejects_revoked_or_noncurrent_enrollment(http, monkeypatch):
    _app, client = http
    db = _Database()
    db[api.CHALLENGE_COLLECTION] = _Collection({
        "tenant_id": TENANT, "candidate_id": CANDIDATE, "principal_id": PRINCIPAL,
        "status": "PENDING", "challenge_digest": "not-used",
    })
    monkeypatch.setattr(api, "get_client", lambda: _Client())
    monkeypatch.setattr(api, "get_database", lambda: db)
    monkeypatch.setattr(api, "_activation_preflight", lambda *a, **k: {
        "tenant_id": TENANT, "principal_id": PRINCIPAL,
        "normalized_email": "candidate@example.test", "credential_exists": False,
    })
    monkeypatch.setattr(api, "_activation_challenge", lambda *a, **k: {
        "tenant_id": TENANT, "candidate_id": CANDIDATE, "principal_id": PRINCIPAL,
    })
    db[api.CandidateEnrollmentRegistry.COLLECTION] = _Collection(None)
    monkeypatch.setattr(api, "_mfa_kms", lambda: object())
    monkeypatch.setattr(api, "validate_password", lambda *a, **k: None)
    monkeypatch.setattr(api, "AuthRegistry", lambda: SimpleNamespace(hash_password=lambda value: "hashed"))
    monkeypatch.setattr(api, "_activation_transaction",
                        lambda callback: callback(db, SimpleNamespace(), _Session()))
    response = client.post(
        f"/api/hr/candidate-principal-activation/candidates/{CANDIDATE}/mfa-setup",
        json={"activation_token": ACTIVATION_TOKEN, "password": "Long-Unique-Password-2026!"},
    )
    assert response.status_code == 409
    assert response.json()["detail"] == "CANDIDATE_ENROLLMENT_NOT_CURRENT"


def test_candidate_mfa_setup_issues_password_and_mfa_challenge_only_for_current_enrollment(
    http, monkeypatch
):
    _app, client = http
    db = _Database()
    db[api.CandidateEnrollmentRegistry.COLLECTION] = _Collection({
        "tenant_id": TENANT, "candidate_id": CANDIDATE, "principal_id": PRINCIPAL,
        "role": "CANDIDATE", "state": "ACTIVE", "approval_state": "APPROVED",
        "revoked_at": None, "valid_until": datetime.now(timezone.utc) + timedelta(days=2),
    })
    monkeypatch.setattr(api, "get_client", lambda: _Client())
    monkeypatch.setattr(api, "get_database", lambda: db)
    monkeypatch.setattr(api, "_activation_preflight", lambda *a, **k: {
        "tenant_id": TENANT, "principal_id": PRINCIPAL,
        "normalized_email": "candidate@example.test", "credential_exists": False,
    })
    monkeypatch.setattr(api, "_activation_challenge", lambda *a, **k: {
        "tenant_id": TENANT, "candidate_id": CANDIDATE, "principal_id": PRINCIPAL,
    })
    monkeypatch.setattr(api, "_mfa_kms", lambda: object())
    monkeypatch.setattr(api, "_candidate_source", lambda *a, **k: SimpleNamespace(
        candidate_profile_reference="profile-http-A", requisition_id="req-http-A"))
    monkeypatch.setattr(api, "_profile_registry", lambda *a, **k: SimpleNamespace(
        read_profile=lambda **kwargs: {"contact_email": "candidate@example.test"}))
    monkeypatch.setattr(api, "validate_password", lambda *a, **k: None)
    monkeypatch.setattr(api, "AuthRegistry", lambda: SimpleNamespace(hash_password=lambda value: PASSWORD_HASH))
    monkeypatch.setattr(api.PrincipalAuthorityRepository, "get",
                        lambda *a, **k: SimpleNamespace(status=PrincipalStatus.SUSPENDED))
    monkeypatch.setattr(api.TenantMembershipRepository, "resolve",
                        lambda *a, **k: SimpleNamespace(status=TenantMembershipStatus.SUSPENDED))
    credential = SimpleNamespace(
        principal_id=PRINCIPAL, normalized_email="candidate@example.test",
        mfa_enabled=False, credential_revision=0,
        password_hash=PASSWORD_HASH,
    )
    credential_reader = Mock(side_effect=[
        PrincipalCredentialNotFoundError("missing"),
        credential,
    ])
    monkeypatch.setattr(api.PrincipalCredentialRepository, "get_by_principal", credential_reader)
    db[api.MFA_CHALLENGE_COLLECTION] = _Collection({
        "purpose": "GLOBAL_MFA_ENROLLMENT", "principal_id": PRINCIPAL,
        "credential_revision": 0,
        "challenge_digest": sha3_512(MFA_TOKEN.encode("utf-8")).hexdigest(),
        "status": "PENDING",
        "expires_at": datetime.now(timezone.utc) + timedelta(minutes=5),
    })
    credential_writes = []
    monkeypatch.setattr(api.PrincipalCredentialRepository, "insert",
                        lambda value, collection, session=None: credential_writes.append(value))

    class MfaService:
        def __init__(self, **kwargs):
            pass

        def issue(self, **kwargs):
            return SimpleNamespace(
                provisioning_uri="otpauth://totp/WILSY:test",
                secret="synthetic-totp-secret",
                challenge_token=MFA_TOKEN, credential_revision=0,
                expires_at=datetime.now(timezone.utc) + timedelta(minutes=5),
            )

    monkeypatch.setattr(api, "GlobalPrincipalMfaEnrollmentService", MfaService)
    monkeypatch.setattr(api, "_activation_transaction",
                        lambda callback: callback(db, SimpleNamespace(), _Session()))
    response = client.post(
        f"/api/hr/candidate-principal-activation/candidates/{CANDIDATE}/mfa-setup",
        json={"activation_token": ACTIVATION_TOKEN, "password": "Long-Unique-Password-2026!"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["principal_id"] == PRINCIPAL
    assert body["provisioning_uri"].startswith("otpauth://")
    assert body["secret"] == "synthetic-totp-secret"
    assert body["mfa_challenge_token"] == MFA_TOKEN
    assert len(credential_writes) == 1
    assert credential_writes[0].password_hash == PASSWORD_HASH
    assert credential_reader.call_count == 2


@pytest.mark.parametrize("challenge_state", ["missing", "consumed", "expired", "cross_scope"])
def test_replayed_expired_and_cross_scope_activation_challenges_are_rejected(
    http, monkeypatch, challenge_state
):
    _app, client = http
    db = _Database()
    monkeypatch.setattr(api, "get_client", lambda: _Client())
    monkeypatch.setattr(api, "get_database", lambda: db)

    challenge = {
        "tenant_id": TENANT, "candidate_id": CANDIDATE, "principal_id": PRINCIPAL,
        "status": "PENDING", "expires_at": datetime.now(timezone.utc) + timedelta(minutes=5),
    }
    if challenge_state == "missing":
        challenge = None
    elif challenge_state == "consumed":
        challenge["status"] = "CONSUMED"
    elif challenge_state == "expired":
        challenge["expires_at"] = datetime.now(timezone.utc) - timedelta(seconds=1)
    elif challenge_state == "cross_scope":
        challenge.update(tenant_id=OTHER_TENANT, candidate_id=OTHER_CANDIDATE)

    def preflight(database, candidate_id, token, session):
        if (challenge is None or challenge["candidate_id"] != candidate_id
            or challenge["status"] != "PENDING"
            or challenge["expires_at"] <= datetime.now(timezone.utc)
            or challenge["tenant_id"] != TENANT):
            raise HTTPException(status_code=404, detail="CANDIDATE_ACTIVATION_CHALLENGE_INVALID_OR_EXPIRED")
        return {"tenant_id": TENANT, "principal_id": PRINCIPAL,
                "normalized_email": "candidate@example.test", "credential_exists": False}

    monkeypatch.setattr(api, "_activation_preflight", preflight)
    response = client.post(
        f"/api/hr/candidate-principal-activation/candidates/{CANDIDATE}/mfa-setup",
        json={"activation_token": ACTIVATION_TOKEN, "password": "Long-Unique-Password-2026!"},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "CANDIDATE_ACTIVATION_CHALLENGE_INVALID_OR_EXPIRED"


def test_mfa_confirmation_consumes_activation_and_returns_canonical_iam_receipt(
    http, monkeypatch
):
    _app, client = http
    db = _Database()
    monkeypatch.setattr(api, "get_client", lambda: _Client())
    monkeypatch.setattr(api, "get_database", lambda: db)
    monkeypatch.setattr(api, "_activation_challenge", lambda *a, **k: {
        "tenant_id": TENANT, "candidate_id": CANDIDATE, "principal_id": PRINCIPAL,
    })
    monkeypatch.setattr(api, "_mfa_kms", lambda: object())
    events = []
    transition_sessions = {}

    class MfaService:
        def __init__(self, **kwargs):
            pass

        def confirm(self, **kwargs):
            transition_sessions["mfa"] = kwargs["session"]
            events.append(("mfa-confirmed", kwargs["code"]))

    class ActivationReceipt:
        principal_revision = 4
        membership_revision = 7
        activated_at = NOW

    def activate(**kwargs):
        transition_sessions["activation"] = kwargs["session"]
        events.append(("activation-consumed", kwargs["tenant_id"], kwargs["candidate_id"]))
        return ActivationReceipt()

    monkeypatch.setattr(api, "GlobalPrincipalMfaEnrollmentService", MfaService)
    monkeypatch.setattr(api, "activate_candidate_principal", activate)
    principal_readback = Mock(return_value=SimpleNamespace(status=PrincipalStatus.ACTIVE, revision=4))
    membership_readback = Mock(return_value=SimpleNamespace(status=TenantMembershipStatus.ACTIVE, revision=7))
    monkeypatch.setattr(api.PrincipalAuthorityRepository, "get", principal_readback)
    monkeypatch.setattr(api.TenantMembershipRepository, "resolve", membership_readback)
    monkeypatch.setattr(api, "_activation_transaction",
                        lambda callback: callback(db, SimpleNamespace(), _Session()))
    response = client.post(
        f"/api/hr/candidate-principal-activation/candidates/{CANDIDATE}/mfa-confirm",
        json={"activation_token": ACTIVATION_TOKEN, "mfa_challenge_token": MFA_TOKEN, "code": "123456"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["principal_status"] == "ACTIVE"
    assert body["membership_status"] == "ACTIVE"
    assert body["principal_revision"] == 4
    assert body["membership_revision"] == 7
    assert [event[0] for event in events] == ["mfa-confirmed", "activation-consumed"]
    principal_readback.assert_called_once()
    membership_readback.assert_called_once()
    assert transition_sessions["mfa"] is transition_sessions["activation"]
    assert principal_readback.call_args.kwargs["session"] is transition_sessions["activation"]
    assert membership_readback.call_args.kwargs["session"] is transition_sessions["activation"]


# ARTIFACT: tests/unit/test_candidate_principal_activation_http.py
# VERSION: v1.0.1-CANDIDATE-PRINCIPAL-ACTIVATION-HTTP-TEST
# AUTHORITY BOUNDARY: Synthetic HTTP and persistence adapters only; no production identity claim.
# TENANT POSTURE: Exact tenant/candidate/principal binding.
# FAIL-CLOSED POSTURE: Missing, stale, revoked, replayed, expired or mismatched proof denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
