/**
 * TITLE: WILSY OS Sovereign Application Root
 * VERSION: v20.26.0-HEADQUARTERS-FOOTER-OWNERSHIP
 * CHANGELOG: v20.26.0-HEADQUARTERS-FOOTER-OWNERSHIP suppresses the outer authenticated footer on the Headquarters route for every capacity because the mounted Headquarters workspace owns its footer; this prevents duplicate system footers on partner and HR My Work handoffs.
 * CHANGELOG: v20.25.0-HEADQUARTERS-MY-WORK-MOUNT-REUSE routes generic My Work entry points through the existing /headquarters?section=my-work workspace, retains the mounted Headquarters controller, and carries source focus through the URL; the legacy /my-work path redirects without creating a second workspace mount.
 * CHANGELOG: v20.24.0-DAILY-ATTENTION-MY-WORK-FRESH-HANDOFF carries an explicit refresh intent when Daily Attention opens the full My Work queue; the destination performs a fresh exact-session EOS read instead of reusing a pre-handoff snapshot.
 * CHANGELOG: v20.23.0-MY-WORK-ABORT-RECOVERY retries the global active-work projection after a superseded shared read; transient AbortError no longer leaves the Daily Attention badge empty until the next minute poll.
 * CHANGELOG: v20.22.0-MY-WORK-INVALIDATION-READ-DEDUPE shares the post-invalidation exact-session EOS refresh across global chrome subscribers; invalidation already supersedes stale reads, so subscribers must not force-abort one another.
 * CHANGELOG: v20.21.2-CANONICAL-FOUNDER-APPROVAL-SCOPE retains the exact canonical WILSY tenant Owner boundary for the exceptional Founder compensating-approval workspace, matching EOS policy while the general Headquarters and People shell remains tenant-scoped.
 * CHANGELOG: v20.21.1-DESIGNATION-BOUND-FOUNDER-HANDOFF requires the explicit Founder institutional designation only for the legacy Founder-to-People handoff event; ordinary tenant Owner/HR operating-capacity navigation remains available across enterprises.
 * CHANGELOG: v20.21.0-ENTERPRISE-CAPACITY-HEADQUARTERS admits the governed Headquarters/People capacity switcher for tenant-scoped Owner, HR Manager and HR Director sessions across customer enterprises; cross-capacity transitions still require sign-out, EOS selection and MFA. Founder designation remains identity metadata, not the Headquarters product boundary.
 * CHANGELOG: v20.20.1-GOOGLE-CALENDAR-POS-CASHIER-ROUTE preserves the authenticated POS cashier route through the protected application shell without changing session, tenant or EOS authorization.
 * CHANGELOG: v20.19.3-GOOGLE-CALENDAR-CALLBACK-ROUTE admits the configured HTTPS callback path and preserves the OAuth query only through the authenticated HR Manager/Director redirect.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Composes authenticated routing, exact tenant projection, legal
 *          admission release, and protected workspace presentation without
 *          promoting browser state into authentication or legal authority.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/App.jsx
 * COLLABORATION / OWNERSHIP: AuthProvider owns browser auth projection;
 *                            TenantProvider owns bounded tenant projection;
 *                            Python EOS owns authentication, workspace and
 *                            legal-acceptance truth.
 * CERTIFICATION / UPDATE DATE: 2026-11-27
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
 * SECURITY / PRIVACY POSTURE: Client routing consumes only bounded server
 *                             projections. Authentication tokens, tenant
 *                             membership, legal evidence and legal release
 *                             remain server-owned authorities.
 * TENANT BOUNDARY: A persisted or discovered tenant is routing context only;
 *                  protected runtime still requires authenticated server
 *                  workspace bootstrap with an exact tenant match.
 * AUTHORITY BOUNDARY: Presentation and route composition only. Python EOS owns
 *                     authentication, membership, business-role, tenant and
 *                     legal-acceptance decisions.
 * FINANCIAL AUTHORITY BOUNDARY: None. Kennel EOS remains exclusive financial
 *                               execution and settlement authority.
 * CHANGELOG: v20.19.3-GOOGLE-CALENDAR-CALLBACK-ROUTE maintains continuous light People work canvas through the shared HR scroll viewport to the existing global footer, without altering content, scroll containment or EOS authority.
 * HISTORICAL CHANGELOG: v20.19.1-CAPACITY-CONFIRMATION-FOCUS puts keyboard focus on the actual secure capacity confirmation instead of leaving My Work falsely highlighted; scopes keyboard menu traversal to the active confirmation while keeping explicit MFA reauthentication.
 * HISTORICAL CHANGELOG: v20.19.0-OWNER-HQ-CANONICAL-ROOT redirects authenticated Owner home to canonical /headquarters while retaining search state and existing EOS IAM.
 * HISTORICAL CHANGELOG: v20.18.0-HR19-CANDIDATE-INTERVIEW-PORTAL routes authenticated candidate interviews through the protected application shell.
 * HISTORICAL CHANGELOG: v20.17.1-EOS-SELF-ACCESS-REFRESH adds an explicit bounded current-session refresh for My access without persisting permission verdicts or re-authenticating.
 * CHANGELOG: v20.17.0-EOS-SELF-ACCESS-PROFILE replaces static My access with exact-tenant authenticated Owner role and permission inspection without IAM grants.
 * CHANGELOG: v20.16.0-INDEPENDENT-CIPC-PEOPLE-REVIEW-ROUTE admits only the authenticated canonical WILSY HR Director capacity to the independently authorized CIPC reviewer workspace; EOS still enforces distinct principal maker-checker and current review IAM.
 * CHANGELOG: v20.7.3-HR14-FOUNDER-HEADCOUNT-ROUTE opens the exact-tenant EOS-authorized canonical Owner headcount review workspace on the existing /people/headcount path, preserving HR Manager/Director routes and shared session chrome.
 * CHANGELOG: v20.7.2-HR14-HIRING-OFFERS-DEEP-LINKS recognizes authenticated /people/hiring and /people/offers destinations without extending any selected EOS business capacity.
 * CHANGELOG: v20.7.1-HR14-PEOPLE-REFRESH-ROUTE-ADMISSION admits the existing exact People URLs through the authenticated refresh guard and gives HR capacity a canonical /people/overview entry without changing EOS authorization.
 * CHANGELOG: v20.7.0-HR14-CANONICAL-HEADCOUNT-ROUTES adds authenticated /people/headcount and /people/headcount/new routes with the same capacity/tenant authority as Workforce; no bypass or legacy route.
 * CHANGELOG: v20.4.23-VISIBLE-HR-SWITCH-CONFIRMATION opens the global account menu to display the existing confirmation when an authorized Owner People capacity intent is received; no session action happens until confirmation.
 * CHANGELOG: v20.4.22-GOVERNED-HR-SWITCH-INTENT directs Owner People capacity-change requests into the existing global confirmation and EOS MFA-backed reauthentication, never immediate logout on a child-workspace click.
 * CHANGELOG: v20.4.21-OWNER-PEOPLE-ROUTE-RECONCILIATION routes canonical Owner direct /people/workforce links to the Owner-admitted People governance section, preserving HR capacity routes and EOS IAM.
 * CHANGELOG: v20.4.23-VISIBLE-HR-SWITCH-CONFIRMATION constrains only Founder approvals to shared chrome viewport scrolling and pins the canonical footer without duplicating or clipping it.
 * CHANGELOG: v20.4.23-VISIBLE-HR-SWITCH-CONFIRMATION keeps sign-in candidates outside account identity and recovery chrome; only EOS workspaceEmail is displayed, with no authentication or IAM change.
CHANGELOG: v20.4.14-CAPACITY-HOME-AND-SHARED-FOOTER prevents duplicate footer at the Owner's default Headquarters landing routes, where the nested workspace owns the footer.
 * CHANGELOG: v20.4.14-CAPACITY-HOME-AND-SHARED-FOOTER sends the global logo to the EOS-selected capacity home (Owner Headquarters, HR Director/Manager People), and uses one canonical footer on other protected routes without duplicating the Headquarters footer.
 * CHANGELOG: v20.4.13-NO-SILENT-PROJECTS-CAPACITY-SWITCH removes the implicit HR Projects-denial event that opened a logout-and-Owner-login prompt; account capacity change remains explicit, EOS governed and MFA bound.
 * CHANGELOG: v20.4.12-PROJECTS-OWNER-SWITCH-RECOVERY opens the existing confirmation when HR-denied Projects explicitly requests Owner capacity; reauthentication and EOS authorisation remain mandatory.
 * CHANGELOG: v20.4.11-PLAIN-LANGUAGE-ACCOUNT-EMAIL uses human-readable Account email/Sign-in email labels; verification remains separately EOS-owned, never inferred from workspace identity.
 * CHANGELOG: v20.4.14-CAPACITY-HOME-AND-SHARED-FOOTER labels EOS credential-backed account email separately from sign-in fallback; recovery-contact verification remains an independent source.
 * CHANGELOG: v20.4.9-ROLE-TITLE-AND-RECOVERY-VERIFICATION formats EOS role tokens as readable title-case labels, and reuses the existing authenticated recovery-contact email verification component in focused account security. No email-control status is forged.
 * CHANGELOG: v20.4.8-COMPACT-PROFILE-PANEL-AND-DEVICE-PREFERENCES replaces the scrolling accordion with focused account subviews, distinguishes sign-in email from EOS-verified identity, and provides a durable device-only menu density preference without inventing server writes.
 * CHANGELOG: v20.4.7-ACCOUNT-CONTEXT-DEPTH adds bounded EOS-projected identity, session and access information in the existing profile menu; no manufactured MFA, permissions or profile-write authority.
 * CHANGELOG: v20.4.6-GOVERNED-HR-CAPACITY-CHANGE offers a separate Change HR capacity action for a user currently selected as HR Director/Manager; reauthentication remains mandatory before EOS may admit another role.
 * CHANGELOG: v20.4.5-SOURCE-OWNED-MY-WORK-IN-PROFILE keeps source-admitted My Work navigation in the account menu when the duplicate Founder floating shortcut is retired; it does not extend access or expose inaccessible work.
 * CHANGELOG: v20.4.4-PROFILE-WORKSPACE-SWITCHER moves canonical Founder workspace navigation into the existing account dropdown, with same-capacity navigation and explicit confirmation plus reauthentication for cross-capacity transitions; no role union or IAM escalation.
 * CHANGELOG: v20.4.3-PRESERVE-PREAUTH-FORM-OWNERSHIP keeps public sign-in and MFA pages mounted during in-flight primary-auth and MFA challenges; initial auth restoration and authenticated workspace gating retain their full-screen bootstrap guard. Prevents losing an EOS HR capacity-selection result when the global loading flag changes.
 * CHANGELOG: v20.4.2-CONTEXTUAL-PEOPLE-MODULE-SHORTCUTS exposes actionable People-only workforce/hiring/offer/headcount module shortcuts in global search overlay without implying cross-domain search authority.
 * CHANGELOG: v20.4.1-HONEST-PEOPLE-SEARCH-SCOPE labels global People search as authorized workforce lookup or module navigation, without implying certified cross-domain record indexing.
 * CHANGELOG: v20.4.0-CONTEXT-AWARE-PEOPLE-SEARCH makes the global navigation search context-aware inside the People application, routing queries to the existing HR-owned search intent without adding global HR data access.
 * CHANGELOG: v20.3.1-CANONICAL-TENANT-PROJECTION-SHAPES supports the authorized canonical tenant ID and legal-name projection aliases while retaining exact selected-session tenant equality in global header.
 * CHANGELOG: v20.3.0-AUTHENTICATED-TENANT-CHROME displays the exact independently hydrated authenticated tenant legal name and tenant reference in global chrome without accepting client-chosen scope.
 * CHANGELOG: v20.15.0-ATTENTION-SOURCE-OWNED-TASK-OPEN routes Daily Attention and calendar selections through the canonical EOS work destination contract. Projects opens its exact project/task view, other admitted sources retain source-owned My Work, forged source identities fail closed; no task command or privilege change.
 * CHANGELOG: v20.14.0-PERSISTENT-HEADQUARTERS-NAVIGATION excludes ephemeral location.key from the stable, identity-bound Headquarters controller key so same-session in-app work navigation no longer forces its subtree to remount. Existing route hooks update the destination; auth/tenant/legal admission gates and EOS work reads remain authoritative.
 * CHANGELOG: v20.13.0-VERIFIED-FOUNDER-IDENTITY-HEADER displays EOS-issued Founder title independently from tenant_owner capacity; it never changes workspace authorization.
 * CHANGELOG: v20.10.2-GLOBAL-SEARCH-FOCUS-RETURN returns keyboard focus to the element that opened global search after Escape, dismissal, or navigation. Search routing, auth, and authority are unchanged.
 * CHANGELOG: v20.13.0-VERIFIED-FOUNDER-IDENTITY-HEADER displays email only from AuthProvider.workspaceEmail, which is populated solely by the current EOS workspace bootstrap; existing auth.user.email compatibility remains outside personal identity chrome.
 * CHANGELOG: v20.11.0-AUTHENTICATED-ACCOUNT-IDENTITY binds account identity to the exact active AuthProvider principal and tenant, removes unsupported personal links and diagnostics, and restores keyboard focus on menu dismissal. Search, session authority, and logout ownership are unchanged.
 * CHANGELOG: v20.10.3-GLOBAL-SEARCH-POINTER-DISMISS-FOCUS defers opener focus restoration until the browser completes pointer dismissal, preventing backdrop default behavior from stealing focus.
 * CHANGELOG: v20.10.1-FOUNDER-SQUARE-CORPORATE-IDENTITY preserves the Founder-supplied square WILSY OS identity
 * and current session capacity when no sourced job title is present. Authentication,
 * notifications, search ownership and route behavior are unchanged.
 * CHANGELOG: v20.9.0-OFFICIAL-SQUARE-BRAND-CHROME enlarges the official
 * square logo to 64px inside a 72px shared header, aligned with the existing
 * wordmark/tagline; authentication, identity and notification owners are intact.
 * CHANGELOG:
 *   v20.8.2-SUPPLIED-LOGO-PLATFORM-OWNER-CHROME — Preserves the Founder-selected square
 *     navy WILSY OS bitmap through the shared brand asset constant. Exact authenticated WILSY
 *     company scope suppresses the inherited Legal footer identifier.
 *   v20.8.1-FOUNDER-SUPPLIED-SQUARE-LOGO — Restores the supplied square navy
 *     WILSY OS logo following the Founder's explicit asset selection. Retains
 *     the wordmark, tagline, compact header, protected routes and source owners.
 *   v20.8.0-REFERENCE-GOLD-BRAND-COMPACT-CHROME — Uses the existing original
 *     gold ribbon PNG selected by the Founder reference, preserving its
 *     proportions and the wordmark/tagline. Aligns the shared header to the
 *     64px Headquarters workspace; session, search and notification owners
 *     remain unchanged. Direct Headquarters routes reuse the canonical
 *     dashboard controller so authenticated product switching stays accessible.
 *     No generated or simplified logo is substituted.
 *   v20.7.1-RESTORED-SUPPLIED-WILSY-OS-TOPBAR-MARK — Restores the
 *     user-supplied /icons/icon-192.png logo in its original 48px square slot
 *     and removes the substituted gold W import. Preserves the wordmark,
 *     tagline, navigation, session projection and existing workspace behavior.
 *   v20.7.0-FOUNDER-HEADQUARTERS-CHROME — Uses the existing approved gold W
 *     header emblem at the correct proportions, labels the working navigation
 *     shortcuts honestly, and routes the account diagnostics entry to the
 *     authenticated Headquarters kernel probe. Authentication, notification
 *     projection and tenant authorization are unchanged.
 *   v20.6.2-SUPPLIED-WILSY-OS-TOPBAR-MARK — Uses the user-approved
 *     supplied WILSY OS square icon in the existing 48px emblem slot;
 *     preserves the WILSY wordmark, Build. Operate. Grow. tagline and
 *     authenticated global chrome. No session or business authority changes.
 *   v20.6.1-ATTENTION-OPERATIONS-AUTHORISED-HANDOFF — Routes existing authenticated
 *     Daily Attention Operations entry to the source-owned Headquarters
 *     Operations workspace, with no browser-owned business command.
 *   v20.6.0-SESSION-SCOPED-ATTENTION-BADGE — Coordinates authenticated global work count
 *     with current EOS My Work reads. The badge no longer runs an unrelated
 *     weakly scoped query; exact-session source invalidation revalidates the
 *     count, and logout or role revision cancels the former response.
 *   v20.5.0-PLATFORM-ADMISSION-SESSION-CURRENTNESS — Owns one explicitly
 *     authenticated, scope-current platform-agreement read. Completed covenant
 *     URLs redirect to the authorized workspace; required agreements use the
 *     shared brand bar without a Legal Control rail or protected prefetch.
 *   v20.4.3-SINGLE-COMMAND-SEARCH-OWNER — Delegates shared search controls to
 *     the mounted workspace search and honors claimed keyboard events so a
 *     single shortcut cannot leave two modal backdrops open.
 *   v20.4.2-RESPONSIVE-AUTHENTICATED-CHROME — Removes fixed mobile header
 *     minimum widths while preserving the official emblem, search, session,
 *     attention and account controls. Debug output is opt-in and omits raw
 *     tenant data; lifecycle errors remain visible in every environment.
 *   v20.4.1-ACTIONABLE-FLOATING-CHROME — Routes selected EOS work items to source-owned completion
 *     and opens existing HR workspaces directly from the floating bell.
 *   v20.4.0-CHECKPOINT-DAILY-ATTENTION-MERGED — Integrates EOS-authorised Daily Attention into the preserved
 *     official brand, search, session title, avatar and security chrome.
 *     Active work is distinct from unread notifications.
 *   v20.2.3-GLOBAL-SEARCH-PLATFORM-HINT — Displays both macOS and Windows
 *     keyboard hints while preserving the shared Meta/Ctrl+K command shortcut.
 *   v20.2.2-GLOBAL-CHROME-TRANSPORT-TRUST — Uses a neutral security-chip
 *     treatment when the authenticated browser transport is not HTTPS; an
 *     authenticated session is not mislabelled as a secure channel.
 *   v20.2.1-GLOBAL-CHROME-HEALTH-SEMANTICS — Refines status copy to distinguish an EOS kernel API response from whole-platform health; records the current update date.
 *   v20.2.0-GLOBAL-AUTHENTICATED-CHROME — Adds a route-stable authenticated
 *     global top bar for protected routes, consuming the revalidated auth
 *     projection, EOS My Work summary and bounded kernel status/version.
 *     Search opens a global command surface with safe navigation shortcuts;
 *     attention is now sourced from authorised EOS My Work; genuine unread
 *     notification counts remain a separate future authority.
 *   v20.1.1-ALL-PROTECTED-ROUTES-LOGOUT-PROPAGATION — Promotes the legal boundary
 *     from REQUIRED to COMPLETE only when LegalAcceptanceGate reports the
 *     server-confirmed COMPLETE state, so the protected runtime mounts in the
 *     same browser session. Protected-route fallback now preserves an already
 *     discovered tenant by returning to login rather than forcing discovery,
 *     while authentication revalidation loading suppresses premature routing.
 *   v19.3.0-R10E25-RECOVERY-CONTACT-VERIFICATION-ROUTE — Added the public
 *     recovery-contact verification route.
 *   v19.0.0-R1D-B0F-B4-PRODUCTION-LEGAL-ACCEPTANCE — Established the
 *     server-owned versioned legal-acceptance boundary.
 */

