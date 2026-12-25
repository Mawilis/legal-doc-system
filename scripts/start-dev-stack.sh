#!/usr/bin/env bash
# TITLE: WILSY OS Kennel EOS Local Development Stack Launcher
# VERSION: v1.6.0-BOUNDED-DB-STARTUP-RETRY
# AUTHORITY: Local development process orchestration and AWS/KMS runtime bootstrap only; Kennel EOS owns API and business authority.
# EPITOME: Starts the Python EOS API and Vite presentation client while loading local non-committed environment configuration through python-dotenv.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/start-dev-stack.sh
# COLLABORATION / OWNERSHIP: WILSY OS Core Engineering.
# CERTIFICATION / UPDATE DATE: 2026-11-24.
# CHANGELOG: v1.6.0-BOUNDED-DB-STARTUP-RETRY allows the Python Kernel's bounded 90-second Atlas retry plus index bootstrap to finish before the client readiness window; authentication readiness remains a separate 30-second gate.
# CHANGELOG: v1.5.0-AUTH-PERSISTENCE-READY-PYTHON-ONLY starts only Python EOS and Vite, and requires loopback /api/auth/ready before exposing the client.
# HISTORICAL CHANGELOG: v1.3.1-NONRELOADING-PYTHON-RESTART also replaces healthy but non-reloading EOS workers from this exact checkout, preventing stale Python policy after Git sync even when an old endpoint exists.
# HISTORICAL CHANGELOG: v1.3.0-ROUTE-VERIFIED-LIVE-EOS-BOOT prevents the React hot-reload / Python stale-route split, validates the Founder API in OpenAPI, enables scoped Python reload and safely restarts only an exact matching local Uvicorn listener on the same checkout; no IAM or business command executed.
# HISTORICAL CHANGELOG: v1.3.1-NONRELOADING-PYTHON-RESTART allows up to 90 seconds
# for the Python EOS startup's independently governed index and service readiness,
# reports the 30-second mark as a slow-start observation, and still rejects an
# exited process or unhealthy listener; no HTTP client deadline is changed.
# CHANGELOG: v1.1.0-KENNEL-EOS-LOCAL-ENVIRONMENT loads repository .env for newly started EOS; previous v1.0.0-KENNEL-EOS-LOCAL-STACK started the same checkout-safe Python API and Vite processes without loading local .env.
# COMPLIANCE: WILSY OS AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
# SECURITY / PRIVACY POSTURE: .env values are not printed; static AWS credentials are cleared; short-lived profile credentials remain in the SDK/CLI profile chain.
# TENANT BOUNDARY: No tenant or membership data is read or mutated by this launcher.
# AUTHORITY BOUNDARY: Process orchestration and local AWS/KMS identity preflight only; no authentication, tenant authorization or IAM policy decisions.
# FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

LOOPBACK="127.0.0.1"
EOS_URL="http://${LOOPBACK}:9095/kernel"
AUTH_READY_URL="http://${LOOPBACK}:9095/api/auth/ready"
VITE_URL="http://${LOOPBACK}:5173/"
READY_TIMEOUT_SECONDS=180
AUTH_READY_TIMEOUT_SECONDS=30
SLOW_START_OBSERVATION_SECONDS=30
EOS_PID=""
VITE_PID=""
# An authenticated route missing from OpenAPI is a stale backend binary, not a
# reason to change IAM or to retry a Founder approval blindly.
REQUIRED_EOS_ROUTE="/api/hr/employee-relations/{relation_id}/transitions"

listener_pid() {
  lsof -tiTCP:"$1" -sTCP:LISTEN 2>/dev/null | head -n 1 || true
}

listener_cwd() {
  lsof -a -p "$1" -d cwd -Fn 2>/dev/null | awk 'substr($0, 1, 1) == "n" { print substr($0, 2); exit }'
}

if [[ -x "$ROOT_DIR/.venv/bin/python" ]]; then
  PYTHON="$ROOT_DIR/.venv/bin/python"
else
  PYTHON="$(command -v python3 || true)"
