"""
TITLE: WILSY Isolated HR Candidate Evidence Sidecar
VERSION: v1.0.0-NONDESTRUCTIVE-EVIDENCE-ONLY
AUTHORITY: Explicit local Engineering synthetic HR evidence transport.
EPITOME: Provides only original EOS authorized candidate binary evidence routes without restarting the HR process holding the existing applicant encryption key.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/isolated_candidate_evidence_sidecar.py
COLLABORATION / OWNERSHIP: EOS candidate evidence upload router, Ken(n)el canonical Mongo connector and original managed HR Vite origin.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.0-NONDESTRUCTIVE-EVIDENCE-ONLY restricts a loopback service to exactly two original authorized evidence endpoints with candidate-evidence provider selection confined to synthetic test process.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Never grants issuer tokens, never exposes applicant profiles, no generic EOS routes and no AWS credentials; strict CORS origin.
TENANT BOUNDARY: Exact currently authenticated synthetic browser tenant, no production tenancy or fallback.
AUTHORITY BOUNDARY: Existing RequireTenantAuthorization permissions and membership/currentness remain authoritative.
FINANCIAL AUTHORITY BOUNDARY: No finance endpoints or operations.
TRANSACTION BOUNDARY: Original governed evidence upload and custody metadata only, without candidate transitions.
FAIL-CLOSED POSTURE: Missing exact runtime scope, intended origin, external key or Mongo prevents service startup.
"""
from __future__ import annotations

from contextlib import asynccontextmanager
import os
from urllib.parse import urlsplit
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from tools.eos.engineering.isolated_candidate_evidence_storage import (
    isolated_evidence_admitted, read_local_key,
)
from tools.eos.kernel.db import connect_db, get_database
from tools.eos.api.candidate_evidence_upload_router import (
    router as evidence_router, ensure_candidate_evidence_upload_indexes,
)
from tools.eos.api.errors import register_error_handlers


def validate_environment(environ: dict[str, str]) -> tuple[str, str]:
    if not isolated_evidence_admitted(environ):
        raise RuntimeError("SIDECAR_ISOLATED_EVIDENCE_SCOPE_REQUIRED")
    if environ.get("WILSY_ENGINEERING_HR_EVIDENCE_SIDECAR") != "1":
        raise RuntimeError("SIDECAR_EXPLICIT_MODE_REQUIRED")
    tenant = environ.get("WILSY_HR_EVIDENCE_TENANT", "")
    if not tenant.startswith("browser-tenant-") or len(tenant) != 47:
        raise RuntimeError("SIDECAR_EXACT_SYNTHETIC_TENANT_REQUIRED")
    origin = environ.get("WILSY_HR_EVIDENCE_ORIGIN", "")
    target = urlsplit(origin)
    if (target.scheme != "http" or target.hostname != "127.0.0.1"
            or not target.port or target.username or target.password
            or target.path not in ("", "/") or target.query or target.fragment):
        raise RuntimeError("SIDECAR_EXACT_LOCAL_ORIGIN_REQUIRED")
    if not environ.get("WILSY_JWT_SECRET"):
        raise RuntimeError("SIDECAR_ORIGINAL_SESSION_ISSUER_UNAVAILABLE")
    read_local_key(environ.get("WILSY_HR_EVIDENCE_KEY_FILE", ""), environ=environ)
    return tenant, origin.rstrip("/")


TENANT, ORIGIN = validate_environment(dict(os.environ))


@asynccontextmanager
async def lifespan(_app: FastAPI):
    ok, _ = connect_db()
    if not ok or get_database() is None:
        raise RuntimeError("SIDECAR_OWNED_MONGO_UNAVAILABLE")
    # No applicant profile key is initialized, read or reissued.
    ensure_candidate_evidence_upload_indexes()
    yield


app = FastAPI(
    title="WILSY isolated synthetic candidate evidence sidecar",
    docs_url=None, redoc_url=None, openapi_url=None,
    lifespan=lifespan,
)
register_error_handlers(app)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[ORIGIN],
    allow_credentials=False,
    allow_methods=["PUT", "GET", "OPTIONS"],
    allow_headers=[
        "Authorization", "X-Tenant-ID", "Content-Type", "X-Evidence-Media-Type",
        "X-Evidence-Filename", "X-Evidence-Kind", "X-Offer-Id",
        "X-Quantum-Verified", "X-Trace-Id", "X-Forensic-Timestamp",
        "X-Cryptographic-Nonce", "X-Request-Seal",
    ],
    expose_headers=["Content-Length", "X-Content-Digest-SHA3-512"],
    max_age=300,
)


@app.middleware("http")
async def reject_unowned_requests(request: Request, call_next):
    path = request.url.path
    # No token or PII data is printed or accepted on any other route.
    from re import fullmatch
    evidence_path = fullmatch(
        r"/api/hr/hiring/candidates/[A-Za-z0-9._:-]{1,256}"
        r"/evidence/[A-Za-z0-9._:-]{1,256}/[A-Za-z0-9._:-]{1,256}", path,
    )
    if not evidence_path or request.method not in ("PUT", "GET", "OPTIONS"):
        return JSONResponse(status_code=404, content={"detail":"SIDECAR_ROUTE_NOT_EXPOSED"})
    if request.method == "OPTIONS":
        if request.headers.get("origin") != ORIGIN:
            return JSONResponse(status_code=403, content={"detail":"SIDECAR_ORIGIN_DENIED"})
        return await call_next(request)
    if request.headers.get("x-tenant-id") != TENANT:
        return JSONResponse(status_code=403, content={"detail":"SIDECAR_TENANT_MISMATCH"})
    # Explicit browser origin restriction; non-browser requests still need EOS IAM.
    origin = request.headers.get("origin")
    if origin and origin != ORIGIN:
        return JSONResponse(status_code=403, content={"detail":"SIDECAR_ORIGIN_DENIED"})
    return await call_next(request)


app.include_router(evidence_router, prefix="/api")

# ARTIFACT: tools/eos/engineering/isolated_candidate_evidence_sidecar.py
# VERSION: v1.0.0-NONDESTRUCTIVE-EVIDENCE-ONLY
# AUTHORITY BOUNDARY: EOS evidence upload/read only; no independent stage or applicant approval.
# TENANT POSTURE: Exact managed HR synthetic browser tenant.
# FAIL-CLOSED POSTURE: Missing exact scope or IAM prevents upload/read.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
