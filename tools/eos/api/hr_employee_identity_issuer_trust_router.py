"""TITLE: WILSY OS Governed External Employee Identity Issuer Trust
VERSION: v1.2.0-P0-REVISIONED-TRUST-AUDIT-CHAIN-READBACK
AUTHORITY: HR protected identity maker, independent organization checker, and
           separately sourced external identity issuer accreditation.
EPITOME: Propose/approve/revoke issuer public keys under exact tenant,
         Ed25519 proof of possession, evidence source and revisioned audit.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/hr_employee_identity_issuer_trust_router.py
COLLABORATION / OWNERSHIP: Employee principal binding issuer, verified signed
         receipt verifier, employee-position currentness and EOS tenant IAM.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.2.0-P0-REVISIONED-TRUST-AUDIT-CHAIN-READBACK validates exact maker/checker/revoker status sequence, source-to-event key identities, chronology, digest format and current trust/proposal agreement before disclosing audit.
HISTORICAL CHANGELOG: v1.1.0-P0-CURRENT-TRUST-ACCREDITATION-READBACK adds independently checked exact issuer/key readback, refusing revoked trust, stale validity or withdrawn accreditation.
HISTORICAL CHANGELOG: v1.0.0-P0-INDEPENDENT-ISSUER-TRUST-LIFECYCLE creates proposal,
           independent source-controlled approval, revocation and audit.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; ECTA.
SECURITY / PRIVACY POSTURE: Public keys and opaque issuer references only.
TENANT BOUNDARY: Canonical authenticated tenant on every source command.
AUTHORITY BOUNDARY: Issuer key approval never creates identity evidence,
                    employee admission, privileged IAM or a signed offer.
TRANSACTION BOUNDARY: Caller-owned snapshot, majority-journaled Mongo.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import json
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import DuplicateKeyError, PyMongoError
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization, TenantAuthorizationContext,
)
from tools.eos.kernel.db import get_client, get_database
from tools.eos.workforce.service.identity_issuer_accreditation_currentness import (
    require_current_identity_issuer_accreditation, IdentityIssuerAccreditationDenied,
)

VERSION = "v1.2.0-P0-REVISIONED-TRUST-AUDIT-CHAIN-READBACK"
TRUST = "hr_employee_identity_issuer_trust"
PROPOSALS = "hr_employee_identity_issuer_trust_proposals"
EVENTS = "hr_employee_identity_issuer_trust_events"
# An independently managed source must issue these VERIFIED attestations.
# This router has NO endpoint capable of creating accreditation.
ACCREDITATIONS = "hr_employee_identity_issuer_accreditations"

router = APIRouter(
    prefix="/api/hr/workforce/identity-issuer-trust",
    tags=["hr-employee-identity-issuer-trust"],
)
_MAKER = RequireTenantAuthorization(
    "hr:document:highly_sensitive_identity:write",
    "hr_document_highly_sensitive_identity_write",
)
_CHECKER = RequireTenantAuthorization(
    "hr:organization:decide", "hr_organization_decide",
)


class TrustProposal(BaseModel):
    """Public issuer key and key-possession evidence, not a trust grant."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    issuer_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}$")
    trust_key_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}$")
    public_key_base64: str = Field(min_length=40, max_length=128)
    proof_of_possession_base64: str = Field(min_length=80, max_length=128)
    accreditation_reference: str = Field(min_length=12, max_length=180)
    effective_from: datetime
    expires_at: datetime
    reason: str = Field(min_length=12, max_length=1000)


