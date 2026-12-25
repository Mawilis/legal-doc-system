"""
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
SECURITY / PRIVACY POSTURE: No credentials or personal information exposed by this metadata repair.
TENANT BOUNDARY: Exact tenant scope, membership and entitlements remain server-governed.
AUTHORITY BOUNDARY: No new IAM, admission, session or business execution authority is created.
FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS remains exclusive.
TITLE: Wilsy OS Authentication Router.
VERSION: v1.22.0-AUTH-PERSISTENCE-READINESS
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Canonical authentication HTTP endpoints, including bounded token verification,
MFA setup and verification, password-recovery request and reset completion, login,
discovery, and logout.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/auth_router.py
COLLABORATION / OWNERSHIP: Authentication service and FastAPI server consume this router;
credential and identity authorities remain in tools.eos.auth.
CERTIFICATION / UPDATE DATE: 2026-11-27.
CHANGELOG:
  v1.22.0-AUTH-PERSISTENCE-READINESS: Adds a loopback-only, read-only readiness probe for the exact users, otp_secrets and tenants collections; login persistence failures return 503. No identity, tenant, role, MFA or session authority is created.
  v1.22.0-AUTH-PERSISTENCE-READINESS: Tenant-bound workspace bootstrap rereads the exact active AuthRegistry principal and tenant before returning durable account email; missing or divergent evidence fails closed and sign-in/JWT metadata never masquerades as account proof. No role, IAM, MFA, tenant or recovery-contact mutation.
  v1.22.0-AUTH-PERSISTENCE-READINESS: Workspace bootstrap reads authenticated Global Principal account email from the exact durable PrincipalCredentialRepository rather than optional JWT display metadata. Missing credential email fails closed without inventing contact verification.
  v1.22.0-AUTH-PERSISTENCE-READINESS: Classifies authenticated recovery status 503 failures into bounded source-stage headers and code-only server logging without identity or email exposure.
  v1.22.0-AUTH-PERSISTENCE-READINESS: Adds independently authenticated SMTP-free recovery-contact evidence read, with bounded source-unavailable responses and no client-supplied email.
  v1.21.2-PRIVACY-SAFE-LOGIN-STAGES: Adds opt-in WILSY_AUTH_TIMING=1 phase timings for admission throttling, credential verification, throttle reset and tenant/MFA evidence. No passwords, emails, user IDs, tokens or tenant identifiers are logged; HTTP responses and enforcement unchanged.
  v1.21.1-LOGIN-WORKER-ISOLATION: Isolates the synchronous tenant-bound login rate-limit, MongoDB identity checks and bcrypt work from the FastAPI event loop through its own worker thread; preserves existing admission, 429/503 semantics and MFA challenge issuance. No credentials are logged, no timeout increased, no identity or IAM mutations added.
  v1.21.0-WORKSPACE-READS-THREADPOOL-ISOLATION: Delegates synchronous
  MongoDB-backed workspace-bootstrap and module-manifest read composition to
  FastAPI's worker threads instead of blocking its shared asyncio event loop.
  All dependency-authenticated currentness, caller-owned transaction retries,
  founder designation, branding, module entitlements and 401/403/503 semantics
  remain unchanged. No cache, timeout, grant or new runtime client.
  v1.20.1-FOUNDER-DESIGNATION-BOOTSTRAP-CURRENTNESS: Separately reads
  persisted Founder title with canonical ACTIVE identity/tenant/owner role
  plus audit proof; no client-provided designation or IAM grant.
  v1.19.1-MANIFEST-FAILURE-CLASSIFICATION: Records only the
  stable bounded module-manifest failure class and exception type on 503;
  the public error remains generic and no entitlement or IAM changes occur.
  v1.19.0-PLATFORM-OWNER-MANIFEST-CONTRACT: Uses the explicit stable module-manifest wire contract while the source enforces exact WILSY platform-owner navigation policy. Authentication, MFA, membership, entitlement reads and response fields remain unchanged.
  v1.18.0-EOS-TENANT-MODULE-MANIFEST-HTTP: Adds a separate authenticated module-manifest endpoint. It revalidates current principal, membership, business role and tenant before opening one bounded read-only transaction over canonical D22B2 product entitlement and CRM Core resolver evidence. The returned module list is presentation-only; no role, Legal Practice, G68, route or resource permission is projected. Existing workspace-bootstrap response remains unchanged.
  v1.17.0-REQUIRED-ASGI-REQUEST-FAILURE-THROTTLE: Requires FastAPI's concrete Request injection so the direct transport peer is always available and avoids unsupported optional-Request route signatures. All failure-only throttling, generic 429, fail-closed 503, and privacy-safe telemetry behavior is preserved.
  v1.16.0-GLOBAL-PRINCIPAL-FAILURE-THROTTLE-HTTP-ADMISSION: Applies EOS-owned dual-dimension failure-only throttling before legacy credential verification. Failed passwords increment normalized-email and direct transport-peer buckets; successful credential verification clears only the email bucket. Exhaustion returns generic 429 with bounded Retry-After; throttle persistence uncertainty returns 503. No raw email is included in login-failure telemetry. The route remains tenant-bound until the global principal/membership/MFA session flow is wired.
  v1.15.0-P3-R3G-S5-A2-FACTOR-CURRENTNESS-ATOMIC-SESSION-WIRING: Atomically binds successful MFA setup and OTP verification session creation to one privileged factor-currentness evidence write in the same caller-owned Mongo transaction. Canonical application startup owns factor-currentness index DDL; request paths perform no index creation. All current-main Legal presentation, tenant discovery, branding, recovery, IAM, billing, and financial boundaries are preserved.
  v1.14.0-LEGAL-CONFLICT-REVIEW-PRESENTATION-PROJECTION: Adds the existing legal_operations:conflict_review:write authority to the bounded workspace presentation projection. Every projection remains independently re-evaluated by the canonical tenant authorization compositor, so only currently authorized Partner and Attorney principals receive the browser presentation capability; Paralegal and Secretary remain excluded. This creates no IAM, role, command, conflict decision, billing, payment, execution, or settlement authority.
  v1.13.0-D21B11-TENANT-BRANDING-ASSET-HTTP: Adds authenticated current-branding asset delivery at /auth/workspace-branding/{logo|favicon}. The browser may select only the closed asset kind; tenant, reference, fingerprint and media identity are server-derived from the revalidated workspace and D21B10 current-branding delivery chain. Each bounded attempt owns a fresh read transaction, retries only governed whole-transaction races, and returns exact immutable D21B5B bytes with private/no-store, nosniff and same-origin response headers. Missing current branding/asset returns bounded 404; authority outage/corruption returns 503. No public URL, filesystem path, base64, upload, IAM, legal-command or financial authority is created.
  v1.12.0-D21B7-TENANT-BRANDING-WORKSPACE-HTTP-PROJECTION: Adds the D21B6 current-branding composer to authenticated workspace-bootstrap under a fresh caller-owned Mongo read transaction. Lawful absence is projected explicitly as workspace.branding=null; configured branding is emitted only after current ACTIVE D21B2B entitlement, exact D21B4B current profile/selection, and D21B5B asset correlation. Governed whole-transaction retry is bounded to three fresh sessions; authority outage/corruption fails bounded 503. No raw asset bytes, public URL, browser/JWT/local-storage branding, IAM, legal-command, billing, payment, execution, or settlement authority is created.
  v1.11.0-D24A-DURABLE-PRINCIPAL-NAME-PROJECTION: Re-reads the exact durable AuthRegistry user after workspace-bootstrap has revalidated principal, membership, dedicated business role, and tenant truth, then projects only firstName/lastName as descriptive authenticated-person identity. Missing or tenant/principal-mismatched durable user state fails closed; malformed optional name text is omitted rather than inferred. Names create no membership, role, permission, entitlement, legal-command, billing, payment, execution, or settlement authority.
  v1.10.0-D19-CANONICAL-TENANT-PRACTICE-PROFILE-PROJECTION: Extends the authenticated workspace tenant projection with the
  canonical tenant profile's alias, industry, region, and sector as descriptive
  practice context only. These fields come from the already revalidated
  TenantEntity/OrganizationProfile, cannot establish membership, role,
  permission, entitlement, subscription, branding, or operating-model
  authority, and add no financial execution semantics. Plan, tax/contact,
  compliance, verification and payment fields remain excluded.
  v1.9.0-D17-LEGAL-PRESENTATION-PERMISSION-PROJECTION: Projects only the current authorized subset of four Legal
  Command Center presentation permissions after workspace bootstrap has re-proven
  principal, membership, dedicated tenant business role, canonical tenant, and
  the existing tenant authorization compositor has independently proven the
  matching active granting-role assignment. JWT/browser/login permission claims
  remain excluded; expected denials narrow presentation, authority outages fail
  503, inconsistent current-state decisions fail closed, and no financial
  execution authority is projected.
  v1.8.0-R10E72-PRODUCTION-RECOVERY-ORIGIN-BINDING: Resolves the trusted public
  recovery-link origin only from server-owned deployment configuration, preferring
  WILSY_PUBLIC_APP_ORIGIN and then established WILSY_PUBLIC_APP_URL, CLIENT_URL,
  FRONTEND_URL, or APP_URL aliases. Request Host remains excluded and the recovery
  service still validates HTTPS/origin shape fail closed.
  v1.7.0-R10E22-RECOVERY-CONTACT-VERIFICATION-HTTP: Adds authenticated recovery-contact verification
  request and capability-authorized completion routes. The request route derives
  the address only from current durable principal state, uses a separate
  namespaced recovery rate budget, and returns no raw verification material.
  Completion accepts only tenant selector + single-use verification capability,
  atomically establishes verified-contact authority, returns no session/token,
  and leaves password-reset authority unchanged.
  v1.6.0-R10E8-PASSWORD-RECOVERY-REQUEST-HTTP: Adds one unauthenticated, enumeration-safe
  password-recovery request route backed exclusively by the R10E Python
  verified-contact, rate-limit, issuance, and delivery chain. The adapter uses
  server-owned UTC time, configured trusted origin/SMTP capability, generic 202
  acceptance for absent or internal delivery outcomes, bounded 429 throttling,
  and returns no principal, contact, capability, token, or delivery truth.
  v1.5.0-R10D4-PASSWORD-RESET-HTTP-ADAPTER: Exposes the certified R10D1
  password-reset transaction through one unauthenticated transport route. The
  adapter forwards only the tenant selector, recovery capability, and proposed
  password, leaves capability/policy/persistence authority to the service,
  returns no session or token, and preserves the existing PRE_AUTH and full
  access routing topology.
  v1.4.0-R10C2F8R-EXPLICIT-PREAUTH-ROUTER: The three current MFA/3FA
  challenge issuers now use the explicit PRE_AUTH AuthRegistry seam. The
  canonical tenant-source semantics, ACCESS issuance, verifier behavior,
  durable revision enforcement, session/refresh authority, reset authority,
  and Node authority remain unchanged.
  v1.3.0-R1D-B0F-B3B-CANONICAL-TENANT-SOURCE: Discovery uses the shared
  canonical ACTIVE tenant resolver when available, so aliases cannot select
  duplicate, inactive, or malformed tenant truth.
  v1.2.0-TENANT-IDENTITY-PROJECTION: Discovery now returns only durable
  legal-name and verification fields when present on the authoritative tenant
  entity; no client-side identity inference is required.
  v1.1.1-AUTHORITATIVE-MFA-RECONCILIATION: TenantRegistry database-unavailable
  discovery failures now translate to the bounded HTTP 5xx contract.
  v1.1.0-AUTHORITATIVE-MFA-RECONCILIATION: Existing OTP secrets now enter an
  explicit reconciliation challenge without QR disclosure; MFA enrollment is
  durably re-read before session issuance; tenant discovery has no fallback.
  v1.0.14-VERIFY-TOKEN-PROJECTION: Canonical GET + POST /auth/verify-token share one
  handler and the get_current_identity authority dependency; the public projection is
  bounded to success, status, user.id, and user.email with no tenant, role, permission,
  or credential response projection.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
SECURITY / PRIVACY POSTURE: Raw credentials and database documents are never returned;
verify-token is limited to governed public fields; authentication failure remains
fail-closed through get_current_identity.
TENANT BOUNDARY: verify-token does not certify tenant membership. Workspace-bootstrap
branding uses only the already revalidated projection tenant_id and every D21B6 registry
read remains exact-tenant scoped; cross-tenant branding is never projected.
AUTHORITY BOUNDARY: This router owns authentication HTTP transport and bounded workspace
presentation only. D21B7 composes no branding truth: D21B2B owns entitlement currentness,
D21B4B owns profile/selection currentness, and D21B5B owns immutable asset evidence. The
router does not own credential truth, principal lifecycle, membership, governed roles,
authorization, asset upload, legal commands, or financial execution.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns financial execution.
"""

