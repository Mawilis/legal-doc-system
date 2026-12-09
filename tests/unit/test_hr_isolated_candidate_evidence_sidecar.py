"""
TITLE: WILSY HR Live Evidence Sidecar Boundary Tests
VERSION: v1.0.0-EXACT-LOOPBACK-ROUTES
AUTHORITY: Synthetic EOS evidence transport safety certification.
EPITOME: Demonstrate fail-closed scope, private key, only allowed evidence endpoints, CORS and unowned tenant rejection.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr_isolated_candidate_evidence_sidecar.py
COLLABORATION / OWNERSHIP: Isolated candidate sidecar and original EOS IAM.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.0-EXACT-LOOPBACK-ROUTES ensures no unauthorized app endpoints, cross-origin or cross-tenant evidence operations are exposed.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic tokens and 32-byte disposable test keys only; no real database.
TENANT BOUNDARY: Exact test UUID tenant.
AUTHORITY BOUNDARY: No EOS IAM bypass or token generation; no business commands.
FINANCIAL AUTHORITY BOUNDARY: No finance.
TRANSACTION BOUNDARY: No Mongo writes.
FAIL-CLOSED POSTURE: Missing scope, unsafe source, mismatched origin and tenant all deny.
"""
from __future__ import annotations

import importlib
import os
import sys

from fastapi.testclient import TestClient
import pytest


@pytest.fixture
def sidecar(tmp_path, monkeypatch):
    key=tmp_path/"private.key"
    key.write_bytes(os.urandom(32))
    key.chmod(0o600)
    env={
        "WILSY_HR_APPLICANT_KMS_PROVIDER":"ISOLATED_AESGCM",
        "WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER":"ISOLATED_AESGCM_MONGO",
        "WILSY_ENGINEERING_HR_EVIDENCE_SIDECAR":"1",
        "WILSY_HR_EVIDENCE_TENANT":"browser-tenant-12345678901234567890123456789012",
        "WILSY_HR_EVIDENCE_ORIGIN":"http://127.0.0.1:65436",
        "WILSY_HR_EVIDENCE_KEY_FILE":str(key),
        "WILSY_ENGINEERING_MANAGED_HR":"1",
        "WILSY_ENGINEERING_TEST_MODE":"isolated",
        "WILSY_ENV":"test","ENV":"development",
        "MONGODB_URI":"mongodb://127.0.0.1:65418/wilsy_l8_8m_r3_engineering_disposable",
        "AWS_EC2_METADATA_DISABLED":"true",
        "AWS_SHARED_CREDENTIALS_FILE":os.devnull,
        "AWS_CONFIG_FILE":os.devnull,
        "WILSY_JWT_SECRET":"synthetic-issuer-never-production",
    }
    for k,v in env.items():
        monkeypatch.setenv(k,v)
    path="tools.eos.engineering.isolated_candidate_evidence_sidecar"
    sys.modules.pop(path,None)
    module=importlib.import_module(path)
    try:
        yield module,env,key
    finally:
        sys.modules.pop(path,None)


def test_exact_scope_configuration_and_key_permission_required(sidecar):
    module,env,key=sidecar
    assert module.validate_environment(env)==(
        env["WILSY_HR_EVIDENCE_TENANT"],env["WILSY_HR_EVIDENCE_ORIGIN"])
    with pytest.raises(RuntimeError,match="SIDECAR_EXPLICIT_MODE_REQUIRED"):
        module.validate_environment(dict(env,WILSY_ENGINEERING_HR_EVIDENCE_SIDECAR=""))
    with pytest.raises(RuntimeError,match="SIDECAR_EXACT_LOCAL_ORIGIN_REQUIRED"):
        module.validate_environment(dict(env,WILSY_HR_EVIDENCE_ORIGIN="http://localhost:65436"))
    key.chmod(0o644)
    with pytest.raises(Exception,match="KEY_CUSTODY_UNVERIFIED"):
        module.validate_environment(env)


def test_only_binary_custody_routes_exposed_without_iam_bypass(sidecar):
    module,env,_=sidecar
    client=TestClient(module.app)
    allowed="/api/hr/hiring/candidates/CND-TEST/evidence/EVD-TEST/EVV-TEST"
    assert client.get("/api/hr/hiring/candidates").status_code==404
    assert client.post("/api/hr/hiring/candidates",json={}).status_code==404
    assert client.get("/api/kernel").status_code==404
    wrong=client.get(allowed,headers={"x-tenant-id":"browser-tenant-OTHER",
                                      "origin":env["WILSY_HR_EVIDENCE_ORIGIN"]})
    assert wrong.status_code==403
    unknown=client.get(allowed,headers={"x-tenant-id":env["WILSY_HR_EVIDENCE_TENANT"],
                                      "origin":"http://127.0.0.1:5173"})
    assert unknown.status_code==403
    preflight=client.options(allowed,headers={
        "origin":env["WILSY_HR_EVIDENCE_ORIGIN"],
        "access-control-request-method":"PUT",
        "access-control-request-headers":"authorization,x-tenant-id,x-evidence-kind,x-quantum-verified,x-request-seal",
    })
    assert preflight.status_code==200
    assert preflight.headers.get("access-control-allow-origin")==env["WILSY_HR_EVIDENCE_ORIGIN"]
    denied=client.options(allowed,headers={
        "origin":"http://127.0.0.1:5173",
        "access-control-request-method":"PUT",
    })
    assert denied.status_code in (400,403)

# ARTIFACT: tests/unit/test_hr_isolated_candidate_evidence_sidecar.py
# VERSION: v1.0.0-EXACT-LOOPBACK-ROUTES
# AUTHORITY BOUNDARY: Never tests or replaces production IAM.
# TENANT POSTURE: Synthetic only.
# FAIL-CLOSED POSTURE: Unauthorized route/origin/tenant denied.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
