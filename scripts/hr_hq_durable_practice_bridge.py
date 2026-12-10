"""
TITLE: WILSY HQ Durable HR Practice Local Bridge
VERSION: v1.4.0-CHILD-DATABASE-SESSION-RENEWAL
CHANGELOG: v1.4.0-CHILD-DATABASE-SESSION-RENEWAL delegates to the exact isolated EOS child process and its own Mongo/JWT environment after canonical Founder Owner revalidation; descriptor bearer is updated atomically and GET remains read-only.
CHANGELOG: v1.3.0-CANONICAL-SESSION-RENEWAL delegates role handoff to the canonical EOS explicit POST renewal command instead of returning the stale descriptor bearer; Founder reauthentication and the existing company remain separate.
AUTHORITY: Existing canonical local EOS Founder authorization; operator-owned isolated launcher.
EPITOME: Start and select a separate durable HR company inside the existing HQ
         without restarting the Founder gateway or touching the legacy company.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr_hq_durable_practice_bridge.py
COLLABORATION / OWNERSHIP: Founder Engineering console and canonical managed HR runner.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.2.0-OWNER-REAUTH-READBACK preserves canonical authentication expiry separately from IAM denial and temporary gateway outage; status and session reads never start or stop an existing company.
HISTORICAL CHANGELOG: v1.1.0-SCREENING-READY-HQ-COMPANY requests the synthetic governed Screening entry on each new durable company and requires exact verified stage, revision, applicant identity and application evidence before admitting its iframe.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No secrets in the public discovery manifest, no token logging, no redirect or proxy forwarding.
TENANT BOUNDARY: Canonical local Founder authorization and one new UUID synthetic practice company.
AUTHORITY BOUNDARY: Existing EOS revalidates Owner IAM; no new identity or business authority.
FINANCIAL AUTHORITY BOUNDARY: None.
FAIL-CLOSED POSTURE: Missing canonical authorization, manifest nonce, source revision, descriptor or role denies the operation.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request as URLRequest, build_opener
from urllib.request import urlopen

import uvicorn
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware

ORIGIN = "http://localhost:5173"
CANONICAL = "http://127.0.0.1:9095/api/engineering/local-tests/hr"
PREFIX = "/api/engineering/local-tests/durable-hr-company"
SCHEMA = "WILSY-HQ-DURABLE-HR-BRIDGE/V1"
ROLES = ("hr_manager", "hr_director")
ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "wilsy-hq-durable-hr-bridge.json"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def reject(code: str, status: int = 503):
    raise HTTPException(status_code=status, detail=code)


def canonical_owner(request: Request) -> None:
    """Delegate every protected bridge request to the unchanged Owner/IAM guard."""
    if request.client is None or request.client.host != "127.0.0.1":
        reject("HQ_BRIDGE_LOOPBACK_REQUIRED", 403)
    if request.headers.get("origin") != ORIGIN or request.headers.get("x-forwarded-for"):
        reject("HQ_BRIDGE_ORIGIN_DENIED", 403)
    token = request.headers.get("authorization", "")
    tenant = request.headers.get("x-tenant-id", "")
    if not re.fullmatch(r"Bearer [A-Za-z0-9._~-]{50,8192}", token) or not re.fullmatch(r"[A-Za-z0-9._:-]{1,200}", tenant):
        reject("HQ_BRIDGE_CANONICAL_AUTH_REQUIRED", 401)
    probe = URLRequest(CANONICAL, headers={
        "Authorization": token, "X-Tenant-ID": tenant,
        "Origin": ORIGIN, "Accept": "application/json", "Content-Type": "application/json",
    })
    try:
        with build_opener(ProxyHandler({}), NoRedirect()).open(probe, timeout=8) as result:
            raw = result.read(32769)
            if len(raw) > 32768:
                reject("HQ_BRIDGE_AUTH_RESPONSE_UNVERIFIED")
            data = json.loads(raw)
            if (result.status != 200 or not isinstance(data, dict)
                    or data.get("production_certified") is not False
                    or not isinstance(data.get("catalog"), list)
                    or not isinstance(data.get("job"), dict)):
                reject("HQ_BRIDGE_AUTH_RESPONSE_UNVERIFIED")
    except HTTPError as error:
        if error.code == 401:
            reject("HQ_BRIDGE_CANONICAL_SESSION_REQUIRED", 401)
        if error.code == 403:
            reject("HQ_BRIDGE_CANONICAL_OWNER_DENIED", 403)
        reject("HQ_BRIDGE_CANONICAL_AUTH_UNAVAILABLE", 503)
    except (URLError, OSError, ValueError):
        reject("HQ_BRIDGE_CANONICAL_AUTH_UNAVAILABLE")


def renew_child_practice_session(descriptor_path: Path, descriptor: dict, role: str) -> str:
    """Issue a standard session inside the exact isolated child EOS environment."""
    if role not in ROLES:
        reject("HQ_BRIDGE_ROLE_UNKNOWN", 404)
    tenant = descriptor.get("tenant_id", "")
    revision = descriptor.get("source_revision", "")
    actor = descriptor.get("actors", {}).get(role, {})
    principal = actor.get("principal_id", "") if isinstance(actor, dict) else ""
    if (not re.fullmatch(r"browser-tenant-[a-f0-9]{32}", str(tenant))
            or not re.fullmatch(r"[a-f0-9]{40}", str(revision))
            or not isinstance(principal, str) or not principal):
        reject("HQ_BRIDGE_SESSION_CUSTODY_UNVERIFIED")
    try:
        import psutil
    except ImportError:
        reject("HQ_BRIDGE_SESSION_RUNTIME_UNAVAILABLE", 503)

    matches = []
    for process in psutil.process_iter():
        try:
            argv = process.cmdline()
            environment = process.environ()
            if environment.get("WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE") != str(descriptor_path):
                continue
            if ("tools.eos.api.server:app" not in argv or "uvicorn" not in argv
                    or environment.get("WILSY_ENGINEERING_MANAGED_HR") != "1"
                    or environment.get("WILSY_ENGINEERING_TEST_MODE") != "isolated"
                    or environment.get("WILSY_ENV") != "test"
                    or environment.get("ENV") not in {"development", "test"}
                    or environment.get("WILSY_ENGINEERING_SOURCE_REVISION") != revision
                    or not environment.get("WILSY_JWT_SECRET")
                    or environment.get("AWS_EC2_METADATA_DISABLED", "").lower() != "true"
                    or environment.get("AWS_SHARED_CREDENTIALS_FILE") != os.devnull
                    or environment.get("AWS_CONFIG_FILE") != os.devnull
                    or any(environment.get(key) for key in (
                        "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN",
                        "AWS_PROFILE", "AWS_WEB_IDENTITY_TOKEN_FILE", "AWS_ROLE_ARN",
                        "AWS_CONTAINER_CREDENTIALS_RELATIVE_URI", "AWS_CONTAINER_CREDENTIALS_FULL_URI",
                    ))):
                continue
            mongo = urlsplit(environment.get("MONGODB_URI", ""))
            if (mongo.scheme != "mongodb" or mongo.hostname != "127.0.0.1"
                    or not mongo.port or not 1024 <= mongo.port <= 65535
                    or not re.fullmatch(r"/wilsy_l8_8m_r3_engineering_[a-f0-9]{20}", mongo.path)
                    or mongo.username or mongo.password):
                continue
            matches.append((process, environment))
        except (psutil.NoSuchProcess, psutil.AccessDenied, OSError, ValueError, TypeError):
            continue
    if len(matches) != 1:
        reject("HQ_BRIDGE_SESSION_RUNTIME_UNVERIFIED", 503)

    process, environment = matches[0]
    helper = ROOT / "tools/eos/engineering/hr_practice_session_renewal.py"
    if not helper.is_file():
        reject("HQ_BRIDGE_SESSION_RENEWAL_SOURCE_UNAVAILABLE", 503)
    try:
        result = subprocess.run(
            [process.exe(), str(helper), role, tenant, principal, str(descriptor_path)],
            cwd=str(ROOT), env=environment, stdin=subprocess.DEVNULL,
            capture_output=True, text=True, timeout=25, check=False,
        )
    except (OSError, subprocess.TimeoutExpired, psutil.NoSuchProcess, psutil.AccessDenied):
        reject("HQ_BRIDGE_SESSION_RENEWAL_UNAVAILABLE", 503)
    if result.returncode != 0:
        reject("HQ_BRIDGE_SESSION_RENEWAL_UNAVAILABLE", 503)
    try:
        issued = json.loads(result.stdout)
    except (ValueError, TypeError):
        reject("HQ_BRIDGE_SESSION_RESPONSE_UNVERIFIED", 503)
    token = issued.get("token") if isinstance(issued, dict) else None
    if (issued.get("role") != role or issued.get("tenant_id") != tenant
            or issued.get("principal_id") != principal
            or not isinstance(token, str)
            or not re.fullmatch(r"[A-Za-z0-9._~-]{50,8192}", token)):
        reject("HQ_BRIDGE_SESSION_RESPONSE_UNVERIFIED", 503)
    return token


def persist_descriptor_session(path: Path, original: dict, role: str, token: str) -> None:
    """CAS-update only the exact private descriptor after child Mongo commit."""
    try:
        current = read_descriptor(path, original["source_revision"])
    except (OSError, ValueError, TypeError, KeyError, HTTPException):
        reject("HQ_BRIDGE_DESCRIPTOR_UPDATE_UNAVAILABLE", 503)
    actor = original["actors"][role]
    if (current.get("tenant_id") != original.get("tenant_id")
            or current.get("source_revision") != original.get("source_revision")
            or current.get("actors", {}).get(role, {}).get("principal_id") != actor.get("principal_id")
            or current.get("actors", {}).get(role, {}).get("access_token") != actor.get("access_token")):
        reject("HQ_BRIDGE_DESCRIPTOR_CHANGED", 409)
    current["actors"][role]["access_token"] = token
    fd, temporary = tempfile.mkstemp(prefix="wilsy-hr-practice-renew-", dir=str(path.parent))
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf8") as output:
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
        reject("HQ_BRIDGE_DESCRIPTOR_UPDATE_FAILED", 503)


def read_descriptor(path: Path, revision: str) -> dict:
    """Read exclusively this controller's private, source-pinned descriptor."""
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                or stat.S_IMODE(info.st_mode) != 0o600 or info.st_size > 8192):
            reject("HQ_BRIDGE_DESCRIPTOR_CUSTODY_DENIED")
        data = json.load(stream)
    origin = data.get("origin", "")
    actors = data.get("actors")
    if (data.get("schema") != "WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1"
            or data.get("scope") != "DISPOSABLE_HR_BUSINESS_ONLY"
            or data.get("source_revision") != revision
            or data.get("protected_identity_route_verified") is not True
            or data.get("production_certified") is not False
            or not isinstance(origin, str)
            or not re.fullmatch(r"http://127\.0\.0\.1:[1-9]\d{3,4}", origin)
            or not 1024 <= int(origin.rsplit(":", 1)[1]) <= 65535
            or not re.fullmatch(r"browser-tenant-[a-f0-9]{32}", str(data.get("tenant_id", "")))
            or not isinstance(actors, dict) or set(actors) != set(ROLES)
            or any(not isinstance(actors[role], dict)
                   or not isinstance(actors[role].get("access_token"), str)
                   or len(actors[role]["access_token"]) < 50
                   or not actors[role].get("principal_id") for role in ROLES)
            or actors[ROLES[0]]["principal_id"] == actors[ROLES[1]]["principal_id"]):
        reject("HQ_BRIDGE_DESCRIPTOR_UNVERIFIED")
    screening = data.get("screening_entry")
    if (not isinstance(screening, dict)
            or not re.fullmatch(r"CND-[A-F0-9]{32}", str(screening.get("candidate_id", "")))
            or not re.fullmatch(r"REQ-[A-F0-9]{24}", str(screening.get("requisition_id", "")))
            or screening.get("stage") != "SCREENING" or screening.get("revision") != 2
            or screening.get("application_evidence_verified") is not True
            or screening.get("protected_identity_verified") is not True
            or screening.get("screening_decision_recorded") is not False):
        reject("HQ_BRIDGE_SCREENING_ENTRY_UNVERIFIED")
    return data


