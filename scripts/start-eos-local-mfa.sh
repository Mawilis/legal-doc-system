#!/usr/bin/env bash
# TITLE: WILSY EOS Local-Development Global Principal MFA Launcher
# VERSION: v1.10.0-CALENDAR-WORKER-ADMISSION
# AUTHORITY: Local-development runtime startup only; no production authority.
# EPITOME: Resolve MONGODB_URI through the canonical EOS kernel precedence (process environment first, nonproduction repository dotenv second), validate the selected target, then verify the dedicated local-development AWS identity and KMS round trip before starting Python EOS.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/start-eos-local-mfa.sh
# COLLABORATION / OWNERSHIP: Wilsy OS Core Engineering; Python EOS owns authentication, database connection and application runtime.
# CERTIFICATION OR UPDATE DATE: 2026-12-09
# CHANGELOG: v1.10.0-CALENDAR-WORKER-ADMISSION permits the existing worker only after protected configuration preflight and explicit tenant opt-in.
# HISTORICAL CHANGELOG: v1.9.0-CALENDAR-SSM-PREFLIGHT verifies existing Google configuration using the actual EOS runtime role, without logging values or blocking unrelated HR when unavailable.
# HISTORICAL CHANGELOG:
#   v1.6.0-MANAGED-HR-DURABLE-ADMISSION preserves the explicit managed-HR
#   test environment and admits the verified durable local replica-set name
#   supplied by the canonical root launcher; generic local certificates retain
#   the historical rs0 requirement.
#   v1.7.0-MANAGED-AWS-CREDENTIAL-SCOPE preserves the authorized AWS CLI
#   configuration for admin login, STS, MFA/KMS and CIPC checks while carrying
#   the explicit cloud-denied boundary for isolated HR evidence custody.
#   v1.8.0-MANAGED-AWS-CREDENTIAL-SCOPE admits only the root-launcher-proven
#   loopback named-volume Mongo exception; generic unauthenticated local URIs
#   remain rejected before AWS/KMS startup.
#   v1.5.0-LOCAL-ENGINEERING-ROUTE-ADMISSION explicitly marks the verified loopback MFA launcher as development and mounts the existing Owner-IAM-gated Engineering local test router. Rejects non-loopback listening before enabling process-based test execution; no production or cross-tenant execution route.
#   v1.4.0-CIPC-STORAGE-RUNTIME-ADMISSION binds the deployed custody bucket,
#   KMS key and dedicated assume-role profile before starting EOS, checking
#   the actual Python router session independently of the MFA runtime role.
#   v1.4.0-CIPC-STORAGE-RUNTIME-ADMISSION restores the established
#   launcher workflow by using the canonical EOS kernel resolver, preserving
#   process-environment precedence and nonproduction dotenv selection without
#   exposing the selected URI. Existing target validation and AWS/KMS gates
#   remain unchanged.
#   v1.2.3-EXPLICIT-MONGODB-TARGET corrects the URI preflight branch so valid
#   targets proceed and invalid targets fail closed before AWS/KMS startup.
#   v1.2.2-EXPLICIT-MONGODB-TARGET corrects the production-marker preflight
#   exit contract and refuses startup if either marker is production/prod.
#   v1.2.1-EXPLICIT-MONGODB-TARGET makes either production environment marker
#   fail closed even if the other marker declares a different environment.
#   v1.2.0-EXPLICIT-MONGODB-TARGET validates the canonical MONGODB_URI without
#   printing it. Loopback targets require authenticated rs0 configuration;
#   remote TLS/auth options remain owned by the URI and EOS connector.
#   v1.1.0-LOCAL-VENV-RUNTIME selects the repository .venv Python for both
#   the MFA/KMS startup probe and Uvicorn when available, avoiding an
#   incompatible host Python taking precedence; all role, identity, KMS,
#   host and port gates remain unchanged.
#   v1.0.0-LOCAL-EOS-MFA-LAUNCHER establishes a deterministic local-only
#   launcher using a dedicated AWS CLI assume-role profile, short-lived
#   credentials, a real KMS startup probe and the Python EOS Uvicorn entrypoint.
# COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
# SECURITY / PRIVACY POSTURE: Clears static AWS credential environment variables; never creates, stores or accepts static credentials; never prints Mongo URI data.
# TENANT BOUNDARY: Launcher performs no tenant or identity record operations; EOS retains all tenant scoping.
# AUTHORITY BOUNDARY: Local-development role only; database identity remains the canonical MONGODB_URI resolved by the EOS kernel, with process-environment precedence and nonproduction dotenv fallback.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution authority; Kennel EOS remains the exclusive financial execution authority.
# FAIL-CLOSED DECLARATION: Missing or structurally unsafe MONGODB_URI after canonical nonproduction resolution, production environment marker, non-loopback listener, AWS CLI, Python, KMS key ARN, expected role or KMS probe success prevents API startup.

