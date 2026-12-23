/**
 * HISTORICAL CHANGELOG: v1.48.0-CALENDAR-PRINCIPAL-BINDING passes authenticated principal to the calendar operation surface.
 * TITLE: WILSY OS Task-First Interview Operations Workspace
 * VERSION: v1.68.0-SCORECARD-ACTION-UX-CONTRAST
 * CHANGELOG: v1.68.0-SCORECARD-ACTION-UX-CONTRAST uses an unambiguous Open interview scorecard action and pins its foreground on the button and descendants across default, hover, active, focus and disabled states; no interview lifecycle or EOS authority changes.
 * CHANGELOG: v1.67.0-SCORECARD-ACTION-CONTRAST scopes an explicit readable
 * enabled/disabled foreground pair to the authorized scorecard action after
 * shared People button rules made its label visually disappear.
 * CHANGELOG: v1.66.0-INTERVIEW-START-ACTION-LABEL names the CONFIRMED-to-IN_PROGRESS command Start interview while preserving the required reason, EOS authorization, exact revision and readback checks.
 * CHANGELOG: v1.65.0-FOCUSED-SESSION-EXECUTION-HANDOFF keeps the appointment composer collapsed when a review hands off an exact existing session, exposing its lifecycle actions instead of reopening scheduling.
 * CHANGELOG: v1.64.0-FOCUSED-SESSION-OPERATIONS-HANDOFF accepts an exact selected interview ID from the review handoff, resolves it only against the current tenant/candidate register, and opens its existing operations without creating or changing a booking.
 * CHANGELOG: v1.63.0-INTERVIEW-SOURCE-DIAGNOSTICS adds bounded HTTP/EOS source failure codes to independent plan/register status so an operator can distinguish authorization, missing requisition and database failures without exposing raw errors.
 * CHANGELOG: v1.62.0-INDEPENDENT-INTERVIEW-SOURCE-READS loads the interview register and approved role plan independently, retaining successful source evidence when the other source is unavailable and distinguishing verified-empty from failed reads.
 * CHANGELOG: v1.60.0-HISTORICAL-ATTENDANCE-REVIEW removes reconciliation from interviews with downstream evidence, renders exact read-only attendance records, and opens the independent governed scheduler for a new current-candidate interview.
 * CHANGELOG: v1.59.0-RECONCILIATION-BLOCKER-LOCK locks reconciliation immediately after EOS reports downstream evidence, even if the follow-up diagnostic read is unavailable; only a fresh source lifecycle clears the lock.
 * CHANGELOG: v1.59.0-RECONCILIATION-BLOCKER-LOCK automatically retrieves read-only EOS evidence diagnostics after a downstream-evidence conflict, displays exact blocker categories and source revisions, and disables repeat reconciliation while evidence remains.
 * CHANGELOG: v1.59.0-RECONCILIATION-BLOCKER-LOCK records exact post-acknowledgement readback mismatch fields, preserves HTTP/EOS failure codes, and distinguishes verified persistence followed by list-refresh failure from an unverified interview readback; all post-ack failures prohibit duplicate submission.
 * CHANGELOG: v1.56.0-RECONCILIATION-ACK-READBACK-DISTINCTION distinguishes rejected commands from accepted commands whose persisted readback failed, prevents unsafe duplicate retries, and surfaces bounded EOS rejection codes with actionable authority and source-state guidance.
 * CHANGELOG: v1.55.0-RECONCILIATION-BLOCKER-CALLOUT renders EOS reconciliation blockers as an unmistakable amber alert callout with explicit blocked heading and accessible alert semantics; success readback receives a separate positive status treatment.
 * CHANGELOG: v1.55.0-RECONCILIATION-BLOCKER-CALLOUT places current artifact history before the header's first historical entry so repository integrity reads the active version from the canonical changelog window.
 * CHANGELOG: v1.53.0-RECONCILIATION-HOVER-FOCUS-CONTRAST explicitly preserves the enabled white-on-navy contrast on hover and supplies a dedicated high-visibility keyboard focus ring; disabled styling remains slate-on-pale and EOS gates are unchanged.
 * CHANGELOG: v1.53.0-RECONCILIATION-HOVER-FOCUS-CONTRAST forces high-contrast enabled and disabled foreground/background pairs for the audited candidate-source reconciliation action, overriding legacy global button text rules without changing EOS gates.
 * CHANGELOG: v1.51.0-BLOCK-STALE-INTERVIEW-RESCHEDULE also removes reschedule while candidate and interview revisions disagree.
 * CHANGELOG: v1.50.0-INTERVIEW-SOURCE-RECONCILIATION-UX adds compact reason-gated reconciliation, blocks stale interview actions and verifies appointment/panel/plan readback.
 * CHANGELOG: v1.47.0-PERSISTENT-APPOINTMENT-SUMMARY keeps one readback visible across action toggles and isolates draft edits per record.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Schedule, inspect and manage source-backed interview sessions within
 *          the authenticated Hiring candidate journey; never invent booking truth.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrInterviewOperationsWorkspace.jsx
 * COLLABORATION / OWNERSHIP: HrDashboard candidate rows and hrService adapters.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.46.0-LIFECYCLE-APPOINTMENT-STATUS keeps the calendar summary across every persisted interview lifecycle while describing completed, cancelled and no-show records as historical records rather than active schedules.
 * HISTORICAL CHANGELOG: v1.45.0-SCHEDULED-APPOINTMENT-OPERATIONS-DESK reuses the calendar appointment summary across every persisted interview lifecycle, adds source-bound rescheduling beside scheduled appointments, and retains independent candidate, provider and attendance evidence.
 * HISTORICAL CHANGELOG: v1.44.0-CALENDAR-APPOINTMENT-PRESENTATION presents the exact saved appointment as a compact calendar tile with aligned time, timezone, panel and assessment rows; removes oversized status panels without changing EOS lifecycle authority.
 * HISTORICAL CHANGELOG: v1.43.1-DRAFT-CONFIRMATION-READBACK-DENSITY standardizes draft confirmation controls at approximately 42px while retaining compact source-backed appointment facts and lifecycle-safe scheduling semantics.
 * HISTORICAL CHANGELOG: v1.43.0-DRAFT-CONFIRMATION-READBACK derives the draft confirmation workspace from the exact persisted booking, presents human-readable appointment details, and uses one source-consistent prerequisite summary without implying calendar or invitation success.
 * CHANGELOG: v1.41.0-COMPACT-INTERVIEW-CHOICES replaces oversized 48px/16px controls with matching 38px/13px scoped native selects and accessible but visually hidden type guidance; preserves EOS state transitions and visible focus.
 * CHANGELOG: v1.40.0-MATCHED-INTERVIEW-SELECTS applies one accessible typeface, weight, height, border and padding to adjacent interview type and format controls while preserving native keyboard focus and EOS payloads.
 * CHANGELOG: v1.39.0-INTERVIEW-CONTEXTUAL-COPY replaces repetitive interview instructions with concise stage-aware action copy; collapses secondary guidance while preserving reason validation and EOS gates.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END colors verified booking, informational revision, pending delivery and independent approval guidance by semantic foreground; removes duplicate invitation badge.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END moves session-specific audited reason and lifecycle actions immediately below Manage interview, ahead of invitation/provider disclosures; makes the active action explicit, accessible and visually grouped without changing EOS authorization or transitions.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END restores the scheduling-prerequisites div and the surrounding action section closing tags; retains immediate action-panel order without altering EOS transitions.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END puts verified existing sessions before dormant create/refresh tools, hides the redundant Interview sessions banner, and makes unused tools a native disclosure while retaining EOS commands and permissions.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END ensures collapsed optional create/refresh controls occur after all source-owned existing interview sessions in DOM reading order.
 * HISTORICAL CHANGELOG: v1.38.0-INTERVIEW-TASK-FIRST-SESSION removed the redundant sessions banner.
 * HISTORICAL CHANGELOG: v1.37.1-INTERVIEW-JSX-CLOSURE-CERT fixed action JSX closing tags.
 * HISTORICAL CHANGELOG: v1.37.0-INLINE-GOVERNED-INTERVIEW-ACTIONS moved reason/action controls below Manage interview.
 * HISTORICAL CHANGELOG: v1.36.0-SEMANTIC-EVIDENCE-FOREGROUND preserved source-owned semantic colors.
 * HISTORICAL CHANGELOG: v1.35.0-SINGLE-INVITATION-SOURCE-ACTION removes the redundant hardcoded parent amber invitation warning. The child invitation source now exclusively owns the action and its real-time transition from amber not queued to purple verified queued, green independently delivered, or red failure.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END prevents the parent SCHEDULED record from asserting invitation not verified when a separate invitation service may already have verified delivery; the amber label directs attention to the independently source-owned invitation below.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END ensures the scheduled interview next-action title retains the correct amber warning tone even when global text rules use !important.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END displays only true scheduled EOS status in blue with separate amber unverified invitation, keeps candidate invitation as primary next work, collapses calendar and own-panel evidence to secondary disclosed sections and preserves their source checks.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END ensures source-backed outstanding/exception/verified tones take precedence over the generic legacy global dark label override, without coloring all actions as successful.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END-HIERARCHY names the actual source-controlled invitation/consent step without implying the signed-in HR operator can dispatch emails or that candidate contact consent exists.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END clearly distinguishes the source-verified scheduled state from separately outstanding candidate invitation; puts the operational next action ahead of secondary provider details and collapses technical source identifiers.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END gives the enabled scheduling CTA explicitly white text via scoped important CSS overriding inherited dark brand text; disabled state remains clearly readable slate-on-pale. No lifecycle behavior changes.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END distinguishes cancellation of a Draft from cancelling a scheduled or active interview; retains the visible blocked-schedule reason and accessible action.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END visibly identifies empty meeting reference, action reason or panel eligibility at the disabled scheduling action, focuses the missing location field, shows an explicit saved-draft/no-invitation boundary and renames ambiguous CANCELLED to Cancel interview draft.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END removes the surplus closing parenthesis in JSX message branch so the mounted interview tests can compile; keeps contextual reasons and verified status distinction.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END makes governed interview action reasons self-explanatory with persistent hints, verified-stage-specific examples, accessible help and contextual placeholders; records remain free text and never infer proof.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END uses a prominently bordered accessible green verification status only after exact persisted draft readback, while explicitly distinguishing unscheduled state and unsent invitations; neutral informational messages remain visually distinct and errors remain red.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END parses structured EOS validation details without exposing rejected values, identifies obsolete backend InterviewBooking location schema and directs recovery to server restart and schema verification.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END surfaces only whitelisted EOS error-code strings and HTTP status for server failures alongside Save, preserving form and preventing unsafe raw exception disclosure.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END shows actionable EOS/HTTP/time validation feedback beside Save, preserves input on failure and uses verified exact-child readback rather than stale list projection for completion.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END marks missing, expired, inverted, or overly long slots before submission; keeps disabled Save legible and preserves EOS final time validation.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END binds a later verified panel selection as an exact replacement booking when transitioning an incomplete draft, while preserving frozen assessment and EOS CAS checks.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END keeps task header fully visible below the global fixed shell when autofocus lands on the real date field; prevents scroll jump hiding interview title and action controls.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END permits honest panel-draft persistence with one reviewer while the shared named panel picker remains actionable on the draft's next-step editor. Scheduling still requires two verified people and a meeting reference.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END distinguishes missing backend, denied IAM, unverified directory, stale candidate and empty eligible panel states. Provides retry and People directory navigation without bypassing authority or adding synthetic reviewers.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END separates saving a real unscheduled draft from confirming a booked meeting; reference is entered once, only when available, and exact EOS scheduling readback remains mandatory.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END explicitly separates internal named panel booking from provider attendee invitations: the existing calendar worker creates attendee-free organizer events.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END keeps the interview-type accessible label stable independently of dynamic guidance and rejects duplicate reviewer-page identities before merging readback.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END loads independently authorized same-tenant named interviewers for the exact candidate, supports bounded pagination and checkbox selection, and submits only source-verified current principal IDs to EOS. No IDs are user-visible or invitation delivery assumed.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END explains each interview type, presents the authenticated reviewer by display name instead of raw principal IDs, and fails closed when panel booking needs a source-authorized named directory and at least two reviewers. Existing EOS interview-type command and exact readback remain intact.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END makes actual date/time and meeting inputs the full-width primary activity, summarizes the sole approved plan, and keeps Save draft visible above the global footer; no new booking authority.
 * CHANGELOG: v1.38.1-INTERVIEW-SECONDARY-TOOLS-AT-END brings the scheduling transition into focus after independently persisted draft readback, exposes Schedule interview rather than generic Manage for drafts, and clarifies that a schedule transition does not deliver invitations. Disabled actions retain visible high-contrast states.
 * HISTORICAL CHANGELOG: v1.17.0-SCHEDULE-FIRST-READABLE-SAVE places date/time and meeting work before approved-plan context, focuses the actual start field, collapses competency detail, keeps a readable sticky draft action before the form inputs and beneath the fixed header, and replaces low-opacity disabled save text with explicit high-contrast state. It does not alter EOS commands or imply a scheduled interview.
 * HISTORICAL CHANGELOG: v1.16.0-ONE-APPROVED-PLAN-AUTOSELECTION automatically chooses the only EOS-approved scoring standard for an exact candidate role, preserving explicit choice when multiple plans exist and no booking without authorization.
 * CHANGELOG: v1.15.0-HR21-VERIFIED-CALENDAR-STATUS-MOUNT mounts authorized per-interview provider event status and source retry without inferring delivery or RSVP.\n * HISTORICAL CHANGELOG: v1.14.0-HR21-ACTIONABLE-PANEL-CONFLICT-UX translates source-verified panel slot conflicts into compact red actionable rebooking guidance, preserves denial distinctions, and removes inherited pale-gold in-progress tone.\n * HISTORICAL CHANGELOG: v1.13.1-HR20-DARK-PURPLE-ACTION-CONTRAST sets the blocked-booking prerequisite to dark purple ink on light lavender, removing unreadable inherited dark text on deep purple.
 * HISTORICAL CHANGELOG: v1.13.0-HR20-COMPACT-ACTION-FIRST-BOOKING makes approved-standard absence a direct prerequisite action rather than an unsaveable form, and arranges booking inputs in a compact responsive two-column task workspace.
 * HISTORICAL CHANGELOG: v1.12.0-HR20-ENTERPRISE-SCHEDULER-READABILITY replaces the six-column booking form with three guided responsive sections, audited scoped anti-gold contrast rules, accessible duration controls and advanced reviewer identity disclosure. No booking/candidate/invitation truth is inferred.\n * HISTORICAL CHANGELOG: v1.11.0-HR20-ACTIONABLE-STANDARDS-READINESS links absent approved interview standards to the governed standards workspace instead of leaving a dead-end scheduler.
 * HISTORICAL CHANGELOG: v1.10.0-HR20-SESSION-FIRST-INTERVIEW-WORKFLOW auto-opens the scheduler when authoritative interview history is empty, and exposes round scoring only after an actual in-progress assigned session.
 * HISTORICAL CHANGELOG: v1.9.0-HR19-APPROVED-COMPETENCY-BOOKING derives interview competencies exclusively from the frozen approved assessment rather than operator-entered codes.
 * HISTORICAL CHANGELOG: v1.8.0-HR19-TIMEZONE-DURATION-SCHEDULER adds duration shortcuts and shows the browser-local scheduling timezone.
 * HISTORICAL CHANGELOG: v1.7.0-HR19-FROZEN-BOOKING-PLAN-SCHEDULE requires a frozen approved plan and source readback.
 * HISTORICAL CHANGELOG: v1.6.0-HR19-CONSENTED-INVITE-QUEUE-UI mounts exact-revision invitation intent and source-truth receipt status without implying email delivery.\n * HISTORICAL CHANGELOG: v1.5.0-HR19-SELF-PANEL-ATTENDANCE-MOUNT embeds self-attested panel confirmation and participation with direct EOS readback, no candidate RSVP claims.\n * HISTORICAL CHANGELOG: v1.4.0-HR19-AUTHORIZED-PANEL-COMPOSER supports source-verified panel principal inputs, non-authorizing suggestions and safely prefilled reschedules.\n * HISTORICAL CHANGELOG: v1.3.0-HR19-SOURCE-PREFILLED-RESCHEDULE prepopulates rescheduling from exact persisted interview booking, retaining user-local time.\n * HISTORICAL CHANGELOG: v1.2.0-HR19-CONFIRMATION-TRUTH labels operator-entered confirmation as internal and never presents it as candidate RSVP.\n * HISTORICAL CHANGELOG: v1.1.0-HR19-SCOPE-SAFE-READBACK rejects stale async pages after tenant/session or candidate switching and discards action keys across distinct commands.\n * HISTORICAL CHANGELOG: v1.0.0-HR19-INTERVIEW-OPERATIONS-WORKSPACE creates an accessible
 *            candidate-bound appointment composer and revision-checked action
 *            register with exact EOS readback, source errors and scope resets.
 * COMPLIANCE: AGENTS.md; POPIA section 19; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No applicant PII, notes, provider credential,
 *                            notification receipt or invented selection outcome.
 * TENANT BOUNDARY: Every read/command binds the current exact tenant/candidate.
 * AUTHORITY BOUNDARY: UI submits commands; Python EOS authenticates actor,
 *                     candidate, approved requisition and interview lifecycle.
 * FINANCIAL AUTHORITY BOUNDARY: No FTE/offer approval, payment or settlement.
 */