def _existing_child_eos_is_live(descriptor_path: Path, descriptor: dict) -> bool:
    """Require one exact live child EOS and browser-runner process before reattaching."""
    try:
        import psutil
    except ImportError:
        return False
    revision = descriptor.get("source_revision", "")
    eos_matches = []
    vite_matches = []
    for process in psutil.process_iter():
        try:
            argv = process.cmdline()
            environment = process.environ()
            if environment.get("WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE") != str(descriptor_path):
                continue
            if (environment.get("WILSY_ENGINEERING_MANAGED_HR") != "1"
                    or environment.get("WILSY_ENGINEERING_TEST_MODE") != "isolated"
                    or environment.get("WILSY_ENV") != "test"
                    or environment.get("ENV") not in {"development", "test"}
                    or environment.get("WILSY_ENGINEERING_SOURCE_REVISION") != revision
                    or environment.get("AWS_EC2_METADATA_DISABLED", "").lower() != "true"
                    or environment.get("AWS_SHARED_CREDENTIALS_FILE") != os.devnull
                    or environment.get("AWS_CONFIG_FILE") != os.devnull
                    or any(environment.get(key) for key in (
                        "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN",
                        "AWS_PROFILE", "AWS_WEB_IDENTITY_TOKEN_FILE", "AWS_ROLE_ARN",
                        "AWS_CONTAINER_CREDENTIALS_RELATIVE_URI", "AWS_CONTAINER_CREDENTIALS_FULL_URI",
                    ))):
                continue
            if ("tools.eos.api.server:app" in argv and "uvicorn" in argv
                    and bool(environment.get("WILSY_JWT_SECRET"))):
                mongo = urlsplit(environment.get("MONGODB_URI", ""))
                if (mongo.scheme == "mongodb" and mongo.hostname == "127.0.0.1"
                        and mongo.port and 1024 <= mongo.port <= 65535
                        and re.fullmatch(r"/wilsy_l8_8m_r3_engineering_[a-f0-9]{20}", mongo.path)
                        and not mongo.username and not mongo.password):
                    eos_matches.append(process)
            if any(str(arg).endswith("tests/e2e/run-browser-cert.mjs") for arg in argv):
                vite_matches.append(process)
        except (psutil.NoSuchProcess, psutil.AccessDenied, OSError, ValueError, TypeError):
            continue
    if len(eos_matches) != 1 or len(vite_matches) != 1:
        return False
    try:
        with urlopen(descriptor.get("origin", ""), timeout=3) as response:
            return response.status == 200
    except (HTTPError, URLError, OSError, ValueError):
        return False

