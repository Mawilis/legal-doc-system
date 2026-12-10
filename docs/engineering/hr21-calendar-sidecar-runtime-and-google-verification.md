# HR21 calendar sidecar: runtime and Google verification

## Scope and safety

This implementation is a non-destructive interview-calendar sidecar. It does not
change the canonical interview booking, candidate stage, consent, invitation
delivery, attendance, offer, or employee-admission records. New external calendar
work is limited to an organizer-only Google event create operation. The provider
request has an empty attendees list and `sendUpdates=none`; it is not a candidate
invitation. The worker deliberately does not execute `RESCHEDULE` or `CANCEL`
outbox actions. Those remain queued and deferred until separately authorized.

Microsoft Outlook is deferred. The browser control is disabled, the HR transport
rejects Microsoft start/complete requests, and the OAuth router accepts Google
only. Existing Microsoft implementation code is not activated by this change.

No practice-company records, existing interview bookings, candidate progress,
calendar connections, or external provider data are migrated, deleted, or
rewritten by the code changes.

## Runtime IAM

Calendar endpoints use dedicated permissions rather than the general candidate
transition/read permissions:

- `hr:interview_calendar:manage` / `hr_interview_calendar_manage`
- `hr:interview_calendar:read` / `hr_interview_calendar_read`
- Canonical WILSY employer equivalents under `platform_employer:`.

The HR Manager and HR Director capacities may manage/read their own-principal
calendar connections. The tenant Owner receives no calendar grant. The API
dependency invokes the canonical runtime authorization composer; possession,
active membership, selected business capacity, exact tenant and product
entitlement checks remain server-side. Calendar event queue/readback routes use
the same dedicated permissions.

The worker checks STS `GetCallerIdentity` before reading or claiming work. The
observed account and assumed-role name must match
`WILSY_HR21_CALENDAR_WORKER_ROLE_ARN`; the KMS client region must match
`AWS_REGION`. It records the worker ID on the exclusive job lease and immutable
audit event. It revalidates current interview, panel, connection and provider
sources before provider I/O.

## Runtime activation configuration

The sidecar is disabled unless the runtime explicitly sets:

- `WILSY_HR21_CALENDAR_WORKER_ENABLED=true`
- `WILSY_HR21_CALENDAR_WORKER_ROLE_ARN=arn:aws:iam::<account>:role/<dedicated-role>`
- `WILSY_HR21_CALENDAR_KMS_KEY_ID=<existing calendar-token KMS key>`
- `AWS_REGION=<same region as the KMS key>`

The existing supervised `run_core_worker_service` starts the sidecar only when
the enable flag is true. It polls the indexed calendar event outbox and sleeps
when no eligible CREATE job exists. The role needs only the exact KMS decrypt
access required for the calendar token key and the runtime's existing
tenant-scoped Mongo access. No new AWS resources, queue, schedule, key, secret,
or paid integration is provisioned by this PR. STS identity inspection itself
does not grant permissions; AWS KMS and Mongo remain authoritative for access.

## HTTPS callback and session continuity

The OAuth redirect URI is supplied through
`WILSY_HR21_CALENDAR_REDIRECT_URI`. It must be an exact HTTPS URI registered in
the Google Cloud OAuth client. The browser stores the one-use PKCE verifier,
state, provider, tenant and principal in tab-scoped session storage. On return,
the authenticated HR dashboard automatically expands the calendar enrollment
section when a state plus code/error callback is present. The callback component
sanitizes the URL, consumes tab state once, and posts the code/verifier under the
same authenticated WILSY tenant/principal session. The backend consumes
tenant+principal+provider-bound OAuth state before token exchange and seals
tokens with the configured KMS key. A different tenant/principal, missing state,
expired state or lost WILSY session fails closed; users must restart consent
rather than reuse a code.

## Google OAuth scopes and independent verification

New Google consent requests only:

- `https://www.googleapis.com/auth/calendar.events.owned` — event access on
  calendars owned by the connected user.
- `https://www.googleapis.com/auth/calendar.events.freebusy` — availability
  readback for calendars the connected user can access.

These are narrower than the former broad `calendar.events` and
`calendar.freebusy` scopes. Existing encrypted connections are not deleted;
their stored grants remain readable for migration, while new authorizations
request the narrower set.

Code-level scope validation and synthetic provider contract tests are not
Google's independent OAuth application verification. Google verification must
be completed by the owner in the Google Cloud Console for the actual OAuth
project/client. Before submission, the owner must verify the product domain,
home page, privacy policy and terms URLs; register the exact HTTPS redirect URI;
enable the Calendar API; configure consent-screen branding and contacts; declare
only the scopes above; provide the required scope justification and a reviewer
demo; and submit the app in Google's Verification Center. Google determines
the scope classification and approval status. No live Google account consent,
token exchange, production event creation, or Google approval is claimed by
synthetic CI.

## Evidence boundary

The HR19 exact-head workflow is configured to compile and test the calendar
worker/service, Mongo outbox/connection contracts, OAuth router, browser callback
session continuity, role/permission composition and existing interview
lifecycle. The real-Mongo worker test uses synthetic KMS, synthetic STS identity
and a synthetic HTTP transport. It proves source and worker contracts, not
Google provider verification or the production practice-company runtime.

Final certification is not complete until exact-head CI is green and the
configured runtime role/key/region plus real Google OAuth client have been
independently verified. Microsoft remains deferred.
