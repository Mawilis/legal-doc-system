/**
 * TITLE: WILSY OS — Founder employment appointment readiness
 * VERSION: v1.24.6-FOUNDER-SOURCE-LOADING
 * AUTHORITY: Python EOS authorized Organization and Founder headcount sources.
 * EPITOME: An actionable evidence-first view separating Owner designation,
 *   corporate office and employment, without minting an employee or IAM.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/FounderEmploymentReadiness.jsx
 * COLLABORATION / OWNERSHIP: OwnerPeopleGovernanceWorkspace, EOS headcount and
 *   Organization registries, future corporate-evidence and employee admission owners.
 * CERTIFICATION / UPDATE DATE: 2026-12-02
 * CHANGELOG: v1.24.6-FOUNDER-SOURCE-LOADING keeps source reads in a neutral pending state until Organization, Headcount and staffing-link readbacks complete; no transient unavailable status is shown while reads are in flight.
 * HISTORICAL CHANGELOG: v1.22.0-FOUNDER-HIRING-PROGRESS-PROJECTION adds source-backed hiring-stage handoff.
 * HISTORICAL CHANGELOG: v1.21.2-STAFFING-INTERVIEW-SEPARATION distinguishes staffing-origin Founder preparation from an independently approved or completed candidate interview; task labels do not imply agreement execution.
 * HISTORICAL CHANGELOG: v1.21.1-EARLY-RETURN-SAFE-AGREEMENT-FOCUS keeps the deep-link focus hook before the denied-session early return, preserving stable React hook order while retaining exact instruction/link checks.
 * HISTORICAL CHANGELOG: v1.21.0-VERIFIED-AGREEMENT-DEEP-LINK-FOCUS introduced one-time focus on the verified Founder instruction.
 * HISTORICAL CHANGELOG: v1.20.0-EXACT-DOCUMENT-EXECUTION-PREFLIGHT introduced document preflight and independent legal/funding/identity signing gates.
 * HISTORICAL CHANGELOG: v1.19.0-GOVERNED-LEGAL-TEMPLATE-STATUS distinguishes independently approved Legal template from signing and employee acceptance in the exact Founder dossier readback.\n * HISTORICAL CHANGELOG: v1.18.0-ATTESTED-FUNDING-STATUS-IN-HEADQUARTERS displays source-audited budget/FTE reserve status separately from legal signatures, without disguising review as committed funds.\n * HISTORICAL CHANGELOG: v1.17.1-FINANCE-REVIEW-NOT-RESERVED-STATUS distinguishes recorded Finance compensation review from actual reservation and approved/executed agreement in the shared Founder case.\n * HISTORICAL CHANGELOG: v1.17.0-AGREEMENT-DOSSIER-CASE-READBACK connects the exact Founder FEI to independently sourced agreement dossier status, preserving blocked execution and rejecting stale or foreign claims.\n * HISTORICAL CHANGELOG: v1.16.0-FOUNDER-SOURCE-FOCUS-PARITY restores exact FEI and revision My Work focus in Headquarters, opens only the matching source-bound task, and reports stale revision without treating it as executable.\n * HISTORICAL CHANGELOG: v1.15.0-EOS-AGREEMENT-READINESS-READBACK adds an authenticated exact FEI/revision agreement-readiness command, validates EOS audit and prerequisite semantics, and keeps legal/signature/completion blocked without independent evidence.\n * HISTORICAL CHANGELOG: v1.14.0-FOUNDER-AGREEMENT-EXECUTION-BOUNDARY surfaces the authoritative HR17 instruction as an unfinished work item, adds a clear grounded agreement-execution boundary and authorized HR source handoff, and keeps audit data secondary without inventing signing, acceptance or admission.\n * HISTORICAL CHANGELOG: v1.13.3-FOUNDER-SOURCE-CHECK-CONSISTENCY reconciles the Corporate Director source-check row against persisted Founder declaration and displays completed internal governance in green without claiming external CIPC verification.\n * HISTORICAL CHANGELOG: v1.13.2-FOUNDER-NEXT-ACTION-STATUS removes stale independent HR Director blocker and shows Founder declaration completion from exact source evidence.\n * HISTORICAL CHANGELOG: v1.13.1-FOUNDER-DECLARATION-TDZ-REPAIR derives the current held disclosure and Founder declaration before evaluating nextAction, eliminating the render-time temporal-dead-zone ReferenceError.\n * HISTORICAL CHANGELOG: v1.13.0-FOUNDER-DIRECTOR-DECLARATION-WORKSPACE creates source-backed sole Founder declaration under Owner IAM, with explicit acknowledgement, retained idempotency and readback, without implying independent CIPC verification.
 * HISTORICAL CHANGELOG: v1.12.1-EXPLICIT-INDEPENDENT-REVIEWER names the required separate HR Director reviewer and clarifies that no staff assignment is automatically established; never implies switching Founder capacity satisfies maker-checker.\n * HISTORICAL CHANGELOG: v1.12.0-COMPACT-EVIDENCE-ACTION-UX limits evidence rows to latest secure custody by kind, collapses old/incomplete history without deleting it, explains the independent current-disclosure gate, and uses explicit success/attention/error semantics.\n * HISTORICAL CHANGELOG: v1.11.0-CIPC-INITIAL-DIRECTOR-DOCUMENT distinguishes original CIPC CoR14.1A appointment receipt from current director verification, supports protected notice registration without duplicating CoR14.3 or manually retyping issue date.\n * HISTORICAL CHANGELOG: v1.10.0-DIRECTOR-READINESS-RECONCILIATION displays actual authenticated CIPC director verification blocker from protected evidence and enterprise-enquiry sources without claiming independent identity proof.\n * HISTORICAL CHANGELOG: v1.9.3-DIRECTOR-ATTENTION-STATUS-CERT maps independently pending Corporate Director verification to explicit amber attention, retains red denial and neutral source loading.\n * HISTORICAL CHANGELOG: v1.9.2-SEMANTIC-STATUS-SPECIFICITY-CERT ensures state classes beat the broad navy typography selector, marks pending employment admission as amber action, and leaves future start dates informational.\n * HISTORICAL CHANGELOG: v1.9.1-SEMANTIC-STATE-STATUS-CERT distinguishes encrypted custody success, separate director verification pending, date passed, future date and agreement action required with compact semantic status styling.\n * HISTORICAL CHANGELOG: v1.9.0-GOVERNED-INSTRUCTION-LIFECYCLE adds compact authenticated amend/cancel actions with revised date picker, immutable audit readback, overdue guidance and no duplicate submission.\n * HISTORICAL CHANGELOG: v1.8.3-COMPACT-AUDITED-ACTION-RECEIPT replaces duplicated raw FEI/EXEC banners with concise green state, next-step guidance and opt-in verifiable audit detail.\n * HISTORICAL CHANGELOG: v1.8.2-TASK-FIRST-AGREEMENT-WORKSPACE collapses idle HR17 form into an actionable source-aware task row; expands explicitly, preserves in-flight status and EOS persistence.\n * HISTORICAL CHANGELOG: v1.8.1-HR17-VALID-DATE-SUBMISSION repairs double-escaped date regex that silently rejected valid user-selected dates; invalid dates display an explanation.\n * HISTORICAL CHANGELOG: v1.8.0-POST-AUDIT-CORRELATION runs exact dual-decision preflight, checks instruction readback and matching immutable audit event/execution reference before success, and preserves read-only recovery.\n * HISTORICAL CHANGELOG: v1.7.1-EXACT-SUBMISSION-DIAGNOSTICS exposes bounded actual EOS submission/readback status, performs read-only ambiguous-result reconciliation, and never hides 422/403/503 behind a generic message.\n * HISTORICAL CHANGELOG: v1.7.0-EOS-REASON-INTELLIGENCE adds on-demand source-verified proposed reason with provenance, human review and optional edit; no prefill or silent submit.\n * HISTORICAL CHANGELOG: v1.6.1-EMPLOYMENT-FORM-LAYOUT repairs the HR17 responsive form grid, visible reason textarea, compact acknowledgement and submit alignment without changing governed EOS commands.\n * HISTORICAL CHANGELOG: v1.6.0-FOUNDER-EMPLOYMENT-INSTRUCTION adds a verified, idempotent Founder agreement-preparation instruction with persisted EOS readback and separate no-employment status.\n * HISTORICAL CHANGELOG: v1.5.5-COMPACT-SOURCE-READINESS removes duplicate bottom-of-workspace disclaimer; retains EOS-status-based director and employment boundaries in task-first readiness and evidence custody.\n * HISTORICAL CHANGELOG: v1.5.4-ACCESSIBLE-DISCLOSURE-CALENDAR implements an explicit, accessible inline CIPC disclosure issue-date calendar independent of native browser picker behavior, retaining exact user-selected dates and EOS source-backed CoR14.3 custody.\n * HISTORICAL CHANGELOG: v1.5.3-SOURCE-BACKED-CIPC-DATE preserves the verified CoR14.3 source date, removes redundant upload/date entry for already-custodied certificates and retains the real document-date requirement only for new CIPC disclosures.
 * HISTORICAL CHANGELOG: v1.5.2-CORPORATE-IAM-DENIAL-DIAGNOSTIC directs Owner toward current role-assignment, membership and selected-capacity inspection rather than falsely implying a missing policy definition or issuing permissions.
 * CHANGELOG: v1.5.1-SEMANTIC-STATUS-CONTRAST applies accessible semantic success/denied/pending text to the live source-derived status summary and audit disclosures without changing EOS records, IAM, or commands.
 * CHANGELOG: v1.5.0-TASK-FIRST-READINESS puts source-backed completion and next blocker above the fold, collapses detailed audit rows, and retains all independent verification, authorization and link commands.
 * CHANGELOG: v1.4.1-STAFFING-LINK-READBACK-CERTAINTY requires an exact readback before claiming a saved link, reconciles interrupted responses without duplicating commands and reports safe EOS domain errors for remediation.\n * CHANGELOG: v1.4.0-SOURCE-BOUND-FOUNDER-STAFFING-LINK adds exact-tenant verified approved staffing-link readback and an explicit Founder acknowledgement command only for unique approved Senior Architect position and requisition, without granting identity or employment.
 * CHANGELOG: v1.3.0-CIPC-INDEPENDENT-REVIEW-STATUS surfaces independent CIPC documentary reviewer attestation as a distinct restricted evidence state without inventing principal identity verification, current corporate authority or employment admission.
 * CHANGELOG: v1.2.1-CIPC-FILE-INPUT-VALIDATION-COPY provides explicit safe PDF size/type guidance at selection instead of silently ignoring invalid document submissions.
 * CHANGELOG: v1.2.0-FOUNDER-EXACT-POSITION-HEADCOUNT-READINESS requires a single approved Senior Architect position and matching department before showing candidate headcount context; a title match never claims an approved position-to-requisition link or recruitment authority.
 * CHANGELOG: v1.1.0-FOUNDER-PRIVATE-CIPC-DOCUMENT-WORKFLOW adds current-Owner source-verified CIPC document receipts and protected multipart PDF upload, exact session guarding, stable idempotency per selected file, safe KMS/service failures, and no inferred directorship.
 * CHANGELOG: v1.0.1-FOUNDER-NEXT-AUTHORIZED-ACTION changes the next HR action according to verified position and headcount state, without executing commands under Owner capacity or treating a role-title match as a linked employee.
 * CHANGELOG: v1.0.0-FOUNDER-POSITION-HEADCOUNT-READINESS provides exact-tenant, authenticated Founder decision readiness,
 *   verified Senior Architect position and headcount checks, precise unavailable
 *   states and next actions; corporate appointment and employment remain unverified.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2.
 * SECURITY / PRIVACY POSTURE: No identification numbers, protected applicant data,
 *   corporate evidence bytes, new principal, or uncontrolled employment record.
 * TENANT BOUNDARY: Canonical WILSY employer only, current selected Owner session.
 * AUTHORITY BOUNDARY: A successful Founder headcount read verifies a currently
 *   authorized EOS Owner/Founder boundary; it does not issue employment authority.
 * FINANCIAL AUTHORITY BOUNDARY: No compensation or financial execution.
 */
import React,{useCallback,useEffect,useRef,useState} from 'react';
import api from '../../services/api.js';
import {getFounderHiringProgress} from '../../services/hrService.js';
import FounderAgreementExecutionDesk from './FounderAgreementExecutionDesk.jsx';
import {useLocation} from 'react-router-dom';

const TENANT='WILSYTENANT-4CD2FZ4O';
const VERSION='WILSY-HEADCOUNT-OVERVIEW/V1';