def _recoverable_practice_descriptor() -> tuple[Path, dict] | None:
    """Find one owner-only descriptor whose exact child EOS and Vite remain live."""
    candidates = []
    for path in Path(tempfile.gettempdir()).glob("wilsy-hr-practice-*.json"):
        try:
            if path.is_symlink() or not path.is_file():
                continue
            info = path.stat()
            if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o600 or info.st_size > 8192:
                continue
            raw = json.loads(path.read_text(encoding="utf-8"))
            revision = raw.get("source_revision") if isinstance(raw, dict) else None
            if not isinstance(revision, str) or not re.fullmatch(r"[a-f0-9]{40}", revision):
                continue
            data = read_descriptor(path, revision)
            if _existing_child_eos_is_live(path, data):
                candidates.append((path, data))
        except (OSError, ValueError, TypeError, KeyError, HTTPException):
            continue
    if len(candidates) > 1:
        reject("HQ_BRIDGE_MULTIPLE_PRACTICE_COMPANIES_UNVERIFIED", 503)
    return candidates[0] if candidates else None


class Practice:
    def __init__(self, revision: str):
        self.revision = revision
        self.lock = threading.RLock()
        self.process = None
        self.descriptor = None
        self.log = None
        self.stopping = False

    def state(self):
        with self.lock:
            result = {"production_certified": False, "source_revision": self.revision}
            if self.stopping:
                return {**result, "status": "STOPPING"}, None
            if self.process is None:
                try:
                    recovered = _recoverable_practice_descriptor()
                except HTTPException:
                    return {**result, "status": "SOURCE_UNVERIFIED"}, None
                if recovered is None:
                    return {**result, "status": "STOPPED"}, None
                self.descriptor, data = recovered
                result["source_revision"] = data["source_revision"]
                result["reconnected"] = True
                return {**result, "status": "READY", "origin": data["origin"],
                        "roles": list(ROLES), "protected_identity_route_verified": True,
                        "screening_entry": data["screening_entry"]}, data
            if self.process.poll() is not None:
                return {**result, "status": "FAILED"}, None
            if self.descriptor is None or not self.descriptor.is_file():
                return {**result, "status": "STARTING"}, None
            try:
                data = read_descriptor(self.descriptor, self.revision)
            except (OSError, ValueError, TypeError, KeyError, HTTPException):
                return {**result, "status": "FAILED"}, None
            return {**result, "status": "READY", "origin": data["origin"],
                    "roles": list(ROLES), "protected_identity_route_verified": True,
                    "screening_entry": data["screening_entry"]}, data

    def renew_session(self, role: str, descriptor: dict) -> str:
        with self.lock:
            status, current = self.state()
            if status.get("status") != "READY" or current is None or self.descriptor is None:
                reject("HQ_BRIDGE_COMPANY_NOT_READY", 409)
            token = renew_child_practice_session(self.descriptor, current, role)
            persist_descriptor_session(self.descriptor, current, role, token)
            return token

    def start(self):
        with self.lock:
            if self.stopping or (self.process is not None and self.process.poll() is None):
                reject("HQ_BRIDGE_COMPANY_ALREADY_RUNNING", 409)
            existing, _ = self.state()
            if existing.get("status") != "STOPPED" or any(
                Path(tempfile.gettempdir()).glob("wilsy-hr-practice-*.json")
            ):
                reject("HQ_BRIDGE_COMPANY_RECOVERY_REQUIRED", 409)
            if subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                                       text=True, timeout=5).strip() != self.revision:
                reject("HQ_BRIDGE_SOURCE_REVISION_CHANGED")
            fd, name = tempfile.mkstemp(prefix="wilsy-hr-practice-", suffix=".json")
            os.close(fd)
            self.descriptor = Path(name)
            self.descriptor.unlink()
            log_fd, log_name = tempfile.mkstemp(prefix="wilsy-durable-hr-practice-", suffix=".log")
            self.log = Path(log_name)
            environment = {k: os.environ[k] for k in ("HOME", "PATH", "TMPDIR", "LANG", "USER")
                           if os.environ.get(k)}
            environment.update(
                ENV="test", WILSY_ENV="test", WILSY_ENGINEERING_TEST_MODE="isolated",
                AWS_EC2_METADATA_DISABLED="true", AWS_SHARED_CREDENTIALS_FILE=os.devnull,
                AWS_CONFIG_FILE=os.devnull, WILSY_ENGINEERING_MANAGED_HR="1",
                WILSY_ENGINEERING_PYTHON=sys.executable,
                WILSY_ENGINEERING_SOURCE_REVISION=self.revision,
                WILSY_ENGINEERING_PREPARE_SCREENING="1",
                WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE=str(self.descriptor),
                PYTHONPATH=str(ROOT),
            )
            try:
                with os.fdopen(log_fd, "w", encoding="utf8") as output:
                    self.process = subprocess.Popen(
                        ["bash", str(ROOT / "tools/eos/engineering/run_isolated_browser_verification.sh"), "--managed"],
                        cwd=ROOT, env=environment, stdin=subprocess.PIPE, stdout=output,
                        stderr=subprocess.STDOUT, text=True, start_new_session=True,
                    )
            except OSError:
                reject("HQ_BRIDGE_COMPANY_START_FAILED")
            return {"status": "STARTING", "production_certified": False}

    def stop(self):
        with self.lock:
            if self.stopping or self.process is None or self.process.poll() is not None:
                reject("HQ_BRIDGE_NO_OWNED_COMPANY", 409)
            self.stopping = True
            proc = self.process
        def close():
            try:
                if proc.stdin:
                    proc.stdin.write("\n")
                    proc.stdin.flush()
                proc.wait(timeout=90)
            except (BrokenPipeError, OSError, subprocess.TimeoutExpired):
                # Never kill another process or remove an uncertain database.
                pass
            finally:
                with self.lock:
                    if proc.poll() is not None:
                        if self.descriptor:
                            self.descriptor.unlink(missing_ok=True)
                        self.process = None
                    self.stopping = False
        threading.Thread(target=close, daemon=True).start()
        return {"status": "STOPPING", "production_certified": False}