# Reproducible local EOS launch with the dedicated local-development MFA role.
# Resolve through tools.eos.kernel.db so launcher selection matches EOS exactly:
# an explicit process value wins, otherwise nonproduction repository dotenv
# may populate the sole canonical MONGODB_URI. No alternate selector exists.
# The launcher validates only safe URI structure and local replica-set options.
# The EOS database connector remains responsible for authenticated connection,
# TLS, server identity and readiness. No database operation occurs here.
# Invoke with Bash because this governed script is distributed without an
# executable bit.

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [[ -x "$ROOT_DIR/.venv/bin/python" ]]; then
  PYTHON="$ROOT_DIR/.venv/bin/python"
else
  PYTHON="$(command -v python || true)"
fi
if [[ -z "$PYTHON" ]]; then
  echo "EOS_LOCAL_MFA_CONFIG_ERROR=PYTHON_REQUIRED" >&2
  exit 2
fi

if "$PYTHON" - <<'PY'
import os

production_markers = {"production", "prod"}
is_production = any(
    os.getenv(name, "").strip().lower() in production_markers
    for name in ("WILSY_ENV", "ENV")
)
raise SystemExit(0 if is_production else 1)
PY
then
  echo "EOS_LOCAL_MFA_CONFIG_ERROR=PRODUCTION_ENVIRONMENT_NOT_ALLOWED" >&2
  exit 2
fi

if ! MONGODB_URI="$("$PYTHON" - <<'PY'
from tools.eos.kernel.db import resolve_mongo_uri

uri = resolve_mongo_uri()
if not uri:
    raise SystemExit(1)
print(uri)
PY
)"; then
  echo "EOS_LOCAL_MFA_CONFIG_ERROR=MONGODB_URI_REQUIRED_OR_UNRESOLVABLE" >&2
  exit 2
fi
export MONGODB_URI

if "$PYTHON" - <<'PY'
import ipaddress
import os
from urllib.parse import parse_qs, urlsplit

raw_uri = os.environ.get("MONGODB_URI", "")
try:
    parsed = urlsplit(raw_uri)
    if parsed.scheme not in {"mongodb", "mongodb+srv"}:
        raise ValueError
    if not parsed.netloc or not parsed.hostname or not parsed.path.strip("/"):
        raise ValueError
    if parsed.fragment:
        raise ValueError
    # Validate each MongoDB seed host independently. urlsplit().port on
    # the complete authority incorrectly treats a seed list as one port.
    authority = parsed.netloc.rsplit("@", 1)[-1]
    seeds = authority.split(",")
    if not seeds or any(not seed for seed in seeds):
        raise ValueError
    for seed in seeds:
        seed_uri = urlsplit("mongodb://" + seed)
        if (not seed_uri.hostname or seed_uri.username or seed_uri.password
                or seed_uri.path or seed_uri.query or seed_uri.fragment):
            raise ValueError
        _ = seed_uri.port
    options = parse_qs(parsed.query, keep_blank_values=True)
    auth_mechanism = options.get("authMechanism", [""])[0].upper()
    has_authentication = bool(parsed.username) or auth_mechanism in {
        "MONGODB-AWS",
        "MONGODB-X509",
        "GSSAPI",
        "PLAIN",
    }
    trusted_durable = (
        os.environ.get("WILSY_LOCAL_MONGO_TRUSTED_DURABLE") == "1"
        and os.environ.get("WILSY_ENGINEERING_MANAGED_HR") == "1"
        and os.environ.get("WILSY_LOCAL_MONGO_REPLICA_SET") == "wilsyVendorCertRS"
    )
    if not has_authentication and not trusted_durable:
        raise ValueError

    hostname = parsed.hostname.rstrip(".").lower()
    is_loopback = hostname == "localhost"
    try:
        is_loopback = is_loopback or ipaddress.ip_address(hostname).is_loopback
    except ValueError:
        pass
    if is_loopback:
        expected_replica_set = os.environ.get("WILSY_LOCAL_MONGO_REPLICA_SET", "rs0")
        if not expected_replica_set or not expected_replica_set.replace("_", "").replace("-", "").isalnum():
            raise ValueError
        replica_set = options.get("replicaSet", [""])[0]
        auth_source = options.get("authSource", [""])[0]
        if replica_set != expected_replica_set or not auth_source:
            raise ValueError
