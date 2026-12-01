"""TITLE: WILSY HR21 Interview Calendar Provider Isolation Certificate.
VERSION: v1.3.0-HR21-BOUNDED-SUGGESTION-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Exercise deterministic provider contracts without OAuth credentials,
    live internet, real candidate identity or fabricated scheduling.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_interview_calendar_provider.py
COLLABORATION / OWNERSHIP: interview_calendar_provider and HR19 workflow CI.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.3.0-HR21-BOUNDED-SUGGESTION-CERT tests genuine provider-backed panel suggestions, bounded horizons and explicit unconfirmed candidate/hold truth.\nHISTORICAL CHANGELOG: v1.2.1-HR21-ACTUAL-CONTROL-CHARACTER-NEGATIVE supplies a real control-character candidate for the opaque calendar ID denial, not a literal escaped backslash.\nHISTORICAL CHANGELOG: v1.2.0-HR21-REAL-HTTPS-TRANSPORT-SECURITY-CERT asserts real Python HTTP transport pins hosts/routes, isolates OAuth bearer tokens, disallows redirects/headers and never emits credentials.\nHISTORICAL CHANGELOG: v1.1.1-HR21-OPAQUE-GRAPH-CALENDAR-CERT tests Graph opaque calendar identity URL quoting and rejects control/newline provider IDs.\nHISTORICAL CHANGELOG: v1.1.0-HR21-RESCHEDULE-CANCEL-TRUTH-CERT checks source-time stale denial, two-read exact reschedule and cancellation intent without invented provider confirmation.\nHISTORICAL CHANGELOG: v1.0.0-HR21-REAL-API-CONTRACT-NEGATIVE-CERT verifies
    Google/Graph freebusy and event readback positive/negative trust.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic opaque values, no OAuth, PII or network.
TENANT BOUNDARY: Provider bridge must never create authorization.
AUTHORITY BOUNDARY: Cannot equate calendar event readback with interview admission.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
import io
import json
from datetime import datetime,timezone,timedelta
from urllib.request import Request
import pytest

from tools.eos.saas.hr.interview_calendar_provider import (
    CalendarProvider, CalendarProviderError, CalendarWindow, AuthenticatedCalendarHTTPTransport,
)

WINDOW = CalendarWindow("2026-12-10T08:00:00+02:00",
                        "2026-12-10T09:00:00+02:00")
CORRELATION = CalendarProvider.correlation(
    tenant_id="TENANT-1",interview_id="IVS-ABCDEF",revision=2)


def test_window_requires_real_offset_bounded_interview():
    for start,end in (
        ("2026-12-10T08:00:00","2026-12-10T09:00:00"),
        ("2026-12-10T09:00:00+02:00","2026-12-10T08:00:00+02:00"),
        ("2026-12-10T08:00:00+02:00","2026-12-11T09:00:00+02:00"),
    ):
        with pytest.raises(CalendarProviderError):
            CalendarWindow(start,end)
    assert WINDOW.start_utc == "2026-12-10T06:00:00Z"
    assert WINDOW.end_utc == "2026-12-10T07:00:00Z"


def test_google_all_calendars_must_return_free():
    calls=[]
    def transport(method,url,*,body=None,headers=None):
        calls.append((method,url,body))
        return {"calendars":{
            "reviewer@example.invalid":{"busy":[]},
            "panel@example.invalid":{"busy":[]},
        }}
    provider=CalendarProvider(provider="GOOGLE",transport=transport)
    result=provider.check_availability(
        calendar_ids=("reviewer@example.invalid","panel@example.invalid"),window=WINDOW)
    assert result == {"status":"FREE_VERIFIED_AT_CHECK","provider":"GOOGLE","calendar_count":2}
    assert calls[0][0]=="POST"
    assert calls[0][1]=="https://www.googleapis.com/calendar/v3/freeBusy"
    assert calls[0][2]["timeMin"]=="2026-12-10T06:00:00Z"


def test_google_busy_or_incomplete_or_errors_fail_closed():
    def call(payload):
        return CalendarProvider(provider="GOOGLE",transport=lambda *args,**kw:payload
        ).check_availability(calendar_ids=("p@example.invalid",),window=WINDOW)
    assert call({"calendars":{"p@example.invalid":{"busy":[
        {"start":"2026-12-10T06:30:00Z","end":"2026-12-10T06:40:00Z"}]}}})["status"]=="BUSY"
    for value in ({"calendars":{}},
                  {"calendars":{"p@example.invalid":{"errors":[{"reason":"notFound"}]}}},
                  {"calendars":{"p@example.invalid":{}}}):
        with pytest.raises(CalendarProviderError):
            call(value)


def test_microsoft_schedule_requires_exact_and_free_response():
    calls=[]
    def free(method,url,*,body=None,headers=None):
        calls.append((method,url,body))
        return {"value":[{"scheduleId":"reviewer@example.invalid","scheduleItems":[]}]}
    provider=CalendarProvider(provider="MICROSOFT",transport=free)
    assert provider.check_availability(calendar_ids=("reviewer@example.invalid",),window=WINDOW
        )["status"]=="FREE_VERIFIED_AT_CHECK"
    assert calls[0][1]=="https://graph.microsoft.com/v1.0/me/calendar/getSchedule"
    provider_busy=CalendarProvider(provider="MICROSOFT",transport=lambda *a,**k:{
        "value":[{"scheduleId":"reviewer@example.invalid",
                  "scheduleItems":[{"status":"busy"}]}]})
    assert provider_busy.check_availability(
        calendar_ids=("reviewer@example.invalid",),window=WINDOW)["status"]=="BUSY"
    provider_unknown=CalendarProvider(provider="MICROSOFT",transport=lambda *a,**k:{
        "value":[{"scheduleId":"other@example.invalid","scheduleItems":[]}]})
    with pytest.raises(CalendarProviderError,match="CALENDAR_AVAILABILITY_UNVERIFIED"):
        provider_unknown.check_availability(
            calendar_ids=("reviewer@example.invalid",),window=WINDOW)


def test_unavailable_provider_does_not_claim_free():
    provider=CalendarProvider(provider="GOOGLE",transport=lambda *a,**k:
        (_ for _ in ()).throw(TimeoutError("synthetic failure")))
    with pytest.raises(CalendarProviderError,match="CALENDAR_PROVIDER_UNAVAILABLE"):
        provider.check_availability(calendar_ids=("panel@example.invalid",),window=WINDOW)


def test_calendar_identity_is_tenant_and_revision_bound():
    assert CORRELATION != CalendarProvider.correlation(
        tenant_id="TENANT-2",interview_id="IVS-ABCDEF",revision=2)
    assert CORRELATION != CalendarProvider.correlation(
        tenant_id="TENANT-1",interview_id="IVS-ABCDEF",revision=3)
    with pytest.raises(CalendarProviderError):
        CalendarProvider.correlation(tenant_id="TENANT-1",interview_id="IVS-ABCDEF",revision=True)


def test_google_create_requires_exact_event_readback_and_no_notifications():
    calls=[]
    def transport(method,url,*,body=None,headers=None):
        calls.append((method,url,body))
        event_id=CORRELATION[:32]
        if method=="POST":
            return {"id":event_id}
        return {"id":event_id,"status":"confirmed",
                "start":{"dateTime":WINDOW.start_utc},
                "end":{"dateTime":WINDOW.end_utc}}
    provider=CalendarProvider(provider="GOOGLE",transport=transport)
    result=provider.create_and_readback(
        calendar_id="reviewer@example.invalid",window=WINDOW,correlation=CORRELATION)
    assert result["status"]=="PROVIDER_EVENT_READBACK_VERIFIED"
    assert result["event_id"]==CORRELATION[:32]
    assert "sendUpdates=none" in calls[0][1]
    assert calls[0][2]["attendees"]==[]
    assert calls[0][2]["visibility"]=="private"


def test_opaque_graph_calendar_identity_url_encoded_and_control_denied():
    seen=[]
    calendar_id="AAMkAGopaque+calendar/id=="
    def transport(method,url,*,body=None,headers=None):
        seen.append(url)
        return {"value":[{"scheduleId":calendar_id,"scheduleItems":[]}]}
    provider=CalendarProvider(provider="MICROSOFT",transport=transport)
    assert provider.check_availability(calendar_ids=(calendar_id,),window=WINDOW)["status"]=="FREE_VERIFIED_AT_CHECK"
    def events(method,url,*,body=None,headers=None):
        seen.append(url)
        if method=="POST":
            return {"id":"opaque+event/id=="}
        return {"id":"opaque+event/id==","transactionId":CORRELATION,
                "start":{"dateTime":"2026-12-10T06:00:00","timeZone":"UTC"},
                "end":{"dateTime":"2026-12-10T07:00:00","timeZone":"UTC"}}
    result=CalendarProvider(provider="MICROSOFT",transport=events).create_and_readback(
        calendar_id=calendar_id,window=WINDOW,correlation=CORRELATION)
    assert result["status"]=="PROVIDER_EVENT_READBACK_VERIFIED"
    assert "%2B" in seen[1] and "%2F" in seen[1] and "%3D" in seen[1]
    with pytest.raises(CalendarProviderError,match="CALENDAR_ID_INVALID"):
        provider.check_availability(calendar_ids=("bad"+chr(10)+"calendar",),window=WINDOW)


def test_microsoft_event_exact_opaque_identity_utc_and_transaction():
    event_id="AAAs+abc/def=="
    def transport(method,url,*,body=None,headers=None):
        if method=="POST":
            assert body["transactionId"]==CORRELATION
            assert body["attendees"]==[]
            return {"id":event_id}
        assert "%2B" in url and "%2F" in url and "%3D" in url
        return {"id":event_id,"transactionId":CORRELATION,
                "start":{"dateTime":"2026-12-10T06:00:00","timeZone":"UTC"},
                "end":{"dateTime":"2026-12-10T07:00:00","timeZone":"UTC"}}
    result=CalendarProvider(provider="MICROSOFT",transport=transport).create_and_readback(
        calendar_id="reviewer@example.invalid",window=WINDOW,correlation=CORRELATION)
    assert result["status"]=="PROVIDER_EVENT_READBACK_VERIFIED"


@pytest.mark.parametrize("provider,response",[
    ("GOOGLE",{"id":"spoof","start":{"dateTime":WINDOW.start_utc},
               "end":{"dateTime":WINDOW.end_utc}}),
    ("GOOGLE",{"id":CORRELATION[:32],"start":{"dateTime":WINDOW.start_utc},
               "end":{"dateTime":"2026-12-10T08:00:00Z"}}),
    ("MICROSOFT",{"id":"opaque","transactionId":"wrong",
                  "start":{"dateTime":WINDOW.start_utc},
                  "end":{"dateTime":WINDOW.end_utc}}),
])
def test_event_mismatch_never_claims_readback(provider,response):
    def transport(method,url,*,body=None,headers=None):
        if method=="POST":
            return {"id":CORRELATION[:32] if provider=="GOOGLE" else "opaque"}
        return response
    with pytest.raises(CalendarProviderError):
        CalendarProvider(provider=provider,transport=transport).create_and_readback(
            calendar_id="reviewer@example.invalid",window=WINDOW,correlation=CORRELATION)


def test_uncertain_create_remains_undelivered_and_not_retried():
    calls=[]
    def transport(method,url,*,body=None,headers=None):
        calls.append(method)
        raise TimeoutError("provider acknowledgement lost")
    provider=CalendarProvider(provider="GOOGLE",transport=transport)
    with pytest.raises(CalendarProviderError,match="CALENDAR_PROVIDER_UNCERTAIN_RECONCILE"):
        provider.create_and_readback(calendar_id="reviewer@example.invalid",
                                     window=WINDOW,correlation=CORRELATION)
    assert calls==["POST"]


def test_forbidden_client_summary_prevents_candidate_pii_disclosure():
    provider=CalendarProvider(provider="GOOGLE",transport=lambda *a,**k:{})
    with pytest.raises(CalendarProviderError,match="CALENDAR_EVENT_TITLE_UNSAFE"):
        provider.create_and_readback(calendar_id="reviewer@example.invalid",
            window=WINDOW,correlation=CORRELATION,summary="Candidate full name")


def test_google_reschedule_checks_prior_identity_and_new_readback():
    next_window=CalendarWindow("2026-12-10T10:00:00+02:00",
                               "2026-12-10T11:00:00+02:00")
    calls=[]
    def transport(method,url,*,body=None,headers=None):
        calls.append((method,url))
        if method=="PATCH":
            assert "sendUpdates=none" in url
            return {"id":CORRELATION[:32]}
        window=WINDOW if not any(row[0]=="PATCH" for row in calls) else next_window
        return {"id":CORRELATION[:32],"start":{"dateTime":window.start_utc},
                "end":{"dateTime":window.end_utc}}
    result=CalendarProvider(provider="GOOGLE",transport=transport).reschedule_and_readback(
        calendar_id="reviewer@example.invalid",event_id=CORRELATION[:32],
        correlation=CORRELATION,prior_window=WINDOW,next_window=next_window)
    assert result["status"]=="PROVIDER_RESCHEDULE_READBACK_VERIFIED"
    assert [x[0] for x in calls]==["GET","PATCH","GET"]


def test_stale_reschedule_never_writes_over_provider_time():
    calls=[]
    def transport(method,url,*,body=None,headers=None):
        calls.append(method)
        return {"id":CORRELATION[:32],
                "start":{"dateTime":"2026-12-10T05:00:00Z"},
                "end":{"dateTime":"2026-12-10T06:00:00Z"}}
    with pytest.raises(CalendarProviderError,match="CALENDAR_EVENT_STALE_REVISION"):
        CalendarProvider(provider="GOOGLE",transport=transport).reschedule_and_readback(
            calendar_id="reviewer@example.invalid",event_id=CORRELATION[:32],
            correlation=CORRELATION,prior_window=WINDOW,next_window=WINDOW)
    assert calls==["GET"]


def test_microsoft_cancellation_never_claims_provider_deleted():
    calls=[]
    def transport(method,url,*,body=None,headers=None):
        calls.append((method,url))
        if method=="GET":
            return {"id":"Opaque+Id/==","transactionId":CORRELATION}
        return None
    result=CalendarProvider(provider="MICROSOFT",transport=transport).request_cancellation(
        calendar_id="reviewer@example.invalid",event_id="Opaque+Id/==",
        correlation=CORRELATION)
    assert result["status"]=="CANCELLATION_REQUESTED_RECONCILIATION_REQUIRED"
    assert [row[0] for row in calls]==["GET","DELETE"]
    assert "%2F" in calls[1][1]


def test_google_cancellation_issues_no_attendee_notifications():
    calls=[]
    def transport(method,url,*,body=None,headers=None):
        calls.append((method,url,body))
        if method=="GET":
            return {"id":CORRELATION[:32]}
        return {"id":CORRELATION[:32]}
    result=CalendarProvider(provider="GOOGLE",transport=transport).request_cancellation(
        calendar_id="reviewer@example.invalid",event_id=CORRELATION[:32],
        correlation=CORRELATION)
    assert result["status"]=="CANCELLATION_REQUESTED_RECONCILIATION_REQUIRED"
    assert calls[1][0]=="PATCH"
    assert calls[1][2]=={"status":"cancelled"}
    assert "sendUpdates=none" in calls[1][1]


class FakeHTTPResponse:
    def __init__(self,payload):
        self._response=io.BytesIO(json.dumps(payload).encode("utf-8"))
    def read(self,count):
        return self._response.read(count)
    def __enter__(self):
        return self
    def __exit__(self,*args):
        return False


class FakeHTTP:
    def __init__(self):
        self.calls=[]
    def open(self,request: Request,timeout: int):
        self.calls.append((request,timeout))
        return FakeHTTPResponse({"calendars":{"reviewer@example.invalid":{"busy":[]}}})


def test_real_http_transport_pin_and_bearer_private():
    fake=FakeHTTP()
    t=AuthenticatedCalendarHTTPTransport(provider="GOOGLE",
        access_token="synthetic-secret-never-in-results",opener=fake)
    result=CalendarProvider(provider="GOOGLE",transport=t).check_availability(
        calendar_ids=("reviewer@example.invalid",),window=WINDOW)
    assert result["status"]=="FREE_VERIFIED_AT_CHECK"
    request,timeout=fake.calls[0]
    assert request.full_url=="https://www.googleapis.com/calendar/v3/freeBusy"
    assert timeout==10
    assert request.get_header("Authorization")=="Bearer synthetic-secret-never-in-results"
    assert "synthetic-secret" not in json.dumps(result)


@pytest.mark.parametrize("url",[
    "http://www.googleapis.com/calendar/v3/freeBusy",
    "https://evil.example/calendar/v3/freeBusy",
    "https://www.googleapis.com/calendar/v3/calendars/x/acl",
    "https://www.googleapis.com/calendar/v3/freeBusy?sendUpdates=all",
    "https://www.googleapis.com@evil.example/calendar/v3/freeBusy",
    "https://www.googleapis.com/calendar/v3/calendars/%2e%2e/events",
])
def test_http_transport_rejects_untrusted_hosts_routes_and_queries(url):
    fake=FakeHTTP()
    transport=AuthenticatedCalendarHTTPTransport(provider="GOOGLE",
        access_token="synthetic-secret",opener=fake)
    with pytest.raises(CalendarProviderError):
        transport("POST",url,body={})
    assert fake.calls==[]


def test_http_transport_never_allows_token_override_or_unsupported_method():
    fake=FakeHTTP()
    transport=AuthenticatedCalendarHTTPTransport(provider="GOOGLE",
        access_token="synthetic-secret",opener=fake)
    with pytest.raises(CalendarProviderError):
        transport("POST","https://www.googleapis.com/calendar/v3/freeBusy",
                  body={},headers={"Authorization":"another-token"})
    with pytest.raises(CalendarProviderError):
        transport("PUT","https://www.googleapis.com/calendar/v3/freeBusy",body={})
    assert fake.calls==[]

def test_panel_suggestions_use_real_freebusy_and_never_claim_candidate_or_hold():
    calls=[]
    def transport(method,url,*,body=None,headers=None):
        calls.append(body)
        start=body["timeMin"]
        busy=[] if start>="2026-12-10T07:00:00Z" else [
            {"start":body["timeMin"],"end":body["timeMax"]}]
        return {"calendars":{"reviewer@example.invalid":{"busy":busy}}}
    provider=CalendarProvider(provider="GOOGLE",transport=transport)
    start=datetime(2026,12,10,6,tzinfo=timezone.utc)
    plan=provider.suggest_slots(calendar_ids=("reviewer@example.invalid",),
        earliest=start,latest=start+timedelta(hours=4),
        duration_minutes=60,step_minutes=30,max_suggestions=2)
    assert plan["status"]=="PANEL_SUGGESTIONS_UNCONFIRMED"
    assert plan["checked_windows"]==4
    assert len(plan["windows"])==2
    assert plan["windows"][0]["starts_at"]=="2026-12-10T07:00:00Z"
    assert plan["requires_candidate_availability"] is True
    assert plan["requires_authorized_recheck"] is True


def test_slot_suggestions_are_bounded_and_fail_on_unverified_provider():
    start=datetime(2026,12,10,6,tzinfo=timezone.utc)
    provider=CalendarProvider(provider="MICROSOFT",transport=lambda *a,**k:{"value":[]})
    with pytest.raises(CalendarProviderError,match="CALENDAR_AVAILABILITY_INCOMPLETE"):
        provider.suggest_slots(calendar_ids=("p@example.invalid",),
            earliest=start,latest=start+timedelta(hours=2))
    with pytest.raises(CalendarProviderError,match="CALENDAR_SEARCH_WINDOW_INVALID"):
        provider.suggest_slots(calendar_ids=("p@example.invalid",),
            earliest=start,latest=start+timedelta(days=8))




# ARTIFACT: tests/unit/test_hr21_interview_calendar_provider.py
# VERSION: v1.3.0-HR21-BOUNDED-SUGGESTION-CERT
# AUTHORITY BOUNDARY: Synthetic verified provider semantics only, not OAuth or live.
# TENANT POSTURE: No live candidate or real calendar data.
# FAIL-CLOSED POSTURE: Network, missing IDs and spoofed readbacks denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