import React, { useEffect, useRef, useState } from 'react';
import * as hrService from '../../services/hrService';
import HrInterviewPanelAttendance from './HrInterviewPanelAttendance.jsx';
import HrInterviewInvitationStatus from './HrInterviewInvitationStatus.jsx';
import HrInterviewCalendarStatus from './HrInterviewCalendarStatus.jsx';

const ink = '#153654';
const field = {
  minHeight: 42, padding: '8px 10px', border: '1px solid #a9bdd3',
  borderRadius: 8, background: '#fff', color: ink, width: '100%',
};
/** Compact native-select contract. The scoped rule below also overrides legacy !important theme CSS. */
const interviewChoiceField = {
  ...field, boxSizing: 'border-box', height: 42, minHeight: 42, maxHeight: 42,
  padding: '6px 10px', fontSize: 13, fontWeight: 600,
  lineHeight: 1.25, fontFamily: 'inherit', WebkitTextFillColor: ink,
};
const button = {
  minHeight: 42, padding: '9px 12px', borderRadius: 8,
  border: '1px solid #b0c5dc', background: '#fff', color: '#143b6a',
  fontSize: 13, fontWeight: 750, cursor: 'pointer',
};
const tones = {
  DRAFT: ['#e2e8f0', '#334155'],
  SCHEDULED: ['#dcfce7', '#166534'],
  CONFIRMED: ['#dcfce7', '#166534'],
  IN_PROGRESS: ['#f3e8ff', '#6b21a8'],
  COMPLETED: ['#dcfce7', '#166534'],
  CANCELLED: ['#fee2e2', '#991b1b'],
  NO_SHOW: ['#fee2e2', '#991b1b'],
};
const calendarConflictErrors = new Set([
  'INTERVIEW_PANEL_SLOT_ALREADY_RESERVED',
  'INTERVIEW_PANEL_SLOT_LEGACY_CONFLICT',
  'INTERVIEW_PANEL_SLOT_CONCURRENT_RESERVATION',
]);
/**
 * @description Translate exact EOS scheduling denials without claiming calendar
 *   availability or unverified external integrations.
 * @param {unknown} error - Authorized command response or network error.
 * @returns {string} A safe, useful user next action.
 */
export const describeInterviewSchedulingFailure = error => {
  const rawDetail = error?.response?.data?.detail;
  // The EOS exception handler uses an explicit error envelope instead of
  // FastAPI's native detail array. Never include rejected input values or PII.
  const validationItems = Array.isArray(rawDetail) ? rawDetail
    : Array.isArray(error?.response?.data?.details)
      ? error.response.data.details : [];
  const fields = validationItems.flatMap(item => {
    if (typeof item?.field === 'string') return [item.field];
    return Array.isArray(item?.loc)
      ? [item.loc.map(value=>String(value)).join('.')] : [];
  });
  const invalidLocationField = validationItems.some(item =>
    (item?.code === 'extra_forbidden' || item?.type === 'extra_forbidden')
    && (item?.field === 'body.booking.location_reference'
      || (Array.isArray(item?.loc) &&
        item.loc.map(value=>String(value)).join('.') === 'body.booking.location_reference')));
  if (invalidLocationField) {
    return 'Running Python EOS schema is out of date: it rejects booking.location_reference (HTTP 422, extra_forbidden). The frontend cannot fix this. Restart the synced EOS process, then verify its loaded InterviewBooking schema before retrying. Your entries are retained.';
  }
  const code = typeof rawDetail === 'string' ? rawDetail
    : error?.response?.data?.error_code || error?.code || error?.message;
  const status = error?.response?.status ?? error?.status;
  if (fields.some(value => /(?:starts_at|ends_at|timestamp|datetime)/i.test(value))) {
    return 'EOS rejected the interview date/time values (HTTP '+(status || 'unknown')+
      '). Check the start and end in the displayed local timezone, then retry. Your entries are preserved.';
  }
  if (fields.some(value => /(?:location_reference|meeting)/i.test(value))) {
    return 'EOS rejected the meeting reference field (HTTP '+(status || 'unknown')+
      '). A real unscheduled draft should allow an empty meeting reference; verify the Python EOS version.';
  }
  if (code === 'HR_INTERVIEW_SESSION_READBACK_INVALID'
      || code === 'INTERVIEW_SOURCE_READBACK_UNVERIFIED') {
    return 'The EOS write response was received but the interview readback did not verify. Check the interview list before attempting another create.';
  }
  if (code === 'INTERVIEW_TIME_INVALID' || code === 'INTERVIEW_TIMEZONE_REQUIRED'
      || code === 'INTERVIEW_DURATION_INVALID') {
    return 'EOS rejected the appointment time ('+code+'). Choose a future slot in your local timezone and retry.';
  }
  if (code === 'INTERVIEW_LOCATION_INVALID' || code === 'INTERVIEW_LOCATION_REQUIRED') {
    return 'EOS rejected the meeting reference ('+code+'). An unscheduled draft may omit it; confirm the running EOS revision.';
  }
  if (calendarConflictErrors.has(code)) {
    return 'The selected interviewer already has an overlapping WILSY interview. Choose another time or authorized panel member and try again. No appointment was changed.';
  }
  if (code === 'INTERVIEW_PANEL_SLOT_SOURCE_UNAVAILABLE') {
    return 'Interviewer availability could not be verified. Refresh the booking before trying again; no appointment has been changed.';
  }
  if (error?.response?.status === 403) {
    return 'EOS denied this interview action. Select an authorized HR capacity or assigned interviewer; no booking was changed.';
  }
  if (error?.response?.status === 409) {
    return 'The interview or its approved source changed. Refresh this candidate and retry the action from the current record.';
  }
  if (error?.response?.status >= 500) {
    const verifiedCode = typeof code === 'string' && /^INTERVIEW_[A-Z0-9_]{1,90}$/.test(code)
      ? ' ('+code+')' : '';
    return 'Interview service unavailable (HTTP '+error.response.status+')'+verifiedCode+
      '. Your entered values remain unchanged. Check current EOS interview records before retrying the command.';
  }
  if (typeof error?.message === 'string'
      && /^(?:Interview creation receipt did not match|Interview source readback did not verify|Interview state readback did not verify)/.test(error.message)) {
    return error.message+' Check the current interview list and EOS audit before replaying a create; the original result is uncertain.';
  }
  if (typeof code === 'string' && /^(?:INTERVIEW_|HR_INTERVIEW_|HTTP_)[A-Z0-9_]+$/.test(code)) {
    return 'Interview save was not verified ('+code+
      (status ? ', HTTP '+status : '')+'). Your entries remain available; check the verified interview list before retrying.';
  }
  if (Number.isInteger(status)) {
    return 'Interview save could not be verified (HTTP '+status+
      '). Your entries were retained. Check the EOS response and current interview list before retrying.';
  }
  return 'Interview save could not be verified (network or client response missing). Your entries were retained. Refresh the interview list before repeating the command.';
};

const initialForm = {
  interview_type: 'STRUCTURED', channel: 'VIDEO', location_reference: '',
  starts_at: '', ends_at: '', assessment_plan_id:'', panel_principals: '', competency_codes: 'role_competence,problem_solving,communication,professional_conduct',
};

const localDateTime = value => {
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return '';
  return new Date(parsed.getTime() - parsed.getTimezoneOffset() * 60000)
    .toISOString().slice(0, 16);
};

const scheduleDurations = [30, 45, 60, 90];
const browserTimeZone = Intl.DateTimeFormat().resolvedOptions().timeZone || 'Browser local time';

const appointmentTimeZone = booking => {
  const candidate = booking?.timezone || booking?.time_zone;
  return typeof candidate === 'string' && candidate.trim() ? candidate.trim() : browserTimeZone;
};

const timeZoneDisplay = (date, timeZone) => {
  try {
    const parts = new Intl.DateTimeFormat(undefined, {timeZone, timeZoneName:'short'}).formatToParts(date);
    const zone = parts.find(part => part.type === 'timeZoneName')?.value;
    if (zone && /^GMT[+-]/.test(zone)) return `${timeZone} (${zone.replace('GMT', 'UTC')})`;
    return zone ? `${zone} (${timeZone})` : timeZone;
  } catch {
    return browserTimeZone;
  }
};

const interviewTypeLabels = {
  STRUCTURED: 'Structured interview', TECHNICAL: 'Technical assessment', PANEL: 'Panel interview',
};
const channelLabels = { VIDEO: 'Video', PHONE: 'Phone', ONSITE: 'On-site' };
const statusLabels = {
  DRAFT: 'Draft', SCHEDULED: 'Scheduled in EOS', CONFIRMED: 'Internally confirmed',
  IN_PROGRESS: 'In progress', COMPLETED: 'Completed', CANCELLED: 'Cancelled', NO_SHOW: 'No-show',
};

const appointmentDuration = booking => {
  const start = new Date(booking?.starts_at);
  const end = new Date(booking?.ends_at);
  if (Number.isNaN(start.getTime()) || Number.isNaN(end.getTime()) || end <= start) return null;
  return Math.round((end - start) / 60000);
};

const sourceWindowReady = booking => {
  const duration = appointmentDuration(booking);
  const start = new Date(booking?.starts_at);
  return Boolean(duration && duration >= 1 && duration <= 480
    && !Number.isNaN(start.getTime()) && start > new Date());
};

const formatAppointmentTime = (value, timeZone = browserTimeZone) => {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? 'Unavailable' : new Intl.DateTimeFormat(undefined, {
    dateStyle: 'medium', timeStyle: 'short', timeZone,
  }).format(date);
};

const formatAppointmentClock = (value, timeZone = browserTimeZone) => {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? 'Unavailable' : new Intl.DateTimeFormat(undefined, {
    hour:'2-digit',minute:'2-digit',hourCycle:'h23', timeZone,
  }).format(date);
};

const formatAppointmentCalendar = (value, timeZone) => {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return {month:'Unavailable', day:'—', weekday:'Unavailable'};
  try {
    const month = new Intl.DateTimeFormat(undefined, {month:'long', timeZone}).format(date);
    const weekday = new Intl.DateTimeFormat(undefined, {weekday:'long', timeZone}).format(date);
    const day = new Intl.DateTimeFormat(undefined, {day:'numeric', timeZone}).format(date);
    return {month, day, weekday};
  } catch {
    return {month:'Unavailable', day:'—', weekday:'Unavailable'};
  }
};

/**
 * @description Derive a local end timestamp from a selected scheduling duration.
 *   This does not assert candidate availability, invitation delivery or acceptance.
 * @param {string} start - Operator-supplied browser-local start.
 * @param {number} minutes - Chosen preset duration.
 * @returns {string} Browser-local datetime string, or empty if invalid.
 */
function endForDuration(start, minutes) {
  if (!start || !scheduleDurations.includes(minutes)) return '';
  const parsed = new Date(start);
  return Number.isNaN(parsed.getTime()) ? '' :
    localDateTime(new Date(parsed.getTime() + minutes * 60000));
}

const sourceDiagnostic = error => {
  const status = error?.response?.status;
  const detail = error?.response?.data?.detail;
  const code = typeof detail === 'string' && /^[A-Z][A-Z0-9_]{2,100}$/.test(detail)
    ? detail : 'SOURCE_READ_FAILED';
  return `HTTP ${Number.isInteger(status) ? status : 'UNKNOWN'} · ${code}`;
};

const validReceipt = (record, tenantId, candidateId, interviewId) =>
  record?.tenant_id === tenantId && record?.candidate_id === candidateId
  && record?.interview_id === interviewId
  && /^IVS-[A-F0-9]{32}$/.test(interviewId || '')
  && Number.isSafeInteger(record.revision) && record.revision > 0;

/**
 * @description Render a candidate-specific real interview scheduling and
 *              state workspace; source mutations are never inferred locally.
 * @param {{tenantId:string,principalId:string,scopeKey:string,
 *   candidate:object,initialInterviewId?:string,onRecordScorecard?:()=>void,onOpenStandards?:()=>void}} props - Authenticated authority and verified candidate; optional initialInterviewId is resolved against the exact scoped register before opening.
 * @returns {React.ReactElement} Bounded, accessible interview work surface.
 */