except (TypeError, ValueError):
    raise SystemExit(1)
PY
then
  :
else
  echo "EOS_LOCAL_MFA_CONFIG_ERROR=MONGODB_URI_INVALID_OR_UNVERIFIABLE_TARGET" >&2
  exit 2
fi

# Preserve MONGODB_URI as the only database selector. Exporting the canonical
# resolver's result ensures later dotenv loading cannot change the selection.

AWS_REGION="${WILSY_GLOBAL_MFA_KMS_REGION:-af-south-1}"
AWS_ADMIN_PROFILE="${WILSY_EOS_AWS_ADMIN_PROFILE:-wilsy-legal-cert}"
AWS_RUNTIME_PROFILE="${WILSY_EOS_AWS_RUNTIME_PROFILE:-wilsy-eos-mfa-local}"
STACK_NAME="${WILSY_EOS_MFA_LOCAL_STACK_NAME:-wilsy-eos-global-principal-mfa-local-dev-v3}"
HOST="${EOS_HOST:-127.0.0.1}"
PORT="${EOS_PORT:-9095}"

# This launcher is the governed LOCAL Engineering verification entrypoint.
# The router is mounted at EOS construction only when all three flags exist;
# MFA-only bootstrap previously omitted them and returned HTTP 404.
# Never expose process-based Engineering tests on a LAN listener.
if [[ "$HOST" != "127.0.0.1" ]]; then
  echo "EOS_LOCAL_MFA_CONFIG_ERROR=ENGINEERING_LOOPBACK_LISTENER_REQUIRED" >&2
  exit 2
fi
export ENV=development
if [[ "${WILSY_ENGINEERING_MANAGED_HR:-}" == "1" ]]; then
  # Managed restored-HR custody is a synthetic, explicitly isolated test
  # environment. The provider adapter requires this marker and will refuse
  # admission if any credential-bearing or production marker is present.
  export WILSY_ENV=test
else
  export WILSY_ENV=development
fi
export WILSY_ENGINEERING_LOCAL_TESTS_ENABLED=1
if [[ "${WILSY_ENGINEERING_MANAGED_HR:-}" == "1" &&
      "${WILSY_HR_CANDIDATE_EVIDENCE_CLOUD_ACCESS:-}" != "DENIED" ]]; then
  echo "EOS_LOCAL_MFA_CONFIG_ERROR=HR_EVIDENCE_CLOUD_ACCESS_BOUNDARY_REQUIRED" >&2
  exit 2
fi
if [[ "${WILSY_ENGINEERING_MANAGED_HR:-}" == "1" &&
      ("${AWS_SHARED_CREDENTIALS_FILE:-}" == "/dev/null" ||
       "${AWS_CONFIG_FILE:-}" == "/dev/null") ]]; then
  echo "EOS_LOCAL_MFA_CONFIG_ERROR=AWS_CONFIGURATION_HIDDEN_BEFORE_AUTHENTICATION" >&2
  exit 2
fi

command -v aws >/dev/null 2>&1 || {
  echo "EOS_LOCAL_MFA_CONFIG_ERROR=AWS_CLI_REQUIRED" >&2
  exit 2
}

