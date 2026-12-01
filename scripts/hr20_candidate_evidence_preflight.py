#!/usr/bin/env python3
"""
TITLE: WILSY HR20 candidate evidence AWS runtime preflight
VERSION: v1.3.0-HR20-CANONICAL-KMS-ARN
AUTHORITY: Read-only identity and infrastructure metadata; no business command.
EPITOME: Report the exact running evidence principal, S3 bucket, KMS key, and
         fail-closed misconfiguration without exposing private data.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr20_candidate_evidence_preflight.py
COLLABORATION: candidate_evidence_upload_router.py, AWS production CloudFormation.
DATE: 2026-12-01
CHANGELOG: v1.3.0-HR20-CANONICAL-KMS-ARN requires the exact dedicated key ARN from CloudFormation outputs to match S3 HeadObject custody comparisons.
HISTORICAL CHANGELOG: v1.2.0-HR20-STRICT-RESOURCE-POLICY requires an exact provisioned key identity, bound SSE-KMS and an explicit TLS-deny policy.
COMPLIANCE: POPIA 19, GDPR 32; no candidate data, no secret disclosure.
SECURITY: Never writes to S3, KMS, IAM, Mongo or .env. Read-only metadata checks.
TENANT: No application identity is loaded and no tenant is accessed.
AUTHORITY: Not proof of an authenticated candidate upload or stage transition.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError

ACCOUNT = "121014832643"
REGION = "af-south-1"
EXPECTED_BUCKET = "wilsy-hr-candidate-evidence-121014832643-af-south-1"
EXPECTED_ALIAS = "alias/wilsy/hr-candidate-evidence-production"
CONFIG_KEYS = (
    "WILSY_HR_CANDIDATE_EVIDENCE_S3_BUCKET",
    "WILSY_HR_CANDIDATE_EVIDENCE_S3_REGION",
    "WILSY_HR_CANDIDATE_EVIDENCE_S3_KMS_KEY_ID",
)


def config() -> dict[str, str]:
    """Inspect env files only when explicitly present; environment wins."""
    env_file = Path(__file__).resolve().parent.parent / ".env"
    values: dict[str, str] = {}
    if env_file.is_file():
        try:
            from dotenv import dotenv_values
        except ImportError:
            print("BLOCKED: python-dotenv unavailable; no implicit .env evaluation")
            return {key: os.getenv(key, "").strip() for key in CONFIG_KEYS}
        # Does not evaluate shell commands, log values or write the file.
        values = {key: str(value or "").strip() for key, value in dotenv_values(env_file).items() if key in CONFIG_KEYS}
    return {key: os.getenv(key, values.get(key, "")).strip() for key in CONFIG_KEYS}


def main() -> int:
    values = config()
    missing = [key for key in CONFIG_KEYS if not values[key]]
    if missing:
        print("BLOCKED: Missing EOS configuration keys: " + ", ".join(missing))
        return 2
    bucket = values[CONFIG_KEYS[0]]
    region = values[CONFIG_KEYS[1]]
    key_id = values[CONFIG_KEYS[2]]
    if region != REGION or bucket != EXPECTED_BUCKET:
        print("BLOCKED: Runtime evidence region/bucket do not match isolated HR20 production custody")
        return 2
    if not key_id.startswith(f"arn:aws:kms:{REGION}:{ACCOUNT}:key/"):
        print("BLOCKED: Configure the exact production KMS key ARN from CloudFormation EvidenceKmsKeyArn, not an alias")
        return 2
    session = boto3.Session(region_name=REGION)
    try:
        identity = session.client("sts").get_caller_identity()
        print("AWS caller ARN:", identity.get("Arn", "<unavailable>"))
        if identity.get("Account") != ACCOUNT:
            print("BLOCKED: AWS account mismatch")
            return 3
        s3 = session.client("s3")
        kms = session.client("kms")
        loc = s3.get_bucket_location(Bucket=bucket)
        version = s3.get_bucket_versioning(Bucket=bucket)
        access = s3.get_public_access_block(Bucket=bucket)["PublicAccessBlockConfiguration"]
        encryption = s3.get_bucket_encryption(Bucket=bucket)["ServerSideEncryptionConfiguration"]["Rules"]
        key = kms.describe_key(KeyId=key_id)["KeyMetadata"]
        dedicated = kms.describe_key(KeyId=EXPECTED_ALIAS)["KeyMetadata"]
        policy = s3.get_bucket_policy(Bucket=bucket)["Policy"]
    except (ClientError, BotoCoreError, ValueError) as exc:
        code = exc.response.get("Error", {}).get("Code", "AWS_ERROR") if isinstance(exc, ClientError) else type(exc).__name__
        print("BLOCKED: AWS metadata preflight failed:", code)
        return 4
    checks = {
        "Bucket region": loc.get("LocationConstraint") == REGION,
        "S3 versioning": version.get("Status") == "Enabled",
        "Public access block": all(access.get(flag) is True for flag in (
            "BlockPublicAcls", "BlockPublicPolicy", "IgnorePublicAcls", "RestrictPublicBuckets"
        )),
        "Default SSE-KMS bound to dedicated key": any(
            rule.get("ApplyServerSideEncryptionByDefault", {}).get("SSEAlgorithm") == "aws:kms"
            and rule.get("ApplyServerSideEncryptionByDefault", {}).get("KMSMasterKeyID") in (
                dedicated.get("Arn"), dedicated.get("KeyId"), EXPECTED_ALIAS
            )
            for rule in encryption
        ),
        "KMS customer key": key.get("KeyManager") == "CUSTOMER" and key.get("KeyState") == "Enabled",
        "Exact production key identity": key.get("KeyId") == dedicated.get("KeyId")
            and key.get("Arn") == key_id
            and key.get("Arn", "").startswith(f"arn:aws:kms:{REGION}:{ACCOUNT}:key/"),
        "Bucket policy denies insecure transport": any(
            statement.get("Effect") == "Deny"
            and "s3:*" in ([statement.get("Action")] if isinstance(statement.get("Action"), str) else statement.get("Action", []))
            and statement.get("Condition", {}).get("Bool", {}).get("aws:SecureTransport") in (False, "false")
            for statement in json.loads(policy).get("Statement", [])
        ),
    }
    for name, passed in checks.items():
        print(("PASS" if passed else "BLOCKED") + ": " + name)
    if not all(checks.values()):
        return 5
    print("METADATA PASS ONLY: No evidence uploaded, no custody proved, no candidate stage changed.")
    print("Do not assign the local applicant-KMS role to an evidence workload; verify the deployed taskRoleArn.")
    print("NEXT: authenticated PUT receipt, same-version GET digest, Mongo custody and transition readback.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# ARTIFACT: scripts/hr20_candidate_evidence_preflight.py
# VERSION: v1.3.0-HR20-CANONICAL-KMS-ARN
# AUTHORITY BOUNDARY: Read-only AWS metadata; cannot confer provider or EOS authority.
# TENANT POSTURE: Does not read tenant or candidate records.
# FAIL-CLOSED POSTURE: Missing or divergent bucket, key or TLS policy blocks.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
