"""TITLE: WILSY EOS SES offer delivery-event verifier and custody adapter.
VERSION: v1.0.2-STRICT-EVENT-TAGS
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Admit delivery/bounce/complaint events from an isolated AWS SES EventBridge consumer against exact tenant offer and provider message.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/offer_ses_event_ingestion.py
COLLABORATION / OWNERSHIP: Dedicated IAM-isolated EventBridge/SQS consumer, exact tenant offer outbox and transactional MongoDB event registry.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.2-STRICT-EVENT-TAGS rejects malformed provider tags with a stable fail-closed code rather than allowing an unhandled attribute exception.\nHISTORICAL CHANGELOG: v1.0.1-IDEMPOTENT-EVENT-REPLAY allows replay of the exact previously processed provider event without reopening delivery truth, deferring conflict protection to the tenant outbox.\nHISTORICAL CHANGELOG: v1.0.0-SES-DELIVERY-EVENT-TRUST verifies AWS account, region, SES event source/type, account-scoped worker role, exact message ID and correlation tag before durable delivery state.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; AWS SES event publishing.
SECURITY / PRIVACY POSTURE: Never logs recipient email or raw provider payload; outcome is not candidate acceptance, signature or employment.
TENANT BOUNDARY: Correlation and message ID are bound to exact tenant, offer and source revision.
AUTHORITY BOUNDARY: Caller consumes a private EventBridge/SQS queue under approved IAM role; no browser endpoint accepts provider status.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_256
from typing import Any, Mapping
import re

from tools.eos.saas.hr.offer_delivery_outbox import OfferDeliveryOutbox


class OfferSesEventError(ValueError):
    """Stable fail-closed SES event authentication or source mismatch."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


_EVENT_MAP = {"Delivery": "DELIVERED", "Bounce": "BOUNCED", "Complaint": "COMPLAINED"}


