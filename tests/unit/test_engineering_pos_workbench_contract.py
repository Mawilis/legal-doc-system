"""
WILSY Headquarters POS Engineering workbench source contract.

The POS daily operations view is an authenticated tenant projection; it must
not be described as a disposable practice company. Its separate verification
panel can execute only the fixed POS source suite through the local EOS
platform verification endpoint.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HQ = (ROOT / "client/src/components/workspaces/WilsyHeadquartersWorkspace.jsx").read_text()
PANEL = (ROOT / "client/src/components/engineering/FounderPOSEngineeringVerification.jsx").read_text()
RUNNER = (ROOT / "tools/eos/engineering/isolated_verification_runner.py").read_text()


def test_headquarters_pos_view_contains_daily_workspace_and_separate_source_verification():
    assert "FounderPOSEngineeringVerification" in HQ
    assert "POSWorkspace" in HQ
    assert "POS · daily source tests" in HQ
    assert "['pos-tests','POS source tests']" in HQ
    assert 'id="engineering-area-pos-tests"' in HQ
    assert "Dedicated POS verification area, separate from the HR practice company" in HQ
    assert "current tenant scope" in HQ
    assert "dedicated disposable POS practice-company lifecycle is not yet available" in HQ
    practice_mount = HQ.index('id="engineering-area-local"')
    pos_tests_mount = HQ.index('id="engineering-area-pos-tests"')
    pos_operations_mount = HQ.index('id="engineering-area-pos"')
    assert practice_mount < pos_tests_mount < pos_operations_mount
    assert "POS source checks are not a disposable POS practice company" in HQ


def test_canonical_platform_owner_capacity_can_reach_pos_engineering_navigation_without_granting_api_authority():
    assert "isWilsyPlatformTenant(workTenantId)" in HQ
    assert "['tenant_owner', 'owner'].includes(String(operatingCapacity || '').trim().toLowerCase())" in HQ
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
    assert "subprocess" not in PANEL.lower()
    assert "production certification: No" in PANEL
