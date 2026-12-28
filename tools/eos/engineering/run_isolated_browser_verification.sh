#!/usr/bin/env bash
# TITLE: WILSY OS Engineering Disposable Authenticated Browser Certificate
# VERSION: v1.13.0-HEADQUARTERS-FOUR-VIEWPORT-CERT
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Own only a dedicated synthetic browser Mongo replica, execute the
#   canonical EOS/Playwright source-readback suite, and preserve real evidence.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/run_isolated_browser_verification.sh
# COLLABORATION / OWNERSHIP: L8-8M browser test runner and Engineering verification.
# CERTIFICATION / UPDATE DATE: 2026-12-28
# CHANGELOG: v1.13.0-HEADQUARTERS-FOUR-VIEWPORT-CERT adds an explicit noninteractive --headquarters mode that runs the existing tenant-isolated four-viewport Headquarters browser journey on a separate disposable Mongo/EOS/Vite stack; default Engineering behavior is unchanged.
# CHANGELOG: v1.11.0-MONGO-KERNEL-COMPAT-RUNNER removes the ineffective GLIBC_TUNABLES override; the Engineering browser workflow now pins its disposable Mongo job to Ubuntu 22.04/kernel 6.8 because MongoDB 7.0.37's startup guard rejects newer kernels before allocator tunables can apply.
# CHANGELOG: v1.9.0-MONGO-STARTUP-DIAGNOSTICS captures bounded container state and Mongo startup logs when managed replica readiness fails, so CI exposes the actual daemon error instead of a generic ping timeout.
# CHANGELOG: v1.8.0-HR-MONGO-ENTRYPOINT-ARGS passes MongoDB daemon flags as container arguments to the official Community Server image entrypoint; disposable replica-set startup now matches the image contract and remains loopback/synthetic only.
# CHANGELOG: v1.8.0-HR-MONGO-ENTRYPOINT-ARGS uses the official MongoDB Community Server 7.0.37 image from Quay for managed HR practice, avoiding Docker Hub and ECR Public pull quotas while retaining the same replica set, named volume, loopback binding and teardown.\n# CHANGELOG: v1.6.0-HR-PERSISTENT-STORAGE uses a separately named per-database volume for interactive HR, retains it on shutdown, and refuses to start a second Docker workload. CI remains disposable.
# HISTORICAL CHANGELOG: v1.5.0-EXPLICIT-STANDALONE-HR-LAB admits an explicit terminal-only separate HR practice lab with independent applicant and evidence keys, fresh UUID database, no HQ descriptor and disabled cloud credentials; original managed company remains untouched.
# CHANGELOG: v1.3.0-DYNAMIC-BROWSER-MONGO-PORT reads the exact Docker-published localhost port from this run's UUID Compose project, validates loopback and port bounds, and verifies the dedicated replica set before creating test fixtures. Does not modify other containers.
# CHANGELOG: v1.2.0-INTERACTIVE-ENGINEERING-UI-LAB adds exact --interactive opt-in to open real authenticated WILSY Engineering in a disposable browser after source checks, retaining separate Mongo, Chromium and unconditional teardown.
# CHANGELOG: v1.1.0-TARGETED-ENGINEERING-CHROMIUM-CERT adds same Mac/CI
#   command using standalone Mongo 27020, UUID fixture and unconditional cleanup.
# CHANGELOG: v1.1.0-TARGETED-ENGINEERING-CHROMIUM-CERT runs only authoritative Engineering tenant-isolation desktop/mobile acceptance. Broad Headquarters work/layout has its separate standalone certificate and is not claimed green.
# HISTORICAL CHANGELOG: v1.0.0-ISOLATED-ENGINEERING-BROWSER-COMMAND introduced ephemeral 27020 browser Mongo.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: No production credentials, endpoints or user data.
# TENANT BOUNDARY: Existing synthetic fixture creates exact temporary tenant.
# AUTHORITY BOUNDARY: Browser evidence does not authorize real attendance or release.
# FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
set -Eeuo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
compose="$here/docker-compose.browser-verification.yml"
python="${WILSY_ENGINEERING_PYTHON:-python3}"

if [[ "${WILSY_ENGINEERING_TEST_MODE:-}" != "isolated" || "${WILSY_ENV:-}" == "production" || "${ENV:-}" == "production" ]]; then
  echo "ENGINEERING_DENIED: Explicit non-production isolation acknowledgement required" >&2
  exit 2
fi
interactive=false
managed=false
standalone_hr=false
headquarters=false
if [[ "$#" -eq 1 && "$1" == "--headquarters" ]]; then
  headquarters=true