class TrustDecision(BaseModel):
    """Exact revision check required before approving or rejecting trust."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    expected_revision: int = Field(strict=True, ge=1)
    decision: str = Field(pattern=r"^(APPROVE|REJECT)$")
    reason: str = Field(min_length=12, max_length=1000)


class TrustRevocation(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    expected_revision: int = Field(strict=True, ge=1)
    reason: str = Field(min_length=12, max_length=1000)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _timestamp(value: Any) -> datetime:
    if not isinstance(value, datetime):
        raise HTTPException(409, "HR_IDENTITY_TRUST_TIME_INVALID")
    # PyMongo stores UTC BSON as naive UTC datetime by default.
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else (
        value.astimezone(timezone.utc)
    )


def _canonical_claim(*, tenant: str, issuer: str, key: str,
                     public_digest: str, accreditation: str,
                     valid_from: str, valid_until: str) -> bytes:
    return json.dumps({
        "schema": "WILSY-HR-ISSUER-POSSESSION/V1",
        "tenant_id": tenant, "issuer_id": issuer,
        "trust_key_id": key, "public_key_sha3_512": public_digest,
        "accreditation_reference": accreditation,
        "effective_from": valid_from, "expires_at": valid_until,
    }, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _decode(value: str, size: int) -> bytes:
    try:
        decoded = base64.b64decode(value, validate=True)
        if len(decoded) != size:
            raise ValueError("size")
        return decoded
    except (ValueError, TypeError, binascii.Error) as error:
        raise HTTPException(409, "HR_IDENTITY_TRUST_POSSESSION_INVALID") from error


def _verify_possession(row: dict[str, Any], tenant: str) -> str:
    """A signed, key-pinned enrollment claim; no self-attested accreditation."""
    pub = _decode(row["public_key_base64"], 32)
    fingerprint = hashlib.sha3_512(pub).hexdigest()
    claim = _canonical_claim(
        tenant=tenant, issuer=row["issuer_id"], key=row["trust_key_id"],
        public_digest=fingerprint, accreditation=row["accreditation_reference"],
        valid_from=row["effective_from"], valid_until=row["expires_at"],
    )
    try:
        Ed25519PublicKey.from_public_bytes(pub).verify(
            _decode(row["proof_of_possession_base64"], 64), claim,
        )
    except (InvalidSignature, ValueError) as error:
        raise HTTPException(409, "HR_IDENTITY_TRUST_POSSESSION_INVALID") from error
    return fingerprint


def _tx(callback: Any) -> dict[str, Any]:
    client, db = get_client(), get_database()
    if client is None or db is None:
        raise HTTPException(503, "HR_IDENTITY_TRUST_SOURCE_UNAVAILABLE")
    try:
        proposals = db.get_collection(
            PROPOSALS, read_concern=ReadConcern("majority"),
            write_concern=WriteConcern(w="majority", j=True),
        )
        trusts = db.get_collection(
            TRUST, read_concern=ReadConcern("majority"),
            write_concern=WriteConcern(w="majority", j=True),
        )
        events = db.get_collection(
            EVENTS, read_concern=ReadConcern("majority"),
            write_concern=WriteConcern(w="majority", j=True),
        )
        proposals.create_index(
            [("tenant_id", 1), ("proposal_id", 1)], unique=True,
        )
        trusts.create_index(
            [("tenant_id", 1), ("issuer_id", 1), ("trust_key_id", 1)],
            unique=True, name="hr_external_identity_issuer_key_unique",
        )
        events.create_index(
            [("tenant_id", 1), ("actor_id", 1), ("key", 1)], unique=True,
        )
        events.create_index(
            [("tenant_id", 1), ("proposal_id", 1), ("occurred_at", 1)],
            name="hr_identity_issuer_trust_audit",
        )
        with client.start_session() as session:
            return session.with_transaction(
                lambda tx: callback(db, proposals, trusts, events, tx),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except DuplicateKeyError as error:
        raise HTTPException(409, "HR_IDENTITY_TRUST_CONCURRENT_CONFLICT") from error
    except PyMongoError as error:
        raise HTTPException(503, "HR_IDENTITY_TRUST_DATABASE_UNAVAILABLE") from error


def _command(*, context: TenantAuthorizationContext, key: str, action: str,
             payload: dict[str, Any], change: Any) -> dict[str, Any]:
    tenant, actor = context.tenant_id, context.identity.identity_id
    if not tenant or not actor or tenant != tenant.strip() or actor != actor.strip():
        raise HTTPException(403, "HR_IDENTITY_TRUST_ACTOR_INVALID")
    fingerprint = hashlib.sha3_512(json.dumps({
        "tenant": tenant, "actor": actor, "key": key,
        "action": action, "payload": payload,
    }, sort_keys=True, separators=(",", ":"), default=str).encode()).hexdigest()

    def apply(db, proposals, trusts, events, session):
        identity = {"tenant_id": tenant, "actor_id": actor, "key": key}
        previous = events.find_one(identity, session=session)
        if previous is not None:
            if previous.get("fingerprint") != fingerprint:
                raise HTTPException(409, "HR_IDENTITY_TRUST_REPLAY_CONFLICT")
            return previous["response"]
        result, before = change(
            db, proposals, trusts, session, tenant, actor,
        )
        after = result["status"]
        events.insert_one({
            **identity, "proposal_id": result["proposal_id"],
            "issuer_id": result["issuer_id"],
            "trust_key_id": result["trust_key_id"],
            "action": action, "fingerprint": fingerprint,
            "before_status": before, "after_status": after,
            "occurred_at": _now(), "response": result,
        }, session=session)
        return result
    return _tx(apply)


def _public(row: dict[str, Any]) -> dict[str, Any]:
    return {key: row.get(key) for key in (
        "proposal_id", "tenant_id", "issuer_id", "trust_key_id",
        "status", "revision", "effective_from", "expires_at",
        "public_key_sha3_512", "accreditation_reference",
    )}


@router.post("/proposals", status_code=201)
def propose_trust(
    body: TrustProposal,
    key: str = Header(alias="Idempotency-Key", min_length=12, max_length=128),
    context: TenantAuthorizationContext = Depends(_MAKER),
) -> dict[str, Any]:
    """Maker's public-key proposal is not an approved trust root."""
    def change(db, proposals, trusts, session, tenant, actor):
        if actor == body.issuer_id:
            raise HTTPException(403, "HR_IDENTITY_ISSUER_SELF_ENROLLMENT_DENIED")
        if (body.effective_from.tzinfo is None
                or body.expires_at.tzinfo is None):
            raise HTTPException(422, "HR_IDENTITY_TRUST_OFFSET_REQUIRED")
        start = body.effective_from.astimezone(timezone.utc)
        end = body.expires_at.astimezone(timezone.utc)
        now = _now()
        if not now < end or start > now or end <= start:
            raise HTTPException(409, "HR_IDENTITY_TRUST_WINDOW_INVALID")
        row = {
            "tenant_id": tenant, "proposal_id": "HIT-" + uuid4().hex.upper(),
            "issuer_id": body.issuer_id, "trust_key_id": body.trust_key_id,
            "public_key_base64": body.public_key_base64,
            "proof_of_possession_base64": body.proof_of_possession_base64,
            "accreditation_reference": body.accreditation_reference,
            "effective_from": start.isoformat(), "expires_at": end.isoformat(),
            "created_by": actor, "created_at": now,
            "revision": 1, "status": "SUBMITTED", "reason": body.reason,
        }
        row["public_key_sha3_512"] = _verify_possession(row, tenant)
        if trusts.find_one({
            "tenant_id": tenant, "issuer_id": body.issuer_id,
            "trust_key_id": body.trust_key_id,
        }, session=session):
            raise HTTPException(409, "HR_IDENTITY_TRUST_ALREADY_ENROLLED")
        proposals.insert_one(row, session=session)
        return {"schema": "WILSY-HR-ISSUER-TRUST/V1", **_public(row)}, "ABSENT"

    return _command(
        context=context, key=key, action="PROPOSE", change=change,
        payload=body.model_dump(mode="json"),
    )


