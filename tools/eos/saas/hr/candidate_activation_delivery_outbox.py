"""TITLE: WILSY EOS encrypted candidate activation delivery outbox.
VERSION: v1.0.0-CANDIDATE-ACTIVATION-KMS-OUTBOX
AUTHORITY: Encrypted activation-message intent only; no email delivery truth.
EPITOME: Persist KMS-encrypted one-use challenge material and decrypt only for an admitted delivery worker.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_activation_delivery_outbox.py
COLLABORATION / OWNERSHIP: WILSY EOS HR lifecycle, IAM and security owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: Adds tenant-bound AWS KMS encryption-context protected activation outbox with immutable event records.
COMPLIANCE: POPIA section 19; GDPR Article 32; AWS KMS.
SECURITY / PRIVACY POSTURE: Raw activation token never persists or enters event logs.
TENANT BOUNDARY: Exact tenant/candidate/principal source binding in ciphertext context.
AUTHORITY BOUNDARY: No SES dispatch, delivery, bounce or complaint claim.
TRANSACTION BOUNDARY: Caller-owned transaction required.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from __future__ import annotations
import base64, hashlib, json, os, re
from hashlib import sha3_256
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import uuid4
from pymongo import ASCENDING, ReturnDocument
from pymongo.errors import DuplicateKeyError, PyMongoError

COLLECTION="hr_candidate_activation_delivery_outbox"
EVENTS="hr_candidate_activation_delivery_events"

class CandidateActivationOutboxError(RuntimeError):
    def __init__(self, code: str):
        self.code=code
        super().__init__(code)

def _ident(v: Any, label: str) -> str:
    if not isinstance(v,str) or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}",v) is None:
        raise CandidateActivationOutboxError(f"CANDIDATE_ACTIVATION_OUTBOX_{label}_INVALID")
    return v

def _tx(session: Any) -> None:
    marker=getattr(session,"in_transaction",None)
    if not (marker() if callable(marker) else marker):
        raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_OUTBOX_TRANSACTION_REQUIRED")

class CandidateActivationDeliveryOutbox:
    def __init__(self, current: Any, events: Any, *, kms_client: Any = None,
                 key_id: str | None = None, region_name: str | None = None):
        if current is None or events is None:
            raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_OUTBOX_SOURCE_REQUIRED")
        self.current,self.events=current,events
        self.key_id=(key_id or os.getenv("WILSY_HR_ACTIVATION_KMS_KEY_ID","")).strip()
        self.region=(region_name or os.getenv("WILSY_HR_ACTIVATION_KMS_REGION","") or os.getenv("AWS_REGION","") or os.getenv("AWS_DEFAULT_REGION","")).strip()
        if not re.fullmatch(r"arn:aws[a-z-]*:kms:[a-z0-9-]+:\d{12}:key/[A-Za-z0-9-]+",self.key_id):
            raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_KMS_KEY_ARN_REQUIRED")
        if not self.region or f":kms:{self.region}:" not in self.key_id:
            raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_KMS_REGION_MISMATCH")
        if kms_client is None:
            try:
                import boto3
                kms_client=boto3.client("kms",region_name=self.region)
            except Exception as error:
                raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_KMS_CLIENT_UNAVAILABLE") from error
        self.kms=kms_client

    @staticmethod
    def ensure_indexes(current: Any, events: Any) -> None:
        current.create_index([("tenant_id",ASCENDING),("candidate_id",ASCENDING),("principal_id",ASCENDING)],unique=True,partialFilterExpression={"state":{"$in":["PENDING_DISPATCH","IN_FLIGHT","PROVIDER_ACCEPTED"]}},name="uq_candidate_activation_outbox_subject_active")
        current.create_index([("tenant_id",ASCENDING),("correlation_id",ASCENDING)],unique=True,name="uq_candidate_activation_outbox_correlation")
        current.create_index([("state",ASCENDING),("created_at",ASCENDING)],name="candidate_activation_outbox_dispatch")
        events.create_index([("tenant_id",ASCENDING),("event_id",ASCENDING)],unique=True,name="uq_candidate_activation_outbox_event")

    def enqueue(self, *, tenant_id: str, candidate_id: str, principal_id: str,
                challenge_token: str, expires_at: datetime, session: Any) -> str:
        _tx(session)
        tenant,candidate,principal=(_ident(tenant_id,"TENANT"),_ident(candidate_id,"CANDIDATE"),_ident(principal_id,"PRINCIPAL"))
        if not isinstance(challenge_token,str) or not 40 <= len(challenge_token) <= 128:
            raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_TOKEN_INVALID")
        if not isinstance(expires_at,datetime) or expires_at.tzinfo is None or expires_at.utcoffset() is None:
            raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_EXPIRY_INVALID")
        digest=hashlib.sha3_512(challenge_token.encode()).hexdigest()
        prior=self.current.find_one({"tenant_id":tenant,"candidate_id":candidate,
            "principal_id":principal,"state":{"$in":["PENDING_DISPATCH","IN_FLIGHT"]}},session=session)
        if isinstance(prior,dict):
            prior_expiry=prior.get("expires_at")
            if isinstance(prior_expiry,datetime) and prior_expiry.tzinfo is None:
                prior_expiry=prior_expiry.replace(tzinfo=timezone.utc)
            if isinstance(prior_expiry,datetime) and prior_expiry>datetime.now(timezone.utc):
                raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_OUTBOX_ALREADY_PENDING")
            self.current.update_one({"_id":prior["_id"],"state":prior["state"]},
                {"$set":{"state":"EXPIRED","expired_at":datetime.now(timezone.utc)}},session=session)
        context={"purpose":"WILSY_CANDIDATE_ACTIVATION","tenant_id":tenant,
                 "candidate_id":candidate,"principal_id":principal,"challenge_digest":digest}
        try:
            encrypted=self.kms.encrypt(KeyId=self.key_id,Plaintext=challenge_token.encode("utf-8"),EncryptionContext=context)
            ciphertext=encrypted.get("CiphertextBlob")
            if encrypted.get("KeyId") != self.key_id or not isinstance(ciphertext,(bytes,bytearray)) or not ciphertext:
                raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_KMS_ENVELOPE_INVALID")
        except CandidateActivationOutboxError: raise
        except Exception as error: raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_KMS_ENCRYPT_FAILED") from error
        outbox_id="HRA-"+uuid4().hex.upper()
        correlation_id=sha3_256((tenant+"|"+candidate+"|"+outbox_id).encode()).hexdigest()[:32]
        now=datetime.now(timezone.utc)
        row={"outbox_id":outbox_id,"tenant_id":tenant,"candidate_id":candidate,"principal_id":principal,
             "correlation_id":correlation_id,"challenge_digest":digest,"kms_key_id":self.key_id,
             "ciphertext_base64":base64.b64encode(bytes(ciphertext)).decode("ascii"),
             "encryption_context":context,"expires_at":expires_at.astimezone(timezone.utc),
             "state":"PENDING_DISPATCH","created_at":now,"dispatched_at":None,
             "provider_message_id":None,"recipient_delivered_at":None}
        try:
            self.current.insert_one(row,session=session)
            self.events.insert_one({"tenant_id":tenant,"event_id":outbox_id,"kind":"ACTIVATION_INTENT_ENCRYPTED",
                "candidate_id":candidate,"principal_id":principal,"challenge_digest":digest,
                "occurred_at":now},session=session)
        except DuplicateKeyError as error: raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_OUTBOX_CONFLICT") from error
        except PyMongoError as error: raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_OUTBOX_WRITE_FAILED") from error
        return outbox_id

    def decrypt_for_admitted_worker(self, *, outbox_id: str, tenant_id: str, worker_id: str,
                                    session: Any) -> dict[str,str]:
        """Atomically lease one intent before secret release; caller authorizes worker."""
        _tx(session); tenant=_ident(tenant_id,"TENANT"); worker=_ident(worker_id,"WORKER")
        now=datetime.now(timezone.utc)
        row=self.current.find_one_and_update(
            {"tenant_id":tenant,"outbox_id":_ident(outbox_id,"ID"),
             "state":"PENDING_DISPATCH","expires_at":{"$gt":now}},
            {"$set":{"state":"IN_FLIGHT","worker_id":worker,
                     "lease_expires_at":now+timedelta(minutes=3),
                     "last_claimed_at":now}},
            return_document=ReturnDocument.AFTER,session=session)
        if not isinstance(row,dict): raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_OUTBOX_NOT_DISPATCHABLE")
        try:
            cipher=base64.b64decode(row["ciphertext_base64"],validate=True)
            result=self.kms.decrypt(CiphertextBlob=cipher,KeyId=row["kms_key_id"],EncryptionContext=row["encryption_context"])
            plaintext=result.get("Plaintext")
            if result.get("KeyId") != row["kms_key_id"] or not isinstance(plaintext,(bytes,bytearray)):
                raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_KMS_DECRYPT_INVALID")
            token=bytes(plaintext).decode("utf-8")
        except CandidateActivationOutboxError: raise
        except Exception as error: raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_KMS_DECRYPT_FAILED") from error
        if hashlib.sha3_512(token.encode()).hexdigest()!=row["challenge_digest"]:
            raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_CHALLENGE_DIGEST_MISMATCH")
        return {"tenant_id":tenant,"candidate_id":row["candidate_id"],"principal_id":row["principal_id"],
                "outbox_id":row["outbox_id"],"state":"IN_FLIGHT","worker_id":worker,
                "lease_expires_at":row["lease_expires_at"],
                "challenge_token":token,"expires_at":row["expires_at"].isoformat()}

    def read_by_correlation(self, *, tenant_id: str, correlation_id: str, session: Any) -> dict[str, Any] | None:
        _tx(session); tenant=_ident(tenant_id,"TENANT")
        if not isinstance(correlation_id,str) or re.fullmatch(r"[0-9a-f]{32}",correlation_id) is None:
            raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_CORRELATION_INVALID")
        row=self.current.find_one({"tenant_id":tenant,"correlation_id":correlation_id},session=session)
        return {k:v for k,v in row.items() if k!="_id" and k!="ciphertext_base64"} if isinstance(row,dict) else None

    def provider_delivery_event(self, *, tenant_id: str, outbox_id: str,
        provider_message_id: str, outcome: str, event_id: str,
        now: datetime, session: Any) -> dict[str, Any]:
        _tx(session); tenant=_ident(tenant_id,"TENANT"); oid=_ident(outbox_id,"ID")
        if outcome not in {"DELIVERED","BOUNCED","COMPLAINED"}:
            raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_DELIVERY_OUTCOME_INVALID")
        if not isinstance(provider_message_id,str) or not 4<=len(provider_message_id)<=255:
            raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_PROVIDER_REFERENCE_INVALID")
        event_key=_ident(event_id,"EVENT_ID")
        if not isinstance(now,datetime) or now.tzinfo is None or now.utcoffset() is None:
            raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_DELIVERY_TIME_INVALID")
        prior=self.events.find_one({"tenant_id":tenant,"event_id":"SES:"+event_key},session=session)
        if isinstance(prior,dict):
            if (prior.get("outbox_id")!=oid or prior.get("provider_message_id")!=provider_message_id
                or prior.get("outcome")!=outcome):
                raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_DELIVERY_EVENT_DIVERGENT_REPLAY")
            current=self.current.find_one({"tenant_id":tenant,"outbox_id":oid},session=session)
            if not isinstance(current,dict): raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_OUTBOX_NOT_FOUND")
            return {k:v for k,v in current.items() if k!="_id" and k!="ciphertext_base64"}
        current=self.current.find_one({"tenant_id":tenant,"outbox_id":oid,
            "provider_message_id":provider_message_id,
            "state":{"$in":["PROVIDER_ACCEPTED","DELIVERED","BOUNCED","COMPLAINED"]}},session=session)
        if not isinstance(current,dict): raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_DELIVERY_SOURCE_NOT_ADMITTED")
        state=current["state"]
        if state in {"BOUNCED","COMPLAINED"} and state!=outcome:
            raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_DELIVERY_FINAL_STATE_CONFLICT")
        if state=="DELIVERED" and outcome=="BOUNCED":
            raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_DELIVERY_FINAL_STATE_CONFLICT")
        next_state="COMPLAINED" if outcome=="COMPLAINED" else state if state in {"DELIVERED","BOUNCED","COMPLAINED"} else outcome
        stamp=now.astimezone(timezone.utc)
        fields={"state":next_state,"last_delivery_event_at":stamp}
        if outcome=="DELIVERED": fields["recipient_delivered_at"]=stamp
        if outcome=="BOUNCED": fields["recipient_bounced_at"]=stamp
        if outcome=="COMPLAINED": fields["recipient_complained_at"]=stamp
        updated=self.current.find_one_and_update({"_id":current["_id"],"provider_message_id":provider_message_id,
            "state":state},{"$set":fields},return_document=ReturnDocument.AFTER,session=session)
        if not isinstance(updated,dict): raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_DELIVERY_STATE_CONFLICT")
        self.events.insert_one({"tenant_id":tenant,"event_id":"SES:"+event_key,
            "outbox_id":oid,"candidate_id":current["candidate_id"],"principal_id":current["principal_id"],
            "provider_message_id":provider_message_id,"outcome":outcome,
            "occurred_at":stamp},session=session)
        return {k:v for k,v in updated.items() if k!="_id" and k!="ciphertext_base64"}

    def mark_provider_accepted(self, *, outbox_id: str, tenant_id: str,
        worker_id: str, provider_message_id: str, sender_sha3_512: str,
        recipient_sha3_512: str, configuration_set: str, aws_region: str,
        session: Any) -> None:
        _tx(session); tenant=_ident(tenant_id,"TENANT")
        if not isinstance(provider_message_id,str) or not 4 <= len(provider_message_id) <= 255:
            raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_PROVIDER_REFERENCE_INVALID")
        for value,label in ((sender_sha3_512,"SENDER_DIGEST"),(recipient_sha3_512,"RECIPIENT_DIGEST")):
            if not isinstance(value,str) or re.fullmatch(r"[0-9a-f]{128}",value) is None:
                raise CandidateActivationOutboxError(f"CANDIDATE_ACTIVATION_{label}_INVALID")
        config=_ident(configuration_set,"CONFIGURATION_SET")
        region=_ident(aws_region,"AWS_REGION")
        now=datetime.now(timezone.utc)
        result=self.current.update_one({"tenant_id":tenant,"outbox_id":_ident(outbox_id,"ID"),
            "state":"IN_FLIGHT","worker_id":_ident(worker_id,"WORKER")},{"$set":{"state":"PROVIDER_ACCEPTED",
            "provider_message_id":provider_message_id,"sender_sha3_512":sender_sha3_512,
            "recipient_sha3_512":recipient_sha3_512,"configuration_set":config,
            "aws_region":region,"dispatched_at":now}},session=session)
        if result.modified_count != 1: raise CandidateActivationOutboxError("CANDIDATE_ACTIVATION_OUTBOX_STATE_CONFLICT")
        self.events.insert_one({"tenant_id":tenant,"event_id":outbox_id+":ACCEPTED",
            "kind":"PROVIDER_ACCEPTED_NOT_DELIVERED","provider_message_id":provider_message_id,
            "occurred_at":now},session=session)

__all__=["CandidateActivationDeliveryOutbox","CandidateActivationOutboxError","COLLECTION","EVENTS"]
# ARTIFACT: tools/eos/saas/hr/candidate_activation_delivery_outbox.py
# VERSION: v1.0.0-CANDIDATE-ACTIVATION-KMS-OUTBOX
# AUTHORITY BOUNDARY: encrypted dispatch intent and provider acceptance only.
# TENANT POSTURE: exact tenant/candidate/principal binding.
# FAIL-CLOSED POSTURE: missing KMS configuration or envelope denies dispatch.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
