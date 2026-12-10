"""TITLE: WILSY Isolated HR Practice Session Renewal Tests
VERSION: v1.0.0-CHILD-DATABASE-SESSION-ROTATION-CERT
AUTHORITY: Synthetic child-runtime session authority only.
EPITOME: Verify session rotation in the exact disposable child Mongo and JWT environment.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr_practice_session_renewal.py
CERTIFICATION / UPDATE DATE: 2026-12-11.
COLLABORATION / OWNERSHIP: Durable HR bridge and AuthRegistry.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Mocked Mongo and synthetic identities only.
TENANT BOUNDARY: Exact browser-tenant UUID and exact existing HR actor.
AUTHORITY BOUNDARY: No new identity, role, membership or employment authority.
FINANCIAL AUTHORITY BOUNDARY: None.
CHANGELOG: v1.0.0-CHILD-DATABASE-SESSION-ROTATION-CERT verifies exact child environment, transaction-scoped revocation and replacement issuance, and fail-closed tenant/Mongo checks.
"""
from __future__ import annotations

import json
import os
import stat
from types import SimpleNamespace

import pytest

from tools.eos.engineering import hr_practice_session_renewal as renewal


def _fixture(monkeypatch, tmp_path):
    tenant = "browser-tenant-" + "a" * 32
    principal = "synthetic-hr-manager"
    revision = "b" * 40
    descriptor = tmp_path / "wilsy-hr-practice-session.json"
    data = {
        "schema": "WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1",
        "scope": "DISPOSABLE_HR_BUSINESS_ONLY",
        "source_revision": revision,
        "tenant_id": tenant,
        "production_certified": False,
        "protected_identity_route_verified": True,
        "origin": "http://127.0.0.1:65433",
        "screening_entry": {
            "candidate_id": "CND-" + "D" * 32,
            "requisition_id": "REQ-" + "E" * 24,
            "stage": "SCREENING", "revision": 2,
            "application_evidence_verified": True,
            "protected_identity_verified": True,
            "screening_decision_recorded": False,
        },
        "actors": {
            "hr_manager": {"principal_id": principal, "access_token": "old-manager-" + "x" * 70},
            "hr_director": {"principal_id": "synthetic-hr-director", "access_token": "old-director-" + "y" * 70},
        },
    }
    descriptor.write_text(json.dumps(data), encoding="utf-8")
    descriptor.chmod(0o600)
    env = {
        "ENV": "development",
        "WILSY_ENV": "test",
        "WILSY_ENGINEERING_TEST_MODE": "isolated",
        "WILSY_ENGINEERING_MANAGED_HR": "1",
        "WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE": str(descriptor),
        "WILSY_ENGINEERING_SOURCE_REVISION": revision,
        "WILSY_JWT_SECRET": "synthetic-test-jwt-secret-" + "z" * 40,
        "AWS_EC2_METADATA_DISABLED": "true",
        "AWS_SHARED_CREDENTIALS_FILE": os.devnull,
        "AWS_CONFIG_FILE": os.devnull,
        "MONGODB_URI": "mongodb://127.0.0.1:27019/wilsy_l8_8m_r3_engineering_" + "c" * 20,
    }
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    return tenant, principal, str(descriptor)