def build_app(practice: Practice, nonce: str) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(CORSMiddleware, allow_origins=[ORIGIN], allow_methods=["GET", "POST"],
                       allow_headers=["*"], allow_credentials=False)
    @app.middleware("http")
    async def no_cache(request, call_next):
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        return response

    def admit(request):
        if request.headers.get("x-wilsy-hq-bridge") != nonce:
            reject("HQ_BRIDGE_INSTANCE_MISMATCH", 403)
        canonical_owner(request)

    @app.get("/probe")
    def probe(request: Request):
        if (request.client is None or request.client.host != "127.0.0.1"
                or request.headers.get("origin") != ORIGIN
                or request.headers.get("x-wilsy-hq-bridge") != nonce):
            reject("HQ_BRIDGE_INSTANCE_MISMATCH", 403)
        return {"schema": SCHEMA, "nonce": nonce, "production_certified": False}

    @app.get(PREFIX)
    def status(request: Request):
        admit(request)
        return practice.state()[0]

    @app.post(PREFIX)
    def start(request: Request):
        admit(request)
        return practice.start()

    @app.get(PREFIX + "/session/{role}")
    def session(role: str, request: Request, response: Response):
        admit(request)
        if role not in ROLES:
            reject("HQ_BRIDGE_ROLE_UNKNOWN", 404)
        status, data = practice.state()
        if status["status"] != "READY" or data is None:
            reject("HQ_BRIDGE_COMPANY_NOT_READY", 409)
        response.headers["Cache-Control"] = "no-store"
        return {"role": role, "origin": status["origin"],
                "token": data["actors"][role]["access_token"],
                "production_certified": False}

    @app.post(PREFIX + "/session/{role}/renew")
    def renew_session(role: str, request: Request, response: Response):
        admit(request)
        if role not in ROLES:
            reject("HQ_BRIDGE_ROLE_UNKNOWN", 404)
        status, data = practice.state()
        if status["status"] != "READY" or data is None:
            reject("HQ_BRIDGE_COMPANY_NOT_READY", 409)
        # State-changing session rotation is an explicit Owner-authorized POST.
        token = practice.renew_session(role, data)
        response.headers["Cache-Control"] = "no-store"
        return {"role": role, "origin": status["origin"], "token": token,
                "production_certified": False}

    @app.post(PREFIX + "/stop")
    def stop(request: Request):
        admit(request)
        return practice.stop()
    return app


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--hq-root", required=True, type=Path)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    hq = args.hq_root.resolve(strict=True)
    if (hq == ROOT or not re.fullmatch(r"[a-f0-9]{40}", args.revision)
            or subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                                       text=True).strip() != args.revision
            or not (hq / "client/src/components/engineering/FounderHrEngineeringTests.jsx").is_file()):
        raise SystemExit("HQ_BRIDGE_SOURCE_SCOPE_DENIED")
    manifest = hq / "client/public" / MANIFEST
    nonce = secrets.token_hex(32)
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("127.0.0.1", 0))
    sock.listen(128)
    origin = "http://127.0.0.1:" + str(sock.getsockname()[1])
    payload = {"schema": SCHEMA, "origin": origin, "hq_origin": ORIGIN, "nonce": nonce}
    practice = Practice(args.revision)
    fd = os.open(manifest, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf8") as output:
            json.dump(payload, output)
            output.flush()
            os.fsync(output.fileno())
        print("WILSY_HQ_DURABLE_BRIDGE_READY; ORIGINAL_COMPANY_UNTOUCHED", flush=True)
        uvicorn.Server(uvicorn.Config(build_app(practice, nonce), access_log=False, log_level="warning")).run(sockets=[sock])
    finally:
        try:
            if json.loads(manifest.read_text()) == payload:
                manifest.unlink()
        except (OSError, ValueError):
            pass
        sock.close()


if __name__ == "__main__":
    main()

# ARTIFACT: scripts/hr_hq_durable_practice_bridge.py
# VERSION: v1.4.0-CHILD-DATABASE-SESSION-RENEWAL
# AUTHORITY BOUNDARY: Canonical local Owner check on every protected action.
# TENANT POSTURE: Only a new owned synthetic company.
# FAIL-CLOSED POSTURE: Missing source, identity, nonce or scope denies readiness.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
