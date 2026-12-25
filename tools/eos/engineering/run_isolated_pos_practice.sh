#!/usr/bin/env bash
# TITLE: WILSY OS Managed Disposable POS Practice Runtime
# VERSION: v1.0.0-ISOLATED-POS-PRACTICE
# AUTHORITY: Local Founder IAM via EOS lifecycle router; synthetic POS fixture only.
# TENANT: UUID-scoped disposable Mongo database; removed only with this owned Compose project.
# FINANCIAL AUTHORITY: No payment execution or settlement; Kennel EOS exclusively.
set -Eeuo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
compose="$here/docker-compose.browser-verification.yml"
python="${WILSY_ENGINEERING_PYTHON:-python3}"
if [[ "${WILSY_ENGINEERING_TEST_MODE:-}" != "isolated" ||
      "${WILSY_ENGINEERING_MANAGED_POS:-}" != "1" ||
      -z "${WILSY_ENGINEERING_POS_PRACTICE_STATE_FILE:-}" ||
      "${WILSY_ENV:-}" == "production" || "${ENV:-}" == "production" ]]; then
  echo "ENGINEERING_DENIED: Explicit isolated POS practice admission required" >&2
  exit 2
fi
[[ "$#" -eq 1 && "$1" == "--managed" ]] ||
  { echo "ENGINEERING_DENIED: Only managed POS practice execution is admitted" >&2; exit 2; }
command -v docker >/dev/null || { echo "ENGINEERING_DENIED: Docker missing" >&2; exit 2; }
docker compose version >/dev/null || { echo "ENGINEERING_DENIED: Docker Compose missing" >&2; exit 2; }
command -v "$python" >/dev/null || { echo "ENGINEERING_DENIED: Python missing" >&2; exit 2; }
command -v node >/dev/null || { echo "ENGINEERING_DENIED: Node missing" >&2; exit 2; }
[[ -f "$compose" && -f "$repo/tests/e2e/run-browser-cert.mjs" &&
   -f "$repo/tests/e2e/pos-workspace.browser.spec.js" &&
   -x "$repo/node_modules/.bin/playwright" ]] ||
  { echo "ENGINEERING_DENIED: POS browser verification dependencies missing" >&2; exit 2; }
descriptor="${WILSY_ENGINEERING_POS_PRACTICE_STATE_FILE}"
tmp_root="${TMPDIR:-/tmp}"
[[ "$descriptor" == "$tmp_root"/wilsy-pos-practice-*.json ]] ||
  { echo "ENGINEERING_DENIED: POS practice descriptor path denied" >&2; exit 2; }
project="wilsy-pos-practice-$("$python" -c 'import secrets; print(secrets.token_hex(5))')"
database="wilsy_l8_8m_r3_pos_$( "$python" -c 'import secrets; print(secrets.token_hex(10))' )"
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
[[ "$ready" == true ]] || { echo "ENGINEERING_DENIED: POS practice replica set unavailable" >&2; exit 1; }
published="$(docker compose -p "$project" -f "$compose" port browser-mongo 27017)"
if [[ ! "$published" =~ ^127[.]0[.]0[.]1:([0-9]{4,5})$ ]]; then
  echo "ENGINEERING_DENIED: POS practice Mongo is not loopback-bound" >&2; exit 2
fi
port="${BASH_REMATCH[1]}"
(( port >= 1024 && port <= 65535 )) ||
  { echo "ENGINEERING_DENIED: POS practice Mongo port out of bounds" >&2; exit 2; }
export BROWSER_CERT_PYTHON="$python"
export BROWSER_CERT_MONGO_URI="mongodb://127.0.0.1:${port}/${database}?replicaSet=wilsyVendorCertRS&directConnection=true"
export WILSY_ENGINEERING_POS_PRACTICE_STATE_FILE="$descriptor"
export WILSY_ENGINEERING_MANAGED_POS=1
export WILSY_ENGINEERING_SOURCE_REVISION="${WILSY_ENGINEERING_SOURCE_REVISION:?}"
echo "POS practice Mongo bound to owned loopback port ${port}; database is disposable."
node tests/e2e/run-browser-cert.mjs tests/e2e/pos-workspace.browser.spec.js