def test_child_runtime_rotates_only_exact_existing_hr_actor_transaction(monkeypatch, tmp_path):
    tenant, principal, descriptor = _fixture(monkeypatch, tmp_path)
    events = []

    class MongoSession:
        in_transaction = False
        def start_transaction(self): self.in_transaction = True; events.append("begin")
        def commit_transaction(self): self.in_transaction = False; events.append("commit")
        def abort_transaction(self): self.in_transaction = False; events.append("abort")
        def end_session(self): events.append("end")

    session = MongoSession()
    class Client:
        def start_session(self): return session

    user = SimpleNamespace(
        id=principal, tenantId=tenant, role="HR_MANAGER", mfaRegistered=True,
    )
    class Registry:
        def get_user_by_id(self, found, *, session):
            assert found == principal and session is globals_session
            events.append("identity-read")
            return user
        def revoke_sessions(self, found_tenant, found_user, *, session):
            assert (found_tenant, found_user, session) == (tenant, principal, globals_session)
            events.append("revoke-sessions")
        def revoke_refresh_tokens(self, found_tenant, found_user, *, session):
            assert (found_tenant, found_user, session) == (tenant, principal, globals_session)
            events.append("revoke-refresh")
        def create_session(self, found_user, *, session):
            assert found_user is user and session is globals_session
            events.append("issue")
            return SimpleNamespace(token="new-practice-session-" + "q" * 70)

    globals_session = session
    token = renewal.renew_session(
        "hr_manager", tenant, principal, descriptor,
        registry=Registry(), mongo_client=Client(),
    )
    assert token == "new-practice-session-" + "q" * 70
    assert events == [
        "begin", "identity-read", "revoke-sessions", "revoke-refresh",
        "issue", "commit", "end",
    ]


def test_child_runtime_denies_cross_tenant_actor_and_aborts(monkeypatch, tmp_path):
    tenant, principal, descriptor = _fixture(monkeypatch, tmp_path)
    events = []

    class MongoSession:
        in_transaction = False
        def start_transaction(self): self.in_transaction = True
        def commit_transaction(self): self.in_transaction = False; events.append("commit")
        def abort_transaction(self): self.in_transaction = False; events.append("abort")
        def end_session(self): events.append("end")
    session = MongoSession()
    class Client:
        def start_session(self): return session
    class Registry:
        def get_user_by_id(self, _principal, *, session):
            return SimpleNamespace(
                id=principal, tenantId="browser-tenant-" + "d" * 32,
                role="HR_MANAGER", mfaRegistered=True,
            )

    with pytest.raises(renewal.RenewalDenied, match="ACTOR_AUTHORITY_DENIED"):
        renewal.renew_session(
            "hr_manager", tenant, principal, descriptor,
            registry=Registry(), mongo_client=Client(),
        )
    assert events == ["abort", "end"]


def test_child_runtime_rejects_non_disposable_mongo_before_opening_session(monkeypatch, tmp_path):
    tenant, principal, descriptor = _fixture(monkeypatch, tmp_path)
    monkeypatch.setenv("MONGODB_URI", "mongodb://mongo.example.com/wilsy_l8_8m_r3_engineering_" + "c" * 20)

    class Client:
        def start_session(self):
            pytest.fail("Mongo session must not open for non-loopback database")

    with pytest.raises(renewal.RenewalDenied, match="DATABASE_SCOPE_INVALID"):
        renewal.renew_session(
            "hr_manager", tenant, principal, descriptor,
            registry=object(), mongo_client=Client(),
        )


def test_child_runtime_rejects_wrong_mfa_or_role_without_session_issue(monkeypatch, tmp_path):
    tenant, principal, descriptor = _fixture(monkeypatch, tmp_path)
    events = []
    class MongoSession:
        in_transaction = False
        def start_transaction(self): self.in_transaction = True
        def abort_transaction(self): self.in_transaction = False; events.append("abort")
        def end_session(self): events.append("end")
    session = MongoSession()
    class Client:
        def start_session(self): return session
    class Registry:
        def get_user_by_id(self, _principal, *, session):
            return SimpleNamespace(id=principal, tenantId=tenant, role="HR_DIRECTOR", mfaRegistered=False)
    with pytest.raises(renewal.RenewalDenied, match="ACTOR_AUTHORITY_DENIED"):
        renewal.renew_session(
            "hr_manager", tenant, principal, descriptor,
            registry=Registry(), mongo_client=Client(),
        )
    assert events == ["abort", "end"]


# ARTIFACT: tests/unit/test_hr_practice_session_renewal.py
# VERSION: v1.0.0-CHILD-DATABASE-SESSION-ROTATION-CERT
# AUTHORITY BOUNDARY: Synthetic child runtime only; no live IAM or business writes.
# TENANT POSTURE: Exact disposable browser tenant.
# FAIL-CLOSED POSTURE: Invalid environment, principal, role, MFA or tenant aborts.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
