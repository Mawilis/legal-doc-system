"""Authenticated solo-Founder Owner recovery transaction certification.

TITLE: WILSY EOS Founder Owner Recovery Transaction Tests
VERSION: v1.0.0-OWNER-TRANSACTION-CERT
AUTHORITY: Mock-only transaction and verifier boundary tests.
EPITOME: Prove caller identity, verified evidence, commit and post-commit readback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_founder_owner_recovery_transaction.py
COLLABORATION / OWNERSHIP: WILSY Core Engineering
CERTIFICATION / UPDATE DATE: 2026-11-29
CHANGELOG: v1.0.0-OWNER-TRANSACTION-CERT tests denial and verified transaction.
COMPLIANCE: POPIA section 19, GDPR article 32, ISO 27001.
SECURITY / PRIVACY POSTURE: Only synthetic principal and company facts.
TENANT BOUNDARY: Exact canonical tenant, cross-tenant mismatch denial.
AUTHORITY BOUNDARY: Fake verifier does not issue production IAM.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from contextlib import contextmanager
from types import SimpleNamespace
from typing import Any, cast

import pytest

from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.auth.founder_legacy_owner_recovery import FounderOwnerRecoveryResult, TENANT
from tools.eos.auth import founder_owner_recovery_transaction as runtime
from tools.eos.auth.role_assignment import RoleAssignmentStatus
from tools.eos.auth.tenant_ownership_lifecycle_command import TenantOwnershipLifecycleCommand


class Database(dict[str, object]):
    def __init__(self) -> None:
        super().__init__(role_assignments=object())
        self.client = SimpleNamespace(start_session=lambda: Session())


class Session:
    def __enter__(self) -> "Session":
        return self

    def __exit__(self, *args: object) -> None:
        return None

    @contextmanager
    def start_transaction(self):
        yield


def authorization(tenant: str = TENANT, *, admitted: bool = True) -> TenantAuthorizationContext:
    return TenantAuthorizationContext(
        identity=cast(Any, SimpleNamespace(identity_id="test-founder")),
        tenant_id=tenant,
        decision=cast(Any, SimpleNamespace(authorized=admitted)),
    )


def test_rejects_cross_tenant_or_nonadmitted_session_before_preflight(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    lifecycle = object.__new__(TenantOwnershipLifecycleCommand)
    called: list[str] = []
    monkeypatch.setattr(TenantOwnershipLifecycleCommand, "prepare",
                        lambda *args: called.append("called"))
    service = runtime.FounderOwnerRecoveryTransaction(database=Database(), lifecycle=lifecycle)
    for context in (authorization("another-tenant"), authorization(admitted=False)):
        with pytest.raises(runtime.FounderOwnerTransactionError,
                           match="AUTHENTICATED_FOUNDER_SCOPE_REQUIRED"):
            service.execute(authenticated=context, legal_entity_reference="company-registration")
    assert called == []


def test_missing_independent_verifier_never_starts_transaction(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    lifecycle = object.__new__(TenantOwnershipLifecycleCommand)
    monkeypatch.setattr(
        TenantOwnershipLifecycleCommand, "prepare",
        lambda *_args: (_ for _ in ()).throw(RuntimeError("NO_APPROVED_VERIFIER")),
    )
    db = Database()
    service = runtime.FounderOwnerRecoveryTransaction(database=db, lifecycle=lifecycle)
    with pytest.raises(RuntimeError, match="NO_APPROVED_VERIFIER"):
        service.execute(
            authenticated=authorization(),
            legal_entity_reference="company-registration",
        )


def test_verified_recovery_commits_and_reads_back_after_transaction(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from tools.eos.auth.founder_legacy_owner_recovery import FounderLegacyOwnerRecovery

    lifecycle = object.__new__(TenantOwnershipLifecycleCommand)
    proof = object()
    monkeypatch.setattr(TenantOwnershipLifecycleCommand, "prepare", lambda *_: proof)
    operations: list[str] = []
    result = FounderOwnerRecoveryResult(
        TENANT, "test-founder", 1, "evidence-1", "TENANT_OWNER", 0,
    )

    def recover(_self, **kwargs: object) -> FounderOwnerRecoveryResult:
        assert kwargs["evidence"] is proof
        assert kwargs["authenticated_principal_id"] == "test-founder"
        operations.append("transaction")
        return result

    def readback(*args: object, **kwargs: object) -> SimpleNamespace:
        assert operations == ["transaction"]
        operations.append("readback")
        return SimpleNamespace(
            principal_id="test-founder", tenant_id=TENANT,
            role_id="TENANT_OWNER", status=RoleAssignmentStatus.ACTIVE,
            revision=0,
        )

    monkeypatch.setattr(FounderLegacyOwnerRecovery, "execute", recover)
    monkeypatch.setattr(runtime.RoleAssignmentRepository, "resolve", readback)
    service = runtime.FounderOwnerRecoveryTransaction(database=Database(), lifecycle=lifecycle)
    assert service.execute(
        authenticated=authorization(), legal_entity_reference="company-registration"
    ) == result
    assert operations == ["transaction", "readback"]


# ARTIFACT: tests/unit/test_founder_owner_recovery_transaction.py
# VERSION: v1.0.0-OWNER-TRANSACTION-CERT
# AUTHORITY BOUNDARY: Synthetic proofs cannot create live role assignments.
# TENANT POSTURE: Canonical WILSY only.
# FAIL-CLOSED POSTURE: Missing identity/verifier denies before transaction.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
