"""TITLE: WILSY HR10 offer approval policy work graph tests.
VERSION: v1.1.0-HR10-OWNER-COMPENSATING-REVIEW
AUTHORITY: WILSY OS Core Governance.
EPITOME: Validate source-coupled offer checker route, maker-checker isolation,
         exact-tenant work edges and immutable decision evidence.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_offer_approval_work_graph.py
COLLABORATION / OWNERSHIP: Pure graph persistence tests with synthetic tenants.
CERTIFICATION / UPDATE DATE: 2026-11-29.
CHANGELOG:
  v1.1.0-HR10-OWNER-COMPENSATING-REVIEW certifies canonical WILSY Owner
  approval when Owner prepared the first-hire offer; customer maker-checker
  remains strictly distinct-principal.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Work graph event fields contain no offer terms or PII.
TENANT BOUNDARY: Every lookup and mutation includes exact tenant.
AUTHORITY BOUNDARY: Graph is not a permission or hiring-decision authority.
FINANCIAL AUTHORITY BOUNDARY: No financial mutation.
"""
from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace
from copy import deepcopy

import pytest

from tools.eos.auth.workspace_bootstrap_projection import WILSY_COMPANY_TENANT_ID
from tools.eos.saas.hr.offer_approval_work_graph import (
    OfferApprovalWorkGraph, OfferApprovalGraphConflict, policy_capacity,
)

TENANT = "synthetic-customer-tenant"
MAKER = "synthetic-hiring-maker"
CHECKER = "synthetic-independent-director"
TIME = datetime(2026, 11, 29, tzinfo=timezone.utc)


class _Cursor:
    """Exact predicate collection cursor with deterministic sorting."""

    def __init__(self, rows):
        self.rows = rows

    def sort(self, keys):
        for field, order in reversed(keys):
            self.rows.sort(key=lambda item: item[field], reverse=order < 0)
        return self

    def limit(self, limit):
        self.rows = self.rows[:limit]
        return self

    def __iter__(self):
        return iter(self.rows)


class _Collection:
    """Mongo-shaped synthetic double for scoped current/event writes."""

    def __init__(self):
        self.rows = []
        self.indexes = []

    def create_index(self, keys, **kwargs):
        self.indexes.append((keys, kwargs))

    def insert_one(self, row, *, session):
        assert session is not None
        self.rows.append(deepcopy(row))

    def find_one(self, scope, *, session):
        assert session is not None
        return next((deepcopy(row) for row in self.rows if all(
            row.get(key) == value for key, value in scope.items()
        )), None)

    def update_one(self, scope, mutation, *, session):
        assert session is not None
        for row in self.rows:
            if all(row.get(key) == value for key, value in scope.items()):
                row.update(deepcopy(mutation["$set"]))
                return SimpleNamespace(matched_count=1)
        return SimpleNamespace(matched_count=0)

    def find(self, scope, projection, *, session):
        assert session is not None
        return _Cursor([
            {key: deepcopy(value) for key, value in row.items()
             if projection.get(key) is not False and key != "_id"}
            for row in self.rows if all(row.get(key) == value for key, value in scope.items())
        ])


def _graph():
    current, events = _Collection(), _Collection()
    OfferApprovalWorkGraph.ensure_indexes(current, events)
    return OfferApprovalWorkGraph(current, events), current, events, object()


def _submitted(graph, tx, tenant=TENANT):
    return graph.submitted(
        tenant_id=tenant, offer_id="OFF-SYNTHETIC-1", source_revision=2,
        maker_principal_id=MAKER, occurred_at=TIME, session=tx,
    )


def _decide(graph, tx, **kwargs):
    return graph.decided(
        tenant_id=TENANT, offer_id="OFF-SYNTHETIC-1",
        source_revision=3, maker_principal_id=MAKER,
        checker_principal_id=CHECKER,
        checker_business_role="tenant_hr_director",
        approved=True, reason="Independent role-appropriate acceptance",
        original_submitted_at=TIME, session=tx, **kwargs,
    )


def test_owner_vs_customer_checker_policy_is_explicit_and_not_a_grant():
    """Canonical company has separate Owner policy; customers use HR Director."""
    assert policy_capacity(WILSY_COMPANY_TENANT_ID) == "tenant_owner"
    assert policy_capacity(TENANT) == "tenant_hr_director"


