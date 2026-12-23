"""TITLE: WILSY EOS production candidate activation SQS publisher process.
VERSION: v1.0.4-CANDIDATE-ACTIVATION-PUBLISHER-RUNTIME
AUTHORITY: Dedicated production publisher task; opaque queue transport only.
EPITOME: Run one bounded, role-verified publication pass over the canonical encrypted activation outbox.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_activation_publisher_runtime.py
COLLABORATION / OWNERSHIP: EOS kernel database lifecycle, candidate activation outbox and AWS publisher role owners.
CERTIFICATION / UPDATE DATE: 2026-12-24.
CHANGELOG: v1.0.4-CANDIDATE-ACTIVATION-PUBLISHER-RUNTIME maps AWS STS and SQS client construction failures to stable errors; v1.0.3-CANDIDATE-ACTIVATION-PUBLISHER-RUNTIME removes generic exception masking; v1.0.2-CANDIDATE-ACTIVATION-PUBLISHER-RUNTIME verifies the ambient STS role before MongoDB access; v1.0.1 removes broad exception masking; v1.0.0 establishes an explicit non-API ECS process entrypoint with exact production account, region, role and dispatch-queue guards.
COMPLIANCE: POPIA section 19; GDPR Article 32; AWS IAM/SQS least privilege.
SECURITY / PRIVACY POSTURE: No PII, activation token, ciphertext or provider response body is logged or transported; queue messages contain tenant and opaque outbox ID only.
TENANT BOUNDARY: Publisher queries only the canonical WILSY tenant and exact encrypted activation outbox.
AUTHORITY BOUNDARY: SQS transport only; no KMS, SES, identity, candidate activation or employee admission authority.
FINANCIAL AUTHORITY BOUNDARY: No financial execution, payment, settlement or accounting authority.
"""
from __future__ import annotations

from datetime import datetime, timezone
import os
import sys
from typing import Mapping

EXPECTED_ACCOUNT = "121014832643"
EXPECTED_REGION = "af-south-1"
EXPECTED_ROLE_ARN = (
    "arn:aws:iam::121014832643:role/"
    "wilsy-candidate-activation-publisher-production"
)
EXPECTED_QUEUE_URL = (
    "https://sqs.af-south-1.amazonaws.com/121014832643/"
    "wilsy-candidate-activation-production-dispatch"
)


