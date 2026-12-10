"""TITLE: WILSY EOS protected tenant calendar connection registry.
VERSION: v1.2.0-HR21-GOOGLE-RENEWAL-CUSTODY
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Persist one-use OAuth state and KMS-encrypted calendar credentials with
    exact tenant, actor, provider and callback binding; never grant HR authority.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_calendar_connection_registry.py
COLLABORATION / OWNERSHIP: Future authenticated EOS OAuth start/callback router and
    independently authorized provider worker; applicant KMS custody is analogous.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.2.0-HR21-GOOGLE-RENEWAL-CUSTODY preserves authorization revision while independently fencing encrypted Google credential renewal with a credential generation and immutable audit event.
HISTORICAL CHANGELOG: v1.1.0-HR21-OWN-CALENDAR-CONNECTION-LIST adds bounded own-principal connection discovery for authenticated calendar enrollment without exposing ciphertext or cross-principal records.\nHISTORICAL CHANGELOG: v1.0.1-HR21-ONE-USE-OAUTH-STATE-BINDING atomically binds encrypted credential admission to a consumed, unexpired, tenant+principal+provider state and denies replays, not merely caller assurance.\nHISTORICAL CHANGELOG: v1.0.0-HR21-CALENDAR-CONNECTION-KMS-CUSTODY establishes
    state expiry/one-time consumption, KMS scope-bound token encryption,
    provider identity, required scopes, tenant-safe lifecycle and revocation.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: No plaintext access/refresh token in Mongo,
    logs, receipts, event history or client responses. KMS context is hashed.
TENANT BOUNDARY: All queries, changes and one-time state scoped to tenant.
AUTHORITY BOUNDARY: Callers must independently verify authenticated active
    membership, delegated calendar permissions, OAuth callback and nonce cookie.
    Registry never performs third-party consent, grants rights or sends mail.
TRANSACTION BOUNDARY: Caller owns Mongo session and provisions indexes outside
    transactions; provider token exchange must occur before mutation.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns execution.
"""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from hashlib import sha3_512
from typing import Any, Mapping
import json
import re
import secrets
from bson.binary import Binary
from botocore.exceptions import BotoCoreError, ClientError
from pymongo import ASCENDING
from pymongo.errors import DuplicateKeyError, PyMongoError

VERSION="v1.2.0-HR21-GOOGLE-RENEWAL-CUSTODY"
PENDING_COLLECTION="wilsy_hr_calendar_oauth_pending"
CONNECTION_COLLECTION="wilsy_hr_calendar_connections"
AUDIT_COLLECTION="wilsy_hr_calendar_connection_events"
SCHEMA="wilsy.hr.calendar.connection.v1"
_ALLOWED_PROVIDERS={"GOOGLE","MICROSOFT"}
_REQUIRED_SCOPES={
    "GOOGLE": frozenset({"https://www.googleapis.com/auth/calendar.events",
                         "https://www.googleapis.com/auth/calendar.freebusy"}),
    "MICROSOFT": frozenset({"Calendars.ReadWrite","offline_access"}),
}


class CalendarConnectionError(RuntimeError):
    """Expose non-sensitive, stable custody and authorization failure codes."""
    def __init__(self,code: str) -> None:
        self.code=code
        super().__init__(code)


class CalendarConnectionConflict(CalendarConnectionError):
    """Replay, expiry, principal mismatch or revoked-connection conflict."""


def _scope(value: object, name: str) -> str:
    """Validate opaque authenticated identifiers without altering their meaning."""
    if not isinstance(value,str) or not 1<=len(value)<=240 or value.strip()!=value:
        raise CalendarConnectionError(name)
    if any(ord(c)<32 for c in value):
        raise CalendarConnectionError(name)
    return value


def _provider(value: object) -> str:
    """Only explicitly supported calendar providers can receive credentials."""
    if value not in _ALLOWED_PROVIDERS:
        raise CalendarConnectionError("CALENDAR_PROVIDER_UNSUPPORTED")
    return str(value)


def _context(tenant: str, connection: str) -> dict[str,str]:
    """Hash authority identities before presenting KMS encryption context."""
    return {
        "schema":SCHEMA,
        "tenant_sha3_512":sha3_512(tenant.encode()).hexdigest(),
        "connection_sha3_512":sha3_512(connection.encode()).hexdigest(),
    }


