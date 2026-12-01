"""TITLE: WILSY EOS HR18 private SQS provider receipt consumer.
VERSION: v1.1.1-RESTORE-EXECUTABLE-RESOLVER
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Admit private SES EventBridge receipts into exact-tenant transactional EOS custody without browser assertions.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_ses_queue_consumer.py
COLLABORATION / OWNERSHIP: SES configuration-set EventBridge rule, private SQS, offer delivery outbox, protected correlation resolver.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.1.1-RESTORE-EXECUTABLE-RESOLVER repairs a literal escaped-newline comment that had swallowed resolver assignment, restoring real default/injected source admission.\nHISTORICAL CHANGELOG: v1.1.0-HR18-CANONICAL-ROUTE wires canonical indexed outbox receipt route when no separately admitted resolver is injected; role and source verification remain mandatory.
HISTORICAL CHANGELOG: v1.0.0-HR18-PRIVATE-RECEIPT-CONSUMER adds role-isolated queue consumer and commit-before-ack semantics.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Do not log raw queue bodies or recipient PII; failed processing leaves message for bounded DLQ redrive.
TENANT BOUNDARY: Protected correlation resolver returns exact tenant and offer; verifier checks SES account, region, source revision, provider ID and event replay.
AUTHORITY BOUNDARY: Dedicated ECS assumed IAM role only; no HTTP endpoint, candidate acceptance, or employment mutation.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
import re
from typing import Any, Callable, Mapping

from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.saas.hr.offer_delivery_outbox import OfferDeliveryOutbox
from tools.eos.saas.hr.offer_ses_event_ingestion import ingest_verified_ses_event


class OfferSesQueueConsumerError(RuntimeError):
    """Stable private transport admission, parsing, correlation or readback error."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class OfferSesQueueConsumer:
    """Consume one SES event under an exact AWS role, with acknowledgment after EOS commit.

    The caller supplies an authenticated queue client and protected tenant/offer
    resolver. A resolver MUST use exact immutable correlation and provider evidence
    in EOS, never client claims or arbitrary tenant-wide enumeration.
    """

    def __init__(
        self, *, mongo_client: Any, database: Any, sqs_client: Any, sts_client: Any,
        queue_url: str, expected_role_arn: str, expected_region: str,
        resolve_protected_correlation: Callable[..., tuple[str, str]] | None = None,
    ) -> None:
        if any(item is None for item in (mongo_client, database, sqs_client, sts_client)):
            raise OfferSesQueueConsumerError("OFFER_RECEIPT_DEPENDENCY_UNAVAILABLE")
        if resolve_protected_correlation is not None and not callable(resolve_protected_correlation):
            raise OfferSesQueueConsumerError("OFFER_RECEIPT_SOURCE_RESOLVER_INVALID")
        if not isinstance(queue_url, str) or not queue_url.startswith("https://sqs.") or len(queue_url) > 600:
            raise OfferSesQueueConsumerError("OFFER_RECEIPT_QUEUE_URL_INVALID")
        if not isinstance(expected_role_arn, str) or not re.fullmatch(
            r"arn:aws:iam::[0-9]{12}:role/[A-Za-z0-9+=,.@_/-]{4,180}", expected_role_arn
        ):
            raise OfferSesQueueConsumerError("OFFER_RECEIPT_ROLE_INVALID")
        if not isinstance(expected_region, str) or not re.fullmatch(r"[a-z]{2}-[a-z]+-[0-9]", expected_region):
            raise OfferSesQueueConsumerError("OFFER_RECEIPT_REGION_INVALID")
        account = expected_role_arn.split(":")[4]
        expected_queue_prefix = f"https://sqs.{expected_region}.amazonaws.com/{account}/"
        if not queue_url.startswith(expected_queue_prefix):
            raise OfferSesQueueConsumerError("OFFER_RECEIPT_QUEUE_ACCOUNT_REGION_MISMATCH")
        self.client = mongo_client
        self.database = database
        self.sqs = sqs_client
        self.sts = sts_client
        self.queue_url = queue_url
        self.role_arn = expected_role_arn
        self.region = expected_region
        # The canonical outbox route is indexed on immutable SES
        # correlation and exact provider MessageId. Lookup alone never admits
        # delivery; ingest_verified_ses_event rechecks source under transaction.
        if resolve_protected_correlation is None:
            route_store = OfferDeliveryOutbox(
                database[OfferDeliveryOutbox.COLLECTION],
                database[OfferDeliveryOutbox.EVENT_COLLECTION],
            )
            self.resolver = lambda *, event: route_store.resolve_authenticated_receipt_route(
                event=event, session=None,
            )
        else:
            self.resolver = resolve_protected_correlation

    def _verify_role(self) -> None:
        """Require the exact configured receipt consumer role before queue access."""
        try:
            observed = self.sts.get_caller_identity()
        except Exception as exc:
            raise OfferSesQueueConsumerError("OFFER_RECEIPT_STS_UNAVAILABLE") from exc
        account = self.role_arn.split(":")[4]
        role_name = self.role_arn.split("role/", 1)[1].rsplit("/", 1)[-1]
        if (not isinstance(observed, Mapping) or observed.get("Account") != account
            or not isinstance(observed.get("Arn"), str)
            or not observed["Arn"].startswith(
                f"arn:aws:sts::{account}:assumed-role/{role_name}/"
            )):
            raise OfferSesQueueConsumerError("OFFER_RECEIPT_ROLE_DENIED")

    def process_one(self, *, now: datetime) -> dict[str, Any]:
        """Process at most one event; never delete until Mongo transaction succeeds.

        Failed source/role/event/database admission deliberately leaves the
        receipt unacknowledged, allowing SQS redrive to the protected DLQ.
        The queue is not a source of candidate identity or employment truth.
        """
        self._verify_role()
        if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
            raise OfferSesQueueConsumerError("OFFER_RECEIPT_CLOCK_INVALID")
        response = self.sqs.receive_message(
            QueueUrl=self.queue_url, MaxNumberOfMessages=1,
            WaitTimeSeconds=0, MessageSystemAttributeNames=["ApproximateReceiveCount"],
        )
        messages = response.get("Messages", []) if isinstance(response, Mapping) else []
        if not messages:
            return {"state": "EMPTY", "recipient_delivered": False, "employee_admitted": False}
        message = messages[0]
        if not isinstance(message, Mapping) or not isinstance(message.get("ReceiptHandle"), str):
            raise OfferSesQueueConsumerError("OFFER_RECEIPT_ENVELOPE_INVALID")
        try:
            event = json.loads(message["Body"])
        except (ValueError, TypeError, KeyError) as exc:
            raise OfferSesQueueConsumerError("OFFER_RECEIPT_JSON_INVALID") from exc
        if not isinstance(event, dict) or not isinstance(event.get("detail"), dict):
            raise OfferSesQueueConsumerError("OFFER_RECEIPT_EVENT_INVALID")
        try:
            resolved = self.resolver(event=event)
        except Exception as exc:
            raise OfferSesQueueConsumerError("OFFER_RECEIPT_CORRELATION_UNAVAILABLE") from exc
        if (not isinstance(resolved, tuple) or len(resolved) != 2
            or not all(isinstance(value, str) and value.strip() == value and value for value in resolved)):
            raise OfferSesQueueConsumerError("OFFER_RECEIPT_CORRELATION_INVALID")
        tenant_id, offer_id = resolved
        outbox = OfferDeliveryOutbox(
            self.database[OfferDeliveryOutbox.COLLECTION],
            self.database[OfferDeliveryOutbox.EVENT_COLLECTION],
        )
        with self.client.start_session() as session:
            result = session.with_transaction(
                lambda tx: ingest_verified_ses_event(
                    event=event, tenant_id=tenant_id, offer_id=offer_id,
                    outbox=outbox, session=tx, sts_client=self.sts,
                    expected_iam_role_arn=self.role_arn,
                    expected_aws_region=self.region, now=now,
                ),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
        # SQS deletion follows committed EOS readback; a failed deletion causes
        # redelivery and idempotent event replay, never a second delivery claim.
        self.sqs.delete_message(
            QueueUrl=self.queue_url, ReceiptHandle=message["ReceiptHandle"],
        )
        return {
            "state": result["delivery_state"],
            "tenant_id": tenant_id,
            "offer_id": offer_id,
            "provider_accepted": result["provider_accepted"],
            "recipient_delivered": result["recipient_delivered"],
            "candidate_accepted": False,
            "employee_admitted": False,
        }


# ARTIFACT: tools/eos/saas/hr/offer_ses_queue_consumer.py
# VERSION: v1.1.1-RESTORE-EXECUTABLE-RESOLVER
# AUTHORITY BOUNDARY: Exact assumed IAM role plus independently protected EOS correlation.
# TENANT POSTURE: One immutable tenant/offer/provider receipt, transactional and replay-safe.
# FAIL-CLOSED POSTURE: No acknowledgment on verification failure, no browser delivery mutation.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
