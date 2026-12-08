# WILSY OS — Sovereign Semantic Status & Colour Mandate

TITLE: WILSY OS Sovereign Semantic Status & Colour Mandate
VERSION: v1.0.0-STATUS-TEXT-FIRST-20261208
AUTHORITY: Wilsy OS Core Governance
EPITOME: Make source-truth status legible at a glance, through accessible text colour, concise next action and unambiguous separation of verified, pending, failed and neutral states without gratuitous status banners.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/docs/governance/WILSY-OS-SEMANTIC-STATUS-COLOUR-MANDATE.md
COLLABORATION / OWNERSHIP: All EOS-backed business modules, shared frontend primitives, CSS tokens, source projections, test owners and release certifiers.
CERTIFICATION / UPDATE DATE: 2026-12-08
CHANGELOG: v1.0.0-STATUS-TEXT-FIRST-20261208 establishes compulsory status text first, semantic colour mapping, distinct source-truth/readiness/transport states, compact action-focused layout, component/testing criteria and an interview invitation reference case.
COMPLIANCE: AGENTS.md §16E and §17; WCAG 2.2 AA, including SC 1.4.3, 1.4.11, 1.4.1, 2.4.7 and 4.1.3; POPIA §19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Fail closed; UI may display only independently source-verified business states; never infer approval from successful network fetch.
TENANT BOUNDARY: Source truth, revisions, permissions, error handling and copy remain exact-tenant and authorized.
AUTHORITY BOUNDARY: Colour and UX cannot grant privileges, fabricate consent, approve enrollment or substitute for a governed EOS command.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS is the only financial execution authority.

STATUS: MANDATORY — READ TOGETHER WITH ROOT AGENTS.md BEFORE ANY UI CHANGE.
SCOPE: All production and proposed WILSY OS clients, modules, workspaces, dialogs, tables, timelines, forms, notifications, navigation, data visualizations, email previews and mobile/edge interfaces, including shared components.
PRECEDENCE: This contract specializes—not overrides—AGENTS.md §16E. Where contracts disagree, use the stricter fail-closed interpretation and raise the conflict before claiming certification.

## 1. Immutable rule: status is a source-backed sentence, not a container

A user must immediately distinguish WHAT SUCCEEDED, WHAT IS WAITING, WHAT FAILED, and WHAT TO DO NEXT by the **actual high-contrast foreground colour and short visible wording of each discrete state**. Text, icon, and colour must tell the same story, but colour alone must never carry meaning. Place status directly beside the object or action it describes. Do not force a user to read a paragraph, expand an accordion or scan a large amber/green banner to find the blocker.

**Default rendering: inline status text, a terse reason, then the primary authorized action.** Reserve bordered/filled alerts only for exceptional destructive, time-critical or cross-workflow messages that would otherwise be missed. Routine pending work is NOT an alert banner, warning box or giant card. A neutral panel is acceptable as a structural work surface but must not impersonate semantic state.

The actual text, not only a border, icon, badge background or parent card, MUST use the corresponding semantic foreground token. Avoid gold/bronze low-contrast text, low opacity, barely visible gray, all-caps status paragraphs and muted text for important instructions.

## 2. Canonical semantic status contract

| Family | Foreground meaning | Examples | Required UX | Prohibited claims |
| --- | --- | --- | --- | --- |
| VERIFIED / SUCCESS | Accessible GREEN foreground | Independently approved, persisted, delivered, completed | "Consent verified" / "Delivered"; show what exactly is verified | HTTP 200, render success or existence must never mean business approved |
| PENDING / ATTENTION / ACTION REQUIRED | Accessible AMBER foreground | Consent missing, review due, invitation not queued, expired upcoming task | "Candidate consent required" and exact next actor/action | Pending must not be green; pending is not an error by default |
| BLOCKED / FAILED / DENIED / SOURCE UNAVAILABLE | Accessible RED foreground | IAM 403, source 503, invalid approval, failed delivery | Short error, next safe recovery or unavailable action | Do not silently turn failure into pending or imply an action is available |
| IN PROGRESS / PROCESSING | Accessible BLUE or PURPLE foreground | Queued, dispatch in flight, synchronizing, external delivery unverified | Show exact stage, current worker/source state and what is NOT yet proven | Queued is not sent; provider accepted is not delivered |
| NEUTRAL / INFORMATION | High-contrast neutral foreground | Dates, interview type, IDs, source reference, descriptive text | Readable muted/neutral text, not semantic success/failure | Identifiers must not be marked "verified" without verification |
| MIXED | Separate semantic foreground for EACH claim | Interview scheduled (verified) while consent missing (pending) | Independent inline GREEN and AMBER phrases at their relevant action points | Never make the whole component green because one sub-step succeeded |

Mapping is **semantic, not keyword-triggered**. The same word can have different meaning depending on the real EOS status and workflow. Avoid replacing class names by string matching; make the view-model derive explicit semantic status from canonical source enums, source freshness and validated errors. Decorative shell colors do not overrule this contract.

Use centrally named tokens (for example `--wilsy-status-success-text`, `--wilsy-status-attention-text`, `--wilsy-status-danger-text`, `--wilsy-status-progress-text`, `--wilsy-status-neutral-text`) with light/dark high-contrast variants. Do not hardcode one-off hex values inside each workflow. Existing established tokens may be reused if their measured contrast and semantic names comply. No global blind find/replace. Contrast tests must evaluate the **computed foreground/background pairing** in each supported theme and state.

