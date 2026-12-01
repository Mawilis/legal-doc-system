"""TITLE: WILSY HR21 authenticated calendar enrollment source certification.
VERSION: v1.2.0-HR21-LOCAL-CALLBACK-ROUTER-BOUNDARY
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Deny tenant/principal cross-binding, source replay and unsafe receipt claims.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_calendar_oauth_router.py
COLLABORATION / OWNERSHIP: interview_calendar_oauth_router, provider and KMS registry.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.2.0-HR21-LOCAL-CALLBACK-ROUTER-BOUNDARY certifies explicit local-only callback opt-in and production rejection while preserving missing credentials failure.\nHISTORICAL CHANGELOG: v1.1.0-HR21-DIRECTOR-SELF-CALENDAR-PERMISSION proves read-authorized HR Director personal calendar consent no longer borrows candidate transition authority.\nHISTORICAL CHANGELOG: v1.0.0-HR21-CALENDAR-OAUTH-HTTP-BOUNDARY proves state consumption
    before provider exchange, public credential exclusion, and self-only reads.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque test credentials; no live OAuth.
TENANT BOUNDARY: Fake registry asserts exact authenticated tenant.
AUTHORITY BOUNDARY: Direct-call after IAM; real HTTP dependency remains authoritative.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
import asyncio
from datetime import datetime,timezone,timedelta
from types import SimpleNamespace
from fastapi import HTTPException
import pytest
from tools.eos.api import interview_calendar_oauth_router as route
from tools.eos.saas.hr.interview_calendar_oauth_provider import pkce_challenge

TENANT="TENANT-A"
ACTOR="principal-A"
STATE="s"*64
VERIFIER="v"*64

class Registry:
    def __init__(self):
        self.calls=[]
        self.connected=None
        self.consumed=False
    def begin(self, **kwargs):
        assert kwargs["tenant_id"]==TENANT
        assert kwargs["principal_id"]==ACTOR
        self.calls.append("BEGIN")
        return {"state":STATE,"expires_at":"2027-01-01T00:00:00+00:00"}
    def consume_state(self, **kwargs):
        assert kwargs["tenant_id"]==TENANT
        assert kwargs["principal_id"]==ACTOR
        assert kwargs["state"]==STATE
        if self.consumed:
            raise route.CalendarConnectionConflict("CALENDAR_OAUTH_STATE_INVALID")
        self.consumed=True
        self.calls.append("CONSUME")
    def attach(self, **kwargs):
        assert self.consumed
        assert kwargs["tenant_id"]==TENANT
        assert kwargs["principal_id"]==ACTOR
        assert kwargs["oauth_state"]==STATE
        assert kwargs["refresh_token"]=="test-refresh"
        self.calls.append("ATTACH")
        self.connected={"tenant_id":TENANT,"principal_id":ACTOR,
            "connection_id":"CCN-A","status":"ACTIVE","revision":1}
        return self.connected
    def read(self, **kwargs):
        assert kwargs["tenant_id"]==TENANT
        return self.connected or {"tenant_id":TENANT,"principal_id":ACTOR,
            "connection_id":"CCN-A","status":"ACTIVE","revision":1}
    def revoke(self, **kwargs):
        assert kwargs["tenant_id"]==TENANT
        assert kwargs["principal_id"]==ACTOR
        assert kwargs["expected_revision"]==1
        return {"tenant_id":TENANT,"principal_id":ACTOR,
                "connection_id":"CCN-A","status":"REVOKED","revision":2}

class OAuth:
    _redirect="https://app.example.test/people/overview"
    def __init__(self,registry):
        self.registry=registry
    def authorization_url(self, **kwargs):
        assert kwargs["state"]==STATE
        assert kwargs["code_challenge"]==pkce_challenge(VERIFIER)
        return "https://accounts.google.com/o/oauth2/v2/auth?state="+STATE
    def exchange(self, **kwargs):
        assert self.registry.calls==["CONSUME"]
        assert kwargs["code_verifier"]==VERIFIER
        return {"access_token":"test-access","refresh_token":"test-refresh",
                "granted_scopes":("a","b"),
                "access_expires_at":datetime.now(timezone.utc)+timedelta(hours=1)}
    def default_calendar_id(self, **kwargs):
        assert kwargs["access_token"]=="test-access"
        return "primary"

def configure(monkeypatch):
    registry=Registry()
    monkeypatch.setattr(route,"_sources",lambda **kwargs:(object(),registry))
    monkeypatch.setattr(route,"_transaction",lambda client,fn:fn(object()))
    monkeypatch.setattr(route,"_provider_config",lambda kind:OAuth(registry))
    context=SimpleNamespace(tenant_id=TENANT,identity=SimpleNamespace(identity_id=ACTOR))
    return registry,context

def test_local_callback_needs_real_credentials_and_explicit_development_gate(monkeypatch):
    monkeypatch.setenv("WILSY_HR21_CALENDAR_GOOGLE_CLIENT_ID","test-client")
    monkeypatch.setenv("WILSY_HR21_CALENDAR_GOOGLE_CLIENT_SECRET","test-client-secret")
    monkeypatch.setenv("WILSY_HR21_CALENDAR_REDIRECT_URI",
        "http://127.0.0.1:5173/people/overview")
    monkeypatch.setenv("WILSY_HR21_CALENDAR_ALLOW_LOCAL_CALLBACK","true")
    monkeypatch.setenv("WILSY_ENV","production")
    with pytest.raises(HTTPException) as denied:
        route._provider_config("GOOGLE")
    assert denied.value.status_code==503
    assert denied.value.detail=="CALENDAR_OAUTH_REDIRECT_NOT_CONFIGURED"
    monkeypatch.setenv("WILSY_ENV","development")
    assert route._provider_config("GOOGLE")._redirect == (
        "http://127.0.0.1:5173/people/overview")
    monkeypatch.delenv("WILSY_HR21_CALENDAR_GOOGLE_CLIENT_SECRET")
    with pytest.raises(HTTPException) as missing:
        route._provider_config("GOOGLE")
    assert missing.value.detail=="CALENDAR_OAUTH_CLIENT_NOT_CONFIGURED"


def test_personal_calendar_uses_hiring_read_permission_not_candidate_transition():
    """EOS must authenticate the actor and recheck possession before self-consent.

    HR Director is eligible for hiring read, not candidate transition. A
    personal calendar connection has no candidate-stage execution rights.
    """
    manage=route._MANAGE
    read=route._READ
    assert manage is read
    assert manage.permission_id=="hr:hiring_candidate:read"
    assert manage.operation=="hr_hiring_candidate_read"
    assert manage.platform_employer_permission_id == "platform_employer:hiring_candidate:read"
    assert manage.platform_employer_operation == "platform_employer_hiring_candidate_read"
    assert "transition" not in manage.permission_id
    from tools.eos.auth.roles import ROLE_PERMISSIONS_MAP
    assert "hr:hiring_candidate:read" in ROLE_PERMISSIONS_MAP["HR_DIRECTOR"]
    assert "hr:hiring_candidate:transition" not in ROLE_PERMISSIONS_MAP["HR_DIRECTOR"]
    assert "platform_employer:hiring_candidate:read" in ROLE_PERMISSIONS_MAP["HR_DIRECTOR"]


def test_start_returns_consent_url_and_no_tokens(monkeypatch):
    registry,context=configure(monkeypatch)
    result=asyncio.run(route.begin_calendar_authorization(
        body=route.OAuthStart(provider="GOOGLE",
             code_challenge=pkce_challenge(VERIFIER)),context=context))
    assert registry.calls==["BEGIN"]
    assert result["status"]=="AUTHORIZATION_PENDING"
    assert "test-refresh" not in str(result)
    assert result["authorization_url"].startswith("https://accounts.google.com/")

def test_finish_consumes_before_token_exchange_and_kms_attach(monkeypatch):
    registry,context=configure(monkeypatch)
    body=route.OAuthComplete(provider="GOOGLE",state=STATE,
        code="synthetic-code",code_verifier=VERIFIER)
    result=asyncio.run(route.finish_calendar_authorization(body=body,context=context))
    assert registry.calls==["CONSUME","ATTACH"]
    assert result["status"]=="ACTIVE"
    assert "test-access" not in str(result)
    assert "test-refresh" not in str(result)

def test_cross_principal_read_denies_without_connection_disclosure(monkeypatch):
    registry,context=configure(monkeypatch)
    registry.connected={"tenant_id":TENANT,"principal_id":"different",
        "connection_id":"CCN-A","status":"ACTIVE","revision":1}
    with pytest.raises(HTTPException) as error:
        asyncio.run(route.read_calendar_connection(connection_id="CCN-A",context=context))
    assert error.value.status_code==404
    assert error.value.detail=="CALENDAR_CONNECTION_NOT_FOUND"

def test_revoke_requires_exact_authenticated_owner(monkeypatch):
    registry,context=configure(monkeypatch)
    body=route.OAuthRevoke(expected_revision=1)
    result=asyncio.run(route.revoke_calendar_connection(
        connection_id="CCN-A",body=body,context=context))
    assert result["status"]=="REVOKED"
    registry.connected={"tenant_id":TENANT,"principal_id":"another",
        "connection_id":"CCN-A","status":"ACTIVE","revision":1}
    with pytest.raises(HTTPException) as error:
        asyncio.run(route.revoke_calendar_connection(
            connection_id="CCN-A",body=body,context=context))
    assert error.value.status_code==404

# ARTIFACT: tests/unit/test_hr21_calendar_oauth_router.py
# VERSION: v1.2.0-HR21-LOCAL-CALLBACK-ROUTER-BOUNDARY
# AUTHORITY BOUNDARY: Existing IAM remains a real router dependency.
# TENANT POSTURE: No cross-principal connection reads or mutations.
# FAIL-CLOSED POSTURE: No partial credentials or code replay accepted.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
