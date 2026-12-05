"""TITLE: WILSY OS Sales Lead-to-Work Emission Service
VERSION: v1.4.1-P0-EMITTER-SEAL-ALIGNMENT
AUTHORITY: Canonical exact-tenant CRM Lead and CRM source-owned EOS work.
EPITOME: Materialize a real lead's next seller action in existing CRM My Work,
         with atomic domain-event lineage and durable idempotent readback.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/crm/service/sales_lead_follow_up_emitter.py
COLLABORATION / OWNERSHIP: CRM LeadRegistry and OwnerCommercialWorkspaceService.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.4.1-P0-EMITTER-SEAL-ALIGNMENT aligns the final artifact seal and runtime VERSION with the source-owned immutable tenant/lead replay coordinate.
HISTORICAL CHANGELOG: v1.4.0-P0-IMMUTABLE-LEAD-EVENT-COORDINATE prevents source-event field tampering from evading exact lead replay detection; adds a tenant/lead unique index and preserves source-event verification.
HISTORICAL CHANGELOG: v1.3.1-P0-BSON-UTC-REPLAY-CURRENTNESS normalizes persisted Mongo UTC instants before verifying source event provenance.
HISTORICAL CHANGELOG: v1.3.0-P0-LEAD-EMISSION-REPLAY-PROVENANCE-GUARD refuses altered source-event schema, verification flag, timestamp and recorded creation status on replay.
HISTORICAL CHANGELOG: v1.2.0-P0-INDEPENDENT-SALES-COMPLETION-EVENT-CUSTODY requires exact immutable CRM COMPLETE event actor, time, before/after snapshot and SHA3-512 command fingerprint before reporting Sales task completion.
HISTORICAL CHANGELOG: v1.1.0-P0-LEAD-TO-WORK-INDEPENDENT-READBACK provides independent source Lead event → personal work → completion-state readback without creating tasks on GET.
HISTORICAL CHANGELOG: v1.0.0-P0-SOURCE-OWNED-SALES-LEAD-FOLLOW-UP adds verified CRM
           Lead-created-to-follow-up emission; no extra task registry created.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Opaque IDs, no contact PII in emitted work/audit.
TENANT BOUNDARY: One exact tenant, principal and source lead per transaction.
AUTHORITY BOUNDARY: Caller requires independent CRM CREATE IAM/entitlement;
                    the lead owner must equal authenticated principal.
TRANSACTION BOUNDARY: Reuse caller-owned snapshot Mongo session; one atomic
                      CRM work write and source-emission audit record.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json
from typing import Any, Final, Mapping

from tools.eos.crm.domain.owner_commercial_work_item import (
    OwnerWorkKind, OwnerWorkPriority,
)
from tools.eos.crm.domain.crm_lead import CrmLeadStatus, CrmLeadPriority
from tools.eos.crm.persistence.crm_lead_registry import (
    CrmLeadRegistry, CrmLeadRegistryNotFoundError,
)
from tools.eos.crm.service.owner_commercial_workspace_service import (
    OwnerCommercialWorkspaceService,
)

VERSION: Final[str] = "v1.4.1-P0-EMITTER-SEAL-ALIGNMENT"
COLLECTION: Final[str] = "crm_sales_lead_work_emissions"
SCHEMA: Final[str] = "WILSY-SALES-LEAD-WORK-EMISSION/V1"
SOURCE_EVENT: Final[str] = "CRM_LEAD_CREATED"
WORK_TYPE: Final[str] = "SALES_LEAD_FOLLOW_UP"


class SalesLeadWorkEmissionDenied(ValueError):
    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def ensure_sales_lead_emission_indexes(collection: Any) -> None:
    """Unique business-event coordinate avoids two tasks for one lead event."""
    collection.create_index(
        [("tenant_id", 1), ("source_event", 1), ("lead_id", 1)],
        unique=True, name="sales_lead_event_single_emission",
    )
    collection.create_index(
        [("tenant_id", 1), ("lead_id", 1)], unique=True,
        name="sales_lead_single_created_event",
    )
    collection.create_index(
        [("tenant_id", 1), ("work_item_id", 1)], unique=True,
        name="sales_lead_work_readback",
    )


def read_sales_lead_follow_up(
    *, tenant_id: str, actor_principal_id: str, lead_id: str,
    lead_registry: CrmLeadRegistry,
    work_service: OwnerCommercialWorkspaceService,
    emissions: Any, session: Any,
    completion_events: Any | None = None,
) -> dict[str, Any]:
    """Independent source readback without creating work on read.

    A Lead may change stage after emission. This read preserves the
    historical source link while refusing a mismatched current task owner.
    A reassigned task belongs to its actual assignee, never to its creator.
    """
    if (
        not all(
            isinstance(value, str) and value and value == value.strip()
            for value in (tenant_id, actor_principal_id, lead_id)
        ) or session is None
    ):
        raise SalesLeadWorkEmissionDenied("SALES_LEAD_EMISSION_SCOPE_INVALID")
    lead = lead_registry.get(
        tenant_id=tenant_id, lead_id=lead_id, session=session,
    )
    if lead.tenant_id != tenant_id or lead.lead_id != lead_id:
        raise SalesLeadWorkEmissionDenied("SALES_LEAD_SOURCE_MISMATCH")
    row = emissions.find_one({
        "tenant_id": tenant_id, "lead_id": lead_id,
        "source_event": SOURCE_EVENT,
    }, session=session)
    if row is None:
        raise SalesLeadWorkEmissionDenied("SALES_LEAD_EMISSION_NOT_FOUND")
    key = sha3_512((
        tenant_id + "\x00" + SOURCE_EVENT + "\x00" + lead_id
    ).encode("utf-8")).hexdigest()
    if (
        row.get("schema") != SCHEMA
        or row.get("source_verified") is not True
        or row.get("work_type") != WORK_TYPE
        or row.get("source_event_key") != key
        or row.get("owner_principal_id") != lead.owner_id
        or not isinstance(row.get("work_item_id"), str)
    ):
        raise SalesLeadWorkEmissionDenied("SALES_LEAD_EMISSION_CORRUPT")
    item = work_service.read_work_item(
        tenant_id=tenant_id, work_item_id=row["work_item_id"],
        session=session,
    )
    # The GET is scoped to the authenticated *current* task owner.
    # A former lead owner cannot read another worker's reassigned task.
    if item.owner_principal_id != actor_principal_id:
        raise SalesLeadWorkEmissionDenied("SALES_LEAD_WORK_NOT_OWNED")
    if item.source_type != "CRM_LEAD" or item.source_id != lead_id:
        raise SalesLeadWorkEmissionDenied("SALES_LEAD_WORK_SOURCE_DIVERGED")
    audit_fingerprint = None
    audit_verified = False
    if item.status.value == "COMPLETED":
        if completion_events is None:
            raise SalesLeadWorkEmissionDenied("SALES_COMPLETION_AUDIT_UNAVAILABLE")
        audit = completion_events.find_one({
            "tenant_id": tenant_id, "work_item_id": item.work_item_id,
            "idempotency_key": "completion:" + item.work_item_id,
        }, session=session)
        note = item.completion_note
        if (
            not isinstance(audit, Mapping)
            or not isinstance(note, str) or not note.strip()
            or item.completed_at is None
            or audit.get("operation") != "COMPLETE"
            or audit.get("actor_principal_id") != actor_principal_id
            or audit.get("recorded_at") != item.completed_at.isoformat()
            or audit.get("after") != item.to_dict()
            or not isinstance(audit.get("before"), Mapping)
            or audit["before"].get("status") not in (
                "OPEN", "IN_PROGRESS", "BLOCKED",
            )
            or audit["before"].get("owner_principal_id") != actor_principal_id
            or audit["before"].get("tenant_id") != tenant_id
            or audit["before"].get("work_item_id") != item.work_item_id
        ):
            raise SalesLeadWorkEmissionDenied("SALES_COMPLETION_AUDIT_INVALID")
        command = {
            "operation": "COMPLETE", "tenant_id": tenant_id,
            "work_item_id": item.work_item_id,
            "actor_principal_id": actor_principal_id,
            "completion_note": note,
        }
        expected = sha3_512(json.dumps(
            command, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")).hexdigest()
        if audit.get("fingerprint") != expected:
            raise SalesLeadWorkEmissionDenied("SALES_COMPLETION_AUDIT_DRIFT")
        audit_fingerprint = expected
        audit_verified = True
    return {
        "schema": SCHEMA, "tenant_id": tenant_id, "lead_id": lead_id,
        "source_event": SOURCE_EVENT, "source_event_key": key,
        "work_type": WORK_TYPE, "owner_principal_id": item.owner_principal_id,
        "work_item_id": item.work_item_id, "work_status": item.status.value,
        "source_verified": True,
        "completed_at": item.completed_at,
        "completion_note_present": bool(item.completion_note),
        "completion_audit_verified": audit_verified,
        "completion_audit_fingerprint": audit_fingerprint,
    }


def emit_sales_lead_follow_up(
    *, tenant_id: str, actor_principal_id: str, lead_id: str,
    lead_registry: CrmLeadRegistry,
    work_service: OwnerCommercialWorkspaceService,
    emissions: Any, session: Any, observed_at: datetime,
) -> dict[str, Any]:
    """Materialize existing lead domain event; never invent a lead.

    External HTTP dependency independently authenticates CRM CREATE IAM.
    The source owner must also be the principal executing this command.
    This function never sends an email, scores, discounts or converts a lead.
    """
    if any(
        not isinstance(value, str) or not value
        or value != value.strip()
        for value in (tenant_id, actor_principal_id, lead_id)
    ) or session is None or not isinstance(observed_at, datetime) or (
        observed_at.tzinfo is None or observed_at.utcoffset() is None
    ):
        raise SalesLeadWorkEmissionDenied("SALES_LEAD_EMISSION_SCOPE_INVALID")

    lead = lead_registry.get(
        tenant_id=tenant_id, lead_id=lead_id, session=session,
    )
    if lead.tenant_id != tenant_id or lead.lead_id != lead_id:
        raise SalesLeadWorkEmissionDenied("SALES_LEAD_SOURCE_MISMATCH")
    if lead.owner_id != actor_principal_id:
        raise SalesLeadWorkEmissionDenied("SALES_LEAD_NOT_CURRENT_OWNER")
    if lead.status not in (CrmLeadStatus.NEW, CrmLeadStatus.PROSPECTING):
        raise SalesLeadWorkEmissionDenied("SALES_LEAD_FOLLOW_UP_NOT_ACTIONABLE")
    if lead.due_at is None or lead.due_at.tzinfo is None:
        raise SalesLeadWorkEmissionDenied("SALES_LEAD_DUE_DATE_REQUIRED")
    event_coordinate = (
        tenant_id + "\x00" + SOURCE_EVENT + "\x00" + lead.lead_id
    )
    event_key = sha3_512(event_coordinate.encode("utf-8")).hexdigest()
    # Find by the immutable tenant+lead coordinate rather than the source
    # event field, which could be tampered with to evade replay detection.
    previous = emissions.find_one({
        "tenant_id": tenant_id, "lead_id": lead_id,
    }, session=session)
    if previous is not None:
        # BSON datetime hydration may return UTC-naive values depending on
        # Mongo client tz_aware options; normalize only this persisted instant.
        source_instant = previous.get("source_occurred_at")
        if isinstance(source_instant, datetime):
            if source_instant.tzinfo is None:
                source_instant = source_instant.replace(tzinfo=timezone.utc)
            source_instant = source_instant.astimezone(timezone.utc)
        if (
            previous.get("schema") != SCHEMA
            or previous.get("source_verified") is not True
            or previous.get("source_event") != SOURCE_EVENT
            or previous.get("source_event_key") != event_key
            or source_instant != lead.created_at
            or previous.get("source_status") not in ("NEW", "PROSPECTING")
            or previous.get("owner_principal_id") != actor_principal_id
            or previous.get("work_type") != WORK_TYPE
            or not isinstance(previous.get("work_item_id"), str)
        ):
            raise SalesLeadWorkEmissionDenied("SALES_LEAD_EMISSION_CONFLICT")
        item = work_service.read_work_item(
            tenant_id=tenant_id, work_item_id=previous["work_item_id"],
            session=session,
        )
        if item.owner_principal_id != actor_principal_id or (
            item.source_type != "CRM_LEAD"
            or item.source_id != lead_id
        ):
            raise SalesLeadWorkEmissionDenied("SALES_LEAD_WORK_SOURCE_DIVERGED")
        return {
            "schema": SCHEMA, "tenant_id": tenant_id, "lead_id": lead_id,
            "source_event": SOURCE_EVENT, "source_event_key": event_key,
            "work_type": WORK_TYPE, "owner_principal_id": actor_principal_id,
            "work_item_id": item.work_item_id,
            "work_status": item.status.value,
            "source_verified": True, "replayed": True,
        }
    priority = (
        OwnerWorkPriority.CRITICAL if lead.priority is CrmLeadPriority.URGENT
        else OwnerWorkPriority.HIGH if lead.priority is CrmLeadPriority.HIGH
        else OwnerWorkPriority.NORMAL
    )
    item = work_service.create(
        tenant_id=tenant_id, principal_id=actor_principal_id,
        title="Follow up on assigned Sales lead",
        description="Record the next customer action and its outcome.",
        kind=OwnerWorkKind.FOLLOW_UP, priority=priority,
        due_at=lead.due_at, source_type="CRM_LEAD", source_id=lead_id,
        idempotency_key="sales-lead-created-" + event_key,
        now=observed_at, session=session,
    )
    emissions.insert_one({
        "schema": SCHEMA, "tenant_id": tenant_id, "lead_id": lead_id,
        "source_event": SOURCE_EVENT, "source_event_key": event_key,
        "work_type": WORK_TYPE, "work_item_id": item.work_item_id,
        "owner_principal_id": actor_principal_id,
        "source_occurred_at": lead.created_at,
        "emitted_at": observed_at.astimezone(timezone.utc),
        "source_status": lead.status.value,
        "source_work_status": item.status.value,
        "source_verified": True,
    }, session=session)
    return {
        "schema": SCHEMA, "tenant_id": tenant_id, "lead_id": lead_id,
        "source_event": SOURCE_EVENT, "source_event_key": event_key,
        "work_type": WORK_TYPE, "owner_principal_id": actor_principal_id,
        "work_item_id": item.work_item_id,
        "work_status": item.status.value,
        "source_verified": True, "replayed": False,
    }


__all__ = [
    "VERSION", "COLLECTION", "SCHEMA", "SOURCE_EVENT", "WORK_TYPE",
    "SalesLeadWorkEmissionDenied", "ensure_sales_lead_emission_indexes",
    "emit_sales_lead_follow_up",
    "read_sales_lead_follow_up",
]
# ARTIFACT: tools/eos/crm/service/sales_lead_follow_up_emitter.py
# VERSION: v1.4.1-P0-EMITTER-SEAL-ALIGNMENT
# AUTHORITY BOUNDARY: Exact CRM lead and admitted owner; no autonomous sending.
# TENANT POSTURE: Strict tenant+owner+lead domain event.
# FAIL-CLOSED POSTURE: Missing due date/lead/owner/source refuses emission.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
