#!/usr/bin/env bash
# TITLE: WILSY OS Engineering Disposable Real-Mongo Verification Command
# VERSION: v1.1.1-EXACT-HOST-REPLICA-PREFLIGHT
# CHANGELOG: v1.1.1-EXACT-HOST-REPLICA-PREFLIGHT reserves dedicated Engineering loopback port 27019 to avoid conflicting with existing Projects verification on port 27018, without permitting production Mongo connections.
# AUTHORITY: WILSY OS Core Governance
# EPITOME: Launch temporary isolated Mongo, verify replica-set primary,
#   execute allowlisted synthetic suite and remove only its own Docker project.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/run_isolated_mongo_verification.sh
# COLLABORATION / OWNERSHIP: Engineering source-owned test runners and Mongo fixtures.
# CERTIFICATION / UPDATE DATE: 2026-12-08
# CHANGELOG: v1.1.1-EXACT-HOST-REPLICA-PREFLIGHT provides a single
#   fail-closed local Mac/CI command without touching the live Mongo port 27017.
# CHANGELOG: v1.1.1-EXACT-HOST-REPLICA-PREFLIGHT verifies exactly the host-visible port 27019 replica set and writable primary with PyMongo before the transaction suite; never trusts an in-container readiness check alone.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Disposable test-only credentials-free Mongo on 127.0.0.1:27019.
# TENANT BOUNDARY: No live tenant data, identities or credentials.
# AUTHORITY BOUNDARY: Running tests is not an EOS business or IAM command.
# FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
set -Eeuo pipefail

here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
compose="$here/docker-compose.verification.yml"

if [[ "${WILSY_ENV:-}" == "production" || "${ENV:-}" == "production" ]]; then
  echo "ENGINEERING_DENIED: Production runtime environment selected" >&2
  exit 2
fi

if [[ "${1:-}" == "--list" ]]; then
  WILSY_ENGINEERING_TEST_MODE=isolated "${WILSY_ENGINEERING_PYTHON:-python3}" \
    "$here/isolated_verification_runner.py" --list
  exit $?
fi

if [[ "${1:-}" != "--suite" || -z "${2:-}" || "$#" -ne 2 ]]; then
  echo "Usage: bash tools/eos/engineering/run_isolated_mongo_verification.sh --suite interview-mongo" >&2
  echo "Or: bash tools/eos/engineering/run_isolated_mongo_verification.sh --list" >&2
  exit 2
fi
if [[ "$2" != "interview-mongo" ]]; then
  echo "ENGINEERING_DENIED: This disposable Mongo command runs only interview-mongo." >&2
  echo "Use isolated_verification_runner.py for other allowlisted unit suites." >&2
  exit 2
fi
command -v docker >/dev/null || { echo "ENGINEERING_DENIED: Docker missing" >&2; exit 2; }
docker compose version >/dev/null || { echo "ENGINEERING_DENIED: Docker Compose plugin missing" >&2; exit 2; }
command -v "${WILSY_ENGINEERING_PYTHON:-python3}" >/dev/null || { echo "ENGINEERING_DENIED: Python missing" >&2; exit 2; }
[[ -f "$compose" ]] || { echo "ENGINEERING_DENIED: Verification compose missing" >&2; exit 2; }

# Unique Docker project and ephemeral tmpfs: no persistent DB volume.
project="wilsy-engver-$("${WILSY_ENGINEERING_PYTHON:-python3}" -c 'import secrets; print(secrets.token_hex(5))')"
started=false
cleanup() {
  code=$?
  if [[ "$started" == true ]]; then
    docker compose -p "$project" -f "$compose" down --remove-orphans >/dev/null 2>&1 || true
  fi
  exit "$code"
}
trap cleanup EXIT INT TERM

cd "$repo"
started=true
docker compose -p "$project" -f "$compose" up -d --wait engineering-mongo

# Initiate only the dedicated container's replica set.
docker compose -p "$project" -f "$compose" exec -T engineering-mongo \
  mongosh --quiet --eval 'rs.initiate({_id:"wilsyEngineeringVerificationRS",members:[{_id:0,host:"127.0.0.1:27017"}]})' >/dev/null

ready=false
for attempt in $(seq 1 40); do
  if docker compose -p "$project" -f "$compose" exec -T engineering-mongo \
    mongosh --quiet --eval 'db.hello().isWritablePrimary' 2>/dev/null | grep -qx true; then
    ready=true
    break
  fi
  sleep 1
done
if [[ "$ready" != true ]]; then
  echo "ENGINEERING_DENIED: Isolated replica-set primary unavailable" >&2
  exit 1
fi

# Host-side preflight: the test process and the readiness check must observe
# the identical isolated replica set over the published loopback port.
"${WILSY_ENGINEERING_PYTHON:-python3}" - <<'PY'
from pymongo import MongoClient
from pymongo.errors import PyMongoError
client = MongoClient("mongodb://127.0.0.1:27019/?directConnection=true",
                     serverSelectionTimeoutMS=3000)
try:
    observed = client.admin.command("hello")
    if observed.get("setName") != "wilsyEngineeringVerificationRS" or observed.get("isWritablePrimary") is not True:
        raise SystemExit("ENGINEERING_DENIED: Host Mongo not the exact isolated writable replica set")
finally:
    client.close()
PY

# Never propagate user-provided Mongo URI to this verified test.
export WILSY_ENGINEERING_TEST_MODE=isolated
"${WILSY_ENGINEERING_PYTHON:-python3}" "$here/isolated_verification_runner.py" \
  --suite interview-mongo \
  --mongo-uri 'mongodb://127.0.0.1:27019/?replicaSet=wilsyEngineeringVerificationRS&directConnection=true'

# ARTIFACT: tools/eos/engineering/run_isolated_mongo_verification.sh
# VERSION: v1.1.1-EXACT-HOST-REPLICA-PREFLIGHT
# AUTHORITY BOUNDARY: Local isolated test-only execution, no production permission
# TENANT POSTURE: Ephemeral test database, no tenant grants
# FAIL-CLOSED POSTURE: Dedicated loopback Mongo and unique disposable Docker project
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
# END OF WILSY OS SOVEREIGN ARTIFACT
