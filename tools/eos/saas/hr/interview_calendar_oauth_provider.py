"""TITLE: WILSY EOS pinned provider calendar OAuth authorization-code exchange.
VERSION: v1.2.0-HR21-GOOGLE-REFRESH
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Generate fixed-host consent URLs and exchange one-use provider codes with
    PKCE, without allowing an HTTP caller to select endpoints or receive tokens.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_calendar_oauth_provider.py
COLLABORATION / OWNERSHIP: Authenticated calendar connection router, protected
    calendar connection registry, KMS and principal-bound browser PKCE verifier.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.2.0-HR21-GOOGLE-REFRESH adds pinned Google refresh-token exchange with scope and expiry checks, retaining an existing refresh token only when the provider omits rotation.
HISTORICAL CHANGELOG: v1.1.0-HR21-DEFAULT-CALENDAR-IDENTITY reads the authenticated Microsoft primary calendar ID from fixed Graph /me/calendar before registering consent; Google uses provider-defined primary alias.\nHISTORICAL CHANGELOG: v1.0.0-HR21-PINNED-CALENDAR-OAUTH-EXCHANGE implements pinned Google
    and Microsoft confidential-client code exchange with exact callback URI,
    RFC7636 PKCE challenge, bounded responses and no redirection or secret logs.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Tokens and client secrets never enter logging,
    authorization URLs, or public receipts; no untrusted provider hostname.
TENANT BOUNDARY: Tenant and actor binding is independently enforced by caller
    through consumed one-time OAuth state, never by the provider response.
AUTHORITY BOUNDARY: This helper performs no EOS IAM or tenant admission.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns execution.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from hashlib import sha256
from base64 import urlsafe_b64encode
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError
from typing import Any, Mapping
import json
import re


class CalendarOAuthError(RuntimeError):
    """Non-sensitive provider admission error, without token or code disclosure."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class _NoOAuthRedirect(HTTPRedirectHandler):
    """Deny redirects that could disclose a confidential-client credential."""

    def redirect_request(self, request, fp, code, msg, headers, newurl):
        raise CalendarOAuthError("CALENDAR_OAUTH_REDIRECT_DENIED")


_ENDPOINTS = {
    "GOOGLE": (
        "https://accounts.google.com/o/oauth2/v2/auth",
        "https://oauth2.googleapis.com/token",
        ("https://www.googleapis.com/auth/calendar.events",
         "https://www.googleapis.com/auth/calendar.freebusy"),
    ),
    "MICROSOFT": (
        "https://login.microsoftonline.com/organizations/oauth2/v2.0/authorize",
        "https://login.microsoftonline.com/organizations/oauth2/v2.0/token",
        ("Calendars.ReadWrite", "offline_access"),
    ),
}
_PKCE = re.compile(r"^[A-Za-z0-9._~\-]{43,128}$")
_STATE = re.compile(r"^[A-Za-z0-9_\-]{40,256}$")
_CLIENT = re.compile(r"^[A-Za-z0-9._\-]{3,200}$")


def _config(provider: str, client_id: str, client_secret: str,
            redirect_uri: str) -> tuple[str, str, tuple[str, ...]]:
    """Require a configured exact HTTPS callback and opaque confidential client."""
    if provider not in _ENDPOINTS:
        raise CalendarOAuthError("CALENDAR_OAUTH_PROVIDER_UNSUPPORTED")
    if not isinstance(client_id, str) or not _CLIENT.fullmatch(client_id):
        raise CalendarOAuthError("CALENDAR_OAUTH_CLIENT_NOT_CONFIGURED")
    if (not isinstance(client_secret, str) or not 4 <= len(client_secret) <= 8192
            or any(ord(ch) < 33 or ord(ch) > 126 for ch in client_secret)):
        raise CalendarOAuthError("CALENDAR_OAUTH_CLIENT_NOT_CONFIGURED")
    if (not isinstance(redirect_uri, str) or not redirect_uri.startswith("https://")
            or len(redirect_uri) > 1024 or "@" in redirect_uri
            or "#" in redirect_uri or "?" in redirect_uri
            or any(ord(ch) < 33 or ord(ch) > 126 for ch in redirect_uri)):
        raise CalendarOAuthError("CALENDAR_OAUTH_REDIRECT_NOT_CONFIGURED")
    from urllib.parse import urlsplit
    parsed = urlsplit(redirect_uri)
    if not parsed.hostname or parsed.port not in (None, 443) or parsed.username:
        raise CalendarOAuthError("CALENDAR_OAUTH_REDIRECT_NOT_CONFIGURED")
    return _ENDPOINTS[provider]


