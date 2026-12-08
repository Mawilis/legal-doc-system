"""WILSY OS production authority startup fail-closed certification.

TITLE: EOS Production Operating Authority Readiness Tests
VERSION: v1.2.1-PRODUCTION-MONGO-CLIENT-NEGATIVE-CERT
AUTHORITY: Python EOS composition only; no IAM grants or external provider claims.
EPITOME: Certify that production refuses absent System Services and Legal audit
         runtime authorities while nonproduction remains diagnostically available.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_eos_production_operating_authority_startup.py
COLLABORATION / OWNERSHIP: EOS server, System Services, Legal reconciliation.
CERTIFICATION / UPDATE DATE: 2026-12-07
CHANGELOG: v1.2.1-PRODUCTION-MONGO-CLIENT-NEGATIVE-CERT adds missing canonical Mongo client/session negative test, covering independent database and client absence.
HISTORICAL CHANGELOG: v1.2.0-PRODUCTION-MONGO-BOOTSTRAP-NEGATIVE-CERT rejects failed production MongoDB bootstrap and preserves nonproduction diagnostics.
HISTORICAL CHANGELOG: v1.1.1-DEPLOYMENT-REGEX-MATCH-CERT validates the required platform workforce scope Secret binding.
HISTORICAL CHANGELOG: v1.1.0-DEPLOYMENT-SCOPE-SECRET-NEGATIVE-CERT requires production deployment to bind platform workforce authority to an explicit deployment-owned Secret.
HISTORICAL CHANGELOG: v1.0.0-EXACT-SOURCE-AUTHORITY-STARTUP-CERT denies missing, false or partially bound source authorities without substituting tenant defaults.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Synthetic state only, no URI/secret or live user data.
TENANT BOUNDARY: Gate cannot issue principal or tenant membership authority.
AUTHORITY BOUNDARY: Verifies composition, not business command authorization.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""

from __future__ import annotations

from pathlib import Path
import re
from types import SimpleNamespace

import pytest

from tools.eos.api.server import (
    require_production_canonical_database,
    require_production_operating_authorities,
)


def _state(
    *,
    system_ready: object = True,
    response_ready: object = True,
    reconciliation: object = None,
    audit_client: object = None,
) -> SimpleNamespace:
    """Return synthetic composition state without real providers or permissions."""
    return SimpleNamespace(
        system_services_authority_ready=system_ready,
        system_services_response_indexes_ready=response_ready,
        legal_evidence_provider_readonly_reconciliation_composition=(
            object() if reconciliation is None else reconciliation
        ),
        legal_evidence_provider_readonly_reconciliation_audit_client=(
            object() if audit_client is None else audit_client
        ),
    )


@pytest.mark.parametrize("state", [SimpleNamespace(), _state(system_ready=False)])
def test_nonproduction_retains_unavailable_source_diagnostics(state: SimpleNamespace) -> None:
    """Nonproduction may start for diagnostics but cannot invent authority."""
    require_production_operating_authorities(production_mode=False, state=state)


@pytest.mark.parametrize("scope", [None, False, "", 0])
def test_production_rejects_unverified_system_authority(scope: object) -> None:
    """Only exact successful source composition is sufficient."""
    with pytest.raises(RuntimeError, match="^PRODUCTION_SYSTEM_SERVICES_AUTHORITY_NOT_READY$"):
        require_production_operating_authorities(
            production_mode=True, state=_state(system_ready=scope)
        )


@pytest.mark.parametrize("response", [None, False, "", 0])
def test_production_rejects_missing_response_authority(response: object) -> None:
    """System Services queue readiness is not response decision readiness."""
    with pytest.raises(RuntimeError, match="^PRODUCTION_SYSTEM_SERVICES_AUTHORITY_NOT_READY$"):
        require_production_operating_authorities(
            production_mode=True, state=_state(response_ready=response)
        )


@pytest.mark.parametrize(
    "missing",
    ["legal_evidence_provider_readonly_reconciliation_composition",
     "legal_evidence_provider_readonly_reconciliation_audit_client"],
)
def test_production_denies_partial_legal_audit_composition(missing: str) -> None:
    """No business Mongo URI or synthetic audit client is substituted."""
    state = _state()
    setattr(state, missing, None)
    with pytest.raises(RuntimeError, match="^PRODUCTION_LEGAL_RECONCILIATION_NOT_READY$"):
        require_production_operating_authorities(production_mode=True, state=state)


def test_production_denies_unconfigured_runtime_without_credential_details() -> None:
    """An absent deployment contract emits a fixed error, not secret material."""
    with pytest.raises(RuntimeError, match="^PRODUCTION_SYSTEM_SERVICES_AUTHORITY_NOT_READY$"):
        require_production_operating_authorities(
            production_mode=True, state=SimpleNamespace()
        )


@pytest.mark.parametrize(
    "connected,database,client",
    [
        (False, None, None), (False, object(), object()),
        (True, None, object()), (None, object(), object()),
        (True, object(), None),
    ],
)
def test_production_rejects_missing_canonical_database(
    connected: object, database: object, client: object
) -> None:
    """A production API cannot start with a false connection or absent source DB."""
    with pytest.raises(RuntimeError, match="^PRODUCTION_CANONICAL_DATABASE_NOT_READY$"):
        require_production_canonical_database(
            production_mode=True, connected=connected, database=database,
            client=client,
        )


def test_nonproduction_can_report_database_unavailable_without_claiming_ready() -> None:
    """Preserve synthetic smoke diagnostics, not production readiness."""
    require_production_canonical_database(
        production_mode=False, connected=False, database=None, client=None,
    )


def test_production_accepts_exact_successful_canonical_database_binding() -> None:
    """Successful binding is necessary, not a tenant admission or work grant."""
    require_production_canonical_database(
        production_mode=True, connected=True, database=object(), client=object(),
    )


def test_production_manifest_requires_explicit_workforce_scope_secret() -> None:
    """The production workload must bind scope from an approved Secret."""
    manifest = Path("k8s/eos-api-production.yaml").read_text(encoding="utf-8")
    binding = re.compile(
        r"- name: WILSY_PLATFORM_WORKFORCE_SCOPE_ID\s+"
        r"valueFrom:\s+secretKeyRef:\s+"
        r"name: wilsy-eos-runtime-secrets\s+"
        r"key: platform-workforce-scope-id(?:\s|$)"
    )
    assert binding.search(manifest), "Missing mandatory platform scope Secret binding"
    example = Path("k8s/eos-api-runtime-authority.example.yaml").read_text(encoding="utf-8")
    assert 'platform-workforce-scope-id: ""' in example
    assert "WILSY_PLATFORM_WORKFORCE_SCOPE_ID" not in example, (
        "Example must contain only the blank Secret key, not a guessed environment value"
    )


def test_production_accepts_only_fully_bound_components_without_granting_iam() -> None:
    """Composition readiness is permitted, while tenant execution stays in EOS."""
    require_production_operating_authorities(production_mode=True, state=_state())


# ARTIFACT: tests/unit/test_eos_production_operating_authority_startup.py
# VERSION: v1.2.1-PRODUCTION-MONGO-CLIENT-NEGATIVE-CERT
# AUTHORITY BOUNDARY: Source composition readiness only, never grants IAM.
# TENANT POSTURE: Synthetic state, no cross-tenant execution or data.
# FAIL-CLOSED POSTURE: Absent or partial production authorities deny startup.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