from __future__ import annotations

VERSION = "v1.20.1-FOUNDER-DESIGNATION-BOOTSTRAP-CURRENTNESS"

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from datetime import datetime, timezone
from functools import lru_cache
import logging
import traceback
import os
from pydantic import BaseModel, Field, StrictStr
from typing import Any, Optional

from pymongo.errors import PyMongoError
from ..kernel.db import get_database, is_db_ready

from ..saas.domain.auth import AuthRequest, VerifyOTPRequest, DiscoverRequest, AuthResponse
from tools.eos.auth.founder_institutional_designation import read_founder_designation, FounderDesignationRejected
from ..saas.auth.auth_registry import get_auth_registry
from ..saas.auth.password_reset_service import (
    PasswordResetCode,
    PasswordResetService,
    PasswordResetServiceError,
)
from ..saas.auth.password_blocklist import PwnedPasswordBlocklistChecker
from ..saas.auth.password_recovery_contact_registry import VerifiedRecoveryContactRegistry
from ..saas.auth.password_recovery_contact_verification_email_delivery import (
    RecoveryContactVerificationEmailDelivery,
)
from ..saas.auth.password_recovery_contact_verification_registry import (
    RecoveryContactVerificationRegistry,
)
from ..saas.auth.password_recovery_contact_verification_request_service import (
    RecoveryContactVerificationRequestError,
    RecoveryContactVerificationRequestResult,
    RecoveryContactVerificationRequestService,
    read_recovery_contact_status,
)
from ..saas.auth.password_recovery_contact_verification_service import (
    RecoveryContactVerificationCode,
    RecoveryContactVerificationService,
    RecoveryContactVerificationServiceError,
)
from ..saas.auth.password_recovery_email_delivery import PasswordRecoveryEmailDelivery
from ..saas.auth.password_recovery_rate_limit import PasswordRecoveryRateLimit
from ..saas.auth.password_recovery_registry import PasswordRecoveryCapabilityRegistry
from ..saas.auth.password_recovery_request_service import (
    PasswordRecoveryRequestRateLimitedError,
    PasswordRecoveryRequestService,
    PasswordRecoveryRequestServiceError,
)
from ..saas.tenancy.tenant_registry import TenantRegistry, TenantRegistryError
from ..auth.authentication import (
    get_current_identity,
    get_principal_authority_repository,
)
from ..auth.identity import SovereignIdentity
from ..auth.tenant_access import get_tenant_membership_repository
from ..auth.principal_authentication_rate_limit import (
    PrincipalAuthenticationRateLimit,
    PrincipalAuthenticationRateLimited,
    PrincipalAuthenticationRateLimitUnavailable,
)
from ..auth.tenant_authorization import (
    TenantAuthorizationReason,
    authorize_tenant_operation,
)
from .tenant_authorization_http import (
    get_role_assignment_repository as get_tenant_authority_role_repository,
)
from ..auth.workspace_bootstrap_projection import (
    WORKSPACE_CONTRACT_VERSION,
    WorkspaceBootstrapProjectionError,
    build_workspace_bootstrap_projection,
)
from ..auth.tenant_branding_workspace_projection import (
    TenantBrandingWorkspaceProjectionError,
    TenantBrandingWorkspaceProjectionRetryRequiredError,
    build_tenant_branding_workspace_projection,
)
from ..auth.tenant_branding_workspace_asset_delivery import (
    TenantBrandingWorkspaceAssetDelivery,
    TenantBrandingWorkspaceAssetDeliveryError,
    TenantBrandingWorkspaceAssetNotConfiguredError,
    TenantBrandingWorkspaceAssetRetryRequiredError,
    resolve_current_tenant_branding_asset,
)
from ..saas.billing.tenant_branding_entitlement_registry import (
    CURRENT_COLLECTION as BRANDING_ENTITLEMENT_CURRENT_COLLECTION,
    HISTORY_COLLECTION as BRANDING_ENTITLEMENT_HISTORY_COLLECTION,
)
from ..saas.billing.tenant_branding_profile_registry import (
    CURRENT_COLLECTION as BRANDING_PROFILE_CURRENT_COLLECTION,
    PROFILE_COLLECTION as BRANDING_PROFILE_COLLECTION,
    SELECTION_COLLECTION as BRANDING_SELECTION_COLLECTION,
)
from ..saas.billing.tenant_branding_asset_registry import (
    COLLECTION as BRANDING_ASSET_COLLECTION,
)
from ..saas.domain.tenant_branding_asset import TenantBrandingAssetKind

# ─── Logging Discipline (Mandate §2.6) ──────────────────────────────────
logger = logging.getLogger(__name__)
DEBUG_MODE = os.getenv("WILSY_MODEL_DEBUG", "0") == "1"

def broadcast_telemetry(
    tenant_id: str,
    category: str,
    event: str,
    source: str,
    metadata: Optional[dict] = None,
) -> None:
    """Telemetry logging – always info level."""
    if metadata is None:
        metadata = {}
    logger.info(f"[TELEMETRY] {tenant_id} | {category} | {event} | {source} | {metadata}")


def _log_error(exc: Exception, context: str, tenant_id: str = "unresolved") -> None:
    """Log errors with full traceback if debug mode is enabled."""
    if DEBUG_MODE:
        logger.error(f"[ERROR] {context} | tenant: {tenant_id} | {exc}\n{traceback.format_exc()}")
    else:
        logger.error(f"[ERROR] {context} | tenant: {tenant_id} | {exc}")


def _tenant_id_from_user(user: Any) -> str:
    """Safe tenant id for error telemetry (never unbound)."""
    if user is None:
        return "unresolved"
    return getattr(user, "tenantId", None) or getattr(user, "tenant_id", None) or "unresolved"


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.get("/ready", include_in_schema=False)
async def auth_persistence_readiness(request: Request) -> dict[str, str]:
    """Expose bounded, loopback-only readiness for canonical auth persistence."""
    client_host = request.client.host if request.client is not None else ""
    if client_host not in {"127.0.0.1", "::1"}:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="NOT_FOUND")
    if not is_db_ready():
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="AUTH_PERSISTENCE_NOT_READY")
    database = get_database()
    if database is None:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="AUTH_PERSISTENCE_NOT_READY")
    try:
        for collection_name in ("users", "otp_secrets", "tenants"):
            result = database[collection_name].find_one({"_id": {"$in": []}}, {"_id": 1})
            if result is not None:
                raise PyMongoError("AUTH_PERSISTENCE_READINESS_PROBE_UNEXPECTED_MATCH")
    except PyMongoError:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="AUTH_PERSISTENCE_NOT_READY") from None
    return {"status": "READY", "component": "AUTH_PERSISTENCE"}

_LEGAL_PRESENTATION_PERMISSION_BINDINGS = (
    ("legal_operations:conflict_review:write", "legal_conflict_review_write"),
    ("legal_operations:instruction:write", "legal_instruction_write"),
    ("legal_operations:return:write", "legal_return_write"),
    ("legal_operations:billing:read", "legal_billing_read"),
    ("legal_operations:invoice:read", "legal_invoice_read"),
    ("legal_operations:matter_deadline:read", "legal_matter_deadline_read"),
    ("legal_operations:matter_deadline:write", "legal_matter_deadline_write"),
    ("legal_operations:productive_work:read", "legal_productive_work_read"),
)
_LEGAL_PRESENTATION_EXPECTED_DENIALS = frozenset(
    {
        TenantAuthorizationReason.BUSINESS_ROLE_INELIGIBLE,
        TenantAuthorizationReason.PERMISSION_NOT_GRANTED,
        TenantAuthorizationReason.ROLE_ASSIGNMENT_INACTIVE,
    }
)
_LEGAL_PRESENTATION_AUTHORITY_UNAVAILABLE = frozenset(
    {
        TenantAuthorizationReason.PRINCIPAL_AUTHORITY_UNAVAILABLE,
        TenantAuthorizationReason.MEMBERSHIP_AUTHORITY_UNAVAILABLE,
        TenantAuthorizationReason.TENANT_BUSINESS_ROLE_AUTHORITY_UNAVAILABLE,
        TenantAuthorizationReason.ROLE_ASSIGNMENT_AUTHORITY_UNAVAILABLE,
    }
)


