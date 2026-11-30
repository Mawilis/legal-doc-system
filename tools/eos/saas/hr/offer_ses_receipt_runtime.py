"""TITLE: WILSY EOS HR18 ECS private SES delivery-receipt worker entrypoint.
VERSION: v1.1.0-KERNEL-OWNED-RECEIPT-MONGO
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Assemble exact-role AWS SQS and kernel-owned transactional EOS MongoDB SES receipt processing without exposing a web endpoint.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_ses_receipt_runtime.py
COLLABORATION / OWNERSHIP: Private SES SQS queue, ECS task role, EOS outbox and exact provider receipt verifier.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.1.0-KERNEL-OWNED-RECEIPT-MONGO routes SES receipt database ownership through the canonical EOS kernel, requiring exact URI/database match and refusing independent MongoClient construction.\nHISTORICAL CHANGELOG: v1.0.1-REDACTED-STRUCTURED-FAILURE emits only stable redacted failure codes.\nHISTORICAL CHANGELOG: v1.0.0-BOUNDED-RECEIPT-RUNTIME adds strict one-shot task assembly.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Canonical MONGODB_URI must be injected through protected task secret; no raw event, recipient or credential logging.
TENANT BOUNDARY: Every receipt resolves canonical opaque route and is reverified inside a majority Mongo transaction.
AUTHORITY BOUNDARY: Only ECS assumed task-role credentials; no Owner/HR/browser token fallback.
FINANCIAL AUTHORITY BOUNDARY: No finance functions or payments.
"""

from __future__ import annotations

from datetime import datetime, timezone
import os
import re
import sys
from typing import Mapping

import boto3
from tools.eos.kernel import db as kernel_db
from tools.eos.saas.hr.offer_ses_queue_consumer import OfferSesQueueConsumer


class OfferSesReceiptRuntimeError(RuntimeError):
    """Fail-closed worker configuration or connectivity fault."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _require_config(env: Mapping[str, str], name: str, maximum: int = 2048) -> str:
    """Read one mandatory protected runtime configuration value without logging it."""
    value = env.get(name)
    if (not isinstance(value, str) or not value.strip()
        or value != value.strip() or len(value) > maximum):
        raise OfferSesReceiptRuntimeError("OFFER_RECEIPT_RUNTIME_" + name + "_REQUIRED")
    return value


def run_receipts(*, environ: Mapping[str, str] | None = None) -> dict[str, int]:
    """Run a bounded, explicitly authorized ECS receipt batch.

    A scheduler or ECS service invokes this task under the dedicated receipt
    role, with secret-injected Mongo URI and canonical DB name. Each message
    is independently committed before queue acknowledgment. This entrypoint
    does not create AWS resources, send mail, verify signatures or admit staff.
    """
    env = os.environ if environ is None else environ
    region = _require_config(env, "WILSY_HR18_AWS_REGION", 40)
    expected_role = _require_config(env, "WILSY_HR18_RECEIPT_ROLE_ARN", 240)
    queue_url = _require_config(env, "WILSY_HR18_RECEIPT_QUEUE_URL", 600)
    mongo_uri = _require_config(env, "MONGODB_URI", 2048)
    database_name = _require_config(env, "WILSY_HR18_MONGODB_DATABASE", 100)
    count_raw = _require_config(env, "WILSY_HR18_RECEIPT_BATCH_LIMIT", 2)
    if not re.fullmatch(r"[a-z]{2}-[a-z]+-[0-9]", region):
        raise OfferSesReceiptRuntimeError("OFFER_RECEIPT_RUNTIME_REGION_INVALID")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", database_name):
        raise OfferSesReceiptRuntimeError("OFFER_RECEIPT_RUNTIME_DATABASE_INVALID")
    if not re.fullmatch(r"(?:[1-9]|10)", count_raw):
        raise OfferSesReceiptRuntimeError("OFFER_RECEIPT_RUNTIME_BATCH_LIMIT_INVALID")
    if not mongo_uri.startswith(("mongodb+srv://", "mongodb://")):
        raise OfferSesReceiptRuntimeError("OFFER_RECEIPT_RUNTIME_MONGO_URI_INVALID")
    # The kernel alone creates, validates and owns MongoDB clients. A dedicated
    # ECS task must inject MONGODB_URI; private receipt configuration cannot
    # substitute a second database authority or silently select another DB.
    if kernel_db.resolve_mongo_uri() != mongo_uri:
        raise OfferSesReceiptRuntimeError("OFFER_RECEIPT_RUNTIME_CANONICAL_URI_MISMATCH")
    connected, _ = kernel_db.connect_db()
    if not connected:
        raise OfferSesReceiptRuntimeError("OFFER_RECEIPT_RUNTIME_CANONICAL_DATABASE_UNAVAILABLE")
    try:
        client = kernel_db.get_client()
        database = kernel_db.get_database()
        if (client is None or database is None
            or database.name != database_name
            or getattr(database, "client", None) is not client):
            raise OfferSesReceiptRuntimeError("OFFER_RECEIPT_RUNTIME_DATABASE_OWNERSHIP_MISMATCH")
        session = boto3.Session(region_name=region)
        worker = OfferSesQueueConsumer(
            mongo_client=client,
            database=database,
            sqs_client=session.client("sqs"),
            sts_client=session.client("sts"),
            queue_url=queue_url,
            expected_role_arn=expected_role,
            expected_region=region,
        )
        processed = 0
        delivered = 0
        for _ in range(int(count_raw)):
            result = worker.process_one(now=datetime.now(timezone.utc))
            if result["state"] == "EMPTY":
                break
            processed += 1
            if result["recipient_delivered"]:
                delivered += 1
        return {"receipts_processed": processed, "delivered_receipts": delivered}
    finally:
        kernel_db.disconnect_db()


def main() -> int:
    """Return a nonzero exit status if protected runtime execution fails."""
    try:
        run_receipts()
    except OfferSesReceiptRuntimeError as exc:
        print(exc.code, file=sys.stderr)
        return 1
    except Exception:
        # Never log raw SES payloads, candidate data, or a private Mongo URI.
        print("OFFER_RECEIPT_RUNTIME_EXECUTION_DENIED", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


# ARTIFACT: tools/eos/saas/hr/offer_ses_receipt_runtime.py
# VERSION: v1.1.0-KERNEL-OWNED-RECEIPT-MONGO
# AUTHORITY BOUNDARY: Dedicated AWS task role, no human identity fallback.
# TENANT POSTURE: Exact opaque EOS mapping and provider receipt transaction required.
# FAIL-CLOSED POSTURE: Missing secrets, role admission or delivery verification aborts the worker.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
