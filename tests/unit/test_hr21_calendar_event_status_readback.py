"""TITLE: WILSY HR21 calendar event status readback certification.
VERSION: v1.0.0-HR21-EXACT-INTERVIEW-EVENT-PAGE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify bounded exact-tenant status projections.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr21_calendar_event_status_readback.py
COLLABORATION / OWNERSHIP: interview_calendar_event_outbox and interview_session_router.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR21-EXACT-INTERVIEW-EVENT-PAGE validates scope, limit, secrecy and pagination.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque records only.
TENANT BOUNDARY: Exact tenant and interview.
AUTHORITY BOUNDARY: Router independently verifies IAM and source.
FINANCIAL AUTHORITY BOUNDARY: No monetary authority.
"""
import pytest
from tools.eos.saas.hr.interview_calendar_event_outbox import InterviewCalendarEventOutbox, CalendarEventError

class Cursor:
    def __init__(self, rows):
        self.rows=rows
    def sort(self, fields):
        assert fields==[("created_at",-1),("job_id",1)]
        return self
    def limit(self, count):
        return self.rows[:count]

class Records:
    def __init__(self, rows):
        self.rows=rows
    def find(self, query, session=None):
        assert session is not None
        matching=[r for r in self.rows if all(r.get(k)==v for k,v in query.items())]
        return Cursor(sorted(matching,key=lambda r:(-r["created_at"],r["job_id"])))

def test_exact_calendar_page_hides_secrets_and_other_tenants():
    rows=[dict(tenant_id="A",interview_id="IVS-A",job_id=f"JOB-{n:02}",
               created_at=n,interview_revision=2,revision=1,status="QUEUED",
               provider="GOOGLE",access_token="secret",lease_id="private")
          for n in range(23)]
    rows.extend([{**rows[0],"tenant_id":"B","job_id":"OTHER-TENANT"},
                 {**rows[0],"interview_id":"IVS-B","job_id":"OTHER-INTERVIEW"}])
    registry=InterviewCalendarEventOutbox(records=Records(rows),audit=object())
    page=registry.list_interview(tenant_id="A",interview_id="IVS-A",session=object())
    assert page["scope"]=="CURRENT_INTERVIEW_EVENT_JOBS"
    assert page["limit"]==20 and page["has_more"] is True
    assert len(page["items"])==20 and page["items"][0]["job_id"]=="JOB-22"
    assert all(r["tenant_id"]=="A" and r["interview_id"]=="IVS-A" for r in page["items"])
    assert all("access_token" not in r and "lease_id" not in r for r in page["items"])

@pytest.mark.parametrize("limit",[0,21,True,"20",None])
def test_bad_limit_fails_closed(limit):
    registry=InterviewCalendarEventOutbox(records=Records([]),audit=object())
    with pytest.raises(CalendarEventError,match="CALENDAR_EVENT_PAGE_INVALID"):
        registry.list_interview(tenant_id="A",interview_id="IVS-A",session=object(),limit=limit)

def test_missing_transaction_fails_closed():
    registry=InterviewCalendarEventOutbox(records=Records([]),audit=object())
    with pytest.raises(CalendarEventError,match="CALENDAR_TRANSACTION_REQUIRED"):
        registry.list_interview(tenant_id="A",interview_id="IVS-A",session=None)

# ARTIFACT: tests/unit/test_hr21_calendar_event_status_readback.py
# VERSION: v1.0.0-HR21-EXACT-INTERVIEW-EVENT-PAGE
# AUTHORITY BOUNDARY: Exact source reads, not calendar invitation claims.
# TENANT POSTURE: Cross-tenant entries excluded from verified pages.
# FAIL-CLOSED POSTURE: No credential or worker lease disclosure.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
