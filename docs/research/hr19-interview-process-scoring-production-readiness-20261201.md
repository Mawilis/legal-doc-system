# WILSY OS HR19 — Interview Process, Scoring and Production-Readiness Forensic Audit

TITLE: WILSY OS HR19 Interview Process, Scoring and Production Readiness
VERSION: v1.6.0-HR19-GLOBAL-APPLICANT-CONTACT-UX
AUTHORITY: WILSY OS Core Governance
EPITOME: Source-verified assessment of the complete interview lifecycle and scoring controls with exact-head evidence, acceptance gates, and unapologetic non-certification where source proof is absent.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/docs/research/hr19-interview-process-scoring-production-readiness-20261201.md
COLLABORATION / OWNERSHIP: People HR, independently admitted reviewers, HR Director, candidate portal, Privacy/Legal, IAM, My Work, offer and finance authorities.
CERTIFICATION / UPDATE DATE: 2026-12-01
CHANGELOG: v1.6.0-HR19-GLOBAL-APPLICANT-CONTACT-UX — Reconciles multi-round terminal stage progression, dual source/event scorecard verification, frozen-booking UI and new source test coverage.\nHISTORICAL CHANGELOG: v1.4.0-HR19-FROZEN-SCHEDULED-SCORING-CERTIFICATION — Records frozen approved-plan ID/digest enforced at booking/reschedule and exact round score write, plus source evidence, tests and remaining live gates.\nHISTORICAL CHANGELOG: v1.3.0-HR19-SCORING-PRODUCTION-REMEDIATION-EVIDENCE — Reconciles committed plan-approved role questions, exact assigned scorer authority, full multi-round registry, candidate scoring UI, and historical V1 retirement against production go-live gates.\nHISTORICAL CHANGELOG: v1.2.0-HR19-SOUTH-AFRICAN-LEGAL-CONTROLS — Adds statutory assessment fairness, retention and security boundaries with official source references.
HISTORICAL CHANGELOG: v1.1.0-HR19-PANEL-SCORING-AUTHORITY-FORENSICS — Adds verified P0 scorecard-write panel authorization gap at canonical HTTP boundary.
HISTORICAL CHANGELOG: v1.0.0-HR19-FORENSIC-SCORING-PRODUCTION-AUDIT — Forensic inventory of current HR19 exact head, screenshot-based browser acceptance, scoring methodology, two-phase evidence verdict and pending P0/P1 gates.
COMPLIANCE: AGENTS.md; POPIA; South African employment-selection fairness requirements subject to Legal interpretation; WCAG 2.2 AA; source-governed human hiring decisions.
SECURITY / PRIVACY POSTURE: Evidence-limited and fail-closed; do not expose protected candidate information or invent recorded interviews.
TENANT BOUNDARY: All candidate, scorecard, panel, invitation, review, decision, offer, and candidate portal actions must enforce exact tenant.
AUTHORITY BOUNDARY: Reviewer evidence never grants selection, offer approval, finance release, candidate acceptance, employment admission, or IAM.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS remains the exclusive financial execution authority.

## 1. Executive production verdict

**NOT YET PRODUCTION-READY / NOT LIVE END-TO-END CERTIFIED.** In addition to scoring-validity gaps, the legacy scorecard POST currently lacks current-interview panel authorization. The authenticated HR Director browser screenshot dated 2026-12-01 at approximately 09:12 Johannesburg time proves that `/people/hiring?workspace=interviews` renders a discoverable Interview operations surface with an authorized candidate page containing zero candidates in Interview stage, and two approved seats on the displayed requisitions page. It does **not** prove zero interview sessions globally; the UI's metric is explicitly candidate-stage based and the page is bounded. The Offers metric shows a dash / awaiting verification rather than a verified zero in this screenshot. Neither a live interview nor an actual scorecard, external invitation, RSVP, selection, financial reservation, or signed employment agreement was created or read back in the observed browser screenshot.

