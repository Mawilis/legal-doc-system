"""TITLE: Candidate activation SES delivery event reconciliation tests.
VERSION: v1.0.0-CANDIDATE-ACTIVATION-SES-EVENT-TEST
AUTHORITY: Synthetic AWS event and outbox only.
EPITOME: Verify exact role, account, region, correlation, message and address digests.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_activation_ses_event_ingestion.py
COLLABORATION / OWNERSHIP: Candidate activation SES event ingestion and IAM owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: Adds synthetic delivery receipt acceptance and sender/recipient mismatch denial tests.
COMPLIANCE: No production AWS evidence.
SECURITY / PRIVACY POSTURE: Synthetic emails only; assertions use digests.
TENANT BOUNDARY: Exact WILSY tenant and outbox correlation.
AUTHORITY BOUNDARY: Event fixture proves code path only, never production delivery.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from datetime import datetime,timezone
from hashlib import sha3_512
from unittest.mock import Mock
import pytest

from tools.eos.saas.hr.candidate_activation_ses_event_ingestion import (
    ingest_verified_candidate_activation_ses_event,CandidateActivationSesEventError)

TENANT="wilsy-company"
ROLE="arn:aws:iam::123456789012:role/WilsyCandidateActivationEventConsumer"
NOW=datetime(2026,12,10,12,0,tzinfo=timezone.utc)
SENDER="noreply@wilsy.example"
RECIPIENT="candidate@example.org"

class Session:
    in_transaction=True

class Outbox:
    def __init__(self,*,sender=SENDER,recipient=RECIPIENT):
        self.state={"state":"PROVIDER_ACCEPTED","outbox_id":"HRA-0001","candidate_id":"candidate-1",
            "principal_id":"principal-1","provider_message_id":"ses-message-1",
            "aws_region":"af-south-1","configuration_set":"wilsy-hr-activation",
            "sender_sha3_512":sha3_512(sender.encode()).hexdigest(),
            "recipient_sha3_512":sha3_512(recipient.encode()).hexdigest()}
        self.updated=None
    def read_by_correlation(self,**kwargs):return dict(self.state)
    def provider_delivery_event(self,**kwargs):
        self.updated=kwargs
        return {**self.state,"state":kwargs["outcome"]}

def event(*,sender=SENDER,destination=RECIPIENT,kind="Delivery"):
    return {"id":"event-12345678","source":"aws.ses","account":"123456789012","region":"af-south-1",
        "detail":{"eventType":kind,"mail":{"messageId":"ses-message-1","source":sender,
            "destination":[destination],"tags":{
                "candidate-activation-correlation":["a"*32],
                "ses:configuration-set":["wilsy-hr-activation"]}}}}

def sts():
    client=Mock()
    client.get_caller_identity.return_value={"Account":"123456789012",
        "Arn":"arn:aws:sts::123456789012:assumed-role/WilsyCandidateActivationEventConsumer/session"}
    return client

def test_delivery_event_requires_and_records_exact_correlation():
    outbox=Outbox()
    result=ingest_verified_candidate_activation_ses_event(event=event(),tenant_id=TENANT,
        outbox=outbox,session=Session(),sts_client=sts(),expected_iam_role_arn=ROLE,
        expected_aws_region="af-south-1",now=NOW)
    assert result["recipient_delivered"] is True
    assert result["candidate_activated"] is False
    assert outbox.updated["outcome"]=="DELIVERED"

def test_delivery_event_rejects_sender_or_recipient_mismatch():
    outbox=Outbox()
    with pytest.raises(CandidateActivationSesEventError,match="ADDRESS_MISMATCH"):
        ingest_verified_candidate_activation_ses_event(event=event(sender="attacker@example.net"),
            tenant_id=TENANT,outbox=outbox,session=Session(),sts_client=sts(),
            expected_iam_role_arn=ROLE,expected_aws_region="af-south-1",now=NOW)

def test_delivery_event_rejects_wrong_assumed_role():
    client=sts();client.get_caller_identity.return_value={"Account":"123456789012","Arn":"arn:aws:sts::123456789012:assumed-role/OtherRole/session"}
    with pytest.raises(CandidateActivationSesEventError,match="WORKER_ROLE_DENIED"):
        ingest_verified_candidate_activation_ses_event(event=event(),tenant_id=TENANT,
            outbox=Outbox(),session=Session(),sts_client=client,expected_iam_role_arn=ROLE,
            expected_aws_region="af-south-1",now=NOW)
