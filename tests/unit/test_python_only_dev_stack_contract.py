"""Certify that local WILSY OS development runs Python EOS only.
VERSION: v1.0.0-PYTHON-ONLY-DEV-STACK
CHANGELOG: Pins the canonical npm dev launcher, direct Vite-to-EOS transport,
and authentication-persistence gate; prevents reintroduction of the Node BFF
into the local WILSY OS runtime.
AUTHORITY BOUNDARY: Static development-runtime contract only.
TENANT BOUNDARY: No tenant data is accessed or mutated.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS remains exclusive.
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
# VERSION: v1.0.0-PYTHON-ONLY-DEV-STACK
# AUTHORITY BOUNDARY: Static development-runtime contract only.
# FAIL-CLOSED POSTURE: Vite cannot start before EOS authentication persistence is ready.
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
# END OF WILSY OS SOVEREIGN ARTIFACT
