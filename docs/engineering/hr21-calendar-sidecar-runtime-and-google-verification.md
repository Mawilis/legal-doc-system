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

The canonical EOS task role first calls STS AssumeRole for the dedicated
`WilsyCalendarEventWorker` role. The dedicated role trust is restricted to the
exact nonproduction EOS task role. The worker role grants only `kms:Decrypt` on
the existing calendar-token key and requires the exact
`wilsy.hr.calendar.connection.v1` encryption-context schema. The task role has
only `sts:AssumeRole` on that exact worker-role ARN. The worker's assumed STS
identity is checked before reading or claiming work; the observed account,
role path, STS region and KMS region must match configuration. Fifteen-minute
sessions are refreshed two minutes before expiry. It records the worker ID on
the exclusive job lease and immutable audit event. It revalidates current
interview, panel, connection and provider sources before provider I/O.

## Runtime activation configuration

The sidecar remains disabled in the current deployed task definition. The
following secure parameters exist in SSM (metadata only; values were not
retrieved): `/wilsy/calendar/google/client-id`,
`/wilsy/calendar/google/client-secret`, `/wilsy/calendar/kms-key-id`, and
`/wilsy/calendar/redirect-uri`. All four are SecureString version 1 under the
same calendar KMS key. Their existence does not prove that ECS can read them.

The sidecar is disabled unless the runtime explicitly sets:

- `WILSY_HR21_CALENDAR_WORKER_ENABLED=true`
- `WILSY_HR21_CALENDAR_WORKER_ROLE_ARN=arn:aws:iam::<account>:role/<dedicated-role>`
- `WILSY_HR21_CALENDAR_KMS_KEY_ID=<existing calendar-token KMS key>`
- `AWS_REGION=<same region as the KMS key>`

The existing supervised `run_core_worker_service` starts the sidecar only when
the enable flag is true. It polls the indexed calendar event outbox and sleeps
when no eligible CREATE job exists. The dedicated role was created in the
nonproduction account and its trust and inline policy were read back. IAM
simulation allowed only the required `kms:Decrypt` action among the tested
KMS/S3/SSM actions; KMS encrypt/data-key generation, S3 writes and SSM reads
were implicitly denied. The task role's exact `sts:AssumeRole` grant was also
simulated as allowed. The worker role is not yet assumed by a live ECS task.
No new AWS compute, queue, schedule, key, secret, or paid integration was
provisioned. STS identity inspection itself does not grant permissions; AWS
KMS and Mongo remain authoritative for access.

## HTTPS callback and session continuity

The configured redirect URI is stored in SSM Parameter Store at
`/wilsy/calendar/redirect-uri`; its observed metadata is SecureString, version
1, and its decrypted value was inspected only for scheme/host/path. It resolves
to `https://app.wilsyos.co.za/auth/calendar/callback`. The App router now admits
that exact path, preserves the OAuth query and redirects only authenticated
HR Manager/Director sessions to `/people/overview`; the dashboard then consumes
the tab-bound PKCE state. The redirect URI must also be registered exactly in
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
`calendar.freebusy` scopes. The requested justification is limited to
organizer-owned private interview events and free/busy availability. The event
write payload uses the generic summary `Interview`, private visibility, no
attendees, and `sendUpdates=none`; it carries only the approved start/end
times. This is not a candidate invitation and does not disclose candidate
identity or send provider notifications. Existing encrypted connections are not deleted;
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

## Observed non-production AWS deployment state

Read-only AWS inspection found:

- The calendar KMS key is enabled in `af-south-1`.
- The four Google/calendar SSM SecureString parameters listed above exist; no
  secret or client credential value was printed or retrieved.
- ECS task definition `wilsy-mwt12-eos-nonproduction:7` uses task role
  `wilsy-hr20-eos-task-nonproduction` and execution role
  `wilsy-mwt12-eos-execution-nonproduction`. Its environment contains only
  the existing candidate-evidence settings; its only injected secret is
  `MONGODB_URI`. It does not inject the calendar worker enable flag, role ARN,
  Google client ID/secret, redirect URI or calendar KMS key ID.
- The execution role's inline policy permits SSM reads only for the existing
  synthetic MongoDB URI. The task role's inspected inline policy is scoped to
  candidate evidence S3; neither grants calendar token-key decryption. The
  calendar KMS key policy does not name the ECS task role.
- The `wilsy-mwt12-nonproduction` ECS cluster has no active ECS services.
  No worker task was launched and no paid compute was started.

Consequently the application code and synthetic runtime IAM checks are
implemented, but actual AWS runtime IAM/worker execution is not certified or
enabled. It requires a dedicated, least-privilege policy generated from the
worker source, task-role/key-policy wiring, task-definition parameter
references, and an explicitly approved runtime deployment. Those steps are
not silently applied because they change deployed AWS authorization/runtime
state.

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


## December 2026 nonproduction IAM change record

- Created `arn:aws:iam::121014832643:role/WilsyCalendarEventWorker`.
- Trust principal: `arn:aws:iam::121014832643:role/wilsy-hr20-eos-task-nonproduction`.
- Worker inline policy: `kms:Decrypt` only, on key
  `5b64637a-5ed3-4ca7-ac59-5193bc1d9512`, conditioned on the exact
  calendar-connection schema context.
- Added `sts:AssumeRole` on that exact worker role to the EOS task role.
- IAM policy simulation: task-role AssumeRole allowed; worker KMS Decrypt
  allowed; KMS Encrypt, GenerateDataKey, S3 PutObject and SSM GetParameter
  denied.
- Runtime service now assumes the dedicated role, creates regional KMS/STS
  clients from the temporary credentials, and refreshes the 15-minute session
  before expiry. A focused unit regression covers the exact role ARN and
  regional client construction.
- This change does not update the ECS task definition, enable the worker,
  start ECS tasks, or modify the existing practice runtime.
