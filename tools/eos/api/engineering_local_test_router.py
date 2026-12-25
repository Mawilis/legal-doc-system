"""WILSY EOS local-only Engineering HR test execution.
TITLE: WILSY OS Founder Engineering Development Test Router
VERSION: v1.22.0-PRESERVE-PRACTICE-ON-SOURCE-DRIFT
AUTHORITY: EOS session + current-tenant IAM; process execution isolated to local development.
EPITOME: Founder runs allowlisted platform synthetic source suites from Headquarters,
  without business writes, live candidate identities or arbitrary shell execution.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/engineering_local_test_router.py
CERTIFICATION / UPDATE DATE: 2026-12-16.
CHANGELOG: v1.14.0-MANAGED-AWS-CREDENTIAL-SCOPE marks the managed isolated HR child process as cloud-custody denied without altering its parent launcher AWS authentication context.
CHANGELOG: v1.15.0-SYNTHETIC-IDENTITY-PROOF-EXPORT adds a replay-safe, isolated-practice-only synthetic candidate identity-proof preparation and download operation; no private key, activation token or production source is exposed.
CHANGELOG: v1.16.0-APPLICANT-CUSTODY-RECOVERY-PROPOSAL records an independently
  verified original applicant-custody failure and exposes a non-mutating,
  explicit-authorization recovery proposal; it never generates a replacement
  key, changes ciphertext, or rebinds an existing candidate.
CHANGELOG: v1.17.0-GOVERNED-SYNTHETIC-APPLICANT-RECOVERY adds explicit Founder
  approval, durable owner-only replacement-key custody, transactional profile
  rebind, immutable recovery audit, fresh issuer proof and post-transaction
  verification; production and paying-tenant execution remain denied.
CHANGELOG: v1.18.0-OFFLINE-APPLICANT-RECOVERY admits only the independently
  authorized recovery proposal from the owner-private restored-state descriptor
  when the managed practice process is failed or stopped, treats an empty JSON
  object as a proposal read, and preserves replacement keys until durable
  transaction outcome is independently known.
CHANGELOG: v1.22.0-PRESERVE-PRACTICE-ON-SOURCE-DRIFT retains the existing isolated HR practice company on source drift while withholding new session handoffs; explicit stop and existing TTL remain the only cleanup authorities.
CHANGELOG: v1.21.0-REBOUND-IDENTITY-PROOF-EXPORT admits a verified rebound candidate only with matching committed recovery audit; retains exact signed proof verification and READY gate.
HISTORICAL CHANGELOG: v1.20.0-CANONICAL-RECOVERY-CANDIDATE-TRANSITION excludes Mongo storage metadata from strict candidate hydration and reuses canonical revision/fingerprint transition and audit.
HISTORICAL CHANGELOG: v1.19.0-RECOVERY-PROPOSAL-REPLAY reuses an existing owner-private
  custody proposal when only its observation timestamp differs, returns exact
  source binding and custody failure metadata, and exposes database read errors
  as bounded retryable source failures.
CHANGELOG: v1.13.0-BOUNDED-PUBLIC-GIT-DIAGNOSTICS reports bounded public HTTP, rate limit and transport categories while retaining exact repository and commit verification; no credential or provider payload exposure.
HISTORICAL CHANGELOG: v1.13.0-BOUNDED-PUBLIC-GIT-DIAGNOSTICS refuses dirty practice startup and withdraws session readiness on tracked source edits; safe restart reuses the existing fixed business storage without reseeding.
HISTORICAL CHANGELOG: v1.10.0-PLATFORM-PUBLIC-GIT-OBSERVATION adds an exact canonical local checkout and public GitHub source read under existing local Owner admission; no credentials or provider write authority.
HISTORICAL CHANGELOG: v1.9.0-LOCAL-VERIFICATION-RECEIPTS records private revision-bound terminal verification receipts, bounded failure reasons and elapsed time; exposes historical evidence separately from live readiness.
HISTORICAL CHANGELOG: v1.8.0-PLATFORM-VERIFICATION-CATALOGUE exposes the canonical cross-product suite registry through independent local platform admission and a shared single-flight job controller.
HISTORICAL CHANGELOG: v1.7.0-VERIFIED-PRACTICE-PROFILES selects two fixed synthetic storage profiles; refuses switching a running session and exposes profile-specific recovery codes.
HISTORICAL CHANGELOG: v1.6.0-SELECTIVE-HR-VERIFICATION admits a single fixed HR verification suite or the full set; preserves source revision and local execution boundary.
HISTORICAL CHANGELOG: v1.5.0-PRACTICE-RECOVERY-DIAGNOSTICS exposes bounded runner phase and allowlisted recovery codes without returning raw logs or credentials.
HISTORICAL CHANGELOG: v1.4.0-PRACTICE-LIFECYCLE-RECONCILIATION serializes start/stop, returns existing session status idempotently, preserves diagnostics, and prevents shutdown from reporting stopped before child exit.
CHANGELOG: v1.3.3-FOUR-HOUR-PRACTICE-SESSION-BOUND gives Founder HQ lifecycle control over a real disposable, HR-entitled test business within an embedded separate-origin iframe; current HR Manager and Director tokens are issued only to currently authorized local Founder. Fixed runner owns EOS/Vite/Mongo. Auto expiry and exact owned-process cleanup; never connects production.
CHANGELOG: v1.3.3-FOUR-HOUR-PRACTICE-SESSION-BOUND marks the allowlisted HQ-triggered HR browser subprocess as managed isolated testing, enabling per-run free EOS port and preventing conflict with older fixed-port browser sessions.
CHANGELOG: v1.2.0-DISPOSABLE-HR-PRACTICE-BROWSER adds an allowlisted Docker-disposable real-browser People workflow smoke suite with separately admitted HR Manager and HR Director identities, no external providers or real business data. Separate true hire-to-exit business commands remain uncertified.
SECURITY: Loopback-only, explicitly non-production, canonical WILSY tenant, current
  platform employer IAM and Owner role, fixed argv, minimal environment.
COLLABORATION / OWNERSHIP: Engineering operations and EOS authorization.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Bounded diagnostics only; no raw logs, tokens or paths in status.
TENANT BOUNDARY: Canonical platform Owner only; synthetic isolated business data.
AUTHORITY BOUNDARY: Local test execution only; no production or remote execution.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
PRODUCTION: Never mount in production; no build, Git mutation, merge or deployment.
"""

from __future__ import annotations

import atexit
import base64
from datetime import datetime, timezone
from datetime import timedelta
import hashlib
import json
import os
import re
import signal
import secrets
import stat
import tempfile
from pathlib import Path
import subprocess
import sys
import threading
import time
from urllib.parse import urlsplit
from typing import Any
from uuid import uuid4
import httpx
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from fastapi import APIRouter, Body, Depends, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization, TenantAuthorizationContext,
)
from tools.eos.auth.workspace_bootstrap_projection import WILSY_COMPANY_TENANT_ID
from tools.eos.engineering import isolated_verification_runner as lab
from tools.eos.engineering.engineering_acceptance import _source_revision
from tools.eos.saas.hr.candidate_enrollment_identity_attestation import (
    CandidateEnrollmentIdentityProofError,
    verify_candidate_enrollment_identity_attestation,
)
from tools.eos.workforce.service.identity_issuer_accreditation_currentness import (
    require_current_identity_issuer_accreditation,
)

router = APIRouter(prefix="/engineering/local-tests", tags=["Engineering Local Tests"])
_ROOT = Path(__file__).resolve().parents[3]
_READ = RequireTenantAuthorization(
    "hr:headcount_requisition:read", "hr_headcount_requisition_read",
    platform_employer_permission_id="platform_employer:headcount_requisition:read",
    platform_employer_operation="platform_employer_headcount_requisition_read",
)
_PLATFORM_READ = RequireTenantAuthorization("project:read", "project_list")
_SUITES = {
    "hiring-client": "Hiring · React UI and consent",
    "interview-access": "Interview · IAM and source",
    "interview-workflow": "Interview · governed lifecycle",
    "interview-provider-blocked": "Interview · provider denial",
    "workforce-admission": "Workforce · admission boundaries",
    "hr-test-business-browser": "HR practice company · actual People browser",
}
def _platform_catalog() -> list[dict[str, object]]:
    """Discover source-owned suite IDs from the canonical runner, not UI inventory."""
    return [
        {
            "id": name,
            "label": _SUITES.get(name, name.replace("-", " ").capitalize()),
            "kind": "MONGO" if name == "interview-mongo" else "SOURCE",
            "source_count": len(paths),
        }
        for name, paths in {**lab.SUITES, **lab.CLIENT_SUITES}.items()
    ] + [{"id": "hr-test-business-browser", "label": _SUITES["hr-test-business-browser"],
          "kind": "BROWSER", "source_count": 1}]


def _select_platform_suites(suite: str | None) -> list[str]:
    """Select all registered source checks or exactly one fixed execution adapter."""
    catalog = _platform_catalog()
    if suite is None:
        return [str(item["id"]) for item in catalog if item["kind"] == "SOURCE"]
    if not any(item["id"] == suite for item in catalog):
        raise HTTPException(status_code=422, detail="ENGINEERING_PLATFORM_SUITE_UNKNOWN")
    return [suite]


_lock = threading.Lock()
_job: dict[str, Any] | None = None
_practice_lock = threading.RLock()
_practice_process: subprocess.Popen | None = None
_practice_descriptor: Path | None = None
_practice_logfile: Path | None = None
_practice_started_at: float = 0.0
_practice_revision: str = ""
_practice_profile: str = "restored"
_PRACTICE_PROFILES = frozenset({"restored", "durable"})
_PRACTICE_TTL_SECONDS = 4 * 60 * 60
_practice_stopping = False
_PRACTICE_START_TIMEOUT_SECONDS = 300
_RESTORED_PRACTICE_DATABASE = "wilsy_l8_8m_r3_engineering_ac76fab9213f0b8ac5ac"
_DURABLE_PRACTICE_DATABASE = "wilsy_l8_8m_r3_engineering_7d3b9e4a0c62f815bd29"
_CANDIDATE_ID_PATTERN = re.compile(r"CND-[A-Z0-9]{32,64}")
_RECOVERY_MANIFEST_SCHEMA = "WILSY-ENGINEERING-APPLICANT-CUSTODY-RECOVERY/V1"
_RECOVERY_MANIFEST_NAME = "applicant-profile-recovery.json"
_RECOVERY_AUDIT_COLLECTION = "wilsy_hr_applicant_profile_recovery_events"


class ApplicantProfileRecoveryDecision(BaseModel):
    """Founder-authorized synthetic replacement and candidate-rebind command."""

    model_config = ConfigDict(extra="forbid")
    decision: str = Field(pattern="^APPROVE$")
    expected_custody_fingerprint: str = Field(pattern="^[a-f0-9]{128}$")
    expected_candidate_revision: int = Field(strict=True, ge=1)
    idempotency_key: str = Field(min_length=16, max_length=160)
    reason: str = Field(min_length=12, max_length=1000)
    legal_given_name: str = Field(min_length=1, max_length=240)
    legal_family_name: str = Field(min_length=1, max_length=240)
    contact_email: str = Field(min_length=3, max_length=254)
    contact_phone: str | None = Field(default=None, max_length=20)