const css=`
.founderEmployment {display:grid;gap:13px;color:#183450!important;-webkit-text-fill-color:#183450!important}
.founderEmployment :is(h2,h3,p,span,strong,dt,dd,label){color:#183450!important;-webkit-text-fill-color:#183450!important;text-transform:none!important;letter-spacing:normal!important}
.founderEmployment__heading{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.founderEmployment__priority{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:18px;padding:18px 20px;border:1px solid var(--wilsy-dna-sky,#17bdf2);border-left:5px solid var(--wilsy-dna-cobalt,#2436a4);border-radius:12px;background:linear-gradient(112deg,rgba(36,54,164,.09) 0%,rgba(23,189,242,.055) 48%,#fff 100%);box-shadow:0 5px 18px rgba(16,35,86,.09),inset 0 1px 0 rgba(255,255,255,.9)}
.founderEmployment__priorityEyebrow{display:inline-flex;align-items:center;gap:8px;width:max-content;max-width:100%;font-size:11px;font-weight:850;letter-spacing:.075em;text-transform:uppercase;color:var(--wilsy-status-attention-text,#925400)!important;-webkit-text-fill-color:var(--wilsy-status-attention-text,#925400)!important}
.founderEmployment__priorityEyebrow:before{content:"";width:8px;height:8px;flex:0 0 8px;border-radius:50%;background:var(--wilsy-status-attention-text,#b7791f);box-shadow:0 0 0 3px rgba(245,158,11,.16)}
.founderEmployment__priority h2{font-size:19px;line-height:1.25;margin:0;font-weight:850;color:var(--wilsy-dna-cobalt,#2436a4)!important;-webkit-text-fill-color:var(--wilsy-dna-cobalt,#2436a4)!important}
.founderEmployment__priority p{margin:0;max-width:850px;font-size:13px;line-height:1.55;color:#344b68!important;-webkit-text-fill-color:#344b68!important}
.founderEmployment__priority .founderEmployment__button{background:linear-gradient(110deg,var(--wilsy-dna-cobalt,#2436a4),var(--wilsy-dna-royal,#3957ff) 58%,#167da9);color:#fff!important;-webkit-text-fill-color:#fff!important;border:1px solid var(--wilsy-dna-sky,#17bdf2);box-shadow:0 5px 14px rgba(36,54,164,.22),inset 0 1px 0 rgba(255,255,255,.18);white-space:nowrap;min-height:48px;padding:12px 18px;transition:transform .16s ease,box-shadow .16s ease,filter .16s ease}
.founderEmployment__priority .founderEmployment__button:hover:not(:disabled){transform:translateY(-1px);filter:brightness(1.06);box-shadow:0 8px 20px rgba(36,54,164,.28),0 0 0 3px rgba(23,189,242,.13)}
.founderEmployment__priority .founderEmployment__button:focus-visible{outline:3px solid var(--wilsy-dna-sky,#17bdf2);outline-offset:3px}
@media(prefers-reduced-motion:reduce){.founderEmployment__priority .founderEmployment__button{transition:none}.founderEmployment__priority .founderEmployment__button:hover:not(:disabled){transform:none}}
.founderEmployment__priorityMain{display:grid;gap:6px;min-width:0}
.founderEmployment__priorityEyebrow{font-size:11px;font-weight:850;letter-spacing:.08em;text-transform:uppercase;color:#526b86!important;-webkit-text-fill-color:#526b86!important}
.founderEmployment__priority h2{font-size:18px;line-height:1.25;margin:0;font-weight:850;color:#163b63!important;-webkit-text-fill-color:#163b63!important}
.founderEmployment__priority p{margin:0;max-width:850px;font-size:13px;line-height:1.55;color:#40566f!important;-webkit-text-fill-color:#40566f!important}
.founderEmployment__priority .founderEmployment__button{background:#173f70;color:#fff!important;-webkit-text-fill-color:#fff!important;border-color:#173f70;white-space:nowrap;min-height:46px;padding:11px 17px}
.founderEmployment__completedLabel{font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:#137655!important;-webkit-text-fill-color:#137655!important}
@media(max-width:700px){.founderEmployment__priority{grid-template-columns:minmax(0,1fr)}.founderEmployment__priority .founderEmployment__button{justify-self:start;white-space:normal}}

.founderEmployment__heading h2{font-size:18px;font-weight:800;margin:0}
.founderEmployment__list{display:grid;gap:0}
.founderEmployment__item{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:12px 0;border-bottom:1px solid #dfe7f1;flex-wrap:wrap}
.founderEmployment__item:last-child{border-bottom:none}
.founderEmployment__item h3{font-size:14px;font-weight:800;margin:0 0 3px}
.founderEmployment__item p{font-size:12px;line-height:1.5;margin:0;color:#49617c!important;-webkit-text-fill-color:#49617c!important}
.founderEmployment__status{border:1px solid #a3b6cf;padding:4px 9px;border-radius:6px;font-size:11px;font-weight:800;background:#edf2f8}
.founderEmployment__status--ready{border-color:#137655;background:#e7f8f0;color:#086343!important;-webkit-text-fill-color:#086343!important}
.founderEmployment__status--pending{border-color:#b3a17f;background:#f5f1e8;color:#805200!important;-webkit-text-fill-color:#805200!important}
.founderEmployment__status--attention{border-color:#c38c34;background:#fff2d8;color:#805200!important;-webkit-text-fill-color:#805200!important}
.founderEmployment__statusSuccess{color:#126346!important;-webkit-text-fill-color:#126346!important;font-weight:750}
.founderEmployment__statusAttention{color:#805200!important;-webkit-text-fill-color:#805200!important;font-weight:750}
.founderEmployment__statusInfo{color:#254b72!important;-webkit-text-fill-color:#254b72!important;font-weight:650}
.founderEmployment__statusNeutral{color:#4b6078!important;-webkit-text-fill-color:#4b6078!important}
.founderEmployment__custodyStates{display:flex;flex-wrap:wrap;align-items:center;justify-content:flex-end;gap:7px}
.founderEmployment__custodyNote{margin:0;line-height:1.5;font-size:12px;border-top:1px solid #dce5ef;padding-top:9px}
@media(max-width:650px){.founderEmployment__custodyStates{justify-content:flex-start}}
.founderEmployment__actions{display:flex;gap:9px;flex-wrap:wrap}
.founderEmployment__button{padding:9px 13px;min-height:42px;border:1px solid #9db2d1;border-radius:8px;background:#fff;color:#153c75!important;-webkit-text-fill-color:#153c75!important;font-size:13px;font-weight:750;cursor:pointer}
.founderEmployment__button:focus-visible{outline:3px solid #2563eb;outline-offset:2px}
.founderEmployment__button:disabled{cursor:not-allowed;opacity:.55}
.founderEmployment__notice{padding:12px;background:#f6f9fd;border:1px solid #cbd9e9;border-radius:8px;font-size:12px;line-height:1.6}
.founderEmployment__evidence{display:grid;gap:12px;padding:15px;border:1px solid #d2deeb;border-radius:10px}
.founderEmployment__evidence h3{font-size:15px;font-weight:800}
.founderEmployment__executionNext{display:grid;gap:10px;padding:13px 15px;background:#fff9eb;border:1px solid #bd8a2a;border-radius:8px;color:#593a06!important;-webkit-text-fill-color:#593a06!important}
.founderEmployment__executionNext strong,.founderEmployment__executionNext p{color:#593a06!important;-webkit-text-fill-color:#593a06!important}
.founderEmployment__executionNext p{margin:0;line-height:1.55;font-size:13px}
.founderEmployment__executionNext ol{margin:0;padding-left:22px;display:grid;gap:5px;font-size:13px}
.founderEmployment__executionNext li{color:#593a06!important;-webkit-text-fill-color:#593a06!important}
.founderEmployment__executionNext .founderEmployment__button{justify-self:start}
.founderEmployment__instructionWorkspace{border:1px solid #d2deeb;border-radius:10px;min-width:0}
.founderEmployment__instructionSummary{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:12px 15px}
.founderEmployment__instructionSummaryText{display:grid;gap:4px;min-width:0}
.founderEmployment__instructionSummaryText h3{font-size:15px;font-weight:800;margin:0}
.founderEmployment__instructionSummaryActions{display:flex;gap:8px;flex-wrap:wrap}
.founderEmployment__instructionDetails{display:grid;gap:12px;padding:14px 15px;border-top:1px solid #d2deeb}

.founderEmployment__instructionReceipt{display:grid;gap:12px;min-width:0}
.founderEmployment__receiptHeadline{display:flex;align-items:flex-start;gap:10px}
.founderEmployment__receiptHeadline p{margin:2px 0 0}
.founderEmployment__receiptCheck,.founderEmployment__receiptAttention{display:inline-grid;place-items:center;border-radius:50%;font-size:13px;font-weight:800;flex:0 0 23px;width:23px;height:23px}
.founderEmployment__receiptCheck{background:#dff2e8;color:#126346}
.founderEmployment__receiptAttention{background:#fff0d6;color:#885100}
.founderEmployment__receiptSuccess{color:#126346!important;-webkit-text-fill-color:#126346!important;font-weight:750}
.founderEmployment__receiptAttentionText{color:#885100!important;-webkit-text-fill-color:#885100!important;font-weight:750}
.founderEmployment__receiptMeta{font-size:12px;color:#486079!important;-webkit-text-fill-color:#486079!important}
.founderEmployment__receiptNext{margin:0!important;font-size:12px;line-height:1.5;color:#263e58!important;-webkit-text-fill-color:#263e58!important}
.founderEmployment__lifecycle{display:grid;gap:10px;min-width:0}
.founderEmployment__lifecycleActions{display:flex;align-items:center;gap:9px;flex-wrap:wrap}
.founderEmployment__lifecycleEditor{display:grid;gap:9px;max-width:470px;min-width:0}
.founderEmployment__lifecycleEditor .founderEmployment__dateRow input{min-width:0;width:100%;box-sizing:border-box;border:1px solid #a0b5d2;border-radius:8px;padding:10px}
.founderEmployment__lifecycleEditor .founderEmployment__calendar{width:min(100%,340px)}
.founderEmployment__receiptAudit{border-top:1px solid #dce5ef;padding-top:9px;max-width:100%}
.founderEmployment__receiptAudit summary{font-size:12px;font-weight:700;color:#174578!important;-webkit-text-fill-color:#174578!important;cursor:pointer;width:max-content;max-width:100%}
.founderEmployment__receiptAudit summary:focus-visible{outline:3px solid #2563eb;outline-offset:2px}

.founderEmployment__receiptHistoryButton{display:inline-flex;align-items:center;border:0;padding:5px 0;margin-top:7px;background:transparent;color:#174578!important;-webkit-text-fill-color:#174578!important;font-size:12px;font-weight:700;cursor:pointer}
.founderEmployment__receiptHistoryButton:focus-visible{outline:3px solid #2563eb;outline-offset:2px}
.founderEmployment__receiptHistory{margin:4px 0;padding-left:20px;font-size:12px;line-height:1.6;color:#263e58}

.founderEmployment__receiptAudit dl{display:grid;gap:8px;margin:12px 0 0;font-size:12px}
.founderEmployment__receiptAudit dl>div{display:grid;grid-template-columns:minmax(110px,180px) minmax(0,1fr);gap:12px;align-items:baseline}
.founderEmployment__receiptAudit dt{font-weight:700;color:#536782}
.founderEmployment__receiptAudit dd{margin:0;overflow-wrap:anywhere;color:#193854}
@media(max-width:650px){.founderEmployment__receiptAudit dl>div{grid-template-columns:minmax(0,1fr);gap:3px}}

.founderEmployment__instructionInlineStatus,.founderEmployment__instructionInlineError{font-size:12px;line-height:1.5;padding:0 15px 12px;margin:0}
.founderEmployment__instructionInlineError{color:#a12a30!important;-webkit-text-fill-color:#a12a30!important}

.founderEmployment__upload{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.founderEmployment__upload label{display:grid;gap:5px;font-size:12px;font-weight:700}
.founderEmployment__upload input,.founderEmployment__upload select{background:#fff;border:1px solid #a0b5d2;padding:10px;border-radius:8px;min-height:43px;color:#193854;-webkit-text-fill-color:#193854}
.founderEmployment__upload button{align-self:end}

/* HR17 task-first agreement request: scoped fields do not inherit the PDF upload grid. */
.founderEmployment__instructionForm{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);column-gap:16px;row-gap:16px;align-items:start;width:100%;max-width:100%;min-width:0}
.founderEmployment__instructionField{display:flex!important;flex-direction:column;gap:7px;min-width:0;width:100%;font-size:13px!important;font-weight:700;line-height:1.35}
.founderEmployment__instructionField>span:first-child{display:block}
.founderEmployment__instructionForm .founderEmployment__datePicker,.founderEmployment__instructionForm .founderEmployment__dateRow{width:100%;max-width:100%;min-width:0}
.founderEmployment__instructionForm .founderEmployment__dateRow input{width:100%;min-width:0;min-height:44px;box-sizing:border-box}
.founderEmployment__instructionForm .founderEmployment__dateRow button{flex:none;align-self:stretch;white-space:nowrap;min-height:44px}
.founderEmployment__instructionReason{box-sizing:border-box;display:block!important;width:100%!important;min-width:0;min-height:94px!important;height:auto;resize:vertical;padding:10px 12px!important;border:1px solid #9db2d1!important;border-radius:8px!important;background:#fff!important;color:#183450!important;-webkit-text-fill-color:#183450!important;font:inherit;font-weight:500!important;line-height:1.45}
.founderEmployment__reasonReview{display:grid;gap:9px;min-width:0;padding:10px;border:1px solid #cbd9e9;border-radius:9px;background:#f6f9fd}
.founderEmployment__reasonText{font-size:12px;line-height:1.55;overflow-wrap:anywhere;margin:0!important;white-space:pre-wrap}
.founderEmployment__reasonReview .founderEmployment__button{justify-self:start;align-self:auto}
.founderEmployment__instructionReason:focus-visible{outline:3px solid #2563eb;outline-offset:2px}
.founderEmployment__instructionAck{grid-column:1/-1;display:flex!important;flex-direction:row!important;align-items:flex-start;gap:10px;font-size:12px!important;font-weight:500!important;line-height:1.5;cursor:pointer}
.founderEmployment__instructionForm .founderEmployment__instructionAck input[type="checkbox"]{width:18px!important;height:18px!important;min-height:18px!important;flex:0 0 18px;margin:1px 0 0!important;padding:0!important;accent-color:#146b52}
.founderEmployment__instructionActions{grid-column:1/-1;display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.founderEmployment__instructionForm .founderEmployment__instructionActions button{min-width:220px;align-self:auto}
.founderEmployment__instructionHelp{font-size:12px;color:#49617c!important;-webkit-text-fill-color:#49617c!important}
.founderEmployment__instructionProgress{display:flex;align-items:center;gap:8px;flex-basis:100%;font-size:13px;line-height:1.45;font-weight:650;color:#153b67!important;-webkit-text-fill-color:#153b67!important}
.founderEmployment__instructionProgress[role="alert"]{color:#a12a30!important;-webkit-text-fill-color:#a12a30!important}
.founderEmployment .founderEmployment__hiringProgressError{display:flex;align-items:flex-start;gap:10px;margin:12px 0 0;padding:13px 15px;border:1px solid #dc2626;border-left:5px solid #b91c1c;border-radius:9px;background:#fef2f2;color:#991b1b!important;-webkit-text-fill-color:#991b1b!important;font-weight:750;line-height:1.5;box-shadow:0 1px 3px rgba(127,29,29,.10)}
.founderEmployment .founderEmployment__hiringProgressError:before{content:"!";display:inline-grid;place-items:center;flex:0 0 20px;width:20px;height:20px;border-radius:50%;background:#b91c1c;color:#fff!important;-webkit-text-fill-color:#fff!important;font-size:13px;font-weight:900}
.founderEmployment .founderEmployment__hiringProgressError *{color:#991b1b!important;-webkit-text-fill-color:#991b1b!important}
.founderEmployment__busy{display:inline-block;width:15px;height:15px;border:2px solid #aac1df;border-top-color:#174578;border-radius:50%;animation:founderEmploymentBusy .8s linear infinite;flex:none}
@keyframes founderEmploymentBusy{to{transform:rotate(360deg)}}
@media(prefers-reduced-motion:reduce){.founderEmployment__busy{animation:none;border-top-color:#174578}}

@media(max-width:760px){.founderEmployment__instructionForm{grid-template-columns:minmax(0,1fr)}.founderEmployment__instructionForm .founderEmployment__dateRow{flex-wrap:wrap}.founderEmployment__instructionActions button{width:100%}}

.founderEmployment__datePicker{display:grid;gap:7px;min-width:0}
.founderEmployment__dateRow{display:flex;gap:7px;min-width:0}
.founderEmployment__dateRow input{flex:1;min-width:0;cursor:pointer}
.founderEmployment__dateRow button,.founderEmployment__calendar button{min-height:42px;border:1px solid #a0b5d2;border-radius:7px;background:#fff;color:#173b6e!important;-webkit-text-fill-color:#173b6e!important;font-size:13px;font-weight:700;cursor:pointer;padding:8px}
.founderEmployment__calendar{border:1px solid #9db2d1;border-radius:9px;background:#fff;padding:12px;max-width:360px;box-shadow:0 6px 20px #173b6e1b;display:grid;gap:9px}
.founderEmployment__calendarNav{display:flex;justify-content:space-between;align-items:center;gap:8px}
.founderEmployment__calendarNav strong{font-size:13px;text-align:center}
.founderEmployment__calendarGrid{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px}
.founderEmployment__calendarGrid span{text-align:center;font-size:11px;font-weight:700;color:#4a617d!important;-webkit-text-fill-color:#4a617d!important;line-height:32px}
.founderEmployment__calendarGrid button{padding:0;min-height:35px}
.founderEmployment__calendarGrid button[aria-pressed="true"]{background:#174578;color:#fff!important;-webkit-text-fill-color:#fff!important}
.founderEmployment__calendar button:disabled{opacity:.4;cursor:not-allowed}
.founderEmployment__calendar button:focus-visible,.founderEmployment__dateRow button:focus-visible,.founderEmployment__dateRow input:focus-visible{outline:3px solid #2563eb;outline-offset:2px}
.founderEmployment__pulse{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(230px,1fr);gap:16px;padding:15px;border:1px solid #cbd9e9;border-radius:10px;background:#f7fafd}
.founderEmployment__pulseMain,.founderEmployment__pulseSide{min-width:0;display:grid;gap:8px;align-content:start}
.founderEmployment__eyebrow{font-size:11px;font-weight:800;text-transform:uppercase!important;letter-spacing:.04em!important;color:#415a77!important}
.founderEmployment__pulseMain h3{font-size:17px;line-height:1.3;margin:0}
.founderEmployment__pulseMain p,.founderEmployment__pulseSide p{font-size:12px;line-height:1.55;margin:0;color:#415a77!important}
.founderEmployment__quickFacts{display:flex;gap:7px;flex-wrap:wrap}
.founderEmployment__quickFacts span{font-size:11px;font-weight:750;border:1px solid #c5d5e8;background:#fff;padding:6px 8px;border-radius:6px}
.founderEmployment__pulseActions{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.founderEmployment__pulseActions .founderEmployment__button{min-height:36px;display:inline-flex;align-items:center;text-decoration:none}
.founderEmployment__disclosure{border:1px solid #d2deeb;border-radius:10px;background:#fff;overflow:hidden}
.founderEmployment__disclosure>summary{cursor:pointer;padding:12px 16px;font-size:13px;font-weight:800;color:#174578}
.founderEmployment__disclosure[open]>summary{border-bottom:1px solid #d2deeb}
.founderEmployment__disclosure>.founderEmployment__list{padding:0 15px}
.founderEmployment .founderEmployment__statusTitle--denied{color:#a12622!important;-webkit-text-fill-color:#a12622!important}
.founderEmployment .founderEmployment__statusTitle--pending{color:#194b86!important;-webkit-text-fill-color:#194b86!important}
.founderEmployment .founderEmployment__statusTitle--success{color:#086343!important;-webkit-text-fill-color:#086343!important}
.founderEmployment .founderEmployment__quickFacts .founderEmployment__fact--success{color:#086343!important;-webkit-text-fill-color:#086343!important;background:#e7f8f0;border-color:#8dcfb2}
.founderEmployment .founderEmployment__quickFacts .founderEmployment__fact--pending{color:#194b86!important;-webkit-text-fill-color:#194b86!important;background:#eaf2ff;border-color:#a8c6ec}
.founderEmployment .founderEmployment__quickFacts .founderEmployment__fact--attention{color:#805200!important;-webkit-text-fill-color:#805200!important;background:#fff2d8;border-color:#d6a14b;font-weight:750}
.founderEmployment .founderEmployment__quickFacts .founderEmployment__fact--denied{color:#a12622!important;-webkit-text-fill-color:#a12622!important;background:#fff0ef;border-color:#eab3ad}
.founderEmployment .founderEmployment__statusNote--success{color:#086343!important;-webkit-text-fill-color:#086343!important;font-weight:750;overflow-wrap:anywhere}
.founderEmployment .founderEmployment__status--pending{color:#194b86!important;-webkit-text-fill-color:#194b86!important;background:#eaf2ff;border-color:#a8c6ec}

/* Sovereign semantic-status precedence. The base rule above deliberately
   normalizes ordinary copy; these higher-specificity exceptions must win
   against .founderEmployment :is(p,span,strong,...) with !important. */
.founderEmployment .founderEmployment__statusAttention,
.founderEmployment .founderEmployment__receiptNext .founderEmployment__statusAttention,
.founderEmployment .founderEmployment__receiptMeta .founderEmployment__statusAttention,
.founderEmployment .founderEmployment__receiptAttentionText,
.founderEmployment .founderEmployment__statusTitle--pending {
  color:#805200!important;-webkit-text-fill-color:#805200!important
}
.founderEmployment .founderEmployment__statusInfo,
.founderEmployment .founderEmployment__receiptMeta .founderEmployment__statusInfo {
  color:#254b72!important;-webkit-text-fill-color:#254b72!important
}
.founderEmployment .founderEmployment__statusNeutral,
.founderEmployment .founderEmployment__receiptNext .founderEmployment__statusNeutral {
  color:#4b6078!important;-webkit-text-fill-color:#4b6078!important
}
.founderEmployment .founderEmployment__statusSuccess,
.founderEmployment .founderEmployment__receiptSuccess {
  color:#126346!important;-webkit-text-fill-color:#126346!important
}
.founderEmployment .founderEmployment__status--attention{
  color:#805200!important;-webkit-text-fill-color:#805200!important;
  background:#fff2d8;border-color:#d6a14b
}

.founderEmployment .founderEmployment__status--denied{color:#a12622!important;-webkit-text-fill-color:#a12622!important;background:#fff0ef;border-color:#eab3ad}
.founderEmployment__founderDeclaration{border:1px solid #cbd9e9;border-radius:8px;padding:12px;display:grid;gap:12px;background:#f8fbff}
.founderEmployment__founderDeclarationForm{display:grid;gap:11px;font-size:12px;line-height:1.5}
.founderEmployment__founderDeclarationForm label{display:grid;gap:6px;font-weight:700}
.founderEmployment__founderDeclarationForm textarea{box-sizing:border-box;width:100%;min-height:94px;padding:10px 12px;border:1px solid #9db2d1;border-radius:8px;background:#fff;color:#183450;-webkit-text-fill-color:#183450;font:inherit;resize:vertical}
.founderEmployment__founderDeclarationForm .founderEmployment__founderDeclarationAck{display:flex;align-items:flex-start;gap:9px;font-weight:500}
.founderEmployment__founderDeclarationAck input{width:18px;height:18px;min-height:18px;flex:none;accent-color:#126346}
.founderEmployment__founderDeclarationForm button{justify-self:start}
.founderEmployment__founderDeclarationForm textarea:focus-visible{outline:3px solid #2563eb;outline-offset:2px}
.founderEmployment__evidenceRecords{display:grid;gap:0;min-width:0}
.founderEmployment__evidenceRecords .founderEmployment__item{padding:10px 0}
.founderEmployment__evidenceHistoryBar{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:8px 0;border-bottom:1px solid #dce5ef}
.founderEmployment__evidenceHistoryBar .founderEmployment__button{min-height:34px;padding:6px 10px}
.founderEmployment__directorAction{display:grid;gap:5px;padding:12px;border:1px solid #d6a14b;background:#fff8eb;border-radius:8px;font-size:12px;line-height:1.5}
.founderEmployment__directorAction p{margin:0}
.founderEmployment .founderEmployment__directorAction .founderEmployment__statusSuccess{color:#126346!important;-webkit-text-fill-color:#126346!important}
.founderEmployment .founderEmployment__uploadNotice--success{border-color:#82c9a9;background:#ecf9f2;color:#126346!important;-webkit-text-fill-color:#126346!important;font-weight:650}
.founderEmployment .founderEmployment__uploadNotice--denied{border-color:#e2a5a5;background:#fff0ef;color:#a12622!important;-webkit-text-fill-color:#a12622!important}
.founderEmployment .founderEmployment__uploadNotice--pending{border-color:#a8c6ec;background:#eaf2ff;color:#194b86!important;-webkit-text-fill-color:#194b86!important}
.founderEmployment__evidenceHistoryBar button:focus-visible{outline:3px solid #2563eb;outline-offset:2px}
.founderEmployment__evidencePagination{display:flex;align-items:center;gap:10px;justify-content:flex-end;flex-wrap:wrap}
.founderEmployment__evidencePagination .founderEmployment__button{min-height:34px;padding:6px 10px}
.founderEmployment .founderEmployment__disclosure>summary.founderEmployment__disclosureSummary--denied{color:#a12622!important;-webkit-text-fill-color:#a12622!important}
.founderEmployment .founderEmployment__disclosure>summary.founderEmployment__disclosureSummary--verified{color:#086343!important;-webkit-text-fill-color:#086343!important}
@media(max-width:820px){.founderEmployment__pulse{grid-template-columns:minmax(0,1fr)}}
@media(max-width:640px){.founderEmployment__upload{grid-template-columns:1fr}}
`;
const validOverview = data => data?.schema===VERSION && data?.source==='EOS_HEADCOUNT_REQUISITIONS'
  && data?.tenant_id===TENANT && Number.isSafeInteger(data.total) && data.total>=0
  && data.limit===100 && data.offset===0 && typeof data.hasMore==='boolean'
  && Array.isArray(data.items) && data.items.length<=100
  && data.items.every(item=>item && typeof item.position_title==='string'
    && typeof item.department_id==='string' && typeof item.requisition_id==='string'
    && ['DRAFT','SUBMITTED','APPROVED','REJECTED'].includes(item.status)
    && Number.isSafeInteger(item.revision));

