"""WILSY EOS local-only Engineering HR test execution.
TITLE: WILSY OS Founder Engineering Development Test Router
VERSION: v1.4.1-PRESERVE-PRACTICE-ON-SOURCE-DRIFT
AUTHORITY: EOS session + current-tenant IAM; process execution isolated to local development.
EPITOME: Founder runs allowlisted HR synthetic source suites from Headquarters,
  without business writes, live candidate identities or arbitrary shell execution.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/engineering_local_test_router.py
COLLABORATION / OWNERSHIP: Founder Engineering test gateway and standalone isolated HR browser runner.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Owner-gated loopback only; private synthetic session descriptors; no real employee authority.
TENANT BOUNDARY: The platform Founder controls a separate UUID synthetic browser tenant only.
AUTHORITY BOUNDARY: No independent role, token, employment or financial authorization is issued.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS is the sole financial execution authority; this router executes none.
CERTIFICATION / UPDATE DATE: 2026-12-09.
CHANGELOG: v1.4.1-PRESERVE-PRACTICE-ON-SOURCE-DRIFT withholds new iframe session tokens on Git source drift without automatically terminating the owned disposable test company; explicit stop and existing time limit remain unchanged.
HISTORICAL CHANGELOG: v1.3.3-FOUR-HOUR-PRACTICE-SESSION-BOUND gives Founder HQ lifecycle control over a real disposable, HR-entitled test business within an embedded separate-origin iframe; current HR Manager and Director tokens are issued only to currently authorized local Founder. Fixed runner owns EOS/Vite/Mongo. Auto expiry and exact owned-process cleanup; never connects production.
CHANGELOG: v1.3.3-FOUR-HOUR-PRACTICE-SESSION-BOUND marks the allowlisted HQ-triggered HR browser subprocess as managed isolated testing, enabling per-run free EOS port and preventing conflict with older fixed-port browser sessions.
CHANGELOG: v1.2.0-DISPOSABLE-HR-PRACTICE-BROWSER adds an allowlisted Docker-disposable real-browser People workflow smoke suite with separately admitted HR Manager and HR Director identities, no external providers or real business data. Separate true hire-to-exit business commands remain uncertified.
SECURITY: Loopback-only, explicitly non-production, canonical WILSY tenant, current
  platform employer IAM and Owner role, fixed argv, minimal environment.
PRODUCTION: Never mount in production; no build, Git mutation, merge or deployment.
"""

from __future__ import annotations

import atexit
import hashlib
import hmac
import json
import os
import signal
import stat
import tempfile
from pathlib import Path
import subprocess
import sys
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request as UrlRequest, urlopen
from urllib.parse import urlsplit
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization, TenantAuthorizationContext,
)
from tools.eos.auth.workspace_bootstrap_projection import WILSY_COMPANY_TENANT_ID

router = APIRouter(prefix="/engineering/local-tests", tags=["Engineering Local Tests"])
_ROOT = Path(__file__).resolve().parents[3]
_READ = RequireTenantAuthorization(
    "hr:headcount_requisition:read", "hr_headcount_requisition_read",
    platform_employer_permission_id="platform_employer:headcount_requisition:read",
    platform_employer_operation="platform_employer_headcount_requisition_read",
)
_SUITES = {
    "hiring-client": "Hiring · React UI and consent",
    "interview-access": "Interview · IAM and source",
    "interview-workflow": "Interview · governed lifecycle",
    "interview-provider-blocked": "Interview · provider denial",
    "workforce-admission": "Workforce · admission boundaries",
    "hr-test-business-browser": "HR practice company · actual People browser",
}
_lock = threading.Lock()
_job: dict[str, object] | None = None
_practice_lock = threading.RLock()
_practice_process: subprocess.Popen | None = None
_practice_descriptor: Path | None = None
_practice_logfile: Path | None = None
_practice_started_at: float = 0.0
_practice_revision: str = ""
_PRACTICE_TTL_SECONDS = 4 * 60 * 60
_practice_renewal_nonces: dict[str, int] = {}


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


