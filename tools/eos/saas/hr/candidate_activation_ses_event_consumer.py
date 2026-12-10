"""TITLE: WILSY EOS candidate activation SES receipt queue consumer.
VERSION: v1.0.0-CANDIDATE-ACTIVATION-SES-EVENT-CONSUMER
AUTHORITY: Dedicated assumed-role consumer of AWS-authenticated SES EventBridge receipts.
EPITOME: Reconcile exact candidate activation provider events in EOS and acknowledge SQS only after transaction commit.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_activation_ses_event_consumer.py
COLLABORATION / OWNERSHIP: WILSY EOS candidate activation, AWS SES EventBridge/SQS and IAM owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: Adds private receipt consumer with exact role/account/region and commit-before-ack semantics.
COMPLIANCE: POPIA section 19; GDPR Article 32; AWS SES/EventBridge/SQS.
SECURITY / PRIVACY POSTURE: No raw queue body, recipient PII or activation token is logged or returned.
TENANT BOUNDARY: Canonical WILSY employer tenant; correlation resolves one immutable outbox.
AUTHORITY BOUNDARY: Delivery event reconciliation only; never activates candidates or admits employees.
TRANSACTION BOUNDARY: Majority snapshot transaction before SQS acknowledgment.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from __future__ import annotations
from datetime import datetime
import json,re
from typing import Any,Mapping

from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.saas.domain.headcount_requisition import WILSY_COMPANY_TENANT_ID
from tools.eos.saas.hr.candidate_activation_delivery_outbox import CandidateActivationDeliveryOutbox
from tools.eos.saas.hr.candidate_activation_ses_event_ingestion import (
    ingest_verified_candidate_activation_ses_event,CandidateActivationSesEventError)

class CandidateActivationSesEventConsumerError(RuntimeError):
    def __init__(self,code:str):
        self.code=code
        super().__init__(code)

class CandidateActivationSesEventConsumer:
    def __init__(self,*,mongo_client:Any,database:Any,sqs_client:Any,sts_client:Any,
        queue_url:str,expected_role_arn:str,expected_region:str):
        if any(x is None for x in (mongo_client,database,sqs_client,sts_client)):
            raise CandidateActivationSesEventConsumerError("CANDIDATE_ACTIVATION_EVENT_CONSUMER_DEPENDENCY_UNAVAILABLE")
        if not isinstance(queue_url,str) or not queue_url.startswith("https://sqs."):
            raise CandidateActivationSesEventConsumerError("CANDIDATE_ACTIVATION_EVENT_QUEUE_INVALID")
        if not isinstance(expected_role_arn,str) or re.fullmatch(
            r"arn:aws:iam::[0-9]{12}:role/[A-Za-z0-9+=,.@_/-]{4,180}",expected_role_arn) is None:
            raise CandidateActivationSesEventConsumerError("CANDIDATE_ACTIVATION_EVENT_ROLE_INVALID")
        if not isinstance(expected_region,str) or not re.fullmatch(r"[a-z]{2}-[a-z]+-[0-9]",expected_region):
            raise CandidateActivationSesEventConsumerError("CANDIDATE_ACTIVATION_EVENT_REGION_INVALID")
        account=expected_role_arn.split(":")[4]
        if not queue_url.startswith(f"https://sqs.{expected_region}.amazonaws.com/{account}/"):
            raise CandidateActivationSesEventConsumerError("CANDIDATE_ACTIVATION_EVENT_QUEUE_SCOPE_MISMATCH")
        self.client,self.database,self.sqs,self.sts=mongo_client,database,sqs_client,sts_client
        self.queue_url,self.role_arn,self.region=queue_url,expected_role_arn,expected_region

    def _verify_role(self)->None:
        try: observed=self.sts.get_caller_identity()
        except Exception as error: raise CandidateActivationSesEventConsumerError("CANDIDATE_ACTIVATION_EVENT_STS_UNAVAILABLE") from error
        account=self.role_arn.split(":")[4]
        role_name=self.role_arn.split("role/",1)[1].rsplit("/",1)[-1]
        if (not isinstance(observed,Mapping) or observed.get("Account")!=account
            or not isinstance(observed.get("Arn"),str)
            or not observed["Arn"].startswith(f"arn:aws:sts::{account}:assumed-role/{role_name}/")):
            raise CandidateActivationSesEventConsumerError("CANDIDATE_ACTIVATION_EVENT_ROLE_DENIED")

    def process_one(self,*,now:datetime)->dict[str,Any]:
        self._verify_role()
        if not isinstance(now,datetime) or now.tzinfo is None or now.utcoffset() is None:
            raise CandidateActivationSesEventConsumerError("CANDIDATE_ACTIVATION_EVENT_CLOCK_INVALID")
        response=self.sqs.receive_message(QueueUrl=self.queue_url,MaxNumberOfMessages=1,
            WaitTimeSeconds=0,MessageSystemAttributeNames=["ApproximateReceiveCount"])
        messages=response.get("Messages",[]) if isinstance(response,Mapping) else []
        if not messages:return {"state":"EMPTY","recipient_delivered":False,"candidate_activated":False}
        message=messages[0]
        if not isinstance(message,Mapping) or not isinstance(message.get("ReceiptHandle"),str):
            raise CandidateActivationSesEventConsumerError("CANDIDATE_ACTIVATION_EVENT_MESSAGE_INVALID")
        try:event=json.loads(message.get("Body",""))
        except (TypeError,ValueError) as error:
            raise CandidateActivationSesEventConsumerError("CANDIDATE_ACTIVATION_EVENT_JSON_INVALID") from error
        if not isinstance(event,dict):
            raise CandidateActivationSesEventConsumerError("CANDIDATE_ACTIVATION_EVENT_SCHEMA_INVALID")
        outbox=CandidateActivationDeliveryOutbox(self.database[CandidateActivationDeliveryOutbox.COLLECTION],
            self.database[CandidateActivationDeliveryOutbox.EVENTS])
        try:
            with self.client.start_session() as session:
                result=session.with_transaction(lambda tx:ingest_verified_candidate_activation_ses_event(
                    event=event,tenant_id=WILSY_COMPANY_TENANT_ID,outbox=outbox,session=tx,
                    sts_client=self.sts,expected_iam_role_arn=self.role_arn,
                    expected_aws_region=self.region,now=now),
                    read_concern=ReadConcern("snapshot"),write_concern=WriteConcern(w="majority",j=True),
                    read_preference=ReadPreference.PRIMARY)
        except CandidateActivationSesEventError as error:
            raise CandidateActivationSesEventConsumerError(error.code) from error
        except Exception as error:
            raise CandidateActivationSesEventConsumerError("CANDIDATE_ACTIVATION_EVENT_RECONCILIATION_UNAVAILABLE") from error
        self.sqs.delete_message(QueueUrl=self.queue_url,ReceiptHandle=message["ReceiptHandle"])
        return result

__all__=["CandidateActivationSesEventConsumerError","CandidateActivationSesEventConsumer"]
# ARTIFACT: tools/eos/saas/hr/candidate_activation_ses_event_consumer.py
# VERSION: v1.0.0-CANDIDATE-ACTIVATION-SES-EVENT-CONSUMER
# AUTHORITY BOUNDARY: AWS-authenticated delivery event reconciliation only.
# TENANT POSTURE: Exact WILSY tenant and immutable activation outbox.
# FAIL-CLOSED POSTURE: No acknowledgment on failed verification or commit.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