/* eslint-disable */
import React, { Suspense, useEffect, useState, useMemo, useCallback, useRef } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useNavigate, useLocation } from 'react-router-dom';
import { AUTH_STATES, AuthProvider, useAuth } from './contexts/authContext.jsx';
import RecoveryContactSecurityControl from './components/account/RecoveryContactSecurityControl.jsx';
import { isWilsyPlatformTenant, WILSY_PLATFORM_LOGO_SRC } from './components/os/wilsyDashboardChromeConfig.js';
import { TenantProvider, useTenants } from './contexts/tenantContext';  // ✅ NEW IMPORT
import ErrorBoundary from './components/ErrorBoundary.jsx';
import { CheckCircle2, ChevronDown, Home, Loader2, LogOut, Search, ShieldCheck, UserRound, X } from 'lucide-react';
import { broadcastTelemetry } from './utils/telemetryHelper.js';


import SovereignLogin from './components/auth/SovereignLogin.jsx';
import PasswordRecoveryRequestPortal from './components/auth/PasswordRecoveryRequestPortal.jsx';
import RecoveryContactVerificationPortal from './components/auth/RecoveryContactVerificationPortal.jsx';
import PasswordResetPortal from './components/auth/PasswordResetPortal.jsx';
import TenantDiscovery from './components/sovereign/TenantDiscovery.jsx';
import LegalAcceptanceGate from './components/auth/LegalAcceptanceGate.jsx';
import SovereignDashboardController from './components/sovereign/SovereignDashboardController.jsx';
import SovereignMfaPortal from './components/auth/SovereignMfaPortal.jsx';
import Sovereign_TenantManager from './components/sovereign/Sovereign_TenantManager.jsx';
import LedgerExplorer from './components/billing/LedgerExplorer.jsx';
import POSWorkspace from './components/pos/POSWorkspace.jsx';
import FounderOrganizationApprovals from './components/workspaces/FounderOrganizationApprovals.jsx';
import FounderHeadcountApprovals from './components/workspaces/FounderHeadcountApprovals.jsx';
import FounderCorporateEvidenceReview from './components/workspaces/FounderCorporateEvidenceReview.jsx';
import HrCandidateInterviewPortal from './components/hr/HrCandidateInterviewPortal.jsx';
import { calendarOAuthCallbackTarget } from './components/hr/calendarOAuthCallbackRoute.js';
import { resolveUnifiedWorkRoute } from './services/unifiedMyWorkProjection.js';
import api from './services/api';
import {
  currentUnifiedMyWorkScope,
  readUnifiedMyWork,
  subscribeUnifiedMyWork,
} from './services/unifiedMyWorkSync.js';
import WilsyOSIntelligenceDockRuntime from './components/intelligence/WilsyOSIntelligenceDockRuntime.jsx';
import WilsyDailyAttentionCentre from './components/chrome/WilsyDailyAttentionCentre.jsx';
import WilsySystemFooter from './components/chrome/WilsySystemFooter.jsx';

import { SovereignOrchestrator, useSovereignMesh } from './components/sovereign/SovereignOrchestrator.jsx';
import { DataOrchestratorProvider, useSovereignData } from './components/sovereign/DataOrchestrator.jsx';

// 🛡️ Global development telemetry suppression flag.
const IS_DEV_MODE = import.meta.env.DEV;
const MODEL_DEBUG = import.meta.env.VITE_WILSY_MODEL_DEBUG === '1';

/**
 * @description Permission guard for the Tenant Management System (TMS) cockpit.
 *              Only founders, superadmins, or users with explicit canManageTenants
 *              permission are allowed to access /tms.
 * @param {Object} props - Component props.
 * @param {Object} props.user - Authenticated user object from useAuth.
 * @param {React.ReactNode} props.children - Child components to render if authorized.
 * @returns {JSX.Element} The protected route or a redirect.
 * @collaboration AI Engineering (2026-08-07) – Institutional enforcement.
 * @institutional This guard ensures that tenant management operations are
 *                restricted to the highest‑authority roles, maintaining
 *                separation of duties and audit compliance.
 */
const ProtectedTmsRoute = ({ user, children }) => {
  const role = user?.role?.toLowerCase() || '';
  const isFounderOrSuperAdmin = ['superadmin', 'founder', 'omega'].includes(role) ||
    user?.isSuperAdmin ||
    user?.isFounder ||
    user?.isOmega;
  const hasExplicitPermission = user?.permissions?.canManageTenants || false;
  const canManageTenants = isFounderOrSuperAdmin || hasExplicitPermission;

  if (!canManageTenants) {
    // Redirect to dashboard (or home) if not authorized.
    return <Navigate to="/" replace />;
  }

  return <>{children}</>;
};


/**
 * @component AuthenticatedGlobalChrome
 * @collaboration Shared authenticated workspaces, source-owned My Work and EOS
 * workspace bootstrap. Header layout and navigation are presentation only.
 * @description Persistent authenticated top-bar frame shared by protected routes.
 * @param {{user: Object, onLogout: Function, children: React.ReactNode, workspaceReleased?: boolean}} props
 * @returns {JSX.Element} Stable brand, global search, bounded system trust,
 *          notification availability, identity menu, and the active route outlet.
 * @institutional Python EOS remains the authority for identity, tenant, role,
 *          work visibility, notifications, and runtime health. This component
 *          renders only server-revalidated projections and never grants access.
 */