def ingest_verified_ses_event(
    *, event: Mapping[str, Any], tenant_id: str, offer_id: str,
    outbox: OfferDeliveryOutbox, session: Any, sts_client: Any,
    expected_iam_role_arn: str, expected_aws_region: str,
    now: datetime,
) -> dict[str, Any]:
    """Persist one authenticated AWS SES event to a tenant-owned delivery receipt.

    The caller must control a dedicated least-privilege EventBridge/SQS consumer
    and call only after AWS-authenticated message admission. The function
    additionally checks the exact assumed role/account, event account/region,
    correlation tag, immutable provider message ID, and outbox source revision.
    It never accepts a web client assertion as a delivery event.
    """
    if not isinstance(event, Mapping) or not isinstance(event.get("detail"), Mapping):
        raise OfferSesEventError("OFFER_SES_EVENT_SCHEMA_INVALID")
    if not isinstance(tenant_id, str) or not tenant_id.strip() or tenant_id != tenant_id.strip():
        raise OfferSesEventError("OFFER_SES_EVENT_TENANT_INVALID")
    if not isinstance(offer_id, str) or not offer_id.strip() or offer_id != offer_id.strip():
        raise OfferSesEventError("OFFER_SES_EVENT_OFFER_INVALID")
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise OfferSesEventError("OFFER_SES_EVENT_CLOCK_INVALID")
    if not isinstance(expected_iam_role_arn, str) or not re.fullmatch(
        r"arn:aws:iam::[0-9]{12}:role/[A-Za-z0-9+=,.@_/-]{4,180}", expected_iam_role_arn,
    ):
        raise OfferSesEventError("OFFER_SES_EVENT_ROLE_UNCONFIGURED")
    if not isinstance(expected_aws_region, str) or not re.fullmatch(r"[a-z]{2}-[a-z]+-[0-9]", expected_aws_region):
        raise OfferSesEventError("OFFER_SES_EVENT_REGION_UNCONFIGURED")
    account = expected_iam_role_arn.split(":")[4]
    role_name = expected_iam_role_arn.split("role/", 1)[1].rsplit("/", 1)[-1]
    try:
        observed = sts_client.get_caller_identity()
    except Exception as exc:
        raise OfferSesEventError("OFFER_SES_EVENT_STS_UNAVAILABLE") from exc
    expected_sts_prefix = f"arn:aws:sts::{account}:assumed-role/{role_name}/"
    if (not isinstance(observed, dict) or observed.get("Account") != account
        or not str(observed.get("Arn", "")).startswith(expected_sts_prefix)):
        raise OfferSesEventError("OFFER_SES_EVENT_EXACT_WORKER_ROLE_DENIED")
    if (event.get("source") != "aws.ses" or event.get("account") != account
        or event.get("region") != expected_aws_region):
        raise OfferSesEventError("OFFER_SES_EVENT_ENVELOPE_UNTRUSTED")
    detail = event["detail"]
    kind = detail.get("eventType")
    if kind not in _EVENT_MAP:
        raise OfferSesEventError("OFFER_SES_EVENT_OUTCOME_UNSUPPORTED")
    event_id = event.get("id")
    if not isinstance(event_id, str) or not re.fullmatch(r"[A-Za-z0-9._:-]{8,180}", event_id):
        raise OfferSesEventError("OFFER_SES_EVENT_ID_INVALID")
    mail = detail.get("mail")
    if not isinstance(mail, Mapping):
        raise OfferSesEventError("OFFER_SES_EVENT_MAIL_INVALID")
    provider_id = mail.get("messageId")
    if not isinstance(provider_id, str) or not 4 <= len(provider_id) <= 255:
        raise OfferSesEventError("OFFER_SES_EVENT_MESSAGE_ID_INVALID")
    state = outbox.read(tenant_id=tenant_id, offer_id=offer_id, session=session)
    if state is None or state.get("state") not in {"PROVIDER_ACCEPTED", "DELIVERED", "BOUNCED", "COMPLAINED"}:
        raise OfferSesEventError("OFFER_SES_EVENT_SOURCE_NOT_ADMITTED")
    if provider_id != state.get("provider_message_id"):
        raise OfferSesEventError("OFFER_SES_EVENT_PROVIDER_MESSAGE_MISMATCH")
    tags = mail.get("tags")
    if not isinstance(tags, Mapping):
        raise OfferSesEventError("OFFER_SES_EVENT_CORRELATION_MISSING")
    tag = tags.get("offer-correlation")
    if not isinstance(tag, list) or len(tag) != 1:
        raise OfferSesEventError("OFFER_SES_EVENT_CORRELATION_MISSING")
    expected_tag = sha3_256(
        (tenant_id+"|"+offer_id+"|"+str(state["source_revision"])).encode()
    ).hexdigest()[:32]
    if tag[0] != expected_tag:
        raise OfferSesEventError("OFFER_SES_EVENT_CORRELATION_MISMATCH")
    outcome = _EVENT_MAP[kind]
    if session is None:
        raise OfferSesEventError("OFFER_SES_EVENT_TRANSACTION_REQUIRED")
    record = outbox.provider_delivery_event(
        tenant_id=tenant_id, offer_id=offer_id,
        provider_message_id=provider_id, outcome=outcome,
        event_id=event_id, now=now, session=session,
    )
    return {"schema": "WILSY-OFFER-SES-DELIVERY-EVENT/V1",
            "tenant_id": tenant_id, "offer_id": offer_id,
            "delivery_state": record["state"],
            "provider_accepted": True,
            "recipient_delivered": record["state"] == "DELIVERED",
            "candidate_accepted": False, "employee_admitted": False}


# ARTIFACT: tools/eos/saas/hr/offer_ses_event_ingestion.py
# VERSION: v1.0.2-STRICT-EVENT-TAGS
# AUTHORITY BOUNDARY: Exact assumed role and AWS SES envelope required before source-bound update.
# TENANT POSTURE: Every event checks exact tenant/offer/provider ID/revision/correlation.
# FAIL-CLOSED POSTURE: No browser-asserted delivery or unsupported event admitted.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
