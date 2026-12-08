"""TITLE: WILSY OS — Founder Senior Architect Employment Instruction
VERSION: v1.5.3-FOUNDER-PENDING-AGREEMENT-ACTION-TRUTH
AUTHORITY: Existing exact Owner Organization + Headcount EOS decisions.
EPITOME: Persist a source-bound instruction to prepare an employment agreement,
without claiming contract execution, employee admission, or additional IAM.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/founder_employment_instruction_router.py
COLLABORATION / OWNERSHIP: Founder appointment links, future independent
employment agreement acceptance and HR employee-admission authorities.
CERTIFICATION / UPDATE DATE: 2026-12-07
CHANGELOG: v1.5.3-FOUNDER-PENDING-AGREEMENT-ACTION-TRUTH distinguishes the already-recorded Founder staffing preparation review from still-pending agreement terms, legal execution and employee admission in the source-owned My Work title; no stage completion is inferred.
HISTORICAL CHANGELOG: v1.5.2-EMPLOYMENT-WORK-STATUS-TRUTH labels staffing-origin preparation without implying interview approval, selection or executed contract; preserves source authority.
HISTORICAL CHANGELOG: v1.5.1-LEGACY-CREATION-AUDIT-READBACK verifies historical creation-event custody and revision chains.
HISTORICAL CHANGELOG: v1.5.0-FOUNDER-AGREEMENT-MY-WORK-SOURCE projects exact-principal unfinished FEI agreement execution work to the separately authorized My Work aggregator with source revision, immutable instruction evidence and no inferred completion.\nHISTORICAL CHANGELOG: v1.4.0-AGREEMENT-READINESS-RECONCILIATION adds exact-instruction agreement readiness with immutable audit verification and explicit unverified legal/compensation/signature boundaries; never grants execution or employment.\nHISTORICAL CHANGELOG: v1.3.0-GOVERNED-INSTRUCTION-LIFECYCLE introduces authenticated start-date amendments and soft cancellation with compare-and-swap revisions, deterministic rationale and immutable event history.\nHISTORICAL CHANGELOG: v1.2.0-POST-PREFLIGHT-EXECUTION-AUDIT introduces exact dual-decision POST preflight and immutable transaction execution/audit readback; no user-visible success without source, record and event.\nHISTORICAL CHANGELOG: v1.1.0-SOURCE-BOUND-REASON-PROPOSAL offers reviewable deterministic reason grounded in approved EOS source link and revisions; generation is not authorization.\nHISTORICAL CHANGELOG: v1.0.0-HR17-EMPLOYMENT-INSTRUCTION establishes transactional
instruction and audit, exact-source checks, idempotency and safe readback.
COMPLIANCE: AGENTS.md, POPIA section 19, GDPR article 32.
SECURITY / PRIVACY POSTURE: No names, identity numbers, compensation,
banking details, contract bytes or employee credentials.
TENANT BOUNDARY: Exact WILSY authenticated Owner only.
AUTHORITY BOUNDARY: Preparatory transaction, never a signed contract or
current directorship verification and never a workforce employee.
FINANCIAL AUTHORITY BOUNDARY: No compensation or payment execution.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from hashlib import sha3_512
import json
from uuid import uuid4

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import DuplicateKeyError
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api import founder_appointment_link_router as link_source
from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.api.headcount_requisition_router import _require_canonical_founder_designation
from tools.eos.kernel.db import get_client, get_database

VERSION = "v1.5.3-FOUNDER-PENDING-AGREEMENT-ACTION-TRUTH"
TENANT = link_source.TENANT
INSTRUCTIONS = "founder_senior_architect_employment_instructions"
EVENTS = "founder_senior_architect_employment_instruction_events"
router = APIRouter(prefix="/api/hr/founder/employment-instructions",
                   tags=["Founder employment instructions"])


class InstructionAmendmentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    expected_revision: int = Field(ge=1)
    new_start_date: date
    founder_acknowledged: bool


class InstructionCancellationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    expected_revision: int = Field(ge=1)
    founder_acknowledged: bool


class InstructionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    link_id: str = Field(pattern=r"^FAL-[A-F0-9]{32}$")
    intended_start_date: date
    founder_acknowledged: bool
    reason: str = Field(min_length=30, max_length=2000)


def _sources():
    client, positions, requisitions, links, _ = link_source._database()
    db = get_database()
    if db is None or client is None:
        raise HTTPException(503, "FOUNDER_EMPLOYMENT_SOURCE_UNAVAILABLE")
    def collection(name):
        return db.get_collection(name, read_concern=ReadConcern("majority"),
                                 write_concern=WriteConcern(w="majority", j=True))
    return client, positions, requisitions, links, collection(INSTRUCTIONS), collection(EVENTS)


def _indexes(instructions, events):
    instructions.create_index([("tenant_id", 1), ("link_id", 1)], unique=True)
    instructions.create_index([("tenant_id", 1), ("principal_id", 1), ("command_key_hash", 1)], unique=True)
    events.create_index([("tenant_id", 1), ("instruction_id", 1), ("event_type", 1)], unique=True)
    events.create_index([("tenant_id", 1), ("instruction_id", 1), ("revision", 1)], unique=True)


def _current_link(*, actor, link_id, positions, requisitions, links, session):
    link = links.find_one({"tenant_id": TENANT, "principal_id": actor, "link_id": link_id}, session=session)
    if not link:
        raise HTTPException(404, "FOUNDER_EMPLOYMENT_STAFFING_LINK_NOT_FOUND")
    pos = positions.find_one({"tenant_id": TENANT, "record_id": link["position_id"],
                              "kind": "POSITION"}, session=session)
    req = requisitions.find_one({"tenant_id": TENANT,
                                 "requisition_id": link["requisition_id"]}, session=session)
    source = link_source.FounderPositionLinkRequest(
        position_id=link["position_id"], requisition_id=link["requisition_id"],
        expected_position_revision=link["position_revision"],
        expected_requisition_revision=link["requisition_revision"],
        founder_acknowledged=True,
        reason="Verifying exact prior Founder staffing link before employment instruction.",
    )
    link_source._source_link(position=pos, requisition=req, body=source)
    return link


def _public(row, state=None):
    return {
        "instruction_id": row["instruction_id"],
        "execution_id": row.get("execution_id"),
        "link_id": row["link_id"],
        "position_id": row["position_id"],
        "requisition_id": row["requisition_id"],
        "intended_start_date": row["intended_start_date"],
        "revision": row.get("revision", 1),
        "updated_at": row.get("updated_at", row["created_at"]).isoformat(),
        "last_event_type": row.get("last_event_type", "FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED"),
        "status": state or row.get("status", "PREPARED_AGREEMENT_REQUIRED"),
        "agreement_executed": False,
        "identity_acceptance_verified": False,
        "employee_admitted": False,
        "identity_granted": False,
        "created_at": row["created_at"].isoformat(),
    }


def _run(client, fn):
    try:
        with client.start_session() as session:
            return session.with_transaction(
                fn, read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except DuplicateKeyError as exc:
        raise HTTPException(409, "FOUNDER_EMPLOYMENT_CONCURRENT_INSTRUCTION") from exc
    except Exception as exc:
        raise HTTPException(503, "FOUNDER_EMPLOYMENT_TRANSACTION_UNAVAILABLE") from exc


def _reason_proposal(link: dict) -> str:
    """Compose only canonical verified facts, never an employment decision."""
    return (
        "Request preparation of a Senior Architect employment agreement for "
        "the approved position " + link["position_id"] +
        " (revision " + str(link["position_revision"]) + "), "
        "supported by approved headcount requisition " + link["requisition_id"] +
        " (revision " + str(link["requisition_revision"]) + ") "
        "and the current governed Founder staffing link " + link["link_id"] + ". "
        "The agreement must undergo separate authorized execution and "
        "identity-bound acceptance before any employee admission. "
        "This instruction does not verify directorship or grant IAM."
    )


@router.get("/reason-proposal")
def propose_instruction_reason(
    link_id: str,
    organization: TenantAuthorizationContext = Depends(link_source._ORG_READ),
    headcount: TenantAuthorizationContext = Depends(link_source._HC_READ),
):
    """Suggest, never submit, a reason after current EOS source verification."""
    if not __import__("re").fullmatch(r"FAL-[A-F0-9]{32}", link_id):
        raise HTTPException(422, "FOUNDER_EMPLOYMENT_LINK_ID_INVALID")
    actor = link_source._scope(organization, headcount)
    client, positions, requisitions, links, _, _ = _sources()

    def read(session):
        _require_canonical_founder_designation(principal_id=actor, session=session)
        return _current_link(actor=actor, link_id=link_id, positions=positions,
                             requisitions=requisitions, links=links, session=session)

    verified = _run(client, read)
    return {
        "schema": "WILSY-FOUNDER-EMPLOYMENT-REASON-PROPOSAL/V1",
        "tenant_id": TENANT,
        "link_id": verified["link_id"],
        "position_id": verified["position_id"],
        "requisition_id": verified["requisition_id"],
        "position_revision": verified["position_revision"],
        "requisition_revision": verified["requisition_revision"],
        "reason": _reason_proposal(verified),
        "provenance": "EOS_VERIFIED_POSITION_HEADCOUNT_AND_STAFFING_LINK",
        "generated_by": "SOURCE_BOUND_RULES",
        "requires_human_review": True,
        "employment_admitted": False,
    }


@router.get("/submission-preflight")
def inspect_submission_admission(
    link_id: str,
    organization: TenantAuthorizationContext = Depends(link_source._ORG_DECIDE),
    headcount: TenantAuthorizationContext = Depends(link_source._HC_DECIDE),
):
    """Admit exactly the same two decision capacities as POST, without mutation.

    This is not an authorization token; the POST repeats all checks at execution.
    """
    if not __import__("re").fullmatch(r"FAL-[A-F0-9]{32}", link_id):
        raise HTTPException(422, "FOUNDER_EMPLOYMENT_LINK_ID_INVALID")
    actor = link_source._scope(organization, headcount)
    client, positions, requisitions, links, _, _ = _sources()

    def inspect(session):
        _require_canonical_founder_designation(principal_id=actor, session=session)
        return _current_link(actor=actor, link_id=link_id,
                             positions=positions, requisitions=requisitions,
                             links=links, session=session)

    linked = _run(client, inspect)
    return {
        "schema": "WILSY-FOUNDER-EMPLOYMENT-SUBMISSION-PREFLIGHT/V1",
        "tenant_id": TENANT, "link_id": linked["link_id"],
        "position_revision": linked["position_revision"],
        "requisition_revision": linked["requisition_revision"],
        "decision_authorizations_admitted": True,
        "current_staffing_sources": True,
        "instruction_committed": False,
        "employee_admitted": False,
    }


@router.post("", status_code=201)
def prepare_instruction(
    body: InstructionRequest,
    idempotency_key: str = Header(..., alias="Idempotency-Key", min_length=16, max_length=120),
    organization: TenantAuthorizationContext = Depends(link_source._ORG_DECIDE),
    headcount: TenantAuthorizationContext = Depends(link_source._HC_DECIDE),
):
    actor = link_source._scope(organization, headcount)
    if body.founder_acknowledged is not True:
        raise HTTPException(422, "FOUNDER_EMPLOYMENT_ACKNOWLEDGEMENT_REQUIRED")
    if body.intended_start_date < datetime.now(timezone.utc).date():
        raise HTTPException(422, "FOUNDER_EMPLOYMENT_START_DATE_PAST")
    command_key_hash = sha3_512(idempotency_key.encode()).hexdigest()
    command_fingerprint = sha3_512(json.dumps(
        {"tenant": TENANT, "principal": actor, "key": idempotency_key,
         "body": body.model_dump(mode="json")}, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    client, positions, requisitions, links, instructions, events = _sources()
    try:
        _indexes(instructions, events)
    except Exception as exc:
        raise HTTPException(503, "FOUNDER_EMPLOYMENT_INDEX_UNAVAILABLE") from exc

    def persist(session):
        _require_canonical_founder_designation(principal_id=actor, session=session)
        link = _current_link(actor=actor, link_id=body.link_id, positions=positions,
                             requisitions=requisitions, links=links, session=session)
        existing = instructions.find_one(
            {"tenant_id": TENANT, "principal_id": actor, "command_key_hash": command_key_hash},
            session=session)
        if existing:
            if existing["command_fingerprint"] != command_fingerprint:
                raise HTTPException(409, "FOUNDER_EMPLOYMENT_IDEMPOTENCY_CONFLICT")
            return existing, True
        if instructions.find_one({"tenant_id": TENANT, "link_id": body.link_id}, session=session):
            raise HTTPException(409, "FOUNDER_EMPLOYMENT_INSTRUCTION_ALREADY_EXISTS")
        now = datetime.now(timezone.utc)
        row = {
            "tenant_id": TENANT, "principal_id": actor,
            "instruction_id": "FEI-" + uuid4().hex.upper(),
            "execution_id": "EXEC-" + uuid4().hex.upper(),
            "link_id": link["link_id"], "position_id": link["position_id"],
            "requisition_id": link["requisition_id"],
            "position_revision": link["position_revision"],
            "requisition_revision": link["requisition_revision"],
            "intended_start_date": body.intended_start_date.isoformat(),
            "status": "PREPARED_AGREEMENT_REQUIRED", "revision": 1,
            "last_event_type": "FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED",
            "command_key_hash": command_key_hash,
            "command_fingerprint": command_fingerprint,
            "reason": body.reason, "created_at": now,
        }
        instructions.insert_one(row, session=session)
        events.insert_one({
            "tenant_id": TENANT, "instruction_id": row["instruction_id"],
            "event_type": "FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED",
            "actor_principal_id": actor, "link_id": body.link_id,
            "execution_id": row["execution_id"], "revision": 1,
            "command_fingerprint": command_fingerprint, "occurred_at": now,
        }, session=session)
        return row, False

    row, replayed = _run(client, persist)
    return {"schema": "WILSY-FOUNDER-EMPLOYMENT-INSTRUCTION/V1", "tenant_id": TENANT,
            "record": _public(row), "replayed": replayed}


@router.get("/{instruction_id}/audit")
def read_instruction_audit(
    instruction_id: str,
    organization: TenantAuthorizationContext = Depends(link_source._ORG_READ),
    headcount: TenantAuthorizationContext = Depends(link_source._HC_READ),
):
    """Verify immutable instruction event in the same tenant/principal scope."""
    if not __import__("re").fullmatch(r"FEI-[A-F0-9]{32}", instruction_id):
        raise HTTPException(422, "FOUNDER_EMPLOYMENT_INSTRUCTION_ID_INVALID")
    actor = link_source._scope(organization, headcount)
    client, _, _, _, instructions, events = _sources()

    def verify(session):
        _require_canonical_founder_designation(principal_id=actor, session=session)
        row = instructions.find_one(
            {"tenant_id": TENANT, "principal_id": actor,
             "instruction_id": instruction_id}, session=session)
        if not row:
            raise HTTPException(404, "FOUNDER_EMPLOYMENT_INSTRUCTION_NOT_FOUND")
        creation = events.find_one({
            "tenant_id": TENANT, "instruction_id": instruction_id,
            "event_type": "FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED",
            "actor_principal_id": actor,
            "link_id": row["link_id"],
            "command_fingerprint": row["command_fingerprint"],
        }, session=session)
        if creation is None or creation.get("execution_id") != row.get("execution_id"):
            raise HTTPException(409, "FOUNDER_EMPLOYMENT_INSTRUCTION_AUDIT_UNVERIFIED")
        history = [creation]
        revision = row.get("revision", 1)
        for number in range(2, revision + 1):
            step = events.find_one({
                "tenant_id": TENANT, "instruction_id": instruction_id,
                "revision": number, "previous_revision": number - 1,
                "actor_principal_id": actor, "link_id": row["link_id"],
                "execution_id": row.get("execution_id"),
            }, session=session)
            if step is None or (number == revision and step.get("event_type") != row["last_event_type"]):
                raise HTTPException(409, "FOUNDER_EMPLOYMENT_INSTRUCTION_AUDIT_UNVERIFIED")
            history.append(step)
        return row, history

    record, history = _run(client, verify)
    return {
        "schema": "WILSY-FOUNDER-EMPLOYMENT-INSTRUCTION-AUDIT/V1",
        "tenant_id": TENANT,
        "instruction_id": instruction_id,
        "execution_id": record.get("execution_id"),
        "link_id": record["link_id"],
        "event_type": history[-1]["event_type"],
        "history": [
            {"revision": n, "event_type": item["event_type"],
             "occurred_at": item["occurred_at"].isoformat()}
            for n, item in enumerate(history, start=1)
        ],
        "revision": record.get("revision", 1),
        "current_status": record.get("status", "PREPARED_AGREEMENT_REQUIRED"),
        "event_persisted": True,
        "instruction_persisted": True,
        "employee_admitted": False,
    }


def _mutate_instruction(*, instruction_id, expected_revision, actor, action,
                        proposed_date=None):
    """Compare-and-swap the preparatory record and append one event in one transaction."""
    client, positions, requisitions, links, instructions, events = _sources()
    if not __import__("re").fullmatch(r"FEI-[A-F0-9]{32}", instruction_id):
        raise HTTPException(422, "FOUNDER_EMPLOYMENT_INSTRUCTION_ID_INVALID")
    if proposed_date is not None and proposed_date < datetime.now(timezone.utc).date():
        raise HTTPException(422, "FOUNDER_EMPLOYMENT_START_DATE_PAST")

    def change(session):
        _require_canonical_founder_designation(principal_id=actor, session=session)
        row = instructions.find_one({"tenant_id": TENANT, "principal_id": actor,
                                     "instruction_id": instruction_id}, session=session)
        if not row:
            raise HTTPException(404, "FOUNDER_EMPLOYMENT_INSTRUCTION_NOT_FOUND")
        revision = row.get("revision", 1)
        if revision != expected_revision:
            raise HTTPException(409, "FOUNDER_EMPLOYMENT_REVISION_CONFLICT")
        if row.get("status", "PREPARED_AGREEMENT_REQUIRED") != "PREPARED_AGREEMENT_REQUIRED":
            raise HTTPException(409, "FOUNDER_EMPLOYMENT_INSTRUCTION_NOT_EDITABLE")
        # A stale staffing source blocks new dates, but must not trap an
        # authorized Owner in an un-cancellable preparation instruction.
        if action == "START_DATE_CHANGED":
            _current_link(actor=actor, link_id=row["link_id"], positions=positions,
                          requisitions=requisitions, links=links, session=session)
            new_date = proposed_date.isoformat()
            if row["intended_start_date"] == new_date:
                raise HTTPException(409, "FOUNDER_EMPLOYMENT_START_DATE_UNCHANGED")
            reason = ("Change proposed Senior Architect agreement start date from "
                      + row["intended_start_date"] + " to " + new_date +
                      " before agreement execution and employee admission.")
            event_type = "FOUNDER_EMPLOYMENT_START_DATE_CHANGED_R" + str(revision + 1)
            updates = {"intended_start_date": new_date}
        else:
            reason = ("Cancel unexecuted Senior Architect agreement preparation instruction "
                      + instruction_id + "; retain the original instruction and audit.")
            event_type = "FOUNDER_EMPLOYMENT_PREPARATION_CANCELLED"
            updates = {"status": "CANCELLED"}
        now = datetime.now(timezone.utc)
        updates.update({"revision": revision + 1, "updated_at": now,
                        "last_event_type": event_type})
        # The original instruction and its command fingerprint remain immutable.
        # Use a CAS revision to prohibit concurrent, stale and duplicate writes.
        # Pre-lifecycle FEI records are revision 1 without a stored revision field.
        # Their first amendment must match absence, never overwrite arbitrary state.
        cas = {"tenant_id": TENANT, "principal_id": actor,
               "instruction_id": instruction_id,
               "status": "PREPARED_AGREEMENT_REQUIRED"}
        if "revision" in row:
            cas["revision"] = revision
        else:
            cas["revision"] = {"$exists": False}
        result = instructions.update_one(cas, {"$set": updates}, session=session)
        if result.modified_count != 1:
            raise HTTPException(409, "FOUNDER_EMPLOYMENT_CONCURRENT_CHANGE")
        events.insert_one({
            "tenant_id": TENANT, "instruction_id": instruction_id,
            "execution_id": row.get("execution_id"), "link_id": row["link_id"],
            "actor_principal_id": actor, "event_type": event_type,
            "revision": revision + 1, "previous_revision": revision,
            "reason": reason, "occurred_at": now,
        }, session=session)
        return {**row, **updates}

    return _run(client, change)


@router.patch("/{instruction_id}/start-date")
def amend_instruction_start_date(
    instruction_id: str,
    body: InstructionAmendmentRequest,
    organization: TenantAuthorizationContext = Depends(link_source._ORG_DECIDE),
    headcount: TenantAuthorizationContext = Depends(link_source._HC_DECIDE),
):
    actor = link_source._scope(organization, headcount)
    if body.founder_acknowledged is not True:
        raise HTTPException(422, "FOUNDER_EMPLOYMENT_ACKNOWLEDGEMENT_REQUIRED")
    row = _mutate_instruction(
        instruction_id=instruction_id, expected_revision=body.expected_revision,
        actor=actor, action="START_DATE_CHANGED", proposed_date=body.new_start_date)
    return {"schema": "WILSY-FOUNDER-EMPLOYMENT-LIFECYCLE/V1",
            "tenant_id": TENANT, "record": _public(row),
            "employee_admitted": False}


@router.post("/{instruction_id}/cancel")
def cancel_instruction(
    instruction_id: str,
    body: InstructionCancellationRequest,
    organization: TenantAuthorizationContext = Depends(link_source._ORG_DECIDE),
    headcount: TenantAuthorizationContext = Depends(link_source._HC_DECIDE),
):
    actor = link_source._scope(organization, headcount)
    if body.founder_acknowledged is not True:
        raise HTTPException(422, "FOUNDER_EMPLOYMENT_ACKNOWLEDGEMENT_REQUIRED")
    row = _mutate_instruction(
        instruction_id=instruction_id, expected_revision=body.expected_revision,
        actor=actor, action="CANCELLED")
    return {"schema": "WILSY-FOUNDER-EMPLOYMENT-LIFECYCLE/V1",
            "tenant_id": TENANT, "record": _public(row),
            "employee_admitted": False}


def _project_my_work(*, tenant_id: str, principal_id: str) -> dict[str, object]:
    """Project authenticated Founder agreement tasks from original EOS source.

    Caller independently admits Owner Organization and Headcount read/decide
    privileges before calling this helper. The source revalidates the active
    designated Founder and exact tenant/principal inside its own snapshot. The
    projection is non-mutating and never asserts legal execution or admission.
    """
    if tenant_id != TENANT or not isinstance(principal_id, str) or not principal_id:
        raise HTTPException(403, "FOUNDER_EMPLOYMENT_SOURCE_SCOPE_INVALID")
    client, positions, requisitions, links, instructions, events = _sources()

    def read(session):
        _require_canonical_founder_designation(principal_id=principal_id, session=session)
        rows = list(instructions.find(
            {"tenant_id": TENANT, "principal_id": principal_id},
            {"_id": 0}, session=session,
        ).sort([("created_at", -1), ("instruction_id", 1)]).limit(51))
        if len(rows) > 50:
            raise HTTPException(503, "FOUNDER_EMPLOYMENT_INSTRUCTION_PAGE_LIMIT")
        tasks = []
        for row in rows:
            if row.get("status", "PREPARED_AGREEMENT_REQUIRED") != "PREPARED_AGREEMENT_REQUIRED":
                continue
            revision = row.get("revision", 1)
            if type(revision) is not int or revision < 1:
                raise HTTPException(409, "FOUNDER_EMPLOYMENT_INSTRUCTION_REVISION_INVALID")
            created = events.find_one({
                "tenant_id": TENANT, "instruction_id": row["instruction_id"],
                "actor_principal_id": principal_id,
                "link_id": row["link_id"], "execution_id": row.get("execution_id"),
                "command_fingerprint": row["command_fingerprint"],
                "event_type": "FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED",
            }, session=session)
            if (created is None or type(created.get("revision", 1)) is not int
                    or created.get("revision", 1) != 1):
                raise HTTPException(409, "FOUNDER_EMPLOYMENT_INSTRUCTION_AUDIT_UNVERIFIED")
            for number in range(2, revision + 1):
                event = events.find_one({
                    "tenant_id": TENANT, "instruction_id": row["instruction_id"],
                    "revision": number, "previous_revision": number - 1,
                    "actor_principal_id": principal_id,
                    "execution_id": row.get("execution_id"),
                    "link_id": row["link_id"],
                }, session=session)
                if event is None or (number == revision and
                                     event.get("event_type") != row.get("last_event_type")):
                    raise HTTPException(409, "FOUNDER_EMPLOYMENT_INSTRUCTION_AUDIT_UNVERIFIED")
            try:
                _current_link(actor=principal_id, link_id=row["link_id"],
                              positions=positions, requisitions=requisitions,
                              links=links, session=session)
                title = "Complete outstanding Senior Architect agreement preparation"
                description = ("Founder staffing instruction and preparation request already recorded. "
                               "The next obligation is governed agreement terms, legal "
                               "execution and independent employee acceptance. Interview "
                               "approval, candidate selection, a signed agreement and "
                               "employee admission are not verified by this source.")
            except HTTPException as exc:
                if exc.status_code not in (404, 409):
                    raise
                title = "Review Senior Architect staffing before agreement"
                description = "Source changed; reverify approved position and headcount before agreement execution"
            tasks.append({
                "tenant_id": TENANT,
                "work_item_id": "FOUNDER_AGREEMENT:" + row["instruction_id"] + ":EXECUTE",
                "title": title,
                "description": description,
                "kind": "HR_FOUNDER_AGREEMENT_EXECUTION",
                "status": "PENDING_ACTION",
                "priority": "HIGH",
                "revision": revision,
                "owner_principal_id": principal_id,
                "updated_at": row.get("updated_at", row["created_at"]).isoformat(),
                "audience_evidence": {
                    "tenant_id": TENANT, "source": "HR",
                    "record_id": "FOUNDER_AGREEMENT:" + row["instruction_id"] + ":EXECUTE",
                    "source_revision": revision, "audience": "OPERATING",
                    "evidence_ref": row["execution_id"] + ":revision:" + str(revision),
                    "source_verified": True, "critical_gate": False,
                    "critical_gate_evidence_ref": None,
                },
            })
        return {"tenant_id": TENANT, "items": tasks}

    return _run(client, read)


@router.get("/{instruction_id}/agreement-readiness")
def read_agreement_readiness(
    instruction_id: str,
    organization: TenantAuthorizationContext = Depends(link_source._ORG_READ),
    headcount: TenantAuthorizationContext = Depends(link_source._HC_READ),
):
    """Read one exact Founder case, current staffing link and immutable audit.

    This is an authorized read-only prerequisite projection. Neither a pending
    signed document nor an absent compensation-policy integration is treated as
    proof that an agreement, authorization or acceptance exists. No new
    entitlement, compensation disclosure, admission or mutation occurs.
    """
    if not __import__("re").fullmatch(r"FEI-[A-F0-9]{32}", instruction_id):
        raise HTTPException(422, "FOUNDER_EMPLOYMENT_INSTRUCTION_ID_INVALID")
    actor = link_source._scope(organization, headcount)
    client, positions, requisitions, links, instructions, events = _sources()

    def inspect(session):
        _require_canonical_founder_designation(principal_id=actor, session=session)
        row = instructions.find_one({
            "tenant_id": TENANT, "principal_id": actor,
            "instruction_id": instruction_id,
        }, session=session)
        if row is None:
            raise HTTPException(404, "FOUNDER_EMPLOYMENT_INSTRUCTION_NOT_FOUND")
        creation = events.find_one({
            "tenant_id": TENANT, "instruction_id": instruction_id,
            "event_type": "FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED",
            "actor_principal_id": actor, "link_id": row["link_id"],
            "command_fingerprint": row["command_fingerprint"],
            "execution_id": row.get("execution_id"),
        }, session=session)
        if (creation is None or type(creation.get("revision", 1)) is not int
                or creation.get("revision", 1) != 1):
            raise HTTPException(409, "FOUNDER_EMPLOYMENT_INSTRUCTION_AUDIT_UNVERIFIED")
        revision = row.get("revision", 1)
        if not isinstance(revision, int) or isinstance(revision, bool) or revision < 1:
            raise HTTPException(409, "FOUNDER_EMPLOYMENT_INSTRUCTION_REVISION_INVALID")
        for number in range(2, revision + 1):
            step = events.find_one({
                "tenant_id": TENANT, "instruction_id": instruction_id,
                "actor_principal_id": actor, "link_id": row["link_id"],
                "execution_id": row.get("execution_id"),
                "revision": number, "previous_revision": number - 1,
            }, session=session)
            if step is None or (number == revision and
                                step.get("event_type") != row.get("last_event_type")):
                raise HTTPException(409, "FOUNDER_EMPLOYMENT_INSTRUCTION_AUDIT_UNVERIFIED")
        state = row.get("status", "PREPARED_AGREEMENT_REQUIRED")
        if state != "CANCELLED":
            try:
                _current_link(actor=actor, link_id=row["link_id"], positions=positions,
                              requisitions=requisitions, links=links, session=session)
            except HTTPException as error:
                if error.status_code not in (404, 409):
                    raise
                state = "SOURCE_CHANGED"
        return row, state

    row, state = _run(client, inspect)
    staffing_current = state == "PREPARED_AGREEMENT_REQUIRED"
    return {
        "schema": "WILSY-FOUNDER-AGREEMENT-READINESS/V1",
        "tenant_id": TENANT,
        "instruction_id": row["instruction_id"],
        "instruction_revision": row.get("revision", 1),
        "link_id": row["link_id"],
        "record": _public(row, state),
        "audit_verified": True,
        "checks": {
            "instruction_audit": "VERIFIED",
            "approved_staffing": "VERIFIED" if staffing_current else "BLOCKED",
            "compensation_policy": "NOT_VERIFIED_BY_THIS_SERVICE",
            "employment_legal_template": "NOT_VERIFIED_BY_THIS_SERVICE",
            "employer_signing_custody": "NOT_VERIFIED_BY_THIS_SERVICE",
            "employee_identity_acceptance": "NOT_VERIFIED_BY_THIS_SERVICE",
        },
        "next_action": "RECONCILE_GOVERNED_TERMS_AND_LEGAL_EXECUTION"
                       if staffing_current else "RESOLVE_INSTRUCTION_OR_STAFFING",
        "agreement_executed": False,
        "identity_acceptance_verified": False,
        "employee_admitted": False,
        "identity_granted": False,
        "agreement_execution_admitted": False,
    }


@router.get("")
def list_instructions(
    organization: TenantAuthorizationContext = Depends(link_source._ORG_READ),
    headcount: TenantAuthorizationContext = Depends(link_source._HC_READ),
):
    actor = link_source._scope(organization, headcount)
    client, positions, requisitions, links, instructions, _ = _sources()

    def read(session):
        _require_canonical_founder_designation(principal_id=actor, session=session)
        rows = list(instructions.find(
            {"tenant_id": TENANT, "principal_id": actor},
            {"_id": 0}, session=session,
        ).sort([("created_at", -1), ("instruction_id", 1)]).limit(51))
        if len(rows) > 50:
            raise HTTPException(503, "FOUNDER_EMPLOYMENT_INSTRUCTION_PAGE_LIMIT")
        projected = []
        for row in rows:
            state = row.get("status", "PREPARED_AGREEMENT_REQUIRED")
            if state != "CANCELLED":
                try:
                    _current_link(actor=actor, link_id=row["link_id"],
                                  positions=positions, requisitions=requisitions,
                                  links=links, session=session)
                except HTTPException as error:
                    if error.status_code not in (404, 409):
                        raise
                    state = "SOURCE_CHANGED"
            projected.append(_public(row, state))
        return projected

    items = _run(client, read)
    return {"schema": "WILSY-FOUNDER-EMPLOYMENT-INSTRUCTIONS/V1",
            "tenant_id": TENANT, "count": len(items), "items": items,
            "employee_admitted": False}


# ARTIFACT: tools/eos/api/founder_employment_instruction_router.py
# VERSION: v1.5.3-FOUNDER-PENDING-AGREEMENT-ACTION-TRUTH
# AUTHORITY BOUNDARY: Dual exact Owner authorizations; no employee authority.
# TENANT POSTURE: Canonical Founder employer only.
# FAIL-CLOSED POSTURE: Source revision drift, replay conflicts deny.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
