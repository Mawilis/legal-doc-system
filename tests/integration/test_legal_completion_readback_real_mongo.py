"""TITLE: WILSY EOS Real Mongo Legal Completion Readback Certificate
VERSION: v1.0.0-CROSS-TENANT-LEGAL-READBACK-REAL-MONGO
AUTHORITY: Existing authenticated Legal HTTP command and read-only productive work.
EPITOME: Complete real Legal work, independently read immutable source outcome
and deny foreign-actor and foreign-tenant evidence without fabricated completion.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/integration/test_legal_completion_readback_real_mongo.py
COLLABORATION / OWNERSHIP: Legal completion HTTP real-Mongo harness; My Work.
CERTIFICATION / UPDATE DATE: 2026-12-05
CHANGELOG: v1.0.0-CROSS-TENANT-LEGAL-READBACK-REAL-MONGO adds real Mongo record/event
readback after a genuine authenticated command, including actor/tenant denials.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Generated sandbox identities, no live tenant secrets.
TENANT BOUNDARY: Unique tenant IDs and exact actor/tenant event comparisons.
AUTHORITY BOUNDARY: HTTP mutation uses original real Mongo authorization harness.
FINANCIAL AUTHORITY BOUNDARY: No financial decisions or execution; Kennel EOS only.
"""
from __future__ import annotations

import asyncio
from types import SimpleNamespace
from typing import Any
from uuid import uuid4

import pytest
from fastapi import HTTPException

import test_legal_work_completion_http_real_mongo as completion_harness
import test_legal_operations_command_router_real_mongo as http_harness

from tools.eos.api import (
    legal_operations_command_router as command_api,
    legal_operations_router as read_api,
)


mongo_context = completion_harness.mongo_context


def test_real_mongo_exact_legal_event_completion_readback_and_scope_denials(
    mongo_context: dict[str, Any],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Independent read transaction must corroborate an authenticated write."""
    handles = lambda: (
        mongo_context["client"],
        mongo_context["database"],
    )
    monkeypatch.setattr(command_api, "_db_handles", handles)
    monkeypatch.setattr(read_api, "_db_handles", handles)

    fixture = http_harness._seed_fixture(
        mongo_context["collections"],
        business_role="tenant_legal_partner",
        grant_role="LEGAL_PARTNER",
    )
    work_id = "work-legal-readback-" + uuid4().hex
    work, _ = completion_harness._seed_completion_stack(
        mongo_context, tenant_id=fixture.tenant,
        principal_id=fixture.principal_id, work_item_id=work_id,
    )
    reference = "source-legal-proof:" + work_id
    written = completion_harness._post_completion(
        mongo_context, fixture, principal_id=fixture.principal_id,
        work_item_id=work_id, reference=reference,
    )
    assert written.status_code == 200, written.text
    receipt = written.json()["data"]

    def context(tenant: str, actor: str):
        return SimpleNamespace(
            tenant_id=tenant, identity=SimpleNamespace(identity_id=actor)
        )

    readback = asyncio.run(read_api.get_legal_work_completion_evidence(
        work_id, context(fixture.tenant, fixture.principal_id)
    ))
    event = readback["event"]
    assert readback["schema"] == "WILSY-LEGAL-COMPLETION-READBACK/V1"
    assert readback["verified"] is True
    assert readback["tenant_id"] == fixture.tenant
    assert event["completion_event_id"] == receipt["completion_event_id"]
    assert event["fingerprint"] == receipt["fingerprint"]
    assert event["work_item_fingerprint"] == work.fingerprint
    assert event["completion_evidence_reference"] == reference
    assert event["actor_principal_id"] == fixture.principal_id

    for denied_tenant, denied_actor in (
        (fixture.tenant, "unrelated-" + uuid4().hex),
        ("foreign-" + uuid4().hex, fixture.principal_id),
    ):
        with pytest.raises(HTTPException) as denied:
            asyncio.run(read_api.get_legal_work_completion_evidence(
                work_id, context(denied_tenant, denied_actor)
            ))
        assert denied.value.status_code == 404


# ARTIFACT: tests/integration/test_legal_completion_readback_real_mongo.py
# VERSION: v1.0.0-CROSS-TENANT-LEGAL-READBACK-REAL-MONGO
# AUTHORITY BOUNDARY: Reuses genuine authorization HTTP write; read-only evidence.
# TENANT POSTURE: Two unrelated scopes fail closed without disclosure.
# FAIL-CLOSED POSTURE: No event/read receipt may be fabricated.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
