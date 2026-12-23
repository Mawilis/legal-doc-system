#!/usr/bin/env bash
# TITLE: WILSY OS Kennel EOS Local Development Stack Launcher
# VERSION: v2.0.0-HR21-READONLY-CALENDAR-FORWARDER
# AUTHORITY: Local development process orchestration only; Kennel EOS owns API and business authority.
# EPITOME: Renews and verifies the dedicated AWS session before KMS-verified Python EOS and a fresh loopback Vite client; validates real Engineering source routes.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/start-dev-stack.sh
# COLLABORATION / OWNERSHIP: WILSY OS Core Engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-18.
# CHANGELOG: v1.8.0-MANAGED-AWS-CREDENTIAL-SCOPE preserves the legitimate AWS CLI configuration through login, STS, MFA/KMS and CIPC admission while marking the isolated HR provider cloud-denied; no global AWS config is hidden before authentication.
# CHANGELOG: v1.8.1-MANAGED-AWS-CREDENTIAL-SCOPE includes the required admin authentication source in the restored loopback Mongo URI consumed by the canonical MFA launcher.
# CHANGELOG: v2.0.0-HR21-READONLY-CALENDAR-FORWARDER starts the database-free exact-route HR calendar forwarder beside canonical EOS, owns its lifecycle and certifies that its unauthenticated probe reaches canonical EOS without changing business state.
# HISTORICAL CHANGELOG: v1.9.0-AUTHORITY-SOURCE-SEPARATION keeps EOS authentication and tenant authority on the governed canonical MONGODB_URI while passing the restored practice Mongo URI only to the explicitly cloud-denied evidence provider; the isolated practice database never becomes the Founder identity source.
# HISTORICAL CHANGELOG: v1.8.2-MANAGED-AWS-CREDENTIAL-SCOPE passed an explicit trusted-durable marker only after exact named-volume, loopback-port, replica-set and database admission; generic unauthenticated Mongo targets remain denied.
# HISTORICAL CHANGELOG: v1.7.0-MANAGED-HR-DURABLE-ADMISSION discovers the explicitly restored HR practice state and exact named Mongo volume, binds the child EOS process to its verified loopback replica set, and requires candidate-evidence provider readiness before reporting the stack READY.
# HISTORICAL CHANGELOG: v1.6.0-ENGINEERING-GIT-ROUTE-ADMISSION requires the new local Git observation route at startup while preserving AWS, MFA and exact frontend source verification.
# HISTORICAL CHANGELOG: v1.5.0-AWS-LOGIN-AND-IDENTITY-ADMISSION renews the dedicated AWS login every invocation, independently verifies the administrator account and exact local MFA role, and preserves all existing KMS and live source gates.
# HISTORICAL CHANGELOG: v1.4.0-CANONICAL-MFA-STACK-ADMISSION delegates every root development startup to the existing KMS-verified launcher, refuses occupied listeners and independently checks Engineering routes and served UI before accepting the stack.
# HISTORICAL CHANGELOG: v1.3.1-NONRELOADING-PYTHON-RESTART also replaces healthy but non-reloading EOS workers from this exact checkout, preventing stale Python policy after Git sync even when an old endpoint exists.
# HISTORICAL CHANGELOG: v1.3.0-ROUTE-VERIFIED-LIVE-EOS-BOOT prevents the React hot-reload / Python stale-route split, validates the Founder API in OpenAPI, enables scoped Python reload and safely restarts only an exact matching local Uvicorn listener on the same checkout; no IAM or business command executed.
# HISTORICAL CHANGELOG: v1.3.1-NONRELOADING-PYTHON-RESTART allows up to 90 seconds
# for the Python EOS startup's independently governed index and service readiness,
# reports the 30-second mark as a slow-start observation, and still rejects an
# exited process or unhealthy listener; no HTTP client deadline is changed.
# CHANGELOG: v1.1.0-KENNEL-EOS-LOCAL-ENVIRONMENT loads repository .env for newly started EOS; previous v1.0.0-KENNEL-EOS-LOCAL-STACK started the same checkout-safe Python API and Vite processes without loading local .env.
# COMPLIANCE: WILSY OS AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
# SECURITY / PRIVACY POSTURE: Clears inherited static credential variables, never echoes secret material, and uses dedicated AWS CLI profiles and the canonical SDK credential chain.
# TENANT BOUNDARY: No tenant or membership data is read or mutated by this launcher.
# AUTHORITY BOUNDARY: Process orchestration only; no authentication or IAM decisions.
# FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
LOOPBACK=127.0.0.1
EOS_URL="http://${LOOPBACK}:9095"
SIDECAR_URL="http://${LOOPBACK}:9096"
VITE_URL="http://${LOOPBACK}:5173"
EOS_PID=""
SIDECAR_PID=""
VITE_PID=""
READY_TIMEOUT_SECONDS=180