@router.post("/proposals/{proposal_id}/decision")
def decide_trust(
    proposal_id: str, body: TrustDecision,
    key: str = Header(alias="Idempotency-Key", min_length=12, max_length=128),
    context: TenantAuthorizationContext = Depends(_CHECKER),
) -> dict[str, Any]:
    """Checker requires third-party accreditation and key possession evidence."""
    def change(db, proposals, trusts, session, tenant, actor):
        row = proposals.find_one({
            "tenant_id": tenant, "proposal_id": proposal_id,
            "status": "SUBMITTED", "revision": body.expected_revision,
        }, session=session)
        if row is None:
            raise HTTPException(409, "HR_IDENTITY_TRUST_DECISION_STALE")
        if actor in (row["created_by"], row["issuer_id"]):
            raise HTTPException(403, "HR_IDENTITY_TRUST_INDEPENDENCE_REQUIRED")
        if body.decision == "APPROVE":
            now = _now()
            start = datetime.fromisoformat(row["effective_from"])
            end = datetime.fromisoformat(row["expires_at"])
            if not start <= now < end:
                raise HTTPException(409, "HR_IDENTITY_TRUST_WINDOW_INVALID")
            digest = _verify_possession(row, tenant)
            if digest != row["public_key_sha3_512"]:
                raise HTTPException(409, "HR_IDENTITY_TRUST_KEY_DRIFT")
            accreditation = db[ACCREDITATIONS].find_one({
                "tenant_id": tenant, "issuer_id": row["issuer_id"],
                "accreditation_reference": row["accreditation_reference"],
                "public_key_sha3_512": digest, "status": "VERIFIED",
            }, session=session)
            if not isinstance(accreditation, dict):
                raise HTTPException(409, "HR_IDENTITY_EXTERNAL_ACCREDITATION_REQUIRED")
            validator = accreditation.get("verified_by")
            valid_until = accreditation.get("expires_at")
            if (
                not isinstance(validator, str) or not validator
                or validator in (actor, row["created_by"], row["issuer_id"])
                or not isinstance(valid_until, datetime)
                or _timestamp(valid_until) <= now
                or trusts.find_one({
                    "tenant_id": tenant, "issuer_id": row["issuer_id"],
                    "trust_key_id": row["trust_key_id"],
                }, session=session)
            ):
                raise HTTPException(409, "HR_IDENTITY_EXTERNAL_ACCREDITATION_INVALID")
            trusts.insert_one({
                "tenant_id": tenant,
                "issuer_id": row["issuer_id"],
                "trust_key_id": row["trust_key_id"],
                "status": "APPROVED", "revision": 1,
                "public_key_base64": row["public_key_base64"],
                "public_key_sha3_512": digest,
                "accreditation_reference": row["accreditation_reference"],
                "created_by": row["created_by"], "approved_by": actor,
                "external_verified_by": validator, "approved_at": now,
                "effective_from": start, "expires_at": min(end, _timestamp(valid_until)),
                "proposal_id": proposal_id,
            }, session=session)
        next_status = "APPROVED" if body.decision == "APPROVE" else "REJECTED"
        result = proposals.update_one({
            "tenant_id": tenant, "proposal_id": proposal_id,
            "status": "SUBMITTED", "revision": body.expected_revision,
        }, {"$set": {
            "status": next_status, "decided_by": actor,
            "decided_at": _now(), "decision_reason": body.reason,
        }, "$inc": {"revision": 1}}, session=session)
        if result.modified_count != 1:
            raise HTTPException(409, "HR_IDENTITY_TRUST_DECISION_CONFLICT")
        return {
            "schema": "WILSY-HR-ISSUER-TRUST/V1",
            "tenant_id": tenant, "proposal_id": proposal_id,
            "issuer_id": row["issuer_id"], "trust_key_id": row["trust_key_id"],
            "status": next_status, "revision": body.expected_revision + 1,
            "identity_granted": False, "iam_granted": False,
        }, "SUBMITTED"

    return _command(
        context=context, key=key, action="DECIDE", change=change,
        payload={"proposal_id": proposal_id, **body.model_dump()},
    )