## 3. Verification and authority boundaries

1. A source fetch completing successfully is NOT evidence that the business action succeeded. Keep `source_available`, `authorization`, `business_state`, `provider_transport`, and `receipt` independent.
2. Only exact-current, authorized EOS records and their auditable readback can render business success. Stale, unknown and missing data must be shown as not verified, never as green.
3. For cross-tenant, unauthorized or revoked context, fail closed and do not reveal another tenant or candidate. Red denied/unavailable state does not expose protected details.
4. A successful schedule is independent from invitation consent, queueing, dispatch, delivery, RSVP and hiring decision; those stages are NEVER collapsed into a single green "ready".
5. An action that cannot run must remain disabled with one nearby concise reason and a route to the authorized actor/action, where one truly exists. Never simulate completion to eliminate a warning.
6. Date/amount/role/status labels are high-contrast and never made low opacity to create hierarchy at the cost of readability.

## 4. Layout and copy requirements

- **First viewport is for work.** Primary user objective, current state and next authorized action precede historical evidence or explanatory copy.
- A routine state should be 1 short line. A short reason or actor-specific next action may use 1 more. Do not repeat the same missing-state statement in a badge, banner, paragraph and accordion.
- Use status words in plain language, e.g. **"Consent needed — candidate must opt in"**, not vague **"Invitation · see live source status"** or **"Not queued"** without why.
- Display the exact next actor, e.g. "Candidate: open My interviews and opt in"; do not present HR with a consent action they cannot perform.
- Expandable source references, revisions, audit proof, provider correlation and policy context are secondary detail; collapse them by default, while keeping state and action visible.
- Use consistent compact line height, visible focus, minimum target sizes where applicable, high contrast and no status-heavy empty areas.
- Toasts and alerts are exceptional feedback, not the permanent primary status surface. A transient toast cannot be the only place to discover a failed command.

## 5. Mandatory interview invitation reference behavior

For the screenshot case, render alongside the scheduled interview:

**GREEN** "Scheduled in EOS" — only if authoritative current booking readback confirms it.

**AMBER** "Candidate consent required" and "Candidate: open My interviews and opt in." These must be visible directly in the invitation task row, not hidden inside a shaded callout. "Queue invitation" remains unavailable and states why.

When consent enrollment and current interview revision are independently verified: **GREEN** "Contact consent verified"; enable the HR queue action only if the readiness endpoint authorizes it.

After the queue command: **BLUE/PURPLE** "Queued — dispatch not yet verified"; SES provider acceptance is a separate transport stage. On independently verified recipient delivery, **GREEN** "Delivered"; candidate RSVP remains a separate pending or terminal status.

When IAM denies, the source is unavailable, or delivery fails: **RED** "Access denied", "Invitation source unavailable" or "Delivery failed"; give a safe next action without inventing a successful queue or receipt.

This example is a canonical semantic test case, not a claim that the current live Senior Architect candidate has enrolled, consented or received an invitation.

## 6. Certification is mandatory, not cosmetic

Every changed state-bearing component MUST have (or add) automated test coverage for:
1. Independently verified green status and exact-scoped successful readback.
2. Pending amber with the responsible actor and available next action.
3. Denied, failed or unavailable red, including safe disabled-action explanation.
4. Queued/in-flight blue or purple without false delivered/complete wording.
5. Mixed green + amber in a single work surface without status inheritance.
6. Absent/stale/revoked/tenant-mismatched sources failing closed.
7. Text visibility and copy without relying on a badge fill, enclosing banner or color alone.
8. Computed text/background contrast: WCAG 2.2 AA, normally >=4.5:1 for normal text and >=3:1 for large text; nontext UI and focus indicators >=3:1 where applicable, across light/dark modes and interactive states.
9. Keyboard navigation, visible focus, screen-reader state and live-region behavior where appropriate.
10. Exact-head unit, UI, build and authenticated browser evidence for affected workflows. A screenshot from an earlier commit is not certification of a later head.

A test must assert actual source-to-view mapping, not only static class names; visual acceptance must inspect actual computed colors and readability. Tests must not weaken established authority gates or turn provider mocks into live evidence. Record unavailable checks as **NOT RUN**, not **PASS**.

## 7. Change-control and auditability

Before changing any status UI: discover its producer, canonical enum, source projection, current revision, IAM boundaries and all consumers; map separately the success/pending/progress/failure states; reuse a shared semantic presentation helper/token; test caller and cross-module regressions; then certify exact head.

Reviewers MUST reject changes that (a) use the wrong status family, (b) put routine state in a warning banner as a substitute for readable text, (c) obscure real actionable work behind static explanations, (d) fabricate provider/consent/authority evidence, (e) use unreadable gold/low-opacity foregrounds, or (f) omit the required test matrix.

This mandate defines the release acceptance standard; merely committing this document does NOT change any currently rendered component or claim full platform compliance.

---

ARTIFACT: docs/governance/WILSY-OS-SEMANTIC-STATUS-COLOUR-MANDATE.md
VERSION: v1.0.0-STATUS-TEXT-FIRST-20261208
AUTHORITY BOUNDARY: No UI color or copy can authorize candidate action or supersede EOS governance.
TENANT POSTURE: Exact tenant, principal, source revision and enrolled candidate isolation.
FAIL-CLOSED POSTURE: Missing/stale/denied evidence is never shown as verified.
FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
END OF WILSY OS SOVEREIGN ARTIFACT
