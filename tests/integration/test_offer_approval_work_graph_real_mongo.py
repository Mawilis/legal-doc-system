"""TITLE: WILSY HR10 offer approval work graph MongoDB transaction tests.
VERSION: v1.0.1-HR10-ATOMIC-ROUTING-REPLICA-CERT
AUTHORITY: WILSY OS Core Governance.
EPITOME: Verify exact-tenant offer work and source state share atomic
         transactions with durable decision evidence and rejected wrong checker.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_offer_approval_work_graph_real_mongo.py
COLLABORATION / OWNERSHIP: Disposable hiring CI MongoDB replica-set certification.
CERTIFICATION / UPDATE DATE: 2026-11-29.
CHANGELOG:
  v1.0.1-HR10-ATOMIC-ROUTING-REPLICA-CERT — Keeps graph readback inside the caller's actual MongoDB session.
  v1.0.0-HR10-ATOMIC-ROUTING-REPLICA-CERT — Tests pending route and independent
  decision in one transaction and rollback after checker denial.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Only fictional IDs and state, no PII or salary.
TENANT BOUNDARY: Every source and graph mutation is exact tenant-scoped.
AUTHORITY BOUNDARY: IAM is separately enforced by authenticated EOS router.
FINANCIAL AUTHORITY BOUNDARY: No remuneration execution.
"""
from __future__ import annotations

import os
from datetime import datetime, timezone
from uuid import uuid4

import pytest
from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.saas.hr.offer_approval_work_graph import (
    COLLECTION, EVENT_COLLECTION, OfferApprovalWorkGraph,
    OfferApprovalGraphConflict,
)

URI = os.getenv("HIRING_TEST_MONGODB_URI")
TENANT = "hr10-customer-synthetic"
MAKER = "hr10-offer-preparer"
CHECKER = "hr10-independent-director"
TIME = datetime(2026, 11, 29, tzinfo=timezone.utc)


@pytest.mark.skipif(not URI, reason="HIRING_TEST_MONGODB_URI not configured")
def test_policy_work_graph_source_atomicity_and_denied_checker_rollback():
    """Submit/decide source and graph together, with a wrong-capacity rollback."""
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    name = "hr10_work_graph_" + uuid4().hex
    database = client[name]
    try:
        assert client.admin.command("hello").get("isWritablePrimary") is True
        options = {
            "read_concern": ReadConcern("majority"),
            "write_concern": WriteConcern(w="majority", j=True),
        }
        work = database.get_collection(COLLECTION, **options)
        events = database.get_collection(EVENT_COLLECTION, **options)
        offers = database.get_collection("hr10_synthetic_source_offers", **options)
        OfferApprovalWorkGraph.ensure_indexes(work, events)
        graph = OfferApprovalWorkGraph(work, events)

        def tx(callback):
            with client.start_session() as session:
                return session.with_transaction(
                    callback, read_concern=ReadConcern("snapshot"),
                    write_concern=WriteConcern(w="majority", j=True),
                    read_preference=ReadPreference.PRIMARY,
                )

        def submit(session):
            offers.insert_one(
                {"tenant_id": TENANT, "offer_id": "OFF-HR10", "revision": 2,
                 "status": "SUBMITTED"}, session=session,
            )
            return graph.submitted(
                tenant_id=TENANT, offer_id="OFF-HR10", source_revision=2,
                maker_principal_id=MAKER, occurred_at=TIME, session=session,
            )

        route = tx(submit)
        assert route["status"] == "PENDING"
        assert work.count_documents({"tenant_id": TENANT, "status": "PENDING"}) == 1
        assert events.count_documents({"tenant_id": TENANT}) == 1

        def wrong_checker(session):
            update = offers.update_one(
                {"tenant_id": TENANT, "offer_id": "OFF-HR10", "revision": 2},
                {"$set": {"revision": 3, "status": "APPROVED"}}, session=session,
            )
            assert update.matched_count == 1
            graph.decided(
                tenant_id=TENANT, offer_id="OFF-HR10", source_revision=3,
                maker_principal_id=MAKER, checker_principal_id=CHECKER,
                checker_business_role="tenant_hr_manager",
                approved=True, reason="Wrong reviewer role",
                original_submitted_at=TIME, session=session,
            )

        with pytest.raises(OfferApprovalGraphConflict):
            tx(wrong_checker)
        assert offers.find_one({"tenant_id": TENANT, "offer_id": "OFF-HR10"})["revision"] == 2
        assert work.count_documents({"tenant_id": TENANT, "status": "PENDING"}) == 1

        def approve(session):
            updated = offers.update_one(
                {"tenant_id": TENANT, "offer_id": "OFF-HR10", "revision": 2},
                {"$set": {"revision": 3, "status": "APPROVED"}}, session=session,
            )
            assert updated.matched_count == 1
            graph.decided(
                tenant_id=TENANT, offer_id="OFF-HR10", source_revision=3,
                maker_principal_id=MAKER, checker_principal_id=CHECKER,
                checker_business_role="tenant_hr_director",
                approved=True, reason="Independent authorized approval",
                original_submitted_at=TIME, session=session,
            )

        tx(approve)
        assert offers.find_one({"tenant_id": TENANT, "offer_id": "OFF-HR10"})["revision"] == 3
        assert work.count_documents({"tenant_id": TENANT, "status": "APPROVED"}) == 1
        assert events.count_documents({"tenant_id": TENANT}) == 2
        assert tx(lambda session: graph.pending(
            tenant_id=TENANT, checker_business_role="tenant_hr_director",
            limit=10, session=session,
        )) == []
        assert work.count_documents({"tenant_id": "other-tenant"}) == 0
    finally:
        client.drop_database(name)
        client.close()


# ARTIFACT: tests/integration/test_offer_approval_work_graph_real_mongo.py
# VERSION: v1.0.1-HR10-ATOMIC-ROUTING-REPLICA-CERT
# AUTHORITY BOUNDARY: Graph and source transaction only, no authenticated IAM.
# TENANT POSTURE: Tenant-first, disposable replica-set evidence.
# FAIL-CLOSED POSTURE: Wrong checker capacity aborts source and graph.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
