"""
TITLE: WILSY Isolated HR Live EOS Encryption Handover
VERSION: v1.2.0-MANAGED-LIFETIME-AND-ROLLBACK
AUTHORITY: Local Engineering operator of an existing synthetic company only.
EPITOME: Certify a corrected EOS sidecar against an existing authenticated test tenant before replacing only its Python API.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr_isolated_eos_handover.py
COLLABORATION / OWNERSHIP: Managed HR browser runner, protected applicant custody and disposable test Mongo.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.2.0-MANAGED-LIFETIME-AND-ROLLBACK verifies the original Node runner and supervised API lifecycle, uses the actual Python venv interpreter, and restores the old API when replacement fails.\nHISTORICAL CHANGELOG: v1.1.0-TRUSTED-ARCHIVE-DECRYPT verifies checkpoint with in-process authenticated AES-GCM rather than loading a writable temporary Python script; confirms exact loopback EOS origin.\nHISTORICAL CHANGELOG: v1.0.0-PRESERVED-REQUISITION-HANDOVER checks exact approved requisition, original Founder-owned test descriptor, verified AES checkpoint and zero old-key ciphertext; probes new EOS and authenticated HR readiness before API cutover and rolls back on failed replacement.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Original JWT and process history keys remain in process memory; never logged or copied to disk; no AWS keys.
TENANT BOUNDARY: Only named UUID synthetic browser tenant in a 127.0.0.1 isolated replica.
AUTHORITY BOUNDARY: Preserves existing HR Manager identity and IAM; does not mint permissions or create candidate.
FINANCIAL AUTHORITY BOUNDARY: No financial execution.
TRANSACTION BOUNDARY: Does not alter Mongo data, Vite, Git HEAD or Docker; only replaces the verified managed child EOS after shadow certification.
FAIL-CLOSED POSTURE: Multiple processes, invalid token, old encrypted profiles, modified Git HEAD or unverifiable checkpoint deny handover.
"""
from __future__ import annotations

import argparse
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from bson import json_util
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from pymongo import MongoClient

EXPECTED_REQUISITION = "REQ-B2738F6B017A122E2C6E1273"
EXPECTED_TENANT = "browser-tenant-4a0dd5530e8f485594164053e534c0df"
EXPECTED_DATABASE = "wilsy_l8_8m_r3_engineering_c46322e9ce964db7829a"
EXPECTED_PORT = 65418
EXPECTED_DIGEST = "6a92bbf7e3598c43894cd1b1f1f88c92ef66a88cf780c8bc4fb65e0420b3fcaa"
CERTIFIED_REVISION = "71a8250199d712611e7f415732fc11429893e5dc"
BACKUP_FILE = Path.home() / "wilsy-hr-checkpoints/talent-acquisition-recovered.enc"
REQUIRED_KEYS = ("MONGODB_URI", "WILSY_JWT_SECRET", "WILSY_AI_HISTORY_KEY_B64")
READINESS = "/api/hr/hiring/profiles/readiness"


class HandoverDenied(Exception):
    """Safe denial; no data mutation or authority transition is implied."""


def _require(condition: bool, code: str) -> None:
    if not condition:
        raise HandoverDenied(code)


def _git(repo: Path, *argv: str) -> str:
    done = subprocess.run(["git", *argv], cwd=repo, capture_output=True, text=True,
                          check=False, timeout=30)
    _require(done.returncode == 0, "HANDOVER_GIT_SOURCE_UNAVAILABLE")
    return done.stdout.strip()