@router.post("/keys/{issuer_id}/{trust_key_id}/revoke")
def revoke_trust(
    issuer_id: str, trust_key_id: str, body: TrustRevocation,
    key: str = Header(alias="Idempotency-Key", min_length=12, max_length=128),
    context: TenantAuthorizationContext = Depends(_CHECKER),
) -> dict[str, Any]:
    """Revoke selected issuer key; signed worker identity admission freezes."""
    def change(db, proposals, trusts, session, tenant, actor):
        current = trusts.find_one({
            "tenant_id": tenant, "issuer_id": issuer_id,
            "trust_key_id": trust_key_id, "status": "APPROVED",
            "revision": body.expected_revision,
        }, session=session)
        if current is None:
            raise HTTPException(409, "HR_IDENTITY_TRUST_REVOCATION_STALE")
        if actor in (issuer_id, current["approved_by"], current["created_by"]):
            raise HTTPException(403, "HR_IDENTITY_TRUST_REVOCATION_INDEPENDENCE_REQUIRED")
        now = _now()
        changed = trusts.update_one({
            "tenant_id": tenant, "issuer_id": issuer_id,
            "trust_key_id": trust_key_id, "status": "APPROVED",
            "revision": body.expected_revision,
        }, {"$set": {
            "status": "REVOKED", "revoked_by": actor,
            "revoked_at": now, "revocation_reason": body.reason,
        }, "$inc": {"revision": 1}}, session=session)
        if changed.modified_count != 1:
            raise HTTPException(409, "HR_IDENTITY_TRUST_REVOCATION_CONFLICT")
        return {
            "schema": "WILSY-HR-ISSUER-TRUST/V1",
            "tenant_id": tenant, "proposal_id": current["proposal_id"],
            "issuer_id": issuer_id, "trust_key_id": trust_key_id,
            "status": "REVOKED", "revision": body.expected_revision + 1,
            "iam_granted": False,
        }, "APPROVED"

    return _command(
        context=context, key=key, action="REVOKE", change=change,
        payload={"issuer_id": issuer_id, "trust_key_id": trust_key_id,
                 **body.model_dump()},
    )


