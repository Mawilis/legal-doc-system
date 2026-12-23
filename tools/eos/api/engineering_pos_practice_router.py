"""Founder-operated isolated POS practice company lifecycle.

TITLE: WILSY OS Engineering POS Practice Company Router
VERSION: v1.0.0-DISPOSABLE-POS-PRACTICE
EPITOME: Starts and supervises a UUID-isolated POS practice business with independent owner and POS operator sessions, assigned shop, retail catalogue and disposable evidence database.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/engineering_pos_practice_router.py
COLLABORATION / OWNERSHIP: WILSY OS Engineering; Python EOS owns process admission and POS business APIs.
CERTIFICATION / UPDATE DATE: 2026-12-23.
CHANGELOG: v1.0.0-DISPOSABLE-POS-PRACTICE adds a Founder-IAM-gated, loopback-only synthetic POS company lifecycle; no live tenant or production certification.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Disposable UUID tenant, bounded loopback process, private descriptor and no credential logging.
TENANT BOUNDARY: Exact synthetic tenant only; authenticated live tenant POS data is not reused.
AUTHORITY: Existing local Founder IAM admission; synthetic POS actor session only.
AUTHORITY BOUNDARY: Local Engineering practice lifecycle only; no production, partner or payment execution authority.
FINANCIAL AUTHORITY: No payment execution or settlement; Kennel EOS remains exclusive.
"""
from __future__ import annotations

import atexit
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import threading
import time
from urllib.parse import urlsplit
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.api.engineering_local_test_router import _PLATFORM_READ, _admit
from tools.eos.engineering.engineering_acceptance import _source_revision

router = APIRouter(prefix="/engineering/local-tests/pos-company", tags=["Engineering POS Practice"])
_ROOT = Path(__file__).resolve().parents[3]
_lock = threading.RLock()
_process: subprocess.Popen | None = None
_descriptor: Path | None = None
_logfile: Path | None = None
_started_at = 0.0
_revision = ""
_stopping = False
_TTL_SECONDS = 4 * 60 * 60
_START_TIMEOUT_SECONDS = 300


def _status() -> tuple[dict[str, object], dict[str, object] | None]:
    with _lock:
        process, descriptor, started, revision, stopping, logfile = (
            _process, _descriptor, _started_at, _revision, _stopping, _logfile,
        )
    if stopping:
        return {"status": "STOPPING", "production_certified": False}, None
    if process is None:
        return {"status": "STOPPED", "production_certified": False}, None
    if process.poll() is not None:
        return {"status": "FAILED", "failure_code": "POS_PRACTICE_RUNTIME_EXITED",
                "exit_code": process.returncode, "production_certified": False}, None
    if time.monotonic() - started > _TTL_SECONDS:
        threading.Thread(target=_stop, args=(process,), daemon=True).start()
        return {"status": "EXPIRING", "production_certified": False}, None
    if descriptor is None or not descriptor.is_file():
        if time.monotonic() - started > _START_TIMEOUT_SECONDS:
            threading.Thread(target=_stop, args=(process,), daemon=True).start()
            return {"status": "FAILED", "failure_code": "POS_PRACTICE_START_TIMEOUT",
                    "production_certified": False}, None
        return {"status": "STARTING", "production_certified": False}, None
    current, clean = _source_revision()
    if current == "UNVERIFIED":
        return {"status": "SOURCE_UNVERIFIED", "can_stop": True, "production_certified": False}, None
    if current != revision or not clean:
        threading.Thread(target=_stop, args=(process,), daemon=True).start()
        return {"status": "SOURCE_CHANGED", "production_certified": False}, None
    try:
        data = json.loads(descriptor.read_text(encoding="utf-8"))
        origin = urlsplit(str(data.get("origin", "")))
        actor = data.get("actors", {}).get("pos_operator")
        owner_actor = data.get("actors", {}).get("tenant_owner")
        if (
            data.get("schema") != "WILSY-ENGINEERING-ISOLATED-POS-PRACTICE/V1"
            or data.get("scope") != "DISPOSABLE_POS_BUSINESS_ONLY"
            or data.get("production_certified") is not False
            or data.get("source_revision") != revision
            or origin.scheme != "http" or origin.hostname != "127.0.0.1"
            or not origin.port or origin.username or origin.password or origin.path
            or origin.query or origin.fragment
            or not str(data.get("tenant_id", "")).startswith("browser-tenant-")
            or not isinstance(actor, dict)
            or len(str(actor.get("access_token", ""))) < 50
            or not actor.get("principal_id")
            or actor.get("business_role") != "tenant_pos_operator"
            or not isinstance(owner_actor, dict)
            or len(str(owner_actor.get("access_token", ""))) < 50
            or not owner_actor.get("principal_id")
            or owner_actor.get("business_role") != "tenant_owner"
        ):
            raise ValueError("POS_PRACTICE_DESCRIPTOR_UNTRUSTED")
    except (OSError, ValueError, TypeError, AttributeError):
        return {"status": "FAILED", "failure_code": "POS_PRACTICE_SESSION_UNVERIFIED",
                "can_stop": True, "production_certified": False}, None
    with _lock:
        if _process is not process or _stopping or process.poll() is not None:
            return {"status": "STOPPING" if _stopping else "STOPPED",
                    "production_certified": False}, None
    return {
        "status": "READY", "origin": data["origin"], "scope": data["scope"],
        "tenant_id": data["tenant_id"], "source_revision": revision,
        "roles": ["tenant_owner", "pos_operator"], "location_id": "browser-cert-store-01",
        "production_certified": False,
    }, data


