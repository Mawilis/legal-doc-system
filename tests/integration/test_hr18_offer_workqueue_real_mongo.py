"""TITLE: WILSY HR18 exact-tenant employment offer work queue certification.
VERSION: v1.1.1-HR18-IMMUTABLE-FIXTURE-DIGEST
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Real replica-set verification of canonical filtered paging, sorting, status and tenant identity.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_hr18_offer_workqueue_real_mongo.py
COLLABORATION / OWNERSHIP: HR18 source queue and policy-routed offer work.
CERTIFICATION / UPDATE DATE: 2026-11-30.
CHANGELOG: v1.1.1-HR18-IMMUTABLE-FIXTURE-DIGEST recalculates synthetic offer fingerprint when test source terms change, preserving sovereign integrity enforcement.\nHISTORICAL CHANGELOG: v1.1.0-HR18-OFFER-SOURCE-FACET-CERT checks exact source facets and tenant isolation.\nHISTORICAL CHANGELOG: v1.0.0-HR18-FILTERED-OFFER-QUEUE-CERT certifies status, identity and expiry sort.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic identities/terms only, no applicant contact data.
TENANT BOUNDARY: Every query remains inside the caller's exact tenant.
AUTHORITY BOUNDARY: Registry does not grant offer read; the EOS router owns IAM admission.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
import os
from uuid import uuid4

import pytest
from pymongo import MongoClient

from tools.eos.saas.domain.hiring_lifecycle import EmploymentOffer, OfferTerms
from tools.eos.saas.hr.hiring_lifecycle_registry import (
    HiringLifecycleRegistry, HiringLifecycleRegistryError,
    CANDIDATE_COLLECTION, OFFER_COLLECTION, EVENT_COLLECTION,
)

URI = os.getenv("HIRING_TEST_MONGODB_URI", "")
NOW = datetime(2026, 11, 30, 11, 0, tzinfo=timezone.utc)


def _offer(tenant, offer_id, created_hours, expiry_days, candidate):
    return EmploymentOffer(
        tenant_id=tenant, offer_id=offer_id, requisition_id="REQ-TEST-1",
        candidate_id=candidate,
        terms=OfferTerms(
            position_title="Synthetic Architect", employment_type="PERMANENT",
            work_location="Synthetic location", currency="ZAR",
            gross_compensation_minor=12000000, pay_frequency="MONTHLY",
            start_date=date(2027, 1, 10),
            expires_at=NOW + timedelta(days=expiry_days),
        ),
        prepared_by_principal_id="SYNTH-HR-MAKER",
        created_at=NOW + timedelta(hours=created_hours),
    )


def test_offers_filtered_page_and_tenant_scope_remain_source_atomic():
    if not URI:
        pytest.skip("HIRING_TEST_MONGODB_URI required")
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    name = "hr18_queue_" + uuid4().hex[:15]
    db = client[name]
    alpha, beta = "TENANT-HR18-ALPHA", "TENANT-HR18-BETA"
    try:
        client.admin.command("ping")
        candidates, offers, events = (db[x] for x in
            (CANDIDATE_COLLECTION, OFFER_COLLECTION, EVENT_COLLECTION))
        HiringLifecycleRegistry.ensure_indexes(candidates, offers, events)
        registry = HiringLifecycleRegistry(candidates, offers, events)

        def tx(callback):
            with client.start_session() as session:
                return session.with_transaction(callback)

        item1 = _offer(alpha, "OFR-A-01", 0, 30, "CAN-SYNTH-01")
        item2_base = _offer(alpha, "OFR-A-02", 2, 10, "CAN-SYNTH-02")
        item2 = replace(item2_base, fingerprint="", requisition_id="REQ-TEST-OPS",
                        terms=replace(item2_base.terms, position_title="Synthetic Operations Lead",
                                      work_location="Remote synthetic", employment_type="FIXED_TERM"))
        item3 = _offer(alpha, "OFR-A-03", 1, 20, "CAN-SYNTH-01")
        other = _offer(beta, "OFR-A-01", 0, 30, "CAN-SYNTH-03")
        for index, item in enumerate((item1, item2, item3, other)):
            tx(lambda session: registry.create_offer(
                item, actor_principal_id="SYNTH-HR-MAKER", occurred_at=NOW,
                session=session, idempotency_key=f"test-offer-{index}",
            ))

        def query(tenant, **filters):
            return tx(lambda session: registry.list_offers(
                tenant_id=tenant, limit=2, offset=0, session=session, **filters,
            ))
        rows, total = query(alpha)
        assert total == 3
        assert [row.offer_id for row in rows] == ["OFR-A-02", "OFR-A-03"]
        oldest, total = query(alpha, sort="oldest")
        assert total == 3
        assert [row.offer_id for row in oldest] == ["OFR-A-01", "OFR-A-03"]
        expiry, total = query(alpha, sort="expiry_soon")
        assert total == 3
        assert [row.offer_id for row in expiry] == ["OFR-A-02", "OFR-A-03"]
        by_id, total = query(alpha, offer_id="OFR-A-01")
        assert total == 1 and by_id[0].tenant_id == alpha
        by_candidate, total = query(alpha, candidate_id="CAN-SYNTH-01")
        assert total == 2 and {row.offer_id for row in by_candidate} == {"OFR-A-01", "OFR-A-03"}
        by_req, req_total = query(alpha, requisition_id="REQ-TEST-OPS")
        assert req_total == 1 and by_req[0].offer_id == "OFR-A-02"
        by_position, position_total = query(alpha, position_title="Synthetic Operations Lead")
        assert position_total == 1 and by_position[0].offer_id == "OFR-A-02"
        by_location, location_total = query(alpha, work_location="Remote synthetic")
        assert location_total == 1 and by_location[0].offer_id == "OFR-A-02"
        by_type, type_total = query(alpha, employment_type="FIXED_TERM")
        assert type_total == 1 and by_type[0].offer_id == "OFR-A-02"
        foreign_facet, foreign_facet_total = query(beta, position_title="Synthetic Operations Lead")
        assert foreign_facet_total == 0 and foreign_facet == []
        with pytest.raises(HiringLifecycleRegistryError, match="HIRING_OFFER_FACET_INVALID"):
            query(alpha, position_title=" Synthetic Operations Lead")
        other_rows, other_total = query(beta)
        assert other_total == 1 and other_rows[0].tenant_id == beta
        empty, empty_total = query(beta, candidate_id="CAN-SYNTH-01")
        assert empty_total == 0 and empty == []
        draft_rows, draft_total = query(alpha, status="DRAFT")
        assert draft_total == 3
        with pytest.raises(HiringLifecycleRegistryError, match="HIRING_OFFER_STATUS_FILTER_INVALID"):
            query(alpha, status="NOT_A_REAL_STATUS")
        with pytest.raises(HiringLifecycleRegistryError, match="HIRING_OFFER_SORT_INVALID"):
            query(alpha, sort="nonsense")
    finally:
        client.drop_database(name)
        client.close()


# ARTIFACT: tests/integration/test_hr18_offer_workqueue_real_mongo.py
# VERSION: v1.1.1-HR18-IMMUTABLE-FIXTURE-DIGEST
# AUTHORITY BOUNDARY: Synthetic registry test; EOS route still independently requires offer-read IAM.
# TENANT POSTURE: Queries, counts and sort always preserve the caller tenant.
# FAIL-CLOSED POSTURE: Invalid statuses and sort modes cannot bypass admission.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
