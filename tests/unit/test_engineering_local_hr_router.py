"""WILSY Founder Headquarters local HR runner access and source contract.
TITLE: EOS Engineering Founder HR Local Test HTTP Boundary
VERSION: v1.15.0-RECOVERY-PROPOSAL-REPLAY-CONTRACT
AUTHORITY: Local unit tests only.
EPITOME: Verify the fixed runner allowlist, diagnostic projection and local admission.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_engineering_local_hr_router.py
COLLABORATION / OWNERSHIP: EOS Engineering verification.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic contexts and mocked subprocesses only.
TENANT BOUNDARY: No real tenant or cross-tenant operation.
AUTHORITY BOUNDARY: Tests grant no execution authority.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
CERTIFICATION / UPDATE DATE: 2026-12-16
CHANGELOG: v1.13.0-CLEAN-PRACTICE-SOURCE-CERT rejects dirty practice startup and revokes existing descriptor readiness on same-HEAD tracked edits without deleting business data.
CHANGELOG: v1.14.0-OFFLINE-RECOVERY-CONTRACT verifies failed/stopped recovery admission, empty-body proposal reads and conservative transaction-outcome key custody.
CHANGELOG: v1.15.0-RECOVERY-PROPOSAL-REPLAY-CONTRACT verifies custody proposal replay ignores only observation time and still rejects changed source bindings.
HISTORICAL CHANGELOG: v1.12.0-PLATFORM-GIT-CERT verifies canonical origin, local-only admission, public repository identity and exact-head run evidence.
HISTORICAL CHANGELOG: v1.11.0-LOCAL-VERIFICATION-RECEIPTS tests independent local history readback and non-overwrite custody.
HISTORICAL CHANGELOG: v1.10.0-PLATFORM-VERIFICATION-CATALOGUE verifies canonical suite discovery, infrastructure opt-in, and denial of nonplatform callers.
HISTORICAL CHANGELOG: v1.9.0-VERIFIED-PRACTICE-PROFILES rejects arbitrary profiles and active-profile switching before subprocess invocation.
HISTORICAL CHANGELOG: v1.8.0-SELECTIVE-HR-VERIFICATION tests single-suite selection and unknown-suite denial.
CHANGELOG: v1.12.0-PLATFORM-GIT-CERT checks fixed diagnostic projection and primary phase preservation.
CHANGELOG: v1.12.0-PLATFORM-GIT-CERT proves canonical HR practice descriptor, exact source revision, immutable separate test roles, local Founder token access and release-denial semantics. No Docker or live Mongo invoked.
CHANGELOG: v1.12.0-PLATFORM-GIT-CERT verifies every Founder-triggered test company browser passes the managed isolated port marker so it cannot claim a fixed EOS server.
CHANGELOG: v1.12.0-PLATFORM-GIT-CERT verifies governed HQ test execution calls only the canonical disposable browser launcher, passes no live tenant or user data, retains isolated environment and independent source-revision readback.
CHANGELOG: v1.12.0-PLATFORM-GIT-CERT asserts the only browser journey test allowed is the owned Docker-disposable HR company browser certificate and that it cannot claim complete hire-to-exit or production.
Never executes real business or test commands in this unit certificate.
"""
from types import SimpleNamespace
import json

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


def test_empty_json_recovery_body_is_a_proposal_read(monkeypatch):
    monkeypatch.setenv("WILSY_ENGINEERING_LOCAL_TESTS_ENABLED", "1")
    monkeypatch.setenv("ENV", "development")
    monkeypatch.setenv("WILSY_ENV", "development")
    proposal = {"status": "ORIGINAL_CUSTODY_UNAVAILABLE", "production_certified": False,
                "original": {"candidate_id": "CND-EXAMPLE"}}
    monkeypatch.setattr(api, "_prepare_applicant_profile_recovery_proposal", lambda: proposal)
    monkeypatch.setattr(api, "_execute_applicant_profile_recovery",
                        lambda *_args: pytest.fail("empty JSON must not execute approval"))
    assert api.prepare_applicant_profile_recovery(_request(), {}, _context()) == proposal