def _stop(expected: subprocess.Popen | None = None) -> None:
    global _process, _descriptor, _logfile, _stopping
    with _lock:
        process = _process
        if expected is not None and process is not expected:
            return
        if process is None or _stopping:
            return
        _stopping = True
        descriptor = _descriptor
        logfile = _logfile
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
        with _lock:
            if _process is process and process.poll() is not None:
                _process = None
                _descriptor = None
                _logfile = None
                if descriptor:
                    descriptor.unlink(missing_ok=True)
                if logfile:
                    logfile.unlink(missing_ok=True)
    finally:
        with _lock:
            _stopping = False


atexit.register(_stop)


@router.get("")
def read_pos_practice_company(
    request: Request, context: TenantAuthorizationContext = Depends(_PLATFORM_READ),
) -> dict[str, object]:
    _admit(request, context)
    status, _ = _status()
    return status


@router.post("")
def start_pos_practice_company(
    request: Request, context: TenantAuthorizationContext = Depends(_PLATFORM_READ),
) -> dict[str, object]:
    global _process, _descriptor, _logfile, _started_at, _revision
    _admit(request, context)
    with _lock:
        if _stopping:
            raise HTTPException(status_code=409, detail="ENGINEERING_POS_PRACTICE_STOPPING")
        if _process is not None and _process.poll() is None:
            status, _ = _status()
            return status
        if _process is not None:
            if _descriptor:
                _descriptor.unlink(missing_ok=True)
            if _logfile:
                _logfile.unlink(missing_ok=True)
            _process = None
            _descriptor = None
            _logfile = None
        revision, clean = _source_revision()
        if revision == "UNVERIFIED":
            raise HTTPException(status_code=503, detail="ENGINEERING_SOURCE_REVISION_UNVERIFIED")
        if not clean:
            raise HTTPException(status_code=409, detail="ENGINEERING_TRACKED_SOURCE_NOT_CLEAN")
        fd, descriptor_name = tempfile.mkstemp(prefix="wilsy-pos-practice-", suffix=".json")
        os.close(fd)
        Path(descriptor_name).unlink()
        log_fd, log_name = tempfile.mkstemp(prefix="wilsy-pos-practice-", suffix=".log")
        safe_env = {
            key: os.environ[key]
            for key in ("PATH", "HOME", "VIRTUAL_ENV", "TMPDIR", "LANG")
            if os.environ.get(key)
        }
        safe_env.update(
            ENV="test", WILSY_ENV="test", WILSY_ENGINEERING_TEST_MODE="isolated",
            AWS_EC2_METADATA_DISABLED="true", AWS_SHARED_CREDENTIALS_FILE=os.devnull,
            AWS_CONFIG_FILE=os.devnull, WILSY_ENGINEERING_MANAGED_POS="1",
            WILSY_ENGINEERING_POS_PRACTICE_STATE_FILE=descriptor_name,
            WILSY_ENGINEERING_SOURCE_REVISION=revision, WILSY_ENGINEERING_PYTHON=sys.executable,
            PYTHONPATH=str(_ROOT),
        )
        try:
            with os.fdopen(log_fd, "w", encoding="utf-8") as logfile:
                process = subprocess.Popen(
                    ["bash", str(_ROOT / "tools/eos/engineering/run_isolated_pos_practice.sh"), "--managed"],
                    cwd=str(_ROOT), env=safe_env, stdin=subprocess.PIPE,
                    stdout=logfile, stderr=subprocess.STDOUT, text=True, start_new_session=True,
                )
        except OSError as error:
            Path(log_name).unlink(missing_ok=True)
            raise HTTPException(status_code=503, detail="ENGINEERING_POS_PRACTICE_START_FAILED") from error
        _process, _descriptor, _logfile = process, Path(descriptor_name), Path(log_name)
        _started_at, _revision = time.monotonic(), revision
    return {"status": "STARTING", "production_certified": False}


@router.get("/session/{role}")
def read_pos_practice_session(
    role: str, request: Request, response: Response,
    context: TenantAuthorizationContext = Depends(_PLATFORM_READ),
) -> dict[str, object]:
    _admit(request, context)
    if role not in {"tenant_owner", "pos_operator"}:
        raise HTTPException(status_code=404, detail="ENGINEERING_POS_PRACTICE_ROLE_UNKNOWN")
    status, data = _status()
    if status.get("status") != "READY" or data is None:
        raise HTTPException(status_code=409, detail="ENGINEERING_POS_PRACTICE_NOT_READY")
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    return {"role": role, "origin": status["origin"],
            "token": data["actors"][role]["access_token"],
            "tenant_id": data["tenant_id"], "production_certified": False}


@router.post("/stop")
def stop_pos_practice_company(
    request: Request, context: TenantAuthorizationContext = Depends(_PLATFORM_READ),
) -> dict[str, object]:
    _admit(request, context)
    with _lock:
        process = _process
        if process is None:
            return {"status": "STOPPED", "production_certified": False}
        threading.Thread(target=_stop, args=(process,), daemon=True).start()
    return {"status": "STOPPING", "production_certified": False}


# ARTIFACT: tools/eos/api/engineering_pos_practice_router.py
# VERSION: v1.0.0-DISPOSABLE-POS-PRACTICE
# AUTHORITY BOUNDARY: Local Founder-IAM-gated practice lifecycle only; synthetic POS actor sessions.
# TENANT POSTURE: Disposable UUID-scoped POS practice company; authenticated live-tenant data is excluded.
# FAIL-CLOSED POSTURE: Loopback-only process, exact source revision, bounded startup and verified actor session are required before READY.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively; no payment execution, refund execution or settlement.
# END OF WILSY OS SOVEREIGN ARTIFACT
