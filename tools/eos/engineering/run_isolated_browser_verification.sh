#!/usr/bin/env bash
# TITLE: WILSY OS Engineering Disposable Authenticated Browser Certificate
# VERSION: v1.7.1-VERIFIED-PRACTICE-RECOVERY
# AUTHORITY: Wilsy OS Core Governance
# EPITOME: Own only a dedicated synthetic browser Mongo replica, execute the
#   canonical EOS/Playwright source-readback suite, and preserve real evidence.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/run_isolated_browser_verification.sh
# COLLABORATION / OWNERSHIP: L8-8M browser test runner and Engineering verification.
# CERTIFICATION / UPDATE DATE: 2026-12-14
# CHANGELOG: v1.7.1-VERIFIED-PRACTICE-RECOVERY rejects additional exposed ports and host bind mounts before starting existing storage.
# HISTORICAL CHANGELOG: v1.7.0-VERIFIED-PRACTICE-RECOVERY selects only the two fixed synthetic profiles and resumes the exact existing local Docker container after checking volume and configured loopback binding.
# HISTORICAL CHANGELOG: v1.6.0-RESTORED-HR-ATTACHMENT attaches the exact restored December 9 synthetic database without reseeding or modifying the other durable company.
# CHANGELOG: v1.5.0-DURABLE-MANAGED-HR-STORAGE binds managed HR exclusively to the verified named durable volume; transient certification remains disposable.
# HISTORICAL CHANGELOG: v1.4.0-FOUNDER-MANAGED-HR-PRACTICE allows only an explicitly opted-in local EOS-managed HR company session, keeps disposable services alive for Founder-driven HR UI actions, and destroys owned Docker project when signaled to stop.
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
if [[ "$#" -eq 1 && "$1" == "--interactive" ]]; then
  interactive=true
elif [[ "$#" -eq 1 && "$1" == "--managed" ]]; then
  managed=true
  if [[ "${WILSY_ENGINEERING_MANAGED_HR:-}" != "1" ||
        -z "${WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE:-}" ]]; then
    echo "ENGINEERING_DENIED: Managed HR company requires explicit local EOS custody" >&2
    exit 2
  fi
elif [[ "$#" -ne 0 ]]; then
  echo "ENGINEERING_DENIED: Only --interactive or --managed are admitted" >&2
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
cleanup() {
  result=$?
  trap - EXIT INT TERM
  if [[ "$started" == true ]]; then
    docker compose -p "$project" -f "$compose" down --remove-orphans >/dev/null 2>&1 || true
  fi
  exit "$result"
}
trap cleanup EXIT INT TERM

