# WILSY OS — Engineering Interactive UI Acceptance Lab

**Version:** v1.8.0-REAL-IN-HQ-HR-PRACTICE-BUSINESS  
**Authority:** WILSY OS Core Governance  
**Date:** 2026-12-08

## Primary Founder workflow — operate the real HR test business in Headquarters

**The daily Founder entry is `localhost:5173/headquarters?section=engineering`**, not a detached inspector and not a terminal command to run each test. The **HR test business · Hire to Exit** section has an explicit **Start HR test business** action. The current authenticated Founder requests this through the local development-only EOS endpoint `POST /api/engineering/local-tests/hr-company`.

The EOS-owned, fixed allowlisted runner creates a separate Docker Mongo replica set on its own dynamic loopback port, a UUID-scoped synthetic test tenant with a current HR product entitlement, separate HR Manager and HR Director IAM/business roles, active synthetic workforce relationships and independent disposable EOS/Vite processes. Its existing authenticated Engineering browser certificate must pass before the new practice session reports READY.

The Founder stays in the actual Headquarters browser. The **real WILSY People application** is embedded underneath the Engineering controls in a separate-origin iframe with its **own synthetic HR token and tenant data**. The Founder can choose **HR Manager** and **HR Director** from the workspace while the actual Founder capacity remains unchanged. Token handoff occurs only through an exact-origin postMessage bootstrap served by the ephemeral Vite configuration, and is never added to the deployed frontend. These are simulated people in a real test tenant, not new employees or identities in Wilsy (Pty) Ltd.

Operate actual HR business processes through the embedded People navigation: organization and positions, headcount, applicants, interview, offers, signing/admission, worker self-service and leave, then exit. Each application command must be assessed against real isolated EOS persistence/readback. An unavailable source, unsigned agreement, missing candidate consent, unauthorised decision or external provider is **BLOCKED**, not a passing mock response. The current automated tests prove source contracts and initial HR screen access; they do not yet independently certify all nine hire-to-exit transitions.

**End test business** sends an owned shutdown signal to the local runner. It stops its Vite/EOS services and removes only the UUID-scoped disposable database and Docker project; normal local EOS, Atlas, real tenants and employees are unaffected. A managed session expires after one hour if not ended. The company can be started afresh for daily testing but is not permanent company business data.

The standard localhost EOS on 9095 must be restarted once with `ENV=development WILSY_ENV=development WILSY_ENGINEERING_LOCAL_TESTS_ENABLED=1`. Production EOS never mounts this execution router. The current EOS Owner/tenant authorization, exact WILSY company tenant, loopback and same-origin checks are mandatory; missing access is a real blocker and must not be fixed by changing frontend role labels.

Secondary **Automated HR source and browser checks** run the five existing unit/React source suites plus a separate, real disposable browser certificate of initial HR Manager and HR Director navigation. These checks are distinct from the physically operated business scenario and from exact-head CI, release approval and deployed runtime verification. No interface in Engineering can automatically certify or deploy production.

## Optional legacy isolated browser (not the daily Founder route)

## Purpose

Engineering is the first place to verify WILSY OS user journeys before real employee and paying-tenant onboarding. It must not fake business outcomes, mutate real business data or borrow production access simply to make UI workflows appear successful.

The existing automatic acceptance command with `--include-mongo` certifies source suites on a disposable Mongo replica set (27019), but it does not establish **manual UI usability**. The Engineering component test is now a separate isolated `engineering-ui` suite in the combined acceptance manifest. The interactive browser lab extends the existing disposable browser test using a **Docker-assigned loopback host port** (formerly fixed at 27020). It runs the authenticated Engineering browser test first, then opens a real Vite/EOS application window for hands-on inspection.

## One command from a Mac terminal

Prerequisites: local `.venv`, Docker Desktop, installed root `node_modules`, installed `client/node_modules`, and local Chrome or Playwright Chromium.

```bash
cd /Users/wilsonkhanyezi/legal-doc-system
git pull --ff-only origin eos/hq-engineering-verification-desk-20261208
WILSY_ENGINEERING_TEST_MODE=isolated ENV=test WILSY_ENV=test \
  bash tools/eos/engineering/run_isolated_browser_verification.sh --interactive
```

The runner creates an isolated temporary Mongo replica with a Docker-assigned loopback port, synthetic authenticated tenant, and separate EOS/Vite. It first runs the authenticated Engineering Playwright source-bound browser tests. It then opens **one real WILSY browser tab** at `/headquarters?section=engineering`. A compact **Engineering test HR** drawer is injected by the isolated runner into the app tab; it does not exist in the deployed tenant application and grants no platform Owner or candidate access.

