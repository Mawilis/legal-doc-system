"""TITLE: WILSY OS Protected Employee-to-Principal Identity Binding Issuer
VERSION: v1.10.1-P0-SIGNED-EVIDENCE-STRING-GUARD
AUTHORITY: Independently authorized HR employee-relation maker and organization
           checker, joined to an independently verified identity evidence receipt.
EPITOME: Propose, submit and independently verify a dated, exact-tenant
         employee-to-authenticated-principal link under durable Mongo custody.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/hr_employee_principal_binding_router.py
COLLABORATION / OWNERSHIP: HR03 governed employee assignments, W3B workforce
         identity currentness and EOS tenant authorization.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.10.1-P0-SIGNED-EVIDENCE-STRING-GUARD rejects missing/non-string identity attestation signatures before verification, closing type-check errors without weakening signature proof.
HISTORICAL CHANGELOG: v1.10.0-P0-CURRENT-ISSUER-ACCREDITATION denies new identity issuance and verified readback when independent current issuer accreditation is absent, withdrawn or expired.
HISTORICAL CHANGELOG: v1.9.0-P0-INDEPENDENT-IDENTITY-AUDIT-READBACK provides independent checker-only immutable identity command history readback with exact source actor/time/before-after.
HISTORICAL CHANGELOG: v1.8.0-P0-IDENTITY-ISSUER-BEFORE-AFTER-AUDIT records immutable actor/time/tenant/proposal/employee/principal and before/after status on all issuance commands.
HISTORICAL CHANGELOG: v1.7.0-P0-CURRENT-SIGNED-IDENTITY-READBACK verifies live signer receipt, approved trust and signed digest inside snapshot read before reporting proof_current.
HISTORICAL CHANGELOG: v1.6.0-P0-INDEPENDENT-MAKER-PROVENANCE retains maker principal provenance for independent live signed identity receipt revalidation.
HISTORICAL CHANGELOG: v1.5.0-P0-SIGNED-TRUST-KEY-IDENTITY-PINNING selects exact signed trust_key_id, refusing ambiguous issuer rotations and unpinned evidence.
HISTORICAL CHANGELOG: v1.4.0-P0-IDENTITY-TRUST-EXPIRY-CUSTODY persists signed proof expiry and exact issuer-trust key provenance for live admission currentness rechecks.
HISTORICAL CHANGELOG: v1.3.0-P0-CRYPTOGRAPHIC-IDENTITY-ISSUANCE verifies Ed25519 signed exact subject evidence against independently approved current issuer trust before binding write.
HISTORICAL CHANGELOG: v1.2.0-P0-IDENTITY-LINK-REVOCATION adds checker-authorized exact-revision identity link revocation, preserving historical event and freezing employee-position read gate.
HISTORICAL CHANGELOG: v1.1.0-P0-VERIFIED-IDENTITY-READBACK exposes exact-tenant, checker-only verified binding and evidence provenance readback without employment or IAM claims.
HISTORICAL CHANGELOG: v1.0.0-P0-INDEPENDENT-EMPLOYEE-IDENTITY-BINDING-ISSUER adds
           source-admitted independent maker/checker, immutable events,
           revision CAS and identity-evidence-issuer prerequisite.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Opaque identifiers, verified evidence references only.
TENANT BOUNDARY: All sources and unique indexes scope exact tenant.
AUTHORITY BOUNDARY: VERIFIED binding is NOT employee admission, IAM, legal
                    signature, role grant or workforce relationship issuance.
TRANSACTION BOUNDARY: One snapshot-majority Mongo transaction per command.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from hashlib import sha3_512
from json import dumps
from typing import Any, Literal
from uuid import uuid4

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
from tools.eos.workforce.service.employee_identity_signature_verifier import (
    verify_employee_identity_attestation, EmployeeIdentityProofDenied,
)
from tools.eos.workforce.service.identity_issuer_accreditation_currentness import (
    require_current_identity_issuer_accreditation, IdentityIssuerAccreditationDenied,
)
from tools.eos.workforce.service.employee_position_currentness_gate import (
    BINDINGS_COLLECTION, EMPLOYEES_COLLECTION,
)

router = APIRouter(
    prefix="/api/hr/workforce/identity-bindings",
    tags=["hr-employee-identity-bindings"],
)
_MAKER = RequireTenantAuthorization(
    "hr:employee_relation:write", "hr_employee_relation_write",
)
_CHECKER = RequireTenantAuthorization(
    "hr:organization:decide", "hr_organization_decide",
)
_PROPOSALS = "hr_employee_principal_binding_proposals"
_EVENTS = "hr_employee_principal_binding_events"
# Independent issuer source is not writable by this router. Absence denies.
_IDENTITY_EVIDENCE = "hr_employee_identity_verification_receipts"
_IDENTITY_TRUST = "hr_employee_identity_issuer_trust"


class BindingProposal(BaseModel):
    """Proposed identity linkage; never an immediately verified assignment."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    employee_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,179}$")
    principal_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,179}$")
    evidence_reference: str = Field(min_length=12, max_length=180)
    effective_from: date
    reason: str = Field(min_length=8, max_length=1000)