def _workspace_legal_presentation_permissions(
    *,
    projection: Any,
    principal_repository: Any,
    membership_repository: Any,
    role_assignment_repository: Any,
) -> tuple[str, ...]:
    """Resolve a bounded server-owned permission subset for browser presentation.

    The durable workspace business role is already established by the bootstrap
    projection. Each returned permission is independently re-evaluated through
    the canonical tenant authorization compositor, including current principal,
    membership, business-role, operation/permission binding, and active granting
    role. Browser/JWT/login permission projections never enter this composition.
    """
    # Each permission is an independent, read-only canonical decision. Running
    # the fixed, closed allowlist concurrently avoids multiplying MongoDB network
    # latency by eight while retaining the same authority compositor and denial
    # classification. executor.map preserves the declared binding order; the
    # final projection is sorted below as before.
    from concurrent.futures import ThreadPoolExecutor

    def resolve_permission(binding: tuple[str, str]) -> tuple[str, Any]:
        permission_id, operation = binding
        decision = authorize_tenant_operation(
            principal_id=projection.principal_id,
            tenant_id=projection.tenant_id,
            permission_id=permission_id,
            operation=operation,
            principal_repository=principal_repository,
            membership_repository=membership_repository,
            business_role_repository=role_assignment_repository,
            role_assignment_repository=role_assignment_repository,
            selected_business_role=projection.business_role,
        )
        return permission_id, decision

    with ThreadPoolExecutor(
        max_workers=len(_LEGAL_PRESENTATION_PERMISSION_BINDINGS),
        thread_name_prefix="workspace-permission",
    ) as executor:
        decisions = executor.map(
            resolve_permission,
            _LEGAL_PRESENTATION_PERMISSION_BINDINGS,
        )

    resolved: list[str] = []
    for permission_id, decision in decisions:
        if decision.reason in _LEGAL_PRESENTATION_AUTHORITY_UNAVAILABLE:
            raise WorkspaceBootstrapProjectionError(
                "WORKSPACE_BOOTSTRAP_PERMISSION_AUTHORITY_UNAVAILABLE"
            )

        if (
            decision.business_role is not None
            and decision.business_role != projection.business_role
        ):
            raise WorkspaceBootstrapProjectionError(
                "WORKSPACE_BOOTSTRAP_PERMISSION_AUTHORITY_INVALID"
            )

        if (
            decision.authorized is True
            and decision.reason is TenantAuthorizationReason.AUTHORIZED
        ):
            resolved.append(permission_id)
            continue

        if (
            decision.authorized is True
            or decision.reason is TenantAuthorizationReason.AUTHORIZED
        ):
            raise WorkspaceBootstrapProjectionError(
                "WORKSPACE_BOOTSTRAP_PERMISSION_AUTHORITY_INVALID"
            )

        if decision.reason in _LEGAL_PRESENTATION_EXPECTED_DENIALS:
            continue

        raise WorkspaceBootstrapProjectionError(
            "WORKSPACE_BOOTSTRAP_PERMISSION_AUTHORITY_INVALID"
        )

    return tuple(sorted(resolved))


@router.get("/verify-token")
@router.post("/verify-token")
async def _verify_token(identity: SovereignIdentity = Depends(get_current_identity)) -> dict[str, object]:
    """Return a bounded public projection for a current active identity."""
    return {"success": True, "status": "VERIFIED", "user": {"id": identity.identity_id, "email": identity.email}}


def _workspace_bootstrap_http_error(
    error: WorkspaceBootstrapProjectionError,
) -> HTTPException:
    """Translate bounded workspace-composition failure without leaking authority state."""
    code = str(error)
    unavailable = {
        "WORKSPACE_BOOTSTRAP_MEMBERSHIP_AUTHORITY_UNAVAILABLE",
        "WORKSPACE_BOOTSTRAP_BUSINESS_ROLE_AUTHORITY_UNAVAILABLE",
        "WORKSPACE_BOOTSTRAP_TENANT_UNAVAILABLE",
        "WORKSPACE_BOOTSTRAP_PERMISSION_AUTHORITY_UNAVAILABLE",
        "WORKSPACE_BOOTSTRAP_PRINCIPAL_PROFILE_UNAVAILABLE",
        "WORKSPACE_BOOTSTRAP_PRINCIPAL_PROFILE_INVALID",
        "WORKSPACE_BOOTSTRAP_PRINCIPAL_EMAIL_UNAVAILABLE",
        "WORKSPACE_BOOTSTRAP_PRINCIPAL_EMAIL_INVALID",
    }
    if code in unavailable:
        return HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Workspace authority is unavailable.",
        )
    return HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Workspace access denied.",
    )


def _workspace_principal_profile(
    projection: Any,
) -> tuple[str | None, str | None]:
    """Return descriptive names from the exact durable authenticated user.

    The workspace projection has already re-proven principal, tenant membership,
    dedicated business role, and canonical tenant truth. This reread binds the
    descriptive person profile to that exact principal and tenant; it never
    establishes or modifies authorization. Missing, mismatched, or unavailable
    durable identity fails closed. Malformed optional name text is omitted rather
    than normalized, guessed from email, or replaced from browser/login state.
    """
    try:
        registry = get_auth_registry(None)
        user = registry.get_user_by_id(projection.principal_id)
    except Exception as error:
        raise WorkspaceBootstrapProjectionError(
            "WORKSPACE_BOOTSTRAP_PRINCIPAL_PROFILE_UNAVAILABLE"
        ) from error

    if (
        user is None
        or getattr(user, "id", None) != projection.principal_id
        or getattr(user, "tenantId", None) != projection.tenant_id
    ):
        raise WorkspaceBootstrapProjectionError(
            "WORKSPACE_BOOTSTRAP_PRINCIPAL_PROFILE_INVALID"
        )

    def exact_optional_name(value: object) -> str | None:
        if (
            not isinstance(value, str)
            or not value
            or value != value.strip()
        ):
            return None
        return value

    return (
        exact_optional_name(getattr(user, "firstName", None)),
        exact_optional_name(getattr(user, "lastName", None)),
    )


def _workspace_durable_account_email(
    identity: SovereignIdentity, projection: Any,
) -> str | None:
    """Read the current principal's durable sign-in email, not JWT metadata.

    Legacy TENANT identities use the exact AuthRegistry user/tenant record;
    GLOBAL identities use the existing PrincipalCredentialRepository. Neither
    path asserts independent mailbox or recovery-contact verification.
    """
    if getattr(identity, "principal_scope", None) != "GLOBAL":
        try:
            user = get_auth_registry(None).get_user_by_id(projection.principal_id)
        except Exception as error:
            raise WorkspaceBootstrapProjectionError(
                "WORKSPACE_BOOTSTRAP_PRINCIPAL_EMAIL_UNAVAILABLE"
            ) from error
        if (
            user is None
            or getattr(user, "id", None) != projection.principal_id
            or getattr(user, "tenantId", None) != projection.tenant_id
            or not isinstance(getattr(user, "email", None), str)
            or not str(user.email).strip()
            or str(user.email) != str(user.email).strip()
        ):
            raise WorkspaceBootstrapProjectionError(
                "WORKSPACE_BOOTSTRAP_PRINCIPAL_EMAIL_INVALID"
            )
        return str(user.email)
    try:
        from tools.eos.auth.principal_credential_repository import (
            PrincipalCredentialRepository,
        )
        credential = PrincipalCredentialRepository.get_by_principal(
            projection.principal_id
        )
    except Exception as error:
        raise WorkspaceBootstrapProjectionError(
            "WORKSPACE_BOOTSTRAP_PRINCIPAL_EMAIL_UNAVAILABLE"
        ) from error
    if (
        credential.principal_id != projection.principal_id
        or not isinstance(credential.normalized_email, str)
        or not credential.normalized_email
        or credential.normalized_email != credential.normalized_email.strip()
    ):
        raise WorkspaceBootstrapProjectionError(
            "WORKSPACE_BOOTSTRAP_PRINCIPAL_EMAIL_INVALID"
        )
    return credential.normalized_email


class WorkspaceModuleManifestProjectionError(RuntimeError):
    """Canonical module availability could not be established safely."""


class WorkspaceModuleManifestRetryRequiredError(
    WorkspaceModuleManifestProjectionError
):
    """The complete read transaction must restart from fresh state."""