KEY_ARN="$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query 'Stacks[0].Outputs[?OutputKey==`LocalGlobalPrincipalMfaKeyArn`].OutputValue | [0]' \
  --output text --region "$AWS_REGION" --profile "$AWS_ADMIN_PROFILE")"

case "$KEY_ARN" in
  arn:aws:kms:"$AWS_REGION":*:key/*) ;;
  *)
    echo "EOS_LOCAL_MFA_CONFIG_ERROR=EXPECTED_KMS_KEY_ARN_NOT_FOUND" >&2
    exit 2
    ;;
esac

unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN
export AWS_PROFILE="$AWS_RUNTIME_PROFILE"
export AWS_REGION
export AWS_DEFAULT_REGION="$AWS_REGION"
export WILSY_GLOBAL_MFA_KMS_PROVIDER="AWS_KMS"
export WILSY_GLOBAL_MFA_KMS_KEY_ID="$KEY_ARN"
export WILSY_GLOBAL_MFA_KMS_REGION="$AWS_REGION"
unset WILSY_GLOBAL_MFA_KMS_DECRYPT_KEY_IDS

CALLER_ARN="$(aws sts get-caller-identity --query Arn --output text --region "$AWS_REGION")"
case "$CALLER_ARN" in
  arn:aws:sts::*:assumed-role/wilsy-eos-global-mfa-local-development/*) ;;
  *)
    echo "EOS_LOCAL_MFA_CONFIG_ERROR=UNEXPECTED_AWS_RUNTIME_IDENTITY" >&2
    exit 2
    ;;
esac

echo "EOS_LOCAL_MFA_AWS_IDENTITY=VERIFIED"
# Bind the isolated corporate-evidence role to this EOS process, even when
# the launcher was started from a different terminal or login environment.
# The existing MFA AWS_PROFILE is retained and never gains S3 custody rights.
EVIDENCE_STACK="wilsy-founder-cipc-evidence-custody"
EVIDENCE_PROFILE="wilsy-eos-cipc-custody"
evidence_output() {
  aws cloudformation describe-stacks \
    --stack-name "$EVIDENCE_STACK" \
    --query "Stacks[0].Outputs[?OutputKey==\`$1\`].OutputValue | [0]" \
    --output text --region "$AWS_REGION" --profile "$AWS_ADMIN_PROFILE"
}
if ! EVIDENCE_ROLE_ARN="$(evidence_output EvidenceRuntimeRoleArn)" ||
   ! EVIDENCE_BUCKET="$(evidence_output EvidenceBucket)" ||
   ! EVIDENCE_KMS_KEY_ARN="$(evidence_output EvidenceKmsKeyArn)"; then
  echo "EOS_LOCAL_MFA_CONFIG_ERROR=CIPC_CUSTODY_STACK_OUTPUTS_UNAVAILABLE" >&2
  exit 2
fi
case "$EVIDENCE_ROLE_ARN" in
  arn:aws:iam::121014832643:role/*) ;;
  *) echo "EOS_LOCAL_MFA_CONFIG_ERROR=CIPC_EVIDENCE_ROLE_INVALID" >&2; exit 2 ;;
esac
case "$EVIDENCE_KMS_KEY_ARN" in
  arn:aws:kms:af-south-1:121014832643:key/*) ;;
  *) echo "EOS_LOCAL_MFA_CONFIG_ERROR=CIPC_EVIDENCE_KMS_KEY_INVALID" >&2; exit 2 ;;
esac
case "$EVIDENCE_BUCKET" in
  *[!a-z0-9.-]*|"None"|"") echo "EOS_LOCAL_MFA_CONFIG_ERROR=CIPC_EVIDENCE_BUCKET_INVALID" >&2; exit 2 ;;
esac
EXPECTED_EVIDENCE_ROLE_NAME="${EVIDENCE_ROLE_ARN##*/}"
if ! EVIDENCE_CALLER_ARN="$(aws sts get-caller-identity \
    --profile "$EVIDENCE_PROFILE" --region "$AWS_REGION" --query Arn --output text)"; then
  echo "EOS_LOCAL_MFA_CONFIG_ERROR=CIPC_EVIDENCE_ROLE_UNAVAILABLE" >&2
  exit 2
