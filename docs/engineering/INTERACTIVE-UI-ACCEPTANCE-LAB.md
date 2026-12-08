# WILSY OS — Engineering Interactive UI Acceptance Lab

**Version:** v1.5.0-CURRENT-HEAD-LOCAL-EVIDENCE  
**Authority:** WILSY OS Core Governance  
**Date:** 2026-12-08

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

The runner creates an isolated temporary Mongo replica with a Docker-assigned free loopback host port and authenticated synthetic tenant, starts a **separate** EOS on a run-selected free loopback port and separate Vite on another run-selected port, and first runs Playwright browser source checks. It then opens **two tabs in the separate Chromium window**: the genuine synthetic tenant WILSY workspace and an operator-side Engineering inspection console. The production-style application already on localhost:5173 is *not* the test target. The inspector exists only in the test runner; it is not a platform IAM grant to the synthetic tenant.

Use the **operator inspection console** to select a module and click **Open in isolated WILSY app tab**. Physically operate the actual app tab, then return to the console and record **Observed behavior passed**, **Issue found**, or **Blocked by fixture/source/authorization** with a description (minimum six characters). Recording captures a viewport screenshot and writes a source-revision-linked JSON receipt immediately. The console additionally reads current local Engineering acceptance manifests **only if they match the exact clean Git revision**, contain at least the full 18-suite set including disposable Mongo and Engineering UI, report every suite PASSED, include a SHA3-512 evidence digest and were completed within 24 hours. Older results are explicitly not current evidence. Only inspected routes from the fixed local allowlist are eligible for recorded evidence. A missing synthetic candidate, insufficient tenant role or unavailable source must be marked **Blocked**, never passed. The real app still enforces EOS authorization and consent independently. Review compact controls, focus, keyboard behavior, scroll, errors, disabled-action explanations, readability, responsive layout and source readback.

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
VERSION: v1.5.0-CURRENT-HEAD-LOCAL-EVIDENCE  
AUTHORITY BOUNDARY: Manual engineering inspection has no production execution authority  
TENANT POSTURE: Disposable synthetic only  
FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively  
END OF WILSY OS SOVEREIGN ARTIFACT