def _admit(request: Request, context: TenantAuthorizationContext) -> None:
    """Do not confuse a tenant Owner's UI identity with execution authority."""
    env = (os.environ.get("ENV", "development"), os.environ.get("WILSY_ENV", "development"))
    if (
        os.environ.get("WILSY_ENGINEERING_LOCAL_TESTS_ENABLED") != "1"
        or any(str(value).lower() not in {"development", "test"} for value in env)
    ):
        raise HTTPException(status_code=404, detail="ENGINEERING_LOCAL_EXECUTION_UNAVAILABLE")
    host = request.client.host if request.client else None
    if host not in {"127.0.0.1", "::1"}:
        raise HTTPException(status_code=403, detail="ENGINEERING_LOOPBACK_ONLY")
    origin = request.headers.get("origin", "")
    if origin:
        parsed_origin = urlsplit(origin)
        if (
            parsed_origin.scheme != "http"
            or parsed_origin.hostname not in {"localhost", "127.0.0.1", "::1"}
            or parsed_origin.username is not None
            or parsed_origin.password is not None
        ):
            raise HTTPException(status_code=403, detail="ENGINEERING_LOCAL_ORIGIN_REQUIRED")
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded and any(
        part.strip() not in {"127.0.0.1", "::1"} for part in forwarded.split(",")
    ):
        raise HTTPException(status_code=403, detail="ENGINEERING_FORWARDING_DENIED")
    if context.tenant_id != WILSY_COMPANY_TENANT_ID:
        raise HTTPException(status_code=403, detail="ENGINEERING_PLATFORM_TENANT_REQUIRED")
    if not ({str(role).upper() for role in context.identity.roles}
            & {"OWNER", "TENANT_OWNER"}):
        raise HTTPException(status_code=403, detail="ENGINEERING_OWNER_AUTHORITY_REQUIRED")
    if not (_ROOT / "tools/eos/engineering/isolated_verification_runner.py").is_file():
        raise HTTPException(status_code=503, detail="ENGINEERING_RUNNER_UNAVAILABLE")


_RECEIPT_NAME = re.compile(r"ENG-PLATFORM-[a-f0-9]{32}\.json")
_HISTORY_LIMIT = 20
_HISTORY_MAX_BYTES = 131072


def _history_directory() -> Path:
    """Open only an owner-private local synthetic evidence directory."""
    directory = Path.home() / ".wilsy-engineering-verification-history"
    directory.mkdir(mode=0o700, exist_ok=True)
    info = directory.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise OSError("ENGINEERING_HISTORY_DIRECTORY_UNTRUSTED")
    return directory


