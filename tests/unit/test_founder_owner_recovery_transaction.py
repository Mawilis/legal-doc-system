"""TITLE: WILSY EOS Founder Recovery Transaction Certificate
VERSION: v1.1.0
AUTHORITY: Isolated session, transaction and post-commit reconciliation tests.
EPITOME: Preserve the original scope/preflight/commit/readback certificates and
exercise exact Founder MFA currentness, accepted replay and uncertain readback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_founder_owner_recovery_transaction.py
COLLABORATION / OWNERSHIP: Existing canonical recovery coordinator and lifecycle.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.1.0 strengthens original three certificates for current MFA,
exact Founder scope, deterministic receipt replay and no command resubmission.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No real source proof, keys, credentials or sessions.
TENANT BOUNDARY: Fixed scope constants with synthetic session references only.
AUTHORITY BOUNDARY: Mock-only orchestration evidence, never live IAM authority.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from typing import Any, cast
from unittest.mock import Mock

import pytest

from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.auth import founder_owner_recovery_transaction as runtime
from tools.eos.auth.founder_legacy_owner_recovery import FounderOwnerRecoveryResult, TENANT
from tools.eos.auth.identity import SovereignIdentity
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_authorization import TenantAuthorizationDecision, TenantAuthorizationReason
from tools.eos.auth.tenant_ownership_lifecycle_command import TenantOwnershipLifecycleCommand
from tools.eos.auth.tenant_ownership_signed_provider import FOUNDER_PRINCIPAL, COMPANY_REGISTRATION
from tools.eos.auth.tenant_ownership_trust_root_registry import SOLO_FOUNDER_MANDATE_SHA256


class Session:
    def __init__(self, database):
        self.db = database
        self.in_transaction = False

    def __enter__(self):
        return self

    def __exit__(self, *args):
        assert not self.in_transaction

    @contextmanager
    def start_transaction(self, **kwargs):
        assert kwargs["read_concern"].level == "snapshot"
        assert kwargs["write_concern"].document == {"j": True, "w": "majority"}
        self.in_transaction = self.db.active = True
        try:
            yield
        finally:
            self.in_transaction = self.db.active = False

    def with_transaction(self, callback, **kwargs):
        with self.start_transaction(**kwargs):
            return callback(self)


class Database(dict):
    def __init__(self):
        super().__init__()
        self.active = False
        self.client = SimpleNamespace(start_session=lambda: Session(self))

    def __missing__(self, key):
        value = object()
        self[key] = value
        return value


def authorization(**changes) -> TenantAuthorizationContext:
    """Build the canonical projection shape; it grants nothing without currentness."""
    identity = SovereignIdentity(identity_id=FOUNDER_PRINCIPAL, tenant_id=TENANT,
        auth_method="JWT", status=PrincipalStatus.ACTIVE, principal_scope="GLOBAL",
        username=None, email=None,
        workspace_id="WILSY_HEADQUARTERS", session_reference="synthetic-session",
        membership_revision=0, capacity_revision=0)
    decision = TenantAuthorizationDecision(True, TenantAuthorizationReason.AUTHORIZED,
                                           "tenant_owner", "ENTERPRISE_ADMIN")
    tenant = changes.pop("tenant_id", TENANT)
    if changes:
        identity = identity.model_copy(update=changes)
    return TenantAuthorizationContext(identity, tenant, decision)


def setup(monkeypatch):
    """Isolate coordinator semantics after the separately tested provider boundary."""
    db = Database()
    lifecycle = object.__new__(TenantOwnershipLifecycleCommand)
    sessions = Mock()
    sessions.is_session_current.return_value = True
    service = runtime.FounderOwnerRecoveryTransaction(database=db, lifecycle=lifecycle,
                                                     session_authority=cast(Any, sessions))
    calls = []
    def prepare(_self, request):
        assert db.active is False
        calls.append("prepare")
        return SimpleNamespace(
            request=request,
            recovery_authorization=SimpleNamespace(recovery_case_reference=runtime.COMMAND_ID,
                recovery_case_fingerprint=SOLO_FOUNDER_MANDATE_SHA256),
            representation_mandate=SimpleNamespace(mandate_reference=runtime.COMMAND_ID,
                mandate_fingerprint=SOLO_FOUNDER_MANDATE_SHA256,
                effective_until=datetime.now(timezone.utc) + timedelta(hours=1)),
            ownership_control=SimpleNamespace(effective_until=datetime.now(timezone.utc) + timedelta(hours=1)))
    result = FounderOwnerRecoveryResult(TENANT, FOUNDER_PRINCIPAL, 1, "test-evidence", "TENANT_OWNER", 0)
    def repair(**kwargs):
        assert db.active is True
        assert kwargs["command_id"] == runtime.COMMAND_ID
        assert kwargs["session"].in_transaction is True
        calls.append("write")
        return result
    monkeypatch.setattr(TenantOwnershipLifecycleCommand, "prepare", prepare)
    monkeypatch.setattr(service._repair, "execute", repair)
    return service, sessions, result, calls


@pytest.mark.parametrize("changes", [
    {"tenant_id": "another-tenant"}, {"identity_id": "another-principal"},
    {"principal_scope": None}, {"workspace_id": "HR_WORKSPACE"},
    {"session_reference": None}, {"membership_revision": None},
])
def test_rejects_cross_tenant_or_nonadmitted_session_before_preflight(monkeypatch, changes):
    service, sessions, _, calls = setup(monkeypatch)
    with pytest.raises(runtime.FounderOwnerTransactionError, match="AUTHENTICATED_FOUNDER_SCOPE_REQUIRED"):
        service.execute(authenticated=authorization(**changes), legal_entity_reference=COMPANY_REGISTRATION)
    assert calls == []
    sessions.is_session_current.assert_not_called()


def test_missing_independent_verifier_never_starts_write_transaction(monkeypatch):
    service, _, _, calls = setup(monkeypatch)
    monkeypatch.setattr(service, "_receipt", lambda session: None)
    def denied(*args):
        assert service._db.active is False
        raise RuntimeError("NO_APPROVED_VERIFIER")
    monkeypatch.setattr(TenantOwnershipLifecycleCommand, "prepare", denied)
    with pytest.raises(RuntimeError, match="NO_APPROVED_VERIFIER"):
        service.execute(authenticated=authorization(), legal_entity_reference=COMPANY_REGISTRATION)
    assert calls == []


def test_verified_recovery_commits_and_reads_back_after_transaction(monkeypatch):
    service, sessions, result, calls = setup(monkeypatch)
    receipt_calls = 0
    def receipt(session):
        nonlocal receipt_calls
        assert session.in_transaction is True
        receipt_calls += 1
        return result if receipt_calls == 3 else None
    monkeypatch.setattr(service, "_receipt", receipt)
    assert service.execute(authenticated=authorization(), legal_entity_reference=COMPANY_REGISTRATION) == result
    assert calls == ["prepare", "write"]
    assert receipt_calls == 3
    assert sessions.is_session_current.call_count == 3
    for call in sessions.is_session_current.call_args_list:
        assert call.kwargs["expected_business_role"] == "tenant_owner"
        assert call.kwargs["session"].db is service._db


def test_stale_mfa_session_denies_before_preflight_or_write(monkeypatch):
    service, sessions, _, calls = setup(monkeypatch)
    sessions.is_session_current.return_value = False
    with pytest.raises(runtime.FounderOwnerTransactionError, match="MFA_SESSION_NOT_CURRENT"):
        service.execute(authenticated=authorization(), legal_entity_reference=COMPANY_REGISTRATION)
    assert calls == []


def test_session_revoked_during_provider_call_denies_in_write_transaction(monkeypatch):
    service, sessions, _, calls = setup(monkeypatch)
    sessions.is_session_current.side_effect = [True, False]
    monkeypatch.setattr(service, "_receipt", lambda session: None)
    with pytest.raises(runtime.FounderOwnerTransactionError, match="MFA_SESSION_NOT_CURRENT"):
        service.execute(authenticated=authorization(), legal_entity_reference=COMPANY_REGISTRATION)
    assert calls == ["prepare"]


def test_exact_accepted_command_replay_reads_without_provider_or_duplicate_grant(monkeypatch):
    service, _, result, calls = setup(monkeypatch)
    monkeypatch.setattr(service, "_receipt", lambda session: result)
    assert service.execute(authenticated=authorization(), legal_entity_reference=COMPANY_REGISTRATION) == result
    assert calls == []


def test_post_commit_readback_outage_never_resubmits_recovery(monkeypatch):
    service, _, _, calls = setup(monkeypatch)
    receipt_calls = 0
    def receipt(session):
        nonlocal receipt_calls
        receipt_calls += 1
        if receipt_calls == 3:
            raise RuntimeError("readback unavailable")
        return None
    monkeypatch.setattr(service, "_receipt", receipt)
    with pytest.raises(runtime.FounderOwnerRecoveryReadbackRequired, match="POST_COMMIT_READBACK_REQUIRED"):
        service.execute(authenticated=authorization(), legal_entity_reference=COMPANY_REGISTRATION)
    assert calls == ["prepare", "write"]


# ARTIFACT: tests/unit/test_founder_owner_recovery_transaction.py
# VERSION: v1.1.0
# AUTHORITY BOUNDARY: Mock orchestration only; source verification certified separately.
# TENANT POSTURE: Exact Founder/current GLOBAL session; unrelated scopes denied.
# FAIL-CLOSED POSTURE: Missing verifier, stale session, changed authority or unknown readback cannot grant/replay.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
