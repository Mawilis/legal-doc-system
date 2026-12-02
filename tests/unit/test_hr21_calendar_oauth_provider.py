"""TITLE: WILSY HR21 pinned OAuth provider adversarial certification.
VERSION: v1.2.0-HR21-EXPLICIT-LOCAL-CALLBACK-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify callback, PKCE, pinned consent and strict confidential token exchange.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_calendar_oauth_provider.py
COLLABORATION / OWNERSHIP: interview_calendar_oauth_provider and EOS calendar registry.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.2.0-HR21-EXPLICIT-LOCAL-CALLBACK-CERT proves loopback callback requires explicit flag, exact host, path and port while production HTTPS remains enforced.\nHISTORICAL CHANGELOG: v1.1.0-HR21-OAUTH-CALENDAR-IDENTITY-TESTS validates Microsoft primary calendar identity readback and standard offline token response scope semantics.\nHISTORICAL CHANGELOG: v1.0.0-HR21-CALENDAR-OAUTH-PKCE-TESTS certifies safe redirect and
    scope/refresh failures using synthetic provider responses.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic secrets only, no outbound provider traffic.
TENANT BOUNDARY: OAuth transport grants no tenant rights.
AUTHORITY BOUNDARY: Caller must independently authenticate and bind OAuth state.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
import json
from urllib.parse import parse_qs, urlsplit
import pytest
from tools.eos.saas.hr.interview_calendar_oauth_provider import (
    CalendarOAuthProvider, CalendarOAuthError, pkce_challenge,
)

VERIFIER="x"*64
STATE="s"*64

class Response:
    status=200
    headers={}
    def __init__(self,payload):
        self.payload=json.dumps(payload).encode()
    def __enter__(self):
        return self
    def __exit__(self,*args):
        return False
    def read(self,size):
        return self.payload[:size]

class Opener:
    def __init__(self,payload):
        self.payload=payload
        self.called=[]
    def open(self,request,timeout):
        self.called.append((request,timeout))
        return Response(self.payload)

def provider(kind="GOOGLE",payload=None):
    scopes=["https://www.googleapis.com/auth/calendar.events",
            "https://www.googleapis.com/auth/calendar.freebusy"] if kind=="GOOGLE" else [
            "Calendars.ReadWrite","offline_access"]
    response=payload if payload is not None else {
        "access_token":"synthetic-access",
        "refresh_token":"synthetic-refresh",
        "expires_in":3600,
        "scope":" ".join(scopes),
    }
    opener=Opener(response)
    client=CalendarOAuthProvider(
        provider=kind,client_id="test-client",
        client_secret="test-client-secret",
        redirect_uri="https://app.example.test/people/overview",
        opener=opener)
    return client,opener

@pytest.mark.parametrize("uri",[
    "http://127.0.0.1:5173/people/overview",
    "http://localhost:5173/people/overview",
])
def test_local_loopback_requires_explicit_nonproduction_opt_in(uri):
    with pytest.raises(CalendarOAuthError,match="CALENDAR_OAUTH_REDIRECT_NOT_CONFIGURED"):
        CalendarOAuthProvider(provider="GOOGLE",client_id="test-client",
            client_secret="test-client-secret",redirect_uri=uri)
    client=CalendarOAuthProvider(provider="GOOGLE",client_id="test-client",
        client_secret="test-client-secret",redirect_uri=uri,
        allow_local_loopback=True)
    assert client._redirect == uri


@pytest.mark.parametrize("uri",[
    "http://example.com:5173/people/overview",
    "http://127.0.0.1:9095/people/overview",
    "http://127.0.0.1:5173/people/hiring",
    "http://127.0.0.1:5173/people/overview?code=x",
    "http://127.0.0.1:5173@evil.example/people/overview",
    "http://127.0.0.1:5173/people/overview#fragment",
])
def test_local_opt_in_never_allows_untrusted_callback(uri):
    with pytest.raises(CalendarOAuthError,match="CALENDAR_OAUTH_REDIRECT_NOT_CONFIGURED"):
        CalendarOAuthProvider(provider="GOOGLE",client_id="test-client",
            client_secret="test-client-secret",redirect_uri=uri,
            allow_local_loopback=True)


@pytest.mark.parametrize("kind,host",[
    ("GOOGLE","accounts.google.com"),
    ("MICROSOFT","login.microsoftonline.com"),
])
def test_authorization_url_pinned_and_pkce_no_secret(kind,host):
    client,_=provider(kind)
    link=client.authorization_url(state=STATE,code_challenge=pkce_challenge(VERIFIER))
    parts=urlsplit(link)
    query=parse_qs(parts.query)
    assert parts.scheme=="https" and parts.netloc==host
    assert query["state"]==[STATE]
    assert query["code_challenge_method"]==["S256"]
    assert query["code_challenge"]==[pkce_challenge(VERIFIER)]
    assert "test-client-secret" not in link
    assert VERIFIER not in link

@pytest.mark.parametrize("kind,endpoint",[
    ("GOOGLE","oauth2.googleapis.com"),
    ("MICROSOFT","login.microsoftonline.com"),
])
def test_exchange_uses_only_pinned_post_and_requires_refresh(kind,endpoint):
    client,opener=provider(kind)
    receipt=client.exchange(code="synthetic-code",code_verifier=VERIFIER)
    assert receipt["refresh_token"]=="synthetic-refresh"
    assert receipt["access_expires_at"].tzinfo is not None
    request,timeout=opener.called[0]
    assert request.get_method()=="POST" and timeout==8
    assert urlsplit(request.full_url).netloc==endpoint
    assert b"code_verifier=" in request.data
    assert b"synthetic-code" in request.data

@pytest.mark.parametrize("payload,expected",[
    ({"access_token":"ok","expires_in":3600,"scope":"Calendars.ReadWrite offline_access"},
     "CALENDAR_OAUTH_CREDENTIALS_INCOMPLETE"),
    ({"access_token":"ok","refresh_token":"ok","expires_in":3600,
      "scope":"profile"},"CALENDAR_OAUTH_REQUIRED_SCOPES_MISSING"),
    ({"access_token":"ok","refresh_token":"ok","expires_in":"3600",
      "scope":"Calendars.ReadWrite offline_access"},"CALENDAR_OAUTH_CREDENTIALS_INCOMPLETE"),
])
def test_partial_provider_results_fail_closed(payload,expected):
    client,_=provider("MICROSOFT",payload)
    with pytest.raises(CalendarOAuthError,match=expected):
        client.exchange(code="synthetic-code",code_verifier=VERIFIER)

def test_microsoft_calendar_identity_requires_exact_provider_readback():
    class GraphResponse:
        status=200
        headers={}
        def __enter__(self):
            return self
        def __exit__(self,*args):
            return False
        def read(self,size):
            return b'{"id":"AAMkProviderCalendarIdentity"}'
    class GraphOpener:
        def open(self,request,timeout):
            assert request.full_url=="https://graph.microsoft.com/v1.0/me/calendar"
            assert request.get_method()=="GET"
            assert timeout==8
            assert request.get_header("Authorization")=="Bearer synthetic-access"
            return GraphResponse()
    client=CalendarOAuthProvider(
        provider="MICROSOFT",client_id="test-client",
        client_secret="test-client-secret",
        redirect_uri="https://app.example.test/people/overview",
        opener=GraphOpener())
    assert client.default_calendar_id(
        access_token="synthetic-access")=="AAMkProviderCalendarIdentity"


def test_microsoft_refresh_token_proves_offline_scope_when_not_echoed():
    client,_=provider("MICROSOFT",{
        "access_token":"test-access","refresh_token":"test-refresh",
        "expires_in":3600,"scope":"Calendars.ReadWrite",
    })
    receipt=client.exchange(code="synthetic-code",code_verifier=VERIFIER)
    assert "offline_access" in receipt["granted_scopes"]


@pytest.mark.parametrize("redirect",[
    "http://app.example.test/callback",
    "https://user@app.example.test/callback",
    "https://app.example.test/callback?next=x",
    "https://app.example.test:444/callback",
])
def test_unsafe_callbacks_rejected(redirect):
    with pytest.raises(CalendarOAuthError,match="CALENDAR_OAUTH_REDIRECT_NOT_CONFIGURED"):
        CalendarOAuthProvider(provider="GOOGLE",client_id="test-client",
          client_secret="test-secret",redirect_uri=redirect)

def test_malformed_pkce_denied():
    client,_=provider()
    with pytest.raises(CalendarOAuthError,match="CALENDAR_OAUTH_PKCE_INVALID"):
        client.exchange(code="synthetic-code",code_verifier="short")

# ARTIFACT: tests/unit/test_hr21_calendar_oauth_provider.py
# VERSION: v1.2.0-HR21-EXPLICIT-LOCAL-CALLBACK-CERT
# AUTHORITY BOUNDARY: Adversarial OAuth transport tests, no IAM changes.
# TENANT POSTURE: No tenant credentials or PII in test fixtures.
# FAIL-CLOSED POSTURE: No missing scopes, refresh token or unsafe redirects.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
