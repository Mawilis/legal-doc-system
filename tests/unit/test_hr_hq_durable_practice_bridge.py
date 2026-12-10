"""
TITLE: WILSY HQ Durable HR Bridge Boundary Certificate
VERSION: v1.3.0-CANONICAL-SESSION-RENEWAL-CERT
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
                  "origin":"http://127.0.0.1:65433", "eos_origin":"http://127.0.0.1:9095", "renewal_secret":"e"*64, "tenant_id":"browser-tenant-"+"b"*32,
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


def test_reauthentication_recovers_same_company_without_start_or_stop(monkeypatch):
    nonce = "f" * 64
    old_token = "Bearer " + "a" * 80
    new_token = "Bearer " + "b" * 80
    origin = "http://127.0.0.1:65433"
    state = {"status": "READY", "origin": origin, "production_certified": False}
    descriptor = {
        "origin":origin, "eos_origin":"http://127.0.0.1:9095",
        "renewal_secret":"e"*64, "tenant_id":"browser-tenant-"+"b"*32,
        "source_revision":"a"*40,
        "actors":{"hr_manager":{"access_token":"c"*80,"principal_id":"hr-manager-principal"}},
    }
    def no_mutation():
        pytest.fail("Reauthentication must not start or stop company")
    practice = SimpleNamespace(state=lambda: (state, descriptor), start=no_mutation, stop=no_mutation)
    class Result(io.BytesIO):
        status = 200
    renewed_actor_token = "d" * 80
    calls = []
    def open_request(probe, timeout):
        calls.append(probe.full_url)
        if probe.get_header("Authorization") != new_token:
            raise HTTPError(bridge.CANONICAL, 401, "expired", {}, None)
        if probe.full_url == bridge.CANONICAL:
            return Result(b'{"catalog":[],"job":{},"production_certified":false}')
        internal_url = descriptor["eos_origin"] + "/api/engineering/local-tests/hr-company/session/hr_manager/renew-internal"
        if probe.full_url == internal_url:
            assert probe.get_method() == "POST"
            assert probe.data == b"{}"
            timestamp = probe.get_header("X-wilsy-hr-renewal-timestamp")
            nonce = probe.get_header("X-wilsy-hr-renewal-nonce")
            message = "\\n".join((
                "WILSY-HR-PRACTICE-SESSION-RENEWAL/V1", "hr_manager",
                descriptor["tenant_id"], "hr-manager-principal",
                descriptor["source_revision"], timestamp, nonce,
            ))
            expected = bridge.hmac.new(bytes.fromhex(descriptor["renewal_secret"]),
                message.encode("utf-8"), bridge.hashlib.sha256).hexdigest()
            assert probe.get_header("X-wilsy-hr-renewal-signature") == expected
            return Result(json.dumps({
                "role":"hr_manager", "origin":origin,
                "token":renewed_actor_token, "production_certified":False,
            }).encode())
        raise AssertionError("unexpected canonical bridge path")
    monkeypatch.setattr(bridge, "build_opener", lambda *args: SimpleNamespace(open=open_request))
    headers = {"X-Wilsy-HQ-Bridge": nonce, "Origin": bridge.ORIGIN, "X-Tenant-ID": "synthetic-tenant"}
    # TestClient's peer must match the bridge's real loopback trust boundary.
    with TestClient(bridge.build_app(practice, nonce), client=("127.0.0.1", 54321)) as client:
        rejected = client.get(bridge.PREFIX, headers={**headers, "Authorization":old_token})
        assert rejected.status_code == 401
        assert rejected.json()["detail"] == "HQ_BRIDGE_CANONICAL_SESSION_REQUIRED"
        recovered = client.get(bridge.PREFIX, headers={**headers, "Authorization":new_token})
        assert recovered.status_code == 200 and recovered.json() == state
        role = client.get(bridge.PREFIX + "/session/hr_manager", headers={**headers, "Authorization":new_token})
        assert role.status_code == 200 and role.json()["origin"] == origin
        assert role.json()["token"] == renewed_actor_token
        assert descriptor["eos_origin"] + "/api/engineering/local-tests/hr-company/session/hr_manager/renew-internal" in calls


# ARTIFACT: tests/unit/test_hr_hq_durable_practice_bridge.py
# VERSION: v1.3.0-CANONICAL-SESSION-RENEWAL-CERT
# AUTHORITY BOUNDARY: Mock-only tests; no real IAM.
# TENANT POSTURE: Synthetic only.
# FAIL-CLOSED POSTURE: No unauthorized child launch or session handoff.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
