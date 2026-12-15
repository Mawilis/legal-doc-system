"""TITLE: WILSY OS Engineering Interactive Browser Safety Contract.
VERSION: v1.15.0-DYNAMIC-INTERVIEW-APP-CONTRACT
AUTHORITY: WILSY OS Core Governance.
EPITOME: Guard hands-on test UI against uncontrolled tenants, production mode
  and bypass of the real browser verifier.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_engineering_interactive_lab_contract.py
COLLABORATION / OWNERSHIP: Disposable Engineering browser launcher and CI.
CERTIFICATION / UPDATE DATE: 2026-12-16.
CHANGELOG: v1.15.0-DYNAMIC-INTERVIEW-APP-CONTRACT verifies the browser runner's allowlisted dynamic EOS app selection, including the disposable candidate activation fixture used by interview certification.
HISTORICAL CHANGELOG: v1.14.0-SOURCE-BACKED-RELEASE-DESK tracked the canonical release desk readback wording in the disposable browser source contract.
HISTORICAL CHANGELOG: v1.13.1-FOCUSED-BROWSER-SOVEREIGN-CONTRACT restores all required sovereign boundary metadata without modifying any assertion.
HISTORICAL CHANGELOG: v1.13.0-FOCUSED-BROWSER-SOURCE-CONTRACT pins the revised truthful release wording, focused browser navigation and paying-tenant local source denial while preserving prior HR write and kernel gates.
HISTORICAL CHANGELOG: v1.12.1-KERNEL-EVIDENCE-CONTRACT validates the existing exact kernel_proxy_status receipt key without whitespace-sensitive formatting expectations.
CHANGELOG: v1.12.0-HR-BROWSER-ROUTE-COVERAGE requires disposable authenticated UI smoke checks for Hiring, Offers, Onboarding, no business writes and consistent daily Engineering task links.
CHANGELOG: v1.11.0-HR-DRAWER-NAVIGATION-CONTRACT checks the single-window HR drawer mounts after DOM content exists on every route navigation and that visual test controls do not alter production release privileges.
CHANGELOG: v1.10.0-HR-IN-ENGINEERING-SOURCE-CERT guards the exact allowlisted HR test suite invocation from the Engineering drawer, forbids production env, and checks synthetic result explicitly cannot claim production certification.
CHANGELOG: v1.9.0-SINGLE-TAB-HR-INSPECTION-CERT prevents standalone about:blank inspector, verifies single authenticated app tab, test-only Shadow DOM drawer, Hiring first, and authentic evidence receipt while retaining tenant source gates.
CHANGELOG: v1.8.0-EQUIVALENT-EVIDENCE-KEY-CERT checks exact nonproduction evidence fields despite harmless formatting differences; retains required kernel diagnostics and fail-closed safety invariants.
CHANGELOG: v1.7.0-BLOCKED-FALLBACK-TRUTH verifies route mismatch remains a denial for passing observations but allows explicit BLOCKED evidence with expected/actual routes when a module is unmounted or redirects.
CHANGELOG: v1.6.0-EXACT-HEAD-LOCAL-MANIFEST-CONTRACT prevents stale, failed, partial or nonmatching local source evidence from appearing as a current suite pass in the operator console.
CHANGELOG: v1.5.0-OPERATOR-EXACT-ROUTE-GATE certifies DOM preflight and exact HQ section matching so wrong module views cannot be recorded as successful observations.
CHANGELOG: v1.4.0-MODULE-INSPECTION-CONSOLE-CONTRACT guards isolated operator-only module route allowlist, exact route checks, atomic report, screenshots, clear not-certified status and no platform identity changes.
CHANGELOG: v1.3.0-DYNAMIC-EOS-PORT-CONTRACT guards isolated Engineering EOS's ephemeral host port, requires source-owned port selection before startup and Vite proxy construction, and preserves explicit configured port denial and session cleanup.
CHANGELOG: v1.2.0-EPHEMERAL-PORT-CERT asserts ephemeral loopback port, exact Compose project port discovery, independent Mongo replica identity readback and no hardcoded port 27020 in the launcher.
CHANGELOG: v1.1.0-KERNEL-TRANSPORT-ACCEPTANCE checks preflight of exact isolated kernel proxy and browser transport failure evidence without asserting synthetic success.
CHANGELOG: v1.0.0-INTERACTIVE-DISPOSABLE-UI-CERT asserts opt-in, authentic
  disposable EOS/Vite, manual consent, bounded local requests and teardown.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Source-text contract contains no token, user record or live data.
TENANT BOUNDARY: Disposable synthetic fixture only; no production writes.
AUTHORITY BOUNDARY: Human visual review cannot certify production admission or release.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; no financial execution.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHELL = (ROOT / "tools/eos/engineering/run_isolated_browser_verification.sh").read_text()
RUNNER = (ROOT / "tests/e2e/run-browser-cert.mjs").read_text()
LAB = (ROOT / "tests/e2e/engineering-interactive-lab.mjs").read_text()
COMPOSE = (ROOT / "tools/eos/engineering/docker-compose.browser-verification.yml").read_text()
HR_BROWSER = (ROOT / "tests/e2e/engineering-tenant-isolation.browser.spec.js").read_text()


def test_operator_opt_in_and_cleanup_are_mandatory():
    assert '"--interactive"' in SHELL
    assert '[[ "$interactive" == true && ! -t 0 ]]' in SHELL
    assert 'WILSY_ENGINEERING_TEST_MODE' in SHELL
    assert 'docker compose -p "$project" -f "$compose" down --remove-orphans' in SHELL
    assert 'trap cleanup EXIT INT TERM' in SHELL
    assert 'tests/e2e/engineering-tenant-isolation.browser.spec.js' in SHELL
    assert "WILSY_ENGINEERING_INTERACTIVE=1" in SHELL


def test_real_disposable_browser_fixture_precedes_manual_window():
    assert "await runAndWait(" in RUNNER
    assert "setPhase('engineering_manual_ui', 'synthetic_authenticated_chromium')" in RUNNER
    assert "browserTestArguments.length !== 1" in RUNNER
    assert "ENGINEERING_INTERACTIVE_SCOPE_DENIED" in RUNNER
    assert "process.stdin.isTTY" in RUNNER
    assert "setPhase('owned_process_shutdown'" in RUNNER
    assert "[fixture, 'cleanup']" in RUNNER


def test_disposable_browser_mongo_port_is_per_run_and_verified():
    assert '"127.0.0.1::27017"' in COMPOSE
    assert 'docker compose -p "$project" -f "$compose" port browser-mongo 27017' in SHELL
    assert 'WILSY_ENGINEERING_BROWSER_MONGO_PORT' in SHELL
    assert 'browser_mongo_port < 1024' in SHELL
    assert 'hello.get("setName") != "wilsyVendorCertRS"' in SHELL
    assert 'mongodb://127.0.0.1:${browser_mongo_port}/${database}' in SHELL
    assert '127.0.0.1:27020:27017' not in COMPOSE
    assert "mongodb://127.0.0.1:27020" not in SHELL


def test_browser_cert_uses_dynamic_eos_port_for_interactive_engineering_only():
    assert "const configuredEosPort = process.env.BROWSER_CERT_EOS_PORT" in RUNNER
    assert "isolatedEngineering ? '0' : '19095'" in RUNNER
    assert "if (isolatedEngineering && !configuredEosPort)" in RUNNER
    assert "eosPort = await availablePort()" in RUNNER
    assert "await assertPortAvailable(eosPort, 'EOS')" in RUNNER
    assert "const eosBaseUrl = 'http://127.0.0.1:' + eosPort" in RUNNER
    assert "console.info('[BROWSER-CERT-ISOLATED-EOS] port=' + eosPort)" in RUNNER
    assert "const eosApp = interviewApprovalSuite ? 'candidate_activation_cert:app' : 'tools.eos.api.server:app';" in RUNNER
    assert "['-m', 'uvicorn', eosApp, '--host', '127.0.0.1', '--port', String(eosPort)]" in RUNNER
    assert ".replaceAll('http://127.0.0.1:9095', eosBaseUrl)" in RUNNER
    assert "setPhase('owned_process_shutdown'" in RUNNER


def test_kernel_proxy_is_verified_and_transport_failures_are_recorded():
    assert "const kernelUrl = url + '/api/kernel'" in LAB
    assert "ENGINEERING_KERNEL_PROXY_UNREACHABLE_" in LAB
    assert "redirect: 'error'" in LAB
    assert "page.on('requestfailed'" in LAB
    assert "request_failures:requestFailures" in LAB
    assert "kernel_proxy_status:kernelStatus" in LAB
    assert "responseBody = await response.json()" in LAB


def test_operator_console_enforces_module_inspection_evidence_without_production_grants():
    assert "const INSPECTION_ROUTES = Object.freeze([" in LAB
    for module in (
        "hiring", "onboarding", "offers", "my-work", "projects", "finance",
        "sales", "crm", "customer-success", "pos", "security", "analytics", "ai",
    ):
        assert "'"+module+"'" in LAB
    assert "const inspector = await context.newPage()" not in LAB
    assert "await inspector.setContent(html)" not in LAB
    assert "const drawTestControls = ({routes,revision,suiteStatus}) => {" in LAB
    assert "host.attachShadow({mode:'closed'})" in LAB
    assert "await page.addInitScript(drawTestControls,drawerArgs)" in LAB
    assert "await page.evaluate(drawTestControls,drawerArgs)" in LAB
    assert "if (document.body) mount()" in LAB
    assert "document.addEventListener('DOMContentLoaded', mount, {once:true})" in LAB
    assert "document.body.append(host)" in LAB
    assert "await page.exposeFunction('engineeringOpenRoute'" in LAB
    assert "await page.exposeFunction('engineeringRecordReview'" in LAB
    assert "['hiring','HR · Hiring and interviews','/people/hiring']" in LAB
    assert "ENGINEERING_REVIEW_ROUTE_MISMATCH" in LAB
    assert "mismatched && status !== 'BLOCKED'" in LAB
    assert "expected_route:expected.pathname + expected.search" in LAB
    assert "actual_route:actual.pathname + actual.search" in LAB
    assert "actual.searchParams.get('section') !== expected.searchParams.get('section')" in LAB
    assert "ENGINEERING_HR_DRAWER_NOT_PRESENT" in LAB
    assert "await page.locator('#wilsy-engineering-test-overlay').count()" in LAB
    assert "await page.screenshot({path:path.join(evidence,imageName)" in LAB
    assert "schema:'WILSY-ENGINEERING-MANUAL-UI/V2'" in LAB
    assert "fs.renameSync(output+'.pending',output)" in LAB
    assert "source_revision:sourceRevision" in LAB
    assert "production_certified:false, release_approved:false, deployed_verified:false" in LAB
    assert "note:detail" in LAB
    assert "execFileSync('git', ['rev-parse', 'HEAD']" in LAB
    assert "new URL(page.url())" in LAB
    assert "OBSERVED_PASS" in LAB and "ISSUE_FOUND" in LAB and "BLOCKED" in LAB
    assert "operator_review_completed:false" in LAB
    assert "await page.goto('/headquarters?section=engineering'" in LAB
    assert "isWilsyPlatformTenant" not in LAB
    assert "platformOwnerWorkspace" not in LAB
    assert "window.localStorage.setItem" not in LAB


def test_engineering_browser_cert_exercises_real_hr_entry_routes_without_mutating_business_records():
    for route in ("/people/hiring", "/people/offers", "/people/onboarding"):
        assert route in HR_BROWSER
    assert "HR entry routes render within disposable tenant without business writes" in HR_BROWSER
    assert "expect(writes).toEqual([])" in HR_BROWSER
    assert "expect(browserErrors).toEqual([])" in HR_BROWSER
    assert "Today's assigned Engineering work" in HR_BROWSER
    assert "Release evidence requires source readback" in HR_BROWSER
    assert "Engineering work areas" in HR_BROWSER
    assert "engineeringView=practice" in HR_BROWSER
    assert "expect(internalReads).toEqual([])" in HR_BROWSER
    assert "await page.reload()" in HR_BROWSER


def test_hr_synthetic_runner_is_allowlisted_and_nonproduction():
    assert "const HR_TEST_SUITES = Object.freeze([" in LAB
    for suite in (
        "hiring-client","interview-access","interview-workflow",
        "interview-provider-blocked","workforce-admission",
    ):
        assert "'"+suite+"'" in LAB
    assert "await page.exposeFunction('engineeringRunHrSynthetic'" in LAB
    assert "execFile(python,command" in LAB
    assert "hrRunInProgress = true" in LAB
    assert "WILSY_ENGINEERING_TEST_MODE:'isolated',ENV:'test',WILSY_ENV:'test'" in LAB
    assert "production_certified:false" in LAB
    assert "hr_synthetic_runs:hrSyntheticRuns" in LAB
    assert "Run HR synthetic checks" in LAB
    assert "const item = INSPECTION_ROUTES.find(entry => entry[0] === moduleId)" in LAB
    assert "const inspector = await context.newPage()" not in LAB


def test_local_source_suite_pass_requires_exact_clean_current_revision_and_all_suites():
    assert "const localSuiteEvidence = (() => {" in LAB
    assert "manifest.source_revision !== sourceRevision" in LAB
    assert "manifest.tracked_tree_clean !== true" in LAB
    assert "manifest.result !== 'PASSED'" in LAB
    assert "manifest.mongo_included !== true" in LAB
    assert "required.length < 18" in LAB
    assert "required.includes('engineering-ui')" in LAB
    assert "required.includes('hiring-client')" in LAB
    assert "required.includes('interview-mongo')" in LAB
    assert "required.every(name => results[name] === 'PASSED')" in LAB
    assert "manifest.failed_suites.length !== 0" in LAB
    assert "Date.now() - finished > 86400000" in LAB
    assert "NO_CURRENT_SOURCE_EVIDENCE" in LAB
    assert "local_source_suite_evidence:localSuiteEvidence" in LAB
    assert "production_certified:false" in LAB


def test_lab_uses_real_ui_not_mocked_webpage_or_live_services():
    assert "await page.goto('/headquarters?section=engineering'" in LAB
    assert "chromium.launch({ headless: false })" not in LAB or "process.env.WILSY_BROWSER_EXECUTABLE" in LAB
    assert "context.route('**/*'" in LAB
    assert "destination.startsWith(url + '/')" in LAB
    assert "ENGINEERING_DISPOSABLE_AUTHENTICATED_FIXTURE_REQUIRED" in LAB
    assert "process.stdin.once('data'" in LAB
    assert "production_certified:false" in LAB
    assert "operator_review_completed:false" in LAB
    assert "request.post(" not in LAB
    assert "page.route('**/*', route => route.fulfill" not in LAB


# ARTIFACT: tests/unit/test_engineering_interactive_lab_contract.py
# VERSION: v1.15.0-DYNAMIC-INTERVIEW-APP-CONTRACT
# AUTHORITY BOUNDARY: Source assertions; no business access.
# TENANT POSTURE: Test reads repository source only.
# FAIL-CLOSED POSTURE: Missing manual isolation requirements reject CI.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