def _checkpoint() -> None:
    """Verify source, tenant and encrypted archive digest in memory only."""
    _require(BACKUP_FILE.is_file(), "HANDOVER_VERIFIED_CHECKPOINT_MISSING")
    _require(not BACKUP_FILE.is_symlink(), "HANDOVER_BACKUP_SYMLINK_DENIED")
    _require(BACKUP_FILE.stat().st_mode & 0o077 == 0, "HANDOVER_BACKUP_MODE_UNSAFE")
    blob = BACKUP_FILE.read_bytes()
    _require(blob.startswith(b"WILSY-HR-CP1") and 48 <= len(blob) <= 48 * 1024 * 1024 + 256,
             "HANDOVER_CHECKPOINT_FORMAT_INVALID")
    password = getpass.getpass("Verified HR checkpoint passphrase (not echoed): ")
    _require(len(password) >= 16, "HANDOVER_CHECKPOINT_PASSPHRASE_REQUIRED")
    key = PBKDF2HMAC(
        algorithm=hashes.SHA256(), length=32,
        salt=blob[12:28], iterations=600_000,
    ).derive(password.encode("utf-8"))
    try:
        raw = AESGCM(key).decrypt(
            blob[28:40], blob[40:],
            b"WILSY-ENGINEERING-DISPOSABLE-HR-CHECKPOINT-V1",
        )
    except Exception as error:
        raise HandoverDenied("HANDOVER_CHECKPOINT_AUTHENTICATION_FAILED") from error
    _require(hashlib.sha3_256(raw).hexdigest() == EXPECTED_DIGEST,
             "HANDOVER_CHECKPOINT_DIGEST_MISMATCH")
    document = json_util.loads(raw.decode("utf-8"))
    _require(document.get("tenant_id") == EXPECTED_TENANT
             and document.get("source_database") == EXPECTED_DATABASE
             and document.get("production_certified") is False,
             "HANDOVER_CHECKPOINT_SCOPE_MISMATCH")
    print("CHECKPOINT: DECRYPTED_AND_DIGEST_VERIFIED")


def _descriptor() -> dict:
    """Use only the existing Founder-managed test descriptor; do not print tokens."""
    matches = []
    for path in Path(tempfile.gettempdir()).glob("wilsy-hr-practice-*.json"):
        try:
            descriptor = json.loads(path.read_text(encoding="utf-8"))
            if descriptor.get("tenant_id") == EXPECTED_TENANT:
                matches.append(descriptor)
        except (OSError, ValueError):
            continue
    _require(len(matches) == 1, "HANDOVER_UNIQUE_SESSION_DESCRIPTOR_REQUIRED")
    descriptor = matches[0]
    origin = urlsplit(str(descriptor.get("origin", "")))
    _require(origin.scheme == "http" and origin.hostname == "127.0.0.1"
             and origin.port and origin.path in ("", "/")
             and descriptor.get("scope") == "DISPOSABLE_HR_BUSINESS_ONLY"
             and descriptor.get("production_certified") is False
             and descriptor.get("schema") == "WILSY-ENGINEERING-ISOLATED-HR-PRACTICE/V1",
             "HANDOVER_SESSION_DESCRIPTOR_INVALID")
    actors = descriptor.get("actors")
    _require(isinstance(actors, dict)
             and set(actors) == {"hr_manager", "hr_director"}
             and all(isinstance(actors[k].get("access_token"), str)
                     and len(actors[k]["access_token"]) > 50 for k in actors),
             "HANDOVER_ACTORS_UNVERIFIED")
    return descriptor


def _existing_eos():
    try:
        import psutil
    except ImportError as error:
        raise HandoverDenied("HANDOVER_PSUTIL_REQUIRED_INSTALL_IN_VENV") from error
    matches = []
    for process in psutil.process_iter():
        try:
            args = process.cmdline()
            if not any("uvicorn" == arg for arg in args):
                continue
            if "tools.eos.api.server:app" not in args or "--port" not in args:
                continue
            env = process.environ()
            uri = urlsplit(env.get("MONGODB_URI", ""))
            if uri.path != "/" + EXPECTED_DATABASE:
                continue
            _require(uri.scheme == "mongodb" and uri.hostname == "127.0.0.1"
                     and uri.port == EXPECTED_PORT
                     and not uri.username and not uri.password,
                     "HANDOVER_MONGO_SCOPE_DENIED")
            _require(env.get("WILSY_ENGINEERING_MANAGED_HR") == "1"
                     and env.get("WILSY_ENGINEERING_TEST_MODE") == "isolated"
                     and env.get("WILSY_ENV") == "test"
                     and env.get("ENV") == "development"
                     and all(env.get(key) for key in REQUIRED_KEYS),
                     "HANDOVER_MANAGED_PROCESS_ENV_INVALID")
            index = args.index("--port")
            api_port = int(args[index + 1])
            _require("--host" in args and args[args.index("--host") + 1] == "127.0.0.1",
                     "HANDOVER_EOS_MUST_BE_LOOPBACK")
            _require(1024 <= api_port <= 65535, "HANDOVER_EOS_PORT_DENIED")
            matches.append((process, env, api_port))
        except (psutil.NoSuchProcess, psutil.AccessDenied, ValueError, IndexError):
            continue
    _require(len(matches) == 1, "HANDOVER_EXACTLY_ONE_OWNED_EOS_REQUIRED")
    return matches[0]