const exactChromeText = (value) => {
  if (typeof value !== 'string') return '';
  const normalized = value.trim();
  if (!normalized || normalized.length > 254 || /[\u0000-\u001f\u007f]/.test(normalized)) return '';
  return normalized;
};

const safeAccountEmail = (value) => {
  const email = exactChromeText(value);
  if (!email || email.length > 254 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return '';
  return email;
};

const accountInitials = (name) => name
  .split(/\s+/)
  .filter(Boolean)
  .slice(0, 2)
  .map((part) => Array.from(part)[0]?.toLocaleUpperCase() || '')
  .join('');

const capacityLabel = (value) => {
  const capacity = exactChromeText(value);
  if (!capacity || !/^[A-Za-z0-9_-]+$/.test(capacity)) return '';
  return capacity.replace(/^tenant_/i, '').split(/[_-]+/).filter(Boolean)
    .map((word) => {
      const lower = word.toLocaleLowerCase();
      return lower === 'hr' ? 'HR' : lower.charAt(0).toLocaleUpperCase() + lower.slice(1);
    }).join(' ');
};

export const AuthenticatedGlobalChrome = ({ user, onLogout, children, workspaceReleased = true }) => {
  const navigate = useNavigate();
  const location = useLocation();
  const auth = useAuth();
  const { isAuthenticated, authStage, loading: authLoading } = auth;
  const [searchOpen, setSearchOpen] = useState(false);
  const searchReturnFocusRef = useRef(null);
  const searchWasOpenRef = useRef(false);
  const [searchValue, setSearchValue] = useState('');
  const [searchNotice, setSearchNotice] = useState('');
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const [accountDetail, setAccountDetail] = useState(null);
  const [accessInspection,setAccessInspection] = useState({status:'IDLE',data:null});
  const [accessInspectionRevision,setAccessInspectionRevision] = useState(0);
  const [profileDensity, setProfileDensity] = useState(() => {
    try { return window.localStorage.getItem('wilsy:chrome:profile-density') === 'compact' ? 'compact' : 'comfortable'; }
    catch { return 'comfortable'; }
  });
  const updateProfileDensity = (value) => {
    if (!['compact', 'comfortable'].includes(value)) return;
    try { window.localStorage.setItem('wilsy:chrome:profile-density', value); }
    catch { return; }
    setProfileDensity(value);
  };
  const [requestedWorkspaceSwitch, setRequestedWorkspaceSwitch] = useState(null);
  const [workspaceSwitchError, setWorkspaceSwitchError] = useState('');
  const [workspaceSwitchBusy, setWorkspaceSwitchBusy] = useState(false);
  const accountTriggerRef = useRef(null);
  const accountMenuRef = useRef(null);
  const workspaceSwitchConfirmRef = useRef(null);
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [workCount, setWorkCount] = useState(null);
  const [workCountScope, setWorkCountScope] = useState(null);

  const hasAuthenticatedSession = isAuthenticated && authStage === AUTH_STATES.AUTHENTICATED;
  const activePrincipal = auth?.user;
  const activeTenant = auth?.tenant;
  const exactPrincipal = Boolean(
    hasAuthenticatedSession
    && activePrincipal?.id
    && String(activePrincipal.id) === String(user?.id || '')
    && (
      activePrincipal.systemServicesWorkspace
        ? activePrincipal.systemServicesWorkspace.principalId === activePrincipal.id
        : Boolean(activePrincipal.tenantId)
          && String(activePrincipal.tenantId) === String(user?.tenantId || '')
      )
  );
  const sessionUser = exactPrincipal ? activePrincipal : null;
  const displayName = sessionUser
    ? [exactChromeText(sessionUser.firstName), exactChromeText(sessionUser.lastName)].filter(Boolean).join(' ')
    : '';
  const accountEmail = safeAccountEmail(sessionUser?.workspaceEmail);
  // Login-credential email is not EOS-verified account identity. Never render
  // it as profile, account-menu, recovery or SYSTEM identity evidence.
  const verifiedTenantId = activeTenant?.tenantId
    || activeTenant?.tenant_id || activeTenant?.id || null;
  const tenantIdentity = sessionUser?.tenantId
    && typeof verifiedTenantId === 'string'
    && verifiedTenantId === sessionUser.tenantId
    ? activeTenant
    : null;
  const organisationName = exactChromeText(tenantIdentity?.legalName)
    || exactChromeText(tenantIdentity?.legal_name)
    || exactChromeText(tenantIdentity?.name);
  const currentTenantReference = tenantIdentity && sessionUser?.tenantId
    ? exactChromeText(sessionUser.tenantId) : '';
  const showTenantContext = Boolean(organisationName && currentTenantReference);

  const currentCapacity = sessionUser?.workspaceContractVersion === 'v1.0.0-WILSY-EOS-WORKSPACE-RESOLUTION'
    ? exactChromeText(sessionUser.businessRole || sessionUser.role)
    : '';
  const selectedCapacityLabel = capacityLabel(currentCapacity);
  const canSwitchFounderWorkspaces = ['tenant_owner', 'tenant_hr_manager', 'tenant_hr_director'].includes(currentCapacity);
  const isHrCapacity = currentCapacity === 'tenant_hr_manager'
    || currentCapacity === 'tenant_hr_director';
  const isOwnerCapacity = currentCapacity === 'tenant_owner';
  // The brand action returns to the HOME of the server-selected capacity.
  // No client-side role mutation, logout, or cross-capacity navigation.
  const currentHomeRoute = isHrCapacity
    ? '/people/overview'
    : currentCapacity === 'tenant_owner' ? '/headquarters' : '/';
  const institutionalTitle = sessionUser?.institutionalDesignation === 'Founder'
    && currentCapacity === 'tenant_owner'
    ? 'Founder'
    : '';
  const identityLabel = displayName || accountEmail || '';
  const initials = accountInitials(displayName);
  const accountScope = sessionUser
    ? `${sessionUser.id}:${sessionUser.tenantId || 'SYSTEM'}:${currentCapacity}:${auth.sessionGeneration ?? ''}`
    : '';
  // A new capacity must be independently issued by EOS. Do not reuse the
  // current HR token as Owner or silently terminate a live operator session.
  const requestFounderWorkspaceSwitch = (destination) => {
    if (!canSwitchFounderWorkspaces) return;
    if (destination === 'people' && isHrCapacity) {
      setUserMenuOpen(false);
      navigate('/headquarters?section=hr-workspace');
      return;
    }
    if (destination === 'headquarters' && isOwnerCapacity) {
      setUserMenuOpen(false);
      navigate('/headquarters');
      return;
    }
    if (!['headquarters', 'people', 'change-hr'].includes(destination)) return;
    setWorkspaceSwitchError('');
    setRequestedWorkspaceSwitch(destination);
  };
  useEffect(() => {
    const handleOwnerPeopleSwitchIntent = (event) => {
      if (event?.detail?.destination !== 'people' || !canSwitchFounderWorkspaces
        || !isOwnerCapacity || sessionUser?.institutionalDesignation !== 'Founder') return;
      setUserMenuOpen(true);
      setWorkspaceSwitchError('');
      setRequestedWorkspaceSwitch('people');
    };
    window.addEventListener('wilsy:request-founder-workspace-switch', handleOwnerPeopleSwitchIntent);
    return () => window.removeEventListener('wilsy:request-founder-workspace-switch', handleOwnerPeopleSwitchIntent);
  }, [canSwitchFounderWorkspaces, isOwnerCapacity, sessionUser?.institutionalDesignation]);
  const confirmFounderWorkspaceSwitch = async () => {
    const destination = requestedWorkspaceSwitch;
    if (!canSwitchFounderWorkspaces || !['headquarters', 'people', 'change-hr'].includes(destination)
        || workspaceSwitchBusy) return;
    setWorkspaceSwitchBusy(true);
    setWorkspaceSwitchError('');
    try {
      await onLogout();
      // An explicit login route is only a presentation destination, never IAM.
      window.location.assign(destination === 'headquarters' ? '/login' : '/login?capacity=hr');
    } catch (_error) {
      setWorkspaceSwitchError('Current-session sign-out could not be confirmed. Switch cancelled.');
      setWorkspaceSwitchBusy(false);
    }
  };

  const isSecureChannel = typeof window !== 'undefined'
    && window.location.protocol === 'https:';

  // The exact AuthProvider session generation, selected capacity and both role
  // revisions partition this optional badge. It is active-work evidence, never
  // an unread-notification count or browser permission authority.
  // The global command bar follows the mounted business application.
  // A People query is handed to its existing independently authorized source.
  const isPeopleWorkspace = location.pathname === '/headquarters'
    && new URLSearchParams(location.search).get('section') === 'hr-workspace';
  const searchContextLabel = isPeopleWorkspace
    ? 'Search workforce or open a People module…'
    : 'Search authorized work or navigate…';
  const currentWorkScope = currentUnifiedMyWorkScope(auth, sessionUser?.tenantId);
  useEffect(() => {
    if (location.state?.reopenDailyAttention !== true || !currentWorkScope) return;
    setNotificationsOpen(true);
    navigate({ pathname: location.pathname, search: location.search },
      { replace: true, state: null });
  }, [location.pathname, location.search, location.state, currentWorkScope, navigate]);
  const isPlatformOwnerWorkspace = Boolean(currentWorkScope && isWilsyPlatformTenant(sessionUser?.tenantId));

  useEffect(() => {
    let cancelled=false;
    setAccessInspection({status:'IDLE',data:null});
    if(!userMenuOpen||accountDetail!=='access'||!sessionUser?.tenantId||!hasAuthenticatedSession||!exactPrincipal)
      return ()=>{cancelled=true;};
    if(sessionUser.tenantId!=='WILSYTENANT-4CD2FZ4O'||currentCapacity!=='tenant_owner'){
      setAccessInspection({status:'UNSUPPORTED',data:null});
      return ()=>{cancelled=true;};
    }
    setAccessInspection({status:'PENDING',data:null});
    api.get('/hr/founder/corporate-evidence/access-inspection',{
      headers:{'X-Tenant-ID':sessionUser.tenantId},
    }).then(({data})=>{
      if(cancelled)return;
      const required=['platform_employer:corporate_evidence:read','platform_employer:corporate_evidence:upload'];
      const valid=data?.schema==='WILSY-FOUNDER-SELF-ACCESS-INSPECTION/V1'
        &&data?.tenant_id===sessionUser.tenantId
        &&data?.selected_capacity==='tenant_owner'
        &&data?.authorization_role==='TENANT_OWNER'
        &&Array.isArray(data?.permissions)&&data.permissions.length===2
        &&required.every(permission=>data.permissions.some(item=>item.permission_id===permission
          &&typeof item.allowed==='boolean'));
      setAccessInspection(valid?{status:'VERIFIED',data}:{status:'INVALID',data:null});
    }).catch(error=>{
      if(cancelled)return;
      setAccessInspection({status:error?.response?.status===403?'DENIED':'UNAVAILABLE',data:null});
    });
    return ()=>{cancelled=true;};
  },[userMenuOpen,accountDetail,accountScope,hasAuthenticatedSession,exactPrincipal,sessionUser?.tenantId,currentCapacity,accessInspectionRevision]);

  useEffect(() => {
    setUserMenuOpen(false);
    setAccountDetail(null);
    setNotificationsOpen(false);
    setRequestedWorkspaceSwitch(null);
    setWorkspaceSwitchError('');
    setWorkspaceSwitchBusy(false);
  }, [accountScope]);

  useEffect(() => {
    if (!userMenuOpen) return undefined;
    // A capacity-switch intent may open the menu directly into confirmation.
    // Do not place a misleading focus ring on My Work in that state.
    if (!requestedWorkspaceSwitch) {
      const firstMenuItem = accountMenuRef.current?.querySelector('[role="menuitem"]');
      firstMenuItem?.focus();
    }
    const dismissOutside = (event) => {
      if (!accountMenuRef.current?.contains(event.target)) setUserMenuOpen(false);
    };
    document.addEventListener('pointerdown', dismissOutside);
    return () => document.removeEventListener('pointerdown', dismissOutside);
  }, [userMenuOpen, requestedWorkspaceSwitch]);

  useEffect(() => {
    if (!userMenuOpen || !requestedWorkspaceSwitch) return;
    // The confirm control is the active decision, not the first workspace link.
    workspaceSwitchConfirmRef.current?.focus();
  }, [userMenuOpen, requestedWorkspaceSwitch]);

  useEffect(() => {
    if (!workspaceReleased || !hasAuthenticatedSession || authLoading || !currentWorkScope) {
      setWorkCountScope(null);
      setWorkCount(null);
      return undefined;
    }
    let active = true;
    const controller = new AbortController();
    const expectedScope = { tenantId: sessionUser.tenantId, principalId: sessionUser.id };
    const refresh = async (abortRecoveryAttempt = 0) => {
      try {
        const payload = await readUnifiedMyWork(
          // invalidateUnifiedMyWork already clears the stale snapshot and
          // aborts the prior request before notifying subscribers. A normal
          // read here lets every exact-scope subscriber share one fresh GET.
          currentWorkScope, expectedScope, { signal: controller.signal },
        );
        if (active) {
          setWorkCountScope(currentWorkScope);
          setWorkCount(payload.summary.active_count);
        }
      } catch (error) {
        if (!active) return;
        if (error?.name === 'AbortError') {
          // A deliberate exact-scope force refresh can supersede this caller
          // while the shared replacement GET is still settling. The global
          // chrome subscriber must rejoin that read instead of silently
          // dropping its active-work count until the 60-second poll.
          if (abortRecoveryAttempt < 3) {
            queueMicrotask(() => {
              if (active) void refresh(abortRecoveryAttempt + 1);
            });
          }
          return;
        }
        setWorkCountScope(null);
        setWorkCount(null);
      }
    };
    const unsubscribe = subscribeUnifiedMyWork(currentWorkScope, () => {
      void refresh();
    });
    void refresh();
    const interval = window.setInterval(refresh, 60000);
    return () => {
      active = false;
      controller.abort();
      window.clearInterval(interval);
      unsubscribe();
    };
  }, [workspaceReleased, hasAuthenticatedSession, authLoading, currentWorkScope, sessionUser?.id, sessionUser?.tenantId]);

  const openGlobalSearch = () => {
    const returnFocus = document.activeElement;
    const request = new CustomEvent('wilsy:open-command-search', { cancelable: true });
    const unclaimed = window.dispatchEvent(request);
    if (unclaimed) searchReturnFocusRef.current = returnFocus;
    setSearchOpen(unclaimed);
    setSearchNotice('');
    setUserMenuOpen(false);
    setNotificationsOpen(false);
  };

  useEffect(() => {
    const handleShortcut = (event) => {
      if (event.defaultPrevented) return;
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault();
        const returnFocus = document.activeElement;
        const request = new CustomEvent('wilsy:open-command-search', { cancelable: true });
        const unclaimed = window.dispatchEvent(request);
        if (unclaimed) searchReturnFocusRef.current = returnFocus;
        setSearchOpen(unclaimed);
        setSearchNotice('');
        setUserMenuOpen(false);
        setNotificationsOpen(false);
      }
      if (event.key === 'Escape') {
        setSearchOpen(false);
        setUserMenuOpen(false);
        setNotificationsOpen(false);
      }
    };
    window.addEventListener('keydown', handleShortcut);
    return () => window.removeEventListener('keydown', handleShortcut);
  }, []);

  useEffect(() => {
    if (searchOpen) {
      searchWasOpenRef.current = true;
      const input = document.getElementById('wilsy-global-search-input');
      input?.focus();
      return;
    }
    if (!searchWasOpenRef.current) return;
    searchWasOpenRef.current = false;
    const returnFocus = searchReturnFocusRef.current;
    searchReturnFocusRef.current = null;
    if (!returnFocus?.isConnected || typeof returnFocus.focus !== 'function') return;

    // Backdrop pointer dismissal can run the browser's default focus behavior
    // after React commits this close. Deferring one task lets that behavior
    // finish before focus returns to the actual header opener.
    const focusTimer = window.setTimeout(() => {
      if (returnFocus.isConnected) returnFocus.focus();
    }, 0);
    return () => window.clearTimeout(focusTimer);
  }, [searchOpen]);

  const submitSearch = (event) => {
    event.preventDefault();
    const query = searchValue.trim().toLowerCase();
    if (query === 'headquarters' || query === 'home') {
      navigate(query === 'home' ? currentHomeRoute : '/headquarters');
      setSearchOpen(false);
      setSearchValue('');
      setSearchNotice('');
    } else if (query === 'my work' || query === 'tasks') {
      navigate('/headquarters?section=my-work', {state: {refreshMyWork: true}});
      setSearchOpen(false);
      setSearchValue('');
      setSearchNotice('');
    } else if (isPeopleWorkspace && query.length >= 2) {
      window.dispatchEvent(new CustomEvent('wilsy:people-context-search', {
        detail: { query: searchValue.trim() },
      }));
      setSearchOpen(false);
      setSearchValue('');
      setSearchNotice('');
    } else {
      setSearchNotice(isPeopleWorkspace
        ? 'Enter at least two characters to search authorized People records.'
        : 'No matching workspace shortcut. Choose Headquarters or My Work.');
    }
  };

  const openPeopleModule = (moduleName) => {
    if (!isPeopleWorkspace) return;
    window.dispatchEvent(new CustomEvent('wilsy:people-context-search', {
      detail: { query: moduleName },
    }));
    setSearchOpen(false);
    setSearchValue('');
    setSearchNotice('');
  };

  return (
    <div className={`flex flex-col bg-[#080f1d] text-slate-100 ${(isHrCapacity || location.pathname === '/headquarters/organization-approvals' || location.pathname === '/my-work') ? 'h-dvh min-h-0 overflow-hidden' : 'min-h-screen'}`} data-wilsy-platform-owner={isPlatformOwnerWorkspace ? 'true' : undefined}>
      {isPlatformOwnerWorkspace && <style>{'body:has([data-wilsy-platform-owner="true"])::after{display:none!important}'}</style>}
      <header className="sticky top-0 z-40 flex h-[72px] w-full min-w-0 items-center gap-2 border-b border-white/10 bg-gradient-to-r from-[#0b1830] via-[#112444] to-[#0b1830] px-3 shadow-lg shadow-black/10 backdrop-blur-xl sm:gap-4 sm:px-4 xl:px-5">
        <button type="button" aria-label="WILSY home" onClick={() => navigate(currentHomeRoute)} className="flex min-w-0 shrink-0 items-center gap-2 text-left md:w-[228px] xl:w-[228px] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#d7ad43] focus-visible:ring-offset-2 focus-visible:ring-offset-[#0b1830]">
          <img src={WILSY_PLATFORM_LOGO_SRC} alt="WILSY OS logo" className="h-14 w-14 shrink-0 object-contain md:h-16 md:w-16" />
          <span className="hidden min-w-0 leading-tight min-[360px]:block">
            <span className="block text-[23px] font-bold tracking-[0.045em] md:text-[30px] text-white">WILSY</span>
            <span className="block whitespace-nowrap text-[9px] font-medium text-[#f0dca5] md:text-[11px]">Build. Operate. Grow.</span>
          </span>
        </button>

        <button type="button" onClick={openGlobalSearch} aria-label="Open workspace navigation" className="mx-auto hidden h-10 min-w-0 max-w-[690px] flex-1 items-center gap-3 rounded-full border border-white/15 bg-white px-4 text-left text-sm text-[#435575] transition hover:border-[#d7ad43] hover:bg-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#d7ad43] focus-visible:ring-offset-2 focus-visible:ring-offset-[#0b1830] md:flex">
          <Search size={16} className="text-[#435575]"/>
          <span className="flex-1">{searchContextLabel}</span>
          <kbd className="rounded-md border border-slate-200 bg-slate-100 px-2 py-1 text-[10px] text-slate-500">⌘ K / Ctrl K</kbd>
        </button>
        <button type="button" onClick={openGlobalSearch} aria-label="Open workspace navigation" className="grid h-9 w-9 shrink-0 place-items-center rounded-full border border-white/10 text-slate-300 md:hidden"><Search size={17}/></button>

        <div className="ml-auto flex min-w-0 shrink-0 items-center justify-end gap-1 sm:gap-3">
          {showTenantContext && <div className="hidden max-w-[205px] min-w-0 flex-col text-right leading-tight lg:flex" aria-label="Current authenticated tenant" data-testid="global-tenant-context">
            <span className="truncate text-xs font-semibold text-white" title={organisationName}>{organisationName}</span>
            <span className="truncate text-[10px] font-medium text-amber-200" title={currentTenantReference}>{currentTenantReference}</span>
          </div>}
          {hasAuthenticatedSession && !authLoading && (
            <div role="status" aria-label={isSecureChannel ? 'Secure and authenticated' : 'Authenticated; secure transport not confirmed'} className={`flex items-center gap-2 rounded-full border px-2 py-2 text-[11px] font-medium sm:px-3 ${isSecureChannel ? 'border-emerald-400/20 bg-emerald-400/10 text-emerald-200' : 'border-emerald-400/25 bg-emerald-500/20 text-emerald-100'}`}>
              <ShieldCheck size={15}/>
              <span className="hidden sm:inline">{isSecureChannel ? 'Secure · Authenticated' : 'Authenticated'}</span>
            </div>
          )}
          {workspaceReleased && sessionUser && <WilsyDailyAttentionCentre
            key={currentWorkScope}
            tenantId={sessionUser?.tenantId}
            systemServicesWorkspace={Boolean(sessionUser?.systemServicesWorkspace)}
            activeCount={workCountScope === currentWorkScope ? workCount : null}
            open={notificationsOpen}
            onToggle={() => { setNotificationsOpen((value) => !value); setUserMenuOpen(false); }}
            onClose={() => setNotificationsOpen(false)}
            onOpenWork={(item) => {
              if (!item) {
                setNotificationsOpen(false);
                navigate('/headquarters?section=my-work', { state: { refreshMyWork: true } });
                return;
              }
              // All Daily Attention and calendar selections use the same
              // source-owned destination contract as My Work and Headquarters.
              // A projection row never grants command authority at the target.
              let destination;
              try { destination = resolveUnifiedWorkRoute(item); }
              catch { return; } // Invalid or foreign source locator fails closed.
              setNotificationsOpen(false);
              const genericMyWork = destination.pathname === '/my-work';
              const destinationSearch = genericMyWork
                ? (() => {
                    const params = new URLSearchParams({ section: 'my-work' });
                    if (typeof item.source_key === 'string' && item.source_key.length <= 240) {
                      params.set('work', item.source_key);
                    }
                    return '?' + params.toString();
                  })()
                : destination.search;
              navigate({
                pathname: genericMyWork ? '/headquarters' : destination.pathname,
                search: destinationSearch,
              }, { state: { ...(destination.state || {}),
                ...(genericMyWork ? { refreshMyWork: true } : {}),
                attentionReturn: { pathname: location.pathname, search: location.search } } });
            }}
            onOpenWorkforce={() => {
              setNotificationsOpen(false);
              navigate('/headquarters?section=hr-workspace');
            }}
            onOpenOperations={() => {
              setNotificationsOpen(false);
              navigate('/headquarters?section=operations');
            }}
          />}
          {sessionUser && <div ref={accountMenuRef} className="relative">
            <button ref={accountTriggerRef} type="button" aria-label="Open account menu" aria-haspopup="menu" aria-expanded={userMenuOpen} onClick={() => { setUserMenuOpen((value) => !value); setNotificationsOpen(false); }} className="flex items-center gap-2 rounded-full py-1 pl-1 pr-2 transition hover:bg-white/10 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#d7ad43]">
              <span className="grid h-9 w-9 place-items-center rounded-full border border-amber-300/30 bg-amber-300/15 text-xs font-bold text-amber-200" aria-hidden="true">{initials || <UserRound size={17}/>}</span>
              <span className="hidden max-w-[150px] text-left leading-tight xl:block">
                <span className="block truncate text-xs font-semibold text-white">{identityLabel || 'Account identity unavailable'}</span>
                {institutionalTitle && <span className="block truncate text-[10px] font-semibold text-emerald-200">{institutionalTitle} · WILSY OS</span>}
                {selectedCapacityLabel && <span className="block truncate text-[10px] text-slate-400">{selectedCapacityLabel} capacity</span>}
              </span>
              <ChevronDown size={14} className="hidden text-slate-400 xl:block"/>
            </button>
            {userMenuOpen && (
              <div role="menu" aria-label="Account menu" onKeyDown={(event) => {
                const menuScope = requestedWorkspaceSwitch
                  ? event.currentTarget.querySelector('[data-workspace-switch-confirmation]')
                  : event.currentTarget;
                const items = Array.from(menuScope?.querySelectorAll('[role="menuitem"], [role="menuitemradio"]') || []).filter(item => !item.disabled);
                const index = items.indexOf(document.activeElement);
                if (event.key === 'Escape') {
                  event.preventDefault();
                  setUserMenuOpen(false);
                  accountTriggerRef.current?.focus();
                  event.stopPropagation();
                } else if (event.key === 'ArrowDown' || event.key === 'ArrowUp' || event.key === 'Home' || event.key === 'End') {
                  event.preventDefault();
                  const next = event.key === 'Home' ? 0 : event.key === 'End' ? items.length - 1
                    : (index + (event.key === 'ArrowDown' ? 1 : items.length - 1)) % items.length;
                  items[next]?.focus();
                }
              }} className="absolute right-0 top-12 z-50 max-h-[min(82dvh,620px)] w-[min(23rem,calc(100vw-1rem))] overflow-y-auto overscroll-contain rounded-2xl border border-slate-500/35 bg-[#101d32] p-3 text-slate-100 shadow-2xl">
                <div className="flex items-center gap-3 border-b border-white/15 px-2 pb-3">
                  <span className="grid h-12 w-12 shrink-0 place-items-center rounded-xl border border-amber-300/40 bg-[#263b5a] text-base font-bold text-amber-100" aria-hidden="true">{initials || <UserRound size={19}/>}</span>
                  <div className="min-w-0 flex-1">
                  <p className="truncate text-base font-semibold text-white">{displayName || 'Name not provided by EOS'}</p>
                  {accountEmail && <div className="mt-1 min-w-0"><p className="break-all text-xs text-slate-100">{accountEmail}</p><p className="mt-0.5 text-[10px] text-slate-300">Verified account email</p></div>}
                  {organisationName && <p className="mt-2 text-xs text-amber-200">{organisationName}</p>}
                  {institutionalTitle && <p className="mt-1 text-xs font-semibold text-emerald-200">Institutional designation: {institutionalTitle}</p>}
                  {selectedCapacityLabel && <p className="mt-1 text-xs text-slate-200">Operating as: {selectedCapacityLabel}</p>}
                  <p className="mt-1 inline-flex items-center gap-1 text-xs font-medium text-emerald-200"><ShieldCheck size={13}/> Authenticated · EOS session</p>
                  </div>
                </div>
                {!accountDetail && canSwitchFounderWorkspaces && (
                  <div className="mt-2 border-b border-white/10 px-1 pb-3" aria-label="Operating capacity switcher">
                    <p className="px-2 pb-2 text-[11px] font-semibold uppercase tracking-wider text-slate-300">Workspaces</p>
                    {currentWorkScope && (
                      <button type="button" role="menuitem"
                        onClick={() => { setUserMenuOpen(false); navigate('/headquarters?section=my-work'); }}
                        disabled={workspaceSwitchBusy}
                        className="flex min-h-11 w-full items-center justify-between gap-3 rounded-lg px-3 py-2 text-left text-sm text-white hover:bg-white/10 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-amber-400">
                        <span>My Work <span className="block text-xs text-slate-300">Current authorized tasks</span></span>
                        <span className="text-xs text-slate-300">Open</span>
                      </button>
                    )}
                    <button type="button" role="menuitem"
                      onClick={() => requestFounderWorkspaceSwitch('headquarters')} disabled={workspaceSwitchBusy}
                      className="flex min-h-11 w-full items-center justify-between gap-3 rounded-lg px-3 py-2 text-left text-sm text-white hover:bg-white/10 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-amber-400">
                      <span>Headquarters <span className="block text-xs text-slate-300">Enterprise leadership capacity</span></span>
                      <span className="text-xs text-slate-300">{isOwnerCapacity ? 'Current' : 'Sign in'}</span>
                    </button>
                    <button type="button" role="menuitem"
                      onClick={() => requestFounderWorkspaceSwitch('people')} disabled={workspaceSwitchBusy}
                      className="flex min-h-11 w-full items-center justify-between gap-3 rounded-lg px-3 py-2 text-left text-sm text-white hover:bg-white/10 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-amber-400">
                      <span>People · Hire to Exit <span className="block text-xs text-slate-300">HR operating capacity</span></span>
                      <span className="text-xs text-slate-300">{isHrCapacity ? 'Current' : 'Sign in'}</span>
                    </button>
                    {isHrCapacity && (
                      <button type="button" role="menuitem" disabled={workspaceSwitchBusy}
                        onClick={() => requestFounderWorkspaceSwitch('change-hr')}
                        className="min-h-11 w-full rounded-lg px-3 py-2 text-left text-sm text-white hover:bg-white/10 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-amber-400">
                        Change HR capacity
                        <span className="block text-xs text-slate-300">Select HR Director or HR Manager through EOS and MFA</span>
                      </button>
                    )}
                    {requestedWorkspaceSwitch && (
                      <div data-workspace-switch-confirmation className="mt-2 rounded-lg border border-white/20 bg-slate-800 p-3">
                        <p className="text-sm font-medium text-white">Switch operating capacity?</p>
                        <p className="mt-1 text-xs leading-relaxed text-slate-200">
                          This signs out the current session. You must sign in again and complete MFA
                          for {requestedWorkspaceSwitch === 'headquarters' ? 'enterprise leadership' : 'HR'} authority.
                          Assigned roles and permissions stay separate.
                        </p>
                        {workspaceSwitchError && <p role="alert" className="mt-2 text-xs text-red-200">{workspaceSwitchError}</p>}
                        <div className="mt-3 flex gap-2">
                          <button type="button" role="menuitem" disabled={workspaceSwitchBusy}
                            onClick={() => { setRequestedWorkspaceSwitch(null); setWorkspaceSwitchError(''); }}
                            className="min-h-10 rounded-md border border-white/30 px-3 text-xs text-white hover:bg-white/10">Cancel</button>
                          <button ref={workspaceSwitchConfirmRef} type="button" role="menuitem" disabled={workspaceSwitchBusy}
                            onClick={() => { void confirmFounderWorkspaceSwitch(); }}
                            className="min-h-10 rounded-md bg-white px-3 text-xs font-semibold text-slate-900 hover:bg-slate-100">
                            {workspaceSwitchBusy ? 'Signing out…' : 'Continue to secure sign-in'}
                          </button>
                        </div>
                      </div>
                    )}
                  </div>
                )}
                {accountDetail ? (
                  <section className="mt-2 px-1 pb-2" aria-label="Account detail">
                    <button type="button" role="menuitem" onClick={() => setAccountDetail(null)}
                      className="mb-3 inline-flex min-h-10 items-center gap-2 rounded-lg px-2 text-sm font-semibold text-white hover:bg-white/10 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-amber-400">
                      <span aria-hidden="true">←</span> Back to account
                    </button>
                    <div aria-live="polite" className="rounded-xl border border-slate-500/40 bg-[#172b45] p-3 text-xs leading-5 text-slate-100">
                      {accountDetail === 'identity' && <>
                        <p className="mb-2 text-sm font-semibold text-white">Verified profile</p>
                        <dl className="grid grid-cols-[auto_minmax(0,1fr)] gap-x-3 gap-y-2">
                          <dt className="text-slate-300">Name</dt><dd className="break-words">{displayName || 'Not provided by EOS'}</dd>
                          <dt className="text-slate-300">Email</dt><dd className="break-all">{accountEmail || 'Not verified by EOS'}</dd>
                          <dt className="text-slate-300">Employer</dt><dd>{organisationName || 'Not verified'}</dd>
                          <dt className="text-slate-300">Tenant</dt><dd className="break-all">{currentTenantReference || 'Not verified'}</dd>
                        </dl>
                      </>}
                      {accountDetail === 'security' && <>
                        <p className="text-sm font-semibold text-white">Security &amp; sessions</p>
                        <p className="mt-2 text-emerald-200">Current EOS workspace session authenticated.</p>
                        <p className="mt-2">Sign out revokes the current session through the existing provider flow. Other device sessions and MFA methods require independent EOS evidence.</p>
                        <div className="mt-3">
                          <RecoveryContactSecurityControl key={accountScope} compact email={accountEmail || undefined} />
                        </div>
                        <p className="mt-2 text-slate-300">Recovery email verification proves mailbox control for password recovery; it does not certify your general account email or grant another role.</p>
                      </>}
                      {accountDetail === 'access' && <>
                        <p className="text-sm font-semibold text-white">My access</p>
                        <p className="mt-1 text-slate-300">Operating capacity: <strong className="text-white">{selectedCapacityLabel || 'Unverified'}</strong></p>
                        {sessionUser?.tenantId==='WILSYTENANT-4CD2FZ4O' && currentCapacity==='tenant_owner'&&
                          <button type="button" onClick={()=>setAccessInspectionRevision(value=>value+1)}
                            disabled={accessInspection.status==='PENDING'}
                            className="mt-2 min-h-9 rounded-md border border-slate-400 px-3 text-xs font-semibold text-white hover:bg-white/10 disabled:opacity-50">
                            {accessInspection.status==='PENDING'?'Checking access…':'Refresh access'}
                          </button>}
                        {accessInspection.status==='PENDING'&&<p role="status" className="mt-3">Checking current EOS IAM authority…</p>}
                        {accessInspection.status==='VERIFIED'&&<div className="mt-3 rounded-lg border border-white/20 bg-slate-800/70 p-3">
                          <p className="font-semibold text-white">TENANT_OWNER authorization role</p>
                          <p className={accessInspection.data.assignment_status==='ACTIVE'?'font-bold text-emerald-300':'font-bold text-red-300'}>
                            {accessInspection.data.assignment_status}
                            {Number.isInteger(accessInspection.data.assignment_revision)?' · Revision '+accessInspection.data.assignment_revision:''}
                          </p>
                          {accessInspection.data.permissions.map(item=><div key={item.permission_id} className="mt-2 border-t border-white/10 pt-2">
                            <p className="break-all text-slate-100">{item.permission_id}</p>
                            <p className={item.allowed?'font-semibold text-emerald-300':'font-semibold text-red-300'}>
                              {item.allowed?'Authorized':'Denied'} · {item.reason_code}
                            </p>
                          </div>)}
                          <p className="mt-2 text-slate-300">Source: current EOS self-access inspection. No IAM grant or employment is created.</p>
                        </div>}
                        {accessInspection.status==='DENIED'&&<p role="alert" className="mt-3 text-red-300">EOS denied self-access inspection. Current IAM assignments remain unverified.</p>}
                        {accessInspection.status==='UNAVAILABLE'&&<p role="status" className="mt-3 text-amber-200">EOS IAM inspection unavailable; no permission is inferred.</p>}
                        {accessInspection.status==='INVALID'&&<p role="alert" className="mt-3 text-red-300">EOS inspection response invalid. Access remains unverified.</p>}
                        {accessInspection.status==='UNSUPPORTED'&&<p className="mt-3 text-slate-300">Founder IAM inspection requires the canonical Wilsy Owner session.</p>}
                        <p className="mt-3 text-slate-300">EOS admits each workspace and command independently. HR and Owner privileges cannot be pooled or inherited from this menu.</p>
                      </>}
                      {accountDetail === 'preferences' && <>
                        <p className="text-sm font-semibold text-white">Personal settings</p>
                        <p className="mt-2 font-semibold">Profile menu density</p>
                        <div role="group" aria-label="Profile menu density" className="mt-2 flex gap-2">
                          {['comfortable', 'compact'].map((value) => (
                            <button key={value} type="button" role="menuitemradio" aria-checked={profileDensity === value}
                              onClick={() => updateProfileDensity(value)}
                              className={`min-h-10 flex-1 rounded-lg border px-3 text-xs font-semibold capitalize focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-amber-400 ${profileDensity === value ? 'border-amber-300 bg-amber-300/15 text-amber-100' : 'border-slate-500 text-white hover:bg-white/10'}`}>
                              {value}
                            </button>
                          ))}
                        </div>
                        <p className="mt-3 text-slate-300">This preference is stored on this device only. Editing your authoritative name, contact information or organisation-wide preferences requires an EOS profile-write service.</p>
                      </>}
                    </div>
                  </section>
                ) : (
                  <div className="mt-2 border-b border-white/15 px-1 pb-2" aria-label="Account and security">
                    <p className="px-2 pb-1 text-[11px] font-semibold uppercase tracking-wider text-slate-300">Account &amp; security</p>
                    {[
                      ['identity', 'My profile'],
                      ['security', 'Security & sessions'],
                      ['access', 'My access'],
                      ['preferences', 'Personal settings'],
                    ].map(([id, label]) => (
                      <button key={id} type="button" role="menuitem"
                        onClick={() => setAccountDetail(id)}
                        className={`flex w-full items-center justify-between rounded-lg px-3 text-left text-sm font-medium text-white hover:bg-white/10 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-amber-400 ${profileDensity === 'compact' ? 'min-h-9' : 'min-h-11'}`}>
                        <span>{label}</span><span className="text-lg text-slate-400" aria-hidden="true">›</span>
                      </button>
                    ))}
                  </div>
                )}
                <button type="button" role="menuitem" onClick={() => { setUserMenuOpen(false); void onLogout(); }} className="mt-2 flex w-full items-center gap-2 rounded-lg px-2 py-3 text-left text-sm text-red-200 hover:bg-red-400/10 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#d7ad43]"><LogOut size={15}/> Sign out</button>
              </div>
            )}
          </div>}
        </div>
      </header>

      <div className={(isHrCapacity || location.pathname === '/headquarters/organization-approvals' || location.pathname === '/my-work') ? `min-h-0 flex-1 overflow-y-auto overscroll-contain${isHrCapacity ? ' bg-[#f5f7fb]' : ''}` : "min-h-0 flex-1"} data-wilsy-workspace-scroll={(isHrCapacity || location.pathname === '/headquarters/organization-approvals') ? "true" : undefined}>{children}</div>
      {!(location.pathname === '/headquarters' || (isOwnerCapacity && ['/', '/dashboard'].includes(location.pathname))) && (
        <WilsySystemFooter
          surface={isHrCapacity ? 'People · Hire to Exit' : isOwnerCapacity ? 'Headquarters · Enterprise operations' : 'WILSY OS · Authorized workspace'}
          className={(isHrCapacity || location.pathname === '/headquarters/organization-approvals') ? 'relative z-30 shrink-0' : ''}
          employerName={showTenantContext ? organisationName : ''}
          employerReference={showTenantContext ? currentTenantReference : ''}
        />
      )}

      {searchOpen && (
        <div className="fixed inset-0 z-[100] flex items-start justify-center bg-black/65 px-4 pt-[12vh] backdrop-blur-sm" onMouseDown={(event) => { if (event.target === event.currentTarget) setSearchOpen(false); }}>
          <section role="dialog" aria-modal="true" aria-labelledby="wilsy-global-search-title" className="w-full max-w-2xl overflow-hidden rounded-2xl border border-white/10 bg-[#101d32] shadow-2xl">
            <h2 id="wilsy-global-search-title" className="sr-only">{isPeopleWorkspace ? 'People search' : 'Workspace navigation'}</h2>
            <form onSubmit={submitSearch} className="flex items-center gap-3 border-b border-white/10 px-5 py-4 focus-within:ring-2 focus-within:ring-inset focus-within:ring-[#d7ad43]">
              <Search size={19} className="text-amber-300"/>
              <input id="wilsy-global-search-input" value={searchValue} onChange={(event) => setSearchValue(event.target.value)} aria-label={isPeopleWorkspace ? "Search authorized People" : "Workspace destination"} placeholder={isPeopleWorkspace ? "Employee name, role, or People workflow" : "Headquarters or My Work"} className="min-w-0 flex-1 bg-transparent text-sm text-white outline-none placeholder:text-slate-500 focus-visible:outline-none"/>
              <kbd className="rounded border border-white/10 px-2 py-1 text-[10px] text-slate-400">ESC</kbd>
              <button type="button" aria-label="Close search" onClick={() => setSearchOpen(false)}><X size={17}/></button>
            </form>
            <div className="p-5">
              <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">Quick navigation</p>
              <div className="mt-3 grid gap-2 sm:grid-cols-2">
                <button type="button" onClick={() => { navigate('/headquarters'); setSearchOpen(false); setSearchValue(''); setSearchNotice(''); }} className="flex items-center gap-3 rounded-xl border border-white/10 p-3 text-left text-sm hover:border-amber-300/40"><Home size={17} className="text-amber-300"/> Headquarters</button>
                <button type="button" onClick={() => { navigate('/headquarters?section=my-work'); setSearchOpen(false); setSearchValue(''); setSearchNotice(''); }} className="flex items-center gap-3 rounded-xl border border-white/10 p-3 text-left text-sm hover:border-amber-300/40"><CheckCircle2 size={17} className="text-amber-300"/> My Work</button>
              </div>
              {isPeopleWorkspace && <div className="mt-3 flex flex-wrap gap-2" aria-label="People module shortcuts">
                {['Workforce', 'Hiring', 'Offers', 'Headcount'].map(moduleName => (
                  <button type="button" key={moduleName} onClick={() => openPeopleModule(moduleName)}
                    className="rounded-lg border border-amber-300/30 px-3 py-2 text-xs font-semibold text-amber-100 hover:bg-amber-300/10">
                    {moduleName}
                  </button>
                ))}
              </div>}
              <p role={searchNotice ? 'status' : undefined} className="mt-4 text-xs leading-5 text-slate-400">{searchNotice || (isPeopleWorkspace ? 'Queries use the existing authorized workforce directory. No HR records are searched without EOS admission.' : 'Only Headquarters and My Work shortcuts are available here. Permission-filtered record search is not connected.')}</p>
            </div>
          </section>
        </div>
      )}
    </div>
  );
};

