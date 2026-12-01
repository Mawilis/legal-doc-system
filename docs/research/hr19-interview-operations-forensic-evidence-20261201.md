# WILSY OS HR19 — Interview Operations Forensic Evidence and Implementation Contract

TITLE: WILSY OS HR19 Interview Operations Forensic Evidence
VERSION: v1.0.0-HR19-INTERVIEW-DISCOVER-MAP
AUTHORITY: Wilsy OS Core Governance
EPITOME: Source-verified interview subsystem inventory and fail-closed implementation / certification boundaries.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/docs/research/hr19-interview-operations-forensic-evidence-20261201.md
COLLABORATION / OWNERSHIP: HR Director, HR Manager, tenant-authorized interviewers; EOS hiring lifecycle, evidence custody, My Work, notification and candidate-facing clients.
CERTIFICATION / UPDATE DATE: 2026-12-01
CHANGELOG: v1.0.0-HR19-INTERVIEW-DISCOVER-MAP — Records exact HR18 interview implementation, missing operating commands, relationship matrix and certification plan without asserting unexecuted checks.
COMPLIANCE: Repository AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA; tenant policy and separation of duties.
SECURITY / PRIVACY POSTURE: Fail closed, protected candidate personal data, authorized readback; no false booking, delivery or verified-custody claims.
TENANT BOUNDARY: All interview records, panel memberships, invitations, notes, reads and transitions require exact tenant scope.
AUTHORITY BOUNDARY: Scheduling, recording an assessment, choosing a candidate, approving an offer and admitting an employee are distinct actions.
FINANCIAL AUTHORITY BOUNDARY: Interview work never authorizes compensation, FTE reservation, payment or settlement. Kennel EOS remains the sole financial execution authority.

## Evidence scope and verdict

Source inspected from GitHub branch `eos/hr18-offer-to-acceptance-hardening-20261130` on 2026-12-01; current browser screenshot is `/people/hiring`, HR Director capacity, showing 2 approved roles, 0 candidates and 0 candidates in interview, with offers pending verification. The screenshot is not proof of a candidate or an interview record.

**VERDICT: Interview scorecard recording exists; end-to-end interview scheduling and operating lifecycle are NOT CERTIFIED and must not be marked complete.** No source files were modified by this investigation. This is a bounded forensic architecture artifact, not a claim of installed HR19 commands.

## Discover / relationship matrix

| Surface | Current observed implementation | Classification | Operational consequence |
| --- | --- | --- | --- |
| `client/src/components/hr/HrDashboard.jsx` | Candidate pipeline, stage transition command, visible Interview scorecard action only for `INTERVIEW` candidates, four scored criteria; verified custody gate and source readback | CLIENT SURFACE | Existing interview assessment UI is not a schedule, panel, calendar or invitation workspace |
| `client/src/services/hrService.js` | `recordHiringInterviewScorecard`, `getHiringInterviewScorecard`, `getHiringInterviewScorecards` | ADAPTER | Supports scorecard transport, not session scheduling or appointment dispatch |
| `tools/eos/api/hiring_lifecycle_router.py` | POST/GET `/hr/hiring/candidates/{candidate_id}/interview-scorecards` and exact-scorecard GET. POST requires `_CANDIDATE_TRANSITION`, current INTERVIEW stage/revision and verified candidate evidence | CANONICAL API | Scorecard cannot assign interviewer, advance stage or decide offer |
| `tools/eos/saas/hr/interview_scorecard_registry.py` | Immutable per-reviewer/per-candidate-revision rubric, SHA3-512 fingerprint, tenant-scoped idempotent event and bounded readback | CANONICAL EVIDENCE | Auditable scoring, but no session schedule or operational outcome custody |
| `tests/unit/test_interview_scorecard_registry.py` | Synthetic unit contracts for rubric validation, replay, scope and readback | TEST EVIDENCE | Unit presence is not live Mongo/browser certification |
| Candidate evidence registry and protected profile source | Existing custody referenced by scorecard route | CANONICAL PREREQUISITE | Do not store notes/contact details in scorecard rows |
| Headcount, requisition, candidate lifecycle | Approved requisition and candidate admission required before progressing to interview | CANONICAL PREREQUISITE | No candidate exists on screenshot's current page; no truthful booking can yet be created |
| My Work, notifications, calendar, identity resolution | Not established for interview scheduling in this bounded inspection | UNKNOWN / REQUIRES FORENSICS | Do not claim task delivery, interviewer assignment, calendar sync or notification success |

