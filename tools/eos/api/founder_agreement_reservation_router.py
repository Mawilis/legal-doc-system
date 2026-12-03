"""TITLE: WILSY OS HR23 Employment Agreement Finance Reservation
VERSION: v1.0.0-HR23-ATOMIC-ALLOCATION-RESERVATION
AUTHORITY: Exact independently authenticated HR18 Finance Controller.
EPITOME: Reserve approved annual employer cost and one FTE against the canonical
HR18 allocation; release only on audited cancellation of the source FEI.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/founder_agreement_reservation_router.py
COLLABORATION / OWNERSHIP: HR23 Founder agreement dossier, HR18 Finance allocations,
HR17 Founder instruction and their independent authority layers.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.0-HR23-ATOMIC-ALLOCATION-RESERVATION implements allocation CAS,
journalled snapshot transactions, durable reservation records and cancellation-only
refund with exact revision verification and separate immutable event history.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Amounts remain in protected finance persistence,
no compensation details or identity data returned to unauthorized clients.
TENANT BOUNDARY: Tenant, FEI, FAG, requisition and allocation must match.
AUTHORITY BOUNDARY: Finance Controller only; never contract signing or admission.
FINANCIAL AUTHORITY BOUNDARY: Budget/FTE encumbrance only; NO payment or settlement.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json
import re
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from pymongo.read_concern import ReadConcern
from pymongo.write_concern import WriteConcern

from tools.eos.api import founder_employment_agreement_router as agreements
from tools.eos.api import founder_employment_instruction_router as instruction_source
from tools.eos.api import offer_finance_router as finance_source
from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.kernel.db import get_database

VERSION = "v1.0.0-HR23-ATOMIC-ALLOCATION-RESERVATION"
TENANT = agreements.TENANT
COLLECTION = "founder_agreement_finance_reservations"
EVENTS = "founder_agreement_finance_reservation_events"
router = APIRouter(prefix="/api/hr/founder/agreement-reservations",
                   tags=["Founder agreement finance reservations"])
_DOSSIER = re.compile(r"FAG-[A-F0-9]{32}")


class ReservationCommand(BaseModel):
    """CAS approval of one current agreement cost; no browser amounts."""
    model_config = ConfigDict(extra="forbid")
    expected_dossier_revision: int = Field(strict=True, ge=2)
    expected_allocation_revision: int = Field(strict=True, ge=2)
    reason: str = Field(min_length=30, max_length=2000)


class ReleaseCommand(BaseModel):
    """Finance-controlled release after independently audited FEI cancellation."""
    model_config = ConfigDict(extra="forbid")
    expected_reservation_revision: int = Field(strict=True, ge=1)
    expected_allocation_revision: int = Field(strict=True, ge=2)
    expected_cancelled_instruction_revision: int = Field(strict=True, ge=2)
    reason: str = Field(min_length=30, max_length=2000)


def _scope(context):
    """Require an authorized Finance Controller from the current EOS session."""
    if (context.tenant_id != TENANT
            or context.decision.business_role != "tenant_offer_finance_controller"
            or not context.identity.identity_id):
        raise HTTPException(403, "HR23_FINANCE_CONTROLLER_REQUIRED")
    return context.identity.identity_id


def _records():
    """Bind protected majority-write reservation and event sources."""
    db = get_database()
    if db is None:
        raise HTTPException(503, "HR23_FINANCE_RESERVATION_DATABASE_UNAVAILABLE")
    opts = {"read_concern": ReadConcern("majority"),
            "write_concern": WriteConcern(w="majority", j=True)}
    return db, db.get_collection(COLLECTION, **opts), db.get_collection(EVENTS, **opts)


def _indexes(records, events):
    """One exclusive active or terminal reservation for each exact dossier."""
    records.create_index([("tenant_id", 1), ("dossier_id", 1)], unique=True)
    records.create_index([("tenant_id", 1), ("reservation_id", 1)], unique=True)
    events.create_index([("tenant_id", 1), ("reservation_id", 1),
                         ("revision", 1)], unique=True)


def _hash(value):
    """Produce a deterministic SHA3-512 fingerprint, excluding Mongo IDs."""
    return sha3_512(json.dumps(value, sort_keys=True, separators=(",", ":"),
                               ensure_ascii=False).encode()).hexdigest()


def _public(row):
    """Return authority status without disclosing salary or financial totals."""
    return {
        "reservation_id": row["reservation_id"],
        "dossier_id": row["dossier_id"],
        "instruction_id": row["instruction_id"],
        "revision": row["revision"],
        "dossier_revision": row["dossier_revision"],
        "allocation_id": row["allocation_id"],
        "allocation_revision_at_reservation": row["allocation_revision_at_reservation"],
        "state": row["state"], "fte_reserved": row["state"] == "RESERVED",
        "budget_reserved": row["state"] == "RESERVED",
        "agreement_executed": False, "employee_admitted": False,
        "iam_granted": False,
    }


def _verify_events(row, events, session):
    """Revalidate all reservation transitions and source-bound fingerprints."""
    if type(row.get("revision")) is not int or row["revision"] not in (1, 2):
        raise HTTPException(409, "HR23_RESERVATION_REVISION_INVALID")
    for version in range(1, row["revision"] + 1):
        event = events.find_one({
            "tenant_id": TENANT, "reservation_id": row["reservation_id"],
            "revision": version,
            "event_type": ("HR23_FINANCE_FTE_RESERVED" if version == 1
                           else "HR23_FINANCE_FTE_RELEASED"),
        }, session=session)
        if (not event or event.get("dossier_id") != row["dossier_id"]
                or event.get("instruction_id") != row["instruction_id"]
                or event.get("allocation_id") != row["allocation_id"]
                or event.get("cost_digest") != _hash({
                    "annual_cost_minor": row["annual_cost_minor"],
                    "allocation_id": row["allocation_id"],
                    "dossier_id": row["dossier_id"],
                    "dossier_revision": row["dossier_revision"],
                })):
            raise HTTPException(409, "HR23_RESERVATION_AUDIT_UNVERIFIED")
    if row["state"] != ("RESERVED" if row["revision"] == 1 else "RELEASED"):
        raise HTTPException(409, "HR23_RESERVATION_STATE_UNVERIFIED")


def _source(dossiers, dossier_id, session):
    """Require original FEI source, full dossier audit and Finance review."""
    row = dossiers.find_one({"tenant_id": TENANT, "dossier_id": dossier_id},
                            session=session)
    if row is None:
        raise HTTPException(404, "HR23_AGREEMENT_DOSSIER_NOT_FOUND")
    row = dict(row)
    agreements._instruction(row["principal_id"], row["instruction_id"],
                            row["instruction_revision"], session)
    # Every HR23 revision must remain verifiable before spending capacity.
    _, _, dossier_events = agreements._sources()
    agreements._check_event(row, dossier_events, session)
    review = row.get("finance_review")
    if not isinstance(review, dict) or review.get("state") != "REVIEWED_NOT_RESERVED":
        raise HTTPException(409, "HR23_FINANCE_REVIEW_REQUIRED")
    return row, review


def _allocation(db, row, review, session):
    """Read one current independent Finance allocation for this requisition."""
    allocation = db[finance_source.ALLOCATIONS].find_one({
        "tenant_id": TENANT, "allocation_id": review["allocation_id"],
        "requisition_id": row["requisition_id"], "status": "APPROVED",
    }, session=session)
    if (allocation is None
            or allocation.get("currency") != "ZAR"
            or allocation.get("policy_version") != review["policy_version"]
            or allocation.get("decision_by_principal_id") in (None, row["principal_id"])
            or finance_source._source_time(allocation["valid_until"])
                <= datetime.now(timezone.utc)):
        raise HTTPException(409, "HR23_FINANCE_ALLOCATION_NOT_CURRENT")
    return allocation


@router.post("/dossiers/{dossier_id}", status_code=201)
def reserve(
    dossier_id: str, body: ReservationCommand,
    context: TenantAuthorizationContext = Depends(finance_source._FINANCE_REVIEW),
):
    """Atomically reserve one FTE and approved annual cost; never execute salary."""
    controller = _scope(context)
    if not _DOSSIER.fullmatch(dossier_id):
        raise HTTPException(422, "HR23_AGREEMENT_DOSSIER_ID_INVALID")
    db, records, events = _records()
    client, dossiers, _ = agreements._sources()
    _indexes(records, events)

    def command(session):
        row, review = _source(dossiers, dossier_id, session)
        if row["principal_id"] == controller:
            raise HTTPException(403, "HR23_FINANCE_MAKER_CHECKER_DENIED")
        if row["revision"] != body.expected_dossier_revision:
            raise HTTPException(409, "HR23_AGREEMENT_REVISION_CHANGED")
        prior = records.find_one({"tenant_id": TENANT, "dossier_id": dossier_id},
                                 session=session)
        if prior:
            _verify_events(prior, events, session)
            if (prior["state"] == "RESERVED"
                    and prior["dossier_revision"] == row["revision"]
                    and prior["allocation_revision_at_reservation"]
                        == body.expected_allocation_revision):
                return prior, True
            raise HTTPException(409, "HR23_FINANCE_RESERVATION_ALREADY_EXISTS")
        allocation = _allocation(db, row, review, session)
        cost = review["annual_employer_cost_minor"]
        if (type(cost) is not int or cost <= 0
                or allocation.get("revision") != body.expected_allocation_revision
                or review.get("allocation_revision") != body.expected_allocation_revision
                or type(allocation.get("available_minor")) is not int
                or type(allocation.get("available_fte")) is not int
                or allocation["available_minor"] < cost
                or allocation["available_fte"] < 1):
            raise HTTPException(409, "HR23_FINANCE_ALLOCATION_INSUFFICIENT_OR_CHANGED")
        changed = db[finance_source.ALLOCATIONS].update_one({
            "tenant_id": TENANT, "allocation_id": allocation["allocation_id"],
            "requisition_id": row["requisition_id"], "status": "APPROVED",
            "revision": body.expected_allocation_revision,
            "available_minor": {"$gte": cost}, "available_fte": {"$gte": 1},
        }, {"$inc": {"available_minor": -cost,
                    "available_fte": -1, "revision": 1}}, session=session)
        if changed.modified_count != 1:
            raise HTTPException(409, "HR23_FINANCE_ALLOCATION_RACE")
        now = datetime.now(timezone.utc)
        record = {
            "tenant_id": TENANT, "reservation_id": "FAR-" + uuid4().hex.upper(),
            "dossier_id": dossier_id, "instruction_id": row["instruction_id"],
            "dossier_revision": row["revision"],
            "allocation_id": allocation["allocation_id"],
            "allocation_revision_at_reservation": body.expected_allocation_revision,
            "annual_cost_minor": cost, "state": "RESERVED", "revision": 1,
            "controller_principal_id": controller,
            "reason_digest": _hash({"reason": body.reason}),
            "created_at": now, "updated_at": now,
        }
        records.insert_one(record, session=session)
        events.insert_one({
            "tenant_id": TENANT, "reservation_id": record["reservation_id"],
            "dossier_id": dossier_id, "instruction_id": row["instruction_id"],
            "allocation_id": allocation["allocation_id"], "revision": 1,
            "event_type": "HR23_FINANCE_FTE_RESERVED",
            "actor_principal_id": controller,
            "cost_digest": _hash({
                "annual_cost_minor": cost, "allocation_id": allocation["allocation_id"],
                "dossier_id": dossier_id, "dossier_revision": row["revision"],
            }), "occurred_at": now,
        }, session=session)
        return record, False

    record, replayed = agreements._run(client, command)
    return {"schema": "WILSY-HR23-FINANCE-RESERVATION/V1", "tenant_id": TENANT,
            "record": _public(record), "replayed": replayed}


@router.get("/dossiers/{dossier_id}")
def read_reservation(
    dossier_id: str,
    context: TenantAuthorizationContext = Depends(finance_source._FINANCE_REVIEW),
):
    """Read and audit one exact Finance commitment without revealing salary."""
    _scope(context)
    if not _DOSSIER.fullmatch(dossier_id):
        raise HTTPException(422, "HR23_AGREEMENT_DOSSIER_ID_INVALID")
    db, records, events = _records()
    client, _, _ = agreements._sources()

    def read(session):
        record = records.find_one({"tenant_id": TENANT, "dossier_id": dossier_id},
                                  session=session)
        if not record:
            return {"state": "NOT_RESERVED", "budget_reserved": False,
                    "fte_reserved": False, "agreement_executed": False,
                    "employee_admitted": False}
        _verify_events(record, events, session)
        if record["state"] == "RESERVED":
            allocation = db[finance_source.ALLOCATIONS].find_one({
                "tenant_id": TENANT, "allocation_id": record["allocation_id"],
                "requisition_id": db[agreements.DOSSIERS].find_one({
                    "tenant_id": TENANT, "dossier_id": dossier_id,
                }, {"requisition_id": 1}, session=session)["requisition_id"],
            }, session=session)
            if not allocation:
                raise HTTPException(409, "HR23_FINANCE_ALLOCATION_MISSING")
        return _public(record)

    return {"schema": "WILSY-HR23-FINANCE-RESERVATION/V1", "tenant_id": TENANT,
            "record": agreements._run(client, read)}


@router.post("/dossiers/{dossier_id}/release")
def release(
    dossier_id: str, body: ReleaseCommand,
    context: TenantAuthorizationContext = Depends(finance_source._FINANCE_REVIEW),
):
    """Return held funds/FTE only on audited source cancellation, once."""
    controller = _scope(context)
    if not _DOSSIER.fullmatch(dossier_id):
        raise HTTPException(422, "HR23_AGREEMENT_DOSSIER_ID_INVALID")
    db, records, events = _records()
    client, dossiers, _ = agreements._sources()

    def command(session):
        row = records.find_one({"tenant_id": TENANT, "dossier_id": dossier_id},
                               session=session)
        if row is None:
            raise HTTPException(404, "HR23_FINANCE_RESERVATION_NOT_FOUND")
        row = dict(row)
        _verify_events(row, events, session)
        if row["state"] == "RELEASED":
            if row["revision"] == body.expected_reservation_revision + 1:
                return row, True
            raise HTTPException(409, "HR23_FINANCE_RESERVATION_ALREADY_RELEASED")
        if body.expected_reservation_revision != row["revision"]:
            raise HTTPException(409, "HR23_RESERVATION_REVISION_CHANGED")
        _, _, _, _, instructions, instruction_events = instruction_source._sources()
        founder = dossiers.find_one({
            "tenant_id": TENANT, "dossier_id": dossier_id,
        }, session=session)
        if founder is None:
            raise HTTPException(409, "HR23_FINANCE_DOSSIER_MISSING")
        instruction = instructions.find_one({
            "tenant_id": TENANT, "principal_id": founder["principal_id"],
            "instruction_id": row["instruction_id"], "status": "CANCELLED",
            "revision": body.expected_cancelled_instruction_revision,
            "last_event_type": "FOUNDER_EMPLOYMENT_PREPARATION_CANCELLED",
        }, session=session)
        if instruction is None:
            raise HTTPException(409, "HR23_FINANCE_CANCELLED_INSTRUCTION_REQUIRED")
        previous = instruction_events.find_one({
            "tenant_id": TENANT, "instruction_id": row["instruction_id"],
            "revision": instruction["revision"],
            "previous_revision": instruction["revision"] - 1,
            "event_type": "FOUNDER_EMPLOYMENT_PREPARATION_CANCELLED",
            "actor_principal_id": founder["principal_id"],
            "link_id": instruction["link_id"],
            "execution_id": instruction["execution_id"],
        }, session=session)
        initial = instruction_events.find_one({
            "tenant_id": TENANT, "instruction_id": row["instruction_id"],
            "revision": 1,
            "event_type": "FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED",
            "actor_principal_id": founder["principal_id"],
            "command_fingerprint": instruction["command_fingerprint"],
        }, session=session)
        if previous is None or initial is None:
            raise HTTPException(409, "HR23_FINANCE_CANCELLATION_AUDIT_UNVERIFIED")
        for n in range(2, instruction["revision"] + 1):
            if not instruction_events.find_one({
                "tenant_id": TENANT, "instruction_id": row["instruction_id"],
                "revision": n, "previous_revision": n - 1,
                "actor_principal_id": founder["principal_id"],
                "link_id": instruction["link_id"],
                "execution_id": instruction["execution_id"],
            }, session=session):
                raise HTTPException(409, "HR23_FINANCE_CANCELLATION_HISTORY_INCOMPLETE")
        allocation = db[finance_source.ALLOCATIONS].find_one({
            "tenant_id": TENANT, "allocation_id": row["allocation_id"],
            "requisition_id": founder["requisition_id"],
        }, session=session)
        if allocation is None or allocation["revision"] != body.expected_allocation_revision:
            raise HTTPException(409, "HR23_FINANCE_ALLOCATION_REVISION_CHANGED")
        cost = row["annual_cost_minor"]
        updated = db[finance_source.ALLOCATIONS].update_one({
            "tenant_id": TENANT, "allocation_id": row["allocation_id"],
            "requisition_id": founder["requisition_id"],
            "revision": body.expected_allocation_revision,
        }, {"$inc": {"available_minor": cost,
                    "available_fte": 1, "revision": 1}}, session=session)
        if updated.modified_count != 1:
            raise HTTPException(409, "HR23_FINANCE_RELEASE_ALLOCATION_RACE")
        now = datetime.now(timezone.utc)
        changed = records.update_one({
            "tenant_id": TENANT, "dossier_id": dossier_id,
            "revision": row["revision"], "state": "RESERVED",
        }, {"$set": {"state": "RELEASED", "updated_at": now},
            "$inc": {"revision": 1}}, session=session)
        if changed.modified_count != 1:
            raise HTTPException(409, "HR23_FINANCE_RELEASE_CONCURRENT")
        events.insert_one({
            "tenant_id": TENANT, "reservation_id": row["reservation_id"],
            "dossier_id": dossier_id, "instruction_id": row["instruction_id"],
            "allocation_id": row["allocation_id"], "revision": row["revision"] + 1,
            "event_type": "HR23_FINANCE_FTE_RELEASED", "actor_principal_id": controller,
            "cost_digest": _hash({
                "annual_cost_minor": cost, "allocation_id": row["allocation_id"],
                "dossier_id": dossier_id, "dossier_revision": row["dossier_revision"],
            }), "occurred_at": now,
        }, session=session)
        row.update({"state": "RELEASED", "revision": row["revision"] + 1,
                    "updated_at": now})
        return row, False

    record, replayed = agreements._run(client, command)
    return {"schema": "WILSY-HR23-FINANCE-RESERVATION/V1", "tenant_id": TENANT,
            "record": _public(record), "replayed": replayed}


__all__ = ["VERSION", "router"]

# ARTIFACT: tools/eos/api/founder_agreement_reservation_router.py
# VERSION: v1.0.0-HR23-ATOMIC-ALLOCATION-RESERVATION
# AUTHORITY BOUNDARY: Current Finance Controller only, not admission/signing.
# TENANT POSTURE: Exact tenant + FEI/FAG/allocation/requisition.
# FAIL-CLOSED POSTURE: Atomic allocation CAS and complete release audit.
# FINANCIAL EXECUTION AUTHORITY: No funds movement or settlement.
# END OF WILSY OS SOVEREIGN ARTIFACT