Start in Headquarters → Engineering and open the bottom-right **Engineering test HR** drawer. **Hiring** is selected first. Choose Hiring, People overview, Onboarding, Offers or Candidate portal, then **Open actual screen**. The browser displays the real tenant UI and routes through the isolated EOS backend; it does not connect to the existing localhost:5173 WILSY session. Use **Run HR synthetic checks** to execute the repository's fixed allowlisted suites `hiring-client`, `interview-access`, `interview-workflow`, `interview-provider-blocked` and `workforce-admission`; their individual pass/fail evidence is written to the Engineering JSON receipt and cannot establish production. These source-contract tests do not seed complete candidate or employee journeys; they are not an authenticated HR lifecycle browser certification.

Physically inspect controls, labels, workflow actions, focus, status, interaction order, keyboard behavior and source-failure states. Choose **Defect found**, **Blocked / synthetic fixture missing**, or **UI observation passed** and describe the actual result. Use **Save screenshot & finding** to capture the genuine app viewport, expected and actual route, Git revision and outcome in an atomic local receipt. A missing candidate, role or source must be recorded as **Blocked**, not invented as passed. The drawer is only a lab operator instrument; the underlying WILSY application enforces EOS authorization and consent normally.

Local source-suite acceptance manifests can be treated as current only if they match the exact clean Git revision, include all 18 required suites with disposable Mongo, have no failures, contain a SHA3-512 digest and were completed within 24 hours. A manual UI pass, a five-suite HR synthetic pass, and an 18-suite source pass are all **distinct from** production release approval and deployed readback.

Return to the terminal and press **Enter** to finish. The runner saves source-linked per-module screenshots, manually observed outcomes, one final screenshot and bounded browser request/HTTP-5xx evidence under the Engineering browser evidence directory, then removes the ephemeral database and stops only its owned EOS/Vite services. Do not close the terminal abruptly without checking cleanup. Do not paste access tokens or saved browser profiles into evidence.

## Manual acceptance checklist

- **Engineering / Headquarters:** visible current task, readable module navigation, no fabricated KPI or ability to run internal lab commands from a paying tenant
- **People / Hiring:** time, interview type, format, candidate invitation and status; labels, focus and action order; no employer-proxy candidate consent
- **My Work / Projects:** the first work action is in view; task actions, assignments and revocation are source-authorized; no static dashboard displacing the work
- **Other modules:** Finance, Security, Sales, CRM, Billing, POS, Legal, AI and Analytics remain subject to their independent source-owned authority, tenant isolation and evidence rules
- **Cross-cutting UX:** desktop and mobile, WCAG 2.2 AA contrast, consistent compact typography, scroll, failures beside the action, keyboard access, no invented source success

Even a current 18/18 local source-test result is **not a production certificate**: independent hosted CI, production IAM/provider validation, release authorization and deployed readback are separate. A visual pass is a human observation, **not** a proof of a full module journey unless synthetic fixtures exist and real authorized EOS commands are independently read back. A recorded UI issue must reference the exact route, viewport, observed state, screenshot, expected behavior and source revision.

## Explicit limits

The current disposable browser fixture authenticates a synthetic tenant owner and certifies the Engineering source boundary. It **does not yet seed an entire hire-to-exit, employee, customer, candidate activation, calendar provider or invoicing journey**. The Hiring candidate activation blocker seen in the actual tenant cannot be bypassed in production, and success in Engineering does not certify SES, DNS, invitation delivery, candidate identity or actual employee admission.

To cover all modules before onboarding, extend the disposable fixture with governed synthetic actors and records per module, add Playwright browser actions and independent EOS readback, include the suites in CI, and require exact-head pass evidence. Do not point the Engineering lab at Atlas, live employee records, real provider credentials or production tenants.

## Evidence and verdict

- Earlier automatic local source suites: 17/17 passed in the user's 2026-12-08 isolated execution including local Mongo (not production certified). That was before the new Engineering UI component suite; its exact-head result is not yet verified.
- Interactive Engineering manual browser: implementation committed; **not yet executed and not certified**.
- Authenticated module-by-module end-to-end journey: not certified until each fixture, action, readback and browser check exists.
- Deployed release: not certified from any isolated laboratory test.

**Source paths:** `tools/eos/engineering/run_isolated_browser_verification.sh`, `tests/e2e/run-browser-cert.mjs`, `tests/e2e/engineering-interactive-lab.mjs`, `.github/workflows/engineering-isolated-verification.yml`.

---
ARTIFACT: docs/engineering/INTERACTIVE-UI-ACCEPTANCE-LAB.md  
VERSION: v1.8.0-REAL-IN-HQ-HR-PRACTICE-BUSINESS  
AUTHORITY BOUNDARY: Manual engineering inspection has no production execution authority  
TENANT POSTURE: Disposable synthetic only  
FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively  
END OF WILSY OS SOVEREIGN ARTIFACT
