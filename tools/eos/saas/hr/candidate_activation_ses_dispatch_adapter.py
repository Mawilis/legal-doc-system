"""TITLE: WILSY EOS candidate activation AWS SES dispatch adapter.
VERSION: v1.0.0-CANDIDATE-ACTIVATION-SES-DISPATCH
AUTHORITY: Provider transport only; no identity, activation or delivery authority.
EPITOME: Send an activation notice only from independently verified contact-source verification, purpose-specific notice authorization, sender and KMS-released challenge sources.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_activation_ses_dispatch_adapter.py
COLLABORATION / OWNERSHIP: WILSY EOS HR lifecycle, candidate identity, IAM and security owners.
CERTIFICATION / UPDATE DATE: 2026-12-10.
CHANGELOG: v1.0.0-CANDIDATE-ACTIVATION-SES-DISPATCH adds source-bound SES activation notice transport with explicit provider-accepted-not-delivered result.
COMPLIANCE: POPIA section 19; GDPR Article 32; AWS SES.
SECURITY / PRIVACY POSTURE: HTTPS-only activation URL; no challenge or recipient persistence in this adapter.
TENANT BOUNDARY: Exact tenant/candidate/principal/outbox binding.
AUTHORITY BOUNDARY: Caller verifies candidate contact, consent, sender and worker IAM; adapter only sends.
FINANCIAL EXECUTION AUTHORITY: None.
FINANCIAL AUTHORITY BOUNDARY: No financial execution or payment authority; this artifact performs provider transport for an already-authorized candidate activation notice only.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha3_256, sha3_512
from typing import Any
from urllib.parse import urlsplit, parse_qs
import re

class CandidateActivationSesDispatchError(RuntimeError):
    def __init__(self,code:str):
        self.code=code
        super().__init__(code)

@dataclass(frozen=True,slots=True)
class VerifiedCandidateActivationNoticeSource:
    tenant_id:str
    candidate_id:str
    principal_id:str
    outbox_id:str
    recipient_email:str
    contact_source_verified:bool
    notice_authorization_reference:str
    sender_email:str
    sender_policy_reference:str
    configuration_set:str
    activation_url:str
    activation_hostname:str
    activation_token:str
    expires_at:datetime

def _text(v:Any,label:str,max_len:int=240)->str:
    if not isinstance(v,str) or not 1<=len(v.strip())<=max_len or v!=v.strip():
        raise CandidateActivationSesDispatchError(f"CANDIDATE_ACTIVATION_SES_{label}_INVALID")
    return v

def _email(v:Any,label:str)->str:
    value=_text(v,label,254)
    if re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",value) is None:
        raise CandidateActivationSesDispatchError(f"CANDIDATE_ACTIVATION_SES_{label}_INVALID")
    return value

def submit_candidate_activation_notice_to_ses(*, claim:dict[str,Any],
    source:VerifiedCandidateActivationNoticeSource, ses_client:Any,
    configured_region:str, now:datetime)->dict[str,Any]:
    """Call SES only after caller's exact protected source resolution."""
    if not isinstance(claim,dict) or not isinstance(source,VerifiedCandidateActivationNoticeSource):
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_VERIFIED_SOURCE_REQUIRED")
    if not isinstance(now,datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_CLOCK_INVALID")
    now=now.astimezone(timezone.utc)
    region=_text(configured_region,"REGION",50)
    if ses_client is None or getattr(getattr(ses_client,"meta",None),"region_name",None)!=region:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_REGION_CLIENT_REQUIRED")
    for name,value in (("TENANT",source.tenant_id),("CANDIDATE",source.candidate_id),
                       ("PRINCIPAL",source.principal_id),("OUTBOX",source.outbox_id)):
        _text(value,name,180)
    if (claim.get("tenant_id")!=source.tenant_id or claim.get("candidate_id")!=source.candidate_id
        or claim.get("principal_id")!=source.principal_id or claim.get("outbox_id")!=source.outbox_id
        or claim.get("sender_policy_id")!=source.sender_policy_reference
        or claim.get("state")!="IN_FLIGHT"):
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_OUTBOX_SOURCE_MISMATCH")
    if source.activation_token!=claim.get("challenge_token"):
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_OUTBOX_TOKEN_MISMATCH")
    if source.contact_source_verified is not True or source.notice_authorization_reference != claim.get("authorization_id"):
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_NOTICE_AUTHORIZATION_REQUIRED")
    sender=_email(source.sender_email,"SENDER_EMAIL")
    recipient=_email(source.recipient_email,"RECIPIENT_EMAIL")
    _text(source.notice_authorization_reference,"NOTICE_AUTHORIZATION")
    _text(source.sender_policy_reference,"SENDER_POLICY")
    config=_text(source.configuration_set,"CONFIGURATION_SET",64)
    if re.fullmatch(r"[A-Za-z0-9_-]+",config) is None:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_CONFIGURATION_SET_INVALID")
    expires=source.expires_at
    if not isinstance(expires,datetime) or expires.tzinfo is None or expires.utcoffset() is None or expires<=now:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_CHALLENGE_EXPIRED")
    token=_text(source.activation_token,"ACTIVATION_TOKEN",512)
    url=urlsplit(_text(source.activation_url,"ACTIVATION_URL",2048))
    host=_text(source.activation_hostname,"ACTIVATION_HOST",255).lower()
    try: port=url.port
    except ValueError as error: raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_URL_INVALID") from error
    if (url.scheme!="https" or url.hostname!=host or port not in (None,443)
        or url.username or url.password or url.fragment or not url.path.startswith("/candidate-activation/")):
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_URL_INVALID")
    query=parse_qs(url.query,strict_parsing=True)
    if set(query)!={"token"} or len(query["token"])!=1 or query["token"][0]!=token:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_TOKEN_URL_MISMATCH")
    correlation=sha3_256((source.tenant_id+"|"+source.candidate_id+"|"+source.outbox_id).encode()).hexdigest()[:32]
    email={
        "FromEmailAddress":sender,"Destination":{"ToAddresses":[recipient]},
        "Content":{"Simple":{
            "Subject":{"Data":"Activate your WILSY candidate account","Charset":"UTF-8"},
            "Body":{"Text":{"Data":
                "Your candidate account is ready for activation. Complete activation before the link expires.\n\n"
                "Activate securely: "+source.activation_url+"\n\n"
                "Activation does not constitute an employment offer acceptance or employee admission.\n",
                "Charset":"UTF-8"}}}},
        "ConfigurationSetName":config,
        "EmailTags":[{"Name":"candidate-activation-correlation","Value":correlation}],
    }
    try: result=ses_client.send_email(**email)
    except Exception as error:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_OUTCOME_UNCERTAIN") from error
    message_id=result.get("MessageId") if isinstance(result,dict) else None
    if not isinstance(message_id,str) or not 4<=len(message_id)<=255:
        raise CandidateActivationSesDispatchError("CANDIDATE_ACTIVATION_SES_OUTCOME_UNCERTAIN")
    return {"tenant_id":source.tenant_id,"candidate_id":source.candidate_id,
        "principal_id":source.principal_id,"outbox_id":source.outbox_id,
        "provider":"AWS_SES","provider_message_id":message_id,
        "provider_accepted":True,"recipient_delivered":False,
        "candidate_activated":False,"employee_admitted":False,
        "correlation_id":correlation,"activation_token_sha3_512":sha3_512(token.encode()).hexdigest(),
        "sender_sha3_512":sha3_512(sender.lower().encode()).hexdigest(),
        "recipient_sha3_512":sha3_512(recipient.lower().encode()).hexdigest(),
        "configuration_set":config,"aws_region":region}

__all__=["CandidateActivationSesDispatchError","VerifiedCandidateActivationNoticeSource",
         "submit_candidate_activation_notice_to_ses"]
# ARTIFACT: tools/eos/saas/hr/candidate_activation_ses_dispatch_adapter.py
# VERSION: v1.0.0-CANDIDATE-ACTIVATION-SES-DISPATCH
# AUTHORITY BOUNDARY: AWS SES transport only; no activation or delivery claim.
# TENANT POSTURE: Exact candidate and outbox scope.
# FAIL-CLOSED POSTURE: Unverified contact, consent, sender, URL or source denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution or payment authority; SES transport only.
# END OF WILSY OS SOVEREIGN ARTIFACT
