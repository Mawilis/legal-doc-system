"""TITLE: WILSY EOS Legal Immutable Completion Readback HTTP Certification
VERSION: v1.0.0-LEGAL-COMPLETION-READBACK-ACTOR-CERT
AUTHORITY: Read-only productive-work IAM and immutable Legal event registry.
EPITOME: Certify that My Work receives only authentic same-tenant, actor-owned
Legal completion evidence, never a forged or ambiguous successful POST receipt.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_legal_completion_readback_api.py
COLLABORATION / OWNERSHIP: legal_operations_router, LegalWorkCompletionEventRegistry, MyWorkWorkspace.
CERTIFICATION / UPDATE DATE: 2026-12-05
CHANGELOG: v1.0.0-LEGAL-COMPLETION-READBACK-ACTOR-CERT covers success, foreign actor,
missing event, conflicting history, mismatched fingerprint and input bounds.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: Synthetic in-memory read-only sources; no secrets.
TENANT BOUNDARY: Scope comes only from trusted dependency context.
AUTHORITY BOUNDARY: No authority grant, task execution or mutable ledger.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; no financial execution.
"""
import asyncio
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from tools.eos.api import legal_operations_router as target


def _ctx(tenant="tenant-a", actor="actor-a"):
    return SimpleNamespace(
        tenant_id=tenant, identity=SimpleNamespace(identity_id=actor)
    )


def _install(monkeypatch, *, actor="actor-a", tenant="tenant-a",
             history_count=1, mismatched_fingerprint=False, missing_work=False):
    work = SimpleNamespace(
        tenant_id=tenant, work_item_id="legal-work-a",
        case_matter_id="matter-a", fingerprint="a" * 128,
    )
    event_data = {
        "tenant_id": tenant, "work_item_id": "legal-work-a",
        "case_matter_id": "matter-a", "work_item_fingerprint":
            ("b" * 128 if mismatched_fingerprint else work.fingerprint),
        "actor_principal_id": actor, "completion_event_id": "legal-event-a",
        "fingerprint": "c" * 128, "completed_at": "2026-12-05T06:00:00+00:00",
        "completion_evidence_reference": "legal-proof-a",
        "completion_evidence_fingerprint": "d" * 128,
    }
    event = SimpleNamespace(**event_data, to_dict=lambda: dict(event_data))
    seen = []

    class WorkRegistry:
        def __init__(self, collection):
            pass
        def get_by_id(self, tenant_id, work_item_id, *, session):
            seen.append(("work", tenant_id, work_item_id))
            if missing_work:
                raise target.LegalWorkItemRegistryNotFoundError("not found")
            return work

    class CompletionRegistry:
        def __init__(self, collection):
            pass
        def list_work_history(self, tenant_id, work_item_id, *, session):
            seen.append(("history", tenant_id, work_item_id))
            return tuple(event for _ in range(history_count))

    class Database:
        def get_collection(self, name):
            return name

    monkeypatch.setattr(target, "LegalWorkItemRegistry", WorkRegistry)
    monkeypatch.setattr(target, "LegalWorkCompletionEventRegistry", CompletionRegistry)
    monkeypatch.setattr(
        target, "_productive_work_projection_transaction",
        lambda callback: callback(object(), Database()),
    )
    return seen


def _read(context=None, work_id="legal-work-a"):
    return asyncio.run(target.get_legal_work_completion_evidence(
        work_id, context or _ctx()
    ))


def test_current_actor_gets_exact_immutable_event_with_own_tenant(monkeypatch):
    seen = _install(monkeypatch)
    response = _read()
    assert response["schema"] == "WILSY-LEGAL-COMPLETION-READBACK/V1"
    assert response["verified"] is True
    assert response["tenant_id"] == "tenant-a"
    assert response["principal_id"] == "actor-a"
    assert response["event"]["completion_event_id"] == "legal-event-a"
    assert seen == [
        ("work", "tenant-a", "legal-work-a"),
        ("history", "tenant-a", "legal-work-a"),
    ]


@pytest.mark.parametrize("kwargs,context,status", [
    ({"actor": "actor-b"}, None, 404),
    ({"history_count": 0}, None, 404),
    ({"history_count": 2}, None, 409),
    ({"mismatched_fingerprint": True}, None, 409),
    ({"missing_work": True}, None, 404),
    ({}, _ctx("tenant-b", "actor-a"), 404),
])
def test_foreign_or_divergent_completion_never_verifies(monkeypatch, kwargs, context, status):
    _install(monkeypatch, **kwargs)
    if context is not None and context.tenant_id != "tenant-a":
        # Never treat a foreign tenant's item as an own-tenant record.
        class DeniedRegistry:
            def __init__(self, collection):
                pass
            def get_by_id(self, tenant_id, work_item_id, *, session):
                raise target.LegalWorkItemRegistryNotFoundError("not found")
        monkeypatch.setattr(target, "LegalWorkItemRegistry", DeniedRegistry)
    with pytest.raises(HTTPException) as error:
        _read(context)
    assert error.value.status_code == status


def test_unbounded_or_noncanonical_work_identity_is_not_disclosed(monkeypatch):
    _install(monkeypatch)
    for work_id in ("../other", " bad", "a" * 161, ""):
        with pytest.raises(HTTPException) as error:
            _read(work_id=work_id)
        assert error.value.status_code == 422


# ARTIFACT: tests/unit/test_legal_completion_readback_api.py
# VERSION: v1.0.0-LEGAL-COMPLETION-READBACK-ACTOR-CERT
# AUTHORITY BOUNDARY: Read-only simulation; source permission still required in HTTP.
# TENANT POSTURE: Exact scope with foreign-actor and foreign-tenant denials.
# FAIL-CLOSED POSTURE: Missing, duplicate, altered and invalid records never verify.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
