"""TITLE: WILSY EOS candidate activation outbox SQS publisher.
VERSION: v1.0.0-CANDIDATE-ACTIVATION-SQS-PUBLISHER
AUTHORITY: Private queue transport of immutable outbox identifiers only.
EPITOME: Publish pending encrypted activation intents to the dedicated SES worker queue with replay-safe DB marking.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_activation_sqs_publisher.py
COLLABORATION / OWNERSHIP: WILSY EOS HR activation outbox, AWS SQS and IAM owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: Adds assumed-role verified SQS publisher; queue carries no PII or challenge token.
COMPLIANCE: POPIA section 19; GDPR Article 32; AWS SQS.
SECURITY / PRIVACY POSTURE: Only tenant and opaque outbox ID are transported.
TENANT BOUNDARY: Canonical WILSY employer tenant only.
AUTHORITY BOUNDARY: No activation, identity, contact or SES delivery authority.
TRANSACTION BOUNDARY: Publish external side effect first, then record provider queue receipt transactionally; duplicate queue sends are safe because worker claims are atomic.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from __future__ import annotations
from datetime import datetime,timezone
import json,re
from typing import Any,Mapping

from pymongo import ASCENDING
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.saas.domain.headcount_requisition import WILSY_COMPANY_TENANT_ID
from tools.eos.saas.hr.candidate_activation_delivery_outbox import CandidateActivationDeliveryOutbox

class CandidateActivationSqsPublisherError(RuntimeError):
    def __init__(self,code:str):
        self.code=code
        super().__init__(code)

class CandidateActivationSqsPublisher:
    def __init__(self,*,mongo_client:Any,database:Any,sqs_client:Any,sts_client:Any,
        queue_url:str,expected_role_arn:str,expected_region:str):
        if any(x is None for x in (mongo_client,database,sqs_client,sts_client)):
            raise CandidateActivationSqsPublisherError("CANDIDATE_ACTIVATION_PUBLISHER_DEPENDENCY_UNAVAILABLE")
        if not isinstance(queue_url,str) or not queue_url.startswith("https://sqs."):
            raise CandidateActivationSqsPublisherError("CANDIDATE_ACTIVATION_PUBLISHER_QUEUE_INVALID")
        if not isinstance(expected_role_arn,str) or re.fullmatch(r"arn:aws:iam::[0-9]{12}:role/[A-Za-z0-9+=,.@_/-]{4,180}",expected_role_arn) is None:
            raise CandidateActivationSqsPublisherError("CANDIDATE_ACTIVATION_PUBLISHER_ROLE_INVALID")
        if not isinstance(expected_region,str) or not re.fullmatch(r"[a-z]{2}-[a-z]+-[0-9]",expected_region):
            raise CandidateActivationSqsPublisherError("CANDIDATE_ACTIVATION_PUBLISHER_REGION_INVALID")
        account=expected_role_arn.split(":")[4]
        if not queue_url.startswith(f"https://sqs.{expected_region}.amazonaws.com/{account}/"):
            raise CandidateActivationSqsPublisherError("CANDIDATE_ACTIVATION_PUBLISHER_QUEUE_SCOPE_MISMATCH")
        self.client,self.database,self.sqs,self.sts=mongo_client,database,sqs_client,sts_client
        self.queue_url,self.role_arn,self.region=queue_url,expected_role_arn,expected_region

    def _verify_role(self)->None:
        try: observed=self.sts.get_caller_identity()
        except Exception as error: raise CandidateActivationSqsPublisherError("CANDIDATE_ACTIVATION_PUBLISHER_STS_UNAVAILABLE") from error
        account=self.role_arn.split(":")[4]
        role_name=self.role_arn.split("role/",1)[1].rsplit("/",1)[-1]
        if (not isinstance(observed,Mapping) or observed.get("Account")!=account
            or not isinstance(observed.get("Arn"),str)
            or not observed["Arn"].startswith(f"arn:aws:sts::{account}:assumed-role/{role_name}/")):
            raise CandidateActivationSqsPublisherError("CANDIDATE_ACTIVATION_PUBLISHER_ROLE_DENIED")

    def publish_pending(self,*,now:datetime,limit:int=50)->dict[str,int]:
        self._verify_role()
        if not isinstance(now,datetime) or now.tzinfo is None or now.utcoffset() is None:
            raise CandidateActivationSqsPublisherError("CANDIDATE_ACTIVATION_PUBLISHER_CLOCK_INVALID")
        if type(limit)is not int or not 1<=limit<=100:
            raise CandidateActivationSqsPublisherError("CANDIDATE_ACTIVATION_PUBLISHER_LIMIT_INVALID")
        outbox=self.database[CandidateActivationDeliveryOutbox.COLLECTION]
        outbox.create_index([("tenant_id",ASCENDING),("state",ASCENDING),("queue_published_at",ASCENDING),("created_at",ASCENDING)],name="candidate_activation_outbox_queue_poll")
        rows=list(outbox.find({"tenant_id":WILSY_COMPANY_TENANT_ID,"state":"PENDING_DISPATCH",
            "queue_published_at":{"$exists":False},"expires_at":{"$gt":now.astimezone(timezone.utc)}},
            {"_id":1,"tenant_id":1,"candidate_id":1,"outbox_id":1},
            sort=[("created_at",ASCENDING)],limit=limit))
        published=0
        for row in rows:
            body={"tenant_id":row["tenant_id"],"outbox_id":row["outbox_id"]}
            try:
                send_args={"QueueUrl":self.queue_url,
                    "MessageBody":json.dumps(body,sort_keys=True,separators=(",",":"))}
                if self.queue_url.endswith(".fifo"):
                    send_args["MessageGroupId"]=WILSY_COMPANY_TENANT_ID
                    send_args["MessageDeduplicationId"]=row["outbox_id"]
                result=self.sqs.send_message(**send_args)
            except Exception as error:
                raise CandidateActivationSqsPublisherError("CANDIDATE_ACTIVATION_PUBLISHER_SEND_UNCERTAIN") from error
            message_id=result.get("MessageId") if isinstance(result,Mapping) else None
            if not isinstance(message_id,str) or not message_id:
                raise CandidateActivationSqsPublisherError("CANDIDATE_ACTIVATION_PUBLISHER_SEND_UNCERTAIN")
            with self.client.start_session() as session:
                marked=session.with_transaction(lambda tx:outbox.update_one(
                    {"_id":row["_id"],"tenant_id":WILSY_COMPANY_TENANT_ID,
                     "outbox_id":row["outbox_id"],"state":"PENDING_DISPATCH",
                     "queue_published_at":{"$exists":False}},
                    {"$set":{"queue_published_at":now.astimezone(timezone.utc),
                        "queue_message_id":message_id}},
                    session=tx),
                    read_concern=ReadConcern("snapshot"),
                    write_concern=WriteConcern(w="majority",j=True),
                    read_preference=ReadPreference.PRIMARY)
            if getattr(marked,"modified_count",0)==1:
                published+=1
        return {"selected":len(rows),"published":published}

__all__=["CandidateActivationSqsPublisherError","CandidateActivationSqsPublisher"]
# ARTIFACT: tools/eos/saas/hr/candidate_activation_sqs_publisher.py
# VERSION: v1.0.0-CANDIDATE-ACTIVATION-SQS-PUBLISHER
# AUTHORITY BOUNDARY: SQS transport of opaque outbox IDs only.
# TENANT POSTURE: Exact canonical WILSY tenant.
# FAIL-CLOSED POSTURE: Missing role, queue, source or provider receipt denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
