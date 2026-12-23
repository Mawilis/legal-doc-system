#!/usr/bin/env bash
# TITLE: WILSY EOS shared local AWS/KMS runtime bootstrap
# VERSION: v1.0.0-DUAL-STARTUP-SHARED-MFA-CUSTODY
# AUTHORITY: Local-development process environment only; EOS retains all authority.
# EPITOME: Bind the existing dedicated MFA and CIPC custody AWS identities to the
#          calling EOS process before either supported local launcher starts it.
# SECURITY: No static credentials, secrets, tenant records or Mongo data are read or printed.
# FAIL-CLOSED: Missing stacks, unexpected roles, unavailable KMS or custody fail startup.
# Usage: source this file from a governed local EOS launcher after dotenv loading.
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

# Verify boto3 sees the dedicated CIPC role in this exact EOS process.
if ! "$PYTHON" - <<'PY'
from tools.eos.api.founder_corporate_evidence_router import _s3
client, bucket, kms_key = _s3()
assert client.meta.region_name == "af-south-1"
assert bucket and kms_key
PY
then
  echo "EOS_LOCAL_MFA_CONFIG_ERROR=CIPC_EVIDENCE_PYTHON_SESSION_UNAVAILABLE" >&2
  return 2
fi
echo "EOS_LOCAL_CIPC_STORAGE_IDENTITY=VERIFIED"

"$PYTHON" -m tools.eos.auth.global_principal_mfa_kms_probe