if [[ -x "$ROOT_DIR/.venv/bin/python" ]]; then
  PYTHON="$ROOT_DIR/.venv/bin/python"
else
  PYTHON="$(command -v python3 || true)"
fi
if [[ -z "$PYTHON" ]]; then
  echo "WILSY_LOCAL_STACK_DENIED=PYTHON_REQUIRED" >&2
  exit 2
fi
for command in node lsof curl git bash aws; do
  command -v "$command" >/dev/null 2>&1 || {
    echo "WILSY_LOCAL_STACK_DENIED=MISSING_TOOL ($command)" >&2
    exit 2
  }
done
if [[ ! -f "$ROOT_DIR/scripts/start-eos-local-mfa.sh" ]]; then
  echo "WILSY_LOCAL_STACK_DENIED=CANONICAL_MFA_LAUNCHER_MISSING" >&2
  exit 2
fi

# No reuse or termination of a listener whose runtime credentials and source
# revision cannot be established. In particular, a healthy kernel endpoint
# does not establish MFA/KMS readiness or prove the correct checkout.
for port in 9095 9096 5173; do
  if lsof -nP -iTCP:"$port" -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "WILSY_LOCAL_STACK_DENIED=PORT_ALREADY_OCCUPIED ($port). Stop that server in its own terminal." >&2
    exit 2
  fi
done

REVISION="$(git rev-parse HEAD)"
if [[ -n "${WILSY_EXPECTED_SOURCE_REVISION:-}" ]]; then
  if [[ ! "$WILSY_EXPECTED_SOURCE_REVISION" =~ ^[a-f0-9]{40}$ ||
        "$REVISION" != "$WILSY_EXPECTED_SOURCE_REVISION" ]] ||
        [[ -n "$(git status --porcelain --untracked-files=normal)" ]]; then
    echo "WILSY_LOCAL_STACK_DENIED=EXPECTED_CLEAN_REVISION_MISMATCH" >&2
    exit 2
  fi
fi
echo "WILSY_LOCAL_SOURCE_REVISION=$REVISION"

# A restored Founder HR practice is a durable, synthetic certification scope.
# When its private descriptor is present, this launcher must bind the exact
# running named-volume Mongo instance rather than silently inheriting Atlas
# from repository dotenv. The validation is read-only and prints no URI,
# credentials, key material, candidate data or tenant identifier.
MANAGED_HR_RUNTIME=0
USER_HOME="${HOME:-}"
export USER_HOME
RESTORED_HR_STATE="${USER_HOME}/.wilsy-restored-hr-practice/state.json"
if [[ -f "$RESTORED_HR_STATE" ]]; then
  if ! command -v docker >/dev/null 2>&1; then
    echo "WILSY_LOCAL_STACK_DENIED=CANDIDATE_EVIDENCE_DURABLE_MONGO_TOOL_REQUIRED" >&2
    exit 2
  fi
  if ! durable_binding="$("$PYTHON" - "$RESTORED_HR_STATE" <<'PY'
import json
import os
import re
import subprocess
import sys
from pathlib import Path