## Current proven scorecard contract

- `POST /hr/hiring/candidates/{candidate_id}/interview-scorecards` requires `Idempotency-Key`, `expected_candidate_revision`, `scores`, `evidence_reference`, `evidence_fingerprint`.
- Required rubric fields are `role_competence`, `problem_solving`, `communication`, and `professional_conduct`, each an integer in 1..5.
- Candidate must currently be `INTERVIEW`, with expected revision equal to source revision. Evidence kind must be `CANDIDATE_PROFILE` and content digest must match. Reviewer principal derives from the authenticated identity.
- Evidence event and scorecard write are transaction-bound; scorecard creation does not change stage, approve offers, book meetings or admit employment.
- The explicit absence of interview assignment/scheduling is stated in the existing router's docstring. Therefore scorecard create is not an interview booking endpoint.

## Target HR19 daily work chain (not yet implemented/certified)

1. **Open candidate and approved role.** Only a current source-backed candidate associated with an approved exact-tenant requisition can enter interview operations. No fake applicant rows.
2. **Prepare interview session.** Authorized HR user chooses interview type, standard role-specific competencies, duration/time zone, channel/location, panel membership and candidate availability; server returns source-issued opaque session ID and revision.
3. **Govern panel admission.** Check every interviewer has active membership and the required tenant-scoped interview role; conflict-of-interest declaration and accessible accommodations are considered without leaking protected information.
4. **Schedule / reschedule / cancel.** Idempotent revision-checked commands own state `DRAFT -> SCHEDULED -> CONFIRMED -> IN_PROGRESS -> COMPLETED` with exceptional `CANCELLED` / `NO_SHOW`. Changes preserve immutable prior versions and reasons.
5. **Deliver invitations.** Persist outbox intent separately from delivery. Provider accepted does not mean recipient delivered, and neither means candidate confirmed. Persist transport receipts and retry safely.
6. **Drive My Work and calendar.** HR coordinator sees awaiting scheduling and confirmations; panel sees assigned interviews and deadlines; HR Director sees exceptions and candidate selection, all via exact tenant IAM and source-derived projections.
7. **Conduct structured interview.** Use a role-derived question set, competency anchors (1–5), objective evidence and independent reviewer scorecards; preserve panel attribution and dissent. Do not substitute an aggregate AI score for human decisions.
8. **Complete & select.** Session completion only after required evidence and reviewer submissions. Separate authorized selection command compares role criteria and interview evidence and records reason and maker/checker status; it does NOT automatically create an offer.
9. **Observe.** Monitor overdue confirmations, absent panel members, missing rubric evidence, time to interview, drop-off and source outages without collecting excessive personal information.

## Critical security, legal and trust gates

- POPIA purpose limitation, confidentiality and retention policy for unsuccessful candidates; role-bounded access, secure evidence custody and audited exports/deletions. No personal interview notes in clear-text telemetry.
- Equal and job-related questioning, consistent rubrics and reasonable accommodation flow; do not score protected characteristics.
- No OAuth/calendar invitation means no booking or attendee acceptance claim. No external transport receipt means no delivered claim.
- Tenant isolation at every read, assignment, calendar event, command, index, replay and notification dispatch.
- Maker-checker for selection/offer decisions; an assigned interviewer does not receive offer approval, employment admission, payroll or IAM grant.
- Financial authority is distinct: approved requisition/FTE and offer funding are verified by their own services, not inferred from interview completion.

