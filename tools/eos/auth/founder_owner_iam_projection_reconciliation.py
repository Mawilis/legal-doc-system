"""Exact-case Founder IAM projection reconciliation under verified existing EOS identity.

TITLE: WILSY EOS Founder IAM Projection Reconciliation
VERSION: v1.0.0-FOUNDER-IAM-PROJECTION-RECONCILIATION
AUTHORITY: Existing canonical EOS Founder designation, GLOBAL MFA session,
active tenant_owner business role and ENTERPRISE_ADMIN; signed resolution pin.
EPITOME: Repair one missing IAM role projection without creating or asserting
independently verified corporate ownership, CIPC directorship or employment.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/auth/founder_owner_iam_projection_reconciliation.py
COLLABORATION / OWNERSHIP: WILSY EOS authorization, Issue #300.
CERTIFICATION / UPDATE DATE: 2026-11-30
CHANGELOG: v1.0.0-FOUNDER-IAM-PROJECTION-RECONCILIATION introduces one-time,
source-reconciled audit event and atomic exact principal IAM projection repair.
COMPLIANCE: POPIA section 19; GDPR article 32; ISO 27001; SOC2 CC7.2.
SECURITY / PRIVACY POSTURE: No private keys, access codes or personal evidence bytes.
TENANT BOUNDARY: One historical canonical WILSY tenant and principal only.
AUTHORITY BOUNDARY: Explicit one-time reconciliation policy for an already
admitted Founder owner capacity. Not a generalized Tenant Owner fallback, not
tenant ownership provenance, and not authorization to create an employee.
TRANSACTION BOUNDARY: Fresh GLOBAL MFA currentness and all pre-existing EOS
facts checked in one caller-owned, majority-journaled Mongo transaction.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Final, cast

from pymongo import ASCENDING
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern
from pymongo.errors import PyMongoError

from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.auth.founder_owner_recovery_transaction import (
    FounderOwnerRecoveryTransaction, _session_authority,
)
from tools.eos.auth.principal_authority_repository import PrincipalAuthorityRepository
from tools.eos.auth.principal_status import PrincipalStatus
from tools.eos.auth.tenant_membership_repository import TenantMembershipRepository
from tools.eos.auth.tenant_membership import TenantMembershipStatus
from tools.eos.auth.tenant_business_role_repository import TenantBusinessRoleRepository
from tools.eos.auth.tenant_business_role import TenantBusinessRoleStatus
from tools.eos.auth.role_assignment import RoleAssignmentAuthority, RoleAssignmentStatus
from tools.eos.auth.role_assignment_repository import (
    RoleAssignmentRepository, RoleAssignmentNotFoundError,
)
from tools.eos.auth.tenant_ownership_signed_provider import FOUNDER_PRINCIPAL
from tools.eos.auth.tenant_ownership_trust_root_registry import (
    SOLO_FOUNDER_TENANT, SOLO_FOUNDER_RECOVERY_DECISION,
)
from tools.eos.auth.tenant_ownership_evidence_registry import (
    HISTORY_COLLECTION, CURRENT_COLLECTION,
)

VERSION: Final[str] = "v1.0.0-FOUNDER-IAM-PROJECTION-RECONCILIATION"
AUDIT_COLLECTION: Final[str] = "tenant_owner_iam_projection_reconciliations"
TENANT: Final[str] = SOLO_FOUNDER_TENANT
PRINCIPAL: Final[str] = FOUNDER_PRINCIPAL
COMMAND_ID: Final[str] = SOLO_FOUNDER_RECOVERY_DECISION + ":IAM-PROJECTION"
RESOLUTION_ENVELOPE: Final[str] = "9D81C861-9216-8132-8177-1206CD5FBC7B"
RESOLUTION_SHA256: Final[str] = "e0d93927e1af6750ef8c6af3c37f156e6fc6a54cd90784007414d27cd4db8362"
RESOLUTION_CERT_SHA256: Final[str] = "af299a2ee811b9cf4972fee6ef7d31f0aa5cee1bf403158e6ef92cf1cc1fc04c"
GOVERNANCE_ENVELOPE: Final[str] = "A901002A-9C5C-8645-835D-9FC227E27165"
GOVERNANCE_CERT_SHA256: Final[str] = "3082ecf2a0525f9718a7d092ad48501e6dafa69ffc047dfc4ca4a8df8db8ff25"


class FounderIAMProjectionError(RuntimeError):
    """Stable canonical IAM projection reconciliation denial without credentials."""


@dataclass(frozen=True, slots=True)
class FounderIAMProjectionReceipt:
    """Persisted IAM role and bounded audit reference; no ownership provenance."""

    tenant_id: str
    principal_id: str
    role_id: str
    status: str
    command_reference: str
    evidence_reference: str
    owner_evidence_admitted: bool = False


def _documentary_pin_matches(
    *, resolution_sha256: str, certificate_sha256: str,
    governance_certificate_sha256: str,
) -> bool:
    """Require exact reviewed evidence digests, not caller legal conclusions."""
    return (
        type(resolution_sha256) is str and resolution_sha256 == RESOLUTION_SHA256
        and type(certificate_sha256) is str and certificate_sha256 == RESOLUTION_CERT_SHA256
        and type(governance_certificate_sha256) is str
        and governance_certificate_sha256 == GOVERNANCE_CERT_SHA256
    )


def _readback(database: Any, *, session: Any) -> FounderIAMProjectionReceipt | None:
    """Read exact durable reconciliation event and role together; no inference."""
    audit = database[AUDIT_COLLECTION].find_one(
        {"command_id": COMMAND_ID, "tenant_id": TENANT},
        session=session,
    )
    try:
        role = RoleAssignmentRepository.resolve(
            PRINCIPAL, TENANT, "TENANT_OWNER", database["role_assignments"],
            session=session,
        )
    except RoleAssignmentNotFoundError:
        role = None
    if audit is None and role is None:
        return None
    if audit is None or role is None:
        raise FounderIAMProjectionError("IAM_RECONCILIATION_PARTIAL_STATE")
    if not (
        audit.get("principal_id") == PRINCIPAL
        and audit.get("role_id") == "TENANT_OWNER"
        and audit.get("resolution_sha256") == RESOLUTION_SHA256
        and audit.get("certificate_sha256") == RESOLUTION_CERT_SHA256
        and audit.get("governance_certificate_sha256") == GOVERNANCE_CERT_SHA256
        and audit.get("authority_basis") == "ACTIVE_EXISTING_FOUNDER_OWNER_CAPACITY"
        and audit.get("claimed_ownership_evidence_admitted") is False
        and role.status is RoleAssignmentStatus.ACTIVE
        and role.revision == 0
    ):
        raise FounderIAMProjectionError("IAM_RECONCILIATION_AUDIT_MISMATCH")
    return FounderIAMProjectionReceipt(
        TENANT, PRINCIPAL, role.role_id, role.status.value,
        COMMAND_ID, RESOLUTION_ENVELOPE,
    )


def _require_prior_owner_authority(database: Any, authenticated: TenantAuthorizationContext, session: Any) -> None:
    """Revalidate prior persisted Founder authority and MFA, not a role fallback."""
    FounderOwnerRecoveryTransaction.validate_actor(authenticated)
    identity = authenticated.identity
    if _session_authority(database).is_session_current(
        principal_id=PRINCIPAL, tenant_id=TENANT,
        session_reference=cast(str, identity.session_reference),
        session=session, expected_business_role="tenant_owner",
        expected_workspace_id="WILSY_HEADQUARTERS",
        expected_membership_revision=identity.membership_revision,
        expected_capacity_revision=identity.capacity_revision,
    ) is not True:
        raise FounderIAMProjectionError("FOUNDER_CURRENT_MFA_REQUIRED")
    principal = PrincipalAuthorityRepository.resolve(
        PRINCIPAL, database["principal_authorities"], session=session,
    )
    member = TenantMembershipRepository.resolve(
        PRINCIPAL, TENANT, database["tenant_memberships"], session=session,
    )
    business = TenantBusinessRoleRepository.resolve_business_role(
        PRINCIPAL, TENANT, "tenant_owner",
        database["tenant_business_roles"], session=session,
    )
    admin = RoleAssignmentRepository.resolve(
        PRINCIPAL, TENANT, "ENTERPRISE_ADMIN",
        database["role_assignments"], session=session,
    )
    if not (
        principal.status is PrincipalStatus.ACTIVE
        and member.status is TenantMembershipStatus.ACTIVE
        and business.status is TenantBusinessRoleStatus.ACTIVE
        and admin.status is RoleAssignmentStatus.ACTIVE
    ):
        raise FounderIAMProjectionError("FOUNDER_PERSISTED_AUTHORITY_NOT_CURRENT")
    designations = list(database["institutional_principal_designations"].find(
        {"tenant_id": TENANT, "designation": "Founder"},
        {"_id": 0, "principal_id": 1, "state": 1, "business_role": 1, "grants_permissions": 1},
        session=session,
    ).limit(2))
    if len(designations) != 1 or not (
        designations[0].get("principal_id") == PRINCIPAL
        and designations[0].get("state") == "ACTIVE"
        and designations[0].get("business_role") == "tenant_owner"
        and designations[0].get("grants_permissions") is False
    ):
        raise FounderIAMProjectionError("FOUNDER_DESIGNATION_NOT_CURRENT_OR_UNIQUE")


def reconcile_founder_iam_projection(
    *, database: Any, authenticated: TenantAuthorizationContext,
    resolution_sha256: str, certificate_sha256: str,
    governance_certificate_sha256: str,
) -> FounderIAMProjectionReceipt:
    """Restore exactly one missing Owner IAM projection with durable audit.

    This is a separately approved company policy for an already admitted
    historical Founder Owner, NOT a substitute for separately proving CIPC
    directorship or issuing canonical ownership-ledger evidence. Replay returns
    the same receipt only while the same original session remains current.
    """
    FounderOwnerRecoveryTransaction.validate_actor(authenticated)
    if not _documentary_pin_matches(
        resolution_sha256=resolution_sha256,
        certificate_sha256=certificate_sha256,
        governance_certificate_sha256=governance_certificate_sha256,
    ):
        raise FounderIAMProjectionError("FOUNDER_SIGNED_EVIDENCE_DIGEST_MISMATCH")
    if (
        database is None or getattr(database, "name", None) != "wilsy"
        or not callable(getattr(getattr(database, "client", None), "start_session", None))
    ):
        raise FounderIAMProjectionError("CANONICAL_TRANSACTIONAL_DATABASE_REQUIRED")
    database[AUDIT_COLLECTION].create_index(
        [("command_id", ASCENDING), ("tenant_id", ASCENDING)],
        name="founder_iam_projection_reconciliation_once", unique=True,
    )
    # Ensure role natural-key uniqueness outside Mongo transactions.
    RoleAssignmentRepository.ensure_indexes(database["role_assignments"])
    with database.client.start_session() as session:
        with session.start_transaction(
            read_concern=ReadConcern("snapshot"),
            write_concern=WriteConcern(w="majority", j=True),
            read_preference=ReadPreference.PRIMARY,
        ):
            _require_prior_owner_authority(database, authenticated, session)
            prior = _readback(database, session=session)
            if prior is not None:
                return prior
            # This is for a historyless IAM projection mismatch ONLY. Never
            # replace a legitimate, separately governed ownership ledger.
            history = database[HISTORY_COLLECTION].find_one(
                {"tenant_id": TENANT}, session=session,
            )
            current = database[CURRENT_COLLECTION].find_one(
                {"tenant_id": TENANT}, session=session,
            )
            if history is not None or current is not None:
                raise FounderIAMProjectionError("EXISTING_OWNERSHIP_LEDGER_REQUIRES_CANONICAL_RECOVERY")
            record = RoleAssignmentAuthority(
                PRINCIPAL, TENANT, "TENANT_OWNER",
                RoleAssignmentStatus.ACTIVE, 0,
            )
            RoleAssignmentRepository.insert(
                record, database["role_assignments"], session=session,
            )
            database[AUDIT_COLLECTION].insert_one({
                "command_id": COMMAND_ID,
                "tenant_id": TENANT,
                "principal_id": PRINCIPAL,
                "role_id": "TENANT_OWNER",
                "role_status": "ACTIVE",
                "authority_basis": "ACTIVE_EXISTING_FOUNDER_OWNER_CAPACITY",
                "resolution_envelope": RESOLUTION_ENVELOPE,
                "resolution_sha256": RESOLUTION_SHA256,
                "certificate_sha256": RESOLUTION_CERT_SHA256,
                "governance_envelope": GOVERNANCE_ENVELOPE,
                "governance_certificate_sha256": GOVERNANCE_CERT_SHA256,
                "claimed_ownership_evidence_admitted": False,
                "occurred_at": datetime.now(timezone.utc),
            }, session=session)
            receipt = _readback(database, session=session)
            if receipt is None:
                raise FounderIAMProjectionError("IAM_PROJECTION_POST_WRITE_READBACK_MISSING")
    return receipt


def read_founder_iam_projection(
    *, database: Any, authenticated: TenantAuthorizationContext,
) -> FounderIAMProjectionReceipt | None:
    """Authenticated snapshot readback; does not issue grants or replay writes."""
    FounderOwnerRecoveryTransaction.validate_actor(authenticated)
    if (
        database is None or getattr(database, "name", None) != "wilsy"
        or not callable(getattr(getattr(database, "client", None), "start_session", None))
    ):
        raise FounderIAMProjectionError("CANONICAL_TRANSACTIONAL_DATABASE_REQUIRED")
    with database.client.start_session() as session:
        with session.start_transaction(
            read_concern=ReadConcern("snapshot"),
            write_concern=WriteConcern(w="majority", j=True),
            read_preference=ReadPreference.PRIMARY,
        ):
            _require_prior_owner_authority(database, authenticated, session)
            return _readback(database, session=session)


__all__ = [
    "VERSION", "AUDIT_COLLECTION", "COMMAND_ID",
    "RESOLUTION_SHA256", "RESOLUTION_CERT_SHA256",
    "GOVERNANCE_CERT_SHA256", "FounderIAMProjectionError",
    "FounderIAMProjectionReceipt", "reconcile_founder_iam_projection",
    "read_founder_iam_projection",
]

# ARTIFACT: tools/eos/auth/founder_owner_iam_projection_reconciliation.py
# VERSION: v1.0.0-FOUNDER-IAM-PROJECTION-RECONCILIATION
# AUTHORITY BOUNDARY: Current WILSY Founder MFA and existing owner capacity only.
# TENANT POSTURE: Exact founder, tenant and missing IAM projection one-time.
# FAIL-CLOSED POSTURE: Tampered evidence, stale MFA, conflicting ownership/audit deny.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
