"""TITLE: WILSY OS Current External Identity Issuer Accreditation Gate
VERSION: v1.0.1-P0-STRICT-PUBLIC-KEY-MATERIAL
AUTHORITY: Independently verified external issuer accreditation source only.
EPITOME: Deny new identity issuance and continued employee work if the
         issuer's exact verified accreditation is absent, revoked or expired.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/workforce/service/identity_issuer_accreditation_currentness.py
COLLABORATION / OWNERSHIP: Employee identity issuer trust, protected signed
         receipt verification, effective employee position currentness.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.0.1-P0-STRICT-PUBLIC-KEY-MATERIAL fails closed on missing, empty or non-string key material before strict base64 decode.
HISTORICAL CHANGELOG: v1.0.0-P0-CURRENT-THIRD-PARTY-ACCREDITATION-READ checks exact
           tenant, issuer, public key, approved trust, independent validator
           and expiry in caller-owned Mongo session.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No personal identity documents or raw evidence.
TENANT BOUNDARY: Exact issuer accreditation scoped to authenticated tenant.
AUTHORITY BOUNDARY: Read-only independent prerequisite; never issues trust.
TRANSACTION BOUNDARY: Caller-provided session with source reads.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import base64
import binascii
from typing import Any, Mapping

from pymongo.errors import PyMongoError

VERSION = "v1.0.1-P0-STRICT-PUBLIC-KEY-MATERIAL"
ACCREDITATIONS = "hr_employee_identity_issuer_accreditations"


class IdentityIssuerAccreditationDenied(ValueError):
    def __init__(self, code="HR_IDENTITY_EXTERNAL_ACCREDITATION_NOT_CURRENT"):
        self.code = code
        super().__init__(code)


def _instant(value: Any) -> datetime:
    if not isinstance(value, datetime):
        raise IdentityIssuerAccreditationDenied()
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def require_current_identity_issuer_accreditation(
    *, database: Any, session: Any, tenant_id: str,
    trust: Mapping[str, Any], observed_at: datetime,
    prohibited_principals: tuple[str, ...] = (),
) -> None:
    """Require an independent CURRENT accreditation for the exact trusted key.

    The protected accreditation registry must be source-governed separately:
    this function does not write it or accept browser-presented credentials.
    """
    if (
        database is None or session is None
        or not isinstance(tenant_id, str) or not tenant_id
        or tenant_id != tenant_id.strip()
        or not isinstance(trust, Mapping)
        or not isinstance(observed_at, datetime)
        or observed_at.tzinfo is None or observed_at.utcoffset() is None
        or trust.get("tenant_id") != tenant_id
        or trust.get("status") != "APPROVED"
        or not isinstance(trust.get("issuer_id"), str)
        or not trust.get("issuer_id")
        or not isinstance(trust.get("trust_key_id"), str)
        or not trust.get("trust_key_id")
        or not isinstance(trust.get("accreditation_reference"), str)
        or not trust.get("accreditation_reference")
    ):
        raise IdentityIssuerAccreditationDenied()
    try:
        encoded_public_key = trust.get("public_key_base64")
        if not isinstance(encoded_public_key, str) or not encoded_public_key:
            raise IdentityIssuerAccreditationDenied()
        material = base64.b64decode(
            encoded_public_key, validate=True,
        )
        if len(material) != 32:
            raise IdentityIssuerAccreditationDenied()
        digest = sha3_512(material).hexdigest()
        if trust.get("public_key_sha3_512") != digest:
            raise IdentityIssuerAccreditationDenied()
        rows = list(database[ACCREDITATIONS].find({
            "tenant_id": tenant_id, "issuer_id": trust["issuer_id"],
            "accreditation_reference": trust["accreditation_reference"],
            "public_key_sha3_512": digest, "status": "VERIFIED",
        }, {"_id": 0, "verified_by": 1, "expires_at": 1},
            session=session).limit(2))
        if len(rows) != 1:
            raise IdentityIssuerAccreditationDenied()
        verifier = rows[0].get("verified_by")
        if (
            not isinstance(verifier, str) or not verifier
            or verifier != trust.get("external_verified_by")
            or verifier in (
                trust["issuer_id"],
                trust.get("created_by"), trust.get("approved_by"),
                *prohibited_principals,
            )
            or _instant(rows[0].get("expires_at"))
                <= observed_at.astimezone(timezone.utc)
        ):
            raise IdentityIssuerAccreditationDenied()
    except IdentityIssuerAccreditationDenied:
        raise
    except (PyMongoError, KeyError, TypeError, ValueError,
            AttributeError, binascii.Error) as error:
        raise IdentityIssuerAccreditationDenied() from error


__all__ = [
    "VERSION", "ACCREDITATIONS", "IdentityIssuerAccreditationDenied",
    "require_current_identity_issuer_accreditation",
]
# ARTIFACT: tools/eos/workforce/service/identity_issuer_accreditation_currentness.py
# VERSION: v1.0.1-P0-STRICT-PUBLIC-KEY-MATERIAL
# AUTHORITY BOUNDARY: No independently current accreditation => no issuer trust.
# TENANT POSTURE: Exact source tenant and pinned public-key fingerprint.
# FAIL-CLOSED POSTURE: Revoked/expired/absent/ambiguous accreditation denies.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