state_path = Path(sys.argv[1])
try:
    state = json.loads(state_path.read_text(encoding="utf-8"))
    database = state.get("database_name", "")
    tenant = state.get("tenant_id", "")
    if not re.fullmatch(r"wilsy_l8_8m_r3_[A-Za-z0-9_-]{12,100}", database):
        raise ValueError("database")
    if not re.fullmatch(r"browser-tenant-[a-f0-9]{32}", tenant):
        raise ValueError("tenant")
    if state_path.stat().st_mode & 0o077:
        raise ValueError("state_permissions")
    completed = subprocess.run(
        ["docker", "inspect", "wilsy-hr-durable-mongo"],
        check=True, capture_output=True, text=True,
    )
    container = json.loads(completed.stdout)[0]
    if container.get("State", {}).get("Status") != "running":
        raise ValueError("container")
    host_config = container.get("HostConfig", {})
    if host_config.get("Privileged") or host_config.get("Binds"):
        raise ValueError("container_mounts")
    mounts = {
        item.get("Name")
        for item in container.get("Mounts", [])
        if item.get("Destination") == "/data/db"
        and item.get("Type") == "volume"
        and item.get("RW") is True
    }
    if mounts != {"wilsy_hr_durable_data"}:
        raise ValueError("durable_volume")
    ports = container.get("NetworkSettings", {}).get("Ports", {}).get("27017/tcp")
    if ports != [{"HostIp": "127.0.0.1", "HostPort": "27021"}]:
        raise ValueError("loopback_port")
    uri = f"mongodb://127.0.0.1:27021/{database}?replicaSet=wilsyVendorCertRS&directConnection=true"
    from pymongo import MongoClient
    client = MongoClient(uri, serverSelectionTimeoutMS=3000, directConnection=True)
    try:
        hello = client.admin.command("hello")
        if hello.get("setName") != "wilsyVendorCertRS" or not hello.get("isWritablePrimary"):
            raise ValueError("mongo_primary")
    finally:
        client.close()
    root = Path(os.environ.get("USER_HOME", "")) / ".wilsy-restored-hr-practice" / "candidate-evidence"
    if not root.is_dir() or root.stat().st_mode & 0o077:
        raise ValueError("custody_root")
    print(database + "\t" + tenant + "\twilsyVendorCertRS")
except (OSError, ValueError, KeyError, IndexError, json.JSONDecodeError, subprocess.SubprocessError):
    sys.exit(1)
PY
)"; then
    echo "WILSY_LOCAL_STACK_DENIED=CANDIDATE_EVIDENCE_DURABLE_MONGO_ADMISSION_FAILED" >&2
    exit 2
  fi
  IFS=$'\t' read -r DURABLE_HR_DATABASE DURABLE_HR_TENANT DURABLE_HR_REPLICA_SET <<<"$durable_binding"
  if [[ -z "$DURABLE_HR_DATABASE" || -z "$DURABLE_HR_TENANT" || -z "$DURABLE_HR_REPLICA_SET" ]]; then
    echo "WILSY_LOCAL_STACK_DENIED=CANDIDATE_EVIDENCE_DURABLE_MONGO_SCOPE_INVALID" >&2
    exit 2
  fi
  if [[ "${MONGODB_URI:-}" == *"/${DURABLE_HR_DATABASE}"* ]]; then
    echo "WILSY_LOCAL_STACK_DENIED=AUTHORITY_DATABASE_REBOUND_TO_ISOLATED_HR" >&2
    exit 2
  fi
  export WILSY_LOCAL_MONGO_REPLICA_SET="${DURABLE_HR_REPLICA_SET}"
  export WILSY_HR_CANDIDATE_EVIDENCE_MONGODB_URI="mongodb://127.0.0.1:27021/${DURABLE_HR_DATABASE}?replicaSet=${DURABLE_HR_REPLICA_SET}&directConnection=true&authSource=admin"
  export WILSY_ENGINEERING_TEST_MODE=isolated
  export WILSY_ENGINEERING_MANAGED_HR=1
  export WILSY_ENGINEERING_DURABLE_HR=1
  export WILSY_ENGINEERING_RESTORED_HR=1
  export WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER=isolated_local_aesgcm_v1
  export WILSY_HR_CANDIDATE_EVIDENCE_CLOUD_ACCESS=DENIED
  export WILSY_HR_CANDIDATE_EVIDENCE_ROOT="${USER_HOME}/.wilsy-restored-hr-practice/candidate-evidence"
  export WILSY_HR_CANDIDATE_EVIDENCE_DATABASE="${DURABLE_HR_DATABASE}"
  export WILSY_HR_CANDIDATE_EVIDENCE_TENANT="${DURABLE_HR_TENANT}"
  # Preserve AWS configuration for the authorized login, STS, MFA/KMS and
  # CIPC checks. The isolated HR provider is denied cloud custody by its
  # explicit provider marker; it does not need or receive a second AWS chain.
  export AWS_EC2_METADATA_DISABLED=true
  unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN AWS_SECURITY_TOKEN
  MANAGED_HR_RUNTIME=1
  echo "WILSY_LOCAL_HR_DURABLE_MONGO=VERIFIED"
  echo "WILSY_LOCAL_HR_CANDIDATE_EVIDENCE_SCOPE=VERIFIED"
