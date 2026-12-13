"""Source-owned Engineering incident state and independent review linkage.
TITLE: WILSY OS Project Engineering Incidents
VERSION: v1.0.1-INCIDENT-REPLAY-READBACK
AUTHORITY: Existing EOS project IAM, entitlement, project task and review source.
EPITOME: Persist reported incidents, revisioned response and evidence-reviewed closure.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/projects/project_engineering_incidents.py
COLLABORATION / OWNERSHIP: Tenant Engineering, Projects and independent approval.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.0.1-INCIDENT-REPLAY-READBACK compares immutable revision to original command evidence on replay.
HISTORICAL CHANGELOG: v1.0.0-ENGINEERING-INCIDENT-LIFECYCLE establishes exact-scope incident history and review-gated resolution.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Descriptive incident records; no provider secrets or raw logs.
TENANT BOUNDARY: Every document and command is exact tenant/project scoped.
AUTHORITY BOUNDARY: Caller owns source verification; closure is reviewed resolution, not a provider health assertion.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import re
from typing import Any, Callable

from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError

SCHEMA = "WILSY-PROJECT-ENGINEERING-INCIDENT/V1"
LIST_SCHEMA = "WILSY-PROJECT-ENGINEERING-INCIDENT-LIST/V1"
STATES = ("REPORTED", "TRIAGED", "REMEDIATING", "AWAITING_REVIEW", "RESOLVED")
SEVERITIES = ("LOW", "MEDIUM", "HIGH", "CRITICAL")
INCIDENT_ID = re.compile(r"ein-[a-f0-9]{48}")


def _digest(value: Any) -> str:
    return hashlib.sha3_512(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                       ensure_ascii=True).encode("utf-8")).hexdigest()


def _id(kind: str, *values: Any) -> str:
    return kind + "-" + _digest(values)[:64]


def _scope(tenant: str, project: str) -> dict[str, str]:
    if not tenant or not re.fullmatch(r"prj-[a-f0-9]{48}", project):
        raise HTTPException(422, "ENGINEERING_INCIDENT_SCOPE_INVALID")
    return {"tenant_id": tenant, "project_id": project}


def _query(scope: dict[str, str], kind: str, identity: str) -> dict[str, Any]:
    return {**scope, "doc_kind": kind, "_id": identity}


def _verified(record: Any, scope: dict[str, str]) -> dict[str, Any]:
    fields = {"schema", "tenant_id", "project_id", "incident_id", "revision", "title",
              "description", "severity", "state", "reporter_principal_id", "actor_principal_id",
              "reported_at", "updated_at", "reason", "task_id", "review", "fingerprint"}
    if not isinstance(record, dict) or set(record) != fields:
        raise HTTPException(503, "ENGINEERING_INCIDENT_SOURCE_INVALID")
    if (record["schema"] != SCHEMA or any(record[k] != v for k, v in scope.items())
            or not INCIDENT_ID.fullmatch(str(record["incident_id"]))
            or type(record["revision"]) is not int or record["revision"] < 1
            or record["state"] not in STATES or record["severity"] not in SEVERITIES
            or record["fingerprint"] != _digest({k:v for k,v in record.items() if k != "fingerprint"})):
        raise HTTPException(503, "ENGINEERING_INCIDENT_SOURCE_INVALID")
    return record


def read_revision(collection: Any, *, tenant: str, project: str, incident: str,
                  revision: int, session: Any) -> dict[str, Any]:
    """Read one immutable revision; missing and foreign records are indistinguishable."""
    scope = _scope(tenant, project)
    if not INCIDENT_ID.fullmatch(incident) or revision < 1:
        raise HTTPException(422, "ENGINEERING_INCIDENT_REVISION_INVALID")
    row = collection.find_one(_query(scope, "INCIDENT_REVISION", _id("incident-revision", tenant, project, incident, revision)), session=session)
    if row is None:
        raise HTTPException(404, "ENGINEERING_INCIDENT_NOT_FOUND")
    value = _verified(row.get("record"), scope)
    if value["incident_id"] != incident or value["revision"] != revision:
        raise HTTPException(503, "ENGINEERING_INCIDENT_SOURCE_INVALID")
    return value


def list_incidents(collection: Any, *, tenant: str, project: str, offset: int,
                   limit: int, session: Any) -> dict[str, Any]:
    """Bounded current incident page; source failure is not an empty result."""
    scope = _scope(tenant, project)
    if not 1 <= limit <= 50 or offset < 0:
        raise HTTPException(422, "ENGINEERING_INCIDENT_PAGE_INVALID")
    rows = list(collection.find({**scope, "doc_kind":"INCIDENT_CURRENT"}, session=session)
                .sort("_id", 1).skip(offset).limit(limit+1))
    items = [_verified(row.get("record"), scope) for row in rows[:limit]]
    return {"schema":LIST_SCHEMA, **scope, "items":items, "has_more":len(rows)>limit,
            "offset":offset, "limit":limit}


def apply_command(collection: Any, *, tenant: str, project: str, actor: str, key: str,
                  payload: dict[str, Any], session: Any,
                  verify: Callable[[dict[str, Any], dict[str, Any]], dict[str, Any] | None]) -> dict[str, Any]:
    """Apply one exact revision command with caller-owned transaction and source validation.

    A replay returns the original immutable revision. New transitions never infer
    recovery from an accepted request or a task title. The review callback must
    verify the canonical linked task and its independently approved evidence.
    """
    scope = _scope(tenant, project)
    if not actor or not key or len(key)>200:
        raise HTTPException(422, "ENGINEERING_INCIDENT_COMMAND_INVALID")
    command_id = _id("incident-command", tenant, project, actor, key)
    command_fingerprint = _digest([scope, actor, payload])
    old = collection.find_one(_query(scope, "INCIDENT_COMMAND", command_id), session=session)
    if old is not None:
        if old.get("command_fingerprint") != command_fingerprint:
            raise HTTPException(409, "ENGINEERING_INCIDENT_REPLAY_CONFLICT")
        snapshot = _verified(old.get("record"), scope)
        revision = read_revision(collection, tenant=tenant, project=project, incident=snapshot["incident_id"],
                                 revision=snapshot["revision"], session=session)
        if revision != snapshot or snapshot["actor_principal_id"] != actor:
            raise HTTPException(503, "ENGINEERING_INCIDENT_REPLAY_UNVERIFIED")
        return revision
    incident = payload["incident_id"]
    expected = payload["expected_revision"]
    target = payload["state"]
    now = datetime.now(timezone.utc).isoformat()
    if incident is None:
        if (expected != 0 or target != "REPORTED" or not payload.get("title", "").strip()
                or not payload.get("description", "").strip() or payload.get("severity") not in SEVERITIES
                or payload["task_id"] is not None or payload["approval_id"] is not None):
            raise HTTPException(422, "ENGINEERING_INCIDENT_REPORT_INVALID")
        incident = "ein-" + _digest([tenant, project, actor, key])[:48]
        value = {"schema":SCHEMA, **scope, "incident_id":incident, "revision":1,
                 "title":payload["title"].strip(), "description":payload["description"].strip(),
                 "severity":payload["severity"], "state":target, "reporter_principal_id":actor,
                 "actor_principal_id":actor, "reported_at":now, "updated_at":now,
                 "reason":payload["reason"], "task_id":None, "review":None}
        prior = None
    else:
        row = collection.find_one(_query(scope, "INCIDENT_CURRENT", _id("incident-current", tenant, project, incident)), session=session)
        if row is None:
            raise HTTPException(404, "ENGINEERING_INCIDENT_NOT_FOUND")
        prior = _verified(row.get("record"), scope)
        if (expected != prior["revision"] or prior["state"] == "RESOLVED"
                or target != STATES[STATES.index(prior["state"])+1]):
            raise HTTPException(409, "ENGINEERING_INCIDENT_TRANSITION_DENIED")
        if any(payload.get(k) is not None for k in ("title", "description", "severity")):
            raise HTTPException(422, "ENGINEERING_INCIDENT_IMMUTABLE_REPORT")
        task = payload["task_id"]
        if target == "REMEDIATING":
            if not isinstance(task,str) or not re.fullmatch(r"ptk-[a-f0-9]{48}",task):
                raise HTTPException(422, "ENGINEERING_INCIDENT_TASK_REQUIRED")
        elif task is not None:
            raise HTTPException(422, "ENGINEERING_INCIDENT_TASK_IMMUTABLE")
        if (target == "RESOLVED") != (payload["approval_id"] is not None):
            raise HTTPException(422, "ENGINEERING_INCIDENT_APPROVAL_REQUIRED")
        review = verify(prior, payload)
        if target == "RESOLVED" and not isinstance(review,dict):
            raise HTTPException(409, "ENGINEERING_INCIDENT_REVIEW_UNVERIFIED")
        value = {**{k:v for k,v in prior.items() if k!="fingerprint"}, "revision":expected+1,
                 "state":target, "actor_principal_id":actor, "updated_at":now,
                 "reason":payload["reason"], "task_id":task if target=="REMEDIATING" else prior["task_id"],
                 "review":review if target=="RESOLVED" else None}
    value["fingerprint"] = _digest(value)
    identity = _id("incident-current", tenant, project, incident)
    document = {**_query(scope,"INCIDENT_CURRENT",identity),"revision":value["revision"],"record":value}
    try:
        if prior is None:
            collection.insert_one(document,session=session)
        elif collection.replace_one({**_query(scope,"INCIDENT_CURRENT",identity),"revision":expected},
                                    document,session=session).matched_count != 1:
            raise HTTPException(409, "ENGINEERING_INCIDENT_CONCURRENT_REVISION")
        collection.insert_one({**_query(scope,"INCIDENT_REVISION",_id("incident-revision",tenant,project,incident,value["revision"])),
                               "record":value},session=session)
        collection.insert_one({**_query(scope,"INCIDENT_COMMAND",command_id),"command_fingerprint":command_fingerprint,
                               "record":value},session=session)
    except DuplicateKeyError as error:
        raise HTTPException(409, "ENGINEERING_INCIDENT_CONCURRENT_COMMAND") from error
    return read_revision(collection,tenant=tenant,project=project,incident=incident,revision=value["revision"],session=session)


# ARTIFACT: tools/eos/saas/projects/project_engineering_incidents.py
# VERSION: v1.0.1-INCIDENT-REPLAY-READBACK
# AUTHORITY BOUNDARY: Existing project transaction and independently reviewed task evidence.
# TENANT POSTURE: Every query is exact tenant/project scoped.
# FAIL-CLOSED POSTURE: Stale, foreign or unreviewed incident transition denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
