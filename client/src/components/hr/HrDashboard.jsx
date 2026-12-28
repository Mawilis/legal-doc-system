/**
 * CHANGELOG: v4.86.0-INDEPENDENT-OFFER-DECISION-UX separates explicit approve/reject choices, binds mandatory reason guidance to the displayed offer revision, and clarifies EOS authority and cancellation semantics without changing decision authority.
 * CHANGELOG: v4.85.1-CHANGELOG-NEWLINE-REPAIR places the current artifact version in the first contiguous sovereign header changelog block inspected by repository integrity; no HR workflow, tenant authority, or candidate lifecycle behavior changes.
 * CHANGELOG: v4.85.0-OFFER-SUBMISSION-NEXT-OWNER-GUIDANCE adds an always-visible, role-aware next-step instruction to submitted offer records, distinguishing preparer handoff from independent checker action without implying notifications or approval.
 * CHANGELOG: v4.84.0-OFFER-SUBMISSION-READINESS-UX replaces the bare offer-submit prompt with a readable, revision-bound explanation of EOS revalidation, independent approval and the actions submission does not perform.
 * CHANGELOG: v4.85.0-PAGE-HEADER-EYEBROW-TOKEN records the existing shared inverse-surface PageHeader token integration in the contiguous header changelog; no HR authority, tenant scope or candidate lifecycle behavior changes.
 * TENANT POSTURE: Every HR read and command is bound to the exact authenticated tenant, principal and current session; mismatched or stale scope fails closed.
 * TENANT BOUNDARY: Exact tenant scope, membership and entitlements remain server-governed.
 * AUTHORITY BOUNDARY: No new IAM, admission, session or business execution authority is created.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS remains exclusive.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
 * SECURITY / PRIVACY POSTURE: Authenticated exact-tenant projections, bounded role-visible fields and fail-closed EOS authority; no candidate PII or invented admission.
 * CHANGELOG: v4.85.0-PAGE-HEADER-EYEBROW-TOKEN applies the shared muted inverse eyebrow token to the People lifecycle label. forwards the verified approval context to the candidate transition, derives Selected-stage evidence from the immutable EOS selection receipt, and removes duplicate upload requirements.
 * CHANGELOG: v4.85.0-PAGE-HEADER-EYEBROW-TOKEN hides Selected from generic candidate actions, carries only the exact EOS approval receipt from the interview workspace, and disables submission unless candidate revision and immutable panel fingerprints match.
 * CHANGELOG: v4.81.24-INTERVIEW-NEXT-STAGE-ACTIONS connects the interview review's verified next-stage actions to the existing tenant-scoped EOS candidate transition command.
 * CHANGELOG: v4.81.24-INTERVIEW-NEXT-STAGE-ACTIONS removes the stage-only scheduling instruction that incorrectly told users to schedule and conduct an interview after EOS had already marked that interview Completed; source-backed interview operations own the next action. Its now-unused guidance CSS is removed as well.
 * CHANGELOG: v4.81.20-VERIFIED-SCORECARD-RETURN clears the focused interview workspace only after exact EOS scorecard readback, returning the user to the applicant queue without changing interview lifecycle state.
 * CHANGELOG: v4.81.19-HIRING-COMMAND-FEEDBACK-RENDER pins scorecard to a light surface and restores high-contrast modal actions and focus.
 * CHANGELOG: v4.81.16-INTERVIEW-STATE-ACTION-ALIGNMENT opens the existing interview workspace from INTERVIEW-stage applicants instead of offering duplicate scheduling.
 * HISTORICAL CHANGELOG: v4.81.15-DIRECTOR-QUEUE-VERIFIED-HANDOFF invalidates the Director pending queue after verified decision completion and hides empty routine panels without losing source failure visibility.
 * HISTORICAL CHANGELOG: v4.81.14-DIRECTOR-DECISION-CONTRAST ensures readable Director decision headings, role labels and controls on an explicit light surface, including text-fill overrides.
 * CHANGELOG: v4.81.12-INTERVIEW-QUEUE-STYLE-SCOPE mounts interview queue style rules independently of the screening dialog so the actual applicant queue retains contrast and focus.
 * HISTORICAL CHANGELOG: v4.81.11-INTERVIEW-QUEUE-ACTION-SEMANTICS establishes primary interview queue action and accessible amber next-action guidance without altering stage or scheduler navigation.
 * HISTORICAL CHANGELOG: v4.81.10-SCREENING-ACTION-SEMANTICS applies attention foreground to the outstanding reviewer action after EOS custody verification; no authority or lifecycle change.
 * HISTORICAL CHANGELOG: v4.81.9-SCREENING-DECISION-GUIDANCE distinguishes verified evidence readiness from an unrecorded screening decision and gives the next authorized action.
 * HISTORICAL CHANGELOG: v4.81.8-SCREENING-ROLE-PROJECTION reads the approved requisition location from the canonical job-openings projection rather than the unprojected API property.
 * HISTORICAL CHANGELOG: v4.81.7-SCREENING-DOCUMENT-STATUS uses opt-in sentence-case amber document status, preserving existing verified evidence bytes.
 * HISTORICAL CHANGELOG: v4.81.6-SCREENING-VERIFIED-STATE renders verified custody independently of the deliberately cleared local file, suppresses obsolete upload controls and clarifies screening report recommendation without changing EOS authority.
 * HISTORICAL CHANGELOG: v4.81.5-SCREENING-COMPACT-ACTIONS normalizes screening evidence action sizing, visual hierarchy, keyboard focus and coarse-pointer targets without changing PDF or custody commands.
 * HISTORICAL CHANGELOG: v4.81.4-SCREENING-PDF-PREVIEW adds scope-bound local PDF preview before upload and compact independent preparation, custody and decision statuses; verified EOS PDF readback and stage gates remain unchanged.
 * HISTORICAL CHANGELOG: v4.81.3-SCREENING-STATUS-TEXT replaces generated report banner with compact sentence-case independent preparation and custody statuses; preserves evidence and decision gates.
 * HISTORICAL CHANGELOG: v4.81.2-SCREENING-READINESS-GUIDANCE exposes exact report preparation blockers and live trimmed character counts without relaxing identity, evidence or EOS decision gates.
 * HISTORICAL CHANGELOG: v4.81.1-SCREENING-INTRINSIC-LAYOUT prevents screening form track compression with content-sized nonshrinking sections, a wrapping minimum-height role summary and native radio sizing; preserves EOS stage and custody gates.
 * HISTORICAL CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE constrains screening modal to iframe viewport, shows distinct three-step evidence flow and readable upload controls, and explains exactly why submission is disabled while preserving independently verified EOS custody.
 * CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE pins the screening report heading to a legible navy foreground and WebKit text fill on its light surface, preserving candidate stage and evidence gates.

 * CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE overrides inherited forced white text in the screening report heading using a modal-scoped important rule; clarifies system-assisted report drafting and human decision authority without changing EOS custody or stage semantics.

 * CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE replaces the misleading cleared native file input for generated screening PDFs with a readable selected-file handoff and explicit authenticated EOS upload next action; manual evidence selection, status gates, authorization and digest readback are unchanged.

 * CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE adds a verified generated-PDF review action that re-reads exact-tenant EOS custody and SHA3-512 before opening a short-lived local browser blob; never publishes public document URLs, grants authority or advances candidate stage.

 * CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE delegates in-memory report composition to the reusable official-logo institutional PDF composer with source-owned tenant identity, structured findings, document metadata and paginated custody-neutral footer; human approval and EOS evidence gates remain separate.

 * CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE makes the verified screening document review a compact secondary action with legible contrasting text and a file icon, leaving governed decision as the primary action.

 * CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE captures a reviewer-confirmed name for the locally generated report only, preserves the canonical candidate reference, and aligns verified custody and view actions without redundant disabled upload controls.

 * CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE removes manually entered candidate identity, resolves names through a separately authorized EOS protected-profile route, labels reviewer username provenance, and blocks document generation on identity mismatch or source denial.

 * CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE adds reviewed source, role-fit outcome, explicitly documented evidence gaps, governed recommendation and audit-lineage for enterprise PDFs without manufacturing approved competency thresholds.

 * CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE reduces nonessential document rows, combines reviewer findings into four coherent sections and retains exact audit IDs in PDF metadata for compact print-friendly output.

 * CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE labels the generated screening PDF as human decision pending, distinct from separately authorized EOS progression.

 * CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE restores enforced navy screening heading text, removes inherited all-caps identity guidance, classifies denied versus unmounted EOS identity routes, and adds manual retry without allowing unverified document names.

 * CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE distinguishes an unavailable new name-enriched PDF from previously verified EOS screening evidence, without weakening protected identity controls, existing evidence verification or authorization.

 * CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE refuses to brand protected screening reports with guessed tenant names and binds exact candidate requisition/tenant to EOS protected-name readback before generating evidence.

 * CHANGELOG: v4.81.0-COMPACT-SCREENING-DECISION-SURFACE restores compact work-first HR screening header, colored 54px decision choices, source stage pill and readable sentence-case custody guidance with terminal CSS specificity guards.
 *
 * HISTORICAL CHANGELOG: v4.72.0-APPROVED-ORGANIZATION-NEXT-ACTION presents explicit action-first next steps for approved department and position records in focused Workforce Organization; preselects the approved department for a position draft and links existing Headcount/Hiring lanes without inventing IAM or candidate approval.
 * HISTORICAL CHANGELOG: v4.71.1-HIRING-EMPTY-STATE-READABILITY applies an explicit source-scoped high-contrast heading to verified Hiring empty states, including WebKit fill; no candidate or authorization state changes.
 * HISTORICAL CHANGELOG: v4.71.1-HIRING-EMPTY-STATE-READABILITY pins the real People Organization independent-review reason label to dark navy on white, including WebKit text fill, and removes legacy uppercase/gold inheritance. Scoped to the approval control; EOS decision/IAM untouched.
 * CHANGELOG: v4.71.1-HIRING-EMPTY-STATE-READABILITY suppresses unused hiring-wide header/navigation and interview standards panel in focused candidate execution, replacing redundant scheduler title with one compact candidate/back toolbar.
 * CHANGELOG: v4.71.1-HIRING-EMPTY-STATE-READABILITY preserves an explicit accessible region name when the hiring header is suppressed in exact candidate interview focus.
 * HISTORICAL CHANGELOG: v4.70.0-INTERVIEW-TASK-FIRST-COMPACT-FOCUS removed inactive header/standards slabs.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Presents authenticated HR hiring and workforce actions without granting business authority.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrDashboard.jsx
 * COLLABORATION / OWNERSHIP: React HR workspace with EOS source-projected hiring state.
 * TITLE: WILSY OS Authenticated HR Workspace Projection
 * VERSION: v4.86.0-INDEPENDENT-OFFER-DECISION-UX
 * CHANGELOG: v4.85.1-CHANGELOG-NEWLINE-REPAIR restores actual line boundaries in the sovereign header changelog; no HR workflow, tenant authority, or candidate lifecycle behavior changes.
 * CHANGELOG: v4.85.1-CHANGELOG-NEWLINE-REPAIR records the current governed artifact version; no HR workflow or authority behavior changes.
 * CHANGELOG: v4.85.0-PAGE-HEADER-EYEBROW-TOKEN routes the People/Hiring application header through the shared inverse-surface token contract; HR tenant scope, source verification, maker-checker and candidate lifecycle authority are unchanged.
 * CHANGELOG: v4.81.19-HIRING-COMMAND-FEEDBACK-RENDER mounts existing HR command feedback as a visible, dismissible live-region banner, so verified scorecard readback and command failures remain visible after modal close; no business authority or persistence contract changes.
 * CHANGELOG: v4.81.19-HIRING-COMMAND-FEEDBACK-RENDER styles the People · Hiring modal context label as a soft-navy module badge, distinct from green verified status and gold action readiness; scorecard authority and persistence unchanged.
 * CHANGELOG: v4.81.13-DIRECTOR-HIRING-DECISION-QUEUE surfaces EOS-authorized pending interview decisions directly in Director Hiring, preserving distinct principal authority and candidate operations.
 * CERTIFICATION / UPDATE DATE: 2026-12-09
 * CHANGELOG: v4.71.1-HIRING-EMPTY-STATE-READABILITY connects eligible-reviewer blocker to the real People workforce directory, keeping independent HR admission and IAM authorization separate.
 * CHANGELOG: v4.71.1-HIRING-EMPTY-STATE-READABILITY passes a display label derived only from the authenticated HR session to the interview panel while EOS continues to use exact principal IDs internally.
 * CHANGELOG: v4.71.1-HIRING-EMPTY-STATE-READABILITY moves interview-standard administration into a collapsed on-demand disclosure, keeping candidate scheduling first when a current approved plan is available without weakening approval or session command gates.
 * CHANGELOG: v2.84.1-P0-PEOPLE-OVERVIEW-NAV-DEDUPE removes redundant Overview quick-navigation actions which duplicated the canonical People tabs, restoring unambiguous accessible navigation without changing EOS operations.
 * CHANGELOG: v4.71.1-HIRING-EMPTY-STATE-READABILITY includes source-verified interview-stage candidate work in People Overview, opens the actual interview operations workspace, and avoids false all-clear decision claims; no approval or interview is inferred.
 * CHANGELOG: v4.71.1-HIRING-EMPTY-STATE-READABILITY carries the source-verified candidate requisition into the role interview standard on scheduler open and return, avoiding manual re-selection without changing EOS approval authority.
 * CHANGELOG: v4.71.1-HIRING-EMPTY-STATE-READABILITY keeps Manager interview preparation outside the Director's personal actions and distinguishes independently actionable Director decisions from same-principal blocked submissions and collapses optional calendar enrollment without changing EOS policy or source facts.
 * HISTORICAL CHANGELOG: v2.84.0-P0-MY-WORK-AGREEMENT-HANDOFF opens the exact offer case
 * from authenticated My Work deep links, with all source authorization rechecked.
 * HISTORICAL CHANGELOG: v2.83.0-HR23-TENANT-AGREEMENT-OPERATIONS mounts the exact-tenant agreement case and governed preparation entry on each authorized People Offers row, with no Founder bypass.
 * HISTORICAL CHANGELOG: v2.82.0-HR-DIRECTOR-CALENDAR-OAUTH-CONTROL mounts authenticated Google/Microsoft calendar enrollment in Director Overview even when other People sources fail, with tab-bound PKCE callback and EOS readback.
 * HISTORICAL CHANGELOG: v2.81.1-HR-DIRECTOR-EXACT-PLAN-REVIEW-NAV deep links directly to the EOS-sourced submitted plan identity and approved requisition while retaining current checker IAM.
 * HISTORICAL CHANGELOG: v2.81.0-HR-DIRECTOR-LIVE-ASSESSMENT-QUEUE reads checker-authorized pending role assessment decisions once from EOS with explicit 403/unavailable/pending handling and deep links exact approved requisitions without invented counts.
 * HISTORICAL CHANGELOG: v2.80.1-HR-DIRECTOR-NO-DUPLICATE-ACTIONS keeps one source-aware interview review action in the Director focus lane and restores simple Hiring navigation without duplicated review buttons.
 * HISTORICAL CHANGELOG: v2.80.0-HR-DIRECTOR-TASK-FIRST-OVERVIEW presents real People decisions before compact source KPIs, adds director-specific assessment review navigation and collapses source health behind explicit disclosure; retains verified-only EOS source counts and original authorization.
 * HISTORICAL CHANGELOG: v2.79.1-HR20-SOURCE-LABEL-CAPITALIZATION presents candidate sourcing channels in proper title case (Direct, Referral) without modifying stored EOS source codes or tenant provenance.
 * HISTORICAL CHANGELOG: v2.79.0-HR20-INTERVIEWS-ABOVE-FOLD-PRIORITY removes the redundant interview readiness panel and collapses search/advanced-reference controls for compact interview queues, allowing the actual candidate and booking activity above the fold.
 * HISTORICAL CHANGELOG: v2.78.2-HR20-FOCUS-AND-SCROLL-OWNERSHIP puts keyboard focus and scrolling at the operative scheduler after opening it, rather than leaving the viewport at the old applicant row.
 * HISTORICAL CHANGELOG: v2.78.1-HR20-SINGLE-SCHEDULER-INSTANCE removes the retired nested scheduler component so the focused interview work surface is the sole mounted session owner.
 * HISTORICAL CHANGELOG: v2.78.0-HR20-FOCUSED-SCHEDULER-WORKSPACE lifts interview scheduling out of applicant disclosure and advanced reference search, replacing the queue with a focused, source-bound work surface and a return action; authorization, EOS session and role-plan authority are unchanged.
 * HISTORICAL CHANGELOG: v2.77.2-HR20-INTERVIEW-STAGE-NOT-SESSION labels the applicant count as interview-stage candidates, never as created interview sessions.
 * HISTORICAL CHANGELOG: v2.77.1-HR20-INTERVIEW-PLAN-ONRAMP routes missing approved interview standards to the existing governed interview plan workbench.
 * HISTORICAL CHANGELOG: v2.77.0-HR20-SCREENING-REVIEW-FIRST-ORDER places the decision record and generated assessment before the upload-and-verify action, keeping the stage review in task order.
 * HISTORICAL CHANGELOG: v2.76.2-HR20-SCREENING-API-DOCUMENTATION-LOCK restores precise documentation ownership for independent report composition and provider custody verification.
 * HISTORICAL CHANGELOG: v2.76.1-HR20-SCREENING-REPORT-STALENESS-LOCK invalidates generated PDF evidence on any subsequent change to reviewer findings or the stated screening source; no stale report may authorize progression.
 * HISTORICAL CHANGELOG: v2.76.0-HR20-GENERATED-SCREENING-RECORD generates reviewer-authored screening PDF from role-specific findings with exact EOS custody; no repeated CV upload required.
 * HISTORICAL CHANGELOG: v2.75.0-HR20-STAGE-EVIDENCE-INTERVIEW-HANDOFF guides role-relevant screening evidence and routes interview-stage candidates to their actual interview scheduler; no new candidate, booking, or evidence truth is invented.
 * HISTORICAL CHANGELOG: v2.74.1-HR20-MISSING-CUSTODY-HALT halts repeated custody GET after a definitive 404; allow fresh evidence selection without claiming registry data.
 * HISTORICAL CHANGELOG: v2.74.0-HR20-PUT-TERMINAL-TRUTH ends the incorrect PUT failure-to-GET 404 loop; 202 is unregistered custody requiring provider reconciliation, not a verified document.
 * HISTORICAL CHANGELOG: v2.73.0-HR20-AUTHORITY-DENIAL-RECOVERY distinguishes EOS tenant-authority 403 from provider custody errors and disables repeat upload/recheck until session authority is corrected.
 * HISTORICAL CHANGELOG: v2.72.3-HR20-RETRY-UX makes rejected uploads actionable with an explicit retry label and announced error, without accepting unverified evidence.
 * HISTORICAL CHANGELOG: v2.72.2-HR20-PUT-DIAGNOSTIC-PROVENANCE retains the original PUT error code and status through provisional readback, even if the subsequent GET reports missing custody.
 * HISTORICAL CHANGELOG: v2.72.1-HR20-EVIDENCE-RESELECT permits reselecting a document after failed custody, regenerating an immutable evidence identity while retaining fail-closed screening.
 * HISTORICAL CHANGELOG: v2.72.0-HR20-UPLOAD-FAILURE-TRUTH reports the original upload failure and limits custody readback to confirmed or uncertain provider writes.
 * CHANGELOG: v2.72.0-HR21-NATIVE-INTERVIEW-SCORECARD removes the mandatory upload gate, captures criterion-level observations and verifies structured EOS readback.
 * HISTORICAL CHANGELOG: v2.71.2-HR20-SCORECARD-ISOLATION scopes the guided evidence UI to stage transitions and preserves the existing interview scorecard custody controls.
 * HISTORICAL CHANGELOG: v2.71.1-HR20-DECISION-EVIDENCE-RESET clears a previous stage decision's evidence selection whenever outcome changes, and gates save on complete authorized inputs.
 * HISTORICAL CHANGELOG: v2.71.0-HR20-GUIDED-SCREENING replaces raw transition dropdown and unreadable evidence controls with guided screening decisions and accessible source-bound evidence.
 * HISTORICAL CHANGELOG: v2.70.0-HR20-COMPACT-COLOUR-HIRING collapses redundant Hiring navigation and summary strips, adds stage-coloured work queues and title-cases department names while preserving EOS actions.
 * HISTORICAL CHANGELOG: v2.69.1-HR20-ROLE-TITLE-CONTRAST anchors compact candidate row labels to explicit high-contrast browser ink and a stable candidate-specific selector.
 * HISTORICAL CHANGELOG: v2.69.0-HR20-COMPACT-CANDIDATE-OPERATIONS replaces oversized static candidate dossier with compact on-demand history and source action area; no source revision/PII leakage.
 * HISTORICAL CHANGELOG: v2.68.0-HR20-RECRUITER-FIRST-WORKSPACE moves technical identifiers and exact reference search behind deliberate disclosure while keeping source-authenticated screening, interview and offer commands visible.
 * HISTORICAL CHANGELOG: v2.67.0-HR20-CANDIDATE-LEDGER-EVIDENCE-PANEL mounts exact-tenant immutable candidate stage-event history when a sourced application is opened.
 * HISTORICAL CHANGELOG: v2.66.0-HR20-AUTHORIZED-CANDIDATE-REFERENCE-SEARCH wires explicit tenant-authorized server-side candidate or requisition identity search without exposing applicant PII.
 * HISTORICAL CHANGELOG: v2.65.2-HR20-INTERVIEW-QUEUE-FILTER-ISOLATION restricts work-queue facets to pipeline mode, preventing a stale selected/active facet from hiding authorized interview rows.
 * HISTORICAL CHANGELOG: v2.65.1-HR20-ROLE-SEARCH-INITIALIZATION-REPAIR places verified approved-role projection ahead of render-time candidate search to prevent temporal-dead-zone failures.
 * HISTORICAL CHANGELOG: v2.65.0-HR20-APPLICATION-OPERATING-WORKSPACE connects a task-first candidate work queue, role-aware search, accessible stage facets, and expandable source-backed application dossiers with interview decisions and offer actions.
 * HISTORICAL CHANGELOG: v2.64.0-HR20-ACTION-FIRST-HIRING-PIPELINE provides responsive task-first candidate actions, legible filters, and compact live source metrics without inventing authority.
 * HISTORICAL CHANGELOG: v2.63.9-HR20-APPLICANT-ENCRYPTION-PREFLIGHT checks protected applicant KMS configuration before allowing candidate form submission, without claiming encryption verified or weakening EOS.
 * HISTORICAL CHANGELOG: v2.63.8-HR20-KMS-REQUIRED-INTAKE-DENIAL explains required encrypted custody setup on EOS 503 without blaming candidates or bypassing KMS.
 * HISTORICAL CHANGELOG: v2.63.7-HR20-CANDIDATE-422-ERROR-TRUTH distinguishes the body.timestamp transport 422 from invalid candidate data and identifies safe field-level validation failures.
 * HISTORICAL CHANGELOG: v2.63.6-HR20-SCORECARD-RECEIPT-VISIBILITY exposes the genuine immutable EOS scorecard reference after successful source readback; never signals saved while readback is missing.
 * HISTORICAL CHANGELOG: v2.63.5-HR19-TASK-FIRST-INTERVIEW-OVERVIEW withholds read-only hiring metrics from interview assessment preparation and replaces repetitive scheduling disclaimers with concise task context.
 * HISTORICAL CHANGELOG: v2.63.4-HR19-EOS-DENIAL-TRUTH distinguishes a local capacity preflight from an actual EOS 403 and reports source error code and execution reference without inventing a denial reason.
 * HISTORICAL CHANGELOG: v2.63.3-HR19-CAPACITY-BOUND-CANDIDATE-INTAKE prevents HR Director from opening HR Manager candidate creation and explains the correct authenticated capacity without changing EOS policy.
 * HISTORICAL CHANGELOG: v2.63.2-HR19-HIGH-CONTRAST-APPLICANT-STATE uses readable dark error, pending and verified text on light candidate intake status surfaces; no pale legacy modal colors.
 * CHANGELOG: v2.63.1-HR19-APPLICANT-PHONE-ERROR-RECOVERY distinguishes invalid optional phone data from EOS source errors with an actionable inline recovery message.
 * CHANGELOG: v2.63.0-HR19-GLOBAL-CANDIDATE-INTAKE-UX upgrades responsive applicant intake, adds searchable global calling codes with libphonenumber validation and protected E.164 contact writes, keeping phone optional.
 * CHANGELOG: v2.62.1-HR19-STRICT-ROUND-COMMAND-SHAPE sends interview ID only in canonical URL, never as forbidden extra body field; source plan and revision remain explicit.
 * HISTORICAL CHANGELOG: v2.62.0-HR19-PLAN-BOUND-CANDIDATE-SCORING submits exact interview round/approved plan assessment instead of legacy candidate-revision scorecard, with source-specific immutable readback.
 * HISTORICAL CHANGELOG: v2.61.0-HR19-APPROVED-ROLE-ASSESSMENT-WORKBENCH mounts task-first requisition interview standards preparation and independent approval even with zero candidates.
 * HISTORICAL CHANGELOG: v2.60.0-HR19-SOURCE-BOUND-RUBRIC-WORKSPACE replaces unanchored score dropdowns with real candidate interview ID/revision selection and accessible interactive 1–5 scoring controls, with EOS readback.
 * HISTORICAL CHANGELOG: v2.59.2-HR19-OFFER-HEADING-CONTRACT preserves legacy offer heading hierarchy while exposing operative lifecycle guidance; no extra h3 introduced inside task container.
HISTORICAL CHANGELOG: v2.59.1-HR19-INTERVIEW-FILTER-ISOLATION isolates interview-mode listing from stale pipeline stage filters and keeps its status filter out of the interview work queue.
HISTORICAL CHANGELOG: v2.59.0-HR19-PRODUCTIVE-OFFER-LIFECYCLE-ENTRY exposes actionable offer lifecycle readiness and governed state commands above the Offers register; no synthetic offers or finance authority.
HISTORICAL CHANGELOG: v2.58.0-HR19-DISCOVERABLE-INTERVIEW-AND-OFFER-WORKSPACES adds persistent URL-addressable Interviews navigation, actual candidate-stage readiness and direct Offers navigation without fabricating interview records.
HISTORICAL CHANGELOG: v2.57.1-HR19-INTERVIEW-DECISION-JSX-REPAIR closes the source-gated reviewer/checker JSX expression so the full Hiring pipeline compiles.
 * CHANGELOG: v2.57.0-HR19-REVIEWER-SELECTION-UI mounts verified scorecard-based recommendations and independent HR Director selection for current interview/reference-check candidate rows.
 * HISTORICAL CHANGELOG: v2.56.0-HR19-INTERVIEW-OPERATIONS-UI mounts exact-candidate interview scheduling and management with source readback, guarded commands and unchanged footer/navigation.
 * CHANGELOG: v2.55.0-HR18-APPROVED-REQUISITION-OFFER-TERMS carries the source-approved employment type into the selected candidate offer composer to avoid manual rewriting or mismatched offer drafts.
  * HISTORICAL CHANGELOG: v2.54.0-HR18-DIRECT-AUTHORIZED-OFFERS-GET routes the task-first Offers register directly through the authenticated EOS Axios GET transport used by the functioning Headcount source, removing the extra HR-service pre-network circuit and validating exact page metadata before any source acceptance. All server IAM/tenant and candidate/requisition guards remain mandatory.
 * HISTORICAL CHANGELOG: v2.53.0-HR18-SEMANTIC-ERROR-CONTRAST enforces readable neutral candidate labels and status-derived red unavailable/denied versus amber pending; identifies which offers prerequisite failed without exposing EOS error codes, source records or weakening command gates.
 * HISTORICAL CHANGELOG: v2.52.4-HR18-JSX-EXACT-HEAD-BUILD-REPAIR corrects the preflight panel's malformed JSX closing delimiter while retaining verified-only offer filters and guarded creation.
 * HISTORICAL CHANGELOG: v2.52.3-HR18-EXPLICIT-SOURCE-REVALIDATION wires intentional Offers refresh and retry to the isolated Offers transport breaker, retaining source-read, tenant and IAM fail-closed enforcement.
 * HISTORICAL CHANGELOG: v2.52.2-HR18-SINGLE-RECOVERY-CREATION-CONTEXT removes duplicate Offers outage panels, surfaces bounded EOS read diagnostics next to action, resets picker on tenant/session change and sources approved work location.
 * HISTORICAL CHANGELOG: v2.52.1-HR18-STATUS-FACET-VERIFICATION-GATE suppresses status controls until authoritative offer readback; the creation picker and exact source checks stay guarded.
 * HISTORICAL CHANGELOG: v2.52.0-HR18-TASK-FIRST-OFFER-CREATION presents a primary source-verified offer action, candidate picker, approved role and governed terms; no invented candidate, IAM grant, bypass or checker action.
 * HISTORICAL CHANGELOG: v2.51.2-HR18-SELECTION-REPLAY-GUARD binds each preflight response and status banner to exact selected IDs, revisions and operation to prevent in-flight older receipts from appearing verified after user selection changes.
 * HISTORICAL CHANGELOG: v2.51.1-HR18-SOURCE-EXACT-BATCH-RECEIPT rejects mismatched source offer IDs, revisions and non-executable receipt.
 * HISTORICAL CHANGELOG: v2.51.0-HR18-GOVERNED-BATCH-UX connects strictly read-only EOS bulk preflight.
 * HISTORICAL CHANGELOG: v2.50.1-HR18-RESPONSIVE-LIFECYCLE-RECORD makes the record lifecycle full-width and routes accepted records to governed onboarding.
 * HISTORICAL CHANGELOG: v2.50.0-HR18-TEN-STAGE-EVIDENCE-WORKBENCH certifies ten source-truth stages and full offer status facets.
 * HISTORICAL CHANGELOG: v2.49.0-HR18-SOURCE-BASED-OFFER-FACETS exposes canonical source-backed terms and requisition filters.
 * HISTORICAL CHANGELOG: v2.48.0-HR18-OFFER-AUTHORITY-TRUTH distinguishes denied and unavailable offer source.
 * HISTORICAL CHANGELOG: v2.47.3-OFFER-MAKER-CHECKER-VISIBILITY guards maker decisions against exact principal and preparer readback.
 * HISTORICAL CHANGELOG: v2.47.2-OFFER-TERMS-SOURCE-BINDING reads actual EOS nested offer terms and independent decision evidence.
 * HISTORICAL CHANGELOG: v2.47.1-HR18-OFFER-SEARCH-PRIMARY moves exact server search into the live offer register.
 * HISTORICAL CHANGELOG: v2.47.0-HR18-ENTERPRISE-OFFER-REGISTER replaces decorative status panels with source-backed offer list, exact record details and guarded actions.
 * HISTORICAL CHANGELOG: v2.46.0-HR18-ONE-HEADING-ADVANCED-TOOLS collapses advanced controls and removes duplicate heading.
 * HISTORICAL CHANGELOG: v2.45.2-OFFERS-EMPTY-STATE-CONTRACT preserves verified candidate empty-state explanation.
 * HISTORICAL CHANGELOG: v2.43.0-TRUTHFUL-DISPATCH-STATUS distinguishes dispatch queued, provider accepted, recipient delivered and failure from exact EOS receipt, keeping former SENT state from implying candidate delivery.
 * HISTORICAL CHANGELOG: v2.42.2-OFFERS-STATUS-INK-CONTRAST explicitly pins dark verified/denied/pending badge ink against white to defeat inherited white text fill on light offer cards.
 * HISTORICAL CHANGELOG: v2.42.1-OFFERS-ONBOARDING-NAV makes the step-four onboarding action a stable deep link with correct route, preserving separately governed admission.
 * HISTORICAL CHANGELOG: v2.42.0-COMPACT-CONTRAST-OFFER-ACTIONS replaces oversized Offers stack with compact explicit verified-source chips, strong-contrast KPI numbers, source-based ghost states and four wired stage actions respecting EOS states.
 * HISTORICAL CHANGELOG: v2.41.2-OFFERS-THREE-SOURCE-READ-OWNERSHIP reads offers, selected candidates and approved requisitions on direct Offers navigation, without treating an unread source as verified or fetching unrelated People modules.
 * HISTORICAL CHANGELOG: v2.41.1-GUIDED-SOURCE-LOCKED-OFFER-PREPARATION locks offer preparation to a selected candidate and approved source-matched requisition, suggests an immutable command reference, retains globally configurable terms, and prevents manual source-ID substitution.
 * HISTORICAL CHANGELOG: v2.41.0-TASK-FIRST-OFFERS-WORKBENCH replaces the generic Offers empty table with source-backed offer readiness, selected candidate actions, exact current-page provenance, accessible semantic stages and a task-first prepare-offer path while keeping approval, document, signing and employment admission separate.
 * HISTORICAL CHANGELOG: v2.40.0-CIPC-INDEPENDENT-REVIEW-NAVIGATION exposes the separately authorized canonical company CIPC review queue in the HR Director Hiring toolbar, leaving the current candidate and headcount commands and server maker-checker intact.
 * CHANGELOG: v2.39.1-HR15-CANDIDATE-ACTIONABLE-PIPELINE renders the current verified candidate page as restrained role-first application rows with distinct lifecycle-stage colours, exact source identifiers and appropriate next command; no decrypted applicant PII, invented status or new authority.
 * CHANGELOG: v2.39.0-HR15-CANDIDATE-TASK-FIRST-INTAKE replaces compliance-heavy candidate intake with compact source-backed role context, readable application provenance and personal details, scoped light-surface contrast, and explicit existing approved-requisition validation. Preserves encrypted profile custody, EOS-issued candidate ID, current IAM, idempotent commands, and durable readback.
 * CHANGELOG: v2.38.6-HR14-SOURCE-OWNED-MAKER-ACTIONS prevents a verified same-principal HR Director from attempting a decision that EOS will deny, while explaining the canonical Owner compensating pathway without granting authority.
 * CHANGELOG: v2.38.5-HR14-STATUS-CHIP-CONTRAST enforces readable lifecycle status paint for the People records table using the established WILSY status tones (submitted amber, approved green, rejected red, draft slate) without mutating EOS status truth.
 * CHANGELOG: v2.38.4-HR14-HIRING-OFFERS-ROUTE-CONTINUITY keeps Hiring and Offers selected in the address bar, browser history and direct-load refresh, using the existing governed EOS source reads.
 * CHANGELOG: v2.38.3-HR14-SOURCE-OWNED-ERROR-VISIBILITY reports source-specific failures and bounded codes rather than carrying unrelated Overview errors into Hiring.
 * CHANGELOG: v2.38.2-HR14-ROUTER-OWNED-PEOPLE-NAVIGATION delegates canonical Overview, Workforce, Organization and Headcount paths to React Router; URL updates and selected People lanes stay synchronized without direct history writes.
 * CHANGELOG: v2.38.1-HR14-LIST-HEADING-CONTINUITY preserves the recognized Headcount & roles list heading while the child editor independently presents Request headcount; fixes existing People Overview contracts.
 * CHANGELOG: v2.38.0-HR14-CANONICAL-HEADCOUNT-NAVIGATION synchronizes authenticated Headcount list/request URLs with the selected People lane and browser history, preserving the running EOS source and capacity navigation.
 * CHANGELOG: v2.37.2-EARLY-SOVEREIGN-PRIVACY-HEADER places compliance and privacy posture in the initial bounded sovereign header scanned by repository integrity.
 * CHANGELOG: v2.37.1-SOVEREIGN-HEADCOUNT-CONTEXT restores the mandatory sovereign security/privacy posture header for exact-head repository integrity without touching runtime behavior.
 * CHANGELOG: v2.37.0-HEADCOUNT-SOURCE-CONTEXT passes only authenticated, source-verified current requisition page evidence to the headcount composer for overlap review; no additional EOS calls, IAM or admission changes.
 * CHANGELOG: v2.36.0-SOURCE-VERIFIED-ONBOARDING mounts the live non-admission onboarding preparation workbench into the existing People topology, replacing the disconnected placeholder without moving the shared footer.
 * CHANGELOG: v2.35.2-EXACT-SCORECARD-PROOF reads back the one immutable scorecard ID rather than assuming it appears on an arbitrary page.
 * CHANGELOG: v2.35.1-INTERVIEW-SCORECARD-WORKBENCH renders stage-gated scorecard controls, required rubric selectors and verified-evidence submission gating.
 * CHANGELOG: v2.35.0-INTERVIEW-SCORECARD-WORKBENCH adds governed candidate interview scores with verified evidence, source-owned recording, and independent persisted readback without an offer or stage mutation.
 * CHANGELOG: v2.34.0-REQUISITION-BOUND-APPLICANT-INTAKE requires the currently selected approved requisition on the protected PII custody command before candidate creation.
 * CHANGELOG: v2.33.1-ENCRYPTED-APPLICANT-INTAKE-CERT corrects applicant email validation escape semantics during source self-audit.
 * CHANGELOG: v2.33.0-ENCRYPTED-APPLICANT-INTAKE connects authorized KMS-backed applicant profiles and server-issued candidate IDs with stable retries and source readback.
 * CHANGELOG: v2.32.0-HR06-ACTIONABLE-HIRING-PIPELINE-FILTERS adds searchable, stage-filtered hiring worklist with row-level stage/next-action, verified-page scope and filtered-empty differentiation, while keeping evidence-backed transition commands and readback exclusively in EOS.
 * CHANGELOG: v2.31.0-HR06-ORGANIZATION-ACTIONABLE-REGISTRY upgrades the real source-verified Organization registry to a compact searchable/filterable workbench with lifecycle totals, filtered-empty distinction and direct persisted record actions; no separate authority, fabricated totals or new mutations.
 * CHANGELOG: v2.30.0-HR06-VERIFIED-RECRUITING-ROLE-PARITY reads the independent exact-tenant headcount source alongside the candidate page while Hiring is selected, enabling current approved-requisition picker and truthful counts without forcing a detour through Headcount; denied/unavailable headcount cannot enable creation.
 * CHANGELOG: v2.29.1-HR06-CANONICAL-CAREERS-SOURCE includes canonical CAREERS_PORTAL source vocabulary accepted by existing EOS candidate-create regression and preserves exact source string in command fingerprints.
 * CHANGELOG: v2.29.0-HR06-HIRING-SOURCE-FIRST-OPERATIONS converts hiring pipeline and candidate intake to role-first human operations with readable labels and independent EOS admissibility, while preserving protected identity source contracts, source-owned offer commands, audited readback and capacity boundaries.
 * CHANGELOG: v2.28.0-HR05-READBACK-BOUND-REFERENCE-CODES uses collision-checked department code proposals from the verified same-tenant EOS registry for selected/custom department titles and explicitly disables irrelevant sector selection under exact product scope.
 * CHANGELOG: v2.27.0-HR05-PRODUCT-ROLE-AND-DEPARTMENT-COVERAGE gives the position-title workflow a selectable role scope for all eight WILSY EOS products without implying tenant entitlements, while preserving the existing EOS position commands.
 * CHANGELOG: v2.26.0-HR05-SUBSCRIPTION-ALIGNED-DEPARTMENT-CREATION connects the department draft to browsable enterprise/executive and all-sector reference families plus eight exact EOS product function identities; shows references as non-authorizing suggestions and preserves independently approved EOS department mutation.
 * CHANGELOG: v2.25.0-HR04-SEARCHABLE-POSITION-DRAFT-COMPOSITION adds a searchable versioned position title reference selector, collision-checked draft code generation and explicit founder-office-vs-IAM distinctions while retaining independent department, effective date, EOS authorization, proposal and maker-checker readback.
 * CHANGELOG: v2.24.0-M03-HR03-GOVERNED-ASSIGNMENT-COMPOSITION mounts independent Employee→Position→Department workbench with no new grants or legacy employee writes.
CHANGELOG: v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY introduces approved tenant-context suggestions, governed change workspace and bounded client-reported form effort without altering EOS business authority.
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Presents the authenticated HR workspace while Python EOS retains all
 *          employee, hiring, authorization, persistence, evidence and payroll truth.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HrDashboard.jsx
 * COLLABORATION / OWNERSHIP: React workspace; AuthContext and TenantContext provide
 *                            server-projected principal and exact active tenant.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY replaces canned approval reasons with checker-authored evidence, suppresses own-proposal review using a session-relative maker flag, and preserves EOS checker authority and durable readback.
 * CHANGELOG: v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY introduces the separate source-verified organization register, an authorized draft/submit/checker UI and independently validated readback, current tenant isolation, retained command idempotency and denied/unknown outcomes. No client-side permission grant or admission is inferred.
 * CHANGELOG: v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY replaces duplicate Organization empty-state actions and invisible count labels with an accessible, exact-source organizational planning workspace: observed departments, source-verified headcount requisitions, bounded approved-on-page counts and one governed action. No approved org structure or employee admission is inferred.
 * CHANGELOG: v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY replaces the observed-organization database-empty message with actionable role-planning guidance; existing EOS organization data, approvals and deliberate nonavailability of department creation remain unchanged.
 * CHANGELOG: v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY retains existing authorized candidate intake regardless of partial headcount pagination; both entry points submit to Python EOS, which independently rejects absent or unapproved requisitions. Distinct labels preserve accessible command selection and established tests.
 * CHANGELOG: v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY gates both candidate intake entry points on an independently verified approved requisition and withholds stale candidate results during source revalidation; candidate admission remains server-governed.
 * CHANGELOG: v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY replaces the generic Hiring ledger with current EOS-backed pipeline actions and verified-source states, makes Workforce zero-data useful, limits new-employer navigation to core functions with accessible expansion, and removes pale-gold operational headings. Admissions, IAM, approved requisitions and candidate evidence remain source-governed.
CHANGELOG:
 *   v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY connects observed organization to separately governed headcount requisitions for both empty and occupied workforces; no position approval or admission authority is inferred.
 *   v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY adds a source-verified organization view to Workforce, distinguishes observed employee distribution from approved position hierarchy, validates exact tenant and aggregate invariants, and links departments to existing server-side directory search without granting IAM or admission commands.
 *   v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY withholds stale workforce page rows and previews during query revalidation, and displays an explicit query-refresh status until EOS confirms the new page.
 *   v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY debounces the Workforce directory query by 300ms, resets page/selection on committed searches, and synchronizes global People search with the local field without changing exact tenant authority or source-controlled pagination.
 *   v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY resolves selected workforce detail through the new exact-tenant Python EOS directory endpoint, validates schema/source/tenant/employee identity, projects only safe fields, cancels stale reads, and fails closed on session invalidation.
 *   v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY builds a source-verified Workforce directory with bounded query, paging, safe person preview, accurate empty/unavailable/denied states and existing headcount navigation. Retains Python EOS authority and suppresses the legacy gold-on-white generic table for Workforce.
 *   v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY introduces quieter sentence-case operational copy, a unified source-readiness list, a compact connected-metrics strip and restrained first-use actions. All EOS reads, tenant scope, maker/checker and nonblocking admission remain unchanged.
 *   v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY admits only the authenticated exact-scope shell immediately while five independent EOS sources verify; pending, denied, unavailable and 401-invalidated source states remain fail-closed. Full-page loading no longer depends on the slowest source.
 *   v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY makes empty work actionable through existing authorized People sources, repairs source labels, distinguishes filtered empty from source unavailable, discloses browser-verified timestamps, and collapses governance detail. No synthetic metrics or new authority.
 *   v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY presents actionable source-verified lifecycle indicators, a filterable People work queue and per-source readiness, without synthetic metrics, IAM shortcuts, or new execution authority.
 *   v2.23.0-M03-HR03-INTELLIGENT-ORGANIZATION-PARITY exposes the active EOS-projected session capacity and an explicit secure reauthentication route for Founder HR capacity selection. It also exposes HTTP status in HR source failures instead of Axios generic ERR_BAD_REQUEST; no IAM or data admission changes.
 *   v2.13.3-INDEPENDENT-HEADCOUNT-DECISION-ENTRY routes submitted requisitions to the actual separately authorized EOS headcount decision rather than leaving an inert pending label; domain maker/checker enforcement unchanged.
 *   v2.13.2-SOURCE-OWNED-FIRST-HIRE-PROGRESSION exposes submitted headcount as pending independent review and gives approved requisitions a direct path to the existing candidate intake; no synthetic hiring approval.
 *   v2.13.1-FIRST-HR-REQUEST-REVIEW-LOOP enables source-verified draft headcount submission via the existing EOS revision/CAS command; independent decision remains a separate authenticated actor.
 *   v2.13.0-FIRST-HR-LEADERSHIP-REQUEST opens a compact, actual EOS-backed first HR leadership DRAFT requisition in the headcount lane after current authorized source read. Independent approval, candidate admission and IAM grants remain unchanged.
 *   v2.13.3-INDEPENDENT-HEADCOUNT-DECISION-ENTRY retains independent workforce/hiring/offer/headcount admission states, distinguishes denied from unavailable, and displays bounded source details without IAM elevation.
 *   v2.12.1-HQ-RETURN-ICON-IMPORT includes the actual icon dependency required by the new contextual People header return control.
 *   v2.12.0-COMPACT-CONTEXTUAL-HQ-RETURN mounts a single accessible compact Headquarters return inside the contextual People application header; removes the need for a duplicate external navigation rail.
 *   v2.11.12-INDEPENDENT-SOURCE-READ-BOUNDARIES bounds Overview to concurrent independently governed sources and every other HR lane to its selected source; search no longer refetches unrelated workforce aggregates.
 *   v2.11.11-READ-SCOPE-NOT-CHECKER-ENTITLEMENT labels tenant-visible submitted requisitions as source-owned requests, not personal approval assignments, because decision authority is rechecked only by the owning EOS command.
 *   v2.11.10-CONTEXT-PEOPLE-MODULE-NAVIGATION maps global contextual People search shortcuts to the real authorized hiring, offers, workforce and paginated headcount lanes without cross-source record indexing.
 *   v2.11.9-TRANSACTIONAL-HEADCOUNT-PAGE consumes true paginated transactional headcount Overview pages and independently validates exact-tenant provenance and total, preventing the old 200-record cap from appearing complete.
 *   v2.11.8-PEOPLE-CONTEXT-SEARCH-SCOPE-RESET clears tenant-authorized workforce-only search terms on switching to independently authorized hiring/offer/headcount modules.
 *   v2.11.6-TRUTHFUL-HEADCOUNT-ROW-COLUMNS renders canonical headcount requisition position, department, location, requested seats and status without generic invented 'Remote' or 'Normal' values.
 *   v2.11.5-CORRECT-OVERVIEW-RECOVERY-BRANCH keeps the nonadmitted Overview recovery branch syntactically closed and exclusive from source-admitted work.
 *   v2.11.4-SINGLE-AUTHORIZED-OVERVIEW-RECOVERY displays one actionable access recovery when all current People sources are denied; authorized users see only source-backed work and indicators, never duplicate error cards.
 *   v2.11.3-SOURCE-OWNED-HEADCOUNT-DECISION-ROWS includes independently source-authorized submitted headcount requisitions in the actionable People queue and exposes their read-only governed source view, not a self-approval shortcut.
 *   v2.11.2-CANONICAL-HEADCOUNT-READ-SOURCE wires Overview and Headcount read pagination to the existing exact-tenant EOS headcount requisition endpoint, with bounded browser projection and no legacy BFF headcount route.
 *   v2.11.1-GLOBAL-CONTEXT-PEOPLE-SEARCH accepts global People query intents and runs text search only through the existing independent, tenant-authorized employee directory source.
 *   v2.11.0-CANONICAL-PEOPLE-OVERVIEW-SOURCE reads the new Python EOS workforce Overview with strict tenant/source provenance, renders admitted active headcount and departments and never calls deprecated /hr/snapshot.
 *   v2.10.0-EMPLOYER-AWARE-WORK-FIRST-OVERVIEW places verified actionable People decisions first; replaces oversized lifecycle hero/chain card with a compact employer-aware working header and source-navigation actions. Keeps all source authorization and fail-closed behavior.
 *   v2.9.6-NONADMITTED-PROCESS-NO-FANOUT ensures unconnected onboarding/exit lanes do not issue speculative HR read requests; verified Overview and supported sources retain exact bound reads.
 *   v2.9.5-HONEST-EMPTY-EXECUTIVE-OVERVIEW avoids four decorative unavailable KPI cards when all People sources are denied; one source-verification message replaces unverified numbers.
 *   v2.9.4-EXPLICIT-ONBOARDING-EXIT-NAV brings Onboarding and Exit into the prototype's lifecycle navigation while withholding noncertified source actions and avoiding speculative API reads.
 *   v2.9.3-CANONICAL-ONE-MAIN-LANDMARK uses a named People application region inside the existing Headquarters main landmark, avoiding nested main elements without changing source ownership.
 *   v2.9.2-OVERVIEW-AUTHORITY-AND-TENANT-CONTEXT surfaces an explicit current HR-authority denial and exact selected employer context on the prototype-grounded Overview without bypassing authorization.
 *   v2.9.1-PEOPLE-LIFECYCLE-ICON-AND-NAV-FIX restores the required actual source-navigation icon import and correct Overview transition title.
 *   v2.9.0-PROTOTYPE-GROUNDED-PEOPLE-APPLICATION implements the uploaded Hire-to-Exit prototype's autonomous navigation, compact lifecycle briefing and real source-backed approval work rows without importing sample staff or changing the WILSY logo.
 *   v2.8.7-HR01-REMOVE-DUPLICATE-LEGACY-PROFILE — Unmounts the unconditional black/gold legacy HR profile card, which ignores the supplied isOpen prop; canonical OS account chrome remains authoritative.
 *   v2.8.6-HR01-DISTINCT-FAIL-CLOSED-NOTICES — Preserves distinct denied and unavailable notice semantics while making both accessible under legacy HR styles.
 *   v2.8.5-HR01-STRICT-EMPLOYEE-PROVENANCE — Rejects workforce payloads without canonical EOS provenance and projects only directory-safe fields into browser state; no passthrough of backend employee extras.
 *   v2.8.4-HR01-CONTRAST-AND-SEARCH-CERT — Applies scoped, contrast-safe People headings, denied notice and input classes against legacy inherited styling; no IAM override.
 *   v2.8.3-M03-SOURCE-VERIFIED-COMMAND-ENTRY — Disables candidate/offer create actions until the selected EOS source has a current verified read, preventing misleading commands on denied or unavailable HR views.
 *   v2.8.2-M03-LIGHT-SESSION-GATES — Removes remaining black legacy unauthenticated/tenant-reverification panels, preserving fail-closed EOS scope semantics.
 *   v2.8.1-M03-SHARED-STATUS-SEMANTICS — Uses the same EOS-derived lifecycle badges as Projects for employee, candidate and offer rows; text remains explicit and unknown states neutral.
 *   v2.8.0-M03-PEOPLE-UNIFIED-WORKSPACE — Retires the nested legacy black/gold HR chrome and wrong logo, uses existing OS shell and source-backed People rows, preserves Python EOS hiring commands, and blocks unconnected modules from simulated mutations.
 *   v2.7.0-CANDIDATE-ACCEPTANCE-UNAVAILABLE — States that institutional offer signing does not prove candidate identity, removes the misleading candidate-signature claim, and explains why source ACCEPTED status is not verified candidate consent or employment.
 *   v2.6.0-EOS-CANDIDATE-EVIDENCE-LOOP — Streams candidate evidence through existing EOS custody, verifies exact-version binary readback and SHA3-512 before enabling a stage transition, and clears candidate bytes on scope invalidation.
 *   v2.5.0-EOS-HIRING-COMMAND-LOOP — Wires candidate intake, evidence-backed transitions, offer preparation and governed offer decisions/sending to existing EOS commands with exact-scope readback.
 *   v2.4.9-CANONICAL-HIRING-READS — Routes candidate and offer views to the tenant-scoped Python EOS lifecycle, removes legacy PII mutations, and withholds unverified hiring counts.
 *   v2.4.8-HEADQUARTERS-CHROME-ACTIONS — Aligns both top-bar actions with the shared Chrome contract and maps the EOS workforce projection into the table row vocabulary.
 *   v2.4.7-STRICT-WORKFORCE-PAGE-CONTRACT — Requires complete EOS page metadata before data or empty status can be verified; missing totals can no longer become empty success.
 *   v2.4.6-NO-MISSING-METRIC-ZERO — Formats absent or malformed snapshot money/count values as Unavailable instead of fabricated zero.
 *   v2.4.5-RUNTIME-VERIFIED-TELEMETRY-KPI — Restores the live telemetry KPI input and withholds its count while telemetry is syncing or unavailable, preventing a dashboard mount exception and false zero.
 *   v2.4.4-SESSION-WIDE-HR-INVALIDATION — Invalidates every in-flight HR read and clears all retained HR data when any source rejects the current session with 401.
 *   v2.4.3-TRUTHFUL-HR-READ-STATES — Uses the exact-tenant Python EOS workforce directory, keeps verified/empty/denied/unavailable/authentication states distinct, clears invalid scopes, and labels retained same-scope data as last verified.
 *   v2.4.2-AUTHENTICATED-TENANT-FAIL-CLOSED — Removes MASTER tenant fallback,
 *     binds displayed and requested HR state to the matching authenticated
 *     principal/tenant/session scope, and ignores late responses from old scopes.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2; ISO 27001.
 * SECURITY / PRIVACY POSTURE: Source-verified, role-authorized and tenant-isolated HR projections only; applicant PII, identity documents and hiring decision authority remain in Python EOS custody.
 * SECURITY / PRIVACY POSTURE: No HR request is issued without a current AuthContext
 *                             principal and matching server-projected tenant;
 *                             tenant/principal/session changes clear retained HR state
 *                             and release candidate evidence file references. Evidence
 *                             bytes are streamed to existing EOS custody and never stored
 *                             in browser persistence.
 * TENANT BOUNDARY: Exact authenticated tenant only. No MASTER, GLOBAL_ROOT,
 *                  display-name or persisted browser tenant fallback is used.
 * AUTHORITY BOUNDARY: Presentation and transport only. Python EOS authenticates,
 *                     authorizes, verifies evidence custody and owns hiring truth.
 * FINANCIAL AUTHORITY BOUNDARY: This component grants no compensation or payment
 *                               execution authority; Kennel EOS remains exclusive.
 */
/* eslint-disable */
import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import PageHeader from '../chrome/PageHeader.jsx';
import { useLocation, useNavigate } from 'react-router-dom';
import { sha3_512 } from 'js-sha3';
import { jsPDF } from 'jspdf';
import { composeWilsyBrandedPdf } from '../../services/artifacts/wilsyBrandedPdfComposer';
import {
  Activity,
  Briefcase,
  Calendar,
  CheckCircle,
  ChevronLeft,
  CreditCard,
  Download,
  ArrowUpRight,
  Edit,
  Globe2,
  Heart,
  MapPin,
  PanelLeftClose,
  PanelLeftOpen,
  Plus,
  RefreshCw,
  Search,
  ShieldCheck,
  FileText,
  Star,
  Trash2,
  UserCircle,
  UserPlus,
  Users,
  X
} from 'lucide-react';
import { useAuth } from '../../contexts/authContext';
import { useTenants } from '../../contexts/tenantContext';
import { useTelemetryFeed } from '../../hooks/useTelemetryFeed';
import api from '../../services/api';
import * as hrService from '../../services/hrService';
import { resolveCountryOption, searchSovereignCountries } from '../../data/sovereignCountryRegistry';
import { exportCSV } from '../../utils/exportHelpers';
import { hydrateWilsyProfileRuntime } from '../shared/WilsyProfilePanel';
import WilsyAccountCommandCenter from '../account/WilsyAccountCommandCenter';
import FounderHeadcountStart, { HeadcountDraftSubmit, HeadcountIndependentDecision } from './FounderHeadcountStart';
import styles from './HrDashboard.module.css';
import {
  ORGANIZATION_BUSINESS_MODELS, WILSY_ORGANIZATION_PRODUCT_REFERENCE,
  ORGANIZATION_CATALOG_VERSION, getDepartmentReferenceMatches,
  suggestDepartmentDraftCode,
} from './organizationDepartmentCatalog.js';
import {
  getPositionReferenceSuggestions, getExactPositionReferenceMatch, getProductPositionReferenceTitles,
  WILSY_PRODUCT_POSITION_REFERENCES, suggestPositionDraftCode,
  POSITION_REFERENCE_VERSION,
} from './organizationPositionCatalog.js';
import OrganizationLifecycleWorkspace from './OrganizationLifecycleWorkspace.jsx';
import BusinessActivityContextWorkspace from './BusinessActivityContextWorkspace.jsx';
import OrganizationAssignmentWorkspace from './OrganizationAssignmentWorkspace.jsx';
import HrOnboardingPreparationWorkspace from './HrOnboardingPreparationWorkspace.jsx';
import HrTenantAgreementCase from './HrTenantAgreementCase.jsx';
import HrInterviewOperationsWorkspace from './HrInterviewOperationsWorkspace.jsx';
import HrCalendarConnectionEnrollment from './HrCalendarConnectionEnrollment.jsx';
import {isCalendarOAuthCallback} from './calendarOAuthCallback.js';
import HrCandidateActivityTimeline from './HrCandidateActivityTimeline.jsx';
import HrInterviewScoreInput from './HrInterviewScoreInput.jsx';
import HrApplicantPhoneField, {normalizeApplicantPhone} from './HrApplicantPhoneField.jsx';
import HiringDecisionNotesEditor from './HiringDecisionNotesEditor.jsx';
import HrInterviewPlanWorkbench from './HrInterviewPlanWorkbench.jsx';
import HrInterviewDecisionWorkspace from './HrInterviewDecisionWorkspace.jsx';
import { workStatusClasses, workStatusTone } from '../../theme/workStatus.js';

const DEFAULT_PAGE = Object.freeze({ offset: 0, limit: 12 });

const HR_TABS = Object.freeze([
  { id: 'employees', label: 'Workforce', icon: Users, modalType: 'employee' },
  { id: 'candidates', label: 'Hiring Pipeline', icon: UserPlus, modalType: 'candidate' },
  { id: 'offers', label: 'Employment Offers', icon: FileText, modalType: 'offer' },
  { id: 'jobOpenings', label: 'Open Roles', icon: Briefcase, modalType: 'jobOpening' },
  { id: 'payroll', label: 'Payroll', icon: CreditCard, modalType: 'payroll' },
  { id: 'benefits', label: 'Benefits', icon: Heart, modalType: 'benefit' },
  { id: 'performance', label: 'Performance', icon: Star, modalType: 'performanceReview' },
  { id: 'activity', label: 'Activity', icon: Activity, modalType: 'employeeWorkLog' },
  { id: 'relations', label: 'Relations', icon: ShieldCheck, modalType: 'employeeRelations' },
  { id: 'timeoff', label: 'Time Off', icon: Calendar, modalType: 'timeOff' },
  { id: 'artifacts', label: 'HR Artifacts', icon: FileText, modalType: 'hrArtifact' }
]);

const EMPTY_DATASET = Object.freeze({ items: [], total: 0, limit: DEFAULT_PAGE.limit, offset: 0, hasMore: false });

const DATASET_DEFAULTS = Object.freeze({
  employees: EMPTY_DATASET,
  candidates: EMPTY_DATASET,
  offers: EMPTY_DATASET,
  jobOpenings: EMPTY_DATASET,
  payroll: EMPTY_DATASET,
  benefits: EMPTY_DATASET,
  performance: EMPTY_DATASET,
  activity: EMPTY_DATASET,
  relations: EMPTY_DATASET,
  timeoff: EMPTY_DATASET,
  artifacts: EMPTY_DATASET
});

const createEmptyCandidateEvidenceState = () => ({
  status: 'NONE', scopeKey: null, candidateId: null, evidenceId: null,
  evidenceVersionId: null, file: null, expectedDigest: null,
  contentDigestSha3_512: null, reference: null, detail: '',
});

const CANDIDATE_EVIDENCE_MEDIA_TYPES = Object.freeze({
  'application/pdf': '.pdf',
  'application/msword': '.doc',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document': '.docx',
  'image/jpeg': '.jpg',
  'image/png': '.png',
});

const HR_READ_STATE = Object.freeze({
  PENDING: 'VERIFICATION_PENDING',
  VERIFIED_DATA: 'VERIFIED_DATA',
  VERIFIED_EMPTY: 'VERIFIED_EMPTY',
  ACCESS_DENIED: 'ACCESS_DENIED',
  SOURCE_UNAVAILABLE: 'SOURCE_UNAVAILABLE',
  AUTHENTICATION_REQUIRED: 'AUTHENTICATION_REQUIRED'
});

const createInitialDatasetReadStates = (status = HR_READ_STATE.PENDING) => (
  Object.fromEntries(Object.keys(DATASET_DEFAULTS).map((key) => [key, {
    status, verifiedAt: null, lastVerifiedAt: null, lastVerifiedStatus: null,
    errorCode: null, revalidating: false
  }]))
);

const isVerifiedReadState = (state) => [HR_READ_STATE.VERIFIED_DATA, HR_READ_STATE.VERIFIED_EMPTY].includes(state?.status);
const classifyHrReadFailure = (error) => {
  const status = error?.response?.status || error?.status;
  if (status === 401) return HR_READ_STATE.AUTHENTICATION_REQUIRED;
  if (status === 403) return HR_READ_STATE.ACCESS_DENIED;
  return HR_READ_STATE.SOURCE_UNAVAILABLE;
};
const hrReadErrorCode = (error) => {
  // Axios ERR_BAD_REQUEST covers every HTTP 4xx and is not an EOS denial
  // reason. Prefer an exact bounded source code or the actual HTTP status.
  const detail = error?.response?.data?.detail;
  const sourceCode = typeof detail === 'object' && detail !== null
    ? detail.code : detail;
  const candidates = [sourceCode, error?.response?.data?.code];
  for (const code of candidates) {
    if (typeof code === 'string' && /^[A-Z][A-Z0-9_.:-]{2,99}$/.test(code)) return code;
  }
  const status = error?.response?.status || error?.status;
  return Number.isInteger(status) ? `HTTP_${status}`
    : typeof error?.code === 'string' && /^[A-Z][A-Z0-9_]{2,99}$/.test(error.code)
      ? error.code : 'HR_SOURCE_UNAVAILABLE';
};
const unavailableReadState = (previous, errorCode) => ({
  status: HR_READ_STATE.SOURCE_UNAVAILABLE,
  verifiedAt: previous?.verifiedAt || null,
  lastVerifiedAt: previous?.verifiedAt || previous?.lastVerifiedAt || null,
  lastVerifiedStatus: isVerifiedReadState(previous) ? previous.status : previous?.lastVerifiedStatus || null,
  errorCode,
  revalidating: false
});

const HR_ARTIFACT_TYPES = Object.freeze([
  { id: 'employment_contract', label: 'Employment Contract' },
  { id: 'appointment_letter', label: 'Appointment Letter' },
  { id: 'remuneration_addendum', label: 'Remuneration Addendum' },
  { id: 'onboarding_pack', label: 'Onboarding Pack' },
  { id: 'warning_notice', label: 'Warning Notice' },
  { id: 'verbal_warning_record', label: 'Verbal Warning' },
  { id: 'written_warning', label: 'Written Warning' },
  { id: 'final_written_warning', label: 'Final Written Warning' },
  { id: 'suspension_notice', label: 'Suspension Notice' },
  { id: 'disciplinary_hearing_notice', label: 'Disciplinary Hearing' },
  { id: 'dismissal_notice', label: 'Dismissal Notice' },
  { id: 'performance_improvement_plan', label: 'Performance Plan' },
  { id: 'leave_approval_letter', label: 'Leave Approval Letter' },
  { id: 'exit_acceptance_letter', label: 'Exit Acceptance Letter' }
]);

const ARTIFACT_TEMPLATE_GUIDANCE = Object.freeze({
  employment_contract: {
    kicker: 'Employment Contract',
    title: 'Contract Pack',
    intent: 'Locks identity, reporting line, remuneration, probation and workplace into one reviewable employment contract.',
    controls: ['Identity verified', 'Role and department selected', 'Salary reviewed', 'Signature block prepared']
  },
  appointment_letter: {
    kicker: 'Appointment Letter',
    title: 'Appointment Command',
    intent: 'Confirms the appointment, start date, reporting line and acceptance language before the employee receives access.',
    controls: ['Start date selected', 'Manager selected', 'Employment type confirmed', 'Acceptance terms ready']
  },
  remuneration_addendum: {
    kicker: 'Remuneration Addendum',
    title: 'Compensation Review',
    intent: 'Focuses HR on salary, pay cadence, benefits, allowances, commission and effective date before print.',
    controls: ['Base pay captured', 'Benefits selected', 'Variable pay reviewed', 'Effective date selected']
  },
  onboarding_pack: {
    kicker: 'Onboarding Pack',
    title: 'First-Day Runway',
    intent: 'Builds the first-day checklist: documents, manager handoff, workplace model, systems access and policy acknowledgement.',
    controls: ['Employee identity ready', 'Department assigned', 'Manager handoff set', 'Workplace model selected']
  },
  warning_notice: {
    kicker: 'Warning Notice',
    title: 'Disciplinary Control',
    intent: 'Creates a controlled warning notice so HR records incident context, corrective action and follow-up governance.',
    controls: ['Employee identified', 'Reporting line selected', 'Review date selected', 'Authorized signatory ready']
  },
  verbal_warning_record: {
    kicker: 'Verbal Warning',
    title: 'Coaching Record',
    intent: 'Records verbal coaching, the incident, expected correction and the employee response before escalation.',
    controls: ['Incident captured', 'Manager confirmed', 'Employee response recorded', 'Follow-up date selected']
  },
  written_warning: {
    kicker: 'Written Warning',
    title: 'Formal Warning',
    intent: 'Issues a written warning with evidence, policy breach, corrective action and review governance.',
    controls: ['Evidence attached', 'Policy breach selected', 'Corrective action clear', 'Employee acknowledgement ready']
  },
  final_written_warning: {
    kicker: 'Final Warning',
    title: 'Final Control',
    intent: 'Records the final warning before possible suspension or dismissal with consequence language and proof.',
    controls: ['Prior warnings reviewed', 'Final consequence stated', 'Hearing path clear', 'HR authorization ready']
  },
  suspension_notice: {
    kicker: 'Suspension Notice',
    title: 'Suspension Control',
    intent: 'Issues a suspension notice with investigation posture, effective dates, pay status and hearing path.',
    controls: ['Suspension reason captured', 'Dates selected', 'Pay posture reviewed', 'Access restriction ready']
  },
  disciplinary_hearing_notice: {
    kicker: 'Disciplinary Hearing',
    title: 'Hearing Command',
    intent: 'Notifies the employee of allegations, evidence, representation rights and hearing schedule.',
    controls: ['Allegations listed', 'Evidence referenced', 'Hearing date selected', 'Representation rights visible']
  },
  dismissal_notice: {
    kicker: 'Dismissal Notice',
    title: 'Exit Enforcement',
    intent: 'Issues dismissal documentation with findings, effective date, appeal path, final pay and access revocation.',
    controls: ['Outcome recorded', 'Final pay reviewed', 'Appeal path included', 'Access revocation queued']
  },
  performance_improvement_plan: {
    kicker: 'Performance Plan',
    title: 'Performance Recovery',
    intent: 'Frames measurable improvement targets, manager support, review cadence and HR proof for performance governance.',
    controls: ['Role context selected', 'Manager selected', 'Milestones dated', 'Support commitments ready']
  },
  leave_approval_letter: {
    kicker: 'Leave Approval',
    title: 'Absence Decision',
    intent: 'Confirms approved leave dates, coverage accountability and employee acknowledgement for the absence ledger.',
    controls: ['Employee selected', 'Dates selected', 'Manager coverage selected', 'Decision proof ready']
  },
  exit_acceptance_letter: {
    kicker: 'Exit Acceptance',
    title: 'Exit Control',
    intent: 'Prepares final handover, asset return, final pay and access removal controls before the employee exits.',
    controls: ['Identity verified', 'Reporting line selected', 'Final date selected', 'Exit obligations ready']
  }
});

const ARTIFACT_FORM_DEFAULTS = Object.freeze({
  artifactType: 'employment_contract',
  firstName: '',
  surname: '',
  cellphone: '',
  nationality: '',
  nationalityCode: '',
  address: '',
  addressLatitude: '',
  addressLongitude: '',
  addressMapUrl: '',
  addressVerifiedAt: '',
  identityNumber: '',
  personalEmail: '',
  employeeName: '',
  roleTitle: '',
  department: '',
  startDate: '',
  employmentType: 'Permanent',
  baseSalary: '',
  payrollCountry: 'ZA',
  payDay: 25,
  payFrequency: 'Monthly',
  benefits: '',
  taxableBenefits: '',
  benefitDeductions: '',
  otherDeductions: '',
  employerBenefits: '',
  variablePay: '',
  reportingLine: '',
  workplace: '',
  probation: '3 months',
  effectiveDate: '',
  signatoryName: 'Wilson Khanyezi',
  relationsActionType: '',
  incidentDate: '',
  incidentSummary: '',
  policyBreach: '',
  correctiveAction: '',
  employeeResponse: '',
  hearingDate: '',
  reviewDate: '',
  outcome: ''
});

const DATE_FIELD_NAMES = Object.freeze(['startDate', 'endDate', 'effectiveDate', 'dueDate', 'visaExpiry', 'interviewDate', 'incidentDate', 'hearingDate', 'reviewDate', 'workDate', 'renewalDate', 'plannedPayDate', 'periodDate']);

const ROLE_OPTIONS = Object.freeze([
  'Chief Executive Officer',
  'Chief Financial Officer',
  'Chief Operating Officer',
  'Chief Technology Officer',
  'HR Manager',
  'People Operations Lead',
  'Finance Manager',
  'Sales Consultant',
  'Sales Executive',
  'Marketing Manager',
  'Digital Marketing Specialist',
  'Customer Success Manager',
  'Mechanic',
  'Senior Mechanic',
  'Workshop Manager',
  'Software Engineer',
  'Frontend Engineer',
  'Backend Engineer',
  'Data Engineer',
  'Product Manager',
  'Legal Counsel',
  'Operations Coordinator',
  'Executive Assistant',
  'Chief People Officer',
  'Recruitment Specialist',
  'Payroll Administrator',
  'Benefits Administrator',
  'Compliance Officer',
  'Risk Analyst',
  'Data Analyst',
  'Business Analyst',
  'Product Designer',
  'QA Engineer',
  'DevOps Engineer',
  'Customer Support Lead',
  'Account Executive',
  'Procurement Manager',
  'Office Administrator',
  'Security Officer',
  'Warehouse Supervisor',
  'Field Technician',
  'General Manager',
  'Branch Manager',
  'Office Manager',
  'Accountant',
  'Bookkeeper',
  'Accounts Payable Clerk',
  'Accounts Receivable Clerk',
  'Tax Specialist',
  'Internal Auditor',
  'Treasury Analyst',
  'Financial Controller',
  'Business Development Manager',
  'Key Account Manager',
  'Retail Sales Associate',
  'Store Manager',
  'Call Centre Agent',
  'Customer Support Specialist',
  'Implementation Specialist',
  'Service Desk Analyst',
  'Technical Support Engineer',
  'Network Engineer',
  'Systems Administrator',
  'Cloud Engineer',
  'Cybersecurity Analyst',
  'Machine Learning Engineer',
  'Database Administrator',
  'UX Designer',
  'UI Designer',
  'Content Strategist',
  'SEO Specialist',
  'Social Media Manager',
  'Brand Manager',
  'Campaign Manager',
  'Supply Chain Manager',
  'Logistics Coordinator',
  'Fleet Manager',
  'Driver',
  'Forklift Operator',
  'Inventory Controller',
  'Production Supervisor',
  'Manufacturing Operator',
  'Quality Control Inspector',
  'Health And Safety Officer',
  'Facilities Manager',
  'Electrician',
  'Plumber',
  'Civil Engineer',
  'Construction Project Manager',
  'Quantity Surveyor',
  'Architect',
  'Nurse',
  'Doctor',
  'Clinical Administrator',
  'Pharmacist',
  'Caregiver',
  'Teacher',
  'Lecturer',
  'Training Facilitator',
  'Learning And Development Specialist',
  'Research Analyst',
  'Laboratory Technician',
  'Compliance Manager',
  'Legal Secretary',
  'Paralegal',
  'Contract Manager',
  'Data Protection Officer',
  'Procurement Officer',
  'Buyer',
  'Receptionist',
  'Personal Assistant',
  'Cleaner',
  'Chef',
  'Waiter',
  'Hotel Manager',
  'Travel Consultant',
  'Real Estate Agent',
  'Property Manager',
  'Insurance Broker'
]);

const DEPARTMENT_OPTIONS = Object.freeze([
  'Executive',
  'Human Resources',
  'Finance',
  'Legal',
  'Engineering',
  'Product',
  'Sales',
  'Marketing',
  'Customer Success',
  'Operations',
  'Compliance',
  'Security',
  'Administration'
]);

const EMPLOYMENT_TYPE_OPTIONS = Object.freeze([
  'Permanent',
  'Fixed-term',
  'Probationary',
  'Part-time',
  'Internship',
  'Contractor',
  'Consultant',
  'Executive appointment'
]);

const PAY_FREQUENCY_OPTIONS = Object.freeze(['Monthly', 'Fortnightly', 'Weekly', 'Hourly', 'Commission-based', 'Milestone-based']);
const PAYROLL_COUNTRY_OPTIONS = Object.freeze(['ZA', 'US', 'UK', 'NG', 'KE', 'GH', 'BW']);
const ADDRESS_INTELLIGENCE_ANCHORS = Object.freeze([
  { city: 'Midrand', province: 'Gauteng', country: 'South Africa', lat: -25.9992, lng: 28.1263 },
  { city: 'Sandton', province: 'Gauteng', country: 'South Africa', lat: -26.1076, lng: 28.0567 },
  { city: 'Johannesburg', province: 'Gauteng', country: 'South Africa', lat: -26.2041, lng: 28.0473 },
  { city: 'Pretoria', province: 'Gauteng', country: 'South Africa', lat: -25.7479, lng: 28.2293 },
  { city: 'Cape Town', province: 'Western Cape', country: 'South Africa', lat: -33.9249, lng: 18.4241 },
  { city: 'Durban', province: 'KwaZulu-Natal', country: 'South Africa', lat: -29.8587, lng: 31.0218 },
  { city: 'Bloemfontein', province: 'Free State', country: 'South Africa', lat: -29.0852, lng: 26.1596 },
  { city: 'Gqeberha', province: 'Eastern Cape', country: 'South Africa', lat: -33.9608, lng: 25.6022 },
  { city: 'Polokwane', province: 'Limpopo', country: 'South Africa', lat: -23.9045, lng: 29.4689 },
  { city: 'Mbombela', province: 'Mpumalanga', country: 'South Africa', lat: -25.4753, lng: 30.9694 },
  { city: 'Mahikeng', province: 'North West', country: 'South Africa', lat: -25.8652, lng: 25.6442 },
  { city: 'Kimberley', province: 'Northern Cape', country: 'South Africa', lat: -28.7282, lng: 24.7499 }
]);
const PAYROLL_STATUS_OPTIONS = Object.freeze(['DRAFT', 'READY', 'APPROVED', 'PAID', 'HELD_IDENTITY_REVIEW', 'HELD_EXCEPTION']);
const BENEFIT_OPTIONS = Object.freeze([
  'Sovereign Founder Pack',
  'Executive Retention Pack',
  'Standard Employee Pack',
  'Field Operations Pack',
  'Remote Work Pack',
  'Medical aid',
  'Pension / retirement',
  'Group life cover',
  'Disability income cover',
  'Funeral cover',
  'Wellness programme',
  'Transport allowance',
  'Housing allowance',
  'Meal allowance',
  'Device allowance',
  'Data allowance',
  'Study assistance',
  'Commission plan',
  'Performance bonus',
  'Share option plan',
  'None'
]);
const WORKPLACE_OPTIONS = Object.freeze(['On-site', 'Hybrid', 'Remote', 'Client site', 'Field operations', 'Executive office']);
const RECRUITING_STAGE_OPTIONS = Object.freeze(['New', 'Screening', 'Interview', 'Technical assessment', 'Reference check', 'Offer', 'Hired', 'Rejected']);
const JOB_STATUS_OPTIONS = Object.freeze(['Draft', 'Approved', 'Open', 'On hold', 'Filled', 'Closed']);
const JOB_PRIORITY_OPTIONS = Object.freeze(['Critical', 'High', 'Normal', 'Low']);
const BENEFIT_STATUS_OPTIONS = Object.freeze(['Active', 'Pending approval', 'Paused', 'Closed']);
const BENEFIT_COVERAGE_OPTIONS = Object.freeze(['Employee only', 'Employee plus spouse', 'Employee plus family', 'Executive only', 'Department plan', 'Company wide']);
const PERFORMANCE_STATUS_OPTIONS = Object.freeze(['Draft', 'Pending employee review', 'Manager review', 'Approved', 'Needs improvement', 'Closed']);
const TIME_OFF_STATUS_OPTIONS = Object.freeze(['Pending', 'Approved', 'Denied', 'Cancelled']);
const LEAVE_TYPE_OPTIONS = Object.freeze(['Annual leave', 'Sick leave', 'Family responsibility', 'Unpaid leave', 'Study leave', 'Maternity leave', 'Paternity leave']);
const ID_TYPE_OPTIONS = Object.freeze(['South African ID', 'Passport', 'Asylum / refugee document', 'Permanent residence permit', 'Work visa']);
const RIGHT_TO_WORK_OPTIONS = Object.freeze(['Pending verification', 'Verified South African citizen', 'Verified permanent resident', 'Verified work visa', 'Expired / blocked']);
const VISA_TYPE_OPTIONS = Object.freeze(['Not applicable', 'Critical skills visa', 'General work visa', 'Intra-company transfer', 'Business visa', 'Permanent residence']);
const WORK_LOG_TYPE_OPTIONS = Object.freeze(['Daily work', 'Achievement', 'Sales activity', 'Customer work', 'Project delivery', 'Training', 'Attendance exception', 'Incident evidence']);
const PERFORMANCE_RISK_OPTIONS = Object.freeze(['None', 'Coaching required', 'Warning possible', 'Formal process active']);

const ZA_PAYROLL_2027 = Object.freeze({
  country: 'ZA',
  taxYear: '2027',
  defaultPayDay: 25,
  primaryRebate: 17820,
  uifMonthlyCeiling: 17712,
  uifRate: 0.01,
  brackets: [
    { upTo: 245100, base: 0, rate: 0.18, threshold: 0 },
    { upTo: 383100, base: 44118, rate: 0.26, threshold: 245100 },
    { upTo: 530200, base: 79998, rate: 0.31, threshold: 383100 },
    { upTo: 695800, base: 125599, rate: 0.36, threshold: 530200 },
    { upTo: 887000, base: 185215, rate: 0.39, threshold: 695800 },
    { upTo: 1878600, base: 259783, rate: 0.41, threshold: 887000 },
    { upTo: Number.POSITIVE_INFINITY, base: 666339, rate: 0.45, threshold: 1878600 }
  ]
});

const ROLE_INTELLIGENCE_LIBRARY = Object.freeze({
  'Chief Executive Officer': {
    department: 'Executive',
    duties: ['Set company strategy', 'Lead capital and stakeholder execution', 'Approve executive operating cadence'],
    kpis: ['Revenue growth', 'Runway', 'Strategic milestones', 'Leadership execution'],
    disciplinaryAnchors: ['Governance breach', 'Material misrepresentation', 'Failure to execute board mandate']
  },
  'HR Manager': {
    department: 'Human Resources',
    duties: ['Own workforce compliance', 'Run hiring and onboarding', 'Administer performance and employee relations'],
    kpis: ['Time to hire', 'Onboarding completion', 'Policy compliance', 'Employee record accuracy'],
    disciplinaryAnchors: ['Breach of confidentiality', 'Failure to follow disciplinary process', 'Unlawful record handling']
  },
  'People Operations Lead': {
    department: 'Human Resources',
    duties: ['Maintain HR operations', 'Coordinate people analytics', 'Improve employee lifecycle processes'],
    kpis: ['HR ticket resolution', 'Employee lifecycle completion', 'Benefits accuracy', 'Data hygiene'],
    disciplinaryAnchors: ['Data negligence', 'Unapproved policy deviation', 'Missed compliance controls']
  },
  'Software Engineer': {
    department: 'Engineering',
    duties: ['Build production software', 'Review code and tests', 'Resolve incidents and technical debt'],
    kpis: ['Delivery quality', 'System reliability', 'Security compliance', 'Cycle time'],
    disciplinaryAnchors: ['Security negligence', 'Repeated delivery failure', 'Unauthorized production change']
  },
  'Finance Manager': {
    department: 'Finance',
    duties: ['Manage financial controls', 'Prepare payroll/ledger reviews', 'Support budget and cash planning'],
    kpis: ['Close accuracy', 'Payroll exception rate', 'Budget variance', 'Audit readiness'],
    disciplinaryAnchors: ['Unauthorized payment', 'Ledger misstatement', 'Control bypass']
  },
  'Sales Executive': {
    department: 'Sales',
    duties: ['Manage pipeline', 'Close qualified deals', 'Maintain CRM evidence and customer handoff'],
    kpis: ['Pipeline value', 'Closed revenue', 'Win rate', 'Forecast accuracy'],
    disciplinaryAnchors: ['Misrepresentation to customer', 'CRM falsification', 'Unapproved discounting']
  },
  'Sales Consultant': {
    department: 'Sales',
    duties: ['Prospect and qualify leads', 'Run product consultations', 'Close sales and maintain CRM evidence'],
    kpis: ['Monthly sales target', 'Qualified pipeline', 'Conversion rate', 'Customer follow-up'],
    disciplinaryAnchors: ['False pipeline reporting', 'Failure to follow up customers', 'Unapproved discounting']
  },
  'Marketing Manager': {
    department: 'Marketing',
    duties: ['Own campaign calendar', 'Generate qualified demand', 'Measure channel performance'],
    kpis: ['Qualified leads', 'Campaign ROI', 'Conversion rate', 'Brand execution'],
    disciplinaryAnchors: ['Misuse of budget', 'Unapproved campaign claims', 'Failure to evidence results']
  },
  Mechanic: {
    department: 'Operations',
    duties: ['Diagnose and repair work orders', 'Record parts and job evidence', 'Maintain safety and quality controls'],
    kpis: ['Jobs completed', 'Comeback rate', 'Safety compliance', 'Turnaround time'],
    disciplinaryAnchors: ['Unsafe work', 'Unrecorded parts usage', 'Repeated comeback repairs']
  },
  'Workshop Manager': {
    department: 'Operations',
    duties: ['Allocate workshop jobs', 'Review mechanic quality', 'Manage parts and customer handover'],
    kpis: ['Workshop throughput', 'Comeback rate', 'Parts variance', 'Customer acceptance'],
    disciplinaryAnchors: ['Safety negligence', 'Inventory control failure', 'Unresolved customer complaints']
  },
  'Operations Coordinator': {
    department: 'Operations',
    duties: ['Coordinate daily operations', 'Track work orders', 'Escalate blockers and service failures'],
    kpis: ['Task completion', 'SLA adherence', 'Escalation speed', 'Operating accuracy'],
    disciplinaryAnchors: ['Negligent handoff', 'Repeated missed SLA', 'Unreported operational risk']
  }
});

const ROLE_FAMILY_PROFILES = Object.freeze([
  {
    match: /sales|account executive|business development|retail/i,
    department: 'Sales',
    duties: ['Build qualified pipeline', 'Manage customer conversations', 'Record CRM evidence and close revenue'],
    kpis: ['Closed revenue', 'Pipeline value', 'Win rate', 'Follow-up SLA'],
    disciplinaryAnchors: ['False pipeline reporting', 'Unapproved discounting', 'Failure to follow up customers']
  },
  {
    match: /marketing|brand|campaign|seo|content|social media/i,
    department: 'Marketing',
    duties: ['Plan campaigns', 'Generate qualified demand', 'Measure channel performance and brand execution'],
    kpis: ['Qualified leads', 'Campaign ROI', 'Conversion rate', 'Content delivery'],
    disciplinaryAnchors: ['Misuse of budget', 'Unapproved public claims', 'Failure to evidence campaign results']
  },
  {
    match: /engineer|developer|devops|cloud|database|qa|cyber|security analyst|machine learning/i,
    department: 'Engineering',
    duties: ['Deliver production systems', 'Maintain secure evidence of work', 'Resolve incidents and technical risk'],
    kpis: ['Delivery quality', 'Defect rate', 'System reliability', 'Security compliance'],
    disciplinaryAnchors: ['Unauthorized production change', 'Security negligence', 'Repeated delivery failure']
  },
  {
    match: /finance|accountant|bookkeeper|payroll|tax|auditor|treasury|controller/i,
    department: 'Finance',
    duties: ['Maintain accurate financial records', 'Operate payroll and controls', 'Prepare audit-ready evidence'],
    kpis: ['Ledger accuracy', 'Payroll exception rate', 'Close timeliness', 'Audit readiness'],
    disciplinaryAnchors: ['Unauthorized payment', 'Ledger misstatement', 'Control bypass']
  },
  {
    match: /hr|people|recruit|benefits|learning|training/i,
    department: 'Human Resources',
    duties: ['Maintain employee lifecycle controls', 'Run hiring and performance evidence', 'Protect HR vault records'],
    kpis: ['Verified records', 'Time to hire', 'Case closure', 'Employee lifecycle completion'],
    disciplinaryAnchors: ['Breach of confidentiality', 'Unlawful record handling', 'Failure to follow process']
  },
  {
    match: /mechanic|technician|workshop|operator|production|quality|field|electrician|plumber|construction|fleet|driver|logistics|warehouse|inventory|supply chain/i,
    department: 'Operations',
    duties: ['Execute work orders', 'Record operational evidence', 'Maintain safety, quality and customer handover'],
    kpis: ['Jobs completed', 'SLA adherence', 'Safety compliance', 'Quality acceptance'],
    disciplinaryAnchors: ['Unsafe work', 'Unrecorded work evidence', 'Repeated service failure']
  },
  {
    match: /customer|support|service desk|implementation|success|call centre/i,
    department: 'Customer Success',
    duties: ['Resolve customer work', 'Maintain service evidence', 'Escalate customer and product risks'],
    kpis: ['Resolution time', 'Customer satisfaction', 'Escalation quality', 'Retention signals'],
    disciplinaryAnchors: ['Customer neglect', 'Unrecorded support outcome', 'Escalation failure']
  },
  {
    match: /legal|compliance|risk|paralegal|contract|data protection/i,
    department: 'Legal',
    duties: ['Protect legal/compliance posture', 'Maintain case and contract evidence', 'Escalate regulatory risk'],
    kpis: ['Case closure', 'Contract turnaround', 'Risk remediation', 'Audit evidence'],
    disciplinaryAnchors: ['Confidentiality breach', 'Missed regulatory control', 'Unapproved legal commitment']
  },
  {
    match: /doctor|nurse|clinical|pharmacist|caregiver|health/i,
    department: 'Clinical Operations',
    duties: ['Deliver compliant care/service', 'Maintain clinical evidence', 'Escalate patient and safety risk'],
    kpis: ['Care quality', 'Clinical documentation', 'Safety compliance', 'Response time'],
    disciplinaryAnchors: ['Unsafe care', 'Missing clinical record', 'Policy breach']
  },
  {
    match: /teacher|lecturer|education|facilitator|research|laboratory/i,
    department: 'Education And Research',
    duties: ['Deliver learning/research outcomes', 'Track learner or research evidence', 'Maintain quality standards'],
    kpis: ['Outcome completion', 'Assessment quality', 'Evidence hygiene', 'Stakeholder feedback'],
    disciplinaryAnchors: ['Assessment negligence', 'Research integrity breach', 'Unrecorded learner evidence']
  },
  {
    match: /chef|waiter|hotel|hospitality|travel|property|real estate|reception|assistant|administrator|cleaner/i,
    department: 'Administration',
    duties: ['Operate assigned service workflow', 'Record service evidence', 'Maintain workplace standards'],
    kpis: ['Task completion', 'Service quality', 'Attendance', 'Customer or internal feedback'],
    disciplinaryAnchors: ['Attendance breach', 'Service negligence', 'Policy non-compliance']
  }
]);

const ROLE_FAMILY_TARGETS = Object.freeze([
  {
    match: /sales|account executive|business development|retail/i,
    targets: ['Closed revenue', 'Qualified pipeline', 'CRM evidence hygiene', 'Customer follow-up SLA'],
    metrics: ['Revenue closed', 'Pipeline value', 'Win rate', 'Follow-up completion'],
    recommendation: 'Use CRM evidence, customer follow-up, pipeline quality and closed revenue to decide coaching, commission or corrective action.'
  },
  {
    match: /mechanic|technician|workshop|operator|field|driver|logistics|warehouse|production/i,
    targets: ['Completed work orders', 'Quality acceptance', 'Safety checklist', 'Turnaround time'],
    metrics: ['Jobs completed', 'Rework rate', 'Safety compliance', 'SLA adherence'],
    recommendation: 'Compare daily work logs, safety evidence, quality acceptance and customer handover before performance action.'
  },
  {
    match: /engineer|developer|devops|cloud|database|qa|cyber|machine learning/i,
    targets: ['Delivered work', 'Defect rate', 'Security compliance', 'Incident response'],
    metrics: ['Cycle time', 'Defect rate', 'Test coverage', 'Production stability'],
    recommendation: 'Review tickets, peer reviews, incident evidence, security posture and production reliability before reward or discipline.'
  },
  {
    match: /finance|accountant|bookkeeper|payroll|tax|auditor|treasury/i,
    targets: ['Ledger accuracy', 'Payroll controls', 'Close timeline', 'Exception resolution'],
    metrics: ['Error rate', 'Close timeliness', 'Payroll holds', 'Audit readiness'],
    recommendation: 'Review ledger accuracy, payroll holds, exception closure and audit evidence before performance or remuneration changes.'
  },
  {
    match: /hr|people|recruit|benefits|learning|training/i,
    targets: ['Verified records', 'Time to hire', 'Employee relations closure', 'Payroll readiness'],
    metrics: ['Record completeness', 'Time to hire', 'Case closure', 'Payroll exceptions'],
    recommendation: 'Prioritize identity vault completeness, hiring cycle time, employee-relations proof and payroll exception reduction.'
  },
  {
    match: /marketing|brand|campaign|seo|content|social media/i,
    targets: ['Qualified demand', 'Campaign ROI', 'Conversion rate', 'Brand quality'],
    metrics: ['Leads generated', 'ROI', 'Conversion rate', 'Delivery cadence'],
    recommendation: 'Review campaign evidence, spend discipline, conversion data and brand-risk posture before reward or corrective action.'
  }
]);

const ROLE_COMPENSATION_BANDS = Object.freeze([
  { match: /chief|director|general manager/i, min: 90000, max: 220000 },
  { match: /manager|lead|head|controller/i, min: 45000, max: 95000 },
  { match: /engineer|developer|architect|data scientist|cyber/i, min: 35000, max: 120000 },
  { match: /sales|account executive|business development/i, min: 18000, max: 65000 },
  { match: /finance|accountant|payroll|tax|auditor/i, min: 22000, max: 80000 },
  { match: /mechanic|technician|operator|driver|warehouse|production/i, min: 12000, max: 45000 },
  { match: /nurse|doctor|clinical|pharmacist/i, min: 25000, max: 140000 },
  { match: /teacher|lecturer|training|facilitator/i, min: 18000, max: 70000 },
  { match: /assistant|administrator|reception|support|clerk/i, min: 10000, max: 35000 }
]);

const WORK_LOG_TYPE_WORKFLOWS = Object.freeze({
  'Daily work': { achievementType: 'Task evidence', impactScore: 50, performanceScore: 50, status: 'RECORDED' },
  Achievement: { achievementType: 'Achievement proof', impactScore: 80, performanceScore: 85, status: 'MANAGER_REVIEW' },
  'Sales activity': { achievementType: 'CRM / revenue evidence', impactScore: 75, performanceScore: 75, status: 'MANAGER_REVIEW' },
  'Customer work': { achievementType: 'Customer outcome', impactScore: 70, performanceScore: 70, status: 'MANAGER_REVIEW' },
  'Project delivery': { achievementType: 'Delivery milestone', impactScore: 85, performanceScore: 80, status: 'MANAGER_REVIEW' },
  Training: { achievementType: 'Learning evidence', impactScore: 55, performanceScore: 60, status: 'RECORDED' },
  'Attendance exception': { achievementType: 'Attendance proof', impactScore: 20, performanceScore: 30, status: 'MANAGER_REVIEW' },
  'Incident evidence': { achievementType: 'Incident record', impactScore: 10, performanceScore: 20, status: 'MANAGER_REVIEW' }
});

const ROLE_TARGET_LIBRARY = Object.freeze({
  'Sales Consultant': {
    targets: ['R monthly closed revenue', 'Qualified pipeline coverage', 'CRM evidence hygiene', 'Customer follow-up SLA'],
    metrics: ['Revenue closed', 'Pipeline value', 'Win rate', 'Follow-up completion'],
    recommendation: 'Review sales target, pipeline quality, customer follow-up and CRM evidence before coaching or commission action.'
  },
  'Sales Executive': {
    targets: ['Closed revenue', 'Forecast accuracy', 'Opportunity quality', 'Customer handoff'],
    metrics: ['Closed revenue', 'Pipeline value', 'Forecast accuracy', 'Win rate'],
    recommendation: 'Coach forecast discipline and insist every opportunity has verified CRM evidence.'
  },
  Mechanic: {
    targets: ['Jobs completed', 'Comeback rate', 'Safety checklist', 'Parts accuracy'],
    metrics: ['Repair quality', 'Turnaround time', 'Safety compliance', 'Customer acceptance'],
    recommendation: 'Compare completed jobs, rework, safety checks and evidence photos before performance action.'
  },
  'Software Engineer': {
    targets: ['Delivered work', 'Defect rate', 'Security compliance', 'Incident response'],
    metrics: ['Cycle time', 'Defect rate', 'Test coverage', 'Production stability'],
    recommendation: 'Review delivered tickets, peer review quality, incident evidence and production reliability.'
  },
  'HR Manager': {
    targets: ['Verified records', 'Hiring cycle', 'Employee relations closure', 'Payroll readiness'],
    metrics: ['Record completeness', 'Time to hire', 'Case closure', 'Payroll exceptions'],
    recommendation: 'Prioritize identity vault completion, payroll exceptions and unresolved employee-relations cases.'
  },
  default: {
    targets: ['Attendance', 'Task completion', 'Quality of work', 'Evidence hygiene'],
    metrics: ['Attendance', 'Task completion', 'Quality of work', 'Manager feedback'],
    recommendation: 'Review daily work evidence, attendance, quality and manager feedback before any HR decision.'
  }
});

const RECRUITING_STAGE_WORKFLOWS = Object.freeze({
  New: {
    title: 'New Applicant Intake',
    evidence: ['CV received', 'Identity reference captured', 'Consent to process information'],
    nextActions: ['Screen minimum requirements', 'Check right-to-work signal', 'Assign recruiter']
  },
  Screening: {
    title: 'Screening Control',
    evidence: ['Phone screen notes', 'Salary expectation', 'Availability', 'Role fit decision'],
    nextActions: ['Score screening', 'Reject or move to interview', 'Record risks']
  },
  Interview: {
    title: 'Interview Evidence',
    evidence: ['Interview date', 'Panel members', 'Scorecard', 'Culture and role-fit notes'],
    nextActions: ['Capture scorecard', 'Compare against role KPIs', 'Move to assessment or offer']
  },
  'Technical assessment': {
    title: 'Assessment Proof',
    evidence: ['Assessment link/result', 'Reviewer score', 'Work sample', 'Evidence file reference'],
    nextActions: ['Record assessment score', 'Attach evidence reference', 'Decide next stage']
  },
  'Reference check': {
    title: 'Reference And Background',
    evidence: ['Reference contact', 'Employment confirmation', 'Integrity notes', 'Background status'],
    nextActions: ['Complete reference call', 'Verify identity/right-to-work', 'Prepare offer pack']
  },
  Offer: {
    title: 'Offer Control',
    evidence: ['Offer amount', 'Benefits package', 'Start date', 'Approval authority'],
    nextActions: ['Generate appointment letter', 'Send offer', 'Prepare onboarding']
  },
  Hired: {
    title: 'Hire Conversion',
    evidence: ['Accepted offer', 'Signed contract', 'Identity verified', 'Onboarding pack'],
    nextActions: ['Create employee record', 'Schedule onboarding', 'Provision access']
  },
  Rejected: {
    title: 'Closed Candidate',
    evidence: ['Decision reason', 'Reviewer notes', 'Communication sent'],
    nextActions: ['Archive record', 'Preserve evidence', 'Close requisition impact']
  }
});

const BENEFIT_PLAN_LIBRARY = Object.freeze({
  'Medical aid': { description: 'Health-cover contribution with eligibility and payroll deduction tracking.', employerDefault: 1800, employeeDefault: 650 },
  'Pension / retirement': { description: 'Retirement contribution plan linked to monthly payroll and employee eligibility.', employerDefault: 1200, employeeDefault: 800 },
  'Group life cover': { description: 'Life insurance benefit linked to employee category, beneficiary record and payroll eligibility.', employerDefault: 220, employeeDefault: 0 },
  'Disability income cover': { description: 'Income-protection benefit for long-term disability risk and workforce continuity.', employerDefault: 340, employeeDefault: 80 },
  'Funeral cover': { description: 'Funeral assistance plan with beneficiary controls and payroll-linked eligibility.', employerDefault: 140, employeeDefault: 35 },
  'Wellness programme': { description: 'Employee assistance, counselling and wellness benefit with utilization governance.', employerDefault: 180, employeeDefault: 0 },
  'Transport allowance': { description: 'Monthly commute support for approved roles, shifts or field operations.', employerDefault: 750, employeeDefault: 0 },
  'Housing allowance': { description: 'Housing support allowance with role eligibility and tax visibility.', employerDefault: 1500, employeeDefault: 0 },
  'Meal allowance': { description: 'Meal support for shifts, travel or field operations with monthly exposure tracking.', employerDefault: 450, employeeDefault: 0 },
  'Device allowance': { description: 'Device or laptop support for approved work equipment obligations.', employerDefault: 500, employeeDefault: 0 },
  'Data allowance': { description: 'Connectivity allowance for remote, hybrid or field employees.', employerDefault: 350, employeeDefault: 0 },
  'Study assistance': { description: 'Education support with completion evidence, clawback rules and manager approval.', employerDefault: 1000, employeeDefault: 0 },
  'Commission plan': { description: 'Variable pay plan tied to role KPIs, targets and payout rules.', employerDefault: 0, employeeDefault: 0 },
  'Performance bonus': { description: 'Performance incentive linked to documented scorecards and approved targets.', employerDefault: 0, employeeDefault: 0 },
  'Share option plan': { description: 'Long-term incentive plan with vesting, eligibility, governance and board approval controls.', employerDefault: 0, employeeDefault: 0 },
  None: { description: 'No benefit plan selected.', employerDefault: 0, employeeDefault: 0 }
});

const BENEFIT_PACKAGE_LIBRARY = Object.freeze({
  'Sovereign Founder Pack': {
    description: 'Founder-grade retention package with healthcare, retirement, life cover, disability protection, wellness and connectivity.',
    provider: 'Wilsy OS Benefits Vault',
    coverage: 'Executive only',
    eligibilityRule: 'Executives only',
    waitingPeriod: 'None',
    taxable: 'Payroll review required',
    payrollDeductionCode: 'BEN-SOV-FOUNDER',
    items: ['Medical aid', 'Pension / retirement', 'Group life cover', 'Disability income cover', 'Wellness programme', 'Data allowance']
  },
  'Executive Retention Pack': {
    description: 'Executive benefit bundle for senior leadership continuity and auditable payroll value.',
    provider: 'Wilsy OS Benefits Vault',
    coverage: 'Executive only',
    eligibilityRule: 'Executives only',
    waitingPeriod: 'None',
    taxable: 'Payroll review required',
    payrollDeductionCode: 'BEN-EXEC-RET',
    items: ['Medical aid', 'Pension / retirement', 'Group life cover', 'Disability income cover']
  },
  'Standard Employee Pack': {
    description: 'Default employee package with medical, retirement, life cover and wellness support.',
    provider: 'Wilsy OS Benefits Vault',
    coverage: 'Employee only',
    eligibilityRule: 'All active employees',
    waitingPeriod: 'After probation',
    taxable: 'Payroll review required',
    payrollDeductionCode: 'BEN-STD-EMP',
    items: ['Medical aid', 'Pension / retirement', 'Group life cover', 'Wellness programme']
  },
  'Field Operations Pack': {
    description: 'Field-worker package with transport, meal, data, device and funeral coverage for operational continuity.',
    provider: 'Wilsy OS Benefits Vault',
    coverage: 'Department plan',
    eligibilityRule: 'Department only',
    waitingPeriod: '30 days',
    taxable: 'Payroll review required',
    payrollDeductionCode: 'BEN-FIELD-OPS',
    items: ['Transport allowance', 'Meal allowance', 'Data allowance', 'Device allowance', 'Funeral cover']
  },
  'Remote Work Pack': {
    description: 'Remote-work productivity bundle with data, device, wellness and study assistance controls.',
    provider: 'Wilsy OS Benefits Vault',
    coverage: 'Company wide',
    eligibilityRule: 'All active employees',
    waitingPeriod: 'None',
    taxable: 'Payroll review required',
    payrollDeductionCode: 'BEN-REMOTE-WORK',
    items: ['Data allowance', 'Device allowance', 'Wellness programme', 'Study assistance']
  }
});

/**
 * @function uniqueOptions
 * @description Merges option sources into a stable searchable list.
 * @param {...Array<string>} groups - Option groups.
 * @returns {Array<string>} Unique options.
 * @collaboration HR controls should make good selections easy instead of forcing fragile free typing.
 */
const uniqueOptions = (...groups) => [...new Set(groups.flat().map(option => String(option || '').trim()).filter(Boolean))];

/**
 * @function findEmployeeByDisplay
 * @description Resolves an employee row from a display name, email or id.
 * @param {Array<Object>} employees - Employee rows.
 * @param {string} value - Selected field value.
 * @returns {Object|null} Matching employee.
 * @collaboration HR forms should inherit employee department, role and identity data from the ledger when a person is selected.
 */
const findEmployeeByDisplay = (employees = [], value = '') => {
  const needle = String(value || '').trim().toLowerCase();
  if (!needle) return null;
  return employees.find(employee => (
    [employee.id, employee.employeeId, employee.name, employee.employeeName, employee.email]
      .map(item => String(item || '').trim().toLowerCase())
      .includes(needle)
  )) || null;
};

/**
 * @function resolveBenefitPackage
 * @description Resolves a benefit package or falls back to a single benefit plan.
 * @param {string} value - Benefit package or benefit plan name.
 * @returns {Object} Package packet with itemized plans.
 * @collaboration HR benefits should behave like governed payroll packages, not a manually typed memo field.
 */
const resolveBenefitPackage = (value = '') => {
  const name = String(value || 'None').trim() || 'None';
  const packagePlan = BENEFIT_PACKAGE_LIBRARY[name];
  if (packagePlan) {
    return {
      name,
      isPackage: true,
      ...packagePlan,
      plans: packagePlan.items.map(item => ({ name: item, ...(BENEFIT_PLAN_LIBRARY[item] || BENEFIT_PLAN_LIBRARY.None) }))
    };
  }
  const singlePlan = BENEFIT_PLAN_LIBRARY[name] || BENEFIT_PLAN_LIBRARY.None;
  return {
    name: BENEFIT_PLAN_LIBRARY[name] ? name : 'None',
    isPackage: false,
    description: singlePlan.description,
    provider: '',
    coverage: '',
    eligibilityRule: '',
    waitingPeriod: '',
    taxable: 'Payroll review required',
    payrollDeductionCode: name && name !== 'None' ? `BEN-${name.replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '').toUpperCase()}` : '',
    items: name === 'None' ? [] : [name],
    plans: name === 'None' ? [] : [{ name, ...singlePlan }]
  };
};

const FIELD_CONFIG = Object.freeze({
  employee: [
    { field: 'name', label: 'Full name', required: true },
    { field: 'email', label: 'Work email', type: 'email', required: true },
    { field: 'idType', label: 'Identity type', control: 'select', options: ID_TYPE_OPTIONS, required: true },
    { field: 'identityNumber', label: 'SA ID / identity number', inputMode: 'numeric' },
    { field: 'passportNumber', label: 'Passport number' },
    { field: 'nationality', label: 'Nationality', control: 'countryLookup' },
    { field: 'rightToWorkStatus', label: 'Right to work', control: 'select', options: RIGHT_TO_WORK_OPTIONS },
    { field: 'visaType', label: 'Visa type', control: 'select', options: VISA_TYPE_OPTIONS },
    { field: 'visaExpiry', label: 'Visa expiry', type: 'date' },
    { field: 'taxNumber', label: 'Tax number', inputMode: 'numeric' },
    { field: 'address', label: 'Residential address', control: 'addressLookup', required: true },
    { field: 'addressLatitude', label: 'Address latitude', type: 'number', inputMode: 'decimal' },
    { field: 'addressLongitude', label: 'Address longitude', type: 'number', inputMode: 'decimal' },
    { field: 'proofOfResidenceReference', label: 'Proof of residence reference' },
    { field: 'department', label: 'Department', control: 'datalist', optionSet: 'departments' },
    { field: 'position', label: 'Role', control: 'datalist', optionSet: 'roles' },
    { field: 'manager', label: 'Reporting line', control: 'datalist', optionSet: 'managers' },
    { field: 'location', label: 'Workplace', control: 'select', options: WORKPLACE_OPTIONS },
    { field: 'leaveEntitlement', label: 'Annual leave entitlement', type: 'number', inputMode: 'numeric' },
    { field: 'status', label: 'Status', control: 'select', options: ['ACTIVE', 'ONBOARDING', 'PROBATION', 'SUSPENDED', 'EXITED'] }
  ],
  candidate: [
    { field: 'name', label: 'Candidate name', required: true },
    { field: 'email', label: 'Email', type: 'email' },
    { field: 'phone', label: 'Mobile number', type: 'tel', inputMode: 'tel' },
    { field: 'idType', label: 'Identity type', control: 'select', options: ID_TYPE_OPTIONS },
    { field: 'identityNumber', label: 'SA ID / identity number', inputMode: 'numeric' },
    { field: 'passportNumber', label: 'Passport number' },
    { field: 'nationality', label: 'Nationality', control: 'countryLookup' },
    { field: 'rightToWorkStatus', label: 'Right to work', control: 'select', options: RIGHT_TO_WORK_OPTIONS },
    { field: 'address', label: 'Residential address', control: 'addressLookup' },
    { field: 'addressLatitude', label: 'Address latitude', type: 'number', inputMode: 'decimal' },
    { field: 'addressLongitude', label: 'Address longitude', type: 'number', inputMode: 'decimal' },
    { field: 'position', label: 'Target role', control: 'datalist', optionSet: 'roles' },
    { field: 'stage', label: 'Pipeline stage', control: 'select', options: RECRUITING_STAGE_OPTIONS },
    { field: 'assessmentScore', label: 'Assessment score', type: 'number', inputMode: 'decimal' },
    { field: 'assessmentEvidence', label: 'Evidence reference' },
    { field: 'interviewDate', label: 'Interview date', type: 'date' },
    { field: 'status', label: 'Decision status', control: 'select', options: ['ACTIVE', 'SHORTLISTED', 'OFFER', 'HIRED', 'REJECTED'] },
    { field: 'expectedSalary', label: 'Expected salary', type: 'number', inputMode: 'decimal' }
  ],
  jobOpening: [
    { field: 'title', label: 'Role title', control: 'datalist', optionSet: 'roles', required: true },
    { field: 'department', label: 'Department', control: 'datalist', optionSet: 'departments', required: true },
    { field: 'location', label: 'Workplace model', control: 'select', options: WORKPLACE_OPTIONS },
    { field: 'status', label: 'Opening status', control: 'select', options: JOB_STATUS_OPTIONS },
    { field: 'priority', label: 'Hiring priority', control: 'select', options: JOB_PRIORITY_OPTIONS },
    { field: 'headcount', label: 'Headcount needed', type: 'number', inputMode: 'numeric' },
    { field: 'salaryMin', label: 'Salary band min', type: 'number', inputMode: 'decimal' },
    { field: 'salaryMax', label: 'Salary band max', type: 'number', inputMode: 'decimal' }
  ],
  payroll: [
    { field: 'employeeName', label: 'Employee', control: 'datalist', optionSet: 'employees' },
    { field: 'payrollCountry', label: 'Payroll country', control: 'select', options: PAYROLL_COUNTRY_OPTIONS },
    { field: 'period', label: 'Payroll period', placeholder: 'June 2026' },
    { field: 'payrollMonth', label: 'Payroll month', type: 'number', inputMode: 'numeric' },
    { field: 'payrollYear', label: 'Payroll year', type: 'number', inputMode: 'numeric' },
    { field: 'payDay', label: 'Pay day', type: 'number', inputMode: 'numeric' },
    { field: 'plannedPayDate', label: 'Planned pay date', type: 'date' },
    { field: 'grossPay', label: 'Gross pay', type: 'number', inputMode: 'decimal' },
    { field: 'benefits', label: 'Benefit package', control: 'benefitPackagePicker' },
    { field: 'taxableBenefits', label: 'Taxable benefits', type: 'number', inputMode: 'decimal' },
    { field: 'preTaxDeductions', label: 'Pre-tax deductions', type: 'number', inputMode: 'decimal' },
    { field: 'benefitDeductions', label: 'Benefit deductions', type: 'number', inputMode: 'decimal' },
    { field: 'otherDeductions', label: 'Other deductions', type: 'number', inputMode: 'decimal' },
    { field: 'employerBenefits', label: 'Employer benefits', type: 'number', inputMode: 'decimal' },
    { field: 'netPay', label: 'Net pay', type: 'number', inputMode: 'decimal' },
    { field: 'status', label: 'Payroll status', control: 'select', options: PAYROLL_STATUS_OPTIONS }
  ],
  benefit: [
    { field: 'name', label: 'Benefit package', control: 'benefitPackagePicker', required: true },
    { field: 'provider', label: 'Provider / administrator' },
    { field: 'policyNumber', label: 'Policy / plan number' },
    { field: 'status', label: 'Status', control: 'select', options: BENEFIT_STATUS_OPTIONS },
    { field: 'coverage', label: 'Coverage', control: 'select', options: BENEFIT_COVERAGE_OPTIONS },
    { field: 'eligibilityRule', label: 'Eligibility rule', control: 'select', options: ['All active employees', 'Permanent staff only', 'Executives only', 'Department only', 'After probation', 'Custom approval'] },
    { field: 'waitingPeriod', label: 'Waiting period', control: 'select', options: ['None', '30 days', '3 months', '6 months', 'After probation'] },
    { field: 'eligibleEmployees', label: 'Eligible employees', type: 'number', inputMode: 'numeric' },
    { field: 'employerContribution', label: 'Employer monthly contribution', type: 'number', inputMode: 'decimal' },
    { field: 'employeeContribution', label: 'Employee monthly contribution', type: 'number', inputMode: 'decimal' },
    { field: 'cost', label: 'Monthly employer cost', type: 'number', inputMode: 'decimal' },
    { field: 'taxable', label: 'Tax treatment', control: 'select', options: ['Taxable benefit', 'Non-taxable', 'Payroll review required'] },
    { field: 'payrollDeductionCode', label: 'Payroll deduction code' },
    { field: 'effectiveDate', label: 'Effective date', type: 'date' },
    { field: 'renewalDate', label: 'Renewal date', type: 'date' }
  ],
  performanceReview: [
    { field: 'employeeName', label: 'Employee', control: 'datalist', optionSet: 'employees' },
    { field: 'reviewerName', label: 'Reviewer', control: 'datalist', optionSet: 'managers' },
    { field: 'roleTitle', label: 'Role being reviewed', control: 'datalist', optionSet: 'roles' },
    { field: 'rating', label: 'Rating', control: 'select', options: ['1', '2', '3', '4', '5'] },
    { field: 'period', label: 'Review period', placeholder: 'Q2 2026' },
    { field: 'goalsMet', label: 'Goals met', type: 'number', inputMode: 'numeric' },
    { field: 'goalsTotal', label: 'Total goals', type: 'number', inputMode: 'numeric' },
    { field: 'attendanceScore', label: 'Attendance score', type: 'number', inputMode: 'numeric' },
    { field: 'taskScore', label: 'Task score', type: 'number', inputMode: 'numeric' },
    { field: 'qualityScore', label: 'Quality score', type: 'number', inputMode: 'numeric' },
    { field: 'customerScore', label: 'Customer / stakeholder score', type: 'number', inputMode: 'numeric' },
    { field: 'roleTargetEvidence', label: 'Role target evidence' },
    { field: 'managerRecommendation', label: 'Manager recommendation' },
    { field: 'disciplinaryRisk', label: 'Disciplinary risk', control: 'select', options: PERFORMANCE_RISK_OPTIONS },
    { field: 'status', label: 'Review status', control: 'select', options: PERFORMANCE_STATUS_OPTIONS },
    { field: 'dueDate', label: 'Next review date', type: 'date' }
  ],
  employeeWorkLog: [
    { field: 'employeeName', label: 'Employee', control: 'datalist', optionSet: 'employees', required: true },
    { field: 'workDate', label: 'Work date', type: 'date', required: true },
    { field: 'workType', label: 'Work type', control: 'select', options: WORK_LOG_TYPE_OPTIONS },
    { field: 'achievementType', label: 'Achievement / evidence type' },
    { field: 'evidenceReference', label: 'Evidence reference' },
    { field: 'impactScore', label: 'Impact score', type: 'number', inputMode: 'numeric' },
    { field: 'performanceScore', label: 'Performance score', type: 'number', inputMode: 'numeric' },
    { field: 'description', label: 'Work evidence summary' },
    { field: 'status', label: 'Evidence status', control: 'select', options: ['RECORDED', 'MANAGER_REVIEW', 'VERIFIED', 'DISPUTED'] }
  ],
  employeeRelations: [
    { field: 'employeeName', label: 'Employee', control: 'datalist', optionSet: 'employees', required: true },
    { field: 'relationsActionType', label: 'Relations action', control: 'select', options: ['Verbal warning', 'Written warning', 'Final written warning', 'Suspension', 'Disciplinary hearing', 'Dismissal', 'Performance improvement plan'] },
    { field: 'incidentDate', label: 'Incident date', type: 'date' },
    { field: 'policyBreach', label: 'Policy / duty breached' },
    { field: 'incidentSummary', label: 'Incident evidence summary' },
    { field: 'correctiveAction', label: 'Corrective action / sanction' },
    { field: 'employeeResponse', label: 'Employee response' },
    { field: 'hearingDate', label: 'Hearing / review date', type: 'date' },
    { field: 'outcome', label: 'Outcome / next step' },
    { field: 'status', label: 'Case status', control: 'select', options: ['DRAFT', 'ISSUED', 'EMPLOYEE_RESPONSE_PENDING', 'HEARING_SCHEDULED', 'CLOSED'] }
  ],
  timeOff: [
    { field: 'employeeName', label: 'Employee', control: 'datalist', optionSet: 'employees' },
    { field: 'type', label: 'Leave type', control: 'select', options: LEAVE_TYPE_OPTIONS },
    { field: 'startDate', label: 'Start date', type: 'date' },
    { field: 'endDate', label: 'End date', type: 'date' },
    { field: 'leaveBalance', label: 'Current leave balance', type: 'number', inputMode: 'decimal' },
    { field: 'workLogConflict', label: 'Work log conflict', control: 'select', options: ['No conflict found', 'Timesheet exists', 'Shift roster conflict', 'Attendance conflict'] },
    { field: 'status', label: 'Decision status', control: 'select', options: TIME_OFF_STATUS_OPTIONS },
    { field: 'reason', label: 'Reason' }
  ]
});

/**
 * @function readBrowserUser
 * @description Reads the current operator identity from Wilsy OS browser storage.
 * @returns {Object} Stored user packet.
 * @collaboration HR profile identity should reuse the OS session instead of hardcoding operator names.
 */
const readBrowserUser = () => {
  if (typeof window === 'undefined') return {};
  try {
    const raw = window.localStorage.getItem('wilsy_user') || window.localStorage.getItem('userData') || window.localStorage.getItem('user');
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
};

/**
 * @function resolveOperatorName
 * @description Resolves the HR operator display name from auth state and browser identity.
 * @param {Object} user - Authenticated user.
 * @returns {string} Operator display name.
 * @collaboration Every Wilsy OS dashboard must show the same operator profile signal.
 */
const resolveOperatorName = (user = {}) => (
  user?.name
  || user?.fullName
  || user?.displayName
  || [user?.firstName, user?.lastName].filter(Boolean).join(' ')
  || user?.email
  || 'HR Operator'
);

/**
 * @function isDateField
 * @description Determines whether an HR form field should open a calendar picker.
 * @param {string} field - Field name.
 * @returns {boolean} True when field is a date input.
 * @collaboration HR operators should select dates from a calendar instead of typing fragile free-form date strings.
 */
const isDateField = (field = '') => DATE_FIELD_NAMES.includes(field);

/**
 * @function normalizeDateInputValue
 * @description Converts stored HR date values into native date-input format.
 * @param {unknown} value - Raw value.
 * @returns {string} YYYY-MM-DD value or empty string.
 * @collaboration Native date pickers require strict input values while the backend may return ISO strings.
 */
const normalizeDateInputValue = (value) => {
  if (!value) return '';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return String(value).slice(0, 10);
  return date.toISOString().slice(0, 10);
};

/**
 * @function splitEmployeeName
 * @description Splits an employee display name into first name and surname for controlled HR artifacts.
 * @param {string} value - Employee display name.
 * @returns {Object} First name and surname.
 * @collaboration HR contracts should collect explicit identity fields instead of relying on one loose display string.
 */
const splitEmployeeName = (value = '') => {
  const parts = String(value || '').trim().split(/\s+/).filter(Boolean);
  return {
    firstName: parts[0] || '',
    surname: parts.slice(1).join(' ')
  };
};

/**
 * @function isEmailLike
 * @description Detects when a display value is an email address rather than a human legal name.
 * @param {string} value - Candidate value.
 * @returns {boolean} True when the value looks like an email address.
 * @collaboration Contract packs must never turn a login email into an employee first name.
 */
const isEmailLike = (value = '') => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(value || '').trim());

/**
 * @function resolveEmployeeContractIdentity
 * @description Resolves controlled artifact identity fields from an employee row without trusting display strings blindly.
 * @param {Object} employee - HR employee row.
 * @returns {Object} Contract identity packet.
 * @collaboration HR artifacts need real names, contacts and address proof instead of accidental session values.
 */
const resolveEmployeeContractIdentity = (employee = {}) => {
  const explicitFirstName = employee.firstName || employee.givenName || employee.forename || '';
  const explicitSurname = employee.surname || employee.lastName || employee.familyName || '';
  const displayName = employee.name || employee.employeeName || employee.fullName || '';
  const email = employee.personalEmail || employee.email || employee.workEmail || '';
  const identity = explicitFirstName || explicitSurname || !isEmailLike(displayName)
    ? {
      firstName: explicitFirstName || splitEmployeeName(displayName).firstName,
      surname: explicitSurname || splitEmployeeName(displayName).surname,
      employeeName: !isEmailLike(displayName) ? displayName : [explicitFirstName, explicitSurname].filter(Boolean).join(' ')
    }
    : { firstName: '', surname: '', employeeName: '' };
  return {
    ...identity,
    personalEmail: isEmailLike(email) ? email : '',
    cellphone: employee.cellphone || employee.phone || employee.mobile || '',
    address: employee.address || employee.residentialAddress || '',
    addressLatitude: employee.addressLatitude || employee.latitude || employee.locationCoordinates?.lat || '',
    addressLongitude: employee.addressLongitude || employee.longitude || employee.locationCoordinates?.lng || '',
    addressMapUrl: employee.addressMapUrl || employee.mapUrl || '',
    identityNumber: employee.identityNumber || employee.nationalId || employee.passportNumber || '',
    nationality: employee.nationality || employee.country || '',
    nationalityCode: employee.nationalityCode || employee.countryCode || resolveCountrySignal(employee.nationality || employee.country)?.code || ''
  };
};

/**
 * @function composeEmployeeName
 * @description Builds the employee contract name from controlled identity fields.
 * @param {Object} form - Artifact form state.
 * @returns {string} Employee name.
 * @collaboration The artifact payload should be derived from verified identity fields, not duplicated manual text.
 */
const composeEmployeeName = (form = {}) => [form.firstName, form.surname].filter(Boolean).join(' ').trim() || form.employeeName || '';

/**
 * @function buildGoogleMapsSearchUrl
 * @description Builds a Google Maps query URL for address confirmation and coordinate discovery.
 * @param {string} address - Human address.
 * @returns {string} Google Maps search URL.
 * @collaboration Wilsy OS can verify address posture without storing a Google API key in the client.
 */
const buildGoogleMapsSearchUrl = (address = '') => {
  const query = String(address || '').trim();
  return query ? `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(query)}` : '';
};

/**
 * @function resolveCountrySignal
 * @description Resolves country/nationality form values into a standardized ISO-backed signal.
 * @param {string} value - Raw country or nationality value.
 * @returns {Object|null} Country signal or null.
 * @collaboration HR identity records should carry country proof that payroll, immigration and artifacts can reuse.
 */
const resolveCountrySignal = (value = '') => resolveCountryOption(value);

/**
 * @function buildAddressSuggestions
 * @description Builds map-verifiable address suggestions from the typed address and known jurisdiction anchors.
 * @param {string} value - Raw address text.
 * @param {string} countryValue - Selected nationality or country value.
 * @param {number} limit - Maximum suggestions.
 * @returns {Array<Object>} Address suggestion packets.
 * @collaboration Address entry should guide the operator toward map proof while refusing to pretend client-side guesses are verified addresses.
 */
const buildAddressSuggestions = (value = '', countryValue = '', limit = 5) => {
  const query = String(value || '').trim();
  if (query.length < 3) return [];
  const country = resolveCountrySignal(countryValue);
  const countryName = country?.name || 'South Africa';
  const localAnchors = ADDRESS_INTELLIGENCE_ANCHORS.filter(anchor => (
    anchor.country === countryName || countryName === 'South Africa'
  ));
  const matchingAnchors = localAnchors.filter(anchor => {
    const haystack = `${anchor.city} ${anchor.province} ${anchor.country}`.toLowerCase();
    return query.toLowerCase().split(/\s+/).some(part => part.length > 2 && haystack.includes(part));
  });
  const anchors = (matchingAnchors.length ? matchingAnchors : localAnchors).slice(0, limit);
  return anchors.map(anchor => {
    const label = query.toLowerCase().includes(anchor.city.toLowerCase())
      ? `${query}, ${anchor.province}, ${anchor.country}`
      : `${query}, ${anchor.city}, ${anchor.province}, ${anchor.country}`;
    return {
      id: `${anchor.city}-${anchor.province}-${query}`.replace(/\s+/g, '-').toLowerCase(),
      label,
      region: `${anchor.city}, ${anchor.province}`,
      latitude: anchor.lat,
      longitude: anchor.lng,
      mapUrl: buildGoogleMapsSearchUrl(label),
      source: 'MAP_QUERY_SUGGESTION',
      confidence: matchingAnchors.length ? 'CITY_MATCH' : 'JURISDICTION_ANCHOR'
    };
  });
};

/**
 * @function resolveAddressPosture
 * @description Resolves address verification posture, coordinate readiness and map handoff link.
 * @param {Object} form - HR form state.
 * @returns {Object} Address posture packet.
 * @collaboration Address capture should support maps, proof and coordinates instead of a dead text box.
 */
const resolveAddressPosture = (form = {}) => {
  const address = String(form.address || '').trim();
  const rawLatitude = String(form.addressLatitude ?? '').trim();
  const rawLongitude = String(form.addressLongitude ?? '').trim();
  const latitude = Number(rawLatitude);
  const longitude = Number(rawLongitude);
  const coordinatesReady = rawLatitude !== '' && rawLongitude !== '' && Number.isFinite(latitude) && Number.isFinite(longitude);
  const mapUrl = form.addressMapUrl || buildGoogleMapsSearchUrl(address);
  return {
    address,
    coordinatesReady,
    latitude: coordinatesReady ? latitude : null,
    longitude: coordinatesReady ? longitude : null,
    mapUrl,
    source: form.addressSuggestionSource || (form.addressVerifiedAt ? 'LIVE_MAP_HANDOFF' : 'OPERATOR_ENTRY'),
    status: address && coordinatesReady ? 'ADDRESS_COORDINATES_READY' : address ? 'ADDRESS_MAP_REVIEW' : 'ADDRESS_REQUIRED'
  };
};

/**
 * @function calculateBenefitMath
 * @description Calculates benefit plan monthly and annual exposure from HR form fields.
 * @param {Object} form - Benefit form.
 * @returns {Object} Benefit math.
 * @collaboration Benefits should show financial impact while HR is creating the plan, not after a spreadsheet export.
 */
const calculateBenefitMath = (form = {}) => {
  const eligibleEmployees = Math.max(Number(form.eligibleEmployees || 0), 0);
  const benefitPackage = resolveBenefitPackage(form.name || form.benefits);
  const packageEmployerDefault = benefitPackage.plans.reduce((total, plan) => total + Number(plan.employerDefault || 0), 0);
  const packageEmployeeDefault = benefitPackage.plans.reduce((total, plan) => total + Number(plan.employeeDefault || 0), 0);
  const employerContribution = Math.max(Number(form.employerContribution || form.employerBenefits || form.cost || packageEmployerDefault || 0), 0);
  const employeeContribution = Math.max(Number(form.employeeContribution || form.benefitDeductions || packageEmployeeDefault || 0), 0);
  const monthlyEmployerCost = employerContribution * Math.max(eligibleEmployees, 1);
  const monthlyEmployeeContribution = employeeContribution * Math.max(eligibleEmployees, 1);
  return {
    benefitPackage,
    packageItems: benefitPackage.items,
    eligibleEmployees,
    employerContribution,
    employeeContribution,
    monthlyEmployerCost,
    monthlyEmployeeContribution,
    annualEmployerCost: monthlyEmployerCost * 12,
    annualEmployeeContribution: monthlyEmployeeContribution * 12,
    totalMonthlyPlanValue: monthlyEmployerCost + monthlyEmployeeContribution,
    totalAnnualPlanValue: (monthlyEmployerCost + monthlyEmployeeContribution) * 12
  };
};

/**
 * @function validateSouthAfricanId
 * @description Runs a local checksum posture check for South African ID numbers.
 * @param {string} value - ID number.
 * @returns {boolean} True when checksum passes.
 * @collaboration HR must flag identity quality before access, while final verification can still be backed by an external identity provider.
 */
const validateSouthAfricanId = (value = '') => {
  const digits = String(value || '').replace(/\D/g, '');
  if (!/^\d{13}$/.test(digits)) return false;
  const check = Number(digits[12]);
  const oddSum = digits
    .slice(0, 12)
    .split('')
    .filter((_, index) => index % 2 === 0)
    .reduce((total, digit) => total + Number(digit), 0);
  const evenNumber = Number(digits.slice(0, 12).split('').filter((_, index) => index % 2 === 1).join('')) * 2;
  const evenSum = String(evenNumber).split('').reduce((total, digit) => total + Number(digit), 0);
  return (10 - ((oddSum + evenSum) % 10)) % 10 === check;
};

/**
 * @function resolveIdentityPosture
 * @description Resolves employee/candidate identity and right-to-work posture.
 * @param {Object} form - HR form state.
 * @returns {Object} Identity posture.
 * @collaboration Wilsy OS HR must make identity risk visible before employment access is granted.
 */
const resolveIdentityPosture = (form = {}) => {
  const idType = form.idType || 'South African ID';
  const isSouthAfricanId = idType === 'South African ID';
  const saIdValid = isSouthAfricanId ? validateSouthAfricanId(form.identityNumber) : false;
  const passportReady = !isSouthAfricanId && Boolean(String(form.passportNumber || '').trim());
  const visaRequired = ['Passport', 'Work visa'].includes(idType);
  const visaExpiry = form.visaExpiry ? new Date(form.visaExpiry) : null;
  const visaExpired = visaExpiry ? visaExpiry.getTime() < Date.now() : false;
  const verified = (isSouthAfricanId && saIdValid) || (passportReady && !visaExpired && String(form.rightToWorkStatus || '').toLowerCase().includes('verified'));
  return {
    idType,
    saIdValid,
    passportReady,
    visaRequired,
    visaExpired,
    verified,
    status: verified ? 'IDENTITY_READY' : 'IDENTITY_REVIEW_REQUIRED'
  };
};

/**
 * @function resolveRoleProfile
 * @description Resolves role duties, KPIs and disciplinary anchors.
 * @param {string} role - Selected role.
 * @returns {Object} Role profile.
 * @collaboration Role selection must carry performance and disciplinary meaning across HR workflows.
 */
const resolveRoleProfile = (role = '') => {
  const exact = ROLE_INTELLIGENCE_LIBRARY[role];
  if (exact) return { role, ...exact };
  const family = ROLE_FAMILY_PROFILES.find(profile => profile.match.test(role));
  if (family) {
    return {
      role: role || 'Role pending',
      department: family.department,
      duties: family.duties,
      kpis: family.kpis,
      disciplinaryAnchors: family.disciplinaryAnchors
    };
  }
  return {
    role: role || 'Role pending',
    department: 'Operations',
    duties: ['Execute assigned duties', 'Maintain accurate work evidence', 'Escalate blockers and risks'],
    kpis: ['Attendance', 'Task completion', 'Quality of work', 'Manager feedback'],
    disciplinaryAnchors: ['Failure to perform duties', 'Attendance breach', 'Policy non-compliance']
  };
};

/**
 * @function calculateWorkingDays
 * @description Calculates weekday leave days between two dates.
 * @param {string} startDate - Start date.
 * @param {string} endDate - End date.
 * @returns {number} Working day count.
 * @collaboration Leave approval must understand absence days before payroll and attendance conflicts are created.
 */
const calculateWorkingDays = (startDate, endDate) => {
  const start = new Date(startDate);
  const end = new Date(endDate || startDate);
  if (Number.isNaN(start.getTime()) || Number.isNaN(end.getTime()) || end < start) return 0;
  let days = 0;
  const cursor = new Date(start);
  while (cursor <= end) {
    const day = cursor.getDay();
    if (day !== 0 && day !== 6) days += 1;
    cursor.setDate(cursor.getDate() + 1);
  }
  return days;
};

/**
 * @function calculateLeaveMath
 * @description Calculates leave impact and attendance conflict posture.
 * @param {Object} form - Time-off form.
 * @returns {Object} Leave math.
 * @collaboration HR should not approve absence blindly when payroll, attendance or work logs conflict.
 */
const calculateLeaveMath = (form = {}) => {
  const requestedDays = calculateWorkingDays(form.startDate, form.endDate);
  const leaveBalance = Number(form.leaveBalance || 0);
  const balanceAfter = leaveBalance - requestedDays;
  const conflict = !/no conflict/i.test(form.workLogConflict || 'No conflict found');
  return {
    requestedDays,
    leaveBalance,
    balanceAfter,
    conflict,
    status: conflict ? 'ATTENDANCE_CONFLICT' : balanceAfter < 0 ? 'INSUFFICIENT_BALANCE' : 'LEAVE_READY'
  };
};

/**
 * @function roundMoney
 * @description Rounds payroll values to cents for stable UI and payloads.
 * @param {number} value - Monetary value.
 * @returns {number} Rounded value.
 * @collaboration Payroll math must be deterministic before it reaches the backend engine.
 */
const roundMoney = (value = 0) => Math.round((Number(value) || 0) * 100) / 100;

/**
 * @function calculateZaAnnualTax
 * @description Calculates annual South African PAYE-style tax after primary rebate.
 * @param {number} annualTaxableIncome - Annual taxable income.
 * @returns {number} Annual tax.
 * @collaboration HR should preview South African employment tax before saving payroll.
 */
const calculateZaAnnualTax = (annualTaxableIncome = 0) => {
  const taxable = Math.max(Number(annualTaxableIncome) || 0, 0);
  const bracket = ZA_PAYROLL_2027.brackets.find(row => taxable <= row.upTo) || ZA_PAYROLL_2027.brackets[ZA_PAYROLL_2027.brackets.length - 1];
  return roundMoney(Math.max(0, bracket.base + ((taxable - bracket.threshold) * bracket.rate) - ZA_PAYROLL_2027.primaryRebate));
};

/**
 * @function resolvePayrollPayDate
 * @description Resolves payday from tenant-selected day or the Wilsy OS default of the 25th.
 * @param {Object} form - Payroll form.
 * @returns {string} YYYY-MM-DD pay date.
 * @collaboration Tenants can choose payroll day, while the default remains the 25th with weekend protection.
 */
const resolvePayrollPayDate = (form = {}) => {
  if (form.plannedPayDate) return normalizeDateInputValue(form.plannedPayDate);
  const now = new Date();
  const month = Number(form.payrollMonth || (now.getMonth() + 1));
  const year = Number(form.payrollYear || now.getFullYear());
  const payDay = Math.min(Math.max(Number(form.payDay || ZA_PAYROLL_2027.defaultPayDay), 1), 28);
  const date = new Date(Date.UTC(year, month - 1, payDay, 10, 0, 0));
  const weekday = date.getUTCDay();
  if (weekday === 6) date.setUTCDate(date.getUTCDate() - 1);
  if (weekday === 0) date.setUTCDate(date.getUTCDate() - 2);
  return date.toISOString().slice(0, 10);
};

/**
 * @function calculatePayrollMath
 * @description Calculates gross pay, PAYE, UIF, deductions, net salary and employer exposure.
 * @param {Object} form - Payroll form.
 * @returns {Object} Payroll math.
 * @collaboration Payroll needs real payslip math, not shallow card arithmetic.
 */
const calculatePayrollMath = (form = {}) => {
  const country = String(form.payrollCountry || 'ZA').toUpperCase();
  const benefitPackage = resolveBenefitPackage(form.benefits || form.name);
  const packageEmployerDefault = benefitPackage.plans.reduce((total, plan) => total + Number(plan.employerDefault || 0), 0);
  const packageEmployeeDefault = benefitPackage.plans.reduce((total, plan) => total + Number(plan.employeeDefault || 0), 0);
  const grossPay = roundMoney(form.grossPay || 0);
  const taxableIncome = roundMoney(Math.max(0, grossPay + Number(form.taxableBenefits || 0) - Number(form.preTaxDeductions || 0)));
  const employeeTax = country === 'ZA' ? roundMoney(calculateZaAnnualTax(taxableIncome * 12) / 12) : roundMoney(form.employeeTax || 0);
  const uifBase = Math.min(grossPay, ZA_PAYROLL_2027.uifMonthlyCeiling);
  const uifEmployee = country === 'ZA' ? roundMoney(uifBase * ZA_PAYROLL_2027.uifRate) : 0;
  const uifEmployer = country === 'ZA' ? roundMoney(uifBase * ZA_PAYROLL_2027.uifRate) : 0;
  const benefitDeductions = roundMoney(form.benefitDeductions || packageEmployeeDefault || 0);
  const otherDeductions = roundMoney(form.otherDeductions || form.deductions || 0);
  const statutoryDeductions = roundMoney(employeeTax + uifEmployee);
  const employerBenefits = roundMoney(form.employerBenefits || packageEmployerDefault || 0);
  const netPay = roundMoney(Math.max(0, grossPay - statutoryDeductions - benefitDeductions - otherDeductions));
  const employerExposure = roundMoney(grossPay + uifEmployer + employerBenefits);
  const totalDeductions = roundMoney(statutoryDeductions + benefitDeductions + otherDeductions);
  return {
    payrollCountry: country,
    taxYear: country === 'ZA' ? ZA_PAYROLL_2027.taxYear : 'TENANT_RULESET_REQUIRED',
    payDay: Number(form.payDay || ZA_PAYROLL_2027.defaultPayDay),
    plannedPayDate: resolvePayrollPayDate(form),
    grossPay,
    taxableIncome,
    employeeTax,
    uifEmployee,
    uifEmployer,
    statutoryDeductions,
    benefitDeductions,
    benefitPackage,
    otherDeductions,
    totalDeductions,
    employerBenefits,
    netPay,
    employerExposure,
    deductionRate: grossPay ? Math.round((totalDeductions / grossPay) * 100) : 0,
    payrollEngine: country === 'ZA' ? `SARS_PAYE_${ZA_PAYROLL_2027.taxYear}_UIF` : 'COUNTRY_RULESET_PENDING'
  };
};

/**
 * @function calculateArtifactRemunerationMath
 * @description Calculates contract-pack remuneration from base pay, variable pay, benefits and deductions.
 * @param {Object} form - Artifact form state.
 * @returns {Object} Payroll-ready remuneration packet.
 * @collaboration HR should review compensation math inside contracts before any document is printed.
 */
const calculateArtifactRemunerationMath = (form = {}) => {
  const benefitPackage = resolveBenefitPackage(form.benefits);
  const baseSalary = roundMoney(form.baseSalary || 0);
  const variablePay = roundMoney(form.variablePay || 0);
  const taxableBenefits = roundMoney(form.taxableBenefits || 0);
  const employerBenefits = roundMoney(form.employerBenefits || benefitPackage.plans.reduce((total, plan) => total + Number(plan.employerDefault || 0), 0));
  const benefitDeductions = roundMoney(form.benefitDeductions || benefitPackage.plans.reduce((total, plan) => total + Number(plan.employeeDefault || 0), 0));
  const grossPay = roundMoney(baseSalary + variablePay + taxableBenefits);
  const payroll = calculatePayrollMath({
    ...form,
    grossPay,
    taxableBenefits,
    benefitDeductions,
    employerBenefits,
    payrollCountry: form.payrollCountry || 'ZA',
    payDay: form.payDay || ZA_PAYROLL_2027.defaultPayDay
  });
  return {
    ...payroll,
    baseSalary,
    variablePay,
    taxableBenefits,
    benefitPackage,
    benefitPlan: benefitPackage,
    benefitPlanName: form.benefits || 'None',
    remunerationControl: grossPay > 0 ? 'REMUNERATION_REVIEW_READY' : 'REMUNERATION_REQUIRED'
  };
};

/**
 * @function resolveRoleTargets
 * @description Resolves role-specific performance target data.
 * @param {string} role - Role title.
 * @returns {Object} Role target packet.
 * @collaboration Goals must be role-aware so sales, mechanics, engineers and HR are not judged by generic checklists.
 */
const resolveRoleTargets = (role = '') => (
  ROLE_TARGET_LIBRARY[role]
  || ROLE_FAMILY_TARGETS.find(profile => profile.match.test(role))
  || ROLE_TARGET_LIBRARY.default
);

/**
 * @function resolveCompensationBand
 * @description Resolves an editable monthly salary planning band for the selected role.
 * @param {string} role - Role title.
 * @returns {Object} Monthly salary min and max.
 * @collaboration Hiring requisitions should start with a sensible band while HR still controls the final tenant-approved numbers.
 */
const resolveCompensationBand = (role = '') => (
  ROLE_COMPENSATION_BANDS.find(profile => profile.match.test(role))
  || { min: 12000, max: 45000 }
);

/**
 * @function calculatePerformanceMath
 * @description Calculates goal completion, productivity score and HR recommendation.
 * @param {Object} form - Performance review form.
 * @returns {Object} Performance math.
 * @collaboration Performance reviews should guide employees with evidence and targets, not just store ratings.
 */
const calculatePerformanceMath = (form = {}) => {
  const targets = resolveRoleTargets(form.roleTitle || form.position || form.title);
  const goalsMet = Number(form.goalsMet || 0);
  const goalsTotal = Number(form.goalsTotal || targets.targets.length || 0);
  const goalCompletion = goalsTotal ? Math.round((goalsMet / goalsTotal) * 100) : 0;
  const attendanceScore = Number(form.attendanceScore || 0);
  const taskScore = Number(form.taskScore || form.tasksCompleted || 0);
  const qualityScore = Number(form.qualityScore || 0);
  const customerScore = Number(form.customerScore || 0);
  const activityScore = Math.round((attendanceScore + taskScore + qualityScore + customerScore) / 4);
  const rating = Number(form.rating || 0);
  const productivityScore = Math.max(0, Math.min(100, Math.round(((rating / 5) * 40) + (goalCompletion * 0.4) + (activityScore * 0.2))));
  const recommendation = form.managerRecommendation || (
    productivityScore >= 80
      ? 'Recognize strong performance and consider incentive, promotion or retention path.'
      : productivityScore >= 55
        ? targets.recommendation
        : 'Open a performance improvement plan with dated targets, manager support and weekly evidence review.'
  );
  return { targets, goalsMet, goalsTotal, goalCompletion, activityScore, productivityScore, recommendation };
};

/**
 * @function buildDefaultFormState
 * @description Creates process-specific default form values.
 * @param {string} type - HR modal type.
 * @param {Object|null} item - Existing item.
 * @param {Object} context - Current HR context.
 * @returns {Object} Form state.
 * @collaboration Defaults should reduce typing by using the OS context already available.
 */
const buildDefaultFormState = (type = 'employee', item = null, context = {}) => {
  if (item) return item;
  const firstEmployee = context.employees?.[0] || {};
  const now = new Date();
  const currentPeriod = now.toLocaleDateString('en-ZA', { month: 'long', year: 'numeric' });
  const defaults = {
    employee: { status: 'ACTIVE', department: 'Executive', manager: context.operatorName, idType: 'South African ID', nationality: 'South Africa', nationalityCode: 'ZA', payrollCountry: 'ZA', rightToWorkStatus: 'Pending verification', leaveEntitlement: 15 },
    candidate: { stage: 'New', status: 'ACTIVE', position: context.openRoles?.[0]?.title || 'Operations Coordinator', idType: 'South African ID', nationality: 'South Africa', nationalityCode: 'ZA', rightToWorkStatus: 'Pending verification' },
    jobOpening: {
      title: context.openRoles?.[0]?.title || 'Operations Coordinator',
      status: 'Draft',
      priority: 'Normal',
      location: 'Hybrid',
      headcount: 1,
      department: 'Operations',
      salaryMin: resolveCompensationBand(context.openRoles?.[0]?.title || 'Operations Coordinator').min,
      salaryMax: resolveCompensationBand(context.openRoles?.[0]?.title || 'Operations Coordinator').max
    },
    payroll: {
      employeeId: firstEmployee.id || firstEmployee.employeeId || '',
      employeeName: firstEmployee.name || firstEmployee.employeeName || firstEmployee.email || '',
      email: firstEmployee.email || '',
      department: firstEmployee.department || '',
      position: firstEmployee.position || '',
      payrollCountry: 'ZA',
      benefits: firstEmployee.benefits || 'Standard Employee Pack',
      period: currentPeriod,
      payrollMonth: now.getMonth() + 1,
      payrollYear: now.getFullYear(),
      payDay: context.payDay || ZA_PAYROLL_2027.defaultPayDay,
      plannedPayDate: resolvePayrollPayDate({ payrollMonth: now.getMonth() + 1, payrollYear: now.getFullYear(), payDay: context.payDay || ZA_PAYROLL_2027.defaultPayDay }),
      status: 'DRAFT',
      grossPay: 0,
      taxableBenefits: 0,
      preTaxDeductions: 0,
      benefitDeductions: 0,
      otherDeductions: 0,
      employerBenefits: 0,
      netPay: 0
    },
    benefit: { name: 'Standard Employee Pack', provider: 'Wilsy OS Benefits Vault', status: 'Pending approval', coverage: 'Employee only', eligibilityRule: 'All active employees', waitingPeriod: 'After probation', taxable: 'Payroll review required', payrollDeductionCode: 'BEN-STD-EMP', eligibleEmployees: context.employeeCount || 1, employerContribution: 0, employeeContribution: 0, cost: 0 },
    performanceReview: {
      employeeId: firstEmployee.id || firstEmployee.employeeId || '',
      employeeName: firstEmployee.name || firstEmployee.employeeName || firstEmployee.email || '',
      reviewerName: context.operatorName,
      roleTitle: firstEmployee.position || firstEmployee.title || 'Operations Coordinator',
      rating: '3',
      period: currentPeriod,
      goalsMet: 0,
      goalsTotal: 4,
      attendanceScore: 75,
      taskScore: 75,
      qualityScore: 75,
      customerScore: 75,
      disciplinaryRisk: 'None',
      status: 'Draft'
    },
    employeeWorkLog: {
      employeeId: firstEmployee.id || firstEmployee.employeeId || '',
      employeeName: firstEmployee.name || firstEmployee.employeeName || firstEmployee.email || '',
      workDate: now.toISOString().slice(0, 10),
      workType: 'Daily work',
      achievementType: WORK_LOG_TYPE_WORKFLOWS['Daily work'].achievementType,
      impactScore: 50,
      performanceScore: 50,
      status: 'RECORDED'
    },
    employeeRelations: {
      employeeId: firstEmployee.id || firstEmployee.employeeId || '',
      employeeName: firstEmployee.name || firstEmployee.employeeName || firstEmployee.email || '',
      relationsActionType: 'Verbal warning',
      incidentDate: now.toISOString().slice(0, 10),
      hearingDate: '',
      status: 'DRAFT'
    },
    timeOff: { employeeName: firstEmployee.name || '', type: 'Annual leave', status: 'Pending' }
  };
  return defaults[type] || {};
};

/**
 * @function normalizeMutationPayload
 * @description Adds computed HR fields before persisting a mutation.
 * @param {string} type - HR modal type.
 * @param {Object} form - Form state.
 * @returns {Object} Backend payload.
 * @collaboration Persisted rows should contain useful derived values such as benefit exposure and payroll net pay.
 */
const normalizeMutationPayload = (type = 'employee', form = {}) => {
  if (type === 'employee') {
    const roleProfile = resolveRoleProfile(form.position);
    const identityPosture = resolveIdentityPosture(form);
    const addressPosture = resolveAddressPosture(form);
    const countrySignal = resolveCountrySignal(form.nationality || form.nationalityCode || form.countryCode);
    return {
      ...form,
      nationality: countrySignal?.name || form.nationality || '',
      nationalityCode: countrySignal?.code || form.nationalityCode || '',
      countryCode: countrySignal?.code || form.countryCode || '',
      department: form.department || roleProfile.department,
      identityPosture,
      addressPosture,
      countrySignal,
      roleProfile,
      metadata: {
        ...(form.metadata || {}),
        identityPosture,
        addressPosture,
        countrySignal,
        roleProfile
      }
    };
  }
  if (type === 'candidate') {
    const roleProfile = resolveRoleProfile(form.position);
    const identityPosture = resolveIdentityPosture(form);
    const addressPosture = resolveAddressPosture(form);
    const countrySignal = resolveCountrySignal(form.nationality || form.nationalityCode || form.countryCode);
    const stageWorkflow = RECRUITING_STAGE_WORKFLOWS[form.stage] || RECRUITING_STAGE_WORKFLOWS.New;
    return {
      ...form,
      nationality: countrySignal?.name || form.nationality || '',
      nationalityCode: countrySignal?.code || form.nationalityCode || '',
      countryCode: countrySignal?.code || form.countryCode || '',
      identityPosture,
      addressPosture,
      countrySignal,
      roleProfile,
      stageWorkflow,
      metadata: {
        ...(form.metadata || {}),
        identityPosture,
        addressPosture,
        countrySignal,
        roleProfile,
        stageWorkflow
      }
    };
  }
  if (type === 'benefit') {
    const benefitMath = calculateBenefitMath(form);
    const benefitPlan = resolveBenefitPackage(form.name);
    return {
      ...form,
      ...benefitMath,
      name: benefitPlan.name,
      provider: form.provider || benefitPlan.provider || '',
      coverage: form.coverage || benefitPlan.coverage || '',
      eligibilityRule: form.eligibilityRule || benefitPlan.eligibilityRule || '',
      waitingPeriod: form.waitingPeriod || benefitPlan.waitingPeriod || '',
      taxable: form.taxable || benefitPlan.taxable || 'Payroll review required',
      payrollDeductionCode: form.payrollDeductionCode || benefitPlan.payrollDeductionCode || '',
      cost: benefitMath.monthlyEmployerCost,
      metadata: {
        ...(form.metadata || {}),
        benefitMath,
        benefitPlan,
        payrollControl: {
          deductionCode: form.payrollDeductionCode || '',
          taxable: form.taxable || 'Payroll review required',
          eligibilityRule: form.eligibilityRule || ''
        }
      }
    };
  }
  if (type === 'payroll') {
    const payrollMath = calculatePayrollMath(form);
    return {
      ...form,
      ...payrollMath,
      status: form.status || 'DRAFT',
      payrollGateStatus: form.payrollGateStatus || 'PAYROLL_GATE_PENDING_SERVER_VERIFICATION',
      metadata: {
        ...(form.metadata || {}),
        payrollMath,
        benefitPackage: payrollMath.benefitPackage,
        payrollControls: {
          defaultPayDay: ZA_PAYROLL_2027.defaultPayDay,
          plannedPayDate: payrollMath.plannedPayDate,
          engine: payrollMath.payrollEngine
        }
      }
    };
  }
  if (type === 'jobOpening') {
    const roleProfile = resolveRoleProfile(form.title || form.position);
    return {
      ...form,
      title: form.title || form.position || '',
      headcount: Number(form.headcount || 1),
      salaryMin: Number(form.salaryMin || 0),
      salaryMax: Number(form.salaryMax || 0),
      roleProfile,
      metadata: {
        ...(form.metadata || {}),
        roleProfile
      }
    };
  }
  if (type === 'performanceReview') {
    const roleProfile = resolveRoleProfile(form.roleTitle || form.position);
    const performanceMath = calculatePerformanceMath(form);
    return {
      ...form,
      rating: Number(form.rating || 0),
      goalsMet: performanceMath.goalsMet,
      goalsTotal: performanceMath.goalsTotal,
      goalCompletion: performanceMath.goalCompletion,
      activityScore: performanceMath.activityScore,
      productivityScore: performanceMath.productivityScore,
      recommendation: performanceMath.recommendation,
      managerRecommendation: form.managerRecommendation || performanceMath.recommendation,
      roleTargets: performanceMath.targets,
      roleProfile,
      metadata: {
        ...(form.metadata || {}),
        roleProfile,
        performanceMath
      }
    };
  }
  if (type === 'employeeWorkLog') {
    return {
      ...form,
      impactScore: Number(form.impactScore || 0),
      performanceScore: Number(form.performanceScore || 0),
      metadata: {
        ...(form.metadata || {}),
        evidenceCapturedAt: new Date().toISOString(),
        activityControl: 'DAILY_EMPLOYEE_EVIDENCE'
      }
    };
  }
  if (type === 'employeeRelations') {
    return {
      ...form,
      relationsActionType: form.relationsActionType || 'Employee relations action',
      status: form.status || 'DRAFT',
      metadata: {
        ...(form.metadata || {}),
        relationsControl: 'EMPLOYEE_RELATIONS_EVIDENCE',
        evidenceCapturedAt: new Date().toISOString()
      }
    };
  }
  if (type === 'timeOff') {
    const leaveMath = calculateLeaveMath(form);
    return {
      ...form,
      ...leaveMath,
      metadata: {
        ...(form.metadata || {}),
        leaveMath
      }
    };
  }
  return form;
};

/**
 * @function validateArtifactForm
 * @description Validates minimum HR controls before generating HR artifacts.
 * @param {Object} form - Artifact form state.
 * @returns {Array<string>} Missing field labels.
 * @collaboration Multi-billion-dollar OS access requires traceable identity while artifact-specific controls keep legal documents usable.
 */
const validateArtifactForm = (form = {}) => {
  const identityFields = [
    ['firstName', 'First name'],
    ['surname', 'Surname'],
    ['cellphone', 'Cellphone number'],
    ['address', 'Residential address']
  ];
  const appointmentFields = [
    ['roleTitle', 'Role / appointment title'],
    ['department', 'Department'],
    ['startDate', 'Start date'],
    ['employmentType', 'Employment type'],
    ['baseSalary', 'Base remuneration']
  ];
  const relationsFields = [
    ['relationsActionType', 'Employee-relations action'],
    ['incidentDate', 'Incident date'],
    ['policyBreach', 'Policy breach'],
    ['incidentSummary', 'Incident summary'],
    ['correctiveAction', 'Corrective action']
  ];
  const requiredFields = [
    ...identityFields,
    ...(isEmployeeRelationsArtifact(form.artifactType) ? relationsFields : appointmentFields)
  ];
  return requiredFields
    .filter(([field]) => !String(form[field] || '').trim())
    .map(([, label]) => label);
};

/**
 * @function isEmployeeRelationsArtifact
 * @description Detects artifacts that need incident, hearing, warning or dismissal evidence controls.
 * @param {string} artifactType - Artifact type.
 * @returns {boolean} True when employee-relations controls are required.
 * @collaboration Employee-relations documents must be evidence-led without cluttering ordinary contract generation.
 */
const isEmployeeRelationsArtifact = (artifactType = '') => /warning|suspension|dismissal|disciplinary|performance/i.test(String(artifactType || ''));

/**
 * @function downloadHtmlArtifact
 * @description Opens and downloads a generated printable HR artifact.
 * @param {Object} artifact - Artifact response.
 * @returns {void}
 * @collaboration HR should review remuneration in-browser before printing while still receiving a saved artifact file.
 */
const downloadHtmlArtifact = (artifact = {}) => {
  if (typeof window === 'undefined' || !artifact.content) return;
  const blob = new Blob([artifact.content], { type: 'text/html;charset=utf-8' });
  const url = window.URL.createObjectURL(blob);
  const handoff = window.open(url, '_blank', 'noopener,noreferrer');
  if (!handoff) {
    const link = document.createElement('a');
    link.href = url;
    link.download = artifact.filename || 'WILSY_HR_ARTIFACT.html';
    document.body.appendChild(link);
    link.click();
    link.remove();
  }
  window.setTimeout(() => window.URL.revokeObjectURL(url), 120000);
};

/**
 * @function createEmptySnapshot
 * @description Creates a source-honest HR snapshot before the backend ledger answers.
 * @returns {Object} Empty HR snapshot.
 * @collaboration Empty state should read as pending source, not as invented workforce data.
 */
const createEmptySnapshot = () => ({
  sourceStatus: 'HR_LEDGER_PENDING',
  summary: {},
  timestamp: null
});

/**
 * @function normalizeDataset
 * @description Normalizes HR API payloads into a stable paginated dataset.
 * @param {Object} payload - HR service response.
 * @param {Object} page - Requested page.
 * @returns {Object} Normalized dataset.
 * @collaboration HR views need consistent pagination even when a source returns a lean payload.
 */
const normalizeDataset = (payload) => {
  if (!payload || typeof payload !== 'object' || Array.isArray(payload)) {
    throw Object.assign(new Error('HR_SOURCE_RESPONSE_INVALID'), { code: 'HR_SOURCE_RESPONSE_INVALID' });
  }
  const items = Array.isArray(payload.items) ? payload.items : Array.isArray(payload.data) ? payload.data : null;
  const total = payload.total;
  const limit = payload.limit;
  const offset = payload.offset;
  const hasMore = payload.hasMore;
  if (!items || !Number.isSafeInteger(total) || total < items.length || !Number.isSafeInteger(limit) || limit < 1 || !Number.isSafeInteger(offset) || offset < 0 || typeof hasMore !== 'boolean') {
    throw Object.assign(new Error('HR_SOURCE_RESPONSE_INVALID'), { code: 'HR_SOURCE_RESPONSE_INVALID' });
  }
  return { items, total, limit, offset, hasMore };
};

const normalizeSnapshot = (payload) => {
  if (!payload || typeof payload !== 'object' || Array.isArray(payload) || !payload.summary || typeof payload.summary !== 'object' || Array.isArray(payload.summary)) {
    throw Object.assign(new Error('HR_SNAPSHOT_RESPONSE_INVALID'), { code: 'HR_SNAPSHOT_RESPONSE_INVALID' });
  }
  return { ...payload, summary: payload.summary, sourceStatus: typeof payload.sourceStatus === 'string' ? payload.sourceStatus : 'SOURCE_VERIFIED', timestamp: typeof payload.timestamp === 'string' ? payload.timestamp : null };
};

/**
 * @function resolveHrErrorFeedback
 * @description Converts API errors into honest HR cockpit feedback instead of blaming the wrong source.
 * @param {Error} error - Axios or local source error.
 * @param {string} fallbackTitle - Default feedback title.
 * @returns {Object} Feedback packet.
 * @collaboration Expired identity must read as a session problem, not as a fake HR ledger outage.
 */
const resolveHrErrorFeedback = (error = {}, fallbackTitle = 'HR source unavailable') => {
  const state = classifyHrReadFailure(error);
  if (state === HR_READ_STATE.AUTHENTICATION_REQUIRED) return {
    tone: 'risk', title: 'Authentication required',
    detail: 'The current EOS session could not be verified. Sign in again to reopen HR data.'
  };
  if (state === HR_READ_STATE.ACCESS_DENIED) return {
    tone: 'risk', title: 'HR access denied',
    detail: 'Python EOS denied this source for the current principal and tenant. No rows or counts are displayed.'
  };
  return {
    tone: 'warning', title: fallbackTitle,
    detail: `The HR source could not verify this view (${hrReadErrorCode(error)}). Retry when the authorized source is available.`
  };
};


/**
 * @function formatMoney
 * @description Formats payroll and benefits values for South African HR operations.
 * @param {number|null} value - Numeric value.
 * @returns {string} Currency string.
 * @collaboration Compensation surfaces must be readable without pretending absent values are live.
 */
const formatMoney = (value) => {
  if (value === null || value === undefined) return 'Unavailable';
  const numeric = Number(value);
  if (!Number.isFinite(numeric)) return 'Unavailable';
  return new Intl.NumberFormat('en-ZA', { style: 'currency', currency: 'ZAR', maximumFractionDigits: 0 }).format(numeric);
};

/**
 * @function formatCount
 * @description Formats count metrics for compact HR KPI display.
 * @param {number|null} value - Numeric count.
 * @returns {string} Count string.
 * @collaboration KPI values should stay stable and scannable across all HR lanes.
 */
const formatCount = (value) => {
  if (value === null || value === undefined || value === '') return 'Unavailable';
  const numeric = Number(value);
  return Number.isFinite(numeric) ? numeric.toLocaleString('en-ZA') : 'Unavailable';
};

/**
 * @function getSummaryMetric
 * @description Reads a metric from the HR snapshot summary.
 * @param {Object} snapshot - HR snapshot.
 * @param {string} type - HR record type.
 * @param {string} key - Metric key.
 * @returns {number} Numeric metric.
 * @collaboration Snapshot summary keeps top-level KPIs synchronized with backend truth.
 */
const getSummaryMetric = (snapshot = {}, type = '', key = 'total') => {
  const value = snapshot.summary?.[type]?.[key];
  return typeof value === 'number' && Number.isFinite(value) ? value : null;
};

/**
 * @function getTabConfig
 * @description Resolves the active HR tab config.
 * @param {string} activeTab - Active tab id.
 * @returns {Object} HR tab config.
 * @collaboration Central tab config keeps navigation, modal and process behavior aligned.
 */
const getTabConfig = (activeTab = 'employees') => HR_TABS.find(tab => tab.id === activeTab) || HR_TABS[0];

/**
 * @function formatModalTypeLabel
 * @description Converts HR modal types into operator-readable labels.
 * @param {string} type - Modal type.
 * @returns {string} Display label.
 * @collaboration HR users should see business language, not JavaScript identifier names.
 */
const formatModalTypeLabel = (type = 'employee') => ({
  employee: 'Employee',
  candidate: 'Candidate',
  offer: 'Employment Offer',
  jobOpening: 'Job Opening',
  payroll: 'Payroll Run',
  benefit: 'Benefit Plan',
  performanceReview: 'Performance Review',
  employeeWorkLog: 'Employee Activity',
  employeeRelations: 'Employee Relations',
  timeOff: 'Time Off Request'
}[type] || type);

/**
 * @function buildHrWorkspace
 * @description Builds the active HR operating workspace from live datasets and snapshot metrics.
 * @param {Object} params - Workspace inputs.
 * @returns {Object} Workspace model.
 * @collaboration Every HR nav item must change the process and business value, not repaint the same table.
 */
const buildHrWorkspace = ({ activeTab, snapshot, datasets, datasetReadStates, snapshotReadState, telemetryCount }) => {
  const employees = isVerifiedReadState(datasetReadStates?.employees)
    ? datasets.employees.total
    : 'Unavailable';
  const candidates = isVerifiedReadState(datasetReadStates?.candidates)
    ? datasets.candidates.total
    : 'Unavailable';
  const offers = isVerifiedReadState(datasetReadStates?.offers)
    ? datasets.offers.total
    : 'Unavailable';
  const openings = getSummaryMetric(snapshot, 'jobOpening');
  const payrollNet = getSummaryMetric(snapshot, 'payroll', 'netPay');
  const benefits = getSummaryMetric(snapshot, 'benefit');
  const rating = getSummaryMetric(snapshot, 'performanceReview', 'avgRating');
  const timeOffOpen = getSummaryMetric(snapshot, 'timeOff', 'open');
  const departments = Math.max(
    getSummaryMetric(snapshot, 'employee', 'departments'),
    new Set(datasets.employees.items.map(item => item.department).filter(Boolean)).size
  );
  const models = {
    employees: {
      kicker: 'Workforce Command',
      title: 'People Roster',
      description: 'Know who works here, where they sit, who manages them and what workforce records need action.',
      primary: 'Add Employee',
      kpis: [
        ['Employees', employees, 'Active people in HR ledger'],
        ['Departments', departments, 'Distinct operating domains'],
        ['Telemetry', telemetryCount, 'HR events in live stream']
      ],
      process: ['Verify headcount', 'Assign missing departments', 'Review manager coverage', 'Export workforce roster']
    },
    candidates: {
      kicker: 'EOS Hiring Lifecycle',
      title: 'Candidate Pipeline',
      description: 'Review source-owned candidate stages and approved requisition references. Identity and evidence remain in their governed EOS sources.',
      primary: 'Hiring commands use EOS authority',
      kpis: [
        ['Candidates', candidates, 'Tenant-scoped EOS candidate total'],
        ['Interview stage', isVerifiedReadState(datasetReadStates?.candidates) ? datasets.candidates.items.filter(item => /interview/i.test(item.stage || '')).length : 'Unavailable', 'Candidates on this verified page'],
        ['Open Roles', openings, 'Separately sourced HR opening summary']
      ],
      process: ['Review source-verified candidates', 'Check approved requisition references', 'Review stage evidence in EOS', 'Employee admission remains separate']
    },
    offers: {
      kicker: 'EOS Offer Lifecycle',
      title: 'Employment Offers',
      description: 'Review tenant-authorized offer lifecycle state. Institutional offer signing does not prove candidate identity. Candidate acceptance is unavailable until a governed identity-binding source exists; employee admission remains separate.',
      primary: 'Offer commands use EOS authority',
      kpis: [
        ['Offers', offers, 'Tenant-scoped EOS offer total'],
        ['Visible page', isVerifiedReadState(datasetReadStates?.offers) ? datasets.offers.items.length : 'Unavailable', 'Rows in this verified page'],
        ['EOS ACCEPTED status', isVerifiedReadState(datasetReadStates?.offers) ? datasets.offers.items.filter(item => item.status === 'ACCEPTED').length : 'Unavailable', 'Source status only; candidate identity binding is not certified']
      ],
      process: ['Review source-verified offers', 'Confirm independent decision state', 'Candidate acceptance is disabled pending governed identity proofing', 'Employee admission remains unavailable and separate']
    },
    jobOpenings: {
      kicker: 'Capacity Planning',
      title: 'Open Roles',
      description: 'See which roles are approved, blocked, urgent and tied to hiring pipeline pressure.',
      primary: 'Add Role',
      kpis: [
        ['Open Roles', openings, 'Hiring demand'],
        ['Urgent Roles', datasets.jobOpenings.items.filter(item => /urgent|high/i.test(item.priority || '')).length, 'Priority hiring pressure'],
        ['Candidates', candidates, 'Available recruiting supply']
      ],
      process: ['Approve role scope', 'Assign recruiter', 'Review compensation band', 'Publish or pause opening']
    },
    payroll: {
      kicker: 'Payroll Control',
      title: 'Payroll And Payslips',
      description: 'Run salary on the tenant pay day, calculate PAYE/UIF, block ghost employees, and issue proofed payslips.',
      primary: 'Create Payroll',
      kpis: [
        ['Payroll Records', getSummaryMetric(snapshot, 'payroll'), 'Compensation rows'],
        ['Net Pay', formatMoney(payrollNet), 'Total net payroll'],
        ['PAYE / UIF', formatMoney(getSummaryMetric(snapshot, 'payroll', 'statutoryDeductions')), 'Statutory deductions'],
        ['Employer Exposure', formatMoney(getSummaryMetric(snapshot, 'payroll', 'employerExposure')), 'Gross plus employer costs']
      ],
      process: ['Create payroll run', 'Review identity holds', 'Generate payslips', 'Export payroll evidence']
    },
    benefits: {
      kicker: 'Benefits Command',
      title: 'Employee Coverage',
      description: 'Manage benefit plans, coverage states and cost exposure without spreadsheet drift.',
      primary: 'Add Benefit',
      kpis: [
        ['Benefits', benefits, 'Coverage plans'],
        ['Monthly Cost', formatMoney(datasets.benefits.items.reduce((total, item) => total + Number(item.cost || 0), 0)), 'Known benefit cost'],
        ['Active Plans', datasets.benefits.items.filter(item => /active/i.test(item.status || '')).length, 'Live coverage']
      ],
      process: ['Review active plans', 'Check uncovered staff', 'Approve plan changes', 'Export benefits ledger']
    },
    performance: {
      kicker: 'Performance Matrix',
      title: 'Performance Intelligence',
      description: 'Review role goals, daily evidence, productivity score and recommendations before coaching or discipline.',
      primary: 'Add Review',
      kpis: [
        ['Reviews', getSummaryMetric(snapshot, 'performanceReview'), 'Performance records'],
        ['Average Rating', rating ? rating.toFixed(1) : '0.0', 'Review average'],
        ['Productivity', formatCount(getSummaryMetric(snapshot, 'performanceReview', 'productivityScore')), 'Average productivity score']
      ],
      process: ['Review role goals', 'Inspect activity evidence', 'Approve development plan', 'Export talent evidence']
    },
    activity: {
      kicker: 'Employee Activity',
      title: 'Daily Evidence Ledger',
      description: 'Record work done, achievements, incidents, customer outcomes and evidence so HR can understand productivity.',
      primary: 'Add Activity',
      kpis: [
        ['Activity Rows', getSummaryMetric(snapshot, 'employeeWorkLog'), 'Work evidence records'],
        ['Impact', datasets.activity.items.reduce((total, item) => total + Number(item.impactScore || 0), 0), 'Visible work impact'],
        ['Verified', datasets.activity.items.filter(item => /verified/i.test(item.status || '')).length, 'Manager-verified evidence']
      ],
      process: ['Record daily work', 'Verify manager evidence', 'Review productivity signals', 'Export activity proof']
    },
    relations: {
      kicker: 'Employee Relations',
      title: 'Warnings And Discipline',
      description: 'Issue verbal warnings, written warnings, hearings, suspensions and dismissal evidence with a defensible record trail.',
      primary: 'Add Relations Case',
      kpis: [
        ['Cases', getSummaryMetric(snapshot, 'employeeRelations'), 'Employee-relations records'],
        ['Open Cases', datasets.relations.items.filter(item => !/closed/i.test(item.status || '')).length, 'Requires HR action'],
        ['Issued', datasets.relations.items.filter(item => /issued|hearing|closed/i.test(item.status || '')).length, 'Formal actions issued']
      ],
      process: ['Issue verbal warning', 'Issue written warning', 'Schedule disciplinary hearing', 'Generate dismissal pack']
    },
    timeoff: {
      kicker: 'Absence Command',
      title: 'Leave And Coverage',
      description: 'Approve absence requests while seeing workforce coverage and pending leave pressure.',
      primary: 'Add Time Off',
      kpis: [
        ['Requests', getSummaryMetric(snapshot, 'timeOff'), 'Absence records'],
        ['Pending', timeOffOpen, 'Open approvals'],
        ['Approved', datasets.timeoff.items.filter(item => /approved/i.test(item.status || '')).length, 'Confirmed absences']
      ],
      process: ['Approve pending leave', 'Deny risky overlaps', 'Check team coverage', 'Export absence ledger']
    },
    artifacts: {
      kicker: 'HR Artifact Command',
      title: 'Contracts And Letters',
      description: 'Generate employment contracts, appointment letters, remuneration addenda and HR evidence from live people records.',
      primary: 'Generate Artifact',
      kpis: [
        ['Generated', getSummaryMetric(snapshot, 'hrArtifact'), 'HR artifacts sealed in the ledger'],
        ['Templates', HR_ARTIFACT_TYPES.length, 'HR-only artifact types'],
        ['Employees', employees, 'Available people source']
      ],
      process: ['Generate employment contract', 'Generate appointment letter', 'Review remuneration addendum', 'Export artifact ledger']
    }
  };
  const model = models[activeTab] || models.employees;
  if (!isVerifiedReadState(datasetReadStates?.[activeTab]) && !isVerifiedReadState(snapshotReadState)) {
    model.kpis = model.kpis.map(([label, value, detail]) => label === 'Templates' ? [label, value, detail] : [label, 'Unavailable', detail]);
  }
  return model;
};

/**
 * @function HrDashboard
 * @description Renders the Wilsy OS HR operating suite with live people, hiring, payroll, performance and time-off workflows.
 * @returns {JSX.Element} HR operating dashboard.
 * @collaboration Wilson mandated HR must become a usable business operating surface, not a static data table.
 */
const HrDashboard = ({ onReturnToHeadquarters } = {}) => {
  const navigate = useNavigate();
  const location = useLocation();
  const { activeTenant, authorityMismatch } = useTenants();
  const auth = useAuth() || {};
  const { user: authUser, logout } = auth;
  const currentCapacity = typeof authUser?.role === 'string'
    ? authUser.role : null;
  const isHrOperatingCapacity = currentCapacity === 'tenant_hr_manager'
    || currentCapacity === 'tenant_hr_director';
  const enterHrCapacity = async () => {
    // Logout revokes this exact session through its existing auth provider.
    // A fresh EOS-listed choice and MFA are mandatory: no header role switch.
    await logout();
    window.location.assign('/login?capacity=hr');
  };
  const authenticatedTenantId = typeof auth.tenantId === 'string'
    && auth.tenantId.trim() === auth.tenantId
    && auth.tenantId.length > 0
    ? auth.tenantId
    : null;
  const activeTenantId = activeTenant?.tenantId
    || activeTenant?.tenant_id
    || activeTenant?.id
    || null;
  const principalId = typeof authUser?.id === 'string'
    && authUser.id.trim() === authUser.id
    && authUser.id.length > 0
    ? authUser.id
    : null;
  const tenantId = auth.isAuthenticated === true
    && !authorityMismatch
    && authenticatedTenantId
    && activeTenantId === authenticatedTenantId
    && principalId
    ? authenticatedTenantId
    : null;
  const canonicalFounderDecisionEligible = tenantId === 'WILSYTENANT-4CD2FZ4O'
    && currentCapacity === 'tenant_owner';
  const tenantScopeKey = tenantId
    ? `${tenantId}\u001f${principalId}\u001f${String(auth.sessionGeneration ?? '')}`
    : null;
  const tenantScopeKeyRef = useRef(tenantScopeKey);
  tenantScopeKeyRef.current = tenantScopeKey;
  const previousTenantScopeKeyRef = useRef(tenantScopeKey);
  const user = authUser || {};
  const [activeTab, setActiveTab] = useState(() => window.location.pathname.startsWith('/people/workforce') ? 'employees' : window.location.pathname.startsWith('/people/headcount') ? 'jobOpenings' : window.location.pathname === '/people/hiring' ? 'candidates' : window.location.pathname === '/people/offers' ? 'offers' : 'overview');
  const [morePeopleModulesOpen, setMorePeopleModulesOpen] = useState(false);
  const [peopleQueueFilter, setPeopleQueueFilter] = useState('all');
  const [peopleVerificationHelpOpen, setPeopleVerificationHelpOpen] = useState(false);
  const [overviewSourcesExpanded,setOverviewSourcesExpanded] = useState(false);
  const [directorCalendarExpanded,setDirectorCalendarExpanded] = useState(() =>
    typeof window !== 'undefined' && isCalendarOAuthCallback(window.location.search)
  );
  const [directorPlanQueue,setDirectorPlanQueue] = useState({
    status:'IDLE',items:[],hasMore:false,
  });

  const [directorQueueRefresh,setDirectorQueueRefresh]=useState(0);
  const handleInterviewDecisionVerified=()=>{
    setDirectorPlanQueue({status:'PENDING',items:[],hasMore:false});
    setDirectorQueueRefresh(value=>value+1);
  };
  useEffect(() => {
    let cancelled=false;
    if (!['overview','candidates'].includes(activeTab) || currentCapacity!=='tenant_hr_director' || !tenantId) {
      setDirectorPlanQueue({status:'IDLE',items:[],hasMore:false});
      return () => {cancelled=true;};
    }
    setDirectorPlanQueue({status:'PENDING',items:[],hasMore:false});
    api.get('/hr/hiring/interview-plans/pending-decisions',{
      headers:{'X-Tenant-ID':tenantId},params:{limit:12},
    }).then(response=>{
      if(cancelled)return;
      const body=response?.data;
      if(!Array.isArray(body?.items) || body.limit!==12 || typeof body.has_more!=='boolean'
        || body.scope!=='CURRENT_APPROVED_REQUISITIONS'
        || body.items.some(item=>item.status!=='SUBMITTED'
          || typeof item.plan_id!=='string'
          || typeof item.requisition_id!=='string'
          || typeof item.position_title!=='string'
          || typeof item.can_request_decision!=='boolean')) {
        setDirectorPlanQueue({status:'UNAVAILABLE',items:[],hasMore:false});
        return;
      }
      setDirectorPlanQueue({status:'VERIFIED',items:body.items,hasMore:body.has_more});
    }).catch(error=>{
      if(cancelled)return;
      setDirectorPlanQueue({
        status:error?.response?.status===403?'DENIED':'UNAVAILABLE',
        items:[],hasMore:false,
      });
    });
    return ()=>{cancelled=true;};
  },[activeTab,currentCapacity,tenantId,principalId,tenantScopeKey,location.search,directorQueueRefresh]);

  const [workforceView, setWorkforceView] = useState(() => window.location.pathname === '/people/workforce/organization' ? 'organization' : 'directory');
  const [workforceOrganization, setWorkforceOrganization] = useState(null);
  const [workforceOrganizationState, setWorkforceOrganizationState] = useState('IDLE');
  const [workforceOrganizationRefresh, setWorkforceOrganizationRefresh] = useState(0);
  const [workforceStructure, setWorkforceStructure] = useState(null);
  const [workforceStructureStatus, setWorkforceStructureStatus] = useState('IDLE');
  const [workforceStructureFailureCode, setWorkforceStructureFailureCode] = useState(null);
  const [supportingOrganizationOpen, setSupportingOrganizationOpen] = useState(false);
  const [organizationGovernanceOpen, setOrganizationGovernanceOpen] = useState(false);
  const [organizationFormOpen, setOrganizationFormOpen] = useState(false);
  const [organizationRegistryQuery,setOrganizationRegistryQuery] = useState('');
  const [hiringStageFilter,setHiringStageFilter] = useState('ALL');
  const [hiringCandidateSearch,setHiringCandidateSearch] = useState('');
  const [hiringAdvancedOpen,setHiringAdvancedOpen] = useState(false);
  const [hiringAuditOpen,setHiringAuditOpen] = useState(null);
  const [hiringFocusedCandidate,setHiringFocusedCandidate] = useState(null);
  const [hiringSchedulerCandidate,setHiringSchedulerCandidate] = useState(null);
  const hiringSchedulerSurfaceRef = useRef(null);
  useEffect(() => {
    if (!hiringSchedulerCandidate || hiringSchedulerCandidate.scopeKey !== tenantScopeKey) return;
    const surface = hiringSchedulerSurfaceRef.current;
    if (!surface) return;
    surface.focus({preventScroll:true});
    surface.scrollIntoView({behavior:'smooth',block:'start'});
  }, [hiringSchedulerCandidate,tenantScopeKey]);
  const [hiringWorkFilter,setHiringWorkFilter] = useState('ALL');
  const [hiringExactSearchType,setHiringExactSearchType] = useState('candidate_id');
  const [hiringServerFilters,setHiringServerFilters] = useState({candidate_id:'',requisition_id:''});
  const [organizationRegistryFilter,setOrganizationRegistryFilter] = useState('ALL');
  const [organizationFocusedRecordId, setOrganizationFocusedRecordId] = useState(() => {
    if (window.location.pathname !== '/people/workforce/organization') return null;
    const id = new URLSearchParams(window.location.search).get('record');
    return id && /^[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}$/.test(id) ? id : null;
  });
  const [organizationReviewId, setOrganizationReviewId] = useState(null);
  const [organizationDecisionReason, setOrganizationDecisionReason] = useState('');
  const [founderDecisionAcknowledged, setFounderDecisionAcknowledged] = useState(false);
  const [organizationKind, setOrganizationKind] = useState('departments');
  const [departmentModel, setDepartmentModel] = useState('executive');
  const [departmentProductReference, setDepartmentProductReference] = useState('NONE');
  const [approvedBusinessActivityIds, setApprovedBusinessActivityIds] = useState([]);
  const departmentModelManuallyChosenRef = useRef(false);
  const [departmentTemplate, setDepartmentTemplate] = useState('');
  const [departmentCatalogSearch, setDepartmentCatalogSearch] = useState('');
  const [positionCatalogSearch, setPositionCatalogSearch] = useState('');
  const [positionProductReference, setPositionProductReference] = useState('ALL');
  const [positionCatalogSelection, setPositionCatalogSelection] = useState('');
  const [organizationForm, setOrganizationForm] = useState({record_id:'',name:'',parent_id:'',department_id:'',effective_from:'',capacity:'1'});
  const [organizationCommandState, setOrganizationCommandState] = useState({status:'IDLE', message:''});
  const workforceStructureSequenceRef = useRef(0);
  const organizationCommandKeysRef = useRef({});
  const organizationDraftUsageRef = useRef(null);
  // Tenant/capacity changes must never carry a prior employer's inferred
  // department catalogue preference or in-progress UX measurement.
  useEffect(() => {
    departmentModelManuallyChosenRef.current = false;
    organizationDraftUsageRef.current = null;
    setApprovedBusinessActivityIds([]);
    setDepartmentModel('executive');
    setDepartmentProductReference('NONE');
    setPositionCatalogSearch('');
    setPositionCatalogSelection('');
    setPositionProductReference('ALL');
    setOfferCreationCandidateId('');
  }, [tenantScopeKey]);

  const workforceOrganizationSequenceRef = useRef(0);
  const [selectedWorkforceEmployeeId, setSelectedWorkforceEmployeeId] = useState(null);
  const [workforceDetail, setWorkforceDetail] = useState(null);
  const [workforceDetailStatus, setWorkforceDetailStatus] = useState('IDLE');
  const workforceDetailSequenceRef = useRef(0);
  const [workforceSearchDraft, setWorkforceSearchDraft] = useState('');
  const [searchTerm, setSearchTerm] = useState('');
  const [offerFilterDraft,setOfferFilterDraft]=useState({kind:'offer_id',identity:'',status:'',sort:'newest'});
  const [offerFilters,setOfferFilters]=useState({status:'',offer_id:'',candidate_id:'',requisition_id:'',position_title:'',work_location:'',employment_type:'',sort:'newest'});
  const [offerBatchSelection,setOfferBatchSelection]=useState({scope:'',status:'',rows:{}});
  const [offerBatchPreview,setOfferBatchPreview]=useState({scope:'',state:'IDLE',snapshot:null,message:''});
  const [offerCreationCandidateId,setOfferCreationCandidateId]=useState('');
  const [loading, setLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [showProfilePanel, setShowProfilePanel] = useState(false);
  const [showArtifactModal, setShowArtifactModal] = useState(false);
  const [artifactCatalog, setArtifactCatalog] = useState(HR_ARTIFACT_TYPES);
  const [artifactForm, setArtifactForm] = useState(ARTIFACT_FORM_DEFAULTS);
  const [feedback, setFeedback] = useState({ tone: 'ready', title: 'HR Ready', detail: 'People operating system is listening.' });
  const [isRailOpen, setIsRailOpen] = useState(true);
  const [profileRuntime, setProfileRuntime] = useState({
    mode: {
      selectedMode: typeof window !== 'undefined' ? (window.localStorage.getItem('wilsy_profile_mode_v2') || 'day') : 'day',
      resolvedMode: typeof document !== 'undefined' ? (document.documentElement.dataset.wilsyResolvedMode || 'night') : 'night'
    },
    theme: {
      id: 'sovereign-gold',
      label: 'Sovereign Gold',
      color: typeof document !== 'undefined' ? (document.documentElement.style.getPropertyValue('--wilsy-os-accent') || '#d4af37') : '#d4af37'
    }
  });
  const [snapshot, setSnapshot] = useState(createEmptySnapshot);
  const [datasets, setDatasets] = useState(DATASET_DEFAULTS);
  const [pageStates, setPageStates] = useState({
    employees: { ...DEFAULT_PAGE },
    candidates: { ...DEFAULT_PAGE },
    offers: { ...DEFAULT_PAGE },
    jobOpenings: { ...DEFAULT_PAGE },
    payroll: { ...DEFAULT_PAGE },
    benefits: { ...DEFAULT_PAGE },
    performance: { ...DEFAULT_PAGE },
    activity: { ...DEFAULT_PAGE },
    relations: { ...DEFAULT_PAGE },
    timeoff: { ...DEFAULT_PAGE },
    artifacts: { ...DEFAULT_PAGE }
  });
  const [showModal, setShowModal] = useState(false);
  const [showHiringCommand, setShowHiringCommand] = useState(false);
  const [hiringCommand, setHiringCommand] = useState({ kind: '', item: null, scopeKey: null });
  const [hiringForm, setHiringForm] = useState({});
  const [hiringCommandState, setHiringCommandState] = useState({ status: 'IDLE', detail: '' });
  const [applicantReadiness, setApplicantReadiness] = useState({state:'IDLE'});
  const [applicantReadinessRefresh, setApplicantReadinessRefresh] = useState(0);
  useEffect(()=>{
    if(!showHiringCommand || hiringCommand.kind!=='candidateCreate' || !tenantId || !tenantScopeKey){
      setApplicantReadiness({state:'IDLE'});return;
    }
    let active=true;
    setApplicantReadiness({state:'CHECKING'});
    hrService.getHiringApplicantProfileReadiness(tenantId).then(result=>{
      if(!active)return;
      if(result?.state==='CONFIGURED_UNVERIFIED'){
        setApplicantReadiness({state:'CONFIGURED_UNVERIFIED'});
      }else if(result?.state==='BLOCKED'
        &&result?.reason==='APPLICANT_PROFILE_KMS_CONFIGURATION_REQUIRED'){
        setApplicantReadiness({state:'BLOCKED'});
      }else{
        setApplicantReadiness({state:'UNAVAILABLE'});
      }
    }).catch(error=>{
      if(active)setApplicantReadiness({state:error?.response?.status===403?'DENIED':'UNAVAILABLE'});
    });
    return ()=>{active=false;};
  },[showHiringCommand,hiringCommand.kind,tenantId,tenantScopeKey,applicantReadinessRefresh]);
  const [candidateEvidenceState, setCandidateEvidenceState] = useState(createEmptyCandidateEvidenceState);
  const candidateEvidenceOperationRef = useRef(null);
  const [screeningIdentity,setScreeningIdentity] = useState({status:'IDLE',record:null});
  const [screeningIdentityRefresh,setScreeningIdentityRefresh] = useState(0);
  const screeningNotesLength=String(hiringForm.reason||'').trim().length;
  const screeningOutstandingLength=String(hiringForm.screening_outstanding||'').trim().length;
  const screeningReportBlockers=[
    !hiringForm.screening_source && 'Select material reviewed.',
    screeningIdentity.status!=='VERIFIED' && 'Candidate and reviewer identity must be verified by EOS.',
    !hiringForm.screening_role_fit && 'Select the role-fit assessment.',
    screeningNotesLength<60 && ('Decision notes: '+screeningNotesLength+' of 60 minimum characters.'),
    screeningOutstandingLength<10 && ('Outstanding checks: '+screeningOutstandingLength+' of 10 minimum characters.'),
    candidateEvidenceState.status==='VERIFIED' && 'Assessment already verified. Review it before recording the decision.',
  ].filter(Boolean);

  useEffect(()=>{
    const candidate=hiringCommand.item;
    if(!showHiringCommand || hiringCommand.kind!=='candidateTransition'
      || candidate?.stage!=='SCREENING' || !candidate.candidate_id
      || !tenantId || !tenantScopeKey || hiringCommand.scopeKey!==tenantScopeKey){
      setScreeningIdentity({status:'IDLE',record:null});
      return;
    }
    let active=true;
    setScreeningIdentity({status:'LOADING',record:null});
    hrService.getHiringScreeningIdentity(candidate.candidate_id,tenantId)
      .then(record=>{
        if(active && record.candidate_id===candidate.candidate_id)
          setScreeningIdentity({status:'VERIFIED',record});
      })
      .catch(error=>{
        if(!active)return;
        const code=error?.response?.status;
        setScreeningIdentity({status:code===404||code===405?'ROUTE_UNAVAILABLE':code===401||code===403?'DENIED':'UNAVAILABLE',record:null});
      });
    return ()=>{active=false;};
  },[showHiringCommand,hiringCommand.kind,hiringCommand.item?.candidate_id,
     hiringCommand.item?.stage,hiringCommand.scopeKey,tenantId,tenantScopeKey,screeningIdentityRefresh]);

  const hiringCommandKeysRef = useRef(new Map());
  const hiringCommandInFlightRef = useRef(null);
  const [editingItem, setEditingItem] = useState(null);
  const [modalType, setModalType] = useState('employee');
  const [formState, setFormState] = useState({});
  const [dataScopeKey, setDataScopeKey] = useState(null);
  const [datasetReadStates, setDatasetReadStates] = useState(() => createInitialDatasetReadStates());
  const [snapshotReadState, setSnapshotReadState] = useState({ status: HR_READ_STATE.PENDING, verifiedAt: null, lastVerifiedAt: null, lastVerifiedStatus: null, errorCode: null, revalidating: false });
  const snapshotRequestSequenceRef = useRef(0);
  const datasetRequestSequencesRef = useRef({});
  const invalidatedSessionScopeKeyRef = useRef(null);
  const {
    events: telemetryEvents = [],
    isSyncing: telemetrySyncing,
    error: telemetryError
  } = useTelemetryFeed(tenantId);

  /**
   * @function invalidateHrSessionScope
   * @description Clears all HR state and rejects pending reads after EOS rejects the session.
   * @param {string} scopeKey - Exact authenticated principal, tenant, and session generation.
   * @param {string} errorCode - Sanitized source error code for the authentication state.
   * @returns {boolean} Whether the current HR scope was invalidated.
   * @collaboration A 401 from any HR source invalidates all parallel requests for this scope.
   */
  const invalidateHrSessionScope = useCallback((scopeKey, errorCode) => {
    if (!scopeKey || tenantScopeKeyRef.current !== scopeKey) return false;
    invalidatedSessionScopeKeyRef.current = scopeKey;
    snapshotRequestSequenceRef.current += 1;
    for (const datasetName of Object.keys(DATASET_DEFAULTS)) {
      datasetRequestSequencesRef.current[datasetName] = (datasetRequestSequencesRef.current[datasetName] || 0) + 1;
    }
    workforceDetailSequenceRef.current += 1;
    workforceOrganizationSequenceRef.current += 1;
    workforceStructureSequenceRef.current += 1;
    organizationCommandKeysRef.current = {};
    setWorkforceStructure(null);
    setWorkforceStructureStatus('IDLE');
    setWorkforceStructureFailureCode(null);
    setSupportingOrganizationOpen(false);
    setOrganizationFormOpen(false);
    setOrganizationFocusedRecordId(null);
    setOrganizationReviewId(null);
    setOrganizationDecisionReason('');
    setOrganizationCommandState({status:'IDLE',message:''});
    setWorkforceOrganization(null);
    setWorkforceOrganizationState('IDLE');
    setWorkforceView(window.location.pathname === '/people/workforce/organization' ? 'organization' : 'directory');
    setSelectedWorkforceEmployeeId(null);
    setWorkforceDetail(null);
    setWorkforceDetailStatus('IDLE');
    setSnapshot(createEmptySnapshot());
    setSnapshotReadState({ status: HR_READ_STATE.AUTHENTICATION_REQUIRED, verifiedAt: null, lastVerifiedAt: null, lastVerifiedStatus: null, errorCode, revalidating: false });
    setDatasets(DATASET_DEFAULTS);
    setDatasetReadStates(createInitialDatasetReadStates(HR_READ_STATE.AUTHENTICATION_REQUIRED));
    hiringCommandKeysRef.current.clear();
    hiringCommandInFlightRef.current = null;
    setShowHiringCommand(false);
    setHiringCommand({ kind: '', item: null, scopeKey: null });
    setHiringForm({});
    candidateEvidenceOperationRef.current = null;
    setCandidateEvidenceState(createEmptyCandidateEvidenceState());
    setHiringCommandState({ status: 'IDLE', detail: '' });
    setDataScopeKey(null);
    setIsRefreshing(false);
    setLoading(false);
    setFeedback({ tone: 'risk', title: 'Authentication required', detail: 'The current EOS session could not be verified. Sign in again to reopen HR data.' });
    return true;
  }, []);

  useEffect(() => {
    if (previousTenantScopeKeyRef.current === tenantScopeKey) return;
    previousTenantScopeKeyRef.current = tenantScopeKey;
    setDataScopeKey(null);
    workforceOrganizationSequenceRef.current += 1;
    workforceStructureSequenceRef.current += 1;
    organizationCommandKeysRef.current = {};
    setWorkforceStructure(null);
    setWorkforceStructureStatus('IDLE');
    setWorkforceStructureFailureCode(null);
    setSupportingOrganizationOpen(false);
    setOrganizationFormOpen(false);
    setOrganizationReviewId(null);
    setOrganizationDecisionReason('');
    setOrganizationCommandState({status:'IDLE',message:''});
    setWorkforceOrganization(null);
    setWorkforceOrganizationState('IDLE');
    setWorkforceView(window.location.pathname === '/people/workforce/organization' ? 'organization' : 'directory');
    setSearchTerm('');
    setWorkforceSearchDraft('');
    setSelectedWorkforceEmployeeId(null);
    workforceDetailSequenceRef.current += 1;
    setWorkforceDetail(null);
    setWorkforceDetailStatus('IDLE');
    hiringCommandKeysRef.current.clear();
    hiringCommandInFlightRef.current = null;
    setShowHiringCommand(false);
    setHiringCommand({ kind: '', item: null, scopeKey: null });
    setHiringForm({});
    candidateEvidenceOperationRef.current = null;
    setCandidateEvidenceState(createEmptyCandidateEvidenceState());
    setHiringCommandState({ status: 'IDLE', detail: '' });
    snapshotRequestSequenceRef.current += 1;
    datasetRequestSequencesRef.current = {};
    setSnapshot(createEmptySnapshot());
    setSnapshotReadState({ status: tenantScopeKey ? HR_READ_STATE.PENDING : HR_READ_STATE.AUTHENTICATION_REQUIRED, verifiedAt: null, lastVerifiedAt: null, lastVerifiedStatus: null, errorCode: null, revalidating: false });
    setDatasets(DATASET_DEFAULTS);
    setDatasetReadStates(createInitialDatasetReadStates(tenantScopeKey ? HR_READ_STATE.PENDING : HR_READ_STATE.AUTHENTICATION_REQUIRED));
    setArtifactCatalog(HR_ARTIFACT_TYPES);
    setArtifactForm(ARTIFACT_FORM_DEFAULTS);
    setFormState({});
    setEditingItem(null);
    setShowModal(false);
    setShowArtifactModal(false);
    setShowProfilePanel(false);
    setLoading(Boolean(tenantScopeKey));
    setIsRefreshing(false);
    if (!tenantScopeKey) {
      setFeedback({
        tone: 'warning',
        title: 'Authenticated tenant required',
        detail: 'HR data and commands are unavailable until Python EOS provides a current principal and matching tenant workspace.'
      });
    }
  }, [tenantScopeKey]);
  const hrActivities = useMemo(() => telemetryEvents.filter(event => String(event.eventType || '').toUpperCase().includes('HR')).slice(0, 8), [telemetryEvents]);
  const telemetryCount = telemetryError || telemetrySyncing ? 'Unavailable' : hrActivities.length;
  const activeConfig = getTabConfig(activeTab);
  const workspace = useMemo(() => buildHrWorkspace({ activeTab, snapshot, datasets, datasetReadStates, snapshotReadState, telemetryCount }), [activeTab, datasetReadStates, datasets, snapshot, snapshotReadState, telemetryCount]);
  const operatorName = resolveOperatorName(user);
  const activeArtifactTemplate = ARTIFACT_TEMPLATE_GUIDANCE[artifactForm.artifactType] || ARTIFACT_TEMPLATE_GUIDANCE.employment_contract;
  const artifactRequiresRelations = isEmployeeRelationsArtifact(artifactForm.artifactType);
  const roleOptions = useMemo(() => uniqueOptions(
    ROLE_OPTIONS,
    datasets.jobOpenings.items.map(item => item.title || item.name),
    datasets.employees.items.map(item => item.position || item.title)
  ), [datasets.employees.items, datasets.jobOpenings.items]);
  const departmentOptions = useMemo(() => uniqueOptions(
    DEPARTMENT_OPTIONS,
    datasets.employees.items.map(item => item.department),
    datasets.jobOpenings.items.map(item => item.department)
  ), [datasets.employees.items, datasets.jobOpenings.items]);
  const managerOptions = useMemo(() => {
    const managementRows = datasets.employees.items.filter(item => (
      /founder|chief|executive|director|head|manager|lead|supervisor/i.test(`${item.position || ''} ${item.role || ''} ${item.department || ''}`)
    ));
    return uniqueOptions(
      [operatorName],
      managementRows.map(item => item.name || item.employeeName || item.email),
      datasets.employees.items.map(item => item.manager || item.reportingLine)
    );
  }, [datasets.employees.items, operatorName]);
  const employeeOptions = useMemo(() => uniqueOptions(
    datasets.employees.items.map(item => item.name || item.employeeName || item.email),
    [operatorName]
  ), [datasets.employees.items, operatorName]);
  const benefitMath = useMemo(() => calculateBenefitMath(formState), [formState]);
  const identityPosture = useMemo(() => resolveIdentityPosture(formState), [formState]);
  const roleProfile = useMemo(() => resolveRoleProfile(formState.position || formState.title || formState.roleTitle), [formState.position, formState.roleTitle, formState.title]);
  const candidateStageWorkflow = useMemo(() => RECRUITING_STAGE_WORKFLOWS[formState.stage] || RECRUITING_STAGE_WORKFLOWS.New, [formState.stage]);
  const leaveMath = useMemo(() => calculateLeaveMath(formState), [formState]);
  const payrollMath = useMemo(() => calculatePayrollMath(formState), [formState]);
  const performanceMath = useMemo(() => calculatePerformanceMath(formState), [formState]);
  const selectedBenefitPlan = useMemo(() => resolveBenefitPackage(formState.name || formState.benefits), [formState.benefits, formState.name]);
  const artifactRemunerationMath = useMemo(() => calculateArtifactRemunerationMath(artifactForm), [artifactForm]);
  const artifactAddressPosture = useMemo(() => resolveAddressPosture(artifactForm), [artifactForm]);
  const getFieldOptions = useCallback((config = {}) => {
    if (config.optionSet === 'roles') return roleOptions;
    if (config.optionSet === 'departments') return departmentOptions;
    if (config.optionSet === 'managers') return managerOptions;
    if (config.optionSet === 'employees') return employeeOptions;
    return config.options || [];
  }, [departmentOptions, employeeOptions, managerOptions, roleOptions]);

  /**
   * @function useEffect
   * @description Hydrates shared Wilsy OS profile runtime tokens before the HR profile panel opens.
   * @returns {undefined} React cleanup placeholder.
   * @collaboration HR must inherit the same account, accent and day-night settings as Executive instead of becoming a separate island.
   */
  useEffect(() => {
    const runtime = hydrateWilsyProfileRuntime({
      defaultAccent: activeTenant?.branding?.accentColor
        || activeTenant?.branding?.primaryColor
        || activeTenant?.themeColor
        || '#d4af37'
    });
    setProfileRuntime(runtime);

    /**
     * @function handleProfileModeRuntime
     * @description Mirrors global profile mode changes into the HR shell runtime state.
     * @param {CustomEvent} event - Shared Wilsy profile mode event.
     * @returns {void}
     * @collaboration HR must react to profile mode changes with the same deterministic shell contract as Executive.
     */
    const handleProfileModeRuntime = (event = {}) => {
      setProfileRuntime(previous => ({
        ...previous,
        mode: event.detail || previous.mode
      }));
    };

    /**
     * @function handleProfileThemeRuntime
     * @description Mirrors global tenant accent changes into the HR shell runtime state.
     * @param {CustomEvent} event - Shared Wilsy profile theme event.
     * @returns {void}
     * @collaboration Tenant accent changes should brand HR instantly without opening or remounting the profile panel.
     */
    const handleProfileThemeRuntime = (event = {}) => {
      setProfileRuntime(previous => ({
        ...previous,
        theme: event.detail || previous.theme
      }));
    };

    window.addEventListener('wilsy:profile-mode-change', handleProfileModeRuntime);
    window.addEventListener('wilsy:profile-theme-change', handleProfileThemeRuntime);

    return () => {
      window.removeEventListener('wilsy:profile-mode-change', handleProfileModeRuntime);
      window.removeEventListener('wilsy:profile-theme-change', handleProfileThemeRuntime);
    };
  }, [activeTenant?.branding?.accentColor, activeTenant?.branding?.primaryColor, activeTenant?.themeColor]);

  /**
   * @function pushFeedback
   * @description Publishes command feedback in the HR cockpit.
   * @param {Object} packet - Feedback packet.
   * @returns {void}
   * @collaboration HR operators need immediate confirmation for source reads and mutations.
   */
  const pushFeedback = useCallback((packet = {}) => {
    setFeedback({
      tone: packet.tone || 'ready',
      title: packet.title || 'Command Accepted',
      detail: packet.detail || 'HR command completed.'
    });
  }, []);

  /**
   * @function handleProfileThemeChange
   * @description Converts shared profile accent changes into HR cockpit feedback.
   * @param {string} color - Applied accent color.
   * @param {Object} theme - Applied theme token.
   * @returns {void}
   * @collaboration Tenant accents must visibly and operationally propagate across HR without dashboard-specific rewrites.
   */
  const handleProfileThemeChange = useCallback((color = '', theme = {}) => {
    setProfileRuntime(previous => ({
      ...previous,
      theme: {
        ...theme,
        color: color || theme.color || previous.theme?.color || '#d4af37',
        label: theme.label || previous.theme?.label || 'Tenant Accent'
      }
    }));
    pushFeedback({
      tone: 'ready',
      title: theme.label || 'Theme selected',
      detail: `Shared OS accent ${color || theme.color || 'selected'} is now applied to HR.`
    });
  }, [pushFeedback]);

  /**
   * @function handleProfileModeChange
   * @description Converts shared day/night/auto changes into HR cockpit feedback.
   * @param {string} mode - Selected mode.
   * @param {Object} modeToken - Resolved mode token.
   * @returns {void}
   * @collaboration Mode switching must be a real operating preference that every dashboard acknowledges.
   */
  const handleProfileModeChange = useCallback((mode = 'day', modeToken = {}) => {
    setProfileRuntime(previous => ({
      ...previous,
      mode: {
        ...modeToken,
        selectedMode: modeToken.selectedMode || mode || 'day',
        resolvedMode: modeToken.resolvedMode || mode || 'day'
      }
    }));
    pushFeedback({
      tone: 'ready',
      title: 'Profile mode changed',
      detail: `${String(mode).toUpperCase()} resolved to ${String(modeToken.resolvedMode || mode).toUpperCase()} for the HR cockpit.`
    });
  }, [pushFeedback]);

  /**
   * @function handleProfilePanelAction
   * @description Routes shared profile account commands into HR command feedback.
   * @param {Object} action - Profile command action packet.
   * @returns {void}
   * @collaboration My Account commands must feel native inside HR while remaining governed by the shared profile panel.
   */
  const handleProfilePanelAction = useCallback((action = {}) => {
    const label = action.label || action.command?.label || action.theme?.label || 'Profile command';
    const details = {
      mode: 'Shared profile mode updated the HR runtime.',
      theme: 'Tenant accent now brands HR controls and focus states.',
      account: 'My Account identity, security, devices, sessions and activity sources opened.',
      'account-command': `${action.command?.label || 'Account'} source inspected from HR.`,
      default: 'Shared Wilsy OS profile command executed inside HR.'
    };
    pushFeedback({
      tone: action.type === 'theme' || action.type === 'mode' ? 'ready' : 'info',
      title: label,
      detail: details[action.type] || details.default
    });
  }, [pushFeedback]);

  /**
   * @function fetchSnapshot
   * @description Loads the HR operating snapshot from the backend ledger.
   * @returns {Promise<void>}
   * @collaboration First viewport KPIs should come from one backend summary instead of client-side guessing.
   */
  const fetchSnapshot = useCallback(async () => {
    const requestedScopeKey = tenantScopeKey;
    if (!tenantId || !requestedScopeKey || invalidatedSessionScopeKeyRef.current === requestedScopeKey) return { status: HR_READ_STATE.AUTHENTICATION_REQUIRED };
    const requestSequence = snapshotRequestSequenceRef.current + 1;
    snapshotRequestSequenceRef.current = requestSequence;
    setSnapshotReadState((previous) => ({ ...previous, revalidating: true, errorCode: null }));
    try {
      const response = await api.get('/hr/workforce/overview', { headers: { 'X-Tenant-ID': tenantId } });
      const payload = response?.data;
      if (!payload || payload.schema !== 'WILSY-PEOPLE-WORKFORCE-OVERVIEW/V1'
        || payload.source !== 'AUTHORISED_HR_EMPLOYEE_REGISTRY'
        || payload.tenant_id !== tenantId || !payload.metrics
        || !Number.isSafeInteger(payload.metrics.active_employees) || payload.metrics.active_employees < 0
        || !Number.isSafeInteger(payload.metrics.departments) || payload.metrics.departments < 0) {
        throw Object.assign(new Error('HR_OVERVIEW_PROVENANCE_INVALID'),
          { code: 'HR_OVERVIEW_PROVENANCE_INVALID' });
      }
      const verifiedSnapshot = normalizeSnapshot({
        sourceStatus: 'SOURCE_VERIFIED',
        summary: { employee: {
          total: payload.metrics.active_employees,
          departments: payload.metrics.departments,
        } },
        timestamp: payload.generated_at,
      });
      if (tenantScopeKeyRef.current !== requestedScopeKey || snapshotRequestSequenceRef.current !== requestSequence) return { status: 'SUPERSEDED' };
      const verifiedAt = new Date().toISOString();
      setSnapshot(verifiedSnapshot);
      setSnapshotReadState({ status: HR_READ_STATE.VERIFIED_DATA, verifiedAt, lastVerifiedAt: verifiedAt, lastVerifiedStatus: HR_READ_STATE.VERIFIED_DATA, errorCode: null, revalidating: false });
      return { status: HR_READ_STATE.VERIFIED_DATA };
    } catch (error) {
      if (tenantScopeKeyRef.current !== requestedScopeKey || snapshotRequestSequenceRef.current !== requestSequence) return { status: 'SUPERSEDED' };
      const failureState = classifyHrReadFailure(error);
      const errorCode = hrReadErrorCode(error);
      if (failureState === HR_READ_STATE.AUTHENTICATION_REQUIRED) {
        invalidateHrSessionScope(requestedScopeKey, errorCode);
      } else if (failureState === HR_READ_STATE.ACCESS_DENIED) {
        setSnapshot(createEmptySnapshot());
        setSnapshotReadState({ status: failureState, verifiedAt: null, lastVerifiedAt: null, lastVerifiedStatus: null, errorCode, revalidating: false });
      } else {
        setSnapshotReadState((previous) => unavailableReadState(previous, errorCode));
      }
      pushFeedback(resolveHrErrorFeedback(error, 'HR summary unavailable'));
      return { status: failureState };
    }
  }, [invalidateHrSessionScope, pushFeedback, tenantId, tenantScopeKey, offerFilters]);

  /**
   * @function fetchTabData
   * @description Fetches one HR workspace dataset.
   * @param {string} tabName - HR tab id.
   * @param {Object} targetPage - Pagination state.
   * @param {string} currentSearch - Search string.
   * @returns {Promise<void>}
   * @collaboration Fetching by active process keeps HR responsive with large workforce ledgers.
   */
  const fetchTabData = useCallback(async (tabName, targetPage = DEFAULT_PAGE, currentSearch = '') => {
    const requestedScopeKey = tenantScopeKey;
    if (!tenantId || !requestedScopeKey || invalidatedSessionScopeKeyRef.current === requestedScopeKey) return { status: HR_READ_STATE.AUTHENTICATION_REQUIRED };
    const requestSequence = (datasetRequestSequencesRef.current[tabName] || 0) + 1;
    datasetRequestSequencesRef.current[tabName] = requestSequence;
    setDatasetReadStates((previous) => ({ ...previous, [tabName]: { ...(previous[tabName] || {}), revalidating: true, errorCode: null } }));
    const params = { limit: targetPage.limit, offset: targetPage.offset, search: currentSearch };
    const readers = {
      employees: async () => {
        const query = typeof currentSearch === 'string' ? currentSearch.trim() : '';
        const response = await api.get('/hr/workforce', {
          params: {
            limit: params.limit,
            offset: params.offset,
            ...(query.length >= 2 ? { q: query } : {})
          },
          headers: { 'X-Tenant-ID': tenantId }
        });
        const sourcePage = response?.data;
        if (sourcePage?.source !== 'AUTHORISED_HR_EMPLOYEE_REGISTRY'
          || !Array.isArray(sourcePage.items)
          || sourcePage.items.some(employee => !employee || typeof employee.employeeId !== 'string'
            || employee.employeeId.length === 0)) {
          throw Object.assign(new Error('HR_WORKFORCE_PROVENANCE_INVALID'), { code: 'HR_WORKFORCE_PROVENANCE_INVALID' });
        }
        return {
          items: sourcePage.items.map(employee => ({
            id: employee.employeeId,
            employeeId: employee.employeeId,
            name: employee.displayName || employee.preferredName || 'Name unavailable',
            email: employee.workEmail || null,
            department: employee.department || null,
            position: employee.jobTitle || null,
            managerId: employee.managerId || null,
            status: employee.employmentStatus || null,
          })),
          total: sourcePage.total,
          limit: sourcePage.limit,
          offset: sourcePage.offset,
          hasMore: sourcePage.hasMore,
          source: sourcePage.source,
        };
      },
      candidates: () => hrService.getHiringCandidates(tenantId, {
        ...params, ...(activeTab==='candidates' ? hiringServerFilters : {}),
      }),
      offers: async () => {
        // The Offers register is an interactive authoritative source. Use
        // the same authenticated Axios transport as live Headcount Overview;
        // never let an additional HR-service circuit suppress its GET before
        // DevTools Network. Do not infer an empty register on error.
        const response = await api.get('/hr/hiring/offers', {
          params: {
            tenantId,
            limit: params.limit,
            offset: params.offset,
            ...Object.fromEntries(Object.entries(offerFilters)
              .filter(([key, value]) => key === 'sort' || (typeof value === 'string' && value.trim())))
          },
          headers: { 'X-Tenant-ID': tenantId },
          disableSourceBackoff: true,
        });
        const page = response?.data;
        if (!page || typeof page !== 'object' || Array.isArray(page)
          || !Array.isArray(page.items)
          || !Number.isSafeInteger(page.total) || page.total < page.items.length
          || page.limit !== params.limit || page.offset !== params.offset
          || typeof page.hasMore !== 'boolean'
          || page.hasMore !== (page.offset + page.items.length < page.total)) {
          throw Object.assign(new Error('HR_HIRING_OFFER_PAGE_INVALID'),
            { code:'HR_HIRING_OFFER_PAGE_INVALID', status:502 });
        }
        return page;
      },
      jobOpenings: async () => {
        // Existing canonical governed requisition source; do not call the
        // retired BFF /hr/recruitment/openings prototype route.
        const response = await api.get('/hr/headcount-requisitions/overview', {
          params: { limit: params.limit, offset: params.offset },
          headers: { 'X-Tenant-ID': tenantId },
        });
        const source = response?.data;
        if (source?.schema !== 'WILSY-HEADCOUNT-OVERVIEW/V1'
          || source?.source !== 'EOS_HEADCOUNT_REQUISITIONS'
          || source?.tenant_id !== tenantId || !Array.isArray(source.items)
          || !Number.isSafeInteger(source.total) || source.total < source.items.length
          || source.limit !== params.limit || source.offset !== params.offset
          || typeof source.hasMore !== 'boolean'
          || source.items.some(item => typeof item?.requisition_id !== 'string'
            || typeof item?.position_title !== 'string'
            || !['DRAFT', 'SUBMITTED', 'APPROVED', 'REJECTED'].includes(item?.status))) {
          throw Object.assign(new Error('HR_HEADCOUNT_PROVENANCE_INVALID'),
            { code: 'HR_HEADCOUNT_PROVENANCE_INVALID' });
        }
        return {
          items: source.items.map(item => ({
            id: item.requisition_id,
            title: item.position_title,
            department: item.department_id,
            location: item.work_location,
            employment_type: item.employment_type,
            status: item.status,
            headcount: item.headcount,
            revision: item.revision,
            current_principal_is_maker: item.current_principal_is_maker === true,
          })),
          total: source.total,
          offset: source.offset,
          limit: source.limit,
          hasMore: source.hasMore,
        };
      },
      payroll: () => hrService.getPayrollSummary(tenantId, params),
      benefits: () => hrService.getBenefits(tenantId, params),
      performance: () => hrService.getPerformanceReviews(tenantId, params),
      activity: () => Promise.resolve({ authorityUnavailable: 'HR_WORK_LOG_AUTHORITY_NOT_CERTIFIED' }),
      relations: () => Promise.resolve({ authorityUnavailable: 'HR_EMPLOYEE_RELATION_ROUTE_NOT_CERTIFIED' }),
      timeoff: () => hrService.getTimeOffRequests(tenantId, params),
      artifacts: () => Promise.resolve({ authorityUnavailable: 'HR_ARTIFACT_CLIENT_CONTRACT_NOT_CERTIFIED' })
    };
    try {
      const payload = await readers[tabName]();
      if (tenantScopeKeyRef.current !== requestedScopeKey || datasetRequestSequencesRef.current[tabName] !== requestSequence) return { status: 'SUPERSEDED' };
      if (payload?.authorityUnavailable) {
        setDatasetReadStates((previous) => ({ ...previous, [tabName]: unavailableReadState(previous[tabName], payload.authorityUnavailable) }));
        return { status: HR_READ_STATE.SOURCE_UNAVAILABLE };
      }
      if (tabName === 'candidates' && (!Array.isArray(payload?.items) || payload.items.some((item) => (
        !item || item.tenant_id !== tenantId || typeof item.candidate_id !== 'string'
        || typeof item.requisition_id !== 'string'
        || !['APPLIED', 'SCREENING', 'INTERVIEW', 'REFERENCE_CHECK', 'SELECTED', 'DECLINED', 'WITHDRAWN'].includes(item.stage)
        || !Number.isSafeInteger(item.revision) || item.revision < 1
        || typeof item.fingerprint !== 'string' || !/^[0-9a-f]{128}$/.test(item.fingerprint)
      )))) throw Object.assign(new Error('HR_HIRING_CANDIDATE_PAGE_INVALID'), { code: 'HR_HIRING_CANDIDATE_PAGE_INVALID' });
      if (tabName === 'offers' && (!Array.isArray(payload?.items) || payload.items.some((item) => (
        !item || item.tenant_id !== tenantId || typeof item.offer_id !== 'string'
        || typeof item.candidate_id !== 'string' || typeof item.requisition_id !== 'string'
        || !['DRAFT', 'SUBMITTED', 'APPROVED', 'REJECTED', 'SENT', 'ACCEPTED', 'DECLINED', 'WITHDRAWN', 'EXPIRED'].includes(item.status)
        || !Number.isSafeInteger(item.revision) || item.revision < 1
        || typeof item.fingerprint !== 'string' || !/^[0-9a-f]{128}$/.test(item.fingerprint)
      )))) throw Object.assign(new Error('HR_HIRING_OFFER_PAGE_INVALID'), { code: 'HR_HIRING_OFFER_PAGE_INVALID' });
      const verifiedDataset = normalizeDataset(payload);
      const verifiedAt = new Date().toISOString();
      const state = verifiedDataset.total === 0 && verifiedDataset.items.length === 0 ? HR_READ_STATE.VERIFIED_EMPTY : HR_READ_STATE.VERIFIED_DATA;
      setDatasets((previous) => ({ ...previous, [tabName]: verifiedDataset }));
      setDatasetReadStates((previous) => ({ ...previous, [tabName]: { status: state, verifiedAt, lastVerifiedAt: verifiedAt, lastVerifiedStatus: state, errorCode: null, revalidating: false } }));
      if (tabName === 'artifacts' && Array.isArray(payload.catalog) && payload.catalog.length) setArtifactCatalog(payload.catalog);
      return { status: state, dataset: verifiedDataset };
    } catch (error) {
      if (tenantScopeKeyRef.current !== requestedScopeKey || datasetRequestSequencesRef.current[tabName] !== requestSequence) return { status: 'SUPERSEDED' };
      const failureState = classifyHrReadFailure(error);
      const errorCode = hrReadErrorCode(error);
      if (failureState === HR_READ_STATE.AUTHENTICATION_REQUIRED) {
        invalidateHrSessionScope(requestedScopeKey, errorCode);
      } else if (failureState === HR_READ_STATE.ACCESS_DENIED) {
        setDatasets((previous) => ({ ...previous, [tabName]: { ...EMPTY_DATASET, limit: targetPage.limit, offset: targetPage.offset } }));
        setDatasetReadStates((previous) => ({ ...previous, [tabName]: { status: failureState, verifiedAt: null, lastVerifiedAt: null, lastVerifiedStatus: null, errorCode, revalidating: false } }));
      } else {
        setDatasetReadStates((previous) => ({ ...previous, [tabName]: unavailableReadState(previous[tabName], errorCode) }));
      }
      pushFeedback(resolveHrErrorFeedback(error, `${getTabConfig(tabName).label} unavailable`));
      return { status: failureState };
    }
  }, [activeTab, hiringServerFilters, invalidateHrSessionScope, pushFeedback, tenantId, tenantScopeKey]);

  /**
   * @function loadDashboard
   * @description Hydrates snapshot and active HR process data.
   * @returns {Promise<void>}
   * @collaboration Refresh should be useful and bounded, not a full-page freeze.
   */
  const loadDashboard = useCallback(async () => {
    if (!tenantId || !tenantScopeKey) {
      setDataScopeKey(null);
      setSnapshot(createEmptySnapshot());
      setSnapshotReadState({ status: HR_READ_STATE.AUTHENTICATION_REQUIRED, verifiedAt: null, lastVerifiedAt: null, lastVerifiedStatus: null, errorCode: null, revalidating: false });
      setDatasets(DATASET_DEFAULTS);
      setDatasetReadStates(createInitialDatasetReadStates(HR_READ_STATE.AUTHENTICATION_REQUIRED));
      setIsRefreshing(false);
      setLoading(false);
      return;
    }
    const requestedScopeKey = tenantScopeKey;
    setIsRefreshing(true);
    const sourceTab = Object.prototype.hasOwnProperty.call(pageStates, activeTab)
      ? activeTab : null;
    const reads = activeTab === 'overview'
      ? [
          fetchSnapshot(),
          fetchTabData('employees', pageStates.employees, ''),
          fetchTabData('candidates', pageStates.candidates, ''),
          fetchTabData('offers', pageStates.offers, ''),
          fetchTabData('jobOpenings', pageStates.jobOpenings, ''),
        ]
      : activeTab === 'candidates'
        ? [
            fetchTabData('candidates', pageStates.candidates, searchTerm),
            fetchTabData('jobOpenings', pageStates.jobOpenings, ''),
          ]
        : activeTab === 'offers'
          ? [
              fetchTabData('offers', pageStates.offers, ''),
              fetchTabData('candidates', pageStates.candidates, ''),
              fetchTabData('jobOpenings', pageStates.jobOpenings, ''),
            ]
        : sourceTab ? [fetchTabData(sourceTab, pageStates[sourceTab], searchTerm)] : [];
    // An authenticated exact-scope shell is not an authorized source result.
    // Render immediately with PENDING per-source states while independent EOS
    // reads continue. One slow source must not lock the entire People surface.
    // No record or count is admitted until its own provenance validation passes.
    if (tenantScopeKeyRef.current === requestedScopeKey
      && invalidatedSessionScopeKeyRef.current !== requestedScopeKey) {
      setDataScopeKey(requestedScopeKey);
      setLoading(false);
    }
    // Hiring reads candidates and approved headcount for authorized intake.
    // Offers reads its canonical offers, selected candidates and headcount,
    // because preparation requires all three independently authorized sources.
    // Other non-Overview lanes still fetch only their own source.
    const outcomes = await Promise.all(reads);
    if (tenantScopeKeyRef.current !== requestedScopeKey) return;
    if (outcomes.some((outcome) => outcome.status === HR_READ_STATE.AUTHENTICATION_REQUIRED)) {
      setDataScopeKey(null);
      setIsRefreshing(false);
      setLoading(false);
      return;
    }
    setDataScopeKey(requestedScopeKey);
    setIsRefreshing(false);
    setLoading(false);
  }, [activeTab, fetchSnapshot, fetchTabData, pageStates, searchTerm, tenantId, tenantScopeKey]);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  // Organization read is a bounded observational projection, not an approved
  // department registry. Fresh EOS authorization is required every time the
  // view is entered or refreshed; superseded tenant results are discarded.
  useEffect(() => {
    if (activeTab !== 'employees' || workforceView !== 'organization' || !tenantScopeKey) return undefined;
    const scope = tenantScopeKey;
    const sequence = ++workforceOrganizationSequenceRef.current;
    setWorkforceOrganization(null);
    setWorkforceOrganizationState('PENDING');
    void api.get('/hr/workforce/organization', {headers: {'X-Tenant-ID': tenantId}})
      .then(response => {
        if (sequence !== workforceOrganizationSequenceRef.current
          || tenantScopeKeyRef.current !== scope
          || invalidatedSessionScopeKeyRef.current === scope) return;
        const data = response?.data;
        const rows = data?.departments;
        const valid = data?.schema === 'WILSY-HR-WORKFORCE-ORGANIZATION/V1'
          && data?.source === 'AUTHORISED_HR_EMPLOYEE_REGISTRY'
          && data?.status === 'OBSERVED_EMPLOYEE_DISTRIBUTION'
          && data?.tenant_id === tenantId
          && Number.isSafeInteger(data?.active_employees) && data.active_employees >= 0
          && Number.isSafeInteger(data?.unassigned_employees) && data.unassigned_employees >= 0
          && Number.isSafeInteger(data?.department_count)
          && Array.isArray(rows) && rows.length === data.department_count && rows.length <= 200
          && rows.every(row => typeof row?.name === 'string' && row.name.length > 0
            && Number.isSafeInteger(row?.active_employees) && row.active_employees >= 1)
          && rows.reduce((count, row) => count + row.active_employees, data.unassigned_employees)
             === data.active_employees;
        if (!valid) {setWorkforceOrganizationState('UNAVAILABLE'); return;}
        setWorkforceOrganization(data);
        setWorkforceOrganizationState('VERIFIED');
      })
      .catch(error => {
        if (sequence !== workforceOrganizationSequenceRef.current
          || tenantScopeKeyRef.current !== scope) return;
        if (classifyHrReadFailure(error) === HR_READ_STATE.AUTHENTICATION_REQUIRED) {
          invalidateHrSessionScope(scope, hrReadErrorCode(error));
          return;
        }
        setWorkforceOrganizationState(error?.response?.status === 403 ? 'DENIED' : 'UNAVAILABLE');
      });
    return () => {workforceOrganizationSequenceRef.current += 1;};
  }, [activeTab, workforceView, workforceOrganizationRefresh, tenantScopeKey, tenantId]);

  // Independent emerging-canonical organization registry. The verified
  // employee distribution above never substitutes for approved departments.
  useEffect(() => {
    if (activeTab !== 'employees' || workforceView !== 'organization' || !tenantScopeKey) return undefined;
    const scope = tenantScopeKey;
    const seq = ++workforceStructureSequenceRef.current;
    setWorkforceStructure(null);
    setWorkforceStructureStatus('PENDING');
    setWorkforceStructureFailureCode(null);
    void api.get('/hr/workforce/structure', {headers: {'X-Tenant-ID': tenantId}})
      .then(response => {
        if (seq !== workforceStructureSequenceRef.current
          || tenantScopeKeyRef.current !== scope
          || invalidatedSessionScopeKeyRef.current === scope) return;
        const data = response?.data;
        const items = data?.items;
        const valid = data?.schema === 'WILSY-HR-ORGANIZATION-REGISTRY/V1'
          && data?.source === 'EOS_HR_ORGANIZATION_REGISTRY'
          && data?.tenant_id === tenantId
          && Number.isSafeInteger(data?.count)
          && Array.isArray(items) && items.length === data.count && items.length <= 200
          && items.every(item => ['DEPARTMENT','POSITION'].includes(item?.kind)
            && ['DRAFT','SUBMITTED','APPROVED','REJECTED','RETIRED'].includes(item?.status)
            && typeof item?.record_id === 'string' && typeof item?.name === 'string'
            && Number.isSafeInteger(item?.revision) && item.revision >= 1);
        if (!valid) { setWorkforceStructureFailureCode('INVALID_SOURCE_ENVELOPE'); setWorkforceStructureStatus('UNAVAILABLE'); return; }
        setWorkforceStructure(data);
        setWorkforceStructureFailureCode(null);
        setWorkforceStructureStatus('VERIFIED');
      })
      .catch(error => {
        if (seq !== workforceStructureSequenceRef.current || tenantScopeKeyRef.current !== scope) return;
        if (classifyHrReadFailure(error) === HR_READ_STATE.AUTHENTICATION_REQUIRED) {
          invalidateHrSessionScope(scope, hrReadErrorCode(error));
          return;
        }
        setWorkforceStructureFailureCode(error?.response?.status === 403 ? 'PERMISSION_DENIED' : error?.response?.status === 404 ? 'HTTP_404_REGISTRY_NOT_FOUND' : error?.response?.status === 503 ? 'SOURCE_UNAVAILABLE_503' : error?.response?.status ? 'HTTP_' + error.response.status : 'TRANSPORT_UNAVAILABLE');
        setWorkforceStructureStatus(error?.response?.status === 403 ? 'DENIED' : 'UNAVAILABLE');
      });
    return () => { workforceStructureSequenceRef.current += 1; };
  }, [activeTab, workforceView, workforceOrganizationRefresh, tenantId, tenantScopeKey]);

  /**
   * @function runOrganizationCommand
   * @description Execute one exact-tenant EOS organization command, then require
   * an independent matching registry readback before displaying verified change.
   * Pending-key retention makes safe retries use the same idempotency evidence.
   * Neither UI state nor this function grants department approval or IAM.
   */
  const beginOrganizationDraftUsage = () => {
    organizationDraftUsageRef.current = {
      sessionId: crypto.randomUUID().replaceAll('-', ''),
      started: Date.now(), modifiedFields: new Set(),
      selectedTemplates: 0, validationFailures: 0,
    };
  };

  const trackOrganizationDraftField = (name) => {
    organizationDraftUsageRef.current?.modifiedFields.add(name);
  };

  const reportOrganizationDraftUsage = (scope) => {
    const usage = organizationDraftUsageRef.current;
    organizationDraftUsageRef.current = null;
    if (!usage || scope !== tenantScopeKeyRef.current) return;
    // Product analytics are explicitly CLIENT_REPORTED. Never send field contents,
    // names, employee identifiers, business justifications, principals or secrets.
    const observations = [
      {event:'FORM_OPENED',count:1},
      ...(usage.selectedTemplates ? [{event:'CATALOG_SELECTED',
        count:Math.min(usage.selectedTemplates,20)}] : []),
      ...(usage.modifiedFields.size ? [{event:'MANUAL_FIELD_EDITED',
        count:Math.min(usage.modifiedFields.size,20)}] : []),
      ...(usage.validationFailures ? [{event:'VALIDATION_FAILED',
        count:Math.min(usage.validationFailures,20)}] : []),
      {event:'DRAFT_VERIFIED',count:1,
        elapsed_ms:Math.max(0, Math.min(3600000,Date.now()-usage.started))},
    ];
    for (const observation of observations) {
      void api.post('/hr/workforce/structure/productivity/observations', {
        session_id:usage.sessionId,...observation,
      }, {headers:{'X-Tenant-ID':tenantId,'Idempotency-Key':crypto.randomUUID()}})
        .catch(() => { /* Metrics failure never becomes business success or blocks EOS. */ });
    }
  };

  const runOrganizationCommand = async (action, item = null) => {
    if (organizationCommandState.status === 'PENDING' || !tenantScopeKey
      || workforceStructureStatus !== 'VERIFIED') return;
    const scope = tenantScopeKey;
    const kind = item ? (item.kind === 'POSITION' ? 'positions' : 'departments') : organizationKind;
    const recordId = item?.record_id || organizationForm.record_id.trim();
    const payload = action === 'create' ? {
      record_id: recordId,
      name: organizationForm.name.trim(),
      effective_from: organizationForm.effective_from,
      ...(organizationForm.parent_id.trim() ? {parent_id:organizationForm.parent_id.trim()}:{}),
      ...(kind === 'positions' ? {
        department_id:organizationForm.department_id.trim(),
        capacity:Number(organizationForm.capacity),
      }:{}),
    } : action === 'submit' ? {expected_revision:item.revision} : {
      expected_revision:item.revision,
      decision:action === 'approve' ? 'APPROVE' : 'REJECT',
      reason: organizationDecisionReason.trim(),
      ...(item?.current_principal_is_maker && action === 'approve'
        ? {founder_override_acknowledged: founderDecisionAcknowledged} : {}),
    };
    if (action === 'create' && (!/^[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}$/.test(recordId)
      || payload.name.length < 2 || !/^\d{4}-\d{2}-\d{2}$/.test(payload.effective_from)
      || (kind === 'positions' && (!payload.department_id || !Number.isInteger(payload.capacity)
        || payload.capacity < 1 || payload.capacity > 500)))) {
      if (organizationDraftUsageRef.current) organizationDraftUsageRef.current.validationFailures += 1;
      setOrganizationCommandState({status:'INVALID',message:'Enter a valid identifier, name, effective date and approved department for a position.'});
      return;
    }
    if (['approve','reject'].includes(action) && (
      (item?.current_principal_is_maker &&
        !(action === 'approve' && canonicalFounderDecisionEligible &&
          founderDecisionAcknowledged && organizationDecisionReason.trim().length >= 20))
      || organizationDecisionReason.trim().length < 5 || organizationDecisionReason.trim().length > 2000)) {
      setOrganizationCommandState({status:'INVALID',message:'A separate authorized reviewer is required, unless canonical WILSY Owner acknowledges an audited founder decision with at least 20 characters of justification.'});
      return;
    }
    const path = '/hr/workforce/structure/' + kind
      + (action === 'create' ? '' : '/' + encodeURIComponent(recordId)
        + (action === 'submit' ? '/submit' : '/decision'));
    const signature = JSON.stringify({scope,path,payload});
    let key = organizationCommandKeysRef.current[signature];
    if (!key) {
      key = crypto.randomUUID();
      organizationCommandKeysRef.current[signature] = key;
    }
    setOrganizationCommandState({status:'PENDING',message:'Saving and verifying organizational evidence…'});
    try {
      const result = await api.post(path,payload,{
        headers:{'X-Tenant-ID':tenantId,'Idempotency-Key':key},
      });
      const saved = result?.data?.record;
      if (result?.data?.schema !== 'WILSY-HR-ORGANIZATION-COMMAND/V1'
        || result?.data?.tenant_id !== tenantId || saved?.record_id !== recordId) {
        setOrganizationCommandState({status:'UNVERIFIED',message:'Command response could not be verified.'});
        return;
      }
      const snapshot = await api.get('/hr/workforce/structure',{headers:{'X-Tenant-ID':tenantId}});
      if (tenantScopeKeyRef.current !== scope || invalidatedSessionScopeKeyRef.current === scope) return;
      const read = snapshot?.data;
      const check = read?.items?.find(entry => entry.kind === saved.kind && entry.record_id === recordId);
      if (read?.schema !== 'WILSY-HR-ORGANIZATION-REGISTRY/V1'
        || read?.tenant_id !== tenantId || read?.source !== 'EOS_HR_ORGANIZATION_REGISTRY'
        || check?.revision !== saved.revision || check?.status !== saved.status) {
        setOrganizationCommandState({status:'UNVERIFIED',message:'Command acknowledged; fresh registry readback has not confirmed the change. Retry safely.'});
        return;
      }
      delete organizationCommandKeysRef.current[signature];
      setWorkforceStructure(read);
      setWorkforceStructureStatus('VERIFIED');
      setOrganizationFormOpen(false);
      if (action === 'create') focusOrganizationRecord(recordId);
      setOrganizationReviewId(null);
      setOrganizationDecisionReason('');
      setFounderDecisionAcknowledged(false);
      setOrganizationCommandState({status:'VERIFIED',message:saved.status === 'SUBMITTED'
        ? 'Submitted for approval. EOS verified revision ' + saved.revision + '. An authorized reviewer other than the submitting principal must record the decision.'
        : saved.status === 'APPROVED'
          ? 'Approved. EOS verified revision ' + saved.revision + '.'
          : saved.status === 'REJECTED'
            ? 'Decision recorded: rejected. EOS verified revision ' + saved.revision + '.'
            : 'Draft saved. EOS verified revision ' + saved.revision + '.'});
      if (action === 'create') reportOrganizationDraftUsage(scope);
    } catch (error) {
      if (tenantScopeKeyRef.current !== scope) return;
      if (classifyHrReadFailure(error) === HR_READ_STATE.AUTHENTICATION_REQUIRED) {
        invalidateHrSessionScope(scope, hrReadErrorCode(error));return;
      }
      const status = error?.response?.status;
      const rawDetail = error?.response?.data?.detail;
      // Expose only an allowlisted bounded EOS code. Validation envelopes may
      // contain PII or arbitrary user input and must never be echoed to the UI.
      const code = typeof rawDetail === 'string' && /^ORGANIZATION_[A-Z0-9_]{1,100}$/.test(rawDetail)
        ? rawDetail : null;
      const codeHint = code ? ' · ' + code : '';
      // Only display allowlisted request-field and validation-type diagnostics.
      // Never render the raw EOS error message, input or PII.
      const allowedFields = new Set(['record_id','name','effective_from','parent_id','department_id','capacity','kind','idempotency-key','x-tenant-id']);
      const allowedTypes = new Set(['missing','string_pattern_mismatch','string_too_short','string_too_long','date_from_datetime_parsing','date_from_datetime_inexact','date_type','date_parsing','literal_error','int_type','greater_than_equal','less_than_equal','extra_forbidden']);
      const validationIssues = Array.isArray(rawDetail) ? rawDetail.flatMap(issue => {
        const location = Array.isArray(issue?.loc) ? issue.loc.map(String) : [];
        const field = location.at(-1)?.toLowerCase();
        const type = typeof issue?.type === 'string' ? issue.type : '';
        return allowedFields.has(field) && allowedTypes.has(type) ? [field + ' (' + type.replaceAll('_',' ') + ')'] : [];
      }).slice(0,3) : [];
      const validationHint = validationIssues.length ? ' · Fields: ' + validationIssues.join(', ') : '';
      const message = status === 403
        ? 'EOS denied this capacity the required organization command permission.'
        : status === 405 || status === 404
          ? 'EOS route unavailable (HTTP ' + status + '). The running Python EOS must load the current Organization routers.'
          : status === 422
            ? 'EOS rejected the organization proposal (HTTP 422' + codeHint + validationHint + '). Verify the indicated request fields before retrying.'
            : status === 409
              ? 'EOS reported an organization conflict (HTTP 409' + codeHint + '). Refresh the registry before another attempt.'
              : status === 503
                ? 'EOS organization source unavailable (HTTP 503' + codeHint + '). No draft is confirmed.'
                : 'Organization command or readback failed' + (status ? ' (HTTP ' + status + ')' : '') + '. No success is claimed.';
      setOrganizationCommandState({
        status:status === 403 ? 'DENIED' : 'UNVERIFIED',
        message:message + ' The original idempotency key is retained for a safe retry.',
      });
    }
  };

  // The text box remains responsive while EOS only receives a settled query.
  // Search is always executed server-side against the current authorized tenant.
  useEffect(() => {
    if (activeTab !== 'employees' || workforceSearchDraft === searchTerm) return undefined;
    const handle = window.setTimeout(() => {
      setSelectedWorkforceEmployeeId(null);
      workforceDetailSequenceRef.current += 1;
      setWorkforceDetail(null);
      setWorkforceDetailStatus('IDLE');
      setPageStates(previous => ({
        ...previous,
        employees: { ...previous.employees, offset: 0 },
      }));
      setSearchTerm(workforceSearchDraft);
    }, 300);
    return () => window.clearTimeout(handle);
  }, [activeTab, workforceSearchDraft, searchTerm]);

  /**
   * @function changeTab
   * @description Opens a specific HR operating lane.
   * @param {string} tabId - Target tab.
   * @returns {void}
   * @collaboration HR navigation must change the business process, not repaint the same list.
   */
  // Record focus is browser navigation only. The corresponding record must
  // independently exist in the current authorized EOS registry before rendering.
  const focusOrganizationRecord = (recordId) => {
    const valid = recordId && /^[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}$/.test(recordId);
    const nextId = valid ? recordId : null;
    if (window.location.pathname === '/people/workforce/organization') {
      const url = new URL(window.location.href);
      if (nextId) url.searchParams.set('record',nextId);
      else url.searchParams.delete('record');
      navigate(url.pathname + url.search + url.hash, { replace: true });
    }
    setOrganizationFocusedRecordId(nextId);
  };
  const openWorkforceSubview = (nextView) => {
    if (nextView !== 'directory' && nextView !== 'organization') return;
    setActiveTab('employees');
    setWorkforceView(nextView);
    if (nextView !== 'organization') setOrganizationFocusedRecordId(null);
    const nextPath = nextView === 'organization' ? '/people/workforce/organization' : '/people/workforce';
    if (location.pathname !== nextPath) navigate(nextPath);
  };

  useEffect(() => {
    const syncPeopleRoute = () => {
      const path = location.pathname;
      if (path === '/people/workforce/organization') {
        setActiveTab('employees');
        setWorkforceView('organization');
        const recordId = new URLSearchParams(window.location.search).get('record');
        setOrganizationFocusedRecordId(recordId && /^[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}$/.test(recordId) ? recordId : null);
      } else if (path === '/people/workforce') {
        setActiveTab('employees');
        setWorkforceView('directory');
        setOrganizationFocusedRecordId(null);
      } else if (path === '/people/headcount' || path === '/people/headcount/new') {
        setActiveTab('jobOpenings');
      } else if (path === '/people/hiring') {
        setActiveTab('candidates');
      } else if (path === '/people/offers') {
        setActiveTab('offers');
      } else if (path === '/people/onboarding') {
        setActiveTab('onboarding');
      } else if (path === '/people/overview') {
        setActiveTab('overview');
      }
    };
    syncPeopleRoute();
  }, [location.pathname, location.search]);

  const changeTab = (tabId) => {
    workforceDetailSequenceRef.current += 1;
    setSelectedWorkforceEmployeeId(null);
    setWorkforceDetail(null);
    setWorkforceDetailStatus('IDLE');
    if (tabId !== 'employees') {
      setSearchTerm('');
      setWorkforceSearchDraft('');
    }
    setActiveTab(tabId);
    if (tabId === 'employees') openWorkforceSubview(workforceView);
    else if (tabId === 'jobOpenings') {
      if (location.pathname !== '/people/headcount') navigate('/people/headcount');
    } else if (tabId === 'candidates' && location.pathname !== '/people/hiring') {
      navigate('/people/hiring');
    } else if (tabId === 'offers' && location.pathname !== '/people/offers') {
      navigate('/people/offers');
    } else if (tabId === 'onboarding' && location.pathname !== '/people/onboarding') {
      navigate('/people/onboarding');
    } else if (tabId === 'overview' && location.pathname !== '/people/overview') {
      navigate('/people/overview');
    }
    setMorePeopleModulesOpen(false);
    pushFeedback({ tone: 'ready', title: `${tabId === 'overview' ? 'People overview' : getTabConfig(tabId).label} opened`, detail: 'Workspace process changed.' });
  };

  /**
   * @function inspectWorkforceEmployee
   * @description Fetch one canonical directory-only employee using the same
   * exact tenant, current IAM and session authority as the workforce page.
   * No private employee file, admission or compensation read is performed.
   */
  const inspectWorkforceEmployee = async (employeeId) => {
    const requestedScope = tenantScopeKey;
    const seq = ++workforceDetailSequenceRef.current;
    setWorkforceDetail(null);
    if (employeeId === selectedWorkforceEmployeeId) {
      setSelectedWorkforceEmployeeId(null);
      setWorkforceDetailStatus('IDLE');
      return;
    }
    if (!requestedScope || !isVerifiedReadState(datasetReadStates.employees)
      || !datasets.employees.items.some(person => person.employeeId === employeeId)) return;
    setSelectedWorkforceEmployeeId(employeeId);
    setWorkforceDetailStatus('PENDING');
    try {
      const response = await api.get('/hr/workforce/' + encodeURIComponent(employeeId), {
        headers: { 'X-Tenant-ID': tenantId },
      });
      if (seq !== workforceDetailSequenceRef.current || tenantScopeKeyRef.current !== requestedScope
        || invalidatedSessionScopeKeyRef.current === requestedScope) return;
      const result = response?.data;
      const person = result?.employee;
      if (result?.schema !== 'WILSY-HR-WORKFORCE-DIRECTORY-DETAIL/V1'
        || result?.source !== 'AUTHORISED_HR_EMPLOYEE_REGISTRY'
        || result?.tenant_id !== tenantId || person?.employeeId !== employeeId) {
        setWorkforceDetailStatus('UNAVAILABLE');
        return;
      }
      setWorkforceDetail({
        employeeId,
        name: person.displayName || person.preferredName || null,
        position: person.jobTitle || null,
        department: person.department || null,
        managerId: person.managerId || null,
        email: person.workEmail || null,
        status: person.employmentStatus || null,
        location: person.workLocation || null,
      });
      setWorkforceDetailStatus('VERIFIED');
    } catch (error) {
      if (seq !== workforceDetailSequenceRef.current || tenantScopeKeyRef.current !== requestedScope) return;
      if (classifyHrReadFailure(error) === HR_READ_STATE.AUTHENTICATION_REQUIRED) {
        invalidateHrSessionScope(requestedScope, hrReadErrorCode(error));
        return;
      }
      setWorkforceDetailStatus(error?.response?.status === 403 ? 'DENIED'
        : error?.response?.status === 404 ? 'NOT_FOUND' : 'UNAVAILABLE');
    }
  };

  // Global shell owns the search button, People owns its current source reads.
  // This event is a navigation/query intent, never an authorization grant.
  useEffect(() => {
    const openPeopleSearch = (event) => {
      if (!tenantScopeKey || typeof event?.detail?.query !== 'string') return;
      const query = event.detail.query.trim().slice(0, 80);
      if (query.length < 2) return;
      const sourceShortcuts = {
        hiring: 'candidates', recruitment: 'candidates',
        offers: 'offers', workforce: 'employees', employees: 'employees',
        headcount: 'jobOpenings', requisitions: 'jobOpenings',
        roles: 'jobOpenings', overview: 'overview',
      };
      const tab = sourceShortcuts[query.toLowerCase()];
      if (tab) {
        setSearchTerm('');
        setWorkforceSearchDraft('');
        setActiveTab(tab);
        return;
      }
      // A free-text query is executed only against /api/hr/workforce with
      // the exact selected tenant and its current EOS read authorization.
      setWorkforceSearchDraft(query);
      setSearchTerm(query);
      setActiveTab('employees');
    };
    window.addEventListener('wilsy:people-context-search', openPeopleSearch);
    return () => window.removeEventListener('wilsy:people-context-search', openPeopleSearch);
  }, [tenantScopeKey]);

  /**
   * @function openMutationModal
   * @description Opens a create/edit form for the active HR process.
   * @param {string} type - Modal type.
   * @param {Object|null} item - Existing item.
   * @returns {void}
   * @collaboration HR mutations need real fields, not an empty placeholder commit.
   */
  const beginHiringCommand = (kind, item = null, interviewContext = null) => {
    if (!tenantScopeKey || !tenantId || hiringCommandInFlightRef.current) return;
    if (kind === 'candidateCreate' && currentCapacity !== 'tenant_hr_manager') {
      pushFeedback({
        tone: 'caution',
        title: 'Candidate intake is not offered in this capacity',
        detail: 'This workspace exposes candidate creation to HR Manager capacity, subject to EOS authorization. Choose an independently assigned HR Manager capacity to attempt intake. This is a client preflight, not an EOS denial or a grant.',
      });
      return;
    }
    // This client may only offer the approved requisitions on the currently
    // verified EOS page. Pagination cannot imply additional approved roles.
    // Offer preparation must originate from a specifically selected candidate
    // and a matching approved role visible to this authenticated session.
    const linkedOfferRole=kind==='offerCreate'&&item
      ?datasets.jobOpenings.items.find(role=>role.id===item.requisition_id
        &&role.status==='APPROVED'):null;
    if(kind==='offerCreate'&&(!item||item.stage!=='SELECTED'
      ||!isVerifiedReadState(datasetReadStates.candidates)
      ||datasetReadStates.candidates.revalidating
      ||!isVerifiedReadState(datasetReadStates.jobOpenings)
      ||datasetReadStates.jobOpenings.revalidating
      ||!datasets.candidates.items.some(candidate=>candidate.candidate_id===item.candidate_id
        &&candidate.requisition_id===item.requisition_id&&candidate.stage==='SELECTED')
      ||!linkedOfferRole)){
      pushFeedback({tone:'caution',title:'Selected application required',
        detail:'Open Hiring and select a candidate linked to a currently approved requisition before preparing an offer.'});
      return;
    }
    if(kind==='candidateCreate' && (!isVerifiedReadState(datasetReadStates.jobOpenings)
      || datasetReadStates.jobOpenings.revalidating
      || !datasets.jobOpenings.items.some(row=>row.status==='APPROVED'
        && typeof row.id==='string' && row.id.length>0)))return;
    const nextCandidateStages = {
      APPLIED: ['SCREENING', 'DECLINED', 'WITHDRAWN'],
      SCREENING: ['INTERVIEW', 'DECLINED', 'WITHDRAWN'],
      INTERVIEW: ['REFERENCE_CHECK', 'DECLINED', 'WITHDRAWN'],
      REFERENCE_CHECK: ['SELECTED', 'DECLINED', 'WITHDRAWN'],
    };
    const selectionApproval = kind === 'candidateTransition'
      && item?.stage === 'REFERENCE_CHECK'
      && interviewContext?.selectionApprovalVerified === true
      && interviewContext?.candidateRevision === item?.revision
      && typeof interviewContext?.decisionId === 'string'
      && typeof interviewContext?.decisionFingerprint === 'string'
      && /^[0-9a-f]{128}$/.test(interviewContext.decisionFingerprint)
      && Array.isArray(interviewContext?.panelBasis)
      && interviewContext.panelBasis.length > 0
      && interviewContext.panelBasis.every(entry=>Array.isArray(entry)
        && entry.length===2 && typeof entry[0]==='string'
        && typeof entry[1]==='string' && /^[0-9a-f]{128}$/.test(entry[1]))
      ? interviewContext : null;
    const defaults = {
      candidateCreate: { requisition_id: '', source: '', legal_given_name: '', legal_family_name: '', contact_email: '', contact_phone_country: 'ZA', contact_phone: '' },
      candidateScorecard: {
        expected_candidate_revision: item?.revision || 0,
        interview_id: interviewContext?.interview_id || '',
        expected_interview_revision: interviewContext?.revision || 0,
        plan_id: interviewContext?.booking?.assessment_plan_id || '',
        scores: {role_competence:'',problem_solving:'',communication:'',professional_conduct:''},
        observations: {role_competence:'',problem_solving:'',communication:'',professional_conduct:''},
        evidence_reference: '', evidence_fingerprint: '',
      },
      candidateTransition: {
        expected_revision: item?.revision || 0,
        target_stage: item?.stage === 'REFERENCE_CHECK'
          ? (selectionApproval ? 'SELECTED' : '')
          : nextCandidateStages[item?.stage]?.[0] || '',
        reason: '', screening_source: '', evidence_reference: '', evidence_fingerprint: '',
      },
      offerCreate: {
        offer_id: kind==='offerCreate'&&typeof globalThis.crypto?.randomUUID==='function'
          ?'OFR-'+globalThis.crypto.randomUUID().replaceAll('-','').toUpperCase():'',
        candidate_id: item?.candidate_id || '', requisition_id: item?.requisition_id || '',
        position_title: linkedOfferRole?.title || '', employment_type: linkedOfferRole?.employment_type || '', work_location: linkedOfferRole?.location || '', currency: 'ZAR',
        gross_compensation_major: '', pay_frequency: 'MONTHLY', start_date: '', expires_at: '',
      },
      offerSubmit: { expected_revision: item?.revision || 0 },
      offerDecision: { expected_revision: item?.revision || 0, approved: null, reason: '' },
      offerSend: { expected_revision: item?.revision || 0 },
    };
    setHiringCommand({ kind, item, scopeKey: tenantScopeKey, selectionApproval });
    setHiringForm(defaults[kind] || {});
    candidateEvidenceOperationRef.current = null;
    setCandidateEvidenceState(createEmptyCandidateEvidenceState());
    setHiringCommandState({ status: 'IDLE', detail: '' });
    setShowHiringCommand(true);
  };

  /**
   * @description Admits one in-memory file selection for exact-tenant candidate evidence custody.
   * @param {Event} event - Browser file-input change event.
   * @returns {void} Updates only the current candidate-transition draft.
   */
  const selectCandidateEvidenceFile = (event) => {
    const file = event.target.files?.[0] || null;
    // Clear native input so choosing the same local document again creates a
    // fresh immutable version after a proven failed/absent custody record.
    if (event.target) event.target.value = '';
    if (!file) {
      setCandidateEvidenceState(createEmptyCandidateEvidenceState());
      setHiringForm((previous) => ({ ...previous, evidence_reference: '', evidence_fingerprint: '' }));
      return;
    }
    if (
      !tenantScopeKey || hiringCommand.scopeKey !== tenantScopeKey
      || !['candidateTransition','candidateScorecard'].includes(hiringCommand.kind)
    ) return;
    if (
      !Object.prototype.hasOwnProperty.call(CANDIDATE_EVIDENCE_MEDIA_TYPES, file.type)
      || file.size < 1 || file.size > 100 * 1024 * 1024
    ) {
      setCandidateEvidenceState({
        ...createEmptyCandidateEvidenceState(), status: 'UNAVAILABLE', scopeKey: tenantScopeKey,
        detail: 'Choose a nonempty PDF, DOC, DOCX, JPEG or PNG under the EOS 100 MB limit.',
      });
      return;
    }
    const uuid = globalThis.crypto?.randomUUID?.();
    if (typeof uuid !== 'string' || !uuid) {
      setCandidateEvidenceState({
        ...createEmptyCandidateEvidenceState(), status: 'UNAVAILABLE', scopeKey: tenantScopeKey,
        detail: 'A secure evidence identity could not be generated. No upload was sent.',
      });
      return;
    }
    setHiringForm((previous) => ({ ...previous, evidence_reference: '', evidence_fingerprint: '' }));
    setCandidateEvidenceState({
      ...createEmptyCandidateEvidenceState(), status: 'SELECTED', scopeKey: tenantScopeKey,
      candidateId: hiringCommand.item?.candidate_id || null,
      evidenceId: `EVD-${uuid}`, evidenceVersionId: `VER-${uuid}`, file,
      detail: `${file.size.toLocaleString('en-ZA')} bytes selected. EOS custody and exact-version readback are required before the stage can advance.`,
    });
  };

  /**
   * @description Prepare a reviewer-authored, role-scoped screening record, never
   * an independent verification or automatically completed interview.
   */
  const generateScreeningReport = async () => {
    const candidate=hiringCommand.item;
    const role=hiringApprovedRoles.find(row=>row.id===candidate?.requisition_id);
    const notes=String(hiringForm.reason||'').trim();
    const source=String(hiringForm.screening_source||'').trim();
    const roleFit=String(hiringForm.screening_role_fit||'').trim();
    const outstanding=String(hiringForm.screening_outstanding||'').trim();
    const identity=screeningIdentity.status==='VERIFIED' ? screeningIdentity.record : null;
    const candidateName=identity ? identity.candidate_given_name+' '+identity.candidate_family_name : '';
    const scope=tenantScopeKey;
    if(hiringCommand.kind!=='candidateTransition' || candidate?.stage!=='SCREENING'
       || hiringForm.target_stage!=='INTERVIEW' || hiringCommand.scopeKey!==scope
       || !role || !principalId || !source || candidateName.length<3
       || candidateName.length>160 || !identity
       || identity.candidate_id!==candidate.candidate_id
       || identity.reviewer_principal_id!==principalId
       || !['MEETS','PARTIAL','NOT_ESTABLISHED'].includes(roleFit)
       || outstanding.length<10 || notes.length<60
       || ['UPLOADING','VERIFYING','VERIFIED'].includes(candidateEvidenceState.status)){
      setHiringCommandState({status:'INPUT_INVALID',detail:'EOS names, approved role, material, documented role-fit outcome, gaps and at least 60 characters of findings are required.'});
      return;
    }
    setHiringCommandState({status:'PENDING',detail:'Preparing the official WILSY OS branded assessment…'});
    try {
      // No tenant fallbacks: the report must not impersonate the Founder company
      // when created under the disposable browser certification tenant.
      const companyName=activeTenant?.legalName || activeTenant?.companyName || activeTenant?.name;
      if(typeof companyName!=='string' || !companyName.trim()
         || !tenantId || identity.tenant_id!==tenantId
         || identity.requisition_id!==candidate.requisition_id) {
        throw new Error('HR_SCREENING_SOURCE_IDENTITY_OR_BRANDING_UNAVAILABLE');
      }
      const recordedAt=new Date().toISOString();
      const pdf=await composeWilsyBrandedPdf({
        companyName,tenantId,area:'People | Hiring',
        title:'Candidate screening assessment',
        documentStatus:'Human decision pending', documentStatusTone:'attention',
        documentRef:'HR SCREENING / '+(role.title||'Approved role'),
        recordedAt,
        metadata:[
          {label:'Candidate',value:candidateName},
          {label:'Reviewer account',value:identity.reviewer_display_name},
          {label:'Authorized capacity',value:({tenant_hr_manager:'HR Manager',tenant_hr_director:'HR Director',tenant_owner:'Owner'}[identity.reviewer_capacity] || identity.reviewer_capacity || 'Capacity unavailable')},
          {label:'Approved role',value:role.title||'Approved position'},
          {label:'Materials assessed',value:source},
        ],
        sections:[
          {title:'Approved role and assessment scope',
           text:'Position: '+(role.title||'')+'. Employment type: '+(role.employment_type||'Not specified by EOS')+'. Location: '+(role.location||'Not specified by EOS')+'. Detailed competency thresholds are not represented as approved unless verified from their own governed source.'},
          {title:'Evidence findings and provisional role fit',
           text:'Materials: '+source+'. Review status: '+(roleFit==='MEETS'?'Provisional criteria match':roleFit==='PARTIAL'?'Partial match, further checks required':'Criteria not yet established')+'. Recorded findings: '+notes},
          {title:'Gaps and outstanding verification',
           text:outstanding},
          {title:'Recommendation and decision control',
           text:'Recommendation: '+(roleFit==='MEETS'?'Consider progression to a structured interview.':roleFit==='PARTIAL'?'Resolve material eligibility gaps before deciding whether to progress.':'Do not infer eligibility from the available evidence.')+' Review the outstanding checks above and determine which are prerequisites to interview. Human decision pending; EOS records the separate stage decision. This report does not establish interview booking, an offer or employment admission.'},
        ],
        custodyText:'Audit candidate reference: '+candidate.candidate_id+'. Exact EOS custody and a separately authorized stage decision are required.',
      });
      pdf.setProperties({
        title:'WILSY OS — Candidate screening assessment',
        subject:'Candidate '+candidate.candidate_id+'; requisition '+candidate.requisition_id,
        keywords:'HR screening,reviewer '+principalId+',tenant '+tenantId,
        creator:'WILSY OS authenticated HR workspace',
      });
      if(tenantScopeKeyRef.current!==scope || hiringCommand.scopeKey!==scope) {
        setHiringCommandState({status:'SOURCE_UNAVAILABLE',detail:'Tenant or session changed while composing. No document was selected.'});
        return;
      }
      const file=new File([pdf.output('blob')],'wilsy-screening-assessment.pdf',{type:'application/pdf'});
      selectCandidateEvidenceFile({target:{files:[file],value:''}});
      setHiringForm(previous=>({...previous,screening_report_reason:notes,screening_report_source:source}));
      setHiringCommandState({status:'IDLE',detail:''});
    }catch{
      setHiringCommandState({status:'SOURCE_UNAVAILABLE',detail:'The official branded assessment could not be generated. No evidence or candidate stage was changed.'});
    }
  };

  /**
   * @description Preview only the locally generated current-candidate draft PDF.
   * No network, custody, approval, or stage mutation; verified copies use EOS readback.
   */
  const previewGeneratedScreeningAssessment = () => {
    const selection=candidateEvidenceState;
    const scope=tenantScopeKey;
    if (!scope || !tenantId || tenantScopeKeyRef.current!==scope
      || hiringCommand.scopeKey!==scope || selection.scopeKey!==scope
      || hiringCommand.kind!=='candidateTransition'
      || hiringCommand.item?.stage!=='SCREENING'
      || hiringForm.target_stage!=='INTERVIEW'
      || selection.candidateId!==hiringCommand.item?.candidate_id
      || !hiringForm.screening_report_reason || screeningIdentity.status!=='VERIFIED'
      || selection.status!=='SELECTED' || candidateEvidenceOperationRef.current
      || selection.file?.type!=='application/pdf' || !selection.file.size) {
      setHiringCommandState({status:'INPUT_INVALID',detail:'A current generated screening draft is required for preview.'});
      return;
    }
    const tab=window.open('about:blank','_blank');
    if(!tab){
      setHiringCommandState({status:'SOURCE_UNAVAILABLE',detail:'Allow a new browser tab to preview the draft PDF.'});
      return;
    }
    let url;
    try {
      tab.opener=null;
      url=window.URL.createObjectURL(selection.file);
      tab.location.replace(url);
      window.setTimeout(()=>window.URL.revokeObjectURL(url),120000);
    } catch {
      if(url) window.URL.revokeObjectURL(url);
      tab.close();
      setHiringCommandState({status:'SOURCE_UNAVAILABLE',detail:'Draft PDF preview failed. No evidence or stage decision was recorded.'});
    }
  };

  /**
   * @description Opens only the authenticated, reverified generated PDF in a temporary
   * browser tab for human inspection; creates no public evidence URL or decision.
   * @returns {Promise<void>} No stage mutation. Denial and integrity errors fail closed.
   */
  const viewVerifiedScreeningAssessment = async () => {
    const selection=candidateEvidenceState;
    const scope=tenantScopeKey;
    if (!scope || !tenantId || hiringCommand.scopeKey!==scope
      || hiringCommand.kind!=='candidateTransition'
      || hiringCommand.item?.stage!=='SCREENING'
      || hiringForm.target_stage!=='INTERVIEW'
      || selection.status!=='VERIFIED' || selection.scopeKey!==scope
      || selection.candidateId!==hiringCommand.item?.candidate_id
      || !hiringForm.screening_report_reason || !selection.evidenceId
      || !selection.evidenceVersionId
      || !/^[0-9a-f]{128}$/.test(selection.contentDigestSha3_512||'')) {
      setHiringCommandState({status:'INPUT_INVALID',detail:'A verified screening PDF for the current candidate is required before viewing.'});
      return;
    }
    // Open synchronously on user gesture; delayed window.open after network awaits
    // is routinely blocked. Do not assign a URL until EOS digest validation passes.
    const tab=window.open('about:blank','_blank');
    if(!tab){
      setHiringCommandState({status:'SOURCE_UNAVAILABLE',detail:'The browser blocked the assessment preview. Allow a new tab for this action and retry.'});
      return;
    }
    try {
      tab.opener=null;
      tab.document.title='WILSY — Verifying screening assessment';
      tab.document.body.textContent='Verifying the screening assessment with EOS…';
      const record=await hrService.readHiringCandidateEvidence(
        selection.candidateId,selection.evidenceId,selection.evidenceVersionId,tenantId,
      );
      const actual=sha3_512(new Uint8Array(await record.blob.arrayBuffer()));
      if (tenantScopeKeyRef.current!==scope
        || candidateEvidenceOperationRef.current
        || actual!==selection.contentDigestSha3_512
        || actual!==record.contentDigestSha3_512
        || record.blob.type!=='application/pdf') {
        throw new Error('HR_SCREENING_PREVIEW_INTEGRITY_OR_SCOPE_DENIED');
      }
      const url=window.URL.createObjectURL(record.blob);
      try {
        tab.location.replace(url);
        // Keep the temporary URL alive for browser PDF rendering; revoke shortly
        // after the handoff to avoid retaining sensitive document bytes indefinitely.
        window.setTimeout(()=>window.URL.revokeObjectURL(url),120000);
      } catch(error) {
        window.URL.revokeObjectURL(url);
        throw error;
      }
    } catch {
      try{tab.close();}catch{}
      setHiringCommandState({status:'SOURCE_UNAVAILABLE',detail:'Unable to open the verified screening assessment. EOS access, document integrity or browser preview failed. No stage decision was recorded.'});
    }
  };

  /**
   * @description Uploads or re-reads one fixed evidence identity, verifies the binary digest and size, and binds it to this candidate draft.
   * @param {{upload?:boolean}} [options] - Upload once when true; otherwise re-read the existing exact object after an uncertain acknowledgement.
   * @returns {Promise<void>} Explicit verified or unavailable evidence state.
   */
  const verifyCandidateEvidence = async ({ upload = false } = {}) => {
    if (
      !tenantId || !tenantScopeKey || hiringCommand.scopeKey !== tenantScopeKey
      || !['candidateTransition','candidateScorecard'].includes(hiringCommand.kind) || candidateEvidenceOperationRef.current
    ) return;
    const selection = candidateEvidenceState;
    const requestedScope = tenantScopeKey;
    if (
      selection.scopeKey !== requestedScope || selection.candidateId !== hiringCommand.item?.candidate_id
      || !selection.evidenceId || !selection.evidenceVersionId
      || (upload && !selection.file)
    ) {
      setCandidateEvidenceState((previous) => ({
        ...previous, status: 'UNAVAILABLE',
        detail: 'Select an evidence file for the current candidate before using EOS custody.',
      }));
      return;
    }
    const operationToken = Symbol('candidate-evidence');
    candidateEvidenceOperationRef.current = operationToken;
    setCandidateEvidenceState((previous) => ({
      ...previous, status: upload ? 'UPLOADING' : 'VERIFYING', detail: upload
        ? 'Streaming the selected file to Python EOS; no hiring stage changes in this step.'
        : 'Reading this exact evidence version from Python EOS.',
    }));
    let expectedDigest = selection.expectedDigest;
    let uploadReceipt = null;
    let operationPhase = upload ? 'UPLOAD' : 'READBACK';
    try {
      if (selection.file && !expectedDigest) {
        expectedDigest = sha3_512(new Uint8Array(await selection.file.arrayBuffer()));
      }
      if (tenantScopeKeyRef.current !== requestedScope || candidateEvidenceOperationRef.current !== operationToken) return;
      if (upload) {
        const mediaType = selection.file.type;
        const extension = CANDIDATE_EVIDENCE_MEDIA_TYPES[mediaType];
        try {
          uploadReceipt = await hrService.uploadHiringCandidateEvidence(
            selection.candidateId, selection.evidenceId, selection.evidenceVersionId,
            selection.file,
            { mediaType, originalFilename: `candidate-profile${extension}`, evidenceKind: 'CANDIDATE_PROFILE' },
            tenantId,
          );
        } catch (uploadError) {
          // The GET route reads a majority-committed custody registry entry.
          // EOS cannot satisfy that read after a failed or provisional PUT:
          // a 202 does NOT represent a registered object. The old speculative
          // GET replaced the original provider failure with a misleading 404.
          // Keep the exact PUT failure for the operator; never advance stage.
          throw uploadError;
        }
      }
      if (tenantScopeKeyRef.current !== requestedScope || candidateEvidenceOperationRef.current !== operationToken) return;
      operationPhase='READBACK';
      setCandidateEvidenceState((previous) => ({
        ...previous, expectedDigest, status: 'VERIFYING',
        detail: 'Checking the registered document and SHA3-512 digest in EOS.',
      }));
      const readback = await hrService.readHiringCandidateEvidence(
        selection.candidateId, selection.evidenceId, selection.evidenceVersionId, tenantId,
      );
      const readbackDigest = sha3_512(new Uint8Array(await readback.blob.arrayBuffer()));
      if (
        !expectedDigest || readbackDigest !== expectedDigest
        || readback.contentDigestSha3_512 !== readbackDigest
        || readback.contentLength !== selection.file?.size
        || (uploadReceipt && (
          uploadReceipt.content_digest_sha3_512 !== readbackDigest
          || uploadReceipt.byte_length !== readback.contentLength
        ))
      ) {
        throw Object.assign(new Error('HR_EVIDENCE_SOURCE_READBACK_MISMATCH'), {
          code: 'HR_EVIDENCE_SOURCE_READBACK_MISMATCH', status: 502,
        });
      }
      if (tenantScopeKeyRef.current !== requestedScope || candidateEvidenceOperationRef.current !== operationToken) return;
      const reference = `candidate-evidence://${selection.evidenceId}/${selection.evidenceVersionId}`;
      setCandidateEvidenceState((previous) => ({
        ...previous, status: 'VERIFIED', file: null, verifiedFilename: selection.file?.name || previous.verifiedFilename || null, verifiedByteLength: readback.contentLength, expectedDigest: readbackDigest,
        contentDigestSha3_512: readbackDigest, reference,
        detail: `EOS custody and exact-version readback verified · ${readback.contentLength.toLocaleString('en-ZA')} bytes · SHA3-512 matched.`,
      }));
      setHiringForm((previous) => ({
        ...previous, evidence_reference: reference, evidence_fingerprint: readbackDigest,
      }));
    } catch (error) {
      if (tenantScopeKeyRef.current !== requestedScope || candidateEvidenceOperationRef.current !== operationToken) return;
      const errorCode = hrReadErrorCode(error);
      if (classifyHrReadFailure(error) === HR_READ_STATE.AUTHENTICATION_REQUIRED) {
        invalidateHrSessionScope(requestedScope, errorCode);
        return;
      }
      setHiringForm((previous) => ({ ...previous, evidence_reference: '', evidence_fingerprint: '' }));
      const status=Number(error?.response?.status||error?.status||0);
      const code=String(error?.response?.data?.detail||error?.response?.data?.error_code||error?.code||errorCode).slice(0,120);
      const authorityDenied=status===403;
      const uploadPending=operationPhase==='UPLOAD' && (status===202 || status===0 || code==='HR_EVIDENCE_CUSTODY_RECEIPT_INVALID');
      const missing=operationPhase==='READBACK'&&status===404&&code==='CANDIDATE_EVIDENCE_NOT_FOUND';
      const failedUpload=operationPhase==='UPLOAD';
      const message=authorityDenied
        ? 'EOS denied candidate-evidence access for this HR capacity. The candidate remains at the current stage. Verify the active tenant role and evidence permissions.'
        : uploadPending
          ? `EOS did not register custody for this upload (${code}, HTTP ${status||'network'}). Do not recheck an unregistered document. Provider reconciliation is required before retrying.`
        : failedUpload
          ? `Evidence upload failed at EOS (${code}, HTTP ${status||'network'}). No registered document exists. Fix the upload service before retrying.`
        : missing
          ? 'EOS could not find the registered document version. No screening decision was saved. Re-select the document after checking storage custody.'
          : `Document verification failed (${code}). No screening decision was saved.`;
      setCandidateEvidenceState(previous=>({
        ...previous,expectedDigest,
        status:authorityDenied?'DENIED':uploadPending?'UNCERTAIN':missing?'MISSING':failedUpload&&selection.file?'SELECTED':'UNVERIFIED',
        detail:message,
      }));
    } finally {
      if (candidateEvidenceOperationRef.current === operationToken) candidateEvidenceOperationRef.current = null;
    }
  };

  /**
   * @description Executes one existing Python EOS hiring command and verifies its exact current-tenant readback.
   * @collaboration Candidate and offer table controls in the authenticated HR workspace.
   * @institutional Acknowledgement is never presented as completion; source readback must match identity, fingerprint, revision and lifecycle state.
   * @returns {Promise<void>} Settled command attempt; failures remain explicit and retry keys are retained for exact replay.
   */
  const saveHiringCommand = async () => {
    if (!tenantScopeKey || !tenantId || hiringCommandInFlightRef.current) return;
    const requestedScope = tenantScopeKey;
    const { kind, item } = hiringCommand;
    const form = { ...hiringForm };
    const isCandidate = kind.startsWith('candidate');
    const tabName = isCandidate ? 'candidates' : 'offers';
    let payload;
    let profileFields = null;
    let aggregateId;
    let action;
    try {
      if (kind === 'candidateCreate') {
        payload = { requisition_id: String(form.requisition_id || '').trim(), source: String(form.source || '').trim() };
        profileFields = {
          legal_given_name: String(form.legal_given_name || '').trim(),
          legal_family_name: String(form.legal_family_name || '').trim(),
          contact_email: String(form.contact_email || '').trim(),
        };
        const phone = normalizeApplicantPhone(form.contact_phone,form.contact_phone_country||'ZA');
        if(phone===null){
          throw Object.assign(new Error('HR_APPLICANT_PHONE_INVALID'),{code:'HR_APPLICANT_PHONE_INVALID'});
        }
        if(phone)profileFields.contact_phone=phone;
        if (!hiringApprovedRoles.some(role => role.id === payload.requisition_id)
          || !payload.requisition_id || !payload.source || !profileFields.legal_given_name
          || !profileFields.legal_family_name
          || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(profileFields.contact_email)) {
          throw Object.assign(new Error('HR_APPLICANT_INPUT_INVALID'), { code: 'HR_APPLICANT_INPUT_INVALID' });
        }
        action = 'create candidate';
      } else if (kind === 'candidateScorecard') {
        const scores = hiringForm.scores || {};
        const fields = ['role_competence','problem_solving','communication','professional_conduct'];
        const observations = hiringForm.observations || {};
        if (item?.stage !== 'INTERVIEW'
          || !/^IVS-[A-F0-9]{32}$/.test(String(form.interview_id||''))
          || !Number.isSafeInteger(form.expected_interview_revision)
          || form.expected_interview_revision < 1
          || !/^IAP-[A-F0-9]{32}$/.test(String(form.plan_id||''))
          || fields.some(field=>!/^[1-5]$/.test(String(scores[field]||''))
            || typeof observations[field] !== 'string' || observations[field].trim().length < 20
            || observations[field].trim().length > 2000)) {
          throw Object.assign(new Error('HR_INTERVIEW_RUBRIC_INVALID'),{code:'HR_INTERVIEW_RUBRIC_INVALID'});
        }
        payload = {
          expected_candidate_revision: item.revision,
          interview_id: form.interview_id,
          expected_interview_revision: form.expected_interview_revision,
          plan_id: form.plan_id,
          scores: Object.fromEntries(fields.map(field=>[field,Number(scores[field])])),
          observations: Object.fromEntries(fields.map(field=>[field,observations[field].trim()])),
          evidence_reference: form.evidence_reference || null,
          evidence_fingerprint: form.evidence_fingerprint || null,
        };
        aggregateId = item.candidate_id;
        action = 'record interview scorecard';
      } else if (kind === 'candidateTransition') {
        const sourceGeneratedInterviewEvidence = item?.stage === 'INTERVIEW'
          && form.target_stage === 'REFERENCE_CHECK';
        const sourceGeneratedSelectionEvidence = item?.stage === 'REFERENCE_CHECK'
          && form.target_stage === 'SELECTED';
        if (form.target_stage === 'SELECTED' && (
          !hiringCommand.selectionApproval
          || hiringCommand.selectionApproval.candidateRevision !== item?.revision
          || !Array.isArray(hiringCommand.selectionApproval.panelBasis)
          || hiringCommand.selectionApproval.panelBasis.length === 0
        )) throw Object.assign(new Error('INTERVIEW_SELECTION_APPROVAL_REQUIRED'), {code:'INTERVIEW_SELECTION_APPROVAL_REQUIRED'});
        payload = {
          expected_revision: item?.revision,
          target_stage: form.target_stage,
          reason: String(form.reason || '').trim(),
          evidence_reference: sourceGeneratedInterviewEvidence || sourceGeneratedSelectionEvidence
            ? null : String(form.evidence_reference || '').trim(),
          evidence_fingerprint: sourceGeneratedInterviewEvidence || sourceGeneratedSelectionEvidence
            ? null : String(form.evidence_fingerprint || '').trim(),
        };
        aggregateId = item?.candidate_id;
        action = 'advance candidate';
      } else if (kind === 'offerCreate') {
        payload = {
          offer_id: String(form.offer_id || '').trim(),
          candidate_id: String(form.candidate_id || '').trim(),
          requisition_id: String(form.requisition_id || '').trim(),
          position_title: String(form.position_title || '').trim(),
          employment_type: String(form.employment_type || '').trim(),
          work_location: String(form.work_location || '').trim(),
          currency: String(form.currency || '').trim().toUpperCase(),
          gross_compensation_minor: (() => {
            const currency = String(form.currency || 'ZAR').trim().toUpperCase();
            const fractionDigits = new Intl.NumberFormat('en', { style: 'currency', currency }).resolvedOptions().maximumFractionDigits;
            const amount = Number(form.gross_compensation_major);
            return Number.isFinite(amount) && amount > 0
              ? Math.round(amount * (10 ** fractionDigits)) : 0;
          })(),
          pay_frequency: String(form.pay_frequency || '').trim().toUpperCase(),
          start_date: String(form.start_date || '').trim(),
          expires_at: form.expires_at ? new Date(form.expires_at).toISOString() : '',
        };
        if(!item||item.stage!=='SELECTED'
          ||!isVerifiedReadState(datasetReadStates.candidates)
          ||datasetReadStates.candidates.revalidating
          ||!isVerifiedReadState(datasetReadStates.jobOpenings)
          ||datasetReadStates.jobOpenings.revalidating
          ||!datasets.candidates.items.some(candidate=>candidate.candidate_id===payload.candidate_id
            &&candidate.requisition_id===payload.requisition_id&&candidate.stage==='SELECTED')
          ||!datasets.jobOpenings.items.some(role=>role.id===payload.requisition_id
            &&role.status==='APPROVED'&&role.title===payload.position_title)
          ||item.candidate_id!==payload.candidate_id||item.requisition_id!==payload.requisition_id
          ||!/^OFR-[A-F0-9]{32}$/.test(payload.offer_id)
          ||!Number.isSafeInteger(payload.gross_compensation_minor)
          ||payload.gross_compensation_minor<=0){
          throw Object.assign(new Error('HR_OFFER_VERIFIED_SELECTION_REQUIRED'),{
            code:'HR_OFFER_VERIFIED_SELECTION_REQUIRED'});
        }
        aggregateId = payload.offer_id;
        action = 'prepare offer';
      } else if (kind === 'offerSubmit') {
        payload = { expected_revision: item?.revision };
        aggregateId = item?.offer_id;
        action = 'submit offer';
      } else if (kind === 'offerDecision') {
        payload = {
          expected_revision: item?.revision,
          approved: form.approved === true,
          reason: String(form.reason || '').trim(),
        };
        aggregateId = item?.offer_id;
        action = payload.approved ? 'approve offer' : 'reject offer';
      } else if (kind === 'offerSend') {
        payload = { expected_revision: item?.revision };
        aggregateId = item?.offer_id;
        action = 'send offer';
      } else {
        throw Object.assign(new Error('HR_HIRING_COMMAND_UNAVAILABLE'), { code: 'HR_HIRING_COMMAND_UNAVAILABLE' });
      }
      const sourceGeneratedInterviewEvidence = kind === 'candidateTransition'
        && item?.stage === 'INTERVIEW' && form.target_stage === 'REFERENCE_CHECK';
      const sourceGeneratedSelectionEvidence = kind === 'candidateTransition'
        && item?.stage === 'REFERENCE_CHECK' && form.target_stage === 'SELECTED';
      if (kind === 'candidateTransition'
        && !sourceGeneratedInterviewEvidence && !sourceGeneratedSelectionEvidence && (
        candidateEvidenceState.status !== 'VERIFIED'
        || candidateEvidenceState.scopeKey !== requestedScope
        || candidateEvidenceState.candidateId !== item?.candidate_id
        || candidateEvidenceState.reference !== payload.evidence_reference
        || candidateEvidenceState.contentDigestSha3_512 !== payload.evidence_fingerprint
      )) {
        throw Object.assign(new Error('HR_CANDIDATE_EVIDENCE_NOT_VERIFIED'), { code: 'HR_CANDIDATE_EVIDENCE_NOT_VERIFIED' });
      }
      if (kind === 'offerCreate' && form.expires_at && !Number.isFinite(Date.parse(form.expires_at))) {
        throw Object.assign(new Error('HR_OFFER_EXPIRY_INVALID'), { code: 'HR_OFFER_EXPIRY_INVALID' });
      }
    } catch (error) {
      setHiringCommandState({ status: 'SOURCE_UNAVAILABLE', detail: 'Command input is incomplete or invalid (' + hrReadErrorCode(error) + '). No request was sent.' });
      return;
    }

    const intent = requestedScope + ':' + kind + ':' + JSON.stringify({ payload, profileFields });
    let idempotencyKey = hiringCommandKeysRef.current.get(intent);
    if (!idempotencyKey) {
      if (typeof globalThis.crypto?.randomUUID !== 'function') {
        setHiringCommandState({ status: 'SOURCE_UNAVAILABLE', detail: 'A secure command idempotency key could not be generated. No request was sent.' });
        return;
      }
      idempotencyKey = globalThis.crypto.randomUUID();
      hiringCommandKeysRef.current.set(intent, idempotencyKey);
    }

    const token = Symbol(kind);
    hiringCommandInFlightRef.current = token;
    setHiringCommandState({ status: 'PENDING', detail: 'Python EOS is authorizing and recording ' + action + '.' });
    setIsRefreshing(true);
    try {
      let acknowledgement;
      if (kind === 'candidateCreate') {
        const profileReceipt = await hrService.createHiringApplicantProfile(
          { ...profileFields, requisition_id: payload.requisition_id },
          tenantId, idempotencyKey + ':profile',
        );
        if (!profileReceipt || profileReceipt.custody_state !== 'ENCRYPTED'
          || typeof profileReceipt.profile_reference !== 'string'
          || !/^applicant-profile:\/\/[a-f0-9]{32}$/.test(profileReceipt.profile_reference)) {
          throw Object.assign(new Error('HR_APPLICANT_PROFILE_RECEIPT_INVALID'), { code: 'HR_APPLICANT_PROFILE_RECEIPT_INVALID' });
        }
        if (tenantScopeKeyRef.current !== requestedScope || hiringCommandInFlightRef.current !== token) return;
        acknowledgement = await hrService.intakeHiringCandidate(
          { ...payload, candidate_profile_reference: profileReceipt.profile_reference },
          tenantId, idempotencyKey + ':candidate',
        );
        aggregateId = acknowledgement?.candidate_id;
      }
      if (kind === 'candidateScorecard') {
        const {interview_id: exactInterviewId, ...roundCommand} = payload;
        acknowledgement = await hrService.recordHiringInterviewRoundScorecard(
          aggregateId, exactInterviewId, roundCommand, tenantId, idempotencyKey,
        );
      }
      if (kind === 'candidateTransition') acknowledgement = await hrService.transitionHiringCandidate(aggregateId, payload, tenantId, idempotencyKey);
      if (kind === 'offerCreate') acknowledgement = await hrService.createHiringOffer(payload, tenantId, idempotencyKey);
      if (kind === 'offerSubmit') acknowledgement = await hrService.submitHiringOffer(aggregateId, item.revision, tenantId, idempotencyKey);
      if (kind === 'offerDecision') acknowledgement = await hrService.decideHiringOffer(aggregateId, payload, tenantId, idempotencyKey);
      if (kind === 'offerSend') acknowledgement = await hrService.sendHiringOffer(aggregateId, item.revision, tenantId, idempotencyKey);
      if (tenantScopeKeyRef.current !== requestedScope || hiringCommandInFlightRef.current !== token) return;

      if (kind === 'candidateScorecard') {
        if (!acknowledgement || acknowledgement.tenant_id !== tenantId
          || acknowledgement.candidate_id !== aggregateId
          || acknowledgement.candidate_revision !== item.revision
          || !/^IRS-[A-F0-9]{32}$/.test(acknowledgement.scorecard_id||'')
          || acknowledgement.interview_id !== payload.interview_id
          || acknowledgement.interview_revision !== payload.expected_interview_revision
          || acknowledgement.plan_id !== payload.plan_id
          || !/^[a-f0-9]{128}$/.test(acknowledgement.fingerprint||'')) {
          throw Object.assign(new Error('HR_INTERVIEW_RECEIPT_INVALID'),{code:'HR_INTERVIEW_RECEIPT_INVALID'});
        }
        const stored = await hrService.getHiringInterviewRoundScorecard(aggregateId,acknowledgement.scorecard_id,tenantId);
        if (tenantScopeKeyRef.current !== requestedScope || hiringCommandInFlightRef.current !== token) return;
        if (!stored || stored.tenant_id!==tenantId || stored.candidate_id!==aggregateId
          || stored.candidate_revision!==item.revision || stored.fingerprint!==acknowledgement.fingerprint
          || stored.interview_id!==payload.interview_id
          || stored.interview_revision!==payload.expected_interview_revision
          || stored.plan_id!==payload.plan_id
          || stored.plan_fingerprint!==acknowledgement.plan_fingerprint
          || JSON.stringify(stored.scores)!==JSON.stringify(payload.scores)
          || JSON.stringify(stored.observations)!==JSON.stringify(payload.observations)
          || stored.evidence_reference!==(payload.evidence_reference||null)
          || stored.evidence_fingerprint!==(payload.evidence_fingerprint||null)) {
          setHiringCommandState({status:'ACKNOWLEDGED_READBACK_UNAVAILABLE',detail:'Interview assessment acknowledged but source readback does not verify the rubric, observations or fingerprint. No success is claimed.'});
          return;
        }
        hiringCommandKeysRef.current.delete(intent);
        setHiringCommandState({status:'VERIFIED',detail:'Interview assessment persisted and read back from EOS · '+acknowledgement.scorecard_id+'.'});
        setShowHiringCommand(false);
        setHiringCommand({kind:'',item:null,scopeKey:null});
        setHiringForm({});
        candidateEvidenceOperationRef.current=null;
        setCandidateEvidenceState(createEmptyCandidateEvidenceState());
        setHiringSchedulerCandidate(null);
        pushFeedback({tone:'ready',title:'Interview scorecard verified',detail:'EOS readback matched scorecard '+acknowledgement.scorecard_id+' and the submitted ratings, observations and frozen plan.'});
        return;
      }
      const identityField = isCandidate ? 'candidate_id' : 'offer_id';
      const lifecycleField = isCandidate ? 'stage' : 'status';
      if (
        !acknowledgement || acknowledgement.tenant_id !== tenantId
        || acknowledgement[identityField] !== aggregateId
        || !Number.isSafeInteger(acknowledgement.revision) || acknowledgement.revision < 1
        || typeof acknowledgement.fingerprint !== 'string'
        || !/^[0-9a-f]{128}$/.test(acknowledgement.fingerprint)
        || typeof acknowledgement[lifecycleField] !== 'string'
      ) {
        throw Object.assign(new Error('HR_HIRING_COMMAND_ACK_INVALID'), { code: 'HR_HIRING_COMMAND_ACK_INVALID' });
      }

      const readbackPage = ['candidateCreate', 'offerCreate'].includes(kind)
        ? { ...pageStates[tabName], offset: 0 }
        : pageStates[tabName];
      const readback = await fetchTabData(tabName, readbackPage, '');
      if (tenantScopeKeyRef.current !== requestedScope || hiringCommandInFlightRef.current !== token) return;
      if (!isVerifiedReadState({ status: readback.status }) || !readback.dataset) {
        setHiringCommandState({ status: 'ACKNOWLEDGED_READBACK_UNAVAILABLE', detail: 'EOS acknowledged the command, but tenant-scoped durable readback is unavailable. No updated hiring state is claimed; retry the exact command to reuse its idempotency key.' });
        return;
      }
      const persisted = readback.dataset.items.find((entry) => entry[identityField] === aggregateId);
      if (
        !persisted || persisted.tenant_id !== tenantId
        || persisted.fingerprint !== acknowledgement.fingerprint
        || persisted.revision !== acknowledgement.revision
        || persisted[lifecycleField] !== acknowledgement[lifecycleField]
      ) {
        setHiringCommandState({ status: 'ACKNOWLEDGED_READBACK_UNAVAILABLE', detail: 'EOS acknowledged the command, but the current source page does not prove the exact identity, revision, fingerprint and lifecycle state. No success is claimed.' });
        return;
      }
      hiringCommandKeysRef.current.delete(intent);
      setHiringCommandState({ status: 'VERIFIED', detail: action + ' is confirmed by the current tenant-scoped EOS readback.' });
      setShowHiringCommand(false);
      setHiringCommand({ kind: '', item: null, scopeKey: null });
      setHiringForm({});
      candidateEvidenceOperationRef.current = null;
      setCandidateEvidenceState(createEmptyCandidateEvidenceState());
      pushFeedback({ tone: 'ready', title: 'Hiring command verified', detail: action + ' was confirmed by the current Python EOS source readback.' });
    } catch (error) {
      if (tenantScopeKeyRef.current !== requestedScope || hiringCommandInFlightRef.current !== token) return;
      const failureState = classifyHrReadFailure(error);
      if (failureState === HR_READ_STATE.AUTHENTICATION_REQUIRED) {
        invalidateHrSessionScope(requestedScope, hrReadErrorCode(error));
        return;
      }
      const errorCode = hrReadErrorCode(error);
      const invalidPhone = kind === 'candidateCreate' && error?.code === 'HR_APPLICANT_PHONE_INVALID';
      const invalidApplicant = kind === 'candidateCreate' && error?.code === 'HR_APPLICANT_INPUT_INVALID';
      const denied = failureState === HR_READ_STATE.ACCESS_DENIED;
      const eosBody = error?.response?.data;
      const custodySetupMissing = kind === 'candidateCreate'
        && error?.response?.status === 503
        && (eosBody?.detail === 'APPLICANT_PROFILE_KMS_CONFIGURATION_REQUIRED'
          || eosBody?.error_code === 'APPLICANT_PROFILE_KMS_CONFIGURATION_REQUIRED');
      const eosCode = typeof eosBody?.error_code === 'string'
        && /^[A-Z][A-Z0-9_.:-]{2,99}$/.test(eosBody.error_code)
        ? eosBody.error_code : errorCode;
      const eosExecution = typeof eosBody?.execution_id === 'string'
        && /^EXEC-[A-Za-z0-9_-]{4,64}$/.test(eosBody.execution_id)
        ? eosBody.execution_id : null;
      const validationDetails = Array.isArray(eosBody?.details) ? eosBody.details : [];
      const invalidForensicBody = error?.response?.status === 422
        && validationDetails.some(detail=>detail?.field==='body.timestamp'
          && detail?.code==='extra_forbidden');
      const fieldFailure = error?.response?.status === 422
        ? validationDetails.find(detail=>typeof detail?.field==='string'
          && /^body\.[a-z_]{1,60}$/.test(detail.field)
          && detail.field!=='body.timestamp')
        : null;
      setHiringCommandState({
        status: (invalidPhone || invalidApplicant) ? 'INPUT_INVALID' : denied ? 'ACCESS_DENIED' : 'SOURCE_UNAVAILABLE',
        detail: invalidPhone
          ? 'The phone number does not match the selected country’s numbering rules. Correct the optional number or leave it blank. No applicant was created.'
          : invalidApplicant
          ? 'Choose a currently approved role and application source, then enter the applicant’s given name, family name and valid email address. Nothing was submitted.'
          : custodySetupMissing
            ? 'Candidate intake is blocked: protected applicant encryption is not configured in Python EOS (HTTP 503). An authorized platform operator must configure the dedicated applicant KMS key and AWS region, then restart EOS. No candidate or unencrypted profile was created.'
          : invalidForensicBody
            ? 'WILSY sent an unsupported forensic timestamp in the candidate command body (HTTP 422). This is a client transport-contract defect, not invalid applicant details. No candidate creation is verified; update the client and retry.'
          : fieldFailure
            ? 'EOS rejected the ' + fieldFailure.field.replace(/^body\./,'') + ' request field (HTTP 422). Check the approved requisition and required fields. No candidate creation is verified.'
          : denied
            ? 'EOS denied ' + action + ' (HTTP 403 · ' + eosCode + '). '
              + (eosExecution ? 'Reference ' + eosExecution + '. ' : '')
              + 'The response does not identify which authorization condition failed. Verify active tenant, selected capacity and assigned permission with an authorized administrator. No change is claimed.'
          : error?.response?.status === 409 && errorCode === 'HIRING_APPROVED_REQUISITION_REQUIRED'
            ? 'Candidate intake requires an approved headcount requisition in this tenant. No candidate was created.'
            : 'Hiring source rejected or could not verify ' + action + ' (' + errorCode + '). No success is claimed; retry only after checking current source state.',
      });
      pushFeedback(resolveHrErrorFeedback(error, action + ' unavailable'));
    } finally {
      if (hiringCommandInFlightRef.current === token) hiringCommandInFlightRef.current = null;
      if (tenantScopeKeyRef.current === requestedScope) setIsRefreshing(false);
    }
  };

  const openMutationModal = (type = activeConfig.modalType, item = null) => {
    if (!tenantScopeKey) return;
    if (type === 'candidate') {
      beginHiringCommand('candidateCreate');
      return;
    }
    if (type === 'offer') {
      beginHiringCommand('offerCreate', item);
      return;
    }
    if (type === 'employee') {
      pushFeedback({
        tone: 'warning',
        title: 'Employee admission unavailable',
        detail: 'Python EOS has no governed employee-admission command. A directory read cannot create employment, principal, membership, capacity or IAM state.'
      });
      return;
    }
    if (type === 'hrArtifact') {
      openArtifactGenerator(item);
      return;
    }
    setModalType(type);
    setEditingItem(item);
    setFormState(buildDefaultFormState(type, item, {
      employees: datasets.employees.items,
      openRoles: datasets.jobOpenings.items,
      employeeCount: Math.max(getSummaryMetric(snapshot, 'employee'), datasets.employees.total, datasets.employees.items.length, 1),
      operatorName
    }));
    setShowModal(true);
  };

  /**
   * @function openArtifactGenerator
   * @description Opens the HR artifact generator with optional employee context.
   * @param {Object|null} item - Optional HR row used to prefill the artifact.
   * @returns {void}
   * @collaboration Contracts and appointment letters should start from live employee data, then let HR verify remuneration before print.
   */
  const openArtifactGenerator = (item = null, artifactType = 'employment_contract') => {
    const employee = item && activeTab === 'employees' ? item : datasets.employees.items[0] || {};
    const identity = resolveEmployeeContractIdentity(employee);
    const benefitPlan = BENEFIT_PLAN_LIBRARY[employee.benefits] || BENEFIT_PLAN_LIBRARY.None;
    setArtifactForm({
      ...ARTIFACT_FORM_DEFAULTS,
      artifactType,
      employeeId: employee.id || employee.employeeId || '',
      firstName: identity.firstName,
      surname: identity.surname,
      cellphone: identity.cellphone,
      nationality: identity.nationality,
      nationalityCode: identity.nationalityCode,
      address: identity.address,
      addressLatitude: identity.addressLatitude,
      addressLongitude: identity.addressLongitude,
      addressMapUrl: identity.addressMapUrl || buildGoogleMapsSearchUrl(identity.address),
      identityNumber: identity.identityNumber,
      personalEmail: identity.personalEmail,
      employeeName: identity.employeeName,
      roleTitle: employee.position || employee.title || '',
      department: employee.department || '',
      reportingLine: employee.manager || '',
      workplace: employee.location || '',
      baseSalary: employee.baseSalary || employee.grossPay || employee.salary || '',
      payrollCountry: employee.payrollCountry || 'ZA',
      payDay: employee.payDay || ZA_PAYROLL_2027.defaultPayDay,
      benefits: employee.benefits || '',
      benefitDeductions: employee.benefitDeductions || benefitPlan.employeeDefault || '',
      employerBenefits: employee.employerBenefits || benefitPlan.employerDefault || '',
      variablePay: employee.variablePay || employee.commission || '',
      companyName: activeTenant?.name || activeTenant?.companyName || activeTenant?.legalName || 'Wilsy OS Tenant',
      signatoryName: operatorName
    });
    setShowArtifactModal(true);
  };

  /**
   * @function updateArtifactField
   * @description Updates HR artifact fields and applies role, benefit, payroll and address intelligence.
   * @param {string} field - Artifact field.
   * @param {string} value - New value.
   * @returns {void}
   * @collaboration Artifact forms should react like an operating system, not a static PDF wizard.
   */
  const updateArtifactField = useCallback((field, value) => {
    setArtifactForm(previous => {
      const next = { ...previous, [field]: value };
      if (field === 'address') {
        next.addressMapUrl = buildGoogleMapsSearchUrl(value);
        next.addressVerifiedAt = '';
      }
      if (field === 'nationality') {
        const country = resolveCountrySignal(value);
        next.nationalityCode = country?.code || '';
        next.countryCode = country?.code || '';
        if (country?.code && !next.payrollCountry) next.payrollCountry = country.code;
      }
      if (field === 'roleTitle') {
        const profile = resolveRoleProfile(value);
        next.department = next.department || profile.department;
      }
      if (field === 'benefits') {
        const benefitPlan = resolveBenefitPackage(value);
        next.name = benefitPlan.name;
        next.provider = benefitPlan.provider || next.provider || '';
        next.coverage = benefitPlan.coverage || next.coverage || '';
        next.eligibilityRule = benefitPlan.eligibilityRule || next.eligibilityRule || '';
        next.waitingPeriod = benefitPlan.waitingPeriod || next.waitingPeriod || '';
        next.taxable = benefitPlan.taxable || next.taxable || 'Payroll review required';
        next.payrollDeductionCode = benefitPlan.payrollDeductionCode || next.payrollDeductionCode || '';
        next.employerBenefits = benefitPlan.plans.reduce((total, plan) => total + Number(plan.employerDefault || 0), 0) || next.employerBenefits || '';
        next.benefitDeductions = benefitPlan.plans.reduce((total, plan) => total + Number(plan.employeeDefault || 0), 0) || next.benefitDeductions || '';
      }
      return next;
    });
  }, []);

  /**
   * @function openAddressInMaps
   * @description Opens Google Maps for address confirmation and stores the map proof posture.
   * @param {string} scope - mutation or artifact scope.
   * @returns {void}
   * @collaboration Address verification needs a real map handoff, coordinates and proof timing.
   */
  const openAddressInMaps = useCallback((scope = 'mutation') => {
    const address = scope === 'artifact' ? artifactForm.address : formState.address;
    const mapUrl = buildGoogleMapsSearchUrl(address);
    if (!mapUrl) {
      pushFeedback({ tone: 'warning', title: 'Address required', detail: 'Enter a residential address before opening the map verifier.' });
      return;
    }
    if (typeof window !== 'undefined') {
      window.open(mapUrl, '_blank', 'noopener,noreferrer');
    }
    const verifiedAt = new Date().toISOString();
    if (scope === 'artifact') {
      setArtifactForm(previous => ({ ...previous, addressMapUrl: mapUrl, addressVerifiedAt: verifiedAt }));
    } else {
      setFormState(previous => ({ ...previous, addressMapUrl: mapUrl, addressVerifiedAt: verifiedAt }));
    }
    pushFeedback({ tone: 'ready', title: 'Address map opened', detail: 'Google Maps handoff recorded. Add coordinates after confirmation.' });
  }, [artifactForm.address, formState.address, pushFeedback]);

  /**
   * @function applyCountrySelection
   * @description Applies a country registry selection to the active HR form scope.
   * @param {string} scope - mutation or artifact scope.
   * @param {Object} country - Country registry packet.
   * @returns {void}
   * @collaboration Nationality selection should instantly enrich identity, payroll and jurisdiction fields across Wilsy OS.
   */
  const applyCountrySelection = useCallback((scope = 'mutation', country = {}) => {
    if (!country?.code) return;
    const patch = {
      nationality: country.name,
      nationalityCode: country.code,
      countryCode: country.code,
      payrollCountry: country.code
    };
    if (scope === 'artifact') {
      setArtifactForm(previous => ({ ...previous, ...patch }));
    } else {
      setFormState(previous => ({ ...previous, ...patch }));
    }
    pushFeedback({ tone: 'ready', title: `${country.name} selected`, detail: `ISO ${country.code} attached to HR identity controls.` });
  }, [pushFeedback]);

  /**
   * @function applyBenefitPackageSelection
   * @description Applies a governed benefit package and recalculates employer and employee contribution fields.
   * @param {string} scope - mutation or artifact scope.
   * @param {string} packageName - Benefit package name.
   * @returns {void}
   * @collaboration Benefits should be selected as operational packages that immediately influence payroll, contracts and proof.
   */
  const applyBenefitPackageSelection = useCallback((scope = 'mutation', packageName = '') => {
    const benefitPackage = resolveBenefitPackage(packageName);
    const employerContribution = roundMoney(benefitPackage.plans.reduce((total, plan) => total + Number(plan.employerDefault || 0), 0));
    const employeeContribution = roundMoney(benefitPackage.plans.reduce((total, plan) => total + Number(plan.employeeDefault || 0), 0));
    const patch = {
      benefits: benefitPackage.name,
      name: benefitPackage.name,
      provider: benefitPackage.provider || '',
      coverage: benefitPackage.coverage || '',
      eligibilityRule: benefitPackage.eligibilityRule || '',
      waitingPeriod: benefitPackage.waitingPeriod || '',
      taxable: benefitPackage.taxable || 'Payroll review required',
      payrollDeductionCode: benefitPackage.payrollDeductionCode || '',
      employerContribution,
      employeeContribution,
      employerBenefits: employerContribution,
      benefitDeductions: employeeContribution,
      description: benefitPackage.description,
      cost: employerContribution * Math.max(Number((scope === 'artifact' ? artifactForm.eligibleEmployees : formState.eligibleEmployees) || 1), 1)
    };
    if (scope === 'artifact') {
      setArtifactForm(previous => ({ ...previous, ...patch }));
    } else {
      setFormState(previous => ({ ...previous, ...patch }));
    }
    pushFeedback({ tone: 'ready', title: `${benefitPackage.name} mounted`, detail: `${benefitPackage.items.length} benefit lines connected to payroll math.` });
  }, [artifactForm.eligibleEmployees, formState.eligibleEmployees, pushFeedback]);

  /**
   * @function applyAddressSuggestion
   * @description Applies a map-query address suggestion to mutation or artifact state.
   * @param {string} scope - mutation or artifact scope.
   * @param {Object} suggestion - Address suggestion packet.
   * @returns {void}
   * @collaboration Address lookup should capture coordinates, map URL and suggestion source for audit posture.
   */
  const applyAddressSuggestion = useCallback((scope = 'mutation', suggestion = {}) => {
    if (!suggestion?.label) return;
    const patch = {
      address: suggestion.label,
      addressLatitude: suggestion.latitude,
      addressLongitude: suggestion.longitude,
      addressMapUrl: suggestion.mapUrl,
      addressSuggestionSource: suggestion.source,
      addressSuggestionConfidence: suggestion.confidence,
      addressVerifiedAt: ''
    };
    if (scope === 'artifact') {
      setArtifactForm(previous => ({ ...previous, ...patch }));
    } else {
      setFormState(previous => ({ ...previous, ...patch }));
    }
    pushFeedback({ tone: 'ready', title: 'Address suggestion staged', detail: `${suggestion.region} map query attached. Open Map to verify live.` });
  }, [pushFeedback]);

  /**
   * @function updatePageOffset
   * @description Moves the active table page backward or forward.
   * @param {boolean} increment - True for next page.
   * @returns {Promise<void>}
   * @collaboration Pagination keeps the HR ledger useful with more than a handful of records.
   */
  const updatePageOffset = async (increment) => {
    const current = pageStates[activeTab];
    const nextPage = {
      ...current,
      offset: increment ? current.offset + current.limit : Math.max(0, current.offset - current.limit)
    };
    setPageStates(previous => ({ ...previous, [activeTab]: nextPage }));
    setIsRefreshing(true);
    await fetchTabData(activeTab, nextPage, searchTerm);
    setIsRefreshing(false);
  };

  /**
   * @function saveMutation
   * @description Persists an HR record create/update action.
   * @returns {Promise<void>}
   * @collaboration Save operations must write to backend HR APIs and refresh the active process.
   */
  const saveMutation = async () => {
    if (!tenantScopeKey) return;
    const type = modalType;
    try {
      setIsRefreshing(true);
      if (type === 'employee') {
        const payload = normalizeMutationPayload(type, formState);
        throw new Error('HR_EMPLOYEE_ADMISSION_COMMAND_NOT_ESTABLISHED');
      }
      if (type === 'candidate' || type === 'offer') {
        throw Object.assign(new Error('HIRING_COMMAND_SURFACE_NOT_WIRED'), { code: 'HIRING_COMMAND_SURFACE_NOT_WIRED' });
      }
      if (type === 'jobOpening') {
        const payload = normalizeMutationPayload(type, formState);
        if (editingItem) await hrService.updateJobOpening(editingItem.id, payload, tenantId);
        else await hrService.createJobOpening(payload, tenantId);
      }
      if (type === 'payroll') {
        throw new Error('HR_PAYROLL_RECORD_MUTATION_AUTHORITY_NOT_CERTIFIED');
      }
      if (type === 'benefit') {
        const payload = normalizeMutationPayload(type, formState);
        if (editingItem) await hrService.updateBenefit(editingItem.id, payload, tenantId);
        else await hrService.createBenefit(payload, tenantId);
      }
      if (type === 'performanceReview') {
        const payload = normalizeMutationPayload(type, formState);
        if (editingItem) await hrService.updatePerformanceReview(editingItem.id, payload, tenantId);
        else await hrService.createPerformanceReview(payload, tenantId);
      }
      if (type === 'employeeWorkLog') {
        throw new Error('HR_WORK_LOG_MUTATION_AUTHORITY_NOT_CERTIFIED');
      }
      if (type === 'employeeRelations') {
        throw new Error('HR_EMPLOYEE_RELATION_ROUTE_NOT_CERTIFIED');
      }
      if (type === 'timeOff') {
        const payload = normalizeMutationPayload(type, formState);
        if (editingItem) await hrService.updateTimeOffRequest(editingItem.id, payload, tenantId);
        else await hrService.createTimeOffRequest(payload, tenantId);
      }
      setShowModal(false);
      setEditingItem(null);
      const readback = await Promise.all([fetchSnapshot(), fetchTabData(activeTab, pageStates[activeTab], searchTerm)]);
      const verified = readback.every((result) => isVerifiedReadState({ status: result.status }));
      pushFeedback(verified ? { tone: 'ready', title: 'HR command accepted and verified', detail: `${type} source readback completed.` } : { tone: 'warning', title: 'HR command accepted; readback unavailable', detail: 'The source acknowledged the command, but current readback could not be verified. No updated state is claimed.' });
    } catch (error) {
      pushFeedback(resolveHrErrorFeedback(error, 'HR command failed'));
    } finally {
      setIsRefreshing(false);
    }
  };

  /**
   * @function generateArtifact
   * @description Generates an HR artifact, opens the printable artifact, and refreshes the HR artifact ledger.
   * @returns {Promise<void>}
   * @collaboration HR contracts must become tangible output, not command receipts with no business value.
   */
  const generateArtifact = async () => {
    pushFeedback({
      tone: 'risk',
      title: 'Artifact authority unavailable',
      detail: 'HR artifact generation is disabled until the dashboard payload and response contract is certified against the authoritative HR document API.'
    });
  };

  const generatePayslip = async () => {
    pushFeedback({
      tone: 'risk',
      title: 'Payslip authority unavailable',
      detail: 'Payslip generation is disabled until an executable payroll payslip route is certified.'
    });
  };

  const deleteRecord = async (item) => {
    if (['candidates', 'offers'].includes(activeTab)) {
      pushFeedback({ tone: 'warning', title: 'EOS lifecycle records are not deleted here', detail: 'The canonical hiring lifecycle exposes no local delete command. No write was sent.' });
      return;
    }
    if (!tenantScopeKey) return;
    if (!window.confirm('Delete this HR ledger record?')) return;
    try {
      setIsRefreshing(true);
      if (activeTab === 'employees') throw new Error('HR_EMPLOYEE_ADMISSION_COMMAND_NOT_ESTABLISHED');
      if (activeTab === 'candidates') await hrService.deleteCandidate(item.id, tenantId);
      if (activeTab === 'jobOpenings') await hrService.deleteJobOpening(item.id, tenantId);
      if (activeTab === 'benefits') await hrService.deleteBenefit(item.id, tenantId);
      if (activeTab === 'performance') await hrService.deletePerformanceReview(item.id, tenantId);
      if (activeTab === 'activity') {
        throw new Error('HR_WORK_LOG_DELETE_AUTHORITY_NOT_CERTIFIED');
      }
      if (activeTab === 'relations') {
        throw new Error('HR_EMPLOYEE_RELATION_DELETE_ROUTE_NOT_CERTIFIED');
      }
      if (activeTab === 'timeoff') await hrService.deleteTimeOffRequest(item.id, tenantId);
      const readback = await Promise.all([fetchSnapshot(), fetchTabData(activeTab, pageStates[activeTab], searchTerm)]);
      const verified = readback.every((result) => isVerifiedReadState({ status: result.status }));
      pushFeedback(verified ? { tone: 'ready', title: 'HR delete accepted and verified', detail: 'The source readback confirms the current view.' } : { tone: 'warning', title: 'HR delete accepted; readback unavailable', detail: 'The source acknowledged the command, but current readback could not be verified. No updated state is claimed.' });
    } catch (error) {
      pushFeedback(resolveHrErrorFeedback(error, 'HR delete failed'));
    } finally {
      setIsRefreshing(false);
    }
  };

  /**
   * @function syncPayroll
   * @description Requests payroll synchronization.
   * @returns {Promise<void>}
   * @collaboration Payroll has its own command because compensation sync is not a generic row creation.
   */
  async function syncPayroll() {
    if (!tenantScopeKey) return;
    try {
      setIsRefreshing(true);
      await hrService.syncPayroll(tenantId);
      const readback = await Promise.all([fetchSnapshot(), fetchTabData('payroll', pageStates.payroll, searchTerm)]);
      const verified = readback.every((result) => isVerifiedReadState({ status: result.status }));
      pushFeedback(verified ? { tone: 'ready', title: 'Payroll command accepted and verified', detail: 'The source readback completed.' } : { tone: 'warning', title: 'Payroll command accepted; readback unavailable', detail: 'The source acknowledged the command, but current readback could not be verified. No updated state is claimed.' });
    } catch (error) {
      pushFeedback(resolveHrErrorFeedback(error, 'Payroll source unavailable'));
    } finally {
      setIsRefreshing(false);
    }
  }

  /**
   * @function exportActiveDataset
   * @description Exports the active HR process dataset to CSV.
   * @returns {Promise<void>}
   * @collaboration HR export should be explicit, scoped and source-backed.
   */
  const exportActiveDataset = async () => {
    if (!tenantScopeKey || dataScopeKey !== tenantScopeKey || !isVerifiedReadState(datasetReadStates[activeTab])) {
      pushFeedback({ tone: 'warning', title: 'HR export unavailable', detail: 'Export requires a verified current-scope source page.' });
      return;
    }
    try {
      await exportCSV(datasets[activeTab].items, `wilsy_hr_${activeTab}_${tenantId}`, { tenantId, redact: false });
      pushFeedback({ tone: 'ready', title: 'HR export generated', detail: `${datasets[activeTab].items.length} verified ${activeConfig.label.toLowerCase()} rows exported.` });
    } catch (error) {
      pushFeedback(resolveHrErrorFeedback(error, 'HR export failed'));
    }
  };

  /**
   * @function runProcessStep
   * @description Executes a process step from the HR next-work panel.
   * @param {string} step - Process step label.
   * @param {number} index - Step index.
   * @returns {void}
   * @collaboration Process buttons should route to real work rather than decorative command receipts.
   */
  const runProcessStep = (step = '', index = 0) => {
    if (activeTab === 'candidates' || activeTab === 'offers') {
      if (index === 0 && activeTab === 'candidates') beginHiringCommand('candidateCreate');
      else if (index === 0 && activeTab === 'offers') beginHiringCommand('offerCreate');
      else pushFeedback({ tone: 'ready', title: 'Select a source record', detail: 'Choose a ' + activeConfig.label.toLowerCase() + ' row to run its existing Python EOS action.' });
      return;
    }
    if (/generate payslip/i.test(step)) {
      const firstPayroll = datasets.payroll.items[0];
      if (firstPayroll) {
        generatePayslip(firstPayroll);
        return;
      }
      openMutationModal('payroll');
      return;
    }
    if (/create payroll|payroll run/i.test(step)) {
      openMutationModal('payroll');
      return;
    }
    if (/record daily work|activity|evidence/i.test(step) && activeTab === 'activity') {
      openMutationModal('employeeWorkLog');
      return;
    }
    if (/dismissal pack/i.test(step) && activeTab === 'relations') {
      openArtifactGenerator(null, 'dismissal_notice');
      return;
    }
    if (/written warning/i.test(step) && activeTab === 'relations') {
      openArtifactGenerator(null, 'written_warning');
      return;
    }
    if (/warning|disciplinary|dismissal|relations/i.test(step) && activeTab === 'relations') {
      openMutationModal('employeeRelations');
      return;
    }
    if (/sync payroll/i.test(step)) {
      syncPayroll();
      return;
    }
    if (activeTab === 'artifacts' || /contract|appointment|remuneration|artifact/i.test(step)) {
      openArtifactGenerator();
      return;
    }
    if (index === 0) {
      openMutationModal();
      return;
    }
    pushFeedback({ tone: 'ready', title: step, detail: `${activeConfig.label} process selected.` });
  };

  /**
   * @function renderRowCells
   * @description Renders table cells for the active HR process.
   * @param {Object} item - HR record.
   * @returns {Array<JSX.Element>} Table cells.
   * @collaboration Each process needs useful columns rather than a generic data dump.
   */
  const renderRowCells = (item = {}) => {
    // Preserve the shared status semantics even when legacy workspace CSS or
    // an ungenerated utility selector overrides the badge class presentation.
    // Inline paint is restricted to the EOS status cell; no state is inferred.
    const statusPaint = (status) => {
      const tones = {
        neutral: { backgroundColor: '#475569', borderColor: '#475569' },
        active: { backgroundColor: '#1d4ed8', borderColor: '#1d4ed8' },
        success: { backgroundColor: '#047857', borderColor: '#047857' },
        caution: { backgroundColor: '#b45309', borderColor: '#b45309' },
        blocked: { backgroundColor: '#b91c1c', borderColor: '#b91c1c' },
      };
      return {
        ...(tones[workStatusTone(status)] || tones.neutral),
        color: '#ffffff', display: 'inline-flex', alignItems: 'center',
        padding: '4px 9px', borderStyle: 'solid', borderWidth: 1,
        borderRadius: 6, fontSize: 12, fontWeight: 700,
        lineHeight: '18px', whiteSpace: 'nowrap',
      };
    };
    // A persisted OFFER_SENT means dispatch was authorized; only an admitted
    // provider event can establish recipient delivery. Never treat SENT as received.
    const deliveryLabel = item.delivery_state==='DELIVERED'?'Recipient delivery confirmed'
      :item.delivery_state==='PROVIDER_ACCEPTED'?'Provider accepted · awaiting delivery'
      :item.delivery_state==='DEAD_LETTER'?'Delivery failed · attention required'
      :item.delivery_state==='RETRY_DUE'?'Delivery retry scheduled'
      :item.delivery_state==='IN_FLIGHT'?'Dispatch attempt in progress'
      :item.delivery_state==='PENDING_DISPATCH'?'Dispatch queued · not delivered'
      :'Delivery not independently proven';
    const rows = {
      employees: [item.name, item.email, item.department || 'Unassigned', item.position || 'Staff', item.status || 'ACTIVE'],
      candidates: [item.candidate_id, item.requisition_id, item.stage, item.source, item.revision],
      offers: [item.offer_id, item.candidate_id, item.requisition_id, item.status==='SENT'?deliveryLabel:item.status, item.revision],
      jobOpenings: [item.title || 'Position unavailable', item.department || 'Department unavailable', item.location || 'Location unavailable', item.headcount ?? 'Not verified', item.status ?? 'Not verified'],
      payroll: [item.employeeName || item.name, item.period || 'Current', `${formatMoney(item.grossPay)} gross`, `${formatMoney(item.employeeTax || item.statutoryDeductions || 0)} tax`, item.status || item.payrollGateStatus || 'READY'],
      benefits: [item.name, item.coverage || 'Coverage pending', formatMoney(item.cost), item.status || 'ACTIVE', item.type || 'Benefit'],
      performance: [item.employeeName || item.name, item.reviewerName || 'Reviewer pending', `${item.rating || '—'} / ${item.productivityScore || 0}`, item.period || 'Current', item.status || 'PENDING'],
      activity: [item.employeeName || item.name, item.workDate ? new Date(item.workDate).toLocaleDateString() : 'Today', item.workType || 'Work evidence', `${item.impactScore || 0} impact`, item.status || 'RECORDED'],
      relations: [item.employeeName || item.name, item.relationsActionType || item.artifactType || 'Relations action', item.policyBreach || 'Policy pending', item.hearingDate ? new Date(item.hearingDate).toLocaleDateString() : 'Review pending', item.status || 'DRAFT'],
      timeoff: [item.employeeName || item.name, item.type || 'Leave', item.startDate ? new Date(item.startDate).toLocaleDateString() : '—', item.endDate ? new Date(item.endDate).toLocaleDateString() : '—', item.status || 'PENDING'],
      artifacts: [item.artifactTitle || item.name, item.artifactType || 'HR Artifact', item.artifactFormat || 'HTML', item.proofHash ? item.proofHash.slice(0, 14) : 'Proof pending', item.status || 'GENERATED']
    };
    const sourceIdentity = item.id || item.employeeId || item.candidate_id || item.offer_id || item.requisition_id || 'record';
    const statusIndex = { employees: 4, candidates: 2, offers: 3, jobOpenings: 4 }[activeTab];
    return (rows[activeTab] || rows.employees).map((value, index) => <td
      key={`${sourceIdentity}-${index}`} className="px-4 py-3 text-sm text-slate-800">
      {index === statusIndex && typeof value === 'string'
        ? <span className={workStatusClasses(value)} style={statusPaint(value)}>{value.replaceAll('_', ' ')}</span>
        : value ?? 'Unavailable'}
    </td>);
  };

  /**
   * @function updateMutationField
   * @description Updates a mutation field and applies related HR intelligence defaults.
   * @param {Object} config - Field config.
   * @param {string} value - New value.
   * @returns {void}
   * @collaboration Selecting a role, stage or benefit should change the workflow immediately.
   */
  const updateMutationField = (config = {}, value = '') => {
    setFormState(previous => {
      const next = { ...previous, [config.field]: value };
      if (config.field === 'employeeName') {
        const employee = findEmployeeByDisplay(datasets.employees.items, value);
        if (employee) {
          next.employeeId = employee.id || employee.employeeId || next.employeeId || '';
          next.email = employee.email || next.email || '';
          next.department = employee.department || next.department || '';
          next.position = employee.position || employee.title || next.position || '';
          next.roleTitle = employee.position || employee.title || next.roleTitle || '';
          next.manager = employee.manager || next.manager || '';
          next.reportingLine = employee.manager || employee.reportingLine || next.reportingLine || '';
          next.identityNumber = employee.identityNumber || next.identityNumber || '';
          next.nationality = employee.nationality || employee.country || next.nationality || '';
          next.nationalityCode = employee.nationalityCode || employee.countryCode || resolveCountrySignal(next.nationality)?.code || next.nationalityCode || '';
          next.address = employee.address || employee.residentialAddress || next.address || '';
          next.addressLatitude = employee.addressLatitude || employee.latitude || next.addressLatitude || '';
          next.addressLongitude = employee.addressLongitude || employee.longitude || next.addressLongitude || '';
          next.addressMapUrl = employee.addressMapUrl || next.addressMapUrl || buildGoogleMapsSearchUrl(next.address);
          next.rightToWorkStatus = employee.rightToWorkStatus || next.rightToWorkStatus || '';
          if (modalType === 'performanceReview') {
            const targets = resolveRoleTargets(next.roleTitle);
            next.goalsTotal = Number(next.goalsTotal || targets.targets.length || 0);
            next.roleTargetEvidence = next.roleTargetEvidence || targets.targets.join(' // ');
            next.managerRecommendation = next.managerRecommendation || targets.recommendation;
          }
        }
      }
      if (config.field === 'address') {
        next.addressMapUrl = buildGoogleMapsSearchUrl(value);
        next.addressVerifiedAt = '';
      }
      if (config.field === 'nationality') {
        const country = resolveCountrySignal(value);
        next.nationalityCode = country?.code || '';
        next.countryCode = country?.code || '';
        if (country?.code && !next.payrollCountry) next.payrollCountry = country.code;
      }
      if (['position', 'title', 'roleTitle'].includes(config.field)) {
        const profile = resolveRoleProfile(value);
        if (profile.department) next.department = profile.department;
        if (modalType === 'jobOpening') {
          const band = resolveCompensationBand(value);
          next.salaryMin = next.salaryMin || band.min;
          next.salaryMax = next.salaryMax || band.max;
          next.description = `Role duties: ${profile.duties.join(' // ')} | KPIs: ${profile.kpis.join(' // ')}`;
        }
        if (modalType === 'performanceReview') {
          const targets = resolveRoleTargets(value);
          next.goalsTotal = targets.targets.length;
          next.roleTargetEvidence = targets.targets.join(' // ');
          next.managerRecommendation = next.managerRecommendation || targets.recommendation;
        }
      }
      if (modalType === 'candidate' && config.field === 'stage') {
        const workflow = RECRUITING_STAGE_WORKFLOWS[value] || RECRUITING_STAGE_WORKFLOWS.New;
        next.assessmentEvidence = next.assessmentEvidence || workflow.evidence.join(' // ');
        next.stageWorkflowTitle = workflow.title;
        next.nextAction = workflow.nextActions[0] || '';
      }
      if (['benefits', 'name'].includes(config.field)) {
        const benefitPlan = resolveBenefitPackage(value);
        const employerContribution = roundMoney(benefitPlan.plans.reduce((total, plan) => total + Number(plan.employerDefault || 0), 0));
        const employeeContribution = roundMoney(benefitPlan.plans.reduce((total, plan) => total + Number(plan.employeeDefault || 0), 0));
        next.benefits = benefitPlan.name;
        next.name = benefitPlan.name;
        next.provider = benefitPlan.provider || next.provider || '';
        next.coverage = benefitPlan.coverage || next.coverage || '';
        next.eligibilityRule = benefitPlan.eligibilityRule || next.eligibilityRule || '';
        next.waitingPeriod = benefitPlan.waitingPeriod || next.waitingPeriod || '';
        next.taxable = benefitPlan.taxable || next.taxable || 'Payroll review required';
        next.payrollDeductionCode = benefitPlan.payrollDeductionCode || next.payrollDeductionCode || '';
        next.employerContribution = employerContribution;
        next.employeeContribution = employeeContribution;
        next.employerBenefits = employerContribution;
        next.benefitDeductions = employeeContribution;
        next.cost = employerContribution * Math.max(Number(next.eligibleEmployees || 1), 1);
        next.description = benefitPlan.description;
      }
      if (modalType === 'benefit' && ['eligibleEmployees', 'employerContribution', 'employeeContribution'].includes(config.field)) {
        const benefit = calculateBenefitMath(next);
        next.cost = benefit.monthlyEmployerCost;
        next.monthlyEmployerCost = benefit.monthlyEmployerCost;
        next.monthlyEmployeeContribution = benefit.monthlyEmployeeContribution;
        next.totalMonthlyPlanValue = benefit.totalMonthlyPlanValue;
      }
      if (modalType === 'payroll' && ['grossPay', 'deductions', 'otherDeductions', 'benefits', 'benefitDeductions', 'employerBenefits', 'taxableBenefits', 'preTaxDeductions', 'payDay', 'payrollMonth', 'payrollYear', 'payrollCountry'].includes(config.field)) {
        const payroll = calculatePayrollMath(next);
        next.employeeTax = payroll.employeeTax;
        next.uifEmployee = payroll.uifEmployee;
        next.uifEmployer = payroll.uifEmployer;
        next.statutoryDeductions = payroll.statutoryDeductions;
        next.netPay = payroll.netPay;
        next.plannedPayDate = payroll.plannedPayDate;
      }
      if (modalType === 'performanceReview' && ['rating', 'goalsMet', 'goalsTotal', 'attendanceScore', 'taskScore', 'qualityScore', 'customerScore', 'managerRecommendation'].includes(config.field)) {
        const performance = calculatePerformanceMath(next);
        next.goalCompletion = performance.goalCompletion;
        next.activityScore = performance.activityScore;
        next.productivityScore = performance.productivityScore;
        next.recommendation = performance.recommendation;
      }
      if (modalType === 'employeeWorkLog' && config.field === 'workType') {
        const workflow = WORK_LOG_TYPE_WORKFLOWS[value] || WORK_LOG_TYPE_WORKFLOWS['Daily work'];
        next.achievementType = workflow.achievementType;
        next.impactScore = workflow.impactScore;
        next.performanceScore = workflow.performanceScore;
        next.status = workflow.status;
      }
      return next;
    });
  };

  /**
   * @function renderMutationField
   * @description Renders a process-aware HR mutation control.
   * @param {Object} config - Field config.
   * @returns {JSX.Element} Field control.
   * @collaboration HR forms should use selects, lists, date pickers and numeric keyboards instead of generic text inputs.
   */
  const renderMutationField = (config = {}) => {
    const options = getFieldOptions(config);
    const value = isDateField(config.field) || config.type === 'date'
      ? normalizeDateInputValue(formState[config.field])
      : (formState[config.field] || '');
    const commonProps = {
      value,
      onChange: event => updateMutationField(config, event.target.value),
      placeholder: config.placeholder || config.label
    };
    if (config.control === 'addressLookup') {
      const addressPosture = resolveAddressPosture(formState);
      const suggestions = buildAddressSuggestions(value, formState.nationality || formState.countryCode);
      return (
        <label key={config.field} className={styles.addressField}>
          <span>{config.label}{config.required ? ' *' : ''}</span>
          <div className={styles.addressControl}>
            <input
              {...commonProps}
              type="text"
              autoComplete="street-address"
            />
            <button type="button" onClick={() => openAddressInMaps('mutation')}>
              <MapPin size={14} /> Map
            </button>
          </div>
          <small className={styles.addressMeta}>
            {addressPosture.status.replace(/_/g, ' ')} // {addressPosture.source.replace(/_/g, ' ')} // {addressPosture.coordinatesReady ? `${addressPosture.latitude}, ${addressPosture.longitude}` : 'coordinates pending'}
          </small>
          {suggestions.length > 0 && (
            <div className={styles.addressSuggestionRail}>
              {suggestions.map(suggestion => (
                <button key={suggestion.id} type="button" onClick={() => applyAddressSuggestion('mutation', suggestion)}>
                  <MapPin size={13} />
                  <span>{suggestion.label}</span>
                  <small>{suggestion.confidence.replace(/_/g, ' ')}</small>
                </button>
              ))}
            </div>
          )}
        </label>
      );
    }
    if (config.control === 'countryLookup') {
      const countryMatches = searchSovereignCountries(value, 6);
      const activeCountry = resolveCountrySignal(value);
      return (
        <label key={config.field} className={styles.countryField}>
          <span>{config.label}{config.required ? ' *' : ''}</span>
          <div className={styles.countryControl}>
            <Globe2 size={16} />
            <input
              {...commonProps}
              type="text"
              autoComplete="country-name"
            />
            <b>{activeCountry?.code || 'ISO'}</b>
          </div>
          <div className={styles.countrySuggestionRail}>
            {countryMatches.map(country => (
              <button key={country.code} type="button" onClick={() => applyCountrySelection('mutation', country)}>
                <span>{country.name}</span>
                <small>{country.code}</small>
              </button>
            ))}
          </div>
        </label>
      );
    }
    if (config.control === 'benefitPackagePicker') {
      const benefitPackage = resolveBenefitPackage(value);
      const packageMatches = BENEFIT_OPTIONS
        .filter(option => !value || option.toLowerCase().includes(String(value).toLowerCase()))
        .slice(0, 8);
      return (
        <label key={config.field} className={styles.benefitPackageField}>
          <span>{config.label}{config.required ? ' *' : ''}</span>
          <div className={styles.benefitPackageControl}>
            <Heart size={16} />
            <input
              {...commonProps}
              list={`wilsy-hr-${modalType}-${config.field}-options`}
              type="text"
              placeholder="Search benefit package"
            />
            <b>{benefitPackage.isPackage ? 'PACK' : 'PLAN'}</b>
          </div>
          <datalist id={`wilsy-hr-${modalType}-${config.field}-options`}>
            {BENEFIT_OPTIONS.map(option => <option key={option} value={option} />)}
          </datalist>
          <div className={styles.benefitPackageRail}>
            {packageMatches.map(option => {
              const packagePlan = resolveBenefitPackage(option);
              return (
                <button key={option} type="button" onClick={() => applyBenefitPackageSelection('mutation', option)}>
                  <strong>{packagePlan.name}</strong>
                  <small>{packagePlan.items.length || 1} lines // {formatMoney(packagePlan.plans.reduce((total, plan) => total + Number(plan.employerDefault || 0), 0))} employer</small>
                </button>
              );
            })}
          </div>
          <small className={styles.benefitPackageMeta}>
            {benefitPackage.description} // Employee deduction {formatMoney(benefitPackage.plans.reduce((total, plan) => total + Number(plan.employeeDefault || 0), 0))}
          </small>
        </label>
      );
    }
    if (config.control === 'select') {
      return (
        <label key={config.field}>
          <span>{config.label}{config.required ? ' *' : ''}</span>
          <select {...commonProps}>
            <option value="">Select {config.label.toLowerCase()}</option>
            {options.map(option => <option key={option} value={option}>{option}</option>)}
          </select>
        </label>
      );
    }
    if (config.control === 'datalist') {
      const listId = `wilsy-hr-${modalType}-${config.field}-options`;
      return (
        <label key={config.field}>
          <span>{config.label}{config.required ? ' *' : ''}</span>
          <input
            {...commonProps}
            type={config.type || 'text'}
            list={listId}
            inputMode={config.inputMode}
            autoComplete="off"
          />
          <datalist id={listId}>
            {options.map(option => <option key={option} value={option} />)}
          </datalist>
        </label>
      );
    }
    return (
      <label key={config.field}>
        <span>{config.label}{config.required ? ' *' : ''}</span>
        <input
          {...commonProps}
          type={config.type || (isDateField(config.field) ? 'date' : 'text')}
          inputMode={config.inputMode || (config.type === 'number' ? 'decimal' : undefined)}
          min={config.type === 'number' ? '0' : undefined}
          step={config.type === 'number' ? '0.01' : undefined}
        />
      </label>
    );
  };

  const activeDataset = datasets[activeTab] || EMPTY_DATASET;
  const hiringSearchDisabled = ['candidates', 'offers'].includes(activeTab);
  const activeTableColumns = {
    jobOpenings: ['Position', 'Department', 'Work location', 'Requested seats', 'EOS Status'],
    candidates: ['Candidate ID', 'Approved Requisition', 'EOS Stage', 'Source', 'Revision'],
    offers: ['Offer ID', 'Candidate ID', 'Requisition ID', 'Offer Status', 'Revision']
  }[activeTab] || ['Primary', 'Source', 'Domain', 'Metric', 'Status'];
  const activeReadState = datasetReadStates[activeTab] || { status: HR_READ_STATE.PENDING };
  const totalPages = Math.max(1, Math.ceil(activeDataset.total / (activeDataset.limit || DEFAULT_PAGE.limit)));
  const currentPage = Math.floor((activeDataset.offset || 0) / (activeDataset.limit || DEFAULT_PAGE.limit)) + 1;

  if (!tenantScopeKey || snapshotReadState.status === HR_READ_STATE.AUTHENTICATION_REQUIRED || activeReadState.status === HR_READ_STATE.AUTHENTICATION_REQUIRED) {
    return <main role="status" className="min-h-[40vh] rounded-xl border border-amber-200 bg-amber-50 p-6 text-slate-950"><h1 className="text-xl font-semibold">Authentication required</h1><p className="mt-3 max-w-2xl text-sm leading-6 text-slate-700">The current principal and tenant session must be revalidated by Python EOS before HR data can be displayed.</p></main>;
  }
  if (dataScopeKey !== tenantScopeKey && !loading) {
    return <main role="status" className="min-h-[40vh] rounded-xl border border-slate-200 bg-white p-6 text-slate-900"><h1 className="text-xl font-semibold">Verifying current HR workspace</h1><p className="mt-3 text-sm text-slate-600">The previous principal or tenant view is not carried into this session.</p></main>;
  }
  if (loading) {
    return (
      <div className={styles.hrLoading}>
        <strong>WILSY OS HR</strong>
        <span>Hydrating people operating ledger...</span>
      </div>
    );
  }

  const isSourceConnected = ['employees', 'candidates', 'offers', 'jobOpenings'].includes(activeTab);
  const actionLabel = activeTab === 'candidates' && currentCapacity === 'tenant_hr_manager' ? 'Add candidate' : null;
  const startSourceCommand = () => {
    if (activeTab === 'candidates') beginHiringCommand('candidateCreate');
    if (activeTab === 'offers') beginHiringCommand('offerCreate');
  };
  const shownDataset = isSourceConnected ? activeDataset : EMPTY_DATASET;
  const shownState = isSourceConnected ? activeReadState : null;
  const workforcePageReady = isVerifiedReadState(shownState) && !shownState?.revalidating;
  const overviewHasAuthorizedSource = isVerifiedReadState(snapshotReadState)
    || ['candidates', 'offers', 'jobOpenings']
      .some(key => isVerifiedReadState(datasetReadStates[key]));
  // Source admission is per operation: a denied directory does not prove that
  // hiring or headcount was denied, and an outage must not be called a 403.
  const overviewSources = [
    { id: 'employees', label: 'Workforce', state: snapshotReadState },
    { id: 'candidates', label: 'Hiring', state: datasetReadStates.candidates },
    { id: 'offers', label: 'Offers', state: datasetReadStates.offers },
    { id: 'jobOpenings', label: 'Headcount', state: datasetReadStates.jobOpenings },
  ];
  const overviewAccessDenied = overviewSources.some(source => source.state?.status === HR_READ_STATE.ACCESS_DENIED);
  const overviewSourcePending = overviewSources.some(source => source.state?.status === HR_READ_STATE.PENDING || source.state?.revalidating);
  const overviewSourceUnavailable = overviewSources.some(source => source.state?.status === HR_READ_STATE.SOURCE_UNAVAILABLE);
  const overviewAuthRequired = overviewSources.some(source => source.state?.status === HR_READ_STATE.AUTHENTICATION_REQUIRED);
  const peopleModules = [
    { id: 'overview', title: 'Overview' },
    { id: 'employees', title: 'Workforce' },
    { id: 'candidates', title: 'Hiring' },
    { id: 'onboarding', title: 'Onboarding' },
    { id: 'offers', title: 'Offers' },
    { id: 'jobOpenings', title: 'Headcount & roles' },
    { id: 'timeoff', title: 'Leave & attendance' },
    { id: 'performance', title: 'Performance' },
    { id: 'payroll', title: 'Payroll inputs' },
    { id: 'benefits', title: 'Growth' },
    { id: 'relations', title: 'Disciplinary' },
    { id: 'exit', title: 'Exit' },
    { id: 'artifacts', title: 'People Files' },
    { id: 'activity', title: 'Activity & audit' },
  ];
  // Progressive navigation is a presentation choice only. It is never used as
  // IAM evidence. Hide no module unless all four independent sources verify
  // the employer's genuine first-use state.
  const firstUseVerified = isVerifiedReadState(snapshotReadState)
    && snapshot.summary?.employee?.total === 0
    && ['candidates', 'offers', 'jobOpenings'].every(key =>
      isVerifiedReadState(datasetReadStates[key]) && datasets[key].total === 0);
  const firstUsePrimaryTabs = new Set(['overview','jobOpenings','candidates','employees']);
  const primaryPeopleModules = firstUseVerified
    ? peopleModules.filter(module => firstUsePrimaryTabs.has(module.id))
    : peopleModules;
  const secondaryPeopleModules = firstUseVerified
    ? peopleModules.filter(module => !firstUsePrimaryTabs.has(module.id))
    : [];
  const hiringView = new URLSearchParams(location.search).get('workspace') === 'interviews' ? 'interviews' : 'pipeline';
  const hiringCandidatesVerified = isVerifiedReadState(datasetReadStates.candidates);
  const hiringRequisitionsVerified = isVerifiedReadState(datasetReadStates.jobOpenings);
  const hiringOffersVerified = isVerifiedReadState(datasetReadStates.offers);
  const hiringPipelineVerified = hiringCandidatesVerified && hiringRequisitionsVerified && hiringOffersVerified;
  const hiringHasApprovedRequisition = hiringRequisitionsVerified
    && !datasetReadStates.jobOpenings.revalidating
    && datasets.jobOpenings.items.some(item => item.status === 'APPROVED');
  const hiringApprovedRoles = hiringHasApprovedRequisition
    ? datasets.jobOpenings.items.filter(item=>item.status==='APPROVED'
      && typeof item.id==='string' && item.id.length>0) : [];
  const hiringLoadedCandidates = hiringCandidatesVerified ? datasets.candidates.items : [];
  // This is the authorized page, never an inferred tenant-wide stage total.
  const hiringLocalStageCounts = hiringLoadedCandidates.reduce((counts, item) => {
    const stage = String(item.stage || '');
    counts[stage] = (counts[stage] || 0) + 1;
    return counts;
  }, {});
  const hiringVisibleCandidates=hiringLoadedCandidates.filter(item=>{
    if (hiringView === 'pipeline' && hiringWorkFilter === 'ACTIVE' && !['APPLIED','SCREENING','INTERVIEW','REFERENCE_CHECK'].includes(item.stage)) return false;
    if (hiringView === 'pipeline' && hiringWorkFilter === 'INTERVIEW' && item.stage !== 'INTERVIEW') return false;
    if (hiringView === 'pipeline' && hiringWorkFilter === 'SELECTED' && item.stage !== 'SELECTED') return false;
    if(hiringView === 'interviews' && item.stage !== 'INTERVIEW') return false;
    if(hiringView === 'pipeline' && hiringStageFilter!=='ALL' && item.stage!==hiringStageFilter)return false;
    const query=hiringCandidateSearch.trim().toLocaleLowerCase();
    const role = hiringApprovedRoles.find(entry => entry.id === item.requisition_id);
    return !query || [item.candidate_id,item.requisition_id,item.stage,item.source,
      role?.title,role?.department,role?.location].some(value=>
      typeof value==='string' && value.toLocaleLowerCase().includes(query));
  });
  const organizationVerifiedRows=workforceStructureStatus==='VERIFIED' && workforceStructure
    ? workforceStructure.items : [];
  const organizationVisibleRows=organizationVerifiedRows.filter(item=>{
    if(organizationRegistryFilter==='DEPARTMENT' && item.kind!=='DEPARTMENT')return false;
    if(organizationRegistryFilter==='POSITION' && item.kind!=='POSITION')return false;
    if(organizationRegistryFilter==='AWAITING' && item.status!=='SUBMITTED')return false;
    const query=organizationRegistryQuery.trim().toLocaleLowerCase();
    return !query || [item.name,item.record_id,item.status,item.kind,item.department_id]
      .some(value=>typeof value==='string' && value.toLocaleLowerCase().includes(query));
  });
  const organizationVerifiedTotals={
    departments:organizationVerifiedRows.filter(item=>item.kind==='DEPARTMENT').length,
    positions:organizationVerifiedRows.filter(item=>item.kind==='POSITION').length,
    submitted:organizationVerifiedRows.filter(item=>item.status==='SUBMITTED').length,
  };
  const canPrepareHiringCandidate = currentCapacity === 'tenant_hr_manager';
  // Offers are selected-candidate work, never free-floating or synthetic employment.
  // All counts and eligibility are explicitly scoped to verified EOS pages.
  const offersPageVerified=isVerifiedReadState(datasetReadStates.offers)
    && !datasetReadStates.offers.revalidating;
  const offerCandidatesPageVerified=isVerifiedReadState(datasetReadStates.candidates)
    && !datasetReadStates.candidates.revalidating;
  const offerRolesPageVerified=isVerifiedReadState(datasetReadStates.jobOpenings)
    && !datasetReadStates.jobOpenings.revalidating;
  const offerSelectedCandidates=offerCandidatesPageVerified
    ?datasets.candidates.items.filter(item=>item.stage==='SELECTED'
      && typeof item.candidate_id==='string'&&item.candidate_id.length>0
      && typeof item.requisition_id==='string'&&item.requisition_id.length>0):[];
  const offerReadyCandidates=offerRolesPageVerified
    ?offerSelectedCandidates.filter(candidate=>hiringApprovedRoles.some(role=>role.id===candidate.requisition_id)):[];
  const offerPendingCandidates=offerSelectedCandidates.filter(candidate=>
    !offerReadyCandidates.some(ready=>ready.candidate_id===candidate.candidate_id));
  const offerCreationSelection=offerReadyCandidates.find(row=>row.candidate_id===offerCreationCandidateId)||null;
  const offerCreationRole=offerCreationSelection?hiringApprovedRoles.find(role=>role.id===offerCreationSelection.requisition_id)||null:null;
  const offerCreationReady=offersPageVerified&&offerCandidatesPageVerified&&offerRolesPageVerified;
  const offerCreationSources=[
    {label:'Offers',state:datasetReadStates.offers},
    {label:'Selected candidates',state:datasetReadStates.candidates},
    {label:'Approved positions',state:datasetReadStates.jobOpenings},
  ];
  const offerSourceDenied=offerCreationSources.filter(source=>source.state?.status===HR_READ_STATE.ACCESS_DENIED);
  const offerSourceAuthentication=offerCreationSources.filter(source=>source.state?.status===HR_READ_STATE.AUTHENTICATION_REQUIRED);
  const offerSourceUnavailable=offerCreationSources.filter(source=>source.state?.status===HR_READ_STATE.SOURCE_UNAVAILABLE);
  const offerCreationFailed=offerSourceDenied.length>0||offerSourceAuthentication.length>0||offerSourceUnavailable.length>0;
  const offerCreationBlockReason=offerSourceAuthentication.length>0
    ? 'Your session needs to be verified again before preparing an offer.'
    : offerSourceDenied.length>0
      ? 'Access to '+offerSourceDenied.map(source=>source.label).join(', ')+' is denied for this capacity.'
      : offerSourceUnavailable.length>0
        ? offerSourceUnavailable.map(source=>source.label).join(', ')+' could not be loaded. Retry the source to continue.'
        : 'Offer creation is locked until offers, candidates and approved requisitions are verified.';

  const offerVisibleRows=offersPageVerified?datasets.offers.items:[];
  const selectedOfferBatch=offersPageVerified&&offerBatchSelection.scope===tenantScopeKey
    ?offerVisibleRows.filter(row=>offerBatchSelection.rows[row.offer_id]===row.revision
      &&row.status===offerBatchSelection.status):[];
  const selectedBatchAction=offerBatchSelection.status==='DRAFT'?'SUBMIT'
    :offerBatchSelection.status==='SUBMITTED'?'DECIDE'
    :offerBatchSelection.status==='APPROVED'?'QUEUE_DISPATCH':null;
  const currentBatchSelectionSignature=selectedBatchAction+':'+selectedOfferBatch
    .map(row=>row.offer_id+':'+row.revision).sort().join('|');
  const previewAuthorizedOfferBatch=async()=>{
    if(!tenantScopeKey||!tenantId||!offersPageVerified
      ||!selectedBatchAction||selectedOfferBatch.length<1||selectedOfferBatch.length>25
      ||selectedOfferBatch.some(row=>row.status!==offerBatchSelection.status
        ||row.status==='SUBMITTED'&&(row.current_principal_is_maker===true
          ||row.prepared_by_principal_id===principalId)))return;
    const currentScope=tenantScopeKey;
    const currentSelectionSignature=currentBatchSelectionSignature;
    setOfferBatchPreview({scope:currentScope,signature:currentSelectionSignature,state:'PENDING',snapshot:null,message:''});
    try{
      const snapshot=await hrService.previewHiringOfferBatch(
        selectedBatchAction,selectedOfferBatch.map(row=>({
          offer_id:row.offer_id,expected_revision:row.revision,
        })),tenantId,
      );
      if(tenantScopeKeyRef.current!==currentScope)return;
      const selectedSorted=[...selectedOfferBatch].sort((a,b)=>a.offer_id.localeCompare(b.offer_id));
      if(snapshot?.execution_authorized!==false||snapshot?.mutations_committed!==0
        ||snapshot?.operation!==selectedBatchAction||snapshot?.offer_count!==selectedSorted.length
        ||!Array.isArray(snapshot?.offer_ids)||!Array.isArray(snapshot?.expected_revisions)
        ||snapshot.offer_ids.length!==selectedSorted.length
        ||snapshot.expected_revisions.length!==selectedSorted.length
        ||selectedSorted.some((row,index)=>snapshot.offer_ids[index]!==row.offer_id
          ||snapshot.expected_revisions[index]!==row.revision)
        ||snapshot?.candidate_accepted!==false||snapshot?.employee_admitted!==false
        ||typeof snapshot?.snapshot_sha3_512!=='string'
        ||!/^[a-f0-9]{128}$/.test(snapshot.snapshot_sha3_512)){
        setOfferBatchPreview({scope:currentScope,signature:currentSelectionSignature,state:'ERROR',snapshot:null,
          message:'EOS returned an invalid non-executable preflight response. No batch command was issued.'});
        return;
      }
      setOfferBatchPreview({scope:currentScope,signature:currentSelectionSignature,state:'VERIFIED',snapshot,message:''});
    }catch(error){
      if(tenantScopeKeyRef.current!==currentScope)return;
      const code=error?.response?.status??error?.status;
      setOfferBatchPreview({scope:currentScope,state:'ERROR',snapshot:null,
        message:code===403?'EOS denied this operation for the current capacity.'
          :code===409?'At least one offer changed. Refresh authorized records and select again.'
          :code===401?'The session must be authenticated before preflight.'
          :'Preflight unavailable or invalid. No batch action was executed.'});
    }
  };

  const offerStageCount=stage=>offerVisibleRows.filter(offer=>offer.status===stage).length;
  const offerListHasMore=Boolean(datasets.offers.hasMore||datasets.candidates.hasMore||datasets.jobOpenings.hasMore);
  const beginVerifiedOffer=candidate=>{
    if(!offersPageVerified||!offerCandidatesPageVerified||!offerRolesPageVerified
      ||!offerReadyCandidates.some(row=>row.candidate_id===candidate.candidate_id
        &&row.requisition_id===candidate.requisition_id))return;
    beginHiringCommand('offerCreate',candidate);
  };

  return (
    <React.Fragment>
      <div className={styles.peopleSurface} data-testid="people-os-workspace" data-source="PYTHON_EOS">
        {feedback.title !== 'HR Ready' && feedback.detail && (
          <div role={['risk','warning'].includes(feedback.tone) ? 'alert' : 'status'}
            aria-live={['risk','warning'].includes(feedback.tone) ? 'assertive' : 'polite'}
            data-testid="people-command-feedback"
            data-tone={feedback.tone}
            style={{
              display:'flex',alignItems:'flex-start',justifyContent:'space-between',gap:12,
              margin:'10px clamp(12px, 2vw, 28px) 0',padding:'10px 13px',
              borderRadius:8,border:'1px solid '+(feedback.tone==='ready'?'#a8cfb5':feedback.tone==='risk'?'#e3b0b0':'#e2c98e'),
              background:feedback.tone==='ready'?'#edf7f0':feedback.tone==='risk'?'#fff2f2':'#fff9eb',
              color:feedback.tone==='ready'?'#14532d':feedback.tone==='risk'?'#8f2424':'#80530d',
              fontSize:13,lineHeight:1.45
            }}>
            <div style={{display:'grid',gap:2,minWidth:0}}>
              <strong style={{fontWeight:800}}>{feedback.title}</strong>
              <span>{feedback.detail}</span>
            </div>
            <button type="button" aria-label="Dismiss People command feedback"
              onClick={()=>setFeedback({tone:'ready',title:'HR Ready',detail:'People operating system is listening.'})}
              style={{flex:'0 0 auto',border:'1px solid currentColor',borderRadius:6,padding:'3px 8px',fontSize:11,fontWeight:700}}>
              Dismiss
            </button>
          </div>
        )}
        <PageHeader title="People" surface="inverse" className={styles.peopleAppHeader}>
          <div className={styles.peopleToolbar}>
            <div className={styles.peopleHeaderIdentity}>
              {typeof onReturnToHeadquarters === 'function' && (
                <button type="button" className={styles.peopleReturnButton}
                  aria-label="Return to Headquarters" title="Return to Headquarters"
                  onClick={onReturnToHeadquarters}>
                  <ChevronLeft size={18} aria-hidden="true" />
                </button>
              )}
              <div className={styles.peopleTitleGroup}>
                <h1 className={styles.peopleHeading}>People</h1>
                <span className={`${styles.peopleLifecycleLabel} wilsy-page-header__eyebrow`}>Hire to Exit</span>
              </div>
            </div>
            <div className={styles.peopleToolbarActions}>
              <button type="button" className={styles.peopleRefreshButton}
                aria-label={isRefreshing ? 'Verifying People data' : 'Refresh People data'} title={isRefreshing ? 'Verifying People data' : 'Refresh People data'}
                onClick={() => loadDashboard()} disabled={isRefreshing}>
                <RefreshCw size={17} className={isRefreshing ? 'animate-spin' : undefined} aria-hidden="true" />
              </button>
              {actionLabel && <button type="button" disabled={isRefreshing || !tenantScopeKey || !isVerifiedReadState(activeReadState)
                  || (activeTab==='candidates' && (!isVerifiedReadState(datasetReadStates.jobOpenings)
                    || datasetReadStates.jobOpenings.revalidating
                    || !datasets.jobOpenings.items.some(row=>row.status==='APPROVED')))}
                className="rounded-lg bg-blue-800 px-4 py-2.5 text-sm font-semibold text-white hover:bg-blue-900 disabled:opacity-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-blue-700"
                onClick={startSourceCommand}><Plus size={15} className="mr-1 inline-block" aria-hidden />{actionLabel}</button>}
            </div>
          </div>
          <nav className={styles.peopleNav} aria-label="People operating functions">
            {primaryPeopleModules.map(module => {
              const selected = activeTab === module.id;
              return <button type="button" key={module.id} onClick={() => changeTab(module.id)}
                aria-current={selected ? 'page' : undefined}
                className={selected ? styles.peopleNavActive : styles.peopleNavButton}>
                {module.title}
              </button>;
            })}
            {secondaryPeopleModules.length > 0 && <div style={{display:'flex',alignItems:'center',gap:6,flexWrap:'wrap'}}>
              <button type="button" aria-expanded={morePeopleModulesOpen}
                aria-controls="people-additional-functions"
                className={secondaryPeopleModules.some(module => module.id === activeTab)
                  ? styles.peopleNavActive : styles.peopleNavButton}
                onClick={() => setMorePeopleModulesOpen(open => !open)}>
                More functions {morePeopleModulesOpen ? '−' : '+'}
              </button>
              {morePeopleModulesOpen && <div id="people-additional-functions"
                style={{display:'flex',flexWrap:'wrap',gap:4}}>
                {secondaryPeopleModules.map(module => <button type="button" key={module.id}
                  onClick={() => changeTab(module.id)}
                  aria-current={activeTab === module.id ? 'page' : undefined}
                  className={activeTab === module.id ? styles.peopleNavActive : styles.peopleNavButton}>
                  {module.title}
                </button>)}
              </div>}
            </div>}
          </nav>
        </PageHeader>
        <div className={styles.peopleMain + " min-w-0 flex-1"} role="region" aria-label="People application content">
          {activeTab === 'overview' && (
            <div className={styles.overview} data-testid="people-lifecycle-overview">
              {overviewHasAuthorizedSource && (datasetReadStates.employees?.status === HR_READ_STATE.ACCESS_DENIED
                || snapshotReadState.status === HR_READ_STATE.ACCESS_DENIED) && (
                  <div className={styles.overviewAuthority} role="alert">
                    <strong>People source access denied for the current operating capacity</strong>
                    <p>Current HR records are withheld by Python EOS. The existing Founder designation does not create workforce-directory or employee-file permissions. Select an authorized HR capacity through the global session before retrying.</p>
                    <button type="button" onClick={() => changeTab('employees')}>Inspect workforce source</button>
                  </div>
                )}
              <section className={styles.overviewIntro} aria-labelledby="people-lifecycle-heading">
                <div className={styles.overviewLead}>
                  <div className={styles.overviewLeadLine}>
                    <h2 id="people-lifecycle-heading">{currentCapacity === 'tenant_hr_director' ? 'People decisions' : 'People at work'}</h2>
                    <p className={styles.tenantContext}>Employer · {tenantId}</p>
                  </div>
                  <p className={styles.overviewTagline}>{currentCapacity === 'tenant_hr_director'
                    ? 'Review what needs your decision. Follow source-backed workforce and hiring activity.'
                    : 'Follow the hire-to-exit workflow and act on verified People sources.'}</p>
                </div>
              </section>
              {!overviewHasAuthorizedSource && (
                <section className={styles.overviewRecovery} role="status" aria-label="People source admission">
                  <div className={styles.overviewRecoverySummary}>
                    <h3>{overviewSourcePending ? 'Verifying People sources…'
                      : overviewAuthRequired ? 'People authentication required'
                      : overviewAccessDenied ? 'People source access needs an authorized capacity'
                      : overviewSourceUnavailable ? 'People source verification unavailable'
                      : 'People sources are not yet verified'}</h3>
                    <p>{overviewSourcePending ? 'Checking the current session and independently governed People sources.'
                      : overviewAuthRequired ? 'Sign in with a current Global Principal session to verify employer data.'
                      : overviewAccessDenied ? `EOS rejected the current People reads. Active session: ${currentCapacity || 'unverified'}. HR Manager/Director assignments require a newly selected Global Principal operating session; Founder designation alone does not grant HR permission.`
                      : 'EOS could not verify the current source reads. Refresh to retry; unavailable is not an empty workforce.'}</p>
                  </div>
                  {tenantId === 'WILSYTENANT-4CD2FZ4O' && !overviewSourcePending
                    && !isHrOperatingCapacity && overviewAccessDenied && (
                    <div className="mt-3 flex flex-wrap items-center gap-3">
                      <button type="button" onClick={enterHrCapacity}
                        className="min-h-10 rounded-md bg-blue-800 px-4 text-sm font-semibold text-white hover:bg-blue-900">
                        Enter HR operating capacity
                      </button>
                      <span className="text-xs text-slate-600">
                        Reauthenticate, select a verified HR capacity, then complete MFA
                      </span>
                    </div>
                  )}
                  <div className={styles.overviewSourceChecks} aria-label="People source verification results">
                    {overviewSources.map(source => (
                      <button type="button" key={source.id} onClick={() => changeTab(source.id)}
                        className={styles.overviewSourceCheck}
                        aria-label={`Inspect ${source.label}: ${source.state?.status || 'not verified'}`}>
                        <strong>{source.label}</strong>
                        <span>{isVerifiedReadState(source.state) ? 'Verified'
                          : source.state?.status === HR_READ_STATE.ACCESS_DENIED ? 'Access denied'
                          : source.state?.status === HR_READ_STATE.AUTHENTICATION_REQUIRED ? 'Sign in'
                          : source.state?.status === HR_READ_STATE.SOURCE_UNAVAILABLE ? 'Unavailable'
                          : 'Verifying'}</span>
                        {source.state?.errorCode && <small>{source.state.errorCode}</small>}
                        <ArrowUpRight size={13} aria-hidden="true" />
                      </button>
                    ))}
                  </div>
                </section>
              )}
              {overviewHasAuthorizedSource && <React.Fragment>
              {currentCapacity === 'tenant_hr_director' && (() => {
                const verified=directorPlanQueue.status==='VERIFIED';
                const actionable=verified?directorPlanQueue.items.filter(plan=>plan.can_request_decision):[];
                const independentRequired=verified?directorPlanQueue.items.filter(plan=>!plan.can_request_decision):[];
                return <section className={styles.overviewDirectorAttention}
                  aria-label="Director interview decision source">
                  <div className={styles.overviewDirectorAttentionText}>
                    <strong>{verified
                      ? actionable.length>0
                        ? `Interview decisions you can make · ${actionable.length}`
                        : independentRequired.length>0
                          ? 'Interview approvals awaiting another principal'
                          : 'No interview decisions assigned in the verified page'
                      : directorPlanQueue.status==='DENIED'?'Interview decision source access denied'
                      : directorPlanQueue.status==='UNAVAILABLE'?'Interview decision source unavailable'
                      : 'Verifying interview decision authority'}</strong>
                    <span>{verified
                      ? independentRequired.length>0
                        ? `${independentRequired.length} submitted plan${independentRequired.length===1?' is':'s are'} blocked for this principal. Switching between HR Manager and HR Director does not establish an independent reviewer.`
                        : actionable.length>0
                          ? 'Review the submitted job assessment and record an independently authorized decision in EOS.'
                          : 'No submitted decisions appear in the current authorized page (up to 12). This is not an all-clear for other sources.'
                      : directorPlanQueue.status==='DENIED'
                        ? 'EOS withheld the decision queue for this capacity.'
                        : directorPlanQueue.status==='UNAVAILABLE'
                          ? 'The decision source could not be verified. No empty queue is inferred.'
                          : 'Checking submitted standards and same-principal eligibility against EOS.'}</span>
                  </div>
                  {verified && actionable.length>0 &&
                    <button type="button" className={styles.overviewDirectorReviewAction}
                      onClick={()=>{changeTab('candidates');navigate('/people/hiring?workspace=interviews&requisitionId='+encodeURIComponent(actionable[0].requisition_id)+'&planId='+encodeURIComponent(actionable[0].plan_id));}}>
                      Review eligible decision <ArrowUpRight size={15} aria-hidden/>
                    </button>}
                  {verified && directorPlanQueue.items.length>0 &&
                    <div className={styles.overviewDirectorPlanRows}>
                      {directorPlanQueue.items.map(plan=>
                        <button key={plan.plan_id} type="button"
                          className={styles.overviewDirectorPlanRow}
                          data-decision-eligible={plan.can_request_decision?'true':'false'}
                          onClick={()=>{changeTab('candidates');navigate('/people/hiring?workspace=interviews&requisitionId='+encodeURIComponent(plan.requisition_id)+'&planId='+encodeURIComponent(plan.plan_id));}}>
                          <span>
                            <strong>{plan.position_title}</strong>
                            <small>Revision {plan.revision} · {plan.can_request_decision
                              ? 'Your independent decision required'
                              : 'Submitted · You cannot approve a plan created by this principal'}</small>
                          </span>
                          <span className={styles.overviewDirectorPlanStatus}>
                            {plan.can_request_decision?'Review decision':'Inspect blocked plan'} <ArrowUpRight size={14} aria-hidden/>
                          </span>
                        </button>)}
                    </div>}
                </section>;
              })()}
              <div className={styles.overviewDecisionLayout}>
                <section className={styles.overviewSection} aria-labelledby="people-queue-heading" style={{minWidth:0}}>
                  <div className={styles.overviewSectionHead}>
                    <div><p className={styles.eyebrow} style={{textTransform:'none',letterSpacing:0,fontSize:12}}>Your source-backed work queue</p><h3 id="people-queue-heading">Next actions</h3></div>
                    <span>Current authorized source pages · Not complete history</span>
                  </div>
                  {(() => {
                    const items = [
                      ...(isVerifiedReadState(datasetReadStates.jobOpenings)
                        ? datasets.jobOpenings.items.filter(item => item.status === 'SUBMITTED').map(item => ({
                          key: 'requisition:' + item.id, title: 'Review requisition · ' + item.title,
                          detail: 'Department ' + item.department + ' · Pending independent decision',
                          source: 'jobOpenings', status: item.status, label: 'Inspect request',
                        })) : []),
                      ...(isVerifiedReadState(datasetReadStates.offers)
                        ? datasets.offers.items.filter(item => ['DRAFT', 'SUBMITTED', 'APPROVED'].includes(item.status)).map(item => ({
                          key: 'offer:' + item.offer_id, title: 'Employment offer · ' + item.offer_id,
                          detail: 'Independent reviewer and offer authority', source: 'offers', status: item.status, label: 'Open offer',
                        })) : []),
                      ...(isVerifiedReadState(datasetReadStates.candidates)
                        ? datasets.candidates.items.filter(item => (item.stage==='INTERVIEW' ? currentCapacity==='tenant_hr_manager' : ['REFERENCE_CHECK','SELECTED'].includes(item.stage))).map(item => ({
                          key: 'candidate:' + item.candidate_id,
                          title: item.stage === 'INTERVIEW'
                            ? 'Interview preparation · ' + (isVerifiedReadState(datasetReadStates.jobOpenings)
                              ? datasets.jobOpenings.items.find(role => role.id === item.requisition_id)?.title || 'Candidate'
                              : 'Candidate')
                            : 'Candidate · ' + item.candidate_id,
                          detail: item.stage === 'INTERVIEW'
                            ? 'Interview-stage candidate. Verify the approved role standard before scheduling; no interview or selection is inferred.'
                            : 'Review candidate evidence and independently governed selection before preparing an offer.',
                          source: 'candidates', status: item.stage,
                          label: item.stage === 'INTERVIEW' ? 'Open interview operations' : 'Open candidate',
                          destination: item.stage === 'INTERVIEW' ? 'interviews' : 'pipeline',
                          requisitionId: item.requisition_id,
                        })) : []),
                    ];
                    const visible = peopleQueueFilter === 'all' ? items : items.filter(item => item.source === peopleQueueFilter);
                    const filteredEmpty = peopleQueueFilter !== 'all';
                    const verifiedWorkSources = ['jobOpenings','offers','candidates'].every(key => isVerifiedReadState(datasetReadStates[key]));
                    return <React.Fragment>
                      <div role="group" aria-label="Filter authorized People decisions" style={{display:'flex',gap:6,flexWrap:'wrap',marginBottom:12}}>
                        {[
                          {id:'all',label:'All work'}, {id:'jobOpenings',label:'Headcount'},
                          {id:'offers',label:'Offers'}, {id:'candidates',label:'Hiring'},
                        ].map(filter => <button type="button" key={filter.id} aria-pressed={peopleQueueFilter === filter.id}
                          onClick={() => setPeopleQueueFilter(filter.id)}
                          style={{padding:'7px 11px',borderRadius:7,border:'1px solid #bacadd',fontSize:12,fontWeight:650,
                            background:peopleQueueFilter === filter.id ? '#173c70' : '#fff',
                            color:peopleQueueFilter === filter.id ? '#fff' : '#173c70'}}>
                          {filter.label}{filter.id === 'all' ? ` · ${items.length}` : ''}
                        </button>)}
                      </div>
                      {visible.length === 0 ? <div className={styles.queueEmpty} role="status" style={{padding:'20px 22px',borderStyle:'solid',background:'#fff',borderRadius:12}}>
                        <strong style={{display:'block',fontSize:15,color:'#183755',marginBottom:5}}>
                          {filteredEmpty ? 'No matching work in this source page'
                            : verifiedWorkSources ? 'No listed actions in the current pages'
                            : 'Some sources still need verification'}
                        </strong>
                        <p style={{fontSize:12,color:'#4b607a',lineHeight:1.55}}>
                          {filteredEmpty ? 'The selected source page has no matching actions. Clear the filter to inspect other work.'
                            : verifiedWorkSources ? 'No matching work was returned in the verified pages. Interview standards, scheduled sessions and independent approval queues have separate EOS sources; this result does not prove they are empty.'
                            : 'Some sources are not verified. Open a source to inspect its status before acting.'}
                        </p>
                        {filteredEmpty
                          ? <button type="button" onClick={() => setPeopleQueueFilter('all')}
                              style={{marginTop:12,border:'1px solid #a8bad2',borderRadius:7,padding:'8px 12px',background:'#fff',color:'#173c70',fontSize:12,fontWeight:700}}>Clear filter</button>
                          : <div style={{display:'flex',flexWrap:'wrap',gap:8,alignItems:'center',marginTop:13}}>
                              {isVerifiedReadState(datasetReadStates.jobOpenings) && <button type="button"
                                onClick={() => changeTab('jobOpenings')}
                                style={{border:'1px solid #173c70',borderRadius:7,padding:'9px 12px',background:'#173c70',color:'#fff',fontSize:12,fontWeight:750}}>Open Headcount requests <ArrowUpRight size={14} style={{display:'inline',verticalAlign:'middle'}} aria-hidden /></button>}
                              {isVerifiedReadState(datasetReadStates.candidates) && <button type="button" onClick={() => changeTab('candidates')}
                                style={{border:'1px solid #a8bad2',borderRadius:7,padding:'9px 12px',background:'#fff',color:'#173c70',fontSize:12,fontWeight:700}}>Hiring pipeline</button>}
                              {isVerifiedReadState(datasetReadStates.offers) && <button type="button" onClick={() => changeTab('offers')}
                                style={{border:'1px solid #a8bad2',borderRadius:7,padding:'9px 12px',background:'#fff',color:'#173c70',fontSize:12,fontWeight:700}}>Employment offers</button>}
                            </div>}
                      </div> : <div className={styles.peopleQueue} aria-live="polite">
                        {visible.map(item => <article key={item.key} className={styles.peopleQueueRow}>
                          <div style={{minWidth:0,flex:'1 1 230px'}}>
                            <strong>{item.title}</strong><p>{item.detail}</p>
                            <span className={workStatusClasses(item.status)} style={{display:'inline-block',marginTop:7}}>{item.status.replaceAll('_', ' ')}</span>
                          </div>
                          <div className={styles.peopleQueueActions}>
                            <button type="button" onClick={() => {
                              changeTab(item.source);
                              if (item.destination === 'interviews') navigate('/people/hiring?workspace=interviews&requisitionId='+encodeURIComponent(item.requisitionId));
                            }}>{item.label} <ArrowUpRight size={14} aria-hidden /></button>
                          </div>
                        </article>)}
                      </div>}
                      <p style={{fontSize:11,color:'#536781',marginTop:10}}>
                        Showing verified work pages, not full history or all interview approval queues.
                        {overviewSources.some(source => isVerifiedReadState(source.state) && source.state.verifiedAt)
                          ? ' Last browser verification: ' + new Date(Math.max(...overviewSources.filter(source => isVerifiedReadState(source.state) && source.state.verifiedAt).map(source => Date.parse(source.state.verifiedAt)).filter(Number.isFinite))).toLocaleString()
                          : ' No completed source verification timestamp.'}
                      </p>
                    </React.Fragment>;
                  })()}
                </section>

              </div>
              <section className={styles.overviewSection} aria-labelledby="people-brief-heading">
                <div className={styles.overviewSectionHead}>
                  <div><p className={styles.eyebrow} style={{textTransform:'none',letterSpacing:0,fontSize:12}}>Workforce snapshot</p><h3 id="people-brief-heading">People lifecycle at a glance</h3></div>
                  <span>Select a measure to open its source</span>
                </div>
                <div className={styles.peopleKpiGrid} style={{gridTemplateColumns:'repeat(auto-fit,minmax(min(100%,225px),1fr))',gap:0,border:'1px solid #cbd7e6',borderRadius:12,overflow:'hidden',background:'#fff'}}>
                  {[
                    { title: 'Active workforce', state: snapshotReadState, total: snapshot.summary?.employee?.total, action: 'employees', note: 'Employee authority', empty: 'No active employees yet' },
                    { title: 'Hiring candidates', state: datasetReadStates.candidates, total: datasets.candidates.total, action: 'candidates', note: 'Candidate pipeline', empty: 'No candidates yet' },
                    { title: 'Employment offers', state: datasetReadStates.offers, total: datasets.offers.total, action: 'offers', note: 'Offer governance', empty: 'No offers yet' },
                    { title: 'Headcount requests', state: datasetReadStates.jobOpenings, total: datasets.jobOpenings.total, action: 'jobOpenings', note: 'Position request authority', empty: 'Ready to plan a position' },
                  ].map(metric => {
                    const verified = isVerifiedReadState(metric.state);
                    const empty = verified && metric.total === 0;
                    return <button key={metric.title} type="button" className={styles.peopleKpi}
                      onClick={() => changeTab(metric.action)}
                      aria-label={`${metric.title}: ${verified ? metric.total : 'not currently verified'}. Open ${metric.note}`}
                      style={{minHeight:96,outlineOffset:-3,border:'none',borderRight:'1px solid #e1e8f1',borderRadius:0,background:'transparent',boxShadow:'none',padding:'16px 18px',transition:'background 150ms ease'}}>
                      <span style={{color:'#243e60'}}>{metric.title}</span>
                      <strong style={{color:'#112f53'}}>{verified ? metric.total : '—'}</strong>
                      <small style={{color:'#4b607a',fontSize:12,lineHeight:1.45,textTransform:'none',letterSpacing:0,fontWeight:500}}>
                        {empty ? metric.empty : verified ? metric.note
                          : metric.state?.status === HR_READ_STATE.ACCESS_DENIED ? 'Access denied · inspect source'
                          : metric.state?.status === HR_READ_STATE.SOURCE_UNAVAILABLE ? 'Source unavailable · inspect'
                          : 'Verification pending'}
                      </small>
                    </button>;
                  })}
                </div>
              </section>
              <div className={styles.overviewSourceDisclosure}>
                <button type="button" className={styles.overviewSourceToggle}
                  aria-expanded={overviewSourcesExpanded}
                  onClick={() => setOverviewSourcesExpanded(value => !value)}>
                  Source health · {overviewSources.filter(source=>isVerifiedReadState(source.state)).length} of {overviewSources.length} verified
                  <span>{overviewSourcesExpanded ? 'Hide details' : 'Inspect sources'}</span>
                </button>
                {overviewSourcesExpanded && <div className={styles.overviewSourceInner}>
                <aside className={styles.overviewSection} aria-label="Workforce source readiness" style={{minWidth:0}}>
                  <div className={styles.overviewSectionHead}>
                    <div><p className={styles.eyebrow} style={{textTransform:'none',letterSpacing:0,fontSize:12}}>Connected sources</p><h3>Lifecycle coverage</h3></div>
                    <span>{overviewSources.filter(source => isVerifiedReadState(source.state)).length} of {overviewSources.length} reads verified</span>
                  </div>
                  <div style={{display:'grid',gap:0,border:'1px solid #cbd7e6',borderRadius:12,overflow:'hidden',background:'#fff'}}>
                    {overviewSources.map((source, sourceIndex) => {
                      const verified = isVerifiedReadState(source.state);
                      const statusLabel = verified ? 'Ready'
                        : source.state?.status === HR_READ_STATE.ACCESS_DENIED ? 'Access denied'
                        : source.state?.status === HR_READ_STATE.SOURCE_UNAVAILABLE ? 'Unavailable'
                        : source.state?.status === HR_READ_STATE.AUTHENTICATION_REQUIRED ? 'Sign in'
                        : 'Verifying';
                      return <button key={source.id} type="button" onClick={() => changeTab(source.id)}
                        aria-label={`Open ${source.label} source: ${statusLabel}`}
                        style={{display:'grid',gridTemplateColumns:'minmax(0,1fr) auto',alignItems:'center',gap:12,
                          padding:'14px 16px',background:'#fff',border:0,borderBottom:sourceIndex < overviewSources.length - 1 ? '1px solid #e1e8f1' : 'none',borderRadius:0,color:'#173457',
                          textAlign:'left',width:'100%',outlineOffset:-3}}>
                        <span style={{display:'grid',gap:3,minWidth:0}}>
                          <strong style={{display:'block',fontSize:13,fontWeight:750,color:'#142b49',opacity:1}}>{source.label}</strong>
                          <span style={{display:'block',fontSize:12,lineHeight:1.4,color:'#50657e',opacity:1,textTransform:'none',letterSpacing:0,fontWeight:450}}>
                            {verified ? 'Current authorized read completed'
                              : source.state?.status === HR_READ_STATE.PENDING ? 'Checking connection'
                              : 'Open for details'}
                          </span>
                        </span>
                        <span style={{display:'flex',alignItems:'center',gap:8,fontSize:11,color:'#234467',whiteSpace:'nowrap'}}>
                          {statusLabel}<ArrowUpRight size={14} aria-hidden />
                        </span>
                      </button>;
                    })}
                  </div>
                  <div style={{marginTop:12,borderTop:'none',paddingTop:8}}>
                    <button type="button" aria-expanded={peopleVerificationHelpOpen} onClick={() => setPeopleVerificationHelpOpen(value => !value)}
                      style={{display:'inline-flex',gap:6,alignItems:'center',padding:'6px 0',background:'transparent',
                        border:0,color:'#173c70',fontWeight:750,fontSize:12,textDecoration:'underline',textUnderlineOffset:3}}>
                      {peopleVerificationHelpOpen ? 'Hide verification details' : 'How verification works'}
                    </button>
                    {peopleVerificationHelpOpen && <p style={{fontSize:12,color:'#425a76',lineHeight:1.65,marginTop:5}}>
                      A verified source read confirms only that Python EOS returned an authorized, tenant-scoped result to this session.
                      It does not certify approval, full historical coverage, employee admission or permission to act. Headcount,
                      hiring, offers and workforce have separate authorities. Onboarding, leave, payroll and exit remain outside
                      these four indicators until independent EOS reads are certified. Current browser verification times do not
                      represent the source event time.
                    </p>}
                  </div>
                </aside>
                </div>}
              </div>
              {['tenant_hr_manager','tenant_hr_director'].includes(currentCapacity) && tenantId && principalId &&
                <div className={styles.overviewDirectorCalendar}>
                  <button type="button" aria-expanded={directorCalendarExpanded}
                    aria-controls="director-interview-calendar-settings"
                    onClick={()=>setDirectorCalendarExpanded(value=>!value)}
                    className={styles.overviewDirectorCalendarToggle}>
                    <span>Interview calendar connections</span>
                    <span>{directorCalendarExpanded?'Hide connection settings':'Manage calendar connections'}</span>
                  </button>
                  {directorCalendarExpanded && <div id="director-interview-calendar-settings">
                    <HrCalendarConnectionEnrollment tenantId={tenantId} principalId={principalId}/>
                  </div>}
                </div>}

              </React.Fragment>}

            </div>
          )}
          {activeTab !== 'overview' && <React.Fragment>
          {(activeTab!=='offers' && (!isSourceConnected || shownState?.status === HR_READ_STATE.ACCESS_DENIED
            || shownState?.status === HR_READ_STATE.SOURCE_UNAVAILABLE))
            && <div data-tone={shownState?.status === HR_READ_STATE.ACCESS_DENIED ? 'denied' : 'unavailable'}
              role={shownState?.status === HR_READ_STATE.ACCESS_DENIED ? 'alert' : 'status'}
              className={styles.peopleNotice + ' mb-4 rounded-lg border px-4 py-3 text-sm '
                + (shownState?.status === HR_READ_STATE.ACCESS_DENIED
                  ? 'border-rose-200 bg-rose-50 text-rose-950'
                  : 'border-amber-200 bg-amber-50 text-amber-950')}>
              <strong className={styles.peopleNoticeTitle + " block"}>{!isSourceConnected ? 'People function not connected'
                : shownState?.status === HR_READ_STATE.ACCESS_DENIED ? getTabConfig(activeTab).label + ' access denied'
                : getTabConfig(activeTab).label + ' source unavailable'}</strong>
              <p className="mt-1">{!isSourceConnected
                ? 'This function has no certified EOS integration. No simulated records are displayed.'
                : shownState?.status === HR_READ_STATE.ACCESS_DENIED
                  ? 'EOS denied this ' + getTabConfig(activeTab).label + ' read for the selected employer and operating capacity. Contact your employer administrator about the independently assigned source permission.'
                  : 'EOS could not verify the ' + getTabConfig(activeTab).label + ' source. Records are withheld, not represented as empty.'}</p>
              {isSourceConnected && <div className="mt-2 flex flex-wrap items-center gap-3">
                <span className="text-xs font-semibold">Diagnostic: {shownState?.errorCode || 'HR_SOURCE_UNAVAILABLE'}</span>
                <button type="button" onClick={() => loadDashboard()} disabled={isRefreshing}
                  className="rounded-md border border-current px-3 py-1.5 text-xs font-semibold disabled:opacity-50">
                  {isRefreshing ? 'Rechecking source…' : 'Retry this source'}
                </button>
              </div>}
            </div>}
          {activeTab === 'employees' && <section className={styles.workforceSurface} aria-labelledby="workforce-directory-heading" data-testid="eos-workforce-directory">
            <div style={{display:'flex',gap:6,padding:'12px 20px 0',background:'#fff'}} role="group" aria-label="Workforce views">
              {[
                {id:'directory',label:'Directory'},
                {id:'organization',label:'Organization'},
              ].map(view => <button type="button" key={view.id}
                onClick={() => {openWorkforceSubview(view.id); setSelectedWorkforceEmployeeId(null);}}
                aria-pressed={workforceView === view.id}
                style={{padding:'8px 15px',fontSize:13,fontWeight:700,borderRadius:7,
                  border:'1px solid #b8c9dd',
                  background:workforceView === view.id ? '#173c70' : '#fff',
                  color:workforceView === view.id ? '#fff' : '#173c70'}}>
                {view.label}
              </button>)}
            </div>
            {workforceView === 'directory' && <React.Fragment>
            <div className={styles.workforceHeader}>
              <div className={styles.workforceHeading}>
                <h2 id="workforce-directory-heading">Workforce directory</h2>
                <p>Search people on this employer, then open a person to see their work details.</p>
                <p className={styles.workforceSummary} aria-live="polite">
                  {workforcePageReady
                    ? <><span className={styles.workforceCount}>{shownDataset.total.toLocaleString()}</span> {shownDataset.total === 1 ? 'person' : 'people'} · Page {currentPage} of {totalPages}</>
                    : shownState?.status === HR_READ_STATE.PENDING ? 'Checking the workforce source…'
                    : shownState?.status === HR_READ_STATE.ACCESS_DENIED ? 'Directory access denied'
                    : shownState?.status === HR_READ_STATE.SOURCE_UNAVAILABLE ? 'Workforce source unavailable'
                    : 'Workforce source not verified'}
                </p>
              </div>
              <div className={styles.workforceToolbar}>
                <label className={styles.workforceSearch}>
                  <Search size={17} aria-hidden="true" />
                  <input aria-label="Search workforce" type="search" value={workforceSearchDraft}
                    placeholder="Search name, employee ID, role or department"
                    maxLength={80} autoComplete="off"
                    onChange={event => setWorkforceSearchDraft(event.target.value)} />
                </label>
                {workforceSearchDraft && <button type="button" onClick={() => {
                  setWorkforceSearchDraft('');
                  setSearchTerm('');
                  setSelectedWorkforceEmployeeId(null);
                  setPageStates(previous => ({...previous, employees: {...previous.employees, offset: 0}}));
                }}>Clear</button>}
                <button type="button" disabled={isRefreshing || !workforcePageReady}
                  onClick={() => fetchTabData('employees', pageStates.employees, searchTerm)}>Refresh</button>
                <button type="button" disabled={isRefreshing || !workforcePageReady || activeDataset.offset === 0}
                  onClick={() => {setSelectedWorkforceEmployeeId(null); updatePageOffset(false);}} aria-label="Previous workforce page">Previous</button>
                <span className={styles.workforceSummary} aria-live="polite">{currentPage}/{totalPages}</span>
                <button type="button" disabled={isRefreshing || !workforcePageReady || !activeDataset.hasMore}
                  onClick={() => {setSelectedWorkforceEmployeeId(null); updatePageOffset(true);}} aria-label="Next workforce page">Next</button>
              </div>
            </div>
            {shownState?.revalidating && shownState?.status !== HR_READ_STATE.PENDING && <div className={styles.workforceEmpty} role="status">
              <div><strong>Updating workforce results</strong><p>The previous page is withheld while EOS verifies this query for the current employer.</p></div>
            </div>}
            {shownState?.status === HR_READ_STATE.PENDING && <div className={styles.workforceEmpty} role="status">
              <div><strong>Verifying the directory</strong><p>Employee details stay hidden until this tenant's EOS source returns a valid page.</p></div>
            </div>}
            {shownState?.status === HR_READ_STATE.SOURCE_UNAVAILABLE && <div className={styles.workforceEmpty} role="status">
              <div><strong>Directory temporarily unavailable</strong><p>EOS could not verify the current directory page. No employee data is represented as empty.</p></div>
              <button type="button" onClick={() => fetchTabData('employees', pageStates.employees, searchTerm)}>Retry directory</button>
            </div>}
            {shownState?.status === HR_READ_STATE.ACCESS_DENIED && <div className={styles.workforceEmpty} role="alert">
              <div><strong>Workforce access denied</strong><p>Choose an authorized People operating capacity. No directory records have been disclosed.</p></div>
            </div>}
            {workforcePageReady && shownDataset.items.length === 0 && <div className={styles.workforceEmpty} role="status">
              <div>
                <strong>{workforceSearchDraft.trim().length >= 2 ? 'No matching employees' : shownDataset.total === 0 ? 'No people yet' : 'No records on this page'}</strong>
                <p>{workforceSearchDraft.trim().length >= 2
                  ? 'The authorized source returned no records for this search. Clear your query to return to the full directory.'
                  : shownDataset.total === 0
                  ? 'Build your team by requesting headcount and starting a hiring pipeline. Employee invitations will become available only when admission is approved.'
                  : 'This page is empty although the source reports existing records. Return to the first page or refresh.'}</p>
              </div>
              {workforceSearchDraft.trim().length >= 2
                ? <button type="button" onClick={() => {setWorkforceSearchDraft('');
                  setSearchTerm('');setPageStates(previous => ({...previous,employees:{...previous.employees,offset:0}}));}}>Clear search</button>
                : shownDataset.total === 0
                ? <div style={{display:'flex',flexWrap:'wrap',gap:8,alignItems:'center'}}>
                    <button type="button" onClick={() => changeTab('jobOpenings')}>Request headcount <ArrowUpRight size={15} aria-hidden /></button>
                    <button type="button" onClick={() => changeTab('candidates')}>Hiring pipeline <ArrowUpRight size={15} aria-hidden /></button>
                    <button type="button" onClick={() => openWorkforceSubview('organization')}>View organization <ArrowUpRight size={15} aria-hidden /></button>
                  </div>
                : <button type="button" onClick={() => setPageStates(previous => ({...previous,employees:{...previous.employees,offset:0}}))}>First page</button>}
            </div>}
            {workforcePageReady && shownDataset.items.length > 0 && <div className={styles.workforceTableRegion} role="region" aria-label="Verified workforce directory results" tabIndex={0}>
              <table className={styles.workforceTable}>
                <thead><tr><th scope="col">Employee</th><th scope="col">Role</th><th scope="col">Department</th><th scope="col">Reporting to</th><th scope="col">Status</th></tr></thead>
                <tbody>
                  {shownDataset.items.map(person => <tr key={person.employeeId}>
                    <td><button type="button" className={styles.workforcePerson} aria-expanded={selectedWorkforceEmployeeId === person.employeeId}
                      onClick={() => void inspectWorkforceEmployee(person.employeeId)}>
                      {person.name || 'Name unavailable'}<small>{person.employeeId}</small>
                    </button></td>
                    <td>{person.position || 'Not recorded'}</td>
                    <td>{person.department || 'Not assigned'}</td>
                    <td>{person.managerId || 'Not recorded'}</td>
                    <td><span className={workStatusClasses(person.status || 'UNKNOWN')}>{person.status ? person.status.replaceAll('_',' ') : 'Unverified'}</span></td>
                  </tr>)}
                </tbody>
              </table>
            </div>}
            {workforcePageReady && selectedWorkforceEmployeeId && <div className={styles.workforceDetails} role="region" aria-label="Employee directory preview">
                {workforceDetailStatus === 'PENDING' && <p role="status" className={styles.workforceSummary}>Verifying this employee's directory details with EOS…</p>}
                {workforceDetailStatus === 'DENIED' && <p role="alert" className={styles.workforceSummary}>EOS denied this employee detail read for the current session.</p>}
                {workforceDetailStatus === 'NOT_FOUND' && <p role="status" className={styles.workforceSummary}>This employee is not available in the current authorized directory.</p>}
                {workforceDetailStatus === 'UNAVAILABLE' && <p role="status" className={styles.workforceSummary}>Employee details could not be verified. No profile is displayed.</p>}
                {workforceDetailStatus === 'VERIFIED' && workforceDetail && (() => {
                  const selected = workforceDetail;
                  return <React.Fragment>
                <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',gap:12}}>
                  <div><h3>{selected.name || 'Name unavailable'}</h3><p className={styles.workforceSummary}>Directory preview · {selected.employeeId}</p></div>
                  <button type="button" onClick={() => setSelectedWorkforceEmployeeId(null)}>Close preview</button>
                </div>
                <dl>
                  <div><dt>Role</dt><dd>{selected.position || 'Not recorded'}</dd></div>
                  <div><dt>Department</dt><dd>{selected.department || 'Not assigned'}</dd></div>
                  <div><dt>Reporting to</dt><dd>{selected.managerId || 'Not recorded'}</dd></div>
                  <div><dt>Work email</dt><dd>{selected.email || 'Not recorded'}</dd></div>
                  <div><dt>Employment status</dt><dd>{selected.status || 'Not verified'}</dd></div>
                </dl>
                <p className={styles.workforceSummary} style={{marginTop:14}}>Directory-only preview. Protected employment files, personal identity and compensation require separate EOS authority.</p>
                  </React.Fragment>;
                })()}
              </div>}
            </React.Fragment>}
            {workforceView === 'organization' && <section aria-labelledby="workforce-organization-heading"
              style={{padding:'22px',borderTop:'1px solid #dbe5f0',background:'#fff',color:'#142b49'}}>
              <div style={{display:'flex',alignItems:'flex-start',justifyContent:'space-between',flexWrap:'wrap',gap:16,marginBottom:20}}>
                <div style={{display:'grid',gap:5}}>
                  <h2 id="workforce-organization-heading" style={{fontSize:22,fontWeight:750,color:'#102744',margin:0,scrollMarginTop:185}}>{organizationFormOpen ? 'New ' + (organizationKind === 'departments' ? 'department' : 'position') + ' draft' : 'Organization & positions'}</h2>
                  <p style={{fontSize:13,color:'#4c6078',margin:0}}>{organizationFormOpen ? 'Create an EOS proposal. Approval remains a separate independent action.' : organizationFocusedRecordId ? 'Verified record · choose the next authorized action below.' : 'Create and approve governed departments and positions before assigning people.'}</p>
                </div>
                {organizationFocusedRecordId && !organizationFormOpen && <button type="button" onClick={() => focusOrganizationRecord(null)}
                    style={{border:'1px solid #aabdd3',borderRadius:8,background:'#fff',color:'#173c70',fontSize:13,fontWeight:700,padding:'10px 13px',minHeight:40}}>View all organization work</button>}
                {organizationFormOpen
                  ? <button type="button" onClick={() => setOrganizationFormOpen(false)}
                      style={{border:'1px solid #aabdd3',borderRadius:8,background:'#fff',color:'#173c70',fontSize:12,fontWeight:700,padding:'10px 13px',minHeight:40}}>
                      Back to organization
                    </button>
                  : <button type="button" onClick={() => setWorkforceOrganizationRefresh(n => n + 1)}
                      style={{border:'1px solid #aabdd3',borderRadius:8,background:'#fff',color:'#173c70',fontSize:12,fontWeight:700,padding:'10px 13px',minHeight:40}}>
                      Refresh organization
                    </button>}
              </div>
              <section aria-labelledby={organizationFormOpen || organizationFocusedRecordId ? undefined : 'organization-registry-heading'} aria-label={organizationFormOpen ? 'Organization draft editor' : organizationFocusedRecordId ? 'Verified organization record and next action' : undefined} style={{border:'1px solid #d1deec',borderRadius:11,marginTop:0,overflow:'hidden'}}>
                  {!organizationFormOpen && <React.Fragment>
                  {!organizationFocusedRecordId && <div style={{display:'flex',alignItems:'center',justifyContent:'space-between',flexWrap:'wrap',gap:12,padding:'15px 17px',background:'#f8fafd',borderBottom:'1px solid #dbe5f0'}}>
                    <div>
                      <h3 id="organization-registry-heading" style={{fontSize:15,fontWeight:750,color:'#142f50'}}>Governed structure</h3>
                      <p style={{fontSize:12,color:'#526781',marginTop:4}}>Verified registry · {organizationVerifiedTotals.departments} departments · {organizationVerifiedTotals.positions} positions · {organizationVerifiedTotals.submitted} submitted for decision</p>
                    </div>
                    {workforceStructureStatus === 'VERIFIED' && <div style={{display:'flex',gap:8,flexWrap:'wrap'}}>
                      <button type="button" onClick={() => {setOrganizationKind('departments');setDepartmentCatalogSearch('');setDepartmentTemplate('');setOrganizationForm({record_id:'',name:'',parent_id:'',department_id:'',effective_from:'',capacity:'1'});setOrganizationFormOpen(true);beginOrganizationDraftUsage();setOrganizationCommandState({status:'IDLE',message:''});}}
                        style={{border:'1px solid #aabbd0',borderRadius:8,padding:'9px 12px',fontWeight:700,color:'#173c70',background:'#fff'}}>Create department</button>
                      <button type="button" onClick={() => {setOrganizationKind('positions');setPositionCatalogSearch('');setPositionCatalogSelection('');setPositionProductReference('ALL');setOrganizationForm({record_id:'',name:'',parent_id:'',department_id:'',effective_from:'',capacity:'1'});setOrganizationFormOpen(true);beginOrganizationDraftUsage();setOrganizationCommandState({status:'IDLE',message:''});}}
                        style={{border:'1px solid #aabbd0',borderRadius:8,padding:'9px 12px',fontWeight:700,color:'#173c70',background:'#fff'}}>Create position</button>
                    </div>}
                  </div>}
                  {workforceStructureStatus === 'PENDING' && <p role="status" style={{padding:17,color:'#4b607a'}}>Checking the approved structure register…</p>}
                  {workforceStructureStatus === 'DENIED' && <p role="alert" style={{padding:17,color:'#4b607a'}}>Access to the organization register is denied for this capacity.</p>}
                  {workforceStructureStatus === 'UNAVAILABLE' && <div role="status" style={{padding:17,display:'grid',gap:8,color:'#4b607a'}}><p>The organization register could not be verified. No approved structure is displayed.</p><p style={{fontSize:12}}>Source: /api/hr/workforce/structure · {workforceStructureFailureCode || 'UNVERIFIED'}. Verify the authenticated response in Network. The runtime returned this status; do not infer an empty register or bypass authorization.</p><button type="button" onClick={() => setWorkforceOrganizationRefresh(n => n + 1)} style={{justifySelf:'start',border:'1px solid #aabdd3',borderRadius:8,padding:'8px 12px',color:'#173c70'}}>Retry registry read</button></div>}

                  {workforceStructureStatus === 'VERIFIED' && workforceStructure && <div style={{padding:'15px 17px'}}>
                    {!organizationFormOpen && !organizationFocusedRecordId &&
                    <div role="search" aria-label="Filter authorized organization records" style={{display:'flex',gap:10,alignItems:'end',flexWrap:'wrap',paddingBottom:14}}>
                      <label style={{display:'grid',gap:5,flex:'1 1 260px',minWidth:190,fontSize:12,color:'#244560',fontWeight:700}}>
                        Find an organization record
                        <input type="search" aria-label="Find organization records" value={organizationRegistryQuery}
                          onChange={event=>setOrganizationRegistryQuery(event.target.value)}
                          placeholder="Search department, position, code or status"
                          style={{minHeight:42,padding:'9px 12px',border:'1px solid #9cb4d0',borderRadius:8,background:'#fff',color:'#102744'}}/>
                      </label>
                      <label style={{display:'grid',gap:5,fontSize:12,color:'#244560',fontWeight:700}}>
                        Show
                        <select aria-label="Organization record filter" value={organizationRegistryFilter}
                          onChange={event=>setOrganizationRegistryFilter(event.target.value)}
                          style={{minHeight:42,padding:'9px 12px',border:'1px solid #9cb4d0',borderRadius:8,background:'#fff',color:'#102744'}}>
                          <option value="ALL">All records</option>
                          <option value="DEPARTMENT">Departments</option>
                          <option value="POSITION">Positions</option>
                          <option value="AWAITING">Awaiting approval</option>
                        </select>
                      </label>
                      <button type="button" disabled={!organizationRegistryQuery && organizationRegistryFilter==='ALL'}
                        onClick={()=>{setOrganizationRegistryQuery('');setOrganizationRegistryFilter('ALL');}}
                        style={{minHeight:42,padding:'9px 13px',border:'1px solid #9cb4d0',borderRadius:8,color:'#173c70',background:'#fff',fontWeight:700}}>Clear filters</button>
                    </div>}
                    {organizationFocusedRecordId && !workforceStructure.items.some(item => item.record_id === organizationFocusedRecordId)
                      ? <p role="status" style={{fontSize:13,color:'#526781'}}>This record is not present in the latest verified registry. Return to all organization work to refresh.</p>
                      : workforceStructure.items.length === 0
                      ? <p style={{fontSize:13,color:'#526781'}}>No department or position proposals yet. Create a draft to begin the governed approval process.</p>
                      : !organizationFocusedRecordId && organizationVisibleRows.length === 0
                      ? <p role="status" style={{fontSize:13,color:'#526781'}}>No verified organization records match these filters. Clear filters to return to the current EOS register.</p>
                      : <div style={{display:'grid',gap:8}}>
                          {(organizationFocusedRecordId
                            ? workforceStructure.items.filter(item=>item.record_id===organizationFocusedRecordId)
                            : organizationVisibleRows).map(item => <div key={item.kind+':'+item.record_id}
                            style={{display:'flex',justifyContent:'space-between',alignItems:'center',gap:12,flexWrap:'wrap',border:'1px solid #dce6f1',borderRadius:8,padding:'12px 14px'}}>
                            <div>
                              <strong style={{fontSize:13,color:'#143454'}}>{item.name}</strong>
                              <p style={{fontSize:12,color:'#526781',marginTop:4}}>{item.kind === 'POSITION' ? 'Position' : 'Department'} · {item.record_id} · {item.status} · Revision {item.revision}</p>
                              {item.kind === 'POSITION' && <p style={{fontSize:12,color:'#526781'}}>Department {item.department_id} · Planned capacity {item.capacity}</p>}
                              {item.status === 'APPROVED' && item.kind === 'DEPARTMENT' &&
                                <p role="status" style={{fontSize:12,color:'#166534',marginTop:5}}>
                                  Approved department. Next: create an independently governed position under this department.
                                </p>}
                              {item.status === 'APPROVED' && item.kind === 'POSITION' &&
                                <p role="status" style={{fontSize:12,color:'#166534',marginTop:5}}>
                                  Approved position. Continue with a governed headcount request; candidate intake requires an approved requisition.
                                </p>}
                            </div>
                            <div style={{display:'flex',gap:7}}>
                              {!organizationFocusedRecordId && <button type="button"
                                onClick={() => focusOrganizationRecord(item.record_id)}
                                style={{border:'1px solid #aabbd0',borderRadius:8,padding:'8px 12px',background:'#fff',color:'#173c70',fontWeight:700}}>Open record</button>}
                              {item.status === 'APPROVED' && item.kind === 'DEPARTMENT' && <button type="button"
                                aria-label={`Create a position in ${item.name}`}
                                onClick={() => {
                                  setOrganizationKind('positions');
                                  setPositionCatalogSearch('');
                                  setPositionCatalogSelection('');
                                  setPositionProductReference('ALL');
                                  setOrganizationForm({
                                    record_id:'',name:'',parent_id:'',department_id:item.record_id,
                                    effective_from:'',capacity:'1',
                                  });
                                  setOrganizationCommandState({status:'IDLE',message:''});
                                  setOrganizationFormOpen(true);
                                  beginOrganizationDraftUsage();
                                }}
                                style={{border:'1px solid #173c70',borderRadius:8,padding:'9px 13px',background:'#173c70',color:'#fff',fontWeight:700}}>
                                Create position in department
                              </button>}
                              {item.status === 'APPROVED' && item.kind === 'POSITION' && <button type="button"
                                onClick={() => changeTab('jobOpenings')}
                                style={{border:'1px solid #173c70',borderRadius:8,padding:'9px 13px',background:'#173c70',color:'#fff',fontWeight:700}}>
                                Open headcount &amp; roles
                              </button>}
                              {item.status === 'APPROVED' && item.kind === 'POSITION' && <button type="button"
                                onClick={() => changeTab('candidates')}
                                style={{border:'1px solid #aabbd0',borderRadius:8,padding:'9px 12px',background:'#fff',color:'#173c70',fontWeight:700}}>
                                Go to hiring
                              </button>}
                              {item.status === 'DRAFT' && <button type="button" disabled={organizationCommandState.status === 'PENDING'} onClick={() => runOrganizationCommand('submit',item)}
                                style={{border:'1px solid #aabbd0',borderRadius:8,padding:'8px 12px',background:'#fff',color:'#173c70',fontWeight:700}}>Submit for approval</button>}
                              {item.status === 'SUBMITTED' && (!item.current_principal_is_maker || canonicalFounderDecisionEligible) && <button type="button"
                                disabled={organizationCommandState.status === 'PENDING'}
                                onClick={() => {setOrganizationReviewId(item.kind+':'+item.record_id);setOrganizationDecisionReason('');setFounderDecisionAcknowledged(false);setOrganizationCommandState({status:'IDLE',message:''});}}
                                style={{border:'1px solid #aabbd0',borderRadius:8,padding:'8px 12px',background:'#fff',color:'#173c70',fontWeight:700}}>{item.current_principal_is_maker ? 'Founder decision' : 'Review decision'}</button>}
                              {item.status === 'SUBMITTED' && item.current_principal_is_maker && !canonicalFounderDecisionEligible && <span style={{fontSize:13,color:'#304b69',fontWeight:600}}>Submitted · Reviewer decision pending</span>}
                            </div>
                          </div>)}
                        </div>}
                  </div>}
                  {workforceStructureStatus === 'VERIFIED' && organizationReviewId && (() => {
                    const entry = workforceStructure.items.find(item => item.kind+':'+item.record_id === organizationReviewId);
                    if (!entry || entry.status !== 'SUBMITTED' ||
                      (entry.current_principal_is_maker && !canonicalFounderDecisionEligible)) return null;
                    return <section aria-label={entry.current_principal_is_maker ? 'Governed Founder decision' : 'Organization independent review'} style={{padding:'15px 17px',borderTop:'1px solid #dce6f1',display:'grid',gap:11}}>
                      <strong style={{color:'#142f50',fontSize:14}}>Review {entry.name}</strong>
                      <style>{`
                        [data-wilsy-org-decision-reason="true"] {
                          color: #17324f !important;
                          -webkit-text-fill-color: #17324f !important;
                          text-transform: none !important;
                          letter-spacing: normal !important;
                          opacity: 1 !important;
                          text-shadow: none !important;
                        }
                      `}</style>
                      <label data-wilsy-org-decision-reason="true" style={{display:'grid',gap:5,fontSize:13,color:'#17324f',fontWeight:700,textTransform:'none',letterSpacing:'normal'}}>
                        Your decision reason
                        <textarea rows={3} minLength={5} maxLength={2000} required value={organizationDecisionReason}
                          onChange={event => setOrganizationDecisionReason(event.target.value)}
                          style={{padding:'10px 12px',border:'1px solid #aabbd0',borderRadius:8,color:'#142f50',background:'#fff',fontSize:13}}/>
                      </label>
                      {entry.current_principal_is_maker && canonicalFounderDecisionEligible &&
                        <label style={{display:'flex',gap:10,alignItems:'flex-start',fontSize:13,
                          fontWeight:600,color:'#142b49',lineHeight:1.5}}>
                          <input type="checkbox" checked={founderDecisionAcknowledged}
                            onChange={event => setFounderDecisionAcknowledged(event.target.checked)}/>
                          I acknowledge this is a WILSY founding Owner compensating approval, not an independent review. My reason and decision will be preserved in EOS evidence.
                        </label>}
                      <div style={{display:'flex',flexWrap:'wrap',gap:9}}>
                        <button type="button" disabled={organizationCommandState.status === 'PENDING' ||
                          (entry.current_principal_is_maker && (!founderDecisionAcknowledged ||
                            organizationDecisionReason.trim().length < 20))} onClick={() => void runOrganizationCommand('approve',entry)}
                          style={{padding:'9px 13px',borderRadius:8,background:'#173c70',color:'#fff',fontWeight:700}}>Approve proposal</button>
                        {!entry.current_principal_is_maker && <button type="button" disabled={organizationCommandState.status === 'PENDING'} onClick={() => void runOrganizationCommand('reject',entry)}
                          style={{padding:'9px 13px',borderRadius:8,border:'1px solid #aabbd0',color:'#173c70',fontWeight:700}}>Reject proposal</button>}
                        <button type="button" onClick={() => {setOrganizationReviewId(null);setOrganizationDecisionReason('');}}
                          style={{padding:'9px 13px',borderRadius:8,border:'1px solid #aabbd0',color:'#173c70'}}>Cancel</button>
                      </div>
                    </section>;
                  })()}
                  </React.Fragment>}
                  {workforceStructureStatus === 'VERIFIED' && organizationFormOpen && <form
                    className={styles.organizationDraftForm}
                    onSubmit={event => {event.preventDefault();void runOrganizationCommand('create');}}
                    aria-label="Organization draft form">
                    <div className={styles.organizationDraftHeading}>
                      <div>
                        <strong>New {organizationKind === 'departments' ? 'department' : 'position'} draft</strong>
                        <p>Save a proposal first. Submitting and independent approval are separate EOS actions.</p>
                      </div>
                      <span>Draft · not approved</span>
                    </div>
                    {organizationKind === 'departments' && <section className={styles.organizationGuidedPick} aria-label="Explore enterprise and WILSY product departments">
                      <div className={styles.organizationGuidedTitle}>
                        <strong>Find an enterprise department</strong>
                        <p>Search functions across operating sectors and the eight WILSY EOS products. Select a suggested name to prepare a draft. Nothing is created or entitled until separately admitted and approved by EOS.</p>
                      </div>
                      <div className={styles.organizationDraftGrid}>
                        <label>
                          <span>Operating sector</span>
                          <select aria-label="Browse department business sectors" value={departmentModel}
                            disabled={departmentProductReference!=='NONE' && departmentProductReference!=='ALL'}
                            onChange={event => {
                            departmentModelManuallyChosenRef.current = true;
                            setDepartmentModel(event.target.value);
                            setDepartmentTemplate('');
                          }}>
                            <option value="all">All sectors &amp; enterprise functions</option>
                            {ORGANIZATION_BUSINESS_MODELS.map(model =>
                              <option key={model.id} value={model.id}>{model.label}</option>)}
                          </select>
                        </label>
                        <label>
                          <span>WILSY product function reference</span>
                          <select aria-label="Browse WILSY product department references"
                            value={departmentProductReference} onChange={event=>{
                              setDepartmentProductReference(event.target.value);
                              setDepartmentTemplate('');
                            }}>
                            <option value="NONE">Industry and enterprise functions only</option>
                            <option value="ALL">All eight EOS products + industry references</option>
                            {WILSY_ORGANIZATION_PRODUCT_REFERENCE.map(product=>
                              <option value={product.id} key={product.id}>{product.label} · {product.id}</option>)}
                          </select>
                        </label>
                        <label>
                          <span>Search department responsibilities</span>
                          <input type="search" aria-label="Search enterprise department references"
                            value={departmentCatalogSearch}
                            onChange={event=>{setDepartmentCatalogSearch(event.target.value);setDepartmentTemplate('');}}
                            placeholder="Search executive, finance, legal, healthcare, logistics…"/>
                        </label>
                        <label>
                          <span>Available department suggestions</span>
                          <select aria-label="Select a department reference" value={departmentTemplate}
                            onChange={event=>{
                              const name=event.target.value;
                              setDepartmentTemplate(name);
                              if(!name)return;
                              if(organizationDraftUsageRef.current)organizationDraftUsageRef.current.selectedTemplates+=1;
                              setOrganizationForm(previous=>({
                                ...previous,name,record_id:suggestDepartmentDraftCode(name,workforceStructure.items),
                                effective_from:previous.effective_from||(()=>{
                                  const today=new Date();
                                  return [today.getFullYear(),String(today.getMonth()+1).padStart(2,'0'),String(today.getDate()).padStart(2,'0')].join('-');
                                })(),
                              }));
                            }}>
                            <option value="">Select a department or enter a custom name</option>
                            {getDepartmentReferenceMatches({
                              modelId:departmentModel,productId:departmentProductReference,
                              query:departmentCatalogSearch,limit:200,
                            },workforceStructure.items).map(item=>
                              <option value={item.name} key={item.name}>
                                {item.name} · {item.sources[0]}
                              </option>)}
                          </select>
                        </label>
                      </div>
                      {departmentCatalogSearch.trim() &&
                        getDepartmentReferenceMatches({
                          modelId:departmentModel,productId:departmentProductReference,
                          query:departmentCatalogSearch,limit:1,
                        },workforceStructure.items).length===0 &&
                        <p role="status" className={styles.organizationCatalogNotice}>No reference matches this scope. Try All sectors or enter a custom department below. Existing EOS company departments are not re-offered.</p>}
                      <p className={styles.organizationCatalogNotice}>
                        Reference version {ORGANIZATION_CATALOG_VERSION}. WILSY product names and operating-sector suggestions describe optional organizational functions, not your tenant's active subscriptions, entitlements, workforce or approved company structure. Selecting a specific product scopes these references to its functions and temporarily disables the industry selector. Draft identifiers are not reserved until EOS accepts them.
                        One mixed-activity company may create multiple departments; each remains a separate EOS proposal, submission and independent decision.
                      </p>
                    </section>}
                    {organizationKind === 'positions' && <section className={styles.organizationGuidedPick} aria-label="Search a position title reference">
                      <div className={styles.organizationGuidedTitle}>
                        <strong>Find the job title first</strong>
                        <p>Search a reusable WILSY reference title, then confirm your approved department and effective date. Selecting a title fills the draft name and suggests an available code; EOS alone approves the position.</p>
                      </div>
                      <div className={styles.organizationDraftGrid}>
                        <label>
                          <span>WILSY product responsibility reference</span>
                          <select aria-label="Browse WILSY product position titles" value={positionProductReference}
                            onChange={event=>{setPositionProductReference(event.target.value);setPositionCatalogSelection('');}}>
                            <option value="ALL">All WILSY product roles and corporate offices</option>
                            {WILSY_PRODUCT_POSITION_REFERENCES.map(item=>
                              <option key={item.id} value={item.id}>{WILSY_ORGANIZATION_PRODUCT_REFERENCE.find(p=>p.id===item.id)?.label||item.id}</option>)}
                          </select>
                        </label>
                        <label>
                          <span>Search job title references</span>
                          <input type="search" value={positionCatalogSearch}
                            onChange={event=>{
                              const query=event.target.value;
                              const exact=getExactPositionReferenceMatch(query,[
                                ...getProductPositionReferenceTitles(positionProductReference),
                                ...(positionProductReference==='ALL'?ROLE_OPTIONS:[]),
                              ]);
                              setPositionCatalogSearch(query);
                              setPositionCatalogSelection(exact?.title||'');
                              if(!exact)return;
                              setOrganizationForm(previous=>{
                                // A reference lookup must not overwrite user-authored draft values.
                                const autoName=(!previous.name.trim() ||
                                  previous.name===positionCatalogSelection || previous.name===exact.title) &&
                                  !organizationDraftUsageRef.current?.modifiedFields.has('name');
                                if(!autoName)return previous;
                                const priorCode=positionCatalogSelection
                                  ? suggestPositionDraftCode(positionCatalogSelection,workforceStructure.items):'';
                                const autoCode=!previous.record_id || previous.record_id===priorCode;
                                return {...previous,name:exact.title,
                                  record_id:autoCode
                                    ? suggestPositionDraftCode(exact.title,workforceStructure.items)
                                    : previous.record_id,
                                  effective_from:previous.effective_from||(()=>{
                                    const now=new Date();
                                    return [now.getFullYear(),String(now.getMonth()+1).padStart(2,'0'),
                                      String(now.getDate()).padStart(2,'0')].join('-');
                                  })(),
                                };
                              });
                            }}
                            placeholder="Search CEO, CFO, HR Director, Architect, Mechanic…"
                            aria-label="Search job title references"/>
                        </label>
                        <label>
                          <span>Matching job titles</span>
                          <select value={positionCatalogSelection} aria-label="Select a position title reference"
                            onChange={event=>{
                              const title=event.target.value;
                              setPositionCatalogSelection(title);
                              if (!title) return;
                              const selected=getPositionReferenceSuggestions(title,[...ROLE_OPTIONS,...getProductPositionReferenceTitles(positionProductReference)],40)
                                .find(item=>item.title===title);
                              if (!selected) {setPositionCatalogSelection('');return;}
                              if (organizationDraftUsageRef.current) organizationDraftUsageRef.current.selectedTemplates+=1;
                              setOrganizationForm(previous=>({
                                ...previous,name:title,
                                record_id:suggestPositionDraftCode(title,workforceStructure.items),
                                effective_from:previous.effective_from||(()=>{
                                  const today=new Date();
                                  return [today.getFullYear(),String(today.getMonth()+1).padStart(2,'0'),String(today.getDate()).padStart(2,'0')].join('-');
                                })(),
                              }));
                            }}>
                            <option value="">Choose a matching title or use your own below</option>
                            {getPositionReferenceSuggestions(positionCatalogSearch,[...getProductPositionReferenceTitles(positionProductReference),...(positionProductReference==='ALL'?ROLE_OPTIONS:[])],30).map(item=>
                              <option value={item.title} key={item.title}>{item.title}{item.classification==='CORPORATE_OFFICE_REFERENCE'?' · corporate office':''}</option>)}
                          </select>
                        </label>
                        {positionCatalogSelection && organizationForm.name===positionCatalogSelection &&
                          <p role="status" className={styles.organizationCatalogNotice}>Exact title matched and selected. Review the proposed position fields before saving the draft.</p>}
                        {positionCatalogSearch.trim() && !getPositionReferenceSuggestions(positionCatalogSearch,[...getProductPositionReferenceTitles(positionProductReference),...(positionProductReference==='ALL'?ROLE_OPTIONS:[])],30).length &&
                          <div role="status" className={styles.organizationCatalogNotice}>
                            <p>No matching reference title in this catalogue. You can use your searched title as a draft; EOS independently validates the position when you save it.</p>
                            <button type="button" disabled={positionCatalogSearch.trim().length>180}
                              onClick={()=>{
                                const title=positionCatalogSearch.trim();
                                if(!title || title.length>180)return;
                                setPositionCatalogSelection('');
                                setOrganizationForm(previous=>({
                                  ...previous,name:title,
                                  record_id:suggestPositionDraftCode(title,workforceStructure.items),
                                }));
                              }}>Use “{positionCatalogSearch.trim()}” as draft title</button>
                          </div>}
                      </div>
                      <p className={styles.organizationCatalogNotice}>
                        Version {POSITION_REFERENCE_VERSION}. Role and product references are optional functional vocabulary, not certified occupational classifications, subscribed products, approved job profiles or appointments.
                        Founder/shareholder status, corporate offices, employment assignments and WILSY OS IAM capacities are separate records and authorities.
                      </p>
                    </section>}
                    <div className={styles.organizationDraftGrid}>
                      <label>
                        <span>Name</span>
                        <input required maxLength={180} value={organizationForm.name}
                          placeholder={organizationKind === 'departments' ? 'Enter your department name' : 'Enter the position title'}
                          onChange={event => {trackOrganizationDraftField('name');if(organizationKind==='positions')setPositionCatalogSelection('');setOrganizationForm(prev => ({...prev,name:event.target.value}));}}/>
                      </label>
                      <div className={styles.organizationCodeField}>
                        <div className={styles.organizationCodeLabelRow}>
                          <label htmlFor="wilsy-organization-record-code">Unique code</label>
                          <details className={styles.organizationCodeHelp}>
                            <summary aria-label="Why does a department need a unique code?" title="About this code">?</summary>
                            <p>Codes identify records in EOS. You can edit this suggestion; EOS checks availability when you save the draft.</p>
                          </details>
                        </div>
                        <div className={styles.organizationCodeInput}>
                          <input id="wilsy-organization-record-code" required maxLength={120} pattern="[A-Za-z0-9][A-Za-z0-9_.:\-]*"
                            value={organizationForm.record_id} placeholder={organizationKind === 'departments' ? 'e.g. DEP-OPERATIONS' : 'e.g. POS-OPERATIONS-LEAD'}
                            onChange={event => {trackOrganizationDraftField('record_id');setOrganizationForm(prev => ({...prev,record_id:event.target.value}));}}/>
                          <button type="button" onClick={() => {
                            const slug = organizationForm.name.normalize('NFKD').replace(/[^A-Za-z0-9]+/g, '-').replace(/^-+|-+$/g, '').toUpperCase().slice(0,105);
                            if (slug) setOrganizationForm(prev => ({...prev,record_id:organizationKind === 'positions'
                              ? suggestPositionDraftCode(organizationForm.name,workforceStructure.items)
                              : suggestDepartmentDraftCode(organizationForm.name,workforceStructure.items)}));
                          }} disabled={!organizationForm.name.trim()}>Suggest code</button>
                        </div>
                      </div>
                      {organizationKind === 'positions' && <>
                        <label>
                          <span>Approved department code</span>
                          <select required value={organizationForm.department_id}
                            onChange={event => setOrganizationForm(prev => ({...prev,department_id:event.target.value}))}>
                            <option value="">Select an approved department</option>
                            {workforceStructure.items.filter(unit => unit.kind === 'DEPARTMENT' && unit.status === 'APPROVED').map(unit =>
                              <option key={unit.record_id} value={unit.record_id}>{unit.name} · {unit.record_id}</option>)}
                          </select>
                          {!workforceStructure.items.some(unit => unit.kind === 'DEPARTMENT' && unit.status === 'APPROVED') &&
                            <small role="status">Approve a department before creating a position. No unapproved records are offered.</small>}
                        </label>
                        <label>
                          <span>Planned capacity</span>
                          <input type="number" required min="1" max="500" step="1" value={organizationForm.capacity}
                            onChange={event => setOrganizationForm(prev => ({...prev,capacity:event.target.value}))}/>
                        </label>
                      </>}
                      <div className={styles.organizationCodeField}>
                        <label htmlFor="wilsy-organization-parent-code">Parent code (optional)</label>
                        <select id="wilsy-organization-parent-code" value={organizationForm.parent_id}
                          onChange={event => {trackOrganizationDraftField('parent_id');setOrganizationForm(prev => ({...prev,parent_id:event.target.value}));}}>
                          <option value="">Top level · no parent</option>
                          {workforceStructure.items.filter(unit =>
                            unit.status === 'APPROVED' &&
                            unit.kind === (organizationKind === 'departments' ? 'DEPARTMENT' : 'POSITION') &&
                            unit.record_id !== organizationForm.record_id
                          ).map(unit => <option key={unit.record_id} value={unit.record_id}>{unit.name} · {unit.record_id}</option>)}
                        </select>
                        <small>Only approved, same-tenant {organizationKind === 'departments' ? 'departments' : 'positions'} from EOS are selectable.</small>
                      </div>
                      <label>
                        <span>Effective from (YYYY-MM-DD)</span>
                        <input type="date" required value={organizationForm.effective_from}
                          onChange={event => {trackOrganizationDraftField('effective_from');setOrganizationForm(prev => ({...prev,effective_from:event.target.value}));}}/>
                      </label>
                    </div>
                    <div className={styles.organizationDraftActions}>
                      <button type="submit" disabled={organizationCommandState.status === 'PENDING' ||
                        (organizationKind === 'positions' && !workforceStructure.items.some(unit => unit.kind === 'DEPARTMENT' && unit.status === 'APPROVED'))}>Save draft</button>
                      <button type="button" onClick={() => setOrganizationFormOpen(false)}>Cancel</button>
                    </div>
                  </form>}
                  {!!organizationCommandState.message && <div role="status" aria-live="polite"
                    style={{margin:'10px 17px 15px',padding:'12px 14px',borderRadius:8,
                      border:'1px solid ' + (organizationCommandState.status === 'VERIFIED' ? '#a8d1c1' : '#e3b9b4'),
                      background:organizationCommandState.status === 'VERIFIED' ? '#f0f8f4' : '#fff5f3',
                      color:organizationCommandState.status === 'VERIFIED' ? '#174c3c' : '#82382f'}}>
                    <strong style={{display:'block',fontSize:14,lineHeight:1.5}}>
                      {organizationCommandState.status === 'VERIFIED' ? 'EOS record verified' : 'Action not completed'}
                    </strong>
                    <p style={{fontSize:13,lineHeight:1.6,margin:'4px 0 0',color:'inherit'}}>
                      {organizationCommandState.message}
                    </p>
                  </div>}
                </section>
              {!organizationFormOpen && !organizationFocusedRecordId && workforceStructureStatus === 'VERIFIED' && workforceStructure &&
                <section aria-label="Additional Organization governance" style={{marginTop:12,border:'1px solid #d1deec',borderRadius:9,overflow:'hidden'}}>
                  <button type="button" aria-expanded={organizationGovernanceOpen}
                    onClick={() => setOrganizationGovernanceOpen(open => !open)}
                    style={{width:'100%',minHeight:44,textAlign:'left',padding:'10px 15px',
                      background:'#f4f7fb',color:'#173c70',fontSize:13,fontWeight:700,
                      border:0,cursor:'pointer'}}>
                    {organizationGovernanceOpen ? '▾' : '▸'} Governance and supporting evidence
                  </button>
                  {organizationGovernanceOpen && <div style={{padding:'0 14px 14px'}}>
                    <BusinessActivityContextWorkspace tenantId={tenantId} scopeKey={tenantScopeKey}
                      founderDecisionEligible={canonicalFounderDecisionEligible}
                      onApproved={ids => {
                        setApprovedBusinessActivityIds(ids);
                        if (!departmentModelManuallyChosenRef.current && ids.length) setDepartmentModel(ids[0]);
                      }}/>
                    <OrganizationLifecycleWorkspace tenantId={tenantId} scopeKey={tenantScopeKey}
                      structure={workforceStructure}
                      onUpdated={() => setWorkforceOrganizationRefresh(value => value + 1)}/>
                    <OrganizationAssignmentWorkspace tenantId={tenantId} scopeKey={tenantScopeKey}
                      structure={workforceStructure}/>
                  </div>}
                </section>}

              {!organizationFormOpen && !organizationFocusedRecordId && <section aria-label="Observed workforce and headcount planning" style={{marginTop:14,border:'1px solid #dbe5f0',borderRadius:10,overflow:'hidden'}}>
                <button type="button" aria-expanded={supportingOrganizationOpen} onClick={() => setSupportingOrganizationOpen(open => !open)} style={{width:'100%',textAlign:'left',cursor:'pointer',padding:'12px 15px',fontSize:13,fontWeight:700,color:'#173c70',background:'#f8fafd'}}>{supportingOrganizationOpen ? '▾' : '▸'} Observed workforce and headcount planning <span style={{fontSize:12,fontWeight:400,color:'#526781'}}>· Separate source records</span></button>
                {supportingOrganizationOpen && <div style={{padding:'14px 15px'}}>
              {workforceOrganizationState === 'PENDING' && <p role="status" style={{padding:16,color:'#4b607a'}}>Checking your organization…</p>}
              {workforceOrganizationState === 'DENIED' && <p role="alert" style={{padding:16,color:'#4b607a'}}>Organization information is not available to this operating capacity.</p>}
              {workforceOrganizationState === 'UNAVAILABLE' && <div role="status" style={{display:'grid',gap:10,padding:16,border:'1px solid #d3deeb',borderRadius:10}}>
                <strong style={{color:'#142b49'}}>Organization is temporarily unavailable</strong>
                <p style={{fontSize:13,color:'#4b607a'}}>The current organization records could not be confirmed. Previous records are not shown as an empty organization.</p>
                <button type="button" onClick={() => setWorkforceOrganizationRefresh(n => n + 1)}
                  style={{justifySelf:'start',border:'1px solid #aabdd3',borderRadius:8,padding:'9px 13px',color:'#173c70',fontWeight:700}}>Try again</button>
              </div>}
              {workforceOrganizationState === 'VERIFIED' && workforceOrganization && <React.Fragment>
                <div aria-label="Current observed organization" style={{display:'flex',flexWrap:'wrap',gap:10,marginBottom:18}}>
                  {[
                    {label:'Departments with people',value:workforceOrganization.department_count},
                    {label:'Active employees',value:workforceOrganization.active_employees},
                    {label:'Without a department',value:workforceOrganization.unassigned_employees},
                  ].map(metric => <div key={metric.label} style={{display:'flex',alignItems:'baseline',gap:8,padding:'10px 13px',background:'#f5f8fc',border:'1px solid #dce5f0',borderRadius:9}}>
                    <span style={{fontSize:20,fontWeight:800,color:'#142f50',fontVariantNumeric:'tabular-nums'}}>{metric.value}</span>
                    <span style={{fontSize:12,color:'#405a78'}}>{metric.label}</span>
                  </div>)}
                </div>
                <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(min(100%,410px),1fr))',gap:16,alignItems:'start'}}>
                  <section aria-labelledby="observed-departments-heading" style={{border:'1px solid #d1deec',borderRadius:11,overflow:'hidden',minWidth:0}}>
                    <div style={{padding:'15px 17px',borderBottom:'1px solid #dbe5f0',background:'#f8fafd'}}>
                      <h3 id="observed-departments-heading" style={{fontSize:15,fontWeight:750,color:'#142f50'}}>Departments</h3>
                      <p style={{fontSize:12,color:'#526781',marginTop:4}}>Shown from active employee assignments, not an approved department register.</p>
                    </div>
                    {workforceOrganization.departments.length === 0
                      ? <div style={{padding:'21px 17px',display:'grid',gap:8}} role="status">
                          <strong style={{fontSize:15,color:'#142f50'}}>No departments with people yet</strong>
                          <p style={{fontSize:13,color:'#4b607a',lineHeight:1.6}}>You can plan positions before hiring. Departments will appear here once authorized employee assignments exist.</p>
                        </div>
                      : workforceOrganization.departments.map((unit,i) => <div key={unit.name}
                          style={{display:'flex',gap:10,justifyContent:'space-between',alignItems:'center',padding:'13px 17px',borderBottom:i === workforceOrganization.departments.length-1 ? 'none' : '1px solid #e1e8f1'}}>
                          <div style={{minWidth:0}}>
                            <strong style={{fontSize:13,color:'#163551'}}>{unit.name}</strong>
                            <p style={{fontSize:12,color:'#526781',marginTop:3}}>{unit.active_employees} active {unit.active_employees === 1 ? 'person' : 'people'}</p>
                          </div>
                          <button type="button" onClick={() => {
                            openWorkforceSubview('directory');
                            setWorkforceSearchDraft(unit.name);
                            setSearchTerm(unit.name);
                            setPageStates(previous => ({...previous,employees:{...previous.employees,offset:0}}));
                          }} aria-label={'Search workforce in ' + unit.name + ', ' + unit.active_employees + ' active employees'}
                            style={{padding:'9px 12px',borderRadius:8,background:'#fff',color:'#173c70',border:'1px solid #afc2d8',fontSize:12,fontWeight:700,minHeight:40}}>View people</button>
                        </div>)}
                  </section>
                  <section aria-labelledby="position-planning-heading" style={{border:'1px solid #d1deec',borderRadius:11,overflow:'hidden',minWidth:0}}>
                    <div style={{padding:'15px 17px',borderBottom:'1px solid #dbe5f0',background:'#f8fafd'}}>
                      <h3 id="position-planning-heading" style={{fontSize:15,fontWeight:750,color:'#142f50'}}>Position planning</h3>
                      <p style={{fontSize:12,color:'#526781',marginTop:4}}>Existing requisitions and independent approval decisions.</p>
                    </div>
                    {isVerifiedReadState(datasetReadStates.jobOpenings) && !datasetReadStates.jobOpenings?.revalidating
                      ? <div style={{padding:'18px 17px',display:'grid',gap:13}}>
                          <div style={{display:'flex',justifyContent:'space-between',gap:12,alignItems:'baseline'}}>
                            <span style={{fontSize:13,color:'#405a78'}}>Headcount requests</span>
                            <strong style={{fontSize:21,color:'#142f50',fontVariantNumeric:'tabular-nums'}}>{datasets.jobOpenings.total}</strong>
                          </div>
                          <p style={{fontSize:12,color:'#526781'}}>Approved requests on the loaded page: {datasets.jobOpenings.items.filter(item => item.status === 'APPROVED').length}. This is not a total approved-position count.</p>
                          {datasets.jobOpenings.total === 0
                            ? <p style={{fontSize:13,lineHeight:1.6,color:'#4b607a'}}>No position requests yet. Begin with a role, department and business justification, then submit it for independent approval.</p>
                            : <div style={{display:'grid',gap:8}}>
                                {datasets.jobOpenings.items.slice(0,4).map(item => <div key={item.id}
                                  style={{display:'flex',justifyContent:'space-between',gap:12,flexWrap:'wrap',borderTop:'1px solid #e1e8f1',paddingTop:9}}>
                                  <span style={{fontSize:13,color:'#183551',fontWeight:650}}>{item.title || 'Untitled request'}</span>
                                  <span style={{fontSize:12,color:'#526781'}}>{item.status || 'Status unavailable'}</span>
                                </div>)}
                                {datasets.jobOpenings.hasMore && <span style={{fontSize:11,color:'#526781'}}>Additional requests are available in Headcount &amp; roles.</span>}
                              </div>}
                          <button type="button" onClick={() => changeTab('jobOpenings')}
                            style={{justifySelf:'start',padding:'10px 14px',minHeight:40,borderRadius:8,background:'#173c70',color:'#fff',fontSize:13,fontWeight:750}}>
                            {datasets.jobOpenings.total === 0 ? 'Request headcount' : 'Manage headcount requests'} <ArrowUpRight size={14} aria-hidden />
                          </button>
                        </div>
                      : <div style={{padding:'18px 17px',display:'grid',gap:10}}>
                          <p role="status" style={{fontSize:13,color:'#4b607a'}}>Headcount requests are not currently verified. No position count is inferred.</p>
                          <button type="button" onClick={() => changeTab('jobOpenings')}
                            style={{justifySelf:'start',padding:'9px 12px',border:'1px solid #afc2d8',borderRadius:8,color:'#173c70',fontSize:12,fontWeight:700}}>Inspect headcount source</button>
                        </div>}
                  </section>
                </div>
                <p style={{fontSize:12,color:'#526781',lineHeight:1.5,marginTop:13}}>Observed staff assignments, requested headcount and approved organizational records are separate authorities. Drafts do not create hires or approve budget.</p>
              </React.Fragment>}
                </div>}
              </section>}
            </section>}
          </section>}
          {activeTab === 'candidates' && <section
            aria-labelledby={hiringView==='interviews' && hiringSchedulerCandidate?.scopeKey===tenantScopeKey
              ? undefined : 'people-hiring-heading'}
            aria-label={hiringView==='interviews' && hiringSchedulerCandidate?.scopeKey===tenantScopeKey
              ? 'Candidate interview workspace' : undefined}
            style={{background:'#fff',border:'1px solid #ccd9e8',borderRadius:12,overflow:'hidden',color:'#183451'}}>
            {!(hiringView==='interviews' && hiringSchedulerCandidate?.scopeKey===tenantScopeKey) &&
            <div style={{padding:'10px 14px',display:'flex',alignItems:'center',justifyContent:'space-between',gap:9,flexWrap:'wrap',borderBottom:'1px solid #dce7f3',background:'linear-gradient(90deg,#edf4ff,#fff 65%)'}}>
              <div style={{flex:'1 1 200px',minWidth:185}}>
                <h2 id="people-hiring-heading" style={{color:'#102744',WebkitTextFillColor:'#102744',fontSize:19,lineHeight:1.2,fontWeight:800}}>{hiringView==='interviews'?'Interviews':'Hiring'}</h2>
                <p style={{marginTop:2,fontSize:12,color:'#405a76'}}>{hiringView==='interviews'?'Schedule interviews and make decisions.':'Review applicants and take the next action.'}</p>
              </div>
              <nav aria-label="Hiring workspaces" style={{display:'flex',alignItems:'center',gap:5,flexWrap:'wrap'}}>
                {[{label:'Applicants',view:'pipeline'},{label:'Interviews',view:'interviews'}].map(entry=>
                  <button type="button" key={entry.view} aria-current={hiringView===entry.view?'page':undefined}
                    onClick={()=>navigate(entry.view==='pipeline'?'/people/hiring':'/people/hiring?workspace=interviews')}
                    style={{minHeight:36,padding:'6px 10px',borderRadius:7,border:'1px solid '+(hiringView===entry.view?'#173c70':'#a9bed5'),background:hiringView===entry.view?'#173c70':'#fff',color:hiringView===entry.view?'#fff':'#173c70',WebkitTextFillColor:hiringView===entry.view?'#fff':'#173c70',fontSize:12,fontWeight:750}}>{entry.label}</button>)}
                <button type="button" onClick={()=>changeTab('offers')} style={{minHeight:36,padding:'6px 10px',borderRadius:7,border:'1px solid #b0c5db',background:'#fff',color:'#173c70',fontSize:12,fontWeight:700}}>Offers</button>
                <button type="button" onClick={()=>changeTab('jobOpenings')} style={{minHeight:36,padding:'6px 10px',borderRadius:7,border:'1px solid #b0c5db',background:'#fff',color:'#173c70',fontSize:12,fontWeight:700}}>Positions</button>
                {currentCapacity==='tenant_hr_director'&&authenticatedTenantId==='WILSYTENANT-4CD2FZ4O'&&<button type="button" onClick={()=>navigate('/people/corporate-review')}
                  style={{minHeight:36,padding:'6px 10px',borderRadius:7,border:'1px solid #b0c5db',background:'#fff',color:'#173c70',fontSize:12,fontWeight:700}}>CIPC reviews</button>}
                {hiringView!=='interviews'&&currentCapacity!=='tenant_hr_director'&&<button type="button" disabled={!hiringHasApprovedRequisition||!canPrepareHiringCandidate}
                  title={!canPrepareHiringCandidate?'HR Manager capacity required':!hiringHasApprovedRequisition?'Approved requisition required':'Add a candidate'}
                  onClick={()=>beginHiringCommand('candidateCreate')}
                  style={{minHeight:36,padding:'6px 11px',borderRadius:7,border:'1px solid #14694c',background:'#12664b',color:'#fff',WebkitTextFillColor:'#fff',fontSize:12,fontWeight:750,opacity:hiringHasApprovedRequisition&&canPrepareHiringCandidate?1:0.55}}>+ Add candidate</button>}
              </nav>
            </div>}
            {currentCapacity==='tenant_hr_director' && !(hiringSchedulerCandidate?.scopeKey===tenantScopeKey) &&
              !(directorPlanQueue.status==='VERIFIED' && directorPlanQueue.items.length===0 && !directorPlanQueue.hasMore) &&
              <section className="wilsyDirectorDecisionQueue" aria-label="Interview approval decisions" style={{background:"#fff",color:"#173451",display:'grid',gap:8,margin:'10px 14px',padding:'10px 12px',border:'1px solid #ccd9e8',borderRadius:8}}>
                <div style={{display:'flex',alignItems:'center',justifyContent:'space-between',gap:8,flexWrap:'wrap'}}>
                  <h3 className="wilsyDirectorDecisionLabel" style={{fontSize:14,margin:0,color:'#173451',WebkitTextFillColor:'#173451'}}>Interview approval decisions</h3>
                  <button type="button" disabled={directorPlanQueue.status==='PENDING'} onClick={()=>setDirectorQueueRefresh(v=>v+1)} style={{minHeight:32,padding:'5px 10px',fontSize:13,border:'1px solid #a9bed5',borderRadius:6,color:'#173c70',background:'#fff'}}>Refresh decisions</button>
                </div>
                {directorPlanQueue.status==='VERIFIED' ? <>
                  {directorPlanQueue.items.length===0 && <span style={{fontSize:12,color:'#405a76'}}>No submitted interview plans in the current authorized page.</span>}
                  {directorPlanQueue.items.map(plan=><div key={plan.plan_id} style={{display:'flex',alignItems:'center',justifyContent:'space-between',flexWrap:'wrap',gap:8,borderTop:'1px solid #dce5ef',paddingTop:8}}>
                    <div style={{display:'grid',gap:3}}>
                      <strong className="wilsyDirectorDecisionLabel" style={{fontSize:13,color:'#173451',WebkitTextFillColor:'#173451'}}>{plan.position_title}</strong>
                      <span data-wilsy-status-family={plan.can_request_decision?'attention':'danger'} style={{fontSize:12,color:plan.can_request_decision?'#92400e':'#991b1b',WebkitTextFillColor:plan.can_request_decision?'#92400e':'#991b1b'}}>{plan.can_request_decision?'Independent review required':'Independent reviewer required · Self-approval prohibited'}</span>
                    </div>
                    <button type="button" className={plan.can_request_decision?'wilsyInterviewQueuePrimary':undefined} style={{minHeight:32,padding:'5px 10px',fontSize:13,border:'1px solid #a9bed5',borderRadius:6,background:plan.can_request_decision?'#173c70':'#fff',color:plan.can_request_decision?'#fff':'#173c70'}}
                      onClick={()=>{setHiringSchedulerCandidate(null);navigate('/people/hiring?workspace=interviews&requisitionId='+encodeURIComponent(plan.requisition_id)+'&planId='+encodeURIComponent(plan.plan_id));}}>{plan.can_request_decision?'Review assessment plan':'View submitted plan'}</button>
                  </div>)}
                  {directorPlanQueue.hasMore&&<span style={{fontSize:12,color:'#92400e'}}>Additional decisions exist beyond this authorized page.</span>}
                </> : <span role={['DENIED','UNAVAILABLE'].includes(directorPlanQueue.status)?'alert':'status'} style={{fontSize:12,color:['DENIED','UNAVAILABLE'].includes(directorPlanQueue.status)?'#991b1b':'#1e40af'}}>{directorPlanQueue.status==='DENIED'?'Interview decision source access denied':directorPlanQueue.status==='UNAVAILABLE'?'Interview decision source unavailable':'Checking interview approval decisions…'}</span>}
              </section>}
            {hiringView==='interviews' && hiringRequisitionsVerified &&
              !(hiringSchedulerCandidate?.scopeKey===tenantScopeKey) &&
              <details key={'interview-standards:'+location.search}
                open={new URLSearchParams(location.search).get('standards')==='1'
                  || Boolean(new URLSearchParams(location.search).get('planId'))}
                data-testid="interview-standards-disclosure"
                style={{margin:'10px 14px',border:'1px solid #ccd9e8',
                  borderRadius:9,background:'#f8fbff',padding:'10px 14px'}}>
                <summary style={{cursor:'pointer',color:'#173451',fontSize:13,
                  fontWeight:750,WebkitTextFillColor:'#173451'}}>
                  Interview standards and approval records
                </summary>
                <HrInterviewPlanWorkbench tenantId={tenantId} scopeKey={tenantScopeKey}
                  principalId={principalId} capacity={currentCapacity}
                  onDecisionVerified={handleInterviewDecisionVerified}
                  approvedRoles={hiringApprovedRoles}
                  focusedRequisitionId={hiringSchedulerCandidate?.scopeKey===tenantScopeKey
                    ? hiringLoadedCandidates.find(row=>row.candidate_id===hiringSchedulerCandidate.candidateId
                      &&row.stage==='INTERVIEW')?.requisition_id||null : null}/>
              </details>
            }
            {shownState?.status === HR_READ_STATE.PENDING && <p role="status" style={{padding:22,color:'#455e79'}}>Checking the current hiring pipeline…</p>}
            {shownState?.status === HR_READ_STATE.SOURCE_UNAVAILABLE && <p role="status" style={{padding:22,color:'#455e79'}}>The hiring pipeline is temporarily unavailable. Refresh to try again.</p>}
            {shownState?.status === HR_READ_STATE.ACCESS_DENIED && <p role="alert" style={{padding:22,color:'#455e79'}}>This capacity cannot access the hiring pipeline.</p>}
            {isVerifiedReadState(shownState) && !shownState?.revalidating && shownDataset.total === 0 && <div style={{padding:'27px 24px',display:'grid',gap:13}}>
              <div>
                <h3 data-testid="people-hiring-empty-heading" className={styles.hiringEmptyHeading} style={{fontSize:17,fontWeight:750,color:'#142d4b',WebkitTextFillColor:'#142d4b'}}>{hiringView==='interviews'?'No interviews ready to schedule':'No candidates yet'}</h3>
                <p style={{color:'#4b607a',fontSize:13,marginTop:6,lineHeight:1.6}}>{hiringView==='interviews'?'No authorized candidate exists on this page. Admit a real candidate against an approved role, complete screening with evidence, then return here to schedule an interview.':'Start with approved headcount, then create your first candidate. Each application follows its own review and evidence process.'}</p>
              </div>
              <div style={{display:'flex',gap:9,flexWrap:'wrap'}}>
                <button type="button" onClick={() => changeTab('jobOpenings')}
                  style={{background:'#173c70',color:'#fff',padding:'10px 15px',borderRadius:8,fontSize:13,fontWeight:700}}>Request headcount</button>
                <button type="button"
                  onClick={() => beginHiringCommand('candidateCreate')}
                  disabled={!hiringHasApprovedRequisition || !canPrepareHiringCandidate}
                  title={!canPrepareHiringCandidate?'Candidate intake requires an authorized HR Manager capacity':!hiringHasApprovedRequisition?'An approved recruiting role must be loaded first':'Add candidate to an approved role'}
                  style={{border:'1px solid #afc2d8',padding:'10px 15px',borderRadius:8,fontSize:13,fontWeight:700,color:'#173c70'}}>
                  Add candidate
                </button>
                <button type="button" onClick={() => changeTab('offers')}
                  style={{border:'1px solid #afc2d8',padding:'10px 15px',borderRadius:8,fontSize:13,fontWeight:700,color:'#173c70'}}>View offers</button>
              </div>
              {!canPrepareHiringCandidate && <p role="status" style={{fontSize:13,fontWeight:650,color:'#86540d'}}>Candidate intake requires HR Manager capacity. Your HR Director capacity remains available for reviews and decisions.</p>}
              {canPrepareHiringCandidate && !hiringHasApprovedRequisition && <p style={{fontSize:13,color:'#405975'}}>An approved recruiting role must be loaded first. Open Headcount &amp; roles to find an approved requisition before adding candidates.</p>}
            </div>}
            {hiringSchedulerCandidate && hiringSchedulerCandidate.scopeKey===tenantScopeKey &&
              isVerifiedReadState(shownState) && !shownState?.revalidating && shownDataset.total > 0 &&
              (() => {
                const candidate=hiringLoadedCandidates.find(row=>
                  row.candidate_id===hiringSchedulerCandidate.candidateId && row.stage==='INTERVIEW');
                if (!candidate) return <div role="status" style={{padding:18,color:'#173451'}}>
                  Interview candidate is no longer on the current authorized page.
                  <button type="button" onClick={()=>setHiringSchedulerCandidate(null)}
                    style={{marginLeft:12,padding:'8px 12px',border:'1px solid #9aafd0',background:'#fff',color:'#173c70',borderRadius:8}}>Return to applicants</button>
                </div>;
                const approvedRole=hiringApprovedRoles.find(role=>role.id===candidate.requisition_id);
                return <section ref={hiringSchedulerSurfaceRef} tabIndex={-1} role="region"
                  aria-label="Focused interview scheduling" data-testid="focused-interview-scheduler"
                  style={{padding:'7px 10px 12px',display:'grid',gap:7,
                    background:'#f8faff',scrollMarginTop:110,outline:'none'}}>
                  <div data-testid="focused-interview-compact-header"
                    style={{display:'flex',alignItems:'center',justifyContent:'space-between',
                      flexWrap:'wrap',gap:8,padding:'3px 2px 7px',borderBottom:'1px solid #dbe2f0'}}>
                    <h3 style={{fontSize:16,lineHeight:1.3,color:'#173451',
                      WebkitTextFillColor:'#173451',fontWeight:800,margin:0}}>
                      {approvedRole?.title||'Candidate'} · Interview
                    </h3>
                    <button type="button" onClick={()=>setHiringSchedulerCandidate(null)}
                      style={{minHeight:34,padding:'5px 10px',border:'1px solid #a9bbd3',
                        background:'#fff',borderRadius:8,color:'#173c70',WebkitTextFillColor:'#173c70',
                        fontSize:12,fontWeight:750}}>Back to applicants</button>
                  </div>
                  <HrInterviewOperationsWorkspace
                    key={'focus:'+tenantScopeKey+':'+candidate.candidate_id}
                    tenantId={tenantId} principalId={principalId}
                    scopeKey={tenantScopeKey} candidate={candidate}
                    reviewerName={resolveOperatorName(authUser)}
                    onOpenWorkforce={()=>navigate('/people/workforce')}
                    onRecordScorecard={()=>beginHiringCommand('candidateScorecard',candidate)}
                    onOpenStandards={()=>{
                      setHiringSchedulerCandidate(null);
                      navigate('/people/hiring?workspace=interviews&requisitionId='+encodeURIComponent(candidate.requisition_id)+'&standards=1');
                    }}
                  />
                </section>;
              })()}
            {(!hiringSchedulerCandidate || hiringSchedulerCandidate.scopeKey!==tenantScopeKey) &&
              isVerifiedReadState(shownState) && !shownState?.revalidating && shownDataset.total > 0 && <div style={{padding:'9px 13px',display:'grid',gap:7}}>
              <div style={{display:'flex',alignItems:'center',justifyContent:'space-between',gap:8,flexWrap:'wrap'}}>
                <strong style={{fontSize:13,color:'#173451',WebkitTextFillColor:'#173451'}}>Applicant queue</strong>
                <span role="status" style={{fontSize:12,color:'#405a76',WebkitTextFillColor:'#405a76'}}>{hiringVisibleCandidates.length} shown{shownDataset.hasMore?' · More applicants available':''}</span>
              </div>
              {hiringView==='pipeline' && <div role="group" aria-label="Application work queues" style={{display:'flex',gap:7,flexWrap:'wrap'}}>
                {[
                  {id:'ALL',label:'All',count:hiringLoadedCandidates.length,ink:'#173c70',fill:'#eaf2ff'},
                  {id:'ACTIVE',label:'Needs action',count:['APPLIED','SCREENING','INTERVIEW','REFERENCE_CHECK'].reduce((n,stage)=>n+(hiringLocalStageCounts[stage]||0),0),ink:'#92400e',fill:'#fff2d9'},
                  {id:'INTERVIEW',label:'Interview stage',count:hiringLocalStageCounts.INTERVIEW||0,ink:'#6b21a8',fill:'#f3e8ff'},
                  {id:'SELECTED',label:'Selected',count:hiringLocalStageCounts.SELECTED||0,ink:'#166534',fill:'#e4f8e9'},
                ].map(queue => <button key={queue.id} type="button" aria-pressed={hiringWorkFilter===queue.id}
                  onClick={()=>{setHiringWorkFilter(queue.id);setHiringFocusedCandidate(null);}}
                  className="focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700"
                  style={{padding:'5px 10px',minHeight:34,borderRadius:18,border:'1px solid '+queue.ink+'55',
                    background:hiringWorkFilter===queue.id?queue.ink:queue.fill,
                    color:hiringWorkFilter===queue.id?'#fff':queue.ink,
                    WebkitTextFillColor:hiringWorkFilter===queue.id?'#fff':queue.ink,fontSize:12,fontWeight:750}}>
                  {queue.label} · {queue.count}
                </button>)}
              </div>}
              {(hiringView!=='interviews'||shownDataset.total>5||Boolean(hiringCandidateSearch.trim())) && <div style={{display:'grid',gap:7}}>
              <div role="search" aria-label="Filter candidate pipeline" style={{display:'flex',gap:10,flexWrap:'wrap',alignItems:'end'}}>
                <label style={{display:'grid',gap:5,flex:'1 1 250px',color:'#183451',WebkitTextFillColor:'#183451',fontWeight:750,fontSize:13,letterSpacing:0,textTransform:'none'}}>
                  Search
                  <input aria-label="Find hiring applications" type="search"
                    value={hiringCandidateSearch} onChange={event=>setHiringCandidateSearch(event.target.value)}
                    placeholder="Search by job, department or stage"
                    style={{minHeight:44,padding:'9px 12px',color:'#173451',WebkitTextFillColor:'#173451',border:'1px solid #829ebd',borderRadius:8,background:'#fff',fontSize:14,letterSpacing:0}}/>
                </label>
                {hiringView==='pipeline'&&<label style={{display:'grid',gap:5,color:'#183451',WebkitTextFillColor:'#183451',fontWeight:750,fontSize:13,letterSpacing:0,textTransform:'none'}}>
                  Stage
                  <select aria-label="Filter candidate stage" value={hiringStageFilter}
                    onChange={event=>setHiringStageFilter(event.target.value)}
                    style={{minHeight:44,padding:'9px 12px',color:'#173451',WebkitTextFillColor:'#173451',border:'1px solid #829ebd',borderRadius:8,background:'#fff',fontSize:14,letterSpacing:0}}>
                    <option value="ALL">{hiringView==='interviews'?'Interview-stage candidates':'All stages'}</option>
                    {['APPLIED','SCREENING','INTERVIEW','REFERENCE_CHECK','SELECTED','DECLINED','WITHDRAWN'].map(stage=>
                      <option key={stage} value={stage}>{stage.replaceAll('_',' ')}</option>)}
                  </select>
                </label>}
                <button type="button" disabled={!hiringCandidateSearch&&(hiringView==='interviews'||hiringStageFilter==='ALL')&&hiringWorkFilter==='ALL'}
                  onClick={()=>{setHiringCandidateSearch('');setHiringStageFilter('ALL');setHiringWorkFilter('ALL');}}
                  style={{minHeight:44,padding:'9px 13px',border:'1px solid #829ebd',background:'#fff',color:'#173c70',WebkitTextFillColor:'#173c70',borderRadius:8,fontWeight:700,fontSize:13}}>Clear filters</button>
              </div>
              <button type="button" aria-expanded={hiringAdvancedOpen} aria-controls="hiring-advanced-search"
                onClick={()=>setHiringAdvancedOpen(previous=>!previous)}
                style={{justifySelf:'start',minHeight:32,padding:'5px 9px',color:'#173c70',
                  WebkitTextFillColor:'#173c70',background:'#fff',border:'1px solid #afc2d8',
                  borderRadius:8,fontSize:12,fontWeight:700}}>
                {hiringAdvancedOpen?'Hide reference search':'Advanced reference search'}
              </button>
              {hiringAdvancedOpen && <div id="hiring-advanced-search" style={{minWidth:0}}>
              <form aria-label="Search all authorized candidate references" onSubmit={event=>{
                event.preventDefault();
                const exact=hiringCandidateSearch.trim();
                if (!exact || exact.length>180 || /[\\u0000-\\u001f\\u007f]/.test(exact)) return;
                setHiringServerFilters({
                  candidate_id:hiringExactSearchType==='candidate_id'?exact:'',
                  requisition_id:hiringExactSearchType==='requisition_id'?exact:'',
                });
                setHiringCandidateSearch('');
                setHiringStageFilter('ALL');
                setHiringWorkFilter('ALL');
                setHiringFocusedCandidate(null);
                setPageStates(previous=>({...previous,candidates:{...previous.candidates,offset:0}}));
              }} style={{display:'flex',alignItems:'end',flexWrap:'wrap',gap:8,padding:'10px 12px',border:'1px solid #d4dfeb',borderRadius:8,background:'#f7faff'}}>
                <label style={{display:'grid',gap:4,color:'#183451',WebkitTextFillColor:'#183451',fontSize:12,fontWeight:750}}>
                  Search using
                  <select value={hiringExactSearchType} onChange={event=>setHiringExactSearchType(event.target.value)}
                    style={{minHeight:40,padding:'7px 10px',border:'1px solid #829ebd',borderRadius:7,background:'#fff',color:'#173451',WebkitTextFillColor:'#173451'}}>
                    <option value="candidate_id">Application ID</option>
                    <option value="requisition_id">Requisition ID</option>
                  </select>
                </label>
                <button type="submit" disabled={!hiringCandidateSearch.trim()||hiringCandidateSearch.trim().length>180}
                  style={{minHeight:40,padding:'8px 12px',background:'#173c70',color:'#fff',WebkitTextFillColor:'#fff',borderRadius:7,fontSize:12,fontWeight:750}}>
                  Find matching application
                </button>
                {(hiringServerFilters.candidate_id||hiringServerFilters.requisition_id) && <div role="status"
                  style={{display:'flex',gap:8,flexWrap:'wrap',alignItems:'center',minWidth:0}}>
                  <span style={{fontSize:12,fontWeight:700,color:'#173451',overflowWrap:'anywhere'}}>
                    Reference: {hiringServerFilters.candidate_id||hiringServerFilters.requisition_id}
                  </span>
                  <button type="button" onClick={()=>{
                    setHiringServerFilters({candidate_id:'',requisition_id:''});
                    setPageStates(previous=>({...previous,candidates:{...previous.candidates,offset:0}}));
                  }} style={{minHeight:40,padding:'8px 12px',border:'1px solid #829ebd',borderRadius:7,color:'#173c70',background:'#fff',fontSize:12,fontWeight:750}}>Clear server search</button>
                </div>}
                <p style={{flexBasis:'100%',fontSize:12,color:'#405a76',margin:0}}>
                  Reference search checks the applicant register. General search filters the currently loaded results.
                </p>
              </form>
              </div>}
              </div>}
              {hiringVisibleCandidates.length===0 && <div role="status" style={{padding:'18px',border:'1px solid #d4dfeb',borderRadius:9,display:'grid',gap:8}}>
                <strong style={{fontSize:14,color:'#173451'}}>No matching applications on this page</strong>
                <p style={{fontSize:13,color:'#526982'}}>This view searches the current authorized page. Adjust the filters or open another page; no candidate status has changed.</p>
                <button type="button" onClick={()=>{setHiringCandidateSearch('');setHiringStageFilter('ALL');setHiringWorkFilter('ALL');}}
                  style={{justifySelf:'start',minHeight:40,padding:'8px 12px',borderRadius:7,color:'#173c70',background:'#fff',border:'1px solid #9cb4d0',fontWeight:700}}>Show applications</button>
              </div>}
              {hiringVisibleCandidates.map(item => {
                const recruitingRole=hiringApprovedRoles.find(role=>role.id===item.requisition_id);
                const stagePresentation={
                  APPLIED:{label:'Applied',background:'#eaf2ff',ink:'#1e40af',next:'Begin screening'},
                  SCREENING:{label:'Screening',background:'#eef2ff',ink:'#3730a3',next:'Record screening outcome'},
                  INTERVIEW:{label:'Interview',background:'#f3e8ff',ink:'#6b21a8',next:'Open interview'},
                  REFERENCE_CHECK:{label:'Reference check',background:'#e0f2f1',ink:'#115e59',next:'Record reference outcome'},
                  SELECTED:{label:'Selected',background:'#dcfce7',ink:'#166534',next:'Prepare offer'},
                  DECLINED:{label:'Declined',background:'#fee2e2',ink:'#991b1b',next:null},
                  WITHDRAWN:{label:'Withdrawn',background:'#e2e8f0',ink:'#334155',next:null},
                }[item.stage]||{label:'Unverified stage',background:'#e2e8f0',ink:'#334155',next:null};
                const dossierOpen = hiringFocusedCandidate?.scopeKey === tenantScopeKey
                  && hiringFocusedCandidate?.candidateId === item.candidate_id;
                return <article data-hiring-candidate-row="true" key={item.candidate_id} aria-label={'Application '+item.candidate_id}
                  style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(min(100%,280px),1fr))',alignItems:'center',gap:7,
                    padding:'9px 12px',border:'1px solid #d4dfeb',borderLeft:'4px solid '+stagePresentation.ink,borderRadius:8,background:'#fff'}}>
                  <div style={{minWidth:0,display:'grid',gap:6}}>
                    <div style={{display:'flex',gap:10,alignItems:'center',flexWrap:'wrap'}}>
                      <strong style={{fontSize:15,color:'#143351',WebkitTextFillColor:'#143351',fontWeight:750}}>
                        {recruitingRole?.title || 'Applicant for an existing position'}
                      </strong>
                      <span style={{border:'1px solid '+stagePresentation.ink+'55',borderRadius:6,
                        background:stagePresentation.background,color:stagePresentation.ink,
                        WebkitTextFillColor:stagePresentation.ink,padding:'3px 8px',
                        fontSize:11,fontWeight:800}}>{stagePresentation.label}</span>
                    </div>
                    <div style={{display:'flex',gap:6,flexWrap:'wrap',fontSize:12,color:'#536982',lineHeight:1.5}}>
                      <span>{recruitingRole?.department ? recruitingRole.department.replace(/^DEP-/,'').replaceAll('-',' ').toLowerCase().replace(/\b\w/g,character=>character.toUpperCase()) : 'Role details unavailable'}</span>
                      {item.source && <><span aria-hidden="true">·</span><span>{item.source.replaceAll('_',' ').toLowerCase().replace(/\b\w/g,character=>character.toUpperCase())}</span></>}
                    </div>
                  </div>
                  <div style={{display:'flex',gap:8,flexWrap:'wrap',justifyContent:'flex-start',alignItems:'center'}}>
                    <button type="button" aria-expanded={dossierOpen} aria-controls={'hiring-dossier-'+item.candidate_id}
                      onClick={()=>setHiringFocusedCandidate(dossierOpen?null:{scopeKey:tenantScopeKey,candidateId:item.candidate_id})}
                      className="focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700"
                      style={{minHeight:40,padding:'8px 12px',border:'1px solid #a9bed5',borderRadius:8,
                        color:'#173c70',WebkitTextFillColor:'#173c70',background:dossierOpen?'#eaf2ff':'#fff',
                        fontSize:12,fontWeight:750}}>{dossierOpen?'Close details':'Open application'}</button>
                    {currentCapacity!=='tenant_hr_director' && ['APPLIED','SCREENING','INTERVIEW','REFERENCE_CHECK'].includes(item.stage) &&
                      <button type="button" disabled={hiringCommandState.status==='PENDING'}
                        onClick={()=>item.stage==='INTERVIEW'
                          ? (setHiringFocusedCandidate(null),setHiringSchedulerCandidate({scopeKey:tenantScopeKey,candidateId:item.candidate_id}),
                              navigate('/people/hiring?workspace=interviews&requisitionId='+encodeURIComponent(item.requisition_id)))
                          : beginHiringCommand('candidateTransition',item)}
                        className={item.stage==='INTERVIEW'?'wilsyInterviewQueuePrimary':undefined}
                        style={{minHeight:40,border:'1px solid #afc2d8',background:'#fff',
                          padding:'8px 12px',borderRadius:8,color:item.stage==='INTERVIEW'?'#fff':'#173c70',
                          WebkitTextFillColor:item.stage==='INTERVIEW'?'#fff':'#173c70',fontSize:12,fontWeight:750,
                          ...(item.stage==='INTERVIEW'?{background:'#173c70',borderColor:'#173c70',fontWeight:600}: {})}}>
                        {stagePresentation.next}
                      </button>}

                    {item.stage==='SELECTED' && <button type="button"
                      disabled={hiringCommandState.status==='PENDING'}
                      onClick={()=>beginHiringCommand('offerCreate',item)}
                      style={{minHeight:40,background:'#173c70',padding:'8px 12px',borderRadius:8,
                        color:'#fff',WebkitTextFillColor:'#fff',fontSize:12,fontWeight:750}}>
                      Prepare offer</button>}
                    {['DECLINED','WITHDRAWN'].includes(item.stage) &&
                      <span style={{color:'#526982',fontSize:12}}>No further stage action</span>}
                  </div>
                  {dossierOpen && <section id={'hiring-dossier-'+item.candidate_id}
                    aria-label={'Application details for '+item.candidate_id}
                    style={{gridColumn:'1 / -1',minWidth:0,display:'grid',gap:5,
                      borderTop:'1px solid #dce5ef',paddingTop:9}}>
                    <div style={{display:'flex',alignItems:'center',flexWrap:'wrap',gap:12,
                      fontSize:12,color:'#405a76',WebkitTextFillColor:'#405a76'}}>
                      <span><strong style={{color:'#173451'}}>Role:</strong> {recruitingRole?.title||'Not available'}</span>
                      <span><strong style={{color:'#173451'}}>Stage:</strong> {stagePresentation.label}</span>
                      {recruitingRole?.department && <span><strong style={{color:'#173451'}}>Department:</strong> {recruitingRole.department.replace(/^DEP-/,'').replaceAll('-',' ').toLowerCase().replace(/\b\w/g,character=>character.toUpperCase())}</span>}
                      <button type="button" aria-expanded={hiringAuditOpen===item.candidate_id}
                        onClick={()=>setHiringAuditOpen(previous=>previous===item.candidate_id?null:item.candidate_id)}
                        style={{minHeight:34,padding:'5px 9px',border:'1px solid #a9bed5',
                          borderRadius:7,background:'#fff',color:'#173c70',fontSize:12,fontWeight:700}}>
                        {hiringAuditOpen===item.candidate_id?'Hide audit':'Audit'}
                      </button>
                    </div>
                    {hiringAuditOpen===item.candidate_id && <dl style={{display:'flex',gap:14,flexWrap:'wrap',
                      fontSize:12,color:'#405a76',overflowWrap:'anywhere'}}>
                      <div><dt>Application reference</dt><dd>{item.candidate_id}</dd></div>
                      <div><dt>Requisition reference</dt><dd>{item.requisition_id}</dd></div>
                      <div><dt>Source revision</dt><dd>{item.revision??'Unavailable'}</dd></div>
                    </dl>}
                    <HrCandidateActivityTimeline tenantId={tenantId} scopeKey={tenantScopeKey} candidate={item}/>
                    {item.stage==='SELECTED' && <button type="button" onClick={()=>changeTab('offers')}
                      style={{justifySelf:'start',minHeight:36,padding:'6px 10px',borderRadius:7,
                        color:'#173c70',background:'#fff',border:'1px solid #a9bed5',fontSize:12,fontWeight:700}}>View offer workflow</button>}
                    {['DECLINED','WITHDRAWN'].includes(item.stage) &&
                      <span role="status" style={{fontSize:12,color:'#991b1b'}}>This application is closed.</span>}
                  </section>}
                  {dossierOpen && ['INTERVIEW','REFERENCE_CHECK'].includes(item.stage) && hiringCandidatesVerified && (
                    <HrInterviewDecisionWorkspace
                      key={'decision:' + tenantScopeKey + ':' + item.candidate_id}
                      tenantId={tenantId} principalId={principalId}
                      scopeKey={tenantScopeKey} candidate={item} capacity={currentCapacity}
                       onOpenScorecard={(interview)=>beginHiringCommand('candidateScorecard',item,interview)}
                      onOpenStageTransition={(candidate, approval)=>beginHiringCommand('candidateTransition',candidate,approval)}
                    />
                  )}
                </article>;
              })}
              {shownDataset.hasMore && <button type="button" onClick={() => {setHiringFocusedCandidate(null);updatePageOffset(true);}}
                style={{padding:'9px 12px',border:'1px solid #afc2d8',color:'#173c70',borderRadius:7,justifySelf:'start',fontWeight:700}}>Next candidates</button>}
              {shownDataset.offset > 0 && <button type="button" onClick={() => {setHiringFocusedCandidate(null);updatePageOffset(false);}}
                style={{padding:'9px 12px',border:'1px solid #afc2d8',color:'#173c70',borderRadius:7,justifySelf:'start',fontWeight:700}}>Previous candidates</button>}
            </div>}
          </section>}
          {activeTab === 'onboarding' && <HrOnboardingPreparationWorkspace tenantId={tenantId} scopeKey={tenantScopeKey} />}
          {activeTab !== 'employees' && activeTab !== 'candidates' && activeTab !== 'onboarding' && <section className="rounded-xl border border-slate-200 bg-white" aria-label={activeTab==='offers'?'Offer lifecycle actions':undefined} aria-labelledby="people-current-heading">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 p-4 sm:px-5">
              <div>
                <p className="text-xs font-semibold text-slate-600">People operations</p>
                <h2 id="people-current-heading" className="mt-1 text-lg font-bold !text-[#142b49]">
                  {activeTab==='offers'?'Create and manage employment offers':peopleModules.find(module => module.id === activeTab)?.title || 'People'}
                </h2>
                <p className="mt-1 text-xs text-slate-600">
                  {activeTab==='offers'?'Prepare, approve and track offers from verified selected applications.':isSourceConnected ? 'Current records for this employer' : 'This service is not yet available in People.'}
                </p>
              </div>
              {activeTab==='offers' && <div className="flex flex-wrap items-center gap-2">
                <button type="button" onClick={()=>{hrService.retryHiringOffersSource();void loadDashboard();}} disabled={isRefreshing}
                  className="min-h-10 rounded-lg border border-slate-300 bg-white px-3 text-xs font-bold text-blue-900 hover:bg-blue-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-blue-700 disabled:opacity-50">
                  {isRefreshing?'Checking sources…':'Refresh records'}
                </button>
                <button type="button" onClick={()=>changeTab('candidates')}
                  className="min-h-10 rounded-lg border border-blue-300 bg-white px-3 text-xs font-bold text-blue-900 hover:bg-blue-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-blue-700">Hiring pipeline</button>
              </div>}
              {isSourceConnected && activeTab!=='offers' && <div className="flex flex-wrap items-center gap-2">
                {activeTab === 'employees' && <label className={styles.peopleSearch + " flex items-center gap-2 rounded-lg border border-slate-300 px-3 py-2"}>
                  <Search size={16} aria-hidden />
                  <input aria-label="Search workforce" value={searchTerm} onChange={event => setSearchTerm(event.target.value)}
                    placeholder="Find a person" className={styles.peopleSearchInput + " min-w-0 border-0 bg-transparent text-sm outline-none"}/>
                </label>}
                <button type="button" className="rounded-lg border border-slate-300 px-3 py-2 text-xs font-semibold text-blue-800 disabled:opacity-50"
                  disabled={isRefreshing || activeDataset.offset === 0} onClick={() => updatePageOffset(false)}>Previous</button>
                <span className="text-xs text-slate-600">{currentPage}/{totalPages}</span>
                <button type="button" className="rounded-lg border border-slate-300 px-3 py-2 text-xs font-semibold text-blue-800 disabled:opacity-50"
                  disabled={isRefreshing || !activeDataset.hasMore} onClick={() => updatePageOffset(true)}>Next</button>
              </div>}
            </div>
            {activeTab==='offers' && <section className="border-b border-slate-200 bg-[#f8fafc] px-4 py-4 sm:px-5" aria-label="Offer workbench" data-testid="offer-workbench">
              <section aria-label="Offer lifecycle actions" data-testid="offer-lifecycle-guide" className="mb-4 rounded-xl border border-[#b8cbe0] bg-white px-4 py-3">
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <h4 className="text-sm font-bold text-[#102a43]">Offer progress</h4>
                    <p className="mt-1 text-xs leading-5 text-[#425a73]">Source-verified candidates move through preparation, independent approval and controlled delivery. Each step is separately authorized.</p>
                  </div>
                  {offerReadyCandidates.length===0&&<button type="button" onClick={()=>changeTab('candidates')}
                    className="min-h-10 rounded-lg border border-[#a8bad2] bg-white px-3 text-xs font-bold text-[#173c70]">Open candidate pipeline</button>}
                </div>
                <div className="mt-3 flex flex-wrap items-center gap-2 text-xs font-semibold" aria-label="Offer workflow status">
                  <span className={'rounded-md border px-2 py-1 '+(offerReadyCandidates.length>0?'border-emerald-300 bg-emerald-50 text-emerald-900':'border-amber-300 bg-amber-50 text-amber-950')}>1 · Selected candidate {offerReadyCandidates.length>0?'ready':'required'}</span>
                  <span className="text-[#64748b]" aria-hidden="true">→</span>
                  <span className={'rounded-md border px-2 py-1 '+(offersPageVerified&&offerStageCount('DRAFT')>0?'border-amber-300 bg-amber-50 text-amber-950':'border-slate-300 bg-slate-50 text-slate-700')}>2 · Drafts to submit {offersPageVerified?offerStageCount('DRAFT'):'—'}</span>
                  <span className="text-[#64748b]" aria-hidden="true">→</span>
                  <span className={'rounded-md border px-2 py-1 '+(offersPageVerified&&offerStageCount('SUBMITTED')>0?'border-amber-300 bg-amber-50 text-amber-950':'border-slate-300 bg-slate-50 text-slate-700')}>3 · Independent decision {offersPageVerified?offerStageCount('SUBMITTED'):'—'}</span>
                  <span className="text-[#64748b]" aria-hidden="true">→</span>
                  <span className={'rounded-md border px-2 py-1 '+(offersPageVerified&&offerStageCount('APPROVED')>0?'border-emerald-300 bg-emerald-50 text-emerald-900':'border-slate-300 bg-slate-50 text-slate-700')}>4 · Approved for governed delivery {offersPageVerified?offerStageCount('APPROVED'):'—'}</span>
                  <span className="text-[#64748b]" aria-hidden="true">→</span>
                  <span className="rounded-md border border-slate-300 bg-slate-50 px-2 py-1 text-slate-700">5 · Candidate acceptance and separate admission</span>
                </div>
                {offerCreationReady&&offerReadyCandidates.length===0&&<p role="status" className="mt-3 text-xs font-semibold text-[#92400e]">No offer can be drafted yet: there is no SELECTED candidate linked to an approved requisition on the authorized pages. Complete the interview, independent selection and candidate progression first.</p>}
              </section>


              <details className="rounded-xl border border-[#b8cbe0] bg-white shadow-sm" data-testid="offer-create-disclosure" open={!(offersPageVerified&&datasets.offers.total>0)}>
                <summary className="flex min-h-12 cursor-pointer items-center justify-between gap-3 px-4 py-3 text-sm font-bold text-[#173c70] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700">
                  <span>{offersPageVerified&&datasets.offers.total>0?'Prepare another offer':'Prepare an offer'}</span>
                  <span className="text-xs font-medium text-[#526982]">{offersPageVerified&&datasets.offers.total>0?'Optional · existing offers need attention first':'Start a governed draft'}</span>
                </summary>
                <section className="border-t border-[#e2e8f0] p-4" aria-label="Your next offer task" data-testid="offer-next-task">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div className="min-w-0 flex-1">
                    <p className="text-[11px] font-bold text-[#315a84]">Offer creation</p>
                    <h3 className="mt-1 text-base font-bold text-[#102a43]">1. Prepare an offer</h3>
                    <p className="mt-1 text-xs leading-5 text-[#425a73]">Select an approved candidate and role, then review the governed draft's compensation and terms.</p>
                  </div>
                  <button type="button" data-testid="offer-prepare-primary"
                    disabled={!offerCreationReady||!offerCreationSelection||!offerCreationRole||hiringCommandState.status==='PENDING'}
                    onClick={()=>beginVerifiedOffer(offerCreationSelection)}
                    className="min-h-11 rounded-lg bg-[#173c70] px-5 text-sm font-bold text-white hover:bg-[#102c55] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700 disabled:cursor-not-allowed disabled:bg-[#dbe5ef] disabled:text-[#334155]">
                    Prepare offer
                  </button>
                </div>
                <div className="mt-3 grid gap-3 md:grid-cols-2">
                  <label htmlFor="wilsy-offer-selected-candidate" className="grid gap-1 text-xs font-bold" style={{color:'#173c70',WebkitTextFillColor:'#173c70'}}>
                    <span className="text-xs font-bold normal-case tracking-normal" style={{color:'#173c70',WebkitTextFillColor:'#173c70'}}>Selected candidate</span>
                    <select id="wilsy-offer-selected-candidate" data-testid="offer-candidate-picker"
                      value={offerCreationSelection?.candidate_id||''}
                      disabled={!offerCreationReady||offerReadyCandidates.length===0}
                      onChange={event=>setOfferCreationCandidateId(event.target.value)}
                      className="min-h-11 w-full rounded-lg border border-[#a8bad2] bg-white px-3 text-sm font-semibold text-[#102a43] focus-visible:outline focus-visible:outline-2 focus-visible:outline-blue-700 disabled:bg-[#edf2f7] disabled:text-[#526982]" style={{color:'#102a43',WebkitTextFillColor:'#102a43',opacity:1}}>
                      <option value="">Choose a selected candidate</option>
                      {offerCreationReady&&offerReadyCandidates.map(candidate=>{
                        const role=hiringApprovedRoles.find(row=>row.id===candidate.requisition_id);
                        return <option key={candidate.candidate_id} value={candidate.candidate_id}>{role?.title||'Approved position'} · {candidate.candidate_id}</option>;
                      })}
                    </select>
                  </label>
                  <div className="rounded-lg border border-[#c8d7e8] bg-[#f3f7fc] px-3 py-2" aria-live="polite" data-testid="offer-approved-position">
                    <p className="text-xs font-bold normal-case tracking-normal" style={{color:'#173c70',WebkitTextFillColor:'#173c70'}}>Approved position</p>
                    <p className="mt-1 text-sm font-bold" style={{color:offerCreationRole?'#102a43':offerCreationFailed?'#9f1239':'#425a73',WebkitTextFillColor:offerCreationRole?'#102a43':offerCreationFailed?'#9f1239':'#425a73'}}>
                      {offerCreationRole?.title||(offerCreationFailed?'Position verification unavailable':'Choose a selected candidate')}
                    </p>
                    {offerCreationRole&&<p className="mt-1 break-all text-xs text-[#425a73]">Requisition {offerCreationRole.id} · Approved by EOS</p>}
                  </div>
                </div>
                {!offerCreationReady
                  ? <div role={offerCreationFailed?'alert':'status'} data-testid="offer-source-status" data-tone={offerCreationFailed?'unavailable':'pending'}
                      className={'mt-3 flex flex-wrap items-center justify-between gap-2 rounded-lg border px-3 py-2 '+(offerCreationFailed
                        ?'border-rose-300 bg-rose-50 text-rose-950'
                        :'border-amber-300 bg-amber-50 text-amber-950')}>
                      <div className="flex min-w-0 flex-1 items-start gap-2">
                        <span aria-hidden="true" className="mt-0.5 shrink-0 text-sm font-bold"
                          style={{color:offerCreationFailed?'#9f1239':'#92400e',WebkitTextFillColor:offerCreationFailed?'#9f1239':'#92400e'}}>
                          {offerCreationFailed?'!':'…'}
                        </span>
                        <div className="min-w-0">
                          <p className="text-xs font-bold"
                            style={{color:offerCreationFailed?'#881337':'#78350f',WebkitTextFillColor:offerCreationFailed?'#881337':'#78350f'}}>
                            {offerCreationFailed?'Offer preparation unavailable':'Checking offer sources'}
                          </p>
                          <p className="mt-0.5 text-xs font-medium"
                            style={{color:offerCreationFailed?'#881337':'#78350f',WebkitTextFillColor:offerCreationFailed?'#881337':'#78350f'}}>
                            {offerCreationBlockReason}
                          </p>
                        </div>
                      </div>
                      {offerSourceDenied.length===0&&offerSourceAuthentication.length===0&&
                        <button type="button" onClick={()=>{hrService.retryHiringOffersSource();void loadDashboard();}} disabled={isRefreshing}
                          className={'min-h-9 rounded-lg border bg-white px-3 text-xs font-bold focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 disabled:opacity-50 '+(offerCreationFailed?'border-rose-500 text-rose-900 focus-visible:outline-rose-700':'border-amber-700 text-amber-950 focus-visible:outline-amber-700')}
                          style={{color:offerCreationFailed?'#881337':'#78350f',WebkitTextFillColor:offerCreationFailed?'#881337':'#78350f'}}>
                          {isRefreshing?'Checking…':'Retry sources'}
                        </button>}
                    </div>
                  : offerReadyCandidates.length===0
                    ? <div className="mt-3 flex flex-wrap items-center justify-between gap-2 rounded-lg border border-[#c8d7e8] bg-[#f6f9fd] px-3 py-2">
                        <p className="text-xs font-medium text-[#425a73]">No selected candidate with an approved requisition on the verified pages.</p>
                        <button type="button" onClick={()=>changeTab('candidates')} className="min-h-9 rounded-lg border border-[#a8bad2] bg-white px-3 text-xs font-bold text-[#173c70]">Open hiring</button>
                      </div>
                    : offerCreationSelection
                      ? <p role="status" className="mt-2 text-xs font-semibold text-[#17603a]">Source match verified. Prepare offer to review employment type, pay, location and dates; independent approval follows.</p>
                      : <p role="status" className="mt-2 text-xs font-semibold text-[#425a73]">Choose a candidate to begin the governed draft.</p>}
                {offerPendingCandidates.length>0&&offerCandidatesPageVerified&&offerRolesPageVerified&&
                  <p className="mt-2 text-xs font-medium text-[#78520f]">{offerPendingCandidates.length} selected candidate(s) lack an approved requisition on this page.</p>}
                {offerListHasMore&&<p className="mt-1 text-[11px] text-[#526982]">Additional authorized pages exist; this is not a tenant-wide eligibility count.</p>}
                </section>
              </details>
              <section className="mt-4 overflow-hidden rounded-xl border border-[#c8d7e8] bg-white shadow-sm" aria-label="Authorized employment offers" data-testid="offers-register">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 bg-[#f1f6fc] px-4 py-3">
                  <div className="min-w-0">
                    <h4 className="text-base font-bold text-[#102a43]">2. Offer register</h4>
                    <p className="mt-1 text-xs font-medium leading-5 text-[#425a73]">Select an offer to inspect its governed lifecycle, source evidence and next permitted action.</p>
                    <p className="mt-0.5 text-xs font-semibold" style={{color:offersPageVerified?'#425a73':offerCreationFailed?'#9f1239':'#425a73',WebkitTextFillColor:offersPageVerified?'#425a73':offerCreationFailed?'#9f1239':'#425a73'}}>
                      {offersPageVerified
                        ?`${datasets.offers.total} matching authorized ${datasets.offers.total===1?'offer':'offers'} · ${offerVisibleRows.length} on this page`
                        :datasetReadStates.offers?.status===HR_READ_STATE.ACCESS_DENIED?'Offer records denied by EOS'
                          :datasetReadStates.offers?.status===HR_READ_STATE.AUTHENTICATION_REQUIRED?'Sign in to view offers'
                          :datasetReadStates.offers?.status===HR_READ_STATE.SOURCE_UNAVAILABLE?'Offer records unavailable'
                          :'Verifying offer records…'}
                    </p>
                  </div>
                  {offersPageVerified&&<div className="flex max-w-full items-center gap-2 overflow-x-auto whitespace-nowrap pb-1" aria-label="Offer status filters">
                    {[
                      ['All',''],['To prepare','DRAFT'],['To approve','SUBMITTED'],['Approved','APPROVED'],['Dispatched','SENT'],['Accepted','ACCEPTED'],['Declined','DECLINED'],['Rejected','REJECTED'],['Withdrawn','WITHDRAWN'],['Expired','EXPIRED'],
                    ].map(([label,status])=><button key={label} type="button"
                      aria-pressed={offerFilters.status===status}
                      onClick={()=>{
                        setOfferFilters(previous=>({...previous,status}));
                        setOfferFilterDraft(previous=>({...previous,status}));
                        setPageStates(previous=>({...previous,offers:{...previous.offers,offset:0}}));
                      }}
                      className={'min-h-9 shrink-0 rounded-lg border px-3 text-xs font-bold focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700 '+(offerFilters.status===status?'border-[#173c70] bg-[#173c70] text-white':'border-[#b8cbe0] bg-white text-[#173c70] hover:bg-blue-50')}>{label}</button>)}
                  </div>}
                </div>
                {(offersPageVerified && (datasets.offers.total>0 || Boolean(offerFilters.status||offerFilters.offer_id||offerFilters.candidate_id||offerFilters.requisition_id||offerFilters.position_title||offerFilters.work_location||offerFilters.employment_type))) && <div className="border-b border-slate-200 px-3 pb-3" aria-label="Offer search and sorting">
              <form className="mt-3 flex flex-wrap items-end gap-2 rounded-md border border-slate-200 bg-slate-50 px-3 py-2"
                aria-label="Search and filter authorized offers"
                onSubmit={event=>{
                  event.preventDefault();
                  const identity=offerFilterDraft.identity.trim();
                  if(identity.length>(['position_title','work_location'].includes(offerFilterDraft.kind)?240:180))return;
                  setOfferFilters({
                    status:offerFilterDraft.status,
                    offer_id:offerFilterDraft.kind==='offer_id'?identity:'',
                    candidate_id:offerFilterDraft.kind==='candidate_id'?identity:'',
                    requisition_id:offerFilterDraft.kind==='requisition_id'?identity:'',
                    position_title:offerFilterDraft.kind==='position_title'?identity:'',
                    work_location:offerFilterDraft.kind==='work_location'?identity:'',
                    employment_type:offerFilterDraft.kind==='employment_type'?identity:'',
                    sort:offerFilterDraft.sort,
                  });
                  setPageStates(previous=>({...previous,offers:{...previous.offers,offset:0}}));
                }}>
                <label className="grid min-w-[116px] gap-1 text-[11px] font-bold text-slate-800">
                  Search by
                  <select value={offerFilterDraft.kind} onChange={event=>setOfferFilterDraft(previous=>({...previous,kind:event.target.value}))}
                    className="min-h-9 rounded-md border border-slate-300 bg-white px-2 text-xs text-slate-900">
                    <option value="offer_id">Offer ID</option><option value="candidate_id">Candidate ID</option>
                    <option value="requisition_id">Requisition</option><option value="position_title">Position title</option>
                    <option value="work_location">Work location</option><option value="employment_type">Employment type</option>
                  </select>
                </label>
                <label className="grid min-w-[150px] flex-1 gap-1 text-[11px] font-bold text-slate-800">
                  Exact reference
                  <input value={offerFilterDraft.identity} maxLength={240} placeholder="Exact authorized reference or offer terms"
                    onChange={event=>setOfferFilterDraft(previous=>({...previous,identity:event.target.value}))}
                    className="min-h-9 rounded-md border border-slate-300 bg-white px-2 text-xs text-slate-900"/>
                </label>
                <label className="grid min-w-[125px] gap-1 text-[11px] font-bold text-slate-800">
                  Status
                  <select value={offerFilterDraft.status} onChange={event=>setOfferFilterDraft(previous=>({...previous,status:event.target.value}))}
                    className="min-h-9 rounded-md border border-slate-300 bg-white px-2 text-xs text-slate-900">
                    <option value="">All statuses</option>
                    {['DRAFT','SUBMITTED','APPROVED','REJECTED','SENT','ACCEPTED','DECLINED','WITHDRAWN','EXPIRED'].map(x=><option key={x} value={x}>{x.replaceAll('_',' ')}</option>)}
                  </select>
                </label>
                <label className="grid min-w-[125px] gap-1 text-[11px] font-bold text-slate-800">
                  Order
                  <select value={offerFilterDraft.sort} onChange={event=>setOfferFilterDraft(previous=>({...previous,sort:event.target.value}))}
                    className="min-h-9 rounded-md border border-slate-300 bg-white px-2 text-xs text-slate-900">
                    <option value="newest">Newest first</option><option value="oldest">Oldest first</option><option value="expiry_soon">Expiry soon</option>
                  </select>
                </label>
                <button type="submit" className="min-h-9 rounded-md bg-blue-900 px-3 text-xs font-bold text-white hover:bg-blue-800">Apply filters</button>
                <button type="button" onClick={()=>{
                  setOfferFilterDraft({kind:'offer_id',identity:'',status:'',sort:'newest'});
                  setOfferFilters({status:'',offer_id:'',candidate_id:'',requisition_id:'',position_title:'',work_location:'',employment_type:'',sort:'newest'});
                  setPageStates(previous=>({...previous,offers:{...previous.offers,offset:0}}));
                }} className="min-h-9 rounded-md border border-slate-300 bg-white px-3 text-xs font-bold text-slate-900">Reset</button>
              </form>
                </div>}
                {offersPageVerified&&selectedOfferBatch.length>0&&<aside className="mx-3 mt-3 rounded-lg border border-[#b8cbe0] bg-[#eff6ff] p-3" aria-label="Governed offer batch preflight" data-testid="offer-bulk-preflight">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div>
                      <p className="text-sm font-bold text-[#102a43]">{selectedOfferBatch.length} selected · {offerBatchSelection.status.replaceAll('_',' ')}</p>
                      <p className="mt-1 text-xs text-[#425a73]">Read-only source preflight. Does not submit, approve, dispatch or sign offers.</p>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      <button type="button" onClick={()=>{setOfferBatchSelection({scope:tenantScopeKey,status:'',rows:{}});setOfferBatchPreview({scope:tenantScopeKey,state:'IDLE',snapshot:null,message:''});}}
                        className="min-h-10 rounded-lg border border-[#b8cbe0] bg-white px-3 text-xs font-bold text-[#173c70] hover:bg-blue-50">Clear selection</button>
                      <button type="button" disabled={offerBatchPreview.state==='PENDING'||!selectedBatchAction}
                        onClick={previewAuthorizedOfferBatch}
                        className="min-h-10 rounded-lg bg-[#173c70] px-4 text-xs font-bold text-white hover:bg-[#102c55] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700 disabled:opacity-50">Verify selected revisions</button>
                    </div>
                  </div>
                  {offerBatchPreview.scope===tenantScopeKey&&offerBatchPreview.signature===currentBatchSelectionSignature&&offerBatchPreview.state==='PENDING'&&<p role="status" className="mt-2 text-xs font-semibold text-[#425a73]">EOS is checking each selected offer and permission…</p>}
                  {offerBatchPreview.scope===tenantScopeKey&&offerBatchPreview.signature===currentBatchSelectionSignature&&offerBatchPreview.state==='ERROR'&&<p role="alert" className="mt-2 text-xs font-semibold text-[#991b1b]">{offerBatchPreview.message}</p>}
                  {offerBatchPreview.scope===tenantScopeKey&&offerBatchPreview.signature===currentBatchSelectionSignature&&offerBatchPreview.state==='VERIFIED'&&<p role="status" className="mt-2 text-xs font-semibold text-[#065f46]">
                    Preflight snapshot verified · {offerBatchPreview.snapshot.offer_count} offers · execution not authorized · no mutations. This does not constitute a bulk action.
                  </p>}
                </aside>}
                {offersPageVerified&&offerVisibleRows.length>0
                  ? <div className="divide-y divide-slate-200" role="list" aria-label="Offer records">
                      {offerVisibleRows.map(item=>{
                        const action=item.status==='DRAFT'?'offerSubmit':item.status==='SUBMITTED'?'offerDecision':item.status==='APPROVED'?'offerSend':null;
                        const actionLabel=item.status==='DRAFT'?'Submit for approval':item.status==='SUBMITTED'?'Review decision':'Queue dispatch';
                        const isCanonicalWilsyEmployer=tenantId==='WILSYTENANT-4CD2FZ4O';
                        const currentPrincipalIsMaker=item.current_principal_is_maker===true || (typeof principalId==='string'&&item.prepared_by_principal_id===principalId);
                        const ownerCompensatingReview=item.status==='SUBMITTED'&&isCanonicalWilsyEmployer&&currentPrincipalIsMaker;
                        const makerReview=item.status==='SUBMITTED'&&currentPrincipalIsMaker&&!isCanonicalWilsyEmployer;
                        const state=item.status;
                        const approvedEvidence=item.decision?.approved===true;
                        const sentEvidence=['SENT','ACCEPTED','DECLINED','EXPIRED'].includes(state)&&Boolean(item.sent_at);
                        const recipientDelivery=item.delivery_state==='DELIVERED'&&item.recipient_delivered===true;
                        const acceptedEvidence=state==='ACCEPTED'&&Boolean(item.acceptance);
                        const declinedEvidence=state==='DECLINED'&&Boolean(item.decline_evidence);
                        const closedState=['REJECTED','WITHDRAWN','EXPIRED','DECLINED','ACCEPTED'].includes(state);
                        const nextInstruction=makerReview?'Await an independent authorized checker'
                          :state==='DRAFT'?'Submit this draft to the authorized approval queue'
                          :state==='SUBMITTED'?'Review and record an independent decision'
                          :state==='APPROVED'?'Authorize dispatch only after document and policy custody checks'
                          :state==='SENT'&&!recipientDelivery?'Review provider and recipient delivery evidence'
                          :state==='SENT'?'Await independently verified candidate response'
                          :state==='ACCEPTED'?'Continue to separately authorized onboarding and employment admission'
                          :state==='DECLINED'?'Candidate declined · retain response evidence'
                          :state==='REJECTED'?'Rejected · retain independent decision evidence'
                          :state==='EXPIRED'?'Expired · any replacement requires governed new terms'
                          :state==='WITHDRAWN'?'Withdrawn · no further sending or candidate action'
                          :'Review exact EOS state';
                        const offerJourney=[
                          {name:'Authorized opening',description:'Requisition reference held; current headcount and position authority are checked by EOS commands',truth:'reference'},
                          {name:'Candidate selection',description:'Candidate reference linked; selection evidence is checked against the current candidate source',truth:'reference'},
                          {name:'Offer preparation',description:'Source-backed terms and offer revision',truth:state==='DRAFT'||Boolean(item.submitted_at)?'verified':'pending'},
                          {name:'Independent approval',description:approvedEvidence?'Recorded independent approval':'Approval requires an EOS decision from a different authorized principal',truth:approvedEvidence?'verified':state==='REJECTED'?'blocked':'pending'},
                          {name:'Legal document custody',description:'A signed PDF and approved legal version require separate protected evidence readback',truth:'unverified'},
                          {name:'Dispatch and delivery',description:recipientDelivery?'Recipient delivery confirmed by receipt':sentEvidence?'Dispatch recorded; recipient receipt must be verified':'Not dispatched',truth:recipientDelivery?'verified':sentEvidence?'pending':'unverified'},
                          {name:'Candidate identity and document review',description:'Current candidate enrollment, invitation, issuer and PDF digest must be independently admitted',truth:'unverified'},
                          {name:'Signed response',description:acceptedEvidence?'Acceptance evidence recorded':declinedEvidence?'Decline evidence recorded':'A separately authenticated signed response is required',truth:acceptedEvidence||declinedEvidence?'verified':'unverified'},
                          {name:'Revisions and exceptions',description:['REJECTED','WITHDRAWN','EXPIRED'].includes(state)?'Terminal offer state recorded; review its immutable history':'Amendments, withdrawal, expiry and resend require separate governed commands',truth:['REJECTED','WITHDRAWN','EXPIRED'].includes(state)?'reference':'unverified'},
                          {name:'Employment and IAM admission',description:'Offer acceptance is not employment. An independent authorized agreement and admission are required',truth:'unverified'},
                        ];

                        const statusColor=['APPROVED','ACCEPTED'].includes(item.status)?'#065f46'
                          :['SUBMITTED','EXPIRED'].includes(item.status)?'#92400e'
                          :['REJECTED','DECLINED','WITHDRAWN'].includes(item.status)?'#991b1b':'#173c70';
                        const statusBackground=['APPROVED','ACCEPTED'].includes(item.status)?'#ecfdf5'
                          :['SUBMITTED','EXPIRED'].includes(item.status)?'#fffbeb'
                          :['REJECTED','DECLINED','WITHDRAWN'].includes(item.status)?'#fef2f2':'#eff6ff';
                        const deliveryText=item.delivery_state==='DELIVERED'?'Recipient delivery confirmed'
                          :item.delivery_state==='PROVIDER_ACCEPTED'?'Provider accepted · delivery unconfirmed'
                          :item.delivery_state==='PENDING_DISPATCH'?'Dispatch queued · not delivered'
                          :item.delivery_state==='IN_FLIGHT'?'Delivery attempt in progress'
                          :item.delivery_state==='RETRY_DUE'?'Delivery retry scheduled'
                          :item.delivery_state==='DEAD_LETTER'?'Delivery failed · attention required'
                          :item.delivery_state==='BOUNCED'?'Recipient bounced'
                          :item.delivery_state==='COMPLAINED'?'Recipient complaint'
                          :'Delivery not independently proven';
                        return <article key={item.offer_id} role="listitem" className="px-4 py-3 transition-colors hover:bg-[#f7faff]">
                          <div className="grid items-center gap-3 lg:grid-cols-[minmax(0,1.8fr)_minmax(0,1fr)_auto]">
                            <div className="flex min-w-0 items-start gap-3">
                              {['DRAFT','SUBMITTED','APPROVED'].includes(state)&&<input type="checkbox"
                                aria-label={`Select offer ${item.offer_id} for read-only batch verification`}
                                disabled={state==='SUBMITTED'&&makerReview||!Number.isSafeInteger(item.revision)||item.revision<1}
                                checked={offerBatchSelection.scope===tenantScopeKey&&offerBatchSelection.rows[item.offer_id]===item.revision}
                                onChange={event=>{
                                  const checked=event.target.checked;
                                  setOfferBatchSelection(previous=>{
                                    const previousRows=previous.scope===tenantScopeKey&&previous.status===state?{...previous.rows}:{};
                                    if(checked)previousRows[item.offer_id]=item.revision;
                                    else delete previousRows[item.offer_id];
                                    return {scope:tenantScopeKey,status:state,rows:previousRows};
                                  });
                                  setOfferBatchPreview({scope:tenantScopeKey,state:'IDLE',snapshot:null,message:''});
                                }}
                                className="mt-1 h-4 w-4 shrink-0 accent-[#173c70] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700"/>}
                              <div className="min-w-0">
                              <p className="text-sm font-bold text-[#102a43]">
                                {typeof item.terms?.position_title==='string'&&item.terms.position_title.trim()?item.terms.position_title:'Employment offer'}
                              </p>
                              <p className="mt-1 break-all text-xs font-medium text-[#425a73]">Offer {item.offer_id}</p>
                              <p className="mt-1 break-all text-xs text-[#526982]">Candidate {item.candidate_id} · Requisition {item.requisition_id}</p>
                              </div>
                            </div>
                            <div className="flex flex-col items-start gap-1.5">
                              <span className="rounded-md border px-2.5 py-1 text-xs font-bold"
                                style={{color:statusColor,WebkitTextFillColor:statusColor,backgroundColor:statusBackground,borderColor:statusColor}}>
                                {item.status.replaceAll('_',' ')}
                              </span>
                              {item.status==='SENT'&&<span className="max-w-xs text-xs font-semibold text-[#425a73]">{deliveryText}</span>}
                              <span className="text-[11px] text-[#526982]">Revision {item.revision}</span>
                            </div>
                            <div className="flex flex-wrap items-center gap-2 lg:justify-end">
                              {action&&<button type="button"
                                disabled={hiringCommandState.status==='PENDING'||makerReview}
                                onClick={()=>beginHiringCommand(action,item)}
                                title={makerReview?'The maker cannot approve their own offer. An independent authorized principal must decide.':actionLabel}
                                className="min-h-10 rounded-lg bg-[#173c70] px-3 text-xs font-bold text-white hover:bg-[#102c55] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700 disabled:cursor-not-allowed disabled:opacity-55">{actionLabel}</button>}
                            </div>
                          </div>
                          {state==='SUBMITTED'&&<section className="mt-3 rounded-lg border border-amber-300 bg-amber-50 px-3 py-3" data-testid="offer-submitted-next-step" aria-label="Next step for submitted offer">
                            <div className="flex flex-wrap items-start justify-between gap-3">
                              <div className="min-w-0">
                                <p className="text-xs font-bold uppercase tracking-wide text-amber-900">{isCanonicalWilsyEmployer?'Next step · organisation Owner approval':'Next step · independent approval'}</p>
                                <p className="mt-1 text-sm font-semibold text-slate-900">{ownerCompensatingReview
                                  ?'Your submission is complete. As the organisation Owner, you can review and approve this submitted offer.'
                                  :makerReview
                                    ?'Your submission is complete. The offer now requires a different, independently authorized approver.'
                                    :isCanonicalWilsyEmployer
                                      ?'This offer is awaiting the organisation Owner’s decision.'
                                      :'This offer is waiting for your independent decision.'}</p>
                                <p className="mt-1 text-xs leading-5 text-slate-700">{ownerCompensatingReview
                                  ?'Open “Review decision” above, verify the approved requisition, selected candidate and offer terms, then record your Owner approve or reject decision with a reason. EOS rechecks your authenticated Owner authority and the current offer revision and records this as an Owner compensating review.'
                                  :makerReview
                                    ?'As the preparer, you cannot approve this offer. Do not resubmit it or create a duplicate. An authorized checker must open this submitted offer in the Offers register and choose “Review decision” using the action above.'
                                    :isCanonicalWilsyEmployer
                                      ?'The organisation Owner must open “Review decision” above, verify the approved requisition, selected candidate and offer terms, then record an approve or reject decision with a reason. EOS rechecks Owner authority and the current offer revision.'
                                      :'Use “Review decision” above to check the submitted offer against its approved requisition and source evidence, then record an approve or reject decision with a reason. EOS will recheck your authority and the current revision.'}</p>
                                <p className="mt-2 text-xs font-medium text-slate-700">{isCanonicalWilsyEmployer
                                  ?'Until the Owner decision is recorded, the offer is not approved, must not be sent to the candidate, and does not start onboarding or employment.'
                                  :'Until the independent decision is recorded, the offer is not approved, must not be sent to the candidate, and does not start onboarding or employment.'}</p>
                              </div>

                            </div>
                          </section>}
                          <HrTenantAgreementCase tenantId={tenantId} offer={item} scopeKey={tenantScopeKey}
                            focusOfferId={new URLSearchParams(location.search).get('agreement_offer')}/>
                          <details className="group mt-3 w-full rounded-lg border border-[#b8cbe0] bg-[#f8fafc]">
                                <summary className="flex min-h-10 cursor-pointer items-center justify-between gap-2 rounded-lg px-3 text-xs font-bold text-[#173c70] hover:bg-blue-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700">
                                  Lifecycle and evidence <span className="ml-1 group-open:hidden" aria-hidden="true">▾</span><span className="ml-1 hidden group-open:inline" aria-hidden="true">▴</span>
                                </summary>
                                <dl className="mx-3 mt-2 grid min-w-0 gap-3 rounded-lg border border-slate-200 bg-white p-3 text-xs sm:grid-cols-2 lg:grid-cols-3">
                                  <div><dt className="font-bold text-[#425a73]">Candidate reference</dt><dd className="break-all text-[#102a43]">{item.candidate_id}</dd></div>
                                  <div><dt className="font-bold text-[#425a73]">Requisition</dt><dd className="break-all text-[#102a43]">{item.requisition_id}</dd></div>
                                  <div><dt className="font-bold text-[#425a73]">Offer status</dt><dd className="font-semibold text-[#102a43]">{item.status.replaceAll('_',' ')}</dd></div>
                                  <div><dt className="font-bold text-[#425a73]">Source revision</dt><dd className="text-[#102a43]">{item.revision}</dd></div>
                                  {item.terms?.employment_type&&<div><dt className="font-bold text-[#425a73]">Employment arrangement</dt><dd className="text-[#102a43]">{item.terms.employment_type.replaceAll('_',' ')}</dd></div>}
                                  {item.terms?.work_location&&<div><dt className="font-bold text-[#425a73]">Work location</dt><dd className="text-[#102a43]">{item.terms.work_location}</dd></div>}
                                  {item.terms?.start_date&&<div><dt className="font-bold text-[#425a73]">Proposed start</dt><dd className="text-[#102a43]">{item.terms.start_date}</dd></div>}
                                  {item.terms?.expires_at&&<div><dt className="font-bold text-[#425a73]">Offer expires</dt><dd className="text-[#102a43]">{item.terms.expires_at}</dd></div>}
                                  {item.decision?.decided_at&&<div><dt className="font-bold text-[#425a73]">Independent decision recorded</dt><dd className="text-[#102a43]">{item.decision.decided_at}</dd></div>}
                                  {item.status==='SENT'&&<div><dt className="font-bold text-[#425a73]">Delivery evidence</dt><dd className="font-semibold text-[#102a43]">{deliveryText}</dd></div>}
                                  {makerReview&&<p className="font-semibold text-amber-950">Independent approval required: current principal submitted this offer.</p>}
                                </dl>
                                <div className="mx-3 mb-3 mt-3 rounded-lg border border-[#c8d7e8] bg-white p-3" data-testid="offer-lifecycle-evidence" aria-label="Ten-stage employment offer lifecycle">
                                  <div className="flex flex-wrap items-center justify-between gap-2">
                                    <h5 className="text-sm font-bold text-[#102a43]">3. Selected offer · lifecycle and evidence</h5>
                                    <span className="text-xs font-semibold text-[#425a73]">10 evidence gates</span>
                                  </div>
                                  <p className="mt-1 text-xs leading-5 text-[#425a73]">Only source-proven stages appear verified. A linked reference is not approval, delivery or admission.</p>
                                  <ol className="mt-3 divide-y divide-[#e2e8f0]">
                                    {offerJourney.map((stage,index)=>{
                                      const stageColor=stage.truth==='verified'?'#065f46':stage.truth==='blocked'?'#991b1b':stage.truth==='pending'?'#92400e':'#425a73';
                                      const stageBackground=stage.truth==='verified'?'#ecfdf5':stage.truth==='blocked'?'#fef2f2':stage.truth==='pending'?'#fffbeb':'#f1f5f9';
                                      const stageLabel=stage.truth==='verified'?'Verified':stage.truth==='blocked'?'Not approved':stage.truth==='pending'?'Pending':stage.truth==='reference'?'Linked only':'Evidence required';
                                      return <li key={stage.name} className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3 py-2.5">
                                        <div className="min-w-0">
                                          <p className="text-xs font-bold text-[#102a43]">{index+1}. {stage.name}</p>
                                          <p className="mt-0.5 text-xs leading-5 text-[#425a73]">{stage.description}</p>
                                        </div>
                                        <span className="max-w-[110px] rounded-md border px-2 py-1 text-center text-[11px] font-bold"
                                          style={{color:stageColor,WebkitTextFillColor:stageColor,backgroundColor:stageBackground,borderColor:stageColor}}>{stageLabel}</span>
                                      </li>;
                                    })}
                                  </ol>
                                  <div className="mt-3 rounded-md border border-[#bfd2e5] bg-[#eff6ff] p-3">
                                    <p className="text-[11px] font-bold text-[#173c70]">Next authorized action</p>
                                    <p className="mt-1 text-xs font-semibold leading-5 text-[#102a43]">{nextInstruction}</p>
                                  </div>
                                  {closedState&&<p className="mt-2 text-xs text-[#425a73]">This offer is in a terminal state. Its evidence is retained; it does not authorize a new offer, signature or employment.</p>}
                                  {state==='ACCEPTED'&&<button type="button" onClick={()=>changeTab('onboarding')}
                                    className="mt-3 min-h-10 rounded-lg border border-[#b8cbe0] bg-white px-4 text-xs font-bold text-[#173c70] hover:bg-blue-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700">
                                    Open governed onboarding workspace
                                  </button>}
                                </div>
                              </details>
                        </article>;
                      })}
                    </div>
                  : offersPageVerified
                    ? <div className="px-4 py-7 text-center" data-testid="offers-register-empty">
                        <p className="text-sm font-bold text-[#102a43]">{offerFilters.status||offerFilters.offer_id||offerFilters.candidate_id||offerFilters.requisition_id||offerFilters.position_title||offerFilters.work_location||offerFilters.employment_type?'No offers match these filters':'No offers have been prepared yet'}</p>
                        <p className="mx-auto mt-1 max-w-xl text-xs leading-5 text-[#425a73]">{offerFilters.status||offerFilters.offer_id||offerFilters.candidate_id||offerFilters.requisition_id||offerFilters.position_title||offerFilters.work_location||offerFilters.employment_type?'Clear the active filters to return to the authorized offers register.':'Select an eligible candidate in Hiring to start the governed offer process.'}</p>
                        {offerFilters.status||offerFilters.offer_id||offerFilters.candidate_id||offerFilters.requisition_id||offerFilters.position_title||offerFilters.work_location||offerFilters.employment_type
                          ? <button type="button" onClick={()=>{
                              setOfferFilters({status:'',offer_id:'',candidate_id:'',requisition_id:'',position_title:'',work_location:'',employment_type:'',sort:'newest'});
                              setOfferFilterDraft({kind:'offer_id',identity:'',status:'',sort:'newest'});
                              setPageStates(previous=>({...previous,offers:{...previous.offers,offset:0}}));
                            }} className="mt-3 min-h-10 rounded-lg border border-[#b8cbe0] px-4 text-xs font-bold text-[#173c70] hover:bg-blue-50">Clear filters</button>
                          : null}
                      </div>
                    : <p role="status" className="px-4 py-5 text-xs font-semibold text-[#425a73]">Offer records will appear here when the source is available.</p>}
                {offersPageVerified && (datasets.offers.total>0||activeDataset.offset>0||activeDataset.hasMore) &&
                  <nav className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-200 bg-[#f8fafc] px-4 py-3" aria-label="Offer page navigation">
                    <p className="text-xs text-[#425a73]">Page {currentPage} of {totalPages} · {offerVisibleRows.length} visible of {datasets.offers.total} matching authorized records</p>
                    <div className="flex gap-2">
                      <button type="button" disabled={isRefreshing||activeDataset.offset===0} onClick={()=>updatePageOffset(false)}
                        className="min-h-10 rounded-lg border border-[#b8cbe0] bg-white px-3 text-xs font-bold text-[#173c70] disabled:opacity-40">Previous</button>
                      <button type="button" disabled={isRefreshing||!activeDataset.hasMore} onClick={()=>updatePageOffset(true)}
                        className="min-h-10 rounded-lg border border-[#b8cbe0] bg-white px-3 text-xs font-bold text-[#173c70] disabled:opacity-40">Next</button>
                    </div>
                  </nav>}
              </section>
              {offersPageVerified&&offerVisibleRows.some(item=>item.status==='SENT')&&
                <p role="status" className="mt-3 rounded-lg border border-blue-200 bg-blue-50 px-3 py-2 text-xs font-semibold text-[#173c70]">
                  Delivery: {offerVisibleRows.filter(item=>item.delivery_state==='DELIVERED').length} confirmed ·
                  {' '}{offerVisibleRows.filter(item=>['PENDING_DISPATCH','IN_FLIGHT','RETRY_DUE','PROVIDER_ACCEPTED'].includes(item.delivery_state)).length} pending ·
                  {' '}{offerVisibleRows.filter(item=>['DEAD_LETTER','BOUNCED','COMPLAINED','DELIVERY_UNPROVEN_LEGACY'].includes(item.delivery_state)).length} require attention.
                  Queued or provider-accepted messages are not confirmed delivered.
                </p>}
              <details key={tenantScopeKey+'-offers-advanced'} className="group mt-3 rounded-lg border border-slate-200 bg-white" data-testid="offer-tools-disclosure">
                <summary className="cursor-pointer rounded-lg px-3 py-3 text-sm font-bold text-[#173c70] hover:bg-blue-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-blue-700">
                  Advanced tools <span className="font-normal text-slate-600 group-open:hidden">· Show source evidence and workflow</span><span className="hidden font-normal text-slate-600 group-open:inline">· Hide details</span>
                </summary>
                <div className="border-t border-slate-200 px-3 pb-3 pt-1">
                  <p className="mt-2 text-xs text-[#425a73]">Source checks show persisted verification, not new permission grants. Search and sorting use authorized EOS pages only.</p>
                  {offersPageVerified && (activeDataset.offset>0 || activeDataset.hasMore) && <div className="mt-2 flex flex-wrap items-center gap-2" aria-label="Offer pages">
                    <button type="button" disabled={isRefreshing||activeDataset.offset===0} onClick={()=>updatePageOffset(false)}
                      className="min-h-10 rounded-lg border border-slate-300 px-3 text-xs font-bold text-blue-900 disabled:opacity-50">Previous page</button>
                    <span className="text-xs font-medium text-slate-700">Page {currentPage} of {totalPages}</span>
                    <button type="button" disabled={isRefreshing||!activeDataset.hasMore} onClick={()=>updatePageOffset(true)}
                      className="min-h-10 rounded-lg border border-slate-300 px-3 text-xs font-bold text-blue-900 disabled:opacity-50">Next page</button>
                  </div>}

              {offersPageVerified&&<p role="status" className="mt-1 text-[11px] font-medium text-slate-700">
                {datasets.offers.total} matching authorized {datasets.offers.total===1?'offer':'offers'} across all EOS pages · {offerVisibleRows.length} on this page.
              </p>}
              <div className="mt-3 flex flex-wrap items-stretch gap-2" aria-label="Source readiness">
                {[
                  ['Candidate selection',datasetReadStates.candidates],
                  ['Approved requisitions',datasetReadStates.jobOpenings],
                ].map(([title,state])=>{
                  const ready=isVerifiedReadState(state)&&!state.revalidating;
                  const denied=state?.status===HR_READ_STATE.ACCESS_DENIED;
                  const label=ready?'Verified':denied?'Access denied':state?.status===HR_READ_STATE.AUTHENTICATION_REQUIRED?'Sign in required':state?.status===HR_READ_STATE.SOURCE_UNAVAILABLE?'Unavailable':'Checking';
                  const checkTime=ready&&state?.verifiedAt&&Number.isFinite(Date.parse(state.verifiedAt))
                    ?new Date(state.verifiedAt).toLocaleString():null;
                  return <div key={title} className={'flex min-w-[180px] flex-1 flex-wrap items-center justify-between gap-2 rounded-md border px-3 py-2 '+(ready?'border-emerald-300 bg-emerald-50':denied?'border-red-300 bg-red-50':'border-amber-300 bg-amber-50')}>
                    <div className="min-w-0">
                      <strong className="block text-xs text-slate-900" style={{color:'#102a43',WebkitTextFillColor:'#102a43'}}>{title}</strong>
                      <span className="block text-[11px] text-slate-700" style={{color:'#334155',WebkitTextFillColor:'#334155'}}>{checkTime?'Checked '+checkTime:'Current authorized source'}</span>
                    </div>
                    <span className={'rounded-md border px-2 py-1 text-[11px] font-bold '+(ready?'border-emerald-500 bg-white text-emerald-900':denied?'border-red-400 bg-white text-red-900':'border-amber-500 bg-white text-amber-950')}
                      style={{color:ready?'#065f46':denied?'#991b1b':'#78350f',
                        WebkitTextFillColor:ready?'#065f46':denied?'#991b1b':'#78350f'}}>{label}</span>
                  </div>;
                })}
              </div>
              {(!offerCandidatesPageVerified||!offerRolesPageVerified)&&
                <p role="status" className="mt-2 text-xs font-semibold text-amber-950">Offer preparation is locked until both the selected-candidate source and approved requisition source are verified by EOS. No draft can be created from unverified data.</p>}
              {offersPageVerified && datasets.offers.total>0 && <div className="mt-3 grid grid-cols-2 gap-2 lg:grid-cols-4" aria-label="Current authorized offer page">
                {[
                  ['Draft',offerStageCount('DRAFT'),'neutral'],
                  ['Awaiting decision',offerStageCount('SUBMITTED'),'caution'],
                  ['Approved',offerStageCount('APPROVED'),'success'],
                  ['Dispatch / delivery',offerVisibleRows.filter(item=>['SENT','ACCEPTED'].includes(item.status)).length,'active'],
                ].map(([label,count,tone])=><div key={label}
                  className={'min-h-[60px] rounded-md border px-3 py-2 '+(tone==='success'?'border-emerald-300 bg-emerald-50':tone==='caution'?'border-amber-300 bg-amber-50':tone==='active'?'border-blue-300 bg-blue-50':'border-slate-200 bg-slate-50')}>
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold" style={{color:'#263b53',WebkitTextFillColor:'#263b53'}}>{label}</span>
                    <strong className="text-lg font-extrabold tabular-nums" style={{color:'#102a43',WebkitTextFillColor:'#102a43'}}>{offersPageVerified?count:'—'}</strong>
                  </div>
                  {offersPageVerified&&count===0&&<span className="block text-[11px]" style={{color:'#475569',WebkitTextFillColor:'#475569'}}>No authorized offers yet</span>}
                </div>)}
              </div>}
              {offersPageVerified && datasets.offers.total>0 && <p className="mt-1.5 text-[11px] font-medium text-slate-600">Offer counts reflect this authorized EOS page only. Dispatch intent is not proof of recipient delivery.</p>}
              {offersPageVerified&&offerVisibleRows.some(item=>item.status==='SENT')&&
                <p role="status" className="mt-1 text-xs font-semibold text-slate-700">
                  {offerVisibleRows.filter(item=>item.delivery_state==='DELIVERED').length} delivered ·
                  {' '}{offerVisibleRows.filter(item=>['PENDING_DISPATCH','IN_FLIGHT','RETRY_DUE','PROVIDER_ACCEPTED'].includes(item.delivery_state)).length} pending dispatch/delivery ·
                  {' '}{offerVisibleRows.filter(item=>['DEAD_LETTER','BOUNCED','COMPLAINED','DELIVERY_UNPROVEN_LEGACY'].includes(item.delivery_state)).length} requiring attention.
                </p>}
              <details className="mt-3 rounded-lg border border-slate-200 bg-[#f8fafc]">
                <summary className="cursor-pointer px-3 py-2 text-xs font-bold text-[#173c70]">Workflow shortcuts</summary>
              <nav className="mt-3 grid grid-cols-2 gap-2 lg:grid-cols-4" aria-label="Offer workflow actions">
                <button type="button" onClick={()=>changeTab('candidates')}
                  className="min-h-10 rounded-md border-2 border-blue-800 bg-blue-900 px-2 py-2 text-xs font-bold text-white focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700">
                  1 · Select candidate <span aria-hidden="true">→</span>
                </button>
                <button type="button"
                  disabled={!offersPageVerified||!offerVisibleRows.some(item=>item.status==='SUBMITTED')}
                  onClick={()=>{const submitted=offerVisibleRows.find(item=>item.status==='SUBMITTED');if(submitted)beginHiringCommand('offerDecision',submitted);}}
                  className="min-h-10 rounded-md border border-amber-400 bg-amber-50 px-2 py-2 text-xs font-bold text-amber-950 disabled:cursor-not-allowed disabled:opacity-65 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber-800"
                  title="Opens the EOS offer decision for a submitted offer; disabled until a source-verified submission exists">
                  2 · Review decision {offerStageCount('SUBMITTED')>0?'→':'· Locked'}
                </button>
                <button type="button"
                  disabled={!offersPageVerified||!offerVisibleRows.some(item=>item.status==='APPROVED')}
                  onClick={()=>{const approved=offerVisibleRows.find(item=>item.status==='APPROVED');if(approved)beginHiringCommand('offerSend',approved);}}
                  className="min-h-10 rounded-md border border-blue-300 bg-blue-50 px-2 py-2 text-xs font-bold text-blue-900 disabled:cursor-not-allowed disabled:opacity-65 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700"
                  title="Queues an approved offer for delivery; actual receipt requires independently admitted provider confirmation">
                  3 · Queue approved offer {offerStageCount('APPROVED')>0?'→':'· Locked'}
                </button>
                <button type="button" onClick={()=>changeTab('onboarding')}
                  className="min-h-10 rounded-md border border-slate-300 bg-slate-50 px-2 py-2 text-xs font-bold text-slate-900 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-slate-700"
                  title="Navigate to the separate onboarding workspace; this does not admit an employee">
                  4 · Onboarding workspace <span aria-hidden="true">→</span>
                </button>
              </nav>              </details>
                </div>
              </details>
            </section>}
                        {activeTab === 'jobOpenings' && <div className="border-t border-slate-200 px-4 py-3">
              <FounderHeadcountStart
                tenantId={tenantId}
                onRouteChange={nextPath => {
                  if (nextPath !== '/people/headcount' && nextPath !== '/people/headcount/new') return;
                  if (location.pathname !== nextPath) navigate(nextPath);
                }}
                admitted={Boolean(tenantScopeKey) && isVerifiedReadState(shownState)}
                verifiedRequisitions={Boolean(tenantScopeKey) && isVerifiedReadState(shownState)
                  ? {tenantId, records:shownDataset.items, total:shownDataset.total,
                    offset:shownDataset.offset, hasMore:shownDataset.hasMore}
                  : null}
                onCreated={() => loadDashboard()}
              />
            </div>}
            {isSourceConnected && shownState?.status === HR_READ_STATE.PENDING
              && <p role="status" className="p-5 text-sm text-slate-600">Verifying authorized People source…</p>}
            {isSourceConnected && shownState?.status === HR_READ_STATE.VERIFIED_EMPTY
              && activeTab!=='offers'
              && <p role="status" className="p-5 text-sm text-slate-600">No records yet. Choose a relevant action to begin.</p>}
            {activeTab==='offers'&&shownState?.status===HR_READ_STATE.VERIFIED_EMPTY
              && !offerCandidatesPageVerified && <p role="status" className="border-t border-slate-200 px-4 py-2 text-xs text-slate-700">No employment offers have been recorded for this employer. Nothing has been approved or sent.</p>}
            {activeTab!=='offers' && isSourceConnected && isVerifiedReadState(shownState) && shownDataset.items.length > 0
              && <div className="overflow-x-auto" role="region" aria-label="Verified People records" tabIndex={0}>
                <table className="w-full min-w-[680px] text-left text-sm">
                  <thead className="bg-slate-100 text-xs font-semibold text-slate-700"><tr>
                    {activeTableColumns.map(column => <th key={column} className="px-4 py-3">{column}</th>)}
                    <th className="px-4 py-3">Authorized action</th>
                  </tr></thead>
                  <tbody className="divide-y divide-slate-200">
                    {shownDataset.items.map((item, index) => <tr key={item.id || item.employeeId || item.candidate_id || item.offer_id || index}
                      className="align-middle hover:bg-blue-50/40">
                      {renderRowCells(item)}
                      <td className="px-4 py-3">
                        {activeTab === 'candidates' && ['APPLIED', 'SCREENING', 'INTERVIEW', 'REFERENCE_CHECK'].includes(item.stage)
                          ? <button type="button" disabled={hiringCommandState.status === 'PENDING'}
                            onClick={() => beginHiringCommand('candidateTransition', item)}
                            className="rounded-md border border-blue-300 px-3 py-2 text-xs font-semibold text-blue-800">Advance with evidence</button>
                          : activeTab === 'candidates' && item.stage === 'SELECTED'
                            ? <button type="button" disabled={hiringCommandState.status === 'PENDING'}
                              onClick={() => beginHiringCommand('offerCreate', item)}
                              className="rounded-md border border-blue-300 px-3 py-2 text-xs font-semibold text-blue-800">Prepare offer</button>
                            : activeTab === 'jobOpenings' && item.status === 'DRAFT'
                            ? <HeadcountDraftSubmit tenantId={tenantId}
                                admitted={Boolean(tenantScopeKey) && isVerifiedReadState(shownState)}
                                requisition={item} onSubmitted={() => loadDashboard()} />
                            : activeTab === 'jobOpenings' && item.status === 'SUBMITTED'
                            ? item.current_principal_is_maker === true
                              ? <div className="max-w-xs text-xs font-semibold leading-5 text-slate-700">
                                  You submitted this request. An independent reviewer must decide it.
                                  Canonical WILSY Owner may use the separately governed Founder review under Owner capacity.
                                </div>
                              : <HeadcountIndependentDecision tenantId={tenantId}
                                  admitted={Boolean(tenantScopeKey) && isVerifiedReadState(shownState)}
                                  requisition={item} onDecided={() => loadDashboard()} />
                            : activeTab === 'jobOpenings' && item.status === 'APPROVED'
                              ? <button type="button" onClick={() => changeTab('candidates')}
                                className="min-h-9 rounded-md border border-emerald-300 bg-emerald-50 px-3 text-xs font-semibold text-emerald-900 hover:bg-emerald-100">
                                Open candidate intake
                              </button>
                            : activeTab === 'offers' && ['DRAFT', 'SUBMITTED', 'APPROVED'].includes(item.status)
                              ? <button type="button" disabled={hiringCommandState.status === 'PENDING'}
                                onClick={() => beginHiringCommand(item.status === 'DRAFT' ? 'offerSubmit'
                                  : item.status === 'SUBMITTED' ? 'offerDecision' : 'offerSend', item)}
                                className="rounded-md border border-blue-300 px-3 py-2 text-xs font-semibold text-blue-800">
                                {item.status === 'DRAFT' ? 'Submit for review'
                                  : item.status === 'SUBMITTED' ? 'Independent decision' : 'Send approved offer'}
                              </button> : <span className="text-xs text-slate-500">Read only</span>}
                      </td>
                    </tr>)}
                  </tbody>
                </table>
              </div>}
            {isSourceConnected && shownState?.status === HR_READ_STATE.VERIFIED_DATA
              && shownDataset.items.length === 0 && <p className="p-5 text-sm text-slate-600">
                No records on this authorized page. EOS reports {shownDataset.total} total records.</p>}
            {!isSourceConnected && <p className="p-5 text-sm text-slate-700">
              The next implementation milestone is the certified EOS lifecycle for this function. It cannot be simulated by client state or a static dashboard.</p>}
          </section>}

          </React.Fragment>}
        </div>
        {showArtifactModal && (
          <div className={styles.hrModal} role="dialog" aria-modal="true" aria-label="HR artifact generator">
            <section>
              <header>
                <div>
                  <span><FileText size={16} /> HR Artifact Generator</span>
                  <h2>{activeArtifactTemplate.title}</h2>
                </div>
                <button type="button" onClick={() => setShowArtifactModal(false)} aria-label="Close HR artifact generator"><X size={16} /></button>
              </header>
              <div className={styles.hrFormGrid}>
                <label>
                  <span>Artifact Type</span>
                  <select
                    value={artifactForm.artifactType}
                    onChange={event => {
                      const nextArtifactType = event.target.value;
                      setArtifactForm(previous => ({
                        ...previous,
                        artifactType: nextArtifactType,
                        relationsActionType: isEmployeeRelationsArtifact(nextArtifactType) ? nextArtifactType.replace(/_/g, ' ') : previous.relationsActionType
                      }));
                      pushFeedback({ tone: 'ready', title: 'Artifact type selected', detail: `${nextArtifactType.replace(/_/g, ' ')} workflow loaded.` });
                    }}
                  >
                    {artifactCatalog.map(artifact => <option key={artifact.id} value={artifact.id}>{artifact.label}</option>)}
                  </select>
                </label>
                <article className={styles.artifactTemplatePanel} data-template={artifactForm.artifactType}>
                  <span>{activeArtifactTemplate.kicker}</span>
                  <strong>{activeArtifactTemplate.intent}</strong>
                  <div>
                    {activeArtifactTemplate.controls.map(control => (
                      <small key={control}>{control}</small>
                    ))}
                  </div>
                </article>
                <label>
                  <span>First Name</span>
                  <input value={artifactForm.firstName || ''} onChange={event => setArtifactForm(previous => ({ ...previous, firstName: event.target.value }))} placeholder="First name" />
                </label>
                <label>
                  <span>Surname</span>
                  <input value={artifactForm.surname || ''} onChange={event => setArtifactForm(previous => ({ ...previous, surname: event.target.value }))} placeholder="Surname" />
                </label>
                <label>
                  <span>Cellphone Number</span>
                  <input type="tel" value={artifactForm.cellphone || ''} onChange={event => setArtifactForm(previous => ({ ...previous, cellphone: event.target.value }))} placeholder="+27..." />
                </label>
                <label className={styles.countryField}>
                  <span>Nationality</span>
                  <div className={styles.countryControl}>
                    <Globe2 size={16} />
                    <input value={artifactForm.nationality || ''} onChange={event => updateArtifactField('nationality', event.target.value)} placeholder="Search country" autoComplete="country-name" />
                    <b>{resolveCountrySignal(artifactForm.nationality)?.code || artifactForm.nationalityCode || 'ISO'}</b>
                  </div>
                  <div className={styles.countrySuggestionRail}>
                    {searchSovereignCountries(artifactForm.nationality, 6).map(country => (
                      <button key={country.code} type="button" onClick={() => applyCountrySelection('artifact', country)}>
                        <span>{country.name}</span>
                        <small>{country.code}</small>
                      </button>
                    ))}
                  </div>
                </label>
                <label>
                  <span>Residential Address</span>
                  <div className={styles.addressControl}>
                    <input value={artifactForm.address || ''} onChange={event => updateArtifactField('address', event.target.value)} placeholder="Residential address" autoComplete="street-address" />
                    <button type="button" onClick={() => openAddressInMaps('artifact')}>
                      <MapPin size={14} /> Map
                    </button>
                  </div>
                  <small className={styles.addressMeta}>
                    {artifactAddressPosture.status.replace(/_/g, ' ')} // {artifactAddressPosture.source.replace(/_/g, ' ')} // {artifactAddressPosture.coordinatesReady ? `${artifactAddressPosture.latitude}, ${artifactAddressPosture.longitude}` : 'coordinates pending'}
                  </small>
                  {buildAddressSuggestions(artifactForm.address, artifactForm.nationality || artifactForm.countryCode).length > 0 && (
                    <div className={styles.addressSuggestionRail}>
                      {buildAddressSuggestions(artifactForm.address, artifactForm.nationality || artifactForm.countryCode).map(suggestion => (
                        <button key={suggestion.id} type="button" onClick={() => applyAddressSuggestion('artifact', suggestion)}>
                          <MapPin size={13} />
                          <span>{suggestion.label}</span>
                          <small>{suggestion.confidence.replace(/_/g, ' ')}</small>
                        </button>
                      ))}
                    </div>
                  )}
                </label>
                <label>
                  <span>Address Latitude</span>
                  <input type="number" step="0.000001" value={artifactForm.addressLatitude || ''} onChange={event => updateArtifactField('addressLatitude', event.target.value)} placeholder="-26.2041" />
                </label>
                <label>
                  <span>Address Longitude</span>
                  <input type="number" step="0.000001" value={artifactForm.addressLongitude || ''} onChange={event => updateArtifactField('addressLongitude', event.target.value)} placeholder="28.0473" />
                </label>
                <label>
                  <span>ID / Passport</span>
                  <input value={artifactForm.identityNumber || ''} onChange={event => setArtifactForm(previous => ({ ...previous, identityNumber: event.target.value }))} placeholder="Identity verification reference" />
                </label>
                <label>
                  <span>Personal Email</span>
                  <input type="email" value={artifactForm.personalEmail || ''} onChange={event => setArtifactForm(previous => ({ ...previous, personalEmail: event.target.value }))} placeholder="name@example.com" />
                </label>
                <label>
                  <span>Role / Appointment Title</span>
                  <input list="wilsy-hr-role-options" value={artifactForm.roleTitle || ''} onChange={event => updateArtifactField('roleTitle', event.target.value)} placeholder="Search role title" />
                </label>
                <label>
                  <span>Department</span>
                  <input list="wilsy-hr-department-options" value={artifactForm.department || ''} onChange={event => setArtifactForm(previous => ({ ...previous, department: event.target.value }))} placeholder="Search department" />
                </label>
                <label>
                  <span>Start Date</span>
                  <input type="date" value={normalizeDateInputValue(artifactForm.startDate)} onChange={event => setArtifactForm(previous => ({ ...previous, startDate: event.target.value }))} />
                </label>
                <label>
                  <span>Employment Type</span>
                  <select value={artifactForm.employmentType || ''} onChange={event => setArtifactForm(previous => ({ ...previous, employmentType: event.target.value }))}>
                    {EMPLOYMENT_TYPE_OPTIONS.map(option => <option key={option} value={option}>{option}</option>)}
                  </select>
                </label>
                <label className={styles.moneyField}>
                  <span>Base Remuneration</span>
                  <div>
                    <b>ZAR</b>
                    <input type="number" min="0" step="100" value={artifactForm.baseSalary || ''} onChange={event => updateArtifactField('baseSalary', event.target.value)} placeholder="0.00" />
                  </div>
                </label>
                <label>
                  <span>Payroll Country</span>
                  <select value={artifactForm.payrollCountry || 'ZA'} onChange={event => updateArtifactField('payrollCountry', event.target.value)}>
                    {PAYROLL_COUNTRY_OPTIONS.map(option => <option key={option} value={option}>{option}</option>)}
                  </select>
                </label>
                <label>
                  <span>Pay Day</span>
                  <input type="number" min="1" max="28" value={artifactForm.payDay || ZA_PAYROLL_2027.defaultPayDay} onChange={event => updateArtifactField('payDay', event.target.value)} />
                </label>
                <label>
                  <span>Pay Frequency</span>
                  <select value={artifactForm.payFrequency || ''} onChange={event => updateArtifactField('payFrequency', event.target.value)}>
                    {PAY_FREQUENCY_OPTIONS.map(option => <option key={option} value={option}>{option}</option>)}
                  </select>
                </label>
                <label>
                  <span>Benefits / Allowances</span>
                  <div className={styles.benefitPackageControl}>
                    <Heart size={16} />
                    <input list="wilsy-hr-benefit-options" value={artifactForm.benefits || ''} onChange={event => updateArtifactField('benefits', event.target.value)} placeholder="Search benefit package" />
                    <b>{resolveBenefitPackage(artifactForm.benefits).isPackage ? 'PACK' : 'PLAN'}</b>
                  </div>
                  <div className={styles.benefitPackageRail}>
                    {BENEFIT_OPTIONS.slice(0, 8).map(option => {
                      const packagePlan = resolveBenefitPackage(option);
                      return (
                        <button key={option} type="button" onClick={() => applyBenefitPackageSelection('artifact', option)}>
                          <strong>{packagePlan.name}</strong>
                          <small>{packagePlan.items.length || 1} lines // {formatMoney(packagePlan.plans.reduce((total, plan) => total + Number(plan.employerDefault || 0), 0))} employer</small>
                        </button>
                      );
                    })}
                  </div>
                </label>
                <label className={styles.moneyField}>
                  <span>Commission / Variable Pay</span>
                  <div>
                    <b>ZAR</b>
                    <input type="number" min="0" step="100" value={artifactForm.variablePay || ''} onChange={event => updateArtifactField('variablePay', event.target.value)} placeholder="0.00" />
                  </div>
                </label>
                <label className={styles.moneyField}>
                  <span>Taxable Benefits</span>
                  <div>
                    <b>ZAR</b>
                    <input type="number" min="0" step="100" value={artifactForm.taxableBenefits || ''} onChange={event => updateArtifactField('taxableBenefits', event.target.value)} placeholder="0.00" />
                  </div>
                </label>
                <label className={styles.moneyField}>
                  <span>Benefit Deductions</span>
                  <div>
                    <b>ZAR</b>
                    <input type="number" min="0" step="100" value={artifactForm.benefitDeductions || ''} onChange={event => updateArtifactField('benefitDeductions', event.target.value)} placeholder="0.00" />
                  </div>
                </label>
                <label className={styles.moneyField}>
                  <span>Other Deductions</span>
                  <div>
                    <b>ZAR</b>
                    <input type="number" min="0" step="100" value={artifactForm.otherDeductions || ''} onChange={event => updateArtifactField('otherDeductions', event.target.value)} placeholder="0.00" />
                  </div>
                </label>
                <article className={styles.benefitMathPanel} data-state={artifactRemunerationMath.grossPay ? 'ready' : 'risk'}>
                  <span>Remuneration Engine // {artifactRemunerationMath.payrollEngine}</span>
                  <strong>{formatMoney(artifactRemunerationMath.netPay)} net salary</strong>
                  <small>Gross {formatMoney(artifactRemunerationMath.grossPay)} // PAYE {formatMoney(artifactRemunerationMath.employeeTax)} // UIF {formatMoney(artifactRemunerationMath.uifEmployee)} // Pay date {artifactRemunerationMath.plannedPayDate}</small>
                  <div>
                    <b>Base {formatMoney(artifactRemunerationMath.baseSalary)}</b>
                    <b>{artifactRemunerationMath.benefitPlanName}</b>
                    <b>{artifactRemunerationMath.benefitPackage?.items?.length || 0} benefit lines</b>
                    <b>{formatMoney(artifactRemunerationMath.totalDeductions)} deductions</b>
                    <b>{formatMoney(artifactRemunerationMath.employerExposure)} employer exposure</b>
                  </div>
                </article>
                <label>
                  <span>Remuneration Effective Date</span>
                  <input type="date" value={normalizeDateInputValue(artifactForm.effectiveDate)} onChange={event => setArtifactForm(previous => ({ ...previous, effectiveDate: event.target.value }))} />
                </label>
                <label>
                  <span>Reporting Line</span>
                  <input list="wilsy-hr-manager-options" value={artifactForm.reportingLine || ''} onChange={event => setArtifactForm(previous => ({ ...previous, reportingLine: event.target.value }))} placeholder="Select manager or executive sponsor" />
                </label>
                <label>
                  <span>Workplace Model</span>
                  <select value={artifactForm.workplace || ''} onChange={event => setArtifactForm(previous => ({ ...previous, workplace: event.target.value }))}>
                    <option value="">Select workplace</option>
                    {WORKPLACE_OPTIONS.map(option => <option key={option} value={option}>{option}</option>)}
                  </select>
                </label>
                <label>
                  <span>Probation</span>
                  <input value={artifactForm.probation || ''} onChange={event => setArtifactForm(previous => ({ ...previous, probation: event.target.value }))} placeholder="3 months" />
                </label>
                <label>
                  <span>Authorized Signatory</span>
                  <input value={artifactForm.signatoryName || ''} onChange={event => setArtifactForm(previous => ({ ...previous, signatoryName: event.target.value }))} placeholder="Authorized signatory" />
                </label>
                {artifactRequiresRelations && (
                  <>
                    <article className={styles.artifactTemplatePanel} data-template={artifactForm.artifactType}>
                      <span>Employee Relations Evidence</span>
                      <strong>Record the incident, policy breach, corrective action, employee response and hearing/review path before issuing the document.</strong>
                      <div>
                        <small>Evidence-led</small>
                        <small>Employee response</small>
                        <small>HR authorization</small>
                      </div>
                    </article>
                    <label>
                      <span>Incident Date</span>
                      <input type="date" value={normalizeDateInputValue(artifactForm.incidentDate)} onChange={event => setArtifactForm(previous => ({ ...previous, incidentDate: event.target.value }))} />
                    </label>
                    <label>
                      <span>Policy / Duty Breached</span>
                      <input value={artifactForm.policyBreach || ''} onChange={event => setArtifactForm(previous => ({ ...previous, policyBreach: event.target.value }))} placeholder="Policy, duty or KPI breached" />
                    </label>
                    <label>
                      <span>Incident Summary</span>
                      <input value={artifactForm.incidentSummary || ''} onChange={event => setArtifactForm(previous => ({ ...previous, incidentSummary: event.target.value }))} placeholder="Evidence-backed summary" />
                    </label>
                    <label>
                      <span>Corrective Action</span>
                      <input value={artifactForm.correctiveAction || ''} onChange={event => setArtifactForm(previous => ({ ...previous, correctiveAction: event.target.value }))} placeholder="Expected correction or sanction" />
                    </label>
                    <label>
                      <span>Employee Response</span>
                      <input value={artifactForm.employeeResponse || ''} onChange={event => setArtifactForm(previous => ({ ...previous, employeeResponse: event.target.value }))} placeholder="Employee response or pending response" />
                    </label>
                    <label>
                      <span>Hearing / Review Date</span>
                      <input type="date" value={normalizeDateInputValue(artifactForm.hearingDate || artifactForm.reviewDate)} onChange={event => setArtifactForm(previous => ({ ...previous, hearingDate: event.target.value, reviewDate: event.target.value }))} />
                    </label>
                    <label>
                      <span>Outcome / Next Step</span>
                      <input value={artifactForm.outcome || ''} onChange={event => setArtifactForm(previous => ({ ...previous, outcome: event.target.value }))} placeholder="Review, suspension, final warning, dismissal..." />
                    </label>
                  </>
                )}
                <datalist id="wilsy-hr-role-options">{roleOptions.map(option => <option key={option} value={option} />)}</datalist>
                <datalist id="wilsy-hr-department-options">{departmentOptions.map(option => <option key={option} value={option} />)}</datalist>
                <datalist id="wilsy-hr-benefit-options">{BENEFIT_OPTIONS.map(option => <option key={option} value={option} />)}</datalist>
                <datalist id="wilsy-hr-manager-options">{managerOptions.map(option => <option key={option} value={option} />)}</datalist>
              </div>
              <footer>
                <button type="button" onClick={() => setShowArtifactModal(false)}>Cancel</button>
                <button type="button" data-primary="true" onClick={generateArtifact} disabled={isRefreshing}>
                  <CheckCircle size={15} /> Generate And Review
                </button>
              </footer>
            </section>
          </div>
        )}

        {showHiringCommand && hiringCommand.kind === 'candidateCreate' && <style>{`
          .wilsyCandidateIntake, .wilsyCandidateIntake h2, .wilsyCandidateIntake h3,
          .wilsyCandidateIntake label, .wilsyCandidateIntake label span, .wilsyCandidateIntake p,
          .wilsyCandidateIntake small {color:#17304f !important;-webkit-text-fill-color:#17304f !important;text-transform:none !important;letter-spacing:normal !important;}
          .wilsyCandidateIntake {background:#fff !important;color:#17304f !important;}
          .wilsyCandidateIntake > header {padding:14px 21px !important;min-height:75px !important;}
          .wilsyCandidateIntake > header h2 {display:block !important;color:#102744 !important;-webkit-text-fill-color:#102744 !important;font-size:22px !important;line-height:1.25 !important;font-weight:800 !important;opacity:1 !important;visibility:visible !important;margin:4px 0 0 !important;}
          .wilsyCandidateIntake > header span {font-size:11px !important;text-transform:none !important;letter-spacing:normal !important;}
          .wilsyCandidateIntake .wilsyCandidateIntro {display:grid;gap:6px;padding:0 0 13px;border-bottom:1px solid #dce5ef;}
          .wilsyCandidateIntake .wilsyCandidateIntro h3 {font-size:17px !important;line-height:1.35;font-weight:800;}
          .wilsyCandidateIntake .wilsyCandidateIntro p {font-size:13px;line-height:1.55;margin:0;}
          .wilsyCandidateIntake .wilsyCandidateIntro .wilsyCandidateStep {color:#315e99 !important;-webkit-text-fill-color:#315e99 !important;font-weight:750;font-size:11px;}
          .wilsyCandidateIntake .wilsyCandidateSectionTitle {display:grid;gap:3px;padding:3px 0 0;}
          .wilsyCandidateIntake .wilsyCandidateSectionTitle h3 {font-size:15px !important;font-weight:800;}
          .wilsyCandidateIntake .wilsyCandidateSectionTitle p, .wilsyCandidateIntake .wilsyCandidateHelper {font-size:12px;line-height:1.55;color:#526982 !important;-webkit-text-fill-color:#526982 !important;}
          .wilsyCandidateIntake .wilsyCandidateRole {display:grid;gap:9px;}
          .wilsyCandidateIntake .wilsyCandidateField {display:grid;align-content:start;gap:5px;font-size:13px;font-weight:700;line-height:1.4;}
          .wilsyCandidateIntake .wilsyCandidateField span {font-weight:700;}
          .wilsyCandidateIntake .wilsyCandidateField input, .wilsyCandidateIntake .wilsyCandidateField select {width:100%;min-height:45px;border:1px solid #9eb3cf !important;border-radius:8px;background:#fff !important;color:#17304f !important;-webkit-text-fill-color:#17304f !important;padding:9px 12px !important;font-size:14px !important;font-weight:500;}
          .wilsyCandidateIntake .wilsyCandidateField input::placeholder {color:#63768e !important;-webkit-text-fill-color:#63768e !important;}
          .wilsyCandidateIntake .wilsyCandidateField small {font-weight:500;font-size:11px !important;color:#526982 !important;-webkit-text-fill-color:#526982 !important;}
          .wilsyCandidateIntake .wilsyCandidateField input:focus-visible, .wilsyCandidateIntake .wilsyCandidateField select:focus-visible {outline:3px solid #2563eb;outline-offset:2px;}
          .wilsyCandidateIntake .wilsyCandidateRoleDetail {display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;padding:10px 12px;border:1px solid #b5dec9;border-radius:8px;background:#f0fdf6;color:#164934;font-size:12px;}
          .wilsyCandidateIntake .wilsyCandidateRoleDetail strong {color:#164934 !important;-webkit-text-fill-color:#164934 !important;}
          .wilsyCandidateIntake .wilsyCandidateRoleDetail span {color:#285a49 !important;-webkit-text-fill-color:#285a49 !important;}
          .wilsyCandidateIntake .wilsyCandidateVerified {font-weight:750;}
          .wilsyCandidateIntake .wilsyCandidatePrivacy {display:flex;align-items:flex-start;gap:10px;padding:10px 12px;border:1px solid #d4e1f1;border-radius:9px;background:#f7fafe;}
          .wilsyCandidateIntake .wilsyCandidatePrivacy svg {color:#17457d;flex:none;margin-top:2px;}
          .wilsyCandidateIntake .wilsyCandidatePrivacy p {font-size:12px;line-height:1.55;margin:0;color:#405b79 !important;-webkit-text-fill-color:#405b79 !important;}
          .wilsyCandidateIntake .wilsyCandidatePrivacy strong {color:#183d64 !important;-webkit-text-fill-color:#183d64 !important;}

          .wilsyCandidateIntake {width:min(1000px,calc(100vw - 36px)) !important;max-height:min(90dvh,860px) !important;padding:0 !important;display:flex !important;flex-direction:column !important;overflow:hidden !important;border-radius:16px !important;box-shadow:0 24px 80px #081a3460 !important;}
          .wilsyCandidateIntake > header {flex-shrink:0;margin:0 !important;padding:16px 24px !important;border-bottom:1px solid #d7e2f0 !important;background:#f7faff;}
          .wilsyCandidateIntake > header span {color:#285991 !important;-webkit-text-fill-color:#285991 !important;}
          .wilsyCandidateIntake > header button {color:#1b3555 !important;border:1px solid #b6c8db !important;}
          .wilsyCandidateIntake > form {display:grid !important;grid-template-columns:repeat(2,minmax(0,1fr)) !important;column-gap:20px !important;row-gap:12px !important;overflow-y:auto !important;overscroll-behavior:contain !important;min-height:0 !important;padding:18px 24px 0 !important;align-content:start !important;}
          .wilsyCandidateIntake .wilsyCandidateIntro,.wilsyCandidateIntake .wilsyCandidateRole,
          .wilsyCandidateIntake .wilsyCandidateSectionTitle,.wilsyCandidateIntake .wilsyCandidatePrivacy,
          .wilsyCandidateIntake .wilsyApplicantPhone,.wilsyCandidateIntake > form > footer {grid-column:1/-1 !important;}
          .wilsyCandidateIntake .wilsyCandidateIntro {gap:3px !important;padding-bottom:10px !important;}
          .wilsyCandidateIntake .wilsyCandidateIntro h3 {font-size:20px !important;color:#163452 !important;}
          .wilsyCandidateIntake .wilsyCandidateIntro p {font-size:13px !important;max-width:75ch;}
          .wilsyCandidateIntake .wilsyCandidateSectionTitle {padding-top:0 !important;}
          .wilsyCandidateIntake .wilsyCandidateRole {gap:6px !important;}
          .wilsyCandidateIntake .wilsyCandidateRoleDetail {padding:8px 10px !important;}
          .wilsyCandidateIntake .wilsyCandidateField {min-width:0 !important;}
          .wilsyCandidateIntake .wilsyApplicantPhone {display:grid;gap:7px;margin:0;padding:13px 15px;background:#f5f8fc;border:1px solid #cad8e9;border-radius:11px;}
          .wilsyCandidateIntake .wilsyApplicantPhoneHeading {display:flex;align-items:baseline;gap:10px;}
          .wilsyCandidateIntake .wilsyApplicantPhoneHeading strong {font-size:14px;color:#163452;}
          .wilsyCandidateIntake .wilsyApplicantPhoneHeading span {font-size:11px;color:#49617b;}
          .wilsyCandidateIntake .wilsyApplicantPhoneControls {display:grid;grid-template-columns:minmax(240px,0.92fr) minmax(260px,1.08fr);gap:14px;}
          .wilsyCandidateIntake .wilsyApplicantCountry,.wilsyCandidateIntake .wilsyApplicantNumber {display:grid;gap:5px;min-width:0;}
          .wilsyCandidateIntake .wilsyApplicantCountry label,.wilsyCandidateIntake .wilsyApplicantNumber label {font-size:12px;font-weight:750;color:#173451;}
          .wilsyCandidateIntake .wilsyApplicantCountry input,.wilsyCandidateIntake .wilsyApplicantCountry select,
          .wilsyCandidateIntake .wilsyApplicantNumber input {height:42px;width:100%;border:1px solid #9eb3cf;border-radius:8px;background:white;color:#17304f;-webkit-text-fill-color:#17304f;padding:9px 11px;min-width:0;}
          .wilsyCandidateIntake .wilsyApplicantCountry {grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);}
          .wilsyCandidateIntake .wilsyApplicantCountry label {grid-column:1/-1;}
          .wilsyCandidateIntake .wilsyApplicantNumberGroup {display:flex;align-items:center;gap:0;min-height:42px;}
          .wilsyCandidateIntake .wilsyApplicantNumberGroup span {padding:11px 12px;border:1px solid #9eb3cf;border-radius:8px 0 0 8px;background:#e4edf8;color:#173451;font-size:13px;font-weight:800;white-space:nowrap;}
          .wilsyCandidateIntake .wilsyApplicantNumberGroup input {border-radius:0 8px 8px 0;border-left:0;}
          .wilsyCandidateIntake .wilsyApplicantPhoneHelp {font-size:12px;color:#49617b;line-height:1.45;}
          .wilsyCandidateIntake .wilsyApplicantPhoneError {font-size:12px;color:#a12424;font-weight:750;line-height:1.45;}
          .wilsyCandidateIntake .wilsyApplicantPhone input:focus-visible,.wilsyCandidateIntake .wilsyApplicantPhone select:focus-visible {outline:3px solid #2563eb;outline-offset:2px;}
          .wilsyCandidateIntake .wilsyCandidatePrivacy {margin-top:1px !important;}
          .wilsyCandidateIntake .wilsyCandidateCommandStatus {grid-column:1/-1;font-size:12px;font-weight:700;line-height:1.5;padding:11px 13px;border:1px solid #d7c18a;border-radius:9px;background:#fff8e8;color:#78350f !important;-webkit-text-fill-color:#78350f !important;}
          .wilsyCandidateIntake .wilsyCandidateCommandStatus[data-tone=error] {border-color:#f0a9a9;background:#fff1f1;color:#991b1b !important;-webkit-text-fill-color:#991b1b !important;}
          .wilsyCandidateIntake .wilsyCandidateCommandStatus[data-tone=verified] {border-color:#a6d9b5;background:#edfcf2;color:#166534 !important;-webkit-text-fill-color:#166534 !important;}

          .wilsyCandidateIntake > form > footer {position:sticky !important;bottom:0 !important;z-index:3 !important;background:#fff !important;margin:0 -24px !important;padding:13px 24px !important;border-top:1px solid #d7e2f0 !important;box-shadow:0 -7px 15px #102f5412;}
          .wilsyCandidateIntake > form > footer button:not([data-primary=true]) {background:#fff !important;color:#173451 !important;border-color:#b2c5d9 !important;}
          .wilsyCandidateIntake [role=alert] {color:#a12424 !important;-webkit-text-fill-color:#a12424 !important;}
          @media(max-width:680px){.wilsyCandidateIntake {max-height:96dvh !important;width:calc(100vw - 16px) !important;}.wilsyCandidateIntake > form {grid-template-columns:1fr !important;padding:12px 15px 0 !important;}.wilsyCandidateIntake .wilsyApplicantPhoneControls {grid-template-columns:1fr;}.wilsyCandidateIntake .wilsyApplicantCountry{grid-template-columns:1fr 1fr;}.wilsyCandidateIntake > form > footer {margin:0 -15px !important;padding:10px 15px !important;}}
          .wilsyCandidateIntake > form {gap:14px !important;padding-top:15px !important;}
          .wilsyCandidateIntake > form > footer button {min-height:43px;font-size:13px !important;text-transform:none !important;letter-spacing:normal !important;}
          .wilsyCandidateIntake > form > footer [data-primary=true] {background:#1c46a7 !important;color:#fff !important;-webkit-text-fill-color:#fff !important;}
          @media(max-width:640px){.wilsyCandidateIntake > header {padding:12px 15px !important;}.wilsyCandidateIntake > form {padding:14px !important;}}
        `}</style>}

        <style>{`
          .wilsyDirectorDecisionQueue .wilsyDirectorDecisionLabel{color:#173451!important;-webkit-text-fill-color:#173451!important;text-transform:none!important;letter-spacing:normal!important}
          .wilsyDirectorDecisionQueue button:not(.wilsyInterviewQueuePrimary){color:#173c70!important;-webkit-text-fill-color:#173c70!important;background:#fff!important}
          .wilsyDirectorDecisionQueue button:focus-visible{outline:2px solid #2563eb!important;outline-offset:2px!important}
          .wilsyInterviewQueuePrimary:not(:disabled){background:#173c70!important;border-color:#173c70!important;color:#fff!important;-webkit-text-fill-color:#fff!important}
          .wilsyInterviewQueuePrimary:focus-visible{outline:2px solid #2563eb!important;outline-offset:2px!important}
        `}</style>

        {showHiringCommand && hiringCommand.kind==='candidateTransition' && <style>{`
          .wilsyScreeningDecision{background:#fff!important;color:#173451!important;max-width:760px!important;width:min(760px,calc(100vw - 20px))!important;max-height:min(92dvh,740px)!important;display:flex!important;flex-direction:column!important;overflow:hidden!important;min-height:0!important}
          .wilsyScreeningDecision>header{flex:0 0 auto!important;margin:0!important}
          .wilsyScreeningDecision>form{flex:1 1 auto!important;min-height:0!important;overflow-y:auto!important;overscroll-behavior:contain!important;scroll-padding-block:16px!important;padding-bottom:0!important}
          .wilsyScreeningDecision>form>footer{position:sticky!important;bottom:0!important;margin-top:auto!important;box-shadow:0 -6px 16px #102f5414!important}
          .wilsyScreeningDecision .screeningProgress{font-size:12px!important;line-height:1.5!important;color:#365270!important;-webkit-text-fill-color:#365270!important;margin:0!important}
          .wilsyScreeningDecision .screeningEvidence input[type=file]{display:block!important;width:100%!important;max-width:100%!important;min-height:44px!important;padding:9px!important;border-radius:8px!important;background:#fff!important;color:#173451!important}
          .wilsyScreeningDecision .screeningEvidence input[type=file]::file-selector-button{padding:7px 10px!important;margin-right:10px!important;background:#eaf2fe!important;color:#173c70!important;border:1px solid #9eb3ca!important;border-radius:6px!important;cursor:pointer!important}
          .wilsyScreeningDecision .screeningEvidenceActions button{background:#173c70!important;color:#fff!important;-webkit-text-fill-color:#fff!important;border-color:#173c70!important}
          .wilsyScreeningDecision .screeningEvidenceActions button:disabled{background:#e7edf4!important;color:#4c6078!important;-webkit-text-fill-color:#4c6078!important;border-color:#c1cfdf!important}
          .wilsyScreeningDecision .screeningEvidenceActions{display:flex!important;align-items:center!important;justify-content:flex-start!important;flex-wrap:wrap!important;column-gap:12px!important;row-gap:8px!important}
          .wilsyScreeningDecision .screeningEvidenceActions .screeningVerified{display:inline-flex!important;align-items:center!important;gap:6px!important;min-height:38px!important;font-size:13px!important;font-weight:700!important;white-space:nowrap!important}
          .wilsyScreeningDecision .screeningEvidenceActions .screeningDocumentView{min-width:150px!important;min-height:38px!important}
          .wilsyScreeningDecision .screeningEvidenceActions .screeningDocumentView{display:inline-flex!important;align-items:center!important;justify-content:center!important;gap:7px!important;min-height:38px!important;padding:7px 13px!important;background:#edf4fc!important;color:#15395f!important;-webkit-text-fill-color:#15395f!important;border:1px solid #8eabc9!important;border-radius:7px!important;font-size:13px!important;font-weight:700!important;box-shadow:none!important}
          .wilsyScreeningDecision .screeningReason textarea{width:100%!important;box-sizing:border-box!important}
          .wilsyScreeningDecision .screeningChoices label{flex-direction:column!important;gap:6px!important;min-height:64px!important}
          .wilsyScreeningDecision .screeningChoices span{text-align:center!important}
          .wilsyScreeningDecision .screeningChoices input{margin:0!important}
          .wilsyScreeningDecision .screeningFooter{grid-column:1/-1!important;display:flex!important;align-items:center!important;gap:10px!important;justify-content:space-between!important;flex-wrap:wrap!important}
          .wilsyScreeningDecision .screeningFooterNote{flex:1 1 230px!important;font-size:12px!important;color:#365270!important;-webkit-text-fill-color:#365270!important}
          .wilsyScreeningDecision .screeningFooterActions{display:flex!important;gap:8px!important;margin-left:auto!important}
          @media(max-height:680px){.wilsyScreeningDecision{max-height:calc(100dvh - 20px)!important}.wilsyScreeningDecision>header{padding:9px 14px!important}.wilsyScreeningDecision>form{gap:8px!important}}
          @media(prefers-reduced-motion:reduce){.wilsyScreeningDecision *{scroll-behavior:auto!important}}
          .wilsyScreeningDecision>header{padding:12px 17px!important;background:linear-gradient(90deg,#edf4ff,#fff)!important;border-bottom:1px solid #dae5f1}
          .wilsyScreeningDecision>header :is(span,h2){color:#173451!important;-webkit-text-fill-color:#173451!important;text-transform:none!important}
          .wilsyScreeningDecision>form{padding:12px 17px 0!important;gap:11px!important;grid-template-columns:minmax(0,1fr)!important}
          .wilsyScreeningDecision :is(label,legend){color:#173451!important;-webkit-text-fill-color:#173451!important;font-size:13px!important;text-transform:none!important;letter-spacing:normal!important;font-weight:750!important}
          .wilsyScreeningDecision :is(textarea,input){color:#173451!important;-webkit-text-fill-color:#173451!important;background:#fff!important;border:1px solid #9eb3ca!important}
          .wilsyScreeningDecision textarea::placeholder{color:#526781!important;-webkit-text-fill-color:#526781!important;opacity:1!important}
          .wilsyScreeningDecision button{background:#fff!important;color:#173c70!important;-webkit-text-fill-color:#173c70!important;border:1px solid #9eb3ca!important;text-transform:none!important;letter-spacing:normal!important;font-weight:700!important}
          .wilsyScreeningDecision button:disabled{opacity:.55!important}
          .wilsyScreeningDecision :is(button,input,textarea):focus-visible{outline:3px solid #2563eb!important;outline-offset:2px!important}
          .wilsyScreeningDecision .screeningContext{display:flex;flex-wrap:wrap;align-items:center;gap:12px;padding:10px 12px;background:#f1f6ff;border:1px solid #d3e3f6;border-radius:8px}
          .wilsyScreeningDecision .screeningContext strong{font-size:14px;color:#173451!important;-webkit-text-fill-color:#173451!important}
          .wilsyScreeningDecision .screeningContext span{font-size:12px;color:#405a76!important;-webkit-text-fill-color:#405a76!important}
          .wilsyScreeningDecision .screeningOutcomes{border:0;padding:0;margin:0;min-width:0}
          .wilsyScreeningDecision .screeningChoices{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:7px;margin:7px 0}
          .wilsyScreeningDecision .screeningChoices label{display:flex;align-items:center;justify-content:center;gap:7px;padding:9px;min-height:46px;text-align:center;border:1px solid #9eb3ca;border-radius:8px;background:#eff7ff;cursor:pointer}
          .wilsyScreeningDecision .screeningChoices input{width:15px;height:15px;flex:none;accent-color:#1d4ed8}
          .wilsyScreeningDecision .screeningChoices label[data-choice=SCREENING],.wilsyScreeningDecision .screeningChoices label[data-choice=INTERVIEW],.wilsyScreeningDecision .screeningChoices label[data-choice=REFERENCE_CHECK],.wilsyScreeningDecision .screeningChoices label[data-choice=SELECTED]{background:#eaf8ef;border-color:#9fcfaf}
          .wilsyScreeningDecision .screeningChoices label[data-choice=DECLINED]{background:#fff0f1;border-color:#eeb6bd}
          .wilsyScreeningDecision .screeningChoices label[data-choice=WITHDRAWN]{background:#fff6e5;border-color:#e7c583}
          .wilsyScreeningDecision .screeningChoices label[data-selected=true]{outline:2px solid #1d4ed8}
          .wilsyScreeningDecision .screeningChoices span{color:#173451!important;-webkit-text-fill-color:#173451!important;font-size:12px!important}
          .wilsyScreeningDecision .screeningOutcomes>p,.wilsyScreeningDecision .screeningEvidence p{font-size:12px;color:#526781!important;-webkit-text-fill-color:#526781!important;line-height:1.45}
          .wilsyScreeningDecision .screeningEvidence{display:grid;gap:7px;padding:10px 12px;border:1px solid #d7e3ef;border-radius:8px;background:#f8fafc}
          .wilsyScreeningDecision .screeningEvidenceHeading{display:flex;justify-content:space-between;gap:8px;align-items:center}
          .wilsyScreeningDecision .screeningReportTitle{display:block!important;color:#183451!important;-webkit-text-fill-color:#183451!important;text-shadow:none!important;opacity:1!important;font-size:15px!important;font-weight:800!important;text-transform:none!important;letter-spacing:normal!important}
          .wilsyScreeningDecision strong.screeningReportTitle{color:#173451!important;-webkit-text-fill-color:#173451!important;text-shadow:none!important;opacity:1!important;font-size:15px!important;text-transform:none!important;letter-spacing:normal!important}
          .wilsyScreeningDecision [data-screening-identity-help]{font-size:12px!important;text-transform:none!important;letter-spacing:normal!important;line-height:1.4!important;color:#526781!important;-webkit-text-fill-color:#526781!important}
          .wilsyScreeningDecision .screeningEvidenceHeading strong{color:#173451!important;-webkit-text-fill-color:#173451!important}
          .wilsyScreeningDecision .screeningEvidenceHeading span{color:#92400e!important;-webkit-text-fill-color:#92400e!important}
          .wilsyScreeningDecision .screeningEvidenceHeading span[data-verified=true],.wilsyScreeningDecision .screeningVerified{color:#166534!important;-webkit-text-fill-color:#166534!important}
          .wilsyScreeningDecision .screeningEvidenceActions{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
          .wilsyScreeningDecision .screeningEvidenceActions button{min-height:36px;padding:6px 10px}
          .wilsyScreeningDecision .screeningReason{display:grid;gap:5px}
          .wilsyScreeningDecision .screeningReason textarea{padding:9px 11px;border-radius:8px;min-height:80px;resize:vertical}
          .wilsyScreeningDecision>form>footer{position:sticky;bottom:0;background:#fff!important;margin:0 -17px!important;padding:10px 17px!important;border-top:1px solid #d8e3ef;z-index:2}
          .wilsyScreeningDecision>form>footer [data-primary=true]{background:#173c70!important;color:#fff!important;-webkit-text-fill-color:#fff!important;border-color:#173c70!important}
          .wilsyScreeningDecision>form>footer [data-primary=true]:disabled{background:#dce5ef!important;color:#475569!important;-webkit-text-fill-color:#475569!important}
          @media(max-width:640px){.wilsyScreeningDecision .screeningChoices{grid-template-columns:1fr}.wilsyScreeningDecision>form{padding:10px 12px 0!important}.wilsyScreeningDecision>form>footer{margin:0 -12px!important;padding:10px 12px!important}}
          /* HR screening work-first contract: these final overrides win over legacy
             oversized modal/card rules without changing EOS authorization. */
          .wilsyScreeningDecision>header{padding:9px 14px!important;min-height:0!important;gap:8px!important}
          .wilsyScreeningDecision>header>div{display:grid!important;gap:2px!important;margin:0!important}
          .wilsyScreeningDecision>header>div>span{font-size:11px!important;line-height:1.3!important;letter-spacing:normal!important;text-transform:none!important;font-weight:600!important}
          .wilsyScreeningDecision>header h2{font-size:18px!important;line-height:1.2!important;letter-spacing:-.02em!important;font-weight:750!important;margin:0!important;text-transform:none!important}
          .wilsyScreeningDecision>form{display:flex!important;flex-direction:column!important;align-items:stretch!important;min-width:0!important;min-height:0!important;padding:10px 14px 0!important;gap:9px!important}
          .wilsyScreeningDecision>form>*{flex:0 0 auto!important;min-width:0!important;max-width:100%!important;box-sizing:border-box!important}
          .wilsyScreeningDecision>form>footer{max-width:none!important;margin:0 -14px!important;padding:10px 14px!important}
          .wilsyScreeningDecision .screeningContext{display:flex!important;flex-wrap:wrap!important;align-items:center!important;align-content:center!important;height:auto!important;min-height:34px!important;max-height:none!important;overflow:visible!important;box-sizing:border-box!important;padding:6px 10px!important;gap:5px 10px!important;background:#f3f7fc!important;border-radius:7px!important}
          .wilsyScreeningDecision .screeningContext strong{min-width:0!important;max-width:100%!important;overflow-wrap:anywhere!important;font-size:13px!important;line-height:1.35!important;font-weight:750!important;text-transform:none!important}
          .wilsyScreeningDecision .screeningContext span{min-width:0!important;max-width:100%!important;overflow-wrap:anywhere!important;font-size:12px!important;line-height:1.35!important;padding:2px 7px!important;border-radius:999px!important;background:#e4ecf7!important;color:#294768!important;-webkit-text-fill-color:#294768!important;text-transform:none!important;letter-spacing:normal!important}
          .wilsyScreeningDecision .screeningOutcomes{display:block!important;min-width:0!important;min-height:min-content!important;overflow:visible!important}
          .wilsyScreeningDecision .screeningOutcomes>legend{font-size:13px!important;line-height:1.35!important;margin-bottom:2px!important}
          .wilsyScreeningDecision .screeningChoices{gap:7px!important;margin:5px 0!important;grid-template-columns:repeat(3,minmax(0,1fr))!important}
          .wilsyScreeningDecision .screeningChoices label{display:flex!important;flex-direction:row!important;align-items:center!important;justify-content:center!important;gap:8px!important;min-height:54px!important;padding:8px 10px!important;box-sizing:border-box!important;text-align:left!important;border-radius:8px!important}
          .wilsyScreeningDecision .screeningChoices label>input{width:16px!important;height:16px!important;min-height:16px!important;min-width:16px!important;max-height:16px!important;padding:0!important;margin:0!important;flex:0 0 16px!important}
          .wilsyScreeningDecision .screeningChoices label>span{font-size:13px!important;line-height:1.3!important;text-align:left!important;font-weight:700!important;text-transform:none!important;letter-spacing:normal!important}
          .wilsyScreeningDecision .screeningChoices label[data-selected=true]{outline:2px solid #1d4ed8!important;outline-offset:1px!important}
          .wilsyScreeningDecision .screeningGeneratedStatus{display:grid!important;gap:3px!important;padding:2px 0!important;background:transparent!important;border:0!important}
          .wilsyScreeningDecision .screeningGeneratedStatus span{display:block!important;font-size:12px!important;line-height:1.4!important;letter-spacing:normal!important;text-transform:none!important;opacity:1!important;font-weight:500!important;color:var(--wilsy-status-neutral-text,#173451)!important;-webkit-text-fill-color:var(--wilsy-status-neutral-text,#173451)!important}
          .wilsyScreeningDecision .screeningGeneratedStatus span[data-tone=attention]{color:var(--wilsy-status-attention-text,#92400e)!important;-webkit-text-fill-color:var(--wilsy-status-attention-text,#92400e)!important}
          .wilsyScreeningDecision .screeningGeneratedStatus span[data-tone=success]{color:var(--wilsy-status-success-text,#166534)!important;-webkit-text-fill-color:var(--wilsy-status-success-text,#166534)!important}
          .wilsyScreeningDecision .screeningGeneratedStatus span[data-tone=progress]{color:var(--wilsy-status-progress-text,#1e40af)!important;-webkit-text-fill-color:var(--wilsy-status-progress-text,#1e40af)!important}
          .wilsyScreeningDecision .screeningGeneratedStatus span[data-tone=danger]{color:var(--wilsy-status-danger-text,#991b1b)!important;-webkit-text-fill-color:var(--wilsy-status-danger-text,#991b1b)!important}
          /* WILSY compact evidence action contract: desktop density, touch-safe targets. */
          .wilsyScreeningDecision .screeningEvidenceActions{column-gap:8px!important;row-gap:6px!important}
          .wilsyScreeningDecision .screeningEvidenceActions>button,.wilsyScreeningDecision .screeningEvidenceActions>button.screeningDocumentView{display:inline-flex!important;align-items:center!important;justify-content:center!important;gap:6px!important;width:auto!important;min-width:0!important;max-width:100%!important;height:auto!important;min-height:32px!important;padding:5px 10px!important;box-sizing:border-box!important;border:1px solid #9eb3ca!important;border-radius:6px!important;font-size:13px!important;line-height:20px!important;font-weight:600!important;letter-spacing:normal!important;text-transform:none!important;white-space:normal!important;box-shadow:none!important}
          .wilsyScreeningDecision .screeningEvidenceActions>button:not(.screeningDocumentView){background:#173c70!important;color:#fff!important;-webkit-text-fill-color:#fff!important;border-color:#173c70!important}
          .wilsyScreeningDecision .screeningEvidenceActions>button.screeningDocumentView{background:#fff!important;color:#15395f!important;-webkit-text-fill-color:#15395f!important}
          .wilsyScreeningDecision .screeningEvidenceActions>button:not(.screeningDocumentView):hover:not(:disabled){background:#102e57!important;border-color:#102e57!important}
          .wilsyScreeningDecision .screeningEvidenceActions>button.screeningDocumentView:hover:not(:disabled){background:#edf4fc!important}
          .wilsyScreeningDecision .screeningEvidenceActions>button:disabled{opacity:1!important;background:#e7edf4!important;color:#4c6078!important;-webkit-text-fill-color:#4c6078!important;border-color:#c1cfdf!important;cursor:not-allowed!important}
          .wilsyScreeningDecision .screeningEvidenceActions>button:focus-visible{outline:2px solid #2563eb!important;outline-offset:2px!important}
          @media(pointer:coarse){.wilsyScreeningDecision .screeningEvidenceActions>button,.wilsyScreeningDecision .screeningEvidenceActions>button.screeningDocumentView{min-height:44px!important}}
          .wilsyScreeningDecision .screeningCustodyGuidance{display:block!important;font-size:12px!important;line-height:1.4!important;font-weight:400!important;letter-spacing:normal!important;text-transform:none!important;color:#526781!important;-webkit-text-fill-color:#526781!important;opacity:1!important}
          @media(max-width:640px){.wilsyScreeningDecision>header{padding:8px 12px!important}.wilsyScreeningDecision>header h2{font-size:17px!important}.wilsyScreeningDecision>form{padding:9px 12px 0!important}.wilsyScreeningDecision>form>footer{margin:0 -12px!important;padding:10px 12px!important}.wilsyScreeningDecision .screeningChoices{grid-template-columns:1fr!important}.wilsyScreeningDecision .screeningChoices label{justify-content:flex-start!important;min-height:44px!important}}
          @media(max-height:680px){.wilsyScreeningDecision>header{padding:8px 12px!important}.wilsyScreeningDecision>form{gap:7px!important}}
        `}</style>}
        {showHiringCommand && hiringCommand.scopeKey === tenantScopeKey && (
          <div className={styles.hrModal} role="dialog" aria-modal="true" aria-label={hiringCommand.kind === 'candidateCreate' ? 'Add candidate' : 'Python EOS hiring command'}>
            <section data-wilsy-scorecard-modal={hiringCommand.kind==='candidateScorecard'?'true':undefined}
              className={hiringCommand.kind === 'candidateCreate' ? 'wilsyCandidateIntake' : hiringCommand.kind === 'candidateTransition' ? 'wilsyScreeningDecision' : undefined}>
              {hiringCommand.kind==='candidateScorecard'&&<style>{`
                [data-wilsy-scorecard-modal="true"] {background:#f7faff !important;color:#153654 !important;max-height:calc(100vh - 28px);overflow:auto}
                [data-wilsy-scorecard-modal="true"] header h2,[data-wilsy-scorecard-modal="true"] header span,[data-wilsy-scorecard-modal="true"] p,[data-wilsy-scorecard-modal="true"] label,[data-wilsy-scorecard-modal="true"] small {color:#153654 !important;-webkit-text-fill-color:#153654 !important;text-transform:none !important;letter-spacing:normal !important}
                [data-wilsy-scorecard-modal="true"] > header > div > .wilsyModuleContextBadge {display:inline-flex !important;align-items:center !important;gap:6px !important;width:max-content !important;max-width:100% !important;padding:4px 9px !important;border:1px solid #d3deea !important;border-radius:999px !important;background:#e8eef4 !important;color:#0b1f3a !important;-webkit-text-fill-color:#0b1f3a !important;font-size:11px !important;font-weight:750 !important;line-height:1.35 !important;letter-spacing:normal !important;text-transform:none !important}
                [data-wilsy-scorecard-modal="true"] > header > div > .wilsyModuleContextBadge svg {color:#0b1f3a !important;stroke:#0b1f3a !important}
                [data-wilsy-scorecard-modal="true"] footer button[data-primary="true"] {background:#173c70 !important;border:1px solid #173c70 !important;color:#fff !important;-webkit-text-fill-color:#fff !important;opacity:1 !important;text-transform:none !important;letter-spacing:normal !important}
                [data-wilsy-scorecard-modal="true"] footer button:not([data-primary="true"]) {background:#fff !important;color:#173c70 !important;-webkit-text-fill-color:#173c70 !important;border:1px solid #9bb0c8 !important}
                [data-wilsy-scorecard-modal="true"] button:focus-visible,[data-wilsy-scorecard-modal="true"] textarea:focus-visible,[data-wilsy-scorecard-modal="true"] select:focus-visible {outline:3px solid #2563eb !important;outline-offset:2px !important}
              `}</style>}
              <header>
                <div>
                  <span className="wilsyModuleContextBadge"><ShieldCheck size={16} /> People · Hiring</span>
                  <h2>{hiringCommand.kind === 'candidateCreate' ? 'Add candidate' : hiringCommand.kind === 'candidateScorecard' ? 'Record interview scorecard' : hiringCommand.kind === 'candidateTransition' ? (hiringCommand.item?.stage==='APPLIED'?'Begin candidate screening':hiringCommand.item?.stage==='SCREENING'?'Review screening outcome':hiringCommand.item?.stage==='INTERVIEW'?'Review completed interview':'Review application') : hiringCommand.kind === 'offerCreate' ? 'Prepare employment offer' : hiringCommand.kind === 'offerSubmit' ? 'Request independent approval' : hiringCommand.kind === 'offerDecision' ? 'Independent offer decision' : 'Send approved offer'}</h2>
                </div>
                <button type="button" disabled={hiringCommandState.status === 'PENDING' || ['UPLOADING', 'VERIFYING'].includes(candidateEvidenceState.status)} onClick={() => { setShowHiringCommand(false); setHiringCommand({ kind: '', item: null, scopeKey: null }); setHiringForm({}); candidateEvidenceOperationRef.current = null; setCandidateEvidenceState(createEmptyCandidateEvidenceState()); }} aria-label="Close hiring command"><X size={16} /></button>
              </header>
              <form className={styles.hrFormGrid} onSubmit={(event) => { event.preventDefault(); void saveHiringCommand(); }}>
                {hiringCommand.kind === 'candidateCreate' && <>
                  <div className="md:col-span-2" role={applicantReadiness.state==='BLOCKED'?'alert':'status'}
                    style={{border:'1px solid '+(applicantReadiness.state==='BLOCKED'?'#e0b0b0':'#bed3e9'),
                      background:applicantReadiness.state==='BLOCKED'?'#fff1f2':'#f0f7ff',
                      borderRadius:8,padding:'9px 12px',fontSize:12,color:applicantReadiness.state==='BLOCKED'?'#991b1b':'#173c70'}}>
                    <strong style={{display:'block',fontSize:12}}>
                      {applicantReadiness.state==='BLOCKED'?'Protected applicant intake blocked'
                        :applicantReadiness.state==='CONFIGURED_UNVERIFIED'?'Encryption configuration present · final admission still verified by EOS'
                        :applicantReadiness.state==='DENIED'?'Applicant readiness access denied'
                        :applicantReadiness.state==='CHECKING'?'Checking protected applicant custody…':'Protected applicant custody not verified'}
                    </strong>
                    {applicantReadiness.state==='BLOCKED'
                      ? 'EOS needs a dedicated applicant KMS key and AWS region configured by an authorized platform operator. Do not collect personal details until resolved.'
                      : applicantReadiness.state==='CONFIGURED_UNVERIFIED'
                      ? 'The platform is configured; only successful encrypted creation and persisted readback confirm custody.'
                      : applicantReadiness.state==='CHECKING'
                      ? 'The system is checking the authoritative configuration before enabling submission.'
                      : 'EOS could not verify applicant-custody readiness. No permission or protected storage is inferred.'}
                    {['BLOCKED','UNAVAILABLE'].includes(applicantReadiness.state)
                      &&<button type="button" style={{marginLeft:10,padding:'5px 9px',border:'1px solid #9bb0c8',borderRadius:6,color:'#173c70',background:'#fff'}}
                        onClick={()=>setApplicantReadinessRefresh(x=>x+1)}>Recheck encryption</button>}
                  </div>
                  {applicantReadiness.state==='CONFIGURED_UNVERIFIED'&&<>
                  <div className="wilsyCandidateIntro md:col-span-2">
                    <p className="wilsyCandidateStep">Candidate intake · New application</p>
                    <h3>Register applicant</h3>
                    <p>Link an approved role, capture the applicant’s details and submit to the protected candidate register.</p>
                  </div>
                  <div className="wilsyCandidateRole md:col-span-2">
                    <label className="wilsyCandidateField" htmlFor="wilsy-candidate-requisition">
                      <span>Hiring for <span aria-hidden="true">*</span></span>
                      <select id="wilsy-candidate-requisition" required
                        value={hiringForm.requisition_id || ''}
                        onChange={event=>setHiringForm(previous=>({...previous,requisition_id:event.target.value}))}>
                        <option value="">Choose an approved role</option>
                        {hiringApprovedRoles.map(role=><option key={role.id} value={role.id}>
                          {role.title} · {role.department||'Department unavailable'}
                        </option>)}
                      </select>
                    </label>
                    {hiringApprovedRoles.filter(role=>role.id===hiringForm.requisition_id).map(role=>
                      <div key={role.id} className="wilsyCandidateRoleDetail" role="status">
                        <span className="wilsyCandidateVerified">Approved requisition</span>
                        <strong>{role.title}</strong>
                        <span>{role.department||'Department unavailable'} · {role.id}</span>
                      </div>)}
                    <p className="wilsyCandidateHelper">Only currently verified approved requisitions for this employer are available.</p>
                  </div>
                  <div className="wilsyCandidateSectionTitle md:col-span-2">
                    <h3>Applicant details</h3>
                    <p>Record only information supplied by this applicant.</p>
                  </div>
                  <label className="wilsyCandidateField md:col-span-2" htmlFor="wilsy-candidate-source">
                    <span>How did this person apply? <span aria-hidden="true">*</span></span>
                    <select id="wilsy-candidate-source" required value={hiringForm.source||''}
                      onChange={event=>setHiringForm(previous=>({...previous,source:event.target.value}))}>
                      <option value="">Choose application source</option>
                      {[
                        ['CAREERS_PORTAL','Careers portal'],
                        ['CAREER_SITE','Company careers site'],
                        ['REFERRAL','Employee or professional referral'],
                        ['AGENCY','Recruitment agency'],
                        ['LINKEDIN','LinkedIn'],
                        ['DIRECT','Direct application'],
                        ['OTHER','Other source'],
                      ].map(([value,label])=><option key={value} value={value}>{label}</option>)}
                    </select>
                    <small>Application source is recorded for audit.</small>
                  </label>
                  <label className="wilsyCandidateField" htmlFor="wilsy-candidate-given">
                    <span>Given name <span aria-hidden="true">*</span></span>
                    <input id="wilsy-candidate-given" required autoComplete="off" maxLength={240}
                      placeholder="As provided by applicant"
                      value={hiringForm.legal_given_name||''}
                      onChange={event=>setHiringForm(previous=>({...previous,legal_given_name:event.target.value}))}/>
                  </label>
                  <label className="wilsyCandidateField" htmlFor="wilsy-candidate-family">
                    <span>Family name <span aria-hidden="true">*</span></span>
                    <input id="wilsy-candidate-family" required autoComplete="off" maxLength={240}
                      placeholder="As provided by applicant"
                      value={hiringForm.legal_family_name||''}
                      onChange={event=>setHiringForm(previous=>({...previous,legal_family_name:event.target.value}))}/>
                  </label>
                  <label className="wilsyCandidateField" htmlFor="wilsy-candidate-email">
                    <span>Email address <span aria-hidden="true">*</span></span>
                    <input id="wilsy-candidate-email" type="email" required autoComplete="off"
                      maxLength={254} inputMode="email" placeholder="name@example.com"
                      value={hiringForm.contact_email||''}
                      onChange={event=>setHiringForm(previous=>({...previous,contact_email:event.target.value}))}/>
                  </label>
                  <HrApplicantPhoneField country={hiringForm.contact_phone_country||'ZA'}
                    value={hiringForm.contact_phone||''}
                    onCountryChange={code=>setHiringForm(previous=>({...previous,contact_phone_country:code}))}
                    onChange={value=>setHiringForm(previous=>({...previous,contact_phone:value}))}/>
                  <div className="wilsyCandidatePrivacy md:col-span-2">
                    <ShieldCheck size={17} aria-hidden />
                    <p><strong>Protected candidate record.</strong> EOS encrypts personal details. Confirm that the employer’s recruitment privacy notice and lawful collection requirements have been met.</p>
                  </div>
                  </>}
                </>}
                {hiringCommand.kind==='candidateTransition' && <>
                  {hiringCommand.kind==='candidateTransition' && <div className="screeningContext md:col-span-2">
                    <strong>{hiringApprovedRoles.find(role=>role.id===hiringCommand.item?.requisition_id)?.title||'Candidate application'}</strong>
                    <span>Current stage: {String(hiringCommand.item?.stage||'').replaceAll('_',' ').toLowerCase().replace(/\b\w/g,c=>c.toUpperCase())}</span>
                  </div>}
                  {hiringCommand.kind==='candidateTransition' && <fieldset className="screeningOutcomes md:col-span-2">
                    <legend>What should happen next?</legend>
                    {hiringCommand.item?.stage==='REFERENCE_CHECK'&&!hiringCommand.selectionApproval&&
                      <p role="status" className="screeningProgress">Selection approval is not yet verified. An active tenant HR Director must record the independent decision in Interview review and selection. Candidate advancement appears here only after EOS confirms the approval against the current candidate revision and immutable panel evidence.</p>}
                    <div className="screeningChoices">
                      {({APPLIED:['SCREENING','DECLINED','WITHDRAWN'],
                        SCREENING:['INTERVIEW','DECLINED','WITHDRAWN'],
                        INTERVIEW:['REFERENCE_CHECK','DECLINED','WITHDRAWN'],
                        REFERENCE_CHECK:hiringCommand.selectionApproval?['SELECTED','DECLINED','WITHDRAWN']:['DECLINED','WITHDRAWN']}[hiringCommand.item?.stage]||[]).map(stage=>
                        <label key={stage} data-choice={stage} data-selected={hiringForm.target_stage===stage}>
                          <input type="radio" name="candidate-screening-outcome" required value={stage}
                            checked={hiringForm.target_stage===stage}
                            onChange={()=>{
                              if (hiringForm.target_stage===stage) return;
                              candidateEvidenceOperationRef.current=null;
                              setCandidateEvidenceState(createEmptyCandidateEvidenceState());
                              setHiringForm(previous=>({...previous,target_stage:stage}));
                            }}/>
                          <span>{({SCREENING:'Start screening',INTERVIEW:'Move to interview stage',REFERENCE_CHECK:'Record completed interview',
                            SELECTED:'Select candidate',DECLINED:'Decline application',WITHDRAWN:'Record withdrawal'})[stage]}</span>
                        </label>)}
                    </div>
                    <p className="screeningProgress">Step 1 of 3 · Choose an outcome. Next, record reasons and verify evidence.</p>
                    <p>{hiringForm.target_stage==='DECLINED'?'This closes the application. Record an objective decision reason and supporting evidence.'
                      :hiringForm.target_stage==='WITHDRAWN'?'Only choose this if the candidate has withdrawn; retain the withdrawal instruction.'
                      :hiringForm.target_stage==='SELECTED'?'This action is enabled only from an evidence-bound HR Director approval read back from EOS. EOS revalidates the approver, decision, panel and reference evidence.'
                      :'Use evidence relevant to this decision. EOS verifies custody; advancing the candidate does not book an interview.'}</p>
                  </fieldset>}
                  {hiringCommand.kind==='candidateTransition' && <label className="screeningReason md:col-span-2">
                    <span className="screeningProgress">Step 2 of 3 · Record your job-related decision.</span>
                    <span>{hiringForm.target_stage==='DECLINED'?'Reason for declining':hiringForm.target_stage==='WITHDRAWN'?'Withdrawal details':'Decision notes'} *</span>
                    <HiringDecisionNotesEditor
                      value={hiringForm.reason||''}
                      maxLength={2000}
                      rows={5}
                      label={hiringForm.target_stage==='DECLINED'?'Reason for declining':hiringForm.target_stage==='WITHDRAWN'?'Withdrawal details':'Decision notes'}
                      placeholder={hiringForm.target_stage==='WITHDRAWN'?'Record the candidate instruction':hiringForm.target_stage==='DECLINED'?'Record a job-related reason':'Document what was reviewed and why the application can progress'}
                      onChange={nextValue=>{
                        if(hiringForm.screening_report_reason){
                          setCandidateEvidenceState(createEmptyCandidateEvidenceState());
                        }
                        setHiringForm(previous=>({
                          ...previous,reason:nextValue,
                          evidence_reference:hiringForm.screening_report_reason?'':previous.evidence_reference,
                          evidence_fingerprint:hiringForm.screening_report_reason?'':previous.evidence_fingerprint,
                          screening_report_reason:'',screening_report_source:'',
                        }));
                      }}/>
                    {hiringCommand.item?.stage==='SCREENING' && hiringForm.target_stage==='INTERVIEW' && <small style={{fontSize:12,color:'#173451',WebkitTextFillColor:'#173451',textTransform:'none'}}>Decision notes: {screeningNotesLength} characters · minimum 60</small>}
                  </label>}
                  {hiringCommand.item?.stage==='SCREENING' && hiringForm.target_stage==='INTERVIEW' &&
                    <div className="md:col-span-2" style={{display:'grid',gap:8,padding:'11px 13px',border:'1px solid #bfd1e5',borderRadius:8,background:'#f7fbff'}}>
                      <strong className="screeningReportTitle" style={{display:'block',color:'#173451',WebkitTextFillColor:'#173451',fontSize:15,fontWeight:800,letterSpacing:'normal',textTransform:'none',opacity:1}}>Create screening report in WILSY</strong>
                      <p style={{fontSize:13,color:'#405a73'}}>WILSY prepares and stores a screening assessment from the material and job-related findings you enter. A human reviewer must verify those findings and authorize the outcome; WILSY does not independently approve or reject applicants.</p>
                      <div role="status" aria-live="polite" style={{display:'grid',gap:5,background:'#fff',border:'1px solid #d8e4ef',borderRadius:7,padding:'9px 11px',textTransform:'none'}}>
                        <strong style={{color:'#183451',WebkitTextFillColor:'#183451',fontSize:13,fontWeight:750,textTransform:'none',letterSpacing:'normal'}}>Candidate and reviewer</strong>
                        <span style={{fontSize:13,lineHeight:1.45,textTransform:'none',letterSpacing:'normal',color:screeningIdentity.status==='VERIFIED'?'#166534':'#92400e',WebkitTextFillColor:screeningIdentity.status==='VERIFIED'?'#166534':'#92400e'}}>
                          {screeningIdentity.status==='VERIFIED'
                            ? screeningIdentity.record.candidate_given_name+' '+screeningIdentity.record.candidate_family_name+' · Reviewer: '+screeningIdentity.record.reviewer_display_name
                            : screeningIdentity.status==='LOADING'?'Checking EOS identities…'
                            : screeningIdentity.status==='ROUTE_UNAVAILABLE'
                              ? candidateEvidenceState.status==='VERIFIED'
                                ? 'A new name-enriched report is unavailable in this EOS session. Your existing verified screening assessment remains available for review and an authorized decision.'
                                : 'This EOS session does not yet support name-enriched report generation. Existing evidence is unaffected; keep the session running.'
                            : screeningIdentity.status==='DENIED'?'EOS did not authorize this protected-name read for the selected capacity.'
                            : 'Protected candidate or reviewer identity could not be verified by EOS.'}
                        </span>
                        {screeningIdentity.status!=='VERIFIED' && screeningIdentity.status!=='LOADING' &&
                          <button type="button" onClick={()=>setScreeningIdentityRefresh(value=>value+1)}
                            style={{justifySelf:'start',minHeight:34,padding:'5px 10px',border:'1px solid #9db4ce',borderRadius:6,background:'#fff',color:'#173451',WebkitTextFillColor:'#173451',fontSize:12,fontWeight:700,textTransform:'none'}}>Retry identity check</button>}
                        <span data-screening-identity-help style={{fontSize:12,lineHeight:1.4,color:'#526781',WebkitTextFillColor:'#526781',textTransform:'none',letterSpacing:'normal'}}>
                          {candidateEvidenceState.status==='VERIFIED' && screeningIdentity.status!=='VERIFIED'
                            ? 'You can view the already-verified PDF and, if authorized, submit the screening decision. Only generating a new named report is blocked.'
                            : 'Names are read from authorized EOS records. An account label is not independent legal-name proof.'}
                        </span>
                      </div>
                      <label style={{fontSize:13,color:'#183451',display:'grid',gap:5}}>Material reviewed
                        <select value={hiringForm.screening_source||''}
                          onChange={event=>{
                            if(hiringForm.screening_report_reason)setCandidateEvidenceState(createEmptyCandidateEvidenceState());
                            setHiringForm(previous=>({
                              ...previous,screening_source:event.target.value,
                              evidence_reference:hiringForm.screening_report_reason?'':previous.evidence_reference,
                              evidence_fingerprint:hiringForm.screening_report_reason?'':previous.evidence_fingerprint,
                              screening_report_reason:'',screening_report_source:'',
                            }));
                          }} style={{minHeight:40,background:'#fff',color:'#173451',border:'1px solid #9bb3ce',padding:7,borderRadius:7}}>
                          <option value="">Choose material reviewed</option>
                          <option value="Candidate CV and application">Candidate CV and application</option>
                          <option value="Qualifications against approved role criteria">Qualifications against approved role criteria</option>
                          <option value="Portfolio or work samples">Portfolio or work samples</option>
                          <option value="Structured telephone screening">Structured telephone screening</option>
                        </select>
                      </label>
                      <label style={{fontSize:13,color:'#183451',display:'grid',gap:5}}>Role-fit assessment *
                        <select value={hiringForm.screening_role_fit||''} onChange={event=>{
                          if(hiringForm.screening_report_reason)setCandidateEvidenceState(createEmptyCandidateEvidenceState());
                          setHiringForm(previous=>({...previous,screening_role_fit:event.target.value,screening_report_reason:'',
                            evidence_reference:'',evidence_fingerprint:''}));
                        }} style={{minHeight:40,color:'#173451',background:'#fff',border:'1px solid #9bb3ce',padding:7,borderRadius:7}}>
                          <option value="">Choose documented finding</option>
                          <option value="MEETS">Requirements provisionally met</option>
                          <option value="PARTIAL">Partially met — verification needed</option>
                          <option value="NOT_ESTABLISHED">Not established by available evidence</option>
                        </select>
                      </label>
                      <label style={{fontSize:13,color:'#183451',display:'grid',gap:5}}>Evidence gaps and outstanding checks *
                        <textarea rows={2} value={hiringForm.screening_outstanding||''}
                          placeholder="State missing or unverified criteria, or document why no further gaps were identified."
                          onChange={event=>{
                            if(hiringForm.screening_report_reason)setCandidateEvidenceState(createEmptyCandidateEvidenceState());
                            setHiringForm(previous=>({...previous,screening_outstanding:event.target.value,screening_report_reason:'',
                              evidence_reference:'',evidence_fingerprint:''}));
                          }} style={{color:'#173451',background:'#fff',border:'1px solid #9bb3ce',padding:9,borderRadius:7}}/>
                      </label>
                      <div id="screening-report-readiness" role="status" aria-live="polite" style={{fontSize:12,lineHeight:1.5,textTransform:'none',color:'var(--wilsy-status-attention-text, #92400e)',WebkitTextFillColor:'var(--wilsy-status-attention-text, #92400e)'}}>
                        {screeningReportBlockers.length>0 ? screeningReportBlockers.map(reason=><div key={reason}>{reason}</div>) : <span style={{color:'#173451',WebkitTextFillColor:'#173451'}}>Required report fields completed. Prepare the assessment for review and evidence verification.</span>}
                      </div>
                      <button type="button" onClick={generateScreeningReport}
                        disabled={screeningReportBlockers.length>0} aria-describedby="screening-report-readiness"
                        style={{justifySelf:'start',minHeight:40,padding:'8px 12px',border:0,borderRadius:8,color:'#fff',background:'#173c70',fontWeight:750}}>Prepare screening report from findings</button>
                      <small className="screeningCustodyGuidance">Reviewer-authored record only. EOS verifies document custody, authorization and the stage decision separately.</small>
                    </div>}
                  {hiringCommand.item?.stage==='REFERENCE_CHECK' && hiringForm.target_stage==='SELECTED'
                    ? <div className="screeningEvidence md:col-span-2" role="status" aria-live="polite">
                        <div className="screeningEvidenceHeading"><strong>Selection approval evidence</strong><span data-tone="success">Read directly from EOS</span></div>
                        <p style={{fontSize:13,lineHeight:1.5,color:'#29445e',margin:'4px 0 9px'}}>
                          EOS revalidates the current HR Director approval, candidate revision, completed interview and immutable panel fingerprints in the same transaction as this stage transition. The approval is the supporting evidence; do not upload a duplicate document.
                        </p>
                      </div>
                    : hiringCommand.item?.stage==='INTERVIEW' && hiringForm.target_stage==='REFERENCE_CHECK'
                    ? <div className="screeningEvidence md:col-span-2" role="status" aria-live="polite">
                        <div className="screeningEvidenceHeading"><strong>Interview completion evidence</strong><span data-tone="success">Read directly from EOS</span></div>
                        <p style={{fontSize:13,lineHeight:1.5,color:'#29445e',margin:'4px 0 9px'}}>
                          WILSY automatically verifies the completed interview session, every assigned panel recommendation, and each matching immutable scorecard against the current candidate and interview revisions. No duplicate document upload is required. EOS records the evidence fingerprint with this transition.
                        </p>
                      </div>
                    : <div className="screeningEvidence md:col-span-2" aria-label="Required protected application evidence">
                    <p className="screeningProgress">Step 3 of 3 · Select and verify supporting evidence.</p>
                    <div className="screeningEvidenceHeading"><strong>{hiringForm.target_stage==='SCREENING'?'Application evidence':hiringForm.target_stage==='INTERVIEW'?'Screening assessment':hiringForm.target_stage==='REFERENCE_CHECK'?'Interview completion evidence':hiringForm.target_stage==='SELECTED'?'Reference-check evidence':'Decision evidence'}</strong>
                      {candidateEvidenceState.status!=='VERIFIED' && !candidateEvidenceState.file && <span role="status" data-verified={false}>Required</span>}
                    </div>
                    {candidateEvidenceState.status!=='VERIFIED' && !(hiringForm.screening_report_reason && hiringForm.target_stage==='INTERVIEW' && candidateEvidenceState.file) && <p style={{fontSize:13,lineHeight:1.5,color:'#29445e',margin:'4px 0 9px'}}>
                      {hiringForm.target_stage==='SCREENING'
                        ? 'Attach the CV, application or qualifications used to open screening. This does not prove screening is complete.'
                        : hiringForm.target_stage==='INTERVIEW'
                        ? 'Attach a completed screening checklist, skills assessment or shortlisting decision tied to the approved role criteria. The CV alone is not a screening outcome; you will schedule the interview next.'
                        : hiringForm.target_stage==='REFERENCE_CHECK'
                        ? 'Attach the completed interview assessment or panel decision. EOS also requires a recorded completed interview session.'
                        : hiringForm.target_stage==='SELECTED'
                        ? 'Attach a completed reference-check report or documented role-related selection assessment.'
                        : 'Attach the withdrawal instruction or job-related decision record that supports closing the application.'}
                    </p>}
                    {candidateEvidenceState.status==='VERIFIED'
                      ? <div className="screeningGeneratedStatus" role="status" aria-live="polite">
                          <span data-tone="success">EOS evidence verified</span>
                          {candidateEvidenceState.verifiedFilename && <span data-tone="neutral">{candidateEvidenceState.verifiedFilename}{Number.isSafeInteger(candidateEvidenceState.verifiedByteLength) ? ' · '+candidateEvidenceState.verifiedByteLength.toLocaleString('en-US')+' bytes' : ''}</span>}
                          <span data-tone="neutral">SHA3-512 integrity matched</span>
                        </div>
                      : hiringForm.screening_report_reason && hiringForm.target_stage==='INTERVIEW' && candidateEvidenceState.file
                      ? <div className="screeningGeneratedStatus" role="status" aria-live="polite">
                          <span data-tone="success">Assessment generated</span>
                          <span data-tone="neutral">{candidateEvidenceState.file.name} · {candidateEvidenceState.file.size.toLocaleString('en-US')} bytes</span>
                          {candidateEvidenceState.status==='VERIFIED'
                            ? <span data-tone="success">EOS evidence verified</span>
                            : ['UPLOADING','VERIFYING'].includes(candidateEvidenceState.status)
                              ? <span data-tone="progress">EOS evidence verification in progress</span>
                              : ['DENIED','UNAVAILABLE','UNCERTAIN','MISSING','UNVERIFIED'].includes(candidateEvidenceState.status)
                                ? <span data-tone="danger">EOS evidence verification not confirmed</span>
                                : <span data-tone="attention">EOS evidence verification required</span>}
                        </div>
                      : <label><span>{hiringForm.target_stage==='SCREENING'?'Application document':hiringForm.target_stage==='INTERVIEW'?'Screening report or checklist':hiringForm.target_stage==='REFERENCE_CHECK'?'Completed interview assessment':hiringForm.target_stage==='SELECTED'?'Reference-check report':'Decision supporting document'} *</span>
                          <input type="file" accept=".pdf,.doc,.docx,.jpg,.jpeg,.png,application/pdf,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document,image/jpeg,image/png"
                            disabled={['UPLOADING','VERIFYING','VERIFIED','DENIED'].includes(candidateEvidenceState.status)}
                            onChange={selectCandidateEvidenceFile}/>
                        </label>}
                    {candidateEvidenceState.file && !(hiringForm.screening_report_reason && hiringForm.target_stage==='INTERVIEW') && <p>Selected: {candidateEvidenceState.file.name}</p>}
                    <div className="screeningEvidenceActions">
                      {hiringForm.screening_report_reason && hiringForm.target_stage==='INTERVIEW' && candidateEvidenceState.status==='SELECTED' && candidateEvidenceState.file?.type==='application/pdf' &&
                        <button type="button" onClick={previewGeneratedScreeningAssessment}
                          className="screeningDocumentView" aria-label="Preview generated screening assessment PDF"><FileText size={16} aria-hidden="true"/> Preview PDF</button>}
                      {candidateEvidenceState.status!=='VERIFIED' && <button type="button"
                        disabled={!candidateEvidenceState.file||candidateEvidenceState.status!=='SELECTED'}
                        onClick={()=>void verifyCandidateEvidence({upload:true})}>
                        {candidateEvidenceState.status==='UPLOADING'?'Uploading…':candidateEvidenceState.detail?.startsWith('Document upload was rejected')?'Retry upload':'Upload and verify evidence'}</button>}
                      {candidateEvidenceState.status==='UNVERIFIED' && <button type="button"
                        onClick={()=>void verifyCandidateEvidence()}>Recheck custody</button>}
                      {candidateEvidenceState.status==='VERIFIED' && hiringForm.target_stage==='INTERVIEW' && hiringForm.screening_report_reason &&
                        <button type="button" onClick={()=>void viewVerifiedScreeningAssessment()}
                          className="screeningDocumentView" aria-label="View verified screening assessment PDF"><FileText size={16} aria-hidden="true"/> View assessment</button>}
                    </div>
                    {hiringForm.screening_report_reason && hiringForm.target_stage==='INTERVIEW' && <div className="screeningGeneratedStatus"><span data-tone={hiringCommandState.status==='PENDING'?'progress':'attention'}>{hiringCommandState.status==='PENDING'?'Recording screening decision…':candidateEvidenceState.status==='VERIFIED'?'Ready for screening decision':'Screening decision pending'}</span>{candidateEvidenceState.status==='VERIFIED' && hiringCommandState.status!=='PENDING' && <span data-tone="attention">Review the assessment and confirm progression to interview.</span>}</div>}
                    {candidateEvidenceState.detail && candidateEvidenceState.status!=='VERIFIED' && !(hiringForm.screening_report_reason && hiringForm.target_stage==='INTERVIEW' && candidateEvidenceState.status==='SELECTED') && <p role={['UNVERIFIED','UNAVAILABLE','DENIED','UNCERTAIN','MISSING'].includes(candidateEvidenceState.status)||candidateEvidenceState.detail.startsWith('Evidence upload failed')?'alert':'status'}>{candidateEvidenceState.detail}</p>}
                  </div>}
                </>}
                {hiringCommand.kind==='candidateScorecard' && <>
                  <p className="md:col-span-2 text-sm text-slate-700">
                    Complete the approved role-specific scorecard. WILSY OS records ratings and criterion-level observations directly in the immutable interview ledger. External documents are optional supporting material, not a prerequisite.
                  </p>
                  <HrInterviewScoreInput tenantId={tenantId} principalId={principalId}
                    scopeKey={tenantScopeKey} candidate={hiringCommand.item}
                    value={hiringForm} onChange={setHiringForm}/>
                </>}
                {hiringCommand.kind === 'offerCreate' && <>
                  <section className={styles.offerSourceSummary} aria-label="Verified candidate and requisition">
                    <div className={styles.offerSourceHeading}>
                      <span>Verified offer source</span>
                      <span className={styles.offerSourceStatus}>Approved requisition</span>
                    </div>
                    <h3>{hiringForm.position_title || 'Position pending source verification'}</h3>
                    <p>Candidate <strong>{hiringForm.candidate_id}</strong></p>
                    <p>Requisition <strong>{hiringForm.requisition_id}</strong></p>
                    <small>Candidate and role details are read from EOS and cannot be changed in offer preparation.</small>
                  </section>
                  <label><span>Offer reference <em className={styles.offerRequiredMark} aria-hidden="true">*</em></span><input readOnly required maxLength={180} value={hiringForm.offer_id || ''}/><small className={styles.offerFieldHelp}>Draft reference · confirmed when EOS saves the offer.</small></label>
                  <label><span>Candidate ID <em className={styles.offerRequiredMark} aria-hidden="true">*</em></span><input readOnly required maxLength={180} value={hiringForm.candidate_id || ''}/></label>
                  <label><span>Approved requisition ID <em className={styles.offerRequiredMark} aria-hidden="true">*</em></span><input readOnly required maxLength={180} value={hiringForm.requisition_id || ''}/></label>
                  <label><span>Position title <em className={styles.offerRequiredMark} aria-hidden="true">*</em></span><input readOnly required maxLength={180} value={hiringForm.position_title || ''}/></label>
                  <label><span>Employment type <em className={styles.offerRequiredMark} aria-hidden="true">*</em></span><select required value={hiringForm.employment_type || ''} onChange={(event) => setHiringForm((previous) => ({ ...previous, employment_type: event.target.value }))}><option value="" disabled>Select employment type</option>{!['PERMANENT','FIXED_TERM','TEMPORARY','CASUAL','LEARNERSHIP','FULL_TIME','PART_TIME','VARIABLE_HOURS'].includes(hiringForm.employment_type) && hiringForm.employment_type ? <option value={hiringForm.employment_type}>Current approved value · {hiringForm.employment_type}</option> : null}{[{value:'PERMANENT',label:'Permanent'},{value:'FIXED_TERM',label:'Fixed-term'},{value:'TEMPORARY',label:'Temporary'},{value:'CASUAL',label:'Casual / seasonal'},{value:'LEARNERSHIP',label:'Learnership'},{value:'FULL_TIME',label:'Full-time (existing requisition value)'},{value:'PART_TIME',label:'Part-time (existing requisition value)'},{value:'VARIABLE_HOURS',label:'Variable hours (existing requisition value)'}].map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}</select><small className={styles.offerFieldHelp}>Choose the contract arrangement recorded for the approved requisition. EOS rejects an offer that differs from the approved role; change the requisition through its governed workflow first.</small></label>
                  <label><span>Work location <em className={styles.offerRequiredMark} aria-hidden="true">*</em></span><input required maxLength={180} value={hiringForm.work_location || ''} onChange={(event) => setHiringForm((previous) => ({ ...previous, work_location: event.target.value }))}/></label>
                  <label><span>Currency <em className={styles.offerRequiredMark} aria-hidden="true">*</em></span><input required pattern="[A-Z]{3}" maxLength={3} value={hiringForm.currency || ''} onChange={(event) => setHiringForm((previous) => ({ ...previous, currency: event.target.value.toUpperCase() }))}/></label>
                  <label><span>Gross base compensation ({hiringForm.currency || 'ZAR'} · {hiringForm.pay_frequency || 'MONTHLY'}) <em className={styles.offerRequiredMark} aria-hidden="true">*</em></span><div className="flex items-center gap-2"><strong className="text-sm text-slate-700">{hiringForm.currency === 'ZAR' ? 'R' : hiringForm.currency}</strong><input type="number" inputMode="decimal" required min="0.01" step="0.01" value={hiringForm.gross_compensation_major || ''} onChange={(event) => setHiringForm((previous) => ({ ...previous, gross_compensation_major: event.target.value }))} placeholder="e.g. 85,000.00"/></div><small className={styles.offerFieldHelp}>Enter the gross amount in ordinary currency units, not cents. EOS stores the exact amount in the currency's smallest units.</small></label>
                  <label><span>Pay frequency <em className={styles.offerRequiredMark} aria-hidden="true">*</em></span><select required value={hiringForm.pay_frequency || 'MONTHLY'} onChange={(event) => setHiringForm((previous) => ({ ...previous, pay_frequency: event.target.value }))}>{['MONTHLY', 'ANNUAL', 'WEEKLY', 'FORTNIGHTLY', 'HOURLY'].map((value) => <option key={value} value={value}>{value}</option>)}</select></label>
                  <label><span>Start date <em className={styles.offerRequiredMark} aria-hidden="true">*</em></span><input type="date" required value={hiringForm.start_date || ''} onChange={(event) => setHiringForm((previous) => ({ ...previous, start_date: event.target.value }))}/></label>
                  <label><span>Offer expiry <em className={styles.offerRequiredMark} aria-hidden="true">*</em></span><input type="datetime-local" required value={hiringForm.expires_at || ''} onChange={(event) => setHiringForm((previous) => ({ ...previous, expires_at: event.target.value }))}/></label>
                </>}
                {hiringCommand.kind === 'offerDecision' && <>
                  <section className="md:col-span-2 rounded-xl border border-slate-200 bg-white p-4 text-slate-900" data-testid="independent-offer-decision">
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div>
                        <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Independent decision · maker-checker control</p>
                        <h3 className="mt-1 text-base font-semibold text-slate-900">Review the exact submitted offer</h3>
                        <p className="mt-1 text-sm text-slate-600">Choose one outcome. Your reason is mandatory and becomes part of the decision record.</p>
                      </div>
                      <span className="rounded-full border border-slate-300 bg-slate-50 px-3 py-1 text-xs font-semibold text-slate-700">Awaiting your decision</span>
                    </div>
                    <dl className="mt-4 grid grid-cols-1 gap-3 rounded-lg bg-slate-50 p-3 sm:grid-cols-2">
                      <div><dt className="text-xs text-slate-500">Offer reference</dt><dd className="mt-1 break-all text-sm font-semibold text-slate-900">{hiringCommand.item?.offer_id || 'Unavailable'}</dd></div>
                      <div><dt className="text-xs text-slate-500">Revision under review</dt><dd className="mt-1 text-sm font-semibold text-slate-900">Revision {hiringCommand.item?.revision ?? '—'}</dd></div>
                      <div className="sm:col-span-2"><dt className="text-xs text-slate-500">Decision-maker · authenticated session</dt><dd className="mt-1 break-all text-sm font-semibold text-slate-900">{principalId || 'Principal identity unavailable — EOS will deny the command'}</dd></div>
                    </dl>
                    <fieldset className="mt-4" aria-describedby="wilsy-offer-decision-guidance">
                      <legend className="text-sm font-semibold text-slate-900">Select your decision <span aria-hidden="true">*</span></legend>
                      <div className="mt-2 grid grid-cols-1 gap-3 sm:grid-cols-2">
                        <label className="flex cursor-pointer items-start gap-3 rounded-lg border border-emerald-300 bg-emerald-50 p-3 text-slate-900 has-[:checked]:ring-2 has-[:checked]:ring-emerald-600">
                          <input type="radio" name="wilsy-offer-decision" value="APPROVE" required checked={hiringForm.approved === true} onChange={() => setHiringForm(previous => ({...previous, approved:true}))} className="mt-1 h-4 w-4 accent-emerald-700"/>
                          <span><strong className="block text-sm text-emerald-900">Approve offer</strong><span className="mt-1 block text-xs leading-5 text-emerald-900">Confirm this exact revision is acceptable to proceed to the separately governed dispatch stage.</span></span>
                        </label>
                        <label className="flex cursor-pointer items-start gap-3 rounded-lg border border-rose-300 bg-rose-50 p-3 text-slate-900 has-[:checked]:ring-2 has-[:checked]:ring-rose-600">
                          <input type="radio" name="wilsy-offer-decision" value="REJECT" required checked={hiringForm.approved === false} onChange={() => setHiringForm(previous => ({...previous, approved:false}))} className="mt-1 h-4 w-4 accent-rose-700"/>
                          <span><strong className="block text-sm text-rose-900">Reject offer</strong><span className="mt-1 block text-xs leading-5 text-rose-900">Decline this revision. A later change requires a new governed revision and decision.</span></span>
                        </label>
                      </div>
                    </fieldset>
                    <label className="mt-4 block"><span className="block text-sm font-semibold text-slate-900">Decision reason <span aria-hidden="true">*</span></span><textarea required minLength={8} maxLength={2000} rows={4} value={hiringForm.reason || ''} onChange={(event) => setHiringForm(previous => ({...previous, reason:event.target.value}))} placeholder="Record the role-related rationale for this decision…" className="mt-2 w-full rounded-lg border border-slate-300 bg-white p-3 text-sm text-slate-900 placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-blue-600"/><small className="mt-1 block text-xs text-slate-600">Enter a clear, specific reason (8–2,000 characters).</small></label>
                    <div id="wilsy-offer-decision-guidance" className="mt-4 rounded-lg border border-blue-200 bg-blue-50 p-3 text-xs leading-5 text-blue-950" role="note">
                      EOS rechecks your authenticated decision authority, exact tenant, maker-checker separation and current offer revision. The audit record binds the decision-maker, decision time, reviewed revision and reason. Cancel exits without recording a decision.
                    </div>
                    <p className="mt-2 text-xs leading-5 text-slate-600">Visual access does not grant decision authority. Python EOS remains authoritative and will reject an unauthorized, stale or conflicting decision.</p>
                  </section>
                </>}
                {hiringCommand.kind === 'offerSubmit' && <section className="md:col-span-2 rounded-xl border border-slate-200 bg-white p-4 text-slate-900" data-testid="offer-submit-readiness" aria-label="Offer approval submission review">
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div>
                      <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Approval request · draft review</p>
                      <h3 className="mt-1 text-base font-semibold text-slate-900">Check this offer before requesting approval</h3>
                      <p className="mt-1 max-w-2xl text-sm text-slate-600">You are submitting this exact saved revision for an independent decision. Review the reference and revision, then let EOS revalidate the live record and your authority.</p>
                    </div>
                    <span className="rounded-full border border-amber-300 bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-800">Awaiting submission</span>
                  </div>
                  <dl className="mt-4 grid grid-cols-1 gap-3 rounded-lg bg-slate-50 p-3 sm:grid-cols-3">
                    <div><dt className="text-xs text-slate-500">Offer reference</dt><dd className="mt-1 break-all text-sm font-semibold text-slate-900">{hiringCommand.item?.offer_id || 'Unavailable'}</dd></div>
                    <div><dt className="text-xs text-slate-500">Revision to submit</dt><dd className="mt-1 text-sm font-semibold text-slate-900">Revision {hiringCommand.item?.revision ?? '—'}</dd></div>
                    <div><dt className="text-xs text-slate-500">Current status</dt><dd className="mt-1 text-sm font-semibold text-slate-900">{hiringCommand.item?.status || 'Not confirmed'}</dd></div>
                  </dl>
                  <div className="mt-4">
                    <p className="text-xs font-semibold text-slate-800">What EOS checks when you submit</p>
                    <ol className="mt-2 grid grid-cols-1 gap-2 sm:grid-cols-3">
                      <li className="rounded-lg border border-slate-200 p-3"><span className="text-xs font-semibold text-slate-700">01 · Record</span><p className="mt-1 text-xs leading-5 text-slate-600">The offer is still a current draft at this revision and remains linked to its source candidate and approved requisition.</p></li>
                      <li className="rounded-lg border border-slate-200 p-3"><span className="text-xs font-semibold text-slate-700">02 · Authority</span><p className="mt-1 text-xs leading-5 text-slate-600">Your authenticated actor is permitted to submit it, and the independent maker-checker boundary is preserved.</p></li>
                      <li className="rounded-lg border border-slate-200 p-3"><span className="text-xs font-semibold text-slate-700">03 · Next owner</span><p className="mt-1 text-xs leading-5 text-slate-600">A separate authorized approver receives the decision task. The preparer cannot approve their own offer.</p></li>
                    </ol>
                  </div>
                  <p className="mt-3 rounded-lg border border-blue-200 bg-blue-50 px-3 py-2 text-xs leading-5 text-blue-900"><strong>Submitting does not approve or send the offer.</strong> It does not contact the candidate, record acceptance, create an employee, or grant access. Those remain separate governed steps.</p>
                </section>}
                {hiringCommand.kind === 'offerSend' && <p className="md:col-span-2 text-sm text-slate-600">Offer {hiringCommand.item?.offer_id} · current revision {hiringCommand.item?.revision}. EOS independently rechecks approval, dispatch authority and the current revision before queueing delivery.</p>}
                {hiringCommandState.detail && <p
                  role={['INPUT_INVALID','ACCESS_DENIED','SOURCE_UNAVAILABLE'].includes(hiringCommandState.status)?'alert':'status'}
                  data-tone={['INPUT_INVALID','ACCESS_DENIED','SOURCE_UNAVAILABLE'].includes(hiringCommandState.status)?'error':hiringCommandState.status==='VERIFIED'?'verified':'pending'}
                  className={hiringCommand.kind==='candidateCreate'
                    ? 'wilsyCandidateCommandStatus md:col-span-2'
                    : 'md:col-span-2 rounded-lg border border-white/10 p-3 text-sm text-amber-100'}>
                  {hiringCommandState.detail}
                </p>}
                <footer className={hiringCommand.kind==='candidateTransition'?'screeningFooter md:col-span-2 flex justify-end gap-2':'md:col-span-2 flex justify-end gap-2'}>
                  {hiringCommand.kind==='candidateTransition' && <span id="wilsy-screening-submit-guidance" className="screeningFooterNote" role="status" aria-live="polite">
                    {hiringCommandState.status==='PENDING'?'EOS is recording the decision. Do not submit again.'
                      :!hiringForm.target_stage?'Choose the next application action.'
                      :!String(hiringForm.reason||'').trim()?'Required: enter decision notes.'
                      :hiringCommand.item?.stage==='INTERVIEW' && hiringForm.target_stage==='REFERENCE_CHECK'?'EOS will verify the completed interview and panel evidence automatically.'
                      :hiringCommand.item?.stage==='REFERENCE_CHECK' && hiringForm.target_stage==='SELECTED'?'EOS will revalidate the existing selection approval and immutable panel evidence automatically.'
                      :candidateEvidenceState.status==='VERIFIED'?'Notes and evidence verified. Ready to submit the governed decision.'
                      :candidateEvidenceState.status==='SELECTED'?'Required: upload and verify the selected evidence.'
                      :['UPLOADING','VERIFYING'].includes(candidateEvidenceState.status)?'Verifying protected evidence custody…'
                      :'Required: select, upload and verify supporting evidence.'}
                  </span>}
                  <div className={hiringCommand.kind==='candidateTransition'?'screeningFooterActions':'contents'}><button type="button" disabled={hiringCommandState.status === 'PENDING' || ['UPLOADING', 'VERIFYING'].includes(candidateEvidenceState.status)} onClick={() => { setShowHiringCommand(false); setHiringCommand({ kind: '', item: null, scopeKey: null }); setHiringForm({}); candidateEvidenceOperationRef.current = null; setCandidateEvidenceState(createEmptyCandidateEvidenceState()); }} className="rounded-lg border border-white/15 px-4 py-2 text-xs">Cancel</button><button type="submit" aria-describedby={hiringCommand.kind==='candidateTransition'?'wilsy-screening-submit-guidance':undefined} disabled={hiringCommandState.status === 'PENDING' || (hiringCommand.kind === 'candidateCreate' && applicantReadiness.state !== 'CONFIGURED_UNVERIFIED') || (hiringCommand.kind==='candidateTransition'
                    && !(hiringCommand.item?.stage==='INTERVIEW' && hiringForm.target_stage==='REFERENCE_CHECK')
                    && !(hiringCommand.item?.stage==='REFERENCE_CHECK' && hiringForm.target_stage==='SELECTED')
                    && candidateEvidenceState.status !== 'VERIFIED')
                    || (hiringCommand.kind==='candidateTransition' && hiringForm.target_stage==='SELECTED' && !hiringCommand.selectionApproval)
                    || (hiringCommand.kind==='candidateTransition' && (!hiringForm.target_stage || !String(hiringForm.reason||'').trim())) || (hiringCommand.kind==='offerDecision' && (typeof hiringForm.approved!=='boolean' || String(hiringForm.reason||'').trim().length<8))} data-primary="true" className="rounded-lg bg-blue-800 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50">{hiringCommandState.status === 'PENDING' ? 'Saving…' : ({candidateCreate:'Add candidate',candidateScorecard:'Record interview scorecard',candidateTransition:({SCREENING:'Start screening',INTERVIEW:'Advance to interview',REFERENCE_CHECK:'Begin reference checks',SELECTED:'Select candidate',DECLINED:'Decline application',WITHDRAWN:'Record withdrawal'}[hiringForm.target_stage]||'Record decision'),offerCreate:'Prepare offer',offerSubmit:'Request independent approval',offerDecision:hiringForm.approved===true?'Record approval':hiringForm.approved===false?'Record rejection':'Choose a decision',offerSend:'Send approved offer'}[hiringCommand.kind]||'Save')}</button></div></footer>
              </form>
            </section>
          </div>
        )}

        {showModal && (
          <div className={styles.hrModal} role="dialog" aria-modal="true" aria-label="HR mutation">
            <section>
              <header>
                <div>
                  <span><ShieldCheck size={16} /> HR Ledger Mutation</span>
                  <h2>{editingItem ? 'Update' : 'Create'} {formatModalTypeLabel(modalType)}</h2>
                </div>
                <button type="button" onClick={() => setShowModal(false)} aria-label="Close HR mutation"><X size={16} /></button>
              </header>
              <div className={styles.hrFormGrid}>
                {['employee', 'candidate'].includes(modalType) && (
                  <article className={styles.benefitMathPanel} data-state={identityPosture.verified ? 'ready' : 'risk'}>
                    <span>Identity And Right-To-Work Control</span>
                    <strong>{identityPosture.status.replace(/_/g, ' ')}</strong>
                    <small>{identityPosture.idType} // SA ID {identityPosture.saIdValid ? 'checksum valid' : 'requires review'} // Visa {identityPosture.visaExpired ? 'expired' : 'not expired'}</small>
                    <div>
                      <b>{identityPosture.verified ? 'Access eligible' : 'Block full access'}</b>
                      <b>{formState.rightToWorkStatus || 'Pending verification'}</b>
                    </div>
                  </article>
                )}
                {['employee', 'candidate', 'jobOpening', 'performanceReview'].includes(modalType) && (
                  <article className={styles.benefitMathPanel}>
                    <span>Role Intelligence</span>
                    <strong>{roleProfile.role}</strong>
                    <small>Duties: {roleProfile.duties.slice(0, 2).join(' // ')}</small>
                    <div>
                      {roleProfile.kpis.slice(0, 3).map(kpi => <b key={kpi}>{kpi}</b>)}
                    </div>
                  </article>
                )}
                {modalType === 'candidate' && (
                  <article className={styles.benefitMathPanel}>
                    <span>Pipeline Stage Workflow</span>
                    <strong>{candidateStageWorkflow.title}</strong>
                    <small>Evidence required: {candidateStageWorkflow.evidence.slice(0, 3).join(' // ')}</small>
                    <div>
                      {candidateStageWorkflow.nextActions.slice(0, 3).map(action => <b key={action}>{action}</b>)}
                    </div>
                  </article>
                )}
                {modalType === 'benefit' && (
                  <article className={styles.benefitMathPanel}>
                    <span>Benefit Cost Engine</span>
                    <strong>{formatMoney(benefitMath.monthlyEmployerCost)} / month</strong>
                    <small>{selectedBenefitPlan.description} // {formatMoney(benefitMath.annualEmployerCost)} annual employer exposure</small>
                    <div>
                      <b>{formatCount(benefitMath.eligibleEmployees)} eligible</b>
                      <b>{formatMoney(benefitMath.totalMonthlyPlanValue)} total monthly value</b>
                      <b>{benefitMath.packageItems.length || 1} benefit lines</b>
                      <b>{selectedBenefitPlan.payrollDeductionCode || 'Code pending'}</b>
                    </div>
                  </article>
                )}
                {modalType === 'jobOpening' && (
                  <article className={styles.benefitMathPanel}>
                    <span>Hiring Requisition</span>
                    <strong>{formState.title || 'Role pending'}</strong>
                    <small>{formState.department || 'Department pending'} // {formState.priority || 'Normal'} priority</small>
                    <div>
                      <b>{formatCount(formState.headcount || 1)} headcount</b>
                      <b>{formatMoney(formState.salaryMin)} - {formatMoney(formState.salaryMax)}</b>
                    </div>
                  </article>
                )}
                {modalType === 'payroll' && (
                  <article className={styles.benefitMathPanel}>
                    <span>Payroll Calculator // {payrollMath.payrollEngine}</span>
                    <strong>{formatMoney(payrollMath.netPay)}</strong>
                    <small>Gross {formatMoney(payrollMath.grossPay)} // PAYE {formatMoney(payrollMath.employeeTax)} // UIF {formatMoney(payrollMath.uifEmployee)} // Pay date {payrollMath.plannedPayDate}</small>
                    <div>
                      <b>{formState.employeeName || 'Employee pending'}</b>
                      <b>{payrollMath.benefitPackage?.name || 'No benefits'}</b>
                      <b>{formatMoney(payrollMath.totalDeductions)} deductions</b>
                      <b>{formatMoney(payrollMath.employerExposure)} employer exposure</b>
                      <b>{payrollMath.deductionRate}% deduction rate</b>
                    </div>
                  </article>
                )}
                {modalType === 'timeOff' && (
                  <article className={styles.benefitMathPanel} data-state={leaveMath.status === 'LEAVE_READY' ? 'ready' : 'risk'}>
                    <span>Absence And Attendance Control</span>
                    <strong>{formatCount(leaveMath.requestedDays)} working days</strong>
                    <small>Balance after request: {formatCount(leaveMath.balanceAfter)} // {leaveMath.status.replace(/_/g, ' ')}</small>
                    <div>
                      <b>{leaveMath.conflict ? 'Work log conflict' : 'No work log conflict'}</b>
                      <b>{formState.employeeName || 'Employee pending'}</b>
                    </div>
                  </article>
                )}
                {modalType === 'performanceReview' && (
                  <article className={styles.benefitMathPanel}>
                    <span>Performance Process</span>
                    <strong>{performanceMath.productivityScore}% productivity</strong>
                    <small>{performanceMath.recommendation} // Disciplinary anchor: {roleProfile.disciplinaryAnchors[0]}</small>
                    <div>
                      <b>{performanceMath.goalsMet}/{performanceMath.goalsTotal} goals</b>
                      <b>{performanceMath.goalCompletion}% goal completion</b>
                      <b>{performanceMath.activityScore}% activity score</b>
                      <b>{formState.disciplinaryRisk || 'No risk selected'}</b>
                    </div>
                    <div className={styles.performanceGraph} aria-label="Performance score graph">
                      {[
                        ['Goals', performanceMath.goalCompletion],
                        ['Activity', performanceMath.activityScore],
                        ['Productivity', performanceMath.productivityScore]
                      ].map(([label, score]) => (
                        <span key={label} style={{ '--score': `${Math.max(0, Math.min(Number(score) || 0, 100))}%` }}>
                          <i>{label}</i>
                        </span>
                      ))}
                    </div>
                  </article>
                )}
                {modalType === 'employeeWorkLog' && (
                  <article className={styles.benefitMathPanel}>
                    <span>Employee Activity Evidence</span>
                    <strong>{formState.workType || 'Daily work'}</strong>
                    <small>Every work day, achievement, incident or customer outcome becomes evidence for performance, payroll, leave and HR governance.</small>
                    <div>
                      <b>{formState.employeeName || 'Employee pending'}</b>
                      <b>{formState.workDate || 'Date pending'}</b>
                      <b>{formatCount(formState.impactScore || 0)} impact</b>
                      <b>{formatCount(formState.performanceScore || 0)} performance</b>
                    </div>
                  </article>
                )}
                {modalType === 'employeeRelations' && (
                  <article className={styles.benefitMathPanel} data-state={/closed|issued|hearing/i.test(formState.status || '') ? 'ready' : 'risk'}>
                    <span>Employee Relations Proof Chain</span>
                    <strong>{formState.relationsActionType || 'Relations action pending'}</strong>
                    <small>Evidence, policy breach, employee response, hearing/review date and outcome are required before formal action is defensible.</small>
                    <div>
                      <b>{formState.employeeName || 'Employee pending'}</b>
                      <b>{formState.incidentDate || 'Incident date pending'}</b>
                      <b>{formState.hearingDate || 'Hearing pending'}</b>
                      <b>{formState.status || 'DRAFT'}</b>
                    </div>
                  </article>
                )}
                {(FIELD_CONFIG[modalType] || FIELD_CONFIG.employee).map(renderMutationField)}
              </div>
              <footer>
                <button type="button" onClick={() => setShowModal(false)}>Cancel</button>
                <button type="button" data-primary="true" onClick={saveMutation} disabled={isRefreshing}>
                  <CheckCircle size={15} /> Save HR Record
                </button>
              </footer>
            </section>
          </div>
        )}
      </div>
    </React.Fragment>
  );
};

export default HrDashboard;

/**
 * ARTIFACT: client/src/components/hr/HrDashboard.jsx
 * VERSION: v4.86.0-INDEPENDENT-OFFER-DECISION-UX
 * AUTHORITY BOUNDARY: Browser projection only; Python EOS owns authentication, authorization and HR business truth.
 * TENANT POSTURE: Exact authenticated tenant, principal and session generation; no fallback tenant aliases.
 * FAIL-CLOSED POSTURE: Missing or mismatched scope withholds HR views and commands; stale async responses are discarded.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no financial execution command is authorized here.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