/**
 * @function SovereignRouter
 * @memberof WILSY_OS_CORE
 * @description Sovereign routing orchestrator. Handles authentication, tenant context,
 *              MFA, covenant signing, and navigation guard. Uses new TenantContext.
 * @returns {JSX.Element} The router component.
 * @institutional This component ensures deterministic navigation based on authentication
 *                and tenant state, enforcing institutional workflows (MFA, covenant).
 * @collaboration Wilson Khanyezi & AI Engineering (2026-08-19)
 * @epitome "Institutional Finality"
 */
const SovereignRouter = () => {
  const {
    isAuthenticated,
    user,
    tenant: authTenant,
    authStage,
    loading: authLoading,
    logout,
    sessionGeneration,
    updateSovereignIdentity,
  } = useAuth();
  // ✅ Use the new useTenants hook instead of useTenantContext
  const {
    activeTenant: currentTenant,
    loading: tenantLoading,
    bootstrapReady,
    error: tenantError,
    authorityMismatch,
  } = useTenants();

  const mesh = useSovereignMesh();
  const dataStream = useSovereignData();

  const navigate = useNavigate();
  const location = useLocation();

  // Telemetry & Context Initialization – Suppressed in DEV to prevent console flooding
  useEffect(() => {
    try {
      if (IS_DEV_MODE) return;

      if (MODEL_DEBUG) console.info('[ORCHESTRATOR-TRACE]', {
        isAuthenticated,
        userRole: user?.role,
        hasCovenant: user?.hasSignedCovenant,
        mfaRegistered: user?.mfaRegistered,
        tenantContextPresent: Boolean(currentTenant),
        meshHealth: mesh?.meshHealth,
        dataVersion: dataStream?.version,
        path: location.pathname
      });

      broadcastTelemetry(user?.tenantId || currentTenant?.tenantId || "unresolved", "NAV_EVENT", "ROUTE_CHANGE", "App", {
        path: location.pathname,
        userId: user?.id,
        tenant: currentTenant,
        meshStatus: mesh?.meshHealth
      });
    } catch (err) {
      console.error('[ORCHESTRATOR-ERROR]', { error: 'LIFECYCLE_TELEMETRY_FAILED' });
    }
  }, [isAuthenticated, currentTenant, user, location.pathname, mesh?.meshHealth, dataStream?.version]);

  // SYSTEM is a tenant-independent workforce session. Its exact EOS-issued
  // workspace projection is the only client-side discriminator; it does not
  // synthesize a tenant, membership, business capacity, or tenant permission.
  const systemServicesSession = Boolean(
    isAuthenticated
    && user?.systemServicesWorkspace?.status === 'READY'
    && user.systemServicesWorkspace.authority === 'EOS_SYSTEM_SERVICES'
    && user.systemServicesWorkspace.scope === 'SYSTEM'
    && user.systemServicesWorkspace.principalId === user.id
    && Array.isArray(user.systemServicesWorkspace.capabilities)
    && user.systemServicesWorkspace.capabilities.includes('system_services:queue:read')
  );

  const unauthenticatedEntryPath = authTenant?.tenantId ? '/login' : '/discovery';

  // 🛡️ Deterministic navigation state-machine.
  const targetPath = useMemo(() => {
    if (authLoading) return null;
    const isMfaReady = [AUTH_STATES.MFA_SETUP, AUTH_STATES.MFA_RECONCILIATION_REQUIRED, AUTH_STATES.MFA_REQUIRED, AUTH_STATES.MFA_VERIFYING].includes(authStage);
    const isMfaPending = authStage === AUTH_STATES.PRIMARY_AUTHENTICATING
      || (Boolean(location.state?.pendingPrimaryAuth) && authStage !== AUTH_STATES.FAILED);
    if (location.pathname === '/mfa' || location.pathname === '/mfa-setup') {
      return (isMfaReady || isMfaPending) ? null : '/login';
    }
    if (
      location.pathname === '/reset-password'
      || location.pathname === '/forgot-password'
      || location.pathname === '/verify-recovery-contact'
    ) return null;
    if (location.pathname === '/login' || location.pathname === '/discovery') return isAuthenticated ? '/' : null;

    // Protected application routes always require an authenticated identity.
    // A server-discovered tenant is navigation context only: it may skip
    // redundant discovery, but it never authenticates the caller.
    if (!isAuthenticated) {
      return unauthenticatedEntryPath;
    }

    // Authenticated, but user object is still hydrating: wait, never bypass.
    if (!user) {
      return null;
    }

    // Versioned legal acceptance is server-derived; the gate owns its own
    // status read and remains reachable at the compatibility /covenant path.
    if (location.pathname === '/covenant') return null;
    return ['/', '/dashboard', '/my-work', '/headquarters', '/headquarters/organization-approvals', '/people/overview', '/people/hiring', '/people/corporate-review', '/people/offers', '/people/onboarding', '/people/headcount', '/people/headcount/new', '/people/workforce', '/people/workforce/organization', '/auth/calendar/callback', '/ledger', '/tms'].includes(location.pathname) ? null : '/';
  }, [
    location.pathname,
    isAuthenticated,
    user,
    currentTenant,
    authStage,
    authLoading,
    unauthenticatedEntryPath,
  ]);

  // Execute the deterministic navigation
  useEffect(() => {
    if (targetPath && targetPath !== location.pathname) {
      navigate(targetPath, { replace: true });
    }
  }, [targetPath, location.pathname, navigate]);

  // Initial persisted-session restoration owns the full-screen bootstrap.
  // During an explicit public login or MFA challenge the mounted form owns
  // its pending choice/error state; removing it here discards the returned
  // EOS membership options and leaves the user at a blank retry.
  const publicAuthenticationInFlight = (
    ['/login', '/mfa', '/mfa-setup'].includes(location.pathname)
    && [
      AUTH_STATES.PRIMARY_AUTHENTICATING,
      AUTH_STATES.MFA_REQUIRED,
      AUTH_STATES.MFA_VERIFYING,
      AUTH_STATES.FAILED,
    ].includes(authStage)
  );
  if ((authLoading && !publicAuthenticationInFlight)
    || (isAuthenticated && (!user || !bootstrapReady || tenantLoading))) {
    return (
      <div className="flex flex-col items-center justify-center h-screen bg-black">
        <Loader2 className="w-16 h-16 text-[#D4AF37] animate-spin mb-4" />
        <p className="text-[#D4AF37] font-mono text-xs tracking-widest uppercase mb-2">Verifying Sovereign Identity...</p>
        <p className="text-gray-500 font-mono text-[10px] tracking-widest uppercase">
          Neural Mesh: {mesh?.meshHealth || 'CONNECTING'} | Data Stream V{dataStream?.version || '0'}
        </p>
      </div>
    );
  }

  if (isAuthenticated && !systemServicesSession && (authorityMismatch || tenantError || !currentTenant)) {
    return <WorkspaceBootstrapError message={authorityMismatch ? 'AUTHENTICATED_WORKSPACE_AUTHORITY_MISMATCH' : (tenantError || 'AUTHENTICATED_WORKSPACE_UNRESOLVED')} />;
  }

  const protectedRoutes = (
    <Routes>
      <Route path="/discovery" element={<TenantDiscovery />} />
      <Route path="/login" element={<SovereignLogin />} />
      <Route path="/forgot-password" element={<PasswordRecoveryRequestPortal />} />
      <Route path="/verify-recovery-contact" element={<RecoveryContactVerificationPortal />} />
      <Route path="/reset-password" element={<PasswordResetPortal />} />
      <Route path="/mfa" element={
        [AUTH_STATES.MFA_SETUP, AUTH_STATES.MFA_RECONCILIATION_REQUIRED, AUTH_STATES.MFA_REQUIRED, AUTH_STATES.MFA_VERIFYING].includes(authStage)
          ? <SovereignMfaPortal />
          : ((authStage === AUTH_STATES.PRIMARY_AUTHENTICATING || (location.state?.pendingPrimaryAuth && authStage !== AUTH_STATES.FAILED))
            ? <div role="status" data-testid="mfa-transition">Preparing secure MFA challenge…</div>
            : <Navigate to="/login" replace />)
      } />
      <Route path="/mfa-setup" element={
        [AUTH_STATES.MFA_SETUP, AUTH_STATES.MFA_RECONCILIATION_REQUIRED, AUTH_STATES.MFA_REQUIRED, AUTH_STATES.MFA_VERIFYING].includes(authStage)
          ? <SovereignMfaPortal />
          : ((authStage === AUTH_STATES.PRIMARY_AUTHENTICATING || (location.state?.pendingPrimaryAuth && authStage !== AUTH_STATES.FAILED))
            ? <div role="status" data-testid="mfa-transition">Preparing secure MFA challenge…</div>
            : <Navigate to="/login" replace />)
      } />
      <Route path="/covenant" element={<Navigate to="/" replace />} />
      <Route path="/headquarters" element={
        isAuthenticated && user && !systemServicesSession
          ? <ErrorBoundary><SovereignDashboardController key={[user.id, user.tenantId, user.role, user.workspaceId, user.businessRole].map((part) => String(part || '')).join(':')} user={user} onLogout={logout} initialWorkspace="headquarters" /></ErrorBoundary>
          : <Navigate to="/" replace />
      } />
      <Route path="/headquarters/organization-approvals" element={
        isAuthenticated && user && !systemServicesSession
          && user.role === 'tenant_owner' && user.tenantId === 'WILSYTENANT-4CD2FZ4O'
          ? <ErrorBoundary><FounderOrganizationApprovals /></ErrorBoundary>
          : <Navigate to="/headquarters" replace />
      } />
      <Route path="/auth/calendar/callback" element={
        <Navigate to={calendarOAuthCallbackTarget({
          isAuthenticated, user, systemServicesSession, search: location.search,
        })} replace />
      } />
      <Route path="/people/overview" element={
        isAuthenticated && user && !systemServicesSession
          ? user.role === 'tenant_owner' && user.tenantId === 'WILSYTENANT-4CD2FZ4O'
            ? <Navigate to="/headquarters?section=hr-workspace" replace />
            : <ErrorBoundary><SovereignDashboardController user={user} onLogout={logout} /></ErrorBoundary>
          : <Navigate to="/" replace />
      } />
      <Route path="/candidate-portal/interviews" element={
        isAuthenticated && user && !systemServicesSession
          ? <ErrorBoundary><HrCandidateInterviewPortal
              tenantId={user.tenantId} principalId={user.id}
              scopeKey={[user.id,user.tenantId,user.role,user.workspaceId,
                sessionGeneration].map(part=>String(part||'')).join(':')}/></ErrorBoundary>
          : <Navigate to="/login" replace />
      } />
      <Route path="/people/hiring" element={
        isAuthenticated && user && !systemServicesSession
          ? user.role === 'tenant_owner' && user.tenantId === 'WILSYTENANT-4CD2FZ4O'
            ? <Navigate to="/headquarters?section=hr-workspace" replace />
            : <ErrorBoundary><SovereignDashboardController user={user} onLogout={logout} /></ErrorBoundary>
          : <Navigate to="/" replace />
      } />
      <Route path="/people/corporate-review" element={
        isAuthenticated && user && !systemServicesSession
          && user.tenantId === 'WILSYTENANT-4CD2FZ4O'
          && (user.businessRole || user.role) === 'tenant_hr_director'
          ? <ErrorBoundary><FounderCorporateEvidenceReview
              principalId={user.id} sessionGeneration={sessionGeneration}/></ErrorBoundary>
          : <Navigate to="/people/overview" replace />
      } />
      <Route path="/people/offers" element={
        isAuthenticated && user && !systemServicesSession
          ? user.role === 'tenant_owner' && user.tenantId === 'WILSYTENANT-4CD2FZ4O'
            ? <Navigate to="/headquarters?section=hr-workspace" replace />
            : <ErrorBoundary><SovereignDashboardController user={user} onLogout={logout} /></ErrorBoundary>
          : <Navigate to="/" replace />
      } />
      <Route path="/people/onboarding" element={
        isAuthenticated && user && !systemServicesSession
          ? user.role === 'tenant_owner' && user.tenantId === 'WILSYTENANT-4CD2FZ4O'
            ? <Navigate to="/headquarters?section=hr-workspace" replace />
            : <ErrorBoundary><SovereignDashboardController user={user} onLogout={logout} /></ErrorBoundary>
          : <Navigate to="/" replace />
      } />
      <Route path="/people/headcount/*" element={
        isAuthenticated && user && !systemServicesSession
          ? user.role === 'tenant_owner' && user.tenantId === 'WILSYTENANT-4CD2FZ4O'
            ? <ErrorBoundary><FounderHeadcountApprovals /></ErrorBoundary>
            : <ErrorBoundary><SovereignDashboardController user={user} onLogout={logout} /></ErrorBoundary>
          : <Navigate to="/" replace />
      } />
      <Route path="/people/workforce/*" element={
        isAuthenticated && user && !systemServicesSession
          ? user.role === 'tenant_owner' && user.tenantId === 'WILSYTENANT-4CD2FZ4O'
            ? <Navigate to="/headquarters?section=hr-workspace" replace />
            : <ErrorBoundary><SovereignDashboardController user={user} onLogout={logout} /></ErrorBoundary>
          : <Navigate to="/" replace />
      } />
      <Route path="/pos" element={
        isAuthenticated && user && !systemServicesSession
          ? <ErrorBoundary><POSWorkspace /></ErrorBoundary>
          : <Navigate to="/" replace />
      } />
      <Route path="/my-work" element={
        isAuthenticated && user && !systemServicesSession
          ? <Navigate to={{
              pathname: '/headquarters',
              search: (() => {
                const params = new URLSearchParams(location.search);
                params.set('section', 'my-work');
                const focusKey = location.state?.focusWorkItem;
                if (typeof focusKey === 'string' && focusKey.length <= 240) params.set('work', focusKey);
                return '?' + params.toString();
              })(),
            }} state={location.state} replace />
          : <Navigate to="/" replace />
      } />
      <Route path="/signature" element={<Navigate to="/covenant" replace />} />
      <Route path="/" element={isAuthenticated && user ? (
        ['tenant_hr_director', 'tenant_hr_manager'].includes(user.businessRole || user.role)
          ? <Navigate to="/people/overview" replace />
          : (user.businessRole || user.role) === 'tenant_owner' && !systemServicesSession
            ? <Navigate to={{ pathname: '/headquarters', search: location.search }} replace />
            : <ErrorBoundary><SovereignDashboardController user={user} onLogout={logout} /></ErrorBoundary>
      ) : <Navigate to={unauthenticatedEntryPath} replace />} />
      {/* Explicit /dashboard route for soft navigation */}
      <Route path="/dashboard" element={
        isAuthenticated && user ? <ErrorBoundary><SovereignDashboardController user={user} onLogout={logout} /></ErrorBoundary> : <Navigate to={unauthenticatedEntryPath} replace />
      } />
      <Route path="/ledger" element={
        isAuthenticated && user ? (
          <ErrorBoundary>
            <LedgerExplorer
              tenantId={currentTenant?.id || currentTenant?.tenantId || user?.tenantId || null}
              userRole={user?.role || user?.userRole || 'viewer'}
            />
          </ErrorBoundary>
        ) : <Navigate to={unauthenticatedEntryPath} replace />
      } />
      {/* 🆕 /tms route with permission guard – ONLY for founders/superadmins */}
      <Route path="/tms" element={
        isAuthenticated && user ? (
          <ProtectedTmsRoute user={user}>
            <ErrorBoundary><Sovereign_TenantManager /></ErrorBoundary>
          </ProtectedTmsRoute>
        ) : <Navigate to={unauthenticatedEntryPath} replace />
      } />
      <Route path="/*" element={<Navigate to="/" replace />} />
    </Routes>
  );

  return isAuthenticated
    ? <AuthenticatedGlobalChrome user={user} onLogout={logout}>{protectedRoutes}</AuthenticatedGlobalChrome>
    : protectedRoutes;
};