def _public(job: dict[str, object] | None) -> dict[str, object]:
    if job is None:
        return {"status": "IDLE", "production_certified": False, "results": []}
    return {
        "id": job["id"], "status": job["status"], "suite": job["suite"],
        "source_revision": job["source_revision"],
        "results": list(job["results"]), "production_certified": False,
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
    for name in suites:
        try:
            browser_suite = name == "hr-test-business-browser"
            if browser_suite:
                # Existing launcher alone owns its disposable Docker replica,
                # UUID fixture, EOS, Vite, Chromium and unconditional cleanup.
                argv = ["bash", str(_ROOT / "tools/eos/engineering/run_isolated_browser_verification.sh")]
                environment["WILSY_ENGINEERING_PYTHON"] = python
                environment["WILSY_ENGINEERING_MANAGED_HR"] = "1"
            else:
                argv = [
                    python, str(_ROOT / "tools/eos/engineering/isolated_verification_runner.py"),
                    "--suite", name,
                ]
            result = subprocess.run(
                argv, cwd=str(_ROOT), env=environment, capture_output=True,
                text=True, timeout=300 if browser_suite else 120, check=False,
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
                "scope": "ISOLATED_HR_BROWSER_ROUTE_SMOKE_ONLY" if browser_suite else "LOCAL_SOURCE_CONTRACT_ONLY",
                "evidence_sha3_512": digest if digest_valid else None,
            }
        except (OSError, subprocess.TimeoutExpired, ValueError, TypeError, KeyError):
            receipt = {"suite": name, "result": "FAILED", "evidence_sha3_512": None}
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
            if current_revision != _job["source_revision"]:
                _job["results"].append({
                    "suite":"source-revision", "result":"FAILED", "evidence_sha3_512":None,
                })
            _job["status"] = (
                "PASSED" if len(_job["results"]) == len(suites)
                and all(r["result"] == "PASSED" for r in _job["results"])
                else "FAILED"
            )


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


@router.post("/hr")
def start_local_hr_tests(
    request: Request, context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    global _job
    _admit(request, context)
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
        job_id = "ENG-HR-" + uuid4().hex
        _job = {"id": job_id, "status": "RUNNING", "suite": "HR",
                "source_revision": revision, "results": []}
        threading.Thread(
            target=_execute, args=(job_id, list(_SUITES)), daemon=True,
            name="wilsy-engineering-isolated-hr",
        ).start()
        return {"job": _public(_job), "production_certified": False}


def _close_practice() -> None:
    """Stop only the retained child and allow its trap to remove its own Mongo."""
    global _practice_process, _practice_descriptor, _practice_logfile
    with _practice_lock:
        process = _practice_process
        descriptor = _practice_descriptor
        logfile = _practice_logfile
        _practice_process = None
        _practice_descriptor = None
        _practice_logfile = None
    if process is not None and process.poll() is None:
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
                except (OSError, ProcessLookupError):
                    pass
    for item in (descriptor, logfile):
        if item and item.is_file():
            try:
                item.unlink()
            except OSError:
                pass


atexit.register(_close_practice)


def _recover_running_hr_practice() -> tuple[dict[str, object], dict[str, object] | None]:
    """Reattach a *running* synthetic company after a main EOS restart.

    A legacy managed session was registered only in the main EOS process's
    memory. Recovery reads the existing owner-only 0600 descriptor; proves
    both the isolated Vite and corrected EOS processes still own that exact
    descriptor; and independently asks EOS to authenticate the manager token.
    This is a read-only projection, not ownership transfer or a restart.
    No recovery occurs if any proof is missing, duplicate or inconsistent.
    """
    try:
        import psutil
    except ImportError:
        return {"status": "STOPPED", "production_certified": False}, None
    try:
        revision_result = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=_ROOT, capture_output=True,
            text=True, timeout=3, check=False,
        )
        revision = revision_result.stdout.strip() if revision_result.returncode == 0 else ""
        if len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
            return {"status": "SOURCE_UNVERIFIED", "production_certified": False}, None
        viable: list[tuple[dict[str, object], dict[str, object]]] = []
        for path in Path(tempfile.gettempdir()).glob("wilsy-hr-practice-*.json"):
            try:
                if path.is_symlink() or not path.is_file():
                    continue
                file_stat = path.stat()
                if (file_stat.st_uid != os.getuid() or file_stat.st_mode & 0o077
                        or file_stat.st_size > 8192 or file_stat.st_size < 100):
                    continue
                data = json.loads(path.read_text(encoding="utf-8"))
                if (data.get("schema") != "WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1"
                        or data.get("scope") != "DISPOSABLE_HR_BUSINESS_ONLY"
                        or data.get("production_certified") is not False
                        or data.get("source_revision") != revision):
                    continue
                origin = urlsplit(str(data.get("origin", "")))
                if (origin.scheme != "http" or origin.hostname != "127.0.0.1"
                        or not origin.port or not 1024 <= origin.port <= 65535
                        or origin.username or origin.password or origin.path
                        or origin.query or origin.fragment):
                    continue
                tenant = str(data.get("tenant_id", ""))
                if not tenant.startswith("browser-tenant-") or len(tenant) != 47:
                    continue
                actors = data.get("actors")
                if (not isinstance(actors, dict)
                        or set(actors) != {"hr_manager", "hr_director"}
                        or not all(isinstance(actors[k], dict)
                                   and isinstance(actors[k].get("principal_id"), str)
                                   and bool(actors[k]["principal_id"])
                                   and isinstance(actors[k].get("access_token"), str)
                                   and len(actors[k]["access_token"]) > 50
                                   for k in actors)):
                    continue
                matching_eos: list[int] = []
                matching_vite: list[int] = []
                for process in psutil.process_iter():
                    try:
                        argv = process.cmdline()
                        environment = process.environ()
                        if environment.get("WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE") != str(path):
                            continue
                        if (environment.get("WILSY_ENGINEERING_MANAGED_HR") != "1"
                                or environment.get("WILSY_ENGINEERING_TEST_MODE") != "isolated"
                                or environment.get("WILSY_ENV") != "test"):
                            continue
                        if ("tools.eos.api.server:app" in argv
                                and "uvicorn" in argv and "--port" in argv
                                and environment.get("WILSY_HR_APPLICANT_KMS_PROVIDER") == "ISOLATED_AESGCM"):
                            mongo = urlsplit(environment.get("MONGODB_URI", ""))
                            if (mongo.scheme != "mongodb"
                                    or mongo.hostname != "127.0.0.1"
                                    or not mongo.path.startswith("/wilsy_l8_8m_r3_engineering_")
                                    or mongo.username or mongo.password):
                                continue
                            port = int(argv[argv.index("--port") + 1])
                            if 1024 <= port <= 65535:
                                matching_eos.append(port)
                        elif (any("vite" in arg for arg in argv)
                              and "--port" in argv
                              and int(argv[argv.index("--port") + 1]) == origin.port):
                            matching_vite.append(process.pid)
                    except (psutil.NoSuchProcess, psutil.AccessDenied, ValueError,
                            IndexError, TypeError, OSError):
                        continue
                if len(matching_eos) != 1 or len(matching_vite) != 1:
                    continue
                # Authenticate the currently issued test HR Manager token using
                # the real running EOS IAM stack; no synthetic bypass or mint.
                request = UrlRequest(
                    f"http://127.0.0.1:{matching_eos[0]}/api/hr/hiring/profiles/readiness",
                    headers={"X-Tenant-ID": tenant,
                             "Authorization": "Bearer " + actors["hr_manager"]["access_token"]},
                )
                try:
                    with urlopen(request, timeout=3) as result:
                        payload = json.loads(result.read(2048).decode("utf-8"))
                        if (result.status != 200
                                or payload.get("state") != "CONFIGURED_UNVERIFIED"
                                or payload.get("encryption_verified") is not False):
                            continue
                except (HTTPError, URLError, OSError, ValueError, UnicodeError):
                    continue
                with urlopen(f"http://127.0.0.1:{origin.port}/", timeout=3) as vite:
                    if vite.status != 200:
                        continue
                viable.append(({
                    "status": "READY", "origin": data["origin"],
                    "scope": "DISPOSABLE_HR_BUSINESS_ONLY",
                    "source_revision": revision,
                    "roles": ["hr_manager", "hr_director"],
                    "reconnected": True,
                    "production_certified": False,
                }, data))
            except (OSError, ValueError, TypeError, KeyError, HTTPError, URLError):
                continue
        if len(viable) == 1:
            return viable[0]
        return {"status": "STOPPED" if not viable else "SOURCE_UNVERIFIED",
                "production_certified": False}, None
    except (OSError, subprocess.TimeoutExpired, ValueError, TypeError):
        return {"status": "SOURCE_UNVERIFIED", "production_certified": False}, None


def _practice_details() -> tuple[dict[str, object], dict[str, object] | None]:
    with _practice_lock:
        process = _practice_process
        descriptor_path = _practice_descriptor
        started_at = _practice_started_at
        revision = _practice_revision
    if process is None:
        return _recover_running_hr_practice()
    if process.poll() is not None:
        return {"status": "FAILED", "production_certified": False}, None
    if time.monotonic() - started_at > _PRACTICE_TTL_SECONDS:
        threading.Thread(target=_close_practice, daemon=True).start()
        return {"status": "EXPIRING", "production_certified": False}, None
    if not descriptor_path or not descriptor_path.is_file():
        return {"status": "STARTING", "production_certified": False}, None
    try:
        checked = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=_ROOT,
            capture_output=True, text=True, timeout=3, check=False,
        )
        if checked.returncode != 0 or checked.stdout.strip() != revision:
            # A source mismatch invalidates certification, not business custody.
            # Preserve the owned practice until explicit stop or its existing TTL.
            return {"status": "SOURCE_CHANGED", "source_revision": revision,
                    "production_certified": False}, None
    except (OSError, subprocess.TimeoutExpired):
        return {"status": "SOURCE_UNVERIFIED", "production_certified": False}, None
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
            or not str(data.get("tenant_id", "")).startswith("browser-tenant-")
            or not isinstance(roles, dict)
            or set(roles) != {"hr_manager", "hr_director"}
            or not all(
                isinstance(roles[key], dict)
                and len(str(roles[key].get("access_token", ""))) >= 50
                and roles[key].get("principal_id") for key in roles
            )
        ):
            raise ValueError("ENGINEERING_HR_PRACTICE_DESCRIPTOR_UNTRUSTED")
    except (OSError, ValueError, TypeError):
        return {"status": "FAILED", "production_certified": False}, None
    return {
        "status": "READY",
        "origin": data["origin"],
        "scope": "DISPOSABLE_HR_BUSINESS_ONLY",
        "source_revision": revision,
        "roles": ["hr_manager", "hr_director"],
        "production_certified": False,
    }, data