def _persist_verification_receipt(job: dict[str, object]) -> None:
    """Persist one terminal local verification receipt without raw logs or credentials."""
    public = _public(job)
    filename = str(public["id"]) + ".json"
    if not _RECEIPT_NAME.fullmatch(filename) or public["status"] not in {"PASSED", "FAILED"}:
        raise ValueError("ENGINEERING_HISTORY_RECEIPT_INVALID")
    directory = _history_directory()
    payload = json.dumps(public, sort_keys=True, separators=(",", ":")).encode("utf-8")
    if len(payload) > _HISTORY_MAX_BYTES:
        raise ValueError("ENGINEERING_HISTORY_RECEIPT_TOO_LARGE")
    temporary = directory / (".pending-" + uuid4().hex)
    try:
        with os.fdopen(os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        # Publish without overwriting another receipt.
        os.link(temporary, directory / filename)
        fd = os.open(directory, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    finally:
        temporary.unlink(missing_ok=True)


def _read_verification_history() -> tuple[str, list[dict[str, object]]]:
    """Return only bounded historical summaries; history is not current readiness."""
    try:
        directory = _history_directory()
        entries = []
        for entry in directory.iterdir():
            if _RECEIPT_NAME.fullmatch(entry.name):
                info = entry.lstat()
                if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
                    raise OSError("ENGINEERING_HISTORY_RECEIPT_UNTRUSTED")
                entries.append((info.st_mtime_ns, entry))
        summaries = []
        for _, entry in sorted(entries, key=lambda pair: pair[0], reverse=True)[:_HISTORY_LIMIT]:
            with entry.open("rb") as handle:
                payload = handle.read(_HISTORY_MAX_BYTES + 1)
            if len(payload) > _HISTORY_MAX_BYTES:
                raise ValueError("ENGINEERING_HISTORY_RECEIPT_TOO_LARGE")
            data = json.loads(payload)
            if (not isinstance(data, dict) or data.get("id") != entry.stem
                or data.get("status") not in {"PASSED", "FAILED"}
                or data.get("production_certified") is not False
                or not re.fullmatch(r"[a-f0-9]{40}", str(data.get("source_revision", "")))
                or not isinstance(data.get("results"), list)):
                raise ValueError("ENGINEERING_HISTORY_RECEIPT_INVALID")
            results = data["results"]
            if any(not isinstance(item, dict) or item.get("result") not in {"PASSED", "FAILED"}
                   for item in results):
                raise ValueError("ENGINEERING_HISTORY_RESULTS_INVALID")
            elapsed = data.get("duration_ms")
            summaries.append({"id": entry.stem, "status": data["status"],
                "source_revision": data["source_revision"],
                "passed": sum(item["result"] == "PASSED" for item in results),
                "failed": sum(item["result"] == "FAILED" for item in results),
                "duration_ms": elapsed if type(elapsed) is int and elapsed >= 0 else None})
        return "AVAILABLE", summaries
    except (OSError, ValueError, TypeError):
        return "UNAVAILABLE", []


def _public(job: dict[str, Any] | None) -> dict[str, object]:
    if job is None:
        return {"status": "IDLE", "production_certified": False, "results": []}
    return {
        "id": job["id"], "status": job["status"], "suite": job["suite"],
        "source_revision": job["source_revision"],
        "results": list(job["results"]), "production_certified": False,
        **{key: job[key] for key in ("started_at", "finished_at", "duration_ms", "evidence_custody") if key in job},
    }


def _execute(job_id: str, suites: list[str]) -> None:
    global _job
    python = sys.executable
    environment = {
        key: os.environ[key] for key in ("PATH", "HOME", "VIRTUAL_ENV", "TMPDIR")
        if os.environ.get(key)
    }
    environment.update(
        ENV="test", WILSY_ENV="test", WILSY_ENGINEERING_TEST_MODE="isolated",
        PYTHONPATH=str(_ROOT), PYTHONDONTWRITEBYTECODE="1",
    )
    job_start = time.monotonic()
    for name in suites:
        suite_start = time.monotonic()
        try:
            browser_suite = name == "hr-test-business-browser"
            if browser_suite:
                # Existing launcher alone owns its disposable Docker replica,
                # UUID fixture, EOS, Vite, Chromium and unconditional cleanup.
                argv = ["bash", str(_ROOT / "tools/eos/engineering/run_isolated_browser_verification.sh")]
                environment["WILSY_ENGINEERING_PYTHON"] = python
                environment["WILSY_ENGINEERING_MANAGED_HR"] = "1"
            elif name == "interview-mongo":
                # Do not run the disposable Compose command against a remote daemon.
                docker_context = subprocess.run(
                    ["docker", "context", "inspect", "--format", "{{.Endpoints.docker.Host}}"],
                    cwd=_ROOT, env=environment, capture_output=True, text=True, timeout=5, check=False,
                )
                if docker_context.returncode != 0 or not docker_context.stdout.strip().startswith("unix://"):
                    raise ValueError("ENGINEERING_LOCAL_DOCKER_CONTEXT_REQUIRED")
                environment["WILSY_ENGINEERING_PYTHON"] = python
                argv = ["bash", str(_ROOT / "tools/eos/engineering/run_isolated_mongo_verification.sh"),
                        "--suite", name]
            else:
                argv = [
                    python, str(_ROOT / "tools/eos/engineering/isolated_verification_runner.py"),
                    "--suite", name,
                ]
            result = subprocess.run(
                argv, cwd=str(_ROOT), env=environment, capture_output=True,
                text=True, timeout=360 if name == "interview-mongo" else 300 if browser_suite else 260, check=False,
            )
            if browser_suite:
                output = (result.stdout or "")[-16000:]
                accepted = (
                    result.returncode == 0
                    and "[BROWSER-CERT-DURABLE] scope=engineering status=verified" in output
                    and "disposable HR Manager" not in (result.stderr or "")
                )
                digest = hashlib.sha3_512(output.encode("utf-8")).hexdigest()
            else:
                data = json.loads(result.stdout.strip())
                digest = data.get("evidence_sha3_512")
                accepted = (
                    result.returncode == 0 and data.get("result") == "PASSED"
                    and isinstance(digest, str) and len(digest) == 128
                    and all(c in "0123456789abcdef" for c in digest)
                    and data.get("production_certified") is False
                )
            digest_valid = (
                isinstance(digest, str) and len(digest) == 128
                and all(c in "0123456789abcdef" for c in digest)
            )
            receipt = {
                "suite": name, "result": "PASSED" if accepted else "FAILED",
                "failure_code": None if accepted else "CHECK_FAILED_OR_EVIDENCE_UNVERIFIED",
                "scope": "ISOLATED_HR_BROWSER_ROUTE_SMOKE_ONLY" if browser_suite else "ISOLATED_MONGO_CONTRACT_ONLY" if name == "interview-mongo" else "LOCAL_SOURCE_CONTRACT_ONLY",
                "evidence_sha3_512": digest if digest_valid else None,
            }
        except (OSError, subprocess.TimeoutExpired, ValueError, TypeError, KeyError, AttributeError) as error:
            failure_code = ("CHECK_TIMEOUT" if isinstance(error, subprocess.TimeoutExpired)
                            else "CHECK_RUNTIME_UNAVAILABLE" if isinstance(error, OSError)
                            else "CHECK_EVIDENCE_INVALID")
            receipt = {"suite": name, "result": "FAILED", "evidence_sha3_512": None,
                       "failure_code": failure_code}
        receipt["duration_ms"] = max(0, int((time.monotonic() - suite_start) * 1000))
        with _lock:
            if _job is None or _job["id"] != job_id:
                return
            _job["results"].append(receipt)
    try:
        checked = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=_ROOT,
            capture_output=True, text=True, timeout=3, check=False,
        )
        current_revision = checked.stdout.strip() if checked.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        current_revision = ""
    with _lock:
        if _job and _job["id"] == job_id:
            platform_run = _job.get("catalogue") == "PLATFORM"
            source_stable = True
            if platform_run:
                verified_revision, clean = _source_revision()
                source_stable = clean and verified_revision == current_revision
            if current_revision != _job["source_revision"] or not source_stable:
                _job["results"].append({
                    "suite":"source-revision", "result":"FAILED", "evidence_sha3_512":None,
                })
            _job["status"] = (
                "PASSED" if len(_job["results"]) == len(suites)
                and all(r["result"] == "PASSED" for r in _job["results"])
                else "FAILED"
            )
            if platform_run:
                _job["finished_at"] = datetime.now(timezone.utc).isoformat()
                _job["duration_ms"] = max(0, int((time.monotonic() - job_start) * 1000))
                _job["evidence_custody"] = "PERSISTED"
                try:
                    _persist_verification_receipt(_job)
                except (OSError, ValueError, TypeError):
                    _job["evidence_custody"] = "UNAVAILABLE"


@router.get("/hr")
def read_local_hr_tests(
    request: Request, context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    _admit(request, context)
    with _lock:
        snapshot = _public(_job)
    return {"catalog": [{"id": key, "label": value} for key, value in _SUITES.items()],
            "job": snapshot, "scope": "LOCAL_SYNTHETIC_SOURCE_TESTS_ONLY",
            "production_certified": False}


def _select_hr_suites(suite: str | None) -> list[str]:
    """Resolve only the fixed source-test allowlist, never arbitrary commands."""
    if suite is None:
        return list(_SUITES)
    if suite not in _SUITES:
        raise HTTPException(status_code=422, detail="ENGINEERING_HR_SUITE_UNKNOWN")
    return [suite]


@router.post("/hr")
def start_local_hr_tests(
    request: Request, context: TenantAuthorizationContext = Depends(_READ),
    suite: str | None = None,
) -> dict[str, object]:
    """Start one authorized synthetic verification run at the current revision.

    Only the local platform Owner can invoke this process-local test runner.
    A concurrent run is rejected; no persisted business state is mutated.
    Passing checks are not production certification or employment admission.
    """
    _admit(request, context)
    return _start_verification(_select_hr_suites(suite), suite or "HR", platform=False)


_GIT_REPOSITORY = "Mawilis/legal-doc-system"
_GIT_REPOSITORY_ID = 860057524
_GIT_ORIGINS = frozenset({
    "https://github.com/Mawilis/legal-doc-system",
    "https://github.com/Mawilis/legal-doc-system.git",
    "git@github.com:Mawilis/legal-doc-system.git",
    "ssh://git@github.com/Mawilis/legal-doc-system.git",
})
_GIT_SHA = re.compile(r"[a-f0-9]{40}")
_GIT_BRANCH = re.compile(r"[A-Za-z0-9._/-]{1,180}")


def _git_observe(*args: str) -> str:
    """Read a fixed caller-selected command from this checkout; never return stderr."""
    environment = {key: os.environ[key] for key in ("PATH", "HOME") if os.environ.get(key)}
    result = subprocess.run(
        ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", *args],
        cwd=_ROOT, env=environment, capture_output=True, text=True, timeout=5, check=False,
    )
    if result.returncode != 0:
        raise ValueError("ENGINEERING_GIT_LOCAL_SOURCE_UNAVAILABLE")
    return result.stdout.strip()


def _local_git_observation() -> dict[str, object]:
    """Verify exact origin and current tracked source without fetch, checkout or writes."""
    try:
        if _git_observe("remote", "get-url", "origin") not in _GIT_ORIGINS:
            raise HTTPException(409, "ENGINEERING_GIT_CANONICAL_ORIGIN_REQUIRED")
        head = _git_observe("rev-parse", "HEAD")
        branch = _git_observe("rev-parse", "--abbrev-ref", "HEAD")
        if not _GIT_SHA.fullmatch(head) or not _GIT_BRANCH.fullmatch(branch):
            raise ValueError("ENGINEERING_GIT_SOURCE_INVALID")
        # Tracked changes only: do not disclose filenames, contents or ignored secrets.
        clean = not _git_observe("status", "--porcelain", "--untracked-files=no")
        if _git_observe("rev-parse", "HEAD") != head:
            raise HTTPException(409, "ENGINEERING_GIT_SOURCE_CHANGED")
        return {"head_sha": head, "branch": None if branch == "HEAD" else branch,
                "tracked_clean": clean}
    except (OSError, subprocess.TimeoutExpired, ValueError, AttributeError) as error:
        raise HTTPException(503, "ENGINEERING_GIT_LOCAL_SOURCE_UNAVAILABLE") from error


class PublicGitObservationError(ValueError):
    """Bounded public-provider failure; never includes response text or credentials."""

    def __init__(self, code: str, http_status: int | None = None, retry_after_seconds: int | None = None):
        super().__init__(code)
        self.http_status, self.retry_after_seconds = http_status, retry_after_seconds


def _public_github_json(client: httpx.Client, suffix: str, params: dict[str, str | int] | None = None) -> object:
    """Bounded unauthenticated public API read; fixed host and repository only."""
    url = "https://api.github.com/repos/" + _GIT_REPOSITORY + suffix
    with client.stream("GET", url, params=params, headers={
        "Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28",
        "User-Agent":"Wilsy-Local-Engineering-Public-Source",
    }) as response:
        if response.status_code != 200:
            limited=response.status_code==429 or (response.status_code==403 and response.headers.get("x-ratelimit-remaining")=="0")
            retry_after=None
            raw=response.headers.get("retry-after","")
            if raw.isdigit():retry_after=min(3600,max(1,int(raw)))
            code="GITHUB_RATE_LIMITED" if limited else "GITHUB_ACCESS_DENIED" if response.status_code in {401,403} else "GITHUB_NOT_FOUND" if response.status_code==404 else "GITHUB_HTTP_UNAVAILABLE"
            raise PublicGitObservationError(code,response.status_code,retry_after)
        body = bytearray()
        for chunk in response.iter_bytes():
            if len(body)+len(chunk)>2*1024*1024:
                raise ValueError("ENGINEERING_GIT_PUBLIC_RESPONSE_LIMIT")
            body.extend(chunk)
        return json.loads(body)


def _public_github_observation(local: dict[str, object]) -> dict[str, object]:
    """Observe public WILSY GitHub source; never substitute for tenant App enrollment."""
    try:
        head_sha = local.get("head_sha")
        branch = local.get("branch")
        if (not isinstance(head_sha, str) or not _GIT_SHA.fullmatch(head_sha)
            or (branch is not None and (not isinstance(branch, str) or not branch or len(branch) > 240))):
            raise ValueError("ENGINEERING_GIT_LOCAL_IDENTITY_UNVERIFIED")
        with httpx.Client(timeout=5.0, trust_env=False, follow_redirects=False) as client:
            repo = _public_github_json(client, "")
            if (not isinstance(repo, dict) or repo.get("id")!=_GIT_REPOSITORY_ID
                or repo.get("full_name")!=_GIT_REPOSITORY or repo.get("private") is not False):
                raise ValueError("ENGINEERING_GIT_PUBLIC_IDENTITY_UNVERIFIED")
            remote_head = None
            if branch is not None:
                commits = _public_github_json(client, "/commits", {"sha":branch,"per_page":1})
                if (not isinstance(commits,list) or len(commits)!=1 or not isinstance(commits[0],dict)
                    or not _GIT_SHA.fullmatch(str(commits[0].get("sha","")))):
                    raise ValueError("ENGINEERING_GIT_REMOTE_HEAD_UNVERIFIED")
                remote_head = commits[0]["sha"]
            data = _public_github_json(client, "/actions/runs", {"head_sha":head_sha,"per_page":10})
            if not isinstance(data,dict) or not isinstance(data.get("workflow_runs"),list) or len(data["workflow_runs"])>10:
                raise ValueError("ENGINEERING_GIT_RUNS_INVALID")
            runs = []
            for row in data["workflow_runs"]:
                if (not isinstance(row,dict) or type(row.get("id")) is not int or not 0<row["id"]<=9007199254740991
                    or row.get("head_sha")!=local["head_sha"] or not isinstance(row.get("repository"),dict)
                    or row["repository"].get("id")!=_GIT_REPOSITORY_ID
                    or not isinstance(row.get("name"),str) or len(row["name"])>250
                    or row.get("status") not in {"queued","in_progress","completed","requested","waiting","pending"}
                    or row.get("conclusion") not in {None,"success","failure","cancelled","skipped","neutral","timed_out","action_required","stale","startup_failure"}):
                    raise ValueError("ENGINEERING_GIT_RUN_SOURCE_INVALID")
                runs.append({key:row[key] for key in ("id","name","status","conclusion","head_sha")})
            return {"state":"OBSERVED","remote_head_sha":remote_head,"runs":runs,
                    "observed_at":datetime.now(timezone.utc).isoformat()}
    except (httpx.HTTPError, ValueError, TypeError, KeyError) as error:
        if isinstance(error,PublicGitObservationError):
            code=str(error)
        elif isinstance(error,httpx.TimeoutException):code="GITHUB_REQUEST_TIMEOUT"
        elif isinstance(error,httpx.ConnectError):code="GITHUB_DNS_TLS_OR_CONNECTION_FAILED"
        elif isinstance(error,httpx.HTTPError):code="GITHUB_TRANSPORT_UNAVAILABLE"
        elif str(error)=="ENGINEERING_GIT_PUBLIC_RESPONSE_LIMIT":code="GITHUB_RESPONSE_LIMIT"
        else:code="GITHUB_SOURCE_SCHEMA_UNVERIFIED"
        return {"state":"UNAVAILABLE","remote_head_sha":None,"runs":[],"observed_at":None,
                "diagnostic":{"code":code,"http_status":getattr(error,"http_status",None),
                              "retry_after_seconds":getattr(error,"retry_after_seconds",None)}}


@router.get("/git")
def read_platform_git(request: Request, response: Response,
    context: TenantAuthorizationContext = Depends(_PLATFORM_READ),
) -> dict[str, object]:
    """Read exact local Git and explicitly public canonical GitHub observations.

    Current project-read authority and local canonical platform Owner admission
    are mandatory. No arbitrary URL, credential, command or tenant repository
    access is accepted. No provider execution or deployment authority is granted.
    """
    _admit(request, context)
    response.headers["Cache-Control"] = "no-store"
    local = _local_git_observation()
    public = _public_github_observation(local)
    if _local_git_observation() != local:
        raise HTTPException(409, "ENGINEERING_GIT_SOURCE_CHANGED")
    return {"schema":"WILSY-LOCAL-ENGINEERING-GIT/V1","tenant_id":context.tenant_id,
            "principal_id":context.identity.identity_id,"repository":_GIT_REPOSITORY,
            "local":local,"public_github":public,"execution_authorized":False,
            "production_certified":False}


@router.get("/verification")
def read_platform_verification(
    request: Request, context: TenantAuthorizationContext = Depends(_PLATFORM_READ),
) -> dict[str, object]:
    """Expose local platform suite inventory and shared job, never customer data."""
    _admit(request, context)
    with _lock:
        snapshot = _public(_job)
    history_state, history = _read_verification_history()
    return {"catalog": _platform_catalog(), "job": snapshot,
            "history_state": history_state, "history": history,
            "scope": "LOCAL_PLATFORM_SYNTHETIC_TESTS_ONLY", "production_certified": False}


@router.post("/verification")
def start_platform_verification(
    request: Request, context: TenantAuthorizationContext = Depends(_PLATFORM_READ),
    suite: str | None = None,
) -> dict[str, object]:
    """Start a fixed source suite, explicit infrastructure check or all source checks.

    Current project-read authority plus local canonical Owner admission is
    required. The shared runner rejects concurrent starts and dirty source.
    No release or real business mutation is authorized by this command.
    """
    _admit(request, context)
    return _start_verification(_select_platform_suites(suite), suite or "PLATFORM", platform=True)


def _start_verification(suites: list[str], label: str, *, platform: bool) -> dict[str, object]:
    global _job
    with _lock:
        if _job and _job["status"] == "RUNNING":
            raise HTTPException(status_code=409, detail="ENGINEERING_TEST_ALREADY_RUNNING")
        try:
            head = subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=_ROOT,
                capture_output=True, text=True, timeout=3, check=False,
            )
            revision = head.stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            revision = ""
        if len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
            raise HTTPException(status_code=503, detail="ENGINEERING_SOURCE_REVISION_UNVERIFIED")
        if platform:
            verified_revision, clean = _source_revision()
            if not clean or verified_revision != revision:
                raise HTTPException(status_code=409, detail="ENGINEERING_TRACKED_SOURCE_NOT_CLEAN")
        job_id = ("ENG-PLATFORM-" if platform else "ENG-HR-") + uuid4().hex
        _job = {"id": job_id, "status": "RUNNING", "suite": label,
                "catalogue": "PLATFORM" if platform else "HR",
                "source_revision": revision, "results": [],
                "started_at": datetime.now(timezone.utc).isoformat()}
        threading.Thread(
            target=_execute, args=(job_id, suites), daemon=True,
            name="wilsy-engineering-isolated-hr",
        ).start()
        return {"job": _public(_job), "production_certified": False}


def _close_practice(expected_process: subprocess.Popen | None = None) -> None:
    """Serialize runtime termination; never delete persistent business records."""
    global _practice_process, _practice_descriptor, _practice_stopping
    with _practice_lock:
        process = _practice_process
        if expected_process is not None and process is not expected_process:
            return
        if process is None or _practice_stopping:
            return
        _practice_stopping = True
        descriptor = _practice_descriptor
    try:
        if process.poll() is None:
            try:
                if process.stdin:
                    process.stdin.write("\n")
                    process.stdin.flush()
                process.wait(timeout=35)
            except (BrokenPipeError, OSError, subprocess.TimeoutExpired):
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                    process.wait(timeout=8)
                except (OSError, ProcessLookupError, subprocess.TimeoutExpired):
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                        process.wait(timeout=8)
                    except (OSError, ProcessLookupError, subprocess.TimeoutExpired):
                        pass
        with _practice_lock:
            if _practice_process is process and process.poll() is not None:
                _practice_process = None
                _practice_descriptor = None
                if descriptor:
                    descriptor.unlink(missing_ok=True)
    finally:
        with _practice_lock:
            _practice_stopping = False


atexit.register(_close_practice)


# Only these exact, non-secret runner messages may cross the HTTP boundary.
_PRACTICE_DENIALS = {
    "ENGINEERING_DENIED: Docker missing": "HR_DOCKER_MISSING",
    "ENGINEERING_DENIED: Local Docker context unavailable": "HR_DOCKER_CONTEXT_UNAVAILABLE",
    "ENGINEERING_DENIED: Local Docker context required": "HR_DOCKER_CONTEXT_DENIED",
    "ENGINEERING_DENIED: Docker daemon unavailable": "HR_DOCKER_DAEMON_UNAVAILABLE",
    "ENGINEERING_DENIED: Durable HR container missing": "HR_STORAGE_CONTAINER_MISSING",
    "ENGINEERING_DENIED: Durable HR container identity unverified": "HR_STORAGE_BINDING_UNVERIFIED",
    "ENGINEERING_DENIED: Durable HR container restart failed": "HR_STORAGE_RESTART_FAILED",
    "ENGINEERING_DENIED: Docker Compose missing": "HR_COMPOSE_MISSING",
    "ENGINEERING_DENIED: Python missing": "HR_PYTHON_MISSING",
    "ENGINEERING_DENIED: Node missing": "HR_NODE_MISSING",
    "ENGINEERING_DENIED: Verification sources or npm ci installation missing": "HR_DEPENDENCIES_MISSING",
    "ENGINEERING_DENIED: Durable HR volume or loopback binding unverified": "HR_STORAGE_BINDING_UNVERIFIED",
    "ENGINEERING_DENIED: Durable HR Mongo must be running": "HR_STORAGE_STOPPED",
    "ENGINEERING_DENIED: Wrong browser replica set on assigned loopback port": "HR_REPLICA_UNVERIFIED",
}
_PRACTICE_PHASES = {
    ("mongo_connectivity", "disposable_replica_set_hello_in_fixture_seed"): "STORAGE",
    ("seed_attempt", "uuid_scoped_synthetic_fixture"): "IDENTITY",
    ("startup", "eos_startup"): "EOS_STARTUP",
    ("authenticated_preflights", "partner_practice_and_owner_commercial_authority"): "AUTHENTICATION",
    ("startup", "vite_startup"): "CLIENT_STARTUP",
    ("browser_suite", "playwright_authenticated_journeys"): "BROWSER_CHECK",
    ("browser_suite", "durable_fixture_verification"): "EVIDENCE",
    ("engineering_managed_hr", "founder_operated_test_company"): "SESSION",
}
_RESTORED_FAILURES = {
    "ENGINEERING_RESTORED_HR_TARGET_DENIED": "HR_RESTORED_TARGET_DENIED",
    "ENGINEERING_RESTORED_STATE_PATH_DENIED": "HR_RESTORED_STATE_UNTRUSTED",
    "ENGINEERING_RESTORED_STATE_DIRECTORY_UNTRUSTED": "HR_RESTORED_STATE_UNTRUSTED",
    "ENGINEERING_RESTORED_STATE_UNTRUSTED": "HR_RESTORED_STATE_UNTRUSTED",
    "ENGINEERING_RESTORED_DATABASE_EMPTY": "HR_RESTORED_DATABASE_EMPTY",
    "ENGINEERING_RESTORED_REPLICA_UNAVAILABLE": "HR_REPLICA_UNVERIFIED",
    "ENGINEERING_RESTORED_KERNEL_DATABASE_UNAVAILABLE": "HR_RESTORED_DATABASE_UNAVAILABLE",
    "ENGINEERING_RESTORED_ACTOR_UNAVAILABLE:hr_manager": "HR_RESTORED_MANAGER_UNAVAILABLE",
    "ENGINEERING_RESTORED_ACTOR_UNAVAILABLE:hr_director": "HR_RESTORED_DIRECTOR_UNAVAILABLE",
    "ENGINEERING_RESTORED_ACTOR_CONFLICT": "HR_RESTORED_ACTOR_CONFLICT",
}


def _practice_diagnostics(logfile: Path | None) -> dict[str, str]:
    """Project only fixed phase and cause enums from the owned runner log.

    No raw text, file paths, actor identities, exception payloads or credentials
    are returned. Read at most the final 64 KiB; absent evidence stays unknown.
    The result is diagnostic, not business or authorization evidence.
    """
    if logfile is None:
        return {}
    try:
        with logfile.open("rb") as source:
            source.seek(0, os.SEEK_END)
            source.seek(max(0, source.tell() - 65536))
            lines = source.read(65536).decode("utf-8", errors="replace").splitlines()
    except OSError:
        return {}
    result: dict[str, str] = {}
    for line in lines:
        if line in _PRACTICE_DENIALS:
            result["failure_code"] = _PRACTICE_DENIALS[line]
        if line.startswith("[BROWSER-CERT-PHASE] phase="):
            fields = line.removeprefix("[BROWSER-CERT-PHASE] phase=").split(" subphase=", 1)
            if len(fields) == 2:
                phase = _PRACTICE_PHASES.get((fields[0], fields[1]))
                if phase:
                    result["phase"] = phase
        if line.startswith("[BROWSER-CERT-PRIMARY-FAILURE] "):
            try:
                failure = json.loads(line.removeprefix("[BROWSER-CERT-PRIMARY-FAILURE] "))
            except ValueError:
                continue
            if not isinstance(failure, dict):
                continue
            raw_phase, raw_subphase = failure.get("phase"), failure.get("subphase")
            if isinstance(raw_phase, str) and isinstance(raw_subphase, str):
                phase = _PRACTICE_PHASES.get((raw_phase, raw_subphase))
                if phase:
                    result["phase"] = phase
            original = failure.get("original_exception")
            message = original.get("message") if isinstance(original, dict) else None
            if isinstance(message, str) and message in _RESTORED_FAILURES:
                result["failure_code"] = _RESTORED_FAILURES[message]
            elif "phase" in result:
                result["failure_code"] = "HR_" + result["phase"] + "_FAILED"
    return result


def _practice_details() -> tuple[dict[str, object], dict[str, Any] | None]:
    with _practice_lock:
        process = _practice_process
        descriptor_path = _practice_descriptor
        started_at = _practice_started_at
        revision = _practice_revision
        stopping = _practice_stopping
        logfile = _practice_logfile
    if stopping:
        return {"status": "STOPPING", "production_certified": False}, None
    if process is None:
        return {"status": "STOPPED", "production_certified": False}, None
    if process.poll() is not None:
        return {"status": "FAILED", "failure_code": "HR_RUNTIME_EXITED",
                "exit_code": process.returncode, **_practice_diagnostics(logfile),
                "production_certified": False}, None
    if time.monotonic() - started_at > _PRACTICE_TTL_SECONDS:
        threading.Thread(target=_close_practice, args=(process,), daemon=True).start()
        return {"status": "EXPIRING", "production_certified": False}, None
    if not descriptor_path or not descriptor_path.is_file():
        if time.monotonic() - started_at > _PRACTICE_START_TIMEOUT_SECONDS:
            threading.Thread(target=_close_practice, args=(process,), daemon=True).start()
            return {"status": "FAILED", "failure_code": "HR_RUNTIME_START_TIMEOUT", "production_certified": False}, None
        return {"status": "STARTING", **{key: value for key, value in _practice_diagnostics(logfile).items() if key == "phase"}, "production_certified": False}, None
    current_revision, clean = _source_revision()
    if current_revision == "UNVERIFIED":
        return {"status": "SOURCE_UNVERIFIED", "can_stop": True, "production_certified": False}, None
    if current_revision != revision or not clean:
        # Source drift invalidates new session handoff, not the synthetic
        # company's custody. Preserve the owned runtime until explicit stop
        # or its existing four-hour TTL; no automatic reseed or replacement.
        return {"status": "SOURCE_CHANGED", "source_revision": revision,
                "can_stop": True, "production_certified": False}, None
    try:
        data = json.loads(descriptor_path.read_text(encoding="utf-8"))
        origin = urlsplit(str(data.get("origin", "")))
        roles = data.get("actors")
        if (
            data.get("schema") != "WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1"
            or data.get("scope") != "DISPOSABLE_HR_BUSINESS_ONLY"
            or data.get("production_certified") is not False
            or data.get("source_revision") != revision
            or origin.scheme != "http" or origin.hostname != "127.0.0.1"
            or not origin.port or origin.username or origin.password or origin.path
            or origin.query or origin.fragment
            or not str(data.get("tenant_id", "")).startswith("browser-tenant-")
            or not isinstance(roles, dict)
            or set(roles) != {"hr_manager", "hr_director"}
            or not all(
                isinstance(roles[key], dict)
                and len(str(roles[key].get("access_token", ""))) >= 50
                and roles[key].get("principal_id") for key in roles
            )
            or roles["hr_manager"]["principal_id"] == roles["hr_director"]["principal_id"]
        ):
            raise ValueError("ENGINEERING_HR_PRACTICE_DESCRIPTOR_UNTRUSTED")
    except (OSError, ValueError, TypeError, AttributeError):
        return {"status": "FAILED", "failure_code": "HR_SESSION_DESCRIPTOR_UNVERIFIED",
                "can_stop": True, "production_certified": False}, None
    with _practice_lock:
        if _practice_process is not process or _practice_stopping or process.poll() is not None:
            return {"status": "STOPPING" if _practice_stopping else "STOPPED", "production_certified": False}, None
    return {
        "status": "READY",
        "origin": data["origin"],
        "scope": "DISPOSABLE_HR_BUSINESS_ONLY",
        "source_revision": revision,
        "roles": ["hr_manager", "hr_director"],
        "production_certified": False,
    }, data


def _synthetic_proof_state_path() -> Path:
    """Resolve the fixed owner-private state file for the active isolated profile."""
    if _practice_profile == "restored":
        path = Path.home() / ".wilsy-restored-hr-practice" / "state.json"
    elif _practice_profile == "durable":
        path = Path.home() / ".wilsy-durable-hr-practice" / "state.json"
    else:
        raise HTTPException(status_code=409, detail="ENGINEERING_HR_PROFILE_UNKNOWN")
    try:
        info = path.parent.lstat()
        if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & 0o077 or path.is_symlink()):
            raise OSError("ENGINEERING_HR_STATE_UNTRUSTED")
    except OSError as error:
        raise HTTPException(status_code=409, detail="ENGINEERING_HR_STATE_UNTRUSTED") from error
    return path


