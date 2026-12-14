"""TITLE: WILSY OS Audited Engineering Department Designation Certificate
VERSION: v1.0.0-DESIGNATION-AUTHORITY-CERT
AUTHORITY: Synthetic source, HTTP and canonical department evidence tests.
EPITOME: Prove explicit multi-department configuration, CAS, replay and current audit parity.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_engineering_department_designation.py
COLLABORATION / OWNERSHIP: Existing Projects router, canonical departments and audit events.
CERTIFICATION / UPDATE DATE: 2026-12-14
CHANGELOG: v1.0.0-DESIGNATION-AUTHORITY-CERT covers named choices, dual IAM denial, foreign scope, stale association, tampering and exact replay without live data.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic in-memory fixtures only; no credentials or personal records.
TENANT BOUNDARY: Exact tenant and principal on commands and receipt reconciliation.
AUTHORITY BOUNDARY: Test overrides do not confer real IAM; real Mongo certified separately.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from copy import deepcopy
from types import SimpleNamespace
from typing import Any, cast
from tools.eos.api.tenant_authorization_http import TenantAuthorizationContext

from fastapi import FastAPI, HTTPException, Response
from fastapi.testclient import TestClient
import pytest

from tools.eos.api import projects_router as router

TENANT = "synthetic-designation-tenant"
DEPARTMENT = "dept-" + "a" * 32
SECOND = "dept-" + "b" * 32


class _Cursor:
    """Bounded synthetic Mongo cursor without a list.sort contract override."""
    def __init__(self, rows):
        self.rows = rows
    def __iter__(self):
        return iter(self.rows)
    def sort(self, *_args):
        return self
    def limit(self, count):
        return self.rows[:count]


class _Collection:
    """Verify session propagation and exact predicate semantics in memory."""
    def __init__(self):
        self.rows = []
    def find(self, query, *, session):
        assert session is not None
        return _Cursor(deepcopy([row for row in self.rows if all(row.get(key) == value for key, value in query.items())]))
    def find_one(self, query, *, session):
        return next(iter(self.find(query, session=session)), None)
    def insert_one(self, row, *, session):
        assert session is not None
        assert not any(item.get("_id") == row.get("_id") for item in self.rows)
        self.rows.append(deepcopy(row))
    def update_one(self, query, update, *, session):
        assert session is not None
        matches = [row for row in self.rows if all(row.get(key) == value for key, value in query.items())]
        if matches:
            matches[0].update(deepcopy(update["$set"]))
        return SimpleNamespace(modified_count=len(matches))


@pytest.fixture
def setup(monkeypatch):
    """Use only existing canonical collection names and caller-owned sessions."""
    departments, events = _Collection(), _Collection()
    for tenant, identity in ((TENANT, DEPARTMENT), (TENANT, SECOND), ("foreign", DEPARTMENT)):
        departments.rows.append({"_id": tenant + identity, "tenant_id": tenant,
                                 "department_id": identity, "name": "Systems", "revision": 1, "status": "ACTIVE"})
    database = {router._DEPARTMENT_COLLECTION: departments, router._DEPARTMENT_EVENTS_COLLECTION: events}
    context = SimpleNamespace(tenant_id=TENANT, identity=SimpleNamespace(identity_id="tenant-owner"))
    monkeypatch.setattr(router.kernel_db, "get_database", lambda: database)
    def transaction(_context, callback, **_kwargs):
        before = deepcopy((departments.rows, events.rows))
        try:
            return callback(object(), object())
        except Exception:
            departments.rows, events.rows = before
            raise
    monkeypatch.setattr(router, "_transaction", transaction)
    return database, context


def _command(context: Any, *, department: str = DEPARTMENT, revision: int = 1, enabled: bool = True, key: str = "designation-command") -> dict[str, Any]:
    return cast(dict[str, Any], router.designate_engineering_department(department,
        router.EngineeringDepartmentDesignationRequest(expected_revision=revision, enabled=enabled),
        Response(), key, context, context))


def _read(context: Any, key=None) -> dict[str, Any]:
    return cast(dict[str, Any], router.engineering_department_configuration(Response(), key, context, context))


def test_multi_department_designation_uses_exact_identity_and_independent_readback(setup):
    """Duplicate names stay separate; configuring one department does not affect another."""
    database, context = setup
    before = _read(context)
    assert len(before["items"]) == 2 and all(row["designation"] is None for row in before["items"])
    first = _command(context)
    second = _command(context, department=SECOND, key="second-command")
    assert first["department_id"] != second["department_id"]
    current = _read(context, "designation-command")
    assert all(row["revision"] == 2 and row["designation"]["enabled"] for row in current["items"])
    assert current["receipt"]["evidence_ref"] == first["evidence_ref"]
    assert current["receipt"]["command_id"] == "designation-command"
    assert len(database[router._DEPARTMENT_EVENTS_COLLECTION].rows) == 2
    assert database[router._DEPARTMENT_COLLECTION].rows[2]["revision"] == 1


def test_exact_replay_and_divergent_command_fail_closed(setup):
    """Immutable keyed evidence wins; a new intent cannot reuse the same key."""
    database, context = setup
    first = _command(context)
    replay = _command(context)
    assert replay == {**first, "replayed": True}
    with pytest.raises(HTTPException) as caught:
        _command(context, enabled=False)
    assert caught.value.status_code == 409
    assert len(database[router._DEPARTMENT_EVENTS_COLLECTION].rows) == 1


def test_stale_cas_inactive_foreign_and_mismatched_capacity_do_not_write(setup):
    """Current active revision and matching separately admitted identities are mandatory."""
    database, context = setup
    cases: list[dict[str, Any]] = [{"revision": 2}, {"department": "dept-" + "c" * 32}]
    for kwargs in cases:
        with pytest.raises(HTTPException) as caught:
            _command(context, **kwargs)
        assert caught.value.status_code == 409
    foreign = cast(TenantAuthorizationContext, SimpleNamespace(tenant_id="foreign", identity=context.identity))
    with pytest.raises(HTTPException) as caught:
        router.designate_engineering_department(DEPARTMENT,
            router.EngineeringDepartmentDesignationRequest(expected_revision=1, enabled=True),
            Response(), "cross-tenant", context, foreign)
    assert caught.value.status_code == 403
    database[router._DEPARTMENT_COLLECTION].rows[0]["status"] = "INACTIVE"
    with pytest.raises(HTTPException) as caught:
        _command(context)
    assert caught.value.status_code == 409
    assert not database[router._DEPARTMENT_EVENTS_COLLECTION].rows


def test_department_revision_change_invalidates_old_association_and_tamper_is_outage(setup):
    """An old designation never authorizes a changed department; forged audit fails."""
    database, context = setup
    _command(context)
    department = database[router._DEPARTMENT_COLLECTION].rows[0]
    department["revision"] = 3
    assert _read(context)["items"][0]["designation"] is None
    department["revision"] = 2
    database[router._DEPARTMENT_EVENTS_COLLECTION].rows[0]["result_snapshot"]["enabled"] = False
    with pytest.raises(HTTPException) as caught:
        _read(context)
    assert caught.value.status_code == 503


def test_audit_failure_rolls_back_department_change(setup, monkeypatch):
    """A failed immutable audit must abort the caller-owned transaction."""
    database, context = setup
    def fail(*_args, **_kwargs):
        raise RuntimeError("synthetic-audit-failure")
    monkeypatch.setattr(database[router._DEPARTMENT_EVENTS_COLLECTION], "insert_one", fail)
    with pytest.raises(RuntimeError, match="synthetic-audit-failure"):
        _command(context)
    assert database[router._DEPARTMENT_COLLECTION].rows[0]["revision"] == 1
    assert "engineering_designation_event_id" not in database[router._DEPARTMENT_COLLECTION].rows[0]


@pytest.mark.parametrize("denied", [router._DEPARTMENT_PROVISION, router._CREATE])
def test_http_requires_both_current_iam_gates_before_source(setup, denied):
    """Revoking either independent grant blocks configuration and mutation at HTTP."""
    database, context = setup
    app = FastAPI()
    app.state.projects_indexes_ready = True
    app.include_router(router.router)
    async def admit():
        return context
    async def reject():
        raise HTTPException(status_code=403, detail="TENANT_AUTHORIZATION_DENIED")
    app.dependency_overrides[router._require_selected_session_tenant] = admit
    app.dependency_overrides[router._DEPARTMENT_PROVISION] = admit
    app.dependency_overrides[router._CREATE] = admit
    app.dependency_overrides[denied] = reject
    with TestClient(app) as client:
        assert client.get("/projects/operating-workspaces/engineering/departments").status_code == 403
        assert client.post("/projects/departments/" + DEPARTMENT + "/operating-workspaces/engineering",
            json={"expected_revision": 1, "enabled": True}, headers={"Idempotency-Key": "denied"}).status_code == 403
    assert not database[router._DEPARTMENT_EVENTS_COLLECTION].rows


# ARTIFACT: test_engineering_department_designation.py
# VERSION: v1.0.0-DESIGNATION-AUTHORITY-CERT
# AUTHORITY BOUNDARY: Synthetic source/HTTP assertions; no real grants.
# TENANT POSTURE: Canonical exact-tenant records, no fallback.
# FAIL-CLOSED POSTURE: Missing audit, stale revision, denial and foreign scope reject.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
