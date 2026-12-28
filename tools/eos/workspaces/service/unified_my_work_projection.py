"""TITLE: WILSY OS Unified My Work Read Projection
VERSION: v1.29.0-SOURCE-OVERDUE-COUNTS
HISTORICAL CHANGELOG: v1.27.0-AUDITED-DEPARTMENT-WORKSPACE-PROJECTION validates exact tenant/project/department revision provenance and source-audited workspace designation without changing purpose or commands.
HISTORICAL CHANGELOG: v1.26.0-PROJECT-DEPARTMENT-PROJECTION carries validated active department metadata only from admitted Projects rows; separate from work purpose and command authority.
HISTORICAL CHANGELOG: v1.25.0-CUSTOMER-CASE-PERSONAL-WORK-PROJECTION admits only source-authorized, exact-tenant, current-owner Customer Success case work and revision into personal queue; no generalized CRM authority or case completion claim.
HISTORICAL CHANGELOG: v1.24.1-P0-DELEGATED-OWNER-PROVENANCE-GUARD required exact positive assignment revision on delegated module work.
HISTORICAL CHANGELOG: v1.24.0-P0-MODULE-CURRENT-ASSIGNEE-PROJECTION initializes Projects-only dependency projections to None for all other source rows; preserves the exact Projects source evidence denial and eliminates unbound optional values under Pyright.
HISTORICAL CHANGELOG: v1.17.0-P0-CRM-WORK-PRINCIPAL-CUSTODY rejects any CRM queue row whose source-owned principal differs from the authenticated My Work user, as a second independent boundary after source filtering; source IAM and CRM operations remain unchanged.
HISTORICAL CHANGELOG: v1.16.0-P0-HR-TENANT-AGREEMENT-CUSTODY enforces strict tenant preparation work ID, exact actor, source revision and pending status before My Work projects a task.
HISTORICAL CHANGELOG: v1.15.0-P0-MODULE-OWNER-CUSTODY rejects Operations/Intelligence
         work without exact independently projected creator and owner principal.
HISTORICAL CHANGELOG: v1.14.0-HR23-LEGAL-TEMPLATE-WORK-CUSTODY validates
         independent Legal source-owned template review key and reviewer identity.\nHISTORICAL CHANGELOG: v1.13.0-HR23-FINANCE-FUNDING-ACTION-CUSTODY validates exact reserve/release source keys, reviewer principal and revision without granting any completion authority.\nHISTORICAL CHANGELOG: v1.12.0-HR23-FINANCE-DOSSIER-WORK-CUSTODY validates immutable FEI Finance work identity, exact reviewer principal and revision before forwarding source-owned tasks to My Work.\nHISTORICAL CHANGELOG: v1.11.1-FOUNDER-AGREEMENT-EVIDENCE-ERROR-BOUNDARY classifies source audience evidence failures as structured projection denials before My Work responds; never leaks raw unhandled policy errors.\nHISTORICAL CHANGELOG: v1.11.0-FOUNDER-AGREEMENT-WORK-REVISION-CUSTODY validates exact FEI task identity, source principal and revision and forwards that revision to My Work without permitting completion authority.\nHISTORICAL CHANGELOG: v1.10.2-HR18-FINANCE-PRINCIPAL-REJECT-ON-SOURCE rejects Finance tasks with nonmatching source owner, revision or lifecycle before projection; no unauthorized task is rendered.
HISTORICAL CHANGELOG: v1.10.1-HR18-SOVEREIGN-CHANGELOG-CORRECTION repairs historical version attribution without changing HR Finance source revision semantics.
HISTORICAL CHANGELOG: v1.10.0-HR18-FINANCE-WORK-REVISION-CUSTODY forwards only exact HR Finance task revision and principal ownership from the authenticated source, without exposing compensation or granting decision authority.
HISTORICAL CHANGELOG: v1.5.0-HR03-EXACT-APPROVAL-DESTINATION carries only exact EOS-attested approval IDs through My Work for governed destination routing.
CHANGELOG: v1.29.0-SOURCE-OVERDUE-COUNTS adds exact per-source overdue totals to the existing admitted-source summary; absent sources remain absent and consumers do not derive counts from rows.
AUTHORITY: Wilsy OS Core Governance.
EPITOME: Deterministically compose independently admitted EOS source work while
         preserving source identity, tenant scope and visibility provenance.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/workspaces/service/unified_my_work_projection.py
COLLABORATION / OWNERSHIP: unified_my_work_router admits Legal, Operations,
                           Intelligence, CRM and HR through their own authorities.
CERTIFICATION / UPDATE DATE: 2026-12-15.
HISTORICAL CHANGELOG: v1.5.0-HR03-EXACT-APPROVAL-DESTINATION
         projects only source-attested Projects readiness and predecessor
         counts; no new command permission or cross-task visibility.
CHANGELOG: v1.3.2-SOURCE-TAXONOMY-SOVEREIGN-CHANGELOG
         restores the historical HR admission version and revalidates the
         sovereign source-backed audience contract without changing IAM.
CHANGELOG: v1.3.1-LEGACY-SOURCE-REVISION-COMPATIBILITY
         leaves preexisting source revision formats untouched when no audited
         audience evidence is provided. A claimed audience always requires
         current exact integer source revision and source-owned evidence.
CHANGELOG: v1.3.0-SOURCE-GOVERNED-WORK-AUDIENCE-PROJECTION
         exposes only independently source-attested current audience metadata,
         returns UNCLASSIFIED without evidence, and rejects foreign, stale or
         unsupported taxonomy claims. No regex/title/role classification.
CHANGELOG: v1.2.0-PROJECTS-AUTHORIZED-WORK-PROJECTION includes independently admitted
         exact-participant project tasks, preserving project/due-date source
         coordinates and blocked visibility without inventing due-at instants.
CHANGELOG: v1.2.0-PROJECTS-AUTHORIZED-WORK-PROJECTION accepts only the sanitized,
           independently admitted HR action envelope supplied by the existing
           headcount and hiring source owners. It never reads personnel
           collections or introduces HR command authority.
           v1.0.1-SOURCE-IDENTITY-TYPE-NARROWING makes the existing identity
           validation explicit so static analysis proves source-key types;
           adds the complete sovereign header, API contract and end seal.
           v1.0.0-UNIFIED-MY-WORK-PROJECTION established source-owned aggregation.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: In-memory projection only; no logging, storage,
                          secrets, network calls or cross-tenant lookup.
TENANT BOUNDARY: Every included envelope and explicit row tenant must match
                 the authenticated caller's tenant. No directory is enumerated.
AUTHORITY BOUNDARY: Only pre-admitted source payloads are consumed. This module
                    creates no visibility, assignment, command or IAM authority.
TRANSACTION / IDEMPOTENCY BOUNDARY: Source adapters own independent reads and
                    transactions. Sorting and deduplication are deterministic;
                    this module owns no persistence or durable command replay.
FINANCIAL AUTHORITY BOUNDARY: No financial execution or settlement authority;
                              Kennel EOS remains exclusive.
FAIL-CLOSED POSTURE: Malformed, foreign or divergent source evidence rejects.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping

from tools.eos.workspaces.service.work_audience_policy import evaluate_work_audience, WorkAudiencePolicyError

VERSION = "v1.29.0-SOURCE-OVERDUE-COUNTS"
SCHEMA = "WILSY-OS-UNIFIED-MY-WORK/V1"

_SOURCE_ORDER = ("LEGAL", "OPERATIONS", "INTELLIGENCE", "CRM", "CUSTOMER_SUCCESS", "HR", "PROJECTS")
_PRIORITY = {"CRITICAL": 0, "HIGH": 1, "NORMAL": 2, "LOW": 3}
_TERMINAL = frozenset({"COMPLETED", "CANCELLED"})


class UnifiedMyWorkProjectionError(ValueError):
    """Structured pure-projection rejection; grants no authority or mutation.

    The stable code identifies malformed, foreign or divergent source evidence
    without disclosing another tenant\'s existence or any persisted record.
    """

    def __init__(self, code: str) -> None:
        """Bind the stable source-validation code without logging source data."""
        self.code = code
        super().__init__(code)


def _instant(value: object, code: str) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError as error:
            raise UnifiedMyWorkProjectionError(code) from error
    else:
        raise UnifiedMyWorkProjectionError(code)
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise UnifiedMyWorkProjectionError(code)
    return parsed.astimezone(timezone.utc)


def _source_items(
    source: str,
    payload: Mapping[str, Any] | None,
    tenant_id: str,
) -> Iterable[tuple[str, Mapping[str, Any]]]:
    if payload is None:
        return ()
    if not isinstance(payload, Mapping) or payload.get("tenant_id") != tenant_id:
        raise UnifiedMyWorkProjectionError("SOURCE_TENANT_MISMATCH")
    if source in {"OPERATIONS", "INTELLIGENCE", "CRM", "CUSTOMER_SUCCESS", "HR", "PROJECTS"}:
        items = payload.get("items")
        if not isinstance(items, (list, tuple)):
            raise UnifiedMyWorkProjectionError("SOURCE_ITEMS_INVALID")
        return tuple((source, item) for item in items)
    if source == "LEGAL":
        # Legal's canonical read model separates assigned and supervised rows.
        # Both lists are already filtered by the Legal service's visibility rules.
        assigned = payload.get("assigned_work_items", ())
        supervised = payload.get("supervised_work_items", ())
        if not isinstance(assigned, (list, tuple)) or not isinstance(supervised, (list, tuple)):
            raise UnifiedMyWorkProjectionError("SOURCE_ITEMS_INVALID")
        return tuple(("LEGAL_ASSIGNED", item) for item in assigned) + tuple(
            ("LEGAL_SUPERVISED", item) for item in supervised
        )
    raise UnifiedMyWorkProjectionError("SOURCE_UNSUPPORTED")


def build_unified_my_work(
    *,
    tenant_id: str,
    principal_id: str,
    now: datetime,
    legal: Mapping[str, Any] | None = None,
    operations: Mapping[str, Any] | None = None,
    intelligence: Mapping[str, Any] | None = None,
    crm: Mapping[str, Any] | None = None,
    customer_success: Mapping[str, Any] | None = None,
    hr: Mapping[str, Any] | None = None,
    projects: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Compose authorized source projections without becoming an authority.

    A source may be omitted only when its caller intentionally did not request
    that source. An included source must identify the exact authenticated tenant.
    Work identity is namespaced by source so unrelated registries cannot collide.

    Collaboration: unified_my_work_router supplies current, independently
    authorized source payloads. Tenant/principal identities scope this read
    projection and do not establish membership or permissions. Source-owned
    transactions remain independent; no global atomic snapshot is implied.
    The function neither starts nor changes transactions, writes audit/outbox
    evidence, executes commands nor promises durable idempotency. It preserves
    source provenance, rejects invalid evidence with UnifiedMyWorkProjectionError,
    and returns only a presentation snapshot. Financial execution remains EOS.
    """
    if not isinstance(tenant_id, str) or not tenant_id.strip():
        raise UnifiedMyWorkProjectionError("TENANT_ID_INVALID")
    if not isinstance(principal_id, str) or not principal_id.strip():
        raise UnifiedMyWorkProjectionError("PRINCIPAL_ID_INVALID")
    instant = _instant(now, "AS_OF_INVALID")
    if instant is None:
        raise UnifiedMyWorkProjectionError("AS_OF_INVALID")

    payloads = {
        "LEGAL": legal,
        "OPERATIONS": operations,
        "INTELLIGENCE": intelligence,
        "CRM": crm,
        "CUSTOMER_SUCCESS": customer_success,
        "HR": hr,
        "PROJECTS": projects,
    }
    merged: dict[tuple[str, str], dict[str, Any]] = {}
    visibility: dict[tuple[str, str], set[str]] = {}

    for source in _SOURCE_ORDER:
        payload = payloads[source]
        if payload is None:
            continue
        for provenance, raw in _source_items(source, payload, tenant_id):
            if not isinstance(raw, Mapping):
                raise UnifiedMyWorkProjectionError("SOURCE_ITEM_INVALID")
            # Payload-level tenant binding is necessary but not sufficient:
            # reject any row that carries a conflicting tenant coordinate.
            # Rows without tenant_id remain valid only because the source
            # adapter is responsible for exact-tenant filtering before return.
            if "tenant_id" in raw and raw.get("tenant_id") != tenant_id:
                raise UnifiedMyWorkProjectionError("SOURCE_ITEM_TENANT_MISMATCH")
            item_id = raw.get("work_item_id")
            title = raw.get("title")
            status = raw.get("status")
            priority = raw.get("priority", "NORMAL")
            if (
                not isinstance(item_id, str) or not item_id.strip()
                or not isinstance(title, str) or not title.strip()
                or not isinstance(status, str) or not status.strip()
                or not isinstance(priority, str) or not priority.strip()
            ):
                raise UnifiedMyWorkProjectionError("SOURCE_ITEM_IDENTITY_INVALID")
            if source == "HR" and raw.get("kind") in {
                "HR_FINANCE_BUDGET_DECISION", "HR_FINANCE_OFFER_REVIEW",
            } and (
                raw.get("owner_principal_id") != principal_id
                or type(raw.get("revision")) is not int
                or raw["revision"] < 1
                or raw.get("status") != "PENDING_ACTION"
                or not isinstance(item_id, str)
                or not item_id.startswith(
                    "FINANCE:BUDGET:" if raw.get("kind") == "HR_FINANCE_BUDGET_DECISION"
                    else "FINANCE:OFFER:"
                )
            ):
                raise UnifiedMyWorkProjectionError("HR_FINANCE_SOURCE_IDENTITY_INVALID")
            if source == "CUSTOMER_SUCCESS" and (
                raw.get("owner_principal_id") != principal_id
                or raw.get("tenant_id") != tenant_id
                or not re.fullmatch(r"csc-[0-9a-f]{48}", item_id)
                or type(raw.get("revision")) is not int or raw["revision"] < 1
                or raw.get("kind") != "CUSTOMER_SUCCESS_CASE"
                or status not in {"OPEN", "IN_PROGRESS", "WAITING_CUSTOMER"}
            ):
                raise UnifiedMyWorkProjectionError("CUSTOMER_CASE_SOURCE_IDENTITY_INVALID")
            if source == "CRM" and raw.get("owner_principal_id") != principal_id:
                raise UnifiedMyWorkProjectionError("MY_WORK_CRM_PRINCIPAL_OWNERSHIP_REQUIRED")
            if source in {"OPERATIONS", "INTELLIGENCE"} and (
                raw.get("owner_principal_id") != principal_id
                or not isinstance(raw.get("created_by_principal_id"), str)
                or not raw["created_by_principal_id"].strip()
                or type(raw.get("assignment_revision", 0)) is not int
                or raw.get("assignment_revision", 0) < 0
                or (
                    raw["created_by_principal_id"] != principal_id
                    and raw.get("assignment_revision", 0) == 0
                )
            ):
                raise UnifiedMyWorkProjectionError(
                    "MY_WORK_MODULE_PRINCIPAL_OWNERSHIP_REQUIRED"
                )
            if source == "HR" and raw.get("kind") == "HR_FOUNDER_AGREEMENT_EXECUTION" and (
                raw.get("owner_principal_id") != principal_id
                or type(raw.get("revision")) is not int
                or raw["revision"] < 1
                or raw.get("status") != "PENDING_ACTION"
                or not re.fullmatch(
                    r"FOUNDER_AGREEMENT:FEI-[A-F0-9]{32}:EXECUTE", item_id
                )
            ):
                raise UnifiedMyWorkProjectionError("HR_FOUNDER_AGREEMENT_SOURCE_IDENTITY_INVALID")
            if source == "HR" and raw.get("kind") == "HR_FOUNDER_AGREEMENT_FINANCE_REVIEW" and (
                raw.get("owner_principal_id") != principal_id
                or type(raw.get("revision")) is not int or raw["revision"] < 1
                or raw.get("status") != "PENDING_ACTION"
                or not re.fullmatch(
                    r"FOUNDER_AGREEMENT_FINANCE:FAG-[A-F0-9]{32}:REVIEW", item_id
                )
            ):
                raise UnifiedMyWorkProjectionError("HR23_FINANCE_WORK_IDENTITY_INVALID")
            if source == "HR" and raw.get("kind") in (
                "HR_FOUNDER_AGREEMENT_FUNDING_RESERVE",
                "HR_FOUNDER_AGREEMENT_FUNDING_RELEASE",
            ) and (
                raw.get("owner_principal_id") != principal_id
                or type(raw.get("revision")) is not int or raw["revision"] < 1
                or raw.get("status") != "PENDING_ACTION"
                or not re.fullmatch(
                    r"FOUNDER_AGREEMENT_FUNDING:FAG-[A-F0-9]{32}:"
                    + ("RESERVE" if raw["kind"].endswith("RESERVE") else "RELEASE"),
                    item_id,
                )
            ):
                raise UnifiedMyWorkProjectionError("HR23_FUNDING_WORK_IDENTITY_INVALID")
            if source == "HR" and raw.get("kind") == "HR_EMPLOYMENT_LEGAL_TEMPLATE_REVIEW" and (
                raw.get("owner_principal_id") != principal_id
                or type(raw.get("revision")) is not int or raw["revision"] < 1
                or raw.get("status") != "PENDING_ACTION"
                or not re.fullmatch(
                    r"LEGAL_TEMPLATE:ELT-[A-F0-9]{32}:REVIEW", item_id
                )
            ):
                raise UnifiedMyWorkProjectionError("HR23_LEGAL_WORK_IDENTITY_INVALID")
            if source == "HR" and raw.get("kind") == "HR_TENANT_AGREEMENT_PREPARE" and (
                raw.get("owner_principal_id") != principal_id
                or type(raw.get("revision")) is not int or raw["revision"] < 1
                or raw.get("status") != "PENDING_ACTION"
                or not re.fullmatch(
                    r"AGREEMENT_PREPARE:[A-Za-z0-9][A-Za-z0-9._:-]{3,179}",item_id)
            ):
                raise UnifiedMyWorkProjectionError("HR_TENANT_AGREEMENT_SOURCE_INVALID")
            if source == "HR" and raw.get("kind") == "HR_CANDIDATE_ENROLLMENT" and (
                raw.get("owner_principal_id") != principal_id or type(raw.get("revision")) is not int
                or raw["revision"] < 1 or not item_id.startswith(("CANDIDATE_ENROLLMENT:PROPOSAL:",
                    "CANDIDATE_ENROLLMENT:REVIEW:", "CANDIDATE_ENROLLMENT:PROVISION:"))
            ):
                raise UnifiedMyWorkProjectionError("HR_CANDIDATE_ENROLLMENT_SOURCE_INVALID")
            if source == "HR" and raw.get("kind") == "APPROVAL" and (
                not isinstance(raw.get("approval_request_id"), str)
                or not re.fullmatch(r"apw_[0-9a-f]{40}", raw["approval_request_id"])
                or item_id != "approval:" + raw["approval_request_id"]
                or raw.get("owner_principal_id") != principal_id
                or status != "OPEN"
            ):
                raise UnifiedMyWorkProjectionError("HR_APPROVAL_SOURCE_IDENTITY_INVALID")
            if source == "PROJECTS" and (
                not isinstance(raw.get("project_id"), str)
                or not raw["project_id"].startswith("prj-")
                or not isinstance(raw.get("owner_principal_id"), str)
                or raw["owner_principal_id"] != principal_id
                or status not in {"OPEN", "IN_PROGRESS", "BLOCKED"}
                or (
                    raw.get("due_date") is not None and (
                        not isinstance(raw["due_date"], str)
                        or len(raw["due_date"]) != 10
                    )
                )
            ):
                raise UnifiedMyWorkProjectionError("PROJECTS_SOURCE_ITEM_INVALID")
            department = raw.get("project_department")
            if department is not None and (
                source != "PROJECTS" or not isinstance(department, Mapping)
                or set(department) != {"department_id", "name", "revision", "status"}
                or not isinstance(department.get("department_id"), str)
                or not re.fullmatch(r"dept-[0-9a-f]{32}", department["department_id"])
                or not isinstance(department.get("name"), str)
                or not 2 <= len(department["name"]) <= 100
                or department["name"] != department["name"].strip()
                or type(department.get("revision")) is not int or department["revision"] < 1
                or department.get("status") != "ACTIVE"
            ):
                raise UnifiedMyWorkProjectionError("PROJECT_DEPARTMENT_EVIDENCE_INVALID")
            department_evidence = raw.get("project_department_evidence")
            if department_evidence is not None and (
                source != "PROJECTS" or department is None
                or not isinstance(department_evidence, Mapping)
                or set(department_evidence) != {"tenant_id", "project_id", "project_revision", "department_id", "department_revision", "workspace", "evidence_ref"}
                or department_evidence.get("tenant_id") != tenant_id
                or department_evidence.get("project_id") != raw.get("project_id")
                or type(department_evidence.get("project_revision")) is not int
                or department_evidence["project_revision"] < 1
                or department_evidence.get("department_id") != department["department_id"]
                or department_evidence.get("department_revision") != department["revision"]
                or type(department_evidence.get("department_revision")) is not int
                or department_evidence.get("workspace") not in {"ENGINEERING", "UNCLASSIFIED"}
                or (department_evidence.get("workspace") == "ENGINEERING" and (
                    not isinstance(department_evidence.get("evidence_ref"), str)
                    or not re.fullmatch(r"[0-9a-f]{128}", department_evidence["evidence_ref"])))
                or (department_evidence.get("workspace") == "UNCLASSIFIED" and department_evidence.get("evidence_ref") is not None)
            ):
                raise UnifiedMyWorkProjectionError("PROJECT_DEPARTMENT_PROVENANCE_INVALID")
            total = None
            remaining = None
            readiness = None
            if source == "PROJECTS":
                total = raw.get("dependency_total")
                remaining = raw.get("dependency_remaining")
                readiness = raw.get("dependency_readiness")
                if (type(total) is not int or not 0 <= total <= 25
                    or type(remaining) is not int or not 0 <= remaining <= total
                    or readiness != ("WAITING" if remaining else "READY")):
                    raise UnifiedMyWorkProjectionError("PROJECTS_DEPENDENCY_EVIDENCE_INVALID")
            if status in _TERMINAL:
                continue
            if priority not in _PRIORITY:
                raise UnifiedMyWorkProjectionError("SOURCE_PRIORITY_INVALID")
            due_at = _instant(raw.get("due_at"), "SOURCE_DUE_AT_INVALID")
            try:
                classification = evaluate_work_audience(
                    tenant_id=tenant_id, source=source, record_id=item_id,
                    source_revision=(raw.get("revision")
                                     if raw.get("audience_evidence") is not None else None),
                    evidence=raw.get("audience_evidence"),
                )
            except WorkAudiencePolicyError as error:
                raise UnifiedMyWorkProjectionError(error.code) from error
            key = (source, item_id)
            candidate = {
                "source": source,
                "work_item_id": item_id,
                "source_key": f"{source}:{item_id}",
                "audience": classification.audience.value,
                "audience_evidence_ref": classification.source_evidence_ref,
                "audience_source_revision": classification.source_revision,
                "critical_gate": classification.critical_gate,
                "title": title,
                "description": raw.get("description", ""),
                "status": status,
                "priority": priority,
                "kind": raw.get("kind", "TASK"),
                "revision": raw.get("revision") if (
                    (source == "CUSTOMER_SUCCESS" or source == "HR" and raw.get("kind") in {
                        "HR_FINANCE_BUDGET_DECISION", "HR_FINANCE_OFFER_REVIEW",
                        "HR_FOUNDER_AGREEMENT_EXECUTION",
                        "HR_FOUNDER_AGREEMENT_FINANCE_REVIEW",
                        "HR_FOUNDER_AGREEMENT_FUNDING_RESERVE",
                        "HR_FOUNDER_AGREEMENT_FUNDING_RELEASE",
                        "HR_EMPLOYMENT_LEGAL_TEMPLATE_REVIEW",
                        "HR_TENANT_AGREEMENT_PREPARE", "HR_CANDIDATE_ENROLLMENT",
                    }) and type(raw.get("revision")) is int
                    and raw["revision"] >= 1
                    and raw.get("owner_principal_id") == principal_id
                ) else None,
                "due_at": due_at.isoformat() if due_at else None,
                "owner_principal_id": raw.get("owner_principal_id"),
                "created_by_principal_id": raw.get("created_by_principal_id"),
                "updated_at": raw.get("updated_at"),
                "is_overdue": due_at is not None and due_at < instant,
                "action_authority": "SOURCE_SERVICE_ONLY",
                "completion_route": None,
                "approval_authority": None,
                "approval_request_id": raw.get("approval_request_id")
                    if source == "HR" and raw.get("kind") == "APPROVAL" else None,
                "project_id": raw.get("project_id") if source == "PROJECTS" else None,
                "project_department": dict(department) if department is not None else None,
                "project_department_evidence": dict(department_evidence) if department_evidence is not None else None,
                "due_date": raw.get("due_date") if source == "PROJECTS" else None,
                "dependency_readiness": readiness if source == "PROJECTS" else None,
                "dependency_total": total if source == "PROJECTS" else None,
                "dependency_remaining": remaining if source == "PROJECTS" else None,
            }
            previous = merged.get(key)
            if previous is not None:
                # Divergent copies from the same source are not silently merged.
                comparable = ("title", "status", "priority", "due_at",
                              "audience", "audience_evidence_ref",
                              "audience_source_revision", "critical_gate",
                              "dependency_readiness", "dependency_total",
                              "dependency_remaining", "project_department", "project_department_evidence")
                if any(previous[field] != candidate[field] for field in comparable):
                    raise UnifiedMyWorkProjectionError("SOURCE_ITEM_DIVERGENCE")
            else:
                merged[key] = candidate
            visibility.setdefault(key, set()).add(provenance)

    rows = []
    for key, item in merged.items():
        item["visibility_provenance"] = sorted(visibility[key])
        rows.append(item)

    def ordering(item: Mapping[str, Any]) -> tuple[Any, ...]:
        due = _instant(item["due_at"], "SOURCE_DUE_AT_INVALID")
        return (
            0 if item["is_overdue"] else 1,
            _PRIORITY[item["priority"]],
            due or datetime.max.replace(tzinfo=timezone.utc),
            _SOURCE_ORDER.index(item["source"]),
            item["work_item_id"],
        )

    rows.sort(key=ordering)
    overdue_count = sum(1 for item in rows if item["is_overdue"])
    return {
        "schema": SCHEMA,
        "version": VERSION,
        "tenant_id": tenant_id,
        "principal_id": principal_id,
        "as_of": instant.isoformat(),
        "items": rows,
        "summary": {
            "active_count": len(rows),
            "overdue_count": overdue_count,
            # Do not emit zero-count entries for sources that were not
            # admitted; an omitted source is not equivalent to an empty queue.
            "source_counts": {
                source: sum(1 for item in rows if item["source"] == source)
                for source in _SOURCE_ORDER
                if payloads[source] is not None
            },
            "source_overdue_counts": {
                source: sum(
                    1 for item in rows
                    if item["source"] == source and item["is_overdue"]
                )
                for source in _SOURCE_ORDER
                if payloads[source] is not None
            },
        },
        "authority": {
            "permits_assignment": False,
            "permits_completion": False,
            "permits_approval": False,
            "permits_confidential_matter_access": False,
            "commands_owned_by": "SOURCE_SERVICES",
        },
    }


__all__ = ["SCHEMA", "VERSION", "UnifiedMyWorkProjectionError", "build_unified_my_work"]

# ARTIFACT: unified_my_work_projection.py
# VERSION: v1.29.0-SOURCE-OVERDUE-COUNTS
# AUTHORITY BOUNDARY: Read projection of independently admitted source work only.
# TENANT POSTURE: Exact envelope and explicit item tenant binding; no cross-tenant lookup.
# FAIL-CLOSED POSTURE: Malformed, foreign and divergent source evidence rejects.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
