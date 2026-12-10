"""TITLE: WILSY EOS candidate activation SES event reconciliation.
VERSION: v1.0.0-CANDIDATE-ACTIVATION-SES-EVENT-INGESTION
AUTHORITY: AWS-authenticated SES event admission into exact activation outbox.
EPITOME: Verify assumed role, AWS envelope, correlation, provider ID, sender/recipient digests and configuration set before updating delivery state.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_activation_ses_event_ingestion.py
COLLABORATION / OWNERSHIP: WILSY EOS candidate activation outbox, SES EventBridge and SQS owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: Adds authenticated SES Delivery/Bounce/Complaint event reconciliation with immutable replay receipts.
COMPLIANCE: POPIA section 19; GDPR Article 32; AWS SES/EventBridge.
SECURITY / PRIVACY POSTURE: Only digests and provider identifiers persist; no recipient email or event body logging.
TENANT BOUNDARY: Exact canonical WILSY tenant and immutable outbox correlation.
AUTHORITY BOUNDARY: Event evidence updates delivery only; never activates a principal or admits an employee.
TRANSACTION BOUNDARY: Caller-owned majority snapshot transaction; SQS acknowledgment follows commit.
FINANCIAL EXECUTION AUTHORITY: None.
"""
from __future__ import annotations
from datetime import datetime
from hashlib import sha3_512
import re
from typing import Any,Mapping

from tools.eos.saas.hr.candidate_activation_delivery_outbox import (
    CandidateActivationDeliveryOutbox,CandidateActivationOutboxError)

_EVENT_MAP={"Delivery":"DELIVERED","Bounce":"BOUNCED","Complaint":"COMPLAINED"}

class CandidateActivationSesEventError(RuntimeError):
    def __init__(self,code:str):
        self.code=code
        super().__init__(code)

def ingest_verified_candidate_activation_ses_event(*,event:Mapping[str,Any],
    tenant_id:str,outbox:CandidateActivationDeliveryOutbox,session:Any,
    sts_client:Any,expected_iam_role_arn:str,expected_aws_region:str,
    now:datetime)->dict[str,Any]:
    if not isinstance(event,Mapping) or not isinstance(event.get("detail"),Mapping):
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_SCHEMA_INVALID")
    if not isinstance(tenant_id,str) or not tenant_id or tenant_id!=tenant_id.strip():
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_TENANT_INVALID")
    if not isinstance(now,datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_CLOCK_INVALID")
    if not isinstance(expected_iam_role_arn,str) or not re.fullmatch(
        r"arn:aws:iam::[0-9]{12}:role/[A-Za-z0-9+=,.@_/-]{4,180}",expected_iam_role_arn):
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_ROLE_UNCONFIGURED")
    if not isinstance(expected_aws_region,str) or not re.fullmatch(r"[a-z]{2}-[a-z]+-[0-9]",expected_aws_region):
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_REGION_UNCONFIGURED")
    account=expected_iam_role_arn.split(":")[4]
    role_name=expected_iam_role_arn.split("role/",1)[1].rsplit("/",1)[-1]
    try: observed=sts_client.get_caller_identity()
    except Exception as error: raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_STS_UNAVAILABLE") from error
    if (not isinstance(observed,Mapping) or observed.get("Account")!=account
        or not isinstance(observed.get("Arn"),str)
        or not observed["Arn"].startswith(f"arn:aws:sts::{account}:assumed-role/{role_name}/")):
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_WORKER_ROLE_DENIED")
    if event.get("source")!="aws.ses" or event.get("account")!=account or event.get("region")!=expected_aws_region:
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_ENVELOPE_UNTRUSTED")
    detail=event["detail"]
    kind=detail.get("eventType")
    if kind not in _EVENT_MAP:
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_OUTCOME_UNSUPPORTED")
    event_id=event.get("id")
    if not isinstance(event_id,str) or re.fullmatch(r"[A-Za-z0-9._:-]{8,180}",event_id) is None:
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_ID_INVALID")
    mail=detail.get("mail")
    if not isinstance(mail,Mapping):
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_MAIL_INVALID")
    provider_id=mail.get("messageId")
    if not isinstance(provider_id,str) or not 4<=len(provider_id)<=255:
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_MESSAGE_ID_INVALID")
    tags=mail.get("tags")
    if not isinstance(tags,Mapping):
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_TAGS_MISSING")
    correlation=tags.get("candidate-activation-correlation")
    if not isinstance(correlation,list) or len(correlation)!=1 or not isinstance(correlation[0],str):
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_CORRELATION_MISSING")
    state=outbox.read_by_correlation(tenant_id=tenant_id,correlation_id=correlation[0],session=session)
    if not isinstance(state,dict) or state.get("state") not in {"PROVIDER_ACCEPTED","DELIVERED","BOUNCED","COMPLAINED"}:
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_SOURCE_NOT_ADMITTED")
    if state.get("provider_message_id")!=provider_id or state.get("aws_region")!=expected_aws_region:
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_PROVIDER_MISMATCH")
    source=mail.get("source")
    destinations=mail.get("destination")
    if not isinstance(source,str) or not isinstance(destinations,list) or len(destinations)!=1:
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_ADDRESS_SOURCE_MISSING")
    sender_digest=sha3_512(source.strip().lower().encode()).hexdigest()
    destination_digests={sha3_512(value.strip().lower().encode()).hexdigest()
        for value in destinations if isinstance(value,str) and value.strip()}
    if sender_digest!=state.get("sender_sha3_512") or state.get("recipient_sha3_512") not in destination_digests:
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_ADDRESS_MISMATCH")
    config=tags.get("ses:configuration-set")
    if not isinstance(config,list) or config!=[state.get("configuration_set")]:
        raise CandidateActivationSesEventError("CANDIDATE_ACTIVATION_SES_EVENT_CONFIGURATION_SET_MISMATCH")
    outcome=_EVENT_MAP[kind]
    try:
        record=outbox.provider_delivery_event(tenant_id=tenant_id,outbox_id=state["outbox_id"],
            provider_message_id=provider_id,outcome=outcome,event_id=event_id,
            now=now,session=session)
    except CandidateActivationOutboxError as error:
        raise CandidateActivationSesEventError(error.code) from error
    return {"schema":"WILSY-CANDIDATE-ACTIVATION-SES-EVENT/V1",
        "tenant_id":tenant_id,"candidate_id":record["candidate_id"],
        "outbox_id":record["outbox_id"],"delivery_state":record["state"],
        "provider_accepted":True,"recipient_delivered":record["state"]=="DELIVERED",
        "candidate_activated":False,"employee_admitted":False}

__all__=["CandidateActivationSesEventError","ingest_verified_candidate_activation_ses_event"]
# ARTIFACT: tools/eos/saas/hr/candidate_activation_ses_event_ingestion.py
# VERSION: v1.0.0-CANDIDATE-ACTIVATION-SES-EVENT-INGESTION
# AUTHORITY BOUNDARY: AWS SES event evidence only; no candidate or employee admission.
# TENANT POSTURE: Exact WILSY tenant, outbox correlation, provider message and address digests.
# FAIL-CLOSED POSTURE: Missing AWS role, correlation, provider or address evidence denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
