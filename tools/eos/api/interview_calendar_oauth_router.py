"""TITLE: WILSY EOS authenticated HR interview-calendar OAuth enrollment.
VERSION: v1.3.0-HR21-DEV-LOOPBACK-CALLBACK-GATE
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Start and finish principal-bound Google/Microsoft calendar consent,
    KMS-seal verified tokens, inspect own connections, and revoke by revision.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/interview_calendar_oauth_router.py
COLLABORATION / OWNERSHIP: Canonical hiring router, tenant authorization,
    pinned OAuth provider, protected Mongo registry and KMS.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.3.0-HR21-DEV-LOOPBACK-CALLBACK-GATE permits a local 127.0.0.1:5173 callback only under explicit nonproduction configuration; production HTTPS remains mandatory.\nHISTORICAL CHANGELOG: v1.2.0-HR21-SELF-CALENDAR-AUTHORITY binds personal provider consent/revoke to existing HR candidate read authority instead of candidate-stage transition, preserving exact principal/tenant, one-use OAuth and KMS custody.\nHISTORICAL CHANGELOG: v1.1.0-HR21-OWN-CONNECTION-DISCOVERY exposes bounded exact authenticated principal calendar connections so UX can recover enrollment across browser sessions.\nHISTORICAL CHANGELOG: v1.0.0-HR21-OAUTH-TENANT-ENROLLMENT-ROUTER mounts authenticated
    principal-scoped consent start/complete/read/revoke with one-use state, PKCE,
    configured exact HTTPS redirect, pinned exchange and KMS encrypted custody.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: No OAuth tokens, code, verifier, KMS ciphertext or
    client secret in HTTP readback; no authorization-code URL in logs.
TENANT BOUNDARY: Every state and connection read/write uses context.tenant_id.
AUTHORITY BOUNDARY: Existing authenticated hiring-read IAM additionally gates
    self-enrollment; this router grants no HR or provider authorization.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively owns execution.
"""
from __future__ import annotations

import os
import boto3
from typing import Annotated, Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization, TenantAuthorizationContext,
)
from tools.eos.kernel.db import get_client, get_database
from tools.eos.saas.hr.interview_calendar_connection_registry import (
    InterviewCalendarConnectionRegistry,
    CalendarConnectionError, CalendarConnectionConflict,
    PENDING_COLLECTION, CONNECTION_COLLECTION, AUDIT_COLLECTION,
)
from tools.eos.saas.hr.interview_calendar_oauth_provider import (
    CalendarOAuthProvider, CalendarOAuthError, pkce_challenge,
)

router=APIRouter(tags=["Hiring Calendar Enrollment"])
# Personal calendar consent is not authority to advance a candidate.
# Both HR Manager and HR Director use existing separately possessed hiring read
# rights; exact tenant/principal one-use consent and KMS custody still apply.
_SELF_CALENDAR=RequireTenantAuthorization(
    "hr:hiring_candidate:read", "hr_hiring_candidate_read",
    platform_employer_permission_id="platform_employer:hiring_candidate:read",
    platform_employer_operation="platform_employer_hiring_candidate_read",
)
_MANAGE=_SELF_CALENDAR
_READ=_SELF_CALENDAR


class StrictBody(BaseModel):
    """Deny forged tenant/principal and extra timestamps in OAuth commands."""
    model_config=ConfigDict(extra="forbid")


class OAuthStart(StrictBody):
    """Select only supported provider and S256 code challenge; no secret fields."""
    provider: Literal["GOOGLE","MICROSOFT"]
    code_challenge: str = Field(pattern=r"^[A-Za-z0-9_-]{43}$")


class OAuthComplete(StrictBody):
    """Finish with one-use OAuth state and browser-held PKCE code verifier."""
    provider: Literal["GOOGLE","MICROSOFT"]
    state: str = Field(pattern=r"^[A-Za-z0-9_-]{40,256}$")
    code: str = Field(min_length=8,max_length=4096)
    code_verifier: str = Field(min_length=43,max_length=128)


