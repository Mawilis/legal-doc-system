# TITLE: Isolated applicant intake sidecar
# VERSION: v1.1.0-SCREENING-IDENTITY
# AUTHORITY: Local Engineering synthetic HR only.
# EPITOME: Reuse governed applicant custody and intake routes on loopback.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/isolated_applicant_sidecar.py
# COLLABORATION / OWNERSHIP: EOS HR engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.1.0-SCREENING-IDENTITY admits exact authorized screening name read.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: No plaintext persistence or token issuance.
# TENANT BOUNDARY: Exact synthetic tenant only.
# AUTHORITY BOUNDARY: Original EOS route IAM.
# FINANCIAL AUTHORITY BOUNDARY: None.
import os
import re
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from tools.eos.engineering.isolated_applicant_kms import read_isolated_applicant_key
from tools.eos.kernel.db import connect_db, get_database
from tools.eos.api.hiring_lifecycle_router import router
from tools.eos.api.errors import register_error_handlers

tenant=os.environ.get("WILSY_HR_SIDECAR_TENANT","")
origin=os.environ.get("WILSY_HR_SIDECAR_ORIGIN","")
if not re.fullmatch(r"browser-tenant-[a-f0-9]{32}",tenant) or not re.fullmatch(r"http://(?:127\.0\.0\.1|localhost):[0-9]{4,5}",origin) or not os.environ.get("WILSY_JWT_SECRET"):
    raise RuntimeError("APPLICANT_SIDECAR_SCOPE_DENIED")
read_isolated_applicant_key()

@asynccontextmanager
async def lifespan(app):
    ok,_=connect_db()
    if not ok or get_database() is None:
        raise RuntimeError("APPLICANT_SIDECAR_MONGO_UNAVAILABLE")
    yield

app=FastAPI(lifespan=lifespan,docs_url=None,redoc_url=None,openapi_url=None)
register_error_handlers(app)
app.add_middleware(CORSMiddleware,allow_origins=[origin],allow_methods=["GET","POST","OPTIONS"],allow_headers=["*"],allow_credentials=False)
allowed={
    "/api/hr/hiring/profiles/readiness":"GET",
    "/api/hr/hiring/profiles":"POST",
    "/api/hr/hiring/candidates/intake":"POST",
}

@app.middleware("http")
async def scope(request:Request,call_next):
    method = allowed.get(request.url.path)
    if re.fullmatch(r"/api/hr/hiring/candidates/CND-[A-F0-9]{32}/screening-identity", request.url.path):
        method = "GET"
    if method is None or request.method not in (method,"OPTIONS"):
        return JSONResponse(status_code=404,content={"detail":"SIDECAR_ROUTE_NOT_EXPOSED"})
    if request.headers.get("origin") not in (None,origin):
        return JSONResponse(status_code=403,content={"detail":"SIDECAR_ORIGIN_DENIED"})
    if request.method!="OPTIONS" and request.headers.get("x-tenant-id")!=tenant:
        return JSONResponse(status_code=403,content={"detail":"SIDECAR_TENANT_MISMATCH"})
    return await call_next(request)

app.include_router(router,prefix="/api")
# ARTIFACT: tools/eos/engineering/isolated_applicant_sidecar.py
# VERSION: v1.1.0-SCREENING-IDENTITY
# AUTHORITY BOUNDARY: Existing EOS IAM only.
# TENANT POSTURE: Exact synthetic tenant.
# FAIL-CLOSED POSTURE: Scope, key and Mongo required.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