/**
 * @description Render the loading surface while EOS workspace authority resolves.
 * @collaboration Authenticated bootstrap and legal-acceptance boundaries.
 * @institutional Loading presentation grants no admission or financial authority.
 * @returns {JSX.Element} A bounded loading message; no provider or session is created.
 */
const WorkspaceBootstrapSurface = () => (
  <div data-testid="workspace-bootstrap" className="flex min-h-screen flex-col items-center justify-center bg-black text-center">
    <Loader2 className="mb-4 h-12 w-12 animate-spin text-[#D4AF37]" />
    <p className="font-mono text-xs tracking-widest uppercase text-[#D4AF37]">Preparing secure workspace</p>
    <p className="mt-2 max-w-md px-6 font-mono text-[10px] tracking-widest uppercase text-gray-500">Validating authenticated tenant authority...</p>
  </div>
);


const WorkspaceBootstrapError = ({ message, title = 'Workspace access is unavailable' }) => (
  <div data-testid="workspace-bootstrap-error" role="alert" className="flex min-h-screen flex-col items-center justify-center bg-black px-6 text-center">
    <p className="font-mono text-xs tracking-widest uppercase text-red-300">{title}</p>
    <p className="mt-3 max-w-lg font-mono text-[10px] tracking-widest uppercase text-gray-500">{typeof message === 'string' ? message : 'WORKSPACE_AUTHORITY_UNAVAILABLE'}</p>
  </div>
);

