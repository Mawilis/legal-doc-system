"""WILSY HR test business — Founder-in-HQ isolated application contract.

TITLE: WILSY Engineering HR Practice Company Source Acceptance
VERSION: v1.2.1-MANAGED-HQ-COMPANION-SCOPE
AUTHORITY: Static cross-surface contract, not business lifecycle certification.
EPITOME: Verify actual People UI stays in Founder HQ but executes only against
    an independently authenticated and disposable HR-entitled test company.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_engineering_hr_practice_company_contract.py
COLLABORATION / OWNERSHIP: HQ managed HR source contract and durable practice bridge.
SECURITY / PRIVACY POSTURE: Static synthetic source assertions only.
TENANT BOUNDARY: Exact separate synthetic company and real Founder authority.
AUTHORITY BOUNDARY: No runtime business or IAM mutation.
FINANCIAL AUTHORITY BOUNDARY: None.
CERTIFICATION / UPDATE DATE: 2026-12-29
CHANGELOG: v1.2.1-MANAGED-HQ-COMPANION-SCOPE pins Engineering as sole managed descriptor owner and the launcher-labelled Headquarters companion as durable-verification only.
CHANGELOG: v1.2.0-HQ-DURABLE-COMPANY-SELECTION verifies original and durable company selection, independent transport and existing origin-checked role handoff without opening another tab.
COMPLIANCE: POPIA section 19, WCAG 2.2 AA.
SECURITY: No app execution or production credentials; source paths only.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SERVER = (ROOT / "tools/eos/api/engineering_local_test_router.py").read_text()
RUNNER = (ROOT / "tests/e2e/run-browser-cert.mjs").read_text()
SHELL = (ROOT / "tools/eos/engineering/run_isolated_browser_verification.sh").read_text()
FIXTURE = (ROOT / "tests/e2e/browser_cert_fixture.py").read_text()
BROWSER = (ROOT / "tests/e2e/engineering-tenant-isolation.browser.spec.js").read_text()
HQ = (ROOT / "client/src/components/engineering/FounderHrEngineeringTests.jsx").read_text()
HQ_WORKSPACE = (ROOT / "client/src/components/workspaces/WilsyHeadquartersWorkspace.jsx").read_text()
API_TRANSPORT = (ROOT / "client/src/services/api.js").read_text()


def test_canonical_disposable_hr_worker_identity_is_separate_from_founder():
    for key, role, business in (
        ("hr_manager", "HR_MANAGER", "tenant_hr_manager"),
        ("hr_director", "HR_DIRECTOR", "tenant_hr_director"),
    ):
        assert f'("{key}", "{role}", "{business}"' in FIXTURE
        assert f'"browser-hr-worker-{{actor_key}}-{{suffix}}"' in FIXTURE
        assert f"['{key}'" in BROWSER
    assert 'TenantProductId.HR.value not in module_entitlements' in FIXTURE
    assert 'scope_kind=WorkforceScopeKind.TENANT' in FIXTURE
    assert 'tenant_id = f"browser-tenant-' in FIXTURE


def test_only_local_governed_founder_may_launch_managed_hr_business():
    assert 'WILSY_ENGINEERING_LOCAL_TESTS_ENABLED' in SERVER
    assert 'WILSY_COMPANY_TENANT_ID' in SERVER
    assert 'ENGINEERING_LOCAL_ORIGIN_REQUIRED' in SERVER
    assert 'ENGINEERING_LOOPBACK_ONLY' in SERVER
    assert 'ENGINEERING_OWNER_AUTHORITY_REQUIRED' in SERVER
    assert '@router.post("/hr-company")' in SERVER
    assert '@router.get("/hr-company/session/{role}")' in SERVER
    assert '@router.post("/hr-company/stop")' in SERVER
    assert '["hr_manager", "hr_director"]' in SERVER
    assert '"production_certified": False' in SERVER
    assert 'start_new_session=True' in SERVER
    assert 'WILSY_ENGINEERING_MANAGED_HR="1"' in SERVER
    assert 'ENGINEERING_SOURCE_REVISION_UNVERIFIED' in SERVER


def test_runner_owns_disposable_services_with_authenticated_bootstrap():
    assert '"--managed"' in SHELL
    assert 'docker compose -p "$project" -f "$compose" down --remove-orphans' in SHELL
    assert "const managedHrPractice = process.env.WILSY_ENGINEERING_MANAGED_HR === '1'" in RUNNER
    assert "const managedDescriptor = process.env.WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE" in RUNNER
    assert "const managedHeadquartersCompanion = managedHrPractice && prepareScreening" in RUNNER
    assert "process.env.BROWSER_CERT_SEED_RUN_LABEL === 'headquarters'" in RUNNER
    assert "process.argv[2] === 'tests/e2e/headquarters-operating-workspace.browser.spec.js'" in RUNNER
    assert "if (managedHrPractice && !managedHeadquartersCompanion)" in RUNNER
    assert "descriptor_owner=engineering" in RUNNER
    assert "BROWSER_CERT_SEED_RUN_LABEL=engineering node tests/e2e/run-browser-cert.mjs tests/e2e/engineering-tenant-isolation.browser.spec.js" in SHELL
    assert "BROWSER_CERT_SEED_RUN_LABEL=headquarters node tests/e2e/run-browser-cert.mjs tests/e2e/headquarters-operating-workspace.browser.spec.js" in SHELL
    assert "const isolatedHrPracticeBootstrap" in RUNNER
    assert "event.origin!=='http://localhost:5173'" in RUNNER
    assert "window.parent.postMessage({type:'WILSY_HR_PRACTICE_READY'}" in RUNNER
    assert "await rename(pendingDescriptor, managedDescriptor)" in RUNNER
    assert "await new Promise(resolve => process.stdin.once('data', resolve))" in RUNNER
    assert "setPhase('fixture_cleanup', 'owned_uuid_database_only')" in RUNNER


def test_engineering_operating_destination_never_reopens_projects_as_its_home():
    assert "id === 'engineering' ? navigateSection('engineering')" in HQ_WORKSPACE
    assert "Open Projects & Delivery separately" in HQ_WORKSPACE
    assert "engineering: 'PROJECTS'" not in HQ_WORKSPACE
    assert "engineeringProjectsOpen" not in HQ_WORKSPACE
    assert "section==='projects' && <div>" in HQ_WORKSPACE
    assert "engineering\\/local-tests" in API_TRANSPORT
    assert "VERIFIED_TENANT_CONTEXT_REQUIRED" in API_TRANSPORT
    assert "HTTP 404 · Local HR test-business route is not mounted" in HQ
    assert "HTTP 403 · EOS denied Founder or loopback authority" in HQ


def test_normal_hq_embeds_actual_people_app_with_separate_origin_storage():
    assert "HR test business · Hire to Exit" in HQ
    assert "api.post(companyRoute,{},bridgeConfig || {})" in HQ
    assert "api.post(companyRoute+'/stop',{},bridgeConfig || {})" in HQ
    assert "api.post(companyRoute+'/session/'+practiceRole+'/renew', {}, bridgeConfig || {})" in HQ
    assert "api.get(companyRoute+'/session/'+practiceRole, bridgeConfig || {})" in HQ
    assert "practiceSessionRequestInFlight = useRef(null)" in HQ
    assert "if (!pending || pending.key !== requestKey)" in HQ
    assert "practice.origin+'/__wilsy_hr_practice'" in HQ
    assert "frameRef.current.contentWindow.postMessage" in HQ
    assert "event.origin !== practice.origin" in HQ
    assert "event.source !== frameRef.current?.contentWindow" in HQ
    assert 'Production certified: No.' in HQ
    assert "location.replace('/people/hiring')" in RUNNER
    assert "fullPage:false" in BROWSER


def test_durable_company_keeps_canonical_hq_selection_and_preflight():
    bridge = (ROOT / "scripts/hr_hq_durable_practice_bridge.py").read_text()
    assert "companyMode === 'durable' ? DURABLE_COMPANY : COMPANY" in HQ
    assert "Original company — preserve" in HQ
    assert "Durable HR company — new isolated records" in HQ
    assert "proof.nonce !== data.nonce" in HQ
    assert 'helper = ROOT / "tools/eos/engineering/hr_practice_session_renewal.py"' in bridge
    assert '@app.post(PREFIX + "/session/{role}/renew")' in bridge
    assert "renew_child_practice_session(self.descriptor, current, role)" in bridge
    assert "canonical_owner(request)" in bridge
    assert "configuredVite.replace('open: true,', 'open: false,')" in RUNNER
    assert "identityResult.detail !== 'HIRING_CANDIDATE_NOT_FOUND'" in RUNNER
    assert "protected_identity_route_verified:true" in RUNNER
    assert "NoRedirect()" in bridge
    assert "window.open(" not in HQ


# ARTIFACT: tests/unit/test_engineering_hr_practice_company_contract.py
# VERSION: v1.2.1-MANAGED-HQ-COMPANION-SCOPE
# AUTHORITY BOUNDARY: No business admission or release status.
# TENANT POSTURE: Synthetic UUID-scoped HR company.
# FAIL-CLOSED POSTURE: Missing source control fails the test.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
