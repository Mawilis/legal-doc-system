"""TITLE: WILSY OS HR23 Founder Employee Identity Issuer Attestation
VERSION: v1.0.0-HR23-EXTERNAL-ED25519-IDENTITY-TRUST
AUTHORITY: Independently approved issuer trust, never Owner self-attestation.
EPITOME: Verify external identity issuer Ed25519 proof of an exact tenant,
current Founder principal and employment FEI without granting employee IAM.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/founder_employment_identity_attestation.py
COLLABORATION / OWNERSHIP: Independent HR Director issuer custody, protected
identity trust roots, HR23 agreement source binder and employee admission.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.0-HR23-EXTERNAL-ED25519-IDENTITY-TRUST introduces exact subject
and FEI source-binding, issuer signature, method, approval provenance and expiry.
COMPLIANCE: AGENTS.md; POPIA section 19; ECTA; BCEA section 29.
SECURITY / PRIVACY POSTURE: No identity number or ID document stored here.
TENANT BOUNDARY: Exact tenant/FEI/principal and independent approved key.
AUTHORITY BOUNDARY: Cryptographic identity evidence only, not employee signature.
FINANCIAL AUTHORITY BOUNDARY: No Finance execution.
"""
from __future__ import annotations

from datetime import datetime,timezone,timedelta
from hashlib import sha3_512
import base64
import binascii
import json
import re
from typing import Mapping,Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

VERSION="v1.0.0-HR23-EXTERNAL-ED25519-IDENTITY-TRUST"
_FIELDS=frozenset({
    "schema","tenant_id","principal_id","instruction_id",
    "instruction_revision","verified_legal_name","subject_binding_sha3_512",
    "identity_proof_method","identity_proof_reference",
    "issuer_id","trust_key_id","verified_at","expires_at",
})
_METHODS=frozenset({
    "GOVERNMENT_DOCUMENT_AND_LIVENESS",
    "REGULATED_EID_HIGH_ASSURANCE",
    "IN_PERSON_VERIFIED_IDENTIFICATION",
})
_DIGEST=re.compile(r"^[a-f0-9]{128}$")
_FEI=re.compile(r"^FEI-[A-F0-9]{32}$")


class FounderEmploymentIdentityError(ValueError):
    """Stable denial code; no employee private evidence in diagnostics."""
    def __init__(self,code):
        self.code=code
        super().__init__(code)


def _time(value):
    if isinstance(value,str):
        try:
            value=datetime.fromisoformat(value.replace("Z","+00:00"))
        except ValueError as exc:
            raise FounderEmploymentIdentityError("HR23_IDENTITY_TIME_INVALID") from exc
    if not isinstance(value,datetime) or value.tzinfo is None:
        raise FounderEmploymentIdentityError("HR23_IDENTITY_TIME_INVALID")
    return value.astimezone(timezone.utc)


def _base64(value,size):
    try:
        if not isinstance(value,str) or len(value)>256:
            raise ValueError()
        decoded=base64.b64decode(value,validate=True)
        if len(decoded)!=size:
            raise ValueError()
        return decoded
    except (ValueError,TypeError,binascii.Error) as exc:
        raise FounderEmploymentIdentityError("HR23_IDENTITY_KEY_OR_SIGNATURE_INVALID") from exc


