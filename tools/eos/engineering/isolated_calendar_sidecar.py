"""TITLE: WILSY OS HR21 read-only interview calendar forwarding sidecar.
VERSION: v1.1.0-HR21-CANONICAL-READONLY-FORWARDER
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Forward only exact authenticated interview calendar GET readback to
    the canonical EOS service without creating a second database or authority.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/isolated_calendar_sidecar.py
COLLABORATION / OWNERSHIP: EOS HR engineering; forwards to canonical hiring
    routes and preserves the browser's current bearer and tenant headers.
CERTIFICATION / UPDATE DATE: 2026-12-18.
CHANGELOG: v1.1.0-HR21-CANONICAL-READONLY-FORWARDER removes independent Mongo
    startup and router mounting; adds exact-route, exact-tenant, origin-checked
    forwarding to canonical EOS on loopback port 9095.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Loopback-only EOS destination, exact synthetic
    tenant and browser origin, bearer pass-through, no credential minting,
    database connection, provider access, OAuth callback or command route.
TENANT BOUNDARY: One configured synthetic tenant is enforced at the adapter;
    canonical EOS independently authenticates and authorizes every request.
AUTHORITY BOUNDARY: Read-only HTTP forwarding only; canonical EOS remains the
    sole identity, IAM, HR, persistence and source-truth authority.
FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS exclusively.
"""
from __future__ import annotations

import os
import re
from contextlib import asynccontextmanager
from typing import AsyncIterator

import httpx
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse


_TENANT_PATTERN = re.compile(r"browser-tenant-[a-f0-9]{32}\\Z")
_ORIGIN_PATTERN = re.compile(r"http://(?:localhost|127\\.0\\.0\\.1):5173\\Z")
_CALENDAR_READ_PATTERN = re.compile(
    r"/api/hr/hiring/candidates/CND-[A-F0-9]{32}/interviews/"
    r"IVS-[A-F0-9]{32}/calendar-events(?:/CJ-[A-F0-9]{32})?\\Z"
)
_CANONICAL_EOS_ORIGIN = "http://127.0.0.1:9095"
_FORWARD_HEADERS = ("authorization", "x-tenant-id", "accept")
_RESPONSE_HEADERS = ("content-type", "cache-control", "etag", "last-modified", "x-request-id")


def _required_environment() -> tuple[str, str]:
    """Validate fixed synthetic tenant and local browser origin.

    These values constrain this transport adapter only. They do not create
    membership or authorization; canonical EOS independently verifies both.
    """
    tenant = os.environ.get("WILSY_HR_CALENDAR_SIDECAR_TENANT", "")
    origin = os.environ.get("WILSY_HR_CALENDAR_SIDECAR_ORIGIN", "")
    if _TENANT_PATTERN.fullmatch(tenant) is None or _ORIGIN_PATTERN.fullmatch(origin) is None:
        raise RuntimeError("CALENDAR_SIDECAR_SCOPE_DENIED")
    return tenant, origin


_TENANT, _ORIGIN = _required_environment()


def _create_eos_client() -> httpx.AsyncClient:
    """Create a loopback-only HTTP client for canonical EOS.

    Environment proxy settings are ignored so the bearer and tenant context
    cannot be routed through an external proxy. Redirects are never followed.
    """
    return httpx.AsyncClient(
        base_url=_CANONICAL_EOS_ORIGIN,
        timeout=httpx.Timeout(10.0, connect=2.0),
        limits=httpx.Limits(max_connections=10, max_keepalive_connections=5),
        follow_redirects=False,
        trust_env=False,
    )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Own only a bounded HTTP connection pool; no database or business state."""
    client = _create_eos_client()
    app.state.eos_client = client
    try:
        yield
    finally:
        await client.aclose()


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def calendar_read_scope(request: Request, call_next):
    """Permit only exact calendar GETs for the configured tenant and origin."""
    path_allowed = _CALENDAR_READ_PATTERN.fullmatch(request.url.path) is not None
    if request.method != "GET" or not path_allowed:
        return JSONResponse(
            status_code=404,
            content={"detail": "CALENDAR_SIDECAR_ROUTE_NOT_EXPOSED"},
        )
    request_origin = request.headers.get("origin")
    if request_origin not in {None, _ORIGIN}:
        return JSONResponse(
            status_code=403,
            content={"detail": "CALENDAR_SIDECAR_ORIGIN_DENIED"},
        )
    if request.headers.get("x-tenant-id") != _TENANT:
        return JSONResponse(
            status_code=403,
            content={"detail": "CALENDAR_SIDECAR_TENANT_MISMATCH"},
        )
    return await call_next(request)


@app.get("/{full_path:path}")
async def forward_calendar_read(full_path: str, request: Request) -> Response:
    """Forward one allowlisted GET to canonical EOS without altering identity.

    The destination is fixed to loopback EOS. Only the existing Authorization,
    X-Tenant-ID and Accept headers are forwarded. The request path and raw query
    remain intact; response status, body and safe representation headers are
    returned unchanged. Canonical EOS owns authentication and authorization.
    """
    del full_path  # Route confinement is enforced before dispatch by middleware.
    headers = {
        name: request.headers[name]
        for name in _FORWARD_HEADERS
        if name in request.headers
    }
    target = request.url.path
    if request.url.query:
        target = f"{target}?{request.url.query}"
    try:
        upstream = await request.app.state.eos_client.get(target, headers=headers)
    except httpx.TimeoutException:
        return JSONResponse(
            status_code=504,
            content={"detail": "CANONICAL_EOS_CALENDAR_READ_TIMEOUT"},
        )
    except httpx.RequestError:
        return JSONResponse(
            status_code=502,
            content={"detail": "CANONICAL_EOS_CALENDAR_READ_UNAVAILABLE"},
        )
    response_headers = {
        name: upstream.headers[name]
        for name in _RESPONSE_HEADERS
        if name in upstream.headers
    }
    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        headers=response_headers,
    )


# ARTIFACT: tools/eos/engineering/isolated_calendar_sidecar.py
# VERSION: v1.1.0-HR21-CANONICAL-READONLY-FORWARDER
# AUTHORITY BOUNDARY: Canonical EOS alone authenticates and authorizes HR reads.
# TENANT POSTURE: Exact configured synthetic tenant; canonical EOS revalidates it.
# FAIL-CLOSED POSTURE: Only exact GET routes; fixed loopback destination; no database.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
