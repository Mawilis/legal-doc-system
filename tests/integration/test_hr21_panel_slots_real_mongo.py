"""TITLE: WILSY HR21 real-Mongo interviewer slot conflict certification.
VERSION: v1.1.0-HR21-CONCURRENT-AND-LEGACY-COLLISION-CERT
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Certify tenant-first slot collision, successful release, independent
    tenant isolation and atomic rollback under real Mongo replica-set transactions.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr21_panel_slots_real_mongo.py
COLLABORATION / OWNERSHIP: InterviewPanelSlotRegistry and interview session registry.
CERTIFICATION / UPDATE DATE: 2026-12-01.
CHANGELOG: v1.1.0-HR21-CONCURRENT-AND-LEGACY-COLLISION-CERT synchronizes two majority snapshot transactions to prove one interviewer slot winner and covers historical pre-reservation sessions.\nHISTORICAL CHANGELOG: v1.0.0-HR21-MAJORITY-PANEL-COLLISION-TEST requires live
    Mongo snapshot/majority transaction outcomes for exact tenant panel slots.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic opaque reviewers and interview identities.
TENANT BOUNDARY: Exact tenant queries and non-disclosure across other tenants.
AUTHORITY BOUNDARY: Tests registries; HTTP source IAM remains separate.
FINANCIAL AUTHORITY BOUNDARY: No financial execution.
"""
from __future__ import annotations

from datetime import datetime,timezone,timedelta
import os
import uuid
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.saas.hr.interview_panel_slot_registry import (
    InterviewPanelSlotRegistry,InterviewPanelSlotConflict,InterviewPanelSlotError,
    SLOT_COLLECTION,LOCK_COLLECTION,
)
from tools.eos.saas.hr.interview_session_registry import (
    InterviewSessionRegistry,COLLECTION,EVENT_COLLECTION,
)

URI=os.getenv("HIRING_TEST_MONGODB_URI")
pytestmark=pytest.mark.skipif(not URI,reason="HIRING_TEST_MONGODB_URI not configured")


