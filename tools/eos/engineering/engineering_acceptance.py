"""
TITLE: WILSY OS Engineering Local Acceptance Orchestrator.
VERSION: v1.4.0-CONSISTENT-ACCEPTANCE-ARTIFACT-VERSION
AUTHORITY: WILSY OS Core Governance.
EPITOME: Execute every allowlisted synthetic module test, optionally attest
  dedicated disposable replica-set integration, and produce a truthful run bundle.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tools/eos/engineering/engineering_acceptance.py
COLLABORATION / OWNERSHIP: EOS Engineering tests retain source authority.
CERTIFICATION / UPDATE DATE: 2026-12-08.
CHANGELOG: v1.4.0-CONSISTENT-ACCEPTANCE-ARTIFACT-VERSION aligns runtime evidence version with the sovereign header and seal; preserves strict source stability and test outcomes.
HISTORICAL CHANGELOG: v1.3.1-EXPLICIT-SOURCE-FAILURE-REASON emits a source-revision gate failure in the same manifest failed_suites list rather than reporting FAILED without a corresponding reason.
CHANGELOG: v1.3.0-START-END-SOURCE-IMMUTABILITY requires the same clean tracked Git tree before and after all local suites, preventing a pass on sources altered mid-run; an unverified source fails the full acceptance result.
CHANGELOG: v1.2.0-REVISION-BOUND-SUITE-MANIFEST records exact Git HEAD and tracked-source cleanliness during the local synthetic run; neither fact implies deployment or authorization.
CHANGELOG: v1.1.0-SYNTHETIC-FULL-MODULE-ACCEPTANCE includes source-owned Hiring React client suite in the same nonproduction acceptance manifest, with fail-closed missing dependency or failed test evidence and no live database calls.
CHANGELOG: v1.0.1-REPOSITORY-DIRECT-EXECUTION restores canonical import resolution when invoked as a script on the Mac.
HISTORICAL CHANGELOG: v1.0.0-ENGINEERING-ONE-COMMAND-ACCEPTANCE orchestrates exact
  source suites, verifies actual test outcomes, and records content digests.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; SOC 2 CC7.2.
SECURITY / PRIVACY POSTURE: No external API access, secrets or synthetic PII.
TENANT BOUNDARY: No production tenant; Mongo requires a disposable loopback RS.
AUTHORITY BOUNDARY: Reports cannot authorize deployment, offers or onboarding.
FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from uuid import uuid4

# When invoked by its absolute file path from macOS, Python inserts only this
# script directory. Explicitly restore the verified repository root for imports.
ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.eos.engineering import isolated_verification_runner as lab

VERSION = "v1.4.0-CONSISTENT-ACCEPTANCE-ARTIFACT-VERSION"
MONGO_SCRIPT = ROOT / "tools/eos/engineering/run_isolated_mongo_verification.sh"
OUTPUT_ROOT = Path(tempfile.gettempdir()) / "wilsy-engineering-acceptance"


def _source_revision() -> tuple[str, bool]:
    """Read the bounded Git source identity without inferring certification."""
    safe_env = {key: os.environ[key] for key in ("PATH", "HOME") if os.environ.get(key)}
    try:
        revision = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, env=safe_env,
            capture_output=True, text=True, timeout=5, check=False,
        )
        if revision.returncode != 0:
            return "UNVERIFIED", False
        commit = str(revision.stdout or "").strip()
        if len(commit) != 40 or any(ch not in "0123456789abcdef" for ch in commit):
            return "UNVERIFIED", False
        status = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            cwd=ROOT, env=safe_env, capture_output=True, text=True,
            timeout=5, check=False,
        )
        return commit, status.returncode == 0 and not str(status.stdout or "").strip()
    except (OSError, subprocess.TimeoutExpired, AttributeError):
        return "UNVERIFIED", False


def _persist(directory: Path, name: str, value: dict) -> None:
    output = directory / name
    output.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    output.chmod(0o600)


def _read_mongo_report(run_start: datetime) -> dict:
    report_path = Path(tempfile.gettempdir()) / "wilsy-engineering-verification" / "interview-mongo.json"
    # A stale prior report is never evidence for the current command.
    if not report_path.is_file():
        raise ValueError("ENGINEERING_MONGO_REPORT_MISSING")
    result = json.loads(report_path.read_text(encoding="utf-8"))
    started = datetime.fromisoformat(str(result.get("started_at")))
    if started < run_start or result.get("suite") != "interview-mongo":
        raise ValueError("ENGINEERING_MONGO_REPORT_STALE_OR_INVALID")
    return result


def execute(*, include_mongo: bool = False) -> tuple[dict, Path]:
    """Run every registered isolated suite and publish exact-source evidence.

    This owns test processes and private temporary evidence only. Source
    changes, skipped checks and unavailable infrastructure fail acceptance.
    No tenant business command, durable replay or financial grant is issued.
    """
    if os.environ.get("WILSY_ENGINEERING_TEST_MODE") != "isolated":
        raise lab.EngineeringLabDenied("ENGINEERING_ISOLATION_ACK_REQUIRED")
    if os.environ.get("ENV", "").lower() == "production" or os.environ.get("WILSY_ENV", "").lower() == "production":
        raise lab.EngineeringLabDenied("ENGINEERING_PRODUCTION_ENV_DENIED")
    started = datetime.now(timezone.utc)
    source_revision, tracked_tree_clean = _source_revision()
    directory = OUTPUT_ROOT / ("run-" + uuid4().hex)
    directory.mkdir(parents=True, mode=0o700)
    reports: dict[str, dict] = {}
    suites = {**lab.SUITES, **lab.CLIENT_SUITES}
    for name in suites:
        if name == "interview-mongo":
            continue
        try:
            report = lab.execute(name)
        except Exception as error:
            report = {
                "suite": name,
                "result": "FAILED",
                "reason": type(error).__name__,
                "production_certified": False,
            }
        reports[name] = report
        _persist(directory, name + ".json", report)

    if include_mongo:
        before = datetime.now(timezone.utc)
        if not MONGO_SCRIPT.is_file():
            reports["interview-mongo"] = {"suite": "interview-mongo", "result": "FAILED",
                "reason": "ISOLATED_MONGO_SCRIPT_MISSING", "production_certified": False}
        else:
            environment = {
                key: os.environ[key]
                for key in ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR")
                if os.environ.get(key)
            }
            environment.update({
                "ENV": "test",
                "WILSY_ENV": "test",
                "WILSY_ENGINEERING_TEST_MODE": "isolated",
                "WILSY_ENGINEERING_PYTHON": sys.executable,
            })
            try:
                result = subprocess.run(
                    ["bash", str(MONGO_SCRIPT), "--suite", "interview-mongo"],
                    cwd=ROOT, env=environment, text=True, capture_output=True,
                    timeout=360, check=False,
                )
                try:
                    report = _read_mongo_report(before)
                    if result.returncode != 0:
                        report["result"] = "FAILED"
                except (ValueError, OSError, KeyError):
                    report = {"suite": "interview-mongo", "result": "FAILED",
                              "reason": "CURRENT_MONGO_EVIDENCE_UNAVAILABLE", "production_certified": False}
            except subprocess.TimeoutExpired:
                report = {"suite": "interview-mongo", "result": "FAILED",
                          "reason": "ISOLATED_MONGO_TIMEOUT", "production_certified": False}
            reports["interview-mongo"] = report
        _persist(directory, "interview-mongo.json", reports["interview-mongo"])

    end_revision, end_tree_clean = _source_revision()
    source_stable = (
        source_revision != "UNVERIFIED"
        and source_revision == end_revision
        and tracked_tree_clean is True
        and end_tree_clean is True
    )
    required = [name for name in suites if include_mongo or name != "interview-mongo"]
    failed = [
        name for name in required
        if reports.get(name, {}).get("result") != "PASSED"
        or reports.get(name, {}).get("production_certified") is not False
        or not reports.get(name, {}).get("evidence_sha3_512")
    ]
    if not source_stable:
        failed.append("source-revision")
    digest_values = {name: reports[name].get("evidence_sha3_512") for name in required}
    digest = hashlib.sha3_512(
        json.dumps(digest_values, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    manifest = {
        "schema": "WILSY-ENGINEERING-ACCEPTANCE/V1",
        "source_revision": source_revision if source_stable else "UNVERIFIED",
        "tracked_tree_clean": source_stable,
        "version": VERSION,
        "started_at": started.isoformat(),
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "result": "FAILED" if failed or not source_stable else "PASSED",
        "failed_suites": failed,
        "required_suites": required,
        "suite_results": {name: reports.get(name, {}).get("result", "MISSING") for name in required},
        "evidence_sha3_512": digest,
        "scope": "LOCAL_SYNTHETIC_SOURCE_TESTS_ONLY",
        "mongo_included": include_mongo,
        "browser_certified": False,
        "provider_certified": False,
        "production_certified": False,
    }
    _persist(directory, "manifest.json", manifest)
    return manifest, directory


def main(argv: list[str] | None = None) -> int:
    """Expose bounded local source certification; a failed gate returns nonzero."""
    parser = argparse.ArgumentParser(description="WILSY Engineering source-suite acceptance")
    parser.add_argument("--include-mongo", action="store_true", help="Start/cleanup dedicated Docker Mongo on 27019")
    args = parser.parse_args(argv)
    try:
        manifest, directory = execute(include_mongo=args.include_mongo)
    except lab.EngineeringLabDenied as error:
        print(json.dumps({"result": "BLOCKED", "reason": str(error), "production_certified": False}))
        return 2
    print(json.dumps({
        "result": manifest["result"],
        "scope": manifest["scope"],
        "required_suites": len(manifest["required_suites"]),
        "failed_suites": manifest["failed_suites"],
        "manifest": str(directory / "manifest.json"),
        "production_certified": False,
    }, indent=2))
    return 0 if manifest["result"] == "PASSED" else 1


if __name__ == "__main__":
    raise SystemExit(main())

# ARTIFACT: tools/eos/engineering/engineering_acceptance.py
# VERSION: v1.4.0-CONSISTENT-ACCEPTANCE-ARTIFACT-VERSION
# AUTHORITY BOUNDARY: Runs isolated source tests only; no EOS business rights
# TENANT POSTURE: Synthetic test fixtures; isolated Docker RS only
# FAIL-CLOSED POSTURE: Every selected suite must have fresh passing result evidence
# FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively
# END OF WILSY OS SOVEREIGN ARTIFACT
