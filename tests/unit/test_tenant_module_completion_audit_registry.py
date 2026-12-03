"""TITLE: WILSY OS Module Completion Immutable Audit Unit Certification
VERSION: v1.0.0-P0-SOURCE-COMPLETION-EVIDENCE-TEST
AUTHORITY: Synthetic immutable event and tamper-detection certificate.
EPITOME: Prove exact actor owner, assignment revision, before/after,
         duplicate rejection, fingerprint verification and source mismatch.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_tenant_module_completion_audit_registry.py
COLLABORATION / OWNERSHIP: Module completion custody registry and readback.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.0.0-P0-SOURCE-COMPLETION-EVIDENCE-TEST validates source
           completion custody and rejects fabricated or altered event data.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic principals only.
TENANT BOUNDARY: Tenant + module + task uniquely identify event.
AUTHORITY BOUNDARY: Event data never grants IAM.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from tools.eos.workspaces.domain.tenant_module_work_item import (
    TenantModuleWorkItem, ModuleWorkStatus,
)
from tools.eos.workspaces.persistence.tenant_module_completion_audit_registry import (
    ModuleCompletionAuditRegistry, ModuleCompletionAuditError,
    ModuleCompletionAuditConflict, ensure_indexes,
)

NOW = datetime(2026, 12, 3, 10, tzinfo=timezone.utc)
TENANT = "cert-tenant"


class Events:
    def __init__(self):
        self.rows = []
        self.indexes = []

    def create_index(self, keys, **options):
        self.indexes.append((keys, options))

    def find_one(self, query, *, session):
        assert session is not None
        return next((dict(row) for row in self.rows if all(
            row.get(key) == value for key, value in query.items()
        )), None)

    def insert_one(self, document, *, session):
        assert session is not None
        self.rows.append(dict(document))
        return SimpleNamespace(inserted_id=len(self.rows))


def pair():
    before = TenantModuleWorkItem.create(
        tenant_id=TENANT, title="Complete source-owned operating duty",
        created_by_principal_id="manager", now=NOW,
    )
    after = replace(
        before, status=ModuleWorkStatus.COMPLETED,
        completion_note="Evidence-backed completion", completed_at=NOW,
    )
    return before, after


def command(before, after):
    return dict(
        tenant_id=TENANT, module="operations", work_item_id=before.work_item_id,
        actor_principal_id="manager", owner_principal_id="manager",
        assignment_revision=0, before=before, after=after, session=object(),
    )


def test_immutable_completion_and_independent_readback_fingerprint():
    collection = Events()
    ensure_indexes(collection)
    assert len(collection.indexes) == 2
    assert collection.indexes[0][1]["unique"] is True
    assert all(keys[0][0] == "tenant_id" for keys, _ in collection.indexes)
    registry = ModuleCompletionAuditRegistry(collection)
    before, after = pair()
    event = registry.persist(**command(before, after))
    assert event["operation"] == "COMPLETE"
    assert event["before_status"] == "OPEN"
    assert event["after_status"] == "COMPLETED"
    assert registry.verify(
        event=registry.read(
            tenant_id=TENANT, module="operations",
            work_item_id=before.work_item_id, session=object(),
        ),
        task=after, owner_principal_id="manager", assignment_revision=0,
    ) == event
    assert registry.read(
        tenant_id="foreign", module="operations",
        work_item_id=before.work_item_id, session=object(),
    ) is None
    with pytest.raises(ModuleCompletionAuditConflict):
        registry.persist(**command(before, after))
    assert len(collection.rows) == 1


@pytest.mark.parametrize("alter", [
    {"actor_principal_id": "foreign"},
    {"owner_principal_id": "foreign"},
    {"assignment_revision": 5},
    {"completion_note": "Forged evidence"},
    {"fingerprint": "0" * 128},
    {"after_status": "OPEN"},
    {"completed_at": "2025-01-01T00:00:00+00:00"},
])
def test_tampered_event_never_verifies(alter):
    registry = ModuleCompletionAuditRegistry(Events())
    before, after = pair()
    event = registry.persist(**command(before, after))
    with pytest.raises(ModuleCompletionAuditError):
        registry.verify(
            event={**event, **alter}, task=after,
            owner_principal_id="manager", assignment_revision=0,
        )


def test_unpersisted_or_wrong_status_never_certifies():
    registry = ModuleCompletionAuditRegistry(Events())
    before, after = pair()
    with pytest.raises(ModuleCompletionAuditError):
        registry.verify(
            event=None, task=after, owner_principal_id="manager",
            assignment_revision=0,
        )
    with pytest.raises(ModuleCompletionAuditError):
        registry.persist(**command(before, before))
    with pytest.raises(ModuleCompletionAuditError):
        registry.persist(**{**command(before, after),
                            "actor_principal_id": "unadmitted"})
    assert registry.read(
        tenant_id=TENANT, module="operations",
        work_item_id=before.work_item_id, session=object(),
    ) is None


# ARTIFACT: tests/unit/test_tenant_module_completion_audit_registry.py
# VERSION: v1.0.0-P0-SOURCE-COMPLETION-EVIDENCE-TEST
# AUTHORITY BOUNDARY: Synthetic audit verification, not workforce admission.
# TENANT POSTURE: Strict tenant/module/task identity.
# FAIL-CLOSED POSTURE: Missing, corrupt, conflicting or forged event denies.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