elif [[ "$#" -eq 1 && "$1" == "--interactive" ]]; then
  interactive=true
elif [[ "$#" -eq 1 && "$1" == "--hr-interactive" ]]; then
  if [[ ! -t 0 || ! -t 1 || -n "${WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE:-}" ||
        "${WILSY_ENV:-}" != "test" || "${ENV:-}" != "test" ]]; then
    echo "ENGINEERING_DENIED: Standalone HR requires an explicit isolated test terminal without a managed descriptor" >&2
    exit 2
  fi
  interactive=true
  standalone_hr=true
  export WILSY_ENGINEERING_STANDALONE_HR=1
  export WILSY_ENGINEERING_MANAGED_HR=1
  export AWS_EC2_METADATA_DISABLED=true
  export AWS_SHARED_CREDENTIALS_FILE=/dev/null
  export AWS_CONFIG_FILE=/dev/null
  unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN AWS_PROFILE AWS_DEFAULT_PROFILE AWS_WEB_IDENTITY_TOKEN_FILE AWS_ROLE_ARN AWS_CONTAINER_CREDENTIALS_RELATIVE_URI AWS_CONTAINER_CREDENTIALS_FULL_URI AWS_CONTAINER_AUTHORIZATION_TOKEN AWS_CONTAINER_AUTHORIZATION_TOKEN_FILE
elif [[ "$#" -eq 1 && "$1" == "--managed" ]]; then
  managed=true
  if [[ "${WILSY_ENGINEERING_MANAGED_HR:-}" != "1" ||
        -z "${WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE:-}" ]]; then
    echo "ENGINEERING_DENIED: Managed HR company requires explicit local EOS custody" >&2
    exit 2
  fi
elif [[ "$#" -ne 0 ]]; then
  echo "ENGINEERING_DENIED: Only --headquarters, --interactive, --hr-interactive or --managed are admitted" >&2
  exit 2
fi
if [[ "$standalone_hr" == false && -n "${WILSY_ENGINEERING_STANDALONE_HR:-}" ]]; then
  echo "ENGINEERING_DENIED: Standalone HR mode requires its exact launcher argument" >&2
  exit 2
fi
if [[ "$interactive" == true && ! -t 0 ]]; then
  echo "ENGINEERING_DENIED: Manual lab requires an interactive terminal" >&2
  exit 2
fi
command -v docker >/dev/null || { echo "ENGINEERING_DENIED: Docker missing" >&2; exit 2; }
docker compose version >/dev/null || { echo "ENGINEERING_DENIED: Docker Compose missing" >&2; exit 2; }
command -v "$python" >/dev/null || { echo "ENGINEERING_DENIED: Python missing" >&2; exit 2; }
command -v node >/dev/null || { echo "ENGINEERING_DENIED: Node missing" >&2; exit 2; }
[[ -f "$compose" && -f "$repo/tests/e2e/run-browser-cert.mjs" && -x "$repo/node_modules/.bin/playwright" ]] ||
  { echo "ENGINEERING_DENIED: Verification sources or npm ci installation missing" >&2; exit 2; }

project="wilsy-browser-$("$python" -c 'import secrets; print(secrets.token_hex(5))')"
database="wilsy_l8_8m_r3_engineering_$("$python" -c 'import secrets; print(secrets.token_hex(10))')"
started=false
durable=false
if [[ "$managed" == true || "$standalone_hr" == true ]]; then
  durable=true
  # A fresh practice must never compete with an existing recovery database.
  running="$(docker ps -q)"
  [[ -z "$running" ]] || { echo "ENGINEERING_DENIED: Existing Docker workload; recover or explicitly stop it before creating practice" >&2; exit 2; }
  volume="wilsy-hr-${database}"
  if docker volume inspect "$volume" >/dev/null 2>&1; then
    echo "ENGINEERING_DENIED: Practice volume already exists" >&2; exit 2
  fi
  docker volume create --label wilsy.purpose=durable-hr-practice --label "wilsy.database=$database" "$volume" >/dev/null
  echo "ENGINEERING_HR_PERSISTENT_VOLUME=$volume"
fi
cleanup() {
  result=$?
  trap - EXIT INT TERM
  if [[ "$started" == true ]]; then
    if [[ "$durable" == true ]]; then
      docker stop "$project" >/dev/null || { echo "ENGINEERING_HR_STOP_FAILED" >&2; result=1; }
    else
      docker compose -p "$project" -f "$compose" down --remove-orphans >/dev/null 2>&1 || true
    fi
  fi
  exit "$result"
}
trap cleanup EXIT INT TERM

