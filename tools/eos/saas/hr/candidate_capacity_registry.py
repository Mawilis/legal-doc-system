"""TITLE: WILSY EOS candidate capacity policy and atomic reservation authority.
VERSION: v1.0.0-CANDIDATE-CAPACITY-RESERVATIONS
AUTHORITY: Tenant candidate-portal capacity; separate from employee headcount.
EPITOME: Maker/checker-approved candidate seat limits and transaction-bound reservation/release.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/hr/candidate_capacity_registry.py
COLLABORATION / OWNERSHIP: WILSY EOS HR lifecycle, IAM and security owners.
CERTIFICATION / UPDATE DATE: 2026-12-15.
CHANGELOG: v1.0.0-CANDIDATE-CAPACITY-RESERVATIONS Establishes independent candidate seat policy and atomic tenant reservation ledger.
COMPLIANCE: POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Opaque identifiers and immutable policy/reservation events only.
TENANT BOUNDARY: Exact tenant/candidate/principal unique reservation.
AUTHORITY BOUNDARY: Does not issue IAM, identity proof or employee headcount.
TRANSACTION BOUNDARY: Caller-owned Mongo transaction required for all writes.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations
from datetime import datetime, timezone
from hashlib import sha3_512
import json, re
from typing import Any
from pymongo import ASCENDING, ReturnDocument
from pymongo.errors import DuplicateKeyError, PyMongoError

POLICIES = "hr_candidate_capacity_policies"
RESERVATIONS = "hr_candidate_capacity_reservations"
EVENTS = "hr_candidate_capacity_events"

class CandidateCapacityError(RuntimeError):
    """Tenant seat limit, transaction or reservation conflict."""
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)

def _id(value: Any, label: str) -> str:
    if not isinstance(value, str) or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,179}", value) is None:
        raise CandidateCapacityError(f"CANDIDATE_CAPACITY_{label}_INVALID")
    return value

def _now(value: Any = None) -> datetime:
    value = value or datetime.now(timezone.utc)
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise CandidateCapacityError("CANDIDATE_CAPACITY_TIME_INVALID")
    return value.astimezone(timezone.utc)

def _tx(session: Any) -> None:
    marker = getattr(session, "in_transaction", None)
    if not (marker() if callable(marker) else marker):
        raise CandidateCapacityError("CANDIDATE_CAPACITY_TRANSACTION_REQUIRED")

def _event(events: Any, *, tenant: str, actor: str, action: str, payload: dict[str, Any], session: Any) -> None:
    body = {"tenant_id": tenant, "actor_principal_id": actor, "action": action, **payload}
    digest = sha3_512(json.dumps(body, sort_keys=True, separators=(",", ":"), default=str).encode()).hexdigest()
    events.insert_one({**body, "event_id": digest[:48], "fingerprint": digest, "occurred_at": datetime.now(timezone.utc)}, session=session)

class CandidateCapacityRegistry:
    """Single policy row provides an atomic counter; reservation rows prove exact subjects."""
    def __init__(self, policies: Any, reservations: Any, events: Any):
        if any(x is None for x in (policies, reservations, events)):
            raise CandidateCapacityError("CANDIDATE_CAPACITY_SOURCE_UNAVAILABLE")
        self.policies, self.reservations, self.events = policies, reservations, events

    @staticmethod
    def ensure_indexes(policies: Any, reservations: Any, events: Any) -> None:
        """Install deterministic unique tenant and audit keys before opening transactions."""
        policies.create_index([("tenant_id", ASCENDING)], unique=True, name="uq_candidate_capacity_policy_tenant")
        reservations.create_index([("tenant_id", ASCENDING), ("candidate_id", ASCENDING)], unique=True, name="uq_candidate_capacity_candidate")
        reservations.create_index([("tenant_id", ASCENDING), ("principal_id", ASCENDING)], unique=True, name="uq_candidate_capacity_principal")
        events.create_index([("tenant_id", ASCENDING), ("event_id", ASCENDING)], unique=True, name="uq_candidate_capacity_event")

    def propose_limit(self, *, tenant_id: str, actor_id: str, max_active_candidates: int,
                      reason: str, expected_revision: int | None, session: Any) -> dict[str, Any]:
        """Stage a tenant limit at the requested revision without allocating a seat."""
        _tx(session); tenant, actor = _id(tenant_id,"TENANT"), _id(actor_id,"ACTOR")
        if type(max_active_candidates) is not int or not 1 <= max_active_candidates <= 100000:
            raise CandidateCapacityError("CANDIDATE_CAPACITY_LIMIT_INVALID")
        if not isinstance(reason,str) or not 12 <= len(reason.strip()) <= 1000:
            raise CandidateCapacityError("CANDIDATE_CAPACITY_REASON_INVALID")
        current=self.policies.find_one({"tenant_id":tenant},session=session)
        if current is None:
            if expected_revision is not None: raise CandidateCapacityError("CANDIDATE_CAPACITY_REVISION_CONFLICT")
            row={"tenant_id":tenant,"revision":1,"max_active_candidates":None,"pending":{
                "max_active_candidates":max_active_candidates,"maker_principal_id":actor,
                "reason":reason.strip(),"proposed_at":datetime.now(timezone.utc)},"reserved_count":0}
            self.policies.insert_one(row,session=session)
        else:
            if type(expected_revision) is not int or current.get("revision") != expected_revision or current.get("pending") is not None:
                raise CandidateCapacityError("CANDIDATE_CAPACITY_REVISION_CONFLICT")
            row=self.policies.find_one_and_update(
                {"tenant_id":tenant,"revision":expected_revision,"pending":None},
                {"$set":{"pending":{"max_active_candidates":max_active_candidates,"maker_principal_id":actor,
                 "reason":reason.strip(),"proposed_at":datetime.now(timezone.utc)}},
                 "$inc":{"revision":1}},return_document=ReturnDocument.AFTER,session=session)
            if row is None: raise CandidateCapacityError("CANDIDATE_CAPACITY_REVISION_CONFLICT")
        _event(self.events,tenant=tenant,actor=actor,action="PROPOSE_LIMIT",
               payload={"revision":row["revision"],"pending":row["pending"]},session=session)
        return {k:v for k,v in row.items() if k!="_id"}

    def approve_limit(self, *, tenant_id: str, actor_id: str, expected_revision: int,
                      decision: str, reason: str, session: Any) -> dict[str, Any]:
        """Apply a separate checker decision without invalidating existing reservations."""
        _tx(session); tenant, actor = _id(tenant_id,"TENANT"), _id(actor_id,"ACTOR")
        if decision not in {"APPROVE","REJECT"} or not isinstance(reason,str) or not 12 <= len(reason.strip()) <= 1000:
            raise CandidateCapacityError("CANDIDATE_CAPACITY_DECISION_INVALID")
        row=self.policies.find_one({"tenant_id":tenant,"revision":expected_revision,"pending":{"$ne":None}},session=session)
        if not isinstance(row,dict): raise CandidateCapacityError("CANDIDATE_CAPACITY_DECISION_STALE")
        pending=row["pending"]
        if actor == pending["maker_principal_id"]: raise CandidateCapacityError("CANDIDATE_CAPACITY_MAKER_CHECKER_REQUIRED")
        if decision=="APPROVE":
            maximum=pending["max_active_candidates"]
            if type(maximum) is not int or maximum < row.get("reserved_count",0):
                raise CandidateCapacityError("CANDIDATE_CAPACITY_LIMIT_BELOW_RESERVED")
            active={"max_active_candidates":maximum,"maker_principal_id":pending["maker_principal_id"],
                    "checker_principal_id":actor,"approved_at":datetime.now(timezone.utc),"reason":reason.strip()}
        else: active=row.get("active")
        changed=self.policies.find_one_and_update(
            {"tenant_id":tenant,"revision":expected_revision,"pending.maker_principal_id":pending["maker_principal_id"]},
            {"$set":{"active":active,"max_active_candidates":active["max_active_candidates"] if active else None,
                     "pending":None,"last_decision":decision},"$inc":{"revision":1}},
            return_document=ReturnDocument.AFTER,session=session)
        if changed is None: raise CandidateCapacityError("CANDIDATE_CAPACITY_DECISION_CONFLICT")
        _event(self.events,tenant=tenant,actor=actor,action=decision+"_LIMIT",
               payload={"revision":changed["revision"],"active":changed.get("active")},session=session)
        return {k:v for k,v in changed.items() if k!="_id"}

    def current(self, *, tenant_id: str, session: Any) -> dict[str, Any]:
        """Require an independently approved, current tenant policy in the caller transaction."""
        _tx(session); tenant=_id(tenant_id,"TENANT")
        row=self.policies.find_one({"tenant_id":tenant},session=session)
        if not isinstance(row,dict) or not isinstance(row.get("active"),dict):
            raise CandidateCapacityError("CANDIDATE_CAPACITY_POLICY_NOT_APPROVED")
        if row.get("max_active_candidates") != row["active"].get("max_active_candidates"):
            raise CandidateCapacityError("CANDIDATE_CAPACITY_POLICY_CORRUPT")
        return row

    def reserve_candidate_capacity(self, *, tenant_id: str, candidate_id: str,
                                   principal_id: str, session: Any) -> bool:
        """Reserve one seat atomically. Only the exact same tenant and subject may replay."""
        _tx(session); tenant,candidate,principal=(_id(tenant_id,"TENANT"),_id(candidate_id,"CANDIDATE"),_id(principal_id,"PRINCIPAL"))
        policy=self.current(tenant_id=tenant,session=session)
        existing=self.reservations.find_one({"tenant_id":tenant,"candidate_id":candidate},session=session)
        if existing is not None:
            if existing.get("principal_id")==principal and existing.get("state")=="RESERVED": return True
            raise CandidateCapacityError("CANDIDATE_CAPACITY_RESERVATION_CONFLICT")
        updated=self.policies.find_one_and_update(
            {"tenant_id":tenant,"revision":policy["revision"],"active":{"$ne":None},
             "$expr":{"$lt":["$reserved_count","$max_active_candidates"]}},
            {"$inc":{"reserved_count":1}},return_document=ReturnDocument.AFTER,session=session)
        if updated is None: raise CandidateCapacityError("CANDIDATE_CAPACITY_EXHAUSTED_OR_POLICY_CHANGED")
        try:
            self.reservations.insert_one({"tenant_id":tenant,"candidate_id":candidate,"principal_id":principal,
                "state":"RESERVED","policy_revision":policy["revision"],
                "reserved_at":datetime.now(timezone.utc)},session=session)
        except DuplicateKeyError as error: raise CandidateCapacityError("CANDIDATE_CAPACITY_RESERVATION_CONFLICT") from error
        _event(self.events,tenant=tenant,actor=principal,action="RESERVE",
               payload={"candidate_id":candidate,"principal_id":principal,"policy_revision":policy["revision"]},session=session)
        return True

    def release_candidate_capacity(self, *, tenant_id: str, candidate_id: str,
                                   principal_id: str, employee_id: str, session: Any) -> bool:
        """Convert the exact reserved subject once under caller-owned employee admission."""
        _tx(session); tenant,candidate,principal=(_id(tenant_id,"TENANT"),_id(candidate_id,"CANDIDATE"),_id(principal_id,"PRINCIPAL"))
        row=self.reservations.find_one({"tenant_id":tenant,"candidate_id":candidate,"principal_id":principal,"state":"RESERVED"},session=session)
        if row is None: raise CandidateCapacityError("CANDIDATE_CAPACITY_RESERVATION_NOT_FOUND")
        updated=self.reservations.update_one({"_id":row["_id"],"state":"RESERVED"},
            {"$set":{"state":"CONVERTED_TO_EMPLOYEE","employee_id":_id(employee_id,"EMPLOYEE"),
                     "converted_at":datetime.now(timezone.utc)}},session=session)
        if updated.modified_count != 1: raise CandidateCapacityError("CANDIDATE_CAPACITY_RELEASE_CONFLICT")
        counter=self.policies.update_one({"tenant_id":tenant,"reserved_count":{"$gt":0}},
            {"$inc":{"reserved_count":-1}},session=session)
        if counter.modified_count != 1: raise CandidateCapacityError("CANDIDATE_CAPACITY_COUNTER_CORRUPT")
        _event(self.events,tenant=tenant,actor=principal,action="CONVERT_TO_EMPLOYEE",
               payload={"candidate_id":candidate,"principal_id":principal,"employee_id":employee_id},session=session)
        return True

__all__=["CandidateCapacityRegistry","CandidateCapacityError","POLICIES","RESERVATIONS","EVENTS"]
# ARTIFACT: tools/eos/saas/hr/candidate_capacity_registry.py
# VERSION: v1.0.0-CANDIDATE-CAPACITY-RESERVATIONS
# AUTHORITY BOUNDARY: Tenant candidate capacity policy and reservations only.
# TENANT POSTURE: Exact tenant/candidate/principal keys and transaction.
# FAIL-CLOSED POSTURE: No approved capacity or remaining seat => deny.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