@router.get("/keys/{issuer_id}/{trust_key_id}")
def read_current_issuer_trust(
    issuer_id: str, trust_key_id: str,
    context: TenantAuthorizationContext = Depends(_CHECKER),
) -> dict[str, Any]:
    """Authorized independent readback of current exact issuer/key authority.

    Historic approval alone does not prove an accredited provider today.
    Never exposes identity evidence, signatures or private key material.
    """
    def read(db, proposals, trusts, events, session):
        trust = trusts.find_one({
            "tenant_id": context.tenant_id,
            "issuer_id": issuer_id, "trust_key_id": trust_key_id,
        }, session=session)
        if trust is None:
            raise HTTPException(404, "HR_IDENTITY_TRUST_KEY_NOT_FOUND")
        if trust.get("status") != "APPROVED":
            raise HTTPException(409, "HR_IDENTITY_TRUST_KEY_NOT_CURRENT")
        now = _now()
        if not (
            _timestamp(trust.get("effective_from")) <= now
            < _timestamp(trust.get("expires_at"))
        ):
            raise HTTPException(409, "HR_IDENTITY_TRUST_KEY_NOT_CURRENT")
        try:
            require_current_identity_issuer_accreditation(
                database=db, session=session,
                tenant_id=context.tenant_id, trust=trust, observed_at=now,
                prohibited_principals=(context.identity.identity_id,),
            )
        except IdentityIssuerAccreditationDenied as error:
            raise HTTPException(
                409, "HR_IDENTITY_TRUST_ACCREDITATION_NOT_CURRENT"
            ) from error
        return {
            "schema": "WILSY-HR-CURRENT-IDENTITY-ISSUER-TRUST/V1",
            "tenant_id": context.tenant_id, "issuer_id": issuer_id,
            "trust_key_id": trust_key_id, "status": "APPROVED",
            "accreditation_status": "VERIFIED",
            "revision": trust["revision"],
            "proposal_id": trust["proposal_id"],
            "accreditation_reference": trust["accreditation_reference"],
            "public_key_sha3_512": trust["public_key_sha3_512"],
            "effective_from": trust["effective_from"],
            "expires_at": trust["expires_at"],
            "approved_by": trust["approved_by"],
            "external_verified_by": trust["external_verified_by"],
            "checked_at": now, "identity_admitted": False,
        }
    return _tx(read)