**Exact GitHub head reviewed:** `7dda046ae8f8c7888c49adc2ef44e1cd34788e2a` on `eos/hr19-interview-operations-forensic-20261201`, draft PR #475. At this head the following GitHub workflows reported COMPLETED / SUCCESS (automated certification only):
- WILSY Repository Integrity: run 46596032178
- WILSY HR19 Interview Operations Certification: run 46596032268
- WILSY Headquarters Candidate and Offer Lifecycle: run 46596032336
- WILSY Daily Execution Client Certification: run 46596032187

CI compilation, isolated mock HTTP tests, simulated React flows and a disposable Mongo replica-set transaction test do **not** establish the true external SES/portal lifecycle or an authenticated production tenant cross-capacity browser journey.

## 2. Source map (actually read in repository)

| Service/authority | Exact source | Observed implementation | Proof limit |
|---|---|---|---|
| Hiring navigation | `client/src/components/hr/HrDashboard.jsx` | Always-visible Candidate pipeline, Interviews, Offer workbench; candidate intake only after approved requisition | Browser screenshot verifies Interviews empty view only |
| Interview session | `tools/eos/saas/hr/interview_session_registry.py` | DRAFT → SCHEDULED → CONFIRMED → IN_PROGRESS → COMPLETED, cancellation, no-show, revision CAS, idempotency and event receipts | Real Mongo unit integration verifies registry contract, not application workflow |
| HTTP and authority | `tools/eos/api/interview_session_router.py` | Candidate/requisition currentness; authorized panel; scorecard-and-recommendation gate at completion; independent selection | Dedicated tests do not replace running cross-capacity browser tests |
| Panel membership IAM | `tools/eos/saas/hr/interview_panel_authority.py` | Current exact-tenant role, membership, capacity and relevant score/transition permission | Verified against mocks; current real IAM assignments not attested |
| Interview rubric | `tools/eos/saas/hr/interview_scorecard_registry.py` | Four required numeric scores 1–5, candidate-revision evidence binding, immutable SHA3-512 receipt, one reviewer assessment per candidate revision | NOT a governed job-specific question bank or validated anchored rubric |
| Reviewer judgment | `tools/eos/saas/hr/interview_outcome_registry.py` | Separate ADVANCE/HOLD/DECLINE recommendation, panel disagreement flag, immutable event matching, independent APPROVE/REJECT decision | No validation that all reviewers used identical approved question sets |
| Reviewer and checker UX | `client/src/components/hr/HrInterviewDecisionWorkspace.jsx` | Source-driven reviewer recommendation and independent HR Director decision; checks readback and checker visibility | Not observed in screenshot because there are no eligible candidate rows |
| Attendance | `tools/eos/saas/hr/interview_attendance_registry.py`, `client/src/components/hr/HrInterviewPanelAttendance.jsx` | Panel member's own attendance confirmation/decline and attended/absent evidence | Internal panel response is NOT candidate RSVP |
| Invitation outbox | `tools/eos/saas/hr/interview_invitation_outbox.py` | Exactly scoped queue, guarded delivery receipts and replay; avoids false queued→delivered transition | No actual tenant invitation provider event verified |
| Provider worker | `tools/eos/saas/hr/interview_invitation_ses_worker.py` | Dedicated STS worker IAM, sender/portal configuration, contact consent and protected recipient checks; SES submission quarantines uncertain sends | Worker code exists; no deployed live SES call evidence |
| Provider receipt | `tools/eos/saas/hr/interview_ses_receipt_consumer.py` | Dedicated role/EventBridge SES delivery/bounce evidence and correlation | No actual EventBridge receipt proven |
| Candidate-only consent/RSVP | `tools/eos/api/interview_candidate_portal_router.py`, `tools/eos/saas/hr/interview_contact_consent_registry.py` | Independently enrolled candidate session, candidate-authored opt-in, response after verified delivery | No authenticated real applicant portal acceptance proven |
| Candidate stage handoff | `tools/eos/api/hiring_lifecycle_router.py` | INTERVIEW→REFERENCE_CHECK requires exactly one current completed interview; REFERENCE_CHECK→SELECTED requires one current approved independent decision, verified outcome and separate acting identity | Guards present; real authenticated multi-principal end-to-end journey absent |
| My Work | `tools/eos/saas/hr/interview_my_work_projection.py` | Panel attendance/assessment/recommendation and independent checker projections from canonical interview data | Not verified with real subscribed tenant and inbox |
| Offer/Finance | Existing HR18 governed offer and financial authority services | Candidate selection and approved requisition precede offer; interview does not grant budget or FTE authority | Separate finance/offer live contractual certification required |

