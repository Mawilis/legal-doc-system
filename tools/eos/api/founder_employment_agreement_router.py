"""TITLE: WILSY OS Founder Employment Agreement Dossier Authority
VERSION: v1.14.1-LEGACY-FEI-CREATION-CUSTODY
AUTHORITY: Python EOS exact Founder Owner Organization and Headcount decisions.
EPITOME: Persist and revalidate a versioned South African employment agreement
draft dossier against an existing FEI instruction; never claim an executed contract.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/api/founder_employment_agreement_router.py
COLLABORATION / OWNERSHIP: Founder HR17 instruction, HR18 Finance, HR Document
custody, legal template authority and independent signing/employee admission.
CERTIFICATION / UPDATE DATE: 2026-12-02
CHANGELOG: v1.14.1-LEGACY-FEI-CREATION-CUSTODY reconciles exact legacy Founder FEI creation receipts with omitted revision while retaining full tenant, maker, execution, fingerprint and revision-2+ custody verification. No contract issuance or employment admission.
CHANGELOG: v1.6.1-HR23-INITIAL-DRAFT-EVENT-CUSTODY preserves the initial draft content digest
through Finance-only review and refuses tampered prior agreement events.
HISTORICAL CHANGELOG: v1.6.1-HR23-INITIAL-DRAFT-EVENT-CUSTODY binds the Founder dossier to a separately Legal-approved template by exact ID, digest and immutable reviewer audit; unreadiness remains explicit.\nHISTORICAL CHANGELOG: v1.5.0-HR23-ATTESTED-FUNDING-CASE-PARITY reads independently committed funding ledger events under the same snapshot to give Headquarters truthful reserved/released status, and blocks draft changes after a held commitment.\nHISTORICAL CHANGELOG: v1.4.2-HR23-CANCELLED-FEI-FINANCE-QUEUE-ISOLATION omits only explicitly cancelled Founder instructions from Finance actionable queue while preserving fail-closed denial for tamper and unknown source drift.\nHISTORICAL CHANGELOG: v1.4.1-HR23-COMPENSATION-PRIVACY-POSTURE aligns the protected data classification with the internal salary and annual-cost values retained for future contract authority; public responses remain redacted.\nHISTORICAL CHANGELOG: v1.4.0-HR23-SOURCE-OWNED-FINANCE-WORK projects exact tenant, audit and FEI-certified unreviewed agreement dossiers to independently admitted Finance My Work with no fabricated principal assignment or financial settlement.\nHISTORICAL CHANGELOG: v1.3.3-HR23-DOSSIER-IDEMPOTENCY-UNIQUENESS guarantees a single tenant-principal command key across Founder dossiers, including concurrent distinct-instruction replay conflicts.\nHISTORICAL CHANGELOG: v1.3.2-HR23-FINANCE-REVIEW-FINGERPRINT-CUSTODY reconciles the current Finance-reviewed salary and cost to its exact immutable event fingerprint before readback.\nHISTORICAL CHANGELOG: v1.3.1-HR23-EXPLICIT-AUDIT-CONDITION-GROUPING groups the revision-conditional event allowlist explicitly so all revisions enforce every audit invariant.\nHISTORICAL CHANGELOG: v1.3.0-HR23-INDEPENDENT-COMPENSATION-REVIEW binds an independent Finance Controller's source-approved policy, exact allocation and salary band to a revisioned draft; no FTE/budget reservation, document execution or employee state is inferred.\nHISTORICAL CHANGELOG: v1.2.1-HR23-COMPLETE-IMMUTABLE-DOSSIER-AUDIT validates every immutable dossier revision and previous-revision link before projecting draft or Finance truth.\nHISTORICAL CHANGELOG: v1.2.0-HR23-FOUNDER-INSTRUCTION-DOSSIER-PARITY exposes one source-owned exact FEI-to-dossier readback for Headquarters with current instruction and audit verification; no duplicate case or fabricated execution.\nHISTORICAL CHANGELOG: v1.1.2-HR23-FINANCE-STALE-FEI-DENIAL rechecks the originating Founder instruction, designation and staffing inside Finance's independent read transaction before stating an allocation is current.\nHISTORICAL CHANGELOG: v1.1.1-HR23-DOSSIER-CAS-ROW-SNAPSHOT snapshots the original dossier before CAS so database/mock mutation cannot double-increment revision; Finance readback remains independent.\nHISTORICAL CHANGELOG: v1.1.0-HR23-INDEPENDENT-FINANCE-READBACK introduces independently IAM-admitted Finance Controller readback of the exact approved requisition allocation and policy digest without granting contract approval.\nHISTORICAL CHANGELOG: v1.0.0-HR23-SOURCE-BOUND-AGREEMENT-DOSSIER introduces immutable
revision audit, compare-and-swap edits and explicit external verification gates.
COMPLIANCE: AGENTS.md; POPIA section 19; BCEA section 29; ECTA section 13.
SECURITY / PRIVACY POSTURE: No private identity numbers, contract bytes or signatures.
Internal Finance-review values are restricted employment compensation data and
must be encrypted/protected by tenant database custody; public projections redact
all salary and annual cost values. Unverified refs never grant authority.
TENANT BOUNDARY: Canonical WILSY exact Owner, verified Founder and current link.
AUTHORITY BOUNDARY: Draft only; no legal approval, signing or employee admission.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; no financial execution.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha3_512
import json
import re
from uuid import uuid4
from types import SimpleNamespace

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import DuplicateKeyError
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import ReadPreference
from pymongo.write_concern import WriteConcern

from tools.eos.api import founder_employment_instruction_router as instructions_source
from tools.eos.api import founder_appointment_link_router as link_source
from tools.eos.api import offer_finance_router as finance_source
from tools.eos.saas.hr.offer_finance_commitments import annual_employer_cost, OfferFundingConflict
from tools.eos.api.headcount_requisition_router import _require_canonical_founder_designation
from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext
from tools.eos.kernel.db import get_client, get_database

VERSION = "v1.6.1-HR23-INITIAL-DRAFT-EVENT-CUSTODY"
TENANT = instructions_source.TENANT
DOSSIERS = "founder_employment_agreement_dossiers"
EVENTS = "founder_employment_agreement_dossier_events"
router = APIRouter(prefix="/api/hr/founder/employment-agreements", tags=["Founder employment agreements"])
_ID = re.compile(r"^FEI-[A-F0-9]{32}$")
_DOSSIER = re.compile(r"^FAG-[A-F0-9]{32}$")


class AgreementParticulars(BaseModel):
    """BCEA section 29 drafting particulars, not confirmed legal or financial truth."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    employer_legal_name: str = Field(min_length=3, max_length=160)
    workplace: str = Field(min_length=4, max_length=250)
    occupation: str = Field(pattern=r"^Senior Architect$")
    role_description_reference: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{2,127}$")
    work_days: str = Field(min_length=3, max_length=160)
    ordinary_hours_per_week: int = Field(strict=True, ge=1, le=60)
    remuneration_period: str = Field(pattern=r"^(MONTHLY|WEEKLY)$")
    remuneration_authority_reference: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{2,127}$")
    approved_policy_reference: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{2,127}$")
    leave_policy_reference: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{2,127}$")
    notice_policy_reference: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{2,127}$")
    deductions_policy_reference: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{2,127}$")
    legal_template_reference: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{2,127}$")
    bargaining_council_basis: str = Field(min_length=3, max_length=250)
    other_documents_reference: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{2,127}$")