@router.get("/proposals/{proposal_id}/audit")
def read_trust_history(
    proposal_id: str,
    context: TenantAuthorizationContext = Depends(_CHECKER),
) -> dict[str, Any]:
    """Protected independent actor/time/before-after source readback."""
    def scan(db, proposals, trusts, events, session):
        tenant = context.tenant_id
        source = proposals.find_one({
            "tenant_id": tenant, "proposal_id": proposal_id,
        }, session=session)
        if source is None:
            raise HTTPException(404, "HR_IDENTITY_TRUST_PROPOSAL_NOT_FOUND")
        rows = list(events.find({
            "tenant_id": tenant, "proposal_id": proposal_id,
        }, {"_id": 0, "actor_id": 1, "action": 1,
            "occurred_at": 1, "before_status": 1,
            "after_status": 1, "fingerprint": 1,
            "issuer_id": 1, "trust_key_id": 1},
            session=session).sort("occurred_at", 1).limit(4))
        if not rows:
            raise HTTPException(404, "HR_IDENTITY_TRUST_AUDIT_NOT_FOUND")
        if len(rows) > 3:
            raise HTTPException(503, "HR_IDENTITY_TRUST_AUDIT_SOURCE_INVALID")
        edges = {
            "PROPOSE": ("ABSENT", frozenset({"SUBMITTED"})),
            "DECIDE": ("SUBMITTED", frozenset({"APPROVED", "REJECTED"})),
            "REVOKE": ("APPROVED", frozenset({"REVOKED"})),
        }
        expected = "ABSENT"
        last_time = None
        for index, row in enumerate(rows):
            action = row.get("action")
            legal = edges.get(action)
            when = row.get("occurred_at")
            actor = row.get("actor_id")
            digest = row.get("fingerprint")
            if (
                legal is None
                or (index == 0 and action != "PROPOSE")
                or (action == "DECIDE" and index != 1)
                or (action == "REVOKE" and index != 2)
                or (index > 0 and action == "PROPOSE")
                or row.get("before_status") != expected
                or row.get("before_status") != legal[0]
                or row.get("after_status") not in legal[1]
                or row.get("issuer_id") != source.get("issuer_id")
                or row.get("trust_key_id") != source.get("trust_key_id")
                or not isinstance(actor, str) or not actor
                or not isinstance(when, datetime)
                or (last_time is not None and when < last_time)
                or not isinstance(digest, str)
                or len(digest) != 128
                or any(ch not in "0123456789abcdef" for ch in digest)
            ):
                raise HTTPException(503, "HR_IDENTITY_TRUST_AUDIT_SOURCE_INVALID")
            if action == "PROPOSE" and actor != source.get("created_by"):
                raise HTTPException(503, "HR_IDENTITY_TRUST_AUDIT_SOURCE_INVALID")
            if action == "DECIDE" and actor in (
                source.get("created_by"), source.get("issuer_id"),
            ):
                raise HTTPException(503, "HR_IDENTITY_TRUST_AUDIT_SOURCE_INVALID")
            if action == "REVOKE" and actor in (
                source.get("created_by"), source.get("issuer_id"),
                rows[1].get("actor_id"),
            ):
                raise HTTPException(503, "HR_IDENTITY_TRUST_AUDIT_SOURCE_INVALID")
            expected = row["after_status"]
            last_time = when
        if expected in ("SUBMITTED", "APPROVED", "REJECTED"):
            if source.get("status") != expected:
                raise HTTPException(503, "HR_IDENTITY_TRUST_AUDIT_SOURCE_INVALID")
        elif expected == "REVOKED":
            if source.get("status") != "APPROVED":
                raise HTTPException(503, "HR_IDENTITY_TRUST_AUDIT_SOURCE_INVALID")
        else:
            raise HTTPException(503, "HR_IDENTITY_TRUST_AUDIT_SOURCE_INVALID")
        if expected in ("APPROVED", "REVOKED"):
            key = trusts.find_one({
                "tenant_id": tenant, "issuer_id": source["issuer_id"],
                "trust_key_id": source["trust_key_id"],
                "proposal_id": proposal_id,
            }, session=session)
            if key is None or key.get("status") != expected:
                raise HTTPException(503, "HR_IDENTITY_TRUST_AUDIT_SOURCE_INVALID")
        return {
            "schema": "WILSY-HR-ISSUER-TRUST-AUDIT/V1",
            "tenant_id": tenant, "proposal_id": proposal_id,
            "latest_status": expected, "events": rows,
        }
    return _tx(scan)


__all__ = [
    "router", "TrustProposal", "TrustDecision", "TrustRevocation",
    "TRUST", "PROPOSALS", "EVENTS", "ACCREDITATIONS",
]
# ARTIFACT: tools/eos/api/hr_employee_identity_issuer_trust_router.py
# VERSION: v1.2.0-P0-REVISIONED-TRUST-AUDIT-CHAIN-READBACK
# AUTHORITY BOUNDARY: No external accreditation => no approved trust key.
# TENANT POSTURE: Exact principal and tenant, independent maker/checker.
# FAIL-CLOSED POSTURE: Key possession alone does not grant institutional trust.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