class CandidateActivationPublisherRuntimeError(RuntimeError):
    """Stable non-sensitive refusal at the publisher process boundary."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _required_environment(env: Mapping[str, str], name: str) -> str:
    value = env.get(name)
    if not isinstance(value, str) or not value or value != value.strip():
        raise CandidateActivationPublisherRuntimeError(
            "CANDIDATE_ACTIVATION_PUBLISHER_RUNTIME_CONFIGURATION_INVALID"
        )
    return value


def run_once(
    *,
    env: Mapping[str, str] | None = None,
    now: datetime | None = None,
) -> dict[str, int]:
    """Connect to canonical EOS persistence and publish one bounded outbox batch.

    This process is designed for an ECS task-definition command, not the API
    server. It owns no database client lifecycle beyond this invocation. The
    EOS kernel remains the sole MongoClient factory. The publisher class
    independently verifies the ambient STS assumed-role identity before
    reading or publishing. The queue is fixed to the exact production dispatch
    queue so an environment override cannot redirect candidate notices.

    Tenant scope, pending-state predicates, expiry, replay behavior and
    majority transaction semantics remain owned by the canonical publisher
    and outbox classes. This entrypoint reports counts only.
    """
    settings = os.environ if env is None else env
    if (
        _required_environment(settings, "WILSY_ENV") != "production"
        or _required_environment(settings, "ENV") != "production"
        or _required_environment(settings, "AWS_REGION") != EXPECTED_REGION
        or _required_environment(
            settings, "WILSY_CANDIDATE_ACTIVATION_PUBLISHER_EXPECTED_ROLE_ARN"
        ) != EXPECTED_ROLE_ARN
        or _required_environment(
            settings, "WILSY_CANDIDATE_ACTIVATION_DISPATCH_QUEUE_URL"
        ) != EXPECTED_QUEUE_URL
    ):
        raise CandidateActivationPublisherRuntimeError(
            "CANDIDATE_ACTIVATION_PUBLISHER_RUNTIME_SCOPE_DENIED"
        )
    instant = now or datetime.now(timezone.utc)
    if (
        not isinstance(instant, datetime)
        or instant.tzinfo is None
        or instant.utcoffset() is None
    ):
        raise CandidateActivationPublisherRuntimeError(
            "CANDIDATE_ACTIVATION_PUBLISHER_RUNTIME_CLOCK_INVALID"
        )

    from tools.eos.kernel.db import (
        connect_db,
        disconnect_db,
        get_client,
        get_database,
    )
    import boto3
    from botocore.exceptions import BotoCoreError, ClientError
    from tools.eos.saas.hr.candidate_activation_sqs_publisher import (
        CandidateActivationSqsPublisher,
        CandidateActivationSqsPublisherError,
    )

    try:
        sts_client = boto3.client("sts", region_name=EXPECTED_REGION)
        identity = sts_client.get_caller_identity()
    except (BotoCoreError, ClientError) as error:
        raise CandidateActivationPublisherRuntimeError(
            "CANDIDATE_ACTIVATION_PUBLISHER_RUNTIME_STS_UNAVAILABLE"
        ) from error
    expected_assumed_role_prefix = (
        "arn:aws:sts::" + EXPECTED_ACCOUNT
        + ":assumed-role/wilsy-candidate-activation-publisher-production/"
    )
    if (
        not isinstance(identity, Mapping)
        or identity.get("Account") != EXPECTED_ACCOUNT
        or not isinstance(identity.get("Arn"), str)
        or not identity["Arn"].startswith(expected_assumed_role_prefix)
    ):
        raise CandidateActivationPublisherRuntimeError(
            "CANDIDATE_ACTIVATION_PUBLISHER_RUNTIME_ROLE_DENIED"
        )

    connected = False
    try:
        success, _ = connect_db()
        if success is not True:
            raise CandidateActivationPublisherRuntimeError(
                "CANDIDATE_ACTIVATION_PUBLISHER_DATABASE_UNAVAILABLE"
            )
        connected = True
        mongo_client = get_client()
        database = get_database()
        if mongo_client is None or database is None:
            raise CandidateActivationPublisherRuntimeError(
                "CANDIDATE_ACTIVATION_PUBLISHER_DATABASE_UNAVAILABLE"
            )
        try:
            sqs_client = boto3.client("sqs", region_name=EXPECTED_REGION)
        except (BotoCoreError, ClientError) as error:
            raise CandidateActivationPublisherRuntimeError(
                "CANDIDATE_ACTIVATION_PUBLISHER_RUNTIME_SQS_UNAVAILABLE"
            ) from error
        publisher = CandidateActivationSqsPublisher(
            mongo_client=mongo_client,
            database=database,
            sqs_client=sqs_client,
            sts_client=sts_client,
            queue_url=EXPECTED_QUEUE_URL,
            expected_role_arn=EXPECTED_ROLE_ARN,
            expected_region=EXPECTED_REGION,
        )
        try:
            result = publisher.publish_pending(now=instant, limit=50)
        except CandidateActivationSqsPublisherError as error:
            raise CandidateActivationPublisherRuntimeError(error.code) from error
        if (
            not isinstance(result, dict)
            or type(result.get("selected")) is not int
            or type(result.get("published")) is not int
            or result["selected"] < 0
            or result["published"] < 0
            or result["published"] > result["selected"]
        ):
            raise CandidateActivationPublisherRuntimeError(
                "CANDIDATE_ACTIVATION_PUBLISHER_RESULT_INVALID"
            )
        return {"selected": result["selected"], "published": result["published"]}
    finally:
        if connected:
            disconnect_db()


def main() -> int:
    """Execute one publisher pass and emit counts or a stable refusal code only."""
    try:
        result = run_once()
    except CandidateActivationPublisherRuntimeError as error:
        sys.stderr.write(error.code + "\n")
        return 1
    sys.stdout.write(
        f"state=COMPLETED selected={result['selected']} published={result['published']}\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


# ARTIFACT: tools/eos/saas/hr/candidate_activation_publisher_runtime.py
# VERSION: v1.0.4-CANDIDATE-ACTIVATION-PUBLISHER-RUNTIME
# AUTHORITY BOUNDARY: Exact production publisher process; opaque SQS transport only.
# TENANT POSTURE: Canonical WILSY tenant and immutable encrypted outbox only.
# FAIL-CLOSED POSTURE: Wrong environment, account role, region, queue, database or provider result denies.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
# END OF WILSY OS SOVEREIGN ARTIFACT
