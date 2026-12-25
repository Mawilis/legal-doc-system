"""WILSY OS Python-only local development runtime contract certificate.
TITLE: Python-only EOS Development Stack Contract
VERSION: v1.0.1-PYTHON-ONLY-DEV-STACK
AUTHORITY: Wilsy OS Core Governance
EPITOME: Certifies that local development starts Python EOS and Vite only,
         routes application API traffic directly to EOS, and gates the client
         on authenticated persistence readiness.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_python_only_dev_stack_contract.py
COLLABORATION / OWNERSHIP: Local runtime orchestration, Vite transport and EOS authentication owners.
CERTIFICATION / UPDATE DATE: 2026-12-25
CHANGELOG: v1.0.1-PYTHON-ONLY-DEV-STACK adds complete sovereign artifact metadata without changing
           the Python-only runtime assertions.
CHANGELOG: v1.0.0 pins the canonical npm dev launcher, direct Vite-to-EOS
           transport and authentication-persistence gate.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: Static source inspection only; no credentials,
                            environment values, tenant data or database rows
                            are read.
TENANT BOUNDARY: No tenant identity, membership or tenant data is accessed.
AUTHORITY BOUNDARY: Static development-runtime contract only; no IAM or
                    business authority is created.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS remains exclusive.
FAIL-CLOSED POSTURE: Vite cannot start before canonical EOS authentication
                     persistence readiness succeeds.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_npm_dev_starts_the_python_only_eos_launcher() -> None:
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    assert package["scripts"]["dev"] == "bash scripts/start-dev-stack.sh"

    launcher = (ROOT / "scripts/start-dev-stack.sh").read_text(encoding="utf-8")
    assert "uvicorn tools.eos.api.server:app" in launcher
    assert 'AUTH_READY_URL="http://${LOOPBACK}:9095/api/auth/ready"' in launcher
    assert "READY_TIMEOUT_SECONDS=180" in launcher
    assert "AUTH_READY_TIMEOUT_SECONDS=30" in launcher
    assert "# VERSION: v1.6.0-BOUNDED-DB-STARTUP-RETRY" in launcher
    assert 'is_ready "$AUTH_READY_URL"' in launcher
    assert "server:start" not in launcher
    assert "Node API BFF" not in launcher


def test_vite_routes_application_api_directly_to_python_eos() -> None:
    source = (ROOT / "client/vite.config.js").read_text(encoding="utf-8")
    assert "target: 'http://127.0.0.1:9095'" in source
    assert "target: 'http://localhost:4000'" not in source
    assert "target: 'http://localhost:4000'," not in source


def test_login_uses_the_shared_platform_identity_and_pos_workspace_exists() -> None:
    login = (ROOT / "client/src/components/auth/SovereignLogin.jsx").read_text(encoding="utf-8")
    assert "WILSY_PLATFORM_LOGO_SRC" in login
    assert "assets/logo/wilsy.jpeg" not in login
    assert (ROOT / "client/src/components/pos/POSWorkspace.jsx").is_file()


# ARTIFACT: tests/unit/test_python_only_dev_stack_contract.py
# VERSION: v1.0.1-PYTHON-ONLY-DEV-STACK
# AUTHORITY BOUNDARY: Static development-runtime contract only.
# TENANT POSTURE: No tenant identity or tenant data is accessed or mutated.
# FAIL-CLOSED POSTURE: Vite cannot start before EOS authentication persistence is ready.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
