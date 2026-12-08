"""WILSY Founder Headquarters local HR runner access and source contract.
TITLE: EOS Engineering Founder HR Local Test HTTP Boundary
VERSION: v1.5.0-MANAGED-HR-PORT-ISOLATION-GATE
CERTIFICATION / UPDATE DATE: 2026-12-08
CHANGELOG: v1.5.0-MANAGED-HR-PORT-ISOLATION-GATE verifies every Founder-triggered test company browser passes the managed isolated port marker so it cannot claim a fixed EOS server.
CHANGELOG: v1.5.0-MANAGED-HR-PORT-ISOLATION-GATE verifies governed HQ test execution calls only the canonical disposable browser launcher, passes no live tenant or user data, retains isolated environment and independent source-revision readback.
CHANGELOG: v1.5.0-MANAGED-HR-PORT-ISOLATION-GATE asserts the only browser journey test allowed is the owned Docker-disposable HR company browser certificate and that it cannot claim complete hire-to-exit or production.
Never executes real business or test commands in this unit certificate.
"""
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from tools.eos.api import engineering_local_test_router as api
from tools.eos.auth.workspace_bootstrap_projection import WILSY_COMPANY_TENANT_ID


def _request(host="127.0.0.1", origin="http://localhost:5173", forwarded=""):
    return SimpleNamespace(
        client=SimpleNamespace(host=host),
        headers={"origin":origin, "x-forwarded-for":forwarded},
    )


def _context(tenant=WILSY_COMPANY_TENANT_ID, roles=("tenant_owner",)):
    return SimpleNamespace(
        tenant_id=tenant, identity=SimpleNamespace(roles=roles),
    )


def test_local_engineering_denies_production_and_missing_opt_in(monkeypatch):
    monkeypatch.delenv("WILSY_ENGINEERING_LOCAL_TESTS_ENABLED", raising=False)
    monkeypatch.setenv("ENV", "development")
    monkeypatch.setenv("WILSY_ENV", "development")
    with pytest.raises(HTTPException) as exc:
        api._admit(_request(), _context())
    assert exc.value.status_code == 404

    monkeypatch.setenv("WILSY_ENGINEERING_LOCAL_TESTS_ENABLED", "1")
    monkeypatch.setenv("ENV", "production")
    with pytest.raises(HTTPException) as exc:
        api._admit(_request(), _context())
    assert exc.value.status_code == 404


def test_local_engineering_denies_remote_other_tenant_and_nonowner(monkeypatch):
    monkeypatch.setenv("WILSY_ENGINEERING_LOCAL_TESTS_ENABLED", "1")
    monkeypatch.setenv("ENV", "development")
    monkeypatch.setenv("WILSY_ENV", "development")
    for request, context in (
        (_request("10.20.30.40"), _context()),
        (_request(), _context(tenant="TENANT-UNRELATED")),
        (_request(), _context(roles=("hr_manager",))),
    ):
        with pytest.raises(HTTPException) as exc:
            api._admit(request, context)
        assert exc.value.status_code == 403


def test_local_engineering_denies_remote_origin_and_forwarded_requests(monkeypatch):
    monkeypatch.setenv("WILSY_ENGINEERING_LOCAL_TESTS_ENABLED", "1")
    monkeypatch.setenv("ENV", "development")
    monkeypatch.setenv("WILSY_ENV", "development")
    for request in (
        _request(origin="https://hostile.example"),
        _request(origin="http://other-device.local:5173"),
        _request(forwarded="10.1.2.3"),
    ):
        with pytest.raises(HTTPException) as exc:
            api._admit(request, _context())
        assert exc.value.status_code == 403


def test_wilsy_canonical_tenant_owner_with_local_opt_in_is_admitted(monkeypatch):
    monkeypatch.setenv("WILSY_ENGINEERING_LOCAL_TESTS_ENABLED", "1")
    monkeypatch.setenv("ENV", "development")
    monkeypatch.setenv("WILSY_ENV", "development")
    assert api._admit(_request(), _context(roles=("tenant_owner",))) is None


def test_local_engineering_is_fixed_allowlist_and_readonly_scope():
    assert set(api._SUITES) == {
        "hiring-client", "interview-access", "interview-workflow",
        "interview-provider-blocked", "workforce-admission",
        "hr-test-business-browser",
    }
    assert api._public(None) == {
        "status": "IDLE", "production_certified": False, "results": [],
    }


def test_hr_practice_run_uses_exact_disposable_browser_and_source_checks(monkeypatch):
    calls = []
    expected_id = "ENG-HR-EXAMPLE"
    api._job = {
        "id":expected_id, "status":"RUNNING", "suite":"HR",
        "source_revision":"a"*40, "results":[],
    }
    def pretend_run(argv, **kwargs):
        calls.append((list(argv), kwargs))
        if argv[:3] == ["git", "rev-parse", "HEAD"]:
            return SimpleNamespace(returncode=0, stdout="a"*40+"\\n", stderr="")
        if argv[0] == "bash":
            assert argv == [
                "bash",
                str(api._ROOT / "tools/eos/engineering/run_isolated_browser_verification.sh"),
            ]
            assert kwargs["env"]["WILSY_ENGINEERING_TEST_MODE"] == "isolated"
            assert kwargs["env"]["ENV"] == "test"
            assert kwargs["env"]["WILSY_ENV"] == "test"
            assert kwargs["env"]["WILSY_ENGINEERING_MANAGED_HR"] == "1"
            return SimpleNamespace(
                returncode=0,
                stdout="[BROWSER-CERT-DURABLE] scope=engineering status=verified\\n",
                stderr="",
            )
        return SimpleNamespace(returncode=0,stdout=(
            '{"result":"PASSED","production_certified":false,'
            '"evidence_sha3_512":"'+"a"*128+'"}'
        ),stderr="")
    monkeypatch.setattr(api.subprocess, "run", pretend_run)
    try:
        api._execute(expected_id, list(api._SUITES))
        assert api._job["status"] == "PASSED"
        assert len(api._job["results"]) == len(api._SUITES)
        assert api._job["results"][-1]["scope"] == "ISOLATED_HR_BROWSER_ROUTE_SMOKE_ONLY"
        assert sum(argv[0] == "bash" for argv, _ in calls) == 1
        assert all(
            "WILSYTENANT" not in str(argv)
            for argv, _ in calls
        )
    finally:
        api._job = None


def test_local_engineering_receipt_cannot_claim_production():
    job = {
        "id":"ENG-HR-EXAMPLE", "status":"PASSED", "suite":"HR",
        "source_revision":"a"*40, "results":[{"suite":"hiring-client","result":"PASSED"}],
    }
    evidence = api._public(job)
    assert evidence["production_certified"] is False
    assert evidence["source_revision"] == "a"*40


# ARTIFACT: tests/unit/test_engineering_local_hr_router.py
# VERSION: v1.5.0-MANAGED-HR-PORT-ISOLATION-GATE
# AUTHORITY BOUNDARY: Static/fake context only; no production IAM grants.
# END OF WILSY OS SOVEREIGN ARTIFACT
