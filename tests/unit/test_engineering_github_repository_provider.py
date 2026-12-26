"""GitHub installation boundary tests.
TITLE: WILSY OS Engineering GitHub Provider Certificate
VERSION: v1.0.0-GITHUB-PROVIDER-CERT
AUTHORITY: Synthetic tests only.
EPITOME: Verify exact tenant binding and bounded read-only provider projection.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_engineering_github_repository_provider.py
COLLABORATION / OWNERSHIP: Engineering provider adapter.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.0.0-GITHUB-PROVIDER-CERT tests binding isolation, scope and provider identity.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Mock HTTP; no real credentials or network.
TENANT BOUNDARY: Synthetic exact tenant/project/record.
AUTHORITY BOUNDARY: No real provider action.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
import json

import pytest
from fastapi import HTTPException

from tools.eos.engineering import github_repository_provider as provider

RECORD = {"tenant_id": "TENANT-A", "project_id": "prj-" + "a"*48,
          "record_id": "ecr-" + "b"*48, "revision": 1, "kind": "REPOSITORY",
          "state": "ACTIVE", "reference": "https://github.com/acme/plant"}
BINDING = {**{k: RECORD[k] for k in ("tenant_id", "project_id", "record_id", "revision")},
           "installation_id": 7, "repository_id": 8, "repository": "acme/plant"}


def setup_binding(monkeypatch, bindings=None):
    monkeypatch.setenv("WILSY_ENGINEERING_GITHUB_BINDINGS", json.dumps([BINDING] if bindings is None else bindings))
    monkeypatch.setenv("WILSY_ENGINEERING_GITHUB_APP_ID", "42")
    monkeypatch.setenv("WILSY_ENGINEERING_GITHUB_APP_PRIVATE_KEY", "mock")
    monkeypatch.setattr(provider.jwt, "encode", lambda *a, **k: "app-token")


def test_binding_requires_exact_current_revision_and_reference(monkeypatch):
    setup_binding(monkeypatch)
    assert provider.resolve_binding(RECORD) == BINDING
    for changes in ({"tenant_id":"TENANT-B"}, {"revision":2}, {"reference":"https://github.com/acme/other"}, {"state":"ARCHIVED"}):
        with pytest.raises(HTTPException):
            provider.resolve_binding({**RECORD, **changes})
    setup_binding(monkeypatch, [BINDING, {**BINDING, "tenant_id":"TENANT-B"}])
    with pytest.raises(HTTPException, match="ENGINEERING_GITHUB_BINDINGS_INVALID"):
        provider.resolve_binding(RECORD)


def test_observation_uses_exact_repository_and_read_permissions(monkeypatch):
    setup_binding(monkeypatch)
    calls = []
    sha = "a"*40
    def request(client, method, path, token, deadline, payload=None):
        calls.append((method,path,token,payload))
        if method == "POST":
            return {"token":"installation-token", "permissions":provider._PERMISSIONS}
        if path.endswith("/branches?per_page=10"):
            return [{"name":"main","commit":{"sha":sha}}]
        if "/pulls?" in path:
            return [{"number":1,"title":"Change","draft":False,"head":{"sha":sha}}]
        if "/actions/runs?" in path:
            return {"workflow_runs":[{"id":3,"run_attempt":1,"name":"CI","status":"completed","conclusion":"success","head_sha":sha}]}
        return {"id":8,"full_name":"acme/plant","archived":False,"default_branch":"main"}
    monkeypatch.setattr(provider, "_request", request)
    observation = provider.read_repository(RECORD)
    assert calls[0] == ("POST","/app/installations/7/access_tokens","app-token",
                        {"repository_ids":[8],"permissions":provider._PERMISSIONS})
    assert all(method == "GET" and path.startswith("/repos/acme/plant") and token == "installation-token"
               for method,path,token,_ in calls[1:])
    assert observation["workflow_runs"][0]["conclusion"] == "success"
    assert "installation-token" not in json.dumps(observation)


def test_provider_identity_and_write_token_denied(monkeypatch):
    setup_binding(monkeypatch)
    monkeypatch.setattr(provider, "_request", lambda *a, **k: {"token":"bad","permissions":{**provider._PERMISSIONS,"actions":"write"}})
    with pytest.raises(HTTPException, match="ENGINEERING_GITHUB_TOKEN_SCOPE_INVALID"):
        provider.read_repository(RECORD)
    def wrong_repo(client,method,path,token,deadline,payload=None):
        return {"token":"read","permissions":provider._PERMISSIONS} if method == "POST" else {"id":9,"full_name":"acme/plant","archived":False}
    monkeypatch.setattr(provider, "_request", wrong_repo)
    with pytest.raises(HTTPException, match="ENGINEERING_GITHUB_REPOSITORY_ID_UNVERIFIED"):
        provider.read_repository(RECORD)


# ARTIFACT: tests/unit/test_engineering_github_repository_provider.py
# VERSION: v1.0.0-GITHUB-PROVIDER-CERT
# AUTHORITY BOUNDARY: Synthetic tests only.
# TENANT POSTURE: Exact synthetic scoped binding.
# FAIL-CLOSED POSTURE: Changed record, foreign tenant, write permission and wrong repo denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