fi
if [[ -z "$PYTHON" ]]; then
  echo "[WILSY] Python runtime not found; install the project virtual environment first." >&2
  exit 1
fi
if ! command -v npm >/dev/null 2>&1; then
  echo "[WILSY] npm is required only to run the React/Vite frontend." >&2
  exit 1
fi

cleanup() {
  local pid
  for pid in "$VITE_PID" "$EOS_PID"; do
    if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
      kill -TERM "$pid" 2>/dev/null || true
    fi
  done
  for pid in "$VITE_PID" "$EOS_PID"; do
    if [[ -n "$pid" ]]; then wait "$pid" 2>/dev/null || true; fi
  done
}
trap cleanup EXIT INT TERM

is_ready() {
  curl --silent --show-error --fail --max-time 2 "$1" >/dev/null 2>&1
}

# Reuse EOS only when it inherited the governed AWS/KMS and custody environment.
# Inspect the process environment in-memory; never print credentials or values.
mfa_runtime_configured() {
  local process_id="$1"
  local process_environment
  process_environment="$(ps eww -p "$process_id" -o command= 2>/dev/null || true)"
  [[ "$process_environment" == *"WILSY_GLOBAL_MFA_KMS_PROVIDER=AWS_KMS"* ]] &&
    [[ "$process_environment" == *"AWS_PROFILE=wilsy-eos-mfa-local"* ]] &&
    [[ "$process_environment" == *"WILSY_FOUNDER_CIPC_EVIDENCE_AWS_PROFILE=wilsy-eos-cipc-custody"* ]]
}

founder_route_registered() {
  curl --silent --show-error --fail --max-time 8 "http://${LOOPBACK}:9095/openapi.json" |
    "$PYTHON" -c 'import json,sys; routes=json.load(sys.stdin).get("paths",{}); sys.exit(0 if sys.argv[1] in routes else 1)' "$REQUIRED_EOS_ROUTE" 2>/dev/null
}

start_eos() {
  echo "[WILSY] Starting Python EOS from $ROOT_DIR with live source reload."
  WILSY_EOS_PYTHON="$PYTHON" "$PYTHON" -m dotenv run -- bash -c '
    set -euo pipefail
    PYTHON="$WILSY_EOS_PYTHON"
    source scripts/lib/prepare-eos-local-aws-runtime.sh
    exec "$PYTHON" -m uvicorn tools.eos.api.server:app \
      --host 127.0.0.1 --port 9095 --reload --reload-dir tools/eos
  ' &
  EOS_PID=$!
  ready=0
  for ((second=0; second<READY_TIMEOUT_SECONDS*3; second++)); do
    if is_ready "$EOS_URL"; then ready=1; break; fi
    if ! kill -0 "$EOS_PID" 2>/dev/null; then
      echo "[WILSY] EOS exited before readiness. Inspect Python startup output above." >&2
      exit 1
    fi
    if (( second == SLOW_START_OBSERVATION_SECONDS * 3 )); then
      echo "[WILSY] EOS startup exceeded 30s; continuing bounded checks." >&2
    fi
    sleep 0.333
  done
  if [[ "$ready" -ne 1 ]]; then
    echo "[WILSY] EOS did not become ready within ${READY_TIMEOUT_SECONDS}s." >&2
    exit 1
  fi
  if ! founder_route_registered; then
    echo "[WILSY] EOS is healthy but the Founder review endpoint is not mounted. Refusing a false green runtime." >&2
    exit 1
  fi
  echo "[WILSY] Waiting for canonical EOS authentication persistence."
  auth_ready=0
  for ((second=0; second<AUTH_READY_TIMEOUT_SECONDS*3; second++)); do
    if is_ready "$AUTH_READY_URL"; then auth_ready=1; break; fi
    if ! kill -0 "$EOS_PID" 2>/dev/null; then
      echo "[WILSY] EOS exited while authentication persistence was unavailable." >&2
      exit 1
    fi
    sleep 0.333
  done
  if [[ "$auth_ready" -ne 1 ]]; then
    echo "[WILSY] Authentication persistence did not become ready within ${AUTH_READY_TIMEOUT_SECONDS}s. Vite was not started; inspect the sanitised [KENNEL_DB] diagnostics." >&2
    exit 1
  fi
  echo "[WILSY] Python EOS and authentication persistence are ready; starting the Vite presentation client."
}