@router.get("/hr-company")
def get_hr_practice_company(
    request: Request, context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    _admit(request, context)
    status, _ = _practice_details()
    return status


@router.post("/hr-company")
def start_hr_practice_company(
    request: Request, context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    """The fixed allowlisted runner starts the real app in an isolated database."""
    global _practice_process, _practice_descriptor, _practice_logfile
    global _practice_started_at, _practice_revision
    _admit(request, context)
    with _practice_lock:
        if _practice_process is not None and _practice_process.poll() is None:
            raise HTTPException(status_code=409, detail="ENGINEERING_HR_COMPANY_ALREADY_RUNNING")
        # A restarted Founder gateway must never seed a second test tenant
        # while a still-running original company is recoverable.
        recovered, _ = _recover_running_hr_practice()
        if recovered["status"] in {"READY", "SOURCE_UNVERIFIED"} or any(
            file.is_file() for file in Path(tempfile.gettempdir()).glob("wilsy-hr-practice-*.json")
        ):
            raise HTTPException(status_code=409, detail="ENGINEERING_HR_COMPANY_RECOVERY_REQUIRED")
        source = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=_ROOT,
            capture_output=True, text=True, check=False, timeout=3,
        )
        revision = source.stdout.strip() if source.returncode == 0 else ""
        if len(revision) != 40 or any(letter not in "0123456789abcdef" for letter in revision):
            raise HTTPException(status_code=503, detail="ENGINEERING_SOURCE_REVISION_UNVERIFIED")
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
            WILSY_ENGINEERING_MANAGED_HR="1",
            WILSY_ENGINEERING_PYTHON=sys.executable,
            WILSY_ENGINEERING_SOURCE_REVISION=revision,
            WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE=descriptor_name,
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
    return {"status": "STARTING", "production_certified": False}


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


def _load_practice_renewal_descriptor(role: str, request: Request) -> dict[str, object]:
    """Read the exact private descriptor owned by this isolated child EOS."""
    if (os.environ.get("WILSY_ENGINEERING_MANAGED_HR") != "1"
            or os.environ.get("WILSY_ENGINEERING_TEST_MODE") != "isolated"
            or os.environ.get("WILSY_ENV") != "test"
            or os.environ.get("ENV") != "test"):
        raise HTTPException(status_code=404, detail="ENGINEERING_HR_RENEWAL_UNAVAILABLE")
    raw_path = os.environ.get("WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE", "")
    if (not raw_path.startswith(str(Path(tempfile.gettempdir()) / "wilsy-hr-practice-"))
            or not raw_path.endswith(".json")):
        raise HTTPException(status_code=503, detail="ENGINEERING_HR_DESCRIPTOR_CUSTODY_UNVERIFIED")
    path = Path(raw_path)
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "r", encoding="utf-8") as source:
            info = os.fstat(source.fileno())
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                    or stat.S_IMODE(info.st_mode) != 0o600 or info.st_size > 8192):
                raise ValueError("descriptor custody")
            data = json.load(source)
        head = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=_ROOT, capture_output=True,
            text=True, timeout=3, check=False,
        )
        revision = head.stdout.strip() if head.returncode == 0 else ""
        origin = str(data.get("origin", ""))
        eos_origin = str(data.get("eos_origin", ""))
        tenant = str(data.get("tenant_id", ""))
        actors = data.get("actors")
        actor = actors.get(role) if isinstance(actors, dict) else None
        principal = actor.get("principal_id") if isinstance(actor, dict) else None
        request_port = request.url.port
        if (data.get("schema") != "WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1"
                or data.get("scope") != "DISPOSABLE_HR_BUSINESS_ONLY"
                or data.get("production_certified") is not False
                or data.get("source_revision") != revision
                or not re.fullmatch(r"[a-f0-9]{40}", revision)
                or not re.fullmatch(r"browser-tenant-[a-f0-9]{32}", tenant)
                or not re.fullmatch(r"http://127\\.0\\.0\\.1:[1-9]\\d{3,4}", origin)
                or not re.fullmatch(r"http://127\\.0\\.0\\.1:[1-9]\\d{3,4}", eos_origin)
                or request_port != int(eos_origin.rsplit(":", 1)[1])
                or not isinstance(actor, dict) or not isinstance(principal, str) or not principal
                or not re.fullmatch(r"[a-f0-9]{64}", str(data.get("renewal_secret", "")))):
            raise ValueError("descriptor authority")
        return data
    except HTTPException:
        raise
    except (OSError, ValueError, TypeError, KeyError, subprocess.TimeoutExpired):
        raise HTTPException(status_code=503, detail="ENGINEERING_HR_DESCRIPTOR_CUSTODY_UNVERIFIED") from None


