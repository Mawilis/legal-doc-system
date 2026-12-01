"""TITLE: WILSY HR21 read-only OAuth custody readiness check.
VERSION: v1.0.0-HR21-MONGO-KMS-CUSTODY-PREFLIGHT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Check actual MongoDB majority-write capability and KMS key metadata
without creating calendar records, retrieving OAuth secrets or claiming consent.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/interview_calendar_custody_preflight.py
COLLABORATION / OWNERSHIP: EOS DB kernel, HR21 connection registry and AWS KMS.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.0.0-HR21-MONGO-KMS-CUSTODY-PREFLIGHT adds non-mutating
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
        except Exception:
            failures.append("CALENDAR_KMS_KEY_UNAVAILABLE")
    return {
        "status": "READY_FOR_AUTHORIZED_CUSTODY_TEST" if not failures else "NOT_READY",
        "failures": sorted(set(failures)),
        "token_write_verified": False,
        "provider_connection_verified": False,
    }


def main() -> int:
    """Use EOS runtime identity; print no provider/account credentials."""
    try:
        import boto3
        from tools.eos.kernel.db import get_database
        result = inspect_custody(
            database=get_database(),
            kms_client=boto3.client("kms"),
            key_id=os.environ.get("WILSY_HR21_CALENDAR_KMS_KEY_ID", ""),
        )
    except Exception:
        print("HR21 custody: NOT_READY / SOURCE_UNAVAILABLE")
        return 1
    print("HR21 custody: " + str(result["status"]))
    for code in result["failures"]:
        print(code)
    print("Encrypted token custody and external provider consent: NOT_VERIFIED")
    return 0 if result["status"] == "READY_FOR_AUTHORIZED_CUSTODY_TEST" else 1


if __name__ == "__main__":
    raise SystemExit(main())

# ARTIFACT: tools/eos/saas/hr/interview_calendar_custody_preflight.py
# VERSION: v1.0.0-HR21-MONGO-KMS-CUSTODY-PREFLIGHT
# AUTHORITY BOUNDARY: Read-only diagnostics; live custody remains independent.
# TENANT POSTURE: No tenant reads, no database mutation.
# FAIL-CLOSED POSTURE: Missing replica set/key blocks readiness.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