// In-flight transport sharing only: no completed acceptance is cached as
// authority. Keys include the exact bearer and scope and are never logged.
const platformAdmissionReads = new Map();
const PLATFORM_ADMISSION_STATES = new Set([
  'COMPLETE', 'USER_TERMS_REQUIRED', 'ADMIN_ACK_REQUIRED',
  'OWNER_AGREEMENTS_REQUIRED', 'MATERIAL_REACCEPTANCE_REQUIRED',
  'DOCUMENT_APPROVAL_REQUIRED',
]);

const acquirePlatformAdmission = (token, scope) => {
  const key = JSON.stringify([token, scope]);
  let entry = platformAdmissionReads.get(key);
  if (!entry) {
    const controller = new AbortController();
    entry = { controller, subscribers: 0, promise: null };
    const owned = entry;
    entry.promise = api.get('/legal-acceptance/status', {
      headers: { Authorization: 'Bearer ' + token },
      skipAuthRedirect: true,
      signal: controller.signal,
    }).finally(() => {
      if (platformAdmissionReads.get(key) === owned) platformAdmissionReads.delete(key);
    });
    platformAdmissionReads.set(key, entry);
  }
  entry.subscribers += 1;
  let released = false;
  return {
    promise: entry.promise,
    release: () => {
      if (released) return;
      released = true;
      entry.subscribers -= 1;
      queueMicrotask(() => {
        if (entry.subscribers === 0 && platformAdmissionReads.get(key) === entry) {
          platformAdmissionReads.delete(key);
          entry.controller.abort();
        }
      });
    },
  };
};