def verify_founder_employee_identity(
    *,claim:Mapping[str,Any],signature_base64:str,trust:Mapping[str,Any],
    tenant_id:str,principal_id:str,instruction_id:str,instruction_revision:int,
    expected_subject_binding_sha3_512:str,now:datetime,
)->dict[str,str]:
    """Verify immutable externally authenticated identity, never an IAM role.

    The caller MUST independently read an approved trust root and a protected
    subject-binding source in the current EOS transaction. Attestation
    verification itself does not admit an employee or grant signing authority.
    """
    if not isinstance(claim,Mapping) or frozenset(claim)!=_FIELDS:
        raise FounderEmploymentIdentityError("HR23_IDENTITY_SCHEMA_INVALID")
    if (not isinstance(trust,Mapping)
        or not isinstance(tenant_id,str) or not isinstance(principal_id,str)
        or not isinstance(instruction_id,str) or not _FEI.fullmatch(instruction_id)
        or type(instruction_revision) is not int or instruction_revision<1
        or not isinstance(expected_subject_binding_sha3_512,str)
        or not _DIGEST.fullmatch(expected_subject_binding_sha3_512)):
        raise FounderEmploymentIdentityError("HR23_IDENTITY_SOURCE_INVALID")
    if (claim.get("schema")!="WILSY-HR23-FOUNDER-IDENTITY-ATTESTATION/V1"
        or claim.get("tenant_id")!=tenant_id
        or claim.get("principal_id")!=principal_id
        or claim.get("instruction_id")!=instruction_id
        or type(claim.get("instruction_revision")) is not int
        or claim["instruction_revision"]!=instruction_revision
        or claim.get("subject_binding_sha3_512")!=expected_subject_binding_sha3_512
        or claim.get("identity_proof_method") not in _METHODS):
        raise FounderEmploymentIdentityError("HR23_IDENTITY_EXACT_SOURCE_MISMATCH")
    for field in ("verified_legal_name","identity_proof_reference","issuer_id","trust_key_id"):
        value=claim.get(field)
        if not isinstance(value,str) or not 3<=len(value.strip())<=220 or value!=value.strip():
            raise FounderEmploymentIdentityError("HR23_IDENTITY_FIELD_INVALID")
    checked=_time(now)
    verified=_time(claim["verified_at"])
    expiry=_time(claim["expires_at"])
    if (verified>checked+timedelta(minutes=5) or expiry<=checked
        or expiry<=verified or expiry-verified>timedelta(days=365)):
        raise FounderEmploymentIdentityError("HR23_IDENTITY_TIME_OUT_OF_POLICY")
    if (trust.get("tenant_id")!=tenant_id
        or trust.get("issuer_id")!=claim["issuer_id"]
        or trust.get("trust_key_id")!=claim["trust_key_id"]
        or trust.get("approval_status")!="APPROVED"
        or trust.get("approval_purpose")!="FOUNDER_EMPLOYMENT_IDENTITY"
        or trust.get("approved_by_principal_id") in (None,principal_id)
        or claim["identity_proof_method"] not in trust.get("allowed_methods",[])):
        raise FounderEmploymentIdentityError("HR23_IDENTITY_ISSUER_NOT_APPROVED")
    if not (_time(trust.get("valid_from"))<=checked<_time(trust.get("valid_until"))
            and _time(trust.get("approved_at"))<=checked):
        raise FounderEmploymentIdentityError("HR23_IDENTITY_ISSUER_NOT_CURRENT")
    pub=_base64(trust.get("public_key_base64"),32)
    sig=_base64(signature_base64,64)
    canonical=json.dumps(dict(claim),sort_keys=True,
                         ensure_ascii=False,separators=(",",":")).encode()
    if len(canonical)>4096:
        raise FounderEmploymentIdentityError("HR23_IDENTITY_CLAIM_TOO_LARGE")
    try:
        Ed25519PublicKey.from_public_bytes(pub).verify(sig,canonical)
    except (InvalidSignature,ValueError) as exc:
        raise FounderEmploymentIdentityError("HR23_IDENTITY_SIGNATURE_INVALID") from exc
    return {
        "issuer_id":claim["issuer_id"],
        "trust_key_id":claim["trust_key_id"],
        "identity_proof_method":claim["identity_proof_method"],
        "subject_binding_sha3_512":expected_subject_binding_sha3_512,
        "claim_sha3_512":sha3_512(canonical).hexdigest(),
        "verified_legal_name":claim["verified_legal_name"],
        "verified_at":verified.isoformat(),
        "expires_at":expiry.isoformat(),
        "identity_verified":"true",
        "employee_admitted":"false",
    }


__all__=["VERSION","FounderEmploymentIdentityError",
         "verify_founder_employee_identity"]

# ARTIFACT: tools/eos/saas/hr/founder_employment_identity_attestation.py
# VERSION: v1.0.0-HR23-EXTERNAL-ED25519-IDENTITY-TRUST
# AUTHORITY BOUNDARY: Independent identity proof only, not an employee signature.
# TENANT POSTURE: Exact principal, tenant, FEI and subject binding.
# FAIL-CLOSED POSTURE: Issuer, cryptographic proof and source drift deny.
# FINANCIAL EXECUTION AUTHORITY: No budget or payment execution.
# END OF WILSY OS SOVEREIGN ARTIFACT
