"""TITLE: WILSY EOS interview calendar provider verification boundary.
VERSION: v1.3.0-HR21-BOUNDED-PANEL-SLOT-SUGGESTIONS
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Verify Google / Microsoft calendar free-busy and exact event custody
    without equating an EOS interview draft or queued invitation to provider delivery.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_calendar_provider.py
COLLABORATION / OWNERSHIP: Future independently authenticated interview-calendar
    orchestration worker; interview_session_registry remains canonical for HR state.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.3.0-HR21-BOUNDED-PANEL-SLOT-SUGGESTIONS provides a bounded panel availability suggestion contract using actual provider freebusy, never a reservation or candidate-confirmed time; requires authorized recheck.\nHISTORICAL CHANGELOG: v1.2.2-HR21-ENCODED-PATH-TRAVERSAL-DENIAL rejects decoded traversal in opaque provider paths while retaining percent-encoded legitimate Graph IDs.\nHISTORICAL CHANGELOG: v1.2.1-HR21-EXACT-CALENDAR-API-ALLOWLIST restricts bearer token usage to exact Google and Graph free-busy and event URL templates, and disallows non-ASCII opaque calendar path controls.\nHISTORICAL CHANGELOG: v1.2.0-HR21-PINNED-OAUTH-TRANSPORT adds server-only HTTPS transport with pinned provider hosts, bearer-header isolation, no redirects/retries and bounded sanitized provider responses; tenant token-vault and OAuth consent must independently authorize.\nHISTORICAL CHANGELOG: v1.1.1-HR21-OPAQUE-PROVIDER-CALENDAR-IDENTITIES admits opaque Google/Graph calendar IDs while percent-encoding URL path components; rejects control characters and unbounded provider identities.\nHISTORICAL CHANGELOG: v1.1.0-HR21-RESCHEDULE-AND-CANCEL-RECONCILIATION provides source-verified old/new event reschedule readback and cancellation request requiring independent provider reconciliation; neither implies invitation delivery.\nHISTORICAL CHANGELOG: v1.0.1-HR21-GRAPH-TIME-AND-OPAQUE-EVENT-ID supports Graph UTC dateTime+timeZone and URL-encodes opaque Graph event IDs without accepting them as tenant identities.\nHISTORICAL CHANGELOG: v1.0.0-HR21-INTERVIEW-CALENDAR-PROVIDER-CONTRACT introduces
    transport-injected Google/Microsoft availability and event verification.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No tokens, attendee names, emails, links or raw provider
    responses in safe result. External tokens remain server-side and are never logged.
TENANT BOUNDARY: Caller must authorize exact-tenant principal, panel and connected
    calendar; this adapter never grants or discovers those permissions.
AUTHORITY BOUNDARY: No status mutation, invitation delivery or auto-send capability.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns execution.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from typing import Callable, Mapping
import json
from urllib.parse import quote, unquote, urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError

_GOOGLE = "https://www.googleapis.com/calendar/v3"
_GRAPH = "https://graph.microsoft.com/v1.0"
_ID = re.compile(r"^[A-Za-z0-9._@-]{1,180}$")
_TIME_LIMIT = 8 * 3600
_PROVIDER = frozenset({"GOOGLE", "MICROSOFT"})


class CalendarProviderError(RuntimeError):
    """A typed, non-secret, closed failure, never a booking confirmation."""


@dataclass(frozen=True)
class CalendarWindow:
    starts_at: str
    ends_at: str

    def __post_init__(self):
        try:
            start = datetime.fromisoformat(self.starts_at.replace("Z", "+00:00"))
            end = datetime.fromisoformat(self.ends_at.replace("Z", "+00:00"))
        except (TypeError, ValueError) as error:
            raise CalendarProviderError("CALENDAR_TIME_INVALID") from error
        if start.tzinfo is None or end.tzinfo is None:
            raise CalendarProviderError("CALENDAR_TIMEZONE_REQUIRED")
        if start >= end or (end - start).total_seconds() > _TIME_LIMIT:
            raise CalendarProviderError("CALENDAR_WINDOW_INVALID")

    @property
    def start_utc(self) -> str:
        return datetime.fromisoformat(self.starts_at.replace("Z", "+00:00")).astimezone(
            timezone.utc).isoformat().replace("+00:00", "Z")

    @property
    def end_utc(self) -> str:
        return datetime.fromisoformat(self.ends_at.replace("Z", "+00:00")).astimezone(
            timezone.utc).isoformat().replace("+00:00", "Z")


def _identifier(value: str, code: str) -> str:
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise CalendarProviderError(code)
    return value


def _calendar_id(value: object) -> str:
    """Admit opaque provider calendar identities; URL quoting prevents path escape."""
    if not isinstance(value, str) or not 1 <= len(value) <= 1024:
        raise CalendarProviderError("CALENDAR_ID_INVALID")
    if any(not 33 <= ord(character) <= 126 for character in value):
        raise CalendarProviderError("CALENDAR_ID_INVALID")
    return value


def _response(value: object) -> Mapping[str, object]:
    if not isinstance(value, Mapping):
        raise CalendarProviderError("CALENDAR_PROVIDER_RESPONSE_INVALID")
    return value


def _calendar_window(value: object) -> tuple[datetime, datetime]:
    if not isinstance(value, Mapping):
        raise CalendarProviderError("CALENDAR_PROVIDER_TIME_MISSING")
    try:
        start_data, end_data = value["start"], value["end"]
        start = datetime.fromisoformat(str(start_data["dateTime"]).replace("Z", "+00:00"))
        end = datetime.fromisoformat(str(end_data["dateTime"]).replace("Z", "+00:00"))
        # Graph returns timezone-less dateTime alongside explicit timeZone="UTC".
        if start.tzinfo is None and start_data.get("timeZone") == "UTC":
            start = start.replace(tzinfo=timezone.utc)
        if end.tzinfo is None and end_data.get("timeZone") == "UTC":
            end = end.replace(tzinfo=timezone.utc)
        if start.tzinfo is None or end.tzinfo is None:
            raise ValueError("timezone required")
        return start.astimezone(timezone.utc), end.astimezone(timezone.utc)
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        raise CalendarProviderError("CALENDAR_PROVIDER_TIME_INVALID") from error


def _utc(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


class _NoExternalRedirect(HTTPRedirectHandler):
    """Forbid bearer-token forwarding across any HTTP redirect."""

    def redirect_request(self, request, fp, code, msg, headers, newurl):
        raise CalendarProviderError("CALENDAR_PROVIDER_REDIRECT_DENIED")


class AuthenticatedCalendarHTTPTransport:
    """Pinned HTTPS connector, never a credential store or authorization grant.

    Construct only after EOS verifies exact tenant, active calendar consent,
    delegated provider scope and credentials from its encrypted token vault.
    The access token is held in process memory and never returned to clients.
    No redirect, user-defined host, arbitrary HTTP method, auth-header
    override or unbounded response is permitted.
    """

    def __init__(self, *, provider: str, access_token: str, opener=None):
        if provider not in _PROVIDER:
            raise CalendarProviderError("CALENDAR_PROVIDER_UNSUPPORTED")
        if (not isinstance(access_token, str) or not access_token
                or len(access_token) > 8192 or any(ord(ch) < 33 for ch in access_token)):
            raise CalendarProviderError("CALENDAR_PROVIDER_TOKEN_REQUIRED")
        self.provider=provider
        self._access_token=access_token
        self._opener=opener if opener is not None else build_opener(_NoExternalRedirect())

    def __call__(self, method: str, url: str, *,
                 body: Mapping[str, object] | None = None,
                 headers: Mapping[str, str] | None = None) -> Mapping[str, object]:
        """Execute exactly one authorized provider operation, no auto-retry."""
        if method not in {"GET","POST","PATCH","DELETE"}:
            raise CalendarProviderError("CALENDAR_PROVIDER_METHOD_DENIED")
        if headers:
            raise CalendarProviderError("CALENDAR_PROVIDER_HEADER_OVERRIDE_DENIED")
        parts=urlsplit(url)
        expected="www.googleapis.com" if self.provider=="GOOGLE" else "graph.microsoft.com"
        if (parts.scheme!="https" or parts.netloc!=expected or
                parts.username is not None or parts.password is not None or
                parts.fragment or not isinstance(parts.path,str)):
            raise CalendarProviderError("CALENDAR_PROVIDER_HOST_DENIED")
        prefix="/calendar/v3/" if self.provider=="GOOGLE" else "/v1.0/"
        if not parts.path.startswith(prefix):
            raise CalendarProviderError("CALENDAR_PROVIDER_PATH_DENIED")
        route=parts.path[len(prefix):]
        valid=(route=="freeBusy" or bool(re.fullmatch(
            r"calendars/[^/]+/events(?:/[^/]+)?",route))) if self.provider=="GOOGLE" else (
            route=="me/calendar/getSchedule" or bool(re.fullmatch(
                r"me/calendars/[^/]+/events(?:/[^/]+)?",route)))
        decoded_route=unquote(route)
        if not valid or "//" in route or ".." in decoded_route or any(
                not 33 <= ord(char) <= 126 for char in decoded_route):
            raise CalendarProviderError("CALENDAR_PROVIDER_PATH_DENIED")
        if parts.query not in {"","sendUpdates=none"}:
            raise CalendarProviderError("CALENDAR_PROVIDER_QUERY_DENIED")
        if method in {"GET","DELETE"} and body is not None:
            raise CalendarProviderError("CALENDAR_PROVIDER_BODY_DENIED")
        try:
            encoded=json.dumps(body,separators=(",",":"),ensure_ascii=True).encode("utf-8") if body is not None else None
            if encoded is not None and len(encoded)>65536:
                raise CalendarProviderError("CALENDAR_PROVIDER_BODY_TOO_LARGE")
            request=Request(url,data=encoded,method=method,headers={
                "Authorization":"Bearer "+self._access_token,
                "Accept":"application/json",
                **({"Content-Type":"application/json"} if encoded is not None else {}),
            })
            with self._opener.open(request,timeout=10) as response:
                raw=response.read(131073)
                if len(raw)>131072:
                    raise CalendarProviderError("CALENDAR_PROVIDER_RESPONSE_TOO_LARGE")
                if not raw:
                    return {}
                return _response(json.loads(raw.decode("utf-8")))
        except CalendarProviderError:
            raise
        except HTTPError as error:
            # Never forward external response bodies, URL, token or PII to EOS/UI.
            if error.code in {401,403}:
                raise CalendarProviderError("CALENDAR_PROVIDER_AUTHORIZATION_DENIED") from error
            if error.code in {404,409,412,429}:
                raise CalendarProviderError("CALENDAR_PROVIDER_RECONCILIATION_REQUIRED") from error
            raise CalendarProviderError("CALENDAR_PROVIDER_UNAVAILABLE") from error
        except (URLError,TimeoutError,OSError,ValueError,UnicodeError) as error:
            raise CalendarProviderError("CALENDAR_PROVIDER_UNAVAILABLE") from error


class CalendarProvider:
    """Pinned-host API contract; authenticated transport must supply OAuth token.

    transport(method, absolute_url, *, body=None, headers=None) must return
    the provider's JSON body or raise on HTTP/network failure. Do not retry
    uncertain writes automatically: reconcile the provider identity first.
    No HTTP auth or account access is invented by this adapter.
    """

    def __init__(self, *, provider: str, transport: Callable):
        if provider not in _PROVIDER:
            raise CalendarProviderError("CALENDAR_PROVIDER_UNSUPPORTED")
        if not callable(transport):
            raise CalendarProviderError("CALENDAR_AUTHENTICATED_TRANSPORT_REQUIRED")
        self.provider = provider
        self._transport = transport

    def check_availability(self, *, calendar_ids: tuple[str, ...],
                           window: CalendarWindow) -> dict[str, object]:
        """Return evidence only if EVERY required connected calendar is free."""
        if not isinstance(window, CalendarWindow):
            raise CalendarProviderError("CALENDAR_WINDOW_REQUIRED")
        if not isinstance(calendar_ids, tuple) or not 1 <= len(calendar_ids) <= 12:
            raise CalendarProviderError("CALENDAR_PANEL_CALENDARS_REQUIRED")
        calendars = tuple(_calendar_id(item) for item in calendar_ids)
        if len(set(calendars)) != len(calendars):
            raise CalendarProviderError("CALENDAR_DUPLICATE_ID")
        try:
            if self.provider == "GOOGLE":
                result = _response(self._transport(
                    "POST", "https://www.googleapis.com/calendar/v3/freeBusy",
                    body={"timeMin":window.start_utc, "timeMax":window.end_utc,
                          "items":[{"id":item} for item in calendars]},
                ))
                records = _response(result.get("calendars"))
                if set(records) != set(calendars):
                    raise CalendarProviderError("CALENDAR_AVAILABILITY_INCOMPLETE")
                for item in calendars:
                    row = _response(records[item])
                    if row.get("errors") or not isinstance(row.get("busy"), list):
                        raise CalendarProviderError("CALENDAR_AVAILABILITY_UNVERIFIED")
                    for busy in row["busy"]:
                        if not isinstance(busy, Mapping):
                            raise CalendarProviderError("CALENDAR_AVAILABILITY_UNVERIFIED")
                        overlap = not (_utc(str(busy["end"])) <= _utc(window.start_utc)
                                       or _utc(str(busy["start"])) >= _utc(window.end_utc))
                        if overlap:
                            return {"status":"BUSY", "provider":self.provider,
                                    "calendar_count":len(calendars)}
            else:
                result = _response(self._transport(
                    "POST", "https://graph.microsoft.com/v1.0/me/calendar/getSchedule",
                    body={"schedules":list(calendars),
                          "startTime":{"dateTime":window.start_utc,"timeZone":"UTC"},
                          "endTime":{"dateTime":window.end_utc,"timeZone":"UTC"},
                          "availabilityViewInterval":15},
                ))
                values = result.get("value")
                if not isinstance(values, list) or len(values) != len(calendars):
                    raise CalendarProviderError("CALENDAR_AVAILABILITY_INCOMPLETE")
                seen = set()
                for row in values:
                    row = _response(row)
                    target = row.get("scheduleId")
                    if target not in calendars or target in seen:
                        raise CalendarProviderError("CALENDAR_AVAILABILITY_UNVERIFIED")
                    seen.add(target)
                    if row.get("error") or not isinstance(row.get("scheduleItems"), list):
                        raise CalendarProviderError("CALENDAR_AVAILABILITY_UNVERIFIED")
                    for item in row["scheduleItems"]:
                        if not isinstance(item, Mapping) or not isinstance(item.get("status"), str):
                            raise CalendarProviderError("CALENDAR_AVAILABILITY_UNVERIFIED")
                        if item["status"].lower() not in {"free","workingelsewhere"}:
                            return {"status":"BUSY", "provider":self.provider,
                                    "calendar_count":len(calendars)}
                if seen != set(calendars):
                    raise CalendarProviderError("CALENDAR_AVAILABILITY_INCOMPLETE")
        except CalendarProviderError:
            raise
        except (KeyError, ValueError, TypeError) as error:
            raise CalendarProviderError("CALENDAR_AVAILABILITY_UNVERIFIED") from error
        except Exception as error:
            raise CalendarProviderError("CALENDAR_PROVIDER_UNAVAILABLE") from error
        return {"status":"FREE_VERIFIED_AT_CHECK", "provider":self.provider,
                "calendar_count":len(calendars)}

    def suggest_slots(self, *, calendar_ids: tuple[str,...],
                      earliest: datetime, latest: datetime,
                      duration_minutes: int = 60, step_minutes: int = 30,
                      max_suggestions: int = 5) -> dict[str,object]:
        """Find a bounded set of panel-only free windows.

        These are observations, not holds, candidate availability or offered
        meeting times. Caller must provide a consented candidate window and
        recheck all sources before creating any EOS interview reservation.
        """
        if (not isinstance(earliest,datetime) or not isinstance(latest,datetime)
                or earliest.tzinfo is None or latest.tzinfo is None
                or earliest >= latest
                or (latest-earliest)>timedelta(days=7)):
            raise CalendarProviderError("CALENDAR_SEARCH_WINDOW_INVALID")
        if (type(duration_minutes) is not int or duration_minutes not in {30,45,60,90,120}
                or type(step_minutes) is not int or step_minutes not in {15,30,60}
                or type(max_suggestions) is not int or not 1<=max_suggestions<=5):
            raise CalendarProviderError("CALENDAR_SEARCH_POLICY_INVALID")
        windows=[]
        cursor=earliest.astimezone(timezone.utc)
        upper=latest.astimezone(timezone.utc)
        checked=0
        while cursor+timedelta(minutes=duration_minutes)<=upper and checked<48:
            end=cursor+timedelta(minutes=duration_minutes)
            window=CalendarWindow(cursor.isoformat(),end.isoformat())
            observed=self.check_availability(calendar_ids=calendar_ids,window=window)
            checked+=1
            if observed["status"]=="FREE_VERIFIED_AT_CHECK":
                windows.append({"starts_at":window.start_utc,"ends_at":window.end_utc,
                                "availability":"PANEL_FREE_AT_CHECK"})
                if len(windows)>=max_suggestions:
                    break
            cursor=cursor+timedelta(minutes=step_minutes)
        return {"status":"PANEL_SUGGESTIONS_UNCONFIRMED","provider":self.provider,
                "windows":windows,"checked_windows":checked,
                "requires_candidate_availability":True,
                "requires_authorized_recheck":True}

    @staticmethod
    def correlation(*, tenant_id: str, interview_id: str, revision: int) -> str:
        """Opaque deterministic idempotency identity, excluding any candidate PII."""
        _identifier(tenant_id, "CALENDAR_TENANT_REQUIRED")
        _identifier(interview_id, "CALENDAR_INTERVIEW_REQUIRED")
        if type(revision) is not int or revision < 1:
            raise CalendarProviderError("CALENDAR_REVISION_INVALID")
        return hashlib.sha256(
            f"{tenant_id}:{interview_id}:{revision}".encode("utf-8")).hexdigest()

    def create_and_readback(self, *, calendar_id: str, window: CalendarWindow,
                            correlation: str, summary: str = "Interview") -> dict[str, object]:
        """Create a private event with notifications disabled, verify exact readback.

        Caller must recheck availability and hold an EOS concurrency lease
        before this call. Reconcile uncertain provider failures independently.
        No candidate/attendee email or video-link payload may enter this method.
        """
        calendar = _calendar_id(calendar_id)
        if not isinstance(window, CalendarWindow):
            raise CalendarProviderError("CALENDAR_WINDOW_REQUIRED")
        if not isinstance(correlation, str) or not re.fullmatch(r"[0-9a-f]{64}", correlation):
            raise CalendarProviderError("CALENDAR_CORRELATION_INVALID")
        if summary != "Interview":
            raise CalendarProviderError("CALENDAR_EVENT_TITLE_UNSAFE")
        try:
            if self.provider == "GOOGLE":
                event_id = correlation[:32]
                base = f"{_GOOGLE}/calendars/{quote(calendar,safe='')}/events"
                created = _response(self._transport(
                    "POST", base + "?sendUpdates=none",
                    body={"id":event_id, "summary":summary, "visibility":"private",
                          "attendees":[], "start":{"dateTime":window.start_utc},
                          "end":{"dateTime":window.end_utc}},
                ))
                identity = created.get("id")
                if identity != event_id:
                    raise CalendarProviderError("CALENDAR_EVENT_IDENTITY_MISMATCH")
                actual = _response(self._transport("GET",base+"/"+quote(event_id,safe="")))
            else:
                base = f"{_GRAPH}/me/calendars/{quote(calendar,safe='')}/events"
                created = _response(self._transport(
                    "POST",base,
                    body={"subject":summary,"sensitivity":"private",
                          "transactionId":correlation,"attendees":[],
                          "start":{"dateTime":window.start_utc,"timeZone":"UTC"},
                          "end":{"dateTime":window.end_utc,"timeZone":"UTC"}},
                ))
                identity = created.get("id")
                if not isinstance(identity, str) or not 1 <= len(identity) <= 1024:
                    raise CalendarProviderError("CALENDAR_EVENT_IDENTITY_INVALID")
                actual = _response(self._transport("GET",base+"/"+quote(identity,safe="")))
                if actual.get("transactionId") != correlation:
                    raise CalendarProviderError("CALENDAR_EVENT_CORRELATION_MISMATCH")
            if actual.get("id") != identity or actual.get("isCancelled") is True:
                raise CalendarProviderError("CALENDAR_EVENT_IDENTITY_MISMATCH")
            first,last = _calendar_window(actual)
            if first != _utc(window.start_utc) or last != _utc(window.end_utc):
                raise CalendarProviderError("CALENDAR_EVENT_TIME_MISMATCH")
            if self.provider == "GOOGLE" and actual.get("status") == "cancelled":
                raise CalendarProviderError("CALENDAR_EVENT_CANCELLED")
        except CalendarProviderError:
            raise
        except Exception as error:
            raise CalendarProviderError("CALENDAR_PROVIDER_UNCERTAIN_RECONCILE") from error
        return {"status":"PROVIDER_EVENT_READBACK_VERIFIED",
                "provider":self.provider,"event_id":identity,
                "correlation":correlation,"starts_at":window.start_utc,
                "ends_at":window.end_utc}


    def reschedule_and_readback(self, *, calendar_id: str, event_id: str,
                                correlation: str, prior_window: CalendarWindow,
                                next_window: CalendarWindow) -> dict[str, object]:
        """Update a previously verified event; read both prior and new exact times.

        The caller must hold a durable EOS interview-revision lease, recheck
        current panel free-busy, and independently authorize replacement.
        On ambiguous PATCH response, do not repeat it; reconcile by provider GET.
        """
        calendar = _calendar_id(calendar_id)
        if not isinstance(event_id, str) or not 1 <= len(event_id) <= 1024:
            raise CalendarProviderError("CALENDAR_EVENT_IDENTITY_INVALID")
        if not isinstance(prior_window, CalendarWindow) or not isinstance(next_window, CalendarWindow):
            raise CalendarProviderError("CALENDAR_WINDOW_REQUIRED")
        if not isinstance(correlation, str) or not re.fullmatch(r"[0-9a-f]{64}", correlation):
            raise CalendarProviderError("CALENDAR_CORRELATION_INVALID")
        if self.provider == "GOOGLE" and event_id != correlation[:32]:
            raise CalendarProviderError("CALENDAR_EVENT_IDENTITY_MISMATCH")
        base = (f"{_GOOGLE}/calendars/{quote(calendar,safe='')}/events/"
                if self.provider == "GOOGLE" else
                f"{_GRAPH}/me/calendars/{quote(calendar,safe='')}/events/")
        url = base + quote(event_id,safe="")
        try:
            before = _response(self._transport("GET",url))
            if before.get("id") != event_id:
                raise CalendarProviderError("CALENDAR_EVENT_IDENTITY_MISMATCH")
            if self.provider == "MICROSOFT" and before.get("transactionId") != correlation:
                raise CalendarProviderError("CALENDAR_EVENT_CORRELATION_MISMATCH")
            original = _calendar_window(before)
            if original != (_utc(prior_window.start_utc),_utc(prior_window.end_utc)):
                raise CalendarProviderError("CALENDAR_EVENT_STALE_REVISION")
            if self.provider == "GOOGLE":
                payload = {"start":{"dateTime":next_window.start_utc},
                           "end":{"dateTime":next_window.end_utc}}
                self._transport("PATCH",url+"?sendUpdates=none",body=payload)
            else:
                payload = {"start":{"dateTime":next_window.start_utc,"timeZone":"UTC"},
                           "end":{"dateTime":next_window.end_utc,"timeZone":"UTC"}}
                self._transport("PATCH",url,body=payload)
            after = _response(self._transport("GET",url))
            if after.get("id") != event_id or (
                self.provider == "MICROSOFT" and after.get("transactionId") != correlation):
                raise CalendarProviderError("CALENDAR_EVENT_IDENTITY_MISMATCH")
            if _calendar_window(after) != (_utc(next_window.start_utc),_utc(next_window.end_utc)):
                raise CalendarProviderError("CALENDAR_EVENT_TIME_MISMATCH")
        except CalendarProviderError:
            raise
        except Exception as error:
            raise CalendarProviderError("CALENDAR_PROVIDER_UNCERTAIN_RECONCILE") from error
        return {"status":"PROVIDER_RESCHEDULE_READBACK_VERIFIED",
                "provider":self.provider,"event_id":event_id,
                "correlation":correlation,"starts_at":next_window.start_utc,
                "ends_at":next_window.end_utc}

    def request_cancellation(self, *, calendar_id: str, event_id: str,
                             correlation: str) -> dict[str, object]:
        """Send cancellation intent only; never claim completion from HTTP success.

        Cancellation requires separate provider readback/reconciliation. For
        Google this is a non-notifying cancelled-status patch. For Graph the
        caller must independently re-read authoritative provider absence
        after DELETE; a successful HTTP response is not durable EOS truth.
        """
        calendar = _calendar_id(calendar_id)
        if not isinstance(event_id, str) or not 1 <= len(event_id) <= 1024:
            raise CalendarProviderError("CALENDAR_EVENT_IDENTITY_INVALID")
        if not isinstance(correlation, str) or not re.fullmatch(r"[0-9a-f]{64}", correlation):
            raise CalendarProviderError("CALENDAR_CORRELATION_INVALID")
        if self.provider == "GOOGLE" and event_id != correlation[:32]:
            raise CalendarProviderError("CALENDAR_EVENT_IDENTITY_MISMATCH")
        base = (f"{_GOOGLE}/calendars/{quote(calendar,safe='')}/events/"
                if self.provider == "GOOGLE" else
                f"{_GRAPH}/me/calendars/{quote(calendar,safe='')}/events/")
        url=base+quote(event_id,safe="")
        try:
            observed = _response(self._transport("GET",url))
            if observed.get("id") != event_id or (
                self.provider == "MICROSOFT" and observed.get("transactionId") != correlation):
                raise CalendarProviderError("CALENDAR_EVENT_IDENTITY_MISMATCH")
            if self.provider == "GOOGLE":
                self._transport("PATCH",url+"?sendUpdates=none",body={"status":"cancelled"})
            else:
                self._transport("DELETE",url)
        except CalendarProviderError:
            raise
        except Exception as error:
            raise CalendarProviderError("CALENDAR_PROVIDER_UNCERTAIN_RECONCILE") from error
        return {"status":"CANCELLATION_REQUESTED_RECONCILIATION_REQUIRED",
                "provider":self.provider,"event_id":event_id,
                "correlation":correlation}


# ARTIFACT: tools/eos/saas/hr/interview_calendar_provider.py
# VERSION: v1.3.0-HR21-BOUNDED-PANEL-SLOT-SUGGESTIONS
# AUTHORITY BOUNDARY: No externally authenticated provider call without caller.
# TENANT POSTURE: Opaque correlation; exact-tenant admission performed by caller.
# FAIL-CLOSED POSTURE: No calendar confirmed without exact event readback.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