## 3. Scoring forensic findings

### What is implemented and defensible
- Exact current rubric: `role_competence`, `problem_solving`, `communication`, `professional_conduct`. **All four required**, each a strict integer **1–5**. Partial, noninteger, out-of-band and extraneous-score payloads are rejected.
- Scorecards refer to the current exact tenant, candidate, candidate revision, authenticated reviewer and protected evidence reference/digest; records have immutable SHA3-512 fingerprints and corresponding source events.
- A scorecard cannot independently select the candidate or create an offer.
- An independent recommendation links a verified scorecard to a particular interview session and cannot recycle the same scorecard for another interview recommendation.
- Interview completion checks every panel reviewer has a persisted recommendation with verified matching scorecard fingerprint before admitting `COMPLETED`.
- Reviewer differences are preserved as individual recommendations; a disagreement flag is computed and persisted in the separate selection evidence.
- Selection can only be issued by an independently authorized HR Director who was neither the session creator nor a reviewer. The recorded selection alone does not change candidate stage.

### P0 API authorization defect — verified in code

The legacy scorecard command `POST /hr/hiring/candidates/{candidate_id}/interview-scorecards` (in `tools/eos/api/hiring_lifecycle_router.py`, lines 814–887 in inspected head) is protected with `Depends(_CANDIDATE_TRANSITION)`; it verifies the candidate's INTERVIEW stage, candidate revision and existing evidence custody, then calls `scorecards.record(...reviewer_principal_id=context.identity.identity_id...)`. **It never obtains the current interview session or checks that the scoring principal belongs to the assigned interview panel.** Therefore, a principal with general candidate-transition authority can write an immutable numerical scorecard for an interview-stage candidate without being a verified assigned reviewer. Later outcome/closure checks do not erase that unauthorized score source.

**P0 remediation contract:** Replace this write authority with an interview-ID-bound scoring command that independently verifies, in the same transaction: exact tenant, candidate and requisition; current interview/session revision; active assigned panel principal and scoring IAM; appropriate session lifecycle status; approved frozen rubric version; protected evidence; scorecard idempotency and source event. Deny old scorecard creation unless it can be safely migrated to this proof. Include explicit authorized-panel, non-panel, revoked-grant, stale-session, foreign tenant and multi-round replay tests. The original legacy route must not remain an alternative write path after cutover.

### P0 methodological / structural deficiencies
1. **Missing approved role-specific question sets and behaviourally anchored scoring descriptions.** Four integer categories are not a fair, reproducible assessment protocol by themselves. No source-verified question IDs, required job competencies, versioned benchmark answer anchors for 1/3/5, or calibration evidence were demonstrated.
2. **Scorecard identity is candidate-revision scoped, not interview-session scoped.** The unique index is `(tenant_id,candidate_id,candidate_revision,reviewer_principal_id)`; two distinct sessions for one candidate at the same revision cannot each receive the same reviewer's independent scorecard. This is a real multiple-round workflow block, not a cosmetic problem.
3. **No immutable rubric version/weight policy per requisition/interview.** Existing rubric label `WILSY-INTERVIEW-RUBRIC/V1` is fixed, with no source-approved weighting, threshold, critical competency rule, round type or job-derived measurement model. Do **not** infer an aggregate suitability percentage or hiring recommendation from the four numbers.
4. **No captured question-by-question evidence or anchored score rationale in the scorecard ledger.** Only numerical scores and an opaque candidate evidence reference are stored; the evidence custody layer could hold an attached document, but the rubric has no verified per-question linkage or quality gate. Interviewer consistency and post-decision audit therefore remain unproven.
5. **Selection disagreement is recorded, not independently resolved.** A boolean disagreement flag preserves that opinions differ, but no specific reconciliation meeting, adjudication comment, calibrated variance threshold, second-checker escalation, or source-bound rationale is demonstrated.
6. **Subjectivity / discrimination risk.** `professional_conduct` and `communication` must be tied to essential job-related behaviours and accommodations, not accent, personality, appearance or protected characteristics. No enforceable job-analysis validation evidence was demonstrated.

