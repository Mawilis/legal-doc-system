"""Tenant/project-scoped Engineering catalogue and immutable command evidence.
TITLE: WILSY OS Project Engineering Catalogue
VERSION: v1.0.0-ENGINEERING-CATALOGUE
AUTHORITY: Existing EOS Projects IAM, entitlement and caller-owned transaction.
EPITOME: Persist typed tenant engineering asset definitions, revisions and replay evidence.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/saas/projects/project_engineering_catalogue.py
COLLABORATION / OWNERSHIP: EOS Projects and Engineering department.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.0.0-ENGINEERING-CATALOGUE introduces bounded source-owned asset definitions and immutable per-revision receipts.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: No provider credentials or commands; references are descriptive only.
TENANT BOUNDARY: Exact tenant and project in every query, identity and command fingerprint.
AUTHORITY BOUNDARY: Definitions are not provider verification, execution or release authority.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import re
from typing import Any

from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError

COLLECTION = "project_engineering_catalogue"
KINDS = frozenset({"SERVICE", "ENVIRONMENT", "REPOSITORY", "PIPELINE", "RUNBOOK"})
MAX_RECORDS = 100
SCHEMA = "WILSY-PROJECT-ENGINEERING-CATALOGUE/V1"
_RECORD = re.compile(r"ecr-[a-f0-9]{48}")


def _digest(value: object) -> str:
    return hashlib.sha3_512(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                       ensure_ascii=True).encode("utf-8")).hexdigest()


def _key(prefix: str, *values: object) -> str:
    return prefix + "-" + _digest(list(values))[:64]


def _scope(tenant: str, project: str) -> dict[str, str]:
    if (not isinstance(tenant, str) or not tenant or tenant != tenant.strip()
            or not isinstance(project, str) or not re.fullmatch(r"prj-[a-f0-9]{48}", project)):
        raise HTTPException(422, "ENGINEERING_CATALOGUE_SCOPE_INVALID")
    return {"tenant_id": tenant, "project_id": project}


def ensure_indexes(collection: Any) -> None:
    """Initialize the source collection at EOS startup; no business rows created."""
    collection.create_index([("tenant_id", 1), ("project_id", 1), ("doc_kind", 1)],
                            name="wilsy_engineering_catalogue_scope")


def _query(scope: dict[str, str], identity: str, kind: str) -> dict[str, str]:
    return {**scope, "_id": identity, "doc_kind": kind}


def _verified_record(value: object, scope: dict[str, str]) -> dict[str, Any]:
    fields = {"tenant_id", "project_id", "record_id", "kind", "name", "description",
              "reference", "related_task_id", "state", "revision", "actor_principal_id",
              "updated_at", "fingerprint"}
    if not isinstance(value, dict) or set(value) != fields:
        raise HTTPException(503, "ENGINEERING_CATALOGUE_RECORD_INVALID")
    if (any(value.get(key) != expected for key, expected in scope.items())
            or not _RECORD.fullmatch(str(value.get("record_id", "")))
            or value.get("kind") not in KINDS or value.get("state") not in {"ACTIVE", "ARCHIVED"}
            or type(value.get("revision")) is not int or value["revision"] < 1
            or not all(isinstance(value.get(key), str) for key in
                       ("name", "description", "reference", "actor_principal_id", "updated_at"))
            or value.get("fingerprint") != _digest({k: v for k, v in value.items() if k != "fingerprint"})):
        raise HTTPException(503, "ENGINEERING_CATALOGUE_RECORD_INVALID")
    return value


def _load(collection: Any, scope: dict[str, str], session: Any) -> tuple[int, list[dict[str, Any]]]:
    row = collection.find_one(_query(scope, _key("catalogue", *scope.values()), "CURRENT"), session=session)
    if row is None:
        return 0, []
    if (row.get("schema") != SCHEMA or type(row.get("revision")) is not int
            or row["revision"] < 1 or not isinstance(row.get("records"), list)
            or len(row["records"]) > MAX_RECORDS):
        raise HTTPException(503, "ENGINEERING_CATALOGUE_SOURCE_INVALID")
    records = [_verified_record(item, scope) for item in row["records"]]
    if len({item["record_id"] for item in records}) != len(records):
        raise HTTPException(503, "ENGINEERING_CATALOGUE_SOURCE_INVALID")
    if row.get("fingerprint") != _digest([scope, row["revision"], records]):
        raise HTTPException(503, "ENGINEERING_CATALOGUE_SOURCE_INVALID")
    return row["revision"], records


def read_catalogue(collection: Any, *, tenant: str, project: str, session: Any) -> dict[str, Any]:
    """Return only this project's verified definitions under an admitted source transaction."""
    scope = _scope(tenant, project)
    revision, records = _load(collection, scope, session)
    return {"schema": SCHEMA, **scope, "catalogue_revision": revision, "items": records}


def read_record_revision(collection: Any, *, tenant: str, project: str, record_id: str,
                         revision: int, session: Any) -> dict[str, Any]:
    """Read immutable exact-scope revision; absence never exposes another tenant."""
    scope = _scope(tenant, project)
    if not _RECORD.fullmatch(record_id) or type(revision) is not int or revision < 1:
        raise HTTPException(422, "ENGINEERING_CATALOGUE_REVISION_INVALID")
    row = collection.find_one(_query(scope, _key("revision", tenant, project, record_id, revision),
                                    "REVISION"), session=session)
    if row is None:
        raise HTTPException(404, "ENGINEERING_CATALOGUE_REVISION_NOT_FOUND")
    snapshot = _verified_record(row.get("record"), scope)
    if snapshot["record_id"] != record_id or snapshot["revision"] != revision:
        raise HTTPException(503, "ENGINEERING_CATALOGUE_REVISION_INVALID")
    return snapshot


