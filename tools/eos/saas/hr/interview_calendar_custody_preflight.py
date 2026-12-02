"""TITLE: WILSY HR21 read-only OAuth custody readiness check.
VERSION: v1.2.1-HR21-PYTHON-SYNTAX-REPAIR
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Check actual MongoDB majority-write capability and KMS key metadata
without creating calendar records, retrieving OAuth secrets or claiming consent.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_calendar_custody_preflight.py
COLLABORATION / OWNERSHIP: EOS DB kernel, HR21 connection registry and AWS KMS.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.2.1-HR21-PYTHON-SYNTAX-REPAIR repairs malformed Python imports introduced by escaped newline characters and restores executable diagnostics.
HISTORICAL CHANGELOG: v1.2.0-HR21-KMS-ERROR-PRECISION surfaces safe KMS service error category instead of undifferentiated key unavailable, retaining isolated source and tenant checks.\nHISTORICAL CHANGELOG: v1.1.0-HR21-STANDALONE-SOURCE-CLASSIFICATION initializes canonical EOS Mongo in standalone invocation and distinguishes missing boto3, AWS region, Mongo and KMS without exposing source data.\nHISTORICAL CHANGELOG: v1.0.0-HR21-MONGO-KMS-CUSTODY-PREFLIGHT adds non-mutating
source diagnostics and emits bounded, non-sensitive readiness codes.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Never prints Mongo URI, AWS key ARN, tokens,
client IDs or secrets and does not encrypt/decrypt any real material.
TENANT BOUNDARY: No tenant records are read or changed.
AUTHORITY BOUNDARY: Diagnostic cannot grant IAM, consent or provider connectivity.
FINANCIAL AUTHORITY BOUNDARY: No financial execution.
"""
from __future__ import annotations

import os
from typing import Any
from tools.eos.saas.hr.interview_calendar_kms_roundtrip import classify_aws_kms_error


def inspect_custody(*, database: Any, kms_client: Any, key_id: str
                    ) -> dict[str, object]:
    """Return a deliberately bounded metadata-only result.

    Replica-set primary/majority-write availability is checked without a write.
    KMS key existence and Enabled state are metadata checks only; cryptographic
    use still requires actual IAM authorization at the transaction boundary.
    """
    failures: list[str] = []
    if database is None:
        failures.append("CALENDAR_MONGO_UNAVAILABLE")
    else:
        try:
            hello = database.client.admin.command("hello")
            if not hello.get("isWritablePrimary"):
                failures.append("CALENDAR_MONGO_PRIMARY_UNAVAILABLE")
            if not hello.get("setName"):
                failures.append("CALENDAR_MONGO_REPLICA_SET_REQUIRED")
        except Exception:
            failures.append("CALENDAR_MONGO_UNAVAILABLE")
    if not isinstance(key_id, str) or not key_id.strip():
        failures.append("CALENDAR_KMS_KEY_NOT_CONFIGURED")
    elif kms_client is None:
        failures.append("CALENDAR_KMS_UNAVAILABLE")
    else:
        try:
            result = kms_client.describe_key(KeyId=key_id)["KeyMetadata"]
            if result.get("KeyState") != "Enabled":
                failures.append("CALENDAR_KMS_KEY_NOT_ENABLED")
            if result.get("KeyUsage") != "ENCRYPT_DECRYPT":
                failures.append("CALENDAR_KMS_KEY_USAGE_INVALID")
            if result.get("KeyManager") != "CUSTOMER":
                failures.append("CALENDAR_KMS_CUSTOMER_KEY_REQUIRED")
        except Exception as error:
            failures.append(classify_aws_kms_error(error))
    return {
        "status": "READY_FOR_AUTHORIZED_CUSTODY_TEST" if not failures else "NOT_READY",
        "failures": sorted(set(failures)),
        "token_write_verified": False,
        "provider_connection_verified": False,
    }


def main() -> int:
    """Initialize the real EOS connector in this process and classify sources.

    The API process's existing MongoDB connection cannot be inherited by a
    separate CLI process. No ambient healthy localhost server is assumed.
    The diagnostic makes metadata calls but no tenant or calendar writes.
    """
    failures: list[str] = []
    database = None
    try:
        from tools.eos.kernel.db import connect_db, get_database
        success, _ = connect_db()
        if success:
            database = get_database()
        else:
            failures.append("CALENDAR_MONGO_CONNECT_FAILED")
    except ImportError:
        failures.append("CALENDAR_MONGO_DRIVER_UNAVAILABLE")
    except Exception:
        failures.append("CALENDAR_MONGO_CONNECT_FAILED")
    kms_client = None
    try:
        import boto3
    except ImportError:
        failures.append("CALENDAR_AWS_SDK_UNAVAILABLE")
    else:
        try:
            region = (
                os.environ.get("AWS_REGION")
                or os.environ.get("AWS_DEFAULT_REGION")
                or "af-south-1"
            )
            kms_client = boto3.client("kms", region_name=region)
        except Exception:
            failures.append("CALENDAR_AWS_KMS_CLIENT_UNAVAILABLE")
    result = inspect_custody(
        database=database,
        kms_client=kms_client,
        key_id=os.environ.get("WILSY_HR21_CALENDAR_KMS_KEY_ID", ""),
    )
    failures.extend(result["failures"])
    failures = sorted(set(failures))
    status = "NOT_READY" if failures else "READY_FOR_AUTHORIZED_CUSTODY_TEST"
    print("HR21 custody: " + status)
    for code in failures:
        print(code)
    print("Encrypted token custody and external provider consent: NOT_VERIFIED")
    return 0 if status == "READY_FOR_AUTHORIZED_CUSTODY_TEST" else 1


if __name__ == "__main__":
    raise SystemExit(main())

# ARTIFACT: tools/eos/saas/hr/interview_calendar_custody_preflight.py
# VERSION: v1.2.1-HR21-PYTHON-SYNTAX-REPAIR
# AUTHORITY BOUNDARY: Read-only diagnostics; live custody remains independent.
# TENANT POSTURE: No tenant reads, no database mutation.
# FAIL-CLOSED POSTURE: Missing replica set/key blocks readiness.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