export default function FounderEmploymentReadiness({
  tenantId, principalId, operatingCapacity, sessionScope, organizationRecords,
  organizationVerified, onEnterHrCapacity, onOpenHeadcount,
}){
  const location=useLocation();
  const scope=JSON.stringify([tenantId,principalId,operatingCapacity,sessionScope]);
  const scopeRef=useRef(scope);
  scopeRef.current=scope;
  const seq=useRef(0);
  const evidenceSeq=useRef(0);
  const linkSeq=useRef(0);
  const instructionSeq=useRef(0);
  const instructionPanelRef=useRef(null);
  const lastFocusedInstructionRef=useRef('');
  const [links,setLinks]=useState({scope:null,status:'PENDING',items:[],message:''});
  const [selectedFirstHirePairKey,setSelectedFirstHirePairKey]=useState('');
  const [linkAcknowledged,setLinkAcknowledged]=useState(false);
  const [linkReason,setLinkReason]=useState('');
  const [linkKey,setLinkKey]=useState('');
  const [linkSubmit,setLinkSubmit]=useState({status:'IDLE',message:''});
  const [instructions,setInstructions]=useState({scope:null,status:'PENDING',items:[]});
  const [instructionExpanded,setInstructionExpanded]=useState(false);
  const [agreementReadiness,setAgreementReadiness]=useState({status:'IDLE',instructionId:null,revision:null,checks:null,message:''});
  const [agreementCase,setAgreementCase]=useState({status:'IDLE',instructionId:null,revision:null,dossier:null,message:''});
  const [documentGate,setDocumentGate]=useState({status:'IDLE',instructionId:null,revision:null,checks:null,nextAction:'',message:''});
  const [lifecycleMode,setLifecycleMode]=useState('NONE');
  const [lifecycleStart,setLifecycleStart]=useState('');
  const [lifecycleCalendarOpen,setLifecycleCalendarOpen]=useState(false);
  const [lifecycleAcknowledged,setLifecycleAcknowledged]=useState(false);
  const [lifecycleResult,setLifecycleResult]=useState({status:'IDLE',message:''});
  const [lifecycleHistory,setLifecycleHistory]=useState({status:'IDLE',items:[]});
  const [instructionStart,setInstructionStart]=useState('');
  const [instructionCalendarOpen,setInstructionCalendarOpen]=useState(false);
  const [instructionMonth,setInstructionMonth]=useState(()=>{
    const d=new Date();return [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0')].join('-');
  });
  const [instructionReason,setInstructionReason]=useState('');
  const [reasonProposal,setReasonProposal]=useState({status:'IDLE',message:'',source:null});
  const [reasonEditing,setReasonEditing]=useState(false);
  const [instructionAcknowledged,setInstructionAcknowledged]=useState(false);
  const [instructionKey,setInstructionKey]=useState('');
  const [instructionSubmit,setInstructionSubmit]=useState({status:'IDLE',message:''});
  const [evidence,setEvidence]=useState({scope:null,status:'PENDING',items:[],message:''});
  const [directorReadiness,setDirectorReadiness]=useState({scope:null,status:'PENDING',value:null});
  const [documentKind,setDocumentKind]=useState('CIPC_COR14_3');
  const [addingDisclosure,setAddingDisclosure]=useState(false);
  const [dateCalendarOpen,setDateCalendarOpen]=useState(false);
  const [dateCalendarMonth,setDateCalendarMonth]=useState(()=>{
    const today=new Date();
    return new Date(Date.UTC(today.getFullYear(),today.getMonth(),1)).toISOString().slice(0,7);
  });
  const [documentDate,setDocumentDate]=useState('');
  const [documentFile,setDocumentFile]=useState(null);
  const [documentKey,setDocumentKey]=useState('');
  const [upload,setUpload]=useState({status:'IDLE',message:''});
  const [showEvidenceHistory,setShowEvidenceHistory]=useState(false);
  const [evidenceHistoryPage,setEvidenceHistoryPage]=useState(0);
  const [founderDeclarationExpanded,setFounderDeclarationExpanded]=useState(false);
  const [founderStatement,setFounderStatement]=useState('');
  const [founderAck,setFounderAck]=useState(false);
  const [founderDeclarationKey,setFounderDeclarationKey]=useState('');
  const [founderDeclarationResult,setFounderDeclarationResult]=useState({status:'IDLE',message:''});
  const [hiringProgress,setHiringProgress]=useState({scope:null,status:'PENDING',candidate:null,offer:null,message:''});
  const hiringProgressSeq=useRef(0);
  const admitted=tenantId===TENANT && operatingCapacity==='tenant_owner'
    && typeof principalId==='string' && principalId.length>0
    && typeof sessionScope==='string' && sessionScope.length>0;
  const [read,setRead]=useState({scope:null,status:'PENDING',items:[],total:0,hasMore:false,message:''});
  const refresh=useCallback(async()=>{
    const id=++seq.current,requested=scope;
    if(!admitted){setRead({scope:requested,status:'DENIED',items:[],total:0,hasMore:false,message:'Current canonical Owner session is required.'});return;}
    setRead({scope:requested,status:'PENDING',items:[],total:0,hasMore:false,message:''});
    try{
      const response=await api.get('/hr/headcount-requisitions/overview',{
        params:{limit:100,offset:0},headers:{'X-Tenant-ID':TENANT}
      });
      if(id!==seq.current||scopeRef.current!==requested)return;
      const body=response?.data;
      if(!validOverview(body))throw new Error('FOUNDER_HEADCOUNT_SOURCE_CONTRACT_INVALID');
      setRead({scope:requested,status:'VERIFIED',items:body.items,total:body.total,hasMore:body.hasMore,message:''});
    }catch(error){
      if(id!==seq.current||scopeRef.current!==requested)return;
      const status=error?.response?.status;
      setRead({scope:requested,status:status===403?'DENIED':'UNAVAILABLE',
        items:[],total:0,hasMore:false,
        message:status===403?'EOS has not admitted Founder headcount read for this session.':
          'Headcount readiness could not be verified against the current EOS source.'});
    }
  },[scope,admitted]);
  useEffect(()=>{void refresh();return()=>{seq.current+=1;}},[refresh]);
  const refreshEvidence=useCallback(async()=>{
    const request=++evidenceSeq.current, currentScope=scope;
    if(!admitted){setEvidence({scope:currentScope,status:'DENIED',items:[],message:'Owner session required.'});return;}
    setEvidence({scope:currentScope,status:'PENDING',items:[],message:''});
    setDirectorReadiness({scope:currentScope,status:'PENDING',value:null});
    try {
      const response=await api.get('/hr/founder/corporate-evidence',{headers:{'X-Tenant-ID':TENANT}});
      if(request!==evidenceSeq.current||scopeRef.current!==currentScope)return;
      const data=response?.data;
      const valid=data?.schema==='WILSY-FOUNDER-CORPORATE-EVIDENCE/V1'
        && data?.tenant_id===TENANT && data?.source==='EOS_PRIVATE_CORPORATE_EVIDENCE'
        && data.current_director_verified===false && Array.isArray(data.items)
        && data.items.length<=50 && data.items.every(item=>
          typeof item?.evidence_id==='string'
          && ['CIPC_COR14_3','CIPC_COR14_1A','CIPC_CURRENT_DISCLOSURE'].includes(item.document_kind)
          && ['UPLOAD_PENDING','CUSTODIED_PENDING_VERIFICATION','INDEPENDENT_REVIEW_RECORDED'].includes(item.status)
          && item.linked_to_existing_principal===true && item.current_director_verified===false
          && typeof item.original_director_appointment_documented==='boolean'
          && typeof item.independent_review_recorded==='boolean'
          && (item.founder_declaration_recorded===undefined||typeof item.founder_declaration_recorded==='boolean')
          && item.independent_review_recorded===(item.status==='INDEPENDENT_REVIEW_RECORDED')
          && Number.isFinite(Date.parse(item.registered_at)));
      if(!valid)throw Error('CORPORATE_EVIDENCE_CONTRACT_INVALID');
      setEvidence({scope:currentScope,status:'VERIFIED',items:data.items,message:''});
      try{
        const readiness=await api.get('/hr/founder/corporate-evidence/director-verification-readiness',
          {headers:{'X-Tenant-ID':TENANT}});
        if(request!==evidenceSeq.current||scopeRef.current!==currentScope)return;
        const value=readiness?.data;
        const validReadiness=value?.schema==='WILSY-FOUNDER-DIRECTOR-VERIFICATION-READINESS/V1'
          && value?.tenant_id===TENANT
          && ['NO_VERIFIED_CIPC_CUSTODY','REGISTRATION_CERTIFICATE_HELD',
            'CIPC_ENQUIRY_HELD_NOT_INDEPENDENTLY_VERIFIED',
            'CURRENT_DISCLOSURE_AWAITING_INDEPENDENT_REVIEW',
            'DOCUMENTARY_REVIEW_RECORDED_IDENTITY_UNVERIFIED',
            'INITIAL_DIRECTOR_APPOINTMENT_DOCUMENTED','FOUNDER_DIRECTOR_DECLARATION_RECORDED'].includes(value.status)
          && typeof value.next_step==='string'
          && typeof value.initial_director_appointment_documented==='boolean'
          && value.current_director_verified===false
          && value.independent_identity_bound===false
          && value.employee_admitted===false
          && value.grants_permissions===false;
        if(!validReadiness)throw Error('DIRECTOR_READINESS_SOURCE_INVALID');
        setDirectorReadiness({scope:currentScope,status:'VERIFIED',value});
      }catch{
        if(request!==evidenceSeq.current||scopeRef.current!==currentScope)return;
        setDirectorReadiness({scope:currentScope,status:'UNAVAILABLE',value:null});
      }
    }catch(error){
      if(request!==evidenceSeq.current||scopeRef.current!==currentScope)return;
      const code=error?.response?.status;
      setEvidence({scope:currentScope,status:code===403?'DENIED':'UNAVAILABLE',items:[],
        message:code===403?'Current Owner capacity lacks separately assigned corporate evidence read authority.'
          :code===404?'Your running EOS has not loaded the corporate evidence route.'
          :'Protected corporate evidence source unavailable or unverified.'});
    }
  },[admitted,scope]);
  useEffect(()=>{void refreshEvidence();return()=>{evidenceSeq.current+=1;}},[refreshEvidence]);
  useEffect(()=>{setDocumentFile(null);setDocumentDate('');setDocumentKey('');setAddingDisclosure(false);setDateCalendarOpen(false);setUpload({status:'IDLE',message:''});setShowEvidenceHistory(false);setEvidenceHistoryPage(0);setFounderDeclarationExpanded(false);setFounderStatement('');setFounderAck(false);setFounderDeclarationKey('');setFounderDeclarationResult({status:'IDLE',message:''});},[scope]);
  const submitEvidence=async event=>{
    event.preventDefault();
    const currentScope=scope;
    if(evidence.scope!==scope||evidence.status!=='VERIFIED'||upload.status==='PENDING'
       ||!documentFile||documentFile.type!=='application/pdf'||documentFile.size>8*1024*1024
       ||documentFile.size<100||!documentDate||!documentKey)return;
    setUpload({status:'PENDING',message:'Recording encrypted document custody through EOS…'});
    try{
      const form=new FormData();
      form.append('file',documentFile);
      form.append('document_kind',documentKind);
      form.append('claimed_document_date',documentDate);
      const response=await api.post('/hr/founder/corporate-evidence',form,{
        headers:{'X-Tenant-ID':TENANT,'Idempotency-Key':documentKey},
      });
      if(scopeRef.current!==currentScope)return;
      const data=response?.data;
      if(data?.schema!=='WILSY-FOUNDER-CORPORATE-EVIDENCE/V1'
         ||data?.tenant_id!==TENANT
         ||data?.record?.status!=='CUSTODIED_PENDING_VERIFICATION'
         ||data?.record?.current_director_verified!==false)
        throw Error('CORPORATE_EVIDENCE_RECEIPT_INVALID');
      setDocumentFile(null);
      setDocumentDate('');
      setDocumentKey('');
      setUpload({status:'SAVED',message:documentKind==='CIPC_COR14_1A'
        ?'Your CIPC initial Director notice dated '+documentDate+' is securely registered. It documents the original appointment; an independently reviewed current CIPC disclosure is still required to establish today’s Director standing.'
        :documentKind==='CIPC_CURRENT_DISCLOSURE'
          ?'Your current CIPC disclosure dated '+documentDate+' is securely registered. Next action: a separately authenticated HR Director (a different principal from the Founder) must independently check the official CIPC disclosure and record the review. Switching your own capacity cannot complete this step. Identity binding is a separate subsequent check.'
          :'Your CIPC registration certificate dated '+documentDate+' is securely registered. This confirms document custody, not current Director standing.'});
      await refreshEvidence();
    }catch(error){
      if(scopeRef.current!==currentScope)return;
      const status=error?.response?.status;
      setUpload({status:'FAILED',message:status===403
        ?'EOS denied corporate-evidence upload. A separate Owner assignment and Founder designation are required.'
        :status===503?'Encrypted storage or EOS evidence service is unavailable. Verify S3/KMS configuration; no success is claimed.'
        :status===409?'The same upload key conflicts with previously submitted content. Verify the evidence register before trying again.'
        :'The document was not verified as stored. Review the source error before retrying.'});
    }
  };

  const refreshLinks=useCallback(async()=>{
    const request=++linkSeq.current,requested=scope;
    if(!admitted){setLinks({scope:requested,status:'DENIED',items:[],message:'Current Owner session required.'});return;}
    setLinks({scope:requested,status:'PENDING',items:[],message:''});
    try{
      const result=await api.get('/hr/founder/appointment-links',{headers:{'X-Tenant-ID':TENANT}});
      if(request!==linkSeq.current||scopeRef.current!==requested)return;
      const data=result?.data;
      const verified=data?.schema==='WILSY-FOUNDER-APPOINTMENT-LINKS/V1'
        && data.tenant_id===TENANT && data.employee_admitted===false
        && Array.isArray(data.items) && Number.isSafeInteger(data.count)
        && data.count===data.items.length && data.count<=50
        && data.items.every(item=>typeof item?.position_id==='string'
          && /^REQ-[A-F0-9]{24}$/.test(item.requisition_id||'')
          && ['CURRENT_LINK','SOURCE_CHANGED'].includes(item.state)
          && Number.isSafeInteger(item.position_revision)
          && Number.isSafeInteger(item.requisition_revision)
          && item.employee_admitted===false && item.identity_granted===false
          && item.basis==='WILSY_CANONICAL_OWNER_POSITION_HEADCOUNT_COMPENSATING_LINK_V1');
      if(!verified)throw Error('FOUNDER_LINK_READBACK_INVALID');
      setLinks({scope:requested,status:'VERIFIED',items:data.items,message:''});
      return {status:'VERIFIED',items:data.items};
    }catch(error){
      if(request!==linkSeq.current||scopeRef.current!==requested)return;
      const code=error?.response?.status;
      setLinks({scope:requested,status:code===403?'DENIED':'UNAVAILABLE',items:[],
        message:code===403?'EOS did not authorize the separate Organization and Headcount source reads.'
          :'The current approved position-to-headcount link register was not verified.'});
      return {status:code===403?'DENIED':'UNAVAILABLE',items:[]};
    }
  },[admitted,scope]);
  useEffect(()=>{void refreshLinks();return()=>{linkSeq.current+=1;}},[refreshLinks]);
  useEffect(()=>{
    setSelectedFirstHirePairKey('');setLinkAcknowledged(false);setLinkReason('');setLinkKey('');
    setLinkSubmit({status:'IDLE',message:''});
  },[scope]);

  const current=read.scope===scope?read:{status:'PENDING',items:[],total:0,hasMore:false,message:''};
  const currentEvidence=evidence.scope===scope?evidence:{status:'PENDING',items:[],message:''};
  const currentDirectorReadiness=directorReadiness.scope===scope?directorReadiness:{status:'PENDING',value:null};
  const custodiedCor143=currentEvidence.status==='VERIFIED'
    ?currentEvidence.items.find(item=>item.document_kind==='CIPC_COR14_3'
      && ['CUSTODIED_PENDING_VERIFICATION','INDEPENDENT_REVIEW_RECORDED'].includes(item.status))
    :null;
  const originalDirectorNotice=currentEvidence.status==='VERIFIED'
    ?currentEvidence.items.find(item=>item.document_kind==='CIPC_COR14_1A'
      && item.original_director_appointment_documented===true)
    :null;
  const uploadDocumentKind=documentKind;
  const [calendarYear,calendarMonthNumber]=dateCalendarMonth.split('-').map(Number);
  const firstWeekday=new Date(Date.UTC(calendarYear,calendarMonthNumber-1,1)).getUTCDay();
  const daysInCalendarMonth=new Date(Date.UTC(calendarYear,calendarMonthNumber,0)).getUTCDate();
  const todayLocal=new Date();
  const latestDate=[todayLocal.getFullYear(),String(todayLocal.getMonth()+1).padStart(2,'0'),String(todayLocal.getDate()).padStart(2,'0')].join('-');
  const shiftCalendarMonth=delta=>{
    const next=new Date(Date.UTC(calendarYear,calendarMonthNumber-1+delta,1));
    setDateCalendarMonth(next.toISOString().slice(0,7));
  };
  const refreshInstructions=useCallback(async()=>{
    const request=++instructionSeq.current,requested=scope;
    if(!admitted){
      setInstructions({scope:requested,status:'DENIED',items:[]});
      return;
    }
    setInstructions({scope:requested,status:'PENDING',items:[]});
    try{
      const response=await api.get('/hr/founder/employment-instructions',{headers:{'X-Tenant-ID':TENANT}});
      if(request!==instructionSeq.current||scopeRef.current!==requested)return;
      const data=response?.data;
      const valid=data?.schema==='WILSY-FOUNDER-EMPLOYMENT-INSTRUCTIONS/V1'
        && data.tenant_id===TENANT && data.employee_admitted===false
        && Number.isSafeInteger(data.count) && data.count>=0 && data.count<=50
        && Array.isArray(data.items) && data.count===data.items.length
        && data.items.every(item=>/^FEI-[A-F0-9]{32}$/.test(item.instruction_id)
          && /^FAL-[A-F0-9]{32}$/.test(item.link_id)
          && ['PREPARED_AGREEMENT_REQUIRED','SOURCE_CHANGED','CANCELLED'].includes(item.status)
          && (item.revision===undefined||(Number.isSafeInteger(item.revision)&&item.revision>=1))
          && item.agreement_executed===false
          && item.identity_acceptance_verified===false
          && item.employee_admitted===false && item.identity_granted===false);
      if(!valid)throw Error('FOUNDER_EMPLOYMENT_INSTRUCTION_SOURCE_INVALID');
      setInstructions({scope:requested,status:'VERIFIED',items:data.items});
      return data.items;
    }catch(error){
      if(request!==instructionSeq.current||scopeRef.current!==requested)return;
      setInstructions({scope:requested,status:error?.response?.status===403?'DENIED':'UNAVAILABLE',items:[]});
    }
  },[scope,admitted]);
  useEffect(()=>{void refreshInstructions();return()=>{instructionSeq.current+=1;}},[refreshInstructions]);
  useEffect(()=>{
    setInstructionExpanded(false);setLifecycleMode('NONE');setLifecycleStart('');setLifecycleCalendarOpen(false);setLifecycleAcknowledged(false);setLifecycleResult({status:'IDLE',message:''});setLifecycleHistory({status:'IDLE',items:[]});setInstructionStart('');setInstructionCalendarOpen(false);setInstructionReason('');setReasonProposal({status:'IDLE',message:'',source:null});setReasonEditing(false);setInstructionAcknowledged(false);
    setInstructionKey('');setInstructionSubmit({status:'IDLE',message:''});
    setAgreementReadiness({status:'IDLE',instructionId:null,revision:null,checks:null,message:''});
    setAgreementCase({status:'IDLE',instructionId:null,revision:null,dossier:null,message:''});
    setDocumentGate({status:'IDLE',instructionId:null,revision:null,checks:null,nextAction:'',message:''});
  },[scope]);
  useEffect(()=>{
    const params=new URLSearchParams(location.search);
    const id=params.get('employment_instruction'),revision=Number(params.get('revision'));
    if(!id||!/^FEI-[A-F0-9]{32}$/.test(id)||!Number.isSafeInteger(revision)||revision<1
      ||instructions.scope!==scope||instructions.status!=='VERIFIED'
      ||links.scope!==scope||links.status!=='VERIFIED')return;
    const row=instructions.items.find(item=>item.instruction_id===id && item.revision===revision);
    if(row&&links.items.some(link=>link.link_id===row.link_id&&link.state==='CURRENT_LINK')){
      setInstructionExpanded(true);
    }
  },[location.search,scope,instructions,links]);
  // Hooks run before the denied-session early return. Focus is a one-time
  // presentation effect, requiring exact readback of a current instruction
  // and current staffing link; EOS remains the command authority.
  useEffect(()=>{
    if(!admitted||!instructionExpanded||instructions.scope!==scope
      ||instructions.status!=='VERIFIED'||links.scope!==scope
      ||links.status!=='VERIFIED')return;
    const params=new URLSearchParams(location.search);
    const id=params.get('employment_instruction'),revision=Number(params.get('revision'));
    if(!/^FEI-[A-F0-9]{32}$/.test(id||'')
      ||!Number.isSafeInteger(revision)||revision<1)return;
    const record=instructions.items.find(item=>
      item.instruction_id===id&&item.revision===revision);
    if(!record||!links.items.some(item=>
      item.link_id===record.link_id&&item.state==='CURRENT_LINK'))return;
    const panel=instructionPanelRef.current;
    if(!panel)return;
    const key=scope+':'+id+':'+revision;
    if(lastFocusedInstructionRef.current===key)return;
    lastFocusedInstructionRef.current=key;
    panel.scrollIntoView?.({behavior:'auto',block:'start'});
    panel.focus?.({preventScroll:true});
  },[admitted,scope,location.search,instructionExpanded,instructions,links]);
  const currentLinks=links.scope===scope?links:{status:'PENDING',items:[],message:''};
  const approvedPositions=organizationVerified && Array.isArray(organizationRecords)
    ?organizationRecords.filter(item=>item.kind==='POSITION'&&item.status==='APPROVED'
      &&typeof item.name==='string'&&item.name.trim()):[];
  const matchingPairs=current.status==='VERIFIED'&&!current.hasMore
    ?current.items.filter(item=>item.status==='APPROVED'&&typeof item.position_title==='string')
      .flatMap(requisition=>approvedPositions
        .filter(position=>position.name.trim().toLocaleLowerCase()===requisition.position_title.trim().toLocaleLowerCase()
          &&position.department_id===requisition.department_id)
        .map(position=>({position,requisition})))
    :[];
  const selectedFirstHirePair=matchingPairs.length===1?matchingPairs[0]
    :matchingPairs.find(pair=>selectedFirstHirePairKey===pair.position.record_id+'|'+pair.requisition.requisition_id);
  const positions=selectedFirstHirePair?[selectedFirstHirePair.position]
    :matchingPairs.length
      ?[...new Map(matchingPairs.map(pair=>[pair.position.record_id,pair.position])).values()]
      :approvedPositions;
  const matching=selectedFirstHirePair?[selectedFirstHirePair.requisition]:matchingPairs.map(pair=>pair.requisition);
  const targetPositionTitle=positions.length===1?positions[0].name:'approved first-hire role';
  const verifiedLink=currentLinks.status==='VERIFIED'
    ?currentLinks.items.find(item=>item.state==='CURRENT_LINK'
      && positions.length===1 && item.position_id===positions[0].record_id
      && matching.some(req=>req.requisition_id===item.requisition_id
        && req.revision===item.requisition_revision)
      && item.position_revision===positions[0].revision)
    :null;
  const refreshHiringProgress=useCallback(async()=>{
    const request=++hiringProgressSeq.current,requested=scope;
    if(!admitted){setHiringProgress({scope:requested,status:'DENIED',candidate:null,offer:null,message:'Current Founder session is not authorized for hiring progress.'});return;}
    if(current.status==='PENDING'||currentLinks.status==='PENDING'){
      setHiringProgress({scope:requested,status:'PENDING',candidate:null,offer:null,
        message:'Verifying the approved first-hire position, requisition and Founder staffing link.'});return;
    }
    if(current.hasMore){
      setHiringProgress({scope:requested,status:'UNAVAILABLE',candidate:null,offer:null,
        message:'The approved requisition page is incomplete. Verify all source pages before identifying the first-hire role.'});return;
    }
    if(current.status!=='VERIFIED'||matching.length!==1){
      setHiringProgress({scope:requested,status:current.status==='DENIED'?'DENIED':'WAITING_FOR_REQUISITION',
        candidate:null,offer:null,message:'Waiting for one exact approved first-hire position and matching requisition.'});return;
    }
    if(currentLinks.status!=='VERIFIED'){
      setHiringProgress({scope:requested,status:currentLinks.status==='DENIED'?'DENIED':'UNAVAILABLE',
        candidate:null,offer:null,message:'The Founder staffing-link register must be verified before reading candidate progress.'});return;
    }
    if(!verifiedLink){
      setHiringProgress({scope:requested,status:'WAITING_FOR_STAFFING_LINK',candidate:null,offer:null,
        message:'The approved first-hire role is identified. Complete its exact-revision Founder staffing link before candidate progress is read.'});return;
    }
    setHiringProgress({scope:requested,status:'PENDING',candidate:null,offer:null,message:''});
    try{
      const source=await getFounderHiringProgress(TENANT,matching[0].requisition_id);
      if(request!==hiringProgressSeq.current||scopeRef.current!==requested)return;
      if(source.requisition_id!==matching[0].requisition_id)throw new Error('FOUNDER_HIRING_PROGRESS_SCOPE_MISMATCH');
      if(source.status==='NO_CANDIDATE'){
        setHiringProgress({scope:requested,status:'NO_CANDIDATE',candidate:null,offer:null,message:'No candidate is linked to the approved requisition.'});return;
      }
      const candidate={stage:source.candidate_stage};
      const offer=source.offer_status?{status:source.offer_status}:null;
      if(typeof candidate.stage!=='string')throw new Error('FOUNDER_HIRING_PROGRESS_STAGE_INVALID');
      setHiringProgress({scope:requested,status:'VERIFIED',candidate,offer,message:''});
    }catch(error){
      if(request!==hiringProgressSeq.current||scopeRef.current!==requested)return;
      const status=error?.response?.status;
      setHiringProgress({scope:requested,status:status===403?'DENIED':'UNAVAILABLE',candidate:null,offer:null,
        message:status===403?'Founder hiring-progress authorization is unavailable.':'The current hiring stage could not be verified. No interview or offer status is inferred.'});
    }
  },[scope,admitted,current.status,current.hasMore,matching.length,matching[0]?.requisition_id,currentLinks.status,verifiedLink?.link_id]);
  useEffect(()=>{void refreshHiringProgress();return()=>{hiringProgressSeq.current+=1;}},[refreshHiringProgress]);

  const positionState=!organizationVerified?'Unverified'
    :positions.length>1?'Multiple positions need review'
    :positions.length===1?'Approved position found':'Position not approved';
  const currentInstructions=instructions.scope===scope?instructions:{status:'PENDING',items:[]};
  const existingInstruction=verifiedLink&&currentInstructions.status==='VERIFIED'
    ?currentInstructions.items.find(item=>item.link_id===verifiedLink.link_id):null;
  const focusParams=new URLSearchParams(location.search);
  const requestedInstructionId=focusParams.get('employment_instruction');
  const requestedInstructionRevision=Number(focusParams.get('revision'));
  const focusSourceChanged=existingInstruction
    &&/^FEI-[A-F0-9]{32}$/.test(requestedInstructionId||'')
    &&existingInstruction.instruction_id===requestedInstructionId
    &&Number.isSafeInteger(requestedInstructionRevision)
    &&requestedInstructionRevision!==existingInstruction.revision;

  const verifyAgreementReadiness=async(record)=>{
    if(!record||!/^FEI-[A-F0-9]{32}$/.test(record.instruction_id)
      ||!Number.isSafeInteger(record.revision)||record.revision<1)return;
    const requested=scope,id=record.instruction_id,revision=record.revision;
    setAgreementReadiness({status:'PENDING',instructionId:id,revision,checks:null,message:'Verifying EOS agreement prerequisites…'});
    try{
      const response=await api.get('/hr/founder/employment-instructions/'+encodeURIComponent(id)+'/agreement-readiness',{
        headers:{'X-Tenant-ID':TENANT},
      });
      if(scopeRef.current!==requested)return;
      const data=response?.data,checks=data?.checks;
      const values=['VERIFIED','BLOCKED','NOT_VERIFIED_BY_THIS_SERVICE'];
      const required=['instruction_audit','approved_staffing','compensation_policy',
        'employment_legal_template','employer_signing_custody','employee_identity_acceptance'];
      if(data?.schema!=='WILSY-FOUNDER-AGREEMENT-READINESS/V1'||data.tenant_id!==TENANT
        ||data.instruction_id!==id||data.instruction_revision!==revision
        ||data.link_id!==record.link_id||data.audit_verified!==true
        ||data.record?.instruction_id!==id||data.record?.revision!==revision
        ||data.agreement_executed!==false||data.identity_acceptance_verified!==false
        ||data.employee_admitted!==false||data.identity_granted!==false
        ||data.agreement_execution_admitted!==false||checks?.instruction_audit!=='VERIFIED'
        ||!required.every(key=>values.includes(checks[key]))
        ||required.some(key=>key!=='instruction_audit'&&key!=='approved_staffing'&&checks[key]==='VERIFIED')){
        throw Error('FOUNDER_AGREEMENT_READINESS_UNVERIFIED');
      }
      setAgreementReadiness({status:'VERIFIED',instructionId:id,revision,checks,message:''});
    }catch(error){
      if(scopeRef.current!==requested)return;
      const denied=error?.response?.status===403;
      setAgreementReadiness({status:denied?'DENIED':'UNAVAILABLE',instructionId:id,revision,checks:null,
        message:denied?'Current EOS capacity does not authorize this agreement read.':
          'Agreement prerequisites could not be verified. No signing or employee command was issued.'});
    }
  };
  const readAgreementCase=async(record)=>{
    if(!record||!/^FEI-[A-F0-9]{32}$/.test(record.instruction_id)
      ||!Number.isSafeInteger(record.revision)||record.revision<1)return;
    const requested=scope,id=record.instruction_id,revision=record.revision;
    setAgreementCase({status:'PENDING',instructionId:id,revision,dossier:null,message:''});
    try{
      const response=await api.get('/hr/founder/employment-agreements/instructions/'
        +encodeURIComponent(id)+'/dossier',{headers:{'X-Tenant-ID':TENANT}});
      if(scopeRef.current!==requested)return;
      const result=response?.data,caseRow=result?.case;
      if(result?.schema!=='WILSY-FOUNDER-AGREEMENT-CASE/V1'||result.tenant_id!==TENANT
        ||caseRow?.instruction_id!==id||caseRow.instruction_revision!==revision
        ||caseRow.agreement_executed!==false||caseRow.employee_admitted!==false
        ||!['DRAFT_NOT_PREPARED','DRAFT_REQUIRES_INDEPENDENT_VERIFICATION'].includes(caseRow.status)
        ||(caseRow.status==='DRAFT_NOT_PREPARED'&&caseRow.dossier!==null)
        ||(caseRow.status==='DRAFT_REQUIRES_INDEPENDENT_VERIFICATION'&&(
          !/^FAG-[A-F0-9]{32}$/.test(caseRow.dossier?.dossier_id||'')
          ||caseRow.dossier?.instruction_id!==id
          ||caseRow.dossier?.instruction_revision!==revision
          ||caseRow.dossier?.agreement_executed!==false
          ||caseRow.dossier?.employee_admitted!==false
          ||caseRow.dossier?.compensation_authorized!==false
          ||typeof caseRow.dossier?.finance_reserved!=='boolean'
          ||typeof caseRow.dossier?.finance_terms_review_recorded!=='boolean'
          ||typeof caseRow.dossier?.legal_template_approved!=='boolean'
        )))throw Error('FOUNDER_AGREEMENT_CASE_INTEGRITY_MISMATCH');
      setAgreementCase({status:'VERIFIED',instructionId:id,revision,
        dossier:caseRow.dossier,message:caseRow.status});
    }catch(error){
      if(scopeRef.current!==requested)return;
      const forbidden=error?.response?.status===403;
      setAgreementCase({status:'FAILED',instructionId:id,revision,dossier:null,
        message:forbidden?'Current capacity is not authorized to read this agreement dossier.':
          'Agreement dossier readback failed. No legal signing or employee action was issued.'});
    }
  };
  const verifyDocumentExecution=async(record)=>{
    if(!record||!/^FEI-[A-F0-9]{32}$/.test(record.instruction_id)
      ||!Number.isSafeInteger(record.revision)||record.revision<1)return;
    const requested=scope,id=record.instruction_id,revision=record.revision;
    setDocumentGate({status:'PENDING',instructionId:id,revision,checks:null,
      nextAction:'',message:''});
    try{
      const response=await api.get('/hr/founder/agreement-document-preflight/instructions/'
        +encodeURIComponent(id),{headers:{'X-Tenant-ID':TENANT}});
      if(scopeRef.current!==requested)return;
      const data=response?.data,source=data?.case;
      const required=['instruction_audit_and_staffing','agreement_dossier',
        'approved_legal_template','independent_finance_review','committed_budget_and_fte',
        'independently_verified_employee_identity'];
      const blocked=['employer_signing_authority',
        'candidate_or_employee_protected_document_delivery','employee_cryptographic_acceptance',
        'signed_document_immutable_custody','separate_employment_admission'];
      if(data?.schema!=='WILSY-HR23-DOCUMENT-EXECUTION-PREFLIGHT/V1'
        ||data.tenant_id!==TENANT||source?.instruction_id!==id
        ||source.instruction_revision!==revision||source.checks?.instruction_audit_and_staffing!=='VERIFIED'
        ||!required.every(key=>['VERIFIED','BLOCKED'].includes(source.checks[key]))
        ||!blocked.every(key=>source.checks[key]==='NOT_CONNECTED')
        ||source.document_generation_admitted!==false
        ||source.agreement_executed!==false||source.employee_admitted!==false
        ||source.iam_granted!==false||typeof source.next_action!=='string'){
        throw Error('HR23_DOCUMENT_EXECUTION_PREFLIGHT_INVALID');
      }
      setDocumentGate({status:'VERIFIED',instructionId:id,revision,
        checks:source.checks,nextAction:source.next_action,message:''});
    }catch(error){
      if(scopeRef.current!==requested)return;
      const denied=error?.response?.status===403;
      setDocumentGate({status:'FAILED',instructionId:id,revision,
        checks:null,nextAction:'',message:denied
          ?'Current Founder capacity is not authorized to verify this case.'
          :'Document execution could not be verified. No PDF generation, signature or employee admission occurred.'});
    }
  };
  const [instructionYear,instructionMonthNumber]=instructionMonth.split('-').map(Number);
  const instructionMonthStart=new Date(Date.UTC(instructionYear,instructionMonthNumber-1,1));
  const instructionFirstDay=instructionMonthStart.getUTCDay();
  const instructionMonthDays=new Date(Date.UTC(instructionYear,instructionMonthNumber,0)).getUTCDate();
  const instructionToday=new Date();
  const instructionTodayIso=[instructionToday.getFullYear(),String(instructionToday.getMonth()+1).padStart(2,'0'),String(instructionToday.getDate()).padStart(2,'0')].join('-');
  const shiftInstructionMonth=delta=>{
    const next=new Date(Date.UTC(instructionYear,instructionMonthNumber-1+delta,1));
    setInstructionMonth(next.toISOString().slice(0,7));
  };
  const proposeInstructionReason=async()=>{
    if(!verifiedLink||currentInstructions.status!=='VERIFIED'||existingInstruction
      ||reasonProposal.status==='PENDING')return;
    const requested=scope;
    setReasonProposal({status:'PENDING',message:'Checking approved EOS sources…',source:null});
    try{
      const response=await api.get('/hr/founder/employment-instructions/reason-proposal',{
        headers:{'X-Tenant-ID':TENANT},params:{link_id:verifiedLink.link_id}});
      if(scopeRef.current!==requested)return;
      const data=response?.data;
      if(data?.schema!=='WILSY-FOUNDER-EMPLOYMENT-REASON-PROPOSAL/V1'
        ||data.tenant_id!==TENANT||data.link_id!==verifiedLink.link_id
        ||data.position_id!==verifiedLink.position_id
        ||data.requisition_id!==verifiedLink.requisition_id
        ||data.position_revision!==verifiedLink.position_revision
        ||data.requisition_revision!==verifiedLink.requisition_revision
        ||data.provenance!=='EOS_VERIFIED_POSITION_HEADCOUNT_AND_STAFFING_LINK'
        ||data.generated_by!=='SOURCE_BOUND_RULES'
        ||data.requires_human_review!==true||data.employment_admitted!==false
        ||typeof data.reason!=='string'||data.reason.length<30||data.reason.length>2000){
        throw Error('FOUNDER_REASON_PROPOSAL_SOURCE_INVALID');
      }
      setInstructionReason(data.reason);
      setReasonEditing(false);
      setReasonProposal({status:'READY',message:'Suggested from verified EOS position, headcount and staffing records. Review before submitting.',source:data.provenance});
    }catch(error){
      if(scopeRef.current!==requested)return;
      setReasonProposal({status:'FAILED',message:error?.response?.status===403
        ?'Your current capacity cannot access the required EOS sources.'
        :'Cannot verify a proposed reason from current EOS records. No reason was generated.',source:null});
    }
  };
  const verifyInstructionAudit=async record=>{
    if(!/^FEI-[A-F0-9]{32}$/.test(record?.instruction_id||''))return false;
    const response=await api.get(
      '/hr/founder/employment-instructions/'+record.instruction_id+'/audit',
      {headers:{'X-Tenant-ID':TENANT}});
    const data=response?.data;
    return data?.schema==='WILSY-FOUNDER-EMPLOYMENT-INSTRUCTION-AUDIT/V1'
      && data.tenant_id===TENANT
      && data.instruction_id===record.instruction_id
      && data.execution_id===record.execution_id
      && /^EXEC-[A-F0-9]{32}$/.test(data.execution_id||'')
      && data.link_id===record.link_id
      && data.event_type===(record.last_event_type??'FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED')
      && (record.revision===undefined||data.revision===record.revision)
      && (record.revision===undefined||data.current_status===record.status)
      && data.event_persisted===true && data.instruction_persisted===true
      && data.employee_admitted===false;
  };
  const loadLifecycleHistory=async()=>{
    if(!existingInstruction||lifecycleHistory.status==='PENDING')return;
    const requested=scope;
    setLifecycleHistory({status:'PENDING',items:[]});
    try{
      const response=await api.get(
        '/hr/founder/employment-instructions/'+existingInstruction.instruction_id+'/audit',
        {headers:{'X-Tenant-ID':TENANT}});
      if(scopeRef.current!==requested)return;
      const data=response?.data;
      const revision=existingInstruction.revision??1;
      const valid=data?.schema==='WILSY-FOUNDER-EMPLOYMENT-INSTRUCTION-AUDIT/V1'
        && data.tenant_id===TENANT&&data.instruction_id===existingInstruction.instruction_id
        && data.execution_id===existingInstruction.execution_id
        && data.event_persisted===true&&data.instruction_persisted===true
        && data.employee_admitted===false&&data.revision===revision
        && Array.isArray(data.history)&&data.history.length===revision
        && data.history.every((item,index)=>item.revision===index+1
          && typeof item.event_type==='string'&&typeof item.occurred_at==='string')
        && data.history[revision-1]?.event_type===existingInstruction.last_event_type;
      if(!valid)throw Error('FOUNDER_EMPLOYMENT_AUDIT_CHAIN_INVALID');
      setLifecycleHistory({status:'VERIFIED',items:data.history});
    }catch(error){
      if(scopeRef.current!==requested)return;
      setLifecycleHistory({status:'FAILED',items:[]});
    }
  };
  const submitLifecycle=async action=>{
    if(!existingInstruction||lifecycleResult.status==='PENDING'||!lifecycleAcknowledged
      ||existingInstruction.status!=='PREPARED_AGREEMENT_REQUIRED'
      ||currentInstructions.status!=='VERIFIED')return;
    if(action==='RESCHEDULE'&&(!/^\d{4}-\d{2}-\d{2}$/.test(lifecycleStart)
      ||lifecycleStart<instructionTodayIso
      ||lifecycleStart===existingInstruction.intended_start_date)){
      setLifecycleResult({status:'FAILED',message:'Choose a different valid future or current date.'});
      return;
    }
    const requested=scope;
    const revision=existingInstruction.revision??1;
    setLifecycleResult({status:'PENDING',message:action==='RESCHEDULE'?'Updating the intended start date…':'Cancelling agreement preparation…'});
    try{
      const endpoint='/hr/founder/employment-instructions/'+existingInstruction.instruction_id;
      const response=action==='RESCHEDULE'
        ?await api.patch(endpoint+'/start-date',{
          expected_revision:revision,new_start_date:lifecycleStart,founder_acknowledged:true,
        },{headers:{'X-Tenant-ID':TENANT}})
        :await api.post(endpoint+'/cancel',{
          expected_revision:revision,founder_acknowledged:true,
        },{headers:{'X-Tenant-ID':TENANT}});
      if(scopeRef.current!==requested)return;
      const record=response?.data?.record;
      const status=action==='RESCHEDULE'?'PREPARED_AGREEMENT_REQUIRED':'CANCELLED';
      if(response?.status!==200||response?.data?.schema!=='WILSY-FOUNDER-EMPLOYMENT-LIFECYCLE/V1'
        ||response.data.tenant_id!==TENANT||response.data.employee_admitted!==false
        ||record?.instruction_id!==existingInstruction.instruction_id
        ||record?.revision!==revision+1||record?.status!==status
        ||record?.execution_id!==existingInstruction.execution_id
        ||(action==='RESCHEDULE'&&record.intended_start_date!==lifecycleStart))
        throw Error('FOUNDER_EMPLOYMENT_LIFECYCLE_RECEIPT_UNVERIFIED');
      const items=await refreshInstructions();
      if(scopeRef.current!==requested)return;
      const stored=items?.find(item=>item.instruction_id===record.instruction_id
        && item.revision===record.revision
        && item.status===status
        && item.intended_start_date===record.intended_start_date);
      if(!stored)throw Error('FOUNDER_EMPLOYMENT_LIFECYCLE_READBACK_UNVERIFIED');
      if(!await verifyInstructionAudit(stored))
        throw Error('FOUNDER_EMPLOYMENT_LIFECYCLE_AUDIT_UNVERIFIED');
      if(scopeRef.current!==requested)return;
      setLifecycleResult({status:'SAVED',message:action==='RESCHEDULE'
        ?'New start date saved and audited.':'Preparation cancelled. The historical instruction remains in EOS custody.'});
      setLifecycleMode('NONE');setLifecycleAcknowledged(false);setLifecycleCalendarOpen(false);
    }catch(error){
      if(scopeRef.current!==requested)return;
      const code=error?.response?.data?.detail??error?.response?.data?.error_code??error?.message??'UNKNOWN';
      const safe=typeof code==='string'?code.replace(/[^A-Za-z0-9_.:-]/g,'_').slice(0,90):'REQUEST_VALIDATION_FAILED';
      // A mutation may have committed despite a lost response. Never retry here.
      await refreshInstructions();
      setLifecycleResult({status:'FAILED',message:
        'Instruction change needs verification · HTTP '+(error?.response?.status??'unconfirmed')+
        ' · '+safe+'. No automatic repeat command.'});
    }
  };
  const submitInstruction=async event=>{
    event.preventDefault();
    if(!verifiedLink||currentInstructions.status!=='VERIFIED'||existingInstruction
      ||instructionSubmit.status==='PENDING'||!instructionAcknowledged
      ||reasonProposal.status!=='READY'||instructionReason.trim().length<30)return;
    if(!/^\d{4}-\d{2}-\d{2}$/.test(instructionStart)){
      setInstructionSubmit({status:'FAILED',message:'Invalid employment start date format. Choose a date using the calendar.'});
      return;
    }
    const dateValue=new Date(instructionStart+'T00:00:00Z');
    if(Number.isNaN(dateValue.getTime())||dateValue.toISOString().slice(0,10)!==instructionStart
      ||instructionStart<[new Date().getFullYear(),String(new Date().getMonth()+1).padStart(2,'0'),String(new Date().getDate()).padStart(2,'0')].join('-')){
      setInstructionSubmit({status:'FAILED',message:'The selected start date is invalid or in the past. Choose a valid date.'});
      return;
    }
    const requested=scope;
    const key=instructionKey||crypto.randomUUID();
    if(!instructionKey)setInstructionKey(key);
    setInstructionSubmit({status:'PENDING',message:'Verifying current EOS submission authority…'});
    let stage='PREFLIGHT';
    let postCompleted=false;
    try{
      // Preflight uses the SAME two decision permissions as POST, not the
      // weaker permissions used to read and propose an agreement reason.
      const preflight=await api.get('/hr/founder/employment-instructions/submission-preflight',{
        headers:{'X-Tenant-ID':TENANT},params:{link_id:verifiedLink.link_id}});
      if(scopeRef.current!==requested)return;
      const admission=preflight?.data;
      if(admission?.schema!=='WILSY-FOUNDER-EMPLOYMENT-SUBMISSION-PREFLIGHT/V1'
        ||admission.tenant_id!==TENANT||admission.link_id!==verifiedLink.link_id
        ||admission.position_revision!==verifiedLink.position_revision
        ||admission.requisition_revision!==verifiedLink.requisition_revision
        ||admission.decision_authorizations_admitted!==true
        ||admission.current_staffing_sources!==true
        ||admission.instruction_committed!==false
        ||admission.employee_admitted!==false)
        throw Error('FOUNDER_EMPLOYMENT_PREFLIGHT_SOURCE_INVALID');
      stage='POST';
      setInstructionSubmit({status:'PENDING',message:'Submitting the governed instruction…'});
      const response=await api.post('/hr/founder/employment-instructions',{
        link_id:verifiedLink.link_id,intended_start_date:instructionStart,
        founder_acknowledged:true,reason:instructionReason.trim(),
      },{headers:{'X-Tenant-ID':TENANT,'Idempotency-Key':key}});
      if(scopeRef.current!==requested)return;
      postCompleted=true;
      const record=response?.data?.record;
      if(response?.status!==201
        ||response?.data?.schema!=='WILSY-FOUNDER-EMPLOYMENT-INSTRUCTION/V1'
        ||response?.data?.tenant_id!==TENANT
        ||record?.link_id!==verifiedLink.link_id
        ||!/^FEI-[A-F0-9]{32}$/.test(record?.instruction_id||'')
        ||!/^EXEC-[A-F0-9]{32}$/.test(record?.execution_id||'')
        ||record?.status!=='PREPARED_AGREEMENT_REQUIRED'
        ||record?.agreement_executed!==false||record?.employee_admitted!==false
        ||record?.identity_granted!==false)
        throw Error('FOUNDER_EMPLOYMENT_INSTRUCTION_RECEIPT_INVALID');
      stage='READBACK';
      const items=await refreshInstructions();
      if(scopeRef.current!==requested)return;
      const stored=items?.find(item=>item.instruction_id===record.instruction_id
        && item.execution_id===record.execution_id
        && item.link_id===record.link_id
        && item.status==='PREPARED_AGREEMENT_REQUIRED'
        && item.intended_start_date===instructionStart);
      if(!stored)throw Error('FOUNDER_EMPLOYMENT_INSTRUCTION_READBACK_UNVERIFIED');
      stage='AUDIT';
      if(!await verifyInstructionAudit(stored))
        throw Error('FOUNDER_EMPLOYMENT_INSTRUCTION_AUDIT_UNVERIFIED');
      if(scopeRef.current!==requested)return;
      setInstructionSubmit({status:'SAVED',message:'EOS HTTP 201 · '+stored.instruction_id+
        ' · '+stored.execution_id+' · HTTP 200 record and immutable audit event confirmed.'});
    }catch(error){
      if(scopeRef.current!==requested)return;
      const http=error?.response?.status;
      const raw=error?.response?.data;
      const rawDetail=raw?.detail??raw?.error_code??raw?.code??error?.message??'UNKNOWN_ERROR';
      const detail=typeof rawDetail==='string'?rawDetail
        :typeof rawDetail?.code==='string'?rawDetail.code
        :typeof rawDetail?.error_code==='string'?rawDetail.error_code
        :Array.isArray(rawDetail)?'REQUEST_VALIDATION_FAILED':'UNKNOWN_ERROR';
      const safeCode=String(detail).replace(/[^A-Za-z0-9_.:-]/g,'_').slice(0,100);
      // Only a possible POST or subsequent readback failure requires reconciliation.
      // A denied decision preflight never attempts a write.
      if(stage!=='PREFLIGHT'){
        const items=await refreshInstructions();
        if(scopeRef.current!==requested)return;
        const existing=items?.find(item=>item.link_id===verifiedLink.link_id
          && item.status==='PREPARED_AGREEMENT_REQUIRED'
          && item.intended_start_date===instructionStart);
        if(existing){
          try{
            if(await verifyInstructionAudit(existing)){
              setInstructionSubmit({status:'SAVED',message:'EOS readback and immutable audit confirmed '+
                existing.instruction_id+' · '+existing.execution_id+'. No duplicate POST issued.'});
              return;
            }
          }catch{
            // No false positive if audit service cannot establish persisted proof.
          }
        }
      }
      setInstructionSubmit({status:'FAILED',message:
        'HR17 '+stage+' failed · '+(http?'HTTP '+http:'No confirmed HTTP response')+
        ' · EOS '+safeCode+'. '+
        (http===403?'Current Owner decision authorization denied.'
        :http===422?'Request validation failed.'
        :http===409?'Source or idempotency conflict.'
        :http===503?'EOS persistence or service unavailable.'
        :postCompleted?'Instruction receipt could not be independently verified.'
        :'No instruction committed by the preflight.')+
        ' No automatic repeat submission.'});
    }
  };
  const mayLink=positions.length===1 && matching.length===1
    && !current.hasMore && current.status==='VERIFIED'
    && currentLinks.status==='VERIFIED' && !verifiedLink
    && !currentLinks.items.some(item=>item.position_id===positions[0].record_id
      ||item.requisition_id===matching[0].requisition_id);
  const submitLink=async event=>{
    event.preventDefault();
    if(!mayLink||!linkAcknowledged||linkReason.trim().length<30
      ||linkSubmit.status==='PENDING')return;
    const requested=scope,position=positions[0],req=matching[0];
    const key=linkKey||crypto.randomUUID();
    if(!linkKey)setLinkKey(key);
    setLinkSubmit({status:'PENDING',message:'Linking the existing approved EOS sources…'});
    const matchesSaved = item=>item?.state==='CURRENT_LINK'
      && item.position_id===position.record_id && item.requisition_id===req.requisition_id
      && item.position_revision===position.revision
      && item.requisition_revision===req.revision
      && item.employee_admitted===false && item.identity_granted===false
      && item.basis==='WILSY_CANONICAL_OWNER_POSITION_HEADCOUNT_COMPENSATING_LINK_V1';
    const confirmReadback=async()=>{
      const saved=await refreshLinks();
      if(scopeRef.current!==requested)return false;
      return saved?.status==='VERIFIED'
        && saved.items.filter(matchesSaved).length===1;
    };
    try{
      const response=await api.post('/hr/founder/appointment-links',{
        position_id:position.record_id,requisition_id:req.requisition_id,
        expected_position_revision:position.revision,expected_requisition_revision:req.revision,
        founder_acknowledged:true,reason:linkReason.trim(),
      },{headers:{'X-Tenant-ID':TENANT,'Idempotency-Key':key}});
      if(scopeRef.current!==requested)return;
      const data=response?.data;
      if(data?.schema!=='WILSY-FOUNDER-APPOINTMENT-LINK/V1'
        ||data?.tenant_id!==TENANT ||!matchesSaved(data?.record))
        throw Error('FOUNDER_LINK_COMMAND_UNVERIFIED');
      if(!await confirmReadback())
        throw Error('FOUNDER_LINK_PERSISTED_READBACK_UNVERIFIED');
      if(scopeRef.current!==requested)return;
      setLinkSubmit({status:'SAVED',message:'EOS independently verified the saved '+targetPositionTitle+' staffing link. No employee or IAM record was created.'});
      setLinkAcknowledged(false);setLinkReason('');setLinkKey('');
    }catch(error){
      if(scopeRef.current!==requested)return;
      // A timeout or late response must not cause a second unique binding.
      // Re-read first: if the exact source-owned link exists, treat it as saved.
      if(await confirmReadback()){
        if(scopeRef.current!==requested)return;
        setLinkSubmit({status:'SAVED',message:'The command response was interrupted, but an independent EOS read confirmed the existing approved staffing link. No duplicate was created.'});
        setLinkAcknowledged(false);setLinkReason('');setLinkKey('');
        return;
      }
      if(scopeRef.current!==requested)return;
      const status=error?.response?.status;
      const detail=error?.response?.data?.detail;
      const code=typeof detail==='string'&&/^FOUNDER_[A-Z0-9_]{3,110}$/.test(detail)
        ?detail:typeof error?.message==='string'&&/^FOUNDER_[A-Z0-9_]{3,110}$/.test(error.message)
          ?error.message:'FOUNDER_LINK_COMMAND_NOT_VERIFIED';
      const explanation=status===403
        ?'EOS denied one or both separately assigned Founder source-decision authorities.'
        :status===409
          ?'EOS reported an approved-source revision, competing binding or idempotency conflict.'
          :status===422
            ?'EOS rejected the submitted staffing-link fields or justification.'
            :status===404
              ?'The staffing-link route or an approved source record was not found in the running EOS process.'
              :status===503
                ?'EOS reported a database, index or transactional service failure.'
                :'EOS did not confirm the command and persisted readback.';
      setLinkSubmit({status:'FAILED',message:`${explanation} Reference: ${code}. The original command key is retained; check current source state before retrying.`});
    }
  };

  const staffingReady=current.status==='VERIFIED'&&!current.hasMore
    && positions.length===1&&matching.length===1&&Boolean(verifiedLink);
  const completedCount=(current.status==='VERIFIED'?1:0)+(positions.length===1?1:0)
    +(matching.length===1&&!current.hasMore?1:0)+(verifiedLink?1:0);
  const evidenceItems=currentEvidence.status==='VERIFIED'?currentEvidence.items:[];
  const securelyHeld=evidenceItems.filter(item=>item.status!=='UPLOAD_PENDING');
  const incompleteEvidence=evidenceItems.filter(item=>item.status==='UPLOAD_PENDING');
  const latestByKind=new Map();
  [...securelyHeld].sort((a,b)=>Date.parse(b.registered_at)-Date.parse(a.registered_at))
    .forEach(item=>{if(!latestByKind.has(item.document_kind))latestByKind.set(item.document_kind,item);});
  const featuredEvidence=[...latestByKind.values()];
  const activeCurrentDisclosure=featuredEvidence.find(item=>item.document_kind==='CIPC_CURRENT_DISCLOSURE'
    && item.status==='CUSTODIED_PENDING_VERIFICATION');
  const founderDeclared=Boolean(activeCurrentDisclosure?.founder_declaration_recorded);
  const featuredIds=new Set(featuredEvidence.map(item=>item.evidence_id));
  const evidenceHistory=evidenceItems.filter(item=>!featuredIds.has(item.evidence_id))
    .sort((a,b)=>Date.parse(b.registered_at)-Date.parse(a.registered_at));
  const evidenceHistoryPages=Math.ceil(evidenceHistory.length/5);
  const displayedEvidence=showEvidenceHistory
    ?[...featuredEvidence,...evidenceHistory.slice(evidenceHistoryPage*5,evidenceHistoryPage*5+5)]
    :featuredEvidence;
  const nextAction=!organizationVerified||positions.length!==1
    ?{title:'Verify '+targetPositionTitle+' position',detail:'The current Organization registry must confirm one approved position.',kind:'CHECK'}
    :current.status!=='VERIFIED'||matching.length!==1||current.hasMore
      ?{title:'Verify approved '+targetPositionTitle+' headcount',detail:'EOS must confirm one approved requisition and the matching department.',kind:'CHECK'}
      :!verifiedLink
        ?{title:'Complete the approved staffing link',detail:currentLinks.status==='VERIFIED'
          ?'Both sources are approved. Record the separately governed position-to-headcount link.'
          :'Verify the staffing-link register before recording any new binding.',kind:'LINK'}
        :currentEvidence.status==='DENIED'
          ?{title:'Corporate evidence access is blocked',detail:'EOS denied current corporate-evidence read authorization. Owner eligibility and the TENANT_OWNER permission definition already exist; an authorized IAM administrator must inspect the active TENANT_OWNER role assignment, tenant membership and session capacity before making any narrowly scoped correction.',kind:'DENIED'}
          :currentEvidence.status==='PENDING'
            ?{title:'Checking corporate evidence access',detail:'The protected CIPC evidence source is being verified.',kind:'EVIDENCE'}
            :currentEvidence.status!=='VERIFIED'
              ?{title:'Verify protected corporate evidence',detail:'Corporate evidence is unavailable; directorship has not been independently established.',kind:'EVIDENCE'}
              :founderDeclared
                ?{title:'Founder source declaration recorded',detail:'Your current CIPC source and Founder declaration are recorded. This governance milestone is complete; no further Founder declaration action is required.',kind:'COMPLETE'}
                :activeCurrentDisclosure
                  ?{title:'Review and declare current directorship',detail:'Your current CIPC disclosure is held. Open Corporate evidence to record your own accountable Owner declaration against that official record.',kind:'EVIDENCE'}
                  :{title:'Register a current CIPC disclosure',detail:'The original Director appointment is documented. A current disclosure is needed before a source-backed Owner declaration.',kind:'EVIDENCE'};
  const nextActionTone=nextAction.kind==='DENIED'?'denied':nextAction.kind==='COMPLETE'?'success':'pending';
  const directorNextStep=currentDirectorReadiness.status==='VERIFIED'
    ?currentDirectorReadiness.value.next_step:'';
  const directorNextMessage=directorNextStep==='FOUNDER_DECLARATION_RECORDED_NO_INDEPENDENT_CIPC_CONFIRMATION'
    ?'Your authenticated Founder declaration is recorded against the securely held current CIPC disclosure. Your internal source-backed governance check is recorded; independent CIPC confirmation and employee admission are separate.'
    :directorNextStep==='INDEPENDENT_IDENTITY_BINDING_REQUIRED'
    ?'An independent HR Director review is recorded. A separate identity-binding workflow must still establish the authenticated Director identity; the reviewer attestation alone does not grant that status.'
    :directorNextStep==='INDEPENDENT_OFFICIAL_CIPC_REVIEW_REQUIRED'
      ?'Your current CIPC disclosure is securely held. As the sole Founder, you can personally attest to what the official document shows under Owner authority, with an auditable declaration rather than an invented independent reviewer.'
      :directorNextStep==='OFFICIAL_CURRENT_DISCLOSURE_REQUIRED'
        ?'Next: obtain a current CIPC company disclosure that names the directors, then request independent verification.'
        :'Your original appointment is documented, but current Director standing has not been independently established. A current CIPC disclosure and authorized review are needed.';
  const submitFounderDeclaration=async(event)=>{
    event.preventDefault();
    const currentScope=scope,source=activeCurrentDisclosure;
    if(!source||source.founder_declaration_recorded||!founderAck||founderStatement.trim().length<50
      ||founderDeclarationResult.status==='PENDING')return;
    const key=founderDeclarationKey||crypto.randomUUID();
    if(!founderDeclarationKey)setFounderDeclarationKey(key);
    setFounderDeclarationResult({status:'PENDING',message:'Recording your source-backed Founder declaration…'});
    try{
      const response=await api.post('/hr/founder/corporate-evidence/'+encodeURIComponent(source.evidence_id)+'/founder-declaration',{
        observed_current_director:true,
        acknowledged_personal_declaration:true,
        statement:founderStatement.trim(),
        expected_record_status:'CUSTODIED_PENDING_VERIFICATION',
      },{headers:{'X-Tenant-ID':TENANT,'Idempotency-Key':key}});
      if(scopeRef.current!==currentScope)return;
      const data=response?.data;
      if(data?.schema!=='WILSY-FOUNDER-CORPORATE-EVIDENCE/V1'
        ||data?.tenant_id!==TENANT
        ||data?.record?.evidence_id!==source.evidence_id
        ||data?.record?.founder_declaration_recorded!==true
        ||data?.current_director_verified!==false
        ||data?.employee_admitted!==false||data?.grants_permissions!==false)
        throw Error('FOUNDER_DECLARATION_RECEIPT_INVALID');
      await refreshEvidence();
      if(scopeRef.current!==currentScope)return;
      setFounderDeclarationResult({status:'SAVED',message:'Your Founder declaration was recorded against the protected CIPC disclosure. No outside reviewer, employee record or IAM permission was created.'});
      setFounderDeclarationExpanded(false);setFounderStatement('');setFounderAck(false);setFounderDeclarationKey('');
    }catch(error){
      if(scopeRef.current!==currentScope)return;
      const code=error?.response?.status;
      setFounderDeclarationResult({status:'FAILED',message:code===403
        ?'EOS denied the Owner declaration. Check your selected Owner capacity and corporate-evidence authorization.'
        :code===409?'The disclosure changed or the declaration conflicts. Refresh evidence and retain the original command key.'
        :code===422?'Review the disclosure details and complete the acknowledgement and statement.'
        :'EOS has not confirmed a persisted Founder declaration. The command key is preserved for safe retry.'});
    }
  };
  const evidenceTone=currentEvidence.status==='DENIED'?'denied'
    :currentEvidence.status==='VERIFIED'&&securelyHeld.length?'verified':'pending';
  const requisitionState=verifiedLink?'Approved · staffing link verified'
    :current.status!=='VERIFIED'?'Unverified'
    :positions.length!==1?'Position not uniquely verified'
    :matching.length?'Title and department match · linkage unverified'
    :current.hasMore?'More records to check':'No matching approved requisition';
  if(!admitted)return null;
  return <section className="ownerPeople__panel founderEmployment" aria-label="Founder employment readiness">
    <style>{css}</style>
    <header className="founderEmployment__heading">
      <div>
        <h2>Founder corporate authority</h2>
        <p className="ownerPeople__meta">Founder declaration and staffing authority are recorded. Employment and employee admission remain separate governed decisions.</p>
      </div>
      <button type="button" className="founderEmployment__button"
        onClick={()=>{void refresh();void refreshLinks();void refreshEvidence();}}
        disabled={current.status==='PENDING'&&currentLinks.status==='PENDING'&&currentEvidence.status==='PENDING'}>Refresh verified sources</button>
    </header>
    <section className="founderEmployment__priority" aria-label="Next Founder hiring action">
      <div className="founderEmployment__priorityMain">
        {hiringProgress.scope!==scope||hiringProgress.status==='PENDING'?
          <><span className="founderEmployment__priorityEyebrow">Verifying current hiring stage</span>
            <h2>Checking the {targetPositionTitle} application</h2>
            <p>People Governance is reading the exact approved requisition, candidate stage and offer register from EOS before presenting the next Founder action.</p></>
          :hiringProgress.status==='WAITING_FOR_STAFFING_LINK'?
          <><span className="founderEmployment__priorityEyebrow">Staffing link required · {targetPositionTitle}</span>
            <h2>Complete the approved first-hire staffing link</h2>
            <p>EOS has not read candidate progress yet. Confirm the exact approved position and requisition, then record the explicit Founder staffing acknowledgement below.</p></>
          :hiringProgress.status==='VERIFIED'&&hiringProgress.offer?
          <><span className="founderEmployment__priorityEyebrow">Offer stage · {targetPositionTitle}</span>
            <h2>Continue offer and employment agreement review</h2>
            <p>The candidate has progressed beyond interview into the offer workflow. The completed interview is not being requested again. Continue with the current EOS offer and agreement stages; signing, employee acceptance and admission remain separately verified.</p></>
          :hiringProgress.status==='VERIFIED'&&['REFERENCE_CHECK','SELECTED','OFFER'].includes(hiringProgress.candidate?.stage)?
          <><span className="founderEmployment__priorityEyebrow">Interview completed · next hiring stage</span>
            <h2>Continue the candidate's current hiring decision</h2>
            <p>EOS reports the candidate at {hiringProgress.candidate.stage.replaceAll('_',' ').toLowerCase()}. The interview workflow is not presented as a new task. Open the authorized HR workspace to continue from the recorded stage.</p></>
          :hiringProgress.status==='VERIFIED'&&hiringProgress.candidate?.stage==='INTERVIEW'?
          <><span className="founderEmployment__priorityEyebrow">Interview in progress · {targetPositionTitle}</span>
            <h2>Continue the recorded interview workflow</h2>
            <p>EOS currently reports the candidate at interview stage. Open the existing interview record; do not create a duplicate interview or re-approve an already approved standard.</p></>
          :hiringProgress.status==='VERIFIED'?
          <><span className="founderEmployment__priorityEyebrow">Hiring stage · {hiringProgress.candidate?.stage||'Unclassified'}</span>
            <h2>Review the current candidate work item</h2>
            <p>The current EOS candidate stage is {hiringProgress.candidate?.stage||'not classified'}. Continue from that recorded stage in the authorized HR workspace.</p></>
          :<><span className="founderEmployment__priorityEyebrow">Hiring stage not verified</span>
            <h2>Current candidate progress unavailable</h2>
            <p className="founderEmployment__hiringProgressError" role="alert" aria-live="assertive">{hiringProgress.message||'EOS has not verified the current candidate and offer records. No interview or offer action is inferred.'}</p></>}
      </div>
      <button type="button" className="founderEmployment__button"
        onClick={()=>{if(typeof onEnterHrCapacity==='function')onEnterHrCapacity();}}
        disabled={typeof onEnterHrCapacity!=='function'||!['VERIFIED','AMBIGUOUS','UNAVAILABLE','DENIED'].includes(hiringProgress.status)}>
        {hiringProgress.status==='VERIFIED'&&hiringProgress.offer?'Open offer & agreement workspace':
          hiringProgress.status==='VERIFIED'?'Open current HR hiring work':'Retry authorized HR workspace'}
      </button>
    </section>
    <section className="founderEmployment__pulse" aria-label="Appointment status and next action">
      <div className="founderEmployment__pulseMain">
        <span className="founderEmployment__eyebrow">{nextAction.kind==='COMPLETE'?'Completed governance milestone':'Next required step'}</span>
        <h3 className={'founderEmployment__statusTitle--'+nextActionTone}>{nextAction.title}</h3>
        <p>{nextAction.detail}</p>
        <div className="founderEmployment__pulseActions">
          {nextAction.kind==='LINK'&&mayLink&&<a className="founderEmployment__button" href="#founder-staffing-link">Complete staffing link</a>}
          {nextAction.kind==='EVIDENCE'&&<button type="button" className="founderEmployment__button" onClick={refreshEvidence}
            disabled={currentEvidence.status==='PENDING'}>Refresh corporate evidence</button>}
          {nextAction.kind==='CHECK'&&<button type="button" className="founderEmployment__button"
            onClick={()=>{void refresh();void refreshLinks();}} disabled={current.status==='PENDING'}>Recheck approved sources</button>}
        </div>
      </div>
      <div className="founderEmployment__pulseSide">
        <span className="founderEmployment__eyebrow">What has been completed</span>
        <div className="founderEmployment__quickFacts" aria-live="polite">
          <span className={'founderEmployment__fact--'+(completedCount===4?'success':'pending')}>{completedCount} / 4 staffing prerequisites verified</span>
          <span className={'founderEmployment__fact--'+(staffingReady?'success':'pending')}>{staffingReady?'Staffing linked':'Staffing incomplete'}</span>
          <span className="founderEmployment__fact--attention" role="status">{hiringProgress.status==='VERIFIED'&&hiringProgress.offer?'Admission gated · offer execution, employee acceptance and custody pending':hiringProgress.status==='VERIFIED'&&['REFERENCE_CHECK','SELECTED','OFFER'].includes(hiringProgress.candidate?.stage)?'Admission gated · current hiring stage and executed agreement pending':'Admission gated · interview and executed agreement pending'}</span>
        </div>
        {verifiedLink&&<p className="founderEmployment__statusNote--success">Persisted EOS staffing link: {verifiedLink.link_id}</p>}
        <p>Corporate office, employment and IAM remain separate governed authorities.</p>
      </div>
    </section>
    <details className="founderEmployment__disclosure">
      <summary>View all six source checks and audit details</summary>
      <div className="founderEmployment__list">
      <div className="founderEmployment__item">
        <div><h3>Institutional Founder / Tenant Owner</h3>
          <p>{current.status==='VERIFIED'
            ?'Current Owner session admitted by EOS Founder headcount read.'
            :'Founder designation and headcount read must be independently verified.'}</p></div>
        <span className={'founderEmployment__status '+(current.status==='VERIFIED'?'founderEmployment__status--ready':'founderEmployment__status--pending')}>
          {current.status==='VERIFIED'?'EOS admitted':current.status==='PENDING'?'Verifying':'Not verified'}
        </span>
      </div>
      <div className="founderEmployment__item">
        <div><h3>Corporate Director · Founder evidence</h3>
          <p>{founderDeclared
            ?'Your current CIPC disclosure and personally authorized Founder declaration are recorded in EOS. This completes your internal evidence declaration; independent CIPC confirmation is a different claim.'
            :'Your current CIPC disclosure is held. Record your own Owner declaration against the official evidence to complete the internal corporate-evidence action.'}</p></div>
        <span className={'founderEmployment__status '+(
          currentEvidence.status==='DENIED'?'founderEmployment__status--denied'
          :founderDeclared?'founderEmployment__status--ready'
          :currentEvidence.status==='VERIFIED'&&currentEvidence.items.some(item=>
            ['INDEPENDENT_REVIEW_RECORDED','CUSTODIED_PENDING_VERIFICATION'].includes(item.status))
          ?'founderEmployment__status--attention':'founderEmployment__status--pending')}>
          {currentEvidence.status==='DENIED'?'Access denied'
            :founderDeclared?'Founder declaration recorded'
            :currentEvidence.status==='VERIFIED'&&currentEvidence.items.some(item=>item.status==='INDEPENDENT_REVIEW_RECORDED')
              ?'Independent review recorded · identity unverified'
              :currentEvidence.status==='VERIFIED'&&currentEvidence.items.some(item=>item.status==='CUSTODIED_PENDING_VERIFICATION')
                ?'Founder declaration required':'Evidence not established'}
        </span>
      </div>
      <div className="founderEmployment__item">
        <div><h3>{targetPositionTitle} · Organization position</h3>
          <p>{positions.length
            ?positions.map(item=>'Approved position '+item.record_id+' · '+(item.department_id||'Department not identified')).join('; ')
            :organizationVerified?'No uniquely matched approved first-hire position is available in current Organization records.':'Organization register not verified.'}</p></div>
        <span className={'founderEmployment__status '+(positions.length===1?'founderEmployment__status--ready':'founderEmployment__status--pending')}>{positionState}</span>
      </div>
      <div className="founderEmployment__item">
        <div><h3>{targetPositionTitle} · Headcount</h3>
          <p>{matching.length
            ?matching.map(item=>'Approved requisition '+item.requisition_id).join('; ')
            :current.message||'A separate approved headcount requisition must match this operational role.'}
            {current.hasMore?' Additional pages were not verified.':''}</p></div>
        <span className={'founderEmployment__status '+(verifiedLink?'founderEmployment__status--ready':'founderEmployment__status--pending')}>{requisitionState}</span>
      </div>
      <div className="founderEmployment__item">
        <div><h3>Approved position-to-headcount link</h3>
          <p>{verifiedLink
            ?'Current EOS binding '+verifiedLink.link_id+' · approved position and headcount revisions matched.'
            :currentLinks.status==='VERIFIED'&&currentLinks.items.length>0
              ?'Existing binding requires new source verification; it cannot be reused automatically.'
              :currentLinks.message||'Source-owned linkage is separate from a matching title and department.'}</p></div>
        <span className={'founderEmployment__status '+(verifiedLink?'founderEmployment__status--ready':'founderEmployment__status--pending')}>
          {verifiedLink?'Current source link':currentLinks.status==='PENDING'?'Verifying':'Not linked'}
        </span>
      </div>
      <div className="founderEmployment__item">
        <div><h3>Employment admission</h3>
          <p>Accepted offer, independent corporate/employment authorization, identity binding and employee registration are not yet certified. Candidate intake is not employment.</p></div>
        <span className="founderEmployment__status founderEmployment__status--attention">Admission outstanding · Action required</span>
      </div>
      </div>
    </details>
    {matchingPairs.length>1&&<section className="founderEmployment__evidence" aria-label="Select first-hire approved role">
      <label>Choose the approved role and requisition for the first hire
        <select aria-label="First-hire approved requisition" value={selectedFirstHirePairKey}
          onChange={event=>{
            setSelectedFirstHirePairKey(event.target.value);
            setLinkAcknowledged(false);setLinkReason('');setLinkKey('');
            setLinkSubmit({status:'IDLE',message:''});
          }}>
          <option value="">Select the candidate's approved requisition</option>
          {matchingPairs.map(pair=>{
            const key=pair.position.record_id+'|'+pair.requisition.requisition_id;
            return <option key={key} value={key}>{pair.position.name} · {pair.requisition.requisition_id}</option>;
          })}
        </select>
      </label>
      <p className="ownerPeople__meta">Choose the requisition associated with the selected candidate. EOS verifies the exact approved position, department and revisions before the Founder staffing acknowledgement can be submitted.</p>
    </section>}
    {mayLink && <form id="founder-staffing-link" className="founderEmployment__evidence" onSubmit={submitLink}
      aria-label={`Link approved ${targetPositionTitle} position to requisition`}>
      <h3>Link approved {targetPositionTitle} staffing records</h3>
      <p className="ownerPeople__meta">EOS independently checks the position, department, approved requisition and exact revisions. This does not create a candidate, employment, salary or access rights.</p>
      <label style={{display:'grid',gap:6,fontSize:13,fontWeight:700}}>Reason for this staffing link
        <textarea required minLength={30} maxLength={2000} rows={3}
          value={linkReason} onChange={event=>setLinkReason(event.target.value)}
          style={{minHeight:84,border:'1px solid #a0b5d2',borderRadius:8,
            background:'#fff',color:'#193854',padding:11}}/>
      </label>
      <label style={{display:'flex',gap:9,alignItems:'flex-start',fontSize:12}}>
        <input type="checkbox" required checked={linkAcknowledged}
          onChange={event=>setLinkAcknowledged(event.target.checked)}
          style={{width:18,height:18,flex:'none',accentColor:'#174578'}}/>
        I acknowledge this is an auditable Founder compensating staffing decision, not employment admission or an independent checker decision.
      </label>
      <button type="submit" className="founderEmployment__button"
        disabled={!linkAcknowledged||linkReason.trim().length<30||linkSubmit.status==='PENDING'}>
        {linkSubmit.status==='PENDING'?'Recording approved link…':'Link approved records'}
      </button>
    </form>}
    {linkSubmit.status!=='IDLE'&&<p role={linkSubmit.status==='FAILED'?'alert':'status'}
      className="founderEmployment__notice">{linkSubmit.message}</p>}
    <details className="founderEmployment__disclosure">
      <summary className={'founderEmployment__disclosureSummary--'+evidenceTone}>Corporate evidence · {currentEvidence.status==='DENIED'?'Access denied':currentEvidence.status==='VERIFIED'?securelyHeld.length+' securely held · '+incompleteEvidence.length+' incomplete':'Loading source'}</summary>
    <section className="founderEmployment__evidence" aria-label="CIPC corporate document custody">
      <div className="founderEmployment__heading">
        <div><h3>Corporate evidence</h3>
          <p className="ownerPeople__meta">Official CIPC records securely held under your Owner profile. Current directorship requires separate source review.</p>
        </div>
        <button type="button" className="founderEmployment__button"
          disabled={currentEvidence.status==='PENDING'} onClick={refreshEvidence}>Refresh evidence</button>
      </div>
      {currentEvidence.status==='VERIFIED'?<>
        {currentEvidence.items.length===0&&<p className="ownerPeople__meta">No corporate evidence registered under this Owner profile.</p>}
        {activeCurrentDisclosure&&<section className="founderEmployment__founderDeclaration" aria-label="Owner corporate Director declaration">
          <div className="founderEmployment__heading">
            <div>
              <strong className={founderDeclared?'founderEmployment__statusSuccess':'founderEmployment__statusAttention'}>
                {founderDeclared?'Your Founder declaration is recorded':'Next action · Review and declare current directorship'}
              </strong>
              <p className="ownerPeople__meta">Your existing authenticated Owner capacity. No third-party reviewer account is required for this declaration.</p>
            </div>
            {!founderDeclared&&<button type="button" className="founderEmployment__button"
              aria-expanded={founderDeclarationExpanded} onClick={()=>setFounderDeclarationExpanded(open=>!open)}>
              {founderDeclarationExpanded?'Close declaration':'Review current CIPC disclosure'}
            </button>}
          </div>
          {!founderDeclared&&founderDeclarationExpanded&&<form className="founderEmployment__founderDeclarationForm" onSubmit={submitFounderDeclaration}>
            <p>Document: {activeCurrentDisclosure.evidence_id} · Dated {activeCurrentDisclosure.claimed_document_date}.
              Inspect the official disclosure and state only what it actually shows. This creates your own audited declaration, not a CIPC API response.</p>
            <label>Evidence reviewed and findings
              <textarea value={founderStatement} minLength={50} maxLength={2000} required rows={3}
                placeholder="Describe the CIPC disclosure and current director information you personally checked."
                onChange={event=>setFounderStatement(event.target.value)}/>
            </label>
            <label className="founderEmployment__founderDeclarationAck">
              <input type="checkbox" required checked={founderAck} onChange={event=>setFounderAck(event.target.checked)}/>
              I personally reviewed the official current CIPC disclosure and confirm it identifies me as a current Director. This is my declaration, not independent CIPC confirmation.
            </label>
            <button type="submit" className="founderEmployment__button"
              disabled={!founderAck||founderStatement.trim().length<50||founderDeclarationResult.status==='PENDING'}>
              {founderDeclarationResult.status==='PENDING'?'Recording declaration…':'Record my Founder declaration'}
            </button>
          </form>}
          {founderDeclarationResult.status!=='IDLE'&&<p role={founderDeclarationResult.status==='FAILED'?'alert':'status'}
            className={'founderEmployment__notice founderEmployment__uploadNotice--'+(founderDeclarationResult.status==='SAVED'?'success':founderDeclarationResult.status==='FAILED'?'denied':'pending')}>{founderDeclarationResult.message}</p>}
        </section>}
        {securelyHeld.length>0&&<div className="founderEmployment__directorAction" role="status">
          <strong className={founderDeclared?'founderEmployment__statusSuccess':'founderEmployment__statusAttention'}>
            {founderDeclared?'Founder declaration · Completed':'Director standing · Your Founder declaration is the next action'}
          </strong>
          <p>{directorNextMessage}</p>
          <p className="founderEmployment__statusSuccess">Your {securelyHeld.length} securely held CIPC {securelyHeld.length===1?'record remains':'records remain'} available as evidence.</p>
        </div>}
        {evidenceHistory.length>0&&<div className="founderEmployment__evidenceHistoryBar">
          <span className="founderEmployment__statusInfo">
            Showing {featuredEvidence.length} latest securely held {featuredEvidence.length===1?'document':'documents'} · {evidenceHistory.length} earlier {evidenceHistory.length===1?'attempt or version':'attempts or versions'} retained
          </span>
          <button type="button" className="founderEmployment__button"
            aria-expanded={showEvidenceHistory} aria-controls="founder-cipc-evidence-history"
            onClick={()=>{setShowEvidenceHistory(value=>!value);setEvidenceHistoryPage(0);}}>
            {showEvidenceHistory?'Hide evidence history':'View evidence history ('+evidenceHistory.length+')'}
          </button>
        </div>}
        <div id="founder-cipc-evidence-history" className="founderEmployment__evidenceRecords">
        {displayedEvidence.map(item=>{
          const reviewRecorded=item.status==='INDEPENDENT_REVIEW_RECORDED';
          const held=item.status==='CUSTODIED_PENDING_VERIFICATION';
          const uploaded=item.status==='UPLOAD_PENDING';
          return <div key={item.evidence_id} className="founderEmployment__item">
            <div><strong>{item.document_kind==='CIPC_COR14_3'?'CIPC registration certificate'
              :item.document_kind==='CIPC_COR14_1A'?'CIPC initial director notice (CoR14.1A)':'CIPC disclosure'}</strong>
              <p className="founderEmployment__receiptMeta">{item.evidence_id} ·
                <span className="founderEmployment__statusInfo"> Document dated {item.claimed_document_date}</span>
              </p></div>
            <div className="founderEmployment__custodyStates" role="group" aria-label="Document custody and verification status">
              {!uploaded&&<span className="founderEmployment__status founderEmployment__status--ready">
                Encrypted custody verified
              </span>}
              <span className={'founderEmployment__status '+(item.founder_declaration_recorded?'founderEmployment__status--ready':reviewRecorded||held||uploaded?'founderEmployment__status--attention':'founderEmployment__status--pending')}>
                {uploaded?'Upload incomplete · Retained attempt'
                  :item.founder_declaration_recorded?'Founder declaration recorded'
                  :item.document_kind==='CIPC_COR14_1A'&&item.original_director_appointment_documented
                    ?'Original appointment documented'
                  :reviewRecorded?'Independent review recorded · Identity not yet bound'
                  :'Official director review required'}
              </span>
            </div>
          </div>;
        })}
        </div>
        {showEvidenceHistory&&evidenceHistoryPages>1&&
          <nav className="founderEmployment__evidencePagination" aria-label="Corporate evidence history pages">
            <button type="button" className="founderEmployment__button"
              disabled={evidenceHistoryPage===0}
              onClick={()=>setEvidenceHistoryPage(page=>Math.max(0,page-1))}>Previous</button>
            <span className="founderEmployment__statusInfo">History page {evidenceHistoryPage+1} of {evidenceHistoryPages}</span>
            <button type="button" className="founderEmployment__button"
              disabled={evidenceHistoryPage>=evidenceHistoryPages-1}
              onClick={()=>setEvidenceHistoryPage(page=>Math.min(evidenceHistoryPages-1,page+1))}>Next</button>
          </nav>}
        {currentDirectorReadiness.status==='UNAVAILABLE'&&<p role="status" className="founderEmployment__statusAttention">
          Director verification check unavailable. Existing certificate custody remains unchanged.
        </p>}
        {custodiedCor143&&!originalDirectorNotice&&!addingDisclosure&&<button type="button" className="founderEmployment__button"
          onClick={()=>{setAddingDisclosure(true);setDocumentKind('CIPC_COR14_1A');setDocumentDate('2024-10-30');setDateCalendarOpen(false);setDocumentFile(null);setDocumentKey('');}}>
          Register recovered initial Director notice (CoR14.1A)
        </button>}
        {custodiedCor143&&!addingDisclosure&&<button type="button" className="founderEmployment__button"
          onClick={()=>{setAddingDisclosure(true);setDocumentKind('CIPC_CURRENT_DISCLOSURE');setDocumentDate('');setDateCalendarOpen(false);}}>
          Register a new current CIPC disclosure
        </button>}
        {(!custodiedCor143||addingDisclosure)&&<form className="founderEmployment__upload" onSubmit={submitEvidence}>
          <label>Document type
            <select value={uploadDocumentKind} onChange={event=>{setDocumentKind(event.target.value);setDocumentDate(event.target.value==='CIPC_COR14_1A'?'2024-10-30':'');setDateCalendarOpen(false);setDocumentFile(null);setDocumentKey('');}}>
              <option value="CIPC_COR14_3" disabled={Boolean(custodiedCor143)}>CIPC registration certificate (CoR14.3){custodiedCor143?' · already held':''}</option>
              <option value="CIPC_COR14_1A">Initial Director notice (CoR14.1A)</option>
              <option value="CIPC_CURRENT_DISCLOSURE">Current CIPC company disclosure</option>
            </select>
          </label>
          <label>{custodiedCor143?'New disclosure issue date':'Document issue date'}
            <span className="founderEmployment__datePicker">
              <span className="founderEmployment__dateRow">
                <input type="text" readOnly required value={documentDate}
                  aria-label="Selected CIPC document issue date" placeholder="Select issue date"
                  onClick={()=>setDateCalendarOpen(true)}/>
                <button type="button" aria-label="Open issue date calendar"
                  aria-expanded={dateCalendarOpen} onClick={()=>setDateCalendarOpen(open=>!open)}>
                  {dateCalendarOpen?'Close calendar':'Choose date'}
                </button>
              </span>
              {dateCalendarOpen&&<span className="founderEmployment__calendar" role="group" aria-label="CIPC document issue date calendar">
                <span className="founderEmployment__calendarNav">
                  <button type="button" aria-label="Previous month" onClick={()=>shiftCalendarMonth(-1)}>‹</button>
                  <strong>{new Date(Date.UTC(calendarYear,calendarMonthNumber-1,1)).toLocaleString('en-ZA',{month:'long',year:'numeric',timeZone:'UTC'})}</strong>
                  <button type="button" aria-label="Next month" disabled={dateCalendarMonth>=latestDate.slice(0,7)}
                    onClick={()=>shiftCalendarMonth(1)}>›</button>
                </span>
                <span className="founderEmployment__calendarGrid">
                  {['Su','Mo','Tu','We','Th','Fr','Sa'].map(day=><span key={day}>{day}</span>)}
                  {Array.from({length:firstWeekday},(_,index)=><span key={'blank-'+index} aria-hidden="true"/>)}
                  {Array.from({length:daysInCalendarMonth},(_,index)=>{
                    const day=index+1;
                    const date=[calendarYear,String(calendarMonthNumber).padStart(2,'0'),String(day).padStart(2,'0')].join('-');
                    return <button key={date} type="button" disabled={date>latestDate}
                      aria-label={'Select '+date} aria-pressed={documentDate===date}
                      onClick={()=>{setDocumentDate(date);setDateCalendarOpen(false);}}>
                      {day}
                    </button>;
                  })}
                </span>
              </span>}
            </span>
          </label>
          <label>Private PDF (8 MB maximum)
            <input type="file" accept="application/pdf,.pdf" required
              onChange={event=>{
                const file=event.target.files?.[0]||null;
                const invalid=file&&(file.type!=='application/pdf'||file.size>8*1024*1024||file.size<100);
                setDocumentFile(invalid?null:file);
                setDocumentKey(file&&!invalid?crypto.randomUUID():'');
                setUpload(invalid
                  ?{status:'FAILED',message:'Select an official PDF between 100 bytes and 8 MB. No document was sent to EOS.'}
                  :{status:'IDLE',message:''});
              }}/>
          </label>
          <button type="submit" className="founderEmployment__button" disabled={
            !documentFile||!documentDate||!documentKey||upload.status==='PENDING'}>
            {upload.status==='PENDING'?'Registering…':'Register encrypted document'}
          </button>
        </form>}
      </>:<p role="alert" className="founderEmployment__notice">{currentEvidence.status==='PENDING'
        ?'Verifying the corporate evidence source…':currentEvidence.message}</p>}
      {upload.status!=='IDLE'&&<p className={'founderEmployment__notice founderEmployment__uploadNotice--'+(upload.status==='SAVED'?'success':upload.status==='FAILED'?'denied':'pending')}
        role={upload.status==='FAILED'?'alert':'status'}>{upload.message}</p>}
    </section>
    </details>
    {verifiedLink&&<section ref={instructionPanelRef} tabIndex={-1} className="founderEmployment__instructionWorkspace" aria-label={`${targetPositionTitle} employment agreement instruction`}>
      {focusSourceChanged&&<p role="alert" className="founderEmployment__instructionInlineError">
        The selected My Work instruction revision is no longer current. Review the latest EOS record before continuing; no command was issued.
      </p>}
      <div className="founderEmployment__instructionSummary">
        <div className="founderEmployment__instructionSummaryText">
          <h3>{targetPositionTitle} · Founder employment preparation</h3>
          <span className="founderEmployment__instructionHelp">Separate staffing-origin instruction. No interview-plan approval, completed interview, candidate selection or signed contract is verified by this record.</span>
          <span className="founderEmployment__instructionHelp">
            {existingInstruction
              ?existingInstruction.status==='CANCELLED'?'Preparation cancelled':existingInstruction.status==='SOURCE_CHANGED'?'Source changed · Review required':instructionSubmit.status==='SAVED'?'Preparation recorded · Agreement not executed':'Preparation recorded · Agreement not executed'
              :instructionSubmit.status==='PENDING'?'Processing your agreement instruction…'
              :instructionSubmit.status==='FAILED'?'Action requires attention'
              :currentInstructions.status==='PENDING'?'Checking EOS records…'
              :currentInstructions.status==='VERIFIED'?'Ready to request agreement preparation':'EOS source unavailable'}
          </span>
        </div>
        <div className="founderEmployment__instructionSummaryActions">
          <button type="button" className="founderEmployment__button"
            aria-expanded={instructionExpanded} aria-controls="founderEmploymentInstructionDetails"
            onClick={()=>setInstructionExpanded(open=>!open)}
            disabled={instructionSubmit.status==='PENDING'}>
            {instructionExpanded?'Close preparation':existingInstruction?'Review preparation':'Request preparation'}
          </button>
          {instructionExpanded&&<button type="button" className="founderEmployment__button"
            onClick={refreshInstructions}>Refresh</button>}
        </div>
      </div>
      {instructionSubmit.status==='PENDING'&&<p role="status" aria-live="polite" className="founderEmployment__instructionInlineStatus">
        {instructionSubmit.message}
      </p>}
      {instructionSubmit.status==='FAILED'&&!instructionExpanded&&<p role="alert" className="founderEmployment__instructionInlineError">
        {instructionSubmit.message}
      </p>}
      {instructionExpanded&&<div id="founderEmploymentInstructionDetails" className="founderEmployment__instructionDetails">
      {currentInstructions.status==='VERIFIED'&&existingInstruction
        ?<div className="founderEmployment__instructionReceipt" role="group"
          aria-label="Employment preparation instruction receipt">
          <div className="founderEmployment__receiptHeadline">
            <span className={existingInstruction.status!=='PREPARED_AGREEMENT_REQUIRED'?'founderEmployment__receiptAttention':'founderEmployment__receiptCheck'} aria-hidden="true">
              {existingInstruction.status!=='PREPARED_AGREEMENT_REQUIRED'?'!':'✓'}
            </span>
            <div>
              <strong className={existingInstruction.status!=='PREPARED_AGREEMENT_REQUIRED'?'founderEmployment__receiptAttentionText':'founderEmployment__receiptSuccess'}>
                {existingInstruction.status==='CANCELLED'?'Preparation cancelled':existingInstruction.status==='SOURCE_CHANGED'?'Staffing source changed':'Preparation instruction recorded'}
              </strong>
              <p className="founderEmployment__receiptMeta">Intended start: <span className={existingInstruction.status==='CANCELLED'?'founderEmployment__statusNeutral':existingInstruction.intended_start_date<instructionTodayIso?'founderEmployment__statusAttention':'founderEmployment__statusInfo'}>{existingInstruction.intended_start_date}</span>{existingInstruction.status!=='CANCELLED'&&existingInstruction.intended_start_date<instructionTodayIso&&<span className="founderEmployment__statusAttention"> · Date passed</span>}</p>
            </div>
          </div>
          {existingInstruction.status==='PREPARED_AGREEMENT_REQUIRED'&&<div className="founderEmployment__lifecycle">
            {existingInstruction.intended_start_date<instructionTodayIso&&
              <p role="status" className="founderEmployment__receiptAttentionText">The intended start date has passed. Choose a new date before proceeding.</p>}
            <div className="founderEmployment__lifecycleActions">
              <button type="button" className="founderEmployment__button"
                onClick={()=>{setLifecycleMode('RESCHEDULE');setLifecycleAcknowledged(false);setLifecycleResult({status:'IDLE',message:''});}}>
                Change start date
              </button>
              <button type="button" className="founderEmployment__button"
                onClick={()=>{setLifecycleMode('CANCEL');setLifecycleAcknowledged(false);setLifecycleResult({status:'IDLE',message:''});}}>
                Cancel preparation
              </button>
            </div>
            {lifecycleMode==='RESCHEDULE'&&<div className="founderEmployment__lifecycleEditor">
              <strong>Choose a revised start date</strong>
              <div className="founderEmployment__dateRow">
                <input type="text" readOnly value={lifecycleStart} placeholder="Select new start date"
                  aria-label="Revised employment start date" onClick={()=>setLifecycleCalendarOpen(true)}/>
                <button type="button" className="founderEmployment__button"
                  onClick={()=>setLifecycleCalendarOpen(open=>!open)}>
                  {lifecycleCalendarOpen?'Close calendar':'Choose date'}
                </button>
              </div>
              {lifecycleCalendarOpen&&<div className="founderEmployment__calendar" role="group"
                aria-label="Revised start date calendar">
                <div className="founderEmployment__calendarNav">
                  <button type="button" disabled={instructionMonth<=instructionTodayIso.slice(0,7)}
                    onClick={()=>shiftInstructionMonth(-1)} aria-label="Previous revised date month">‹</button>
                  <strong>{instructionMonthStart.toLocaleString('en-ZA',{month:'long',year:'numeric',timeZone:'UTC'})}</strong>
                  <button type="button" onClick={()=>shiftInstructionMonth(1)} aria-label="Next revised date month">›</button>
                </div>
                <div className="founderEmployment__calendarGrid">
                  {['Su','Mo','Tu','We','Th','Fr','Sa'].map(day=><span key={day}>{day}</span>)}
                  {Array.from({length:instructionFirstDay},(_,index)=><span key={'revision-blank-'+index} aria-hidden="true"/>)}
                  {Array.from({length:instructionMonthDays},(_,index)=>{
                    const day=index+1;
                    const date=[instructionYear,String(instructionMonthNumber).padStart(2,'0'),String(day).padStart(2,'0')].join('-');
                    return <button type="button" key={date}
                      disabled={date<instructionTodayIso||date===existingInstruction.intended_start_date}
                      aria-label={'Select revised start '+date}
                      aria-pressed={lifecycleStart===date}
                      onClick={()=>{setLifecycleStart(date);setLifecycleCalendarOpen(false);}}>{day}</button>;
                  })}
                </div>
              </div>}
              <p className="founderEmployment__instructionHelp">
                EOS records the original and revised date in an immutable amendment event.
              </p>
            </div>}
            {lifecycleMode==='CANCEL'&&<p className="founderEmployment__instructionHelp">
              Cancel this unfinished preparation? The original instruction and audit history will be retained.
            </p>}
            {lifecycleMode!=='NONE'&&<div className="founderEmployment__lifecycleEditor">
              <label className="founderEmployment__instructionAck">
                <input type="checkbox" checked={lifecycleAcknowledged}
                  onChange={event=>setLifecycleAcknowledged(event.target.checked)}/>
                <span>I confirm this {lifecycleMode==='CANCEL'?'cancellation':'start-date amendment'}.</span>
              </label>
              <div className="founderEmployment__lifecycleActions">
                <button type="button" className="founderEmployment__button"
                  disabled={!lifecycleAcknowledged||lifecycleResult.status==='PENDING'
                    ||(lifecycleMode==='RESCHEDULE'&&(!lifecycleStart||lifecycleStart===existingInstruction.intended_start_date))}
                  onClick={()=>void submitLifecycle(lifecycleMode)}>
                  {lifecycleResult.status==='PENDING'?'Saving…':lifecycleMode==='CANCEL'?'Confirm cancellation':'Save new date'}
                </button>
                <button type="button" className="founderEmployment__button"
                  disabled={lifecycleResult.status==='PENDING'} onClick={()=>{setLifecycleMode('NONE');setLifecycleAcknowledged(false);}}>
                  Keep current instruction
                </button>
              </div>
            </div>}
            {lifecycleResult.status!=='IDLE'&&<p
              role={lifecycleResult.status==='FAILED'?'alert':'status'} aria-live="polite"
              className={lifecycleResult.status==='SAVED'?'founderEmployment__receiptSuccess':'founderEmployment__instructionHelp'}>
              {lifecycleResult.message}
            </p>}
          </div>}
          {existingInstruction.status!=='CANCELLED'&&<div className="founderEmployment__receiptNext" role="status">
            <strong className="founderEmployment__statusInfo">Staffing preparation only · Agreement not yet executable</strong>
            <p className="founderEmployment__statusNeutral">The {targetPositionTitle} candidate's interview standard must be approved, the real interview conducted and a selection recorded independently. This staffing-origin preparation does not prove those steps. A signed agreement and verified acceptance come later, before employee admission.</p>
            <button type="button" className="founderEmployment__button"
              onClick={()=>{if(typeof onEnterHrCapacity==='function')onEnterHrCapacity();}}
              disabled={typeof onEnterHrCapacity!=='function'}>
              Open authorized HR interview workflow
            </button>
          </div>}
          {existingInstruction.status==='PREPARED_AGREEMENT_REQUIRED'&&
            <FounderAgreementExecutionDesk key={existingInstruction.instruction_id+':'+existingInstruction.revision}
              instruction={existingInstruction} scopeKey={scope}
              positionTitle={positions[0]?.name}
              onOpenHrSources={onEnterHrCapacity}/>}
          {existingInstruction.status==='PREPARED_AGREEMENT_REQUIRED'&&<details className="founderEmployment__receiptAudit">
            <summary>Advanced EOS verification and case history</summary>
            <div className="founderEmployment__executionNext" role="region" aria-label="Advanced agreement source verification">
            <strong>Agreement execution is still blocked — preparation is not a signed contract.</strong>
            <p>EOS verified instruction <code>{existingInstruction.instruction_id}</code>, revision {existingInstruction.revision??1}. The current HR17 service records preparation and history only; it does not issue an agreement for signing or verify acceptance. The intended start remains {existingInstruction.intended_start_date}.</p>
            <ol>
              <li>Validate employment terms against an approved compensation and employment-policy source.</li>
              <li>Obtain separate authorized employer execution and protected document custody.</li>
              <li>Verify identity-bound employee acceptance before requesting employee admission.</li>
            </ol>
            <p>No agreement has been generated, dispatched, signed or accepted by this instruction. This task must remain outstanding until those separate EOS operations and readbacks exist.</p>
            <button type="button" className="founderEmployment__button"
              onClick={()=>void verifyDocumentExecution(existingInstruction)}
              disabled={documentGate.status==='PENDING'&&documentGate.instructionId===existingInstruction.instruction_id}>
              {documentGate.status==='PENDING'&&documentGate.instructionId===existingInstruction.instruction_id
                ?'Checking document authority…':'Verify document execution gates'}
            </button>
            {documentGate.instructionId===existingInstruction.instruction_id
              &&documentGate.revision===(existingInstruction.revision??1)
              &&documentGate.status==='FAILED'&&<p role="alert">{documentGate.message}</p>}
            {documentGate.instructionId===existingInstruction.instruction_id
              &&documentGate.revision===(existingInstruction.revision??1)
              &&documentGate.status==='VERIFIED'&&<section aria-label="Verified document prerequisites"
                role="status" aria-live="polite">
                <strong>Document execution remains blocked until independent evidence is connected.</strong>
                <ul>
                  {Object.entries(documentGate.checks).map(([key,value])=>
                    <li key={key}><span>{key.replaceAll('_',' ')}</span>: <strong
                      className={value==='VERIFIED'?'founderEmployment__receiptSuccess':
                        'founderEmployment__receiptAttentionText'}>{value==='VERIFIED'
                        ?'Verified':value==='NOT_CONNECTED'?'Integration required':'Action required'}</strong></li>
                  )}
                </ul>
                <p>Next EOS action: {documentGate.nextAction.replaceAll('_',' ').toLowerCase()}.
                  No contract, signature or employee record was created.</p>
              </section>}
            <button type="button" className="founderEmployment__button"
              onClick={()=>void readAgreementCase(existingInstruction)}
              disabled={agreementCase.status==='PENDING'&&agreementCase.instructionId===existingInstruction.instruction_id}>
              {agreementCase.status==='PENDING'&&agreementCase.instructionId===existingInstruction.instruction_id
                ?'Checking agreement dossier…':'Read agreement dossier'}
            </button>
            {agreementCase.instructionId===existingInstruction.instruction_id
              &&agreementCase.revision===(existingInstruction.revision??1)
              &&agreementCase.status==='FAILED'&&<p role="alert">{agreementCase.message}</p>}
            {agreementCase.instructionId===existingInstruction.instruction_id
              &&agreementCase.revision===(existingInstruction.revision??1)
              &&agreementCase.status==='VERIFIED'&&<div role="status" aria-live="polite">
                <strong>{agreementCase.dossier
                  ?'Agreement draft recorded · Independent verification required'
                  :'No employment agreement dossier has been prepared'}</strong>
                {agreementCase.dossier&&<p>
                  EOS dossier {agreementCase.dossier.dossier_id} · Revision {agreementCase.dossier.revision}.
                  <span className={agreementCase.dossier.finance_reserved
                    ?'founderEmployment__receiptSuccess':'founderEmployment__receiptAttentionText'}>
                    {agreementCase.dossier.finance_reserved
                      ?'Finance budget and one FTE reserved · EOS ledger verified.'
                      :agreementCase.dossier.finance_terms_review_recorded
                        ?'Finance terms reviewed; budget and FTE not reserved.'
                        :'Finance compensation review outstanding.'}
                  </span>
                  <span className={agreementCase.dossier.legal_template_approved
                    ?'founderEmployment__receiptSuccess':'founderEmployment__receiptAttentionText'}>
                    {agreementCase.dossier.legal_template_approved
                      ?'Independent Legal template approval verified · Agreement not signed.'
                      :'Independent Legal template approval outstanding.'}
                  </span>
                  Signature custody, employee acceptance and admission remain separate obligations.
                </p>}
              </div>}
            <button type="button" className="founderEmployment__button"
              onClick={()=>void verifyAgreementReadiness(existingInstruction)}
              disabled={agreementReadiness.status==='PENDING'&&agreementReadiness.instructionId===existingInstruction.instruction_id}>
              {agreementReadiness.status==='PENDING'&&agreementReadiness.instructionId===existingInstruction.instruction_id
                ?'Checking EOS…':'Verify agreement prerequisites'}
            </button>
            {agreementReadiness.instructionId===existingInstruction.instruction_id
              &&agreementReadiness.revision===(existingInstruction.revision??1)&&
              (agreementReadiness.status==='DENIED'||agreementReadiness.status==='UNAVAILABLE')&&
              <p role="alert">{agreementReadiness.message}</p>}
            {agreementReadiness.status==='VERIFIED'&&agreementReadiness.instructionId===existingInstruction.instruction_id
              &&agreementReadiness.revision===(existingInstruction.revision??1)&&
              <div role="status" aria-live="polite">
                <strong>EOS audit verified · Agreement execution remains blocked</strong>
                <p>Staffing: {agreementReadiness.checks.approved_staffing==='VERIFIED'?'Verified':'Changed — review source'}</p>
                <p>Compensation policy: Not independently verified · Employment legal template: Not independently verified</p>
                <p>Employer signing custody and employee identity acceptance: Not independently verified</p>
              </div>}
            {typeof onEnterHrCapacity==='function'&&<button type="button" className="founderEmployment__button" onClick={onEnterHrCapacity}>Open authorized HR sources</button>}
            </div>
          </details>}
          <details className="founderEmployment__receiptAudit">
            <summary>View EOS instruction and audit evidence</summary>
            <dl>
              <div><dt>Instruction reference</dt><dd>{existingInstruction.instruction_id}</dd></div>
              <div><dt>Execution reference</dt><dd>{existingInstruction.execution_id||'Not returned by EOS'}</dd></div>
              <div><dt>Instruction state</dt><dd>{existingInstruction.status}</dd></div>
              <div><dt>Source</dt><dd>Authenticated EOS persisted readback</dd></div>
              <div><dt>Revision</dt><dd>{existingInstruction.revision??1}</dd></div>
              {(instructionSubmit.status==='SAVED'||lifecycleResult.status==='SAVED')&&<div><dt>Audit verification</dt><dd className="founderEmployment__receiptSuccess">Persisted instruction and immutable audit confirmed</dd></div>}
            </dl>
            <button className="founderEmployment__receiptHistoryButton" type="button"
              onClick={()=>void loadLifecycleHistory()} disabled={lifecycleHistory.status==='PENDING'}>
              {lifecycleHistory.status==='PENDING'?'Checking history…':'Verify change history'}
            </button>
            {lifecycleHistory.status==='FAILED'&&<p role="alert" className="founderEmployment__receiptAttentionText">
              EOS audit history could not be verified.
            </p>}
            {lifecycleHistory.status==='VERIFIED'&&<ol className="founderEmployment__receiptHistory" aria-label="Verified instruction changes">
              {lifecycleHistory.items.map(item=><li key={item.revision}>
                <strong>Revision {item.revision}</strong> ·
                {item.event_type==='FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED'?' Preparation requested'
                 :item.event_type==='FOUNDER_EMPLOYMENT_PREPARATION_CANCELLED'?' Preparation cancelled'
                 :' Start date changed'}
                <span> · {item.occurred_at.slice(0,10)}</span>
              </li>)}
            </ol>}
          </details>
        </div>
        :currentInstructions.status==='VERIFIED'
          ?<form className="founderEmployment__instructionForm" onSubmit={submitInstruction}>
            <label className="founderEmployment__instructionField"><span>Intended employment start date</span>
              <span className="founderEmployment__datePicker">
                <span className="founderEmployment__dateRow">
                  <input type="text" readOnly required value={instructionStart} placeholder="Choose start date"
                    aria-label="Selected employment start date" onClick={()=>setInstructionCalendarOpen(true)}/>
                  <button type="button" aria-label="Choose employment start date"
                    aria-expanded={instructionCalendarOpen}
                    onClick={()=>setInstructionCalendarOpen(open=>!open)}>
                    {instructionCalendarOpen?'Close':'Choose date'}
                  </button>
                </span>
                {instructionCalendarOpen&&<span className="founderEmployment__calendar" role="group" aria-label="Employment start date calendar">
                  <span className="founderEmployment__calendarNav">
                    <button type="button" aria-label="Previous employment month"
                      disabled={instructionMonth<=instructionTodayIso.slice(0,7)}
                      onClick={()=>shiftInstructionMonth(-1)}>‹</button>
                    <strong>{instructionMonthStart.toLocaleString('en-ZA',{month:'long',year:'numeric',timeZone:'UTC'})}</strong>
                    <button type="button" aria-label="Next employment month" onClick={()=>shiftInstructionMonth(1)}>›</button>
                  </span>
                  <span className="founderEmployment__calendarGrid">
                    {['Su','Mo','Tu','We','Th','Fr','Sa'].map(day=><span key={day}>{day}</span>)}
                    {Array.from({length:instructionFirstDay},(_,index)=><span key={'blank-'+index} aria-hidden="true"/>)}
                    {Array.from({length:instructionMonthDays},(_,index)=>{
                      const day=index+1;
                      const date=[instructionYear,String(instructionMonthNumber).padStart(2,'0'),String(day).padStart(2,'0')].join('-');
                      return <button type="button" key={date} disabled={date<instructionTodayIso}
                        aria-label={'Select employment start '+date} aria-pressed={instructionStart===date}
                        onClick={()=>{setInstructionStart(date);setInstructionCalendarOpen(false);}}>{day}</button>;
                    })}
                  </span>
                </span>}
              </span>
            </label>
            <div className="founderEmployment__instructionField">
              <span>Reason for agreement preparation</span>
              {reasonProposal.status!=='READY'?
                <button type="button" className="founderEmployment__button"
                  onClick={proposeInstructionReason}
                  disabled={reasonProposal.status==='PENDING'}>
                  {reasonProposal.status==='PENDING'?'Checking EOS sources…':'Suggest from verified records'}
                </button>:
                <div className="founderEmployment__reasonReview">
                  <p className="founderEmployment__instructionHelp">EOS proposal · Position, approved headcount and staffing link · Review required</p>
                  {reasonEditing?
                    <textarea className="founderEmployment__instructionReason" required minLength={30} maxLength={2000} rows={4}
                      aria-label="Edit proposed instruction reason" value={instructionReason}
                      onChange={event=>setInstructionReason(event.target.value)} />
                    :<p className="founderEmployment__reasonText">{instructionReason}</p>}
                  <button type="button" className="founderEmployment__button"
                    onClick={()=>setReasonEditing(editing=>!editing)}>
                    {reasonEditing?'Finish editing':'Edit proposed reason'}
                  </button>
                </div>}
              {reasonProposal.message&&<span className="founderEmployment__instructionHelp"
                role={reasonProposal.status==='FAILED'?'alert':'status'}>{reasonProposal.message}</span>}
            </div>
            <label className="founderEmployment__instructionAck">
              <input type="checkbox" checked={instructionAcknowledged}
                onChange={event=>setInstructionAcknowledged(event.target.checked)} required/>
              Request agreement preparation only; this does not sign a contract or admit an employee.
            </label>
            <div className="founderEmployment__instructionActions">
              <button type="submit" className="founderEmployment__button"
                disabled={!instructionAcknowledged||!instructionStart||reasonProposal.status!=='READY'||instructionReason.trim().length<30||instructionSubmit.status==='PENDING'}>
                {instructionSubmit.status==='PENDING'?'Recording…':'Request employment agreement'}
              </button>
              <span className="founderEmployment__instructionHelp">A signed agreement and identity-bound acceptance remain separate steps.</span>
              {(instructionSubmit.status==='PENDING'||instructionSubmit.status==='FAILED')&&
                <span className="founderEmployment__instructionProgress"
                  role={instructionSubmit.status==='FAILED'?'alert':'status'} aria-live="polite">
                  {instructionSubmit.status==='PENDING'&&<span className="founderEmployment__busy" aria-hidden="true"/>}
                  {instructionSubmit.message}
                </span>}
            </div>
          </form>
          :<p className="founderEmployment__notice" role="alert">
            {currentInstructions.status==='PENDING'?'Checking employment instruction source…'
              :currentInstructions.status==='DENIED'?'Your current EOS authority does not admit this instruction.'
              :'Employment instruction source unavailable. No command was issued.'}
          </p>}
      {instructionSubmit.status==='SAVED'&&!existingInstruction&&<p className="founderEmployment__receiptSuccess" role="status">
        Instruction and immutable audit verified. Refresh to view the persisted record.
      </p>}
      </div>}
    </section>}
    <div className="founderEmployment__actions">
      {typeof onEnterHrCapacity==='function'&&<button type="button" className="founderEmployment__button" onClick={onEnterHrCapacity}>
        {!organizationVerified?'Verify Organization in authorized HR'
          :positions.length!==1?'Verify unique first-hire position'
          :matching.length===0?'Request first-hire headcount'
          :'Open authorized HR workspace'}
      </button>}
      {typeof onOpenHeadcount==='function'&&<button type="button" className="founderEmployment__button" onClick={onOpenHeadcount}>Review headcount</button>}
    </div>

  </section>;
}

// ARTIFACT: client/src/components/workspaces/FounderEmploymentReadiness.jsx
// VERSION: v1.24.6-FOUNDER-SOURCE-LOADING
// AUTHORITY BOUNDARY: Current EOS Owner + separate HR and corporate authority.
 // TENANT POSTURE: Canonical WILSY only; no data disclosed across session scopes.
 // FAIL-CLOSED POSTURE: No source is treated as complete without an authorized read.
 // FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 // END OF WILSY OS SOVEREIGN ARTIFACT