### Recommended governed scoring policy, NOT already implemented
Define one **approved, versioned requisition-linked interview plan** before first candidate interview: question bank entries with IDs, skill/competency mapping, structured identical core questions, assessment round, job-analysis link, 1–5 behaviour anchors, objective evidence prompts, permitted accommodations, evaluator eligibility and training. Freeze the plan when interviews begin and require a versioned change proposal for subsequent adjustments. Each independently authenticated panel member scores each question/competency with a role-relevant anchored rationale, optionally attaches protected work-sample evidence, then signs the source record. Calculate weighted summaries **only from a source-approved policy**; show score dispersion and missing evidence, never auto-select. Reconciliation and decision are independent approvals with reasons; do not let an AI-generated score become the decision.

## 4. Lifecycle control matrix

| Boundary | Expected operation | Current source-backed code | Production verdict |
|---|---|---|---|
| Headcount and requisition | Current approved role/seat and funds | Yes, separate EOS sources | Code verified; tenant live not proved |
| Candidate intake | Lawful protected profile, identity-bound applicant | Yes, canonical source service | No real candidate in screenshot |
| Screening | Structured screening evidence | Candidate stage/evidence commands | Approved screening policy and scoring proof not established |
| Interview create | Source-issued ID, timezone-aware schedule, role | Yes | Automated tests passed |
| Panel and conflict | Verify assignments and conflicts before booking | Current panel IAM checks | Personal conflict attestation and governance not proven |
| Invitation/consent | Candidate-authored preference, durable single-send | Consent registry, outbox, SES worker | Deployed SES and delivery proof missing |
| RSVP | Candidate identity-bound actual response | Candidate portal API | Real candidate acceptance not demonstrated |
| Panel attendance | Each reviewer confirms, attends/absent | Registry and React controls | Source-backed code; not live verified |
| Conduct/score | Standard question set, validated anchors and evidence | Four generic 1–5 numeric scores | **P0 scoring methodology gap** |
| Recommendations | Independent per-reviewer signed/evidenced assessment | Scorecard-linked ledger | Code exists, real reviewers not exercised |
| Completion | Complete panel evidence, immutable readback | Yes, current session router | Tests passed; live not exercised |
| Selection | HR Director maker-checker, disagreement/reason | Yes, independent outcome registry | No real selection/appeal review |
| Candidate handoff | Reference check → SELECTED gate | Yes, verified decision in candidate router | Code verified, not live executed |
| Offer | Compensation, financial budget/FTE, legal approval | Existing HR18 services separate | Finance and signing live proof outstanding |
| Employment | Identity-bound acceptance and distinct admission | Separate corporate HR process | Outside interview certification |
| Monitoring/privacy | Failure detection, retention, audit and access review | Some event/readback, source task projections | Retention/deletion, access logs and alerts not demonstrated |

### South African legal and privacy acceptance (policy requirements, not asserted compliance)

The Employment Equity Act 55 of 1998 protects applicants from unfair discrimination; Section 8 places specific scientific validity, reliability, fairness and bias restrictions on psychological testing and similar assessments. This is **not** a blanket statement that every structured employment interview constitutes a regulated psychological test: obtain a qualified classification and legal review before presenting psychometric instruments as ordinary interview scorecards. Current legal text: https://lawlibrary.org.za/akn/za/act/1998/55/eng%402025-01-01 and https://www.labour.gov.za/DocumentCenter/Publications/Newsletter-%20I-%20DEAL/2026%20Newsletter%20I-DEAL/I-DEAL%2001_2026.pdf

POPIA Section 14 requires a lawful records retention/restriction basis, while Section 19 requires safeguards for integrity and confidentiality. An immutable audit record must therefore support controlled restriction, lawful deletion/de-identification, documented retention exceptions and legal holds; do not confuse indefinite technical immutability with legal permission to retain personal information forever. Statutory text: https://www.treasury.gov.za/POPIA/POPI%20Act%204%20of%202013.pdf and regulator guidance https://inforegulator.org.za/ . No tenant-specific retention schedule, lawful-basis assessment or end-to-end right-of-access/deletion test was verified.