EOS_LISTENER="$(listener_pid 9095)"
if [[ -n "$EOS_LISTENER" ]]; then
  EOS_CWD="$(listener_cwd "$EOS_LISTENER")"
  if [[ "$EOS_CWD" != "$ROOT_DIR" ]]; then
    echo "[WILSY] Port 9095 belongs to a different checkout ($EOS_CWD); refusing to reuse or terminate it." >&2
    exit 1
  fi
  if ! is_ready "$EOS_URL"; then
    echo "[WILSY] Existing EOS is unhealthy. Stop the old server before starting the stack." >&2
    exit 1
  fi
  EOS_COMMAND="$(ps -p "$EOS_LISTENER" -o command= 2>/dev/null || true)"
  if founder_route_registered && [[ "$EOS_COMMAND" == *"--reload"* ]] && mfa_runtime_configured "$EOS_LISTENER"; then
    echo "[WILSY] Existing Python EOS has the current Founder route, live source reload and governed local AWS/KMS runtime."
  else
    # An old non-reloading server can expose yesterday's routes while silently
    # serving yesterday's Python policy. Always replace it, even if healthy.
    # This is why Git pull + Vite hot reload alone was insufficient.
    if [[ "$EOS_COMMAND" != *"uvicorn tools.eos.api.server:app"* ]]; then
      echo "[WILSY] EOS API route missing, but listener is not a verified local Uvicorn command; refusing to kill PID $EOS_LISTENER." >&2
      echo "[WILSY] Stop the old backend manually and run npm run dev again." >&2
      exit 1
    fi
    echo "[WILSY] Existing local EOS is stale (missing route, source reload or governed AWS/KMS runtime); stopping only this checkout's verified Uvicorn listener."
    kill -TERM "$EOS_LISTENER"
    for ((attempt=0; attempt<50; attempt++)); do
      if [[ -z "$(listener_pid 9095)" ]]; then break; fi
      sleep 0.2
    done
    if [[ -n "$(listener_pid 9095)" ]]; then
      echo "[WILSY] Old EOS did not release port 9095; stop it manually. No force-kill performed." >&2
      exit 1
    fi
    start_eos
  fi
else
  start_eos
fi

VITE_LISTENER="$(listener_pid 5173)"
if [[ -n "$VITE_LISTENER" ]]; then
  VITE_CWD="$(listener_cwd "$VITE_LISTENER")"
  if [[ "$VITE_CWD" != "$ROOT_DIR/client" ]]; then
    echo "[WILSY] Port 5173 belongs to a different frontend checkout ($VITE_CWD); stop that process before starting this checkout." >&2
    exit 1
  fi
  if ! is_ready "$VITE_URL"; then
    echo "[WILSY] Vite listener from this checkout is not healthy; refusing to start a duplicate." >&2
    exit 1
  fi
  echo "[WILSY] Reusing this checkout's existing Vite frontend at $VITE_URL"
  if [[ -n "$EOS_PID" ]]; then
    wait "$EOS_PID"
  else
    while true; do sleep 3600; done
  fi
else
  echo "[WILSY] Starting React/Vite presentation client."
  npm --prefix client run dev -- --host "$LOOPBACK" &
  VITE_PID=$!
  wait "$VITE_PID"
fi
# ARTIFACT: start-dev-stack.sh
# VERSION: v1.6.0-BOUNDED-DB-STARTUP-RETRY
# AUTHORITY BOUNDARY: Local process orchestration and verified local AWS/KMS process bootstrap only; Python EOS remains API authority.
# TENANT POSTURE: No tenant-scoped persistence or authorization is performed.
# FAIL-CLOSED POSTURE: No cryptographic fallback is created.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