def test_majority_panel_slot_collision_rebooking_release_and_tenant_isolation():
    client=MongoClient(URI,serverSelectionTimeoutMS=5000)
    name="hr21_panel_slots_"+uuid.uuid4().hex
    db=client[name]
    try:
        assert client.admin.command("hello").get("setName")
        options={"write_concern":WriteConcern(w="majority",j=True),
                 "read_concern":ReadConcern("majority")}
        sessions=db.get_collection(COLLECTION,**options)
        events=db.get_collection(EVENT_COLLECTION,**options)
        reservations=db.get_collection(SLOT_COLLECTION,**options)
        locks=db.get_collection(LOCK_COLLECTION,**options)
        InterviewSessionRegistry.ensure_indexes(sessions,events)
        InterviewPanelSlotRegistry.ensure_indexes(reservations,locks)
        registry=InterviewSessionRegistry(sessions,events)
        slots=InterviewPanelSlotRegistry(
            reservations=reservations,locks=locks,sessions=sessions)

        def transact(fn):
            with client.start_session() as session:
                return session.with_transaction(
                    fn,read_concern=ReadConcern("snapshot"),
                    write_concern=WriteConcern(w="majority",j=True),
                    read_preference=ReadPreference.PRIMARY)

        start=datetime(2027,1,20,8,tzinfo=timezone.utc)
        booking={
            "interview_type":"STRUCTURED","channel":"VIDEO",
            "location_reference":"approved-room",
            "starts_at":start,"ends_at":start+timedelta(hours=1),
            "panel_principal_ids":["panel-A"],"competency_codes":["role_competence"],
        }
        def create(tenant,key):
            return transact(lambda tx: registry.create(
                tenant_id=tenant,candidate_id="CND-"+key,
                requisition_id="REQ-test",candidate_revision=1,
                created_by_principal_id="panel-A",booking=booking,
                idempotency_key="create-"+key,session=tx))
        one=create("tenant-A","one")
        two=create("tenant-A","two")
        other=create("tenant-B","other")

        def schedule(item,tenant,key):
            def command(tx):
                slots.reserve(tenant_id=tenant,interview_id=item["interview_id"],
                              booking=item["booking"],revision=2,session=tx)
                return registry.transition(
                    tenant_id=tenant,interview_id=item["interview_id"],
                    expected_revision=1,target_status="SCHEDULED",
                    actor_principal_id="panel-A",reason_code="scheduled",
                    idempotency_key="schedule-"+key,session=tx)
            return transact(command)

        assert schedule(one,"tenant-A","one")["status"]=="SCHEDULED"
        assert reservations.count_documents({"tenant_id":"tenant-A","status":"ACTIVE"})==1
        with pytest.raises(InterviewPanelSlotConflict,match="ALREADY_RESERVED"):
            schedule(two,"tenant-A","two")
        assert transact(lambda tx: registry.get(
            tenant_id="tenant-A",interview_id=two["interview_id"],
            session=tx))["status"]=="DRAFT"
        assert events.count_documents({"tenant_id":"tenant-A",
                                        "idempotency_key":"schedule-two"})==0
        assert schedule(other,"tenant-B","other")["status"]=="SCHEDULED"
        assert reservations.count_documents({"tenant_id":"tenant-B","status":"ACTIVE"})==1

        def cancel_first(tx):
            slots.release(tenant_id="tenant-A",interview_id=one["interview_id"],
                          session=tx)
            return registry.transition(
                tenant_id="tenant-A",interview_id=one["interview_id"],
                expected_revision=2,target_status="CANCELLED",
                actor_principal_id="panel-A",reason_code="cancelled",
                idempotency_key="cancel-one",session=tx)
        assert transact(cancel_first)["status"]=="CANCELLED"
        assert reservations.count_documents({"tenant_id":"tenant-A","status":"ACTIVE"})==0
        assert schedule(two,"tenant-A","two")["status"]=="SCHEDULED"

        class Abort(Exception):
            pass

        with pytest.raises(Abort):
            def abort_release(tx):
                slots.release(tenant_id="tenant-A",interview_id=two["interview_id"],
                              session=tx)
                raise Abort()
            transact(abort_release)
        assert reservations.count_documents({
            "tenant_id":"tenant-A","interview_id":two["interview_id"],
            "status":"ACTIVE"})==1
        assert locks.count_documents({"tenant_id":"tenant-A","principal_id":"panel-A"})==1
        # Migration guard: old scheduled interviews have no reservation record,
        # but their canonical session still blocks a newly scheduled overlap.
        legacy=create("tenant-L","legacy")
        assert transact(lambda tx: registry.transition(
            tenant_id="tenant-L",interview_id=legacy["interview_id"],
            expected_revision=1,target_status="SCHEDULED",
            actor_principal_id="panel-A",reason_code="legacy",
            idempotency_key="legacy-scheduled",session=tx))["status"]=="SCHEDULED"
        incoming=create("tenant-L","incoming")
        with pytest.raises(InterviewPanelSlotConflict,match="LEGACY_CONFLICT"):
            schedule(incoming,"tenant-L","incoming")

        # Two separate candidate sessions race for the same tenant/panel/time.
        # Each transaction pins a snapshot before both proceed. Mongo's shared
        # reviewer lock must produce exactly one scheduled session.
        left=create("tenant-C","left")
        right=create("tenant-C","right")
        barrier=Barrier(2)
        def competing(item,key):
            first=[True]
            def attempt(tx):
                registry.get(tenant_id="tenant-C",
                             interview_id=item["interview_id"],session=tx)
                if first[0]:
                    first[0]=False
                    barrier.wait(timeout=10)
                slots.reserve(tenant_id="tenant-C",interview_id=item["interview_id"],
                              booking=item["booking"],revision=2,session=tx)
                return registry.transition(
                    tenant_id="tenant-C",interview_id=item["interview_id"],
                    expected_revision=1,target_status="SCHEDULED",
                    actor_principal_id="panel-A",reason_code="race-safe",
                    idempotency_key="schedule-"+key,session=tx)
            try:
                return transact(attempt)["status"]
            except InterviewPanelSlotConflict:
                return "BLOCKED"
            except InterviewPanelSlotError:
                return "BLOCKED"

        with ThreadPoolExecutor(max_workers=2) as executor:
            futures=[executor.submit(competing,left,"left"),
                     executor.submit(competing,right,"right")]
            states=[future.result(timeout=25) for future in futures]
        assert states.count("SCHEDULED")==1,states
        assert states.count("BLOCKED")==1,states
        assert reservations.count_documents({"tenant_id":"tenant-C","status":"ACTIVE"})==1
        assert sessions.count_documents({"tenant_id":"tenant-C","status":"SCHEDULED"})==1

    finally:
        client.drop_database(name)
        client.close()


# ARTIFACT: tests/integration/test_hr21_panel_slots_real_mongo.py
# VERSION: v1.1.0-HR21-CONCURRENT-AND-LEGACY-COLLISION-CERT
# AUTHORITY BOUNDARY: Registry API tests, not live tenant admission.
# TENANT POSTURE: Synthetic isolation and snapshot transactions.
# FAIL-CLOSED POSTURE: Cannot book overlapping panel or persist rollback side effects.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
