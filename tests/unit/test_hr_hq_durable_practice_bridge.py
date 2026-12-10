"""
TITLE: WILSY HQ Durable HR Bridge Boundary Certificate
VERSION: v1.4.0-CHILD-DATABASE-SESSION-RENEWAL-CERT
CHANGELOG: v1.4.0-CHILD-DATABASE-SESSION-RENEWAL-CERT proves Owner reauthentication, child process/environment binding, explicit POST renewal, read-only GET and atomic descriptor replacement.
CHANGELOG: v1.3.0-CANONICAL-SESSION-RENEWAL-CERT proves the durable bridge calls canonical EOS session renewal after Founder reauthentication and never returns the stale descriptor bearer.
AUTHORITY: Synthetic HTTP boundary and source custody verification only.
EPITOME: Exercise bridge instance admission, canonical Owner forwarding,
         protected descriptor validation and deny-by-default role handoff.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr_hq_durable_practice_bridge.py
COLLABORATION / OWNERSHIP: HQ Engineering local durable practice bridge.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.2.0-OWNER-REAUTH-READBACK-CERT proves an expired Founder credential denies readback without mutating the retained company and a newly authorized credential reads the same company.
HISTORICAL CHANGELOG: v1.1.0-SCREENING-ENTRY-DESCRIPTOR-CERT rejects a ready descriptor without exact verified Screening entry, application bytes and protected identity; retains canonical owner boundary tests.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic tokens and mocked canonical HTTP only.
TENANT BOUNDARY: Exact isolated fixture and canonical Owner guard.
AUTHORITY BOUNDARY: No real IAM or employment admission.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
import io
import json
import os
import stat
import sys
from types import SimpleNamespace
from urllib.error import HTTPError

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from scripts import hr_hq_durable_practice_bridge as bridge


def test_canonical_owner_is_independently_revalidated(monkeypatch):
    token = "Bearer " + "a" * 80
    request = SimpleNamespace(client=SimpleNamespace(host="127.0.0.1"),
        headers={"origin":bridge.ORIGIN, "authorization":token,
                 "x-tenant-id":"synthetic-tenant"})
    calls = []
    class Result(io.BytesIO):
        status = 200
    def open_request(probe, timeout):
        calls.append(probe)
        assert probe.full_url == bridge.CANONICAL
        assert probe.get_header("Authorization") == token
        assert probe.get_header("X-tenant-id") == "synthetic-tenant"
        return Result(b'{"catalog":[],"job":{},"production_certified":false}')
    monkeypatch.setattr(bridge, "build_opener", lambda *args: SimpleNamespace(open=open_request))
    bridge.canonical_owner(request)
    bridge.canonical_owner(request)
    assert len(calls) == 2
    def denied(*args, **kwargs):
        raise HTTPError(bridge.CANONICAL, 403, "denied", {}, None)
    monkeypatch.setattr(bridge, "build_opener", lambda *args: SimpleNamespace(open=denied))
    with pytest.raises(HTTPException) as exc:
        bridge.canonical_owner(request)
    assert exc.value.status_code == 403


def test_remote_origin_and_forwarded_requests_never_reach_canonical(monkeypatch):
    def unexpected(*args):
        pytest.fail("denied request reached canonical EOS")
    monkeypatch.setattr(bridge, "build_opener", unexpected)
    for host, origin, forwarded in [
        ("10.0.0.1", bridge.ORIGIN, ""),
        ("127.0.0.1", "https://untrusted.invalid", ""),
        ("127.0.0.1", bridge.ORIGIN, "10.0.0.1"),
    ]:
        request = SimpleNamespace(client=SimpleNamespace(host=host),
            headers={"origin":origin, "x-forwarded-for":forwarded})
        with pytest.raises(HTTPException) as exc:
            bridge.canonical_owner(request)
        assert exc.value.status_code == 403


def test_descriptor_requires_source_and_protected_identity_route(tmp_path):
    revision = "a" * 40
    path = tmp_path / "descriptor.json"
    descriptor = {"schema":"WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1",
                  "scope":"DISPOSABLE_HR_BUSINESS_ONLY", "source_revision":revision,
                  "protected_identity_route_verified":True, "production_certified":False,
                  "screening_entry":{"candidate_id":"CND-"+"A"*32,"requisition_id":"REQ-"+"B"*24,
                      "stage":"SCREENING","revision":2,"application_evidence_verified":True,
                      "protected_identity_verified":True,"screening_decision_recorded":False},
                  "origin":"http://127.0.0.1:65433", "tenant_id":"browser-tenant-"+"b"*32,
                  "actors":{role:{"access_token":"c"*80+role,"principal_id":role}
                            for role in bridge.ROLES}}
    path.write_text(json.dumps(descriptor))
    path.chmod(0o600)
    assert bridge.read_descriptor(path, revision) == descriptor
    for field, invalid in [("protected_identity_route_verified",False),
                            ("origin","https://untrusted.invalid"),
                            ("source_revision","d"*40),("production_certified",True)]:
        path.write_text(json.dumps({**descriptor,field:invalid}))
        with pytest.raises(HTTPException):
            bridge.read_descriptor(path, revision)
    for bad in [None, {**descriptor["screening_entry"], "stage":"INTERVIEW"},
                {**descriptor["screening_entry"], "screening_decision_recorded":True},
                {**descriptor["screening_entry"], "application_evidence_verified":False}]:
        path.write_text(json.dumps({**descriptor,"screening_entry":bad}))
        with pytest.raises(HTTPException):
            bridge.read_descriptor(path, revision)
    path.write_text(json.dumps(descriptor))
    path.chmod(0o644)
    with pytest.raises(HTTPException):
        bridge.read_descriptor(path, revision)


def test_http_bridge_denies_without_instance_and_owner_authorization(monkeypatch):
    calls = []
    practice = SimpleNamespace(
        state=lambda: ({"status":"STOPPED","production_certified":False},None),
        start=lambda: calls.append("start") or {"status":"STARTING","production_certified":False},
        stop=lambda: calls.append("stop") or {"status":"STOPPING","production_certified":False},
    )
    nonce = "a"*64
    app = bridge.build_app(practice, nonce)
    def deny_owner(request):
        raise HTTPException(status_code=403, detail="DENIED")
    monkeypatch.setattr(bridge, "canonical_owner", deny_owner)
    with TestClient(app) as client:
        assert client.post(bridge.PREFIX).status_code == 403
        headers = {"X-Wilsy-HQ-Bridge":nonce,"Origin":bridge.ORIGIN}
        assert client.post(bridge.PREFIX, headers=headers).status_code == 403
        assert client.post(bridge.PREFIX+"/stop", headers=headers).status_code == 403
        assert not calls
        monkeypatch.setattr(bridge, "canonical_owner", lambda request: None)
        assert client.get(bridge.PREFIX+"/session/hr_manager", headers=headers).status_code == 409
        assert client.get(bridge.PREFIX+"/session/owner", headers=headers).status_code == 404
        assert client.post(bridge.PREFIX, headers=headers).json()["status"] == "STARTING"
        assert calls == ["start"]
        assert client.get(bridge.PREFIX, headers=headers).headers["cache-control"] == "no-store"


def test_reauthentication_recovers_same_company_and_renews_child_actor_without_restart(monkeypatch):
    nonce = "f" * 64
    old_token = "Bearer " + "a" * 80
    new_token = "Bearer " + "b" * 80
    origin = "http://127.0.0.1:65433"
    state = {"status": "READY", "origin": origin, "production_certified": False}
    descriptor = {
        "origin": origin, "tenant_id": "browser-tenant-" + "b" * 32,
        "source_revision": "a" * 40,
        "actors": {"hr_manager": {"access_token": "c" * 80, "principal_id": "hr-manager-principal"}},
    }
    renewals = []
    def no_mutation():
        pytest.fail("Reauthentication must not start or stop company")
    def renew_session(role, current):
        renewals.append((role, current))
        return "d" * 80
    practice = SimpleNamespace(
        state=lambda: (state, descriptor),
        renew_session=renew_session,
        start=no_mutation,
        stop=no_mutation,
    )
    class Result(io.BytesIO):
        status = 200
    calls = []
    def open_request(probe, timeout):
        calls.append(probe.full_url)
        if probe.get_header("Authorization") != new_token:
            raise HTTPError(bridge.CANONICAL, 401, "expired", {}, None)
        assert probe.full_url == bridge.CANONICAL
        return Result(b'{"catalog":[],"job":{},"production_certified":false}')
    monkeypatch.setattr(bridge, "build_opener", lambda *args: SimpleNamespace(open=open_request))
    headers = {"X-Wilsy-HQ-Bridge": nonce, "Origin": bridge.ORIGIN, "X-Tenant-ID": "synthetic-tenant"}
    with TestClient(bridge.build_app(practice, nonce), client=("127.0.0.1", 54321)) as client:
        rejected = client.get(bridge.PREFIX, headers={**headers, "Authorization": old_token})
        assert rejected.status_code == 401
        assert rejected.json()["detail"] == "HQ_BRIDGE_CANONICAL_SESSION_REQUIRED"
        recovered = client.get(bridge.PREFIX, headers={**headers, "Authorization": new_token})
        assert recovered.status_code == 200 and recovered.json() == state
        snapshot = client.get(bridge.PREFIX + "/session/hr_manager", headers={**headers, "Authorization": new_token})
        assert snapshot.status_code == 200 and snapshot.json()["origin"] == origin
        assert snapshot.json()["token"] == descriptor["actors"]["hr_manager"]["access_token"]
        assert renewals == []
        renewed = client.post(bridge.PREFIX + "/session/hr_manager/renew", headers={**headers, "Authorization": new_token})
        assert renewed.status_code == 200 and renewed.json()["origin"] == origin
        assert renewed.json()["token"] == "d" * 80
        assert len(renewals) == 1 and renewals[0] == ("hr_manager", descriptor)
        assert len(calls) == 4 and all(call == bridge.CANONICAL for call in calls)


def test_child_session_renewal_uses_exact_child_eos_process_environment(monkeypatch, tmp_path):
    import sys

    descriptor_path = tmp_path / "wilsy-hr-practice-existing.json"
    descriptor_path.write_text("{}", encoding="utf-8")
    tenant = "browser-tenant-" + "e" * 32
    principal = "hr-manager-principal"
    revision = "f" * 40
    data = {
        "tenant_id": tenant, "source_revision": revision,
        "actors": {"hr_manager": {"principal_id": principal, "access_token": "old-" + "x" * 80}},
    }
    child_env = {
        "WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE": str(descriptor_path),
        "WILSY_ENGINEERING_MANAGED_HR": "1",
        "WILSY_ENGINEERING_TEST_MODE": "isolated",
        "WILSY_ENV": "test", "ENV": "development",
        "WILSY_ENGINEERING_SOURCE_REVISION": revision,
        "WILSY_JWT_SECRET": "synthetic-child-secret",
        "AWS_EC2_METADATA_DISABLED": "true",
        "AWS_SHARED_CREDENTIALS_FILE": os.devnull,
        "AWS_CONFIG_FILE": os.devnull,
        "MONGODB_URI": "mongodb://127.0.0.1:27019/wilsy_l8_8m_r3_engineering_" + "a" * 20,
    }
    class ChildProcess:
        pid = 101
        def cmdline(self):
            return ["python", "-m", "uvicorn", "tools.eos.api.server:app", "--port", "55555"]
        def environ(self):
            return child_env
        def exe(self):
            return sys.executable
    monkeypatch.setitem(sys.modules, "psutil", SimpleNamespace(
        process_iter=lambda: [ChildProcess()],
        NoSuchProcess=type("NoSuchProcess", (Exception,), {}),
        AccessDenied=type("AccessDenied", (Exception,), {}),
    ))
    captured = {}
    token = "renewed-child-session-" + "z" * 70
    def run(args, **kwargs):
        captured["args"] = args
        captured["env"] = kwargs["env"]
        return SimpleNamespace(returncode=0, stdout=json.dumps({
            "role": "hr_manager", "tenant_id": tenant,
            "principal_id": principal, "token": token,
        }))
    monkeypatch.setattr(bridge.subprocess, "run", run)
    result = bridge.renew_child_practice_session(descriptor_path, data, "hr_manager")
    assert result == token
    assert captured["args"][0] == sys.executable
    assert captured["args"][1].endswith("tools/eos/engineering/hr_practice_session_renewal.py")
    assert captured["args"][2:] == ["hr_manager", tenant, principal, str(descriptor_path)]
    assert captured["env"] is child_env


def test_descriptor_session_persistence_is_atomic_and_compare_and_swap(tmp_path):
    revision = "a" * 40
    path = tmp_path / "descriptor.json"
    descriptor = {
        "schema":"WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1",
        "scope":"DISPOSABLE_HR_BUSINESS_ONLY", "source_revision":revision,
        "protected_identity_route_verified":True, "production_certified":False,
        "screening_entry":{"candidate_id":"CND-"+"A"*32,"requisition_id":"REQ-"+"B"*24,
            "stage":"SCREENING","revision":2,"application_evidence_verified":True,
            "protected_identity_verified":True,"screening_decision_recorded":False},
        "origin":"http://127.0.0.1:65433", "tenant_id":"browser-tenant-"+"b"*32,
        "actors":{role:{"access_token":"c"*80+role,"principal_id":role}
                  for role in bridge.ROLES},
    }
    path.write_text(json.dumps(descriptor), encoding="utf-8")
    path.chmod(0o600)
    bridge.persist_descriptor_session(path, descriptor, "hr_manager", "renewed-token-" + "z" * 80)
    persisted = json.loads(path.read_text(encoding="utf-8"))
    assert persisted["actors"]["hr_manager"]["access_token"] == "renewed-token-" + "z" * 80
    assert persisted["actors"]["hr_director"] == descriptor["actors"]["hr_director"]
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert not list(tmp_path.glob("wilsy-hr-practice-renew-*"))



def test_bridge_restart_reattaches_existing_company_without_start_or_stop(monkeypatch, tmp_path):
    old_revision = "a" * 40
    descriptor = {
        "schema":"WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1",
        "scope":"DISPOSABLE_HR_BUSINESS_ONLY",
        "source_revision":old_revision,
        "production_certified":False,
        "origin":"http://127.0.0.1:65433",
        "eos_origin":"http://127.0.0.1:9095",
        "tenant_id":"browser-tenant-"+"b"*32,
        "renewal_secret":"c"*64,
        "actors":{
            "hr_manager":{"principal_id":"manager-principal","access_token":"old-"+"x"*80},
            "hr_director":{"principal_id":"director-principal","access_token":"old-"+"y"*80},
        },
        "protected_identity_route_verified":True,
        "screening_entry":{
            "candidate_id":"CND-"+"D"*32,"requisition_id":"REQ-"+"E"*24,
            "stage":"SCREENING","revision":2,"application_evidence_verified":True,
            "protected_identity_verified":True,"screening_decision_recorded":False,
        },
    }
    path = tmp_path / "wilsy-hr-practice-existing.json"
    path.write_text(json.dumps(descriptor), encoding="utf-8")
    path.chmod(0o600)
    monkeypatch.setattr(bridge, "_recoverable_practice_descriptor",
                        lambda: (path, descriptor))
    renewals = []
    monkeypatch.setattr(bridge, "renew_child_practice_session",
                        lambda found_path, current, role: renewals.append((found_path, role)) or "renewed-"+"z"*80)
    monkeypatch.setattr(bridge, "persist_descriptor_session", lambda *args: None)
    practice = bridge.Practice("f" * 40)
    status, recovered = practice.state()
    assert status["status"] == "READY"
    assert status["reconnected"] is True
    assert status["source_revision"] == old_revision
    assert recovered == descriptor
    assert practice.renew_session("hr_manager", descriptor) == "renewed-"+"z"*80
    assert renewals == [(path, "hr_manager")]
    with pytest.raises(HTTPException) as start:
        practice.start()
    assert start.value.status_code == 409
    with pytest.raises(HTTPException) as stop:
        practice.stop()
    assert stop.value.status_code == 409



def test_bridge_reattaches_existing_practice_descriptor_under_child_development_mode(monkeypatch, tmp_path):
    revision = "b" * 40
    tenant = "browser-tenant-" + "c" * 32
    descriptor_path = tmp_path / "wilsy-hr-practice-live.json"
    descriptor = {
        "schema":"WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1",
        "scope":"DISPOSABLE_HR_BUSINESS_ONLY", "source_revision":revision,
        "protected_identity_route_verified":True, "production_certified":False,
        "screening_entry":{"candidate_id":"CND-"+"A"*32,"requisition_id":"REQ-"+"B"*24,
            "stage":"SCREENING","revision":2,"application_evidence_verified":True,
            "protected_identity_verified":True,"screening_decision_recorded":False},
        "origin":"http://127.0.0.1:65433", "tenant_id":tenant,
        "actors":{role:{"access_token":"x"*80+role,"principal_id":role}
                  for role in bridge.ROLES},
    }
    descriptor_path.write_text(json.dumps(descriptor), encoding="utf-8")
    descriptor_path.chmod(0o600)
    environment = {
        "WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE":str(descriptor_path),
        "WILSY_ENGINEERING_MANAGED_HR":"1",
        "WILSY_ENGINEERING_TEST_MODE":"isolated",
        "WILSY_ENV":"test", "ENV":"development",
        "WILSY_ENGINEERING_SOURCE_REVISION":revision,
        "WILSY_JWT_SECRET":"synthetic-child-secret",
        "AWS_EC2_METADATA_DISABLED":"true",
        "AWS_SHARED_CREDENTIALS_FILE":os.devnull,
        "AWS_CONFIG_FILE":os.devnull,
        "MONGODB_URI":"mongodb://127.0.0.1:27019/wilsy_l8_8m_r3_engineering_"+"d"*20,
    }
    class ChildProcess:
        def cmdline(self):
            return ["python","-m","uvicorn","tools.eos.api.server:app","--port","55555"]
        def environ(self): return environment
    class ViteProcess:
        def cmdline(self): return ["node","tests/e2e/run-browser-cert.mjs"]
        def environ(self): return environment
    monkeypatch.setitem(sys.modules,"psutil",SimpleNamespace(
        process_iter=lambda:[ChildProcess(),ViteProcess()],
        NoSuchProcess=type("NoSuchProcess",(Exception,),{}),
        AccessDenied=type("AccessDenied",(Exception,),{}),
    ))
    monkeypatch.setattr(bridge.tempfile,"gettempdir",lambda:str(tmp_path))
    class Response:
        status=200
        def __enter__(self): return self
        def __exit__(self,*args): return False
    monkeypatch.setattr(bridge,"urlopen",lambda *args,**kwargs:Response())

    recovered = bridge._recoverable_practice_descriptor()
    assert recovered is not None
    assert recovered[0] == descriptor_path
    assert recovered[1]["tenant_id"] == tenant
    assert recovered[1]["source_revision"] == revision

    # A newly started bridge process can reattach the original company even
    # when its own source revision has advanced; it never launches a replacement.
    monkeypatch.setattr(bridge, "_recoverable_practice_descriptor",
                        lambda: (descriptor_path, descriptor))
    issued = "fresh-recovered-session-" + "w" * 70
    renew_calls = []
    monkeypatch.setattr(bridge, "renew_child_practice_session",
                        lambda path, current, role: renew_calls.append((path, current, role)) or issued)
    persisted = []
    monkeypatch.setattr(bridge, "persist_descriptor_session",
                        lambda path, current, role, token: persisted.append((path, current, role, token)))
    practice = bridge.Practice("c" * 40)
    status, same_company = practice.state()
    assert status["status"] == "READY" and status["reconnected"] is True
    assert status["source_revision"] == revision
    assert same_company["tenant_id"] == tenant
    assert practice.renew_session("hr_manager", same_company) == issued
    assert len(renew_calls) == 1 and renew_calls[0][0] == descriptor_path
    assert persisted == [(descriptor_path, descriptor, "hr_manager", issued)]


def test_recovery_requires_unique_live_child_eos_and_vite_processes(monkeypatch, tmp_path):
    import sys

    descriptor_path = tmp_path / "wilsy-hr-practice-existing.json"
    revision = "f" * 40
    descriptor = {
        "source_revision":revision,
        "tenant_id":"browser-tenant-"+"a"*32,
        "origin":"http://127.0.0.1:65433",
    }
    environment = {
        "WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE":str(descriptor_path),
        "WILSY_ENGINEERING_MANAGED_HR":"1",
        "WILSY_ENGINEERING_TEST_MODE":"isolated",
        "WILSY_ENV":"test", "ENV":"test",
        "WILSY_ENGINEERING_SOURCE_REVISION":revision,
        "WILSY_JWT_SECRET":"synthetic-child-secret",
        "AWS_EC2_METADATA_DISABLED":"true",
        "AWS_SHARED_CREDENTIALS_FILE":os.devnull,
        "AWS_CONFIG_FILE":os.devnull,
        "MONGODB_URI":"mongodb://127.0.0.1:27019/wilsy_l8_8m_r3_engineering_"+"a"*20,
    }
    class Process:
        def __init__(self, argv): self.argv = argv
        def cmdline(self): return self.argv
        def environ(self): return environment
    eos = Process(["python","-m","uvicorn","tools.eos.api.server:app","--port","55555"])
    vite = Process(["node","tests/e2e/run-browser-cert.mjs"])
    psutil = SimpleNamespace(
        process_iter=lambda: [eos, vite],
        NoSuchProcess=type("NoSuchProcess",(Exception,),{}),
        AccessDenied=type("AccessDenied",(Exception,),{}),
    )
    monkeypatch.setitem(sys.modules,"psutil",psutil)
    class Response:
        status = 200
        def __enter__(self): return self
        def __exit__(self,*args): return False
    monkeypatch.setattr(bridge,"urlopen",lambda *args,**kwargs: Response())
    assert bridge._existing_child_eos_is_live(descriptor_path,descriptor) is True
    monkeypatch.setattr(psutil,"process_iter",lambda:[eos])
    assert bridge._existing_child_eos_is_live(descriptor_path,descriptor) is False
    monkeypatch.setattr(psutil,"process_iter",lambda:[eos,Process(eos.argv),vite])
    assert bridge._existing_child_eos_is_live(descriptor_path,descriptor) is False


# ARTIFACT: tests/unit/test_hr_hq_durable_practice_bridge.py
# VERSION: v1.4.0-CHILD-DATABASE-SESSION-RENEWAL-CERT
# AUTHORITY BOUNDARY: Mock-only tests; no real IAM.
# TENANT POSTURE: Synthetic only.
# FAIL-CLOSED POSTURE: No unauthorized child launch or session handoff.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
