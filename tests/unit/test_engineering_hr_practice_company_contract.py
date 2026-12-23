"""WILSY HR test business — Founder-in-HQ isolated application contract.

TITLE: WILSY Engineering HR Practice Company Source Acceptance
VERSION: v1.5.0-RECOVERY-ERROR-AND-RETRY-CONTRACT
AUTHORITY: Static cross-surface contract, not business lifecycle certification.
EPITOME: Verify actual People UI stays in Founder HQ but executes only against
    an independently authenticated and disposable HR-entitled test company.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_engineering_hr_practice_company_contract.py
COLLABORATION / OWNERSHIP: EOS Engineering verification and managed HR launcher.
SECURITY / PRIVACY POSTURE: Synthetic contexts and mocked subprocesses only; no credentials or applicant plaintext.
TENANT BOUNDARY: No real tenant or cross-tenant operation.
AUTHORITY BOUNDARY: Tests grant no execution authority.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
CERTIFICATION / UPDATE DATE: 2026-12-16
CHANGELOG: v1.2.1-NO-REFERRER-HANDOFF-CERT checks the exact-origin readiness protocol against the actual no-referrer iframe contract.
CHANGELOG: v1.3.0-APPLICANT-CUSTODY-RECOVERY-CONTRACT protects the non-mutating
    applicant-custody recovery proposal and explicit no-rebind boundary.
CHANGELOG: v1.4.0-OFFLINE-APPLICANT-RECOVERY-CONTRACT protects failed/stopped
    recovery admission, empty proposal reads and conservative key cleanup.
CHANGELOG: v1.5.0-RECOVERY-ERROR-AND-RETRY-CONTRACT requires the Founder recovery surface, bounded read failures, retry action, exact source binding and verified approval prerequisites to remain independently visible.
HISTORICAL CHANGELOG: v1.2.0-EXACT-LOOPBACK-RESTORED-PREFLIGHT-CERT verifies both exact loopback parents, CSP, canonical authenticated hiring reads and tenant-bound restored evidence.
HISTORICAL CHANGELOG: v1.1.0-HQ-DISTINCT-DESTINATION-AND-TRANSPORT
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


def test_applicant_custody_recovery_is_practice_only_and_non_mutating():
    assert '@router.post("/hr-company/applicant-profile-recovery")' in SERVER
    assert '_RECOVERY_MANIFEST_SCHEMA' in SERVER
    assert 'ORIGINAL_CUSTODY_UNAVAILABLE' in SERVER
    assert 'replacement_created": False' in SERVER
    assert 'candidate_rebound": False' in SERVER
    assert 'EXPLICIT_INDEPENDENT_AUTHORIZATION_REQUIRED' in SERVER
    assert 'ProtectedApplicantProfileRegistry' in SERVER
    assert 'registry.verify_reference' in SERVER
    assert 'WILSY-ISOLATED-HR-APPLICANT' in SERVER
    assert 'production_certified": False' in SERVER
    assert 'ApplicantProfileRecoveryDecision' in SERVER
    assert '_execute_applicant_profile_recovery' in SERVER
    assert 'CANDIDATE_PROFILE_REBOUND' in SERVER
    assert 'SYNTHETIC_REPLACEMENT_AND_REBIND_VERIFIED' in SERVER
    assert 'registry.verify_reference' in SERVER
    assert 'candidate_rebind' in SERVER
    assert 'INVALIDATED_FOR_ENROLLMENT' in SERVER


def test_applicant_recovery_has_independent_failed_runtime_and_transaction_guards():
    assert '_read_offline_restored_recovery_descriptor' in SERVER
    assert 'OWNER_PRIVATE_RESTORED_STATE' in SERVER
    assert 'ENGINEERING_SYNTHETIC_RECOVERY_RESTORED_SCOPE_REQUIRED' in SERVER
    assert 'raw_body: Any = Body(default=None)' in SERVER
    assert 'if raw_body not in (None, {})' in SERVER
    assert '_read_recovery_audit_outcome' in SERVER
    assert 'ENGINEERING_SYNTHETIC_RECOVERY_OUTCOME_UNAVAILABLE' in SERVER
    assert 'transaction_committed' in SERVER
    assert 'if outcome[0] == "ABSENT"' in SERVER
    assert 'SYNTHETIC_REPLACEMENT_AND_REBIND_VERIFIED' in SERVER
    assert "['READY','FAILED','STOPPED'].includes(practice.status)" in HQ
    assert 'Normal HR operations remain unavailable' in HQ


def test_founder_recovery_surface_survives_failed_reads_and_requires_verified_binding():
    assert "(practiceProfile==='restored'&&['READY','FAILED','STOPPED'].includes(practice.status))" in HQ
    assert 'data-testid="applicant-recovery-error"' in HQ
    assert 'data-testid="refresh-applicant-recovery"' in HQ
    assert 'ENGINEERING_SYNTHETIC_RECOVERY_SOURCE_UNAVAILABLE' in HQ
    assert 'source_binding_verified === true' in HQ
    assert 'RESTORED_HR_DATABASE' in HQ
    assert 'ENGINEERING_RECOVERY_SOURCE_UNVERIFIED' in HQ
    assert "recoveryReadState!=='verified'" in HQ
    assert 'data-testid="approve-applicant-custody-recovery"' in HQ


def test_runner_owns_disposable_services_with_authenticated_bootstrap():
    assert '"--managed"' in SHELL
    assert 'docker compose -p "$project" -f "$compose" down --remove-orphans' in SHELL
    assert "const managedHrPractice = process.env.WILSY_ENGINEERING_MANAGED_HR === '1'" in RUNNER
    assert "const managedDescriptor = process.env.WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE" in RUNNER
    assert "const isolatedPracticeBootstrap = {" in RUNNER
    assert "!allowedParentOrigins.includes(event.origin)" in RUNNER
    assert "event.source!==window.parent" in RUNNER
    assert "document.referrer" not in RUNNER
    assert "var allowedParentOrigins=['http://localhost:5173','http://127.0.0.1:5173']" in RUNNER
    assert "allowedParentOrigins.forEach" in RUNNER
    assert 'referrerPolicy="no-referrer"' in HQ
    assert "frame-ancestors http://localhost:5173 http://127.0.0.1:5173" in RUNNER
    assert "window.parent.postMessage({type:'${practiceReadyType}'},origin)" in RUNNER
    assert "/api/hr/hiring/requisitions" not in RUNNER
    assert "['REQUISITIONS', '/api/hr/headcount-requisitions']" in RUNNER
    assert "['CANDIDATES', '/api/hr/hiring/candidates?limit=50&offset=0']" in RUNNER
    assert "item?.tenant_id !== state.tenant_id" in RUNNER
    assert "state.actors.hr_manager.principal_id === state.actors.hr_director.principal_id" in RUNNER
    assert "window.parent.postMessage({type:'${practiceReadyType}'},origin)" in RUNNER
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
    assert "api.post(COMPANY,{})" in HQ
    assert "api.post(COMPANY+'/stop',{})" in HQ
    assert "api.get(COMPANY+'/session/'+practiceRole)" in HQ
    assert "practice.origin+'/__wilsy_hr_practice'" in HQ
    assert "frameRef.current.contentWindow.postMessage" in HQ
    assert "event.origin !== practice.origin" in HQ
    assert "event.source !== frameRef.current?.contentWindow" in HQ
    assert 'Production certified: No.' in HQ
    assert "const practiceDestination = managedPosPractice ? '/pos' : '/people/hiring';" in RUNNER
    assert "location.replace('${practiceDestination}');" in RUNNER
    assert "fullPage:false" in BROWSER


# ARTIFACT: tests/unit/test_engineering_hr_practice_company_contract.py
# VERSION: v1.5.0-RECOVERY-ERROR-AND-RETRY-CONTRACT
# AUTHORITY BOUNDARY: No business admission or release status.
# TENANT POSTURE: Synthetic UUID-scoped HR company.
# FAIL-CLOSED POSTURE: Missing source control fails the test.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