fi
case "$EVIDENCE_CALLER_ARN" in
  "arn:aws:sts::121014832643:assumed-role/$EXPECTED_EVIDENCE_ROLE_NAME/"*) ;;
  *) echo "EOS_LOCAL_MFA_CONFIG_ERROR=CIPC_EVIDENCE_ROLE_MISMATCH" >&2; exit 2 ;;
esac
export WILSY_FOUNDER_CIPC_EVIDENCE_AWS_PROFILE="$EVIDENCE_PROFILE"
export WILSY_FOUNDER_CIPC_EVIDENCE_ROLE_ARN="$EVIDENCE_ROLE_ARN"
export WILSY_FOUNDER_CIPC_EVIDENCE_BUCKET="$EVIDENCE_BUCKET"
export WILSY_FOUNDER_CIPC_EVIDENCE_KMS_KEY_ARN="$EVIDENCE_KMS_KEY_ARN"

# Verify boto3 sees the dedicated role in this exact child process without
# attempting to register a CIPC document or touching MongoDB.
if ! "$PYTHON" - <<'PY'
from tools.eos.api.founder_corporate_evidence_router import _s3
client, bucket, kms_key = _s3()
assert client.meta.region_name == "af-south-1"
assert bucket and kms_key
PY
then
  echo "EOS_LOCAL_MFA_CONFIG_ERROR=CIPC_EVIDENCE_PYTHON_SESSION_UNAVAILABLE" >&2
  exit 2
fi
echo "EOS_LOCAL_CIPC_STORAGE_IDENTITY=VERIFIED"

# Canonical local role only; disposable launchers do not enter this path.
CALENDAR_WORKER_REQUESTED="${WILSY_HR21_CALENDAR_WORKER_ENABLED:-0}"
export WILSY_HR21_CALENDAR_WORKER_ENABLED=0
export WILSY_HR21_CALENDAR_CONFIG_SOURCE="${WILSY_HR21_CALENDAR_CONFIG_SOURCE:-SSM}"
if [[ "$WILSY_HR21_CALENDAR_CONFIG_SOURCE" == "SSM" ]]; then
  if "$PYTHON" - <<'PY'
from tools.eos.api.interview_calendar_oauth_router import _provider_config, _calendar_setting
import boto3
try:
    _provider_config("GOOGLE")
    key = _calendar_setting("WILSY_HR21_CALENDAR_KMS_KEY_ID")
    response = boto3.client("kms").encrypt(KeyId=key, Plaintext=b"wilsy-calendar-readiness")
    decoded = boto3.client("kms").decrypt(KeyId=key, CiphertextBlob=response["CiphertextBlob"])
    if decoded.get("Plaintext") != b"wilsy-calendar-readiness":
        raise ValueError("roundtrip")
except Exception:
    raise SystemExit(1) from None
PY
  then
    echo "EOS_LOCAL_CALENDAR_SSM_CONFIG=VERIFIED"
    if [[ "$CALENDAR_WORKER_REQUESTED" == "1" && "${WILSY_HR21_CALENDAR_WORKER_TENANT:-}" == "WILSYTENANT-4CD2FZ4O" ]]; then
      export WILSY_HR21_CALENDAR_WORKER_ENABLED=1
    fi
  else
    echo "EOS_LOCAL_CALENDAR_SSM_CONFIG=UNAVAILABLE (calendar operations remain fail-closed)" >&2
  fi
fi

"$PYTHON" -m tools.eos.auth.global_principal_mfa_kms_probe
exec "$PYTHON" -m uvicorn tools.eos.api.server:app --host "$HOST" --port "$PORT"

# ARTIFACT: scripts/start-eos-local-mfa.sh
# VERSION: v1.10.0-CALENDAR-WORKER-ADMISSION
# AUTHORITY BOUNDARY: Local-development KMS identity verification and Python EOS startup only; MONGODB_URI remains the sole database connection authority and is selected through the canonical kernel resolver.
# TENANT POSTURE: No tenant, membership, factor or session state is created by the launcher.
# FAIL-CLOSED POSTURE: Missing or unverifiable canonical database target, non-loopback listener and failed local AWS identity/KMS validation prevent API startup.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
