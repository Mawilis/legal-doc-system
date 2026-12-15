"""TITLE: WILSY HR21 authenticated calendar enrollment source certification.
VERSION: v1.1.0-HR21-SSM-FAIL-CLOSED-REGRESSION
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Deny tenant/principal cross-binding, source replay and unsafe receipt claims.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_calendar_oauth_router.py
COLLABORATION / OWNERSHIP: interview_calendar_oauth_router, provider and KMS registry.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-HR21-SSM-FAIL-CLOSED-REGRESSION verifies exact encrypted parameter retrieval, no fallback, and provider configuration without disclosing secret values.
HISTORICAL CHANGELOG: v1.0.0-HR21-CALENDAR-OAUTH-HTTP-BOUNDARY proves state consumption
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

def test_ssm_exact_encrypted_parameter(monkeypatch):
    monkeypatch.setenv("WILSY_HR21_CALENDAR_CONFIG_SOURCE","SSM")
    calls=[]
    class SSM:
        def get_parameter(self, **kwargs):
            calls.append(kwargs)
            return {"Parameter":{"Name":kwargs["Name"],"Type":"SecureString",
                                 "Value":"synthetic-value"}}
    monkeypatch.setattr(route.boto3,"client",lambda service: SSM())
    assert route._calendar_setting("WILSY_HR21_CALENDAR_GOOGLE_CLIENT_ID")=="synthetic-value"
    assert calls==[{"Name":"/wilsy/calendar/google/client-id","WithDecryption":True}]

@pytest.mark.parametrize("row",[
    {"Name":"/wilsy/calendar/google/client-id","Type":"String","Value":"synthetic"},
    {"Name":"/wrong","Type":"SecureString","Value":"synthetic"},
    {"Name":"/wilsy/calendar/google/client-id","Type":"SecureString","Value":""},
])
def test_ssm_invalid_source_never_falls_back(monkeypatch,row):
    monkeypatch.setenv("WILSY_HR21_CALENDAR_CONFIG_SOURCE","SSM")
    monkeypatch.setenv("WILSY_HR21_CALENDAR_GOOGLE_CLIENT_ID","stale-env")
    class SSM:
        def get_parameter(self, **kwargs):
            return {"Parameter":row}
    monkeypatch.setattr(route.boto3,"client",lambda service: SSM())
    with pytest.raises(HTTPException) as error:
        route._calendar_setting("WILSY_HR21_CALENDAR_GOOGLE_CLIENT_ID")
    assert error.value.status_code==503
    assert error.value.detail=="CALENDAR_PROTECTED_CONFIG_INVALID"

def test_ssm_access_denied_never_falls_back(monkeypatch):
    monkeypatch.setenv("WILSY_HR21_CALENDAR_CONFIG_SOURCE","SSM")
    monkeypatch.setenv("WILSY_HR21_CALENDAR_GOOGLE_CLIENT_ID","stale-env")
    class SSM:
        def get_parameter(self, **kwargs):
            raise route.ClientError({"Error":{"Code":"AccessDeniedException","Message":"denied"}},"GetParameter")
    monkeypatch.setattr(route.boto3,"client",lambda service: SSM())
    with pytest.raises(HTTPException) as error:
        route._calendar_setting("WILSY_HR21_CALENDAR_GOOGLE_CLIENT_ID")
    assert error.value.detail=="CALENDAR_PROTECTED_CONFIG_UNAVAILABLE"

def test_environment_mode_preserves_existing_configuration(monkeypatch):
    monkeypatch.setenv("WILSY_HR21_CALENDAR_CONFIG_SOURCE","ENV")
    monkeypatch.setenv("WILSY_HR21_CALENDAR_GOOGLE_CLIENT_ID","synthetic-client")
    assert route._calendar_setting("WILSY_HR21_CALENDAR_GOOGLE_CLIENT_ID")=="synthetic-client"

# ARTIFACT: tests/unit/test_hr21_calendar_oauth_router.py
# VERSION: v1.1.0-HR21-SSM-FAIL-CLOSED-REGRESSION
# AUTHORITY BOUNDARY: Existing IAM remains a real router dependency.
# TENANT POSTURE: No cross-principal connection reads or mutations.
# FAIL-CLOSED POSTURE: No partial credentials or code replay accepted.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