const validatePlatformAdmission = (plan, user) => {
  if (
    !plan || plan.admissionScope !== 'PLATFORM_WORKSPACE'
    || plan.tenantId !== user.tenantId || plan.principalId !== user.id
    || !PLATFORM_ADMISSION_STATES.has(plan.status)
    || !Array.isArray(plan.documents)
    || (plan.status === 'COMPLETE' && plan.documents.some((document) => document.accepted !== true))
  ) throw new Error('PLATFORM_ADMISSION_CONTRACT_INVALID');
  return plan;
};

const platformAdmissionError = (error) => {
  const status = error?.response?.status;
  if (status === 401) return { code: 'SESSION_EXPIRED', title: 'Sign-in needs verification' };
  if (status === 403) return { code: 'PLATFORM_ADMISSION_FORBIDDEN', title: 'Workspace admission is not authorized' };
  if (error?.message === 'PLATFORM_ADMISSION_CONTRACT_INVALID') {
    return { code: 'PLATFORM_ADMISSION_CONTRACT_INVALID', title: 'Workspace admission could not be verified' };
  }
  if (error?.code === 'ECONNABORTED' || error?.code === 'ETIMEDOUT') {
    return { code: 'PLATFORM_ADMISSION_SLOW', title: 'Workspace agreement verification is slow' };
  }
  return status
    ? { code: 'PLATFORM_ADMISSION_UNAVAILABLE', title: 'Workspace agreement service is unavailable' }
    : { code: 'PLATFORM_ADMISSION_UNREACHABLE', title: 'Workspace agreement service could not be reached' };
};

