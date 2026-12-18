"""TITLE: WILSY OS HR21 isolated read-only interview calendar sidecar.
VERSION: v1.0.0-HR21-READONLY-CALENDAR-SIDECAR
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Expose only authenticated, source-backed interview calendar event
    readback to the existing synthetic browser tenant on a loopback sidecar.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/isolated_calendar_sidecar.py
COLLABORATION / OWNERSHIP: EOS HR engineering; reuses canonical hiring and
    interview-session routes without introducing a second authorization source.
CERTIFICATION / UPDATE DATE: 2026-12-18.
CHANGELOG: v1.0.0-HR21-READONLY-CALENDAR-SIDECAR exposes only current interview
    calendar-event list and exact job readback; all command and OAuth routes are
    denied at the transport boundary.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: Loopback-only Mongo target, exact synthetic tenant,
    exact local browser origin, existing bearer/JWT and EOS IAM; no provider
    credentials, OAuth callbacks, calendar writes, invitation delivery, or
    token custody are exposed.
TENANT BOUNDARY: Tenant header is pinned to one synthetic browser tenant;
    authoritative tenant identity is still derived from the authenticated EOS
    context and verified by the canonical route.
AUTHORITY BOUNDARY: Read-only transport adapter; canonical EOS route IAM and
    source transactions remain the sole authorization and truth authorities.
FINANCIAL AUTHORITY BOUNDARY: No financial execution; Kennel EOS exclusively.
"""
from __future__ import annotations

import os
import re
from collections.abc import Awaitable, Callable
from contextlib import asynccontextmanager
from typing import AsyncIterator
from urllib.parse import urlsplit

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from tools.eos.api.errors import register_error_handlers
from tools.eos.api.hiring_lifecycle_router import router as hiring_router
from tools.eos.kernel.db import connect_db, get_database, resolve_mongo_uri


_TENANT_PATTERN = re.compile(r"browser-tenant-[a-f0-9]{32}\Z")
_ORIGIN_PATTERN = re.compile(
    r"http://(?:127\.0\.0\.1|localhost):[0-9]{4,5}\Z"
)
_DATABASE_PATTERN = re.compile(
    r"wilsy_l8_8m_r3_engineering_[a-f0-9]{20}\Z"
)
_CALENDAR_READ_PATTERN = re.compile(
    r"/api/hr/hiring/candidates/CND-[A-F0-9]{32}/interviews/"
    r"IVS-[A-F0-9]{32}/calendar-events(?:/CJ-[A-F0-9]{32})?\Z"
)


def _required_environment() -> tuple[str, str]:
    """Validate the fixed synthetic tenant and local browser origin.

    The tenant and origin are deployment configuration, not request inputs.
    Missing or malformed scope prevents the sidecar from importing as an app.
    """
    tenant = os.environ.get("WILSY_HR_CALENDAR_SIDECAR_TENANT", "")
    origin = os.environ.get("WILSY_HR_CALENDAR_SIDECAR_ORIGIN", "")
    if (
        _TENANT_PATTERN.fullmatch(tenant) is None
        or _ORIGIN_PATTERN.fullmatch(origin) is None
        or not os.environ.get("WILSY_JWT_SECRET")
    ):
        raise RuntimeError("CALENDAR_SIDECAR_SCOPE_DENIED")
    return tenant, origin


def _require_disposable_loopback_database() -> None:
    """Reject production, remote, credentialed, and non-disposable Mongo targets.

    The sidecar is intentionally restricted to the established local
    engineering database namespace. Canonical EOS route authorization remains
    mandatory after this transport-level environment check.
    """
    if (
        os.environ.get("ENV", "").strip().lower() != "development"
        or os.environ.get("WILSY_ENV", "").strip().lower() != "test"
    ):
        raise RuntimeError("CALENDAR_SIDECAR_ENVIRONMENT_DENIED")
    uri = resolve_mongo_uri()
    if not isinstance(uri, str) or not uri:
        raise RuntimeError("CALENDAR_SIDECAR_MONGO_UNAVAILABLE")
    try:
        parsed = urlsplit(uri)
        database = parsed.path.removeprefix("/")
        local_target = parsed.hostname in {"127.0.0.1", "localhost"}
        no_credentials = parsed.username is None and parsed.password is None
    except ValueError as error:
        raise RuntimeError("CALENDAR_SIDECAR_MONGO_SCOPE_DENIED") from error
    if (
        parsed.scheme != "mongodb"
        or not local_target
        or not no_credentials
        or _DATABASE_PATTERN.fullmatch(database) is None
    ):
        raise RuntimeError("CALENDAR_SIDECAR_MONGO_SCOPE_DENIED")


_TENANT, _ORIGIN = _required_environment()
_require_disposable_loopback_database()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Connect only to the validated disposable local database.

    Startup verifies availability; it does not provision indexes, write records,
    queue jobs, attach IAM, or contact a calendar provider.
    """
    connected, _ = connect_db()
    if not connected or get_database() is None:
        raise RuntimeError("CALENDAR_SIDECAR_MONGO_UNAVAILABLE")
    yield


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
register_error_handlers(app)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[_ORIGIN],
    allow_methods=["GET", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Tenant-ID"],
    allow_credentials=False,
)


@app.middleware("http")
async def calendar_read_scope(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Permit only two exact GET readback shapes for the pinned tenant."""
    path_allowed = _CALENDAR_READ_PATTERN.fullmatch(request.url.path) is not None
    if not path_allowed or request.method not in {"GET", "OPTIONS"}:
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
    if request.method != "OPTIONS" and request.headers.get("x-tenant-id") != _TENANT:
        return JSONResponse(
            status_code=403,
            content={"detail": "CALENDAR_SIDECAR_TENANT_MISMATCH"},
        )
    return await call_next(request)


# Reuse the canonical route implementations, their EOS dependencies, and
# snapshot source verification. Middleware above denies every non-read route.
app.include_router(hiring_router, prefix="/api")


# ARTIFACT: tools/eos/engineering/isolated_calendar_sidecar.py
# VERSION: v1.0.0-HR21-READONLY-CALENDAR-SIDECAR
# AUTHORITY BOUNDARY: Existing authenticated EOS IAM and source checks only.
# TENANT POSTURE: One exact synthetic browser tenant; no caller-selected tenant.
# FAIL-CLOSED POSTURE: Local disposable Mongo, exact origin, exact GET routes.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
