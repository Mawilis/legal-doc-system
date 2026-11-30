"""TITLE: WILSY EOS Founder Ownership Restoration Transaction Coordinator
VERSION: v1.1.1
AUTHORITY: Current GLOBAL MFA session, independent ownership evidence and EOS IAM.
EPITOME: Revalidate exact Founder scope, commit the existing ownership/IAM repair
atomically, and reconcile the durable receipt through independent reads only.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/founder_owner_recovery_transaction.py
COLLABORATION / OWNERSHIP: Canonical session authority; ownership lifecycle and
registry; existing FounderLegacyOwnerRecovery; authenticated tenant HTTP surface.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.1.1 preserves wrapped Mongo transient labels so the driver
restarts the whole caller-owned transaction from fresh state on write conflict.
HISTORICAL CHANGELOG: v1.1.0 pins the authorized principal/company/case, revalidates selected
GLOBAL MFA sessions before preparation and within every transaction attempt,
uses snapshot/majority transactions, deterministic command reconciliation and
post-commit independent evidence/IAM readback. v1.0.0 introduced orchestration.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No credentials, documents or bearer material logged.
TENANT BOUNDARY: Only the existing WILSY tenant and authorized Founder principal.
AUTHORITY BOUNDARY: Authentication and independent verification remain source
owned. Designation, business capacity, administration and mandate hash cannot
authorize recovery by themselves. Replay reads an immutable accepted command.
TRANSACTION BOUNDARY: Coordinator owns caller session/retries around existing
command; external providers run before transactions. Unknown outcomes require
read-only reconciliation; no second command is submitted to recover readback.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from functools import partial
import logging
from types import SimpleNamespace
from typing import Any, Final, cast

from pymongo.errors import PyMongoError
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.auth.founder_legacy_owner_recovery import (
    FounderLegacyOwnerRecovery, FounderOwnerRecoveryResult, TENANT,
)
from tools.eos.auth.global_principal_session_authority import GlobalPrincipalSessionAuthority
from tools.eos.auth.principal_authority_repository import PrincipalAuthorityRepository
from tools.eos.auth.principal_credential_repository import PrincipalCredentialRepository
from tools.eos.auth.role_assignment import RoleAssignmentStatus
from tools.eos.auth.role_assignment_repository import RoleAssignmentRepository, RoleAssignmentNotFoundError
from tools.eos.auth.tenant_business_role_repository import TenantBusinessRoleRepository
from tools.eos.auth.tenant_membership_repository import TenantMembershipRepository
from tools.eos.auth.tenant_ownership_evidence_registry import (
    TenantOwnershipEvidenceRegistry, HISTORY_COLLECTION, CURRENT_COLLECTION,
)
from tools.eos.auth.tenant_ownership_lifecycle_command import TenantOwnershipLifecycleCommand
from tools.eos.auth.tenant_ownership_signed_provider import FOUNDER_PRINCIPAL, COMPANY_REGISTRATION
from tools.eos.auth.tenant_ownership_trust_root_registry import (
    SOLO_FOUNDER_RECOVERY_DECISION, SOLO_FOUNDER_MANDATE_SHA256,
)
from tools.eos.auth.tenant_ownership_verifier import (
    TenantOwnershipOperation, TenantOwnershipVerificationRequest,
)
from tools.eos.saas.tenancy.tenant_registry import TenantRegistry

VERSION: Final[str] = "v1.1.1"
COMMAND_ID: Final[str] = SOLO_FOUNDER_RECOVERY_DECISION
logger = logging.getLogger("WilsyOS.Ownership.Transaction")


class FounderOwnerTransactionError(RuntimeError):
    """Stable exact-scope recovery denial, carrying no credentials or documents."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class FounderOwnerRecoveryReadbackRequired(FounderOwnerTransactionError):
    """Commit succeeded or may have succeeded; reconcile by reads, never replay.

    The fixed command ID names durable evidence to inspect. This exception is
    neither a grant assertion nor proof that a transaction was rejected.
    """


def _session_authority(database: Any) -> GlobalPrincipalSessionAuthority:
    """Bind canonical authority repositories to the SAME explicit database."""
    return GlobalPrincipalSessionAuthority(
        sessions=database["global_principal_sessions"],
        principal_repository=SimpleNamespace(get=partial(
            PrincipalAuthorityRepository.get, collection=database["principal_authorities"])),
        credential_repository=SimpleNamespace(get_by_principal=partial(
            PrincipalCredentialRepository.get_by_principal, collection=database["principal_credentials"])),
        membership_repository=SimpleNamespace(resolve=partial(
            TenantMembershipRepository.resolve, collection=database["tenant_memberships"])),
        business_role_repository=SimpleNamespace(resolve_business_role=partial(
            TenantBusinessRoleRepository.resolve_business_role, collection=database["tenant_business_roles"])),
        tenant_resolver=partial(TenantRegistry.resolve_canonical_tenant, collection=database["tenants"]),
    )