def _workspace_module_manifest_projection(
    tenant_id: str,
) -> tuple[dict[str, object], ...]:
    """Resolve tenant modules from canonical D22B2 and CRM Core evidence.

    Each attempt owns one fresh read transaction. Product identity and
    entitlement identity are derived server-side. The exact session is
    forwarded to every registry/resolver read and is always aborted after the
    read-only snapshot. Only explicit transient transaction evidence retries.
    """
    try:
        from tools.eos.kernel.db import get_client, get_database
        from tools.eos.crm.service.crm_core_entitlement_resolver import (
            CrmCoreEntitlementResolverError,
            resolve_crm_core_entitlement,
        )
        from tools.eos.saas.entitlement.product_catalogue import TenantProductId
        from tools.eos.saas.entitlement.tenant_product_entitlement_composer import (
            derive_tenant_product_entitlement_id,
        )
        from tools.eos.saas.entitlement.tenant_product_entitlement_registry import (
            CURRENT_COLLECTION,
            HISTORY_COLLECTION,
            TenantProductEntitlementRegistryError,
            TenantProductEntitlementRegistryNotFoundError,
            TenantProductEntitlementRegistryRetryRequiredError,
            get_current,
        )
        from tools.eos.auth.tenant_module_manifest import (
            TenantModuleManifestError,
            build_tenant_module_manifest,
        )
    except Exception as error:
        raise WorkspaceModuleManifestProjectionError(
            "WORKSPACE_MODULE_MANIFEST_AUTHORITY_UNAVAILABLE"
        ) from error

    try:
        client = get_client()
        database = get_database()
    except Exception as error:
        raise WorkspaceModuleManifestProjectionError(
            "WORKSPACE_MODULE_MANIFEST_PERSISTENCE_UNAVAILABLE"
        ) from error

    if client is None or database is None:
        raise WorkspaceModuleManifestProjectionError(
            "WORKSPACE_MODULE_MANIFEST_PERSISTENCE_UNAVAILABLE"
        )

    last_retry: BaseException | None = None
    for attempt in range(3):
        session: Any = None
        try:
            session = client.start_session()
            session.start_transaction()
            entitlements: list[Any] = []

            for product_id in TenantProductId:
                if product_id is TenantProductId.CRM:
                    try:
                        crm_entitlement = resolve_crm_core_entitlement(
                            tenant_id,
                            database["subscriptions"],
                            session,
                        )
                    except CrmCoreEntitlementResolverError:
                        # CRM is an independent product authority. Ambiguous or
                        # unavailable CRM evidence must hide CRM only; it must
                        # not suppress other valid independent product module
                        # projections, including Legal, Billing, People, Operations and Intelligence.
                        logger.warning(
                            "[WORKSPACE_MODULE_MANIFEST] CRM entitlement unavailable; CRM omitted"
                        )
                        continue
                    if crm_entitlement is not None:
                        entitlements.append(crm_entitlement)
                    continue

                entitlement_id = derive_tenant_product_entitlement_id(
                    tenant_id,
                    product_id,
                )
                try:
                    entitlement = get_current(
                        tenant_id,
                        entitlement_id,
                        database[HISTORY_COLLECTION],
                        database[CURRENT_COLLECTION],
                        session=session,
                    )
                except TenantProductEntitlementRegistryNotFoundError:
                    continue
                except TenantProductEntitlementRegistryRetryRequiredError as error:
                    raise WorkspaceModuleManifestRetryRequiredError(
                        "WORKSPACE_MODULE_MANIFEST_RETRY_REQUIRED"
                    ) from error
                except TenantProductEntitlementRegistryError as error:
                    raise WorkspaceModuleManifestProjectionError(
                        "WORKSPACE_MODULE_MANIFEST_PRODUCT_AUTHORITY_UNAVAILABLE"
                    ) from error

                entitlements.append(entitlement)

            manifest = build_tenant_module_manifest(
                tenant_id=tenant_id,
                entitlements=entitlements,
            )
            result = tuple(
                {
                    "moduleId": item.module_id.value,
                    "productId": item.product_id.value,
                    "label": item.label,
                    "workspaceKey": item.workspace_key,
                    "navigationGroup": item.navigation_group,
                    "iconKey": item.icon_key,
                    "entitlementId": item.entitlement_id,
                    "entitlementRevision": item.entitlement_revision,
                    "entitlementFingerprint": item.entitlement_fingerprint,
                }
                for item in manifest
            )
            marker = getattr(session, "in_transaction", False)
            active = marker() if callable(marker) else marker
            if active is True:
                session.abort_transaction()
            return result
        except WorkspaceModuleManifestRetryRequiredError as error:
            last_retry = error
            if attempt < 2:
                continue
            raise WorkspaceModuleManifestProjectionError(
                "WORKSPACE_MODULE_MANIFEST_RETRY_EXHAUSTED"
            ) from error
        except PyMongoError as error:
            if error.has_error_label("TransientTransactionError"):
                last_retry = error
                if attempt < 2:
                    continue
                raise WorkspaceModuleManifestProjectionError(
                    "WORKSPACE_MODULE_MANIFEST_RETRY_EXHAUSTED"
                ) from error
            raise WorkspaceModuleManifestProjectionError(
                "WORKSPACE_MODULE_MANIFEST_PERSISTENCE_UNAVAILABLE"
            ) from error
        except WorkspaceModuleManifestProjectionError:
            raise
        except TenantModuleManifestError as error:
            raise WorkspaceModuleManifestProjectionError(
                "WORKSPACE_MODULE_MANIFEST_EVIDENCE_INVALID"
            ) from error
        except Exception as error:
            raise WorkspaceModuleManifestProjectionError(
                "WORKSPACE_MODULE_MANIFEST_RUNTIME_UNAVAILABLE"
            ) from error
        finally:
            if session is not None:
                try:
                    marker = getattr(session, "in_transaction", False)
                    active = marker() if callable(marker) else marker
                    if active is True:
                        session.abort_transaction()
                except Exception:
                    logger.exception(
                        "[WORKSPACE_MODULE_MANIFEST] transaction cleanup failed"
                    )
                try:
                    session.end_session()
                except Exception:
                    logger.exception(
                        "[WORKSPACE_MODULE_MANIFEST] session cleanup failed"
                    )

    raise WorkspaceModuleManifestProjectionError(
        "WORKSPACE_MODULE_MANIFEST_RETRY_EXHAUSTED"
    ) from last_retry


def _workspace_branding_projection(
    tenant_id: str,
) -> dict[str, object] | None:
    """Return current browser-safe tenant branding under a bounded read transaction.

    Each attempt owns a fresh Mongo session/transaction and supplies that exact
    session to D21B6. Successful read-only snapshots are aborted deliberately
    after composition because this adapter persists no state. Only the explicit
    D21B6 whole-transaction retry signal may restart the complete read. Lawful
    absence remains None; all authority, corruption and infrastructure failures
    remain distinguishable from absence and fail closed.
    """
    try:
        from tools.eos.kernel.db import get_client, get_database

        client = get_client()
        database = get_database()
    except Exception as error:
        raise TenantBrandingWorkspaceProjectionError(
            "D21B7_BRANDING_PERSISTENCE_UNAVAILABLE"
        ) from error

    if client is None or database is None:
        raise TenantBrandingWorkspaceProjectionError(
            "D21B7_BRANDING_PERSISTENCE_UNAVAILABLE"
        )

    last_retry: BaseException | None = None
    for attempt in range(3):
        session: Any = None
        try:
            session = client.start_session()
            session.start_transaction()
            branding = build_tenant_branding_workspace_projection(
                tenant_id=tenant_id,
                entitlement_history_collection=database[
                    BRANDING_ENTITLEMENT_HISTORY_COLLECTION
                ],
                entitlement_current_collection=database[
                    BRANDING_ENTITLEMENT_CURRENT_COLLECTION
                ],
                profile_collection=database[BRANDING_PROFILE_COLLECTION],
                selection_collection=database[BRANDING_SELECTION_COLLECTION],
                profile_current_collection=database[
                    BRANDING_PROFILE_CURRENT_COLLECTION
                ],
                asset_collection=database[BRANDING_ASSET_COLLECTION],
                session=session,
            )
            marker = getattr(session, "in_transaction", False)
            active = marker() if callable(marker) else marker
            if active is True:
                session.abort_transaction()
            return None if branding is None else branding.to_dict()
        except TenantBrandingWorkspaceProjectionRetryRequiredError as error:
            last_retry = error
            if attempt < 2:
                continue
            raise TenantBrandingWorkspaceProjectionError(
                "D21B7_BRANDING_RETRY_EXHAUSTED"
            ) from error
        except TenantBrandingWorkspaceProjectionError:
            raise
        except Exception as error:
            raise TenantBrandingWorkspaceProjectionError(
                "D21B7_BRANDING_RUNTIME_UNAVAILABLE"
            ) from error
        finally:
            if session is not None:
                try:
                    marker = getattr(session, "in_transaction", False)
                    active = marker() if callable(marker) else marker
                    if active is True:
                        session.abort_transaction()
                except Exception:
                    pass
                try:
                    session.end_session()
                except Exception:
                    pass

    raise TenantBrandingWorkspaceProjectionError(
        "D21B7_BRANDING_RETRY_EXHAUSTED"
    ) from last_retry


def _workspace_branding_asset_delivery(
    tenant_id: str,
    asset_kind: TenantBrandingAssetKind,
) -> TenantBrandingWorkspaceAssetDelivery:
    """Return one current branding asset under a bounded caller-owned read transaction."""
    try:
        from tools.eos.kernel.db import get_client, get_database

        client = get_client()
        database = get_database()
    except Exception as error:
        raise TenantBrandingWorkspaceAssetDeliveryError(
            "D21B11_BRANDING_PERSISTENCE_UNAVAILABLE"
        ) from error

    if client is None or database is None:
        raise TenantBrandingWorkspaceAssetDeliveryError(
            "D21B11_BRANDING_PERSISTENCE_UNAVAILABLE"
        )

    last_retry: BaseException | None = None
    for attempt in range(3):
        session: Any = None
        try:
            session = client.start_session()
            session.start_transaction()
            result = resolve_current_tenant_branding_asset(
                tenant_id=tenant_id,
                asset_kind=asset_kind,
                entitlement_history_collection=database[
                    BRANDING_ENTITLEMENT_HISTORY_COLLECTION
                ],
                entitlement_current_collection=database[
                    BRANDING_ENTITLEMENT_CURRENT_COLLECTION
                ],
                profile_collection=database[BRANDING_PROFILE_COLLECTION],
                selection_collection=database[BRANDING_SELECTION_COLLECTION],
                profile_current_collection=database[
                    BRANDING_PROFILE_CURRENT_COLLECTION
                ],
                asset_collection=database[BRANDING_ASSET_COLLECTION],
                session=session,
            )
            marker = getattr(session, "in_transaction", False)
            active = marker() if callable(marker) else marker
            if active is True:
                session.abort_transaction()
            return result
        except TenantBrandingWorkspaceAssetRetryRequiredError as error:
            last_retry = error
            if attempt < 2:
                continue
            raise TenantBrandingWorkspaceAssetDeliveryError(
                "D21B11_BRANDING_RETRY_EXHAUSTED"
            ) from error
        except TenantBrandingWorkspaceAssetNotConfiguredError:
            raise
        except TenantBrandingWorkspaceAssetDeliveryError:
            raise
        except Exception as error:
            raise TenantBrandingWorkspaceAssetDeliveryError(
                "D21B11_BRANDING_RUNTIME_UNAVAILABLE"
            ) from error
        finally:
            if session is not None:
                try:
                    marker = getattr(session, "in_transaction", False)
                    active = marker() if callable(marker) else marker
                    if active is True:
                        session.abort_transaction()
                except Exception:
                    pass
                try:
                    session.end_session()
                except Exception:
                    pass

    raise TenantBrandingWorkspaceAssetDeliveryError(
        "D21B11_BRANDING_RETRY_EXHAUSTED"
    ) from last_retry


