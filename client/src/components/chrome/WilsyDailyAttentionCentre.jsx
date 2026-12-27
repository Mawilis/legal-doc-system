/**
 * TITLE: WILSY OS Authenticated Daily Attention Centre
 * VERSION: v3.15.0-INVALIDATION-SAFE-PROJECTION-READ
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Interactive notification-bell entry to exact-tenant, authorised
 *          EOS My Work triage, with actionable navigation to source-owned
 *          completion. Does not masquerade task counts as unread notifications.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/chrome/WilsyDailyAttentionCentre.jsx
 * COLLABORATION / OWNERSHIP: Python EOS /api/my-work owns work visibility;
 *                            App.jsx owns authenticated chrome and navigation.
 * CERTIFICATION / UPDATE DATE: 2026-11-17
 * CHANGELOG: v3.15.0-INVALIDATION-SAFE-PROJECTION-READ separates invalidation-triggered shared reads from explicit forced refreshes; the attention subscriber no longer force-aborts global chrome after source completion.
 * CHANGELOG: v3.14.0-SHARED-COMPLETION-READBACK reuses the exact-scope read started by shared invalidation for completion readback; avoids force-aborting the global chrome subscriber while retaining independent source/feed reconciliation.
 * CHANGELOG: v3.13.0-VERIFIED-ZERO-COUNT-LABEL keeps the accessible active-work count available when the verified EOS count is zero, distinguishing verified empty work from unavailable state.
 * CHANGELOG: v3.12.0-CONCURRENT-VERIFIED-SOURCE-READS reuses only still-valid exact-session read-through cache instead of forcing a duplicate read on opening; displays a compact non-authoritative task skeleton during verification.
 * CHANGELOG: v3.12.0-CONCURRENT-VERIFIED-SOURCE-READS runs independent EOS My Work and Attention GETs concurrently on session admission and refresh; holds feed privately until coverage is verified against current projection. No partial results or new permissions.
 * CHANGELOG: v3.11.0-SCOPED-REUSE-BOUNDED-LOAD reuses scoped read-through cache and renders a bounded loading skeleton.
 * CHANGELOG: v3.10.1-FOUR-EDGE-KEYBOARD-RESIZE enables the
 *          top resize edge and makes keyboard arrow controls match
 *          the moving boundary. Full pointer resize stays bounded
 *          by viewport and minimum readable dimensions.
 * CHANGELOG: v3.10.0-ATTENTION-CONTEXTUAL-HEADER lets the
 *          operating panel header follow detail, briefing, calendar
 *          and creation focus from its reusable task workspace.
 *          Header state is presentation-only and per-session.
 * CHANGELOG: v3.9.0-EDGE-RESIZABLE-WORKSPACE adds
 *          bounded pointer/keyboard edge resizing for the operating
 *          panel; preserves float/dock, view state and EOS scope.
 * CHANGELOG: v3.8.1-BLUEPRINT-JSX-CLOSURE corrects the
 *          JSX class expression closing token in the expanded bell
 *          task action. No EOS behavior, authority or source changes.
 * CHANGELOG: v3.8.0-SHARED-WORK-BLUEPRINT-ATTENTION unifies
 *          bell task rows with the reusable source-owned workforce
 *          blueprint, preserving authenticated My Work handoff.
 * CHANGELOG: v3.7.0-DRAFT-CREATION-TRUTH differentiates a
 *            persisted CRM draft receipt from published active work,
 *            retaining source-verified creation and refreshing real feeds.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
 * SECURITY / PRIVACY POSTURE: No browser-persisted queue, invented notices,
 *                            unread receipts or browser-granted permissions.
 * TENANT BOUNDARY: Current authenticated tenant/principal/session scoped;
 *                  foreign or invalid source and command evidence fails closed.
 * AUTHORITY BOUNDARY: Read-only EOS projection; source-owned Python EOS
 *                     endpoints independently authorize every mutation.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively executes funds.
 * CHANGELOG: v3.6.0-ACCEPTED-RECEIPT-RECONCILIATION retains a validated
 *            source completion receipt with exact tenant/session/item/note
 *            context when fresh readback is pending or unavailable. Subsequent
 *            attempts reconcile with reads only and never resubmit the command.
 *            The detail form labels accepted-but-unverified work accurately.
 *            v3.5.0-COMPLETION-READBACK-GATE waits for a verified source
 *            completion receipt and fresh exact-scope unified and attention
 *            reads before returning success; the item must be absent from both
 *            active projections. Failed readback preserves the prior row and
 *            evidence, marked unavailable where appropriate.
 *            v3.4.0-SOURCE-CONFLICT-RECONCILIATION refreshes the current exact-scope
 *            projection after source create or completion returns HTTP 409;
 *            the existing draft/row remains visible and no success is claimed.
 *            v3.1.0-SOURCE-CREATE-VALIDATION-EVIDENCE
 *            surfaces safe EOS 422 field codes rather than concealing
 *            business-request failures behind generic validation copy.
 *            v3.2.0-EXPLICIT-VERIFIED-VIEW-CONTINUITY keeps the exact-scope
 *            verified workspace mounted during refresh, binds each result
 *            page to its verified criteria, aborts superseded reads, and
 *            clears rows on authorization or session invalidation.
 *            v3.3.0-DEADLINE-BOUNDARY-REVALIDATION schedules an exact-scope
 *            source revalidation when the next active absolute deadline passes
 *            and rechecks on tab visibility; counts and rows remain EOS-derived.
 *            v3.0.0-SOURCE-CONFIRMED-RAIL-RELEASE returns
 *            completion success to its presenting detail rail only after
 *            source EOS readback, releasing mobile bulk-triage controls;
 *            refusals retain the inspected record and evidence.
 *            v2.9.0-SOURCE-OWNED-COMPLETE-ATTEMPT allows
 *            user-initiated completion for current exact-source, verified
 *            active work despite optional capability-probe outage;
 *            authoritative EOS POST still rechecks permission and state.
 *            v2.8.0-CREATE-TO-LIVE-WORK-REVALIDATION
 *            returns successful source creation to unfiltered work,
 *            immediately refetches source work and retains EOS readback.
 *            v2.7.0-SOURCE-OWNED-CREATE-ATTEMPT exposes
 *            a user-initiated source create action despite optional IAM
 *            probe failure; EOS remains the independent write authority.
 *            v2.6.0-ISOLATED-SOURCE-COMMAND-RECOVERY admits
 *            independently verified actions for each available source,
 *            identifies unavailable source commands without hiding healthy
 *            CRM work execution, and preserves exact-scope write gating.
 *            v2.5.1-STABLE-ACTION-CAPABILITY-RECHECK keeps
 *            same-session command forms mounted during action IAM refresh,
 *            disables writes until refreshed authorization returns, and
 *            clears stale capabilities on scope change or denial.
 *            v2.5.0-BOUNDED-SOURCE-BULK-COMPLETION executes
 *            at most 25 independently authorized source completions,
 *            records confirmed successes and individual failures, and
 *            revalidates shared work without inventing atomic bulk authority.
 *            v2.4.1-SOURCE-MUTATION-REVALIDATION-GUARD disables
 *            work creation and completion while the selected EOS read
 *            is being revalidated, preserving source-command currentness.
 *            v2.4.0-EXECUTIVE-SOURCE-WORK-CREATION adds
 *            the authenticated, idempotent create action for existing CRM,
 *            Operations and Intelligence work, with verified EOS readback.
 *            v2.3.0-SOURCE-OWNED-EXECUTIVE-COMPLETION checks
 *            EOS action availability independently, delegates Operations
 *            and Intelligence completion to source-owned authenticated POSTs,
 *            and invalidates current My Work only after source confirmation.
 *            v2.2.0-STABLE-ATTENTION-REVALIDATION keeps verified
 *            same-session work visible during refresh and preserves search
 *            focus, row selection and the detail rail across reads.
 *            v2.1.1-FULL-SCOPE-ATTENTION-CALENDAR passes the
 *            independently verified current My Work snapshot into Calendar,
 *            excluding filtered attention-page truncation from deadline view.
 *            v2.1.0-WIDE-AUTHORISED-EXECUTIVE-COCKPIT gives
 *            authenticated triage a responsive 920px cockpit with room for
 *            a 390px detail rail; isolated historic fixtures keep 460px.
 *            Floating clamp/docking uses actual matching panel width.
 *            v2.0.0-AUTHENTICATED-ATTENTION-WORKSPACE mounts a
 *            governed dense inbox/briefing/detail UI only after the authenticated
 *            AttentionItem feed validates; isolated My Work fixtures retain
 *            their historical verification seam and source-owned navigation.
 *            v1.9.2-LEGACY-EMPTY-COPY-COMPATIBILITY retains
 *            the proven isolated legacy empty-state copy, while real
 *            authenticated feeds add explicit omitted-source context.
 *            v1.9.1-FULL-FEED-RECOVERY-BACKOFF resets the retry
 *            schedule only after BOTH source aggregation and the AttentionItem
 *            read succeed, preventing repeated short retries on prolonged 503.
 *            v1.9.0-SAFE-ATTENTION-READ-RECOVERY preserves the Mac recovery contract in the
 *            integrated AttentionItem feed: transient failures recover via
 *            bounded delayed revalidation, browser reconnect and visibility;
 *            401/403 and malformed source evidence remain fail-closed.
 *            v1.8.1-EXACT-ATTENTION-COVERAGE-RESET shows all non-represented sources
 *            without inferring licence or permission, and clears obsolete
 *            pagination state whenever the source or filter changes.
 *            v1.8.0-SERVER-AUTHORISED-ATTENTION-TRIAGE consumes EOS-authorised cursor-paginated
 *            AttentionItems for real server-side triage and source selection;
 *            an unavailable feed cannot masquerade as a cleared enterprise
 *            queue. Direct OPEN navigation retains source-owned authority.
 *            v1.7.0-EXECUTIVE-TRIAGE-INTENT turns the four
 *            EOS-backed filter controls into an explained triage decision:
 *            per-filter verified counts, an explicit source-safe next action,
 *            and an empty-state recovery path without fabricated work.
 *            v1.6.0-OPERATIONAL-ATTENTION-HANDOFF gives zero-work
 *            Operations sessions a real source-owned create/manage entry,
 *            provides one-click work-item handoff without hidden expansion,
 *            labels source selection as filtering (not an executable command),
 *            and removes the unrelated HR shortcut from non-HR coverage.
 *            v1.5.1-VERIFIED-ZERO-VS-UNAVAILABLE distinguishes
 *            EOS-verified zero active work from a truly unavailable work
 *            count in the accessible bell label; a zero count never draws
 *            a decorative unread badge or invents notifications.
 *            v1.5.0-EXACT-SESSION-ATTENTION-COUNT-CURRENTNESS gives the
 *            independently source-confirmed current global count precedence
 *            over a formerly open panel's stale snapshot, clears stale closed
 *            projections and revalidates open panels on source invalidation
 *            via the same authenticated EOS work-read coordinator.
 *            v1.4.0-EOS-SOURCE-COVERAGE uses the canonical projection contract
 *            to derive source options and empty-state wording from EOS coverage;
 *            no empty queue is routed automatically into HR.
 *            v1.3.0-CALENDAR-EXPLICIT-DISMISSAL makes the date view explicitly dismissible
 *            with a prominent Close calendar action and layered Escape
 *            contract: calendar first, panel second. Work state is retained.
 *            v1.2.0-PORTALLED-VIEWPORT-FLOATING portals the floating panel beyond the
 *            backdrop-filtered app header, anchors dock position to the bell
 *            and keeps outside dismissal correct for portalled UI.
 *            v1.1.0-FLOATING-WORK-CALENDAR adds an accessible movable/dockable work panel,
 *            a real EOS work deadline calendar, and action handoffs to
 *            source-authorised My Work and HR workflows.
 *            v1.0.1-STRICT-PROJECTION-DATE-VALIDATION also rejects
 *            malformed EOS snapshot timestamps before UI date formatting.
 *            v1.0.0-EOS-AUTHORISED-DAILY-ATTENTION implements on-demand work
 *            fetching, scoped validation, due/priority/source triage, search,
 *            keyboard/outside dismissal, safe refresh, detail expansion and
 *            source-owned action navigation.
 */

