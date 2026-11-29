"""WILSY EOS independent Founder owner recovery boundary certification.

TITLE: WILSY Founder Historyless Owner Recovery Tests
VERSION: v1.0.0-FOUNDER-HISTORYLESS-RECOVERY-CERT
AUTHORITY: Isolated mocked repository and transaction tests; no IAM mutation.
EPITOME: Verify no unverified principal, missing transaction, wrong tenant or
invalid principal can create canonical TENANT_OWNER.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_founder_legacy_owner_recovery.py
COLLABORATION / OWNERSHIP: WILSY Core Engineering
CERTIFICATION / UPDATE DATE: 2026-11-29
CHANGELOG: v1.0.0-FOUNDER-HISTORYLESS-RECOVERY-CERT tests active-tenant,
identity, independent verification, transaction and role-replay constraints.
COMPLIANCE: POPIA section 19; GDPR Article 32; ISO 27001.
SECURITY / PRIVACY POSTURE: No production credentials or authentic identity data.
TENANT BOUNDARY: Fixed WILSY tenant and same-principal Founder.
AUTHORITY BOUNDARY: Test fake evidence is never production verifier authority.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from tools.eos.auth import founder_legacy_owner_recovery as recovery
from tools.eos.auth.tenant_ownership_lifecycle_command import TenantOwnershipLifecycleCommand
from tools.eos.auth.tenant_ownership_verifier import (
    TenantOwnershipOperation, TenantOwnershipVerificationRequest,
    VerifiedTenantOwnershipEvidence,
)
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_membership import TenantMembershipStatus
from tools.eos.auth.tenant_business_role import TenantBusinessRoleStatus
from tools.eos.auth.role_assignment import RoleAssignmentStatus


class ActiveSession:
    def in_transaction(self) -> bool:
        return True


class InactiveSession:
    def in_transaction(self) -> bool:
        return False


class Founders:
    def __init__(self, principal: str = "founder-principal") -> None:
        self.principal = principal

    def find(self, query: object, projection: object, *, session: object) -> "Founders":
        assert query == {"tenant_id": recovery.TENANT, "designation": "Founder"}
        return self

    def limit(self, value: int) -> list[dict[str, object]]:
        assert value == 2
        return [
            {
                "principal_id": self.principal, "state": "ACTIVE",
                "business_role": "tenant_owner", "grants_permissions": False,
            }
        ]


def request(*, tenant: str = recovery.TENANT, principal: str = "founder-principal",
            operation: TenantOwnershipOperation = TenantOwnershipOperation.GOVERNED_RECOVERY
            ) -> TenantOwnershipVerificationRequest:
    return TenantOwnershipVerificationRequest(
        tenant_id=tenant, legal_entity_reference="existing-company-evidence",
        principal_id=principal, operation=operation,
        evaluated_at=datetime(2026, 11, 29, tzinfo=timezone.utc),
    )


def forged_test_only_evidence(value: TenantOwnershipVerificationRequest) -> VerifiedTenantOwnershipEvidence:
    # This is intentionally impossible via the production public constructor.
    # It is used ONLY to isolate transaction logic after external validation.
    fake = object.__new__(VerifiedTenantOwnershipEvidence)
    object.__setattr__(fake, "request", value)
    return fake


def service() -> recovery.FounderLegacyOwnerRecovery:
    lifecycle = object.__new__(TenantOwnershipLifecycleCommand)
    db = {
        "principal_authorities": object(),
        "tenant_memberships": object(),
        "tenant_business_roles": object(),
        "role_assignments": object(),
        "institutional_principal_designations": Founders(),
    }
    return recovery.FounderLegacyOwnerRecovery(database=db, lifecycle=lifecycle)


def test_missing_transaction_denies_before_authority_reads() -> None:
    instance = service()
    req = request()
    with pytest.raises(recovery.FounderOwnerRecoveryError, match="ACTIVE_TRANSACTION_REQUIRED"):
        instance.execute(
            request=req, evidence=forged_test_only_evidence(req),
            authenticated_principal_id=req.principal_id,
            command_id="cmd-1", session=InactiveSession(),
        )


@pytest.mark.parametrize("scenario", ("foreign-tenant", "wrong-capacity", "wrong-person"))
def test_cross_scope_cannot_reach_iam_recovery(scenario: str) -> None:
    instance = service()
    kwargs = {
        "foreign-tenant": {"tenant": "foreign-tenant"},
        "wrong-capacity": {"operation": TenantOwnershipOperation.OWNERSHIP_TRANSFER},
        "wrong-person": {"principal": "other-principal"},
    }[scenario]
    req = request(**kwargs)
    with pytest.raises(recovery.FounderOwnerRecoveryError, match="FOUNDER_RECOVERY_SCOPE_DENIED"):
        instance.execute(
            request=req, evidence=forged_test_only_evidence(req),
            authenticated_principal_id="founder-principal",
            command_id="cmd-1", session=ActiveSession(),
        )


def test_caller_shaped_evidence_never_reaches_repositories() -> None:
    instance = service()
    req = request()
    with pytest.raises(recovery.FounderOwnerRecoveryError, match="INDEPENDENT_VERIFIED_RECOVERY_REQUIRED"):
        instance.execute(
            request=req, evidence=SimpleNamespace(request=req),  # type: ignore[arg-type]
            authenticated_principal_id=req.principal_id,
            command_id="cmd-1", session=ActiveSession(),
        )


def test_independent_recovery_and_owner_assignment_share_single_transaction(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    instance = service()
    req = request()
    proof = forged_test_only_evidence(req)
    active = ActiveSession()
    accesses: list[str] = []
    monkeypatch.setattr(
        recovery.PrincipalAuthorityRepository, "resolve",
        lambda *args, **kwargs: SimpleNamespace(status=PrincipalStatus.ACTIVE),
    )
    monkeypatch.setattr(
        recovery.TenantMembershipRepository, "resolve",
        lambda *args, **kwargs: SimpleNamespace(status=TenantMembershipStatus.ACTIVE),
    )
    monkeypatch.setattr(
        recovery.TenantBusinessRoleRepository, "resolve_business_role",
        lambda *args, **kwargs: SimpleNamespace(status=TenantBusinessRoleStatus.ACTIVE),
    )
    assigned = {}

    def resolve_role(principal, tenant, role, collection, *, session):
        assert session is active
        accesses.append("resolve:" + role)
        if role == "ENTERPRISE_ADMIN":
            return SimpleNamespace(status=RoleAssignmentStatus.ACTIVE)
        if role not in assigned:
            raise recovery.RoleAssignmentNotFoundError("ROLE_ASSIGNMENT_NOT_FOUND")
        return assigned[role]

    monkeypatch.setattr(recovery.RoleAssignmentRepository, "resolve", resolve_role)

    def persist_role(value, collection, *, session):
        assert session is active
        accesses.append("insert:" + value.role_id)
        assigned[value.role_id] = value

    monkeypatch.setattr(recovery.RoleAssignmentRepository, "insert", persist_role)

    def execute_lifecycle(self, *, request, evidence, actor_principal_id,
                          command_id, expected_revision, session):
        assert request == req and evidence is proof
        assert actor_principal_id == req.principal_id
        assert command_id == "cmd-1" and expected_revision == 0 and session is active
        accesses.append("independent-proof")
        return SimpleNamespace(
            tenant_id=recovery.TENANT, principal_id=req.principal_id,
            operation=TenantOwnershipOperation.GOVERNED_RECOVERY,
            revision=1, recovery_independent_of_current_owner=True,
            evidence_id="verified-external-evidence-fingerprint",
        )

    monkeypatch.setattr(TenantOwnershipLifecycleCommand, "execute", execute_lifecycle)
    output = instance.execute(
        request=req, evidence=proof, authenticated_principal_id=req.principal_id,
        command_id="cmd-1", session=active,
    )
    assert output.role_id == "TENANT_OWNER"
    assert output.ownership_revision == 1
    assert accesses == [
        "resolve:ENTERPRISE_ADMIN", "resolve:TENANT_OWNER",
        "independent-proof", "insert:TENANT_OWNER", "resolve:TENANT_OWNER",
    ]
    assert assigned["TENANT_OWNER"].status is RoleAssignmentStatus.ACTIVE


def test_existing_owner_assignment_is_never_overwritten(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    instance = service()
    req = request()
    monkeypatch.setattr(
        recovery.PrincipalAuthorityRepository, "resolve",
        lambda *args, **kwargs: SimpleNamespace(status=PrincipalStatus.ACTIVE),
    )
    monkeypatch.setattr(
        recovery.TenantMembershipRepository, "resolve",
        lambda *args, **kwargs: SimpleNamespace(status=TenantMembershipStatus.ACTIVE),
    )
    monkeypatch.setattr(
        recovery.TenantBusinessRoleRepository, "resolve_business_role",
        lambda *args, **kwargs: SimpleNamespace(status=TenantBusinessRoleStatus.ACTIVE),
    )
    monkeypatch.setattr(
        recovery.RoleAssignmentRepository, "resolve",
        lambda *args, **kwargs: SimpleNamespace(status=RoleAssignmentStatus.ACTIVE),
    )
    with pytest.raises(recovery.FounderOwnerRecoveryError, match="FOUNDER_OWNER_IAM_ALREADY_EXISTS"):
        instance.execute(
            request=req, evidence=forged_test_only_evidence(req),
            authenticated_principal_id=req.principal_id,
            command_id="cmd-1", session=ActiveSession(),
        )


# ARTIFACT: tests/unit/test_founder_legacy_owner_recovery.py
# VERSION: v1.0.0-FOUNDER-HISTORYLESS-RECOVERY-CERT
# AUTHORITY BOUNDARY: mocks never issue production ownership authority
# TENANT POSTURE: exact tenant and principal matching required
# FAIL-CLOSED POSTURE: missing/current owner, unverified proof and wrong scope deny
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
# END OF WILSY OS SOVEREIGN ARTIFACT
