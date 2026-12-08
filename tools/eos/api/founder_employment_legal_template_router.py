"""TITLE: WILSY OS HR23 Independently Governed Employment Legal Templates
VERSION: v1.2.0-HR23-LEGAL-TEMPLATE-MY-WORK-SOURCE
AUTHORITY: Existing tenant Legal Operations instruction-write IAM only.
EPITOME: Govern employment template drafting and independent legal approval
without fabricating statutory compliance, document signatures or employees.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/founder_employment_legal_template_router.py
COLLABORATION / OWNERSHIP: HR23 agreement dossier; legal instruction authority;
future document generator and institutional signer evidence.
CERTIFICATION / UPDATE DATE: 2026-12-03
CHANGELOG: v1.2.0-HR23-LEGAL-TEMPLATE-MY-WORK-SOURCE projects exact revisioned legal template review work into separately IAM-admitted My Work while preserving independent maker-checker restrictions.\nHISTORICAL CHANGELOG: v1.1.0-HR23-LEGAL-TEMPLATE-REVIEW-QUEUE exposes protected current-source Legal review queue and exact-content readback for independent authorized counsel.\nHISTORICAL CHANGELOG: v1.0.0-HR23-EMPLOYMENT-LEGAL-TEMPLATE-QUORUM introduces one
BCEA-written-particulars template candidate, source-bound token schema,
independent lawyer maker-checker approval and immutable content custody.
COMPLIANCE: AGENTS.md; POPIA section 19; BCEA section 29; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: Templates are generic; no employee PII, salary
figures, signature, email, or protected contract bytes are stored.
TENANT BOUNDARY: Exact WILSY tenant; no caller-supplied role or tenant grants.
AUTHORITY BOUNDARY: Authorized independent Legal approval only; approval does
not constitute a signed individual agreement or workforce admission.
FINANCIAL AUTHORITY BOUNDARY: No compensation or payment execution.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json
import re
from uuid import uuid4

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern
from pymongo.errors import DuplicateKeyError

from tools.eos.api.tenant_authorization_http import (
    RequireTenantAuthorization, TenantAuthorizationContext,
)
from tools.eos.api import founder_appointment_link_router as founder_source
from tools.eos.api.headcount_requisition_router import _require_canonical_founder_designation
from tools.eos.kernel.db import get_client, get_database

VERSION = "v1.2.0-HR23-LEGAL-TEMPLATE-MY-WORK-SOURCE"
TENANT = founder_source.TENANT
TEMPLATES = "hr23_employment_legal_template_authority"
EVENTS = "hr23_employment_legal_template_events"
_KEY = "SA_BCEA_SENIOR_ARCHITECT"
_ID = re.compile(r"ELT-[A-F0-9]{32}")
_TOKENS = frozenset({
    "EMPLOYER_LEGAL_NAME", "EMPLOYER_ADDRESS", "EMPLOYEE_LEGAL_NAME",
    "POSITION_TITLE", "ROLE_DESCRIPTION", "START_DATE", "WORKPLACE",
    "ORDINARY_HOURS", "WORK_DAYS", "GROSS_MONTHLY_ZAR", "PAY_FREQUENCY",
    "OVERTIME_POLICY", "LEAVE_POLICY", "NOTICE_POLICY", "DEDUCTIONS_POLICY",
    "BARGAINING_COUNCIL", "OTHER_DOCUMENTS", "EMPLOYER_SIGNATORY",
    "EMPLOYEE_SIGNATURE",
})
_TOKEN = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
_LEGAL = RequireTenantAuthorization(
    "legal_operations:instruction:write", "legal_instruction_write",
)
router = APIRouter(prefix="/api/hr/employment-legal-templates",
                   tags=["Employment legal template authority"])


class LegalTemplateDraft(BaseModel):
    """A legal-review proposal; not an approved or signed agreement."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    template_key: str = Field(pattern=r"^SA_BCEA_SENIOR_ARCHITECT$")
    body_markdown: str = Field(min_length=600, max_length=25000)
    reason: str = Field(min_length=30, max_length=2000)