class OAuthRevoke(StrictBody):
    """Explicit revision fencing prevents stale revocation commands."""
    expected_revision: int = Field(strict=True,ge=1)


def _provider_config(provider: str) -> CalendarOAuthProvider:
    """Fail closed when real provider application configuration is absent."""
    prefix="WILSY_HR21_CALENDAR_"+provider+"_"
    redirect=os.environ.get("WILSY_HR21_CALENDAR_REDIRECT_URI","")
    environment=os.environ.get("WILSY_ENV","").strip().lower()
    allow_local=(
        environment in {"development","dev","local","test"}
        and os.environ.get("WILSY_HR21_CALENDAR_ALLOW_LOCAL_CALLBACK","").lower()=="true"
    )
    try:
        return CalendarOAuthProvider(
            provider=provider,
            client_id=os.environ.get(prefix+"CLIENT_ID",""),
            client_secret=os.environ.get(prefix+"CLIENT_SECRET",""),
            redirect_uri=redirect,
            allow_local_loopback=allow_local,
        )
    except CalendarOAuthError as error:
        raise HTTPException(status_code=503,detail=error.code) from error


def _sources(*, mutate: bool):
    """Supply exact current Mongo replica-set source and KMS key."""
    client,db=get_client(),get_database()
    key=os.environ.get("WILSY_HR21_CALENDAR_KMS_KEY_ID","")
    if client is None or db is None or not key:
        raise HTTPException(status_code=503,detail="CALENDAR_CONNECTION_NOT_CONFIGURED")
    options={
        "write_concern":WriteConcern(w="majority",j=True),
        "read_concern":ReadConcern("majority"),
    }
    if mutate:
        try:
            InterviewCalendarConnectionRegistry.ensure_indexes(
                db[PENDING_COLLECTION],db[CONNECTION_COLLECTION],
                db[AUDIT_COLLECTION])
        except CalendarConnectionError as error:
            raise HTTPException(status_code=503,detail=error.code) from error
    try:
        kms=boto3.client("kms")
    except Exception as error:
        raise HTTPException(status_code=503,detail="CALENDAR_KMS_UNAVAILABLE") from error
    registry=InterviewCalendarConnectionRegistry(
        pending=db.get_collection(PENDING_COLLECTION,**options),
        connections=db.get_collection(CONNECTION_COLLECTION,**options),
        events=db.get_collection(AUDIT_COLLECTION,**options),
        kms_client=kms,kms_key_id=key,
    )
    return client,registry


