#!/usr/bin/env bash
# TITLE: WILSY EOS shared local AWS/KMS runtime bootstrap
# VERSION: v1.2.0-DIRECT-CIPC-SESSION-VERIFICATION
# AUTHORITY: Local-development process environment only; Python EOS retains all business, identity and authorization authority.
# EPITOME: Bind the established MFA and separate CIPC custody AWS identities to the calling Python EOS process before the dual launcher starts EOS.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/lib/prepare-eos-local-aws-runtime.sh
# COLLABORATION / OWNERSHIP: WILSY OS Core Engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-25.
# CHANGELOG: v1.2.0-DIRECT-CIPC-SESSION-VERIFICATION validates the dedicated CIPC profile directly with boto3 because the current API composition no longer contains the historical Founder corporate-evidence router. Exact account/role, bucket, KMS ARN, region and MFA probe gates remain fail-closed.
# COMPLIANCE: WILSY OS AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
# SECURITY / PRIVACY POSTURE: Never prints credentials or secrets; clears static AWS credentials; verifies dedicated short-lived MFA and evidence-custody identities; fails closed when stack outputs, role identity, KMS or custody probes fail.
# TENANT BOUNDARY: No tenant data is read, created or mutated by this local process bootstrap.
# AUTHORITY BOUNDARY: Local AWS/KMS runtime configuration only; no authentication, tenant authorization, IAM policy or business decisions are made.
# FINANCIAL AUTHORITY BOUNDARY: Kennel EOS remains exclusive financial execution authority.
set -euo pipefail

: "${PYTHON:?The governed EOS Python executable must be selected before sourcing this file.}"

AWS_REGION="${WILSY_GLOBAL_MFA_KMS_REGION:-af-south-1}"
AWS_ADMIN_PROFILE="${WILSY_EOS_AWS_ADMIN_PROFILE:-wilsy-legal-cert}"
AWS_RUNTIME_PROFILE="${WILSY_EOS_AWS_RUNTIME_PROFILE:-wilsy-eos-mfa-local}"
STACK_NAME="${WILSY_EOS_MFA_LOCAL_STACK_NAME:-wilsy-eos-global-principal-mfa-local-dev-v3}"

export ENV=development
export WILSY_ENV=development
export WILSY_ENGINEERING_LOCAL_TESTS_ENABLED=1

command -v aws >/dev/null 2>&1 || {
  echo "EOS_LOCAL_MFA_CONFIG_ERROR=AWS_CLI_REQUIRED" >&2
  return 2
}

KEY_ARN="$(aws cloudformation describe-stacks \
  --stack-name "$STACK_NAME" \
  --query 'Stacks[0].Outputs[?OutputKey==`LocalGlobalPrincipalMfaKeyArn`].OutputValue | [0]' \
  --output text --region "$AWS_REGION" --profile "$AWS_ADMIN_PROFILE")"

case "$KEY_ARN" in
  arn:aws:kms:"$AWS_REGION":*:key/*) ;;
  *)
    echo "EOS_LOCAL_MFA_CONFIG_ERROR=EXPECTED_KMS_KEY_ARN_NOT_FOUND" >&2
    return 2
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
    return 2
    ;;
esac
echo "EOS_LOCAL_MFA_AWS_IDENTITY=VERIFIED"

# Keep the evidence-custody identity separate from the MFA runtime identity.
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
  return 2
fi
case "$EVIDENCE_ROLE_ARN" in
  arn:aws:iam::121014832643:role/*) ;;
  *) echo "EOS_LOCAL_MFA_CONFIG_ERROR=CIPC_EVIDENCE_ROLE_INVALID" >&2; return 2 ;;
esac
case "$EVIDENCE_KMS_KEY_ARN" in
  arn:aws:kms:af-south-1:121014832643:key/*) ;;
  *) echo "EOS_LOCAL_MFA_CONFIG_ERROR=CIPC_EVIDENCE_KMS_KEY_INVALID" >&2; return 2 ;;
esac
case "$EVIDENCE_BUCKET" in
  *[!a-z0-9.-]*|"None"|"") echo "EOS_LOCAL_MFA_CONFIG_ERROR=CIPC_EVIDENCE_BUCKET_INVALID" >&2; return 2 ;;
esac
EXPECTED_EVIDENCE_ROLE_NAME="${EVIDENCE_ROLE_ARN##*/}"
if ! EVIDENCE_CALLER_ARN="$(aws sts get-caller-identity \
    --profile "$EVIDENCE_PROFILE" --region "$AWS_REGION" --query Arn --output text)"; then
  echo "EOS_LOCAL_MFA_CONFIG_ERROR=CIPC_EVIDENCE_ROLE_UNAVAILABLE" >&2
  return 2
