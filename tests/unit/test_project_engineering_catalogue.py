"""Exact project engineering catalogue persistence contract.
TITLE: WILSY OS Engineering catalogue source tests
VERSION: v1.0.0-ENGINEERING-CATALOGUE-CERT
AUTHORITY: Synthetic unit tests only.
EPITOME: Verify scope, immutable revisions, replay and compare-and-set behavior.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_project_engineering_catalogue.py
COLLABORATION / OWNERSHIP: EOS project engineering catalogue.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.0.0-ENGINEERING-CATALOGUE-CERT tests exact replay, stale revision and cross-tenant denial.
COMPLIANCE: AGENTS.md; POPIA section 19.
SECURITY / PRIVACY POSTURE: Synthetic fake collection and session.
TENANT BOUNDARY: No real tenant data.
AUTHORITY BOUNDARY: No execution or provider access.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from copy import deepcopy
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from pymongo.errors import DuplicateKeyError

from tools.eos.saas.projects import project_engineering_catalogue as catalogue

PROJECT = "prj-" + "a" * 48
SESSION = object()


class Collection:
    """Deterministic fake; tests do not certify Mongo transaction behavior."""
    def __init__(self):
        self.rows = {}

    def find_one(self, query, *, session):
        assert session is SESSION
        row = self.rows.get(query["_id"])
        return deepcopy(row) if row and all(row.get(k) == v for k, v in query.items()) else None

    def insert_one(self, row, *, session):
        assert session is SESSION
        if row["_id"] in self.rows:
            raise DuplicateKeyError("duplicate")
        self.rows[row["_id"]] = deepcopy(row)

    def replace_one(self, query, row, *, session):
        if self.find_one(query, session=session) is None:
            return SimpleNamespace(matched_count=0)
        self.rows[row["_id"]] = deepcopy(row)
        return SimpleNamespace(matched_count=1)


def payload(**changes):
    return {"record_id": None, "expected_revision": 0, "kind": "SERVICE",
            "name": "Packaging line", "description": "Procedure", "reference": "Plant A",
            "related_task_id": None, "state": "ACTIVE", **changes}


def save(store, key, command, *, tenant="TENANT-A", actor="OWNER-A"):
    return catalogue.save_catalogue_record(store, tenant=tenant, project=PROJECT, actor=actor,
                                           key=key, payload=command, session=SESSION)


def test_creation_revision_replay_and_archive():
    store = Collection()
    first = save(store, "key-1", payload())
    assert first["revision"] == 1
    assert save(store, "key-1", payload()) == first
    second_command = payload(record_id=first["record_id"], expected_revision=1, name="Line B")
    second = save(store, "key-2", second_command)
    assert second["revision"] == 2
    assert save(store, "key-1", payload()) == first
    assert save(store, "key-2", second_command) == second
    assert catalogue.read_record_revision(store, tenant="TENANT-A", project=PROJECT,
        record_id=first["record_id"], revision=1, session=SESSION) == first
    archived = save(store, "key-3", payload(record_id=first["record_id"], expected_revision=2,
                                             name="Line B", state="ARCHIVED"))
    assert archived["revision"] == 3 and archived["state"] == "ARCHIVED"
    assert catalogue.read_catalogue(store, tenant="TENANT-A", project=PROJECT, session=SESSION)["items"] == [archived]


def test_conflicts_and_other_tenant_are_denied():
    store = Collection()
    first = save(store, "key-1", payload())
    for key, command in (("key-1", payload(name="changed")),
                         ("key-2", payload(record_id=first["record_id"], expected_revision=0)),
                         ("key-3", payload(record_id=first["record_id"], expected_revision=1, kind="PIPELINE"))):
        with pytest.raises(HTTPException) as error:
            save(store, key, command)
        assert error.value.status_code == 409
    assert catalogue.read_catalogue(store, tenant="TENANT-B", project=PROJECT, session=SESSION)["items"] == []
    with pytest.raises(HTTPException) as error:
        save(store, "key-2", payload(record_id=first["record_id"], expected_revision=1), tenant="TENANT-B")
    assert error.value.status_code == 404


def test_corrupt_current_source_is_not_reported_as_empty():
    store = Collection()
    save(store, "key-1", payload())
    aggregate = next(row for row in store.rows.values() if row["doc_kind"] == "CURRENT")
    aggregate["records"][0]["name"] = "tampered"
    with pytest.raises(HTTPException) as error:
        catalogue.read_catalogue(store, tenant="TENANT-A", project=PROJECT, session=SESSION)
    assert error.value.status_code == 503


# ARTIFACT: tests/unit/test_project_engineering_catalogue.py
# VERSION: v1.0.0-ENGINEERING-CATALOGUE-CERT
# AUTHORITY BOUNDARY: Synthetic unit evidence only.
# TENANT POSTURE: Exact synthetic tenant isolation.
# FAIL-CLOSED POSTURE: Corrupt source, stale revision and replay conflict denied.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