def _transaction(client,callback):
    """Own majority/snapshot Mongo transactions with stable failures."""
    try:
        with client.start_session() as session:
            return session.with_transaction(
                callback,read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority",j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except CalendarConnectionConflict as error:
        raise HTTPException(status_code=409,detail=error.code) from error
    except CalendarConnectionError as error:
        raise HTTPException(status_code=503,detail=error.code) from error


@router.post("/calendar-connections/authorization",status_code=201)
async def begin_calendar_authorization(
    body: OAuthStart, context: TenantAuthorizationContext=Depends(_MANAGE),
) -> dict[str,object]:
    """Issue one source-bound state then a pinned provider consent URL.

    Browser generates its own PKCE verifier and retains it outside the URL;
    the returned URL authorizes nothing until actual provider consent.
    """
    provider=_provider_config(body.provider)
    client,registry=_sources(mutate=True)
    started=_transaction(client,lambda tx:registry.begin(
        tenant_id=context.tenant_id,
        principal_id=context.identity.identity_id,
        provider=body.provider,redirect_uri=provider._redirect,session=tx))
    return {
        "provider":body.provider,
        "authorization_url":provider.authorization_url(
            state=started["state"],code_challenge=body.code_challenge),
        "expires_at":started["expires_at"],
        "status":"AUTHORIZATION_PENDING",
    }


@router.post("/calendar-connections/authorization/complete",status_code=201)
async def finish_calendar_authorization(
    body: OAuthComplete,context: TenantAuthorizationContext=Depends(_MANAGE),
) -> dict[str,object]:
    """Consume exact one-time state, exchange code outside Mongo, KMS-attach.

    A provider callback must be submitted by an authenticated WILSY session
    bound to the same tenant/principal; no ambient callback grants IAM.
    """
    provider=_provider_config(body.provider)
    pkce_challenge(body.code_verifier)
    client,registry=_sources(mutate=True)
    _transaction(client,lambda tx:registry.consume_state(
        tenant_id=context.tenant_id,
        principal_id=context.identity.identity_id,
        provider=body.provider,redirect_uri=provider._redirect,
        state=body.state,session=tx))
    try:
        tokens=provider.exchange(code=body.code,code_verifier=body.code_verifier)
        calendar_id=provider.default_calendar_id(access_token=tokens["access_token"])
    except CalendarOAuthError as error:
        raise HTTPException(status_code=502,detail=error.code) from error
    connection=_transaction(client,lambda tx:registry.attach(
        tenant_id=context.tenant_id,
        principal_id=context.identity.identity_id,
        provider=body.provider,calendar_id=calendar_id,
        oauth_state=body.state,
        granted_scopes=tokens["granted_scopes"],
        refresh_token=tokens["refresh_token"],
        access_token=tokens["access_token"],
        access_expires_at=tokens["access_expires_at"],
        session=tx))
    return connection


@router.get("/calendar-connections")
async def list_own_calendar_connections(
    context: TenantAuthorizationContext=Depends(_READ),
) -> dict[str,object]:
    """Read only current actor's exact tenant calendar connection metadata."""
    client,registry=_sources(mutate=False)
    return _transaction(client,lambda tx:registry.list_own(
        tenant_id=context.tenant_id,
        principal_id=context.identity.identity_id,session=tx))


@router.get("/calendar-connections/{connection_id}")
async def read_calendar_connection(
    connection_id: str,context: TenantAuthorizationContext=Depends(_READ),
) -> dict[str,object]:
    """Read own non-secret connection status; deny ID guessing by principals."""
    client,registry=_sources(mutate=False)
    row=_transaction(client,lambda tx:registry.read(
        tenant_id=context.tenant_id,connection_id=connection_id,session=tx))
    if row["principal_id"] != context.identity.identity_id:
        raise HTTPException(status_code=404,detail="CALENDAR_CONNECTION_NOT_FOUND")
    return row


@router.post("/calendar-connections/{connection_id}/revoke")
async def revoke_calendar_connection(
    connection_id: str,body: OAuthRevoke,
    context: TenantAuthorizationContext=Depends(_MANAGE),
) -> dict[str,object]:
    """Revoke only own current source revision; worker denies stale consent."""
    client,registry=_sources(mutate=True)
    def command(tx):
        current=registry.read(
            tenant_id=context.tenant_id,connection_id=connection_id,session=tx)
        if current["principal_id"]!=context.identity.identity_id:
            raise HTTPException(status_code=404,detail="CALENDAR_CONNECTION_NOT_FOUND")
        return registry.revoke(
            tenant_id=context.tenant_id,connection_id=connection_id,
            principal_id=context.identity.identity_id,
            expected_revision=body.expected_revision,session=tx)
    return _transaction(client,command)


# ARTIFACT: tools/eos/api/interview_calendar_oauth_router.py
# VERSION: v1.3.0-HR21-DEV-LOOPBACK-CALLBACK-GATE
# AUTHORITY BOUNDARY: Existing EOS IAM and own-principal connection constraints.
# TENANT POSTURE: State, token custody, read and revocation exact-tenant.
# FAIL-CLOSED POSTURE: No state replay, unverified provider token or synthetic consent.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