fi
case "$EVIDENCE_CALLER_ARN" in
  "arn:aws:sts::121014832643:assumed-role/$EXPECTED_EVIDENCE_ROLE_NAME/"*) ;;
  *) echo "EOS_LOCAL_MFA_CONFIG_ERROR=CIPC_EVIDENCE_ROLE_MISMATCH" >&2; return 2 ;;
esac
export WILSY_FOUNDER_CIPC_EVIDENCE_AWS_PROFILE="$EVIDENCE_PROFILE"
export WILSY_FOUNDER_CIPC_EVIDENCE_ROLE_ARN="$EVIDENCE_ROLE_ARN"
export WILSY_FOUNDER_CIPC_EVIDENCE_BUCKET="$EVIDENCE_BUCKET"
export WILSY_FOUNDER_CIPC_EVIDENCE_KMS_KEY_ARN="$EVIDENCE_KMS_KEY_ARN"

# Verify the dedicated CIPC profile directly. The current API composition
# does not mount the historical Founder corporate-evidence router; startup
# must not import an obsolete HTTP module merely to validate AWS credentials.
if ! "$PYTHON" - <<'PY'
import os
import re

import boto3
from botocore.exceptions import BotoCoreError, ClientError

region = os.environ.get("AWS_REGION", "").strip()
bucket = os.environ.get("WILSY_FOUNDER_CIPC_EVIDENCE_BUCKET", "").strip()
kms_key = os.environ.get("WILSY_FOUNDER_CIPC_EVIDENCE_KMS_KEY_ARN", "").strip()
profile = os.environ.get("WILSY_FOUNDER_CIPC_EVIDENCE_AWS_PROFILE", "").strip()
expected_role = os.environ.get("WILSY_FOUNDER_CIPC_EVIDENCE_ROLE_ARN", "").strip()

if (
    region != "af-south-1"
    or not re.fullmatch(r"[a-z0-9][a-z0-9.-]{2,62}", bucket)
    or not re.fullmatch(r"arn:aws:kms:[a-z0-9-]+:121014832643:key/[A-Za-z0-9-]{12,}", kms_key)
    or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{1,63}", profile)
    or not re.fullmatch(r"arn:aws:iam::121014832643:role/[A-Za-z0-9+=,.@_/-]+", expected_role)
):
    raise SystemExit("CIPC_EVIDENCE_STORAGE_CONFIGURATION_INVALID")

try:
    session = boto3.Session(profile_name=profile, region_name=region)
    identity = session.client("sts").get_caller_identity()
    role_name = expected_role.split(":role/", 1)[1]
    expected_session_prefix = f"arn:aws:sts::121014832643:assumed-role/{role_name}/"
    caller = str(identity.get("Arn", ""))
    if identity.get("Account") != "121014832643" or not caller.startswith(expected_session_prefix):
        raise SystemExit("CIPC_EVIDENCE_STORAGE_IDENTITY_MISMATCH")
    client = session.client("s3")
    if client.meta.region_name != region:
        raise SystemExit("CIPC_EVIDENCE_STORAGE_REGION_MISMATCH")
except (BotoCoreError, ClientError, OSError, ValueError) as error:
    raise SystemExit("CIPC_EVIDENCE_STORAGE_IDENTITY_UNAVAILABLE") from error
PY
then
  echo "EOS_LOCAL_MFA_CONFIG_ERROR=CIPC_EVIDENCE_PYTHON_SESSION_UNAVAILABLE" >&2
  return 2
fi
echo "EOS_LOCAL_CIPC_STORAGE_IDENTITY=VERIFIED"

"$PYTHON" -m tools.eos.auth.global_principal_mfa_kms_probe

# ARTIFACT: prepare-eos-local-aws-runtime.sh
# VERSION: v1.2.0-DIRECT-CIPC-SESSION-VERIFICATION
# AUTHORITY BOUNDARY: Local AWS/KMS runtime configuration only; Python EOS retains all API and business authority.
# TENANT POSTURE: No tenant data is read or mutated.
# FAIL-CLOSED POSTURE: Missing AWS identities, stack outputs, KMS configuration, CIPC custody or cryptographic probe blocks EOS startup.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