def test_recovery_manifest_replay_ignores_only_observation_timestamp(tmp_path):
    path = tmp_path / "applicant-profile-recovery.json"
    path.parent.chmod(0o700)
    path.write_text(json.dumps({"tenant_id":"browser-tenant-"+"a"*32,
        "candidate_id":"CND-"+"A"*32,"recorded_at":"2026-12-15T00:00:00+00:00"}),encoding="utf-8")
    path.chmod(0o600)
    retry = {"tenant_id":"browser-tenant-"+"a"*32,
        "candidate_id":"CND-"+"A"*32,"recorded_at":"2026-12-16T00:00:00+00:00"}
    api._write_applicant_recovery_manifest(path,retry)
    assert json.loads(path.read_text(encoding="utf-8"))["recorded_at"] == "2026-12-15T00:00:00+00:00"
    retry["candidate_id"] = "CND-"+"B"*32
    with pytest.raises(HTTPException) as exc:
        api._write_applicant_recovery_manifest(path,retry)
    assert exc.value.detail == "ENGINEERING_HR_RECOVERY_PROPOSAL_CONFLICT"


def test_offline_recovery_descriptor_requires_owner_private_restored_binding(monkeypatch, tmp_path):
    directory = tmp_path / ".wilsy-restored-hr-practice"
    directory.mkdir(mode=0o700)
    state = {
        "state_version": "v1",
        "tenant_id": "browser-tenant-" + "a" * 32,
        "database_name": api._RESTORED_PRACTICE_DATABASE,
        "actors": {
            "hr_manager": {"business_role": "tenant_hr_manager", "principal_id": "manager"},
            "hr_director": {"business_role": "tenant_hr_director", "principal_id": "director"},
        },
    }
    (directory / "state.json").write_text(json.dumps(state), encoding="utf-8")
    (directory / "state.json").chmod(0o600)
    monkeypatch.setattr(api.Path, "home", staticmethod(lambda: tmp_path))
    monkeypatch.setattr(api, "_practice_profile", "restored")
    descriptor = api._read_offline_restored_recovery_descriptor()
    assert descriptor["database_name"] == api._RESTORED_PRACTICE_DATABASE
    assert descriptor["tenant_id"] == state["tenant_id"]
    assert descriptor["source"] == "OWNER_PRIVATE_RESTORED_STATE"


def test_git_observation_rejects_noncanonical_origin(monkeypatch):
    monkeypatch.setattr(api, "_git_observe", lambda *args: "https://untrusted.example/repo")
    with pytest.raises(HTTPException, match="ENGINEERING_GIT_CANONICAL_ORIGIN_REQUIRED"):
        api._local_git_observation()


def test_git_local_observation_is_read_only_and_reports_tracked_changes(monkeypatch):
    calls=[]
    def git(*args):
        calls.append(args)
        return {("remote","get-url","origin"):"git@github.com:Mawilis/legal-doc-system.git",
                ("rev-parse","HEAD"):"a"*40,("rev-parse","--abbrev-ref","HEAD"):"eos/test",
                ("status","--porcelain","--untracked-files=no"):" M private-path"}[args]
    monkeypatch.setattr(api,"_git_observe",git)
    result=api._local_git_observation()
    assert result=={"head_sha":"a"*40,"branch":"eos/test","tracked_clean":False}
    assert all(args[0] in {"remote","rev-parse","status"} for args in calls)


def test_public_git_source_requires_exact_repository_and_head(monkeypatch):
    local={"head_sha":"a"*40,"branch":"eos/test","tracked_clean":True}
    repo={"id":api._GIT_REPOSITORY_ID,"full_name":api._GIT_REPOSITORY,"private":False}
    run={"id":12,"name":"CI","head_sha":"a"*40,"repository":{"id":api._GIT_REPOSITORY_ID},
         "status":"completed","conclusion":"success"}
    def read(client,suffix,params=None):
        return repo if not suffix else [{"sha":"a"*40}] if suffix=="/commits" else {"workflow_runs":[run]}
    monkeypatch.setattr(api,"_public_github_json",read)
    assert api._public_github_observation(local)["runs"][0]["id"]==12
    run["head_sha"]="b"*40
    assert api._public_github_observation(local)["state"]=="UNAVAILABLE"
    repo["private"]=True
    assert api._public_github_observation(local)["state"]=="UNAVAILABLE"