export default function HrInterviewOperationsWorkspace({
  tenantId, principalId, scopeKey, candidate, initialInterviewId, onRecordScorecard, onOpenStandards,
  reviewerName, onOpenWorkforce, roleTitle, departmentName,
}) {
  const [expanded, setExpanded] = useState(false);
  const [records, setRecords] = useState([]);
  const [plans, setPlans] = useState([]);
  const [planStatus, setPlanStatus] = useState('PENDING');
  const [planMessage, setPlanMessage] = useState('');
  const [sessionDiagnostic, setSessionDiagnostic] = useState('');
  const [planDiagnostic, setPlanDiagnostic] = useState('');
  const [panelOptions,setPanelOptions] = useState([]);
  const [panelOptionsStatus,setPanelOptionsStatus] = useState('IDLE');
  const [panelHasMore,setPanelHasMore] = useState(false);
  const [panelNextOffset,setPanelNextOffset] = useState(null);
  const [panelReloadEpoch,setPanelReloadEpoch] = useState(0);
  const panelFence = useRef(0);
  const [status, setStatus] = useState('PENDING');
  const [message, setMessage] = useState('');
  const [commandError,setCommandError] = useState(false);
  const saveActionRef = useRef(null);
  const scheduleLocationRef = useRef(null);
  const [form, setForm] = useState(initialForm);
  const [busy, setBusy] = useState(false);
  const [activeId, setActiveId] = useState('');
  const initialInterviewOpenedRef = useRef(false);
  const [reason, setReason] = useState('');
  const [reconciliationReason, setReconciliationReason] = useState('');
  const [reconciliationMessage, setReconciliationMessage] = useState('');
  const [reconciliationError, setReconciliationError] = useState(false);
  const [reconciliationDiagnostics, setReconciliationDiagnostics] = useState(null);
  const [reconciliationDiagnosticsByInterview, setReconciliationDiagnosticsByInterview] = useState({});
  const [reconciliationBlocked, setReconciliationBlocked] = useState(false);
  const reconciliationKey = useRef(null);
  const [editMode, setEditMode] = useState(false);
  const [editingDraft, setEditingDraft] = useState(false);
  const fence = useRef(0);
  const commandKey = useRef(null);

  const candidateId = candidate?.candidate_id;
  const allowed = Boolean(tenantId && principalId && scopeKey && candidateId
    && candidate.stage === 'INTERVIEW' && Number.isSafeInteger(candidate.revision)
    && candidate.revision > 0 && candidate.requisition_id);

  useEffect(() => {
    const generation = ++fence.current;
    setRecords([]);
    setPlans([]);
    setPlanStatus(allowed ? 'PENDING' : 'BLOCKED');
    setPlanMessage('');
    setSessionDiagnostic('');setPlanDiagnostic('');
    setMessage('');setCommandError(false);
    setReconciliationReason('');setReconciliationMessage('');setReconciliationError(false);setReconciliationDiagnostics(null);setReconciliationDiagnosticsByInterview({});setReconciliationBlocked(false);
    reconciliationKey.current = null;
    setStatus(allowed ? 'PENDING' : 'BLOCKED');
    setActiveId('');
    initialInterviewOpenedRef.current = false;
    setExpanded(false);
    setEditMode(false);
    setEditingDraft(false);
    setForm({...initialForm, panel_principals: principalId || ''});
    commandKey.current = null;
    if (!allowed) return undefined;
    const readSessions = hrService.getHiringInterviewSessions(candidateId, tenantId);
    const readPlans = hrService.getHiringInterviewPlans(candidate.requisition_id, tenantId);
    Promise.allSettled([readSessions, readPlans]).then(async ([sessionResult, planResult]) => {
      if (generation !== fence.current) return;
      if (sessionResult.status === 'fulfilled') {
        const page = sessionResult.value;
        setRecords(page.items);
        setSessionDiagnostic('');
        setStatus('VERIFIED');
        setExpanded(page.items.length === 0);
        const staleRecords = page.items.filter(item => item.candidate_revision !== candidate.revision);
        if (staleRecords.length) {
          const diagnostics = await Promise.all(staleRecords.map(async item => {
            try {
              return [item.interview_id, await hrService.getHiringInterviewReconciliationDiagnostics(
                candidateId, item.interview_id, tenantId,
              )];
            } catch {
              return [item.interview_id, null];
            }
          }));
          if (generation !== fence.current) return;
          setReconciliationDiagnosticsByInterview(Object.fromEntries(diagnostics));
        }
      } else {
        const error = sessionResult.reason;
        setSessionDiagnostic(sourceDiagnostic(error));
        setStatus(error?.response?.status === 403 ? 'DENIED' : 'UNAVAILABLE');
        setMessage(error?.response?.status === 403
          ? 'Interview access denied by EOS.'
          : 'Interview register unavailable. No appointment status is inferred.');
      }
      if (planResult.status === 'fulfilled') {
        const approved = planResult.value.filter(plan => plan.status === 'APPROVED'
          && plan.requisition_id === candidate.requisition_id);
        setPlans(approved);
        setPlanDiagnostic('');
        setPlanStatus('VERIFIED');
        setPlanMessage(approved.length === 0
          ? 'No approved interview plan exists for this requisition.' : 'Approved interview plan source verified.');
        if (approved.length === 1) {
          setForm(current => ({...current,
            assessment_plan_id: approved[0].plan_id,
            competency_codes: approved[0].criteria.map(c => c.code).join(',')}));
        }
      } else {
        const error = planResult.reason;
        setPlans([]);
        setPlanDiagnostic(sourceDiagnostic(error));
        setPlanStatus(error?.response?.status === 403 ? 'DENIED' : 'UNAVAILABLE');
        setPlanMessage(error?.response?.status === 403
          ? 'EOS denied access to the approved interview plan.'
          : 'Approved interview plan source unavailable. No plan is inferred.');
      }
    });
    return () => { fence.current += 1; };
  }, [allowed, candidateId, candidate?.revision, candidate?.requisition_id, tenantId, principalId, scopeKey]);

  useEffect(() => {
    const generation=++panelFence.current;
    setPanelOptions([]);
    setPanelOptionsStatus('IDLE');
    setPanelHasMore(false);
    setPanelNextOffset(null);
    if (!allowed || form.interview_type!=='PANEL') return undefined;
    setPanelOptionsStatus('PENDING');
    hrService.listHiringInterviewPanelOptions(candidateId,tenantId,principalId)
      .then(page=>{
        if (generation!==panelFence.current) return;
        setPanelOptions(page.items);
        setPanelHasMore(page.has_more);
        setPanelNextOffset(page.next_offset);
        setPanelOptionsStatus('VERIFIED');
      })
      .catch(error=>{
        if (generation!==panelFence.current) return;
        const code=error?.response?.status;
        setPanelOptionsStatus(code===403?'DENIED'
          :code===404?'BACKEND_UPDATE_REQUIRED'
          :code===503?'SOURCE_UNAVAILABLE'
          :code===422?'SOURCE_MISMATCH':'UNAVAILABLE');
      });
    return ()=>{panelFence.current+=1;};
  },[allowed,candidateId,tenantId,principalId,scopeKey,form.interview_type,panelReloadEpoch]);

  const loadAdditionalReviewers=async()=>{
    if(panelOptionsStatus!=='VERIFIED' || !panelHasMore || panelNextOffset===null)return;
    const generation=panelFence.current;
    setPanelOptionsStatus('PENDING_MORE');
    try{
      const page=await hrService.listHiringInterviewPanelOptions(
        candidateId,tenantId,principalId,{limit:50,offset:panelNextOffset},
      );
      if(generation!==panelFence.current)return;
      const seen=new Set(panelOptions.map(item=>item.principal_id));
      if(page.items.some(item=>seen.has(item.principal_id))){
        setPanelOptions([]);
        setPanelOptionsStatus('UNAVAILABLE');
        setPanelHasMore(false);
        return;
      }
      setPanelOptions(current=>[...current,...page.items]);
      setPanelHasMore(page.has_more);
      setPanelNextOffset(page.next_offset);
      setPanelOptionsStatus('VERIFIED');
    }catch{
      if(generation===panelFence.current)setPanelOptionsStatus('UNAVAILABLE');
    }
  };

  const reload = async () => {
    const generation = fence.current;
    const [sessionResult, planResult] = await Promise.allSettled([
      hrService.getHiringInterviewSessions(candidateId, tenantId),
      hrService.getHiringInterviewPlans(candidate.requisition_id, tenantId),
    ]);
    if (generation !== fence.current) return;
    if (sessionResult.status === 'fulfilled') {
      setRecords(sessionResult.value.items);
      setSessionDiagnostic('');
      setStatus('VERIFIED');
    } else {
      const error = sessionResult.reason;
      setSessionDiagnostic(sourceDiagnostic(error));
      setStatus(error?.response?.status === 403 ? 'DENIED' : 'UNAVAILABLE');
      setMessage(error?.response?.status === 403
        ? 'Interview access denied by EOS.'
        : 'Interview register unavailable. No appointment status is inferred.');
    }
    if (planResult.status === 'fulfilled') {
      const approved = planResult.value.filter(plan => plan.status === 'APPROVED'
        && plan.requisition_id === candidate.requisition_id);
      setPlans(approved);
      setPlanDiagnostic('');
      setPlanStatus('VERIFIED');
      setPlanMessage(approved.length === 0
        ? 'No approved interview plan exists for this requisition.'
        : 'Approved interview plan source verified.');
    } else {
      const error = planResult.reason;
      setPlans([]);
      setPlanDiagnostic(sourceDiagnostic(error));
      setPlanStatus(error?.response?.status === 403 ? 'DENIED' : 'UNAVAILABLE');
      setPlanMessage(error?.response?.status === 403
        ? 'EOS denied access to the approved interview plan.'
        : 'Approved interview plan source unavailable. No plan is inferred.');
    }
  };

  const booking = (requireMeeting = false) => {
    const currentPlan=plans.find(row=>row.plan_id===form.assessment_plan_id);
    if(!currentPlan || currentPlan.status!=='APPROVED'){
      throw new Error('Choose an EOS-approved job assessment plan before booking.');
    }
    const codes = Array.isArray(currentPlan.criteria)
      ? currentPlan.criteria.map(row => row.code) : [];
    if (!codes.length || codes.some(code => typeof code!=='string' || !code.trim())
        || new Set(codes).size !== codes.length) {
      throw new Error('The approved assessment plan has no valid competency definitions.');
    }
    const panel = form.panel_principals.split(',').map(value => value.trim()).filter(Boolean);
    if (!panel.length || panel.length > 12 || panel.length !== new Set(panel).size) {
      throw new Error('The assigned interview panel must contain 1–12 distinct authorized members.');
    }
    if (form.interview_type === 'PANEL' && requireMeeting
        && (panel.length < 2 || panelOptionsStatus!=='VERIFIED'
          || panel.some(id=>id!==principalId
            && !panelOptions.some(option=>option.principal_id===id)))) {
      throw new Error('Select at least two current source-verified named interviewers. This panel cannot be booked from unverified identities.');
    }
    if (!form.starts_at || !form.ends_at) {
      throw new Error('Choose the interview start and end date before saving.');
    }
    if (requireMeeting && !form.location_reference.trim()) {
      throw new Error('A verified meeting reference or physical location is required before confirming the schedule.');
    }
    const start = new Date(form.starts_at);
    const end = new Date(form.ends_at);
    if (Number.isNaN(start.getTime()) || Number.isNaN(end.getTime()) || end <= start) {
      throw new Error('Choose a valid interview start and end.');
    }
    if (start <= new Date()) {
      throw new Error('Choose a future interview start time.');
    }
    return {
      interview_type: form.interview_type, channel: form.channel,
      location_reference: form.location_reference.trim(),
      // HTML datetime-local is wall-clock time without an offset. Date
      // interprets it in the current browser timezone; ISO serializes the
      // corresponding absolute instant to UTC for Pydantic and Mongo.
      starts_at: start.toISOString(), ends_at: end.toISOString(),
      panel_principal_ids: panel, competency_codes: codes,
      assessment_plan_id: currentPlan.plan_id,
      assessment_plan_fingerprint: currentPlan.rubric_fingerprint,
    };
  };

  const create = async event => {
    event.preventDefault();
    if (!allowed || busy) return;
    const generation = fence.current;
    setBusy(true);
    setMessage('');setCommandError(false);
    try {
      if (!commandKey.current) commandKey.current = crypto.randomUUID();
      const proposed = {
        requisition_id: candidate.requisition_id,
        expected_candidate_revision: candidate.revision,
        booking: booking(),
      };
      const saved = await hrService.createHiringInterviewSession(
        candidateId, proposed, tenantId, commandKey.current,
      );
      if (generation !== fence.current) return;
      if (!validReceipt(saved, tenantId, candidateId, saved?.interview_id)) {
        throw new Error('Interview creation receipt did not match this candidate.');
      }
      const proven = await hrService.getHiringInterviewSession(
        candidateId, saved.interview_id, tenantId,
      );
      if (generation !== fence.current) return;
      if (!validReceipt(proven, tenantId, candidateId, saved.interview_id)
          || proven.revision !== saved.revision || proven.status !== 'DRAFT') {
        throw new Error('Interview source readback did not verify the draft.');
      }
      // The exact candidate-bound GET above is the durable verification.
      // An eventually stale/temporarily unavailable list must not turn a
      // verified creation into a false "Save failed" result or invite replay.
      setRecords(previous => {
        const next = previous.filter(item => item.interview_id!==proven.interview_id);
        return [proven,...next];
      });
      setStatus('VERIFIED');
      setExpanded(false);
      // Put the next authorized transition directly in front of the worker
      // after independent exact-revision draft readback, never before it.
      setActiveId(saved.interview_id);
      setEditMode(false);
      setEditingDraft(false);
      setReason('');
      commandKey.current = null;
      setMessage('Interview draft created and verified in EOS.');
    } catch (error) {
      if (generation === fence.current) {
        setCommandError(true);
        setMessage(describeInterviewSchedulingFailure(error));
        saveActionRef.current?.scrollIntoView?.({block:'nearest',behavior:'instant'});
      }
    } finally {
      if (generation === fence.current) setBusy(false);
    }
  };

  const transition = async (record, target) => {
    if (busy || !reason.trim() || !validReceipt(record, tenantId, candidateId, record.interview_id)) {
      setMessage('Choose a current interview and enter an action reason.');
      return;
    }
    if (target==='SCHEDULED' && !(form.location_reference.trim() || record.booking?.location_reference)) {
      setMessage('Add an approved location or verified meeting reference before confirming a schedule. The unscheduled draft remains saved.');
      return;
    }
    const generation = fence.current;
    setBusy(true);
    setMessage('');setCommandError(false);
    try {
      if (!commandKey.current) commandKey.current = crypto.randomUUID();
      const shouldReplaceBooking = (target === 'SCHEDULED' && (
        editingDraft || editMode
        || (record.status==='DRAFT' && (
          record.booking?.location_reference !== form.location_reference.trim()
          || JSON.stringify(record.booking?.panel_principal_ids || []) !==
            JSON.stringify(form.panel_principals.split(',').map(id=>id.trim()).filter(Boolean))
        ))
      )) || (record.status !== 'DRAFT' && editMode && target === record.status);
      const payload = {
        expected_revision: record.revision, target_status: target,
        reason_code: reason.trim(),
        ...(shouldReplaceBooking ? {replacement_booking: booking(true)} : {}),
      };
      const saved = await hrService.transitionHiringInterviewSession(
        candidateId, record.interview_id, payload, tenantId, commandKey.current,
      );
      if (generation !== fence.current) return;
      const proven = await hrService.getHiringInterviewSession(
        candidateId, record.interview_id, tenantId,
      );
      if (generation !== fence.current) return;
      if (!validReceipt(proven, tenantId, candidateId, record.interview_id)
          || proven.revision !== saved?.revision || proven.status !== target) {
        throw new Error('Interview state readback did not verify the command.');
      }
      await reload();
      if (generation !== fence.current) return;
      setReason('');
      setActiveId('');
      setEditMode(false);
      setEditingDraft(false);
      commandKey.current = null;
      setMessage('Interview state verified by exact EOS readback. Invitation delivery remains separate.');
    } catch (error) {
      if (generation === fence.current) {
        setCommandError(true);
        setMessage(describeInterviewSchedulingFailure(error));
      }
    } finally {
      if (generation === fence.current) setBusy(false);
    }
  };


  const reconcileCandidateSource = async (record, diagnostic) => {
    if (busy || reconciliationBlocked || diagnostic?.downstream_evidence_exists || !allowed || candidate.revision !== 4
        || record.candidate_revision !== 3 || record.status !== 'SCHEDULED'
        || !reconciliationReason.trim() || reconciliationReason.trim().length < 12) {
      setReconciliationError(true);
      setReconciliationMessage('Reconciliation requires the current revision 4 candidate, the scheduled revision 3 interview and a reason of at least 12 characters.');
      return;
    }
    const generation = fence.current;
    setBusy(true);
    setReconciliationError(false);
    setReconciliationMessage('');
    setReconciliationDiagnostics(diagnostic || null);
    let commandAccepted = false;
    let readbackVerified = false;
    try {
      if (!reconciliationKey.current) reconciliationKey.current = crypto.randomUUID();
      const saved = await hrService.reconcileHiringInterviewCandidateSource(
        candidateId, record.interview_id, {
          expected_interview_revision: record.revision,
          expected_candidate_revision: candidate.revision,
          reason: reconciliationReason.trim(),
        }, tenantId, reconciliationKey.current,
      );
      commandAccepted = true;
      if (generation !== fence.current) return;
      const proven = await hrService.getHiringInterviewSession(
        candidateId, record.interview_id, tenantId,
      );
      if (generation !== fence.current) return;
      const readbackMismatches = [];
      if (!validReceipt(proven, tenantId, candidateId, record.interview_id)) readbackMismatches.push('INTERVIEW_RECEIPT_SCOPE_OR_SHAPE');
      if (proven?.candidate_revision !== candidate.revision) readbackMismatches.push('CANDIDATE_REVISION');
      if (proven?.revision !== record.revision + 1) readbackMismatches.push('INTERVIEW_REVISION');
      if (proven?.revision !== saved?.revision) readbackMismatches.push('COMMAND_RECEIPT_REVISION');
      if (proven?.status !== record.status) readbackMismatches.push('INTERVIEW_STATUS');
      if (proven?.requisition_id !== record.requisition_id) readbackMismatches.push('REQUISITION_BINDING');
      if (JSON.stringify(proven?.booking) !== JSON.stringify(record.booking)) readbackMismatches.push('APPOINTMENT_OR_PANEL_OR_PLAN');
      if (readbackMismatches.length) {
        const mismatch = new Error('Interview reconciliation readback did not match the required persisted source fields.');
        mismatch.code = 'INTERVIEW_RECONCILIATION_READBACK_MISMATCH';
        mismatch.readbackMismatches = readbackMismatches;
        throw mismatch;
      }
      readbackVerified = true;
      await reload();
      if (generation !== fence.current) return;
      setReconciliationReason('');
      setReconciliationMessage('');
      setReconciliationError(false);
      reconciliationKey.current = null;
      setMessage('Interview source reconciled and verified. The scheduled appointment, panel and approved assessment plan are unchanged.');
      setCommandError(false);
    } catch (error) {
      if (generation === fence.current) {
        const code = error?.response?.data?.detail;
        const messages = {
          INTERVIEW_RECONCILIATION_RECOVERY_AUDIT_REQUIRED: 'The approved applicant recovery audit could not be uniquely verified. No interview data was changed.',
          INTERVIEW_RECONCILIATION_RECOVERY_AUDIT_INVALID: 'The recovery audit or protected-profile custody does not match this candidate. No interview data was changed.',
          INTERVIEW_RECONCILIATION_PROFILE_CUSTODY_INVALID: 'The original or replacement profile custody failed verification. No interview data was changed.',
          INTERVIEW_RECONCILIATION_DOWNSTREAM_EVIDENCE_EXISTS: 'This interview already has scoring, recommendation, selection or panel-attendance evidence. It cannot be rebound automatically.',
          INTERVIEW_RECONCILIATION_CANDIDATE_NOT_CURRENT: 'The candidate is no longer at the expected INTERVIEW revision. Refresh the candidate source.',
          INTERVIEW_RECONCILIATION_SOURCE_NOT_ELIGIBLE: 'The interview is not in the expected scheduled revision 3 state. Refresh the interview source.',
          INTERVIEW_SESSION_STALE_REVISION: 'The interview changed in another session. Refresh before retrying.',
          INTERVIEW_RECONCILIATION_CREATOR_AUTHORITY_REQUIRED: 'Only the principal who created this interview is authorized to reconcile its candidate source.',
          INTERVIEW_RECONCILIATION_SOURCE_UNAVAILABLE: 'The interview source or recovery-audit store is temporarily unavailable. No successful reconciliation has been verified.',
          INTERVIEW_RECONCILIATION_SCHEDULED_SESSION_REQUIRED: 'The interview is no longer in the required scheduled state. Refresh its source before taking further action.',
          INTERVIEW_RECONCILIATION_SCOPE_MISMATCH: 'The interview, candidate or requisition source binding does not match. No automatic reconciliation was performed.',
          INTERVIEW_RECONCILIATION_CONCURRENT_CHANGE: 'Another operation changed this interview during reconciliation. Refresh the source before proceeding.',
          INTERVIEW_RECONCILIATION_WRITE_UNAVAILABLE: 'EOS could not persist the reconciliation transaction. Refresh the interview source before retrying.',
          INTERVIEW_RECONCILIATION_EVENT_CONFLICT: 'The reconciliation audit event conflicts with an existing command. Do not submit a new command; refresh and inspect the source.',
          INTERVIEW_RECONCILIATION_REASON_TOO_SHORT: 'Enter a reconciliation reason of at least 12 characters.',
        };
        setReconciliationError(true);
        if (!commandAccepted && code === 'INTERVIEW_RECONCILIATION_DOWNSTREAM_EVIDENCE_EXISTS') {
          setReconciliationBlocked(true);
          try {
            const diagnostics = await hrService.getHiringInterviewReconciliationDiagnostics(
              candidateId, record.interview_id, tenantId,
            );
            if (generation !== fence.current) return;
            setReconciliationDiagnostics(diagnostics);
            const blockers = diagnostics.blockers.map(item =>
              `${item.source}: ${item.count} record(s)`,
            ).join('; ');
            setReconciliationMessage(blockers
              ? `EOS preserved this interview and blocked automatic rebinding because it found: ${blockers}. Existing evidence must be reviewed through its governed workflow.`
              : 'EOS rejected automatic rebinding. The read-only diagnostic found no current blocker records; refresh the interview source and investigate the conflicting transaction.');
          } catch {
            if (generation !== fence.current) return;
            setReconciliationMessage('EOS blocked automatic rebinding because downstream evidence exists, but its read-only evidence detail could not be loaded. The interview and evidence remain unchanged; do not retry.');
          }
        } else if (commandAccepted && readbackVerified) {
          setReconciliationMessage('EOS persisted the reconciliation and the exact interview readback passed. The interview list refresh then failed; do not resubmit the command. Refresh the interview list and confirm the current revision and audit event.');
        } else if (commandAccepted) {
          const responseStatus = Number.isInteger(error?.response?.status) ? ` HTTP ${error.response.status}` : '';
          const readbackCode = typeof code === 'string' && /^[A-Z0-9_]{3,100}$/.test(code)
            ? code : (typeof error?.code === 'string' && /^[A-Z0-9_]{3,100}$/.test(error.code) ? error.code : '');
          const mismatchFields = Array.isArray(error?.readbackMismatches)
            ? error.readbackMismatches.filter(value => /^[A-Z0-9_]{3,80}$/.test(value)).join(', ') : '';
          const diagnostic = mismatchFields ? ` Mismatched fields: ${mismatchFields}.` : '';
          const sourceCode = readbackCode ? ` EOS/readback: ${readbackCode}.` : '';
          setReconciliationMessage(`EOS acknowledged the command, but persisted readback is not verified.${responseStatus}${sourceCode}${diagnostic} Do not retry or submit another command. Read the interview and reconciliation audit before proceeding.`);
        } else {
          const safeCode = typeof code === 'string' && /^[A-Z0-9_]{3,100}$/.test(code)
            ? ` (EOS: ${code})` : '';
          setReconciliationMessage((messages[code] || 'EOS rejected or could not complete the reconciliation. Refresh the interview source and inspect the EOS response before retrying.') + safeCode);
        }
      }
    } finally {
      if (generation === fence.current) setBusy(false);
    }
  };

  const nextActionRef = useRef(null);
  useEffect(() => {
    if (!activeId || status !== 'VERIFIED') return;
    nextActionRef.current?.focus({preventScroll:true});
    nextActionRef.current?.scrollIntoView?.({block:'nearest',behavior:'instant'});
  }, [activeId, status]);

  const schedulerHeaderRef = useRef(null);
  const startTimeRef = useRef(null);
  useEffect(() => {
    if (!expanded || status !== 'VERIFIED' || plans.length === 0) return;
    // Focus a real scheduling input, not a prerequisite card or static dossier.
    startTimeRef.current?.focus({preventScroll:true});
    schedulerHeaderRef.current?.scrollIntoView?.({block:'start',behavior:'instant'});
  }, [expanded, status, planStatus, plans.length]);

  const activePlan = plans.find(plan => plan.plan_id === form.assessment_plan_id);
  const currentlyConfigured = status === 'VERIFIED' && planStatus === 'VERIFIED' && plans.length > 0;
  const timeRangeValid = Boolean(form.starts_at && form.ends_at
    && !Number.isNaN(new Date(form.starts_at).getTime())
    && new Date(form.ends_at) > new Date(form.starts_at));
  const durationMinutes = timeRangeValid
    ? Math.round((new Date(form.ends_at) - new Date(form.starts_at)) / 60000) : 0;
  const interviewTimeReady = timeRangeValid && new Date(form.starts_at).getTime() > Date.now()
    && durationMinutes >= 1 && durationMinutes <= 480;

  const panelCount = form.panel_principals.split(',').map(value => value.trim()).filter(Boolean).length;
  const draftReady = currentlyConfigured && interviewTimeReady
    && Boolean(form.assessment_plan_id) && panelCount >= 1 && panelCount <= 12;
  const selectedPanelIds = form.panel_principals.split(',').map(id=>id.trim()).filter(Boolean);
  const panelReady = form.interview_type !== 'PANEL' || (
    panelOptionsStatus==='VERIFIED' && panelCount>=2 && panelCount<=12
    && selectedPanelIds.every(id=>id===principalId
      || panelOptions.some(item=>item.principal_id===id))
  );
  const readableReviewer = typeof reviewerName === 'string'
    && reviewerName.trim() && reviewerName !== 'HR Operator'
    ? reviewerName.trim() : 'Current authenticated reviewer';
  const interviewTypeDescriptions = {
    STRUCTURED: 'Structured interview · the verified role assessment guides the questions and scoring.',
    TECHNICAL: 'Technical assessment · use the approved role criteria; a work sample and its evidence remain separately governed.',
    PANEL: 'Panel interview · select at least two EOS-eligible named reviewers. Internal booking is not a calendar invitation: the current calendar worker creates organizer-only events, not attendee invites.',
  };

  const panelPicker = (
    form.interview_type === 'PANEL' &&
            <div className="wilsyInterviewNamedPicker" aria-label="Authorized interview panel" role="group">
              <strong>Choose interview panel members</strong>
              {panelOptionsStatus==='PENDING' && <p role="status">Verifying eligible reviewers…</p>}
              {panelOptionsStatus==='DENIED' && <p role="alert">
                This HR capacity cannot read eligible interviewers. Ask an authorized administrator
                to verify your role; the existing permissions have not been changed.
              </p>}
              {panelOptionsStatus==='BACKEND_UPDATE_REQUIRED' && <p role="alert">
                The running Python EOS server does not expose the current named-reviewer endpoint.
                Restart EOS on the synced revision; no interview was created.
              </p>}
              {panelOptionsStatus==='SOURCE_UNAVAILABLE' && <p role="alert">
                EOS cannot currently verify interviewer membership, HR authority or names.
                Review the People directory and IAM service health; booking remains disabled.
              </p>}
              {panelOptionsStatus==='SOURCE_MISMATCH' && <p role="alert">
                Interviewer source verification failed. Refresh the current candidate record.
              </p>}
              {panelOptionsStatus==='UNAVAILABLE' && <p role="alert">
                Interviewer lookup failed. Check your connection and retry; booking remains disabled.
              </p>}
              {['DENIED','BACKEND_UPDATE_REQUIRED','SOURCE_UNAVAILABLE','SOURCE_MISMATCH','UNAVAILABLE'].includes(panelOptionsStatus)
                && <button type="button" style={button}
                  onClick={()=>setPanelReloadEpoch(value=>value+1)}>
                  Retry interviewer verification
                </button>}
              {typeof onOpenWorkforce==='function' && <button type="button" style={button}
                onClick={onOpenWorkforce}>Open People workforce directory</button>}
              {['VERIFIED','PENDING_MORE'].includes(panelOptionsStatus) &&
                <>
                  {panelOptions.filter(option=>option.principal_id!==principalId)
                    .map(option=>{
                      const checked=selectedPanelIds.includes(option.principal_id);
                      return <label key={option.principal_id} className="wilsyInterviewReviewerChoice">
                        <input type="checkbox" checked={checked} disabled={busy}
                          onChange={event=>{
                            setForm(previous=>{
                              const current=previous.panel_principals.split(',')
                                .map(item=>item.trim()).filter(Boolean);
                              const next=event.target.checked
                                ? [...new Set([...current,option.principal_id])]
                                : current.filter(id=>id!==option.principal_id);
                              return {...previous,panel_principals:next.join(',')};
                            });
                            commandKey.current=null;
                          }}/>
                        <span>
                          {option.first_name} {option.last_name}
                          <small aria-hidden="true" style={{display:'block',fontSize:12,fontWeight:600,color:'#526780'}}>
                            {option.job_title || 'Authorized interviewer'}
                          </small>
                        </span>
                      </label>;
                    })}
                  {panelOptions.filter(option=>option.principal_id!==principalId).length===0 &&
                    <p role="status">No additional authorized, named reviewers on this verified page.
                      The current HR Manager cannot book a panel alone. Admit and authorize a second
                      contributor through the independent People and IAM workflows before retrying.
                    </p>}
                  {panelHasMore && <button type="button" disabled={panelOptionsStatus!=='VERIFIED'}
                    onClick={loadAdditionalReviewers} style={button}>Load more eligible reviewers</button>}
                  <p role="status">{panelCount} selected · Minimum 2, maximum 12</p>
                </>}
              {!panelReady && <p className="wilsyInterviewPanelPrerequisite">
                Panel scheduling requires two currently verified reviewers. You may save a draft now. Panel calendar invitations
                are not implemented by the current organizer-only event worker; never assume delivery.
              </p>}
            </div>
  );

  const formFields = (
    <div className="wilsyInterviewSections">
      <section className="wilsyInterviewStep" aria-label="Interview format and timing">
        <div className="wilsyInterviewStepHead">
          <span className="wilsyInterviewStepNumber">1</span>
          <div>
            <h4>Choose the interview time</h4>
            <p>Set an available future slot. The approved assessment is already linked.</p>
          </div>
        </div>
        <div className="wilsyInterviewTwoColumns">
          <div className="wilsyInterviewField">
            <label htmlFor="wilsy-interview-start">Start · {browserTimeZone}</label>
            <input id="wilsy-interview-start" ref={startTimeRef} required type="datetime-local" style={field}
              value={form.starts_at}
              onChange={e => {
                const start=e.target.value;
                setForm(v => {
                  const previousMinutes=v.starts_at&&v.ends_at
                    ? Math.round((new Date(v.ends_at)-new Date(v.starts_at))/60000) : 60;
                  const minutes=scheduleDurations.includes(previousMinutes)?previousMinutes:60;
                  return {...v,starts_at:start,ends_at:endForDuration(start,minutes)};
                });
                commandKey.current=null;
              }}/>
          </div>
          <div className="wilsyInterviewField">
            <label htmlFor="wilsy-interview-end">End · {browserTimeZone}</label>
            <input id="wilsy-interview-end" required type="datetime-local" style={field}
              value={form.ends_at}
              onChange={e => {setForm(v => ({...v,ends_at:e.target.value}));commandKey.current=null;}}/>
          </div>
        </div>
        <div className="wilsyInterviewDuration">
          <strong>Duration · end time updates automatically</strong>
          <div role="group" aria-label="Interview duration">
            {scheduleDurations.map(minutes=><button type="button" key={minutes}
              aria-pressed={durationMinutes===minutes}
              disabled={!form.starts_at || busy}
              onClick={()=>{
                setForm(v=>({...v,ends_at:endForDuration(v.starts_at,minutes)}));
                commandKey.current=null;
              }}>{minutes} min</button>)}
          </div>
        </div>
        <div className="wilsyInterviewAvailability" data-testid="interview-availability-boundary"
          role="status" aria-label="Interview availability verification">
          <strong>Availability boundary</strong>
          <span>EOS rechecks internal interviewer conflicts when you confirm the appointment.</span>
          <span>External free/busy is checked only for a tenant-authorized calendar connection; missing provider data is never treated as available.</span>
        </div>
        <div className="wilsyInterviewTwoColumns">
          <label className="wilsyInterviewField">Interview type
            <select className="wilsyInterviewCompactChoice" aria-label="Interview type" aria-describedby="wilsy-interview-type-guidance" style={interviewChoiceField} value={form.interview_type}
              onChange={e => {
                const kind=e.target.value;
                setForm(v=>({...v,interview_type:kind,
                  panel_principals:kind==='PANEL' ? v.panel_principals : principalId}));
                commandKey.current=null;
              }}>
              <option value="STRUCTURED">Structured interview</option>
              <option value="TECHNICAL">Technical assessment</option>
              <option value="PANEL">Panel interview</option>
            </select>
            <small id="wilsy-interview-type-guidance" className="wilsyInterviewChoiceHelp">
              {interviewTypeDescriptions[form.interview_type]}
            </small>
          </label>
          <label className="wilsyInterviewField">Format
            <select className="wilsyInterviewCompactChoice" aria-label="Format" style={interviewChoiceField} value={form.channel}
              onChange={e => {setForm(v=>({...v,channel:e.target.value}));commandKey.current=null;}}>
              <option value="VIDEO">Video</option>
              <option value="PHONE">Phone</option>
              <option value="ONSITE">On-site</option>
            </select>
          </label>
        </div>
      </section>
      <section className="wilsyInterviewStep" aria-label="Location and panel">
        <div className="wilsyInterviewStepHead">
          <span className="wilsyInterviewStepNumber">2</span>
          <div>
            <h4>Confirm meeting and interviewers</h4>
            <p>Record an approved meeting reference and the reviewers responsible.</p>
          </div>
        </div>
        <label className="wilsyInterviewField">
          {form.channel==='ONSITE' ? 'Interview location' :
            form.channel==='PHONE' ? 'Dial-in details' : 'Video meeting reference'}
          <span style={{fontSize:12,color:'#465a75',fontWeight:550,display:'block'}}>
            Optional while saving an unscheduled draft. Required before confirming the appointment.
            WILSY does not invent meeting links or send invitations.
          </span>
          <input maxLength={180} style={field} value={form.location_reference}
            onChange={e => {setForm(v=>({...v,location_reference:e.target.value}));commandKey.current=null;}}
            placeholder={form.channel==='ONSITE'?'Verified office or room'
              :form.channel==='PHONE'?'Approved dial-in reference':'Approved provider meeting reference (add before scheduling)'}/>
        </label>
        <div className="wilsyInterviewReviewer">
          <div>
            <strong>Assigned interviewer</strong>
            <p>EOS verifies interview authority independently of the displayed name.</p>
          </div>
          <span className="wilsyInterviewReviewerChip">{readableReviewer} · Current reviewer</span>
          {panelPicker}
          {form.interview_type !== 'PANEL' && <small>
            Single-interviewer draft. For a multi-person panel, change Interview type to Panel interview.
          </small>}
        </div>
      </section>
      <section className="wilsyInterviewStep wilsyInterviewSupport" aria-label="Assessment standard">
        <div className="wilsyInterviewStepHead">
          <span className="wilsyInterviewStepNumber">3</span>
          <div>
            <h4>Approved assessment</h4>
            <p>Locked EOS scoring standard · does not require re-preparation.</p>
          </div>
        </div>
        {plans.length===1
          ? <p className="wilsyInterviewApprovedPlan" role="status">
              Approved standard · Version {activePlan?.plan_version ?? plans[0].plan_version} · Source verified
            </p>
          : <label className="wilsyInterviewField">EOS-approved interview assessment plan *
          <select required style={field} value={form.assessment_plan_id}
            onChange={e=>{
              const approved=plans.find(plan=>plan.plan_id===e.target.value);
              setForm(v=>({...v,assessment_plan_id:approved?.plan_id||'',
                competency_codes:approved?.criteria?.map(c=>c.code).join(',')||''}));
              commandKey.current=null;
            }}>
            <option value="">Choose EOS-approved role standard</option>
            {plans.map(plan=><option key={plan.plan_id} value={plan.plan_id}>
              Approved standard · Version {plan.plan_version}
            </option>)}
          </select>
          {plans.length===0&&<small className="wilsyInterviewAlertText">
            The role needs a verified approved interview standard before booking. An authorized HR Director or the canonical WILSY Founder compensating reviewer must record that decision.
          </small>}
        </label>}
        {activePlan && <details className="wilsyInterviewCompetencies">
          <summary>View approved assessment competencies</summary>
          <div role="status">
          <strong>Assessment competencies</strong>
          <div className="wilsyInterviewTags">
            {activePlan.criteria?.map(item=><span key={item.code}>
              {item.code.replaceAll('_',' ').replace(/\b\w/g,character=>character.toUpperCase())}
            </span>)}
          </div>
          <small>These competencies come from the approved assessment and cannot be changed by this booking.</small>
          </div>
        </details>}
      </section>
    </div>
  );

  const openRecord = (record, reschedule = false) => {
    setActiveId(record.interview_id);
    setForm({
      interview_type: record.booking?.interview_type || 'STRUCTURED',
      assessment_plan_id: record.booking?.assessment_plan_id || '',
      channel: record.booking?.channel || 'VIDEO',
      location_reference: record.booking?.location_reference || '',
      starts_at: localDateTime(record.booking?.starts_at),
      ends_at: localDateTime(record.booking?.ends_at),
      panel_principals: Array.isArray(record.booking?.panel_principal_ids)
        ? record.booking.panel_principal_ids.join(',') : '',
      competency_codes: Array.isArray(record.booking?.competency_codes)
        ? record.booking.competency_codes.join(',') : '',
    });
    setEditMode(reschedule);
    setEditingDraft(false);
    setReason('');
    commandKey.current = null;
  };

  useEffect(() => {
    if (!initialInterviewId || initialInterviewOpenedRef.current || status !== 'VERIFIED') return;
    const target = records.find(record => record.interview_id === initialInterviewId
      && record.tenant_id === tenantId && record.candidate_id === candidateId);
    if (!target) {
      setMessage('The selected interview session is not present in the current tenant-scoped interview register.');
      return;
    }
    initialInterviewOpenedRef.current = true;
    setActiveId(target.interview_id);
    setForm({
      interview_type: target.booking?.interview_type || 'STRUCTURED',
      assessment_plan_id: target.booking?.assessment_plan_id || '',
      channel: target.booking?.channel || 'VIDEO',
      location_reference: target.booking?.location_reference || '',
      starts_at: localDateTime(target.booking?.starts_at),
      ends_at: localDateTime(target.booking?.ends_at),
      panel_principals: Array.isArray(target.booking?.panel_principal_ids)
        ? target.booking.panel_principal_ids.join(',') : '',
      competency_codes: Array.isArray(target.booking?.competency_codes)
        ? target.booking.competency_codes.join(',') : '',
    });
    setEditMode(false);
    setEditingDraft(false);
    setReason('');
    commandKey.current = null;
    // A review handoff is an execution task, not a request to open the
    // appointment composer. Keep the scheduler collapsed and focus the exact
    // source-verified session's lifecycle actions below.
    setExpanded(false);
  }, [initialInterviewId, records, status, tenantId, candidateId]);

  if (!allowed) return null;

  return (
    <section data-wilsy-interview-scheduler="true" aria-label="Interview operations"
      style={{gridColumn:'1 / -1',border:'1px solid #bfd0e2',borderRadius:10,
        padding:'8px 10px',background:'#f8fbff',display:'grid',gap:8,color:ink}}>
      <style>{`
        /* HR20: Strictly scoped scheduler; inherited brand gold must never affect task labels. */
        [data-wilsy-interview-scheduler] { color:#173451 !important; -webkit-text-fill-color:#173451 !important; }
        [data-wilsy-interview-scheduler] :is(label, label *, h3, h4, p, strong, small, summary) {
          color:#173451 !important; -webkit-text-fill-color:#173451 !important;
          text-transform:none !important; letter-spacing:normal !important; opacity:1 !important;
          text-shadow:none !important;
        }
        [data-wilsy-interview-scheduler] :is(input,select,textarea) {
          background:#fff !important; color:#173451 !important; -webkit-text-fill-color:#173451 !important;
          border:1px solid #91abc6 !important; opacity:1 !important; font-size:14px !important;
          letter-spacing:normal !important; min-width:0 !important; max-width:100% !important;
        }
        [data-wilsy-interview-scheduler] :is(input,select,textarea)::placeholder {
          color:#52657e !important; -webkit-text-fill-color:#52657e !important; opacity:1 !important;
        }
        [data-wilsy-interview-scheduler] button {
          -webkit-text-fill-color:inherit !important; letter-spacing:normal !important;
          text-transform:none !important; opacity:1;
        }
        /* Keep disabled actions legible; explain prerequisites instead of washing away text. */
        [data-wilsy-interview-scheduler] button:disabled {opacity:1 !important;cursor:not-allowed;
          background:#e2e8f0 !important;color:#334155 !important;
          -webkit-text-fill-color:#334155 !important;border-color:#94a3b8 !important;}
        [data-wilsy-interview-scheduler] .wilsyInterviewSave:disabled {
          background:#e2e8f0 !important;color:#334155 !important;
          -webkit-text-fill-color:#334155 !important;border:2px solid #94a3b8 !important;
        }
        [data-wilsy-interview-scheduler] .wilsyInterviewSave:not(:disabled) {
          background:#173c70 !important;color:#ffffff !important;
          -webkit-text-fill-color:#ffffff !important;border:2px solid #173c70 !important;
        }
        /* Explicit semantic text wins over the legacy global !important font rules. */
        [data-wilsy-interview-scheduler] [data-wilsy-status-family="success"] {
          color:var(--wilsy-status-success-text, #166534) !important;
          -webkit-text-fill-color:var(--wilsy-status-success-text, #166534) !important;
        }
        [data-wilsy-interview-scheduler] [data-wilsy-status-family="attention"] {
          color:var(--wilsy-status-attention-text, #92400e) !important;
          -webkit-text-fill-color:var(--wilsy-status-attention-text, #92400e) !important;
        }
        [data-wilsy-interview-scheduler] [data-wilsy-status-family="danger"] {
          color:var(--wilsy-status-danger-text, #991b1b) !important;
          -webkit-text-fill-color:var(--wilsy-status-danger-text, #991b1b) !important;
        }
        [data-wilsy-interview-scheduler] [data-wilsy-status-family="progress"] {
          color:var(--wilsy-status-progress-text, #6b21a8) !important;
          -webkit-text-fill-color:var(--wilsy-status-progress-text, #6b21a8) !important;
        }
        [data-wilsy-interview-scheduler] [data-wilsy-status-family="neutral"] {
          color:var(--wilsy-status-neutral-text, #334155) !important;
          -webkit-text-fill-color:var(--wilsy-status-neutral-text, #334155) !important;
        }
        /* Status colors must beat the legacy shell's blanket dark-text !important rules. */
        [data-wilsy-interview-scheduler] [data-wilsy-interview-invitation-tone="action-required"] strong,
        [data-wilsy-interview-scheduler] [data-wilsy-calendar-tone="pending"] strong,
        [data-wilsy-interview-scheduler] [data-wilsy-panel-attendance-tone="action-required"] strong {
          color:#713f12 !important;-webkit-text-fill-color:#713f12 !important;
        }
        [data-wilsy-interview-scheduler] [data-wilsy-interview-invitation-tone="exception"] strong,
        [data-wilsy-interview-scheduler] [data-wilsy-calendar-tone="exception"] strong,
        [data-wilsy-interview-scheduler] [data-wilsy-panel-attendance-tone="exception"] strong {
          color:#991b1b !important;-webkit-text-fill-color:#991b1b !important;
        }
        [data-wilsy-interview-scheduler] [data-wilsy-interview-invitation-tone="verified"] strong,
        [data-wilsy-interview-scheduler] [data-wilsy-calendar-tone="verified"] strong,
        [data-wilsy-interview-scheduler] [data-wilsy-panel-attendance-tone="verified"] strong {
          color:#14532d !important;-webkit-text-fill-color:#14532d !important;
        }
        /* The next action must remain amber despite the legacy global strong selector. */
        [data-wilsy-interview-scheduler] [data-wilsy-interview-next-action="required"] strong {
          color:#713f12 !important;-webkit-text-fill-color:#713f12 !important;
        }
        /* Scoped scheduling-action contrast: avoid the global brand text-color override. */
        [data-wilsy-interview-scheduler] button.wilsyInterviewScheduleAction:not(:disabled) {
          background:#174078 !important;color:#ffffff !important;
          -webkit-text-fill-color:#ffffff !important;
          border:2px solid #174078 !important;opacity:1 !important;
        }
        [data-wilsy-interview-scheduler] button.wilsyInterviewScheduleAction:disabled {
          background:#e2e8f0 !important;color:#334155 !important;
          -webkit-text-fill-color:#334155 !important;
          border:2px solid #94a3b8 !important;opacity:1 !important;
        }
        /* The scorecard action sits inside the shared People surface, whose
           legacy button text-fill rules can override the local inline style. */
        [data-wilsy-interview-scheduler] button.wilsyInterviewScorecardAction:not(:disabled),
        [data-wilsy-interview-scheduler] button.wilsyInterviewScorecardAction:not(:disabled) * {
          background:#174078 !important;
          color:#ffffff !important;
          -webkit-text-fill-color:#ffffff !important;
          text-shadow:none !important;
          border-color:#174078 !important;
          opacity:1 !important;
        }
        [data-wilsy-interview-scheduler] button.wilsyInterviewScorecardAction:not(:disabled):hover,
        [data-wilsy-interview-scheduler] button.wilsyInterviewScorecardAction:not(:disabled):hover * {
          background:#12345f !important;
          color:#ffffff !important;
          -webkit-text-fill-color:#ffffff !important;
          border-color:#12345f !important;
        }
        [data-wilsy-interview-scheduler] button.wilsyInterviewScorecardAction:not(:disabled):active,
        [data-wilsy-interview-scheduler] button.wilsyInterviewScorecardAction:not(:disabled):active * {
          background:#0e2d53 !important;
          color:#ffffff !important;
          -webkit-text-fill-color:#ffffff !important;
          border-color:#0e2d53 !important;
        }
        [data-wilsy-interview-scheduler] button.wilsyInterviewScorecardAction:focus-visible {
          outline:3px solid #2563eb !important;
          outline-offset:3px !important;
        }
        [data-wilsy-interview-scheduler] button.wilsyInterviewScorecardAction:disabled,
        [data-wilsy-interview-scheduler] button.wilsyInterviewScorecardAction:disabled * {
          background:#e2e8f0 !important;
          color:#334155 !important;
          -webkit-text-fill-color:#334155 !important;
          border:2px solid #94a3b8 !important;
          opacity:1 !important;
          cursor:not-allowed !important;
        }
        /* The audited source-reconciliation action must remain readable under legacy shell button overrides. */
        [data-wilsy-interview-scheduler] button.wilsyInterviewReconcileAction:not(:disabled) {
          background:#174078 !important;color:#ffffff !important;
          -webkit-text-fill-color:#ffffff !important;
          border:2px solid #174078 !important;opacity:1 !important;
        }
        [data-wilsy-interview-scheduler] button.wilsyInterviewReconcileAction:disabled {
          background:#e2e8f0 !important;color:#334155 !important;
          -webkit-text-fill-color:#334155 !important;
          border:2px solid #94a3b8 !important;opacity:1 !important;cursor:not-allowed !important;
        }
        [data-wilsy-interview-scheduler] button.wilsyInterviewReconcileAction:not(:disabled):hover {
          background:#12345f !important;color:#ffffff !important;
          -webkit-text-fill-color:#ffffff !important;border-color:#12345f !important;
        }
        [data-wilsy-interview-scheduler] button.wilsyInterviewReconcileAction:focus-visible {
          outline:3px solid #2563eb !important;outline-offset:3px !important;
        }
        [data-wilsy-interview-scheduler] button.wilsyInterviewNewCurrentAction:not(:disabled) {
          background:#174078 !important;color:#ffffff !important;
          -webkit-text-fill-color:#ffffff !important;
          border:2px solid #174078 !important;opacity:1 !important;
        }
        [data-wilsy-interview-scheduler] button.wilsyInterviewNewCurrentAction:not(:disabled):hover {
          background:#12345f !important;color:#ffffff !important;
          -webkit-text-fill-color:#ffffff !important;border-color:#12345f !important;
        }
        [data-wilsy-interview-scheduler] button.wilsyInterviewNewCurrentAction:focus-visible {
          outline:3px solid #2563eb !important;outline-offset:3px !important;
        }
        [data-wilsy-interview-scheduler] :is(button,input,select,summary):focus-visible {
          outline:3px solid #2563eb !important;outline-offset:2px !important;
        }
        .wilsyInterviewSections{display:grid;grid-template-columns:minmax(0,1fr);
          gap:12px;max-width:none;width:100%;margin:0;align-items:start;}
        .wilsyInterviewStep:nth-child(1),.wilsyInterviewStep:nth-child(2),
        .wilsyInterviewStep:nth-child(3){grid-column:1;grid-row:auto;}
        .wilsyInterviewSupport{border:1px solid #d7e0ed !important;
          background:#f8faff !important;gap:6px !important;}
        .wilsyInterviewApprovedPlan{font-size:13px;font-weight:750;color:#176047;
          -webkit-text-fill-color:#176047;margin:0;}
        .wilsyInterviewSupport .wilsyInterviewStepHead h4{font-size:14px !important;}
        .wilsyInterviewSupport .wilsyInterviewStepNumber{display:none;}
        .wilsyInterviewStep{border:1px solid #cfdaea;border-radius:10px;padding:13px;
          background:#fff;min-width:0;display:grid;gap:10px;}
        .wilsyInterviewStepHead{display:flex;align-items:center;gap:11px;}
        .wilsyInterviewStepHead h4{font-size:16px !important;font-weight:800 !important;margin:0;}
        .wilsyInterviewStepHead p{font-size:13px !important;color:#48617d !important;
          -webkit-text-fill-color:#48617d !important;margin:3px 0 0;}
        .wilsyInterviewStepNumber{display:grid;place-items:center;flex:0 0 32px;height:32px;
          border-radius:9px;background:#ede9fe !important;color:#5b21b6 !important;
          -webkit-text-fill-color:#5b21b6 !important;font-weight:800;font-size:14px;}
        [data-wilsy-interview-scheduler] select.wilsyInterviewCompactChoice {
          box-sizing:border-box !important;height:42px !important;min-height:42px !important;
          max-height:42px !important;padding:6px 10px !important;font-size:13px !important;
          font-weight:600 !important;line-height:1.25 !important;font-family:inherit !important;
          width:100% !important;border-radius:8px !important;letter-spacing:normal !important;
          vertical-align:middle !important;
        }
        .wilsyInterviewChoiceHelp {
          position:absolute !important;width:1px !important;height:1px !important;
          padding:0 !important;margin:-1px !important;overflow:hidden !important;
          clip:rect(0,0,0,0) !important;white-space:nowrap !important;border:0 !important;
        }
        .wilsyInterviewField{display:grid;gap:6px;min-width:0;font-size:13px !important;
          font-weight:750 !important;line-height:1.4;}
        .wilsyInterviewTwoColumns{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;}
        .wilsyInterviewDuration{display:grid;gap:8px;}
        .wilsyInterviewDuration>strong{font-size:13px !important;}
        .wilsyInterviewDuration>div{display:flex;gap:8px;flex-wrap:wrap;}
        .wilsyInterviewDuration button{min-height:42px;padding:6px 12px;border:1px solid #a7bad4;
          background:#fff;color:#173c70;font-size:13px;border-radius:8px;font-weight:750;}
        .wilsyInterviewDuration button[aria-pressed=true]{background:#ede9fe !important;
          color:#5b21b6 !important;-webkit-text-fill-color:#5b21b6 !important;border-color:#8b5cf6 !important;}
        .wilsyInterviewAvailability{display:grid;gap:3px;padding:8px 10px;border-left:3px solid #a16207;
          background:#fffbeb;color:#713f12 !important;-webkit-text-fill-color:#713f12 !important;
          font-size:12px;line-height:1.4;}
        .wilsyInterviewAvailability strong{color:#713f12 !important;-webkit-text-fill-color:#713f12 !important;font-size:13px;}
        .wilsyInterviewCompetencies{background:#f5f3ff;border:1px solid #d8b4fe;
          border-radius:9px;padding:12px;display:grid;gap:8px;}
        .wilsyInterviewTags{display:flex;gap:6px;flex-wrap:wrap;}
        .wilsyInterviewTags span{padding:5px 9px;border-radius:999px;background:#fff;color:#5b21b6 !important;
          -webkit-text-fill-color:#5b21b6 !important;border:1px solid #c4b5fd;font-size:12px;font-weight:700;}
        .wilsyInterviewCompetencies small{font-size:12px;}
        .wilsyInterviewAlertText{background:#fff4e5;border-left:3px solid #92400e;
          padding:8px 10px;font-weight:700 !important;}
        .wilsyInterviewReviewer{border:1px solid #e0e6f2;border-radius:10px;
          background:#f8faff;padding:12px;display:grid;gap:10px;}
        .wilsyInterviewReviewer>div>p{font-size:13px !important;margin:4px 0 0;}
        .wilsyInterviewNamedPicker{display:grid;gap:9px;padding:12px;
          background:#fff;border:1px solid #c7d7e8;border-radius:9px;}
        .wilsyInterviewReviewerChoice{display:flex !important;align-items:center;
          gap:10px;font-size:14px !important;font-weight:650 !important;}
        .wilsyInterviewReviewerChoice input{width:18px !important;height:18px !important;
          flex:0 0 18px;min-height:18px !important;}
        .wilsyInterviewPanelPrerequisite{padding:10px 12px;background:#fff4e5;
          border:1px solid #c78b35;border-radius:8px;color:#673b0c !important;
          -webkit-text-fill-color:#673b0c !important;font-size:13px;font-weight:650;}
        .wilsyInterviewReviewerChip{justify-self:start;border-radius:999px;padding:5px 10px;
          background:#ede9fe;color:#5b21b6 !important;-webkit-text-fill-color:#5b21b6 !important;
          font-size:12px;font-weight:750;}
        .wilsyInterviewAdvanced{border-top:1px solid #dce3ef;padding-top:9px;}
        .wilsyInterviewAdvanced summary{cursor:pointer;font-weight:700;font-size:13px;}
        .wilsyInterviewAdvanced label{margin-top:10px;}
        .wilsyInterviewAdvanced small{display:block;margin-top:7px;font-size:12px;}
        .wilsyInterviewHeader{background:linear-gradient(90deg,#f5f3ff,#f8fbff 68%);
          padding:13px 15px;border-radius:10px;border:1px solid #ddd6fe;}
        .wilsyInterviewContext{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px;font-size:12px;
          color:#405975 !important;-webkit-text-fill-color:#405975 !important;}
        .wilsyInterviewContext span{padding:4px 8px;border:1px solid #cbd8e8;border-radius:999px;
          background:#fff;color:#405975 !important;-webkit-text-fill-color:#405975 !important;}
        .wilsyInterviewContext strong{color:#173451 !important;-webkit-text-fill-color:#173451 !important;}
        .wilsyInterviewDraftSummary{display:grid;gap:9px;padding:8px 0 0;
          border-top:1px solid #d7dee8;border-bottom:1px solid #d7dee8;
          color:#173451 !important;-webkit-text-fill-color:#173451 !important;
          font-size:13px;line-height:1.45;}
        .wilsyInterviewDraftSummaryHead{display:flex;align-items:center;justify-content:space-between;
          gap:8px;flex-wrap:wrap;color:#173451 !important;-webkit-text-fill-color:#173451 !important;}
        .wilsyInterviewDraftSummaryHead [data-wilsy-status-family="verified"]{
          color:#166534 !important;-webkit-text-fill-color:#166534 !important;}
        .wilsyInterviewDraftSummaryHead span{font-weight:750;color:#166534 !important;
          -webkit-text-fill-color:#166534 !important;}
        .wilsyInterviewDraftSummaryHead [data-wilsy-status-family="attention"]{
          color:#92400e !important;-webkit-text-fill-color:#92400e !important;}
        .wilsyInterviewDraftSummaryHead [data-wilsy-status-family="success"],
        .wilsyInterviewDraftFacts strong[data-wilsy-status-family="success"]{
          color:#166534 !important;-webkit-text-fill-color:#166534 !important;}
        .wilsyInterviewDraftSummaryHead [data-wilsy-status-family="danger"],
        .wilsyInterviewDraftFacts strong[data-wilsy-status-family="danger"]{
          color:#991b1b !important;-webkit-text-fill-color:#991b1b !important;}
        .wilsyInterviewDraftSummaryHead button.wilsyInterviewDraftEdit{min-height:42px !important;padding:9px 14px;border:1px solid #b0c5dc;
          border-radius:8px;background:#fff;color:#173c70 !important;
          -webkit-text-fill-color:#173c70 !important;font-size:13px;font-weight:750;cursor:pointer;}
        .wilsyInterviewAppointmentHero{display:grid;grid-template-columns:84px minmax(0,1fr);
          align-items:center;gap:18px;padding:3px 0 7px;}
        .wilsyInterviewCalendarTile{width:84px;min-height:84px;box-sizing:border-box;
          overflow:hidden;border:1px solid #b8c9dc;border-radius:12px;background:#f1f5f9;
          color:#173451 !important;-webkit-text-fill-color:#173451 !important;
          display:grid;grid-template-rows:28px 1fr 25px;text-align:center;}
        .wilsyInterviewCalendarMonth{display:grid;place-items:center;background:#1f477e;
          color:#fff !important;-webkit-text-fill-color:#fff !important;font-size:13px;font-weight:750;}
        .wilsyInterviewCalendarDay{display:grid;place-items:center;color:#173451 !important;
          -webkit-text-fill-color:#173451 !important;font-size:30px;line-height:1;font-weight:800;}
        .wilsyInterviewCalendarWeekday{display:grid;place-items:center;color:#405975 !important;
          -webkit-text-fill-color:#405975 !important;font-size:12px;font-weight:650;}
        .wilsyInterviewAppointmentMain{display:grid;gap:4px;min-width:0;}
        .wilsyInterviewAppointmentTime{color:#173c70 !important;-webkit-text-fill-color:#173c70 !important;
          font-size:28px;line-height:1.15;font-weight:800;letter-spacing:.01em;}
        .wilsyInterviewAppointmentMeta{color:#52657d !important;-webkit-text-fill-color:#52657d !important;
          font-size:15px;font-weight:650;}
        .wilsyInterviewAppointmentLocation{color:#173451 !important;-webkit-text-fill-color:#173451 !important;
          font-size:15px;font-weight:650;overflow-wrap:anywhere;}
        .wilsyInterviewDraftFacts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));
          gap:0 28px;padding:0 0 4px;color:#36566f !important;
          -webkit-text-fill-color:#36566f !important;}
        .wilsyInterviewDraftFacts div{display:grid;gap:3px;padding:9px 0;border-bottom:1px solid #e2e8f0;min-width:0;}
        .wilsyInterviewDraftFacts div:nth-last-child(-n+2){border-bottom:0;}
        .wilsyInterviewDraftFacts span{color:#64748b !important;-webkit-text-fill-color:#64748b !important;font-size:12px;}
        .wilsyInterviewDraftFacts strong{color:#173451 !important;-webkit-text-fill-color:#173451 !important;font-size:14px;overflow-wrap:anywhere;}
        .wilsyInterviewDraftFacts strong[data-wilsy-status-family="attention"]{color:#92400e !important;-webkit-text-fill-color:#92400e !important;}
        [data-wilsy-interview-scheduler] [data-testid="interview-schedule-prerequisites"]{
          padding:0 !important;border:0 !important;background:transparent !important;}
        .wilsyInterviewSubmit{max-width:none;width:100%;margin:0;
          display:flex;align-items:center;gap:12px;flex-wrap:wrap;justify-content:space-between;
          position:sticky;bottom:61px;z-index:6;background:#fff;border:1px solid #bacce0;
          border-radius:10px;padding:12px;box-shadow:0 4px 18px rgba(16,39,68,.12);}
        .wilsyInterviewSubmit button{min-height:44px !important;}
        @media(max-width:940px){
          .wilsyInterviewSections{grid-template-columns:minmax(0,1fr);}
          .wilsyInterviewStep:nth-child(1),.wilsyInterviewStep:nth-child(2),
          .wilsyInterviewStep:nth-child(3){grid-column:1;grid-row:auto;}
        }
        @media(max-width:680px){.wilsyInterviewTwoColumns{grid-template-columns:minmax(0,1fr);}
          .wilsyInterviewStep{padding:12px;}.wilsyInterviewSubmit{align-items:stretch;}
          .wilsyInterviewAppointmentHero{grid-template-columns:76px minmax(0,1fr);gap:12px;}
          .wilsyInterviewCalendarTile{width:76px;min-height:80px;grid-template-rows:26px 1fr 23px;}
          .wilsyInterviewAppointmentTime{font-size:22px;}
          .wilsyInterviewAppointmentMeta,.wilsyInterviewAppointmentLocation{font-size:13px;}
          .wilsyInterviewDraftFacts{grid-template-columns:minmax(0,1fr);gap:0;}
          .wilsyInterviewDraftFacts div:nth-last-child(-n+2){border-bottom:1px solid #e2e8f0;}
          .wilsyInterviewDraftFacts div:last-child{border-bottom:0;}}
      `}</style>
      {(expanded || records.length === 0 || status !== 'VERIFIED') &&
      <div ref={schedulerHeaderRef} className="wilsyInterviewHeader" style={{scrollMarginTop:132,display:'flex',alignItems:'center',justifyContent:'space-between',gap:12,flexWrap:'wrap'}}>
        <div>
          <h3 style={{fontSize:17,fontWeight:800,color:ink}}>
              {expanded && records.length===0 ? 'Schedule interview' : 'Interview sessions'}
          </h3>
          <p style={{fontSize:13,color:'#4a6078'}}>
            {expanded && records.length===0
              ? 'Candidate and role are source-bound below. Set a future slot, then save an unscheduled draft.'
              : 'Inspect existing bookings and take the next authorized action.'}
          </p>
            <div className="wilsyInterviewContext" data-testid="interview-scheduling-context">
              <span><strong>Candidate</strong> {candidateId}</span>
              <span><strong>Approved role</strong> {roleTitle || 'Approved role (source label unavailable)'}</span>
              {departmentName && <span><strong>Department</strong> {departmentName}</span>}
            </div>
        </div>
        <div style={{display:'flex',gap:8,flexWrap:'wrap'}}>
          <button type="button" style={button} disabled={busy || status !== 'VERIFIED' || planStatus !== 'VERIFIED'}
            onClick={() => {setExpanded(v=>!v);setEditMode(false);setActiveId('');commandKey.current=null;}}>
            {expanded ? 'Close scheduler' : 'Create interview'}
          </button>
          <button type="button" style={button} disabled={busy}
            onClick={() => {setStatus('PENDING');reload().catch(()=>{setStatus('UNAVAILABLE');setMessage('Interview read unavailable.');});}}>
            Refresh interviews
          </button>
        </div>
      </div>}
      {status === 'PENDING' && <p role="status">Checking interview register…</p>}
      {status === 'DENIED' && <p role="alert" style={{color:'#991b1b'}}>Interview access denied.</p>}
      {status === 'UNAVAILABLE' && <p role="alert" data-testid="interview-register-source-unavailable" style={{color:'#991b1b'}}>Interview source unavailable. {sessionDiagnostic}</p>}
      {message && !(commandError && expanded && currentlyConfigured) &&
        ((message==='Interview draft verified in EOS.'
          || message==='Interview draft created and verified in EOS.') && !commandError
          ? <div role="status" aria-label="Interview draft saved successfully"
              data-testid="interview-draft-saved"
              style={{display:'flex',alignItems:'center',gap:8,flexWrap:'wrap',
                color:'#166534',WebkitTextFillColor:'#166534',fontSize:13,lineHeight:1.45}}>
              <strong style={{fontSize:14,lineHeight:1.35}}>✓ Appointment saved and verified</strong>
              <span data-wilsy-status-family="attention" style={{color:'#92400e',WebkitTextFillColor:'#92400e',fontWeight:650}}>
                Not yet scheduled · calendar invitation and candidate attendance remain separate.
              </span>
            </div>
          : <p role={commandError?'alert':'status'}
              style={{padding:'10px 12px',borderRadius:8,fontSize:13,
                letterSpacing:'normal',textTransform:'none',lineHeight:1.5,
                background:commandError?'#fef2f2':'#f1f5f9',
                border:commandError?'2px solid #b91c1c':'1px solid #94a3b8',
                fontWeight:commandError?700:550,
                color:commandError?'#991b1b':'#1e293b',
                WebkitTextFillColor:commandError?'#991b1b':'#1e293b'}}>{message}</p>)}
      {planStatus === 'PENDING' && <p role="status">Checking approved interview plan…</p>}
      {planStatus === 'DENIED' && <p role="alert" style={{color:'#991b1b'}}>{planMessage}</p>}
      {planStatus === 'UNAVAILABLE' && <p role="alert" data-testid="interview-plan-source-unavailable" style={{color:'#991b1b'}}>{planMessage} <span data-testid="interview-plan-source-diagnostic">{planDiagnostic}</span></p>}
      {expanded && status === 'VERIFIED' && planStatus === 'VERIFIED' && plans.length===0 &&
        <div role="region" aria-label="Interview booking prerequisite" style={{maxWidth:780,width:'100%',margin:'0 auto',display:'grid',gap:12,padding:'20px',background:'#f5f3ff',border:'1px solid #c4b5fd',borderRadius:12}}>
          <strong style={{color:'#4c1d95',fontSize:16}}>Approve the interview standard before scheduling</strong>
          <p style={{color:'#334155',fontSize:13,margin:0}}>This role has no approved scoring plan yet. Prepare the role-specific criteria and obtain an authorized EOS approval, then return to book the candidate. No interview has been created.</p>
          {typeof onOpenStandards==='function' && <button type="button" onClick={onOpenStandards}
            style={{...button,background:'#ede9fe',color:'#4c1d95',WebkitTextFillColor:'#4c1d95',border:'1px solid #8b5cf6',justifySelf:'start',minHeight:44}}>Prepare interview standards</button>}
        </div>}
      {expanded && status === 'VERIFIED' && planStatus === 'VERIFIED' && plans.length>0 && <form onSubmit={create} style={{display:'grid',gap:12}}>
        {formFields}
        <div ref={saveActionRef} className="wilsyInterviewSubmit" role="group" aria-label="Interview draft save and feedback">
          {commandError && <div role="alert" aria-live="assertive" data-testid="interview-save-error"
            style={{width:'100%',border:'2px solid #b91c1c',background:'#fff1f2',
              color:'#7f1d1d',WebkitTextFillColor:'#7f1d1d',padding:'12px 14px',
              fontWeight:700,borderRadius:8}}>
            <strong>Interview not verified</strong>
            <p style={{margin:'5px 0 0',fontWeight:550}}>{message}</p>
          </div>}
          <p style={{fontSize:13,color:'#173451',margin:0,maxWidth:530,fontWeight:650}}>
            {busy ? 'EOS is verifying the draft…'
              : !interviewTimeReady ? 'Select a future interview start and a valid end time (maximum 8 hours). The draft will not be saved until the slot is valid.'
              : !panelReady ? 'Save the panel draft now. Scheduling still requires two authorized interviewers and a real meeting reference.'
              : 'Save an EOS draft now. Meeting-provider details, invitations and candidate confirmation are separate verified actions.'}
          </p>
          <button type="submit" className="wilsyInterviewSave" disabled={busy || status !== 'VERIFIED' || !draftReady}
            style={{...button,background:'#173c70',color:'#fff',justifySelf:'start'}}>
            {busy ? 'Saving…' : 'Save interview draft'}
          </button>
        </div>
      </form>}
       {status === 'VERIFIED' && planStatus === 'VERIFIED' && records.length === 0 && plans.length > 0 && !expanded &&
        <p role="status" style={{fontSize:13,color:'#5b21b6',fontWeight:700}}>No interview is booked yet. Save the first governed draft using the scheduler.</p>}
      {status === 'VERIFIED' && records.map(record => {
        const pair = tones[record.status] || ['#e2e8f0','#334155'];
        const savedBooking = record.booking || {};
        const hasAppointment = Boolean(savedBooking.starts_at && savedBooking.ends_at);
        const savedDuration = appointmentDuration(savedBooking);
        const savedTimeZone = appointmentTimeZone(savedBooking);
        const savedCalendar = formatAppointmentCalendar(savedBooking.starts_at, savedTimeZone);
        const endCalendar = formatAppointmentCalendar(savedBooking.ends_at, savedTimeZone);
        const savedTimeZoneLabel = timeZoneDisplay(new Date(savedBooking.starts_at), savedTimeZone);
        const appointmentStatusFamily = ['SCHEDULED','CONFIRMED','IN_PROGRESS','COMPLETED'].includes(record.status)
          ? 'success' : ['CANCELLED','NO_SHOW'].includes(record.status) ? 'danger' : 'attention';
        const editingThisDraft = activeId === record.interview_id && editingDraft;
        const appointmentVerb = record.status==='DRAFT' ? 'saved'
          : '';
        const savedPlan = plans.find(plan => plan.plan_id === savedBooking.assessment_plan_id);
        const savedPanelNames = Array.isArray(savedBooking.panel_principal_ids)
          ? savedBooking.panel_principal_ids.map(id => {
            if (id === principalId) return readableReviewer;
            const option = panelOptions.find(item => item.principal_id === id);
            return option ? `${option.first_name} ${option.last_name}` : 'Authorized interviewer';
          }) : [];
        const needsLocation = record.status==='DRAFT'
          && !(form.location_reference.trim() || savedBooking.location_reference?.trim());
        const needsReason = record.status==='DRAFT' && !reason.trim();
        const needsPanel = record.status==='DRAFT' && !panelReady;
        const needsTime = record.status==='DRAFT'
          && !(sourceWindowReady(savedBooking) || (editingDraft && interviewTimeReady));
        const candidateSourceMismatch = record.candidate_revision !== candidate.revision;
        const recordDiagnostics = reconciliationDiagnosticsByInterview[record.interview_id];
        const downstreamEvidence = recordDiagnostics?.downstream_evidence_exists === true;
        const diagnosticsPending = candidateSourceMismatch
          && !Object.prototype.hasOwnProperty.call(reconciliationDiagnosticsByInterview, record.interview_id);
        const diagnosticsUnavailable = candidateSourceMismatch && recordDiagnostics === null;
        const reconciliationEligible = candidateSourceMismatch
          && candidate.revision === 4 && record.candidate_revision === 3
          && record.status === 'SCHEDULED'
          && recordDiagnostics?.automatic_reconciliation_allowed === true;
        const scheduleReady = !needsLocation && !needsReason && !needsPanel && !needsTime;

        const choices = {
          DRAFT:['SCHEDULED','CANCELLED'],
          SCHEDULED:['CONFIRMED','NO_SHOW','CANCELLED'],
          CONFIRMED:['IN_PROGRESS','NO_SHOW','CANCELLED'],
          IN_PROGRESS:['COMPLETED','CANCELLED'],
        }[record.status] || [];
        const actionChoices = editingDraft ? ['SCHEDULED','CANCELLED']
          : editMode ? [record.status] : choices;
        return <article key={record.interview_id}
          style={{border:'1px solid #cedbe9',padding:'9px 11px',borderRadius:8,background:'#fff'}}>
          <div style={{display:'flex',justifyContent:'space-between',gap:8,flexWrap:'wrap'}}>
            <div style={{display:'grid',gap:4}}>
              {!hasAppointment && <strong style={{fontSize:13,color:ink}}>
                {interviewTypeLabels[savedBooking.interview_type] || 'Interview'}
              </strong>}

              <details style={{fontSize:12,color:'var(--wilsy-status-neutral-text, #334155)',WebkitTextFillColor:'var(--wilsy-status-neutral-text, #334155)'}}>
                 <summary style={{cursor:'pointer',fontWeight:650}}>EOS source reference and revision</summary>
                 <small data-wilsy-status-family="neutral" style={{fontSize:12,color:'var(--wilsy-status-neutral-text, #334155)',WebkitTextFillColor:'var(--wilsy-status-neutral-text, #334155)'}}>Ref {record.interview_id} · Revision {record.revision}</small>
               </details>
            </div>
            {!hasAppointment && <div style={{display:'flex',alignItems:'center',gap:7,flexWrap:'wrap'}}>
              <span data-wilsy-status-family={record.status==='DRAFT' ? 'attention' : 'neutral'}
                style={{background:pair[0],color:pair[1],WebkitTextFillColor:pair[1],
                border:'1px solid '+pair[1],padding:'5px 9px',borderRadius:7,
                fontWeight:750,fontSize:12,height:'fit-content'}}>
                {statusLabels[record.status] || 'Status unavailable'}
              </span>
              
            </div>}
          </div>
          {choices.length > 0 && !candidateSourceMismatch && <div style={{marginTop:10,display:'flex',gap:8,flexWrap:'wrap'}}>
            <button type="button" style={button} disabled={busy}
              aria-expanded={activeId===record.interview_id}
              aria-controls={'interview-actions-'+record.interview_id}
              onClick={() => {if (activeId===record.interview_id) {
                setActiveId('');setEditMode(false);setEditingDraft(false);setReason('');commandKey.current=null;
              } else openRecord(record);}}>
              {activeId===record.interview_id?'Close interview actions':record.status==='DRAFT'?'Schedule interview':'Manage interview'}
            </button>
          </div>}
          {hasAppointment && <div className="wilsyInterviewDraftSummary"
            data-testid="draft-appointment-summary" aria-label="Saved appointment summary">
            <div className="wilsyInterviewDraftSummaryHead">
              <strong>{interviewTypeLabels[savedBooking.interview_type] || 'Interview'}</strong>
              {appointmentVerb && <strong data-wilsy-status-family="verified">✓ Appointment {appointmentVerb} and verified</strong>}
              <span data-wilsy-status-family={appointmentStatusFamily}>{statusLabels[record.status]}</span>
              {record.status==='DRAFT' && !editingThisDraft && principalId===record.created_by_principal_id && <button type="button" className="wilsyInterviewDraftEdit" aria-label="Edit draft"
                disabled={busy} onClick={()=>{openRecord(record);setEditingDraft(true);setEditMode(true);commandKey.current=null;startTimeRef.current?.focus?.();}}>Edit draft</button>}
              {!candidateSourceMismatch && ['SCHEDULED','CONFIRMED'].includes(record.status) && principalId===record.created_by_principal_id && <button disabled={busy} type="button" className="wilsyInterviewDraftEdit" aria-label="Reschedule interview"
                onClick={()=>openRecord(record,true)}>Reschedule</button>}
            </div>
            <div className="wilsyInterviewAppointmentHero">
              <div className="wilsyInterviewCalendarTile" data-testid="appointment-calendar-tile"
                aria-label={`${savedCalendar.weekday}, ${savedCalendar.month} ${savedCalendar.day}`}>
                <span className="wilsyInterviewCalendarMonth">{savedCalendar.month}</span>
                <strong className="wilsyInterviewCalendarDay">{savedCalendar.day}</strong>
                <span className="wilsyInterviewCalendarWeekday">{savedCalendar.weekday}</span>
              </div>
              <div className="wilsyInterviewAppointmentMain">
                <strong className="wilsyInterviewAppointmentTime" data-testid="appointment-time">
                  {formatAppointmentClock(savedBooking.starts_at, savedTimeZone)} – {formatAppointmentClock(savedBooking.ends_at, savedTimeZone)}
                  {savedCalendar.day!==endCalendar.day&&<small style={{fontSize:13}}> · {endCalendar.weekday}, {endCalendar.day} {endCalendar.month}</small>}
                </strong>
                <span className="wilsyInterviewAppointmentMeta" data-testid="appointment-timezone">
                  {savedDuration ? `${savedDuration} minutes` : 'Duration unavailable'} · {savedTimeZoneLabel}
                </span>
                <span className="wilsyInterviewAppointmentLocation" data-testid="appointment-location">
                  {savedBooking.location_reference || 'Meeting reference not provided'} · {channelLabels[savedBooking.channel] || 'Format unavailable'}
                </span>
              </div>
            </div>
            <div className="wilsyInterviewDraftFacts">
              <div><span>Interviewers</span><strong>{savedPanelNames.length ? savedPanelNames.join(', ') : 'Unavailable'}</strong></div>
              <div><span>Assessment standard</span><strong data-wilsy-status-family={savedPlan?'success':'attention'}>{savedPlan ? `Approved · Version ${savedPlan.plan_version}` : 'Source readback required'}</strong></div>
            </div>
            {editingThisDraft && <span data-wilsy-status-family="attention">Unsaved draft changes remain local until confirmation.</span>}
          </div>}

          {candidateSourceMismatch && <section data-testid="interview-candidate-source-reconciliation"
            role="region" aria-label={downstreamEvidence ? 'Review historical interview evidence' : 'Reconcile interview with current candidate'}
            style={{marginTop:10,display:'grid',gap:6,padding:0,border:0,
              borderRadius:0,background:'transparent'}}>
            <strong style={{fontSize:14,color:'var(--wilsy-status-attention-text)',
              WebkitTextFillColor:'var(--wilsy-status-attention-text)'}}>
              {downstreamEvidence ? 'Historical interview evidence requires review' : 'Candidate source revision requires reconciliation'}
            </strong>
            <p style={{margin:0,fontSize:13,lineHeight:1.45,
              color:'var(--wilsy-status-neutral-text)',
              WebkitTextFillColor:'var(--wilsy-status-neutral-text)'}}>
              This interview references candidate revision {record.candidate_revision}; the current candidate is revision {candidate.revision}.
              The appointment is preserved. Interview actions and invitation processing remain blocked until EOS verifies the approved recovery audit and records the new source binding.
            </p>
            {downstreamEvidence ? <>
              <p role="status" data-wilsy-reconciliation-outcome="blocked"
                style={{margin:0,fontSize:12,color:'var(--wilsy-status-danger-text)',WebkitTextFillColor:'var(--wilsy-status-danger-text)',fontWeight:700}}>
                Historical evidence exists — this interview cannot be rebound.
              </p>
              {recordDiagnostics.attendance_records?.length > 0 && <div data-testid="historical-panel-attendance-review"
                style={{display:'grid',gap:5,padding:'8px 10px',border:'1px solid #cbd5e1',borderRadius:7,background:'#f8fafc'}}>
                <strong style={{fontSize:13,color:'var(--wilsy-status-neutral-text)',WebkitTextFillColor:'var(--wilsy-status-neutral-text)'}}>Panel attendance · read-only historical evidence</strong>
                {recordDiagnostics.attendance_records.map(attendance => {
                  const reviewer = attendance.reviewer_principal_id === principalId
                    ? readableReviewer
                    : panelOptions.find(option => option.principal_id === attendance.reviewer_principal_id);
                  const reviewerLabel = reviewer && typeof reviewer === 'object'
                    ? `${reviewer.first_name} ${reviewer.last_name}`
                    : (typeof reviewer === 'string' ? reviewer : 'Source-bound panel reviewer');
                  return <div key={`${attendance.reviewer_principal_id}-${attendance.recorded_at}`} data-testid="historical-panel-attendance-record"
                    style={{fontSize:12,color:'var(--wilsy-status-neutral-text)',WebkitTextFillColor:'var(--wilsy-status-neutral-text)'}}>
                    Reviewer: {reviewerLabel} · Status: <span data-wilsy-status-family={attendance.status === 'CONFIRMED' ? 'success' : 'neutral'}
                      style={{color:attendance.status === 'CONFIRMED' ? 'var(--wilsy-status-success-text)' : 'var(--wilsy-status-neutral-text)',WebkitTextFillColor:attendance.status === 'CONFIRMED' ? 'var(--wilsy-status-success-text)' : 'var(--wilsy-status-neutral-text)',fontWeight:attendance.status === 'CONFIRMED' ? 700 : 400}}>{attendance.status}</span> · Interview revision {attendance.interview_revision} · Recorded {new Date(attendance.recorded_at).toLocaleString()}
                  </div>;
                })}
              </div>}
              <p style={{margin:0,fontSize:12,color:'var(--wilsy-status-neutral-text)',WebkitTextFillColor:'var(--wilsy-status-neutral-text)'}}>
                The historical booking, attendance and other evidence remain unchanged. Create a separate interview to assess candidate revision {candidate.revision}.
              </p>
              <details data-testid="new-interview-reason" style={{fontSize:12,color:'var(--wilsy-status-neutral-text)',WebkitTextFillColor:'var(--wilsy-status-neutral-text)'}}>
                <summary style={{cursor:'pointer',fontWeight:650}}>Why a new interview is required</summary>
                <p style={{margin:'5px 0 0',lineHeight:1.45}}>
                  The existing interview is retained unchanged because confirmed panel-attendance evidence is recorded against its historical interview revision and candidate revision 3. Following the approved candidate profile recovery to revision 4, a new interview is required to assess the current candidate record. This new interview must be independently created, approved and bound to candidate revision 4. No historical attendance, booking, scorecard or decision evidence may be transferred or represented as evidence for the new interview.
                </p>
              </details>
              <button type="button" className="wilsyInterviewNewCurrentAction" style={{...button,background:'#174078',color:'#fff',WebkitTextFillColor:'#fff'}} disabled={busy}
                onClick={() => {setExpanded(true);setActiveId('');setEditMode(false);setEditingDraft(false);setReason('');setReconciliationReason('');setForm(current => ({...initialForm,panel_principals:principalId || '',assessment_plan_id:current.assessment_plan_id,competency_codes:current.competency_codes}));}}>
                Create new interview for current candidate
              </button>
            </> : diagnosticsPending ? <p role="status" style={{margin:0,fontSize:12,color:'var(--wilsy-status-progress-text)',WebkitTextFillColor:'var(--wilsy-status-progress-text)'}}>
              Reviewing historical interview evidence before offering the next action…
            </p> : diagnosticsUnavailable ? <p role="alert" style={{margin:0,fontSize:12,color:'var(--wilsy-status-danger-text)',WebkitTextFillColor:'var(--wilsy-status-danger-text)'}}>
              Historical evidence review is unavailable. No reconciliation or new interview action is enabled until EOS readback is restored.
            </p> : reconciliationEligible ? <>
              <label style={{display:'grid',gap:5,fontSize:13,fontWeight:700,color:ink}}>
                Reason for reconciling this interview *
                <textarea rows={3} maxLength={1000} required value={reconciliationReason}
                  onChange={event=>{setReconciliationReason(event.target.value);setReconciliationError(false);reconciliationKey.current=null;}}
                  style={{...field,minHeight:82,resize:'vertical'}}
                  placeholder="Explain why this scheduled interview must follow the approved candidate profile recovery."/>
              </label>
              <button type="button" className="wilsyInterviewReconcileAction"
                style={{...button,justifySelf:'start',background:'#174078',color:'#fff',WebkitTextFillColor:'#fff'}}
                disabled={busy||reconciliationBlocked||reconciliationReason.trim().length<12}
                onClick={()=>void reconcileCandidateSource(record, recordDiagnostics)}>
                {busy?'Reconciling…':'Reconcile interview with current candidate'}
              </button>
            </> : <p role="status" style={{margin:0,fontSize:12,color:'var(--wilsy-status-danger-text)',WebkitTextFillColor:'var(--wilsy-status-danger-text)'}}>
              This source mismatch is outside the verified revision 3 → 4 recovery path. Do not reschedule or continue the interview.
            </p>}
            {reconciliationMessage && (reconciliationError ?
              <div role="alert" aria-live="assertive" data-wilsy-reconciliation-outcome="blocked"
                style={{display:'flex',alignItems:'flex-start',gap:9,marginTop:2,padding:'11px 13px',
                  border:'1px solid var(--wilsy-status-danger-text)',borderLeft:'4px solid var(--wilsy-status-danger-text)',borderRadius:8,
                  background:'var(--wilsy-surface-danger-subtle, #fff1f2)',color:'var(--wilsy-status-danger-text)',WebkitTextFillColor:'var(--wilsy-status-danger-text)',
                  fontSize:13,lineHeight:1.5,fontWeight:650}}>
                <span aria-hidden="true" style={{display:'inline-flex',alignItems:'center',justifyContent:'center',
                  flex:'0 0 20px',width:20,height:20,borderRadius:'50%',background:'#9a3412',
                  color:'#ffffff',WebkitTextFillColor:'#ffffff',fontWeight:800,fontSize:13}}>!</span>
                <span style={{display:'grid',gap:2,minWidth:0}}>
                  <strong style={{fontSize:13,color:'var(--wilsy-status-danger-text)',WebkitTextFillColor:'var(--wilsy-status-danger-text)'}}>
                    Automatic reconciliation blocked
                  </strong>
                  <span style={{fontWeight:600}}>{reconciliationMessage}</span>
                  {reconciliationDiagnostics && <span style={{display:'grid',gap:3,marginTop:4}}>
                    <span>Candidate: {reconciliationDiagnostics.candidate_stage}, revision {reconciliationDiagnostics.candidate_revision}.</span>
                    <span>Interview: revision {reconciliationDiagnostics.interview_revision}, bound to candidate revision {reconciliationDiagnostics.interview_candidate_revision}.</span>
                    {reconciliationDiagnostics.blockers.map(item=><span key={item.source}>• {item.source}: {item.count} record(s){item.candidate_revision ? `, candidate revision ${item.candidate_revision}` : ''}{item.interview_revision ? `, interview revision ${item.interview_revision}` : ''}{item.status ? ` · ${item.status}` : ''}</span>)}
                  </span>}
                </span>
              </div> :
              <p role="status" data-wilsy-reconciliation-outcome="success"
                style={{margin:0,padding:'9px 12px',border:'1px solid #86b99a',borderLeft:'4px solid #187044',
                  borderRadius:7,background:'#effaf3',fontSize:12,lineHeight:1.45,fontWeight:650,
                  color:'#14532d',WebkitTextFillColor:'#14532d'}}>
                {reconciliationMessage}
              </p>)}
          </section>}
          {activeId === record.interview_id && !candidateSourceMismatch && <section id={'interview-actions-'+record.interview_id}
            role="region" aria-label={record.status==='DRAFT' ? 'Confirm interview schedule' : 'Conduct and assess interview'}
            data-testid="interview-inline-actions"
            style={{marginTop:10,display:'grid',gap:12,padding:'14px 16px',
              border:'2px solid #8aa7cb',borderRadius:10,background:'#f8fbff'}}>
            <div style={{display:'grid',gap:4}}>
              <h4 style={{margin:0,fontSize:16,fontWeight:800,color:'#142b49',
                WebkitTextFillColor:'#142b49'}}>
                {record.status==='DRAFT' ? 'Confirm interview schedule' : 'Conduct and assess interview'}
              </h4>
              <p data-testid="interview-contextual-next-action"
                style={{margin:0,fontSize:13,lineHeight:1.4,color:'#334155',WebkitTextFillColor:'#334155'}}>
                {editingDraft ? 'Editing the saved draft — review changes before confirming.'
                  : editMode ? 'Reschedule — record the verified change.'
                  : record.status==='SCHEDULED' ? 'Scheduled — confirm arrangements.'
                  : record.status==='CONFIRMED' ? 'Confirmed — start when the interview begins.'
                  : record.status==='IN_PROGRESS' ? 'In progress — record the outcome.'
                  : record.status==='DRAFT' ? 'Draft — confirm the appointment details.'
                  : 'Choose an interview action.'}
              </p>
            </div>
            {record.status==='DRAFT' && editingDraft && form.interview_type==='PANEL' && panelPicker}
            {record.status==='DRAFT' && (!savedBooking.location_reference || editingDraft) &&
              <label className="wilsyInterviewField" id="wilsy-interview-location-help">Add meeting location or provider reference to schedule
                <span style={{display:'block',fontSize:12,color:'#405975'}}>
                  Your draft is safely stored. Enter a real office/room for an in-person interview,
                  or a provider-issued meeting reference for video/phone. This is required before scheduling.
                </span>
                <input ref={scheduleLocationRef} maxLength={180} style={field}
                  aria-label="Meeting location or provider reference" value={form.location_reference}
                  aria-describedby="wilsy-interview-location-help"
                  onChange={e=>{setForm(v=>({...v,location_reference:e.target.value}));commandKey.current=null;}}
                  placeholder="Approved location or provider meeting reference"/>
              </label>}
            <label style={{fontSize:14,fontWeight:750,color:ink}}>
              Reason for this interview action *
              <input ref={nextActionRef} required maxLength={120} style={field}
                aria-label="Action reason"
                placeholder={record.status==='DRAFT'
                  ? 'Why is this interview ready to schedule?'
                  : editMode ? 'Why is the interview being rescheduled?'
                  : 'Describe the verified reason for this action'}
                value={reason}
                onChange={e => {setReason(e.target.value);commandKey.current=null;}}/>
            </label>
            {(record.status==='SCHEDULED'||record.status==='CONFIRMED') &&
              <label style={{display:'flex',alignItems:'center',gap:7,fontSize:12,color:ink}}>
                <input type="checkbox" checked={editMode}
                  onChange={e=>{setEditMode(e.target.checked);commandKey.current=null;}}/>
                Reschedule this interview
              </label>}
            {editingDraft && formFields}
            {editMode && !editingDraft && formFields}
            {record.status==='DRAFT' && !scheduleReady &&
              <div id="wilsy-interview-schedule-disabled-help" role="status" aria-label="Scheduling prerequisites" data-testid="interview-schedule-prerequisites"
                style={{display:'grid',gap:4,fontSize:13,lineHeight:1.45,
                  color:'#92400e',WebkitTextFillColor:'#92400e'}}>
                <strong style={{fontSize:13}}>Outstanding scheduling confirmation</strong>
                {needsLocation && <span>Enter an approved physical location or genuine provider meeting reference.</span>}
                {needsReason && <span>Enter a truthful reason for confirming this appointment.</span>}
                {needsPanel && <span>Verify at least two authorized named interviewers for this panel.</span>}
                {needsTime && <span>Review the future date, time and permitted duration.</span>}
                {needsLocation && <button type="button" style={{...button,justifySelf:'start',
                  borderColor:'#a16207',color:'#713f12'}}
                  onClick={()=>scheduleLocationRef.current?.focus()}>
                  Enter meeting details
                </button>}
              </div>}
            {record.status==='DRAFT' && scheduleReady &&
              <p role="status" style={{margin:0,fontSize:13,fontWeight:700,color:'#166534'}}>
                Scheduling details are complete. Confirm only if the arrangements have been verified.
              </p>}
            <div style={{display:'flex',gap:8,flexWrap:'wrap'}}>
              {actionChoices.map(next =>
                <button key={next} type="button"
                  className={next==='SCHEDULED' ? 'wilsyInterviewScheduleAction' : undefined}
                  style={next==='CANCELLED'
                    ? {...button,borderColor:'#b91c1c',color:'#991b1b',
                        WebkitTextFillColor:'#991b1b'}
                    : {...button,...(next==='SCHEDULED' && scheduleReady
                      ? {background:'#174078',color:'#fff',WebkitTextFillColor:'#fff'}
                      : {})}}
                  disabled={busy || !reason.trim() || (next==='SCHEDULED' && !scheduleReady)}
                  aria-describedby={next==='SCHEDULED' && !scheduleReady
                    ? 'wilsy-interview-schedule-disabled-help' : undefined}
                  onClick={()=>transition(record,next)}>
                   {next === 'CANCELLED' ? (record.status==='DRAFT' ? 'Cancel draft' : 'Cancel interview')
                     : editingDraft ? 'Confirm interview schedule'
                     : editMode ? 'Save reschedule'
                     : next === 'SCHEDULED' ? 'Confirm interview schedule'
                    : next === 'CONFIRMED' ? 'Record internal confirmation'
                    : next === 'IN_PROGRESS' ? 'Start interview'
                    : next.replaceAll('_',' ')}
                </button>)}
            </div>
          </section>}
          {record.status === 'SCHEDULED' && !candidateSourceMismatch &&
            <HrInterviewInvitationStatus key={'invitation:'+record.interview_id+':'+record.revision}
              tenantId={tenantId} candidateId={candidateId}
              principalId={principalId} scopeKey={scopeKey} interview={record}/>}
          {!candidateSourceMismatch && record.status==='IN_PROGRESS' && record.booking?.panel_principal_ids?.includes(principalId)
            && typeof onRecordScorecard==='function' &&
            <button type="button" className="wilsyInterviewScorecardAction" onClick={onRecordScorecard}
              style={{...button,marginTop:10,background:'#174078',
                color:'#fff',WebkitTextFillColor:'#fff'}}>
              Open interview scorecard
            </button>}
          {!candidateSourceMismatch && ['SCHEDULED','CONFIRMED','IN_PROGRESS','COMPLETED','CANCELLED'].includes(record.status) &&
            <details data-testid="interview-calendar-support" style={{marginTop:12,
              background:'#f8fafc',border:'1px solid #cbd5e1',borderRadius:9,
              padding:'10px 12px',color:'#334155'}}>
              <summary style={{cursor:'pointer',fontWeight:700,fontSize:13}}>
                Calendar provider synchronization · secondary verification
              </summary>
              <HrInterviewCalendarStatus key={'calendar:'+record.interview_id+':'+record.revision}
                tenantId={tenantId} candidateId={candidateId} scopeKey={scopeKey}
                principalId={principalId} interview={record}/>
            </details>}
          {!candidateSourceMismatch && record.booking?.panel_principal_ids?.includes(principalId)
            && ['SCHEDULED','CONFIRMED','IN_PROGRESS'].includes(record.status) &&
            <details data-testid="interview-panel-support" style={{marginTop:10,
              background:'#f8fafc',border:'1px solid #cbd5e1',borderRadius:9,
              padding:'10px 12px',color:'#334155'}}>
              <summary style={{cursor:'pointer',fontWeight:700,fontSize:13}}>
                My panel participation · respond as an assigned interviewer
              </summary>
              <HrInterviewPanelAttendance key={record.interview_id+':'+record.revision}
                tenantId={tenantId} candidateId={candidateId} principalId={principalId}
                scopeKey={scopeKey} interview={record}/>
            </details>}

        </article>;
      })}
      {status === 'VERIFIED' && records.length > 0 && !expanded &&
        <details data-testid="interview-secondary-tools" style={{marginTop:2,
          border:'1px solid #d1deeb',background:'#fff',borderRadius:8,
          padding:'7px 10px',fontSize:12}}>
          <summary style={{cursor:'pointer',color:'#173451',
            WebkitTextFillColor:'#173451',fontWeight:700}}>
            Other interview tools · Create or refresh sessions
          </summary>
          <div style={{display:'flex',gap:8,flexWrap:'wrap',marginTop:10}}>
            <button type="button" style={button} disabled={busy || planStatus !== 'VERIFIED'}
              onClick={() => {setExpanded(true);setEditMode(false);setActiveId('');
                commandKey.current=null;}}>
              Create interview
            </button>
            <button type="button" style={button} disabled={busy}
              onClick={() => {setStatus('PENDING');
                reload().catch(()=>{setStatus('UNAVAILABLE');setMessage('Interview read unavailable.');});}}>
              Refresh interviews
            </button>
          </div>
        </details>}
      <details style={{fontSize:12}}>
        <summary style={{cursor:'pointer',fontWeight:650,color:'#334155'}}>Interview evidence guidance</summary>
        <div aria-label="Independent interview evidence boundaries" style={{display:'flex',gap:9,flexWrap:'wrap',alignItems:'center',fontSize:12,marginTop:8}}>
        <span data-wilsy-status-family="attention" style={{fontWeight:650,color:'var(--wilsy-status-attention-text, #92400e)',WebkitTextFillColor:'var(--wilsy-status-attention-text, #92400e)'}}>
          Scheduling does not verify invitation delivery.
        </span>
        <span data-wilsy-status-family="neutral" style={{color:'var(--wilsy-status-neutral-text, #334155)',WebkitTextFillColor:'var(--wilsy-status-neutral-text, #334155)'}}>
          Interview scoring, selection, offer approval and employment require separate governed decisions.
        </span>
        </div>
      </details>
    </section>
  );
}

/* ARTIFACT: client/src/components/hr/HrInterviewOperationsWorkspace.jsx
 * VERSION: v1.68.0-SCORECARD-ACTION-UX-CONTRAST
 * AUTHORITY BOUNDARY: Client commands are independently reauthorized by EOS.
 * TENANT POSTURE: Authenticated exact-tenant scope and candidate readback.
 * FAIL-CLOSED POSTURE: No fake candidates, invitations, attendance or selection.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
