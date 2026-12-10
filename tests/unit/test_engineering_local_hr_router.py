"""WILSY Founder Headquarters local HR runner access and source contract.
TITLE: EOS Engineering Founder HR Local Test HTTP Boundary
VERSION: v1.8.0-EXPIRED-ACTOR-RECOVERY-CERT
CHANGELOG: v1.8.0-EXPIRED-ACTOR-RECOVERY-CERT proves an expired worker bearer cannot block Owner-authorized recovery of the exact still-running synthetic company, while normal recovery remains token-current.
CHANGELOG: v1.7.0-OWNER-SESSION-RENEWAL-CERT verifies exact synthetic actor/tenant binding, transaction-scoped prior session and refresh revocation, replacement issuance, descriptor persistence, and cross-tenant denial.
AUTHORITY: Synthetic unit verification of the Founder Engineering local HTTP boundary.
EPITOME: Verify exact local Founder admission, synthetic role handoff, source drift denial and preserved test company custody.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_engineering_local_hr_router.py
COLLABORATION / OWNERSHIP: Engineering local test router and HQ managed practice.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic test fixtures only; no real credentials, applicant data or process execution.
TENANT BOUNDARY: Canonical Founder and separate disposable synthetic tenant fixtures.
AUTHORITY BOUNDARY: Tests never grant IAM, employment or deployment authority.
FINANCIAL AUTHORITY BOUNDARY: None.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.6.4-SOVEREIGN-TEST-CUSTODY completes sovereign test metadata and preserves the source-drift custody regression.
HISTORICAL CHANGELOG: v1.6.3-SOURCE-DRIFT-PRESERVATION verifies source drift denies new session admission without destroying the existing company; retains owner-only start, stop and session gates.
HISTORICAL CHANGELOG: v1.6.2-NOCACHE-SESSION-BOUNDARY proves canonical HR practice descriptor, exact source revision, immutable separate test roles, local Founder token access and release-denial semantics. No Docker or live Mongo invoked.
CHANGELOG: v1.6.2-NOCACHE-SESSION-BOUNDARY verifies every Founder-triggered test company browser passes the managed isolated port marker so it cannot claim a fixed EOS server.
CHANGELOG: v1.6.2-NOCACHE-SESSION-BOUNDARY verifies governed HQ test execution calls only the canonical disposable browser launcher, passes no live tenant or user data, retains isolated environment and independent source-revision readback.
CHANGELOG: v1.6.2-NOCACHE-SESSION-BOUNDARY asserts the only browser journey test allowed is the owned Docker-disposable HR company browser certificate and that it cannot claim complete hire-to-exit or production.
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
            return SimpleNamespace(returncode=0, stdout="a"*40+"\n", stderr="")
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


def test_practice_descriptor_requires_synthetic_roles_and_current_head(monkeypatch, tmp_path):
    revision = "a" * 40
    descriptor = tmp_path / "wilsy-hr-practice-test.json"
    actor = lambda name: {"access_token":name + "x" * 80, "principal_id":name + "-id"}
    descriptor.write_text(__import__("json").dumps({
        "schema":"WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1",
        "scope":"DISPOSABLE_HR_BUSINESS_ONLY",
        "origin":"http://127.0.0.1:58762",
        "tenant_id":"browser-tenant-test-uuid",
        "source_revision":revision,
        "actors":{"hr_manager":actor("hr_manager"),"hr_director":actor("hr_director")},
        "production_certified":False,
    }))
    fake_process = SimpleNamespace(poll=lambda:None)
    monkeypatch.setattr(api, "_practice_process", fake_process)
    monkeypatch.setattr(api, "_practice_descriptor", descriptor)
    monkeypatch.setattr(api, "_practice_revision", revision)
    monkeypatch.setattr(api, "_practice_started_at", api.time.monotonic())
    monkeypatch.setattr(
        api.subprocess, "run",
        lambda command, **kwargs: SimpleNamespace(returncode=0, stdout=revision+"\n"),
    )
    try:
        status, data = api._practice_details()
        assert status["status"] == "READY"
        assert status["production_certified"] is False
        assert status["roles"] == ["hr_manager", "hr_director"]
        assert data["tenant_id"].startswith("browser-tenant-")
        descriptor.write_text(descriptor.read_text().replace(
            "http://127.0.0.1:58762", "http://production.example"
        ))
        denied, evidence = api._practice_details()
        assert denied["status"] == "FAILED"
        assert evidence is None
    finally:
        monkeypatch.setattr(api, "_practice_process", None)
        monkeypatch.setattr(api, "_practice_descriptor", None)


def test_hr_practice_role_session_does_not_admit_unknown_role(monkeypatch):
    monkeypatch.setenv("WILSY_ENGINEERING_LOCAL_TESTS_ENABLED", "1")
    monkeypatch.setenv("ENV", "development")
    monkeypatch.setenv("WILSY_ENV", "development")
    with pytest.raises(HTTPException) as exc:
        api.read_hr_practice_session(
            "untrusted", _request(), SimpleNamespace(headers={}), _context()
        )
    assert exc.value.status_code == 404


def test_local_engineering_receipt_cannot_claim_production():
    job = {
        "id":"ENG-HR-EXAMPLE", "status":"PASSED", "suite":"HR",
        "source_revision":"a"*40, "results":[{"suite":"hiring-client","result":"PASSED"}],
    }
    evidence = api._public(job)
    assert evidence["production_certified"] is False
    assert evidence["source_revision"] == "a"*40



def test_source_drift_preserves_owned_practice_and_withholds_session(monkeypatch, tmp_path):
    descriptor = tmp_path / "wilsy-hr-practice-test.json"
    descriptor.write_text("{}")
    process = SimpleNamespace(poll=lambda: None)
    monkeypatch.setattr(api, "_practice_process", process)
    monkeypatch.setattr(api, "_practice_descriptor", descriptor)
    monkeypatch.setattr(api, "_practice_revision", "a" * 40)
    monkeypatch.setattr(api, "_practice_started_at", api.time.monotonic())
    monkeypatch.setattr(api.subprocess, "run", lambda *args, **kwargs:
                        SimpleNamespace(returncode=0, stdout="b" * 40 + "\\n"))
    def unexpected_thread(*args, **kwargs):
        pytest.fail("source drift must not schedule company destruction")
    monkeypatch.setattr(api.threading, "Thread", unexpected_thread)
    status, data = api._practice_details()
    assert status == {"status": "SOURCE_CHANGED", "source_revision": "a" * 40,
                      "production_certified": False}
    assert data is None
    assert api._practice_process is process
    assert descriptor.exists()
    monkeypatch.setattr(api, "_admit", lambda *args: None)
    with pytest.raises(HTTPException) as exc:
        api.renew_hr_practice_session("hr_manager", _request(),
                                       SimpleNamespace(headers={}), _context())
    assert exc.value.status_code == 409
    assert exc.value.detail == "ENGINEERING_HR_PRACTICE_NOT_READY"



def test_practice_session_read_renews_same_actor_under_owner_transaction(monkeypatch):
    from types import SimpleNamespace
    from tools.eos.kernel import db as kernel_db
    from tools.eos.saas.auth import auth_registry as auth_module

    tenant_id = "browser-tenant-" + "a" * 32
    actor = {"principal_id": "synthetic-hr-manager"}
    data = {"tenant_id": tenant_id, "actors": {"hr_manager": actor}}
    events = []

    class MongoSession:
        in_transaction = False
        def start_transaction(self): self.in_transaction = True; events.append("begin")
        def commit_transaction(self): self.in_transaction = False; events.append("commit")
        def abort_transaction(self): self.in_transaction = False; events.append("abort")
        def end_session(self): events.append("end")

    mongo_session = MongoSession()
    class Client:
        def start_session(self): return mongo_session

    user = SimpleNamespace(
        id=actor["principal_id"], tenantId=tenant_id,
        role="HR_MANAGER", mfaRegistered=True,
    )
    class Registry:
        def get_user_by_id(self, principal_id, *, session):
            assert principal_id == user.id and session is mongo_session
            events.append("identity-read")
            return user
        def revoke_sessions(self, tenant, principal, *, session):
            assert (tenant, principal, session) == (tenant_id, user.id, mongo_session)
            events.append("revoke-sessions")
        def revoke_refresh_tokens(self, tenant, principal, *, session):
            assert (tenant, principal, session) == (tenant_id, user.id, mongo_session)
            events.append("revoke-refresh")
        def create_session(self, admitted_user, *, session):
            assert admitted_user is user and session is mongo_session
            events.append("issue")
            return SimpleNamespace(token="renewed-actor-token-" + "x" * 64)

    monkeypatch.setattr(api, "_admit", lambda *args: None)
    monkeypatch.setattr(api, "_practice_details", lambda **kwargs: (
        {"status": "READY", "origin": "http://127.0.0.1:58762"}, data
    ))
    monkeypatch.setattr(kernel_db, "get_client", lambda: Client())
    monkeypatch.setattr(auth_module, "get_auth_registry", lambda _tenant: Registry())
    persisted = []
    monkeypatch.setattr(api, "_persist_practice_actor_token",
                        lambda payload, role, token: persisted.append((payload, role, token)))
    response = SimpleNamespace(headers={})
    result = api.renew_hr_practice_session(
        "hr_manager", _request(), response, _context(),
    )
    assert result["token"] == "renewed-actor-token-" + "x" * 64
    assert result["role"] == "hr_manager"
    assert result["production_certified"] is False
    assert response.headers["Cache-Control"] == "no-store"
    assert persisted == [(data, "hr_manager", result["token"])]
    assert events == [
        "begin", "identity-read", "revoke-sessions", "revoke-refresh",
        "issue", "commit", "end",
    ]


def test_practice_session_renewal_rejects_changed_actor_tenant(monkeypatch):
    from types import SimpleNamespace
    from tools.eos.kernel import db as kernel_db
    from tools.eos.saas.auth import auth_registry as auth_module

    session_events = []
    class MongoSession:
        in_transaction = False
        def start_transaction(self): self.in_transaction = True
        def abort_transaction(self): self.in_transaction = False; session_events.append("abort")
        def end_session(self): session_events.append("end")
    mongo_session = MongoSession()
    class Client:
        def start_session(self): return mongo_session
    class Registry:
        def get_user_by_id(self, _principal, *, session):
            return SimpleNamespace(
                id="synthetic-hr-manager", tenantId="browser-tenant-" + "b" * 32,
                role="HR_MANAGER", mfaRegistered=True,
            )
    data = {
        "tenant_id": "browser-tenant-" + "a" * 32,
        "actors": {"hr_manager": {"principal_id": "synthetic-hr-manager"}},
    }
    monkeypatch.setattr(api, "_admit", lambda *args: None)
    monkeypatch.setattr(api, "_practice_details", lambda **kwargs: (
        {"status": "READY", "origin": "http://127.0.0.1:58762"}, data
    ))
    monkeypatch.setattr(kernel_db, "get_client", lambda: Client())
    monkeypatch.setattr(auth_module, "get_auth_registry", lambda _tenant: Registry())
    with pytest.raises(HTTPException) as exc:
        api.renew_hr_practice_session("hr_manager", _request(),
                                       SimpleNamespace(headers={}), _context())
    assert exc.value.status_code == 403
    assert exc.value.detail == "ENGINEERING_HR_ACTOR_AUTHORITY_DENIED"
    assert session_events == ["abort", "end"]


def test_practice_actor_token_descriptor_is_atomically_replaced_for_exact_actor(monkeypatch, tmp_path):
    import json
    import stat

    tenant_id = "browser-tenant-" + "c" * 32
    revision = "d" * 40
    descriptor = tmp_path / "wilsy-hr-practice-existing.json"
    payload = {
        "schema": "WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1",
        "source_revision": revision,
        "tenant_id": tenant_id,
        "actors": {
            "hr_manager": {"principal_id": "manager-principal", "access_token": "old-manager-" + "a" * 70},
            "hr_director": {"principal_id": "director-principal", "access_token": "old-director-" + "b" * 70},
        },
    }
    descriptor.write_text(json.dumps(payload), encoding="utf-8")
    descriptor.chmod(0o600)
    monkeypatch.setattr(api.tempfile, "gettempdir", lambda: str(tmp_path))

    api._persist_practice_actor_token(
        payload, "hr_manager", "new-manager-session-" + "z" * 70,
    )

    persisted = json.loads(descriptor.read_text(encoding="utf-8"))
    assert persisted["actors"]["hr_manager"]["access_token"] == "new-manager-session-" + "z" * 70
    assert persisted["actors"]["hr_manager"]["principal_id"] == "manager-principal"
    assert persisted["actors"]["hr_director"] == payload["actors"]["hr_director"]
    assert stat.S_IMODE(descriptor.stat().st_mode) == 0o600
    assert list(tmp_path.glob("wilsy-hr-practice-*.json")) == [descriptor]
    assert not list(tmp_path.glob("wilsy-hr-practice-renew-*"))



def test_expired_actor_token_recovery_requires_exact_live_process_proof(monkeypatch, tmp_path):
    import json
    import sys
    from types import SimpleNamespace
    from urllib.error import HTTPError

    revision = "e" * 40
    descriptor = tmp_path / "wilsy-hr-practice-recover.json"
    origin = "http://127.0.0.1:65433"
    tenant_id = "browser-tenant-" + "f" * 32
    payload = {
        "schema": "WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1",
        "scope": "DISPOSABLE_HR_BUSINESS_ONLY",
        "production_certified": False,
        "source_revision": revision,
        "origin": origin,
        "tenant_id": tenant_id,
        "actors": {
            "hr_manager": {"principal_id": "manager-principal", "access_token": "expired-manager-" + "a" * 70},
            "hr_director": {"principal_id": "director-principal", "access_token": "expired-director-" + "b" * 70},
        },
    }
    descriptor.write_text(json.dumps(payload), encoding="utf-8")
    descriptor.chmod(0o600)
    env = {
        "WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE": str(descriptor),
        "WILSY_ENGINEERING_MANAGED_HR": "1",
        "WILSY_ENGINEERING_TEST_MODE": "isolated",
        "WILSY_ENV": "test",
        "WILSY_HR_APPLICANT_KMS_PROVIDER": "ISOLATED_AESGCM",
        "MONGODB_URI": "mongodb://127.0.0.1:27019/wilsy_l8_8m_r3_engineering_test",
    }
    class Process:
        def __init__(self, argv, pid): self._argv = argv; self.pid = pid
        def cmdline(self): return self._argv
        def environ(self): return env
    processes = [
        Process(["python", "-m", "uvicorn", "tools.eos.api.server:app", "--port", "55555"], 101),
        Process(["node", "vite", "--port", "65433"], 102),
    ]
    monkeypatch.setitem(sys.modules, "psutil", SimpleNamespace(process_iter=lambda: processes))
    monkeypatch.setattr(api.tempfile, "gettempdir", lambda: str(tmp_path))
    monkeypatch.setattr(api.subprocess, "run", lambda *args, **kwargs:
                        SimpleNamespace(returncode=0, stdout=revision + "\\n"))
    calls = []
    class Response:
        status = 200
        def __enter__(self): return self
        def __exit__(self, *args): return False
    def fake_urlopen(request, timeout=3):
        url = request.full_url if hasattr(request, "full_url") else request
        calls.append(url)
        if "/api/hr/hiring/profiles/readiness" in url:
            raise HTTPError(url, 401, "expired actor token", {}, None)
        return Response()
    monkeypatch.setattr(api, "urlopen", fake_urlopen)

    denied, absent = api._recover_running_hr_practice()
    assert denied["status"] == "STOPPED" and absent is None
    assert calls == ["http://127.0.0.1:55555/api/hr/hiring/profiles/readiness"]

    calls.clear()
    recovered, existing = api._recover_running_hr_practice(allow_expired_actor=True)
    assert recovered["status"] == "READY"
    assert recovered["reconnected"] is True
    assert existing["tenant_id"] == tenant_id
    assert calls == [origin + "/"]


# ARTIFACT: tests/unit/test_engineering_local_hr_router.py
# VERSION: v1.8.0-EXPIRED-ACTOR-RECOVERY-CERT
# AUTHORITY BOUNDARY: Static/fake context only; no production IAM grants.
# TENANT POSTURE: Synthetic exact tenant and owner fixtures only.
# FAIL-CLOSED POSTURE: Stale or missing authority and source evidence deny handoff.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
