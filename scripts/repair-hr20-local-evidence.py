#!/usr/bin/env python3
"""TITLE: WILSY HR20 Authenticated Local Candidate Evidence Runtime Repair.
VERSION: v1.0.1-HR20-EXPLICIT-LOCAL-CUSTODY-TYPE-SAFETY
AUTHORITY: WILSY OS local engineering; Python EOS retains all tenant authorization.
EPITOME: Pin independently AWS-verified nonproduction S3/KMS values in the local .env,
         restart only this checkout's EOS listener, and verify kernel readiness.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/repair-hr20-local-evidence.py
COLLABORATION / OWNERSHIP: scripts/start-dev-stack.sh and tools/eos/api/candidate_evidence_upload_router.py.
CERTIFICATION / UPDATE DATE: 2026-12-18
CHANGELOG: v1.0.1-HR20-EXPLICIT-LOCAL-CUSTODY-TYPE-SAFETY makes the guarded
           EOS subprocess lifecycle explicitly non-null before readiness polling.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No secrets logged; existing .env keys preserved; file mode 0600;
                           no runtime IAM or applicant records modified.
TENANT BOUNDARY: Never creates candidate or tenant state.
AUTHORITY BOUNDARY: Changes development configuration only; refuses production mode,
                    foreign listeners and noncanonical AWS account.
FINANCIAL AUTHORITY BOUNDARY: No infrastructure provisioning or financial execution.
"""
from __future__ import annotations

import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile
import time
from typing import NoReturn
from urllib.error import URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT / ".env"
ACCOUNT = "121014832643"
REGION = "af-south-1"
BUCKET = "wilsy-hr20-candidate-evidence-121014832643-af-south-1"
KEY_ARN = "arn:aws:kms:af-south-1:121014832643:key/484a3547-9f3b-458e-82dc-b3fd6964a49d"
VARS = {
    "WILSY_HR_CANDIDATE_EVIDENCE_S3_BUCKET": BUCKET,
    "WILSY_HR_CANDIDATE_EVIDENCE_S3_REGION": REGION,
    "WILSY_HR_CANDIDATE_EVIDENCE_S3_KMS_KEY_ID": KEY_ARN,
}
READY_URL = "http://127.0.0.1:9095/kernel"
PYTHON = ROOT / ".venv" / "bin" / "python"
VERSION = "v1.0.1-HR20-EXPLICIT-LOCAL-CUSTODY-TYPE-SAFETY"


def _fail(message: str) -> NoReturn:
    """Fail without exposing environment or AWS credential values."""
    raise RuntimeError(message)