class AgreementDraftCommand(BaseModel):
    """Revision-bound candidate employer dossier proposal, not a signature."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    instruction_id: str = Field(pattern=r"^FEI-[A-F0-9]{32}$")
    expected_instruction_revision: int = Field(strict=True, ge=1)
    particulars: AgreementParticulars
    founder_acknowledged: bool
    reason: str = Field(min_length=30, max_length=1500)


class AgreementDraftRevision(BaseModel):
    """Explicit CAS revision; stale or cancelled agreements cannot be overwritten."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    expected_revision: int = Field(strict=True, ge=1)
    expected_instruction_revision: int = Field(strict=True, ge=1)
    particulars: AgreementParticulars
    founder_acknowledged: bool
    reason: str = Field(min_length=30, max_length=1500)


class AgreementFinanceReview(BaseModel):
    """Independently reviewed compensation proposal, no budget reservation."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    expected_revision: int = Field(strict=True, ge=1)
    expected_allocation_revision: int = Field(strict=True, ge=2)
    gross_compensation_minor: int = Field(strict=True, gt=0, le=10**14)
    reason: str = Field(min_length=30, max_length=2000)


def _sources():
    """Return only majority-custodied collections under an EOS transaction."""
    client = get_client()
    database = get_database()
    if client is None or database is None:
        raise HTTPException(503, "FOUNDER_AGREEMENT_DATABASE_UNAVAILABLE")
    def coll(name):
        return database.get_collection(
            name, read_concern=ReadConcern("majority"),
            write_concern=WriteConcern(w="majority", j=True),
        )
    return client, coll(DOSSIERS), coll(EVENTS)


def _run(client, operation):
    """Commit one source-verification and dossier CAS operation atomically."""
    try:
        with client.start_session() as session:
            return session.with_transaction(
                operation, read_concern=ReadConcern("snapshot"),
                write_concern=WriteConcern(w="majority", j=True),
                read_preference=ReadPreference.PRIMARY,
            )
    except HTTPException:
        raise
    except DuplicateKeyError as error:
        raise HTTPException(409, "FOUNDER_AGREEMENT_CONCURRENT_CONFLICT") from error
    except Exception as error:
        raise HTTPException(503, "FOUNDER_AGREEMENT_TRANSACTION_UNAVAILABLE") from error


def _digest(payload):
    """SHA3-512 deterministic content integrity; excludes Mongo internal IDs."""
    return sha3_512(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def _indexes(dossiers, events):
    """Protect one dossier per FEI, unique revision events and retry keys."""
    dossiers.create_index([("tenant_id", 1), ("instruction_id", 1)], unique=True)
    dossiers.create_index([("tenant_id", 1), ("dossier_id", 1)], unique=True)
    dossiers.create_index([("tenant_id", 1), ("principal_id", 1), ("command_key_hash", 1)], unique=True)
    events.create_index([("tenant_id", 1), ("dossier_id", 1), ("revision", 1)], unique=True)
    events.create_index([("tenant_id", 1), ("dossier_id", 1), ("event_id", 1)], unique=True)


def _instruction(actor, instruction_id, expected_revision, session):
    """Resolve original FEI, full audit and current staffing in same session."""
    if not _ID.fullmatch(instruction_id):
        raise HTTPException(422, "FOUNDER_AGREEMENT_INSTRUCTION_ID_INVALID")
    _require_canonical_founder_designation(principal_id=actor, session=session)
    _, positions, requisitions, links, records, events = instructions_source._sources()
    row = records.find_one({
        "tenant_id": TENANT, "principal_id": actor, "instruction_id": instruction_id,
    }, session=session)
    if row is None:
        raise HTTPException(404, "FOUNDER_AGREEMENT_INSTRUCTION_NOT_FOUND")
    if row.get("status", "PREPARED_AGREEMENT_REQUIRED") != "PREPARED_AGREEMENT_REQUIRED":
        raise HTTPException(409, "FOUNDER_AGREEMENT_INSTRUCTION_NOT_ACTIVE")
    if type(row.get("revision", 1)) is not int or row.get("revision", 1) != expected_revision:
        raise HTTPException(409, "FOUNDER_AGREEMENT_INSTRUCTION_REVISION_CHANGED")
    # Original FEI creation events predate the explicit revision=1 field.
    # Accept only the exact immutable original identity/fingerprint match and
    # an absent revision (legacy) or integer 1. Do not infer missing events,
    # change custody, or relax checks on revisions 2+.
    creation_identity = {
        "tenant_id": TENANT, "instruction_id": instruction_id,
        "link_id": row["link_id"], "execution_id": row.get("execution_id"),
        "command_fingerprint": row["command_fingerprint"],
        "actor_principal_id": actor,
        "event_type": "FOUNDER_EMPLOYMENT_AGREEMENT_PREPARATION_REQUESTED",
    }
    first = events.find_one({
        **creation_identity, "revision": {"$in": [None, 1]},
    }, session=session)
    if (first is None or
        ("revision" in first and
         (type(first["revision"]) is not int or first["revision"] != 1))):
        raise HTTPException(409, "FOUNDER_AGREEMENT_INSTRUCTION_AUDIT_UNVERIFIED")
    for index in range(2, expected_revision + 1):
        event = events.find_one({
            "tenant_id": TENANT, "instruction_id": instruction_id,
            "link_id": row["link_id"], "execution_id": row.get("execution_id"),
            "actor_principal_id": actor, "revision": index,
            "previous_revision": index - 1,
        }, session=session)
        if event is None or (index == expected_revision and
                             event.get("event_type") != row.get("last_event_type")):
            raise HTTPException(409, "FOUNDER_AGREEMENT_INSTRUCTION_AUDIT_UNVERIFIED")
    link = instructions_source._current_link(
        actor=actor, link_id=row["link_id"], positions=positions,
        requisitions=requisitions, links=links, session=session,
    )
    return row, link


def _check_event(row, events, session):
    """Verify the current immutable event matches the dossier revision and digest."""
    if type(row.get("revision")) is not int or not 1 <= row["revision"] <= 1000:
        raise HTTPException(409, "FOUNDER_AGREEMENT_DOSSIER_REVISION_INVALID")
    previous = None
    draft_content_digest = None
    for revision in range(1, row["revision"] + 1):
        event = events.find_one({
            "tenant_id": TENANT, "dossier_id": row["dossier_id"],
            "revision": revision, "instruction_id": row["instruction_id"],
        }, session=session)
        if (event is None or event.get("event_type") not in
                (("FOUNDER_AGREEMENT_DRAFT_RECORDED",) if revision == 1
                 else ("FOUNDER_AGREEMENT_DRAFT_REVISED",
                       "FOUNDER_AGREEMENT_FINANCE_TERMS_REVIEWED"))
                or event.get("previous_revision") != (revision - 1 if revision > 1 else None)
                or not re.fullmatch(r"[a-f0-9]{128}", event.get("content_sha3_512", ""))
                or event.get("event_id") is None):
            raise HTTPException(409, "FOUNDER_AGREEMENT_DOSSIER_AUDIT_UNVERIFIED")
        if revision == 1:
            draft_content_digest = event["content_sha3_512"]
        previous = event
    if (previous is None
            or previous.get("content_sha3_512") != row["content_sha3_512"]
            or _digest(row["particulars"]) != row["content_sha3_512"]
            or previous.get("actor_principal_id") is None):
        raise HTTPException(409, "FOUNDER_AGREEMENT_DOSSIER_AUDIT_UNVERIFIED")
    finance = row.get("finance_review")
    if finance is not None:
        if not isinstance(finance, dict):
            raise HTTPException(409, "FOUNDER_AGREEMENT_FINANCE_AUDIT_UNVERIFIED")
        fingerprint = _digest({
            "allocation_id": finance.get("allocation_id"),
            "allocation_revision": finance.get("allocation_revision"),
            "policy_version": finance.get("policy_version"),
            "annual_base_minor": finance.get("annual_base_minor"),
            "annual_employer_cost_minor": finance.get("annual_employer_cost_minor"),
            "reviewer_principal_id": finance.get("reviewer_principal_id"),
        })
        if (previous.get("event_type") != "FOUNDER_AGREEMENT_FINANCE_TERMS_REVIEWED"
                # The Finance-only transition must not alter the agreed
                # draft particulars. Verify the original event digest too;
                # validating only the current revision misses forged history.
                or draft_content_digest != row["content_sha3_512"]
                or previous.get("finance_review_digest") != fingerprint
                or previous.get("actor_principal_id") != finance.get("reviewer_principal_id")
                or finance.get("state") != "REVIEWED_NOT_RESERVED"):
            raise HTTPException(409, "FOUNDER_AGREEMENT_FINANCE_AUDIT_UNVERIFIED")
    return previous


def _funding_state(row, session):
    """Read exact-dossier Finance reserve/release evidence without salary disclosure.

    This is only a read projection for the authenticated Founder case. The
    separate Finance Controller and shared HR18 allocation ledger retain their
    own IAM and all write authority. Invalid event history denies the read.
    """
    from tools.eos.api import founder_agreement_reservation_router as funding
    db = get_database()
    if db is None:
        raise HTTPException(503, "HR23_AGREEMENT_FUNDING_SOURCE_UNAVAILABLE")
    records = db.get_collection(
        funding.COLLECTION, read_concern=ReadConcern("majority"),
        write_concern=WriteConcern(w="majority", j=True),
    )
    events = db.get_collection(
        funding.EVENTS, read_concern=ReadConcern("majority"),
        write_concern=WriteConcern(w="majority", j=True),
    )
    record = records.find_one({
        "tenant_id": TENANT, "dossier_id": row["dossier_id"],
        "instruction_id": row["instruction_id"],
    }, session=session)
    if record is None:
        return False
    funding._verify_events(record, events, session)
    if record["dossier_revision"] > row["revision"]:
        raise HTTPException(409, "HR23_AGREEMENT_FUNDING_SOURCE_REVISION_INVALID")
    return record["state"] == "RESERVED"


def _legal_state(row, session):
    """Verify approved Legal template identity under Founder-safe metadata projection.

    Missing approved counsel source is a blocked prerequisite. Invalid immutable
    event history or unavailable persistence is a hard denial, not a false green.
    No lawyer's privileges or approval command are delegated to the Founder.
    """
    from tools.eos.api import founder_employment_legal_template_router as legal
    db = get_database()
    if db is None:
        raise HTTPException(503, "HR23_AGREEMENT_LEGAL_TEMPLATE_SOURCE_UNAVAILABLE")
    templates = db.get_collection(
        legal.TEMPLATES, read_concern=ReadConcern("majority"),
        write_concern=WriteConcern(w="majority", j=True),
    )
    events = db.get_collection(
        legal.EVENTS, read_concern=ReadConcern("majority"),
        write_concern=WriteConcern(w="majority", j=True),
    )
    try:
        approved = legal._current(session, templates, events)
    except HTTPException as error:
        if (error.status_code == 409
                and error.detail == "HR23_APPROVED_LEGAL_TEMPLATE_REQUIRED"):
            return False
        raise
    return (row["particulars"].get("legal_template_reference")
            == approved["template_id"])


def _public(row, *, reserved=False, legal=False):
    """Safe status and references only, never contract bytes or private compensation."""
    return {
        "dossier_id": row["dossier_id"], "instruction_id": row["instruction_id"],
        "instruction_revision": row["instruction_revision"],
        "revision": row["revision"], "status": "DRAFT_REQUIRES_INDEPENDENT_VERIFICATION",
        "content_sha3_512": row["content_sha3_512"],
        "created_at": row["created_at"].isoformat(),
        "updated_at": row["updated_at"].isoformat(),
        "legal_template_approved": legal, "compensation_authorized": False,
        "finance_terms_review_recorded": row.get("finance_review") is not None,
        "finance_reserved": reserved,
        "employer_signature_verified": False, "employee_identity_verified": False,
        "employee_signature_verified": False, "document_custody_verified": False,
        "agreement_executed": False, "employee_admitted": False, "iam_granted": False,
        "next_action": "INDEPENDENT_FINANCE_AND_LEGAL_VERIFICATION",
    }


@router.post("/drafts", status_code=201)
def prepare_dossier(
    command: AgreementDraftCommand,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    organization: TenantAuthorizationContext = Depends(link_source._ORG_DECIDE),
    headcount: TenantAuthorizationContext = Depends(link_source._HC_DECIDE),
):
    """Persist a bounded draft and immutable event; never authorize contract terms."""
    actor = link_source._scope(organization, headcount)
    if command.founder_acknowledged is not True:
        raise HTTPException(422, "FOUNDER_AGREEMENT_ACKNOWLEDGEMENT_REQUIRED")
    if not idempotency_key or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{15,127}", idempotency_key):
        raise HTTPException(422, "FOUNDER_AGREEMENT_IDEMPOTENCY_KEY_REQUIRED")
    client, dossiers, events = _sources()
    _indexes(dossiers, events)
    particulars = command.particulars.model_dump(mode="json")
    fingerprint = _digest({
        "tenant_id": TENANT, "actor": actor,
        "instruction_id": command.instruction_id,
        "instruction_revision": command.expected_instruction_revision,
        "particulars": particulars, "reason": command.reason,
    })
    key_hash = _digest({"tenant_id": TENANT, "actor": actor, "key": idempotency_key})

    def create(session):
        instruction, _ = _instruction(actor, command.instruction_id,
                                      command.expected_instruction_revision, session)
        if command.particulars.occupation != "Senior Architect":
            raise HTTPException(422, "FOUNDER_AGREEMENT_OCCUPATION_INVALID")
        existing = dossiers.find_one({
            "tenant_id": TENANT, "instruction_id": command.instruction_id,
        }, session=session)
        if existing is not None:
            _check_event(existing, events, session)
            if (existing["command_key_hash"] != key_hash
                    or existing["command_fingerprint"] != fingerprint):
                raise HTTPException(409, "FOUNDER_AGREEMENT_DOSSIER_EXISTS")
            return existing, True
        now = datetime.now(timezone.utc)
        record = {
            "tenant_id": TENANT, "principal_id": actor,
            "dossier_id": "FAG-" + uuid4().hex.upper(),
            "instruction_id": instruction["instruction_id"],
            "instruction_revision": instruction["revision"],
            "requisition_id": instruction["requisition_id"],
            "link_id": instruction["link_id"], "revision": 1,
            "particulars": particulars, "content_sha3_512": _digest(particulars),
            "command_key_hash": key_hash, "command_fingerprint": fingerprint,
            "created_at": now, "updated_at": now,
        }
        dossiers.insert_one(record, session=session)
        events.insert_one({
            "tenant_id": TENANT, "dossier_id": record["dossier_id"],
            "instruction_id": record["instruction_id"], "revision": 1,
            "event_id": "FAGE-" + uuid4().hex.upper(),
            "event_type": "FOUNDER_AGREEMENT_DRAFT_RECORDED",
            "actor_principal_id": actor, "content_sha3_512": record["content_sha3_512"],
            "command_fingerprint": fingerprint, "occurred_at": now,
        }, session=session)
        return record, False

    record, replayed = _run(client, create)
    return {"schema": "WILSY-FOUNDER-AGREEMENT-DOSSIER/V1",
            "tenant_id": TENANT, "record": _public(record), "replayed": replayed}


@router.get("/drafts/{dossier_id}")
def read_dossier(
    dossier_id: str,
    organization: TenantAuthorizationContext = Depends(link_source._ORG_READ),
    headcount: TenantAuthorizationContext = Depends(link_source._HC_READ),
):
    """Revalidate original instruction, current staffing and immutable custody."""
    actor = link_source._scope(organization, headcount)
    if not _DOSSIER.fullmatch(dossier_id):
        raise HTTPException(422, "FOUNDER_AGREEMENT_DOSSIER_ID_INVALID")
    client, dossiers, events = _sources()
    def read(session):
        row = dossiers.find_one({
            "tenant_id": TENANT, "principal_id": actor, "dossier_id": dossier_id,
        }, session=session)
        if row is None:
            raise HTTPException(404, "FOUNDER_AGREEMENT_DOSSIER_NOT_FOUND")
        _instruction(actor, row["instruction_id"], row["instruction_revision"], session)
        _check_event(row, events, session)
        return _public(row, reserved=_funding_state(row, session),
                       legal=_legal_state(row, session))
    return {"schema": "WILSY-FOUNDER-AGREEMENT-DOSSIER/V1",
            "tenant_id": TENANT, "record": _run(client, read)}



@router.get("/instructions/{instruction_id}/dossier")
def read_instruction_dossier(
    instruction_id: str,
    organization: TenantAuthorizationContext = Depends(link_source._ORG_READ),
    headcount: TenantAuthorizationContext = Depends(link_source._HC_READ),
):
    """Reconcile one exact FEI to its unique current agreement dossier."""
    actor = link_source._scope(organization, headcount)
    if not _ID.fullmatch(instruction_id):
        raise HTTPException(422, "FOUNDER_AGREEMENT_INSTRUCTION_ID_INVALID")
    client, dossiers, events = _sources()

    def inspect(session):
        _, _, _, _, instructions, _ = instructions_source._sources()
        record = instructions.find_one({
            "tenant_id": TENANT, "principal_id": actor,
            "instruction_id": instruction_id,
        }, session=session)
        if record is None:
            raise HTTPException(404, "FOUNDER_AGREEMENT_INSTRUCTION_NOT_FOUND")
        revision = record.get("revision", 1)
        if type(revision) is not int or revision < 1:
            raise HTTPException(409, "FOUNDER_AGREEMENT_INSTRUCTION_REVISION_INVALID")
        _instruction(actor, instruction_id, revision, session)
        row = dossiers.find_one({
            "tenant_id": TENANT, "principal_id": actor,
            "instruction_id": instruction_id,
        }, session=session)
        if row is None:
            return {"instruction_id": instruction_id,
                    "instruction_revision": revision,
                    "status": "DRAFT_NOT_PREPARED",
                    "dossier": None, "agreement_executed": False,
                    "employee_admitted": False}
        _check_event(row, events, session)
        if row["instruction_revision"] != revision:
            raise HTTPException(409, "FOUNDER_AGREEMENT_DOSSIER_STALE_INSTRUCTION")
        return {"instruction_id": instruction_id,
                "instruction_revision": revision,
                "status": "DRAFT_REQUIRES_INDEPENDENT_VERIFICATION",
                "dossier": _public(row, reserved=_funding_state(row, session),
                                   legal=_legal_state(row, session)),
                "agreement_executed": False,
                "employee_admitted": False}

    return {"schema": "WILSY-FOUNDER-AGREEMENT-CASE/V1", "tenant_id": TENANT,
            "case": _run(client, inspect)}


@router.put("/drafts/{dossier_id}")
def revise_dossier(
    dossier_id: str, command: AgreementDraftRevision,
    organization: TenantAuthorizationContext = Depends(link_source._ORG_DECIDE),
    headcount: TenantAuthorizationContext = Depends(link_source._HC_DECIDE),
):
    """CAS-update only an unsigned draft with event custody and no execution."""
    actor = link_source._scope(organization, headcount)
    if not _DOSSIER.fullmatch(dossier_id):
        raise HTTPException(422, "FOUNDER_AGREEMENT_DOSSIER_ID_INVALID")
    if command.founder_acknowledged is not True:
        raise HTTPException(422, "FOUNDER_AGREEMENT_ACKNOWLEDGEMENT_REQUIRED")
    client, dossiers, events = _sources()
    _indexes(dossiers, events)
    particulars = command.particulars.model_dump(mode="json")
    def revise(session):
        row = dossiers.find_one({
            "tenant_id": TENANT, "principal_id": actor, "dossier_id": dossier_id,
        }, session=session)
        if row is None:
            raise HTTPException(404, "FOUNDER_AGREEMENT_DOSSIER_NOT_FOUND")
        row = dict(row)  # immutable pre-CAS snapshot, even with mock collections
        _instruction(actor, row["instruction_id"], command.expected_instruction_revision, session)
        _check_event(row, events, session)
        if _funding_state(row, session):
            raise HTTPException(409, "HR23_AGREEMENT_DRAFT_LOCKED_BY_FUNDING")
        if row["revision"] != command.expected_revision:
            raise HTTPException(409, "FOUNDER_AGREEMENT_DOSSIER_REVISION_CHANGED")
        if row["instruction_revision"] != command.expected_instruction_revision:
            raise HTTPException(409, "FOUNDER_AGREEMENT_SOURCE_REVISION_CHANGED")
        now = datetime.now(timezone.utc)
        digest = _digest(particulars)
        changed = dossiers.update_one({
            "tenant_id": TENANT, "principal_id": actor,
            "dossier_id": dossier_id, "revision": row["revision"],
            "content_sha3_512": row["content_sha3_512"],
        }, {"$set": {"particulars": particulars, "content_sha3_512": digest,
                     "updated_at": now, "revision": row["revision"] + 1,
                     "finance_review": None}}, session=session)
        if changed.modified_count != 1:
            raise HTTPException(409, "FOUNDER_AGREEMENT_DOSSIER_CONCURRENT_CHANGE")
        events.insert_one({
            "tenant_id": TENANT, "dossier_id": dossier_id,
            "instruction_id": row["instruction_id"], "revision": row["revision"] + 1,
            "previous_revision": row["revision"],
            "event_id": "FAGE-" + uuid4().hex.upper(),
            "event_type": "FOUNDER_AGREEMENT_DRAFT_REVISED",
            "actor_principal_id": actor,
            "content_sha3_512": digest, "occurred_at": now,
        }, session=session)
        row.update({"particulars": particulars, "content_sha3_512": digest,
                    "revision": row["revision"] + 1, "updated_at": now,
                    "finance_review": None})
        return _public(row)
    return {"schema": "WILSY-FOUNDER-AGREEMENT-DOSSIER/V1",
            "tenant_id": TENANT, "record": _run(client, revise)}





def _project_finance_my_work(*, tenant_id: str, principal_id: str):
    """Finance-only transactional queue for unreviewed Founder agreement terms.

    Caller must independently authenticate Finance Controller IAM; this source
    revalidates original Founder staffing, immutable dossier events and limits.
    """
    if tenant_id != TENANT or not isinstance(principal_id, str) or not principal_id:
        raise HTTPException(403, "FOUNDER_AGREEMENT_FINANCE_WORK_SCOPE_INVALID")
    client, dossiers, events = _sources()

    def read(session):
        rows = list(dossiers.find(
            {"tenant_id": TENANT}, {"_id": 0}, session=session,
        ).sort([("created_at", 1), ("dossier_id", 1)]).limit(51))
        if len(rows) > 50:
            raise HTTPException(503, "FOUNDER_AGREEMENT_FINANCE_WORK_PAGE_LIMIT")
        items = []
        for row in rows:
            if row.get("finance_review") is not None:
                continue
            if row["principal_id"] == principal_id:
                continue
            try:
                _instruction(row["principal_id"], row["instruction_id"],
                             row["instruction_revision"], session)
            except HTTPException as error:
                if (error.status_code == 409
                        and error.detail == "FOUNDER_AGREEMENT_INSTRUCTION_NOT_ACTIVE"):
                    continue
                raise
            audit = _check_event(row, events, session)
            item_id = "FOUNDER_AGREEMENT_FINANCE:" + row["dossier_id"] + ":REVIEW"
            items.append({
                "tenant_id": TENANT, "work_item_id": item_id,
                "title": "Review Senior Architect agreement compensation",
                "description": "Independent Finance policy and cost review; no budget reservation or signature",
                "kind": "HR_FOUNDER_AGREEMENT_FINANCE_REVIEW",
                "status": "PENDING_ACTION", "priority": "HIGH",
                "revision": row["revision"], "owner_principal_id": principal_id,
                "updated_at": row["updated_at"].isoformat(),
                "audience_evidence": {
                    "tenant_id": TENANT, "source": "HR", "record_id": item_id,
                    "source_revision": row["revision"], "audience": "OPERATING",
                    "evidence_ref": audit["event_id"] + ":finance-task",
                    "source_verified": True, "critical_gate": False,
                    "critical_gate_evidence_ref": None,
                },
            })
        return {"tenant_id": TENANT, "items": items}

    return _run(client, read)


@router.post("/drafts/{dossier_id}/finance-review")
def review_compensation(
    dossier_id: str, command: AgreementFinanceReview,
    context: TenantAuthorizationContext = Depends(finance_source._FINANCE_REVIEW),
):
    """Record an independent, source-calculated compensation review.

    The approval is NOT a budget reservation or an agreement-execution gate.
    It cannot mark employment, sign documents, or consume/allocate FTE.
    """
    if not _DOSSIER.fullmatch(dossier_id):
        raise HTTPException(422, "FOUNDER_AGREEMENT_DOSSIER_ID_INVALID")
    if (context.tenant_id != TENANT
            or context.decision.business_role != "tenant_offer_finance_controller"
            or not context.identity.identity_id):
        raise HTTPException(403, "FOUNDER_AGREEMENT_FINANCE_CAPACITY_REQUIRED")
    client, dossiers, events = _sources()
    db = get_database()
    if db is None:
        raise HTTPException(503, "FOUNDER_AGREEMENT_FINANCE_SOURCE_UNAVAILABLE")
    _indexes(dossiers, events)

    def approve(session):
        row = dossiers.find_one({
            "tenant_id": TENANT, "dossier_id": dossier_id,
        }, session=session)
        if row is None:
            raise HTTPException(404, "FOUNDER_AGREEMENT_DOSSIER_NOT_FOUND")
        row = dict(row)
        if row["principal_id"] == context.identity.identity_id:
            raise HTTPException(403, "FOUNDER_AGREEMENT_FINANCE_MAKER_CHECKER_DENIED")
        _instruction(row["principal_id"], row["instruction_id"],
                     row["instruction_revision"], session)
        _check_event(row, events, session)
        if row["revision"] != command.expected_revision:
            raise HTTPException(409, "FOUNDER_AGREEMENT_DOSSIER_REVISION_CHANGED")
        if row.get("finance_review") is not None:
            raise HTTPException(409, "FOUNDER_AGREEMENT_FINANCE_ALREADY_REVIEWED")
        allocation = db[finance_source.ALLOCATIONS].find_one({
            "tenant_id": TENANT,
            "allocation_id": row["particulars"]["remuneration_authority_reference"],
            "requisition_id": row["requisition_id"], "status": "APPROVED",
        }, session=session)
        if allocation is None:
            raise HTTPException(409, "FOUNDER_AGREEMENT_APPROVED_ALLOCATION_REQUIRED")
        if (allocation.get("policy_version") != row["particulars"]["approved_policy_reference"]
                or allocation.get("currency") != "ZAR"
                or allocation.get("revision") != command.expected_allocation_revision
                or allocation.get("decision_by_principal_id") in (None, row["principal_id"])
                or type(allocation.get("available_fte")) is not int
                or allocation["available_fte"] < 1
                or type(allocation.get("available_minor")) is not int
                or allocation["available_minor"] <= 0
                or finance_source._source_time(allocation["valid_until"])
                    <= datetime.now(timezone.utc)):
            raise HTTPException(409, "FOUNDER_AGREEMENT_FINANCE_AUTHORITY_NOT_CURRENT")
        if row["particulars"]["remuneration_period"] != "MONTHLY":
            raise HTTPException(409, "FOUNDER_AGREEMENT_FINANCE_FREQUENCY_UNSUPPORTED")
        policy = allocation.get("compensation_policy")
        if not isinstance(policy, dict):
            raise HTTPException(409, "FOUNDER_AGREEMENT_COMPENSATION_POLICY_REQUIRED")
        try:
            annual_base, annual_cost = annual_employer_cost(
                SimpleNamespace(pay_frequency="MONTHLY",
                                gross_compensation_minor=command.gross_compensation_minor),
                policy,
            )
        except OfferFundingConflict as error:
            raise HTTPException(409, error.code) from error
        if (annual_base < policy.get("base_annual_min_minor", -1)
                or annual_base > policy.get("base_annual_max_minor", -1)
                or annual_cost > allocation["available_minor"]):
            raise HTTPException(409, "FOUNDER_AGREEMENT_COMPENSATION_OUTSIDE_APPROVED_POLICY")
        now = datetime.now(timezone.utc)
        review = {
            "allocation_id": allocation["allocation_id"],
            "allocation_revision": allocation["revision"],
            "policy_version": allocation["policy_version"],
            "gross_monthly_minor": command.gross_compensation_minor,
            "annual_base_minor": annual_base, "annual_employer_cost_minor": annual_cost,
            "reviewer_principal_id": context.identity.identity_id,
            "reviewed_at": now,
            "reason_sha3_512": _digest({"reason": command.reason}),
            "state": "REVIEWED_NOT_RESERVED",
        }
        changed = dossiers.update_one({
            "tenant_id": TENANT, "dossier_id": dossier_id,
            "revision": row["revision"], "content_sha3_512": row["content_sha3_512"],
        }, {"$set": {"finance_review": review, "revision": row["revision"] + 1,
                     "updated_at": now}}, session=session)
        if changed.modified_count != 1:
            raise HTTPException(409, "FOUNDER_AGREEMENT_CONCURRENT_FINANCE_REVIEW")
        events.insert_one({
            "tenant_id": TENANT, "dossier_id": dossier_id,
            "instruction_id": row["instruction_id"],
            "revision": row["revision"] + 1, "previous_revision": row["revision"],
            "event_id": "FAGE-" + uuid4().hex.upper(),
            "event_type": "FOUNDER_AGREEMENT_FINANCE_TERMS_REVIEWED",
            "actor_principal_id": context.identity.identity_id,
            "content_sha3_512": row["content_sha3_512"],
            "finance_review_digest": _digest({
                "allocation_id": allocation["allocation_id"],
                "allocation_revision": allocation["revision"],
                "policy_version": allocation["policy_version"],
                "annual_base_minor": annual_base,
                "annual_employer_cost_minor": annual_cost,
                "reviewer_principal_id": context.identity.identity_id,
            }),
            "occurred_at": now,
        }, session=session)
        return {"schema": "WILSY-FOUNDER-AGREEMENT-FINANCE-REVIEW/V1",
                "tenant_id": TENANT, "dossier_id": dossier_id,
                "dossier_revision": row["revision"] + 1,
                "allocation_id": allocation["allocation_id"],
                "allocation_revision": allocation["revision"],
                "finance_review_recorded": True,
                "budget_reserved": False, "agreement_executed": False,
                "employee_admitted": False,
                "next_action": "INDEPENDENT_LEGAL_REVIEW_AND_BUDGET_RESERVATION"}

    return _run(client, approve)


@router.get("/drafts/{dossier_id}/finance-readiness")
def read_finance_readiness(
    dossier_id: str,
    context: TenantAuthorizationContext = Depends(finance_source._FINANCE_REVIEW),
):
    """Verify source-owned approved allocation in the Finance Controller capacity.

    Budget authorization does not prove salary affordability or employee signature.
    This projection discloses no monetary values and never reserves FTE or funds.
    """
    if not _DOSSIER.fullmatch(dossier_id):
        raise HTTPException(422, "FOUNDER_AGREEMENT_DOSSIER_ID_INVALID")
    if (context.tenant_id != TENANT
            or context.decision.business_role != "tenant_offer_finance_controller"
            or not context.identity.identity_id):
        raise HTTPException(403, "FOUNDER_AGREEMENT_FINANCE_CAPACITY_REQUIRED")
    client, dossiers, events = _sources()
    database = get_database()
    if database is None:
        raise HTTPException(503, "FOUNDER_AGREEMENT_FINANCE_SOURCE_UNAVAILABLE")

    def inspect(session):
        row = dossiers.find_one({
            "tenant_id": TENANT, "dossier_id": dossier_id,
        }, session=session)
        if row is None:
            raise HTTPException(404, "FOUNDER_AGREEMENT_DOSSIER_NOT_FOUND")
        _instruction(row["principal_id"], row["instruction_id"],
                     row["instruction_revision"], session)
        _check_event(row, events, session)
        allocation_id = row["particulars"]["remuneration_authority_reference"]
        policy_ref = row["particulars"]["approved_policy_reference"]
        allocation = database[finance_source.ALLOCATIONS].find_one({
            "tenant_id": TENANT, "allocation_id": allocation_id,
            "requisition_id": row["requisition_id"] if "requisition_id" in row
            else None, "status": "APPROVED",
        }, session=session)
        if allocation is None:
            raise HTTPException(409, "FOUNDER_AGREEMENT_APPROVED_ALLOCATION_REQUIRED")
        if (allocation.get("policy_version") != policy_ref
                or allocation.get("currency") != "ZAR"
                or allocation.get("decision_by_principal_id") is None
                or allocation.get("decision_by_principal_id") == row["principal_id"]
                or type(allocation.get("revision")) is not int
                or allocation["revision"] < 2
                or type(allocation.get("available_fte")) is not int
                or allocation["available_fte"] < 1
                or type(allocation.get("available_minor")) is not int
                or allocation["available_minor"] <= 0
                or finance_source._source_time(allocation["valid_until"])
                    <= datetime.now(timezone.utc)):
            raise HTTPException(409, "FOUNDER_AGREEMENT_FINANCE_AUTHORITY_NOT_CURRENT")
        return {
            "schema": "WILSY-FOUNDER-AGREEMENT-FINANCE-READINESS/V1",
            "tenant_id": TENANT, "dossier_id": dossier_id,
            "dossier_revision": row["revision"],
            "allocation_id": allocation_id,
            "allocation_revision": allocation["revision"],
            "approved_policy_reference": allocation["policy_version"],
            "approved_allocation_verified": True,
            "salary_affordability_verified": False,
            "allocation_reserved_for_employment": False,
            "agreement_executed": False, "employee_admitted": False,
            "next_action": "AUTHORIZE_EXACT_COMPENSATION_AND_LEGAL_TERMS",
        }

    return _run(client, inspect)


__all__ = ["VERSION", "router"]

# ARTIFACT: tools/eos/api/founder_employment_agreement_router.py
# VERSION: v1.6.1-HR23-INITIAL-DRAFT-EVENT-CUSTODY
# AUTHORITY BOUNDARY: Preparation only; no legal signature or employment.
# TENANT POSTURE: Exact canonical Owner and persistent Founder designation.
# FAIL-CLOSED POSTURE: Deny revision drift, missing audit, unverified sources.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
