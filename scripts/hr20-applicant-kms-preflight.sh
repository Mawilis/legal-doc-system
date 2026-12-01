#!/usr/bin/env bash
# TITLE: WILSY HR20 Protected Applicant KMS Deployment Preflight
# VERSION: v1.0.0-HR20-KMS-READINESS
# AUTHORITY: WILSY OS Core Governance / Platform Engineering
# EPITOME: Fail closed before admitting applicant personal information if the
#   applicant-specific KMS key is not explicitly configured and enabled.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr20-applicant-kms-preflight.sh
# COLLABORATION / OWNERSHIP: tools/eos/api/hiring_lifecycle_router.py
# CERTIFICATION / UPDATE DATE: 2026-12-01
# CHANGELOG: v1.0.0-HR20-KMS-READINESS checks dedicated KMS configuration without key creation, plaintext fallback or tenant/IAM grants.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Prints no data keys, credentials or applicant details.
# TENANT BOUNDARY: A configured key does not itself confer tenant permission.
# AUTHORITY BOUNDARY: No IAM grants, key creation or KMS policy changes.
# FINANCIAL AUTHORITY BOUNDARY: Read-only; never creates billable resources.
set -euo pipefail

region="${AWS_REGION:-}"
key="${WILSY_HR_APPLICANT_KMS_KEY_ID:-}"
if [[ -z "${region}" || -z "${key}" ]]; then
  echo "BLOCKED: Set AWS_REGION and WILSY_HR_APPLICANT_KMS_KEY_ID in the EOS runtime environment." >&2
  echo "Use a dedicated, explicitly approved applicant-profile KMS key. Do not reuse Founder corporate evidence or global MFA keys." >&2
  exit 43
fi
if ! command -v aws >/dev/null 2>&1; then
  echo "BLOCKED: AWS CLI is required to verify the configured KMS key." >&2
  exit 44
fi
state="$(aws kms describe-key --region "${region}" --key-id "${key}" --query 'KeyMetadata.KeyState' --output text)" || {
  echo "BLOCKED: Configured KMS key is not accessible in the selected AWS account/region." >&2
  exit 45
}
manager="$(aws kms describe-key --region "${region}" --key-id "${key}" --query 'KeyMetadata.KeyManager' --output text)" || exit 45
if [[ "${state}" != "Enabled" || "${manager}" != "CUSTOMER" ]]; then
  echo "BLOCKED: Applicant KMS key must be Enabled and CUSTOMER managed (observed state: ${state})." >&2
  exit 46
fi
echo "CONFIGURED: Dedicated key is customer-managed and Enabled in ${region}."
echo "Not proof of GenerateDataKey/Decrypt IAM permission, network connectivity, encrypted profile write or EOS source readback."
echo "Application admission remains fail-closed until authenticated EOS profile creation succeeds."
# ARTIFACT: scripts/hr20-applicant-kms-preflight.sh
# VERSION: v1.0.0-HR20-KMS-READINESS
# AUTHORITY BOUNDARY: Read-only KMS configuration inspection; no grant.
# TENANT POSTURE: Independent EOS authorization required.
# FAIL-CLOSED POSTURE: No insecure/plaintext fallback.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
