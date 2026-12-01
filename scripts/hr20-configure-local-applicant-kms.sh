#!/usr/bin/env bash
# TITLE: WILSY HR20 Local Protected Applicant KMS Activation
# VERSION: v1.0.0-HR20-LOCAL-APPLICANT-KMS-ACTIVATION
# AUTHORITY: WILSY OS Platform Engineering / Local EOS configuration
# EPITOME: Verify exact connected AWS account, dedicated encrypted applicant
#   KMS roundtrip and save nonsecret local EOS environment configuration.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr20-configure-local-applicant-kms.sh
# COLLABORATION / OWNERSHIP: HR20 KMS CloudFormation, protected applicant registry and local EOS launcher.
# CERTIFICATION / UPDATE DATE: 2026-12-01
# CHANGELOG: v1.0.0-HR20-LOCAL-APPLICANT-KMS-ACTIVATION activates only the provisioned
#   customer-managed nonproduction KMS alias after real caller-bound Encrypt/Decrypt
#   certification; never starts a duplicate EOS server or writes credentials.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Uses synthetic bytes; saves only key alias and region.
# TENANT BOUNDARY: Key readiness cannot grant any tenant access.
# AUTHORITY BOUNDARY: Never alters AWS IAM or local EOS identity.
# FINANCIAL AUTHORITY BOUNDARY: Two bounded KMS calls; no resource creation.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
REGION="af-south-1"
ALIAS="alias/wilsy/hr-applicant-profiles"
ACCOUNT="121014832643"
PYTHON="$ROOT/.venv/bin/python"
if [[ ! -x "$PYTHON" ]]; then
  echo "[HR20] BLOCKED: project Python virtual environment is missing." >&2; exit 3
fi
echo "[HR20] Verifying the local AWS credential chain and encrypted applicant custody…"
AWS_REGION="$REGION" WILSY_HR_APPLICANT_KMS_KEY_ID="$ALIAS" WILSY_HR20_EXPECTED_AWS_ACCOUNT="$ACCOUNT" "$PYTHON" - <<'PY'
import hashlib
import os
import boto3

region = os.environ["AWS_REGION"]
alias = os.environ["WILSY_HR_APPLICANT_KMS_KEY_ID"]
expected = os.environ["WILSY_HR20_EXPECTED_AWS_ACCOUNT"]
caller = boto3.client("sts", region_name=region).get_caller_identity()
if caller.get("Account") != expected:
    raise SystemExit("[HR20] BLOCKED: AWS credential chain selects the wrong account.")
kms = boto3.client("kms", region_name=region)
key = kms.describe_key(KeyId=alias)["KeyMetadata"]
if key.get("KeyState") != "Enabled" or key.get("KeyManager") != "CUSTOMER":
    raise SystemExit("[HR20] BLOCKED: dedicated applicant KMS key unavailable.")
context = {
    "tenant_scope_sha3_512": hashlib.sha3_512(b"HR20-LOCAL-CERT-SYNTHETIC-TENANT").hexdigest(),
    "profile_scope_sha3_512": hashlib.sha3_512(b"HR20-LOCAL-CERT-SYNTHETIC-PROFILE").hexdigest(),
    "requisition_scope_sha3_512": hashlib.sha3_512(b"HR20-LOCAL-CERT-SYNTHETIC-REQUISITION").hexdigest(),
    "schema": "wilsy.hr.applicant_profile.v1",
}
message = b"WILSY-HR20-LOCAL-SYNTHETIC-ENCRYPTION-CERTIFICATION"
encrypted = kms.encrypt(KeyId=alias, Plaintext=message, EncryptionContext=context)
decrypted = kms.decrypt(CiphertextBlob=encrypted["CiphertextBlob"], EncryptionContext=context)
if decrypted.get("Plaintext") != message:
    raise SystemExit("[HR20] BLOCKED: local KMS Encrypt/Decrypt roundtrip mismatch.")
print("[HR20] PASS: AWS caller, key state and real synthetic Encrypt/Decrypt roundtrip.")
PY

# The repository launcher uses python-dotenv on .env. Store only a public
# regional identifier and alias; no private credentials are persisted here.
"$PYTHON" - <<'PY'
from pathlib import Path
import os
import tempfile

path = Path(".env")
entries = {
    "AWS_REGION": "af-south-1",
    "WILSY_HR_APPLICANT_KMS_KEY_ID": "alias/wilsy/hr-applicant-profiles",
}
text = path.read_text() if path.exists() else ""
lines = text.splitlines()
for key, value in entries.items():
    found = False
    for index, line in enumerate(lines):
        if line.lstrip().startswith(key + "="):
            lines[index] = key + "=" + value
            found = True
    if not found:
        lines.append(key + "=" + value)
fd, temporary = tempfile.mkstemp(prefix=".env.hr20.", dir=".")
try:
    with os.fdopen(fd, "w") as stream:
        stream.write("\n".join(lines) + "\n")
    os.chmod(temporary, 0o600)
    os.replace(temporary, path)
finally:
    if os.path.exists(temporary):
        os.unlink(temporary)
print("[HR20] Local .env updated with the KMS region and alias; no AWS secrets written.")
PY

if command -v lsof >/dev/null 2>&1 && lsof -tiTCP:9095 -sTCP:LISTEN >/dev/null 2>&1; then
  echo "[HR20] EOS is already listening on :9095. Stop its existing terminal/process and restart using npm run dev."
  echo "[HR20] Do not start a second EOS process. An existing process cannot inherit updated .env."
else
  echo "[HR20] No EOS listener found. Start your normal WILSY stack with npm run dev."
fi
echo "[HR20] After restart, select Add candidate and choose Recheck encryption."
echo "[HR20] No candidate admission is claimed until EOS persists an encrypted profile and readback."
# ARTIFACT: scripts/hr20-configure-local-applicant-kms.sh
# VERSION: v1.0.0-HR20-LOCAL-APPLICANT-KMS-ACTIVATION
# AUTHORITY BOUNDARY: Nonsecret local environment config only.
# TENANT POSTURE: IAM/tenant and business admission remain EOS authority.
# FAIL-CLOSED POSTURE: No write when local Encrypt/Decrypt fails.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
