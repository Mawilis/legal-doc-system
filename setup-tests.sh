#!/usr/bin/env bash
# TITLE: WILSY OS safe test dependency setup
# VERSION: v1.0.0-RETIRED-LEGACY-TEST-REWRITER
# AUTHORITY: Local frontend and test dependency installation only.
# EPITOME: Installs the reviewed root and client lockfiles without rewriting package manifests.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/setup-tests.sh
# COLLABORATION / OWNERSHIP: WILSY OS frontend and Python EOS engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-25
# CHANGELOG: v1.0.0-RETIRED-LEGACY-TEST-REWRITER retires the historical script that overwrote package.json with an obsolete Mocha/React 18 manifest; setup now respects the reviewed lockfiles.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
# SECURITY / PRIVACY POSTURE: Does not write credentials, secrets, tenant data or production configuration.
# TENANT BOUNDARY: No tenant identity or records are accessed.
# AUTHORITY BOUNDARY: Installs frontend and test tooling only; Python EOS owns application and business execution.
# FINANCIAL AUTHORITY BOUNDARY: No financial execution authority; Kennel EOS remains exclusive.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

if [[ ! -f package.json || ! -f package-lock.json || ! -f client/package.json || ! -f client/package-lock.json ]]; then
  echo "Reviewed root/client package manifests and lockfiles are required." >&2
  exit 1
fi

npm ci --include=dev --no-audit --no-fund
npm --prefix client ci --include=dev --no-audit --no-fund

printf '%s\n' "WILSY OS frontend/test dependencies installed from reviewed lockfiles."
printf '%s\n' "Python EOS remains the sole application and business runtime."

# ARTIFACT: setup-tests.sh
# VERSION: v1.0.0-RETIRED-LEGACY-TEST-REWRITER
# AUTHORITY BOUNDARY: Frontend/test dependency installation only.
# TENANT POSTURE: No tenant data or identity authority is accessed.
# FAIL-CLOSED POSTURE: Missing manifests, lockfiles or failed installs stop execution.
# FINANCIAL EXECUTION AUTHORITY: None; Kennel EOS remains exclusive.
# END OF WILSY OS SOVEREIGN ARTIFACT
