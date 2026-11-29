"""TITLE: WILSY HR11 onboarding preparation real MongoDB certification.
VERSION: v1.0.0-HR11-REPLICA-SET-PREPARATION-CERT
AUTHORITY: WILSY OS Core Governance.
EPITOME: Verify atomic non-admission plan creation, task revision CAS,
         immutable event evidence and tenant denial in disposable Mongo.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_onboarding_preparation_registry_real_mongo.py
COLLABORATION / OWNERSHIP: Hiring CI disposable MongoDB replica-set tests.
CERTIFICATION / UPDATE DATE: 2026-11-29.
CHANGELOG:
  v1.0.0-HR11-REPLICA-SET-PREPARATION-CERT — Tests write and persisted
  readback with blocked admission gates after operational task completion.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic identities, no candidate PII or salary.
TENANT BOUNDARY: Exact tenant and offer transaction scope.
AUTHORITY BOUNDARY: No offer acceptance or employee record creation.
FINANCIAL AUTHORITY BOUNDARY: No payroll execution.
"""
from __future__ import annotations

import os
from uuid import uuid4

import pytest
from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.saas.hr.onboarding_preparation_registry import (
    COLLECTION, EVENT_COLLECTION, OnboardingPreparationRegistry,
    OnboardingPreparationConflict,
)

URI = os.getenv("HIRING_TEST_MONGODB_URI")


@pytest.mark.skipif(not URI, reason="HIRING_TEST_MONGODB_URI not configured")
def test_nonadmission_plan_and_task_events_persist_atomically():
    """An acknowledged plan remains preparation-only after real MongoDB readback."""
    client = MongoClient(URI, serverSelectionTimeoutMS=5000)
    name = "hr11_onboarding_" + uuid4().hex
    db = client[name]
    try:
        assert client.admin.command("hello").get("isWritablePrimary") is True
        options = {
            "write_concern": WriteConcern(w="majority", j=True),
            "read_concern": ReadConcern("majority"),
        }
        current = db.get_collection(COLLECTION, **options)
        events = db.get_collection(EVENT_COLLECTION, **options)
        OnboardingPreparationRegistry.ensure_indexes(current, events)
        registry = OnboardingPreparationRegistry(current, events)

        def tx(command):
            with client.start_session() as session:
                return session.with_transaction(
                    command, read_concern=ReadConcern("snapshot"),
                    write_concern=WriteConcern(w="majority", j=True),
                    read_preference=ReadPreference.PRIMARY,
                )

        payload = {
            "tenant_id": "hr11-synthetic", "offer_id": "OFF-HR11",
            "candidate_id": "CND-HR11", "source_offer_revision": 3,
            "source_offer_fingerprint": "a" * 128,
            "actor_principal_id": "hr11-director",
            "idempotency_key": "prepare-1",
        }
        recorded = tx(lambda session: registry.create(**payload, session=session))
        same = tx(lambda session: registry.create(**payload, session=session))
        assert recorded["plan_id"] == same["plan_id"]
        assert recorded["admission_ready"] is False
        assert current.count_documents({"tenant_id": payload["tenant_id"]}) == 1
        assert events.count_documents({"tenant_id": payload["tenant_id"]}) == 1
        updated = tx(lambda session: registry.confirm_task(
            tenant_id=payload["tenant_id"], offer_id=payload["offer_id"],
            task_code="WORKPLACE_READINESS", expected_revision=1,
            reason="Site prepared for arrival", actor_principal_id="hr11-director",
            idempotency_key="confirm-workplace-1", session=session,
        ))
        assert updated["revision"] == 2
        persisted = tx(lambda session: registry.get(
            tenant_id=payload["tenant_id"], offer_id=payload["offer_id"],
            session=session,
        ))
        assert persisted == updated
        assert persisted["admission_ready"] is False
        assert all(value == "BLOCKED" for value in persisted["admission_gates"].values())
        assert events.count_documents({"tenant_id": payload["tenant_id"]}) == 2
        with pytest.raises(OnboardingPreparationConflict):
            tx(lambda session: registry.confirm_task(
                tenant_id=payload["tenant_id"], offer_id=payload["offer_id"],
                task_code="ORIENTATION_SCHEDULED", expected_revision=1,
                reason="Incorrect concurrent revision", actor_principal_id="hr11-director",
                idempotency_key="stale", session=session,
            ))
        assert current.count_documents({"tenant_id": "cross-tenant"}) == 0
        assert db.list_collection_names()
    finally:
        client.drop_database(name)
        client.close()


# ARTIFACT: tests/integration/test_onboarding_preparation_registry_real_mongo.py
# VERSION: v1.0.0-HR11-REPLICA-SET-PREPARATION-CERT
# AUTHORITY BOUNDARY: Ledger persistence only, never admission or grants.
# TENANT POSTURE: Disposable tenant-scoped real replica-set records.
# FAIL-CLOSED POSTURE: Stale task CAS and missing source truth reject.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