def _write_synthetic_proof_state(path: Path, state: dict[str, Any]) -> None:
    """Publish proof state atomically with owner-only custody and no key material."""
    temporary = path.with_name(".state-proof-" + uuid4().hex + ".json")
    payload = json.dumps(state, sort_keys=True, indent=2) + "\n"
    try:
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        path.chmod(0o600)
    finally:
        temporary.unlink(missing_ok=True)


def _applicant_recovery_manifest_path() -> Path:
    """Resolve owner-private recovery evidence for the active disposable company."""
    if _practice_profile == "restored":
        directory = Path.home() / ".wilsy-restored-hr-practice"
    elif _practice_profile == "durable":
        directory = Path.home() / ".wilsy-durable-hr-practice"
    else:
        raise HTTPException(status_code=409, detail="ENGINEERING_HR_PROFILE_UNKNOWN")
    try:
        info = directory.lstat()
        if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & 0o077 or directory.is_symlink()):
            raise OSError("ENGINEERING_HR_RECOVERY_DIRECTORY_UNTRUSTED")
    except OSError as error:
        raise HTTPException(status_code=409, detail="ENGINEERING_HR_RECOVERY_DIRECTORY_UNTRUSTED") from error
    return directory / _RECOVERY_MANIFEST_NAME


def _write_applicant_recovery_manifest(path: Path, payload: dict[str, object]) -> None:
    """Persist non-PII custody evidence without replacing an existing proposal."""
    def matches_existing(existing_bytes: bytes) -> bool:
        try:
            existing = json.loads(existing_bytes.decode("utf-8"))
        except (UnicodeDecodeError, ValueError, TypeError):
            return False
        # A retry observes the same custody at a later time. Preserve the first
        # timestamp while requiring every source and authority binding to match.
        expected = dict(payload)
        observed = dict(existing) if isinstance(existing, dict) else {}
        expected.pop("recorded_at", None)
        observed.pop("recorded_at", None)
        return observed == expected

    encoded = (json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    if len(encoded) > 32768:
        raise HTTPException(status_code=409, detail="ENGINEERING_HR_RECOVERY_MANIFEST_TOO_LARGE")
    temporary = path.with_name("." + path.name + "." + uuid4().hex + ".pending")
    try:
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "wb") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        if path.exists():
            info = path.lstat()
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                    or info.st_mode & 0o077 or path.is_symlink()):
                raise HTTPException(status_code=409, detail="ENGINEERING_HR_RECOVERY_MANIFEST_UNTRUSTED")
            existing = path.read_bytes()
            if not matches_existing(existing):
                raise HTTPException(status_code=409, detail="ENGINEERING_HR_RECOVERY_PROPOSAL_CONFLICT")
            return
        os.link(temporary, path)
        path.chmod(0o600)
    except FileExistsError:
        if not matches_existing(path.read_bytes()):
            raise HTTPException(status_code=409, detail="ENGINEERING_HR_RECOVERY_PROPOSAL_CONFLICT")
    except OSError as error:
        raise HTTPException(status_code=409, detail="ENGINEERING_HR_RECOVERY_MANIFEST_UNAVAILABLE") from error
    finally:
        temporary.unlink(missing_ok=True)