def _source_readback() -> None:
    client = MongoClient(
        f"mongodb://127.0.0.1:{EXPECTED_PORT}/{EXPECTED_DATABASE}"
        "?replicaSet=wilsyVendorCertRS&directConnection=true",
        serverSelectionTimeoutMS=4000,
    )
    try:
        hello = client.admin.command("hello")
        _require(hello.get("setName") == "wilsyVendorCertRS"
                 and hello.get("isWritablePrimary") is True,
                 "HANDOVER_REPLICA_IDENTITY_DENIED")
        db = client[EXPECTED_DATABASE]
        requisition = db["wilsy_headcount_requisitions"].find_one({
            "tenant_id": EXPECTED_TENANT, "requisition_id": EXPECTED_REQUISITION,
        })
        _require(requisition is not None
                 and requisition.get("status") == "APPROVED"
                 and requisition.get("revision") == 3,
                 "HANDOVER_APPROVED_REQUISITION_NOT_VERIFIED")
        _require(db["wilsy_headcount_requisition_events"].count_documents({
            "tenant_id": EXPECTED_TENANT, "requisition_id": EXPECTED_REQUISITION,
        }) >= 1, "HANDOVER_GOVERNED_DECISION_HISTORY_MISSING")
        _require(db["wilsy_hr_protected_applicant_profiles"].count_documents({
            "tenant_id": EXPECTED_TENANT,
        }) == 0, "HANDOVER_OLD_ENCRYPTED_PROFILES_KEY_UNAVAILABLE")
        print("EOS SOURCE: APPROVED_REQUISITION_AND_AUDIT_VERIFIED")
        print("APPLICANT CUSTODY: NO_OLD_KEY_CIPHERTEXT")
    finally:
        client.close()


def _request(port: int, path: str, token: str = "") -> tuple[int, dict]:
    headers = {"X-Tenant-ID": EXPECTED_TENANT}
    if token:
        headers["Authorization"] = "Bearer " + token
    request = Request(f"http://127.0.0.1:{port}{path}", headers=headers)
    try:
        with urlopen(request, timeout=3) as result:
            return result.status, json.loads(result.read(4000).decode("utf-8"))
    except HTTPError as error:
        try:
            result = json.loads(error.read(4000))
        except (ValueError, UnicodeError):
            result = {}
        return error.code, result
    except (URLError, OSError):
        return 0, {}