const PlatformAdmissionSession = ({ auth, scope, runtime }) => {
  const navigate = useNavigate();
  const [phase, setPhase] = useState('LOADING');
  const [plan, setPlan] = useState(null);
  const [error, setError] = useState(null);
  const activeRef = useRef(false);
  const ownedReadsRef = useRef(new Set());

  const readStatus = useCallback(async () => {
    if (!activeRef.current) throw new Error('PLATFORM_ADMISSION_REQUEST_SUPERSEDED');
    const read = acquirePlatformAdmission(auth.token, scope);
    ownedReadsRef.current.add(read.release);
    try {
      const response = await read.promise;
      if (!activeRef.current) throw new Error('PLATFORM_ADMISSION_REQUEST_SUPERSEDED');
      return validatePlatformAdmission(response?.data, auth.user);
    } finally {
      read.release();
      ownedReadsRef.current.delete(read.release);
    }
  }, [auth.token, auth.user.id, auth.user.tenantId, scope]);

  const classifyFailure = useCallback((requestError) => {
    if (!activeRef.current) return;
    const classified = platformAdmissionError(requestError);
    setError(classified);
    setPhase('UNAVAILABLE');
    if (requestError?.response?.status === 401) {
      window.dispatchEvent(new CustomEvent('wilsy:session-invalidated'));
    }
  }, []);

  useEffect(() => {
    let current = true;
    activeRef.current = true;
    readStatus().then((nextPlan) => {
      if (!current || !activeRef.current) return;
      setPlan(nextPlan);
      setPhase(nextPlan.status === 'COMPLETE' ? 'COMPLETE' : 'REQUIRED');
    }).catch((requestError) => {
      if (current) classifyFailure(requestError);
    });
    return () => {
      current = false;
      activeRef.current = false;
      for (const release of ownedReadsRef.current) release();
      ownedReadsRef.current.clear();
    };
  }, [classifyFailure, readStatus]);

  const releaseWorkspace = (confirmedPlan) => {
    if (!activeRef.current) return;
    try {
      const confirmed = validatePlatformAdmission(confirmedPlan, auth.user);
      if (confirmed.status !== 'COMPLETE') return;
      setPlan(confirmed);
      setPhase('COMPLETE');
      navigate('/', { replace: true });
    } catch (requestError) {
      classifyFailure(requestError);
    }
  };

  const requestOptions = useMemo(() => ({
    headers: { Authorization: 'Bearer ' + auth.token },
    skipAuthRedirect: true,
  }), [auth.token]);

  if (phase === 'LOADING') return <WorkspaceBootstrapSurface />;
  if (phase === 'COMPLETE') return runtime;

  return (
    <AuthenticatedGlobalChrome user={auth.user} onLogout={auth.logout} workspaceReleased={false}>
      {phase === 'UNAVAILABLE' ? (
        <WorkspaceBootstrapError title={error?.title} message={error?.code} />
      ) : (
        <Routes>
          <Route path="/covenant" element={
            <LegalAcceptanceGate initialPlan={plan} presentation="platform"
              loadStatus={readStatus} requestOptions={requestOptions}
              onRequestError={classifyFailure} onComplete={releaseWorkspace} />
          } />
          <Route path="*" element={<Navigate to="/covenant" replace />} />
        </Routes>
      )}
    </AuthenticatedGlobalChrome>
  );
};

/**
 * @description Resolve mandatory platform-use agreements for one current EOS
 * session. This is not a Legal Operations product or practice admission gate.
 * @collaboration AuthProvider, TenantProvider, approved document/acceptance
 * registries, LegalAcceptanceGate presentation and protected runtime composition.
 * @institutional No read starts before authenticated bootstrap, exact tenant and
 * a non-empty canonical bearer. Session/capacity changes remount the boundary;
 * late responses cannot reuse a prior COMPLETE projection. No IAM, commercial,
 * persistence, transaction or financial authority is created.
 * @param {{runtime?: React.ReactNode}} props Optional deterministic render seam.
 * @returns {JSX.Element} Unverified loading, platform agreement/error or released runtime.
 */
export const LegalAcceptanceBoundary = ({ runtime = <RuntimeComposition /> }) => {
  const auth = useAuth();
  const credentialRevision = useRef({ token: auth.token, revision: 0 });
  if (credentialRevision.current.token !== auth.token) {
    credentialRevision.current = { token: auth.token, revision: credentialRevision.current.revision + 1 };
  }
  const tenantId = auth.user?.tenantId;
  const ready = Boolean(
    auth.isAuthenticated && auth.authStage === AUTH_STATES.AUTHENTICATED
    && !auth.loading && auth.user?.id && tenantId
    && typeof auth.token === 'string' && auth.token.trim() === auth.token
    && auth.token && !/^(undefined|null)$/i.test(auth.token)
  );
  if (!ready) return <WorkspaceBootstrapSurface />;
  const scope = JSON.stringify([
    auth.user.id, tenantId, auth.user.role, auth.user.workspaceId,
    auth.user.membershipRevision, auth.user.businessRoleRevision,
    auth.sessionGeneration, credentialRevision.current.revision,
  ]);
  return <PlatformAdmissionSession key={scope} auth={auth} scope={scope} runtime={runtime} />;
};

const RuntimeComposition = () => (
  <SovereignOrchestrator>
    <DataOrchestratorProvider>
      <SovereignRouter />
    </DataOrchestratorProvider>
  </SovereignOrchestrator>
);

const AuthenticatedRuntimeComposition = () => {
  const { isAuthenticated, authStage, loading, token, sessionGeneration, user } = useAuth();
  const { activeTenant } = useTenants();

  if (!isAuthenticated || loading || authStage !== AUTH_STATES.AUTHENTICATED || !token || !user?.id || !user?.tenantId || !activeTenant) {
    return <WorkspaceBootstrapError message="AUTHENTICATED_WORKSPACE_UNRESOLVED" />;
  }

  return (
    <>
      <RuntimeComposition />
      <WilsyOSIntelligenceDockRuntime
        key={JSON.stringify([user.id, user.tenantId, user.role, user.workspaceId, sessionGeneration])}
        sessionGeneration={sessionGeneration}
        authenticated
        authUser={user}
        activeTenant={activeTenant}
      />
    </>
  );
};

/**
 * @description Bind authenticated tenant presentation to exact EOS bootstrap truth.
 * @collaboration AuthProvider, TenantProvider and AuthenticatedBootstrapBoundary.
 * @institutional SYSTEM admission remains separately server-owned; tenant and
 * business capacities are never merged. Browser state cannot create membership,
 * legal acceptance or financial authority. No mutation or transaction is owned.
 * @param {{runtime?: React.ReactNode}} props Optional test-owned render seam.
 * @returns {JSX.Element} Independently gated SYSTEM, tenant or unauthenticated UI.
 */
export const AuthenticatedTenantBoundary = ({ runtime }) => {
  const { isAuthenticated, authStage, loading, token, sessionGeneration, tenant, user } = useAuth();
  if (!isAuthenticated) return <RuntimeComposition />;
  if (loading || authStage !== AUTH_STATES.AUTHENTICATED || !token || !user?.id) return <WorkspaceBootstrapSurface />;

  // Global SYSTEM principals have no tenant membership by design. Mount the
  // existing authenticated SYSTEM dashboard path without TenantProvider or
  // tenant bootstrap; the EOS workspace projection above is still required
  // before SovereignRouter treats the session as SYSTEM.
  const systemServicesSession = Boolean(
    user?.systemServicesWorkspace?.status === 'READY'
    && user.systemServicesWorkspace.authority === 'EOS_SYSTEM_SERVICES'
    && user.systemServicesWorkspace.scope === 'SYSTEM'
    && user.systemServicesWorkspace.principalId === user.id
    && Array.isArray(user.systemServicesWorkspace.capabilities)
    && user.systemServicesWorkspace.capabilities.includes('system_services:queue:read')
  );
  if (systemServicesSession) return <RuntimeComposition />;

  return (
    <TenantProvider key={JSON.stringify([user.id, user.tenantId, user.role, user.workspaceId, user.membershipRevision, user.businessRoleRevision, sessionGeneration])} initialTenant={tenant} authenticatedTenantId={String(user?.tenantId || '')}>
      <AuthenticatedBootstrapBoundary runtime={runtime} />
    </TenantProvider>
  );
};

const AuthenticatedBootstrapBoundary = ({ runtime }) => {
  const { activeTenant, bootstrapReady, loading, error, authorityMismatch } = useTenants();
  if (!bootstrapReady || loading) return <WorkspaceBootstrapSurface />;
  if (authorityMismatch || error || !activeTenant) {
    return <WorkspaceBootstrapError message={authorityMismatch ? 'AUTHENTICATED_WORKSPACE_AUTHORITY_MISMATCH' : (error || 'AUTHENTICATED_WORKSPACE_UNRESOLVED')} />;
  }
  return (
    <LegalAcceptanceBoundary runtime={runtime || <AuthenticatedRuntimeComposition />} />
  );
};

/**
 * @function App
 * @description Compose the single browser root and server-authorized tenant boundary.
 * @collaboration ErrorBoundary, AuthProvider, Router and AuthenticatedTenantBoundary.
 * @institutional Browser composition cannot issue identity, membership, MFA,
 * permission, legal-acceptance, payment or settlement authority. No persistence
 * or transaction is owned here; protected requests revalidate current EOS truth.
 * @returns {JSX.Element} Application root with bounded loading and denial states.
 */
function App() {
  return (
    <ErrorBoundary>
      <AuthProvider>
        <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
                <Suspense fallback={
                  <div className="flex flex-col items-center justify-center h-screen bg-black">
                    <Loader2 className="w-16 h-16 text-[#D4AF37] animate-spin mb-4" />
                    <div className="text-[#D4AF37] font-mono text-xs uppercase tracking-[0.3em]">Loading Sovereign Modules...</div>
                  </div>
                }>
                  <div className="wilsy-os-container h-screen bg-black text-white">
                    <AuthenticatedTenantBoundary />
                  </div>
                </Suspense>
              </Router>
      </AuthProvider>
    </ErrorBoundary>
  );
}

export default App;

/**
 * ARTIFACT: client/src/App.jsx
 * VERSION: v20.26.0-HEADQUARTERS-FOOTER-OWNERSHIP
 * AUTHORITY BOUNDARY: client route and protected-runtime composition only; Python EOS remains authentication, tenant and legal-acceptance authority
 * TENANT POSTURE: discovered tenant may choose login routing but cannot establish authenticated or protected scope
 * FAIL-CLOSED POSTURE: auth revalidation waits; unresolved legal status remains sealed; only server-confirmed legal COMPLETE mounts protected runtime
 * FINANCIAL EXECUTION AUTHORITY: none; Kennel EOS remains exclusive
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