def pkce_challenge(verifier: str) -> str:
    """Derive RFC7636 S256 challenge; verifier never appears in auth URL."""
    if not isinstance(verifier, str) or not _PKCE.fullmatch(verifier):
        raise CalendarOAuthError("CALENDAR_OAUTH_PKCE_INVALID")
    return urlsafe_b64encode(sha256(verifier.encode("ascii")).digest()).decode("ascii").rstrip("=")


class CalendarOAuthProvider:
    """Pinned-host confidential OAuth exchange, independent of EOS authorization."""

    def __init__(self, *, provider: str, client_id: str,
                 client_secret: str, redirect_uri: str, opener=None) -> None:
        self._authorize, self._token, self._scopes = _config(
            provider, client_id, client_secret, redirect_uri)
        self.provider = provider
        self._client_id = client_id
        self._client_secret = client_secret
        self._redirect = redirect_uri
        self._opener = opener if opener is not None else build_opener(_NoOAuthRedirect())

    def authorization_url(self, *, state: str, code_challenge: str) -> str:
        """Return exact-provider consent URL without token or client secret."""
        if not isinstance(state, str) or not _STATE.fullmatch(state):
            raise CalendarOAuthError("CALENDAR_OAUTH_STATE_INVALID")
        if not isinstance(code_challenge, str) or not re.fullmatch(
                r"[A-Za-z0-9_-]{43}", code_challenge):
            raise CalendarOAuthError("CALENDAR_OAUTH_PKCE_INVALID")
        params = {
            "client_id": self._client_id, "redirect_uri": self._redirect,
            "response_type": "code", "scope": " ".join(self._scopes),
            "state": state, "code_challenge": code_challenge,
            "code_challenge_method": "S256",
        }
        if self.provider == "GOOGLE":
            params["access_type"] = "offline"
            params["prompt"] = "consent"
        else:
            params["response_mode"] = "query"
        return self._authorize + "?" + urlencode(params)

    def default_calendar_id(self, *, access_token: str) -> str:
        """Resolve calendar identity using the provider's own account token.

        Google Calendar API explicitly accepts the primary calendar alias.
        Microsoft Graph requires the actual default calendar ID; never trust a
        caller-submitted or invented ID to bind future provider event writes.
        """
        if (not isinstance(access_token, str) or not 1 <= len(access_token) <= 8192
                or any(ord(char) < 33 for char in access_token)):
            raise CalendarOAuthError("CALENDAR_OAUTH_TOKEN_INVALID")
        if self.provider == "GOOGLE":
            return "primary"
        request = Request(
            "https://graph.microsoft.com/v1.0/me/calendar",
            method="GET", headers={
                "Authorization": "Bearer " + access_token,
                "Accept": "application/json",
            })
        try:
            with self._opener.open(request, timeout=8) as response:
                if response.status != 200:
                    raise CalendarOAuthError("CALENDAR_OAUTH_CALENDAR_LOOKUP_FAILED")
                if int(response.headers.get("Content-Length", 0)) > 32768:
                    raise CalendarOAuthError("CALENDAR_OAUTH_RESPONSE_TOO_LARGE")
                data = response.read(32769)
                if len(data) > 32768:
                    raise CalendarOAuthError("CALENDAR_OAUTH_RESPONSE_TOO_LARGE")
            payload = json.loads(data)
        except CalendarOAuthError:
            raise
        except (HTTPError, URLError, TimeoutError, OSError,
                ValueError, TypeError) as error:
            raise CalendarOAuthError("CALENDAR_OAUTH_CALENDAR_LOOKUP_FAILED") from error
        identity = payload.get("id") if isinstance(payload, Mapping) else None
        if (not isinstance(identity, str) or not 1 <= len(identity) <= 240
                or any(ord(char) < 33 or ord(char) > 126 for char in identity)):
            raise CalendarOAuthError("CALENDAR_OAUTH_CALENDAR_ID_UNVERIFIED")
        return identity

    def exchange(self, *, code: str, code_verifier: str) -> dict[str, Any]:
        """Exchange code exactly once; require refresh token and granted scopes.

        Provider I/O must occur outside Mongo transaction. Caller must consume
        tenant+principal+provider state before this action and attach only in
        a separate majority Mongo transaction after verified result.
        """
        if (not isinstance(code, str) or not 8 <= len(code) <= 4096
                or any(ord(ch) < 33 or ord(ch) > 126 for ch in code)):
            raise CalendarOAuthError("CALENDAR_OAUTH_CODE_INVALID")
        pkce_challenge(code_verifier)
        form = {
            "grant_type": "authorization_code",
            "client_id": self._client_id,
            "client_secret": self._client_secret,
            "redirect_uri": self._redirect,
            "code": code,
            "code_verifier": code_verifier,
        }
        return self._token_request(form)

    def refresh_google(self, *, refresh_token: str, granted_scopes: tuple[str, ...]) -> dict[str, Any]:
        """Renew an existing Google grant; never broaden the stored consent."""
        if self.provider != "GOOGLE":
            raise CalendarOAuthError("CALENDAR_OAUTH_REFRESH_PROVIDER_UNSUPPORTED")
        if (not isinstance(refresh_token, str) or not 1 <= len(refresh_token) <= 8192
                or any(not 33 <= ord(c) <= 126 for c in refresh_token)):
            raise CalendarOAuthError("CALENDAR_OAUTH_TOKEN_INVALID")
        if (not isinstance(granted_scopes, (tuple, list))
                or any(not isinstance(scope, str) for scope in granted_scopes)
                or not set(self._scopes).issubset(granted_scopes)):
            raise CalendarOAuthError("CALENDAR_OAUTH_REQUIRED_SCOPES_MISSING")
        return self._token_request({
            "grant_type": "refresh_token", "client_id": self._client_id,
            "client_secret": self._client_secret, "refresh_token": refresh_token,
        }, previous_refresh=refresh_token, previous_scopes=tuple(granted_scopes))

    def _token_request(self, form: dict[str, str], *, previous_refresh: str | None = None,
                       previous_scopes: tuple[str, ...] = ()) -> dict[str, Any]:
        """Bounded pinned-host token request shared by authorization and renewal."""
        body = urlencode(form).encode("ascii")
        if len(body) > 16384:
            raise CalendarOAuthError("CALENDAR_OAUTH_REQUEST_TOO_LARGE")
        request = Request(self._token, data=body, method="POST",
                          headers={"Content-Type": "application/x-www-form-urlencoded",
                                   "Accept": "application/json"})
        try:
            with self._opener.open(request, timeout=8) as response:
                if response.status != 200:
                    raise CalendarOAuthError("CALENDAR_OAUTH_EXCHANGE_FAILED")
                if int(response.headers.get("Content-Length", 0)) > 32768:
                    raise CalendarOAuthError("CALENDAR_OAUTH_RESPONSE_TOO_LARGE")
                data = response.read(32769)
                if len(data) > 32768:
                    raise CalendarOAuthError("CALENDAR_OAUTH_RESPONSE_TOO_LARGE")
            payload = json.loads(data)
        except CalendarOAuthError:
            raise
        except (HTTPError, URLError, TimeoutError, OSError,
                ValueError, TypeError) as error:
            raise CalendarOAuthError("CALENDAR_OAUTH_EXCHANGE_FAILED") from error
        if not isinstance(payload, Mapping):
            raise CalendarOAuthError("CALENDAR_OAUTH_RESPONSE_INVALID")
        access, refresh = payload.get("access_token"), payload.get("refresh_token")
        if previous_refresh is not None and "refresh_token" not in payload:
            refresh = previous_refresh
        expiry = payload.get("expires_in")
        if (not isinstance(access, str) or not isinstance(refresh, str)
                or not 1 <= len(access) <= 8192
                or not 1 <= len(refresh) <= 8192
                or any(ord(c) < 33 for c in access + refresh)
                or type(expiry) is not int or not 60 <= expiry <= 86400):
            raise CalendarOAuthError("CALENDAR_OAUTH_CREDENTIALS_INCOMPLETE")
        raw_scopes = payload.get("scope")
        if previous_refresh is not None and "scope" not in payload:
            raw_scopes = " ".join(previous_scopes)
        if not isinstance(raw_scopes, str) or len(raw_scopes) > 4096:
            raise CalendarOAuthError("CALENDAR_OAUTH_SCOPES_UNVERIFIED")
        scopes = frozenset(raw_scopes.split())
        # Microsoft commonly omits offline_access from the token response's
        # "scope" string. Receipt of a real refresh_token proves the offline
        # grant was issued; Calendars.ReadWrite must still be explicit.
        if self.provider == "MICROSOFT" and refresh:
            scopes = scopes | {"offline_access"}
        if previous_refresh is not None and not scopes.issubset(previous_scopes):
            raise CalendarOAuthError("CALENDAR_OAUTH_SCOPE_EXPANSION_DENIED")
        if not set(self._scopes).issubset(scopes):
            raise CalendarOAuthError("CALENDAR_OAUTH_REQUIRED_SCOPES_MISSING")
        return {
            "access_token": access, "refresh_token": refresh,
            "granted_scopes": tuple(sorted(scopes)),
            "access_expires_at": datetime.now(timezone.utc) + timedelta(seconds=expiry),
        }


# ARTIFACT: tools/eos/saas/hr/interview_calendar_oauth_provider.py
# VERSION: v1.2.0-HR21-GOOGLE-REFRESH
# AUTHORITY BOUNDARY: No independent IAM; caller consumes state and KMS-seals credentials.
# TENANT POSTURE: Tenant and principal bound only by external EOS state registry.
# FAIL-CLOSED POSTURE: No redirects, partial scopes or missing refresh credentials.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
