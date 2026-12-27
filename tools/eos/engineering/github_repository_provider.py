"""Read-only GitHub App repository provider for tenant Engineering.
TITLE: WILSY OS GitHub Repository Provider
VERSION: v1.0.0-EXACT-INSTALLATION-READ
AUTHORITY: Server-managed installation binding and current EOS Projects authority.
EPITOME: Fetch bounded repository, branch, pull request and Actions observations.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/github_repository_provider.py
COLLABORATION / OWNERSHIP: Engineering provider adapter; EOS owns tenant authority.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.0.0-EXACT-INSTALLATION-READ introduces repository-ID-scoped short-lived read-only credentials, fixed host and bounded response projection.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Server-only App key; no credentials, arbitrary URLs, redirects or raw provider payloads exposed.
TENANT BOUNDARY: Binding includes exact tenant, project, record ID and revision.
AUTHORITY BOUNDARY: Observations only; no workflow dispatch, merge, deployment or rollback.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import json
import os
import re
import time
from datetime import datetime, timezone
from typing import Any

import httpx
import jwt
from fastapi import HTTPException

_HOST = "https://api.github.com"
_REPO = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}")
_PERMISSIONS = {"metadata": "read", "contents": "read", "pull_requests": "read", "actions": "read"}
_MAX_BYTES = 2 * 1024 * 1024
_LIMIT = 10


def _unavailable(code: str = "ENGINEERING_GITHUB_PROVIDER_UNAVAILABLE") -> HTTPException:
    return HTTPException(503, code)


def _positive(value: object) -> bool:
    return type(value) is int and 0 < value <= 9007199254740991


def _repo_name(value: object) -> bool:
    return isinstance(value, str) and _REPO.fullmatch(value) is not None and value.split("/")[1] not in {".", ".."}


def resolve_binding(record: dict[str, Any]) -> dict[str, Any]:
    """Resolve an independently provisioned exact record-revision binding.

    Descriptive user-entered reference is not an installation grant. Deployment
    configuration must bind the numeric immutable repository ID and installation
    to the exact EOS tenant/project/record/revision. No fallback or shared
    repository across different tenants is accepted.
    """
    if record.get("kind") != "REPOSITORY" or record.get("state") != "ACTIVE":
        raise HTTPException(409, "ENGINEERING_GITHUB_ACTIVE_REPOSITORY_REQUIRED")
    raw = os.environ.get("WILSY_ENGINEERING_GITHUB_BINDINGS", "")
    if not raw:
        raise _unavailable("ENGINEERING_GITHUB_ENROLLMENT_REQUIRED")
    try:
        values = json.loads(raw)
        if not isinstance(values, list) or len(values) > 500:
            raise ValueError
        expected = {"tenant_id", "project_id", "record_id", "revision",
                    "installation_id", "repository_id", "repository"}
        seen: set[tuple[Any, ...]] = set()
        owners: dict[int, str] = {}
        matches = []
        for binding in values:
            if (not isinstance(binding, dict) or set(binding) != expected
                    or not all(isinstance(binding[k], str) and binding[k] for k in
                               ("tenant_id", "project_id", "record_id"))
                    or not all(_positive(binding[k]) for k in ("revision", "installation_id", "repository_id"))
                    or not _repo_name(binding["repository"])):
                raise ValueError
            key = tuple(binding[k] for k in ("tenant_id", "project_id", "record_id", "revision"))
            if key in seen:
                raise ValueError
            seen.add(key)
            prior = owners.setdefault(binding["repository_id"], binding["tenant_id"])
            if prior != binding["tenant_id"]:
                raise ValueError
            if all(binding[k] == record.get(k) for k in ("tenant_id", "project_id", "record_id", "revision")):
                matches.append(binding)
        if len(matches) != 1:
            raise _unavailable("ENGINEERING_GITHUB_ENROLLMENT_REQUIRED")
        selected = matches[0]
        if record.get("reference") != "https://github.com/" + selected["repository"]:
            raise HTTPException(409, "ENGINEERING_GITHUB_REFERENCE_CHANGED")
        return dict(selected)
    except (ValueError, TypeError, KeyError) as error:
        raise _unavailable("ENGINEERING_GITHUB_BINDINGS_INVALID") from error


def _request(client: httpx.Client, method: str, path: str, token: str,
             deadline: float, payload: dict[str, Any] | None = None) -> Any:
    if time.monotonic() >= deadline:
        raise _unavailable("ENGINEERING_GITHUB_DEADLINE_EXCEEDED")
    headers = {"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "Wilsy-Engineering"}
    try:
        with client.stream(method, _HOST + path, headers=headers, json=payload) as response:
            if response.status_code not in {200, 201}:
                if response.status_code in {401, 403, 404}:
                    raise _unavailable("ENGINEERING_GITHUB_ACCESS_UNVERIFIED")
                raise _unavailable()
            body = bytearray()
            for chunk in response.iter_bytes():
                if len(body) + len(chunk) > _MAX_BYTES or time.monotonic() >= deadline:
                    raise _unavailable("ENGINEERING_GITHUB_RESPONSE_LIMIT")
                body.extend(chunk)
            return json.loads(body)
    except (httpx.HTTPError, ValueError) as error:
        raise _unavailable() from error


def _string(value: object, limit: int = 250) -> str:
    if not isinstance(value, str) or len(value) > limit:
        raise _unavailable("ENGINEERING_GITHUB_RESPONSE_INVALID")
    return value


def _sha(value: object) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{40}", value):
        raise _unavailable("ENGINEERING_GITHUB_RESPONSE_INVALID")
    return value


def _list(value: object) -> list[dict[str, Any]]:
    if not isinstance(value, list) or len(value) > _LIMIT or not all(isinstance(x, dict) for x in value):
        raise _unavailable("ENGINEERING_GITHUB_RESPONSE_INVALID")
    return value


def read_repository(record: dict[str, Any]) -> dict[str, Any]:
    """Fetch a fresh bounded provider observation, with no provider writes.

    Installation credentials are scoped to one numeric repository and read-only
    permissions. Raw responses, credentials and errors never leave the adapter.
    The caller must independently recheck the source record before returning.
    """
    binding = resolve_binding(record)
    app_id = os.environ.get("WILSY_ENGINEERING_GITHUB_APP_ID", "")
    private_key = os.environ.get("WILSY_ENGINEERING_GITHUB_APP_PRIVATE_KEY", "")
    if not app_id.isdigit() or not private_key:
        raise _unavailable("ENGINEERING_GITHUB_ENROLLMENT_REQUIRED")
    now = int(time.time())
    try:
        app_token = jwt.encode({"iat": now - 60, "exp": now + 480, "iss": app_id},
                               private_key, algorithm="RS256")
    except (ValueError, TypeError, jwt.PyJWTError) as error:
        raise _unavailable("ENGINEERING_GITHUB_APP_KEY_INVALID") from error
    deadline = time.monotonic() + 25
    try:
        with httpx.Client(timeout=httpx.Timeout(5.0), follow_redirects=False, trust_env=False) as client:
            credentials = _request(client, "POST", "/app/installations/" + str(binding["installation_id"]) + "/access_tokens",
                                   app_token, deadline, {"repository_ids": [binding["repository_id"]], "permissions": _PERMISSIONS})
            if not isinstance(credentials, dict) or not isinstance(credentials.get("token"), str) or not credentials["token"]:
                raise _unavailable("ENGINEERING_GITHUB_ACCESS_UNVERIFIED")
            permissions = credentials.get("permissions")
            if (not isinstance(permissions, dict) or any(value != "read" for value in permissions.values())
                    or any(permissions.get(key) != value for key, value in _PERMISSIONS.items())):
                raise _unavailable("ENGINEERING_GITHUB_TOKEN_SCOPE_INVALID")
            token = credentials["token"]
            root = "/repos/" + binding["repository"]
            repository = _request(client, "GET", root, token, deadline)
            if (not isinstance(repository, dict) or repository.get("id") != binding["repository_id"]
                    or repository.get("full_name") != binding["repository"] or type(repository.get("archived")) is not bool):
                raise _unavailable("ENGINEERING_GITHUB_REPOSITORY_ID_UNVERIFIED")
            branches = _list(_request(client, "GET", root + "/branches?per_page=10", token, deadline))
            pulls = _list(_request(client, "GET", root + "/pulls?state=open&per_page=10", token, deadline))
            runs = _request(client, "GET", root + "/actions/runs?per_page=10&exclude_pull_requests=true", token, deadline)
            if not isinstance(runs, dict):
                raise _unavailable("ENGINEERING_GITHUB_RESPONSE_INVALID")
            workflows = _list(runs.get("workflow_runs"))
            branch_items = [{"name": _string(row.get("name")), "head_sha": _sha(row["commit"]["sha"])} for row in branches]
            pull_items = []
            for row in pulls:
                if not _positive(row.get("number")) or type(row.get("draft")) is not bool:
                    raise _unavailable("ENGINEERING_GITHUB_RESPONSE_INVALID")
                pull_items.append({"number": row["number"], "title": _string(row.get("title")),
                                   "draft": row["draft"], "head_sha": _sha(row["head"]["sha"])})
            run_items = []
            for row in workflows:
                if not _positive(row.get("id")) or not _positive(row.get("run_attempt")):
                    raise _unavailable("ENGINEERING_GITHUB_RESPONSE_INVALID")
                run_items.append({"id": row["id"], "attempt": row["run_attempt"],
                                  "name": _string(row.get("name")),
                                  "status": _string(row.get("status")),
                                  "conclusion": None if row.get("conclusion") is None else _string(row["conclusion"]),
                                  "head_sha": _sha(row.get("head_sha"))})
            return {"repository": binding["repository"], "repository_id": binding["repository_id"],
                    "default_branch": _string(repository.get("default_branch")),
                    "archived": repository["archived"], "branches": branch_items,
                    "pull_requests": pull_items, "workflow_runs": run_items,
                    "observed_at": datetime.now(timezone.utc).isoformat(), "page_limit": _LIMIT}
    except (KeyError, TypeError, AttributeError) as error:
        raise _unavailable("ENGINEERING_GITHUB_RESPONSE_INVALID") from error


# ARTIFACT: tools/eos/engineering/github_repository_provider.py
# VERSION: v1.0.0-EXACT-INSTALLATION-READ
# AUTHORITY BOUNDARY: Read-only provider observation; no release or execution.
# TENANT POSTURE: Exact independently provisioned tenant/project/record revision.
# FAIL-CLOSED POSTURE: Unbound, changed, mismatched, malformed or denied provider source fails.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