class LegalTemplateApproval(BaseModel):
    """Independent reviewer decision against the source revision/digest."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    expected_revision: int = Field(strict=True, ge=1)
    expected_content_sha3_512: str = Field(pattern=r"^[a-f0-9]{128}$")
    approved: bool
    reason: str = Field(min_length=30, max_length=2000)


def _identity(context):
    """Admit only the actual Legal Attorney/Partner authorized by EOS IAM."""
    if (context.tenant_id != TENANT
            or context.decision.business_role not in (
                "tenant_legal_attorney", "tenant_legal_partner"
            )
            or not context.identity.identity_id):
        raise HTTPException(403, "HR23_LEGAL_TEMPLATE_REVIEWER_REQUIRED")
    return context.identity.identity_id


def _sources():
    """Acquire majority-custodied template and audit sources at runtime."""
    client, db = get_client(), get_database()
    if client is None or db is None:
        raise HTTPException(503, "HR23_LEGAL_TEMPLATE_SOURCE_UNAVAILABLE")
    def coll(name):
        return db.get_collection(name, read_concern=ReadConcern("majority"),
                                 write_concern=WriteConcern(w="majority", j=True))
    return client, coll(TEMPLATES), coll(EVENTS)


def _run(client, command):
    """Execute one majority-journalled snapshot transaction or deny."""
    try:
        with client.start_session() as session:
            return session.with_transaction(
                command, read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except DuplicateKeyError as error:
        raise HTTPException(409, "HR23_LEGAL_TEMPLATE_CONCURRENT_DUPLICATE") from error
    except Exception as error:
        raise HTTPException(503, "HR23_LEGAL_TEMPLATE_TRANSACTION_UNAVAILABLE") from error


def _hash(body):
    """SHA3-512 of exact UTF-8 template bytes; never infer legal validity."""
    return sha3_512(body.encode("utf-8")).hexdigest()


def _reason(reason):
    """Non-reversible audit digest; reason not exposed to other capacities."""
    return sha3_512(json.dumps({"reason": reason}, sort_keys=True).encode()).hexdigest()


def _tokens(body):
    """Prevent missing mandatory written-particulars tokens and unbounded macros."""
    tokens = frozenset(_TOKEN.findall(body))
    if (tokens != _TOKENS or len(body.encode("utf-8")) > 30000
            or "{{" in _TOKEN.sub("", body)
            or "}}" in _TOKEN.sub("", body)):
        raise HTTPException(422, "HR23_LEGAL_TEMPLATE_TOKEN_SCHEMA_INVALID")
    return tuple(sorted(tokens))


def _indexes(templates, events):
    """One governed legal candidate per tenant/key and unique revision history."""
    templates.create_index([("tenant_id", 1), ("template_key", 1)], unique=True)
    templates.create_index([("tenant_id", 1), ("template_id", 1)], unique=True)
    events.create_index([("tenant_id", 1), ("template_id", 1), ("revision", 1)],
                        unique=True)


def _verify(row, events, session):
    """Require content digest and exact immutable review chain."""
    if (row.get("template_key") != _KEY
            or row.get("content_sha3_512") != _hash(row["body_markdown"])
            or row.get("token_schema") != list(sorted(_TOKENS))
            or row.get("revision") not in (1, 2)):
        raise HTTPException(409, "HR23_LEGAL_TEMPLATE_CONTENT_AUDIT_INVALID")
    for version in range(1, row["revision"] + 1):
        event = events.find_one({
            "tenant_id": TENANT, "template_id": row["template_id"],
            "revision": version,
            "event_type": ("HR23_LEGAL_TEMPLATE_PROPOSED" if version == 1
                           else "HR23_LEGAL_TEMPLATE_REVIEWED"),
            "content_sha3_512": row["content_sha3_512"],
        }, session=session)
        if event is None or (version == 2 and
            event.get("actor_principal_id") == row["created_by_principal_id"]):
            raise HTTPException(409, "HR23_LEGAL_TEMPLATE_EVENT_AUDIT_INVALID")
    if row["revision"] == 2:
        terminal = events.find_one({
            "tenant_id": TENANT, "template_id": row["template_id"],
            "revision": 2, "event_type": "HR23_LEGAL_TEMPLATE_REVIEWED",
        }, session=session)
        if (row["status"] not in ("APPROVED", "REJECTED")
                or row.get("reviewed_by_principal_id") in (None, row["created_by_principal_id"])
                or terminal is None
                or terminal.get("decision") != row["status"]
                or terminal.get("actor_principal_id") != row["reviewed_by_principal_id"]):
            raise HTTPException(409, "HR23_LEGAL_TEMPLATE_REVIEW_AUDIT_INVALID")
    elif row["status"] != "DRAFT":
        raise HTTPException(409, "HR23_LEGAL_TEMPLATE_STATE_AUDIT_INVALID")


def _public(row):
    """Metadata only: never ship untrusted legal body into the Founder shell."""
    return {
        "template_id": row["template_id"], "template_key": row["template_key"],
        "revision": row["revision"], "status": row["status"],
        "content_sha3_512": row["content_sha3_512"],
        "token_schema": row["token_schema"],
        "created_at": row["created_at"].isoformat(),
        "reviewed_at": (row["reviewed_at"].isoformat() if row.get("reviewed_at") else None),
        "employment_agreement_executed": False,
        "employee_admitted": False,
    }


def _current(session, templates, events):
    """Return only the independently reviewed, still-exact approved template."""
    row = templates.find_one({
        "tenant_id": TENANT, "template_key": _KEY, "status": "APPROVED",
    }, session=session)
    if row is None:
        raise HTTPException(409, "HR23_APPROVED_LEGAL_TEMPLATE_REQUIRED")
    _verify(row, events, session)
    if row["revision"] != 2:
        raise HTTPException(409, "HR23_APPROVED_LEGAL_TEMPLATE_NOT_CURRENT")
    return row


@router.post("/drafts", status_code=201)
def propose_template(
    body: LegalTemplateDraft,
    idempotency_key: str | None = Header(None, alias="Idempotency-Key"),
    context: TenantAuthorizationContext = Depends(_LEGAL),
):
    """Create a generic legal template for independent lawyer review only."""
    actor = _identity(context)
    if not idempotency_key or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{15,127}", idempotency_key):
        raise HTTPException(422, "HR23_LEGAL_TEMPLATE_IDEMPOTENCY_REQUIRED")
    token_schema = _tokens(body.body_markdown)
    client, templates, events = _sources()
    _indexes(templates, events)
    fp = _hash(body.body_markdown)
    def command(session):
        previous = templates.find_one({
            "tenant_id": TENANT, "template_key": body.template_key,
        }, session=session)
        if previous is not None:
            _verify(previous, events, session)
            if (previous["created_by_principal_id"] != actor
                    or previous["command_key"] != _reason(idempotency_key)
                    or previous["content_sha3_512"] != fp):
                raise HTTPException(409, "HR23_LEGAL_TEMPLATE_ALREADY_EXISTS")
            return previous, True
        now = datetime.now(timezone.utc)
        record = {
            "tenant_id": TENANT, "template_id": "ELT-" + uuid4().hex.upper(),
            "template_key": _KEY, "body_markdown": body.body_markdown,
            "token_schema": list(token_schema), "content_sha3_512": fp,
            "status": "DRAFT", "revision": 1,
            "created_by_principal_id": actor,
            "command_key": _reason(idempotency_key),
            "reason_digest": _reason(body.reason),
            "created_at": now, "updated_at": now,
        }
        templates.insert_one(record, session=session)
        events.insert_one({
            "tenant_id": TENANT, "template_id": record["template_id"],
            "revision": 1, "event_type": "HR23_LEGAL_TEMPLATE_PROPOSED",
            "content_sha3_512": fp, "actor_principal_id": actor,
            "reason_digest": record["reason_digest"], "occurred_at": now,
        }, session=session)
        return record, False
    record, replayed = _run(client, command)
    return {"schema": "WILSY-HR23-LEGAL-TEMPLATE/V1", "tenant_id": TENANT,
            "record": _public(record), "replayed": replayed}


@router.post("/drafts/{template_id}/decision")
def decide_template(
    template_id: str, body: LegalTemplateApproval,
    context: TenantAuthorizationContext = Depends(_LEGAL),
):
    """Require a distinct legal principal, current version and immutable decision."""
    reviewer = _identity(context)
    if not _ID.fullmatch(template_id):
        raise HTTPException(422, "HR23_LEGAL_TEMPLATE_ID_INVALID")
    client, templates, events = _sources()
    _indexes(templates, events)
    def command(session):
        row = templates.find_one({"tenant_id": TENANT, "template_id": template_id},
                                 session=session)
        if row is None:
            raise HTTPException(404, "HR23_LEGAL_TEMPLATE_NOT_FOUND")
        row = dict(row)
        _verify(row, events, session)
        if row["created_by_principal_id"] == reviewer:
            raise HTTPException(403, "HR23_LEGAL_TEMPLATE_MAKER_CHECKER_DENIED")
        if (row["status"] != "DRAFT"
                or row["revision"] != body.expected_revision
                or row["content_sha3_512"] != body.expected_content_sha3_512):
            raise HTTPException(409, "HR23_LEGAL_TEMPLATE_REVISION_CONFLICT")
        now = datetime.now(timezone.utc)
        state = "APPROVED" if body.approved else "REJECTED"
        changed = templates.update_one({
            "tenant_id": TENANT, "template_id": template_id,
            "revision": body.expected_revision, "status": "DRAFT",
            "content_sha3_512": row["content_sha3_512"],
        }, {"$set": {
            "status": state, "revision": 2,
            "reviewed_by_principal_id": reviewer, "reviewed_at": now,
            "updated_at": now,
        }}, session=session)
        if changed.modified_count != 1:
            raise HTTPException(409, "HR23_LEGAL_TEMPLATE_CONCURRENT_REVIEW")
        events.insert_one({
            "tenant_id": TENANT, "template_id": template_id,
            "revision": 2, "event_type": "HR23_LEGAL_TEMPLATE_REVIEWED",
            "content_sha3_512": row["content_sha3_512"],
            "actor_principal_id": reviewer, "decision": state,
            "reason_digest": _reason(body.reason), "occurred_at": now,
        }, session=session)
        row.update({"status": state, "revision": 2,
                    "reviewed_by_principal_id": reviewer, "reviewed_at": now,
                    "updated_at": now})
        return row
    return {"schema": "WILSY-HR23-LEGAL-TEMPLATE/V1", "tenant_id": TENANT,
            "record": _public(_run(client, command))}


def _project_legal_my_work(*, tenant_id: str, principal_id: str):
    """Project only independently reviewable legal-template draft actions.

    Caller has already admitted Legal instruction-write IAM. This source checks
    immutable draft evidence before yielding an exact versioned task; the
    source itself still enforces Legal role and maker-checker on mutation.
    """
    if tenant_id != TENANT or not isinstance(principal_id, str) or not principal_id:
        raise HTTPException(403, "HR23_LEGAL_TEMPLATE_WORK_SCOPE_INVALID")
    client, templates, events = _sources()
    def read(session):
        rows = list(templates.find({
            "tenant_id": TENANT, "status": "DRAFT",
        }, {"_id": 0}, session=session).sort([("created_at", 1)]).limit(51))
        if len(rows) > 50:
            raise HTTPException(503, "HR23_LEGAL_REVIEW_QUEUE_PAGE_LIMIT")
        items = []
        for row in rows:
            _verify(row, events, session)
            if row["created_by_principal_id"] == principal_id:
                continue
            identity = "LEGAL_TEMPLATE:" + row["template_id"] + ":REVIEW"
            items.append({
                "tenant_id": TENANT, "work_item_id": identity,
                "title": "Review Senior Architect employment legal template",
                "description": "Independently approve or reject exact template bytes; no document signing",
                "kind": "HR_EMPLOYMENT_LEGAL_TEMPLATE_REVIEW",
                "status": "PENDING_ACTION", "priority": "HIGH",
                "revision": row["revision"], "owner_principal_id": principal_id,
                "updated_at": row["updated_at"].isoformat(),
                "audience_evidence": {
                    "tenant_id": TENANT, "source": "HR", "record_id": identity,
                    "source_revision": row["revision"], "audience": "OPERATING",
                    "evidence_ref": row["content_sha3_512"],
                    "source_verified": True, "critical_gate": False,
                    "critical_gate_evidence_ref": None,
                },
            })
        return {"tenant_id": TENANT, "items": items}
    return _run(client, read)


@router.get("/review-queue")
def review_queue(
    context: TenantAuthorizationContext = Depends(_LEGAL),
):
    """Read bounded template-review work only in current admitted Legal capacity."""
    actor = _identity(context)
    client, templates, events = _sources()
    def read(session):
        rows = list(templates.find({
            "tenant_id": TENANT, "status": "DRAFT",
        }, {"_id": 0}, session=session).sort([("created_at", 1)]).limit(51))
        if len(rows) > 50:
            raise HTTPException(503, "HR23_LEGAL_REVIEW_QUEUE_PAGE_LIMIT")
        items = []
        for row in rows:
            _verify(row, events, session)
            if row["created_by_principal_id"] == actor:
                continue
            items.append({
                **_public(row),
                "work_item_id": "LEGAL_EMPLOYMENT_TEMPLATE:" + row["template_id"] + ":REVIEW",
                "action": "REVIEW", "status": "PENDING_ACTION",
                "review_authority": "CURRENT_LEGAL_INSTRUCTION_WRITE",
                "owner_principal_id": actor,
            })
        return items
    return {"schema": "WILSY-HR23-LEGAL-TEMPLATE-QUEUE/V1",
            "tenant_id": TENANT, "items": _run(client, read)}


@router.get("/drafts/{template_id}")
def read_legal_template(
    template_id: str,
    context: TenantAuthorizationContext = Depends(_LEGAL),
):
    """Read exact generic template text solely for authorized legal assessment."""
    _identity(context)
    if not _ID.fullmatch(template_id):
        raise HTTPException(422, "HR23_LEGAL_TEMPLATE_ID_INVALID")
    client, templates, events = _sources()
    def read(session):
        row = templates.find_one({
            "tenant_id": TENANT, "template_id": template_id,
        }, session=session)
        if row is None:
            raise HTTPException(404, "HR23_LEGAL_TEMPLATE_NOT_FOUND")
        _verify(row, events, session)
        return {**_public(row), "body_markdown": row["body_markdown"]}
    return {"schema": "WILSY-HR23-LEGAL-TEMPLATE-REVIEW/V1",
            "tenant_id": TENANT, "record": _run(client, read)}


@router.get("/current")
def read_current_template(
    organization: TenantAuthorizationContext = Depends(founder_source._ORG_READ),
    headcount: TenantAuthorizationContext = Depends(founder_source._HC_READ),
):
    """Founder-safe exact approved template metadata without the legal body."""
    actor = founder_source._scope(organization, headcount)
    client, templates, events = _sources()
    def read(session):
        _require_canonical_founder_designation(principal_id=actor, session=session)
        return _public(_current(session, templates, events))
    return {"schema": "WILSY-HR23-LEGAL-TEMPLATE/V1", "tenant_id": TENANT,
            "record": _run(client, read)}


__all__ = ["VERSION", "router"]

# ARTIFACT: tools/eos/api/founder_employment_legal_template_router.py
# VERSION: v1.2.0-HR23-LEGAL-TEMPLATE-MY-WORK-SOURCE
# AUTHORITY BOUNDARY: Independent Legal IAM approval, no signing/employment.
# TENANT POSTURE: Exact Founder employer and certified Legal principal only.
# FAIL-CLOSED POSTURE: Missing/unreviewed template cannot be used.
# FINANCIAL EXECUTION AUTHORITY: No payment or settlement.
# END OF WILSY OS SOVEREIGN ARTIFACT