class FounderOwnerRecoveryTransaction:
    """Execute the existing repair only under fresh, source-owned authority.

    No default issuer is installed and no trust root is manufactured. All
    existing role/capacity records remain read-only except the missing Owner
    assignment inserted by the existing one-time atomic repair.
    """

    def __init__(self, *, database: Any, lifecycle: TenantOwnershipLifecycleCommand,
                 session_authority: GlobalPrincipalSessionAuthority | None = None) -> None:
        """Bind one database/lifecycle and canonical selected-session currentness.

        The optional authority is for explicit composition/certification; the
        default uses all canonical repositories bound to this exact database.
        """
        if database is None or not isinstance(lifecycle, TenantOwnershipLifecycleCommand):
            raise FounderOwnerTransactionError("RECOVERY_DEPENDENCIES_REQUIRED")
        self._db = database
        self._lifecycle = lifecycle
        self._repair = FounderLegacyOwnerRecovery(database=database, lifecycle=lifecycle)
        self._registry = TenantOwnershipEvidenceRegistry(database[HISTORY_COLLECTION], database[CURRENT_COLLECTION])
        self._sessions = session_authority if session_authority is not None else _session_authority(database)

    @staticmethod
    def validate_actor(authenticated: TenantAuthorizationContext) -> None:
        """Validate the exact authenticated request scope only; currentness remains a separate source read."""
        if (type(authenticated) is not TenantAuthorizationContext
                or authenticated.tenant_id != TENANT
                or authenticated.decision.authorized is not True
                or authenticated.decision.business_role != "tenant_owner"
                or authenticated.identity.identity_id != FOUNDER_PRINCIPAL
                or authenticated.identity.tenant_id != TENANT
                or authenticated.identity.principal_scope != "GLOBAL"
                or authenticated.identity.workspace_id != "WILSY_HEADQUARTERS"
                or not authenticated.identity.session_reference
                or type(authenticated.identity.membership_revision) is not int
                or type(authenticated.identity.capacity_revision) is not int):
            raise FounderOwnerTransactionError("AUTHENTICATED_FOUNDER_SCOPE_REQUIRED")

    def _current(self, authenticated: TenantAuthorizationContext, session: Any = None) -> None:
        self.validate_actor(authenticated)
        identity = authenticated.identity
        if self._sessions.is_session_current(
            principal_id=FOUNDER_PRINCIPAL, tenant_id=TENANT,
            session_reference=cast(str, identity.session_reference), session=session,
            expected_business_role="tenant_owner", expected_workspace_id="WILSY_HEADQUARTERS",
            expected_membership_revision=identity.membership_revision,
            expected_capacity_revision=identity.capacity_revision,
        ) is not True:
            raise FounderOwnerTransactionError("FOUNDER_MFA_SESSION_NOT_CURRENT")

    def _receipt(self, session: Any) -> FounderOwnerRecoveryResult | None:
        current = self._registry.current(tenant_id=TENANT, session=session)
        history = self._registry.history(tenant_id=TENANT, session=session)
        try:
            owner = RoleAssignmentRepository.resolve(FOUNDER_PRINCIPAL, TENANT, "TENANT_OWNER",
                                                      self._db["role_assignments"], session=session)
        except RoleAssignmentNotFoundError:
            owner = None
        if current is None and not history and owner is None:
            return None
        if current is None or len(history) != 1 or owner is None:
            raise FounderOwnerTransactionError("FOUNDER_RECOVERY_STATE_INCONSISTENT")
        event = history[0]
        if not (
            current.principal_id == event.principal_id == FOUNDER_PRINCIPAL
            and current.tenant_id == event.tenant_id == TENANT
            and current.legal_entity_reference == event.legal_entity_reference == COMPANY_REGISTRATION
            and current.evidence_id == event.evidence_id
            and current.revision == event.revision == 1
            and event.command_id == COMMAND_ID
            and event.operation is TenantOwnershipOperation.GOVERNED_RECOVERY
            and event.recovery_case_reference == COMMAND_ID
            and event.recovery_case_fingerprint == SOLO_FOUNDER_MANDATE_SHA256
            and event.mandate_reference == COMMAND_ID
            and event.mandate_fingerprint == SOLO_FOUNDER_MANDATE_SHA256
            and event.recovery_independent_of_current_owner is True
            and owner.status is RoleAssignmentStatus.ACTIVE and owner.revision == 0
        ):
            raise FounderOwnerTransactionError("FOUNDER_RECOVERY_RECEIPT_MISMATCH")
        return FounderOwnerRecoveryResult(TENANT, FOUNDER_PRINCIPAL, 1,
                                          event.evidence_id, "TENANT_OWNER", owner.revision)

    def reconcile(self, *, authenticated: TenantAuthorizationContext) -> FounderOwnerRecoveryResult | None:
        """Independently read exact accepted evidence/current state/IAM after commit.

        Read-only, snapshot-consistent and authenticated; no external provider,
        signing, grant, session invalidation, root mutation or command replay.
        A completely absent case returns None; partial/conflicting state denies.
        """
        self.validate_actor(authenticated)
        client = getattr(self._db, "client", None)
        if client is None or not callable(getattr(client, "start_session", None)):
            raise FounderOwnerTransactionError("TRANSACTIONAL_DATABASE_REQUIRED")
        with client.start_session() as session:
            with session.start_transaction(read_concern=ReadConcern("snapshot"),
                                           write_concern=WriteConcern(w="majority", j=True),
                                           read_preference=ReadPreference.PRIMARY):
                self._current(authenticated, session)
                return self._receipt(session)

    def execute(self, *, authenticated: TenantAuthorizationContext,
                legal_entity_reference: str) -> FounderOwnerRecoveryResult:
        """Prepare outside Mongo, retry whole transactions, and reconcile by reads.

        This fixed one-case command has no caller-selectable grant payload.
        Existing matching command evidence returns the exact accepted result;
        equal state without that command evidence is never treated as replay.
        """
        self.validate_actor(authenticated)
        if legal_entity_reference != COMPANY_REGISTRATION:
            raise FounderOwnerTransactionError("AUTHENTICATED_FOUNDER_SCOPE_REQUIRED")
        existing = self.reconcile(authenticated=authenticated)
        if existing is not None:
            return existing
        request = TenantOwnershipVerificationRequest(TENANT, COMPANY_REGISTRATION,
            FOUNDER_PRINCIPAL, TenantOwnershipOperation.GOVERNED_RECOVERY,
            datetime.now(timezone.utc))
        verified = self._lifecycle.prepare(request)
        recovery = verified.recovery_authorization
        if (recovery is None or recovery.recovery_case_reference != COMMAND_ID
                or recovery.recovery_case_fingerprint != SOLO_FOUNDER_MANDATE_SHA256
                or verified.representation_mandate.mandate_reference != COMMAND_ID
                or verified.representation_mandate.mandate_fingerprint != SOLO_FOUNDER_MANDATE_SHA256):
            raise FounderOwnerTransactionError("FOUNDER_RECOVERY_MANDATE_MISMATCH")

        def commit_attempt(session: Any) -> FounderOwnerRecoveryResult:
            self._current(authenticated, session)
            accepted = self._receipt(session)
            if accepted is not None:
                return accepted
            now = datetime.now(timezone.utc)
            if not (timedelta(0) <= now - request.evaluated_at < timedelta(minutes=2)
                    and verified.ownership_control.effective_until is not None
                    and now < verified.ownership_control.effective_until
                    and verified.representation_mandate.effective_until is not None
                    and now < verified.representation_mandate.effective_until):
                raise FounderOwnerTransactionError("FOUNDER_RECOVERY_PREFLIGHT_EXPIRED")
            return self._repair.execute(request=request, evidence=verified,
                authenticated_principal_id=FOUNDER_PRINCIPAL, command_id=COMMAND_ID, session=session)

        def commit(session: Any) -> FounderOwnerRecoveryResult:
            try:
                return commit_attempt(session)
            except Exception as error:
                # Existing repositories translate infrastructure errors into
                # bounded domain errors. Preserve an underlying Mongo transient
                # label so with_transaction can restart ALL reads and writes.
                cause: BaseException | None = error
                for _ in range(8):
                    if cause is None:
                        break
                    if isinstance(cause, PyMongoError) and cause.has_error_label("TransientTransactionError"):
                        raise cause from None
                    cause = cause.__cause__
                raise

        try:
            with self._db.client.start_session() as session:
                result = session.with_transaction(commit,
                    read_concern=ReadConcern("snapshot"), write_concern=WriteConcern(w="majority", j=True),
                    read_preference=ReadPreference.PRIMARY)
        except PyMongoError as error:
            logger.error("FOUNDER_RECOVERY_TRANSACTION_RECONCILIATION_REQUIRED")
            raise FounderOwnerRecoveryReadbackRequired("FOUNDER_RECOVERY_OUTCOME_RECONCILIATION_REQUIRED") from error
        try:
            persisted = self.reconcile(authenticated=authenticated)
            if persisted != result:
                raise FounderOwnerTransactionError("OWNER_POST_COMMIT_READBACK_DENIED")
        except Exception as error:
            logger.error("FOUNDER_RECOVERY_POST_COMMIT_READBACK_REQUIRED")
            raise FounderOwnerRecoveryReadbackRequired("OWNER_POST_COMMIT_READBACK_REQUIRED") from error
        return result


__all__ = ["VERSION", "COMMAND_ID", "FounderOwnerTransactionError",
           "FounderOwnerRecoveryReadbackRequired", "FounderOwnerRecoveryTransaction"]

# ARTIFACT: tools/eos/auth/founder_owner_recovery_transaction.py
# VERSION: v1.1.1
# AUTHORITY BOUNDARY: Current GLOBAL MFA session plus independently verified recovery.
# TENANT POSTURE: Fixed canonical WILSY tenant, Founder principal, company and mandate.
# FAIL-CLOSED POSTURE: Stale session/evidence, mismatched receipts and unknown commit require denial/readback.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