cd "$repo"
started=true
if [[ "$durable" == true ]]; then
  docker run -d --name "$project" --restart=no --label wilsy.purpose=durable-hr-practice \
    --label "wilsy.database=$database" --publish '127.0.0.1::27017' \
    --mount "type=volume,source=$volume,target=/data/db" \
    --security-opt no-new-privileges:true quay.io/mongodb/mongodb-community-server:7.0.37-ubi9-slim-20260613T063808Z \
    --replSet wilsyVendorCertRS --port 27017 --wiredTigerCacheSizeGB 0.5 >/dev/null
  mongo_exec() { docker exec "$project" "$@"; }
else
  # Start without Compose --wait so an early mongod exit reaches the
  # bounded readiness loop below, which emits container state and daemon logs.
  docker compose -p "$project" -f "$compose" up -d browser-mongo
  mongo_exec() { docker compose -p "$project" -f "$compose" exec -T browser-mongo "$@"; }
fi
ping_ready=false
for attempt in $(seq 1 40); do
  if mongo_exec mongosh --quiet --eval 'db.adminCommand({ping:1}).ok' 2>/dev/null | grep -qx 1; then
    ping_ready=true; break
  fi
  sleep 1
done
if [[ "$ping_ready" != true ]]; then
  echo "ENGINEERING_DENIED: Mongo ping unavailable; managed container startup diagnostics follow" >&2
  if [[ "$durable" == true ]]; then
    docker inspect --format 'status={{.State.Status}} exit={{.State.ExitCode}} error={{.State.Error}} path={{.Path}} args={{json .Args}}' "$project" >&2 || true
    docker logs --tail 100 "$project" >&2 || true
  else
    docker compose -p "$project" -f "$compose" ps >&2 || true
    docker compose -p "$project" -f "$compose" logs --no-color --tail 100 browser-mongo >&2 || true
  fi
  exit 1
fi
mongo_exec mongosh --quiet --eval 'rs.initiate({_id:"wilsyVendorCertRS",members:[{_id:0,host:"127.0.0.1:27017"}]})' >/dev/null

ready=false
for attempt in $(seq 1 40); do
  if mongo_exec mongosh --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -qx true; then
    ready=true; break
  fi
  sleep 1
done
[[ "$ready" == true ]] || { echo "ENGINEERING_DENIED: Browser replica set unavailable" >&2; exit 1; }

# Resolve the exact port owned by this Compose project; never guess or reuse 27020.
if [[ "$durable" == true ]]; then
  published="$(docker port "$project" 27017/tcp)"
else
  published="$(docker compose -p "$project" -f "$compose" port browser-mongo 27017)"
fi
if [[ ! "$published" =~ ^127[.]0[.]0[.]1:([0-9]{4,5})$ ]]; then
  echo "ENGINEERING_DENIED: Browser Mongo is not published to an exact loopback port" >&2
  exit 2
fi
browser_mongo_port="${BASH_REMATCH[1]}"
if (( browser_mongo_port < 1024 || browser_mongo_port > 65535 )); then
  echo "ENGINEERING_DENIED: Browser Mongo port out of bounds" >&2
  exit 2
fi
export WILSY_ENGINEERING_BROWSER_MONGO_PORT="$browser_mongo_port"
# Verify the host-visible identity, not just container liveness.
"$python" - <<'PY'
import os
from pymongo import MongoClient
port = int(os.environ["WILSY_ENGINEERING_BROWSER_MONGO_PORT"])
client = MongoClient(f"mongodb://127.0.0.1:{port}/?directConnection=true",
                     serverSelectionTimeoutMS=3000)
try:
    hello = client.admin.command("hello")
    if hello.get("setName") != "wilsyVendorCertRS" or hello.get("isWritablePrimary") is not True:
        raise SystemExit("ENGINEERING_DENIED: Wrong browser replica set on assigned loopback port")
finally:
    client.close()
PY

# Only this launcher owns the fresh UUID database above. Never generate a key
# during EOS startup, on reconnect, or against an existing practice database.
if [[ "$managed" == true || "$standalone_hr" == true ]]; then
  WILSY_HR_APPLICANT_KEY_FILE="$("$python" - "$database" <<'PY'
import os
from pathlib import Path
import re
import secrets
import stat
import sys

database = sys.argv[1]
if not re.fullmatch(r"wilsy_l8_8m_r3_engineering_[a-f0-9]{20}", database):
    raise SystemExit("ENGINEERING_DENIED: Applicant key scope invalid")
directory = Path.home().resolve(strict=True) / ".wilsy-isolated-applicant-keys"
directory.mkdir(mode=0o700, exist_ok=True)
info = directory.lstat()
if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
        or stat.S_IMODE(info.st_mode) != 0o700):
    raise SystemExit("ENGINEERING_DENIED: Applicant key directory not private")