## 5. Quantified evidence and limitations

**Automated:** At the exact GitHub SHA above, 4 of 4 relevant targeted workflows returned success. Their tests include a synthetic real Mongo replica set for booking/replay/revisions/rollback, unit-level interview completion and panel checks, and React build / component validations. No claim of a production cluster, SES sending or authenticated principal acceptance follows from these results.

**User-observed browser:** 1 authenticated HR Director screenshot validates the route, UX entrance, navigation and observed empty case. It does not demonstrate the interactive states of candidate entry, scheduling, scores, recommendations or the governing selection decision.

**External/provider:** 0 real SES/verified EventBridge delivery receipts, 0 real candidate RSVPs, 0 live interviewer approval journeys and 0 fully reconciled offer/employment contracts were supplied or verified in this forensic audit. These numbers describe **evidence observed**, not a tenant-wide database fact.

**Operational pass rate:** NOT MEASURABLE: no real populated journey. Do not report a percentage of production readiness or 100% acceptance from green CI.

## 6. Production go-live gates (must all be evidenced)

- **G1 — Immutable policy:** Approved and versioned role-specific job-analysis questions, anchored scoring, optional validated weights/thresholds and reasonable accommodation protocol; human Legal/HR signature.
- **G2 — Multi-round model:** Source-issued scorecards bind exact interview ID + interview revision + candidate revision + reviewer + rubric version. Correct unique indexes, migration/readback compatibility, replay conflicts and multi-round tests. Scores cannot be reused across rounds.
- **G3 — Cross-capacity security:** Authenticated HR Manager reviewer, different HR Director checker, separately admitted candidate; exact tenant, refusal of foreign/stale principals, role revocation mid-session, maker-checker conflict.
- **G4 — Operative scheduling:** Book, confirm, reschedule, decline, no-show, cancel and complete with calendar-conflict awareness, timezone correctness and audit trail.
- **G5 — Notification proof:** Approved sender, SES production worker, nonce/correlation/receipt, bounce/retry/ambiguous-send quarantine; candidate identity-bound invitation response. Demonstrate provider acceptance ≠ delivery ≠ candidate RSVP.
- **G6 — Score completion:** Each panel member completes current approved questions/anchors and signs evidence. Block incomplete sets, stale revisions, missing immutable support, scorecard reuse and unauthorized access.
- **G7 — Independent selection:** Panel disagreement and adjudication evidence, candidate stage strict transition, negative/rejection and appeal/override auditing, no silent candidate-stage jumps.
- **G8 — Offer/finance/legal:** Real selected candidate → governed offer → approved pay/budget/FTE and maker-checker → verified legal custody/signatures → accepted candidate → separate employee admission.
- **G9 — Data protection:** POPIA purpose, notice, minimization, restricted access, security incident process, candidate rights, retention/deletion schedule, controlled audit exports, legal holds and defensible records.
- **G10 — Production acceptance:** Exact-head CI + real deployed database transaction/concurrency + SES/portal integration + authenticated browser with real consenting candidate and different HR principals, repeat across tenant isolation and accessibility; retain references, redacted HTTP response IDs, timestamps, source revisions and independent observer signoff.

### Suggested minimal execution evidence per stage
For each action record: exact Git SHA; tenant-scoped opaque candidate/requisition/interview IDs; actor role & capacity (not private identity); command and corresponding readback references; source revision; before/after status; timestamp UTC; source evidence digest; screenshots; 403/409 deny case; and CI/run ID. For invitations include receipt source and separately classified status. For finance include approved budget authority and reservation ID (not salary in public reports). For rubric include plan version, question IDs, anchors, reviewer attestations and checker decision ID.

## 7. Research basis and method