def _renew_practice_actor_session(role: str, data: dict[str, object]) -> str:
    """Re-resolve the same synthetic principal and rotate its session transactionally."""
    from pymongo.errors import ConnectionFailure
    from tools.eos.kernel import db as kernel_db
    from tools.eos.saas.auth.auth_registry import get_auth_registry

    expected_role = {"hr_manager": "HR_MANAGER", "hr_director": "HR_DIRECTOR"}.get(role)
    actor = data.get("actors", {}).get(role, {})
    principal_id = actor.get("principal_id") if isinstance(actor, dict) else None
    tenant_id = data.get("tenant_id")
    if (expected_role is None or not isinstance(principal_id, str) or not principal_id
            or not isinstance(tenant_id, str)):
        raise HTTPException(status_code=503, detail="ENGINEERING_HR_ACTOR_AUTHORITY_UNVERIFIED")
    client = kernel_db.get_client()
    if client is None:
        raise HTTPException(status_code=503, detail="ENGINEERING_HR_SESSION_SOURCE_UNAVAILABLE")
    session = client.start_session()
    try:
        session.start_transaction()
        registry = get_auth_registry(None)
        user = registry.get_user_by_id(principal_id, session=session)
        if (user is None or user.tenantId != tenant_id
                or str(user.role).upper() != expected_role
                or getattr(user, "mfaRegistered", False) is not True):
            raise HTTPException(status_code=403, detail="ENGINEERING_HR_ACTOR_AUTHORITY_DENIED")
        registry.revoke_sessions(tenant_id, principal_id, session=session)
        registry.revoke_refresh_tokens(tenant_id, principal_id, session=session)
        issued = registry.create_session(user, session=session)
        token = getattr(issued, "token", None)
        if not isinstance(token, str) or len(token) < 50:
            raise ConnectionFailure("ENGINEERING_HR_SESSION_ISSUANCE_INVALID")
        session.commit_transaction()
        return token
    except HTTPException:
        if bool(getattr(session, "in_transaction", False)):
            session.abort_transaction()
        raise
    except Exception:
        if bool(getattr(session, "in_transaction", False)):
            session.abort_transaction()
        raise HTTPException(status_code=503, detail="ENGINEERING_HR_SESSION_RENEWAL_UNAVAILABLE") from None
    finally:
        session.end_session()


