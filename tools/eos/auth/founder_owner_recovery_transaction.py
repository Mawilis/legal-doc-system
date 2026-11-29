"""Transaction-bounded canonical Founder Owner recovery execution.

TITLE: WILSY EOS Founder Ownership Restoration Transaction Coordinator
VERSION: v1.0.0-AUTHENTICATED-FOUNDER-OWNER-TRANSACTION
AUTHORITY: Authenticated tenant context + independent ownership verifier.
EPITOME: Bind a current EOS identity to one typed verified recovery, commit
ownership evidence and active TENANT_OWNER assignment in a single Mongo
transaction, and read back the active assignment after commit.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/founder_owner_recovery_transaction.py
COLLABORATION / OWNERSHIP: WILSY Core Engineering
CERTIFICATION / UPDATE DATE: 2026-11-29
CHANGELOG: v1.0.0-AUTHENTICATED-FOUNDER-OWNER-TRANSACTION adds bounded
one-time transaction orchestration; no issuer/verifier or MFA proof fabricated.
COMPLIANCE: POPIA section 19, GDPR article 32, ISO 27001.
SECURITY / PRIVACY POSTURE: No raw corporate document or credential persisted.
TENANT BOUNDARY: Exact canonical WILSY tenant and authenticated identity.
AUTHORITY BOUNDARY: Trusted EOS authentication context and existing independent
TenantOwnershipLifecycleCommand.prepare required before every transaction.
FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Final
from uuid import uuid4

from tools.eos.auth.founder_legacy_owner_recovery import (
    FounderLegacyOwnerRecovery,
    FounderOwnerRecoveryResult,
    TENANT,
)
from tools.eos.auth.role_assignment import RoleAssignmentStatus
from tools.eos.auth.role_assignment_repository import RoleAssignmentRepository
from tools.eos.auth.tenant_ownership_lifecycle_command import TenantOwnershipLifecycleCommand
from tools.eos.auth.tenant_ownership_verifier import (
    TenantOwnershipOperation,
    TenantOwnershipVerificationRequest,
)

VERSION: Final[str] = "v1.0.0-AUTHENTICATED-FOUNDER-OWNER-TRANSACTION"


class FounderOwnerTransactionError(RuntimeError):
    """PII-free, fail-closed owner restoration execution denial."""


@dataclass(frozen=True, slots=True)
class AuthenticatedOwnerContext:
    """Server-created context from verified EOS identity and tenant authorization.

    Consumers must construct this from the trusted runtime authentication
    dependency, never a client JSON identity or supplied principal ID.
    """

    principal_id: str
    tenant_id: str
    session_verified: bool


class FounderOwnerRecoveryTransaction:
    """Execute validated recovery and prove post-commit durable active IAM.

    Caller supplies canonical database and deployed, independently verified
    lifecycle. No default verifier, issuer, trust root or signer is installed.
    This coordinator cannot itself issue ownership evidence and never falls
    back to an Atlas insert when authentication or verification is unavailable.
    """

    def __init__(
        self,
        *,
        database: Any,
        lifecycle: TenantOwnershipLifecycleCommand,
    ) -> None:
        if database is None or not isinstance(lifecycle, TenantOwnershipLifecycleCommand):
            raise FounderOwnerTransactionError("RECOVERY_DEPENDENCIES_REQUIRED")
        self._db = database
        self._lifecycle = lifecycle
        self._repair = FounderLegacyOwnerRecovery(database=database, lifecycle=lifecycle)

    def execute(
        self,
        *,
        authenticated: AuthenticatedOwnerContext,
        legal_entity_reference: str,
    ) -> FounderOwnerRecoveryResult:
        """Verify before transaction, commit once, then independently read back.

        The server-originated context is distinct from document authorization;
        external identity/MFA and the independent evidence verifier must both
        authorize. A caller-supplied Boolean is never sufficient to manufacture
        verification: lifecycle.prepare must yield its opaque typed receipt.
        """
        if (
            type(authenticated) is not AuthenticatedOwnerContext
            or authenticated.tenant_id != TENANT
            or type(authenticated.principal_id) is not str
            or not authenticated.principal_id
            or authenticated.principal_id != authenticated.principal_id.strip()
            or authenticated.session_verified is not True
            or type(legal_entity_reference) is not str
            or not legal_entity_reference
            or legal_entity_reference != legal_entity_reference.strip()
        ):
            raise FounderOwnerTransactionError("AUTHENTICATED_FOUNDER_SCOPE_REQUIRED")
        request = TenantOwnershipVerificationRequest(
            tenant_id=TENANT,
            legal_entity_reference=legal_entity_reference,
            principal_id=authenticated.principal_id,
            operation=TenantOwnershipOperation.GOVERNED_RECOVERY,
            evaluated_at=datetime.now(timezone.utc),
        )
        # The independently appointed verifier must exist and pass before the
        # Mongo session opens; any unavailable provider fails without mutation.
        verified = self._lifecycle.prepare(request)
        client = getattr(self._db, "client", None)
        if client is None or not callable(getattr(client, "start_session", None)):
            raise FounderOwnerTransactionError("TRANSACTIONAL_DATABASE_REQUIRED")

        command_id = "wilsy-founder-owner-recovery-" + uuid4().hex
        with client.start_session() as session:
            with session.start_transaction():
                result = self._repair.execute(
                    request=request,
                    evidence=verified,
                    authenticated_principal_id=authenticated.principal_id,
                    command_id=command_id,
                    session=session,
                )
        # Post-commit readback is separate from the in-transaction check.
        persisted = RoleAssignmentRepository.resolve(
            authenticated.principal_id,
            TENANT,
            "TENANT_OWNER",
            self._db["role_assignments"],
        )
        if not (
            persisted.principal_id == authenticated.principal_id
            and persisted.tenant_id == TENANT
            and persisted.role_id == "TENANT_OWNER"
            and persisted.status is RoleAssignmentStatus.ACTIVE
            and persisted.revision == result.role_revision
        ):
            raise FounderOwnerTransactionError("OWNER_POST_COMMIT_READBACK_DENIED")
        return result


__all__ = [
    "VERSION",
    "AuthenticatedOwnerContext",
    "FounderOwnerTransactionError",
    "FounderOwnerRecoveryTransaction",
]

# ARTIFACT: tools/eos/auth/founder_owner_recovery_transaction.py
# VERSION: v1.0.0-AUTHENTICATED-FOUNDER-OWNER-TRANSACTION
# AUTHORITY BOUNDARY: Trusted EOS identity and independent verifier required.
# TENANT POSTURE: Existing canonical WILSY tenant only.
# FAIL-CLOSED POSTURE: Missing trusted context/verifier/session/readback denies.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