This audit used the branch source files, GitHub Actions run metadata, and user's current screenshot. Independent external guidance was consulted for **standards of good assessment design**, not to claim WILSY implementation:
- CIPD, *Selection methods*, 2026, https://www.cipd.org/en/knowledge/factsheets/selection-factsheet/ — structured job-related questions, standard scoring, consistency and interview training.
- U.S. OPM, *Structured interviews*, https://www.opm.gov/policy-data-oversight/assessment-and-selection/other-assessment-methods/structured-interviews/ — job analysis, standardized questions and anchored assessment.
- SIOPSA, *Guidelines for the Validation and Use of Assessment Procedures for the Workplace*, https://www.siopsa.org.za/wp-content/uploads/2021/11/Guidelines-for-the-Validation-and-Use-of-Assessment-Procedures-for-the-Workplace-PAI.pdf — evidence for job relatedness and validity, South African assessment context.
- Information Regulator of South Africa, https://inforegulator.org.za/ — relevant POPIA privacy/security and processing obligations.
- CIPD, *Inclusive recruitment: guide for employers*, https://prod.cipd.org/en/knowledge/guides/inclusive-employers/ — assessor calibration and anchored criteria.

## 7A. Remediation addendum — implemented production source, acceptance still pending

This section supersedes the original P0 source gaps where code has now been committed. Historical forensic findings above remain preserved as pre-remediation evidence.

| Original P0 blocker | Committed exact-source change | Certification status |
| --- | --- | --- |
| General candidate-transition scorer bypass | Legacy `POST /candidates/{id}/interview-scorecards` now returns HTTP 410 without querying a candidate; new `POST /candidates/{id}/interviews/{interview_id}/round-scorecards` requires active assigned current panel membership/IAM, source interview/revision and independently approved plan | Code changed; new exact-head HTTP tests and CI pending |
| Same reviewer cannot score two interview rounds | `interview_round_scorecard_registry.py` uses unique tenant + interview ID + interview revision + reviewer, preserving separate candidate revision and immutable SHA3-512 source receipts; historical V1 scorecards retained READ-ONLY | Registry + unit and disposable real-Mongo tests added; exact-head CI pending |
| No role-specific approved job standards | `interview_assessment_plan_registry.py` and `interview_assessment_plan_router.py`: exact tenant/requisition, job-analysis ref, 4 role questions, 1/3/5 behavioural anchors, approved 100% weights, DRAFT→SUBMITTED→independent HR Director APPROVE/REJECT and versioned fingerprint | Backend and tests committed; live human HR calibration signoff NOT proven |
| Generic dropdowns and hidden candidate ratings | `HrInterviewScoreInput.jsx` displays interactive 1–5 controls with approved plan question/anchor text; `HrInterviewDecisionWorkspace.jsx` shows source-linked rating bars per candidate and reviewer; `HrInterviewPlanWorkbench.jsx` gives HR productive preparation/review with zero candidates | UI and mounted React tests committed; latest client build/localhost browser remains unverified |
| Stale My Work scoring task | Interview My Work projection checks exact interview ID/revision and reviewer in V2 scorecard ledger rather than candidate revision alone | Unit test updated; exact-head CI pending |
| Independent outcomes | New reviewer recommendations require V2 `IRS-` approved-plan scores; completion verifies exact round/reviewer fingerprints. Historical V1 stored evidence remains readable. No offer/employee decision is inferred | Source changes committed; end-to-end authenticated maker/checker browser pending |

### Competitor benchmark, translated into productive WILSY work

