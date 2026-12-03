"""TITLE: WILSY OS Thirteen Workforce Surface Source-Emission Certificate
VERSION: v1.4.0-P0-CURRENT-EVIDENCE-SEVEN-GATES
AUTHORITY: Synthetic contract adversarial tests, never real tenant acceptance.
EPITOME: All §2 surfaces require domain emission, canonical EOS work, owner,
         authoritative completion and all seven independently read gates.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_workforce_module_emission_contract.py
COLLABORATION / OWNERSHIP: Universal My Work and source module emitters.
CERTIFICATION / UPDATE DATE: 2026-12-04
CHANGELOG: v1.4.0-P0-CURRENT-EVIDENCE-SEVEN-GATES verifies every gate occurs after completion and source revision never regresses, preserving all 13 surfaces.
HISTORICAL CHANGELOG: v1.3.0-P0-REAL-WORK-COMPLETION-STATE-REQUIRED rejects sources that display status rather than attest actual domain emission, owner assignment and WORK_COMPLETED transition.
HISTORICAL CHANGELOG: v1.2.0-P0-THIRTEEN-MODULE-EVIDENCE-ADVERSARIAL validates all thirteen surface contracts and the exact four mandatory source edges with explicit coverage axes; synthetic tests are not real-tenant certificates.
HISTORICAL CHANGELOG: v1.1.0-P0-FOUR-AXIS-SOURCE-EVIDENCE-CERT denies cross-module source relabeling and independently mismatched role, authority and business-model claims.
HISTORICAL CHANGELOG: v1.0.0-P0-ALL-SURFACE-EVENT-OWNER-COMPLETION-CERT prevents
           UI-only, cross-tenant, false authority and incomplete audit claims.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Synthetic opaque identifiers only.
TENANT BOUNDARY: Exact tenant, authenticated assignee and work ID.
AUTHORITY BOUNDARY: Tests cannot certify production work or authorize funds.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from copy import deepcopy

import pytest

from tools.eos.workspaces.domain.workforce_module_emission_contract import (
    WorkforceSurface, SURFACES, GATES, REQUIRED_LINKS, EVENT_SEMANTICS,
    WorkforceEmissionError, certify_workforce_emission, pending_surfaces,
)

NOW = datetime(2026, 12, 4, 12, tzinfo=timezone.utc)


def proof():
    records = {}
    for i, category in enumerate(REQUIRED_LINKS):
        records[category] = {
            "record_id": f"evidence-{i}", "tenant_id": "tenant-a",
            "work_id": "work-1", "work_type": "CRM_ACCOUNT_ACTION",
            "owner_principal_id": "worker-a", "evidence_type": category,
            "authoritative_transition": EVENT_SEMANTICS[category],
            "surface": "CRM", "role": "EMPLOYEE",
            "authority": "CRM_OWNER", "business_model": "SERVICES",
            "occurred_at": NOW + timedelta(minutes=i),
            "source_origin": "EOS_DURABLE_SOURCE",
            "source_verified": True, "source_revision": 1,
        }
    checks = {
        gate: {
            "accepted": True, "tenant_id": "tenant-a",
            "surface": "CRM", "role": "EMPLOYEE",
            "authority": "CRM_OWNER", "business_model": "SERVICES",
            "work_id": "work-1", "owner_principal_id": "worker-a",
            "acceptance_scope": "P0 CRM worker-owned follow-up",
            "source": "EOS_INDEPENDENT_READBACK",
            "audit_event_id": f"check-{index}",
            "verified_at": NOW + timedelta(minutes=5+index),
        } for index, gate in enumerate(GATES)
    }
    return {
        "tenant_id": "tenant-a", "surface": WorkforceSurface.CRM,
        "work_type": "CRM_ACCOUNT_ACTION", "work_id": "work-1",
        "owner_principal_id": "worker-a",
        "role": "EMPLOYEE", "authority": "CRM_OWNER",
        "business_model": "SERVICES",
        "acceptance_scope": "P0 CRM worker-owned follow-up",
        "evidence": records, "gates": checks,
    }


def test_all_thirteen_surfaces_are_explicit_and_absent_by_default():
    assert len(SURFACES) == 13
    assert len(set(SURFACES)) == 13
    assert pending_surfaces(()) == SURFACES
    assert set(SURFACES) == set(WorkforceSurface)


@pytest.mark.parametrize("surface", list(WorkforceSurface))
def test_all_thirteen_surface_contracts_require_same_four_eos_links(surface):
    data = proof()
    data["surface"] = surface
    for entry in data["evidence"].values():
        entry["surface"] = surface.value
    for entry in data["gates"].values():
        entry["surface"] = surface.value
    certificate = certify_workforce_emission(**data)
    assert certificate.surface == surface
    assert len(certificate.source_evidence_ids) == 4
    assert certificate.role == "EMPLOYEE"
    assert certificate.authority == "CRM_OWNER"
    assert certificate.business_model == "SERVICES"


def test_exact_complete_synthetic_certificate_preserves_four_source_edges():
    data = proof()
    certificate = certify_workforce_emission(**data)
    assert certificate.surface == WorkforceSurface.CRM
    assert certificate.source_event_id == "evidence-0"
    assert certificate.completion_event_id == "evidence-3"
    assert certificate.owner_principal_id == "worker-a"
    assert certificate.source_evidence_ids == tuple(f"evidence-{i}" for i in range(4))
    assert WorkforceSurface.CRM not in pending_surfaces((certificate,))
    assert len(pending_surfaces((certificate,))) == 12


@pytest.mark.parametrize("missing", list(REQUIRED_LINKS))
def test_missing_any_domain_emission_owner_or_completion_link_denied(missing):
    data = proof()
    data["evidence"].pop(missing)
    with pytest.raises(WorkforceEmissionError,
                       match="WORKFORCE_EMISSION_LINKS_INCOMPLETE"):
        certify_workforce_emission(**data)


@pytest.mark.parametrize("missing", list(GATES))
def test_missing_any_seven_gate_denied(missing):
    data = proof()
    data["gates"].pop(missing)
    with pytest.raises(WorkforceEmissionError,
                       match="WORKFORCE_SEVEN_GATES_INCOMPLETE"):
        certify_workforce_emission(**data)


@pytest.mark.parametrize("mutation", [
    {"source_origin": "REACT_STATE"},
    {"source_origin": "SEED"},
    {"source_origin": "SCREENSHOT"},
    {"source_origin": "SERVICE_FILE"},
    {"source_verified": False},
    {"tenant_id": "another-tenant"},
    {"owner_principal_id": "other-worker"},
    {"work_id": "other-work"},
    {"work_type": "WRONG_TYPE"},
    {"source_revision": 0},
])
def test_untrusted_ui_or_wrong_tenant_owner_source_denied(mutation):
    data = proof()
    data["evidence"]["CANONICAL_WORK_ITEM"].update(mutation)
    with pytest.raises(WorkforceEmissionError):
        certify_workforce_emission(**data)


@pytest.mark.parametrize("mutation", [
    {"accepted": False},
    {"source": "DASHBOARD"},
    {"tenant_id": "another-tenant"},
    {"owner_principal_id": "other-worker"},
    {"acceptance_scope": "not-the-scope"},
    {"audit_event_id": ""},
])
def test_independent_gate_readback_must_be_exact(mutation):
    data = proof()
    data["gates"]["PERSISTED_OUTCOME_AUDIT"].update(mutation)
    with pytest.raises(WorkforceEmissionError,
                       match="WORKFORCE_GATE_UNVERIFIED"):
        certify_workforce_emission(**data)


@pytest.mark.parametrize("edge", list(REQUIRED_LINKS))
def test_completion_or_source_event_without_authoritative_transition_denied(edge):
    data = proof()
    data["evidence"][edge]["authoritative_transition"] = "STATUS_DISPLAYED"
    with pytest.raises(WorkforceEmissionError,
                       match="WORKFORCE_SOURCE_EVIDENCE_INVALID"):
        certify_workforce_emission(**data)


def test_cross_source_replay_or_chronology_drift_denied():
    data = proof()
    data["evidence"]["AUTHORITATIVE_COMPLETION_EVENT"]["record_id"] = "evidence-0"
    with pytest.raises(WorkforceEmissionError,
                       match="WORKFORCE_EVENT_LINEAGE_INVALID"):
        certify_workforce_emission(**data)
    data = proof()
    data["evidence"]["DOMAIN_EMISSION_EVENT"]["occurred_at"] = NOW + timedelta(days=1)
    with pytest.raises(WorkforceEmissionError,
                       match="WORKFORCE_EVENT_LINEAGE_INVALID"):
        certify_workforce_emission(**data)


@pytest.mark.parametrize("axis,value", [
    ("surface", "POS"), ("role", "CONTRACTOR"),
    ("authority", "TENANT_OWNER"), ("business_model", "RETAIL"),
])
def test_source_evidence_cannot_certify_other_module_role_or_business_model(axis, value):
    data = proof()
    data["evidence"]["CANONICAL_WORK_ITEM"][axis] = value
    with pytest.raises(WorkforceEmissionError,
                       match="WORKFORCE_SOURCE_EVIDENCE_INVALID"):
        certify_workforce_emission(**data)


def test_crm_evidence_cannot_be_relabelled_as_pos_or_billing_certificate():
    for target in (WorkforceSurface.POS, WorkforceSurface.BILLING):
        data = proof()
        data["surface"] = target
        with pytest.raises(WorkforceEmissionError,
                           match="WORKFORCE_SOURCE_EVIDENCE_INVALID"):
            certify_workforce_emission(**data)


def test_gate_role_or_business_model_drift_denies_even_if_emission_matches():
    data = proof()
    data["gates"]["EFFECTIVE_CAPACITY_IAM"]["business_model"] = "RETAIL"
    with pytest.raises(WorkforceEmissionError,
                       match="WORKFORCE_GATE_UNVERIFIED"):
        certify_workforce_emission(**data)


def test_completion_cannot_be_certified_by_earlier_independent_gate_readback():
    data = proof()
    data["gates"]["PERSISTED_OUTCOME_AUDIT"]["verified_at"] = NOW + timedelta(minutes=2)
    with pytest.raises(WorkforceEmissionError, match="WORKFORCE_GATE_UNVERIFIED"):
        certify_workforce_emission(**data)


@pytest.mark.parametrize("gate", list(GATES))
def test_each_of_seven_gates_requires_post_completion_readback(gate):
    data = proof()
    data["gates"][gate]["verified_at"] = NOW - timedelta(seconds=1)
    with pytest.raises(WorkforceEmissionError, match="WORKFORCE_GATE_UNVERIFIED"):
        certify_workforce_emission(**data)


def test_source_revisions_never_regress_between_emission_and_completion():
    data = proof()
    data["evidence"]["DOMAIN_EMISSION_EVENT"]["source_revision"] = 5
    data["evidence"]["CANONICAL_WORK_ITEM"]["source_revision"] = 4
    with pytest.raises(WorkforceEmissionError, match="WORKFORCE_EVENT_LINEAGE_INVALID"):
        certify_workforce_emission(**data)


def test_monotonically_advanced_source_revision_can_pass_without_fake_gates():
    data = proof()
    for revision, kind in enumerate(REQUIRED_LINKS, 1):
        data["evidence"][kind]["source_revision"] = revision
    cert = certify_workforce_emission(**data)
    assert cert.completion_event_id == "evidence-3"


def test_generic_global_claims_do_not_certify_module_or_role():
    for scope in ("ALL", "ANY", "GLOBAL", "PRODUCTION_READY"):
        data = proof()
        data["acceptance_scope"] = scope
        with pytest.raises(WorkforceEmissionError,
                           match="WORKFORCE_CERTIFICATE_SCOPE_TOO_BROAD"):
            certify_workforce_emission(**data)


# ARTIFACT: tests/unit/test_workforce_module_emission_contract.py
# VERSION: v1.4.0-P0-CURRENT-EVIDENCE-SEVEN-GATES
# AUTHORITY BOUNDARY: Synthetic adversarial checks only; no live signoff.
# TENANT POSTURE: Strict exact source tenant/work/worker.
# FAIL-CLOSED POSTURE: No source event, completion or gate => no certificate.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