def test_canonical_owner_can_record_explicit_compensating_review_of_own_first_hire_offer():
    """Canonical organisation Owner may approve own prepared first-hire offer."""
    graph, current, events, tx = _graph()
    owner = "synthetic-wilsy-owner"
    graph.submitted(
        tenant_id=WILSY_COMPANY_TENANT_ID, offer_id="OFF-FIRST-HIRE",
        source_revision=2, maker_principal_id=owner,
        occurred_at=TIME, session=tx,
    )
    graph.decided(
        tenant_id=WILSY_COMPANY_TENANT_ID, offer_id="OFF-FIRST-HIRE",
        source_revision=3, maker_principal_id=owner,
        checker_principal_id=owner, checker_business_role="tenant_owner",
        approved=True, reason="Owner review of the organisation's first hire",
        original_submitted_at=TIME, session=tx,
    )
    assert current.rows[0]["status"] == "APPROVED"
    assert current.rows[0]["approval_mode"] == "OWNER_COMPENSATING_REVIEW"
    assert events.rows[-1]["approval_mode"] == "OWNER_COMPENSATING_REVIEW"


def test_pending_route_and_decision_complete_existing_source_work():
    """Pending item targets checker and decision writes a single immutable event."""
    graph, current, events, tx = _graph()
    route = _submitted(graph, tx)
    assert route["approver_capacity"] == "tenant_hr_director"
    assert route["source_revision"] == 2
    assert route["status"] == "PENDING"
    assert graph.pending(
        tenant_id=TENANT, checker_business_role="tenant_hr_director",
        limit=10, session=tx,
    )[0]["work_id"] == route["work_id"]
    assert graph.pending(
        tenant_id=TENANT, checker_business_role="tenant_hr_director",
        limit=10, session=tx,
    )[0].get("maker_principal_id") is None
    _decide(graph, tx)
    assert current.rows[0]["status"] == "APPROVED"
    assert current.rows[0]["source_revision"] == 3
    assert len(events.rows) == 2
    assert "gross_compensation_minor" not in repr(current.rows)
    assert "candidate_profile_reference" not in repr(events.rows)


def test_wrong_checker_capacity_and_maker_checker_violation_fail_closed():
    """No HR manager self-approval or check by non-routed capacity."""
    graph, current, events, tx = _graph()
    _submitted(graph, tx)
    with pytest.raises(OfferApprovalGraphConflict) as error:
        graph.decided(
            tenant_id=TENANT, offer_id="OFF-SYNTHETIC-1", source_revision=3,
            maker_principal_id=MAKER, checker_principal_id=CHECKER,
            checker_business_role="tenant_hr_manager", approved=True,
            reason="No role eligibility", original_submitted_at=TIME, session=tx,
        )
    assert error.value.code == "OFFER_WORK_GRAPH_CHECKER_CAPACITY_DENIED"
    with pytest.raises(OfferApprovalGraphConflict):
        graph.decided(
            tenant_id=TENANT, offer_id="OFF-SYNTHETIC-1", source_revision=3,
            maker_principal_id=MAKER, checker_principal_id=MAKER,
            checker_business_role="tenant_hr_director", approved=True,
            reason="Self-decision", original_submitted_at=TIME, session=tx,
        )
    assert current.rows[0]["status"] == "PENDING"
    assert len(events.rows) == 1


def test_legacy_source_adoption_is_at_decision_and_not_backdated():
    """Pending evidence for old source emerges only in its decision transaction."""
    graph, current, events, tx = _graph()
    _decide(graph, tx)
    assert current.rows[0]["origin"] == "LEGACY_RECONCILED_ON_DECISION"
    assert current.rows[0]["submitted_at"] == TIME
    assert current.rows[0]["status"] == "APPROVED"
    assert len(events.rows) == 2


# ARTIFACT: tests/unit/test_offer_approval_work_graph.py
# VERSION: v1.1.0-HR10-OWNER-COMPENSATING-REVIEW
# AUTHORITY BOUNDARY: Only graph persistence invariants; no IAM grants.
# TENANT POSTURE: Exact-tenant maker/checker route tests.
# FAIL-CLOSED POSTURE: Unrouted actors and invalid source revisions reject.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
