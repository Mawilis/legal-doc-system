"""TITLE: WILSY POS Engineering Workbench Source Contract.
VERSION: v1.2.0-HQ-POS-OPERATIONS-AND-VERIFICATION
AUTHORITY: Static source contract for local Engineering practice wiring.
EPITOME: Certifies isolated retail operations practice company lifecycle and fixed source-verification surface.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_engineering_pos_workbench_contract.py
COLLABORATION / OWNERSHIP: WILSY OS Engineering, Python EOS and POS workspace owners.
CERTIFICATION / UPDATE DATE: 2026-12-23.
CHANGELOG: v1.0.0-RETAIL-OPERATIONS-PRACTICE-CONTRACT certifies product-wide POS practice-company wiring and source-owned synthetic verification without live tenant access.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Repository source assertions only; no credentials or tenant records.
TENANT BOUNDARY: Disposable POS practice tenant; live tenant POS data is excluded.
AUTHORITY BOUNDARY: Static wiring contract only; no business or production authority.
FINANCIAL AUTHORITY BOUNDARY: No financial execution or settlement; Kennel EOS exclusively.
"""
"""
WILSY Headquarters POS Engineering workbench source contract.

The authenticated POS operations view is restored as its own Engineering area.
Synthetic testing remains in the separate disposable practice company. Source
verification is a fixed allowlisted suite and does not mutate business records.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HQ = (ROOT / "client/src/components/workspaces/WilsyHeadquartersWorkspace.jsx").read_text()
PANEL = (ROOT / "client/src/components/engineering/FounderPOSEngineeringVerification.jsx").read_text()
RUNNER = (ROOT / "tools/eos/engineering/isolated_verification_runner.py").read_text()
POS_ROUTER = (ROOT / "tools/eos/api/engineering_pos_practice_router.py").read_text()
POS_LAUNCHER = (ROOT / "tools/eos/engineering/run_isolated_pos_practice.sh").read_text()
POS_BROWSER_RUNNER = (ROOT / "tests/e2e/run-browser-cert.mjs").read_text()
POS_PRACTICE_UI = (ROOT / "client/src/components/engineering/FounderPOSPracticeEnvironment.jsx").read_text()
SERVER = (ROOT / "tools/eos/api/server.py").read_text()
LOCAL_ROUTER = (ROOT / "tools/eos/api/engineering_local_test_router.py").read_text()


def test_headquarters_pos_view_contains_daily_workspace_and_separate_source_verification():
    assert "FounderPOSEngineeringVerification" in POS_PRACTICE_UI
    assert "import POSWorkspace from '../pos/POSWorkspace.jsx';" in HQ
    assert "<POSWorkspace />" in HQ
    assert "POS operations workbench" in HQ
    assert "current tenant scope" in HQ
    assert "Use only an approved non-production test location." in HQ
    assert "POS practice company in Practice environments" in HQ
    assert "dedicated disposable POS practice-company lifecycle is not yet available" not in HQ
    practice_mount = HQ.index('id="engineering-area-local"')
    assert "FounderPOSPracticeEnvironment" in HQ
    assert "engineeringView==='practice'&&engineeringMounted('local')" in HQ
    practice_ui_mount = HQ.index("{engineeringView==='practice'&&engineeringMounted('local')&&<FounderPOSPracticeEnvironment")
    hr_console_mount = HQ.index("{engineeringView==='practice'&&engineeringMounted('local')&&<FounderHrEngineeringTests")
    assert practice_ui_mount < hr_console_mount


def test_canonical_platform_owner_capacity_can_reach_pos_engineering_navigation_without_granting_api_authority():
    assert "isWilsyPlatformTenant(workTenantId)" in HQ
    assert "['tenant_owner','owner'].includes(String(operatingCapacity || '').trim().toLowerCase())" in HQ
    # The source endpoint independently enforces local Founder IAM; navigation is not authority.
    assert "EOS denied local Founder verification authority." in PANEL

def test_pos_verification_is_fixed_allowlisted_and_never_claims_production_certification():
    assert "SUITE = 'pos-operations'" in PANEL
    assert "LOCAL_PLATFORM_SYNTHETIC_TESTS_ONLY" in PANEL
    assert "production_certified !== false" in PANEL
    assert "ROOT + '?suite=' + SUITE" in PANEL
    assert "pos-operations" in RUNNER
    assert "tests/unit/test_pos_workspace_service.py" in RUNNER
    assert "tests/unit/test_pos_workspace_router.py" in RUNNER
    assert "tests/unit/test_engineering_pos_workbench_contract.py" in RUNNER
    assert "subprocess" not in PANEL.lower()
    assert "production certification: No" in PANEL
    assert '@router.get("/verification")' in LOCAL_ROUTER
    assert '@router.post("/verification")' in LOCAL_ROUTER
    assert '_PLATFORM_READ = RequireTenantAuthorization("project:read", "project_list")' in LOCAL_ROUTER
    assert 'suite != "pos-operations"' in LOCAL_ROUTER



def test_pos_practice_company_is_separate_and_owner_gated():
    assert 'prefix="/engineering/local-tests/pos-company"' in POS_ROUTER
    assert 'Depends(_PLATFORM_READ)' in POS_ROUTER
    assert '_admit(request, context)' in POS_ROUTER
    assert 'WILSY-ENGINEERING-ISOLATED-POS-PRACTICE/V1' in POS_ROUTER
    assert 'DISPOSABLE_POS_BUSINESS_ONLY' in POS_ROUTER
    assert 'tenant_pos_operator' in POS_ROUTER
    assert 'source_revision' in POS_ROUTER
    assert 'production_certified": False' in POS_ROUTER
    assert 'run_isolated_pos_practice.sh' in POS_ROUTER
    assert 'WILSY_ENGINEERING_MANAGED_POS="1"' in POS_ROUTER
    assert 'AWS_SHARED_CREDENTIALS_FILE=os.devnull' in POS_ROUTER
    assert '@router.get("/session/{role}")' in POS_ROUTER
    assert 'role not in {"tenant_owner", "pos_operator"}' in POS_ROUTER
    assert '"roles": ["tenant_owner", "pos_operator"]' in POS_ROUTER
    assert '@router.post("/stop")' in POS_ROUTER


def test_pos_practice_runtime_uses_only_its_owned_disposable_mongo_and_existing_pos_browser_cert():
    assert 'WILSY_ENGINEERING_MANAGED_POS' in POS_LAUNCHER
    assert 'docker compose -p "$project" -f "$compose" down --remove-orphans' in POS_LAUNCHER
    assert '127[.]0[.]0[.]1:([0-9]{4,5})' in POS_LAUNCHER
    assert 'tests/e2e/pos-workspace.browser.spec.js' in POS_LAUNCHER
    assert 'managedPosPractice' in POS_BROWSER_RUNNER
    assert 'WILSY-ENGINEERING-ISOLATED-POS-PRACTICE/V1' in POS_BROWSER_RUNNER
    assert "state.actors?.[key]" in POS_BROWSER_RUNNER
    assert "['pos_operator']" in POS_BROWSER_RUNNER
    assert "location.replace('${practiceDestination}')" in POS_BROWSER_RUNNER
    assert "practiceDestination = managedPosPractice ? '/pos'" in POS_BROWSER_RUNNER
    assert "managed_fixture=retained-until-owned-runtime-stop" in POS_BROWSER_RUNNER


def test_pos_practice_ui_hands_off_only_eos_verified_synthetic_operator_session():
    assert "ROOT = '/engineering/local-tests/pos-company'" in POS_PRACTICE_UI
    assert "WILSY_POS_PRACTICE_READY" in POS_PRACTICE_UI
    assert "WILSY_POS_PRACTICE_SESSION" in POS_PRACTICE_UI
    assert "event.source !== frame?.contentWindow" in POS_PRACTICE_UI
    assert "event.origin !== practice.origin" in POS_PRACTICE_UI
    assert "api.get(ROOT + '/session/' + selectedRole" in POS_PRACTICE_UI
    assert "Business owner" in POS_PRACTICE_UI
    assert "POS operator" in POS_PRACTICE_UI
    assert "POS operator / cashier" not in POS_PRACTICE_UI
    assert "POS retail-operations browser certification" in POS_PRACTICE_UI
    assert "FounderPOSEngineeringVerification" in POS_PRACTICE_UI
    assert "practice.origin + '/__wilsy_pos_practice'" in POS_PRACTICE_UI
    assert "Production certification: No." in POS_PRACTICE_UI



def test_pos_practice_router_is_mounted_only_in_local_development():
    assert "from .engineering_pos_practice_router import router as engineering_pos_practice_router" in SERVER
    assert "app.include_router(engineering_pos_practice_router, prefix=\"/api\")" in SERVER
    mount = SERVER.index("app.include_router(engineering_pos_practice_router, prefix=\"/api\")")
    guard = SERVER.rfind('WILSY_ENGINEERING_LOCAL_TESTS_ENABLED', 0, mount)
    assert guard >= 0
    assert 'in {"development", "test"}' in SERVER[guard:mount]

# ARTIFACT: tests/unit/test_engineering_pos_workbench_contract.py
# VERSION: v1.2.0-HQ-POS-OPERATIONS-AND-VERIFICATION
# AUTHORITY BOUNDARY: Source contract only; no runtime or business authority.
# TENANT POSTURE: Synthetic practice tenant only.
# FAIL-CLOSED POSTURE: Production and live-tenant paths remain excluded.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
