"""
TITLE: WILSY HQ Durable HR Bridge Boundary Certificate
VERSION: v1.1.0-SCREENING-ENTRY-DESCRIPTOR-CERT
AUTHORITY: Synthetic HTTP boundary and source custody verification only.
EPITOME: Exercise bridge instance admission, canonical Owner forwarding,
         protected descriptor validation and deny-by-default role handoff.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr_hq_durable_practice_bridge.py
COLLABORATION / OWNERSHIP: HQ Engineering local durable practice bridge.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.1.0-SCREENING-ENTRY-DESCRIPTOR-CERT rejects a ready descriptor without exact verified Screening entry, application bytes and protected identity; retains canonical owner boundary tests.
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


# ARTIFACT: tests/unit/test_hr_hq_durable_practice_bridge.py
# VERSION: v1.1.0-SCREENING-ENTRY-DESCRIPTOR-CERT
# AUTHORITY BOUNDARY: Mock-only tests; no real IAM.
# TENANT POSTURE: Synthetic only.
# FAIL-CLOSED POSTURE: No unauthorized child launch or session handoff.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