def save_catalogue_record(collection: Any, *, tenant: str, project: str, actor: str,
                          key: str, payload: dict[str, Any], session: Any) -> dict[str, Any]:
    """Create or revise an asset definition, atomically preserving exact replay and history.

    Caller owns project IAM, entitlement, linked task validation and Mongo transaction.
    Same actor/project/key and same command returns the original revision; different
    command fails closed. No provider action or business-task state is mutated.
    """
    scope = _scope(tenant, project)
    if not actor or not key or len(key) > 200:
        raise HTTPException(422, "ENGINEERING_CATALOGUE_COMMAND_INVALID")
    expected_fields = {"record_id", "expected_revision", "kind", "name", "description",
                       "reference", "related_task_id", "state"}
    if (set(payload) != expected_fields or payload["kind"] not in KINDS
            or payload["state"] not in {"ACTIVE", "ARCHIVED"}
            or type(payload["expected_revision"]) is not int or payload["expected_revision"] < 0
            or not all(isinstance(payload[k], str) for k in ("name", "description", "reference"))
            or not payload["name"].strip() or len(payload["name"]) > 180
            or len(payload["description"]) > 4000 or len(payload["reference"]) > 500
            or (payload["related_task_id"] is not None and not re.fullmatch(r"ptk-[a-f0-9]{48}", str(payload["related_task_id"])))):
        raise HTTPException(422, "ENGINEERING_CATALOGUE_COMMAND_INVALID")
    command_id = _key("command", tenant, project, actor, key)
    digest = _digest([scope, actor, payload])
    existing = collection.find_one(_query(scope, command_id, "COMMAND"), session=session)
    if existing is not None:
        if existing.get("command_fingerprint") != digest:
            raise HTTPException(409, "ENGINEERING_CATALOGUE_REPLAY_CONFLICT")
        snapshot = _verified_record(existing.get("record"), scope)
        if snapshot["actor_principal_id"] != actor:
            raise HTTPException(503, "ENGINEERING_CATALOGUE_COMMAND_INVALID")
        revision = read_record_revision(collection, tenant=tenant, project=project,
                                        record_id=snapshot["record_id"], revision=snapshot["revision"], session=session)
        if revision != snapshot:
            raise HTTPException(503, "ENGINEERING_CATALOGUE_REPLAY_UNVERIFIED")
        return snapshot
    catalogue_revision, records = _load(collection, scope, session)
    record_id = payload["record_id"]
    expected = payload["expected_revision"]
    if record_id is None:
        if expected != 0 or payload["state"] != "ACTIVE":
            raise HTTPException(422, "ENGINEERING_CATALOGUE_CREATE_INVALID")
        if len(records) >= MAX_RECORDS:
            raise HTTPException(409, "ENGINEERING_CATALOGUE_PROJECT_LIMIT")
        record_id = "ecr-" + _digest([tenant, project, actor, key])[:48]
        if any(item["record_id"] == record_id for item in records):
            raise HTTPException(409, "ENGINEERING_CATALOGUE_ID_CONFLICT")
        current = None
    else:
        if not isinstance(record_id, str) or not _RECORD.fullmatch(record_id):
            raise HTTPException(422, "ENGINEERING_CATALOGUE_RECORD_ID_INVALID")
        current = next((item for item in records if item["record_id"] == record_id), None)
        if current is None:
            raise HTTPException(404, "ENGINEERING_CATALOGUE_RECORD_NOT_FOUND")
        if expected != current["revision"] or payload["kind"] != current["kind"] or current["state"] == "ARCHIVED":
            raise HTTPException(409, "ENGINEERING_CATALOGUE_REVISION_CONFLICT")
    value = {**scope, "record_id": record_id, "kind": payload["kind"], "name": payload["name"].strip(),
             "description": payload["description"], "reference": payload["reference"],
             "related_task_id": payload["related_task_id"], "state": payload["state"],
             "revision": expected + 1, "actor_principal_id": actor,
             "updated_at": datetime.now(timezone.utc).isoformat()}
    value["fingerprint"] = _digest(value)
    records = [item for item in records if item["record_id"] != record_id] + [value]
    revision = catalogue_revision + 1
    aggregate = {**_query(scope, _key("catalogue", tenant, project), "CURRENT"),
                 "schema": SCHEMA, "revision": revision, "records": records,
                 "fingerprint": _digest([scope, revision, records])}
    try:
        if catalogue_revision == 0:
            collection.insert_one(aggregate, session=session)
        else:
            changed = collection.replace_one({**_query(scope, aggregate["_id"], "CURRENT"),
                                               "revision": catalogue_revision}, aggregate, session=session)
            if changed.matched_count != 1:
                raise HTTPException(409, "ENGINEERING_CATALOGUE_CONCURRENT_REVISION")
        collection.insert_one({**_query(scope, _key("revision", tenant, project, record_id, value["revision"]),
                                          "REVISION"), "record": value}, session=session)
        collection.insert_one({**_query(scope, command_id, "COMMAND"), "command_fingerprint": digest,
                               "record": value}, session=session)
    except DuplicateKeyError as error:
        raise HTTPException(409, "ENGINEERING_CATALOGUE_CONCURRENT_COMMAND") from error
    return read_record_revision(collection, tenant=tenant, project=project, record_id=record_id,
                                revision=value["revision"], session=session)


# ARTIFACT: tools/eos/saas/projects/project_engineering_catalogue.py
# VERSION: v1.0.0-ENGINEERING-CATALOGUE
# AUTHORITY BOUNDARY: Project source transaction and IAM only.
# TENANT POSTURE: Exact tenant and project on every query.
# FAIL-CLOSED POSTURE: Invalid scope, fingerprint, replay or revision rejected.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