def _parse_env(lines: list[str]) -> dict[str, str]:
    """Read only unquoted simple key/value entries needed for the safety boundary."""
    entries: dict[str, str] = {}
    for line in lines:
        match = re.match(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$", line)
        if match:
            value = match.group(2).strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
                value = value[1:-1]
            entries[match.group(1)] = value
    return entries


def _check_local_mode(values: dict[str, str]) -> None:
    """Refuse any explicit production or nonlocal deployment setting."""
    for name in ("WILSY_ENV", "ENV"):
        existing = values.get(name, os.getenv(name, "")).strip().lower()
        if existing in {"production", "prod"}:
            _fail(f"{name} is production; local evidence repair refused")


def _aws_identity() -> None:
    """Verify actual runtime credential chain and bucket ownership before editing .env."""
    try:
        import boto3
        from botocore.config import Config
        client_config = Config(connect_timeout=3, read_timeout=4, retries={"max_attempts": 1})
        session = boto3.Session(region_name=REGION)
        caller = session.client("sts", config=client_config).get_caller_identity()
        if caller["Account"] != ACCOUNT:
            _fail("The active AWS credentials belong to a different account")
        bucket_region = session.client("s3", config=client_config).get_bucket_location(Bucket=BUCKET)
        if bucket_region["LocationConstraint"] != REGION:
            _fail("The candidate evidence bucket is in an unexpected AWS region")
    except RuntimeError:
        raise
    except Exception as error:
        _fail(f"AWS credential/bucket preflight failed: {type(error).__name__}; no local changes made")


def _write_env(lines: list[str]) -> None:
    """Atomically replace only the three nonsecret candidate storage configuration entries."""
    kept = []
    for line in lines:
        match = re.match(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=", line)
        if not match or match.group(1) not in VARS:
            kept.append(line)
    if kept and not kept[-1].endswith("\n"):
        kept[-1] += "\n"
    kept.extend(f"{name}={value}\n" for name, value in VARS.items())
    fd, path = tempfile.mkstemp(prefix=".env.hr20.", dir=str(ROOT))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            os.fchmod(handle.fileno(), 0o600)
            handle.writelines(kept)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(path, ENV_FILE)
    finally:
        if os.path.exists(path):
            os.unlink(path)


def _listener_pids() -> list[int]:
    """Discover the API's TCP LISTEN processes without changing Vite or other services."""
    result = subprocess.run(
        ["lsof", "-tiTCP:9095", "-sTCP:LISTEN"],
        capture_output=True, text=True, check=False,
    )
    if result.returncode not in (0, 1):
        _fail("Cannot inspect API port 9095")
    return [int(value) for value in result.stdout.split() if value.isdigit()]


def _listener_cwd(pid: int) -> Path | None:
    """Return a listener's process working directory to enforce checkout ownership."""
    result = subprocess.run(
        ["lsof", "-a", "-p", str(pid), "-d", "cwd", "-Fn"],
        capture_output=True, text=True, check=False,
    )
    names = [line[1:] for line in result.stdout.splitlines() if line.startswith("n")]
    return Path(names[0]).resolve() if names else None


def _ready() -> bool:
    """Read only the EOS kernel health endpoint; no authorization bypass."""
    try:
        with urlopen(READY_URL, timeout=2) as response:
            return response.status == 200
    except (OSError, URLError):
        return False


def _restart_api() -> None:
    """Terminate only an owned listener and start exactly one fresh local EOS process."""
    if not PYTHON.is_file():
        _fail("Project virtualenv Python not found; no process restarted")
    listeners = _listener_pids()
    if len(listeners) > 1:
        _fail("Multiple API listeners detected; refusing to terminate processes")
    if listeners:
        pid = listeners[0]
        if _listener_cwd(pid) != ROOT:
            _fail("Port 9095 belongs to a different checkout; no process terminated")
        os.kill(pid, signal.SIGTERM)
        for _ in range(60):
            if not _listener_pids():
                break
            time.sleep(0.2)
        if _listener_pids():
            _fail("Existing EOS did not stop gracefully; refusing to start a duplicate")
    log_path = Path(tempfile.gettempdir()) / f"wilsy-hr20-eos-{os.getuid()}.log"
    log_fd = os.open(log_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    process: subprocess.Popen[bytes] | None = None
    try:
        with os.fdopen(log_fd, "ab") as output:
            process = subprocess.Popen(
                [
                    str(PYTHON), "-m", "dotenv", "run", "--", str(PYTHON),
                    "-m", "uvicorn", "tools.eos.api.server:app",
                    "--host", "127.0.0.1", "--port", "9095",
                ],
                cwd=ROOT, stdin=subprocess.DEVNULL,
                stdout=output, stderr=subprocess.STDOUT,
                start_new_session=True, close_fds=True,
            )
    except OSError as error:
        _fail(f"Could not launch EOS: {type(error).__name__}")
    if process is None:
        _fail("EOS process was not created")
    for _ in range(150):
        if process.poll() is not None:
            _fail("EOS exited before readiness; check the private local EOS log")
        if _ready():
            print("[HR20] EOS kernel ready at 127.0.0.1:9095")
            print("[HR20] Configuration activated. Resume authenticated candidate upload in browser.")
            return
        time.sleep(0.4)
    _fail("EOS did not become healthy; inspect the private local EOS log")


def main() -> int:
    """Validate local authority, save exact nonsecret provider config, restart local EOS."""
    if ENV_FILE.is_symlink():
        _fail(".env is a symbolic link; refusing to replace it")
    lines = ENV_FILE.read_text(encoding="utf-8").splitlines(keepends=True) if ENV_FILE.exists() else []
    _check_local_mode(_parse_env(lines))
    _aws_identity()
    listeners = _listener_pids()
    if len(listeners) > 1 or (listeners and _listener_cwd(listeners[0]) != ROOT):
        _fail("EOS process ownership cannot be established; no local changes made")
    _write_env(lines)
    print("[HR20] Explicit storage settings written to local .env; no credentials exposed")
    _restart_api()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except RuntimeError as error:
        print(f"[HR20] {error}", file=sys.stderr)
        sys.exit(1)


# ARTIFACT: scripts/repair-hr20-local-evidence.py
# VERSION: v1.0.1-HR20-EXPLICIT-LOCAL-CUSTODY-TYPE-SAFETY
# AUTHORITY BOUNDARY: Exact AWS account and owned local EOS listener only.
# TENANT POSTURE: Does not change tenant authorization or applicant state.
# FAIL-CLOSED POSTURE: Refuses production mode, other AWS accounts, missing access, and foreign listeners.
# FINANCIAL EXECUTION AUTHORITY: No financial execution.
# END OF WILSY OS SOVEREIGN ARTIFACT