def test_git_endpoint_denies_nonplatform_tenant_before_source(monkeypatch):
    monkeypatch.setenv("WILSY_ENGINEERING_LOCAL_TESTS_ENABLED","1")
    monkeypatch.setenv("ENV","development")
    monkeypatch.setenv("WILSY_ENV","development")
    monkeypatch.setattr(api,"_local_git_observation",lambda:pytest.fail("source must not be read"))
    with pytest.raises(HTTPException) as exc:
        api.read_platform_git(_request(),SimpleNamespace(headers={}),_context(tenant="OTHER"))
    assert exc.value.status_code==403


def test_practice_profiles_reject_unknown_and_active_switch(monkeypatch):
    monkeypatch.setenv("WILSY_ENGINEERING_LOCAL_TESTS_ENABLED", "1")
    monkeypatch.setenv("ENV", "development")
    monkeypatch.setenv("WILSY_ENV", "development")
    with pytest.raises(HTTPException) as exc:
        api.start_hr_practice_company(_request(), _context(), profile="untrusted")
    assert exc.value.status_code == 422
    monkeypatch.setattr(api, "_practice_profile", "restored")
    monkeypatch.setattr(api, "_practice_process", SimpleNamespace(poll=lambda: None))
    with pytest.raises(HTTPException) as exc:
        api.start_hr_practice_company(_request(), _context(), profile="durable")
    assert exc.value.status_code == 409


def test_platform_receipts_persist_without_overwrite(monkeypatch, tmp_path):
    monkeypatch.setattr(api, "_history_directory", lambda: tmp_path)
    job = {"id": "ENG-PLATFORM-" + "a"*32, "status": "PASSED", "suite": "pos-operations",
           "source_revision": "b"*40, "results": [{"suite": "pos-operations", "result": "PASSED"}],
           "duration_ms": 120, "evidence_custody": "PERSISTED"}
    api._persist_verification_receipt(job)
    state, history = api._read_verification_history()
    assert state == "AVAILABLE"
    assert history == [{"id": job["id"], "status": "PASSED", "source_revision": "b"*40,
                        "passed": 1, "failed": 0, "duration_ms": 120}]
    with pytest.raises(FileExistsError):
        api._persist_verification_receipt(job)
    (tmp_path / (job["id"] + ".json")).chmod(0o644)
    assert api._read_verification_history() == ("UNAVAILABLE", [])


def test_platform_catalogue_tracks_registered_source_suites(monkeypatch):
    catalogue = api._platform_catalog()
    assert {item["id"] for item in catalogue} == set(api.lab.SUITES) | set(api.lab.CLIENT_SUITES) | {"hr-test-business-browser"}
    assert {"projects-delivery", "pos-operations", "ai-tool-governance", "billing-boundaries", "security-response"} <= set(api._select_platform_suites(None))
    assert "interview-mongo" not in api._select_platform_suites(None)
    assert "hr-test-business-browser" not in api._select_platform_suites(None)
    assert api._select_platform_suites("interview-mongo") == ["interview-mongo"]
    monkeypatch.setitem(api.lab.SUITES, "future-component", ("tests/unit/test_future.py",))
    assert "future-component" in api._select_platform_suites(None)
    with pytest.raises(HTTPException) as exc:
        api._select_platform_suites("untrusted-command")
    assert exc.value.status_code == 422


def test_platform_catalogue_denies_nonplatform_tenant(monkeypatch):
    monkeypatch.setenv("WILSY_ENGINEERING_LOCAL_TESTS_ENABLED", "1")
    monkeypatch.setenv("ENV", "development")
    monkeypatch.setenv("WILSY_ENV", "development")
    with pytest.raises(HTTPException) as exc:
        api.read_platform_verification(_request(), _context(tenant="TENANT-OTHER"))
    assert exc.value.status_code == 403