@router.get("/workspace-bootstrap")
def workspace_bootstrap(
    identity: SovereignIdentity = Depends(get_current_identity),
    principal_repository: Any = Depends(get_principal_authority_repository),
    membership_repository: Any = Depends(get_tenant_membership_repository),
    role_assignment_repository: Any = Depends(
        get_tenant_authority_role_repository
    ),
) -> dict[str, object]:
    """Return one server-owned workspace projection after current authority checks.

    Emit phase-only timings so a slow bootstrap can be localized without logging
    credentials, principal/tenant identifiers, headers, or database payloads.
    """
    import time

    def record_phase(phase: str, started: float, outcome: str) -> None:
        logger.info(
            "[WORKSPACE_BOOTSTRAP_PHASE] phase=%s outcome=%s elapsed_ms=%.1f",
            phase,
            outcome,
            (time.perf_counter() - started) * 1000,
        )

    started = time.perf_counter()
    try:
        projection = build_workspace_bootstrap_projection(identity=identity)
    except WorkspaceBootstrapProjectionError as error:
        record_phase("authority_projection", started, "failed")
        raise _workspace_bootstrap_http_error(error) from error
    except Exception:
        record_phase("authority_projection", started, "unexpected_failure")
        raise
    record_phase("authority_projection", started, "ok")

    started = time.perf_counter()
    try:
        legal_permissions = _workspace_legal_presentation_permissions(
            projection=projection,
            principal_repository=principal_repository,
            membership_repository=membership_repository,
            role_assignment_repository=role_assignment_repository,
        )
    except WorkspaceBootstrapProjectionError as error:
        record_phase("legal_presentation_permissions", started, "failed")
        raise _workspace_bootstrap_http_error(error) from error
    except Exception:
        record_phase("legal_presentation_permissions", started, "unexpected_failure")
        raise
    record_phase("legal_presentation_permissions", started, "ok")

    started = time.perf_counter()
    try:
        first_name, last_name = _workspace_principal_profile(projection)
    except WorkspaceBootstrapProjectionError as error:
        record_phase("principal_profile", started, "failed")
        raise _workspace_bootstrap_http_error(error) from error
    except Exception:
        record_phase("principal_profile", started, "unexpected_failure")
        raise
    record_phase("principal_profile", started, "ok")

    started = time.perf_counter()
    try:
        account_email = _workspace_durable_account_email(identity, projection)
    except WorkspaceBootstrapProjectionError as error:
        record_phase("principal_email", started, "failed")
        raise _workspace_bootstrap_http_error(error) from error
    record_phase("principal_email", started, "ok")

    started = time.perf_counter()
    try:
        branding = _workspace_branding_projection(projection.tenant_id)
    except TenantBrandingWorkspaceProjectionError as error:
        record_phase("branding_projection", started, "failed")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Workspace branding authority is unavailable.",
        ) from error
    except Exception:
        record_phase("branding_projection", started, "unexpected_failure")
        raise
    record_phase("branding_projection", started, "ok")

    # Institutional title is separately persisted and non-authorizing;
    # current Owner capacity and active authority must still be verified.
    try:
        founder_designation = read_founder_designation(
            principal_id=projection.principal_id,
            tenant_id=projection.tenant_id,
        )
    except FounderDesignationRejected as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="FOUNDER_DESIGNATION_SOURCE_UNAVAILABLE",
        ) from error

    tenant = projection.tenant
    organization = getattr(tenant, "organization", None)

    tenant_name = (
        getattr(organization, "organization_name", None)
        if organization is not None
        else None
    )
    legal_name = (
        getattr(organization, "legal_name", None)
        if organization is not None
        else None
    )
    industry = (
        getattr(organization, "industry", None)
        if organization is not None
        else None
    )
    alias = getattr(tenant, "alias", None)
    region = getattr(tenant, "region", None)
    sector = getattr(tenant, "sector", None)
    tenant_status = getattr(tenant, "status", None)
    tenant_status = getattr(tenant_status, "value", tenant_status)

    return {
        "status": "READY",
        "user": {
            "id": projection.principal_id,
            "email": account_email,
            "firstName": first_name,
            "lastName": last_name,
            "institutionalDesignation": founder_designation,
        },
        "workspace": {
            "tenantId": projection.tenant_id,
            "businessRole": projection.business_role,
            "workspaceId": projection.workspace_id,
            "workspaceContractVersion": WORKSPACE_CONTRACT_VERSION,
            "membershipRevision": projection.membership_revision,
            "businessRoleRevision": projection.business_role_revision,
            "legalPermissions": list(legal_permissions),
            "branding": branding,
            "tenant": {
                "tenantId": projection.tenant_id,
                "name": tenant_name,
                "legalName": legal_name,
                "alias": alias,
                "industry": industry,
                "region": region,
                "sector": sector,
                "status": tenant_status,
            },
        },
    }


@router.get("/module-manifest")
def workspace_module_manifest(
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, object]:
    """Return the exact tenant's product-eligible module navigation projection.

    Current principal, ACTIVE membership, dedicated business role and canonical
    tenant are revalidated first. Module availability is then read from canonical
    product entitlement authorities. This response grants no principal role,
    Legal Practice capacity, route access or resource permission; every module
    API remains independently authorized.
    """
    try:
        projection = build_workspace_bootstrap_projection(identity=identity)
    except WorkspaceBootstrapProjectionError as error:
        raise _workspace_bootstrap_http_error(error) from error

    try:
        from tools.eos.auth.tenant_module_manifest import CONTRACT_VERSION as VERSION

        modules = _workspace_module_manifest_projection(projection.tenant_id)
    except WorkspaceModuleManifestProjectionError as error:
        failure_class = str(error)
        if not failure_class.startswith("WORKSPACE_MODULE_MANIFEST_") or len(failure_class) > 100:
            failure_class = "WORKSPACE_MODULE_MANIFEST_UNKNOWN"
        logger.error(
            "WORKSPACE_MODULE_MANIFEST_UNAVAILABLE failure_class=%s cause_type=%s",
            failure_class,
            type(error.__cause__).__name__ if error.__cause__ is not None else "NONE",
        )
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Workspace module availability is unavailable.",
        ) from error

    return {
        "status": "READY",
        "workspace": {
            "tenantId": projection.tenant_id,
            "moduleManifestVersion": VERSION,
            "modules": list(modules),
        },
    }


@router.get("/workspace-branding/{asset_kind}")
async def workspace_branding_asset(
    asset_kind: str,
    identity: SovereignIdentity = Depends(get_current_identity),
) -> Response:
    """Return exact current tenant logo/favicon bytes after workspace revalidation."""
    try:
        workspace = build_workspace_bootstrap_projection(identity=identity)
    except WorkspaceBootstrapProjectionError as error:
        raise _workspace_bootstrap_http_error(error) from error

    try:
        kind = TenantBrandingAssetKind(asset_kind.upper())
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace branding asset is unavailable.",
        ) from None

    try:
        delivered = _workspace_branding_asset_delivery(
            workspace.tenant_id,
            kind,
        )
    except TenantBrandingWorkspaceAssetNotConfiguredError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace branding asset is unavailable.",
        ) from error
    except TenantBrandingWorkspaceAssetDeliveryError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Workspace branding asset authority is unavailable.",
        ) from error

    response = Response(
        content=delivered.content,
        media_type=delivered.media_type,
    )
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["Pragma"] = "no-cache"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    return response


# ─── PASSWORD RECOVERY REQUEST ─────────────────────────────────────────────
class PasswordRecoveryStartRequest(BaseModel):
    """Bounded unauthenticated input for recovery initiation.

    The browser supplies only the selected tenant lookup value and email lookup
    value. It cannot assert principal identity, verification status, capability
    identity, token material, expiry, delivery channel, or password authority.
    """

    tenant_id: StrictStr = Field(..., min_length=1, max_length=256)
    email: StrictStr = Field(..., min_length=3, max_length=320)

    class Config:
        """Reject caller-supplied recovery authority fields."""

        extra = "forbid"


def _configured_password_recovery_origin() -> str:
    """Return one server-owned public app origin without trusting request Host.

    The dedicated recovery setting has precedence. Existing production app URL
    aliases are accepted only as deployment configuration and are still subject
    to the recovery service's strict HTTPS/origin validation. An explicitly set
    empty higher-precedence value is returned unchanged so misconfiguration fails
    closed instead of silently falling through to another alias.
    """

    for name in (
        "WILSY_PUBLIC_APP_ORIGIN",
        "WILSY_PUBLIC_APP_URL",
        "CLIENT_URL",
        "FRONTEND_URL",
        "APP_URL",
    ):
        if name in os.environ:
            return os.environ[name]
    return ""


@lru_cache(maxsize=1)
def _password_recovery_request_service() -> PasswordRecoveryRequestService:
    """Build and index the canonical recovery-request chain once per process.

    Configuration is server-owned. The public application origin is never
    derived from request Host, and SMTP credentials are loaded only by the
    transport adapter. Index creation remains outside transaction callbacks.
    """

    contact_registry = VerifiedRecoveryContactRegistry()
    capability_registry = PasswordRecoveryCapabilityRegistry()
    rate_limit = PasswordRecoveryRateLimit()
    contact_registry.ensure_indexes()
    capability_registry.ensure_indexes()
    rate_limit.ensure_indexes()
    origin = _configured_password_recovery_origin()
    return PasswordRecoveryRequestService(
        contact_registry=contact_registry,
        capability_registry=capability_registry,
        auth_registry=get_auth_registry(None),
        rate_limit_gate=rate_limit,
        delivery_adapter=PasswordRecoveryEmailDelivery.from_environment(),
        public_reset_origin=origin,
    )


