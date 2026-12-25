#!/usr/bin/env bash
# TITLE: WILSY EOS shared local AWS/KMS runtime bootstrap
# VERSION: v1.1.0-RESTORED-SHARED-MFA-CUSTODY
# AUTHORITY: Local-development process environment only; Python EOS retains all business, identity and authorization authority.
# EPITOME: Bind the established MFA and separate CIPC custody AWS identities to the calling Python EOS process before the dual launcher starts EOS.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/lib/prepare-eos-local-aws-runtime.sh
# COLLABORATION / OWNERSHIP: WILSY OS Core Engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-25.
# CHANGELOG: v1.1.0-RESTORED-SHARED-MFA-CUSTODY restores the exact shared bootstrap implementation previously introduced in 6839140cc31f6bd5d16859abe48d61c50d1281d4, which the current Python-only dual launcher references but whose file was omitted from this branch. Runtime identity, KMS, CIPC custody and probe semantics are preserved.
# COMPLIANCE: WILSY OS AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
# SECURITY / PRIVACY POSTURE: Never prints credentials or secrets; clears static AWS credentials; verifies dedicated short-lived MFA and evidence-custody identities; fails closed when stack outputs, role identity, KMS or custody probes fail.
# TENANT BOUNDARY: No tenant data is read, created or mutated by this local process bootstrap.
# AUTHORITY BOUNDARY: Local AWS/KMS runtime configuration only; no authentication, tenant authorization, IAM policy or business decisions are made.
# FINANCIAL AUTHORITY BOUNDARY: Kennel EOS remains exclusive financial execution authority.
set -euo pipefail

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

# ARTIFACT: prepare-eos-local-aws-runtime.sh
# VERSION: v1.1.0-RESTORED-SHARED-MFA-CUSTODY
# AUTHORITY BOUNDARY: Local AWS/KMS runtime configuration only; Python EOS retains all API and business authority.
# TENANT POSTURE: No tenant data is read or mutated.
# FAIL-CLOSED POSTURE: Missing AWS identities, stack outputs, KMS configuration, CIPC custody or cryptographic probe blocks EOS startup.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