def test_selective_suite_is_exact_allowlist():
    assert api._select_hr_suites(None) == list(api._SUITES)
    assert api._select_hr_suites("interview-workflow") == ["interview-workflow"]
    for value in ("", "INTERVIEW-WORKFLOW", "../interview-workflow", "interview-workflow; whoami"):
        with pytest.raises(HTTPException) as exc:
            api._select_hr_suites(value)
        assert exc.value.status_code == 422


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
    monkeypatch.setattr(api, "_source_revision", lambda: (revision, True))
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


def test_practice_start_denies_dirty_source_before_launch(monkeypatch):
    """Same HEAD with uncommitted source is not a verified practice revision."""
    monkeypatch.setenv("WILSY_ENGINEERING_LOCAL_TESTS_ENABLED", "1")
    monkeypatch.setenv("ENV", "development")
    monkeypatch.setenv("WILSY_ENV", "development")
    monkeypatch.setattr(api, "_practice_process", None)
    monkeypatch.setattr(api, "_practice_descriptor", None)
    monkeypatch.setattr(api, "_practice_stopping", False)
    monkeypatch.setattr(api, "_source_revision", lambda: ("a" * 40, False))
    monkeypatch.setattr(api.subprocess, "Popen", lambda *_a, **_k: pytest.fail("dirty source must not launch"))
    with pytest.raises(HTTPException) as caught:
        api.start_hr_practice_company(_request(), _context())
    assert caught.value.status_code == 409
    assert caught.value.detail == "ENGINEERING_SOURCE_TRACKED_CHANGES"


def test_practice_same_head_edit_withdraws_descriptor_without_exposing_tokens(monkeypatch, tmp_path):
    """A retained descriptor cannot override current source integrity."""
    descriptor=tmp_path / "practice.json"
    descriptor.write_text("{}")
    process=SimpleNamespace(poll=lambda:None)
    monkeypatch.setattr(api, "_practice_process", process)
    monkeypatch.setattr(api, "_practice_descriptor", descriptor)
    monkeypatch.setattr(api, "_practice_revision", "a" * 40)
    monkeypatch.setattr(api, "_practice_started_at", api.time.monotonic())
    monkeypatch.setattr(api, "_source_revision", lambda: ("a" * 40, False))
    scheduled=[]
    monkeypatch.setattr(api.threading, "Thread",lambda **kwargs:SimpleNamespace(start=lambda:scheduled.append(kwargs)))
    status, data=api._practice_details()
    assert status == {"status":"SOURCE_CHANGED", "production_certified":False}
    assert data is None and scheduled[0]["args"] == (process,)
    assert descriptor.is_file()


def test_practice_diagnostics_allowlist_and_preserves_primary_phase(tmp_path):
    logfile = tmp_path / "runner.log"
    logfile.write_text(
        '[BROWSER-CERT-PHASE] phase=seed_attempt subphase=uuid_scoped_synthetic_fixture\n'
        '[BROWSER-CERT-PRIMARY-FAILURE] {"phase":"seed_attempt","subphase":"uuid_scoped_synthetic_fixture","original_exception":{"message":"ENGINEERING_RESTORED_ACTOR_UNAVAILABLE:hr_director"},"message":"secret-token"}\n'
        '[BROWSER-CERT-PHASE] phase=owned_process_shutdown subphase=runner_spawned_children_only\n'
    )
    assert api._practice_diagnostics(logfile) == {
        "phase": "IDENTITY", "failure_code": "HR_RESTORED_DIRECTOR_UNAVAILABLE",
    }
    logfile.write_text("ENGINEERING_DENIED: Durable HR Mongo must be running\n")
    assert api._practice_diagnostics(logfile) == {"failure_code": "HR_STORAGE_STOPPED"}
    logfile.write_text("arbitrary confidential log content\n")
    assert api._practice_diagnostics(logfile) == {}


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


# ARTIFACT: tests/unit/test_engineering_local_hr_router.py
# VERSION: v1.15.0-RECOVERY-PROPOSAL-REPLAY-CONTRACT
# AUTHORITY BOUNDARY: Static/fake context only; no production IAM grants.
# TENANT POSTURE: Mocked synthetic identities only.
# FAIL-CLOSED POSTURE: Unknown suites cannot execute.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