fi

# The AWS login is deliberately foreground and interactive. Never start
# EOS or Vite using a stale, unverified or unrelated AWS credential chain.
set +x
if ! "$PYTHON" - <<'PY'
import os
import sys
sys.exit(1 if any(os.getenv(key, "").strip().lower() in {"production", "prod"}
                  for key in ("ENV", "WILSY_ENV")) else 0)
PY
then
  echo "WILSY_LOCAL_STACK_DENIED=PRODUCTION_ENVIRONMENT_NOT_ALLOWED" >&2
  exit 2
fi
# These values must agree with the child MFA launcher. No implicit profile
# substitution or alternate account/region is permitted for this local stack.
if [[ "${WILSY_EOS_AWS_ADMIN_PROFILE:-wilsy-legal-cert}" != "wilsy-legal-cert" ||
      "${WILSY_EOS_AWS_RUNTIME_PROFILE:-wilsy-eos-mfa-local}" != "wilsy-eos-mfa-local" ||
      "${WILSY_GLOBAL_MFA_KMS_REGION:-af-south-1}" != "af-south-1" ]]; then
  echo "WILSY_LOCAL_STACK_DENIED=AWS_LOCAL_PROFILE_OR_REGION_MISMATCH" >&2
  exit 2
fi
unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN AWS_SECURITY_TOKEN
export AWS_REGION=af-south-1
export AWS_DEFAULT_REGION=af-south-1
export AWS_PAGER=""
export WILSY_EOS_AWS_ADMIN_PROFILE=wilsy-legal-cert
export WILSY_EOS_AWS_RUNTIME_PROFILE=wilsy-eos-mfa-local
export WILSY_GLOBAL_MFA_KMS_REGION=af-south-1

echo "[WILSY] Renewing the dedicated AWS administrator login (complete browser authentication if prompted)."
if ! aws login --profile wilsy-legal-cert --region af-south-1; then
  echo "WILSY_LOCAL_STACK_DENIED=AWS_LOGIN_FAILED" >&2
  exit 2
fi
echo "WILSY_LOCAL_AWS_LOGIN=PASSED"

verify_aws_identity() {
  local profile="$1"
  local identity_kind="$2"
  # Parse the very STS response used for display; no separate unverified
  # account or ARN claim is accepted. Only identity metadata is printed.
  if ! aws sts get-caller-identity --profile "$profile" --region af-south-1 \
      --query '{Account:Account,Arn:Arn}' --output json |
    "$PYTHON" -c '
import json
import sys
try:
    identity = json.load(sys.stdin)
    account = identity.get("Account")
    arn = identity.get("Arn", "")
    if account != "121014832643" or not isinstance(arn, str):
        raise ValueError
    if sys.argv[1] == "admin":
        allowed = (arn.startswith("arn:aws:iam::121014832643:user/") or
                   arn.startswith("arn:aws:sts::121014832643:assumed-role/") or
                   arn.startswith("arn:aws:sts::121014832643:federated-user/"))
    else:
        prefix = "arn:aws:sts::121014832643:assumed-role/wilsy-eos-global-mfa-local-development/"
        allowed = arn.startswith(prefix) and len(arn) > len(prefix)
    if not allowed:
        raise ValueError
    print("Account: " + account)
    print("ARN: " + arn)
except (ValueError, TypeError, AttributeError):
    sys.exit(1)
' "$identity_kind"; then
    echo "WILSY_LOCAL_STACK_DENIED=AWS_IDENTITY_UNVERIFIED ($profile)" >&2
    return 1
  fi
}
echo "[WILSY] Verifying AWS administrator identity."
verify_aws_identity wilsy-legal-cert admin || exit 2
echo "WILSY_LOCAL_AWS_ADMIN_IDENTITY=VERIFIED"
echo "[WILSY] Verifying the dedicated EOS development role."
verify_aws_identity wilsy-eos-mfa-local runtime || exit 2
echo "WILSY_LOCAL_AWS_RUNTIME_IDENTITY=VERIFIED"