- Greenhouse Interview Kits place job questions and attributes beside the scorecard and the interviewer task (https://support.greenhouse.io/hc/en-us/articles/115002226826-Interviewer-guide-How-to-use-interview-kits). WILSY now has a requisition-approved question/anchor plan and a task-first reviewer scorecard, but must still prove live scheduling and candidate evidence.
- Ashby associates interview feedback forms with scheduled interview activities and sends pending feedback through work queues (https://docs.ashbyhq.com/feedback-forms-and-interviews and https://docs.ashbyhq.com/getting-started-for-interviewers). WILSY now uses exact interview-round scorecard identities and My Work projections.
- Workday displays interview feedback on the candidate profile (https://doc.workday.com/admin-guide/en-us/human-capital-management/recruiting/interviews/wks1564421850508.html). WILSY now renders source-verified reviewer 1–5 score bars on the individual candidate review, not fabricated dashboard totals.

**No competitor's architecture was copied**. EOS owns the exact tenant, immutable evidence, financial separation, IAM and independent employment authorities. This is an engineering benchmark, not evidence of a completed live user journey.

### Additional P0 lifecycle and evidence fixes — source committed

- `tools/eos/api/hiring_lifecycle_router.py`: `INTERVIEW → REFERENCE_CHECK` no longer demands exactly one completed interview; `_verify_completed_interview_rounds` reads bounded exact-tenant/current candidate/requisition rounds, requires **at least one completed** and **all others terminal** (COMPLETED/CANCELLED/NO_SHOW), denies active rounds, duplicates, cross-tenant readback and oversized history. Source-proof unit tests in `tests/unit/test_hr19_candidate_multi_round_gate.py`.
- `tools/eos/saas/hr/interview_round_scorecard_registry.py`: every source scorecard read, page or idempotent replay requires a corresponding immutable command-event fingerprint, reviewer and interview identity. A missing/mismatched event rejects. Regression in `test_hr19_interview_round_scorecard.py`.
- `client/src/components/hr/HrInterviewDecisionWorkspace.jsx`: historic V1 `ISC-` remains available as read-only candidate evidence, but **only** current `IRS-` round scores may be submitted as fresh reviewer recommendations; backend refuses historical V1 for new recommendations.
- `client/src/components/hr/HrInterviewOperationsWorkspace.jsx`: booking includes the exact approved assessment plan ID/fingerprint, form and linked role competencies, with a mounted `hrInterviewFrozenBooking.test.jsx` source-contract test.
- `client/src/components/hr/HrDashboard.jsx`: corrected the exact strict-body command to put `interview_id` only in the URL, not in the JSON body, avoiding a recurring `extra_forbidden` 422.

**Open P0 evidence:** The four scores currently bind to protected candidate-evidence custody of kind `CANDIDATE_PROFILE`; the record does **not** yet provide separately governed question-by-question narrative/rationale or a dedicated encrypted interview-assessment evidence kind. Treat signed role-specific assessment artifacts, privacy retention and real candidate testing as outstanding; a human must not regard bare numeric scores as proof of job fitness.

### HR19 applicant intake — international contact and enterprise UX repair

**Screenshot evidence (2026-12-01):** At `/people/hiring`, the **Add candidate** modal previously displayed the optional telephone placeholder `Include country code when available`, requiring global recruiters to enter country codes by hand. The screenshot is applicant **intake**, not the interview scheduler. Its wide form and fixed-height modal also wasted space and pushed key information below the viewport.

**Committed source:**
- `client/src/components/hr/HrApplicantPhoneField.jsx` renders a searchable ISO country selector with internationally recognized calling codes (metadata from the already-locked `libphonenumber-js`, not static WILSY nationalities or arbitrary numbers). It provides an editable local number with visible selected calling prefix; valid optional input normalizes to E.164; no network geolocation or contact-lookup request.
- `client/src/components/hr/HrDashboard.jsx` mounts the control in the existing approved-requisition candidate form; the country selection defaults to ZA as an editable employer-context convenience, **not proof of nationality**. Payload writes only normalized E.164 `contact_phone` into the existing encrypted applicant-profile flow, never a synthetic country/consent attestation. Invalid nonempty input is blocked and shown as an actionable correction, while no phone remains accepted. The modal uses compact bright readable typography, responsive two-column layout, accessible focus, primary actions anchored at the bottom and clear semantic status colors.
- `tools/eos/saas/hr/protected_applicant_profile_registry.py` enforces structurally canonical E.164 for every supplied encrypted `contact_phone` even when API clients bypass the browser.
- `client/src/__tests__/components/hrApplicantPhoneField.test.jsx` covers ZA/GB/US, search, correct calling code, mismatch rejection, malformed input, optional missing input and accessibility. `tests/unit/test_hr19_applicant_e164.py` checks encrypted admission for valid, omitted and invalid global numbers. Both are included in the HR19 exact-head workflow.

**Competitor benchmark:** Greenhouse published a country-code picker for job application phones in September 2025. Workday's phone configuration supports country-level validation. WILSY must offer global entry with ISO metadata, accurate E.164 persistence, editable country and strict downstream EOS protection, not manually typed dialing prefixes. See https://support.greenhouse.io/hc/en-us/articles/41313586582043-Release-Notes-September-2025 and https://stage.doc.workday.com/admin-guide/en-us/human-capital-management/worker-information/contact-and-personal-information/phone-numbers/hel1413571186863.html.

**Evidence boundary:** Commits are not certification. Exact-head build/React/Python tests and authenticated local browser acceptance remain unverified; do not interpret the screenshot as evidence the new UI is deployed.

### Source identity/protection map

- Plan: `IAP-` issued by EOS, tenant + approved requisition + plan version; frozen approved question/anchor/weight fingerprint.
- Interview: `IVS-` source candidate/requisition/reviewer panel/current revision.
- Scorecard: `IRS-` source exact interview ID/revision, plan ID/version/fingerprint, candidate ID/revision, reviewer, 4 numeric scores, protected evidence reference/digest and command event; V1 `ISC-` is read-only.
- Outcome: `IRV-` reviewer record tied to exact source scorecard fingerprint and interview; checker `ISD-` separately approved with panel disagreements retained.
- Status/authority: No scored candidate exists in the user-supplied browser screenshot; do not fabricate ratings to demonstrate UX.

### Remaining P0 production gates (not papered over)

1. **Frozen approved plan at interview booking — implemented, live unverified.** New `InterviewBooking` requires an independently approved plan ID/digest for source-backed creates, persists these in each interview session, forbids changing them on reschedule, and rejects V2 scoring when either differs from the selected source plan. Historical sessions without a plan remain read-compatible but cannot obtain new V2 scored evidence without an authorized new source session. The new `HrInterviewOperationsWorkspace` chooses approved role standards at scheduling and the reviewer scorer exposes only the exactly scheduled plan. Real capacity/principal/browser acceptance remains pending.
2. **Human approval and suitability evidence.** Maker/checker may govern role plan status but have not verified professionally reviewed question validity, calibration, reasonable accommodations or job analysis in a live tenant.
3. **Migration/cross-service consistency.** Authenticate existing V1 historic scorecards and active interviews on real tenant, including reverse compatibility; old write retired with 410, but all deployed clients and transitions must use the new V2 path.
4. **Live acceptance.** Current exact-head Python and client tests must finish SUCCESS. Then authenticated HR Manager→HR Director→candidate browser, real Mongo readback, multi-round assignment and SES delivery/RVSP/Finance custody evidence required.
5. **Retention and privacy.** Controlled POPIA retention/deletion/hold, assessment confidentiality, evidence access/export and candidate rights must be certified separately.

This is **committed implementation with pending integration certification**, not a declaration that a real candidate was assessed or that production is ready.

## 8. Separation of evidence from work not yet performed

This is an **audited report, not a claim of production remediation**. No interview scoring source, schema migration, deployed SES infrastructure, live application data, principal assignment or employee record was changed by this report. No Mac localhost browser automation, candidate emails, mobile portal response, real production AWS deployment or production Mongo transaction was executed from this conversation. The exact authenticated live screenshot is an empty-state acceptance only.

### Final verdict

**UI discoverability: accepted in screenshot. Session/outcome/consent/provider code: present and CI tested. Validated structured multi-round interview scoring: NOT READY. Real end-to-end human hiring, candidate RSVP and finance/legal continuity: NOT CERTIFIED.**

---

ARTIFACT: WILSY OS HR19 Interview Process, Scoring and Production-Readiness Forensic Audit
VERSION: v1.6.0-HR19-GLOBAL-APPLICANT-CONTACT-UX
AUTHORITY BOUNDARY: Documentation only; source-owned workflows and independent IAM/selection unchanged.
TENANT POSTURE: Exact-tenant, privacy-minimal audit evidence only.
FAIL-CLOSED POSTURE: Never replace a missing real interaction or score with a synthetic success.
FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
END OF WILSY OS SOVEREIGN ARTIFACT