## Proposed canonical ownership and wiring (implementation specification)

**Primary future file:** `tools/eos/saas/hr/interview_session_registry.py` for source-owned session state, transactionally persisted events, tenant-first indexes, optimistic revisions, exact-scope idempotency and guarded transitions. Author its complete schema, transaction contract, versioned header and seal under AGENTS.md before certification. This file does not exist as a certified HR19 artifact in this delivery.

**Related read-only discovery targets for separate one-file deliveries:** `tools/eos/api/hiring_lifecycle_router.py` or a purpose-built interview router (authenticated operation-specific HTTP commands); `tools/eos/api/tenant_authorization_http.py` (IAM capabilities); `tools/eos/saas/hr/hiring_lifecycle_registry.py` (candidate/requisition currentness); `tools/eos/saas/hr/interview_scorecard_registry.py` (rubric custody); `client/src/services/hrService.js` (transport); `client/src/components/hr/HrDashboard.jsx` (task-first UI); My Work projections and external invitation/calendar outbox adapters. Do not add duplicate candidate or invitation truth.

## Production acceptance matrix — all pending, not passed

| Gate | Required assertion | Status |
| --- | --- | --- |
| Source admission | Candidate + approved requisition exact-tenant and currently authorized session | NOT RUN |
| CRUD and revision | Create, schedule, reschedule, cancel, complete, independent reviewer updates, idempotent replay | NOT IMPLEMENTED |
| Authorization | HR Manager / HR Director / interviewer capabilities; denied Owner fallback; cross-tenant indistinguishability | NOT RUN |
| Real database | Replica-set concurrency, unique tenant-first indexes, majority transaction readback, replay | NOT RUN |
| Evidence | Immutable chronology, SHA3-512 semantic proof, protected notes and digest-custody verification | NOT RUN |
| External capability | Outbox queued vs provider accepted vs delivered vs acknowledged provenance | NOT IMPLEMENTED |
| UI operations | Stable `/people/hiring` route, accessible status tones, working footer, keyboard use and refresh persistence | NOT RUN |
| E2E live browser | HR coordinator schedules candidate; panel records rubric; Director independently decides; all persisted | NOT RUN |
| Governance artifact | Header, semantic version, changelog and seal on each modified production source; exact-head CI | NOT RUN |

## Research basis (external, not evidence of WILSY implementation)

- CIPD, *Selection methods*, 2026: structured, job-related assessment, interviewer training and comparable evidence: https://www.cipd.org/en/knowledge/factsheets/selection-factsheet/
- SHRM, *Build Consistent Hiring Decisions with Job Interview Rating Scales*, 2026: behavior-anchored scoring, calibration and consistent assessment: https://www.shrm.org/in/topics-tools/news/talent-acquisition/build-consistent-hiring-decisions-with-job-interview-rating-scal
- South African POPIA legislation and Information Regulator guidance govern candidate-data processing; retention must be evaluated against applicable legal obligations, not hard-coded from generic guidance.

## Forensic execution disclosure

Inspected GitHub files and current user-provided browser screenshot only. No Mac localhost connection; no authenticated HR workflow executed; no actual candidate, interview, appointment, invitation, scorecard or source record created by this report. No unit, integration, Playwright, exact-head CI, `git diff --check`, `git status --short`, Python compile or Pyright tests executed. This report is research and mapping evidence, **not live certification**.

---

ARTIFACT: WILSY OS HR19 Interview Operations Forensic Evidence
VERSION: v1.0.0-HR19-INTERVIEW-DISCOVER-MAP
AUTHORITY BOUNDARY: Discovery and design only; EOS alone owns authorized HR commands
TENANT POSTURE: Exact-tenant fail closed
FAIL-CLOSED POSTURE: No invented interview booking, candidate, delivery or certification
FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
END OF WILSY OS SOVEREIGN ARTIFACT