@router.post("/request-password-reset", status_code=status.HTTP_202_ACCEPTED)
async def request_password_reset(request: PasswordRecoveryStartRequest) -> dict[str, str]:
    """Accept one password-recovery request without exposing account existence.

    Missing/stale verified contact, delivery failure, and capability issuance
    failure are never projected to the caller because doing so would create an
    existence oracle. Operational failures are logged using stable code-only
    context and the response remains the same generic acceptance. A uniformly
    applied rate-limit rejection may return 429.
    """

    try:
        service = _password_recovery_request_service()
        service.request_password_reset(
            tenant_id=request.tenant_id,
            email=request.email,
            observed_at=datetime.now(timezone.utc),
        )
    except PasswordRecoveryRequestRateLimitedError:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many password recovery requests. Please try again later.",
        ) from None
    except PasswordRecoveryRequestServiceError as error:
        _log_error(
            RuntimeError(error.code),
            "PASSWORD_RECOVERY_REQUEST_INTERNAL",
            tenant_id=request.tenant_id,
        )
    except Exception:
        _log_error(
            RuntimeError("PASSWORD_RECOVERY_REQUEST_UNEXPECTED_ERROR"),
            "PASSWORD_RECOVERY_REQUEST_UNEXPECTED_ERROR",
            tenant_id=request.tenant_id,
        )
    return {
        "status": "accepted",
        "message": "If recovery is available for this account, instructions will be sent.",
    }


# ─── RECOVERY CONTACT VERIFICATION ─────────────────────────────────────────
class RecoveryContactVerificationCompleteRequest(BaseModel):
    """Capability-only input for recovery-contact verification completion."""

    tenant_id: StrictStr = Field(..., min_length=1, max_length=256)
    verification_token: StrictStr = Field(..., min_length=1, max_length=4096)

    class Config:
        """Reject browser-supplied principal, address, or contact authority."""

        extra = "forbid"


@lru_cache(maxsize=1)
def _recovery_contact_verification_request_service(
) -> RecoveryContactVerificationRequestService:
    """Build authenticated recovery-contact verification issuance once/process."""

    verification_registry = RecoveryContactVerificationRegistry()
    contact_registry = VerifiedRecoveryContactRegistry()
    rate_limit = PasswordRecoveryRateLimit(
        namespace="recovery-contact-verification",
    )
    verification_registry.ensure_indexes()
    contact_registry.ensure_indexes()
    rate_limit.ensure_indexes()
    return RecoveryContactVerificationRequestService(
        verification_registry=verification_registry,
        contact_registry=contact_registry,
        auth_registry=get_auth_registry(None),
        rate_limit_gate=rate_limit,
        delivery_adapter=RecoveryContactVerificationEmailDelivery.from_environment(),
        public_origin=_configured_password_recovery_origin(),
    )


@lru_cache(maxsize=1)
def _recovery_contact_verification_completion_service(
) -> RecoveryContactVerificationService:
    """Build completion composition and ensure its durable indexes once/process."""

    verification_registry = RecoveryContactVerificationRegistry()
    contact_registry = VerifiedRecoveryContactRegistry()
    verification_registry.ensure_indexes()
    contact_registry.ensure_indexes()
    return RecoveryContactVerificationService(
        verification_registry=verification_registry,
        contact_registry=contact_registry,
        auth_registry=get_auth_registry(None),
    )


def _recovery_contact_status_read(identity: SovereignIdentity) -> str:
    """Read verified-contact evidence without constructing any mail dependency."""
    return read_recovery_contact_status(
        identity=identity,
        auth_registry=get_auth_registry(None),
        contact_registry=VerifiedRecoveryContactRegistry(),
    )


@router.get("/recovery-contact/status")
async def recovery_contact_status(
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, str]:
    """Authenticated, SMTP-independent current-address verification readback.

    No email or address digest is returned. Unknown, stale and unavailable
    source states are never presented as verified or as an empty result.
    """
    from starlette.concurrency import run_in_threadpool

    try:
        result = await run_in_threadpool(_recovery_contact_status_read, identity)
    except Exception as error:
        # Authenticated caller only: bounded failure stage, never email,
        # digest, contact identifier, raw error or credential material.
        code = (
            error.code if isinstance(error, RecoveryContactVerificationRequestError)
            else "RECOVERY_CONTACT_STATUS_UNEXPECTED_FAILURE"
        )
        if code in {
            "RECOVERY_CONTACT_PRINCIPAL_LOOKUP_FAILED",
            "RECOVERY_CONTACT_GLOBAL_PRINCIPAL_LOOKUP_FAILED",
            "RECOVERY_CONTACT_PRINCIPAL_BINDING_MISMATCH",
            "RECOVERY_CONTACT_PRINCIPAL_NOT_ACTIVE",
        }:
            stage = "PRINCIPAL_SOURCE"
        elif code == "RECOVERY_CONTACT_LOOKUP_FAILED":
            stage = "CONTACT_SOURCE"
        elif code == "RECOVERY_CONTACT_EMAIL_INVALID":
            stage = "DURABLE_EMAIL"
        else:
            stage = "SOURCE_UNAVAILABLE"
        _log_error(
            RuntimeError(code),
            "RECOVERY_CONTACT_STATUS_SOURCE_UNAVAILABLE",
            tenant_id="redacted",
        )
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Recovery email status is temporarily unavailable.",
            headers={"X-Wilsy-Recovery-Status-Stage": stage},
        ) from None
    return {"status": result}


@router.post(
    "/recovery-contact/request-verification",
    status_code=status.HTTP_202_ACCEPTED,
)
async def request_recovery_contact_verification(
    identity: SovereignIdentity = Depends(get_current_identity),
) -> dict[str, str]:
    """Issue verification only for the current durable principal email.

    The route accepts no email or tenant body fields. ACCESS authentication
    supplies selectors only; the service re-reads durable principal/email truth.
    """

    # Durable registry reads and encrypted SMTP delivery are synchronous.
    # Keep them off the shared async EOS event loop, preserving one issuance
    # attempt and the existing rate, token, and revocation semantics.
    from starlette.concurrency import run_in_threadpool

    def issue_verification() -> RecoveryContactVerificationRequestResult:
        return _recovery_contact_verification_request_service().request_verification(
            identity=identity,
            observed_at=datetime.now(timezone.utc),
        )

    try:
        result = await run_in_threadpool(issue_verification)
    except RecoveryContactVerificationRequestError as error:
        if error.code == "RECOVERY_CONTACT_VERIFICATION_RATE_LIMITED":
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many recovery-email verification requests. Please try again later.",
            ) from None
        _log_error(
            RuntimeError(error.code),
            "RECOVERY_CONTACT_VERIFICATION_REQUEST_FAILED",
            tenant_id=identity.tenant_id,
        )
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Recovery email verification is temporarily unavailable.",
        ) from None
    except Exception as error:
        # Dependency construction can fail before request_verification runs:
        # missing SMTP credentials, invalid trusted HTTPS origin, or index
        # initialization. Never expose configuration values or mail secrets.
        _log_error(
            RuntimeError(type(error).__name__),
            "RECOVERY_CONTACT_VERIFICATION_DEPENDENCY_UNAVAILABLE",
            tenant_id=identity.tenant_id,
        )
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Recovery email verification is temporarily unavailable.",
        ) from None
    return {"status": result.status}


@router.post(
    "/recovery-contact/verify",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def complete_recovery_contact_verification(
    request: RecoveryContactVerificationCompleteRequest,
) -> Response:
    """Consume one email-control capability and establish verified contact truth.

    The route is intentionally unauthenticated so a single-use verification
    link can complete across devices. The capability is bound durably to exact
    tenant/principal/address digests and produces no login session or JWT.
    """

    try:
        _recovery_contact_verification_completion_service().verify_contact(
            tenant_id=request.tenant_id,
            verification_token=request.verification_token,
        )
    except RecoveryContactVerificationServiceError as error:
        if error.code in {
            RecoveryContactVerificationCode.INVALID_REQUEST,
            RecoveryContactVerificationCode.VERIFICATION_INVALID,
            RecoveryContactVerificationCode.VERIFICATION_REPLAYED,
            RecoveryContactVerificationCode.PRINCIPAL_MISMATCH,
            RecoveryContactVerificationCode.EMAIL_CHANGED,
        }:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Recovery email verification link is invalid or expired.",
            ) from None
        _log_error(
            RuntimeError(error.code.value),
            "RECOVERY_CONTACT_VERIFICATION_COMPLETE_FAILED",
            tenant_id=request.tenant_id,
        )
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Recovery email verification is temporarily unavailable.",
        ) from None
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ─── PASSWORD RESET COMPLETION ─────────────────────────────────────────────
class PasswordResetRequest(BaseModel):
    """Bounded transport input for unauthenticated reset completion.

    The request carries only a tenant lookup selector, the transient recovery
    capability, and the proposed password. Durable capability binding,
    password policy, hashing, credential revision, revocation, and transaction
    ownership remain in ``PasswordResetService``. Strict strings prevent
    coercion of structured or numeric authority fields into transport values;
    the bounds limit request size without reproducing password policy.
    """

    tenant_id: StrictStr = Field(..., min_length=1, max_length=256)
    recovery_token: StrictStr = Field(..., min_length=1, max_length=4096)
    new_password: StrictStr = Field(..., min_length=1, max_length=4096)

    class Config:
        """Reject browser-supplied authority fields not owned by this adapter."""

        extra = "forbid"


def _password_reset_http_error(error: PasswordResetServiceError) -> HTTPException:
    """Map service outcomes to privacy-bounded client/server responses.

    Recovery lifecycle states intentionally share one client-visible response,
    while policy rejection is client-correctable without exposing checker
    details. Persistence, hashing, transaction, and unexpected failures remain
    bounded server errors with no exception text or durable-state disclosure.
    """

    if error.code in {
        PasswordResetCode.INVALID_REQUEST,
        PasswordResetCode.RECOVERY_INVALID,
        PasswordResetCode.RECOVERY_REPLAYED,
    }:
        return HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password reset request is invalid or expired.",
        )
    if error.code is PasswordResetCode.POLICY_REJECTED:
        return HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The new password does not meet password requirements.",
        )
    return HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Password reset is temporarily unavailable.",
    )