class BindingDecision(BaseModel):
    """Checker disposition of an exact submitted proposal revision."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    expected_revision: int = Field(strict=True, ge=1)
    decision: Literal["VERIFY", "REJECT"]
    reason: str = Field(min_length=8, max_length=1000)


class BindingRevision(BaseModel):
    """Maker submission or checker revocation requires exact source revision."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    expected_revision: int = Field(strict=True, ge=1)
    reason: str = Field(min_length=8, max_length=1000)


def _now() -> datetime:
    """Authoritative current UTC transaction/decision observation time."""
    return datetime.now(timezone.utc)


def _public(row: dict[str, Any]) -> dict[str, Any]:
    """Project opaque lineage without identity evidence or private data."""
    return {k: row.get(k) for k in (
        "proposal_id", "tenant_id", "employee_id", "principal_id",
        "status", "revision", "effective_from", "effective_until",
        "verified_by", "verification_reference", "decided_at",
    )}


def _transaction(callback: Any) -> dict[str, Any]:
    """Own source+audit changes in a single snapshot-majority transaction."""
    client, db = get_client(), get_database()
    if client is None or db is None:
        raise HTTPException(503, "HR_IDENTITY_BINDING_SOURCE_UNAVAILABLE")
    try:
        proposed = db.get_collection(
            _PROPOSALS, write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        )
        bindings = db.get_collection(
            BINDINGS_COLLECTION, write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        )
        events = db.get_collection(
            _EVENTS, write_concern=WriteConcern(w="majority", j=True),
            read_concern=ReadConcern("majority"),
        )
        # Indexes created before the transaction, never after issuing trust.
        proposed.create_index([("tenant_id", 1), ("proposal_id", 1)], unique=True)
        bindings.create_index(
            [("tenant_id", 1), ("principal_id", 1)], unique=True,
            name="hr_identity_unique_principal",
        )
        bindings.create_index(
            [("tenant_id", 1), ("employee_id", 1)], unique=True,
            name="hr_identity_unique_employee",
        )
        events.create_index(
            [("tenant_id", 1), ("actor_id", 1), ("key", 1)], unique=True,
        )
        events.create_index([
            ("tenant_id", 1), ("proposal_id", 1), ("occurred_at", 1),
        ], name="hr_employee_identity_issuance_history")
        with client.start_session() as session:
            return session.with_transaction(
                lambda tx: callback(db, proposed, bindings, events, tx),
                read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except DuplicateKeyError as error:
        raise HTTPException(409, "HR_IDENTITY_BINDING_CONFLICT") from error
    except PyMongoError as error:
        raise HTTPException(503, "HR_IDENTITY_BINDING_DATABASE_UNAVAILABLE") from error


def _command(
    *, context: TenantAuthorizationContext, key: str, action: str,
    payload: dict[str, Any], callback: Any,
) -> dict[str, Any]:
    """Replay same actor/tenant/key/fingerprint only, never divergent commands."""
    tenant, actor = context.tenant_id, context.identity.identity_id
    fingerprint = sha3_512(dumps({
        "tenant": tenant, "actor": actor, "key": key,
        "action": action, "payload": payload,
    }, sort_keys=True, separators=(",", ":"), default=str).encode()).hexdigest()

    def apply(db: Any, proposals: Any, bindings: Any, events: Any, tx: Any):
        identity = {"tenant_id": tenant, "actor_id": actor, "key": key}
        previous = events.find_one(identity, session=tx)
        if previous is not None:
            if previous.get("fingerprint") != fingerprint:
                raise HTTPException(409, "HR_IDENTITY_BINDING_IDEMPOTENCY_CONFLICT")
            return previous["response"]
        response = callback(db, proposals, bindings, tx, tenant, actor)
        prior_status = {
            "PROPOSE": "ABSENT", "SUBMIT": "DRAFT",
            "DECIDE": "SUBMITTED", "REVOKE": "VERIFIED",
        }.get(action)
        after_status = response.get("status")
        if prior_status is None or after_status not in {
                "DRAFT", "SUBMITTED", "VERIFIED", "REJECTED", "REVOKED"}:
            raise HTTPException(503, "HR_IDENTITY_AUDIT_STATE_INVALID")
        events.insert_one({
            **identity, "action": action, "fingerprint": fingerprint,
            "before_status": prior_status, "after_status": after_status,
            "employee_id": response.get("employee_id"),
            "principal_id": response.get("principal_id"),
            "proposal_id": response.get("proposal_id"),
            "occurred_at": _now(), "response": response,
        }, session=tx)
        return response

    return _transaction(apply)


@router.post("/proposals", status_code=201)
def propose_binding(
    body: BindingProposal,
    key: str = Header(alias="Idempotency-Key", min_length=12, max_length=128),
    context: TenantAuthorizationContext = Depends(_MAKER),
) -> dict[str, Any]:
    """Maker proposes source IDs; no proof or workforce authority is created."""
    def apply(db, proposals, bindings, tx, tenant, actor):
        employee = db[EMPLOYEES_COLLECTION].find_one({
            "tenantId": tenant, "employeeId": body.employee_id,
            "isActive": True, "deletedAt": None,
        }, {"_id": 1}, session=tx)
        if employee is None:
            raise HTTPException(404, "HR_IDENTITY_EMPLOYEE_NOT_FOUND")
        if bindings.find_one({"tenant_id": tenant, "$or": [
            {"employee_id": body.employee_id}, {"principal_id": body.principal_id},
        ]}, session=tx):
            raise HTTPException(409, "HR_IDENTITY_ALREADY_LINKED")
        proposed = {
            "tenant_id": tenant, "proposal_id": "HIB-" + uuid4().hex.upper(),
            "employee_id": body.employee_id, "principal_id": body.principal_id,
            "evidence_reference": body.evidence_reference,
            "effective_from": body.effective_from.isoformat(),
            "created_by": actor, "status": "DRAFT", "revision": 1,
            "created_at": _now(), "reason": body.reason,
        }
        proposals.insert_one(proposed, session=tx)
        return {"schema": "WILSY-HR-IDENTITY-BINDING/V1", **_public(proposed)}
    return _command(context=context, key=key, action="PROPOSE",
                    payload=body.model_dump(mode="json"), callback=apply)


@router.post("/proposals/{proposal_id}/submit")
def submit_binding(
    proposal_id: str, body: BindingRevision,
    key: str = Header(alias="Idempotency-Key", min_length=12, max_length=128),
    context: TenantAuthorizationContext = Depends(_MAKER),
) -> dict[str, Any]:
    """Maker submits exact version to independent verifier."""
    def apply(db, proposals, bindings, tx, tenant, actor):
        row = proposals.find_one({
            "tenant_id": tenant, "proposal_id": proposal_id,
            "revision": body.expected_revision, "status": "DRAFT",
            "created_by": actor,
        }, session=tx)
        if row is None:
            raise HTTPException(409, "HR_IDENTITY_SUBMISSION_NOT_CURRENT")
        result = proposals.update_one({
            "tenant_id": tenant, "proposal_id": proposal_id,
            "revision": body.expected_revision, "status": "DRAFT",
            "created_by": actor,
        }, {"$set": {"status": "SUBMITTED", "submitted_at": _now(),
                     "submitted_by": actor, "submission_reason": body.reason},
            "$inc": {"revision": 1}}, session=tx)
        if result.modified_count != 1:
            raise HTTPException(409, "HR_IDENTITY_SUBMISSION_CONFLICT")
        return {"schema": "WILSY-HR-IDENTITY-BINDING/V1",
                "proposal_id": proposal_id, "tenant_id": tenant,
                "employee_id": row["employee_id"],
                "principal_id": row["principal_id"],
                "status": "SUBMITTED", "revision": body.expected_revision + 1}
    return _command(context=context, key=key, action="SUBMIT",
                    payload={"proposal_id": proposal_id, **body.model_dump()},
                    callback=apply)


@router.post("/proposals/{proposal_id}/decision")
def decide_binding(
    proposal_id: str, body: BindingDecision,
    key: str = Header(alias="Idempotency-Key", min_length=12, max_length=128),
    context: TenantAuthorizationContext = Depends(_CHECKER),
) -> dict[str, Any]:
    """Independent checker verifies exact issuer receipt before creating a binding.

    An unconfigured independent receipt issuer intentionally denies verification.
    Neither the maker nor the subject principal may verify themselves.
    """
    def apply(db, proposals, bindings, tx, tenant, actor):
        row = proposals.find_one({
            "tenant_id": tenant, "proposal_id": proposal_id,
            "revision": body.expected_revision, "status": "SUBMITTED",
        }, session=tx)
        if row is None:
            raise HTTPException(409, "HR_IDENTITY_DECISION_NOT_CURRENT")
        if actor in (row["created_by"], row["principal_id"],
                     row.get("submitted_by")):
            raise HTTPException(403, "HR_IDENTITY_INDEPENDENCE_REQUIRED")
        if body.decision == "VERIFY":
            employee = db[EMPLOYEES_COLLECTION].find_one({
                "tenantId": tenant, "employeeId": row["employee_id"],
                "isActive": True, "deletedAt": None,
            }, {"_id": 1}, session=tx)
            principal = db["principal_authorities"].find_one({
                "principal_id": row["principal_id"], "status": "ACTIVE",
            }, {"_id": 1}, session=tx)
            member = db["tenant_memberships"].find_one({
                "tenant_id": tenant, "principal_id": row["principal_id"],
                "status": "ACTIVE",
            }, {"_id": 1}, session=tx)
            if employee is None or principal is None or member is None:
                raise HTTPException(409, "HR_IDENTITY_SUBJECT_NOT_ACTIVE")
            evidence = db[_IDENTITY_EVIDENCE].find_one({
                "tenant_id": tenant, "employee_id": row["employee_id"],
                "principal_id": row["principal_id"],
                "evidence_reference": row["evidence_reference"],
                "status": "VERIFIED",
            }, {"_id": 0, "claim": 1, "signature_base64": 1,
                "issuer_id": 1}, session=tx)
            if not isinstance(evidence, dict) or not isinstance(
                    evidence.get("claim"), dict):
                raise HTTPException(409, "HR_IDENTITY_INDEPENDENT_EVIDENCE_REQUIRED")
            claim = evidence["claim"]
            trust = db[_IDENTITY_TRUST].find_one({
                "tenant_id": tenant, "issuer_id": evidence.get("issuer_id"),
                "trust_key_id": claim.get("trust_key_id"),
                "status": "APPROVED",
            }, session=tx)
            # The external accreditation must remain current even if the
            # signing key row has not yet been expressly revoked.
            try:
                require_current_identity_issuer_accreditation(
                    database=db, session=tx, tenant_id=tenant,
                    trust=trust, observed_at=_now(),
                    prohibited_principals=(
                        actor, row["created_by"], row["principal_id"],
                    ),
                )
            except IdentityIssuerAccreditationDenied as error:
                raise HTTPException(
                    409, "HR_IDENTITY_EXTERNAL_ACCREDITATION_NOT_CURRENT"
                ) from error
            try:
                signature_base64 = evidence.get("signature_base64")
                if not isinstance(signature_base64, str) or not signature_base64.strip():
                    raise HTTPException(409, "HR_IDENTITY_INDEPENDENT_EVIDENCE_REQUIRED")
                fingerprint = verify_employee_identity_attestation(
                    claim=claim, signature_base64=signature_base64,
                    trust=trust, tenant_id=tenant,
                    employee_id=row["employee_id"],
                    principal_id=row["principal_id"],
                    evidence_reference=row["evidence_reference"],
                    checker_principal_id=actor,
                    maker_principal_id=row["created_by"],
                    now=_now(),
                )
            except EmployeeIdentityProofDenied as error:
                raise HTTPException(
                    409, "HR_IDENTITY_INDEPENDENT_EVIDENCE_REQUIRED"
                ) from error
            if bindings.find_one({"tenant_id": tenant, "$or": [
                {"principal_id": row["principal_id"]},
                {"employee_id": row["employee_id"]},
            ]}, session=tx):
                raise HTTPException(409, "HR_IDENTITY_ALREADY_LINKED")
            if date.fromisoformat(row["effective_from"]) > _now().date():
                raise HTTPException(409, "HR_IDENTITY_FUTURE_ACTIVATION_DENIED")
            bindings.insert_one({
                "tenant_id": tenant, "principal_id": row["principal_id"],
                "employee_id": row["employee_id"], "status": "VERIFIED",
                "verification_reference": row["evidence_reference"],
                "verified_by": actor, "created_by": row["created_by"],
                "revision": 1,
                "effective_from": row["effective_from"], "effective_until": None,
                "verified_at": _now(), "evidence_fingerprint": fingerprint,
                "proof_expires_at": datetime.fromisoformat(
                    claim["expires_at"].replace("Z", "+00:00")
                ),
                "proof_issuer_id": claim["issuer_id"],
                "trust_key_id": trust["trust_key_id"],
                "proposal_id": proposal_id,
            }, session=tx)
        result = proposals.update_one({
            "tenant_id": tenant, "proposal_id": proposal_id,
            "status": "SUBMITTED", "revision": body.expected_revision,
        }, {"$set": {
            "status": "VERIFIED" if body.decision == "VERIFY" else "REJECTED",
            "decided_by": actor, "decided_at": _now(),
            "decision_reason": body.reason,
        }, "$inc": {"revision": 1}}, session=tx)
        if result.modified_count != 1:
            raise HTTPException(409, "HR_IDENTITY_DECISION_CONFLICT")
        return {
            "schema": "WILSY-HR-IDENTITY-BINDING/V1",
            "tenant_id": tenant, "proposal_id": proposal_id,
            "employee_id": row["employee_id"],
            "principal_id": row["principal_id"],
            "status": "VERIFIED" if body.decision == "VERIFY" else "REJECTED",
            "revision": body.expected_revision + 1,
            "employee_admitted": False, "iam_granted": False,
        }
    return _command(context=context, key=key, action="DECIDE",
                    payload={"proposal_id": proposal_id, **body.model_dump()},
                    callback=apply)


@router.post("/employees/{employee_id}/revoke")
def revoke_verified_binding(
    employee_id: str, body: BindingRevision,
    key: str = Header(alias="Idempotency-Key", min_length=12, max_length=128),
    context: TenantAuthorizationContext = Depends(_CHECKER),
) -> dict[str, Any]:
    """Independent checker revokes current identity linkage by exact revision.

    Revoking an identity link freezes employee-specific position admission
    without deleting workforce, HR graph or prior institutional evidence.
    """
    def apply(db, proposals, bindings, tx, tenant, actor):
        existing = bindings.find_one({
            "tenant_id": tenant, "employee_id": employee_id,
            "revision": body.expected_revision, "status": "VERIFIED",
        }, session=tx)
        if existing is None:
            raise HTTPException(409, "HR_IDENTITY_REVOCATION_NOT_CURRENT")
        if actor in (existing.get("principal_id"), existing.get("verified_by")):
            raise HTTPException(403, "HR_IDENTITY_INDEPENDENT_REVOCATION_REQUIRED")
        now = _now()
        result = bindings.update_one({
            "tenant_id": tenant, "employee_id": employee_id,
            "revision": body.expected_revision, "status": "VERIFIED",
        }, {"$set": {"status": "REVOKED", "effective_until": now.date().isoformat(),
                     "revoked_by": actor, "revoked_at": now,
                     "revocation_reason": body.reason},
            "$inc": {"revision": 1}}, session=tx)
        if result.modified_count != 1:
            raise HTTPException(409, "HR_IDENTITY_REVOCATION_CONFLICT")
        return {
            "schema": "WILSY-HR-IDENTITY-BINDING-REVOCATION/V1",
            "tenant_id": tenant, "employee_id": employee_id,
            "principal_id": existing["principal_id"],
            "proposal_id": existing["proposal_id"],
            "status": "REVOKED", "previous_revision": body.expected_revision,
            "revision": body.expected_revision + 1, "revoked_by": actor,
            "revoked_at": now, "iam_revoked": False,
        }
    return _command(
        context=context, key=key, action="REVOKE",
        payload={"employee_id": employee_id, **body.model_dump()}, callback=apply,
    )


@router.get("/employees/{employee_id}/verified-binding")
def read_verified_employee_binding(
    employee_id: str,
    context: TenantAuthorizationContext = Depends(_CHECKER),
) -> dict[str, Any]:
    """Read exact current signed identity binding with independent proof checks.

    A historical VERIFIED row is insufficient: issuer receipt status, signature,
    proof expiry and independent trust must still be CURRENT. This is not an
    employee-position, workforce admission or IAM permission grant.
    """
    def read(db, proposals, bindings, tx, tenant, actor):
        row = bindings.find_one({
            "tenant_id": tenant, "employee_id": employee_id,
            "status": "VERIFIED",
        }, session=tx)
        if row is None:
            raise HTTPException(404, "HR_IDENTITY_BINDING_NOT_FOUND")
        evidence = db[_IDENTITY_EVIDENCE].find_one({
            "tenant_id": tenant, "employee_id": employee_id,
            "principal_id": row.get("principal_id"),
            "evidence_reference": row.get("verification_reference"),
            "issuer_id": row.get("proof_issuer_id"), "status": "VERIFIED",
        }, session=tx)
        if not isinstance(evidence, dict) or not isinstance(
                evidence.get("claim"), dict):
            raise HTTPException(409, "HR_IDENTITY_CURRENT_PROOF_UNAVAILABLE")
        trust = db[_IDENTITY_TRUST].find_one({
            "tenant_id": tenant, "issuer_id": row.get("proof_issuer_id"),
            "trust_key_id": row.get("trust_key_id"),
            "status": "APPROVED",
        }, session=tx)
        try:
            require_current_identity_issuer_accreditation(
                database=db, session=tx, tenant_id=tenant,
                trust=trust, observed_at=_now(),
                prohibited_principals=(
                    actor, row["created_by"], row["principal_id"],
                ),
            )
            signature_base64 = evidence.get("signature_base64")
            if not isinstance(signature_base64, str) or not signature_base64.strip():
                raise HTTPException(409, "HR_IDENTITY_CURRENT_PROOF_UNAVAILABLE")
            fingerprint = verify_employee_identity_attestation(
                claim=evidence["claim"],
                signature_base64=signature_base64,
                trust=trust, tenant_id=tenant,
                employee_id=employee_id,
                principal_id=row["principal_id"],
                evidence_reference=row["verification_reference"],
                checker_principal_id=row["verified_by"],
                maker_principal_id=row["created_by"],
                now=_now(),
            )
        except (
            EmployeeIdentityProofDenied, IdentityIssuerAccreditationDenied,
            KeyError,
        ) as error:
            raise HTTPException(
                409, "HR_IDENTITY_CURRENT_PROOF_UNAVAILABLE"
            ) from error
        if fingerprint != row.get("evidence_fingerprint"):
            raise HTTPException(409, "HR_IDENTITY_CURRENT_PROOF_MISMATCH")
        return {
            "schema": "WILSY-HR-VERIFIED-EMPLOYEE-IDENTITY/V1",
            "tenant_id": tenant, "employee_id": employee_id,
            "principal_id": row["principal_id"],
            "binding_revision": row["revision"],
            "effective_from": row["effective_from"],
            "effective_until": row["effective_until"],
            "proposal_id": row["proposal_id"],
            "verification_reference": row["verification_reference"],
            "evidence_fingerprint": fingerprint,
            "verified_by": row["verified_by"],
            "verified_at": row["verified_at"],
            "proof_expires_at": row["proof_expires_at"],
            "proof_issuer_id": row["proof_issuer_id"],
            "trust_key_id": row["trust_key_id"],
            "source": "EOS_HR_INDEPENDENT_IDENTITY_BINDING",
            "proof_current": True,
            "employee_admitted": False, "iam_granted": False,
        }
    # Existing independent checker IAM is re-applied by FastAPI dependency.
    # Transaction owns both source and immutable proof-current readback.
    return _transaction(
        lambda db, proposals, bindings, events, tx: read(
            db, proposals, bindings, tx,
            context.tenant_id, context.identity.identity_id,
        )
    )

@router.get("/proposals/{proposal_id}/audit")
def read_binding_audit(
    proposal_id: str,
    context: TenantAuthorizationContext = Depends(_CHECKER),
) -> dict[str, Any]:
    """Independently read immutable actor/time/before-after command evidence.

    Exact current tenant and proposal only; no private signed proof or
    identity-document bytes are exposed. Missing or excessive audit history
    fails closed rather than suggesting an accepted lifecycle.
    """
    def scan(db, proposals, bindings, events, tx):
        rows = list(events.find({
            "tenant_id": context.tenant_id, "proposal_id": proposal_id,
        }, {"_id": 0, "action": 1, "actor_id": 1,
            "before_status": 1, "after_status": 1,
            "occurred_at": 1, "fingerprint": 1,
            "tenant_id": 1, "proposal_id": 1,
            "employee_id": 1, "principal_id": 1},
            session=tx,
        ).sort("occurred_at", 1).limit(101))
        if not rows:
            raise HTTPException(404, "HR_IDENTITY_AUDIT_NOT_FOUND")
        if len(rows) > 100 or any(
            row.get("tenant_id") != context.tenant_id
            or row.get("proposal_id") != proposal_id
            or row.get("before_status") not in {
                "ABSENT", "DRAFT", "SUBMITTED", "VERIFIED"
            }
            or row.get("after_status") not in {
                "DRAFT", "SUBMITTED", "VERIFIED", "REJECTED", "REVOKED"
            }
            or not isinstance(row.get("occurred_at"), datetime)
            or not isinstance(row.get("fingerprint"), str)
            or len(row["fingerprint"]) != 128
            for row in rows
        ):
            raise HTTPException(503, "HR_IDENTITY_AUDIT_SOURCE_INVALID")
        return {
            "schema": "WILSY-HR-IDENTITY-BINDING-AUDIT/V1",
            "tenant_id": context.tenant_id, "proposal_id": proposal_id,
            "events": rows, "source": "EOS_HR_IDENTITY_COMMAND_EVENTS",
        }
    return _transaction(scan)


@router.get("/proposals/{proposal_id}")
def read_binding_proposal(
    proposal_id: str,
    context: TenantAuthorizationContext = Depends(_MAKER),
) -> dict[str, Any]:
    """Read exact tenant source proposal with no unverified identity disclosure."""
    db = get_database()
    if db is None:
        raise HTTPException(503, "HR_IDENTITY_BINDING_SOURCE_UNAVAILABLE")
    row = db[_PROPOSALS].find_one({
        "tenant_id": context.tenant_id, "proposal_id": proposal_id,
    }, {"_id": 0, "evidence_reference": 0, "reason": 0,
        "submission_reason": 0, "decision_reason": 0})
    if row is None:
        raise HTTPException(404, "HR_IDENTITY_PROPOSAL_NOT_FOUND")
    return {"schema": "WILSY-HR-IDENTITY-BINDING/V1", **_public(row)}


__all__ = ["router", "BindingProposal", "BindingDecision", "BindingRevision"]
# ARTIFACT: tools/eos/api/hr_employee_principal_binding_router.py
# VERSION: v1.10.1-P0-SIGNED-EVIDENCE-STRING-GUARD
# AUTHORITY BOUNDARY: Verified identity prerequisite only; no employment or IAM.
# TENANT POSTURE: Exact tenant and independently checked evidence sources.
# FAIL-CLOSED POSTURE: No issuer receipt => no VERIFIED identity binding.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