cd "$repo"
if [[ "$managed" == true ]]; then
  # Never create, remove or reconfigure the operator's durable Mongo container.
  # Validate the configured binding before starting a stopped container.
  profile="${WILSY_ENGINEERING_HR_PROFILE:-restored}"
  case "$profile" in
    restored)
      database="wilsy_l8_8m_r3_engineering_ac76fab9213f0b8ac5ac"
      export WILSY_ENGINEERING_RESTORED_HR=1 ;;
    durable)
      database="wilsy_l8_8m_r3_engineering_7d3b9e4a0c62f815bd29"
      unset WILSY_ENGINEERING_RESTORED_HR ;;
    *) echo "ENGINEERING_DENIED: Unknown managed HR profile" >&2; exit 2 ;;
  esac
  docker_endpoint="$(docker context inspect --format '{{.Endpoints.docker.Host}}' 2>/dev/null)" ||
    { echo "ENGINEERING_DENIED: Local Docker context unavailable" >&2; exit 2; }
  [[ "$docker_endpoint" == unix://* && -z "${DOCKER_HOST:-}" ]] ||
    { echo "ENGINEERING_DENIED: Local Docker context required" >&2; exit 2; }
  docker info >/dev/null 2>&1 ||
    { echo "ENGINEERING_DENIED: Docker daemon unavailable" >&2; exit 2; }
  durable_id="$(docker inspect --format '{{.Id}}' wilsy-hr-durable-mongo 2>/dev/null)" ||
    { echo "ENGINEERING_DENIED: Durable HR container missing" >&2; exit 2; }
  [[ "$durable_id" =~ ^[a-f0-9]{64}$ ]] ||
    { echo "ENGINEERING_DENIED: Durable HR container identity unverified" >&2; exit 2; }
  durable_mount="$(docker inspect --format '{{range .Mounts}}{{if eq .Destination "/data/db"}}{{.Name}}:{{.RW}}{{end}}{{end}}' "$durable_id")"
  durable_port="$(docker inspect --format '{{range (index .HostConfig.PortBindings "27017/tcp")}}{{.HostIp}}:{{.HostPort}}{{end}}' "$durable_id")"
  durable_network="$(docker inspect --format '{{.HostConfig.NetworkMode}}' "$durable_id")"
  durable_privileged="$(docker inspect --format '{{.HostConfig.Privileged}}' "$durable_id")"
  durable_port_count="$(docker inspect --format '{{len .HostConfig.PortBindings}}' "$durable_id")"
  durable_bind_mounts="$(docker inspect --format '{{range .Mounts}}{{if eq .Type "bind"}}bind{{end}}{{end}}' "$durable_id")"
  [[ "$durable_mount" == "wilsy_hr_durable_data:true" && "$durable_port" == "127.0.0.1:27021" &&
     "$durable_network" != host && "$durable_privileged" == false &&
     "$durable_port_count" == 1 && -z "$durable_bind_mounts" ]] ||
    { echo "ENGINEERING_DENIED: Durable HR volume or loopback binding unverified" >&2; exit 2; }
  if [[ "$(docker inspect --format '{{.State.Running}}' "$durable_id")" != true ]]; then
    docker start "$durable_id" >/dev/null ||
      { echo "ENGINEERING_DENIED: Durable HR container restart failed" >&2; exit 2; }
  fi
  [[ "$(docker port "$durable_id" 27017/tcp)" == "127.0.0.1:27021" ]] ||
    { echo "ENGINEERING_DENIED: Durable HR volume or loopback binding unverified" >&2; exit 2; }
  export WILSY_ENGINEERING_BROWSER_MONGO_PORT=27021
  browser_mongo_port=27021
  export WILSY_ENGINEERING_DURABLE_HR=1
else
started=true
docker compose -p "$project" -f "$compose" up -d --wait browser-mongo
docker compose -p "$project" -f "$compose" exec -T browser-mongo \
  mongosh --quiet --eval 'rs.initiate({_id:"wilsyVendorCertRS",members:[{_id:0,host:"127.0.0.1:27017"}]})' >/dev/null

ready=false
for attempt in $(seq 1 40); do
  if docker compose -p "$project" -f "$compose" exec -T browser-mongo \
    mongosh --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -qx true; then
    ready=true; break
  fi
  sleep 1
done
[[ "$ready" == true ]] || { echo "ENGINEERING_DENIED: Browser replica set unavailable" >&2; exit 1; }

# Resolve the exact port owned by this Compose project; never guess or reuse 27020.
published="$(docker compose -p "$project" -f "$compose" port browser-mongo 27017)"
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
fi
# Verify the host-visible identity, not just container liveness.
"$python" - <<'PY'
import os
import time
from pymongo import MongoClient
from pymongo.errors import PyMongoError
port = int(os.environ["WILSY_ENGINEERING_BROWSER_MONGO_PORT"])
client = MongoClient(f"mongodb://127.0.0.1:{port}/?directConnection=true",
                     serverSelectionTimeoutMS=3000)
deadline = time.monotonic() + 30
try:
    while True:
        try:
            hello = client.admin.command("hello")
            if hello.get("setName") is not None and hello.get("setName") != "wilsyVendorCertRS":
                raise SystemExit("ENGINEERING_DENIED: Wrong browser replica set on assigned loopback port")
            if hello.get("setName") == "wilsyVendorCertRS" and hello.get("isWritablePrimary") is True:
                break
        except PyMongoError:
            pass
        if time.monotonic() >= deadline:
            raise SystemExit("ENGINEERING_DENIED: Wrong browser replica set on assigned loopback port")
        time.sleep(1)
finally:
    client.close()
PY

# Browser runner independently generates disposable EOS credentials and tenant.
export BROWSER_CERT_PYTHON="$python"
export BROWSER_CERT_MONGO_URI="mongodb://127.0.0.1:${browser_mongo_port}/${database}?replicaSet=wilsyVendorCertRS&directConnection=true"
echo "Engineering Mongo bound to loopback port ${browser_mongo_port}"
export WILSY_HEADQUARTERS_EVIDENCE_DIR="${WILSY_HEADQUARTERS_EVIDENCE_DIR:-$(mktemp -d "${TMPDIR:-/tmp}/wilsy-engineering-browser-evidence.XXXXXX")}"
mkdir -p "$WILSY_HEADQUARTERS_EVIDENCE_DIR"
chmod 700 "$WILSY_HEADQUARTERS_EVIDENCE_DIR"
echo "Engineering browser evidence directory: $WILSY_HEADQUARTERS_EVIDENCE_DIR"
if [[ "$interactive" == true ]]; then
  [[ -f "$repo/tests/e2e/engineering-interactive-lab.mjs" ]] ||
    { echo "ENGINEERING_DENIED: Interactive lab source missing" >&2; exit 2; }
  export WILSY_ENGINEERING_INTERACTIVE=1
fi
node tests/e2e/run-browser-cert.mjs tests/e2e/engineering-tenant-isolation.browser.spec.js
echo "Verified isolated browser test execution only. No production certification or release approval."

# ARTIFACT: tools/eos/engineering/run_isolated_browser_verification.sh
# VERSION: v1.7.1-VERIFIED-PRACTICE-RECOVERY
# AUTHORITY BOUNDARY: No real EOS admission, release or employment authority
# TENANT POSTURE: Synthetic managed durable storage; other certificates ephemeral
# FAIL-CLOSED POSTURE: Wrong replica, missing dependencies or failed browser test blocks
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
# END OF WILSY OS SOVEREIGN ARTIFACT