def _scopes(provider: str, scopes: object) -> tuple[str,...]:
    """Reject incomplete grants and unexpected non-string provider scopes."""
    if not isinstance(scopes,(tuple,list,set,frozenset)):
        raise CalendarConnectionError("CALENDAR_OAUTH_SCOPES_INVALID")
    if any(not isinstance(value,str) or not value or len(value)>256 for value in scopes):
        raise CalendarConnectionError("CALENDAR_OAUTH_SCOPES_INVALID")
    normalized=frozenset(scopes)
    if not _REQUIRED_SCOPES[provider].issubset(normalized):
        raise CalendarConnectionError("CALENDAR_OAUTH_REQUIRED_SCOPES_MISSING")
    return tuple(sorted(normalized))


class InterviewCalendarConnectionRegistry:
    """Tenant-bound protected OAuth state, KMS custody and revocation registry.

    The caller must independently authenticate an active tenant principal,
    enforce calendar-connection IAM, CSRF cookie and exact redirect URI, and
    exchange the provider code. Access is separate from candidate/HR IAM.
    """

    def __init__(self,*,pending: Any,connections: Any,events: Any,
                 kms_client: Any,kms_key_id: str) -> None:
        if any(item is None for item in (pending,connections,events,kms_client)):
            raise CalendarConnectionError("CALENDAR_CONNECTION_SOURCE_UNAVAILABLE")
        self._pending=pending
        self._connections=connections
        self._events=events
        self._kms=kms_client
        self._key_id=_scope(kms_key_id,"CALENDAR_KMS_KEY_REQUIRED")

    @staticmethod
    def ensure_indexes(pending: Any,connections: Any,events: Any) -> None:
        """Prevent state reuse and duplicate active connections in a tenant."""
        try:
            pending.create_index([("state_digest",ASCENDING)],
                                 unique=True,name="uq_calendar_oauth_state")
            pending.create_index([("expires_at",ASCENDING)],expireAfterSeconds=86400,
                                 name="ttl_calendar_oauth_finished")
            connections.create_index([("tenant_id",ASCENDING),
                                      ("connection_id",ASCENDING)],
                                     unique=True,name="uq_calendar_connection")
            connections.create_index([("tenant_id",ASCENDING),("provider",ASCENDING),
                                      ("principal_id",ASCENDING),("calendar_id",ASCENDING)],
                                     unique=True,name="uq_calendar_account")
            events.create_index([("tenant_id",ASCENDING),("connection_id",ASCENDING),
                                 ("revision",ASCENDING)],
                                unique=True,name="uq_calendar_connection_events")
        except PyMongoError as error:
            raise CalendarConnectionError("CALENDAR_CONNECTION_INDEX_UNAVAILABLE") from error

    @staticmethod
    def required_scopes(provider: str) -> tuple[str,...]:
        """Expose strictly necessary grant scopes for the selected provider."""
        return tuple(sorted(_REQUIRED_SCOPES[_provider(provider)]))

    def begin(self,*,tenant_id: str,principal_id: str,provider: str,
              redirect_uri: str,session: object) -> dict[str,object]:
        """Create expiring single-use CSRF state, not an OAuth approval."""
        if session is None:
            raise CalendarConnectionError("CALENDAR_TRANSACTION_REQUIRED")
        tenant=_scope(tenant_id,"CALENDAR_TENANT_REQUIRED")
        actor=_scope(principal_id,"CALENDAR_PRINCIPAL_REQUIRED")
        kind=_provider(provider)
        redirect=_scope(redirect_uri,"CALENDAR_REDIRECT_REQUIRED")
        if not redirect.startswith("https://") or "#" in redirect:
            raise CalendarConnectionError("CALENDAR_REDIRECT_INVALID")
        state=secrets.token_urlsafe(48)
        digest=sha3_512(state.encode()).hexdigest()
        now=datetime.now(timezone.utc)
        try:
            self._pending.insert_one({
                "tenant_id":tenant,"principal_id":actor,"provider":kind,
                "redirect_uri":redirect,"state_digest":digest,"consumed":False,
                "created_at":now,"expires_at":now+timedelta(minutes=10),
                "schema":SCHEMA,
            },session=session)
        except PyMongoError as error:
            raise CalendarConnectionError("CALENDAR_STATE_UNAVAILABLE") from error
        return {"state":state,"expires_at":(now+timedelta(minutes=10)).isoformat(),
                "provider":kind,"scopes":self.required_scopes(kind)}

    def consume_state(self,*,tenant_id: str,principal_id: str,provider: str,
                      redirect_uri: str,state: str,session: object) -> None:
        """One-use callback admission; no OAuth token read or external write."""
        if session is None:
            raise CalendarConnectionError("CALENDAR_TRANSACTION_REQUIRED")
        tenant=_scope(tenant_id,"CALENDAR_TENANT_REQUIRED")
        actor=_scope(principal_id,"CALENDAR_PRINCIPAL_REQUIRED")
        kind=_provider(provider)
        redirect=_scope(redirect_uri,"CALENDAR_REDIRECT_REQUIRED")
        if not isinstance(state,str) or not 40<=len(state)<=256:
            raise CalendarConnectionConflict("CALENDAR_OAUTH_STATE_INVALID")
        digest=sha3_512(state.encode()).hexdigest()
        try:
            found=self._pending.find_one_and_update(
                {"tenant_id":tenant,"principal_id":actor,"provider":kind,
                 "redirect_uri":redirect,"state_digest":digest,"consumed":False,
                 "expires_at":{"$gt":datetime.now(timezone.utc)}},
                {"$set":{"consumed":True,"consumed_at":datetime.now(timezone.utc)}},
                session=session,
            )
            if found is None:
                raise CalendarConnectionConflict("CALENDAR_OAUTH_STATE_INVALID")
        except CalendarConnectionError:
            raise
        except PyMongoError as error:
            raise CalendarConnectionError("CALENDAR_STATE_UNAVAILABLE") from error

    def attach(self,*,tenant_id: str,principal_id: str,provider: str,
               calendar_id: str,oauth_state: str,granted_scopes: object,refresh_token: str,
               access_token: str,access_expires_at: datetime,
               session: object) -> dict[str,object]:
        """KMS encrypt credentials and persist opaque connection revision 1.

        Call ONLY after independently admitted one-use state and real verified
        provider OAuth token exchange. Tokens are never included in readback.
        """
        if session is None:
            raise CalendarConnectionError("CALENDAR_TRANSACTION_REQUIRED")
        tenant=_scope(tenant_id,"CALENDAR_TENANT_REQUIRED")
        actor=_scope(principal_id,"CALENDAR_PRINCIPAL_REQUIRED")
        kind=_provider(provider)
        calendar=_scope(calendar_id,"CALENDAR_ID_REQUIRED")
        scopes=_scopes(kind,granted_scopes)
        if not isinstance(oauth_state,str) or not 40<=len(oauth_state)<=256:
            raise CalendarConnectionConflict("CALENDAR_OAUTH_STATE_INVALID")
        state_digest=sha3_512(oauth_state.encode()).hexdigest()
        if any(not isinstance(t,str) or not t or len(t)>8192
               for t in (refresh_token,access_token)):
            raise CalendarConnectionError("CALENDAR_OAUTH_TOKENS_REQUIRED")
        if (not isinstance(access_expires_at,datetime) or
                access_expires_at.tzinfo is None or
                access_expires_at<=datetime.now(timezone.utc)):
            raise CalendarConnectionError("CALENDAR_TOKEN_EXPIRY_INVALID")
        connection="CCN-"+secrets.token_hex(16).upper()
        payload=json.dumps({"refresh_token":refresh_token,
                            "access_token":access_token},
                           sort_keys=True,separators=(",",":")).encode()
        try:
            encrypted=self._kms.encrypt(
                KeyId=self._key_id,Plaintext=payload,
                EncryptionContext=_context(tenant,connection))
            ciphertext=encrypted.get("CiphertextBlob")
            if not isinstance(ciphertext,(bytes,bytearray)) or not ciphertext:
                raise CalendarConnectionError("CALENDAR_KMS_ENCRYPT_UNVERIFIED")
            now=datetime.now(timezone.utc)
            row={"tenant_id":tenant,"principal_id":actor,
                 "provider":kind,"connection_id":connection,
                 "calendar_id":calendar,"scopes":list(scopes),
                 "ciphertext":Binary(ciphertext),"kms_key_id":self._key_id,
                 "access_expires_at":access_expires_at.astimezone(timezone.utc),
                 "status":"ACTIVE","revision":1,
                 "created_at":now,"updated_at":now,"schema":SCHEMA}
            bound=self._pending.find_one_and_update(
                {"tenant_id":tenant,"principal_id":actor,"provider":kind,
                 "state_digest":state_digest,"consumed":True,
                 "attached":{"$ne":True},
                 "expires_at":{"$gt":now}},
                {"$set":{"attached":True,"connection_id":connection}},
                session=session,
            )
            if bound is None:
                raise CalendarConnectionConflict("CALENDAR_OAUTH_STATE_NOT_CONSUMED_OR_REPLAYED")
            self._connections.insert_one(row,session=session)
            self._events.insert_one({
                "tenant_id":tenant,"connection_id":connection,"revision":1,
                "action":"CONNECTED","actor_principal_id":actor,"at":now,
                "provider":kind,"schema":SCHEMA,
            },session=session)
            return self._public(row)
        except CalendarConnectionError:
            raise
        except DuplicateKeyError as error:
            raise CalendarConnectionConflict("CALENDAR_ACCOUNT_ALREADY_CONNECTED") from error
        except (BotoCoreError,ClientError,PyMongoError) as error:
            raise CalendarConnectionError("CALENDAR_CONNECTION_CUSTODY_UNAVAILABLE") from error

    @staticmethod
    def _public(row: Mapping[str,object]) -> dict[str,object]:
        """Project non-secret connection status and exact provider identity."""
        return {field:row[field] for field in (
            "tenant_id","connection_id","principal_id","calendar_id","provider",
            "scopes","status","revision","access_expires_at")}

    def list_own(self,*,tenant_id: str,principal_id: str,
                 session: object,limit: int=20) -> dict[str,object]:
        """Return only non-secret own-principal connections in one tenant.

        Authentication and read permission are caller-owned; this operation
        cannot disclose any other tenant's or principal's calendar identity.
        """
        if session is None:
            raise CalendarConnectionError("CALENDAR_TRANSACTION_REQUIRED")
        tenant=_scope(tenant_id,"CALENDAR_TENANT_REQUIRED")
        actor=_scope(principal_id,"CALENDAR_PRINCIPAL_REQUIRED")
        if type(limit) is not int or not 1 <= limit <= 20:
            raise CalendarConnectionError("CALENDAR_CONNECTION_PAGE_INVALID")
        try:
            rows=list(self._connections.find({
                "tenant_id":tenant,"principal_id":actor,
            },session=session).sort([("created_at",-1),("connection_id",1)]).limit(limit+1))
        except PyMongoError as error:
            raise CalendarConnectionError("CALENDAR_CONNECTION_READ_UNAVAILABLE") from error
        return {
            "items":[self._public(row) for row in rows[:limit]],
            "limit":limit,"has_more":len(rows)>limit,
            "scope":"OWN_CURRENT_TENANT_CALENDARS",
        }

    def read(self,*,tenant_id: str,connection_id: str,
             session: object) -> dict[str,object]:
        """Read exact-tenant connection metadata; never reveal credentials."""
        if session is None:
            raise CalendarConnectionError("CALENDAR_TRANSACTION_REQUIRED")
        tenant=_scope(tenant_id,"CALENDAR_TENANT_REQUIRED")
        connection=_scope(connection_id,"CALENDAR_CONNECTION_REQUIRED")
        try:
            row=self._connections.find_one({"tenant_id":tenant,
                                            "connection_id":connection},session=session)
        except PyMongoError as error:
            raise CalendarConnectionError("CALENDAR_CONNECTION_READ_UNAVAILABLE") from error
        if row is None:
            raise CalendarConnectionError("CALENDAR_CONNECTION_NOT_FOUND")
        return self._public(row)

    def credentials_for_worker(self,*,tenant_id: str,connection_id: str,
                               expected_revision: int,session: object) -> dict[str,str]:
        """Decrypt ONLY inside independently IAM-admitted server worker.

        No client/HTTP route should expose this operation. Enforce exact
        revision and ACTIVE status to prevent use after disconnect.
        """
        if session is None:
            raise CalendarConnectionError("CALENDAR_TRANSACTION_REQUIRED")
        tenant=_scope(tenant_id,"CALENDAR_TENANT_REQUIRED")
        connection=_scope(connection_id,"CALENDAR_CONNECTION_REQUIRED")
        if type(expected_revision) is not int or expected_revision<1:
            raise CalendarConnectionError("CALENDAR_REVISION_INVALID")
        try:
            row=self._connections.find_one({
                "tenant_id":tenant,"connection_id":connection,
                "revision":expected_revision,"status":"ACTIVE"},session=session)
        except PyMongoError as error:
            raise CalendarConnectionError("CALENDAR_CONNECTION_READ_UNAVAILABLE") from error
        if row is None:
            raise CalendarConnectionConflict("CALENDAR_CONNECTION_INACTIVE_OR_STALE")
        try:
            decrypted=self._kms.decrypt(
                CiphertextBlob=bytes(row["ciphertext"]),
                EncryptionContext=_context(tenant,connection))
            value=json.loads(bytes(decrypted["Plaintext"]).decode())
            if (not isinstance(value,dict) or
                    any(not isinstance(value.get(k),str) or not value[k]
                        for k in ("access_token","refresh_token"))):
                raise CalendarConnectionError("CALENDAR_TOKEN_CUSTODY_CORRUPT")
            return value
        except CalendarConnectionError:
            raise
        except (BotoCoreError,ClientError,ValueError,KeyError,TypeError) as error:
            raise CalendarConnectionError("CALENDAR_KMS_DECRYPT_DENIED") from error

    def refresh_snapshot(self, *, tenant_id: str, connection_id: str,
                         expected_revision: int, session: object) -> dict[str, object]:
        """Read exact active Google credential generation before external renewal."""
        if session is None or type(expected_revision) is not int or expected_revision < 1:
            raise CalendarConnectionError("CALENDAR_REFRESH_SOURCE_INVALID")
        row = self._connections.find_one({
            "tenant_id": _scope(tenant_id, "CALENDAR_TENANT_REQUIRED"),
            "connection_id": _scope(connection_id, "CALENDAR_CONNECTION_REQUIRED"),
            "revision": expected_revision, "status": "ACTIVE", "provider": "GOOGLE",
        }, session=session)
        if row is None:
            raise CalendarConnectionConflict("CALENDAR_CONNECTION_INACTIVE_OR_STALE")
        generation = row.get("credential_generation", 0)
        if type(generation) is not int or generation < 0:
            raise CalendarConnectionError("CALENDAR_CREDENTIAL_GENERATION_INVALID")
        return {"metadata": self._public(row), "generation": generation,
                "credentials": self.credentials_for_worker(
                    tenant_id=tenant_id, connection_id=connection_id,
                    expected_revision=expected_revision, session=session)}

    def persist_google_refresh(self, *, tenant_id: str, connection_id: str,
                               expected_revision: int, expected_generation: int,
                               tokens: Mapping[str, Any], session: object) -> None:
        """CAS active consent and credential generation; never resurrect revocation."""
        if (session is None or type(expected_revision) is not int or expected_revision < 1
                or type(expected_generation) is not int or expected_generation < 0):
            raise CalendarConnectionError("CALENDAR_REFRESH_SOURCE_INVALID")
        tenant = _scope(tenant_id, "CALENDAR_TENANT_REQUIRED")
        connection = _scope(connection_id, "CALENDAR_CONNECTION_REQUIRED")
        access, refresh = tokens.get("access_token"), tokens.get("refresh_token")
        expires = tokens.get("access_expires_at")
        if any(not isinstance(t, str) or not 1 <= len(t) <= 8192
               or any(not 33 <= ord(c) <= 126 for c in t) for t in (access, refresh)):
            raise CalendarConnectionError("CALENDAR_OAUTH_TOKENS_REQUIRED")
        if (not isinstance(expires, datetime) or expires.tzinfo is None
                or expires <= datetime.now(timezone.utc)):
            raise CalendarConnectionError("CALENDAR_TOKEN_EXPIRY_INVALID")
        scopes = _scopes("GOOGLE", tokens.get("granted_scopes"))
        query = {"tenant_id": tenant, "connection_id": connection,
                 "revision": expected_revision, "status": "ACTIVE", "provider": "GOOGLE"}
        if expected_generation == 0:
            query["$or"] = [{"credential_generation": 0},
                            {"credential_generation": {"$exists": False}}]
        else:
            query["credential_generation"] = expected_generation
        try:
            current = self._connections.find_one(query, session=session)
            if current is None:
                raise CalendarConnectionConflict("CALENDAR_REFRESH_STALE")
            if not set(scopes).issubset(current["scopes"]):
                raise CalendarConnectionError("CALENDAR_OAUTH_SCOPE_EXPANSION_DENIED")
            payload = json.dumps({"access_token": access, "refresh_token": refresh},
                                 sort_keys=True, separators=(",", ":")).encode()
            if len(payload) > 4096:
                raise CalendarConnectionError("CALENDAR_KMS_PAYLOAD_TOO_LARGE")
            ciphertext = self._kms.encrypt(
                KeyId=self._key_id, Plaintext=payload,
                EncryptionContext=_context(tenant, connection)).get("CiphertextBlob")
            if not isinstance(ciphertext, (bytes, bytearray)) or not ciphertext:
                raise CalendarConnectionError("CALENDAR_KMS_ENCRYPT_UNVERIFIED")
            now = datetime.now(timezone.utc)
            result = self._connections.update_one(query, {"$set": {
                "ciphertext": Binary(ciphertext), "kms_key_id": self._key_id,
                "access_expires_at": expires.astimezone(timezone.utc),
                "scopes": list(scopes), "updated_at": now,
                "credential_generation": expected_generation + 1,
                "last_credential_refresh_at": now,
            }}, session=session)
            if result.matched_count != 1:
                raise CalendarConnectionConflict("CALENDAR_REFRESH_STALE")
            # Credential rotation has its own append-only sequence; consent
            # revision remains stable so previously authorized jobs remain valid.
            self._events.insert_one({
                "tenant_id": tenant,
                "connection_id": connection + ":credential:" + str(expected_generation + 1),
                "source_connection_id": connection, "revision": expected_revision,
                "credential_generation": expected_generation + 1,
                "action": "CREDENTIAL_REFRESHED", "actor_principal_id": current["principal_id"],
                "provider": "GOOGLE", "at": now, "schema": SCHEMA,
            }, session=session)
        except CalendarConnectionError:
            raise
        except (BotoCoreError, ClientError, PyMongoError) as error:
            raise CalendarConnectionError("CALENDAR_REFRESH_CUSTODY_UNAVAILABLE") from error

    def revoke(self,*,tenant_id: str,connection_id: str,
               principal_id: str,expected_revision: int,
               session: object) -> dict[str,object]:
        """Deactivate exact connection and append source event atomically.

        External OAuth revocation is separately reconciled; this operation
        only proves EOS will no longer admit its stored credentials.
        """
        if session is None:
            raise CalendarConnectionError("CALENDAR_TRANSACTION_REQUIRED")
        tenant=_scope(tenant_id,"CALENDAR_TENANT_REQUIRED")
        connection=_scope(connection_id,"CALENDAR_CONNECTION_REQUIRED")
        actor=_scope(principal_id,"CALENDAR_PRINCIPAL_REQUIRED")
        if type(expected_revision) is not int or expected_revision<1:
            raise CalendarConnectionError("CALENDAR_REVISION_INVALID")
        now=datetime.now(timezone.utc)
        try:
            row=self._connections.find_one_and_update(
                {"tenant_id":tenant,"connection_id":connection,
                 "revision":expected_revision,"status":"ACTIVE"},
                {"$set":{"status":"REVOKED","updated_at":now},
                 "$inc":{"revision":1}},session=session,
                return_document=True,
            )
            if row is None:
                raise CalendarConnectionConflict("CALENDAR_CONNECTION_INACTIVE_OR_STALE")
            self._events.insert_one({
                "tenant_id":tenant,"connection_id":connection,
                "revision":expected_revision+1,"action":"REVOKED",
                "actor_principal_id":actor,"at":now,"schema":SCHEMA,
            },session=session)
            return self._public(row)
        except CalendarConnectionError:
            raise
        except PyMongoError as error:
            raise CalendarConnectionError("CALENDAR_CONNECTION_WRITE_UNAVAILABLE") from error


# ARTIFACT: tools/eos/saas/hr/interview_calendar_connection_registry.py
# VERSION: v1.2.0-HR21-GOOGLE-RENEWAL-CUSTODY
# AUTHORITY BOUNDARY: Caller-authenticated OAuth and worker only.
# TENANT POSTURE: Exact tenant state, protected credentials and revocation.
# FAIL-CLOSED POSTURE: Missing scope, IAM, KMS, state or revision never grants access.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