def _read_offline_restored_recovery_descriptor() -> dict[str, object]:
    """Read the owner-private restored-state binding for recovery only."""
    if _practice_profile != "restored":
        raise HTTPException(status_code=403, detail="ENGINEERING_SYNTHETIC_RECOVERY_RESTORED_SCOPE_REQUIRED")
    path = Path.home() / ".wilsy-restored-hr-practice" / "state.json"
    try:
        directory_info = path.parent.lstat()
        file_info = path.lstat()
        if (
            not stat.S_ISDIR(directory_info.st_mode)
            or directory_info.st_uid != os.getuid()
            or directory_info.st_mode & 0o077
            or path.is_symlink()
            or not stat.S_ISREG(file_info.st_mode)
            or file_info.st_uid != os.getuid()
            or file_info.st_mode & 0o077
        ):
            raise OSError("ENGINEERING_HR_RESTORED_STATE_UNTRUSTED")
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError) as error:
        raise HTTPException(status_code=409, detail="ENGINEERING_HR_RESTORED_STATE_UNTRUSTED") from error
    tenant = state.get("tenant_id")
    database_name = state.get("database_name")
    actors = state.get("actors")
    if (
        not isinstance(tenant, str)
        or not re.fullmatch(r"browser-tenant-[a-f0-9]{32}", tenant)
        or database_name != _RESTORED_PRACTICE_DATABASE
        or not isinstance(state.get("state_version"), str)
        or not isinstance(actors, dict)
        or set(actors) != {"hr_manager", "hr_director"}
        or not all(
            isinstance(actors[role], dict)
            and isinstance(actors[role].get("principal_id"), str)
            and actors[role].get("business_role") == "tenant_" + role
            for role in actors
        )
        or actors["hr_manager"]["principal_id"] == actors["hr_director"]["principal_id"]
    ):
        raise HTTPException(status_code=409, detail="ENGINEERING_HR_RESTORED_STATE_BINDING_INVALID")
    return {
        "scope": "DISPOSABLE_HR_BUSINESS_ONLY",
        "tenant_id": tenant,
        "database_name": database_name,
        "production_certified": False,
        "source": "OWNER_PRIVATE_RESTORED_STATE",
    }


def _recovery_source_descriptor(runtime_descriptor: dict[str, Any] | None) -> dict[str, object]:
    """Resolve recovery authority without widening normal runtime admission."""
    descriptor = _read_offline_restored_recovery_descriptor()
    if runtime_descriptor is not None and runtime_descriptor.get("tenant_id") != descriptor["tenant_id"]:
        raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_STATE_MISMATCH")
    return descriptor


def _read_recovery_audit_outcome(
    database_name: str, tenant: str, idempotency_key: str,
) -> tuple[str, dict[str, object] | None]:
    """Read committed recovery evidence before deciding whether key cleanup is safe."""
    mongo_uri = "mongodb://127.0.0.1:27021/?replicaSet=wilsyVendorCertRS&directConnection=true"
    try:
        with MongoClient(mongo_uri, serverSelectionTimeoutMS=5000, tz_aware=True) as client:
            row = client[database_name][_RECOVERY_AUDIT_COLLECTION].find_one(
                {"tenant_id": tenant, "idempotency_key": idempotency_key},
            )
    except Exception:
        return "UNKNOWN", None
    if not isinstance(row, dict):
        return "ABSENT", None
    result = row.get("result")
    return "COMMITTED", dict(result) if isinstance(result, dict) else {}


def _prepare_applicant_profile_recovery_proposal() -> dict[str, object]:
    """Record original custody failure without creating replacement authority.

    The operation is deliberately a proposal boundary. It verifies the exact
    restored tenant, candidate, requisition and ciphertext metadata, then
    records a SHA3-512 fingerprint and the failed decrypt admission. It never
    writes Mongo, generates a key, decrypts applicant fields, or changes the
    candidate's profile reference. A later, separately reviewed operation must
    provide synthetic replacement fields and independent rebind approval.
    """
    with _practice_lock:
        status, runtime_descriptor = _practice_details()
    descriptor = _recovery_source_descriptor(runtime_descriptor)
    if descriptor.get("production_certified") is not False or descriptor.get("scope") != "DISPOSABLE_HR_BUSINESS_ONLY":
        raise HTTPException(status_code=403, detail="ENGINEERING_SYNTHETIC_RECOVERY_SCOPE_DENIED")
    database_name = str(descriptor["database_name"])
    tenant = str(descriptor.get("tenant_id", ""))
    if not re.fullmatch(r"browser-tenant-[a-f0-9]{32}", tenant):
        raise HTTPException(status_code=403, detail="ENGINEERING_SYNTHETIC_RECOVERY_TENANT_DENIED")
    mongo_uri = "mongodb://127.0.0.1:27021/?replicaSet=wilsyVendorCertRS&directConnection=true"
    try:
        with MongoClient(mongo_uri, serverSelectionTimeoutMS=5000, tz_aware=True) as client:
            database = client[database_name]
            completed = database[_RECOVERY_AUDIT_COLLECTION].find_one(
                {"tenant_id": tenant, "schema": _RECOVERY_MANIFEST_SCHEMA},
                sort=[("occurred_at", -1)],
            )
            if isinstance(completed, dict) and isinstance(completed.get("result"), dict):
                result = dict(completed["result"])
                result.pop("proof", None)
                original = {
                    "tenant_id": tenant,
                    "database_name": database_name,
                    "candidate_id": completed.get("candidate_id"),
                    "candidate_stage": "INTERVIEW",
                    "candidate_revision": result.get("candidate_revision_before"),
                    "profile_reference": completed.get("original_profile_reference"),
                    "ciphertext_sha3_512": completed.get("original_ciphertext_sha3_512"),
                    "decryption_verified": False,
                }
                result["original"] = original
                result["source_binding_verified"] = bool(
                    database_name == _RESTORED_PRACTICE_DATABASE
                    and re.fullmatch(r"browser-tenant-[a-f0-9]{32}", tenant)
                    and isinstance(original["candidate_id"], str)
                    and _CANDIDATE_ID_PATTERN.fullmatch(original["candidate_id"])
                    and isinstance(original["candidate_revision"], int)
                    and original["candidate_revision"] > 0
                    and isinstance(original["ciphertext_sha3_512"], str)
                    and re.fullmatch(r"[a-f0-9]{128}", original["ciphertext_sha3_512"])
                )
                result["proof_replaced"] = True
                result["proof_profile_reference"] = result.get("replacement_profile_reference")
                return result
            candidates = list(database["wilsy_hr_candidate_applications"].find({
                "tenant_id": tenant, "stage": "INTERVIEW",
            }).limit(2))
            if len(candidates) != 1:
                raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_CANDIDATE_UNAVAILABLE")
            candidate = candidates[0]
            candidate_id = candidate.get("candidate_id")
            profile_reference = candidate.get("candidate_profile_reference")
            requisition_id = candidate.get("requisition_id")
            if (not isinstance(candidate_id, str) or not _CANDIDATE_ID_PATTERN.fullmatch(candidate_id)
                    or not isinstance(profile_reference, str) or not isinstance(requisition_id, str)
                    or not isinstance(candidate.get("revision"), int)
                    or candidate.get("revision") < 1):
                raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_BINDING_INVALID")
            row = database["wilsy_hr_protected_applicant_profiles"].find_one({
                "tenant_id": tenant, "profile_reference": profile_reference,
                "requisition_id": requisition_id,
            })
            ciphertext = row.get("ciphertext") if isinstance(row, dict) else None
            if (not isinstance(row, dict) or not isinstance(ciphertext, (bytes, bytearray))
                    or row.get("kms_key_id") != "WILSY-ISOLATED-HR-APPLICANT"):
                raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_CIPHERTEXT_UNAVAILABLE")
            key_path = Path.home() / ".wilsy-isolated-applicant-keys" / (database_name + ".key")
            custody_failure = "APPLICANT_ISOLATED_DURABLE_KEY_REQUIRED"
            try:
                key_info = key_path.lstat()
                key = key_path.read_bytes()
                if (not stat.S_ISREG(key_info.st_mode) or key_info.st_uid != os.getuid()
                        or key_info.st_mode & 0o077 or key_path.is_symlink() or len(key) != 32):
                    custody_failure = "APPLICANT_ISOLATED_KEY_CUSTODY_DENIED"
                else:
                    from tools.eos.engineering.isolated_applicant_kms import IsolatedApplicantKms
                    from tools.eos.saas.hr.protected_applicant_profile_registry import (
                        ApplicantProfileError, ProtectedApplicantProfileRegistry,
                    )
                    registry = ProtectedApplicantProfileRegistry(
                        database["wilsy_hr_protected_applicant_profiles"],
                        database["wilsy_hr_protected_applicant_profile_events"],
                        kms_client=IsolatedApplicantKms(key=key),
                        kms_key_id="WILSY-ISOLATED-HR-APPLICANT",
                    )
                    with client.start_session() as session:
                        registry.verify_reference(
                            tenant_id=tenant, requisition_id=requisition_id,
                            profile_reference=profile_reference, session=session,
                        )
                    return {
                        "schema": _RECOVERY_MANIFEST_SCHEMA,
                        "status": "ORIGINAL_CUSTODY_VERIFIED",
                        "production_certified": False,
                        "source_binding_verified": True,
                        "original": {
                            "tenant_id": tenant, "database_name": database_name,
                            "candidate_id": candidate_id, "candidate_stage": candidate.get("stage"),
                            "candidate_revision": candidate.get("revision"),
                            "profile_reference": profile_reference,
                            "ciphertext_sha3_512": hashlib.sha3_512(bytes(ciphertext)).hexdigest(),
                            "decryption_verified": True,
                        },
                        "runtime_status": status.get("status"),
                        "replacement_created": False,
                        "candidate_rebound": False,
                    }
            except (OSError, ValueError, TypeError, ImportError):
                custody_failure = "APPLICANT_ISOLATED_KEY_UNAVAILABLE"
            except ApplicantProfileError:
                custody_failure = "APPLICANT_PROFILE_DECRYPTION_UNAVAILABLE"
            manifest = {
                "schema": _RECOVERY_MANIFEST_SCHEMA,
                "status": "ORIGINAL_CUSTODY_UNAVAILABLE",
                "production_certified": False,
                "tenant_id": tenant,
                "database_name": database_name,
                "candidate_id": candidate_id,
                "candidate_stage": candidate.get("stage"),
                "candidate_revision": candidate.get("revision"),
                "requisition_id": requisition_id,
                "profile_reference": profile_reference,
                "ciphertext_sha3_512": hashlib.sha3_512(bytes(ciphertext)).hexdigest(),
                "kms_key_id": row.get("kms_key_id"),
                "original_decryption_verified": False,
                "custody_failure_code": custody_failure,
                "replacement_profile": "NOT_CREATED",
                "candidate_rebind": "EXPLICIT_INDEPENDENT_AUTHORIZATION_REQUIRED",
                "recorded_at": datetime.now(timezone.utc).isoformat(),
            }
            _write_applicant_recovery_manifest(_applicant_recovery_manifest_path(), manifest)
            return {
                "schema": _RECOVERY_MANIFEST_SCHEMA,
                "status": manifest["status"],
                "production_certified": False,
                "source_binding_verified": True,
                "custody_failure_code": custody_failure,
                "original": {
                    "tenant_id": tenant,
                    "database_name": database_name,
                    "candidate_id": candidate_id,
                    "candidate_stage": candidate.get("stage"),
                    "candidate_revision": candidate.get("revision"),
                    "profile_reference": profile_reference,
                    "ciphertext_sha3_512": manifest["ciphertext_sha3_512"],
                    "decryption_verified": False,
                },
                "runtime_status": status.get("status"),
                "next_action": "Obtain explicit Owner and independent reviewer authorization for a synthetic replacement and separate candidate rebind.",
                "replacement_created": False,
                "candidate_rebound": False,
            }
    except HTTPException:
        raise
    except PyMongoError as error:
        raise HTTPException(status_code=503, detail="ENGINEERING_SYNTHETIC_RECOVERY_SOURCE_UNAVAILABLE") from error
    except (OSError, TypeError, ValueError) as error:
        raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_READ_FAILED") from error