import React, { useContext, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import {
  AlertTriangle, ArrowRight, Bell, CalendarDays, CheckCircle2,
  ChevronDown, Clock3, Grip, Pin, RefreshCw, Search, X,
} from 'lucide-react';
import api from '../../services/api.js';
import AuthContext from '../../contexts/authContext.jsx';
import {
  currentUnifiedMyWorkScope,
  readUnifiedMyWork,
  subscribeUnifiedMyWork, invalidateUnifiedMyWork,
} from '../../services/unifiedMyWorkSync.js';
import {
  assertUnifiedMyWorkProjection,
  unifiedMyWorkSourceLabel,
} from '../../services/unifiedMyWorkProjection.js';
import WilsyWorkDeadlineCalendar from './WilsyWorkDeadlineCalendar.jsx';
import {
  readAttentionFeed, readAttentionSourceActions, completeAttentionSourceWork,
  createAttentionSourceWork,
} from '../../services/attentionFeedClient.js';
import DailyAttentionWorkspace from '../attention/DailyAttentionWorkspace.jsx';
import { WorkTaskBlueprintRow, workTaskBlueprint } from '../workspaces/WorkTaskBlueprint.jsx';

const FILTERS = Object.freeze([
  { id: 'ALL', label: 'All work', purpose: 'Review every active item currently included by EOS.' },
  { id: 'OVERDUE', label: 'Overdue', purpose: 'Address missed deadlines in the authorised queue.' },
  { id: 'TODAY', label: 'Due today', purpose: 'Act on commitments due before the working day ends.' },
  { id: 'HIGH', label: 'High priority', purpose: 'Review critical and high-priority work first.' },
]);

const urgencyOrder = (item) => item.is_overdue ? 0
  : ['CRITICAL', 'HIGH'].includes(item.priority) ? 1 : 2;
const nextWorkItem = (items) => [...items].sort((a, b) => {
  const urgency = urgencyOrder(a) - urgencyOrder(b);
  if (urgency) return urgency;
  const first = a.due_at ? Date.parse(a.due_at) : Number.POSITIVE_INFINITY;
  const second = b.due_at ? Date.parse(b.due_at) : Number.POSITIVE_INFINITY;
  const due = (Number.isFinite(first) ? first : Number.POSITIVE_INFINITY)
    - (Number.isFinite(second) ? second : Number.POSITIVE_INFINITY);
  return Number.isNaN(due) ? 0 : due;
})[0] || null;

const validCount = (value) => Number.isSafeInteger(value) && value >= 0;
const sameAttentionCriteria = (left, right) => Boolean(left && right
  && left.filter === right.filter
  && left.source === right.source
  && left.query === right.query);

const dueToday = (dateValue) => {
  if (!dateValue) return false;
  const due = new Date(dateValue);
  return !Number.isNaN(due.getTime()) && due.toDateString() === new Date().toDateString();
};

const dueLabel = (value) => {
  if (!value) return 'No due date';
  const due = new Date(value);
  return Number.isNaN(due.getTime())
    ? 'Due date unavailable'
    : due.toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' });
};

/**
 * Preserve the established component export while delegating validation to the
 * shared read-only projection contract.
 *
 * @description Validates one EOS work snapshot and exact requested tenant.
 * @collaboration Headquarters Daily Brief and Daily Attention contract tests.
 * @institutional Compatibility export only; it grants no permission.
 * @param {Object} payload EOS unified My Work response body.
 * @param {string} tenantId Exact authenticated tenant.
 * @returns {Object} The same validated projection.
 * @throws {Error} Stable contract code when the projection is invalid.
 */
export function assertAttentionProjection(payload, tenantId) {
  return assertUnifiedMyWorkProjection(payload, { tenantId });
}

/**
 * @description Render authenticated EOS work and hand commands to source owners.
 * @collaboration App.jsx supplies exact tenant and source navigation callbacks.
 * @institutional The panel is a read-only projection; source metadata is
 * presentation scope, and source services retain all command authority.
 * @param {Object} props Authenticated chrome-only projection and callbacks.
 * @param {string|undefined} props.tenantId Exact current tenant from auth.
 * @param {boolean} props.systemServicesWorkspace System workspace exclusion.
 * @param {number|null} props.activeCount EOS-derived active work, NOT unread.
 * @param {boolean} props.open Whether the panel is expanded.
 * @param {Function} props.onToggle Toggles the panel.
 * @param {Function} props.onClose Dismisses the panel.
 * @param {Function} props.onOpenWork Navigates to canonical My Work commands.
 * @param {Function} props.onOpenWorkforce Navigates into governed HR workspace.
 * @param {Function} props.onOpenOperations Navigates to source-owned Operations work management.
 * @returns {JSX.Element} Accessible daily attention projection.
 */
export default function WilsyDailyAttentionCentre({
  tenantId,
  systemServicesWorkspace = false,
  activeCount = null,
  open,
  onToggle,
  onClose,
  onOpenWork,
  onOpenWorkforce,
  onOpenOperations,
}) {
  const auth = useContext(AuthContext);
  const workScope = currentUnifiedMyWorkScope(auth, tenantId);
  const rootRef = useRef(null);
  const panelRef = useRef(null);
  const dragRef = useRef(null);
  const resizeRef = useRef(null);
  const [panelSize, setPanelSize] = useState(null);
  const [attentionSurface, setAttentionSurface] = useState('WORK');
  const [projection, setProjection] = useState(null);
  const [status, setStatus] = useState('IDLE');
  const [workError, setWorkError] = useState('');
  const [recoveryAttempts, setRecoveryAttempts] = useState(0);
  const [attentionFeed, setAttentionFeed] = useState(null);
  const [verifiedAttentionCriteria, setVerifiedAttentionCriteria] = useState(null);
  const [attentionFailureCriteria, setAttentionFailureCriteria] = useState(null);
  const [attentionStatus, setAttentionStatus] = useState('IDLE');
  const [attentionError, setAttentionError] = useState('');
  const [sourceActions, setSourceActions] = useState({});
  const [sourceActionsScope, setSourceActionsScope] = useState(null);
  const [sourceActionsStatus, setSourceActionsStatus] = useState('IDLE');
  const [unavailableActionSources, setUnavailableActionSources] = useState([]);
  const [completionId, setCompletionId] = useState(null);
  const [completionError, setCompletionError] = useState('');
  const [completionReceipts, setCompletionReceipts] = useState(() => new Map());
  const [bulkCompleting, setBulkCompleting] = useState(false);
  const [bulkResult, setBulkResult] = useState('');
  const [creatingWork, setCreatingWork] = useState(false);
  const [creationError, setCreationError] = useState('');
  const [creationNotice, setCreationNotice] = useState('');
  const [loadingMore, setLoadingMore] = useState(false);
  const [debouncedQuery, setDebouncedQuery] = useState('');
  const feedGenerationRef = useRef(0);
  const initialFeedPrefetchRef = useRef(null);
  const verifiedProjectionScopeRef = useRef(null);
  const verifiedAttentionScopeRef = useRef(null);
  const skipSelfInvalidationRefreshRef = useRef(false);
  const forceNextProjectionReadRef = useRef(false);
  const liveScopeKey = workScope && tenantId && auth?.user?.id
    ? [workScope, tenantId, auth.user.id].join('::') : null;
  const [refreshId, setRefreshId] = useState(0);
  const [filter, setFilter] = useState('ALL');
  const [source, setSource] = useState('ALL');
  const [query, setQuery] = useState('');
  const [expanded, setExpanded] = useState(null);
  const [view, setView] = useState('WORK');
  const [floating, setFloating] = useState(null);
  const [docked, setDocked] = useState({ right: 16, top: 72 });

  useLayoutEffect(() => {
    setProjection(null);
    verifiedProjectionScopeRef.current = null;
    verifiedAttentionScopeRef.current = null;
    initialFeedPrefetchRef.current = null;
    setStatus('IDLE');
    setWorkError('');
    setRecoveryAttempts(0);
    setAttentionFeed(null);
    setVerifiedAttentionCriteria(null);
    setAttentionFailureCriteria(null);
    setAttentionStatus('IDLE');
    setAttentionError('');
    setSourceActions({});
    setSourceActionsScope(null);
    setSourceActionsStatus('IDLE');
    setUnavailableActionSources([]);
    setCompletionId(null);
    setCompletionError('');
    setBulkCompleting(false);
    setBulkResult('');
    setCreatingWork(false);
    setCreationError('');
    setCreationNotice('');
    setLoadingMore(false);
    setFilter('ALL');
    setSource('ALL');
    setQuery('');
    setExpanded(null);
    setView('WORK');
    setFloating(null);
    setPanelSize(null);
    setAttentionSurface('WORK');
  }, [liveScopeKey, systemServicesWorkspace]);

  useEffect(() => {
    if (!open) {
      setProjection(null);
      verifiedProjectionScopeRef.current = null;
      setAttentionFeed(null);
      verifiedAttentionScopeRef.current = null;
      initialFeedPrefetchRef.current = null;
      setVerifiedAttentionCriteria(null);
      setAttentionFailureCriteria(null);
      setAttentionStatus('IDLE');
      setStatus('IDLE');
      return undefined;
    }
    if (!tenantId || systemServicesWorkspace || (auth && !workScope)) {
      setProjection(null);
      verifiedProjectionScopeRef.current = null;
      setAttentionFeed(null);
      verifiedAttentionScopeRef.current = null;
      setVerifiedAttentionCriteria(null);
      setAttentionFailureCriteria(null);
      setAttentionStatus('IDLE');
      setStatus('UNAVAILABLE');
      return undefined;
    }
    let active = true;
    const controller = new AbortController();
    const hasVerifiedProjectionInScope = Boolean(projection && liveScopeKey
      && verifiedProjectionScopeRef.current === liveScopeKey);
    if (!hasVerifiedProjectionInScope) {
      setProjection(null);
      setAttentionFeed(null);
      verifiedAttentionScopeRef.current = null;
      setVerifiedAttentionCriteria(null);
      setStatus('LOADING');
    } else {
      // The exact session has not changed. Keep its last verified workspace
      // mounted while this independent read revalidates in the background.
      setStatus('LOADING');
    }
    setWorkError('');

    // Authenticated production reads share the exact current session and
    // source validator with global chrome. Isolated presentational fixtures
    // without an AuthProvider retain their existing mocked read seam.
    const forceProjectionRead = forceNextProjectionReadRef.current;
    forceNextProjectionReadRef.current = false;
    const request = workScope
      ? readUnifiedMyWork(
          workScope,
          { tenantId, principalId: auth.user.id },
          { signal: controller.signal, force: forceProjectionRead },
        )
      : api.get('/my-work', { forceNetworkRetry: true })
          .then((response) => assertAttentionProjection(response?.data, tenantId));
    // Run the two independent authenticated read sources concurrently.
    // The feed is held privately until the separately verified projection
    // confirms identical admission/coverage; no provisional rows are shown.
    if (workScope && liveScopeKey) {
      const criteria = { filter, source, query: debouncedQuery.trim() };
      const selectedView = {
        ALL: 'active', OVERDUE: 'overdue', TODAY: 'due_today', HIGH: 'high_priority',
      }[criteria.filter];
      initialFeedPrefetchRef.current = {
        scope: liveScopeKey, criteria,
        promise: readAttentionFeed(
          { tenantId, principalId: auth.user.id },
          { view: selectedView,
            sources: criteria.source !== 'ALL' ? criteria.source : undefined,
            q: criteria.query, limit: 50, signal: controller.signal },
        ).then((data) => ({ data }), (error) => ({ error })),
      };
    }
    request
      .then((verified) => {
        if (active) {
          setProjection(verified);
          verifiedProjectionScopeRef.current = liveScopeKey;
          setWorkError('');
          if (!workScope) setRecoveryAttempts(0);
          setStatus('READY');
        }
      })
      .catch((error) => {
        if (active) {
          const http = error?.response?.status;
          const authorizationInvalidated = http === 401 || http === 403;
          const canRetainVerifiedScope = Boolean(projection && liveScopeKey
            && verifiedProjectionScopeRef.current === liveScopeKey);
          if (authorizationInvalidated || !canRetainVerifiedScope) {
            setProjection(null);
            setAttentionFeed(null);
            verifiedProjectionScopeRef.current = null;
            verifiedAttentionScopeRef.current = null;
            setVerifiedAttentionCriteria(null);
            setAttentionFailureCriteria(null);
          }
          setWorkError(http === 401 || http === 403
            ? 'ATTENTION_ACCESS_DENIED'
            : [502, 503, 504].includes(http)
              || ['ERR_NETWORK', 'ECONNABORTED', 'ETIMEDOUT'].includes(error?.code)
              ? 'ATTENTION_CONNECTION_UNAVAILABLE'
              : 'ATTENTION_PROJECTION_UNVERIFIED');
          if (authorizationInvalidated) {
            setAttentionError('ATTENTION_ACCESS_DENIED');
            setAttentionStatus('UNAVAILABLE');
          }
          setStatus('UNAVAILABLE');
        }
      });
    return () => {
      active = false;
      controller.abort();
    };
  }, [open, tenantId, systemServicesWorkspace, refreshId, workScope, liveScopeKey]);

  useEffect(() => {
    if (!open || !workScope) return undefined;
    return subscribeUnifiedMyWork(workScope, () => {
      if (skipSelfInvalidationRefreshRef.current) {
        skipSelfInvalidationRefreshRef.current = false;
        return;
      }
      // Invalidation already clears the exact-scope snapshot and supersedes
      // its stale request. Join the shared replacement read; do not force-abort
      // the global chrome subscriber refreshing from the same event.
      forceNextProjectionReadRef.current = false;
      setRefreshId((id) => id + 1);
    });
  }, [open, workScope]);

  // Source overdue state is evaluated against EOS's aware UTC `as_of` instant.
  // Re-read at the next source deadline so the row, aggregate pills and filter
  // advance together without a manual refresh. This timer grants no authority;
  // the refreshed EOS projection remains the only source of deadline state.
  useEffect(() => {
    if (!open || !workScope || status !== 'READY' || !projection
      || !liveScopeKey || verifiedProjectionScopeRef.current !== liveScopeKey) {
      return undefined;
    }
    const serverAsOf = Date.parse(projection.as_of);
    if (!Number.isFinite(serverAsOf)) return undefined;
    const now = Date.now();
    const futureDeadlines = projection.items
      .map((item) => Date.parse(item.due_at))
      .filter((deadline) => Number.isFinite(deadline) && deadline > serverAsOf)
      .sort((left, right) => left - right);
    const nextDeadline = futureDeadlines[0];
    if (nextDeadline === undefined) return undefined;

    let refreshed = false;
    const revalidateAfterDeadline = () => {
      if (refreshed || Date.now() <= nextDeadline) return;
      refreshed = true;
      forceNextProjectionReadRef.current = true;
      setRefreshId((id) => id + 1);
    };
    const delay = Math.max(1, nextDeadline - Date.now() + 1);
    const timer = window.setTimeout(revalidateAfterDeadline, delay);
    const onVisibility = () => {
      if (document.visibilityState === 'visible') revalidateAfterDeadline();
    };
    document.addEventListener('visibilitychange', onVisibility);
    return () => {
      window.clearTimeout(timer);
      document.removeEventListener('visibilitychange', onVisibility);
    };
  }, [open, workScope, status, projection, liveScopeKey]);

  useEffect(() => {
    const timer = window.setTimeout(() => setDebouncedQuery(query.trim()), 200);
    return () => window.clearTimeout(timer);
  }, [query]);

  // Authenticated sessions use the EOS AttentionItem feed as the triage list.
  // A filter refresh is delayed until the exact-scope projection read settles;
  // the projection's identity change then causes one feed read with the latest
  // controls. refreshId never directly fans out a second feed request.
  useEffect(() => {
    if (!open || !workScope || status !== 'READY' || !projection
      || !liveScopeKey || verifiedProjectionScopeRef.current !== liveScopeKey) return undefined;
    const controller = new AbortController();
    const generation = ++feedGenerationRef.current;
    const requestCriteria = {
      filter, source, query: debouncedQuery.trim(),
    };
    if (verifiedAttentionScopeRef.current !== liveScopeKey) {
      setAttentionFeed(null);
      setVerifiedAttentionCriteria(null);
    }
    setLoadingMore(false);
    setAttentionStatus('LOADING');
    setAttentionError('');
    setAttentionFailureCriteria(null);
    const selectedView = {
      ALL: 'active', OVERDUE: 'overdue', TODAY: 'due_today', HIGH: 'high_priority',
    }[filter];
    const prefetch = initialFeedPrefetchRef.current;
    const prefetchMatches = prefetch?.scope === liveScopeKey
      && sameAttentionCriteria(prefetch.criteria, requestCriteria);
    // A prefetched feed has no display authority on its own.
    const request = prefetchMatches
      ? prefetch.promise.then(({ data, error }) => {
          if (error) throw error;
          return data;
        })
      : readAttentionFeed(
          { tenantId, principalId: auth.user.id },
          {
            view: selectedView,
            sources: source !== 'ALL' ? source : undefined,
            q: requestCriteria.query,
            limit: 50,
            signal: controller.signal,
          },
        );
    initialFeedPrefetchRef.current = null;
    request.then((verified) => {
      if (controller.signal.aborted || generation !== feedGenerationRef.current) return;
      const included = projection.sources_included || [];
      if (
        verified.coverage.admittedSources.length !== included.length
        || included.some((item) => !verified.coverage.admittedSources.includes(item))
      ) throw new Error('ATTENTION_SOURCE_COVERAGE_MISMATCH');
      setAttentionFeed(verified);
      setVerifiedAttentionCriteria(requestCriteria);
      verifiedAttentionScopeRef.current = liveScopeKey;
      setRecoveryAttempts(0);
      setAttentionStatus('READY');
    }).catch((error) => {
      if (controller.signal.aborted || generation !== feedGenerationRef.current) return;
      const http = error?.response?.status;
      const authorizationInvalidated = http === 401 || http === 403;
      if (authorizationInvalidated) {
        setAttentionFeed(null);
        setProjection(null);
        setVerifiedAttentionCriteria(null);
        setAttentionFailureCriteria(null);
        verifiedAttentionScopeRef.current = null;
        verifiedProjectionScopeRef.current = null;
        setWorkError('ATTENTION_ACCESS_DENIED');
        setStatus('UNAVAILABLE');
      } else {
        // Same-scope transient or malformed revalidation does not erase the
        // last verified response; the view is explicitly marked unavailable.
        setAttentionFailureCriteria(requestCriteria);
      }
      setAttentionError(http === 401 || http === 403
        ? 'ATTENTION_ACCESS_DENIED'
        : [502, 503, 504].includes(http)
          || ['ERR_NETWORK', 'ECONNABORTED', 'ETIMEDOUT'].includes(error?.code)
            ? 'ATTENTION_CONNECTION_UNAVAILABLE'
            : error?.message?.startsWith('ATTENTION_')
              ? error.message : 'ATTENTION_SOURCE_READ_UNVERIFIED');
      setAttentionStatus('UNAVAILABLE');
    });
    return () => {
      controller.abort();
      feedGenerationRef.current += 1;
    };
  }, [
    open, workScope, status, projection, tenantId, auth?.user?.id,
    filter, source, debouncedQuery, liveScopeKey,
  ]);

  // A failed source is never promoted to empty; revalidate transient outages
  // only in the same current AuthProvider session. No auth denial is retried.
  useEffect(() => {
    if (!open || !workScope) return undefined;
    const transientFailure = (status === 'UNAVAILABLE'
      && workError === 'ATTENTION_CONNECTION_UNAVAILABLE')
      || (attentionStatus === 'UNAVAILABLE'
        && attentionError === 'ATTENTION_CONNECTION_UNAVAILABLE');
    if (!transientFailure) return undefined;
    const refresh = () => {
      setRecoveryAttempts((previous) => previous + 1);
      forceNextProjectionReadRef.current = true;
      setRefreshId((previous) => previous + 1);
    };
    const visible = () => {
      if (document.visibilityState === 'visible') refresh();
    };
    const delay = recoveryAttempts === 0 ? 1500
      : recoveryAttempts === 1 ? 5000 : 20000;
    const timer = window.setTimeout(refresh, delay);
    window.addEventListener('online', refresh);
    document.addEventListener('visibilitychange', visible);
    return () => {
      window.clearTimeout(timer);
      window.removeEventListener('online', refresh);
      document.removeEventListener('visibilitychange', visible);
    };
  }, [open, workScope, status, workError, attentionStatus, attentionError, recoveryAttempts]);

  // Optional command-availability read is separate from source visibility.
  // Its failure cannot confer an action or turn a verified work queue empty.
  useEffect(() => {
    if (!open || !workScope || status !== 'READY' || !projection) {
      setSourceActions({});
      setSourceActionsScope(null);
      setSourceActionsStatus('IDLE');
      setUnavailableActionSources([]);
      return undefined;
    }
    let active = true;
    if (sourceActionsScope !== liveScopeKey) {
      setSourceActions({});
      setSourceActionsScope(null);
    }
    setSourceActionsStatus('CHECKING');
    readAttentionSourceActions(
      { tenantId, principalId: auth.user.id }, projection.sources_included,
    )
      .then((result) => {
        if (!active) return;
        const actions = result.sourceActions || result;
        const unavailable = result.unavailableSources || [];
        setSourceActions(actions);
        setUnavailableActionSources(unavailable);
        setSourceActionsScope(liveScopeKey);
        setSourceActionsStatus(unavailable.length ? 'PARTIAL' : 'READY');
      })
      .catch(() => {
        if (!active) return;
        setSourceActions({});
        setSourceActionsScope(null);
        setUnavailableActionSources(projection.sources_included || []);
        setSourceActionsStatus('UNAVAILABLE');
      });
    return () => { active = false; };
  }, [open, workScope, status, projection, tenantId, auth?.user?.id, liveScopeKey]);

  const requestedAttentionCriteria = {
    filter,
    source,
    query: query.trim(),
  };
  const criteriaNeedRevalidation = !sameAttentionCriteria(
    verifiedAttentionCriteria,
    requestedAttentionCriteria,
  ) || query.trim() !== debouncedQuery.trim();
  const failedCriteriaMatch = sameAttentionCriteria(
    attentionFailureCriteria,
    requestedAttentionCriteria,
  );
  const attentionCriteriaIsCurrent = Boolean(
    !criteriaNeedRevalidation
    && status === 'READY'
    && attentionStatus === 'READY'
    && verifiedAttentionScopeRef.current === liveScopeKey,
  );
  const hasCurrentVerifiedWorkspace = Boolean(
    workScope
    && projection
    && attentionFeed
    && verifiedProjectionScopeRef.current === liveScopeKey
    && verifiedAttentionScopeRef.current === liveScopeKey,
  );
  const resultsUnavailable = Boolean(
    hasCurrentVerifiedWorkspace
    && (status === 'UNAVAILABLE'
      || (attentionStatus === 'UNAVAILABLE' && failedCriteriaMatch)),
  );
  const resultsUpdating = Boolean(
    hasCurrentVerifiedWorkspace
    && (status === 'LOADING'
      || attentionStatus === 'LOADING'
      || (criteriaNeedRevalidation && !resultsUnavailable)),
  );
  const resultFailureCode = status === 'UNAVAILABLE'
    ? workError
    : attentionStatus === 'UNAVAILABLE' && failedCriteriaMatch ? attentionError : '';

  const completionReceiptKey = (item) => JSON.stringify([
    tenantId, item?.sourceModule, item?.sourceRecordId,
  ]);

  const handleSourceCompletion = async (item, note) => {
    const receiptKey = completionReceiptKey(item);
    const priorReceipt = completionReceipts.get(receiptKey) || null;
    if (priorReceipt && priorReceipt.scopeKey !== liveScopeKey) {
      setCompletionError(
        'An accepted completion from another authenticated session scope is awaiting reconciliation. Return to that exact session; no new command was sent.',
      );
      return false;
    }
    if (!workScope || !attentionCriteriaIsCurrent || attentionStatus !== 'READY' || status !== 'READY'
      || verifiedAttentionScopeRef.current !== liveScopeKey
      || !projection?.sources_included?.includes(item?.sourceModule)
      || !['CRM', 'OPERATIONS', 'INTELLIGENCE'].includes(item?.sourceModule)
      || bulkCompleting || creatingWork
      || item?.status !== 'OPEN'
      || !attentionFeed?.items.some((row) => row.id === item.id
        && row.sourceRecordId === item.sourceRecordId)
      || completionId
      || (!priorReceipt && !note.trim())) return false;
    const requestCriteria = { filter, source, query: debouncedQuery.trim() };
    const selectedView = {
      ALL: 'active', OVERDUE: 'overdue', TODAY: 'due_today', HIGH: 'high_priority',
    }[filter];
    let acceptedReceipt = priorReceipt;
    let readbackLoaded = false;
    setCompletionError('');
    setCompletionId(item.id);
    try {
      if (!acceptedReceipt) {
        const receipt = await completeAttentionSourceWork(item, note);
        acceptedReceipt = {
          scopeKey: liveScopeKey,
          tenantId,
          principalId: auth.user.id,
          sourceModule: item.sourceModule,
          sourceRecordId: item.sourceRecordId,
          completionNote: note.trim(),
          receipt,
        };
        setCompletionReceipts((current) => new Map(current).set(receiptKey, acceptedReceipt));
      }

      // An accepted receipt is retained until both fresh EOS projections prove
      // the active work is absent. Re-entering this handler with that receipt
      // performs reads only; it never sends another source command.
      skipSelfInvalidationRefreshRef.current = true;
      if (!invalidateUnifiedMyWork(workScope)) {
        skipSelfInvalidationRefreshRef.current = false;
      }
      const expectedScope = { tenantId, principalId: auth.user.id };
      const [freshProjection, freshFeed] = await Promise.all([
        readUnifiedMyWork(workScope, expectedScope),
        readAttentionFeed(expectedScope, {
          view: selectedView,
          sources: source === 'ALL' ? undefined : source,
          q: requestCriteria.query,
          limit: 50,
        }),
      ]);
      const includedSources = freshProjection.sources_included || [];
      const admittedSources = freshFeed.coverage.admittedSources;
      if (admittedSources.length !== includedSources.length
        || includedSources.some((entry) => !admittedSources.includes(entry))) {
        throw new Error('ATTENTION_SOURCE_COVERAGE_MISMATCH');
      }
      setProjection(freshProjection);
      verifiedProjectionScopeRef.current = liveScopeKey;
      setAttentionFeed(freshFeed);
      setVerifiedAttentionCriteria(requestCriteria);
      setAttentionFailureCriteria(null);
      verifiedAttentionScopeRef.current = liveScopeKey;
      setWorkError('');
      setAttentionError('');
      setStatus('READY');
      setAttentionStatus('READY');
      setRecoveryAttempts(0);
      readbackLoaded = true;
      const sourceKey = item.sourceModule + ':' + item.sourceRecordId;
      if (freshProjection.items.some((row) => row.source_key === sourceKey)
        || freshFeed.items.some((row) => row.id === item.id)) {
        throw new Error('ATTENTION_COMPLETION_READBACK_PENDING');
      }
      setCompletionReceipts((current) => {
        const next = new Map(current);
        next.delete(receiptKey);
        return next;
      });
      return true;
    } catch (error) {
      const http = error?.response?.status;
      if (http === 409) {
        invalidateUnifiedMyWork(workScope);
        setRefreshId((id) => id + 1);
      }
      if (acceptedReceipt && !readbackLoaded) {
        if (http === 401 || http === 403) {
          setProjection(null);
          setAttentionFeed(null);
          verifiedProjectionScopeRef.current = null;
          verifiedAttentionScopeRef.current = null;
          setStatus('UNAVAILABLE');
          setAttentionStatus('UNAVAILABLE');
          setWorkError('ATTENTION_ACCESS_DENIED');
          setAttentionError('ATTENTION_ACCESS_DENIED');
        } else {
          setAttentionFailureCriteria(requestCriteria);
          setAttentionStatus('UNAVAILABLE');
          setAttentionError('ATTENTION_COMPLETION_READBACK_UNAVAILABLE');
        }
      }
      const responseDetail = error?.response?.data?.detail;
      const responseCode = typeof responseDetail === 'string'
        ? responseDetail
        : responseDetail?.error || responseDetail?.code;
      const safeResponseCode = typeof responseCode === 'string'
        && /^[A-Z0-9][A-Z0-9_.:-]{0,119}$/.test(responseCode)
        ? ' (' + responseCode + ')' : '';
      setCompletionError(acceptedReceipt
        ? error?.message === 'ATTENTION_COMPLETION_READBACK_PENDING'
          ? 'EOS accepted completion' + safeResponseCode + ', but a fresh source read still shows this item active. The receipt and note are retained. Reconcile completion to read again; no command will be resent.'
          : 'EOS accepted completion' + safeResponseCode + ', but fresh authorized readback could not be verified. The receipt and note are retained; reconcile with source reads only.'
        : http === 403 ? 'EOS rejected completion' + safeResponseCode + ' for your current business capacity.'
          : http === 401 ? 'EOS rejected completion' + safeResponseCode + '; sign in again before submitting work.'
            : http === 409 ? 'EOS rejected completion' + safeResponseCode + '; the source reports a conflict. Refresh the record before retrying.'
              : http === 422 ? 'EOS rejected completion evidence' + safeResponseCode + '.'
                : Number.isInteger(http)
                  ? 'EOS rejected completion' + safeResponseCode + ' with HTTP ' + http + '.'
                  : 'No valid EOS completion receipt was received. The command outcome is unverified; refresh and reconcile the source before deciding on another attempt.');
      return false;
    } finally {
      skipSelfInvalidationRefreshRef.current = false;
      setCompletionId(null);
    }
  };

  const handleBulkCompletion = async (items, note) => {
    if (!workScope || !attentionCriteriaIsCurrent || status !== 'READY' || attentionStatus !== 'READY'
      || verifiedAttentionScopeRef.current !== liveScopeKey
      || sourceActionsScope !== liveScopeKey || sourceActionsStatus !== 'READY'
      || bulkCompleting || completionId || creatingWork
      || !Array.isArray(items) || items.length < 1 || items.length > 25
      || typeof note !== 'string' || !note.trim() || note.length > 1000) return null;
    const visible = new Map(attentionFeed?.items.map((item) => [item.id, item]) || []);
    if (new Set(items.map((item) => item.id)).size !== items.length
      || items.some((item) => !visible.has(item.id)
        || !sourceActions[item.sourceModule]?.includes('COMPLETE')
        || item.status !== 'OPEN')) return null;
    setBulkCompleting(true);
    setBulkResult('');
    const completedIds = [];
    const failedIds = [];
    // Source transactions are intentionally separate: a partially completed
    // batch must never claim all-or-nothing cross-module authority.
    try {
      for (const item of items) {
        try {
          await completeAttentionSourceWork(item, note);
          completedIds.push(item.id);
        } catch {
          failedIds.push(item.id);
        }
      }
      setBulkResult(completedIds.length + ' source completions confirmed; '
        + failedIds.length + ' require review. No cross-source atomicity is claimed.');
      if (completedIds.length) {
        invalidateUnifiedMyWork(workScope);
        setRefreshId((id) => id + 1);
      }
      return { completedIds, failedIds };
    } finally {
      setBulkCompleting(false);
    }
  };

  const explainSourceValidation = (data) => {
    const detail = data?.detail;
    const safeFields = new Set([
      'title', 'description', 'kind', 'priority', 'due_at',
      'Idempotency-Key', 'idempotency-key', 'source_type', 'source_id',
    ]);
    if (Array.isArray(detail)) {
      const parts = detail.slice(0, 3).map((error) => {
        const loc = Array.isArray(error?.loc) ? error.loc : [];
        const field = loc.find((part) => safeFields.has(part));
        const reason = typeof error?.type === 'string'
          && /^[a-z0-9_]{1,80}$/.test(error.type) ? error.type : 'invalid_value';
        return field ? field + ' (' + reason + ')' : null;
      }).filter(Boolean);
      return parts.length ? 'EOS rejected: ' + parts.join(', ') + '.' : null;
    }
    if (typeof detail === 'string' && /^[A-Z][A-Z0-9_]{2,90}$/.test(detail)) {
      return 'EOS rejected the task: ' + detail + '.';
    }
    return null;
  };

  const handleSourceCreate = async (moduleId, form, idempotencyKey) => {
    if (!workScope || !attentionCriteriaIsCurrent || status !== 'READY' || attentionStatus !== 'READY'
      || verifiedAttentionScopeRef.current !== liveScopeKey
      || !projection?.sources_included?.includes(moduleId)
      || !['CRM', 'OPERATIONS', 'INTELLIGENCE'].includes(moduleId)
      || creatingWork || bulkCompleting || completionId) return false;
    setCreationError('');
    setCreationNotice('');
    setCreatingWork(true);
    try {
      const saved = await createAttentionSourceWork(
        moduleId, { tenantId, principalId: auth.user.id }, form, idempotencyKey,
      );
      setCreationNotice(form.initial_status === 'DRAFT'
        ? 'CRM draft saved in EOS. Open My Work → Saved CRM drafts to resume.'
        : 'Source work created: ' + saved.work_item_id);
      setFilter('ALL');
      setSource('ALL');
      setQuery('');
      setDebouncedQuery('');
      setView('WORK');
      invalidateUnifiedMyWork(workScope);
      setRefreshId((id) => id + 1);
      return true;
    } catch (error) {
      const http = error?.response?.status;
      if (http === 409) {
        invalidateUnifiedMyWork(workScope);
        setRefreshId((id) => id + 1);
      }
      setCreationError(http === 403 ? 'EOS denied this task creation. Verify subscription, membership and create permission.'
        : http === 401 ? 'Your session expired. Sign in again before creating work.'
          : http === 503 ? 'EOS command service unavailable; the task was not confirmed as created.'
        : http === 409 ? 'This work intent conflicts with existing source evidence.'
          : http === 422 ? (explainSourceValidation(error?.response?.data)
            || 'EOS returned 422. Open Network → work-items → Response to inspect the rejected field.')
            : 'Creation could not be confirmed. Retry using the same intent key.');
      return false;
    } finally {
      setCreatingWork(false);
    }
  };

  const loadMoreAttention = () => {
    if (!workScope || !attentionCriteriaIsCurrent || !attentionFeed?.nextCursor || loadingMore) return;
    const generation = feedGenerationRef.current;
    const prior = attentionFeed;
    setLoadingMore(true);
    const selectedView = {
      ALL: 'active', OVERDUE: 'overdue', TODAY: 'due_today', HIGH: 'high_priority',
    }[filter];
    readAttentionFeed(
      { tenantId, principalId: auth.user.id },
      {
        view: selectedView,
        sources: source !== 'ALL' ? source : undefined,
        q: debouncedQuery,
        cursor: prior.nextCursor,
        limit: 50,
      },
    ).then((page) => {
      if (generation !== feedGenerationRef.current) return;
      if (
        page.filteredTotal !== prior.filteredTotal
        || page.counts.active !== prior.counts.active
        || page.coverage.admittedSources.join() !== prior.coverage.admittedSources.join()
      ) throw new Error('ATTENTION_PAGE_SOURCE_CHANGED');
      const already = new Set(prior.items.map((item) => item.id));
      if (page.items.some((item) => already.has(item.id))) {
        throw new Error('ATTENTION_PAGE_DUPLICATE');
      }
      setAttentionFeed({ ...page, items: [...prior.items, ...page.items] });
    }).catch(() => {
      if (generation !== feedGenerationRef.current) return;
      setAttentionError('ATTENTION_PAGE_REVALIDATION_FAILED');
    }).finally(() => {
      if (generation === feedGenerationRef.current) setLoadingMore(false);
    });
  };

  useEffect(() => {
    if (!open) return undefined;
    const handleKey = (event) => {
      if (event.key !== 'Escape') return;
      if (view === 'CALENDAR') {
        event.preventDefault();
        event.stopPropagation();
        setView('WORK');
        return;
      }
      onClose();
    };
    const handlePointer = (event) => {
      if (!rootRef.current?.contains(event.target) && !panelRef.current?.contains(event.target)) onClose();
    };
    document.addEventListener('keydown', handleKey);
    document.addEventListener('pointerdown', handlePointer);
    return () => {
      document.removeEventListener('keydown', handleKey);
      document.removeEventListener('pointerdown', handlePointer);
    };
  }, [open, onClose, view]);

  const items = workScope
    ? attentionFeed && verifiedAttentionScopeRef.current === liveScopeKey
      ? attentionFeed.items.map((item) => ({
          source_key: item.id,
          source: item.sourceModule,
          work_item_id: item.sourceRecordId,
          title: item.title,
          description: item.summary,
          priority: item.priority,
          status: item.status,
          due_at: item.dueAt,
          is_overdue: item.isOverdue,
          urgencyScore: item.urgencyScore,
          whyRanked: item.whyRanked,
        }))
      : []
    : projection?.items || [];
  const sourceIds = projection?.sources_included || [];
  const sourceOptions = sourceIds.map((id) => [id, unifiedMyWorkSourceLabel(id)]);
  const sourceLabels = sourceOptions.map(([, label]) => label);
  const operationsAdmitted = sourceIds.includes('OPERATIONS');
  const chosenSourceLabel = source === 'ALL' ? 'all admitted sources' : unifiedMyWorkSourceLabel(source);
  // A previously opened panel's read cannot outrank current EOS source
  // evidence received by the persistent global chrome.
  const verifiedCount = validCount(activeCount)
    ? activeCount
    : status === 'READY' && validCount(projection?.summary?.active_count)
      ? projection.summary.active_count : null;
  const badgeCount = validCount(verifiedCount) && verifiedCount > 0 ? verifiedCount : null;
  const dueTodayCount = workScope && attentionFeed
    ? attentionFeed.counts.dueToday
    : items.filter((item) => dueToday(item.due_at)).length;
  const highCount = workScope && attentionFeed
    ? attentionFeed.counts.highPriority
    : items.filter((item) => ['CRITICAL', 'HIGH'].includes(item.priority)).length;
  const overdueCount = workScope && attentionFeed
    ? attentionFeed.counts.overdue
    : items.filter((item) => item.is_overdue).length;
  const activeTotal = workScope && attentionFeed
    ? attentionFeed.counts.active : items.length;
  const filterCounts = {
    ALL: activeTotal, OVERDUE: overdueCount, TODAY: dueTodayCount, HIGH: highCount,
  };

  useEffect(() => {
    if (projection && source !== 'ALL' && !projection.sources_included.includes(source)) {
      setSource('ALL');
    }
  }, [projection, source]);

  const filteredItems = useMemo(() => {
    if (workScope) return items;
    const phrase = query.trim().toLocaleLowerCase();
    return items.filter((item) => {
      if (filter === 'OVERDUE' && !item.is_overdue) return false;
      if (filter === 'TODAY' && !dueToday(item.due_at)) return false;
      if (filter === 'HIGH' && !['CRITICAL', 'HIGH'].includes(item.priority)) return false;
      if (source !== 'ALL' && item.source !== source) return false;
      if (!phrase) return true;
      return [
        item.title, item.description, item.status, item.priority,
        unifiedMyWorkSourceLabel(item.source), item.work_item_id,
      ].some((value) => typeof value === 'string'
        && value.toLocaleLowerCase().includes(phrase));
    });
  }, [items, filter, source, query, workScope]);
  const selectedFilter = FILTERS.find(({ id }) => id === filter) || FILTERS[0];
  const nextItem = nextWorkItem(filteredItems);
  const triageResult = nextItem
    ? 'Next: ' + nextItem.title + '. Source: ' + unifiedMyWorkSourceLabel(nextItem.source)
      + '. Due: ' + dueLabel(nextItem.due_at) + '.'
    : items.length === 0
      ? 'EOS has no active work in the admitted sources. This does not certify every business function is clear.'
      : 'No matching work in the current selection. Clear filters to review other authorised items.';

  // Render the movable surface outside header backdrop-filter/stacking contexts.
  useEffect(() => {
    if (!open) return undefined;
    const updateAnchor = () => {
      const anchor = rootRef.current?.getBoundingClientRect();
      if (!anchor) return;
      const width = Math.min(workScope ? 920 : 460, window.innerWidth - 32);
      setDocked({
        right: Math.max(8, Math.min(window.innerWidth - anchor.right,
          Math.max(8, window.innerWidth - width - 8))),
        top: Math.max(8, Math.min(anchor.bottom + 8, window.innerHeight - 88)),
      });
    };
    updateAnchor();
    window.addEventListener('resize', updateAnchor);
    return () => window.removeEventListener('resize', updateAnchor);
  }, [open, workScope]);

  // Floating position is a transient layout preference, not business state.
  const panelBounds = () => {
    const rect = panelRef.current?.getBoundingClientRect();
    return {
      x: rect?.left || 16, y: rect?.top || 72,
      width: rect?.width || Math.min(workScope ? 920 : 460, window.innerWidth - 32),
      height: rect?.height || Math.min(780, window.innerHeight - 80),
    };
  };
  const clamp = (x, y, w, h) => ({
    x: Math.max(8, Math.min(x, Math.max(8, window.innerWidth - w - 8))),
    y: Math.max(8, Math.min(y, Math.max(8, window.innerHeight - h - 8))),
  });
  const floatAtPanel = () => {
    const box = panelBounds();
    const pos = clamp(box.x, box.y, box.width, box.height);
    setFloating(pos);
    return pos;
  };
  // Layout is transient only; resizing must never alter authorized work.
  const resizeEdge = (edge, event, phase) => {
    if (phase === 'down') {
      if (event.pointerType === 'mouse' && event.button !== 0) return;
      event.stopPropagation();
      const box = panelBounds();
      const position = floating || floatAtPanel();
      resizeRef.current = { id: event.pointerId, edge,
        x: event.clientX, y: event.clientY,
        left: position.x, top: position.y, width: box.width, height: box.height };
      event.currentTarget.setPointerCapture?.(event.pointerId);
      return;
    }
    const drag = resizeRef.current;
    if (!drag || drag.id !== event.pointerId) return;
    if (phase === 'end') {
      resizeRef.current = null;
      if (event.currentTarget.hasPointerCapture?.(event.pointerId))
        event.currentTarget.releasePointerCapture(event.pointerId);
      return;
    }
    const dx = event.clientX - drag.x;
    const dy = event.clientY - drag.y;
    const west = edge.includes('left'), north = edge.includes('top');
    const x = west ? Math.max(8, Math.min(drag.left + dx, drag.left + drag.width - 300)) : drag.left;
    const y = north ? Math.max(8, Math.min(drag.top + dy, drag.top + drag.height - 240)) : drag.top;
    const width = Math.max(Math.min(420, window.innerWidth - 16),
      Math.min(drag.width + (west ? drag.left - x : edge.includes('right') ? dx : 0), window.innerWidth - x - 8));
    const height = Math.max(Math.min(300, window.innerHeight - 16),
      Math.min(drag.height + (north ? drag.top - y : edge.includes('bottom') ? dy : 0), window.innerHeight - y - 8));
    setFloating(clamp(x, y, width, height));
    setPanelSize({width, height});
  };
  const edgeHandle = edge => ({
    role: 'separator', tabIndex: 0,
    'aria-label': 'Resize daily attention ' + edge + ' edge',
    'aria-orientation': edge === 'left' || edge === 'right' ? 'vertical' : 'horizontal',
    style: {touchAction: 'none'},
    onPointerDown: event => resizeEdge(edge, event, 'down'),
    onPointerMove: event => resizeEdge(edge, event, 'move'),
    onPointerUp: event => resizeEdge(edge, event, 'end'),
    onPointerCancel: event => resizeEdge(edge, event, 'end'),
    onKeyDown: event => {
      const d = { ArrowLeft: [-16,0], ArrowRight: [16,0],
        ArrowUp: [0,-16], ArrowDown: [0,16] }[event.key];
      if (!d) return;
      event.preventDefault();
      const bounds = panelBounds();
      const pos = floating || floatAtPanel();
      const west = edge.includes('left'), north = edge.includes('top');
      const east = edge.includes('right'), south = edge.includes('bottom');
      const x = west ? Math.max(8, Math.min(pos.x + d[0], pos.x + bounds.width - 300)) : pos.x;
      const y = north ? Math.max(8, Math.min(pos.y + d[1], pos.y + bounds.height - 240)) : pos.y;
      const width = Math.max(Math.min(420, window.innerWidth - 16),
        Math.min(bounds.width + (west ? pos.x - x : east ? d[0] : 0), window.innerWidth - x - 8));
      const height = Math.max(Math.min(300, window.innerHeight - 16),
        Math.min(bounds.height + (north ? pos.y - y : south ? d[1] : 0), window.innerHeight - y - 8));
      setPanelSize({width, height});
      setFloating(clamp(x, y, width, height));
    },
  });
  const handlePointerDown = (event) => {
    if (event.pointerType === 'mouse' && event.button !== 0) return;
    const rect = panelBounds();
    dragRef.current = {
      id: event.pointerId, origin: floating || floatAtPanel(),
      x: event.clientX, y: event.clientY, w: rect.width, h: rect.height,
    };
    event.currentTarget.setPointerCapture?.(event.pointerId);
  };
  const handlePointerMove = (event) => {
    const drag = dragRef.current;
    if (!drag || drag.id !== event.pointerId) return;
    setFloating(clamp(drag.origin.x + event.clientX - drag.x,
      drag.origin.y + event.clientY - drag.y, drag.w, drag.h));
  };
  const handlePointerEnd = (event) => {
    if (dragRef.current?.id !== event.pointerId) return;
    dragRef.current = null;
    if (event.currentTarget.hasPointerCapture?.(event.pointerId)) {
      event.currentTarget.releasePointerCapture(event.pointerId);
    }
  };
  const handleDragKey = (event) => {
    const directions = { ArrowLeft: [-1, 0], ArrowRight: [1, 0],
      ArrowUp: [0, -1], ArrowDown: [0, 1] };
    const d = directions[event.key];
    if (!d) return;
    event.preventDefault();
    const bounds = panelBounds();
    const current = floating || floatAtPanel();
    const amount = event.shiftKey ? 40 : 16;
    setFloating(clamp(current.x + d[0] * amount,
      current.y + d[1] * amount, bounds.width, bounds.height));
  };
  useEffect(() => {
    if (!open || !floating) return undefined;
    const onResize = () => {
      const box = panelBounds();
      setFloating((before) => before && clamp(before.x, before.y, box.width, box.height));
    };
    window.addEventListener('resize', onResize);
    return () => window.removeEventListener('resize', onResize);
  }, [open, Boolean(floating)]);

  return (
    <div className="relative" ref={rootRef} data-wilsy-attention-centre="true">
      <button
        type="button"
        aria-label={validCount(verifiedCount)
          ? 'Open daily attention: ' + verifiedCount + ' active work items'
          : 'Open daily attention'}
        aria-haspopup="dialog"
        aria-expanded={Boolean(open)}
        onClick={onToggle}
        className="relative grid h-10 w-10 place-items-center rounded-full text-slate-300 transition hover:bg-white/10 focus-visible:outline focus-visible:outline-2 focus-visible:outline-amber-300"
      >
        <Bell size={19} />
        {badgeCount !== null && (
          <span
            aria-label={badgeCount + ' active work items, not unread notifications'}
            className="absolute -right-1 -top-1 grid min-h-5 min-w-5 place-items-center rounded-full bg-amber-400 px-1 text-[10px] font-bold tabular-nums text-[#081326]"
          >
            {badgeCount > 99 ? '99+' : badgeCount}
          </span>
        )}
      </button>

      {open && createPortal(
        <section
          ref={panelRef}
          role="dialog"
          aria-label="Daily attention centre"
          data-floating={floating ? 'true' : 'false'}
          style={{
            ...(floating
              ? { position: 'fixed', left: floating.x, top: floating.y, right: 'auto' }
              : { position: 'fixed', right: docked.right, top: docked.top, left: 'auto' }),
            ...(panelSize ? {width: panelSize.width, height: panelSize.height,
              maxWidth: 'calc(100vw - 16px)', maxHeight: 'calc(100dvh - 16px)'} : {}),
          }}
          className={'fixed z-[90] flex max-h-[min(780px,calc(100vh-5rem))] flex-col overflow-hidden rounded-2xl border border-white/15 bg-[#101d32] text-slate-100 shadow-2xl shadow-black/60 ' +
            (workScope ? 'w-[min(920px,calc(100vw-2rem))]' : 'w-[min(460px,calc(100vw-2rem))]')}
        >
          <div {...edgeHandle('left')} className="absolute inset-y-3 left-0 z-30 w-2 cursor-ew-resize focus-visible:bg-amber-300/30"/>
          <div {...edgeHandle('top')} className="absolute inset-x-3 top-0 z-30 h-2 cursor-ns-resize focus-visible:bg-amber-300/30"/>
          <div {...edgeHandle('right')} className="absolute inset-y-3 right-0 z-30 w-2 cursor-ew-resize focus-visible:bg-amber-300/30"/>
          <div {...edgeHandle('bottom')} className="absolute inset-x-3 bottom-0 z-30 h-2 cursor-ns-resize focus-visible:bg-amber-300/30"/>
          <div {...edgeHandle('bottom-right')} className="absolute bottom-0 right-0 z-40 size-5 cursor-nwse-resize border-l border-t border-white/15 bg-white/10"/>
          <div className="flex shrink-0 items-start justify-between gap-3 border-b border-white/10 bg-[#14243d] px-5 py-4">
            <div>
              <div className="flex items-center gap-2">
                <Bell size={17} className="text-amber-300" />
                <h2 className="text-base font-semibold text-white">{attentionSurface === 'DETAIL'
                  ? 'Work details' : attentionSurface === 'BRIEFING'
                    ? 'Priority briefing' : attentionSurface === 'CREATE'
                      ? 'Create work' : attentionSurface === 'CALENDAR'
                        ? 'Work calendar' : 'Daily attention'}</h2>
              </div>
              <p className="mt-1 text-xs leading-5 text-slate-400">
                Your authorised EOS work across business functions.
              </p>
            </div>
            <div className="flex items-center gap-1">
              <button type="button" aria-label="Move daily attention panel with pointer or arrow keys"
                title="Drag to move; arrow keys to reposition"
                onPointerDown={handlePointerDown} onPointerMove={handlePointerMove}
                onPointerUp={handlePointerEnd} onPointerCancel={handlePointerEnd}
                onKeyDown={handleDragKey} style={{ touchAction: 'none' }}
                className="cursor-grab rounded-lg p-2 text-slate-300 hover:bg-white/10 active:cursor-grabbing focus-visible:outline focus-visible:outline-2 focus-visible:outline-amber-300">
                <Grip size={18}/>
              </button>
              <button type="button" aria-label={floating ? 'Dock daily attention panel' : 'Float daily attention panel'}
                onClick={() => { dragRef.current = null; floating ? setFloating(null) : floatAtPanel(); }}
                className="rounded-lg p-2 text-slate-300 hover:bg-white/10">
                <Pin size={17} className={floating ? 'text-amber-300' : ''}/>
              </button>
              <button type="button" aria-label="Close daily attention" onClick={onClose}
                className="rounded-lg p-2 text-slate-300 hover:bg-white/10"><X size={17}/></button>
            </div>
          </div>

          {!hasCurrentVerifiedWorkspace && (status === 'LOADING'
            || (status === 'READY' && workScope && attentionStatus === 'LOADING')) && (
            <div role="status" aria-live="polite" className="flex min-h-[175px] flex-col gap-3 px-5 py-5">
              <div className="flex items-center gap-2 text-sm text-slate-200">
                <RefreshCw size={15} className="animate-spin text-amber-300"/>
                Verifying authorised work…
              </div>
              <p className="text-xs text-slate-400">
                Preparing your task list, calendar and source permissions. No unverified results are displayed.
              </p>
              <div className="space-y-2" aria-hidden="true">
                <div className="h-7 w-2/3 animate-pulse rounded-md bg-white/[0.07]"/>
                <div className="h-7 w-4/5 animate-pulse rounded-md bg-white/[0.05]"/>
                <div className="h-7 w-3/5 animate-pulse rounded-md bg-white/[0.04]"/>
              </div>
            </div>
          )}

          {!hasCurrentVerifiedWorkspace && (status === 'UNAVAILABLE'
            || (status === 'READY' && workScope && attentionStatus === 'UNAVAILABLE')) && (
            <div role="alert" className="space-y-3 px-5 py-6">
              <div className="flex items-center gap-2 font-medium text-rose-200">
                <AlertTriangle size={17}/> Work source unavailable
              </div>
              <p className="text-sm leading-6 text-slate-300">
                {(attentionError || workError) === 'ATTENTION_ACCESS_DENIED'
                  ? 'This session is not authorised for the requested attention source.'
                  : (attentionError || workError) === 'ATTENTION_CONNECTION_UNAVAILABLE'
                    ? 'EOS is temporarily unavailable. No current result is verified; recovery retries automatically.'
                    : (attentionError || workError)
                      ? 'The authorised attention feed could not be verified. No cached or invented work is shown.'
                      : 'Current tenant authorisation or an EOS work source could not be verified. No cached or invented work is shown.'}
              </p>
              {!systemServicesWorkspace && tenantId && (
                <button type="button" onClick={() => { forceNextProjectionReadRef.current = true; setRefreshId((id) => id + 1); }}
                  className="rounded-lg border border-white/20 px-3 py-2 text-xs hover:bg-white/10">
                  Retry authorised read
                </button>
              )}
            </div>
          )}

          {hasCurrentVerifiedWorkspace && (
            <div aria-busy={resultsUpdating} className="min-h-0 flex flex-1 flex-col">
            <DailyAttentionWorkspace
              key={liveScopeKey}
              feed={attentionFeed}
              calendarItems={projection.items}
              onSurfaceViewChange={setAttentionSurface}
              verifiedCriteria={verifiedAttentionCriteria}
              requestedCriteria={requestedAttentionCriteria}
              resultsUpdating={resultsUpdating}
              resultsUnavailable={resultsUnavailable}
              resultFailureCode={resultFailureCode}
              filter={filter}
              setFilter={setFilter}
              source={source}
              setSource={setSource}
              query={query}
              setQuery={setQuery}
              onRefresh={() => { forceNextProjectionReadRef.current = true; setRefreshId((id) => id + 1); }}
              onOpenWork={onOpenWork}
              onOpenOperations={onOpenOperations}
              onOpenWorkforce={onOpenWorkforce}
              authorisedActions={sourceActionsScope === liveScopeKey ? sourceActions : {}}
              onCompleteWork={handleSourceCompletion}
              getCompletionReceipt={(item) => {
                const receiptKey = completionReceiptKey(item);
                const entry = completionReceipts.get(receiptKey);
                return entry?.scopeKey === liveScopeKey ? entry : null;
              }}
              completionReadbackReady={status === 'READY' && attentionStatus === 'READY'
                && attentionCriteriaIsCurrent && verifiedAttentionScopeRef.current === liveScopeKey}
              onBulkComplete={handleBulkCompletion}
              bulkCompleting={bulkCompleting}
              bulkResult={bulkResult}
              onCreateWork={handleSourceCreate}
              creatingWork={creatingWork}
              workUpdating={!attentionCriteriaIsCurrent}
              actionAvailabilityUnavailable={['UNAVAILABLE', 'PARTIAL'].includes(sourceActionsStatus)}
              unavailableActionSources={unavailableActionSources}
              creationError={creationError}
              creationNotice={creationNotice}
              completingId={completionId}
              completionError={completionError}
              onLoadMore={loadMoreAttention}
              loadingMore={loadingMore}
              pageError={attentionError === 'ATTENTION_PAGE_REVALIDATION_FAILED'}
            />
            </div>
          )}
          {status === 'READY' && !workScope && (
            <>
              <div className="shrink-0 border-b border-white/10 px-4 pb-3 pt-4">
                <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                  <div role="tablist" aria-label="Daily attention views" className="flex items-center gap-2">
                    <button type="button" role="tab" aria-selected={view === 'WORK'}
                      onClick={() => setView('WORK')}
                      className={'rounded-lg px-3 py-2 text-xs font-semibold ' +
                        (view === 'WORK' ? 'bg-amber-300 text-[#081326]' : 'text-slate-300 hover:bg-white/10')}>
                      Work list
                    </button>
                    <button type="button" role="tab" aria-selected={view === 'CALENDAR'}
                      onClick={() => setView('CALENDAR')}
                      className={'inline-flex items-center gap-1.5 rounded-lg px-3 py-2 text-xs font-semibold ' +
                        (view === 'CALENDAR' ? 'bg-amber-300 text-[#081326]' : 'text-slate-300 hover:bg-white/10')}>
                      <CalendarDays size={14}/> Calendar
                    </button>
                  </div>
                  {view === 'CALENDAR' && (
                    <button type="button" aria-label="Close calendar and return to work list"
                      onClick={() => setView('WORK')}
                      className="inline-flex min-h-10 items-center gap-1.5 rounded-lg border border-amber-300/40 px-3 py-2 text-xs font-semibold text-amber-100 hover:bg-amber-300/10 focus-visible:outline focus-visible:outline-2 focus-visible:outline-amber-300">
                      <X size={15}/> Close calendar
                    </button>
                  )}
                </div>
                <div className="flex flex-wrap gap-2" aria-label="Verified current-source workload">
                  <Stat label="Active" value={activeTotal} />
                  <Stat label="Overdue" value={overdueCount} urgent={overdueCount > 0}/>
                  <Stat label="Due today" value={dueTodayCount}/>
                  <Stat label="High priority" value={highCount}/>
                </div>
                {workScope && attentionFeed && (
                  <p className="mt-2 text-[10px] leading-5 text-slate-400">
                    Verified sources: {attentionFeed.sources.map((entry) =>
                      entry.moduleId + ' (' + entry.state + ')').join(', ') || 'none'}.
                    Not represented in this session: {attentionFeed.coverage.notRepresentedSources.join(', ') || 'none'}.
                    No omitted source is assumed licensed or authorised.
                    This is not an enterprise-wide clearance.
                  </p>
                )}
                <div className="mt-3 flex flex-wrap items-center justify-between gap-2">
                  <p className="text-[11px] text-slate-400">{highCount} high-priority items in authorised sources</p>
                  <button type="button" onClick={() => { forceNextProjectionReadRef.current = true; setRefreshId((id) => id + 1); }}
                    className="flex items-center gap-1.5 rounded-lg px-2 py-1 text-xs text-amber-200 hover:bg-white/10">
                    <RefreshCw size={13}/> Refresh
                  </button>
                </div>
                {view === 'WORK' && (<>
                  <div role="group" aria-label="Filter daily attention" className="mt-3 flex flex-wrap gap-1.5">
                    {FILTERS.map(({ id, label }) => (
                      <button key={id} type="button" aria-pressed={filter === id}
                        title={FILTERS.find((choice) => choice.id === id)?.purpose}
                        onClick={() => { setFilter(id); setExpanded(null); }}
                        className={'rounded-full border px-2.5 py-1.5 text-[11px] font-medium transition ' +
                          (filter === id
                            ? 'border-amber-300/40 bg-amber-300/15 text-amber-100'
                            : 'border-white/10 text-slate-300 hover:bg-white/10')}
                      >{label}<span aria-hidden="true" className="ml-1.5 tabular-nums opacity-70">{filterCounts[id]}</span></button>
                    ))}
                  </div>
                  <div className="mt-3 flex gap-2">
                    <label className="flex min-w-0 flex-1 items-center gap-2 rounded-lg border border-white/15 bg-[#0b1729] px-2.5">
                      <Search size={15} className="shrink-0 text-slate-500"/>
                      <input type="search" aria-label="Search authorised work" value={query}
                        onChange={(event) => setQuery(event.target.value)}
                        placeholder="Search your work"
                        className="h-9 w-full min-w-0 bg-transparent text-xs text-white outline-none placeholder:text-slate-500"/>
                    </label>
                    <label className="relative flex min-w-0 items-center rounded-lg border border-white/15 bg-[#0b1729]" title="Filter existing EOS work; use an authorised work action to create or complete work">
                      <span className="sr-only">Work source</span>
                      <select aria-label="Filter work by source" value={source}
                        onChange={(event) => setSource(event.target.value)}
                        className="h-9 max-w-[45vw] appearance-none bg-transparent pl-2.5 pr-6 text-xs text-white outline-none sm:max-w-[160px]">
                        <option className="bg-[#101d32]" value="ALL">All included sources</option>
                        {sourceOptions.map(([id, label]) => (
                          <option className="bg-[#101d32]" key={id} value={id}>{label}</option>
                        ))}
                      </select>
                      <ChevronDown size={12} className="pointer-events-none absolute right-2 text-slate-400"/>
                    </label>
                  </div>
                  <section aria-label="Daily attention next decision" className="mt-3 rounded-xl border border-amber-300/20 bg-amber-300/[0.055] px-3 py-3">
                    <div className="flex flex-wrap items-start justify-between gap-2">
                      <div className="min-w-0 flex-1">
                        <h3 className="text-xs font-semibold text-amber-100">{selectedFilter.label}: {workScope && attentionFeed ? attentionFeed.filteredTotal : filteredItems.length} to review</h3>
                        <p className="mt-1 text-[11px] leading-5 text-slate-300">{selectedFilter.purpose}</p>
                        <p className="mt-1 text-[11px] leading-5 text-slate-400" role="status">
                          {triageResult} Showing {chosenSourceLabel}.
                        </p>
                      </div>
                      {nextItem && (
                        <button type="button" onClick={() => onOpenWork(nextItem)}
                          aria-label={'Work next: ' + nextItem.title}
                          className="inline-flex shrink-0 items-center gap-1.5 rounded-lg bg-amber-300 px-3 py-2 text-xs font-semibold text-[#081326] hover:bg-amber-200">
                          Work next <ArrowRight size={13}/>
                        </button>
                      )}

                    </div>
                  </section>
                  <p className="mt-2 text-[10px] text-slate-500">The source menu filters existing work. EOS owns creation, assignment and completion.</p>
                </>)}
              </div>

              <div className="min-h-0 flex-1 overflow-y-auto px-3 py-2" aria-live="polite">
                {view === 'CALENDAR' ? (
                  <WilsyWorkDeadlineCalendar items={items}
                    onOpenWork={onOpenWork} onOpenWorkforce={onOpenWorkforce}/>
                ) : filteredItems.length === 0 ? (
                  <div className="py-9 text-center">
                    <CheckCircle2 size={26} className="mx-auto text-emerald-300"/>
                    <p className="mt-3 text-sm font-medium text-white">
                      {items.length > 0
                        ? 'No work matches these filters'
                        : workScope && attentionFeed && attentionFeed.counts.active > 0
                          ? 'No work matches this view'
                          : workScope && attentionFeed && sourceIds.length > 0
                            ? 'Queue clear in verified sources — not across all WILSY modules'
                            : sourceIds.length > 0
                              ? 'No active work in the included sources'
                              : 'No work source was included in this session'}
                    </p>
                    <p className="mt-1 text-xs text-slate-400">
                      {items.length > 0
                        ? 'Try another filter or search term.'
                        : workScope && attentionFeed && attentionFeed.counts.active > 0
                          ? 'Other source-authorised active work exists. Clear filters to review it.'
                          : sourceIds.length > 0
                            ? 'EOS returned no active work from ' + sourceLabels.join(', ') + '.'
                            : 'EOS returned no source projection. This is not evidence that every business queue is empty.'}
                    </p>
                    {(filter !== 'ALL' || source !== 'ALL' || query.trim()) && (
                      <button type="button" onClick={() => { setFilter('ALL'); setSource('ALL'); setQuery(''); }}
                        className="mt-4 rounded-lg border border-white/20 px-3 py-2 text-xs text-white hover:bg-white/10">
                        Clear filters
                      </button>
                    )}
                    {operationsAdmitted && onOpenOperations && (items.length === 0 || source === 'OPERATIONS' || (items.length > 0 && filteredItems.length === 0)) && (
                      <button type="button" onClick={onOpenOperations}
                        className="mt-4 inline-flex items-center gap-2 rounded-lg bg-amber-300 px-4 py-2.5 text-xs font-semibold text-[#081326] hover:bg-amber-200">
                        Create or manage Operations work <ArrowRight size={14}/>
                      </button>
                    )}
                  </div>
                ) : filteredItems.map((item) => (
                  <WorkTaskBlueprintRow key={item.source_key} className="mb-1 flex flex-col gap-1">
                    <div className="flex items-center justify-between gap-2 text-[10px] uppercase tracking-[0.08em]">
                      <span className="font-semibold text-slate-700">{unifiedMyWorkSourceLabel(item.source)}</span>
                      <span className={item.is_overdue ? 'font-semibold text-rose-800' : 'text-slate-600'}>
                        {item.is_overdue ? 'Overdue' : item.priority + ' priority'}
                      </span>
                    </div>
                    <button type="button" aria-expanded={expanded === item.source_key}
                      onClick={() => setExpanded((previous) => previous === item.source_key ? null : item.source_key)}
                      className={'mt-1 flex w-full items-start justify-between gap-2 ' + workTaskBlueprint.title}>
                      <span className="min-w-0 break-words">{item.title}</span>
                      <ChevronDown size={15} className={'mt-0.5 shrink-0 transition ' +
                        (expanded === item.source_key ? 'rotate-180' : '')}/>
                    </button>
                    {item.whyRanked && (
                      <p className="mt-1 text-xs text-slate-700">
                        Priority {item.urgencyScore}/100 · {item.whyRanked}
                      </p>
                    )}
                    <div className="mt-1 flex flex-wrap items-center gap-3 text-xs text-slate-600">
                      <span className="inline-flex items-center gap-1"><Clock3 size={12}/>{dueLabel(item.due_at)}</span>
                      <span>{item.status}</span>
                    </div>
                    <button type="button" onClick={() => onOpenWork(item)}
                      aria-label={'Open task ' + item.title}
                      className={'mt-1 w-fit ' + workTaskBlueprint.secondary}>
                      Open task <ArrowRight size={13}/>
                    </button>
                    {expanded === item.source_key && (
                      <div className="mt-2 border-t border-slate-200 pt-2">
                        {item.description && (
                          <p className="mb-2 whitespace-pre-wrap break-words text-xs leading-5 text-slate-700">
                            {item.description}
                          </p>
                        )}
                        <p className="text-xs leading-5 text-slate-600">
                          Work actions are verified and recorded by the owning EOS service.
                        </p>
                        <button type="button" onClick={() => onOpenWork(item)}
                          className={'mt-2 ' + workTaskBlueprint.primary}>
                          Open authorized task <ArrowRight size={14}/>
                        </button>
                      </div>
                    )}
                  </WorkTaskBlueprintRow>
                ))}
                {workScope && attentionFeed?.nextCursor && (
                  <button type="button" disabled={loadingMore} onClick={loadMoreAttention}
                    className="mb-2 w-full rounded-lg border border-amber-300/40 px-3 py-2 text-xs font-semibold text-amber-100 hover:bg-white/10 disabled:opacity-50">
                    {loadingMore ? 'Loading authorised work…' : 'Load more authorised work'}
                  </button>
                )}
                {attentionError === 'ATTENTION_PAGE_REVALIDATION_FAILED' && (
                  <p role="alert" className="p-2 text-xs text-rose-200">
                    The current work page changed or failed verification. Refresh to reread EOS.
                  </p>
                )}
              </div>

              <div className="shrink-0 border-t border-white/10 bg-[#14243d] px-4 py-3">
                <div className="mb-2 flex flex-wrap items-center justify-between gap-2 text-[10px] text-slate-400">
                  <span>{items.length} of {activeTotal} active authorised items · {workScope && attentionFeed ? attentionFeed.filteredTotal + ' matching' : 'local projection'}</span>
                  <span>Included: {sourceLabels.length ? sourceLabels.join(', ') : 'no source projection'}</span>
                </div>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="min-w-0 text-[10px] text-slate-500">
                    Updated {new Date(projection.as_of).toLocaleTimeString([], {
                      hour: '2-digit', minute: '2-digit',
                    })}
                  </span>
                  <button type="button" aria-label="Open work deadline calendar"
                    onClick={() => setView('CALENDAR')}
                    className="inline-flex items-center gap-1 rounded-lg px-2 py-1 text-amber-200 hover:bg-white/10">
                    <CalendarDays size={14}/>
                    <span>Calendar · {new Date(projection.as_of).toLocaleTimeString([], {
                      hour: '2-digit', minute: '2-digit',
                    })}</span>
                  </button>
                </div>
                <div className="mt-2 flex gap-2">
                  {operationsAdmitted && onOpenOperations && (
                    <button type="button" onClick={onOpenOperations}
                      className="min-w-0 flex-1 rounded-lg border border-amber-300/40 px-3 py-2.5 text-xs font-semibold text-amber-100 hover:bg-white/10">
                      Manage Operations
                    </button>
                  )}
                  <button type="button" onClick={() => onOpenWork(null)}
                    className="flex min-w-0 flex-[2] items-center justify-center gap-2 rounded-lg bg-amber-300 px-3 py-2.5 text-xs font-semibold text-[#091426] hover:bg-amber-200">
                    Open My Work <ArrowRight size={14}/>
                  </button>
                </div>
              </div>
            </>
          )}
        </section>, document.body
      )}
    </div>
  );
}

/** Read-only summary tile for EOS-authorised active work. */
function Stat({ label, value, urgent = false }) {
  return (
    <div className="min-w-[90px] flex-1 rounded-lg border border-white/10 bg-white/[0.04] px-3 py-1.5">
      <p className="text-[10px] text-slate-400">{label}</p>
      <p className={'mt-1 text-lg font-semibold tabular-nums ' +
        (urgent ? 'text-rose-200' : 'text-white')}>{value}</p>
    </div>
  );
}

/*
 * ARTIFACT: WilsyDailyAttentionCentre.jsx
 * VERSION: v3.15.0-INVALIDATION-SAFE-PROJECTION-READ
 * AUTHORITY BOUNDARY: Authenticated read-only EOS work triage.
 * TENANT POSTURE: Exact tenant; only EOS-included source coverage is rendered.
 * FAIL-CLOSED POSTURE: Invalid, denied or unavailable sources show no fabricated items.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