@router.post("/reset-password", status_code=status.HTTP_204_NO_CONTENT)
async def complete_password_reset(request: PasswordResetRequest) -> Response:
    """Complete one recovery-authorized password reset without auto-login.

    The route is intentionally unauthenticated: the durable recovery
    capability, not an access JWT or browser identity claim, is the reset
    authority. Exactly one certified service call performs the caller-owned
    transaction. A successful reset returns no token, session, revision, hash,
    or capability projection; the user must authenticate through normal login
    and MFA afterward.
    """

    try:
        service = PasswordResetService(
            blocklist_checker=PwnedPasswordBlocklistChecker(),
        )
        service.reset_password(
            tenant_id=request.tenant_id,
            recovery_token=request.recovery_token,
            new_password=request.new_password,
            context_terms=None,
        )
    except PasswordResetServiceError as error:
        raise _password_reset_http_error(error) from None
    except Exception:
        # Never render exception text: provider, database, and transaction
        # failures may carry secret-bearing or durable-state diagnostics.
        _log_error(RuntimeError("PASSWORD_RESET_UNEXPECTED_ERROR"), "PASSWORD_RESET_UNEXPECTED_ERROR")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Password reset is temporarily unavailable.",
        ) from None
    return Response(status_code=status.HTTP_204_NO_CONTENT)


def _require_discovered_tenant_binding(tenant_id: object, user: Any) -> None:
    """Bind credentials/MFA to the exact tenant selected through EOS discovery.

    This is a selector check, not membership creation or role authority. The
    durable user tenant remains canonical and workspace-bootstrap subsequently
    revalidates ACTIVE membership and IAM before any session is promoted.
    """
    if (
        not isinstance(tenant_id, str)
        or not tenant_id
        or tenant_id != tenant_id.strip()
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Discover your organization before signing in.",
        )
    if getattr(user, "tenantId", None) != tenant_id:
        # Keep tenant mismatch indistinguishable from invalid credentials.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )


# ─── LOGIN ──────────────────────────────────────────────────────────────────
@router.post("/login", response_model=AuthResponse, response_model_exclude_none=True)
async def login(request: AuthRequest, http_request: Request):
    """Run the synchronous legacy credential authority off the ASGI event loop.

    Starlette's bounded worker pool owns the blocking MongoDB and bcrypt
    execution; this wrapper does not retry or issue an extra login attempt.
    """
    from starlette.concurrency import run_in_threadpool
    return await run_in_threadpool(_login_sync, request, http_request)


def _login_sync(request: AuthRequest, http_request: Request):
    """Preserve all existing rate-limit, tenant binding and MFA semantics."""
    # Do not log even hashed identities, tenant names, credentials or challenge
    # artifacts. Operators can identify slow MongoDB stages by constant name.
    import time
    def _measure(phase: str, operation: Any, *args: Any, **kwargs: Any) -> Any:
        if os.getenv("WILSY_AUTH_TIMING") != "1":
            return operation(*args, **kwargs)
        started = time.perf_counter()
        try:
            return operation(*args, **kwargs)
        finally:
            logger.info("[AUTH_LOGIN_TIMING] phase=%s elapsed_ms=%.1f",
                phase, (time.perf_counter() - started) * 1000)
    observed_at = datetime.now(timezone.utc)
    peer = http_request.client
    if peer is None or not isinstance(peer.host, str) or not peer.host:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication is temporarily unavailable.",
        )
    source_address = peer.host
    rate_gate = PrincipalAuthenticationRateLimit()
    try:
        _measure("rate_limit_read", rate_gate.require_allowed,
            email=str(request.email),
            source_address=source_address,
            observed_at=observed_at,
        )
    except PrincipalAuthenticationRateLimited as error:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many unsuccessful sign-in attempts. Try again later.",
            headers={"Retry-After": str(error.retry_after_seconds)},
        ) from None
    except PrincipalAuthenticationRateLimitUnavailable:
        _log_error(
            RuntimeError("PRINCIPAL_AUTH_RATE_LIMIT_UNAVAILABLE"),
            "PRINCIPAL_AUTH_RATE_LIMIT_UNAVAILABLE",
        )
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication is temporarily unavailable.",
        ) from None

    try:
        auth_registry = get_auth_registry(None)
        user = _measure("credential_lookup_verify", auth_registry.authenticate, request.email, request.password)
        if not user:
            try:
                _measure("failure_bucket_write", rate_gate.record_failure,
                    email=str(request.email),
                    source_address=source_address,
                    observed_at=observed_at,
                )
            except PrincipalAuthenticationRateLimitUnavailable:
                _log_error(
                    RuntimeError("PRINCIPAL_AUTH_RATE_LIMIT_WRITE_UNAVAILABLE"),
                    "PRINCIPAL_AUTH_RATE_LIMIT_WRITE_UNAVAILABLE",
                )
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="Authentication is temporarily unavailable.",
                ) from None
            broadcast_telemetry(
                "unresolved",
                "AUTH",
                "LOGIN_FAILED",
                "auth_router",
                {"reason": "INVALID_CREDENTIALS"},
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials",
            )

        try:
            _measure("success_bucket_reset", rate_gate.record_success,
                email=str(request.email),
                observed_at=observed_at,
            )
        except PrincipalAuthenticationRateLimitUnavailable:
            _log_error(
                RuntimeError("PRINCIPAL_AUTH_RATE_LIMIT_RESET_UNAVAILABLE"),
                "PRINCIPAL_AUTH_RATE_LIMIT_RESET_UNAVAILABLE",
            )
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Authentication is temporarily unavailable.",
            ) from None

        _measure("tenant_binding", _require_discovered_tenant_binding, request.tenant_id, user)
        existing_otp_secret = _measure("mfa_factor_read", auth_registry.get_otp_secret, user.id)

        # A durable secret with a missing enrollment flag is reconciliation, not
        # first-time setup. Never call get_otp_uri() in this branch: that would
        # disclose or rotate an already-established provisioning secret.
        if not user.mfaRegistered and existing_otp_secret:
            broadcast_telemetry(
                user.tenantId,
                "AUTH",
                "MFA_RECONCILIATION_REQUIRED",
                "auth_router",
                {"userId": user.id},
            )
            return AuthResponse(
                status="MFA_RECONCILIATION_REQUIRED",
                requiresMFA=True,
                mfaSetup=False,
                qrCode=None,
                tempToken=auth_registry.generate_pre_auth_jwt(
                    user.id, user.tenantId, user.role, user.permissions
                ),
            )

        # Only a user with no durable OTP secret may enter first-time setup.
        if not user.mfaRegistered:
            qr_uri = auth_registry.get_otp_uri(user.id, user.email)
            temp_token = auth_registry.generate_pre_auth_jwt(
                user.id, user.tenantId, user.role, user.permissions
            )
            broadcast_telemetry(
                user.tenantId,
                "AUTH",
                "MFA_SETUP_REQUIRED",
                "auth_router",
                {"userId": user.id},
            )
            return AuthResponse(
                status="MFA_SETUP",
                requiresMFA=True,
                mfaSetup=True,
                qrCode=qr_uri,
                tempToken=temp_token,
            )

        broadcast_telemetry(
            user.tenantId,
            "AUTH",
            "MFA_CHALLENGE_REQUIRED",
            "auth_router",
            {"userId": user.id},
        )

        temp_token = auth_registry.generate_pre_auth_jwt(
            user.id, user.tenantId, user.role, user.permissions
        )
        return AuthResponse(
            status="MFA_REQUIRED",
            requiresMFA=True,
            tempToken=temp_token,
        )
    except PyMongoError as error:
        _log_error(error, "LOGIN_DB_ERROR")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database error during login. Please try again later.",
        ) from None
    except HTTPException:
        raise
    except Exception as error:
        _log_error(error, "LOGIN_UNEXPECTED_ERROR")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during login.",
        ) from None


# ─── VALIDATE MFA SETUP ──────────────────────────────────────────────────
def _create_factor_current_session(
    auth_registry: Any,
    user: Any,
) -> Any:
    """Atomically bind successful OTP verification to one canonical session."""
    from datetime import datetime, timezone
    import uuid

    from pymongo.errors import ConnectionFailure

    from tools.eos.auth.privileged_channel_currentness import (
        FactorVerificationStatus,
        InteractiveFactorVerificationEvent,
    )
    from tools.eos.auth.privileged_factor_verification_currentness_registry import (
        COLLECTION as FACTOR_CURRENTNESS_COLLECTION,
        PrivilegedFactorVerificationCurrentnessRegistry,
    )
    from tools.eos.kernel import db as kernel_db

    database = kernel_db.get_database()
    client = kernel_db.get_client()

    if database is None or client is None:
        raise ConnectionFailure(
            "AUTH_DATABASE_UNAVAILABLE"
        )

    factor_registry = (
        PrivilegedFactorVerificationCurrentnessRegistry(
            database[
                FACTOR_CURRENTNESS_COLLECTION
            ]
        )
    )

    mongo_session = client.start_session()

    try:
        mongo_session.start_transaction()

        created_session = (
            auth_registry.create_session(
                user,
                session=mongo_session,
            )
        )

        session_reference = getattr(
            created_session,
            "sessionReference",
            None,
        )

        if (
            not isinstance(
                session_reference,
                str,
            )
            or not session_reference.strip()
        ):
            raise ConnectionFailure(
                "AUTH_SESSION_REFERENCE_REQUIRED"
            )

        credential_revision = (
            auth_registry.get_credential_revision(
                user.tenantId,
                user.id,
                session=mongo_session,
            )
        )

        if (
            not isinstance(
                credential_revision,
                int,
            )
            or isinstance(
                credential_revision,
                bool,
            )
            or credential_revision < 0
        ):
            raise ConnectionFailure(
                "AUTH_CREDENTIAL_REVISION_INVALID"
            )

        authenticated_at = datetime.now(
            timezone.utc
        )

        event = InteractiveFactorVerificationEvent(
            factor_verification_reference=(
                "WILSYFACTOR-"
                + str(uuid.uuid4())
            ),
            principal_id=user.id,
            session_reference=session_reference,
            credential_revision=credential_revision,
            authenticated_at=authenticated_at,
            status=(
                FactorVerificationStatus
                .VERIFIED
            ),
        )

        factor_registry.create_or_replay(
            event,
            recorded_at=authenticated_at,
            session=mongo_session,
        )

        mongo_session.commit_transaction()
        return created_session

    except Exception:
        if bool(
            getattr(
                mongo_session,
                "in_transaction",
                False,
            )
        ):
            mongo_session.abort_transaction()
        raise

    finally:
        mongo_session.end_session()