def _recovery_key_path(database_name: str) -> Path:
    """Resolve the only owner-private key path admitted for a practice database."""
    if not re.fullmatch(r"wilsy_l8_8m_r3_engineering_[a-f0-9]{20,32}", database_name):
        raise HTTPException(status_code=403, detail="ENGINEERING_SYNTHETIC_RECOVERY_DATABASE_DENIED")
    directory = Path.home() / ".wilsy-isolated-applicant-keys"
    try:
        info = directory.lstat()
        if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
                or info.st_mode & 0o077 or directory.is_symlink()):
            raise OSError("APPLICANT_ISOLATED_KEY_DIRECTORY_UNTRUSTED")
    except OSError as error:
        raise HTTPException(status_code=409, detail="APPLICANT_ISOLATED_KEY_DIRECTORY_UNTRUSTED") from error
    return directory / (database_name + ".key")


def _provision_recovery_key(database_name: str) -> tuple[Path, bytes]:
    """Create one durable owner-only synthetic key, never replacing an existing key."""
    path = _recovery_key_path(database_name)
    if path.exists():
        raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_KEY_ALREADY_EXISTS")
    key = secrets.token_bytes(32)
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "wb") as handle:
            handle.write(key)
            handle.flush()
            os.fsync(handle.fileno())
        info = path.lstat()
        if info.st_uid != os.getuid() or info.st_mode & 0o077 or info.st_size != 32:
            raise OSError("APPLICANT_ISOLATED_KEY_CUSTODY_DENIED")
        return path, key
    except FileExistsError as error:
        raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_KEY_ALREADY_EXISTS") from error
    except OSError as error:
        path.unlink(missing_ok=True)
        raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_KEY_PROVISION_FAILED") from error


