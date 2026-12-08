"""WILSY Founder Headquarters local HR runner access and source contract.
TITLE: EOS Engineering Founder HR Local Test HTTP Boundary
VERSION: v1.1.0-ORIGIN-AND-FORWARD-DENIAL
CERTIFICATION / UPDATE DATE: 2026-12-08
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


def test_local_engineering_is_fixed_allowlist_and_readonly_scope():
    assert set(api._SUITES) == {
        "hiring-client", "interview-access", "interview-workflow",
        "interview-provider-blocked", "workforce-admission",
    }
    assert api._public(None) == {
        "status": "IDLE", "production_certified": False, "results": [],
    }


def test_local_engineering_receipt_cannot_claim_production():
    job = {
        "id":"ENG-HR-EXAMPLE", "status":"PASSED", "suite":"HR",
        "source_revision":"a"*40, "results":[{"suite":"hiring-client","result":"PASSED"}],
    }
    evidence = api._public(job)
    assert evidence["production_certified"] is False
    assert evidence["source_revision"] == "a"*40


# ARTIFACT: tests/unit/test_engineering_local_hr_router.py
# VERSION: v1.1.0-ORIGIN-AND-FORWARD-DENIAL
# AUTHORITY BOUNDARY: Static/fake context only; no production IAM grants.
# END OF WILSY OS SOVEREIGN ARTIFACT
