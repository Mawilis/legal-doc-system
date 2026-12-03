"""TITLE: WILSY OS HR23 Verified Unsigned Draft Completion
VERSION: v1.0.2-WORKER-ACTOR-CAS-PROVENANCE
AUTHORITY: EOS internal worker with separately enforced institutional authority
EPITOME: Finalize a source-bound draft only after independently verified protected custody.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/employment_agreement_issuance_completion.py
COLLABORATION / OWNERSHIP: Internal HR23 worker, approved source binder and immutable event persistence.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.2-WORKER-ACTOR-CAS-PROVENANCE records the verified
lease worker before unsetting lease custody on a successful CAS, preserving
event attribution even when a collection exposes the mutable source document.
HISTORICAL CHANGELOG: v1.0.2-WORKER-ACTOR-CAS-PROVENANCE supplies mandatory sovereign source metadata
without changing institutional execution semantics or synthetic test assertions.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No employee personal data or signed-document claim.
TENANT BOUNDARY: Exact tenant and agreement source references; no cross-tenant grants.
AUTHORITY BOUNDARY: Unsigned draft/lease evidence is not an employee signature.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json

from fastapi import HTTPException

from tools.eos.api import founder_agreement_document_issuance_router as issuance
from tools.eos.api import founder_employment_agreement_router as agreement
from tools.eos.saas.hr.employment_agreement_issuance_lease import (
    RUNNING, IssuanceLease, assert_current_lease,
)
from tools.eos.saas.hr.employment_agreement_s3_custody import DraftCustodyEvidence

VERIFIED = "UNEXECUTED_DRAFT_CUSTODY_VERIFIED"


def _digest(document):
    return sha3_512(json.dumps(
        document, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")).hexdigest()


def _proof(evidence, provenance_digest):
    """Redacted immutable metadata. Never persist contract bytes or legal names."""
    return {
        "provider": evidence.provider,
        "storage_key": evidence.storage_key,
        "object_version_id": evidence.object_version_id,
        "content_sha3_512": evidence.content_sha3_512,
        "byte_length": evidence.byte_length,
        "template_sha3_512": evidence.source_template_sha3_512,
        "provenance_sha3_512": provenance_digest,
        "executed": False,
    }


def finalize_verified_draft(
    *, client, intents, events, storage, tenant_id, lease, evidence,
    provenance_sha3_512, expected_pdf_sha3_512, template_sha3_512,
    read_authorized_digests,
):
    """Validate provider evidence, then atomically append receipt + advance CAS.

    The storage adapter must perform independent S3 version, byte, Object Lock
    and KMS readback. A trusted resolver must derive exact PDF, template and
    provenance hashes from governed sources INSIDE the same EOS transaction.
    The transaction revalidates FEI, Finance, Legal and identity provenance.
    A stale lease, changed source, duplicate event or uncertain transaction
    fails closed. No employee/admission/signature state is written here.
    """
    if (not isinstance(lease, IssuanceLease)
        or not isinstance(evidence, DraftCustodyEvidence)
        or evidence.executed is not False or evidence.encrypted is not True
        or evidence.tenant_id != tenant_id
        or not isinstance(expected_pdf_sha3_512, str)
        or evidence.content_sha3_512 != expected_pdf_sha3_512
        or evidence.source_template_sha3_512 != template_sha3_512
        or not isinstance(provenance_sha3_512, str)
        or len(provenance_sha3_512) != 128
        or any(c not in "0123456789abcdef" for c in provenance_sha3_512)):
        raise HTTPException(409, "HR23_ISSUANCE_CUSTODY_SCOPE_INVALID")
    # Check active lease before provider IO. Re-read S3 after any prior
    # uncertain write; never use browser-reported versions or metadata.
    row = assert_current_lease(
        intents=intents, tenant_id=tenant_id, lease=lease,
    )
    if (row.get("instruction_id") != evidence.instruction_id
        or row.get("dossier_id") != evidence.dossier_id
        or row.get("dossier_revision") != evidence.dossier_revision):
        raise HTTPException(409, "HR23_ISSUANCE_CUSTODY_INTENT_MISMATCH")
    # Capture the authoritative worker actor before the completion CAS unsets
    # lease ownership; in-place Mongo test adapters may expose the same mapping.
    worker_actor = row.get("lease_owner")
    if not isinstance(worker_actor, str) or not worker_actor:
        raise HTTPException(409, "HR23_ISSUANCE_WORKER_OWNER_INVALID")
    storage.verify_readback(evidence)
    proof = _proof(evidence, provenance_sha3_512)
    proof_digest = _digest(proof)

    def commit(session):
        current = intents.find_one({
            "tenant_id": tenant_id, "intent_id": lease.intent_id,
            "status": RUNNING, "lease_token": lease.token,
            "lease_attempt": lease.attempt,
            "lease_expires_at": {"$gt": datetime.now(timezone.utc)},
        }, session=session)
        if current is None:
            raise HTTPException(409, "HR23_ISSUANCE_WORKER_LEASE_STALE")
        dossier, identity = issuance._read_source(
            current["principal_id"], current["instruction_id"],
            current["instruction_revision"], current["dossier_revision"],
            session,
        )
        first = events.find_one({
            "tenant_id": tenant_id, "intent_id": lease.intent_id,
            "revision": 1,
        }, session=session)
        issuance._verify_intent(
            current, first, instruction_id=current["instruction_id"],
            instruction_revision=current["instruction_revision"],
            dossier=dossier, proof=identity,
        )
        if evidence.dossier_revision != dossier["revision"]:
            raise HTTPException(409, "HR23_ISSUANCE_DOSSIER_STALE")
        # Independently calculate these values from governed EOS sources in
        # this SAME transaction. The callback must be an internal trusted
        # source resolver, never supplied by an HTTP/browser request.
        verified = read_authorized_digests(session, current, dossier, identity)
        if (not isinstance(verified, dict)
            or verified.get("template_sha3_512") != template_sha3_512
            or verified.get("pdf_sha3_512") != expected_pdf_sha3_512
            or verified.get("provenance_sha3_512") != provenance_sha3_512):
            raise HTTPException(409, "HR23_ISSUANCE_APPROVED_SOURCE_DIGEST_MISMATCH")
        if events.find_one({
            "tenant_id": tenant_id, "intent_id": lease.intent_id,
            "revision": 2,
        }, session=session) is not None:
            raise HTTPException(409, "HR23_ISSUANCE_CUSTODY_EVENT_EXISTS")
        now = datetime.now(timezone.utc)
        result = intents.update_one({
            "tenant_id": tenant_id, "intent_id": lease.intent_id,
            "status": RUNNING, "lease_token": lease.token,
            "lease_attempt": lease.attempt,
            "lease_expires_at": {"$gt": now},
            "source_fingerprint_sha3_512": current["source_fingerprint_sha3_512"],
        }, {"$set": {
            "status": VERIFIED, "updated_at": now,
            "custody_proof": proof,
            "custody_proof_sha3_512": proof_digest,
        }, "$unset": {
            "lease_token": "", "lease_owner": "", "lease_expires_at": "",
        }}, session=session)
        if result.modified_count != 1:
            raise HTTPException(409, "HR23_ISSUANCE_CUSTODY_CONCURRENT_UPDATE")
        events.insert_one({
            "tenant_id": tenant_id,
            "intent_id": lease.intent_id,
            "instruction_id": current["instruction_id"],
            "revision": 2,
            "event_type": "UNEXECUTED_DRAFT_CUSTODY_VERIFIED",
            "source_fingerprint_sha3_512": current["source_fingerprint_sha3_512"],
            "custody_proof_sha3_512": proof_digest,
            "actor_worker_id": worker_actor,
            "lease_attempt": lease.attempt,
            "occurred_at": now,
        }, session=session)
        return {
            "intent_id": lease.intent_id,
            "status": VERIFIED,
            "document_custody_verified": True,
            "pdf_created": True,
            "employer_signature_verified": False,
            "employee_signature_verified": False,
            "agreement_executed": False,
            "employee_admitted": False,
            "iam_granted": False,
            "custody_proof_sha3_512": proof_digest,
        }

    return agreement._run(client, commit)


__all__ = ["VERIFIED", "finalize_verified_draft"]

# ARTIFACT: tools/eos/saas/hr/employment_agreement_issuance_completion.py
# VERSION: v1.0.2-WORKER-ACTOR-CAS-PROVENANCE
# AUTHORITY BOUNDARY: Worker/test evidence cannot sign or admit an employee.
# TENANT POSTURE: Exact authorized tenant/source only.
# FAIL-CLOSED POSTURE: Stale source, missing custody or invalid lease denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
