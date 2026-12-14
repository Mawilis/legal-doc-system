#!/usr/bin/env bash
# TITLE: WILSY OS Kennel EOS Local Development Stack Launcher
# VERSION: v1.4.0-CANONICAL-MFA-STACK-ADMISSION
# AUTHORITY: Local development process orchestration only; Kennel EOS owns API and business authority.
# EPITOME: Starts KMS-verified Python EOS through the canonical local MFA launcher and a fresh loopback Vite client; validates real Engineering source routes.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/start-dev-stack.sh
# COLLABORATION / OWNERSHIP: WILSY OS Core Engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-14.
# CHANGELOG: v1.4.0-CANONICAL-MFA-STACK-ADMISSION delegates every root development startup to the existing KMS-verified launcher, refuses occupied listeners and independently checks Engineering routes and served UI before accepting the stack.
# HISTORICAL CHANGELOG: v1.3.1-NONRELOADING-PYTHON-RESTART also replaces healthy but non-reloading EOS workers from this exact checkout, preventing stale Python policy after Git sync even when an old endpoint exists.
# HISTORICAL CHANGELOG: v1.3.0-ROUTE-VERIFIED-LIVE-EOS-BOOT prevents the React hot-reload / Python stale-route split, validates the Founder API in OpenAPI, enables scoped Python reload and safely restarts only an exact matching local Uvicorn listener on the same checkout; no IAM or business command executed.
# HISTORICAL CHANGELOG: v1.3.1-NONRELOADING-PYTHON-RESTART allows up to 90 seconds
# for the Python EOS startup's independently governed index and service readiness,
# reports the 30-second mark as a slow-start observation, and still rejects an
# exited process or unhealthy listener; no HTTP client deadline is changed.
# CHANGELOG: v1.1.0-KENNEL-EOS-LOCAL-ENVIRONMENT loads repository .env for newly started EOS; previous v1.0.0-KENNEL-EOS-LOCAL-STACK started the same checkout-safe Python API and Vite processes without loading local .env.
# COMPLIANCE: WILSY OS AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
# SECURITY / PRIVACY POSTURE: .env values are not printed; AWS credentials remain in the SDK credential chain.
# TENANT BOUNDARY: No tenant or membership data is read or mutated by this launcher.
# AUTHORITY BOUNDARY: Process orchestration only; no authentication or IAM decisions.
# FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
LOOPBACK=127.0.0.1
EOS_URL="http://${LOOPBACK}:9095"
VITE_URL="http://${LOOPBACK}:5173"
EOS_PID=""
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
for command in node lsof curl git bash; do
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
for port in 9095 5173; do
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

cleanup() {
  local pid
  # Terminate only processes this invocation launched; never kill existing
  # listeners, Docker, MongoDB, AWS resources or another checkout.
  for pid in "$VITE_PID" "$EOS_PID"; do
    if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
      kill -TERM "$pid" 2>/dev/null || true
    fi
  done
  for pid in "$VITE_PID" "$EOS_PID"; do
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
  "$PYTHON" -c 'import json,sys; paths=json.load(sys.stdin).get("paths",{}); required={"/api/hr/hiring/founder-interview-plans/pending-decisions","/api/engineering/local-tests/verification","/api/engineering/local-tests/hr-company"}; sys.exit(0 if required <= paths.keys() else 1)'; then
  echo "WILSY_LOCAL_STACK_DENIED=ENGINEERING_OR_FOUNDER_ROUTE_MISSING" >&2
  exit 1
fi
echo "WILSY_LOCAL_EOS_ROUTES=VERIFIED"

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
  if ! kill -0 "$EOS_PID" 2>/dev/null || ! kill -0 "$VITE_PID" 2>/dev/null; then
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
while kill -0 "$EOS_PID" 2>/dev/null && kill -0 "$VITE_PID" 2>/dev/null; do
  sleep 1
done
echo "WILSY_LOCAL_STACK_STOPPED=OWNED_RUNTIME_EXITED" >&2
exit 1

# ARTIFACT: start-dev-stack.sh
# VERSION: v1.4.0-CANONICAL-MFA-STACK-ADMISSION
# AUTHORITY BOUNDARY: Local process orchestration only; Python EOS remains API authority.
# TENANT POSTURE: No tenant-scoped persistence or authorization is performed.
# FAIL-CLOSED POSTURE: Canonical MFA startup, free ports, required routes and served Engineering source mandatory; no cryptographic fallback.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