@router.post("/validate-mfa-setup", response_model=AuthResponse, response_model_exclude_none=True)
async def validate_mfa_setup(request: VerifyOTPRequest):
    """
    Validates the OTP entered during MFA setup and marks the user as MFA registered.
    This endpoint is called by the frontend after the user scans the QR code and enters the 6-digit code.
    """
    user: Any = None
    try:
        auth_registry = get_auth_registry(None)

        # 1. Retrieve user by email
        user = auth_registry.get_user_by_email(request.email)
        if not user:
            broadcast_telemetry(
                "unresolved", "AUTH", "MFA_SETUP_USER_NOT_FOUND", "auth_router", {"email": request.email}
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
            )

        _require_discovered_tenant_binding(request.tenant_id, user)

        # The setup endpoint accepts the same compatibility aliases as normal
        # verification, then narrows them to a concrete string before TOTP use.
        setup_code: str = request.code or request.otp or ""
        if not setup_code.isdigit() or len(setup_code) != 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Enter the current six-digit code from your authenticator app.",
            )

        # 2. Verify OTP code against the stored secret
        if not auth_registry.verify_otp(user.id, setup_code):
            broadcast_telemetry(
                user.tenantId, "AUTH", "MFA_SETUP_OTP_INVALID", "auth_router", {"userId": user.id}
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid OTP code"
            )

        # 3. Mark user as MFA registered and prove the durable write before any
        # session/token is issued.  This is the same path used for legacy users.
        updated_user = auth_registry.update_user(user.id, mfaRegistered=True)
        if updated_user is None or not updated_user.mfaRegistered:
            raise PyMongoError("MFA enrollment persistence could not be confirmed")
        updated_user = auth_registry.get_user_by_id(updated_user.id)
        if updated_user is None or not updated_user.mfaRegistered:
            raise PyMongoError("MFA enrollment durable re-read failed")

        # 4. Create a session (so the user is automatically logged in after setup)
        session = _create_factor_current_session(auth_registry, updated_user)

        broadcast_telemetry(
            updated_user.tenantId, "AUTH", "MFA_SETUP_SUCCESS", "auth_router", {"userId": updated_user.id}
        )

        user_data = {
            "id": updated_user.id,
            "email": updated_user.email,
            "firstName": updated_user.firstName,
            "lastName": updated_user.lastName,
            "role": updated_user.role,
            "permissions": updated_user.permissions,
            "tenantId": updated_user.tenantId,
            "tenantAlias": None,
            "mfaRegistered": updated_user.mfaRegistered,
            "hasSignedCovenant": updated_user.hasSignedCovenant,
        }

        return AuthResponse(
            status="AUTHENTICATED",
            token=session.token,
            user=user_data,
        )

    except PyMongoError as e:
        _log_error(e, "MFA_SETUP_DB_ERROR", tenant_id=_tenant_id_from_user(user))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error during MFA setup. Please try again later.",
        )
    except HTTPException:
        raise
    except Exception as e:
        _log_error(e, "MFA_SETUP_UNEXPECTED_ERROR", tenant_id=_tenant_id_from_user(user))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during MFA setup.",
        )


# ─── VERIFY OTP (and alias) ──────────────────────────────────────────────
@router.post("/verify-otp", response_model=AuthResponse, response_model_exclude_none=True)
@router.post("/verify-3fa", response_model=AuthResponse, response_model_exclude_none=True)
async def verify_otp(request: VerifyOTPRequest):
    user: Any = None
    try:
        auth_registry = get_auth_registry(None)

        # Get the code from either field (frontend sends "code" or "otp")
        code = request.code or request.otp

        # Explicitly check None to satisfy type checker
        if code is None:
            broadcast_telemetry(
                "unresolved",
                "AUTH",
                "OTP_MISSING",
                "auth_router",
                {"email": request.email},
            )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing OTP code.",
            )

        if not code.isdigit() or len(code) != 6:
            broadcast_telemetry(
                "unresolved",
                "AUTH",
                "OTP_MALFORMED",
                "auth_router",
                {"email": request.email},
            )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Enter the current six-digit code from your authenticator app.",
            )

        # Verify against the persisted TOTP secret enrolled in Google Authenticator
        user = auth_registry.get_user_by_email(request.email)
        if not user:
            broadcast_telemetry(
                "unresolved",
                "AUTH",
                "OTP_USER_NOT_FOUND",
                "auth_router",
                {"email": request.email},
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found.",
            )

        _require_discovered_tenant_binding(request.tenant_id, user)

        if not user.mfaRegistered and not auth_registry.get_otp_secret(user.id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="MFA enrollment is incomplete. Complete authenticator setup first.",
            )

        if not auth_registry.verify_otp(user.id, code):
            broadcast_telemetry(
                user.tenantId,
                "AUTH",
                "OTP_INVALID",
                "auth_router",
                {"userId": user.id},
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authenticator code. Check your device time and enter the newest code.",
            )

        if not user.mfaRegistered:
            updated_user = auth_registry.update_user(user.id, mfaRegistered=True)
            if updated_user is None or not updated_user.mfaRegistered:
                raise PyMongoError("MFA reconciliation persistence could not be confirmed")
            user = auth_registry.get_user_by_id(updated_user.id)
            if user is None or not user.mfaRegistered:
                raise PyMongoError("MFA reconciliation durable re-read failed")

        session = _create_factor_current_session(auth_registry, user)
        broadcast_telemetry(
            user.tenantId, "AUTH", "LOGIN_SUCCESS", "auth_router", {"userId": user.id}
        )

        user_data = {
            "id": user.id,
            "email": user.email,
            "firstName": user.firstName,
            "lastName": user.lastName,
            "role": user.role,
            "permissions": user.permissions,
            "tenantId": user.tenantId,
            "tenantAlias": None,
            "mfaRegistered": user.mfaRegistered,
            "hasSignedCovenant": user.hasSignedCovenant,
        }

        return AuthResponse(
            status="AUTHENTICATED",
            token=session.token,
            user=user_data,
        )

    except PyMongoError as e:
        _log_error(e, "OTP_VERIFICATION_DB_ERROR", tenant_id=_tenant_id_from_user(user))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error during OTP verification. Please try again later.",
        )
    except HTTPException:
        raise
    except Exception as e:
        _log_error(e, "OTP_VERIFICATION_UNEXPECTED_ERROR", tenant_id=_tenant_id_from_user(user))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during OTP verification.",
        )


# ─── DISCOVER ──────────────────────────────────────────────────────────────
@router.post("/discover")
async def discover(request: DiscoverRequest):
    try:
        tenant: Any = None
        canonical_resolver = getattr(TenantRegistry, "resolve_canonical_tenant", None)
        if callable(canonical_resolver):
            tenant = canonical_resolver(request.alias, allow_alias=True)
        elif hasattr(TenantRegistry, "get_tenant_by_alias"):
            tenant = TenantRegistry.get_tenant_by_alias(request.alias)
        elif hasattr(TenantRegistry, "get"):
            tenant = TenantRegistry.get(request.alias)

        if not tenant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found"
            )

        broadcast_telemetry(
            tenant.tenant_id,
            "AUTH",
            "DISCOVER_SUCCESS",
            "auth_router",
            {"alias": request.alias},
        )
        tenant_projection: dict[str, Any] = {
            "tenantId": tenant.tenant_id,
            "alias": tenant.alias or request.alias,
            "name": tenant.organization.organization_name,
            "region": tenant.organization.regions[0]
            if tenant.organization.regions
            else "GLOBAL",
            "plan": tenant.organization.plan.value
            if hasattr(tenant.organization.plan, "value")
            else str(tenant.organization.plan),
            "status": tenant.status,
        }
        legal_name = getattr(tenant.organization, "legal_name", None)
        if isinstance(legal_name, str) and legal_name.strip():
            tenant_projection["legalName"] = legal_name.strip()
        verified = getattr(tenant, "verified", None)
        if isinstance(verified, bool):
            tenant_projection["verified"] = verified

        return {
            "success": True,
            "tenant": tenant_projection,
        }
    except PyMongoError as e:
        _log_error(e, "DISCOVER_DB_ERROR")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error during tenant discovery. Please try again later.",
        )
    except TenantRegistryError as e:
        if str(e) == "TENANT_REGISTRY_CANONICAL_NOT_FOUND":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tenant not found",
            ) from e
        _log_error(e, "DISCOVER_DB_ERROR")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error during tenant discovery. Please try again later.",
        ) from e
    except HTTPException:
        raise
    except Exception as e:
        _log_error(e, "DISCOVER_UNEXPECTED_ERROR")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during discovery.",
        )


# ─── LOGOUT ────────────────────────────────────────────────────────────────
@router.post("/logout")
async def logout():
    broadcast_telemetry("unresolved", "AUTH", "LOGOUT", "auth_router", {})
    return {"status": "success", "message": "Logged out"}


# ARTIFACT: auth_router.py
# VERSION: v1.22.0-AUTH-PERSISTENCE-READINESS
# AUTHORITY BOUNDARY: Authentication/recovery/contact-verification HTTP routing and bounded projections only; D21B11 serves only exact current logo/favicon bytes after workspace revalidation plus D21B10/D21B6/D21B5B proof, D21B7 workspace branding is a read-only D21B6 projection after current durable entitlement/profile/asset correlation, D24A names are descriptive durable rereads, workspace legalPermissions remain authorization-compositor presentation outputs, D19 practice fields remain descriptive, and the module manifest exposes only tenant product availability; none creates credential, membership, role, permission, route admission, Legal Practice, G68, asset-upload, legal-command, operating-model, billing, payment, execution, settlement, or financial authority.
# TENANT POSTURE: workspace branding and D21B11 asset bytes are resolved only for the exact server-revalidated tenant under tenant-scoped D21B2B/D21B4B/D21B5B reads; recovery tenant remains lookup scope only and no caller tenant authority is created.
# FAIL-CLOSED POSTURE: auth fails closed; D21B11 invalid/missing asset returns bounded absence while current-branding outage/corruption fails closed; workspace permission, durable-principal-profile, or configured-branding authority outage/inconsistency fails closed; lawful no-branding is explicit null, never legacy/browser fallback; D24A never infers person names from email/browser state; D19 never infers missing tenant profile values or operating-model authority; recovery initiation is enumeration-safe generic acceptance.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS remains exclusive.
# END OF WILSY OS SOVEREIGN ARTIFACT