cleanup() {
  local pid
  # Terminate only processes this invocation launched; never kill existing
  # listeners, Docker, MongoDB, AWS resources or another checkout.
  for pid in "$VITE_PID" "$SIDECAR_PID" "$EOS_PID"; do
    if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
      kill -TERM "$pid" 2>/dev/null || true
    fi
  done
  for pid in "$VITE_PID" "$SIDECAR_PID" "$EOS_PID"; do
    if [[ -n "$pid" ]]; then wait "$pid" 2>/dev/null || true; fi
  done
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

echo "[WILSY] Starting EOS through the canonical MFA/KMS launcher."
EOS_HOST="$LOOPBACK" EOS_PORT=9095 bash "$ROOT_DIR/scripts/start-eos-local-mfa.sh" &
EOS_PID=$!
ready=0
deadline=$((SECONDS+READY_TIMEOUT_SECONDS))
while (( SECONDS < deadline )); do
  if ! kill -0 "$EOS_PID" 2>/dev/null; then
    echo "WILSY_LOCAL_STACK_DENIED=EOS_MFA_STARTUP_FAILED" >&2
    exit 1
  fi
  if curl -fsS --max-time 3 "$EOS_URL/api/kernel" >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 1
done
if [[ "$ready" != 1 ]]; then
  echo "WILSY_LOCAL_STACK_DENIED=EOS_READINESS_TIMEOUT" >&2
  exit 1
fi
if ! curl -fsS --max-time 15 "$EOS_URL/openapi.json" |
  "$PYTHON" -c 'import json,sys; paths=json.load(sys.stdin).get("paths",{}); required={"/api/hr/hiring/founder-interview-plans/pending-decisions","/api/engineering/local-tests/verification","/api/engineering/local-tests/hr-company","/api/engineering/local-tests/pos-company","/api/engineering/local-tests/git"}; sys.exit(0 if required <= paths.keys() else 1)'; then
  echo "WILSY_LOCAL_STACK_DENIED=ENGINEERING_OR_FOUNDER_ROUTE_MISSING" >&2
  exit 1
fi
echo "WILSY_LOCAL_EOS_ROUTES=VERIFIED"
if [[ "$MANAGED_HR_RUNTIME" == 1 ]]; then
  if ! provider_readiness="$(curl -fsS --max-time 30 "$EOS_URL/api/hr/hiring/provider-readiness")"; then
    echo "WILSY_LOCAL_STACK_DENIED=CANDIDATE_EVIDENCE_PROVIDER_READINESS_FAILED" >&2
    exit 1
  fi
  if ! PROVIDER_READINESS="$provider_readiness" "$PYTHON" - <<'PY'
import json
import os
import sys
try:
    payload = json.loads(os.environ["PROVIDER_READINESS"])
    required = {
        "status": "READY",
        "provider": "isolated_local_aesgcm_v1",
        "database_binding": "verified",
        "tenant_binding": "verified",
        "encryption_key_custody": "verified",
        "storage_readback": "verified",
    }
    raise SystemExit(0 if all(payload.get(key) == value for key, value in required.items()) else 1)
except (KeyError, TypeError, json.JSONDecodeError):
    raise SystemExit(1)
PY
  then
    echo "WILSY_LOCAL_STACK_DENIED=CANDIDATE_EVIDENCE_PROVIDER_READINESS_FAILED" >&2
    exit 1
  fi
  echo "WILSY_LOCAL_CANDIDATE_EVIDENCE_PROVIDER=READY"
fi

# The calendar sidecar is a database-free read-only HTTP forwarder. It owns no
# Mongo connection, token store, provider worker or command route. Probe with
# synthetic IDs and no bearer: only canonical EOS 401/403 proves the request
# traversed the allowlisted adapter; no HR record is created or changed.
echo "[WILSY] Starting the read-only HR calendar forwarder."
WILSY_HR_CALENDAR_SIDECAR_TENANT="browser-tenant-fcdedcd5a1404402a13d216f94cd339a" \
WILSY_HR_CALENDAR_SIDECAR_ORIGIN="http://localhost:5173" \
  "$PYTHON" -m uvicorn tools.eos.engineering.isolated_calendar_sidecar:app \
  --host "$LOOPBACK" --port 9096 &
SIDECAR_PID=$!
ready=0
deadline=$((SECONDS+30))
while (( SECONDS < deadline )); do
  if ! kill -0 "$SIDECAR_PID" 2>/dev/null || ! kill -0 "$EOS_PID" 2>/dev/null; then
    echo "WILSY_LOCAL_STACK_DENIED=HR_CALENDAR_FORWARDER_STARTUP_FAILED" >&2
    exit 1
  fi
  status="$(curl -sS --max-time 3 -o /dev/null -w '%{http_code}' \
    "$SIDECAR_URL/api/hr/hiring/candidates/CND-AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/interviews/IVS-BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB/calendar-events" \
    -H "X-Tenant-ID: browser-tenant-fcdedcd5a1404402a13d216f94cd339a" \
    -H "Origin: http://localhost:5173" || true)"
  if [[ "$status" == "401" || "$status" == "403" ]]; then
    ready=1
    break
  fi
  sleep 1
done
if [[ "$ready" != 1 ]]; then
  echo "WILSY_LOCAL_STACK_DENIED=HR_CALENDAR_FORWARDER_EOS_HANDOFF_UNVERIFIED" >&2
  exit 1
fi
echo "WILSY_LOCAL_HR_CALENDAR_FORWARDER=VERIFIED"

# Start a fresh Vite instance from the same checkout. Keep the shell's parent
# as the Vite process so cleanup does not leave an unrelated npm child behind.
(
  cd "$ROOT_DIR/client"
  exec node node_modules/vite/bin/vite.js --force --host "$LOOPBACK" --port 5173 --strictPort
) &
VITE_PID=$!
ready=0
deadline=$((SECONDS+READY_TIMEOUT_SECONDS))
while (( SECONDS < deadline )); do
  if ! kill -0 "$EOS_PID" 2>/dev/null || ! kill -0 "$SIDECAR_PID" 2>/dev/null || ! kill -0 "$VITE_PID" 2>/dev/null; then
    echo "WILSY_LOCAL_STACK_DENIED=OWNED_RUNTIME_EXITED" >&2
    exit 1
  fi
  if curl -fsS --max-time 3 "$VITE_URL/" >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 1
done
if [[ "$ready" != 1 ]]; then
  echo "WILSY_LOCAL_STACK_DENIED=VITE_READINESS_TIMEOUT" >&2
  exit 1
fi
if ! curl -fsS --max-time 30 "$VITE_URL/src/components/workspaces/WilsyHeadquartersWorkspace.jsx" |
  "$PYTHON" -c 'import sys; source=sys.stdin.read(); sys.exit(0 if "TenantEngineeringWork" in source and "allComponents" in source else 1)'; then
  echo "WILSY_LOCAL_STACK_DENIED=ENGINEERING_FRONTEND_SOURCE_UNVERIFIED" >&2
  exit 1
fi
echo "WILSY_LOCAL_ENGINEERING_FRONTEND=VERIFIED"
echo "WILSY_LOCAL_STACK=READY_FOR_AUTHENTICATED_BROWSER_TEST"
echo "[WILSY] Open http://localhost:5173/headquarters?section=engineering"
# A failed child must terminate the other owned child; no background restart
# loop masks a crash or bypasses the canonical MFA admission.
while kill -0 "$EOS_PID" 2>/dev/null && kill -0 "$SIDECAR_PID" 2>/dev/null && kill -0 "$VITE_PID" 2>/dev/null; do
  sleep 1
done
echo "WILSY_LOCAL_STACK_STOPPED=OWNED_RUNTIME_EXITED" >&2
exit 1

# ARTIFACT: start-dev-stack.sh
# VERSION: v2.0.0-HR21-READONLY-CALENDAR-FORWARDER
# AUTHORITY BOUNDARY: Local process orchestration only; Python EOS remains API authority.
# TENANT POSTURE: No tenant-scoped persistence or authorization is performed.
# FAIL-CLOSED POSTURE: AWS login, exact account/role, canonical MFA startup, free ports, durable restored-HR Mongo/provider readiness when present, canonical EOS, database-free read-only calendar forwarder, required routes and served Engineering source mandatory; no cryptographic fallback.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