def _persist_practice_actor_token(data: dict[str, object], role: str, token: str) -> None:
    """Atomically replace the bearer in the same private descriptor."""
    path = Path(os.environ["WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE"])
    current = _load_practice_renewal_descriptor(role, SimpleNamespace(
        url=SimpleNamespace(port=int(str(data["eos_origin"]).rsplit(":", 1)[1]))
    ))
    current_actor = current["actors"][role]
    expected_actor = data["actors"][role]
    if (current.get("tenant_id") != data.get("tenant_id")
            or current.get("source_revision") != data.get("source_revision")
            or current_actor.get("principal_id") != expected_actor.get("principal_id")):
        raise HTTPException(status_code=503, detail="ENGINEERING_HR_DESCRIPTOR_CUSTODY_UNVERIFIED")
    current["actors"][role]["access_token"] = token
    fd, temporary = tempfile.mkstemp(prefix="wilsy-hr-practice-renew-", dir=str(path.parent))
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            json.dump(current, output, separators=(",", ":"), sort_keys=True)
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
    except Exception:
        try:
            os.close(fd)
        except OSError:
            pass
        Path(temporary).unlink(missing_ok=True)
        raise HTTPException(status_code=503, detail="ENGINEERING_HR_DESCRIPTOR_UPDATE_FAILED") from None