def _synthetic_recovery_proof(database: Any, *, tenant: str, candidate_id: str,
                              profile_reference: str, session: Any) -> dict[str, object]:
    """Create and immediately verify a fresh synthetic proof in the active transaction."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    from tools.eos.saas.hr.candidate_enrollment_identity_attestation import (
        candidate_subject_binding, verify_candidate_enrollment_identity_attestation,
    )
    from tools.eos.workforce.service.identity_issuer_accreditation_currentness import ACCREDITATIONS
    key = Ed25519PrivateKey.generate()
    public = key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    now = datetime.now(timezone.utc)
    issuer_id, trust_key_id = "synthetic-issuer", "cert-" + uuid4().hex
    accreditation = {
        "tenant_id": tenant, "issuer_id": issuer_id,
        "public_key_sha3_512": hashlib.sha3_512(public).hexdigest(),
        "accreditation_reference": "synthetic-" + uuid4().hex,
        "expires_at": now + timedelta(days=20),
    }
    database[ACCREDITATIONS].insert_one(
        {**accreditation, "verified_by": "synthetic-accreditor", "status": "VERIFIED"},
        session=session,
    )
    trust = {
        **accreditation, "trust_key_id": trust_key_id,
        "public_key_base64": base64.b64encode(public).decode("ascii"),
        "status": "APPROVED", "created_by": "synthetic-trust-maker",
        "approved_by": "synthetic-trust-checker",
        "external_verified_by": "synthetic-accreditor",
        "approved_at": now - timedelta(hours=1),
        "effective_from": now - timedelta(days=1),
    }
    database["hr_employee_identity_issuer_trust"].insert_one(trust, session=session)
    claims = {
        "tenant_id": tenant, "issuer_id": issuer_id,
        "trust_key_id": trust_key_id,
        "schema": "wilsy.hr.candidate_enrollment_identity_proof.v1",
        "candidate_id": candidate_id,
        "candidate_profile_reference": profile_reference,
        "candidate_principal_id": "cert-" + tenant,
        "identity_proof_method": "GOVERNMENT_DOCUMENT_AND_LIVENESS",
        "identity_proof_reference": "synthetic-proof-" + uuid4().hex,
        "verified_at": (now - timedelta(minutes=1)).isoformat(),
        "expires_at": (now + timedelta(days=2)).isoformat(),
        "subject_binding_sha3_512": candidate_subject_binding(
            tenant_id=tenant, candidate_id=candidate_id,
            candidate_profile_reference=profile_reference,
        ),
    }
    signature = key.sign(json.dumps(claims, sort_keys=True, separators=(",", ":")).encode("utf-8"))
    proof = {"attestation": claims, "signature_base64": base64.b64encode(signature).decode("ascii")}
    from tools.eos.workforce.service.identity_issuer_accreditation_currentness import (
        require_current_identity_issuer_accreditation,
    )
    require_current_identity_issuer_accreditation(
        database=database, session=session, tenant_id=tenant, trust=trust,
        observed_at=now, prohibited_principals=(claims["candidate_principal_id"],),
    )
    verify_candidate_enrollment_identity_attestation(
        attestation=claims, signature_base64=proof["signature_base64"], trust=trust,
        tenant_id=tenant, candidate_id=candidate_id,
        candidate_profile_reference=profile_reference,
        candidate_principal_id=claims["candidate_principal_id"], now=now,
    )
    return proof


def _execute_applicant_profile_recovery(body: ApplicantProfileRecoveryDecision,
                                        context: TenantAuthorizationContext) -> dict[str, object]:
    """Execute one Founder-authorized synthetic replacement and explicit rebind."""
    with _practice_lock:
        _status, runtime_descriptor = _practice_details()
    descriptor = _recovery_source_descriptor(runtime_descriptor)
    if descriptor.get("production_certified") is not False or descriptor.get("scope") != "DISPOSABLE_HR_BUSINESS_ONLY":
        raise HTTPException(status_code=403, detail="ENGINEERING_SYNTHETIC_RECOVERY_SCOPE_DENIED")
    database_name = str(descriptor["database_name"])
    tenant = str(descriptor.get("tenant_id", ""))
    if not re.fullmatch(r"browser-tenant-[a-f0-9]{32}", tenant) or context.tenant_id != WILSY_COMPANY_TENANT_ID:
        raise HTTPException(status_code=403, detail="ENGINEERING_SYNTHETIC_RECOVERY_TENANT_DENIED")
    state_path = _synthetic_proof_state_path()
    manifest_path = _applicant_recovery_manifest_path()
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_PROPOSAL_REQUIRED") from error
    if (manifest.get("schema") != _RECOVERY_MANIFEST_SCHEMA
            or manifest.get("status") != "ORIGINAL_CUSTODY_UNAVAILABLE"
            or manifest.get("tenant_id") != tenant
            or manifest.get("database_name") != database_name
            or manifest.get("candidate_rebind") != "EXPLICIT_INDEPENDENT_AUTHORIZATION_REQUIRED"
            or manifest.get("ciphertext_sha3_512") != body.expected_custody_fingerprint):
        raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_PROPOSAL_STALE")
    replay_status, replay_result = _read_recovery_audit_outcome(
        database_name, tenant, body.idempotency_key,
    )
    if replay_status == "UNKNOWN":
        raise HTTPException(status_code=503, detail="ENGINEERING_SYNTHETIC_RECOVERY_OUTCOME_UNAVAILABLE")
    if replay_status == "COMMITTED":
        result = replay_result or {}
        if result.get("original_ciphertext_sha3_512", body.expected_custody_fingerprint) != body.expected_custody_fingerprint:
            raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_DIVERGENT_REPLAY")
        result.pop("proof", None)
        return result | {
            "proof_replaced": True,
            "proof_profile_reference": result.get("replacement_profile_reference"),
            "replayed": True,
        }
    key_path, key = _provision_recovery_key(database_name)
    from tools.eos.saas.hr.protected_applicant_profile_registry import ProtectedApplicantProfileRegistry
    from tools.eos.saas.domain.hiring_lifecycle import CandidateApplication, CandidateStageEvidence
    from tools.eos.engineering.isolated_applicant_kms import IsolatedApplicantKms
    from pymongo.read_concern import ReadConcern
    from pymongo.read_preferences import ReadPreference
    from pymongo.write_concern import WriteConcern
    mongo_uri = "mongodb://127.0.0.1:27021/?replicaSet=wilsyVendorCertRS&directConnection=true"
    transaction_started = False
    transaction_committed = False
    try:
        with MongoClient(mongo_uri, serverSelectionTimeoutMS=5000, tz_aware=True) as client:
            db = client[database_name]
            database = db
            db[_RECOVERY_AUDIT_COLLECTION].create_index(
                [("tenant_id", 1), ("idempotency_key", 1)], unique=True,
                name="uq_hr_applicant_recovery_idempotency",
            )
            with client.start_session() as session:
                transaction_started = True
                def transaction(tx: Any) -> dict[str, object]:
                    audit = db[_RECOVERY_AUDIT_COLLECTION]
                    replay = audit.find_one({"tenant_id": tenant, "idempotency_key": body.idempotency_key}, session=tx)
                    if isinstance(replay, dict):
                        if replay.get("expected_custody_fingerprint") != body.expected_custody_fingerprint:
                            raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_DIVERGENT_REPLAY")
                        return replay["result"]
                    candidates = list(db["wilsy_hr_candidate_applications"].find({
                        "tenant_id": tenant, "candidate_id": manifest.get("candidate_id"),
                    }, {"_id": 0}, session=tx).limit(2))
                    if len(candidates) != 1:
                        raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_CANDIDATE_UNAVAILABLE")
                    current_doc = candidates[0]
                    old_ref = current_doc.get("candidate_profile_reference")
                    if (current_doc.get("revision") != body.expected_candidate_revision
                            or old_ref != manifest.get("profile_reference")
                            or current_doc.get("stage") != "INTERVIEW"):
                        raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_CANDIDATE_STALE")
                    old_row = db["wilsy_hr_protected_applicant_profiles"].find_one({
                        "tenant_id": tenant, "profile_reference": old_ref,
                        "requisition_id": current_doc.get("requisition_id"),
                    }, session=tx)
                    if not isinstance(old_row, dict) or hashlib.sha3_512(bytes(old_row.get("ciphertext", b""))).hexdigest() != body.expected_custody_fingerprint:
                        raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_CIPHERTEXT_CHANGED")
                    registry = ProtectedApplicantProfileRegistry(
                        db["wilsy_hr_protected_applicant_profiles"],
                        db["wilsy_hr_protected_applicant_profile_events"],
                        kms_client=IsolatedApplicantKms(key=key),
                        kms_key_id="WILSY-ISOLATED-HR-APPLICANT",
                    )
                    fields = {
                        "legal_given_name": body.legal_given_name,
                        "legal_family_name": body.legal_family_name,
                        "contact_email": body.contact_email,
                    }
                    if body.contact_phone:
                        fields["contact_phone"] = body.contact_phone
                    replacement_ref = registry.create_profile(
                        tenant_id=tenant, requisition_id=current_doc["requisition_id"],
                        actor_principal_id=context.identity.identity_id,
                        idempotency_key="applicant-recovery-profile:" + body.idempotency_key,
                        fields=fields, session=tx,
                    )
                    registry.verify_reference(
                        tenant_id=tenant, requisition_id=current_doc["requisition_id"],
                        profile_reference=replacement_ref, session=tx,
                    )
                    now = datetime.now(timezone.utc)
                    evidence = CandidateStageEvidence(
                        actor_principal_id=context.identity.identity_id,
                        target_stage=current_doc["stage"],
                        reason=body.reason,
                        evidence_reference="applicant-profile-recovery:" + body.idempotency_key,
                        evidence_fingerprint=body.expected_custody_fingerprint,
                        occurred_at=now,
                    )
                    current = CandidateApplication.from_dict(current_doc)
                    rebound = CandidateApplication(
                        tenant_id=current.tenant_id, candidate_id=current.candidate_id,
                        requisition_id=current.requisition_id, candidate_profile_reference=replacement_ref,
                        source=current.source, created_by_principal_id=current.created_by_principal_id,
                        created_at=current.created_at, stage=current.stage,
                        history=(*current.history, evidence), revision=current.revision + 1,
                    )
                    from tools.eos.saas.hr.hiring_lifecycle_registry import HiringLifecycleRegistry
                    lifecycle = HiringLifecycleRegistry(
                        db["wilsy_hr_candidate_applications"],
                        db["wilsy_hr_employment_offers"],
                        db["wilsy_hr_hiring_lifecycle_events"],
                    )
                    # The canonical registry enforces fingerprint and revision CAS,
                    # matched_count, immutable events and exact command replay.
                    command_hash = hashlib.sha3_512(
                        json.dumps(body.model_dump(mode="json"), sort_keys=True,
                                   separators=(",", ":")).encode("utf-8")
                    ).hexdigest()
                    rebound = lifecycle.transition_candidate(
                        current=current, updated=rebound,
                        actor_principal_id=context.identity.identity_id,
                        action="CANDIDATE_PROFILE_REBOUND", occurred_at=now,
                        expected_revision=body.expected_candidate_revision,
                        session=tx, idempotency_key=body.idempotency_key,
                        command_fingerprint=command_hash,
                    )
                    proof = _synthetic_recovery_proof(
                        db, tenant=tenant, candidate_id=current.candidate_id,
                        profile_reference=replacement_ref, session=tx,
                    )
                    result = {
                        "status": "SYNTHETIC_REPLACEMENT_AND_REBIND_VERIFIED",
                        "production_certified": False, "tenant_id": tenant,
                        "database_name": database_name, "candidate_id": current.candidate_id,
                        "candidate_revision_before": current.revision,
                        "candidate_revision_after": rebound.revision,
                        "superseded_profile_reference": old_ref,
                        "replacement_profile_reference": replacement_ref,
                        "replacement_evidence": "NEW_SYNTHETIC_APPLICANT_PROFILE",
                        "proof": proof,
                        "original": {
                            "tenant_id": tenant,
                            "database_name": database_name,
                            "candidate_id": current.candidate_id,
                            "candidate_stage": current.stage,
                            "candidate_revision": current.revision,
                            "profile_reference": old_ref,
                            "ciphertext_sha3_512": body.expected_custody_fingerprint,
                            "decryption_verified": False,
                        },
                        "interview_reconciliation_required": True,
                    }
                    audit.insert_one({
                        "schema": _RECOVERY_MANIFEST_SCHEMA,
                        "tenant_id": tenant, "candidate_id": current.candidate_id,
                        "idempotency_key": body.idempotency_key,
                        "expected_custody_fingerprint": body.expected_custody_fingerprint,
                        "actor_principal_id": context.identity.identity_id,
                        "decision": "APPROVE", "reason": body.reason,
                        "original_profile_reference": old_ref,
                        "replacement_profile_reference": replacement_ref,
                        "original_ciphertext_sha3_512": body.expected_custody_fingerprint,
                        "replacement_profile_evidence": "NEW_SYNTHETIC_APPLICANT_PROFILE",
                        "proof_profile_reference": replacement_ref,
                        "result": result, "occurred_at": now,
                    }, session=tx)
                    return result
                result = session.with_transaction(transaction, read_concern=ReadConcern("snapshot"),
                    write_concern=WriteConcern("majority", j=True), read_preference=ReadPreference.PRIMARY)
                transaction_committed = True
            replacement_registry = ProtectedApplicantProfileRegistry(
                db["wilsy_hr_protected_applicant_profiles"],
                db["wilsy_hr_protected_applicant_profile_events"],
                kms_client=IsolatedApplicantKms(key=key),
                kms_key_id="WILSY-ISOLATED-HR-APPLICANT",
            )
            with client.start_session() as readback_session:
                replacement_registry.verify_reference(
                    tenant_id=tenant,
                    requisition_id=manifest["requisition_id"],
                    profile_reference=result["replacement_profile_reference"],
                    session=readback_session,
                )
    except HTTPException:
        outcome = ("COMMITTED", result) if transaction_committed else (
            _read_recovery_audit_outcome(database_name, tenant, body.idempotency_key)
            if transaction_started else ("ABSENT", None)
        )
        if outcome[0] == "ABSENT":
            key_path.unlink(missing_ok=True)
        raise
    except Exception as error:
        outcome = ("COMMITTED", result) if transaction_committed else (
            _read_recovery_audit_outcome(database_name, tenant, body.idempotency_key)
            if transaction_started else ("ABSENT", None)
        )
        if outcome[0] == "ABSENT":
            key_path.unlink(missing_ok=True)
        raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_TRANSACTION_FAILED") from error
    state = json.loads(state_path.read_text(encoding="utf-8"))
    if state.get("tenant_id") != tenant or state.get("database_name") != database_name:
        raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_RECOVERY_STATE_MISMATCH")
    prior_proof = (state.get("engineering_departments") or {}).get("issuer_proof")
    state["engineering_departments"] = dict(state.get("engineering_departments") or {})
    state["engineering_departments"]["superseded_issuer_proof"] = {
        "status": "INVALIDATED_FOR_ENROLLMENT",
        "proof_sha3_512": hashlib.sha3_512(json.dumps(prior_proof, sort_keys=True, separators=(",", ":")).encode()).hexdigest() if prior_proof else None,
    }
    state["engineering_departments"]["issuer_proof"] = result["proof"]
    _write_synthetic_proof_state(state_path, state)
    return {key: value for key, value in result.items() if key != "proof"} | {
        "proof_replaced": True,
        "proof_profile_reference": result["replacement_profile_reference"],
    }


def _prepare_synthetic_identity_proof() -> dict[str, Any]:
    """Prepare or replay one verified proof in the active isolated HR database.

    This operation is intentionally local-only and source-bound. It never creates
    a candidate, principal, consent, activation or production trust record. A
    valid state proof is replayed byte-for-byte; a malformed existing proof fails
    closed instead of silently issuing a second identity.
    """
    with _practice_lock:
        status, descriptor = _practice_details()
        profile = _practice_profile
    if status.get("status") != "READY" or not isinstance(descriptor, dict):
        raise HTTPException(status_code=409, detail="ENGINEERING_HR_PRACTICE_NOT_READY")
    if descriptor.get("production_certified") is not False or descriptor.get("scope") != "DISPOSABLE_HR_BUSINESS_ONLY":
        raise HTTPException(status_code=403, detail="ENGINEERING_SYNTHETIC_PROOF_SCOPE_DENIED")
    database_name = _RESTORED_PRACTICE_DATABASE if profile == "restored" else _DURABLE_PRACTICE_DATABASE
    tenant = str(descriptor.get("tenant_id", ""))
    if not tenant.startswith("browser-tenant-"):
        raise HTTPException(status_code=403, detail="ENGINEERING_SYNTHETIC_PROOF_TENANT_DENIED")
    state_path = _synthetic_proof_state_path()
    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError) as error:
        raise HTTPException(status_code=409, detail="ENGINEERING_HR_STATE_UNTRUSTED") from error
    if state.get("tenant_id") != tenant or state.get("database_name") != database_name:
        raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_PROOF_BINDING_MISMATCH")
    mongo_uri = "mongodb://127.0.0.1:27021/?directConnection=true"
    try:
        with MongoClient(mongo_uri, serverSelectionTimeoutMS=5000, tz_aware=True) as client:
            database = client[database_name]
            candidates = list(database["wilsy_hr_candidate_applications"].find({
                "tenant_id": tenant,
                "candidate_id": {"$regex": _CANDIDATE_ID_PATTERN.pattern},
                "stage": "INTERVIEW",
            }).limit(2))
            if len(candidates) != 1:
                raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_PROOF_CANDIDATE_UNAVAILABLE")
            candidate = candidates[0]
            candidate_id = candidate.get("candidate_id")
            profile_reference = candidate.get("candidate_profile_reference")
            requisition_id = candidate.get("requisition_id")
            if (not isinstance(candidate_id, str) or not _CANDIDATE_ID_PATTERN.fullmatch(candidate_id)
                    or not isinstance(profile_reference, str) or not isinstance(requisition_id, str)
                    or type(candidate.get("revision")) is not int
                    or candidate.get("revision") not in (3, 4)):
                raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_PROOF_CANDIDATE_BINDING_INVALID")
            from tools.eos.saas.domain.hiring_lifecycle import CandidateApplication
            canonical = CandidateApplication.from_dict({k: v for k, v in candidate.items() if k != "_id"})
            if canonical.revision == 4:
                recovery_audit = database[_RECOVERY_AUDIT_COLLECTION].find_one({
                    "tenant_id": tenant, "candidate_id": candidate_id, "decision": "APPROVE",
                    "replacement_profile_reference": profile_reference,
                    "result.status": "SYNTHETIC_REPLACEMENT_AND_REBIND_VERIFIED",
                    "result.candidate_revision_before": 3,
                    "result.candidate_revision_after": canonical.revision,
                })
                if not isinstance(recovery_audit, dict):
                    raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_PROOF_RECOVERY_AUDIT_REQUIRED")
            profile_row = database["wilsy_hr_protected_applicant_profiles"].find_one({
                "tenant_id": tenant, "profile_reference": profile_reference,
                "requisition_id": requisition_id,
            })
            if not isinstance(profile_row, dict):
                raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_PROOF_PROFILE_UNAVAILABLE")
            proof = (state.get("engineering_departments") or {}).get("issuer_proof")
            if proof is None:
                # Import the already-certified disposable fixture implementation
                # only after isolated admission; it discards its private key.
                fixture_path = str(_ROOT / "tests" / "e2e")
                if fixture_path not in sys.path:
                    sys.path.insert(0, fixture_path)
                from engineering_department_cert_fixture import _signed_subject
                proof = _signed_subject(database, tenant, candidate_id, profile_reference)
                state["engineering_departments"] = dict(state.get("engineering_departments") or {})
                state["engineering_departments"]["issuer_proof"] = proof
                _write_synthetic_proof_state(state_path, state)
            elif not isinstance(proof, dict):
                raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_PROOF_STATE_INVALID")
            attestation = proof.get("attestation")
            issuer = attestation.get("issuer_id") if isinstance(attestation, dict) else None
            key_id = attestation.get("trust_key_id") if isinstance(attestation, dict) else None
            trust = database["hr_employee_identity_issuer_trust"].find_one({
                "tenant_id": tenant, "issuer_id": issuer, "trust_key_id": key_id,
                "status": "APPROVED",
            })
            if not isinstance(trust, dict):
                raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_PROOF_TRUST_UNAVAILABLE")
            now = datetime.now(timezone.utc)
            with client.start_session() as session:
                require_current_identity_issuer_accreditation(
                    database=database, session=session, tenant_id=tenant, trust=trust,
                    observed_at=now,
                    prohibited_principals=(str(attestation.get("candidate_principal_id", "")),),
                )
            verified = verify_candidate_enrollment_identity_attestation(
                attestation=attestation,
                signature_base64=proof.get("signature_base64", ""),
                trust=trust, tenant_id=tenant, candidate_id=candidate_id,
                candidate_profile_reference=profile_reference,
                candidate_principal_id=str(attestation.get("candidate_principal_id", "")),
                now=now,
            )
            if verified["candidate_profile_reference"] != profile_reference:
                raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_PROOF_PROFILE_MISMATCH")
            return {
                "schema": "WILSY-ENGINEERING-SYNTHETIC-CANDIDATE-IDENTITY-PROOF/V1",
                "proof": proof,
                "verified": {
                    "tenant_id": tenant,
                    "candidate_id": candidate_id,
                    "candidate_profile_reference": profile_reference,
                    "candidate_revision": candidate["revision"],
                    "candidate_stage": candidate["stage"],
                    "issuer_id": verified["issuer_id"],
                    "trust_key_id": verified["trust_key_id"],
                    "signature_verified": True,
                    "accreditation_current": True,
                    "expires_at": verified["expires_at"],
                },
                "production_certified": False,
            }
    except HTTPException:
        raise
    except (OSError, ValueError, TypeError, KeyError, CandidateEnrollmentIdentityProofError) as error:
        raise HTTPException(status_code=409, detail="ENGINEERING_SYNTHETIC_PROOF_VERIFICATION_FAILED") from error


@router.post("/hr-company/synthetic-identity-proof")
def prepare_synthetic_identity_proof(
    request: Request, context: TenantAuthorizationContext = Depends(_READ),
) -> JSONResponse:
    """Return one verified public synthetic proof for interactive local acceptance."""
    _admit(request, context)
    result = _prepare_synthetic_identity_proof()
    response = JSONResponse(result)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Disposition"] = 'attachment; filename="Wilsy-Candidate-Identity-Proof.json"'
    return response


@router.post("/hr-company/applicant-profile-recovery")
def prepare_applicant_profile_recovery(
    request: Request, raw_body: Any = Body(default=None),
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Prepare or execute the practice-only applicant-custody recovery operation.

    Without a body, this records the exact encrypted source fingerprint and
    custody failure. With an explicit Founder ``APPROVE`` decision and exact
    source fingerprint, it creates new synthetic evidence and rebinds the
    candidate transactionally. Original ciphertext is never modified.
    """
    _admit(request, context)
    # The UI sends an empty JSON object for a proposal read. Validate only a
    # non-empty object as a mutation command; `{}` is never an incomplete
    # approval and can never reach the execution path.
    if raw_body not in (None, {}):
        try:
            body = ApplicantProfileRecoveryDecision.model_validate(raw_body)
        except ValidationError as error:
            raise HTTPException(status_code=422, detail="ENGINEERING_SYNTHETIC_RECOVERY_COMMAND_INVALID") from error
        return _execute_applicant_profile_recovery(body, context)
    return _prepare_applicant_profile_recovery_proposal()


