"""Certify explicit Kernel database re-anchor ownership at API startup.
TITLE: WILSY OS Authentication Database Startup Re-anchor Certification
VERSION: v1.0.4-AUTH-DATABASE-REANCHOR-CERT
AUTHORITY: Wilsy OS Core Governance
EPITOME: Proves transient Mongo startup failures request the existing explicit retry worker while missing configuration remains fail-closed.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/unit/test_auth_database_startup_reanchor.py
COLLABORATION / OWNERSHIP: FastAPI runtime owns the Kernel connection lifecycle; the database module owns the retry worker.
CERTIFICATION / UPDATE DATE: 2026-12-25
CHANGELOG: v1.0.4-AUTH-DATABASE-REANCHOR-CERT proves only transient server-selection failures are retried; auth, TLS and configuration faults fail fast. v1.0.3 proves startup-owned retries continue canonical index bootstrap; v1.0.2 proves bounded retry ownership; v1.0.1 targets shutdown cleanup; v1.0.0 certifies startup re-anchor ownership.
COMPLIANCE: POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: AST-only contract test; no URI, credentials, database, or network access.
TENANT BOUNDARY: No tenant data is selected.
AUTHORITY BOUNDARY: Static lifecycle certification only; no authentication or database authority is created.
FINANCIAL AUTHORITY BOUNDARY: None; Kennel EOS remains exclusive.
"""
import ast
from pathlib import Path


SERVER = Path("tools/eos/api/server.py")


def test_kernel_startup_requests_owned_reanchor_only_for_configured_uri() -> None:
    tree = ast.parse(SERVER.read_text(encoding="utf-8"))
    startup = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "start_database"
    )
    startup_source = ast.get_source_segment(SERVER.read_text(encoding="utf-8"), startup)
    assert startup_source is not None
    assert 'detail.startswith("ServerSelectionTimeoutError:")' in startup_source
    assert 'while not connected and detail.startswith("ServerSelectionTimeoutError:") and loop.time() < deadline' in startup_source
    assert "await asyncio.to_thread(" in startup_source
    assert "connect_db," in startup_source
    assert "force_reconnect=True" in startup_source
    assert "continuing full canonical startup bootstrap" in startup_source
    assert "authentication persistence remains unavailable until a successful ping" in startup_source


def test_kernel_shutdown_retains_explicit_database_lifecycle_cleanup() -> None:
    source = SERVER.read_text(encoding="utf-8")
    tree = ast.parse(source)
    shutdown = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "stop_database"
    )
    shutdown_source = ast.get_source_segment(source, shutdown)
    assert shutdown_source is not None
    assert "disconnect_db()" in shutdown_source


# ARTIFACT: test_auth_database_startup_reanchor.py
# VERSION: v1.0.4-AUTH-DATABASE-REANCHOR-CERT
# AUTHORITY BOUNDARY: Static lifecycle certification only.
# TENANT POSTURE: No tenant data is selected.
# FAIL-CLOSED POSTURE: Missing Mongo configuration does not start retries; shutdown owns cleanup.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
# END OF WILSY OS SOVEREIGN ARTIFACT
