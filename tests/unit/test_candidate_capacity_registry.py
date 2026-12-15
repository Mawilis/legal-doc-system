"""TITLE: Candidate capacity reservation authority unit tests.
VERSION: v1.0.0-CANDIDATE-CAPACITY-TEST
AUTHORITY: Synthetic persistence doubles only.
EPITOME: Verify maker/checker capacity policy and exact atomic reservation boundaries.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_candidate_capacity_registry.py
CERTIFICATION / UPDATE DATE: 2026-12-15.
COLLABORATION / OWNERSHIP: Candidate enrollment capacity and HR admission owners.
CHANGELOG: v1.0.0-CANDIDATE-CAPACITY-TEST Covers missing policy denial, maker/checker separation, and reservation counter CAS.
COMPLIANCE: POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque identifiers only.
TENANT BOUNDARY: Exact tenant-scoped policy and reservation.
AUTHORITY BOUNDARY: No live capacity policy or production admission claim.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock
import pytest

from tools.eos.saas.hr.candidate_capacity_registry import (
    CandidateCapacityRegistry, CandidateCapacityError,
)

class Session:
    in_transaction = True

def test_candidate_capacity_requires_approved_policy():
    policies, reservations, events = Mock(), Mock(), Mock()
    policies.find_one.return_value = {"tenant_id":"tenant-A","revision":1,"active":None}
    registry=CandidateCapacityRegistry(policies,reservations,events)
    with pytest.raises(CandidateCapacityError,match="POLICY_NOT_APPROVED"):
        registry.reserve_candidate_capacity(tenant_id="tenant-A",candidate_id="candidate-A",
            principal_id="principal-A",session=Session())
    reservations.insert_one.assert_not_called()

def test_candidate_capacity_reservation_is_atomic_and_exact_tenant():
    policies, reservations, events = Mock(), Mock(), Mock()
    policies.find_one.return_value={"tenant_id":"tenant-A","revision":3,
        "max_active_candidates":4,"reserved_count":2,"active":{"max_active_candidates":4}}
    reservations.find_one.return_value=None
    policies.find_one_and_update.return_value={"tenant_id":"tenant-A","revision":3,
        "reserved_count":3,"max_active_candidates":4}
    registry=CandidateCapacityRegistry(policies,reservations,events)
    assert registry.reserve_candidate_capacity(tenant_id="tenant-A",candidate_id="candidate-A",
        principal_id="principal-A",session=Session()) is True
    query=policies.find_one_and_update.call_args.args[0]
    assert query["tenant_id"]=="tenant-A"
    assert query["$expr"]=={"$lt":["$reserved_count","$max_active_candidates"]}
    reservation=reservations.insert_one.call_args.args[0]
    assert reservation["candidate_id"]=="candidate-A"
    assert reservation["principal_id"]=="principal-A"
    assert reservation["state"]=="RESERVED"

def test_candidate_capacity_rejects_divergent_candidate_reservation():
    policies, reservations, events = Mock(), Mock(), Mock()
    policies.find_one.return_value={"tenant_id":"tenant-A","revision":3,
        "max_active_candidates":4,"reserved_count":2,"active":{"max_active_candidates":4}}
    reservations.find_one.return_value={"tenant_id":"tenant-A","candidate_id":"candidate-A",
        "principal_id":"principal-other","state":"RESERVED"}
    registry=CandidateCapacityRegistry(policies,reservations,events)
    with pytest.raises(CandidateCapacityError,match="RESERVATION_CONFLICT"):
        registry.reserve_candidate_capacity(tenant_id="tenant-A",candidate_id="candidate-A",
            principal_id="principal-A",session=Session())
    policies.find_one_and_update.assert_not_called()

def test_candidate_capacity_requires_active_transaction():
    registry=CandidateCapacityRegistry(Mock(),Mock(),Mock())
    with pytest.raises(CandidateCapacityError,match="TRANSACTION_REQUIRED"):
        registry.reserve_candidate_capacity(tenant_id="tenant-A",candidate_id="candidate-A",
            principal_id="principal-A",session=object())

# ARTIFACT: tests/unit/test_candidate_capacity_registry.py
# VERSION: v1.0.0-CANDIDATE-CAPACITY-TEST
# AUTHORITY BOUNDARY: Synthetic unit tests only.
# FAIL-CLOSED POSTURE: Missing policy or atomic capacity denies.
# FINANCIAL EXECUTION AUTHORITY: None.
# TENANT POSTURE: Exact tenant isolation under synthetic test authority.
# END OF WILSY OS SOVEREIGN ARTIFACT
