"""TITLE: WILSY HR18 protected SES SQS receipt consumer certification.
VERSION: v1.0.1-HR18-FAKE-COLLECTION-FIX
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify exact-role authorization, queue admission, transactional receipt and no-ack failure handling without AWS side effects.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_hr18_offer_ses_queue_consumer.py
COLLABORATION / OWNERSHIP: offer_ses_queue_consumer.py and existing authenticated provider-event verifier.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.0.1-HR18-FAKE-COLLECTION-FIX repairs fake database collection lookup so receipt assertions reach the transactional verifier; all original denial assertions retained.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic event identifiers and fake AWS clients; no candidate identity or email traffic.
TENANT BOUNDARY: Fake resolver uses one exact synthetic tenant and offer.
AUTHORITY BOUNDARY: No production role or provider trust is inferred from mocks.
FINANCIAL AUTHORITY BOUNDARY: None.
"""

from datetime import datetime, timezone
from collections import defaultdict
import json
from types import SimpleNamespace

import pytest

from tools.eos.saas.hr import offer_ses_queue_consumer as module

NOW = datetime(2026, 11, 30, 12, tzinfo=timezone.utc)
ROLE = "arn:aws:iam::123456789012:role/wilsy-hr18-receipts"
URL = "https://sqs.af-south-1.amazonaws.com/123456789012/wilsy-test-hr18-ses-receipts"
EVENT = {"source": "aws.ses", "account": "123456789012", "region": "af-south-1",
         "id": "event-00001", "detail": {"eventType": "Delivery"}}


class Sts:
    def __init__(self, permitted=True):
        self.permitted = permitted

    def get_caller_identity(self):
        role = "wilsy-hr18-receipts" if self.permitted else "unknown"
        return {"Account": "123456789012",
                "Arn": f"arn:aws:sts::123456789012:assumed-role/{role}/task"}


class Sqs:
    def __init__(self, body=None):
        self.body = body
        self.reads = 0
        self.deleted = []

    def receive_message(self, **kwargs):
        self.reads += 1
        if self.body is None:
            return {}
        return {"Messages": [{"ReceiptHandle": "protected-receipt",
                              "Body": self.body}]}

    def delete_message(self, **kwargs):
        self.deleted.append(kwargs)


class Session:
    def __init__(self):
        self.committed = False

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def with_transaction(self, callback, **kwargs):
        outcome = callback(self)
        self.committed = True
        return outcome


class Client:
    def __init__(self):
        self.session = Session()

    def start_session(self):
        return self.session


def subject(body=None, permitted=True, resolver=None):
    client = Client()
    sqs = Sqs(body)
    service = module.OfferSesQueueConsumer(
        mongo_client=client, database=defaultdict(object),
        sqs_client=sqs, sts_client=Sts(permitted),
        queue_url=URL, expected_role_arn=ROLE,
        expected_region="af-south-1",
        resolve_protected_correlation=resolver or (
            lambda **kwargs: ("TENANT-SYNTH-1", "OFFER-SYNTH-1")
        ),
    )
    return service, client, sqs


def test_empty_queue_is_not_delivery():
    service, client, sqs = subject()
    result = service.process_one(now=NOW)
    assert result["state"] == "EMPTY"
    assert result["employee_admitted"] is False
    assert sqs.reads == 1 and sqs.deleted == []


def test_wrong_iam_role_never_reads_queue():
    service, client, sqs = subject(json.dumps(EVENT), permitted=False)
    with pytest.raises(module.OfferSesQueueConsumerError, match="OFFER_RECEIPT_ROLE_DENIED"):
        service.process_one(now=NOW)
    assert sqs.reads == 0 and sqs.deleted == []


def test_malformed_provider_message_never_acknowledged():
    service, client, sqs = subject("{bad-json")
    with pytest.raises(module.OfferSesQueueConsumerError, match="OFFER_RECEIPT_JSON_INVALID"):
        service.process_one(now=NOW)
    assert not client.session.committed
    assert sqs.deleted == []


def test_invalid_protected_correlation_never_acknowledged():
    service, client, sqs = subject(json.dumps(EVENT), resolver=lambda **kwargs: ("", "OFFER-SYNTH-1"))
    with pytest.raises(module.OfferSesQueueConsumerError, match="OFFER_RECEIPT_CORRELATION_INVALID"):
        service.process_one(now=NOW)
    assert not client.session.committed
    assert sqs.deleted == []


def test_ses_verifier_failure_never_acknowledged(monkeypatch):
    def reject(**kwargs):
        raise ValueError("SYNTHETIC_UNVERIFIED_SOURCE")
    monkeypatch.setattr(module, "ingest_verified_ses_event", reject)
    service, client, sqs = subject(json.dumps(EVENT))
    with pytest.raises(ValueError, match="SYNTHETIC_UNVERIFIED_SOURCE"):
        service.process_one(now=NOW)
    assert sqs.deleted == []


def test_ack_only_after_transactional_verification(monkeypatch):
    service, client, sqs = subject(json.dumps(EVENT))
    def accept(**kwargs):
        assert kwargs["tenant_id"] == "TENANT-SYNTH-1"
        assert kwargs["offer_id"] == "OFFER-SYNTH-1"
        assert not client.session.committed
        return {"delivery_state": "DELIVERED", "provider_accepted": True,
                "recipient_delivered": True}
    monkeypatch.setattr(module, "ingest_verified_ses_event", accept)
    result = service.process_one(now=NOW)
    assert client.session.committed
    assert len(sqs.deleted) == 1
    assert sqs.deleted[0]["ReceiptHandle"] == "protected-receipt"
    assert result["recipient_delivered"] is True
    assert result["candidate_accepted"] is False
    assert result["employee_admitted"] is False


# ARTIFACT: tests/unit/test_hr18_offer_ses_queue_consumer.py
# VERSION: v1.0.1-HR18-FAKE-COLLECTION-FIX
# AUTHORITY BOUNDARY: Synthetic unit tests never assert live IAM or SES trust.
# TENANT POSTURE: Protected correlation and transaction are mandatory.
# FAIL-CLOSED POSTURE: Failed admission is never acknowledged as delivered.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