@router.post("/hr-company/session/{role}/renew-internal")
def renew_hr_practice_session_internal(role: str, request: Request, response: Response) -> dict[str, object]:
    """Accept only a fresh one-use HMAC from the paired local durable bridge."""
    if role not in {"hr_manager", "hr_director"}:
        raise HTTPException(status_code=404, detail="ENGINEERING_HR_ROLE_UNKNOWN")
    if (request.client is None or request.client.host != "127.0.0.1"
            or request.headers.get("origin") != "http://localhost:5173"
            or request.headers.get("x-forwarded-for")):
        raise HTTPException(status_code=403, detail="ENGINEERING_HR_RENEWAL_TRANSPORT_DENIED")
    timestamp = request.headers.get("x-wilsy-hr-renewal-timestamp", "")
    nonce = request.headers.get("x-wilsy-hr-renewal-nonce", "")
    supplied = request.headers.get("x-wilsy-hr-renewal-signature", "")
    tenant_header = request.headers.get("x-wilsy-hr-tenant", "")
    principal_header = request.headers.get("x-wilsy-hr-principal", "")
    revision_header = request.headers.get("x-wilsy-hr-source-revision", "")
    if (not re.fullmatch(r"[0-9]{10}", timestamp)
            or abs(int(time.time()) - int(timestamp)) > 60
            or not re.fullmatch(r"[a-f0-9]{32}", nonce)
            or not re.fullmatch(r"[a-f0-9]{64}", supplied)):
        raise HTTPException(status_code=401, detail="ENGINEERING_HR_RENEWAL_PROOF_INVALID")
    data = _load_practice_renewal_descriptor(role, request)
    status = {"status": "READY", "origin": data["origin"]}
    actors = data.get("actors")
    actor = actors.get(role) if isinstance(actors, dict) else None
    principal = actor.get("principal_id") if isinstance(actor, dict) else None
    tenant = data.get("tenant_id")
    revision = data.get("source_revision")
    secret = data.get("renewal_secret")
    if (not isinstance(secret, str) or not re.fullmatch(r"[a-f0-9]{64}", secret)
            or tenant_header != tenant or principal_header != principal
            or revision_header != revision):
        raise HTTPException(status_code=403, detail="ENGINEERING_HR_RENEWAL_IDENTITY_DENIED")
    message = "\\n".join((
        "WILSY-HR-PRACTICE-SESSION-RENEWAL/V1",
        role, tenant, principal, revision, timestamp, nonce,
    ))
    expected = hmac.new(bytes.fromhex(secret), message.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, supplied):
        raise HTTPException(status_code=401, detail="ENGINEERING_HR_RENEWAL_PROOF_INVALID")
    with _practice_lock:
        now = int(time.time())
        for used_nonce, used_at in list(_practice_renewal_nonces.items()):
            if now - used_at > 120:
                _practice_renewal_nonces.pop(used_nonce, None)
        if nonce in _practice_renewal_nonces or len(_practice_renewal_nonces) >= 4096:
            raise HTTPException(status_code=409, detail="ENGINEERING_HR_RENEWAL_REPLAY_DENIED")
        _practice_renewal_nonces[nonce] = now
    token = _renew_practice_actor_session(role, data)
    _persist_practice_actor_token(data, role, token)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    return {"role": role, "origin": status["origin"], "token": token, "production_certified": False}


@router.post("/hr-company/stop")
def stop_hr_practice_company(
    request: Request, context: TenantAuthorizationContext = Depends(_READ),
) -> dict[str, object]:
    _admit(request, context)
    with _practice_lock:
        if _practice_process is None:
            raise HTTPException(
                status_code=409, detail="ENGINEERING_RECOVERED_COMPANY_NOT_OWNED_BY_THIS_GATEWAY",
            )
    threading.Thread(target=_close_practice, daemon=True).start()
    return {"status": "STOPPING", "production_certified": False}


# ARTIFACT: tools/eos/api/engineering_local_test_router.py
# VERSION: v1.6.0-HMAC-BOUND-PRACTICE-RENEWAL
# AUTHORITY BOUNDARY: No remote, production, nonowner, non-WILSY execution.
# TENANT POSTURE: Current real Owner is only a launcher; all suites synthetic.
# FAIL-CLOSED POSTURE: Unknown suites, host, IAM, scope or source fail.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