@router.get("/hr-company")
def get_hr_practice_company(
    request: Request, context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Read owned practice status after current local Founder IAM; no business writes.

    Source changes revoke readiness and stop only owned application services.
    Canonical business records and durable storage are preserved for reattachment.
    """
    _admit(request, context)
    with _practice_lock:
        status, _ = _practice_details()
        return {**status, "profile": _practice_profile}


@router.post("/hr-company")
def start_hr_practice_company(
    request: Request, context: TenantAuthorizationContext = Depends(_READ),
    profile: str = "restored",
) -> dict[str, object]:
    """Resume one fixed synthetic storage profile using the owned local runner.

    Repeat starts for the same active profile reconcile without spawning again.
    A different active profile must be explicitly stopped first. No production
    data, keys, external targets or user-provided commands are admitted.
    """
    global _practice_process, _practice_descriptor, _practice_logfile
    global _practice_started_at, _practice_revision, _practice_profile
    _admit(request, context)
    if profile not in _PRACTICE_PROFILES:
        raise HTTPException(status_code=422, detail="ENGINEERING_HR_PROFILE_UNKNOWN")
    with _practice_lock:
        if _practice_stopping or (_practice_process is not None and _practice_process.poll() is None):
            if profile != _practice_profile:
                raise HTTPException(status_code=409, detail="ENGINEERING_HR_PROFILE_ACTIVE")
            status, _ = _practice_details()
            return {**status, "profile": _practice_profile}
        if _practice_descriptor is not None:
            _practice_descriptor.unlink(missing_ok=True)
        revision, clean = _source_revision()
        if revision == "UNVERIFIED":
            raise HTTPException(status_code=503, detail="ENGINEERING_SOURCE_REVISION_UNVERIFIED")
        if not clean:
            raise HTTPException(status_code=409, detail="ENGINEERING_SOURCE_TRACKED_CHANGES")
        descriptor_fd, descriptor_name = tempfile.mkstemp(
            prefix="wilsy-hr-practice-", suffix=".json"
        )
        os.close(descriptor_fd)
        Path(descriptor_name).unlink()
        log_fd, log_name = tempfile.mkstemp(prefix="wilsy-hr-practice-", suffix=".log")
        safe_env = {
            key: os.environ[key]
            for key in ("PATH", "HOME", "VIRTUAL_ENV", "TMPDIR", "LANG")
            if os.environ.get(key)
        }
        safe_env.update(
            ENV="test", WILSY_ENV="test", WILSY_ENGINEERING_TEST_MODE="isolated",
            AWS_EC2_METADATA_DISABLED="true",
            AWS_SHARED_CREDENTIALS_FILE=os.devnull,
            AWS_CONFIG_FILE=os.devnull,
            WILSY_HR_CANDIDATE_EVIDENCE_CLOUD_ACCESS="DENIED",
            WILSY_ENGINEERING_MANAGED_HR="1",
            WILSY_ENGINEERING_PYTHON=sys.executable,
            WILSY_ENGINEERING_SOURCE_REVISION=revision,
            WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE=descriptor_name,
            WILSY_ENGINEERING_HR_PROFILE=profile,
            PYTHONPATH=str(_ROOT),
        )
        try:
            with os.fdopen(log_fd, "w", encoding="utf8") as logfile:
                proc = subprocess.Popen(
                    ["bash", str(_ROOT / "tools/eos/engineering/run_isolated_browser_verification.sh"),
                     "--managed"],
                    cwd=str(_ROOT), env=safe_env, stdin=subprocess.PIPE,
                    stdout=logfile, stderr=subprocess.STDOUT,
                    text=True, start_new_session=True,
                )
        except OSError:
            Path(log_name).unlink(missing_ok=True)
            raise HTTPException(status_code=503, detail="ENGINEERING_HR_PRACTICE_START_FAILED")
        _practice_process = proc
        _practice_descriptor = Path(descriptor_name)
        _practice_logfile = Path(log_name)
        _practice_started_at = time.monotonic()
        _practice_revision = revision
        _practice_profile = profile
    return {"status": "STARTING", "profile": profile, "production_certified": False}


@router.get("/hr-company/session/{role}")
def read_hr_practice_session(
    role: str, request: Request, response: Response,
    context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Return only a synthetic ephemeral token for the isolated HR iframe."""
    _admit(request, context)
    if role not in {"hr_manager", "hr_director"}:
        raise HTTPException(status_code=404, detail="ENGINEERING_HR_ROLE_UNKNOWN")
    status, data = _practice_details()
    if status["status"] != "READY" or data is None:
        raise HTTPException(status_code=409, detail="ENGINEERING_HR_PRACTICE_NOT_READY")
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    return {
        "role": role, "origin": status["origin"],
        "token": data["actors"][role]["access_token"],
        "production_certified": False,
    }


@router.post("/hr-company/stop")
def stop_hr_practice_company(
    request: Request, context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """Idempotently stop owned practice services under current local Founder IAM.

    The process controller never deletes durable business storage, grants HR
    authority, performs a business command or authorizes financial execution.
    """
    _admit(request, context)
    with _practice_lock:
        process = _practice_process
        if process is None:
            return {"status": "STOPPED", "production_certified": False}
        threading.Thread(target=_close_practice, args=(process,), daemon=True).start()
        return {"status": "STOPPING", "production_certified": False}


# ARTIFACT: tools/eos/api/engineering_local_test_router.py
# VERSION: v1.21.0-REBOUND-IDENTITY-PROOF-EXPORT
# AUTHORITY BOUNDARY: No remote, production, nonowner, non-WILSY execution.
# TENANT POSTURE: Current real Owner is only a launcher; all suites synthetic.
# FAIL-CLOSED POSTURE: Unknown suites, host, IAM, scope, source or applicant custody fail; recovery proposals never mutate source.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