target = directory / (database + ".key")
try:
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
except OSError:
    raise SystemExit("ENGINEERING_DENIED: Applicant key creation refused") from None
with os.fdopen(fd, "wb") as stream:
    stream.write(secrets.token_bytes(32))
    stream.flush()
    os.fsync(stream.fileno())
print(target)
PY
)" || exit 2
  [[ -n "$WILSY_HR_APPLICANT_KEY_FILE" ]] || exit 2
  export WILSY_HR_APPLICANT_KEY_FILE
  echo "ENGINEERING_MANAGED_APPLICANT_KEY_PROVISIONED"
  WILSY_HR_EVIDENCE_KEY_FILE="$("$python" - "$WILSY_HR_APPLICANT_KEY_FILE" <<'PY'
import os
from pathlib import Path
import secrets
import stat
import sys

applicant = Path(sys.argv[1])
directory = applicant.parent
info = directory.lstat()
if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid()
        or stat.S_IMODE(info.st_mode) != 0o700 or directory.resolve() != directory):
    raise SystemExit("ENGINEERING_DENIED: Evidence key directory not private")
target = directory / (applicant.stem + ".evidence.key")
try:
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
except OSError:
    raise SystemExit("ENGINEERING_DENIED: Evidence key creation refused") from None
with os.fdopen(fd, "wb") as stream:
    stream.write(secrets.token_bytes(32))
    stream.flush()
    os.fsync(stream.fileno())
print(target)
PY
)" || exit 2
  [[ -n "$WILSY_HR_EVIDENCE_KEY_FILE" ]] || exit 2
  export WILSY_HR_EVIDENCE_KEY_FILE
  export WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER="ISOLATED_AESGCM_MONGO"
  echo "ENGINEERING_MANAGED_EVIDENCE_KEY_PROVISIONED"
fi

# Browser runner independently generates disposable EOS credentials and tenant.
export BROWSER_CERT_PYTHON="$python"
export BROWSER_CERT_MONGO_URI="mongodb://127.0.0.1:${browser_mongo_port}/${database}?replicaSet=wilsyVendorCertRS&directConnection=true"
echo "Engineering disposable Mongo bound to 127.0.0.1:${browser_mongo_port} (per-run port)"
export WILSY_HEADQUARTERS_EVIDENCE_DIR="${WILSY_HEADQUARTERS_EVIDENCE_DIR:-$(mktemp -d "${TMPDIR:-/tmp}/wilsy-engineering-browser-evidence.XXXXXX")}"
mkdir -p "$WILSY_HEADQUARTERS_EVIDENCE_DIR"
chmod 700 "$WILSY_HEADQUARTERS_EVIDENCE_DIR"
echo "Engineering browser evidence directory: $WILSY_HEADQUARTERS_EVIDENCE_DIR"
if [[ "$interactive" == true ]]; then
  [[ -f "$repo/tests/e2e/engineering-interactive-lab.mjs" ]] ||
    { echo "ENGINEERING_DENIED: Interactive lab source missing" >&2; exit 2; }
  if [[ "$standalone_hr" == true && ! -f "$repo/tests/e2e/engineering-hr-durable-lab.mjs" ]]; then
    echo "ENGINEERING_DENIED: Standalone HR lab source missing" >&2
    exit 2
  fi
  export WILSY_ENGINEERING_INTERACTIVE=1
fi
if [[ "$headquarters" == true ]]; then
  [[ -f "$repo/tests/e2e/headquarters-operating-workspace.browser.spec.js" ]] || {
    echo "ENGINEERING_DENIED: Headquarters browser certificate source missing" >&2
    exit 2
  }
  node tests/e2e/run-browser-cert.mjs tests/e2e/headquarters-operating-workspace.browser.spec.js
else
  node tests/e2e/run-browser-cert.mjs tests/e2e/engineering-tenant-isolation.browser.spec.js
fi
echo "Verified isolated browser test execution only. No production certification or release approval."

# ARTIFACT: tools/eos/engineering/run_isolated_browser_verification.sh
# VERSION: v1.13.0-HEADQUARTERS-FOUR-VIEWPORT-CERT
# AUTHORITY BOUNDARY: No real EOS admission, release or employment authority
# TENANT POSTURE: Synthetic fixture only; interactive HR named volume retained, CI ephemeral
# FAIL-CLOSED POSTURE: Wrong replica, missing dependencies or failed browser test blocks
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
# END OF WILSY OS SOVEREIGN ARTIFACT