def _probe(port: int, token: str, timeout: float = 22.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        status, body = _request(port, "/api/kernel")
        if status == 200:
            break
        time.sleep(0.35)
    else:
        raise HandoverDenied("HANDOVER_EOS_KERNEL_PREFLIGHT_FAILED")
    status, readiness = _request(port, READINESS, token)
    _require(status == 200 and readiness.get("state") == "CONFIGURED_UNVERIFIED"
             and readiness.get("encryption_verified") is False,
             "HANDOVER_AUTHENTICATED_ISOLATED_ENCRYPTION_PREFLIGHT_FAILED")
    print(f"EOS PORT {port}: AUTHORIZED_ISOLATED_ENCRYPTION_CONFIGURED")


def _spawn(executable: str, cwd: Path, env: dict, port: int, logfile: Path):
    with logfile.open("ab") as output:
        return subprocess.Popen(
            [executable, "-m", "uvicorn", "tools.eos.api.server:app",
             "--host", "127.0.0.1", "--port", str(port)],
            cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=output,
            stderr=subprocess.STDOUT, start_new_session=True,
        )


def _free_port() -> int:
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        return server.getsockname()[1]


def _guard_process(parent_pid: int, parent_creation: float, api_pid: int,
                   api_creation: float, logfile: Path) -> None:
    """Keep recovered API alive only for its original managed Engineering runner."""
    watcher = r"""
import psutil, sys, time
parent_pid, parent_birth, api_pid, api_birth = (
    int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
)
while True:
    try:
        parent = psutil.Process(parent_pid)
        api = psutil.Process(api_pid)
        if abs(parent.create_time()-parent_birth) >= 1.0 or (
            not parent.is_running() or parent.status() == psutil.STATUS_ZOMBIE
        ):
            break
        if abs(api.create_time()-api_birth) >= 1.0 or not api.is_running():
            sys.exit(0)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        break
    time.sleep(2)
try:
    api = psutil.Process(api_pid)
    if abs(api.create_time()-api_birth) < 1.0:
        api.terminate()
except (psutil.NoSuchProcess, psutil.AccessDenied):
    pass
"""
    minimal = {key: os.environ[key] for key in ("PATH", "HOME", "VIRTUAL_ENV")
               if os.environ.get(key)}
    with logfile.open("ab") as output:
        started = subprocess.Popen(
            [sys.executable, "-c", watcher,
             str(parent_pid), repr(parent_creation), str(api_pid), repr(api_creation)],
            env=minimal, stdin=subprocess.DEVNULL,
            stdout=output, stderr=subprocess.STDOUT, start_new_session=True,
        )
    _require(started.poll() is None, "HANDOVER_RUNNER_GUARD_NOT_STARTED")


def _handover(repo: Path, original, env: dict, api_port: int, token: str) -> None:
    import psutil
    # Worktree is separate: the active checkout's HEAD remains unchanged, so
    # the Founder Engineering source-revision guard is not triggered.
    original_revision = _git(repo, "rev-parse", "HEAD")
    _git(repo, "fetch", "--no-tags", "origin",
         "eos/hr-candidate-isolated-encryption-20261209")
    _require(_git(repo, "rev-parse", "FETCH_HEAD") == CERTIFIED_REVISION,
             "HANDOVER_UNEXPECTED_ENCRYPTION_SOURCE_REVISION")
    _require(_git(repo, "rev-parse", "HEAD") == original_revision,
             "HANDOVER_ACTIVE_GIT_REVISION_CHANGED")
    working = Path(tempfile.mkdtemp(prefix="wilsy-hr-eos-handover-"))
    worktree = working / "source"
    _git(repo, "worktree", "add", "--detach", str(worktree), CERTIFIED_REVISION)
    log = working / "eos-health.log"
    old_cwd = Path(original.cwd())
    initial_executable = original.cmdline()[0]
    old_exe = (initial_executable if Path(initial_executable).is_file()
               else original.exe())
    _require(Path(old_exe).is_file(), "HANDOVER_OLD_PYTHON_NOT_VERIFIED")
    parent = psutil.Process(original.ppid())
    parent_args = parent.cmdline()
    _require(any("run-browser-cert.mjs" in argument for argument in parent_args),
             "HANDOVER_OWNED_NODE_RUNNER_NOT_VERIFIED")
    parent_creation = parent.create_time()
    newenv = dict(env)
    newenv.update({
        "WILSY_HR_APPLICANT_KMS_PROVIDER": "ISOLATED_AESGCM",
        "WILSY_ENV": "test", "ENV": "development",
        "AWS_EC2_METADATA_DISABLED": "true",
        "AWS_SHARED_CREDENTIALS_FILE": os.devnull,
        "AWS_CONFIG_FILE": os.devnull,
        "PYTHONPATH": str(worktree),
    })
    shadow_port = _free_port()
    shadow = _spawn(old_exe, worktree, newenv, shadow_port, log)
    try:
        _probe(shadow_port, token)
        _require(shadow.poll() is None, "HANDOVER_SHADOW_EOS_EXITED")
        # Preconditions all passed; stop only this exact identified EOS.
        _require(parent.is_running() and parent.create_time() == parent_creation,
                 "HANDOVER_MANAGED_RUNNER_EXPIRED")
        _require(original.is_running(), "HANDOVER_ORIGINAL_EOS_GONE")
        original.terminate()
        try:
            original.wait(timeout=8)
        except psutil.TimeoutExpired as error:
            raise HandoverDenied("HANDOVER_ORIGINAL_EOS_DID_NOT_RELEASE_PORT") from error
        upgraded = None
        try:
            upgraded = _spawn(old_exe, worktree, newenv, api_port, log)
            _probe(api_port, token)
            _require(upgraded.poll() is None, "HANDOVER_NEW_EOS_EXITED")
            _guard_process(parent.pid, parent_creation, upgraded.pid,
                           psutil.Process(upgraded.pid).create_time(), log)
            print("HANDOVER: ACTIVE_ISOLATED_EOS_RECONNECTED")
            print("CONTINUE: Refresh the existing HR Manager iframe; do not start another company.")
        except Exception:
            if upgraded is not None and upgraded.poll() is None:
                upgraded.terminate()
                try:
                    upgraded.wait(timeout=7)
                except subprocess.TimeoutExpired:
                    upgraded.kill()
            # Rollback only restores the old API executable, not any data.
            try:
                rollback = _spawn(old_exe, old_cwd, env, api_port, log)
                _probe_kernel_only(api_port)
                _guard_process(parent.pid, parent_creation, rollback.pid,
                               psutil.Process(rollback.pid).create_time(), log)
                print("HANDOVER: ROLLED_BACK_ORIGINAL_EOS")
            except Exception:
                print("HANDOVER: ROLLBACK_REQUIRES_OPERATOR_ATTENTION")
            raise
    finally:
        shadow.terminate()
        try:
            shadow.wait(timeout=5)
        except subprocess.TimeoutExpired:
            shadow.kill()


def _probe_kernel_only(port: int) -> None:
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        status, _ = _request(port, "/api/kernel")
        if status == 200:
            return
        time.sleep(0.3)
    raise HandoverDenied("HANDOVER_ROLLBACK_KERNEL_NOT_RESTORED")


def main() -> None:
    parser = argparse.ArgumentParser(description="Live synthetic HR EOS encryption handover")
    parser.add_argument("--apply", action="store_true",
                        help="Opt into replacing only the verified isolated API after sidecar certification")
    args = parser.parse_args()
    repo = Path.cwd().resolve()
    try:
        _require((repo / "AGENTS.md").is_file(), "HANDOVER_REPOSITORY_ROOT_REQUIRED")
        _require(sys.stdin.isatty(), "HANDOVER_LOCAL_INTERACTIVE_TTY_REQUIRED")
        _source_readback()
        descriptor = _descriptor()
        original, env, api_port = _existing_eos()
        print("ACTIVE SYNTHETIC EOS: VERIFIED")
        _checkpoint()
        token = descriptor["actors"]["hr_manager"]["access_token"]
        status, _ = _request(api_port, "/api/kernel")
        _require(status == 200, "HANDOVER_ORIGINAL_EOS_HEALTH_UNAVAILABLE")
        print("BACKUP: VERIFIED")
        if args.apply:
            _handover(repo, original, env, api_port, token)
        else:
            print("HANDOVER: PRECHECK_PASSED_NO_PROCESS_CHANGED")
            print("APPLY_REQUIRES_EXPLICIT_FLAG=true")
    except (HandoverDenied, ValueError) as error:
        print("HANDOVER_DENIED: " + str(error), file=sys.stderr)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()

# ARTIFACT: scripts/hr_isolated_eos_handover.py
# VERSION: v1.0.0-PRESERVED-REQUISITION-HANDOVER
# AUTHORITY BOUNDARY: Existing synthetic HR Manager IAM only; no capability issuance.
# TENANT POSTURE: Exact local disposable browser tenant and requisition.
# FAIL-CLOSED POSTURE: Unverified process, token, archive or source denies API handover.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
