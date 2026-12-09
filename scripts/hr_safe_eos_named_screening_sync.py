"""
TITLE: WILSY HR Named Screening Enterprise Safe Local Reconciliation
VERSION: v1.0.0-THREE-WAY-NONDESTRUCTIVE
AUTHORITY: Local operator-executed, explicit source change admission.
EPITOME: Three-way reconcile named-screening source with modified Mac checkout without resetting Git or restarting EOS.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr_safe_eos_named_screening_sync.py
COLLABORATION / OWNERSHIP: Reviewed HR branch and original Engineering runtime.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.0-THREE-WAY-NONDESTRUCTIVE uses a historical reviewed base for conflict-aware file merges, syntax checks, private backups and no application-process restart.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: No candidate or reviewer PII logged; originals preserved before any replacement.
TENANT BOUNDARY: Existing EOS tenant authorization and encrypted custody untouched.
AUTHORITY BOUNDARY: Does not run new IAM route or alter working authentication until safe deployment.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations
from pathlib import Path
from datetime import datetime
import os
import shutil
import subprocess
import tempfile

BASE = "c927cb8aec6e6c7a4d08c5457e2edab82a02ad7f"
FILES = [
    "client/src/components/hr/HrDashboard.jsx",
    "client/src/services/hrService.js",
    "client/src/services/artifacts/wilsyBrandedPdfComposer.js",
    "tools/eos/auth/roles.py",
    "tools/eos/auth/tenant_authorization.py",
    "tools/eos/api/hiring_lifecycle_router.py",
]
REQUIRED_MARKERS = {
    FILES[0]: "v4.79.1-ENTERPRISE-SCREENING-LAYOUT-CONSOLIDATION",
    FILES[1]: "getHiringScreeningIdentity",
    FILES[2]: "v1.2.1-SECTION-KEEP-WITH-NEXT",
    FILES[3]: "hr:hiring_candidate:profile_read",
    FILES[4]: "hr_hiring_candidate_profile_read",
    FILES[5]: '"/candidates/{candidate_id}/screening-identity"',
}


def fail(code):
    raise SystemExit("WILSY_EOS_NAMED_SCREENING_SYNC_STOP: " + code)


def git(ref, path):
    result = subprocess.run(["git", "show", ref + ":" + path],
                            capture_output=True, text=True)
    if result.returncode:
        fail("GIT_SOURCE_NOT_FOUND_" + path.replace("/", "_"))
    return result.stdout


def merge(local, base, remote, scratch, path):
    ours, ancestor, theirs = (scratch / name for name in ("ours", "base", "theirs"))
    ours.write_text(local)
    ancestor.write_text(base)
    theirs.write_text(remote)
    result = subprocess.run(["git", "merge-file", "-p",
                             str(ours), str(ancestor), str(theirs)],
                            capture_output=True, text=True)
    if result.returncode:
        fail("SOURCE_MERGE_CONFLICT_" + path.replace("/", "_"))
    if any(marker in result.stdout for marker in ("<<<<<<< ", "=======", ">>>>>>> ")):
        fail("SOURCE_CONFLICT_MARKERS_" + path.replace("/", "_"))
    return result.stdout


def run():
    if not Path("AGENTS.md").is_file() or not Path("client").is_dir():
        fail("EXECUTE_FROM_REPO_ROOT")
    remote_revision = git("FETCH_HEAD", FILES[0])
    if REQUIRED_MARKERS[FILES[0]] not in remote_revision:
        fail("UNEXPECTED_FETCH_HEAD; CHECK_BRANCH")
    backups = Path.home() / "wilsy-hr-checkpoints" / (
        "named-screening-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    )
    revisions = {}
    local_snapshots = {}
    with tempfile.TemporaryDirectory(prefix="wilsy-eos-named-screening-") as directory:
        workspace = Path(directory)
        for i, path in enumerate(FILES):
            target = Path(path)
            if not target.is_file():
                fail("LOCAL_SOURCE_MISSING_" + path.replace("/", "_"))
            local = target.read_text()
            base = git(BASE, path)
            remote = remote_revision if i == 0 else git("FETCH_HEAD", path)
            if REQUIRED_MARKERS[path] not in remote:
                fail("REVIEWED_SOURCE_MARKER_MISSING_" + path.replace("/", "_"))
            merged = merge(local, base, remote, workspace, path)
            if path.endswith(".py"):
                try:
                    compile(merged, path, "exec")
                except SyntaxError:
                    fail("PYTHON_SYNTAX_INVALID_" + path.replace("/", "_"))
            revisions[path] = merged
            local_snapshots[path] = local
        parser = Path("client/node_modules/.bin/esbuild")
        if parser.is_file():
            for path in FILES[:1]:
                candidate = workspace / "HrDashboard.jsx"
                candidate.write_text(revisions[path])
                result = subprocess.run([str(parser.resolve()), str(candidate),
                                         "--loader:.jsx=jsx",
                                         "--outfile=" + str(workspace / "parsed.js")],
                                        capture_output=True, text=True)
                if result.returncode:
                    fail("JSX_PARSER_REJECTED; NO_SOURCE_OVERWRITTEN")
            print("WILSY_NAMED_SCREENING_JSX_SYNTAX_PASS")
        else:
            print("WILSY_NAMED_SCREENING_JSX_NOT_VERIFIED; VITE_BROWSER_CHECK_REQUIRED")
        if any(Path(path).read_text()!=local_snapshots[path] for path in FILES):
            fail("LOCAL_FILES_CHANGED_CONCURRENTLY; NO_SOURCE_OVERWRITTEN")
        backups.mkdir(mode=0o700, parents=True, exist_ok=False)
        for path in FILES:
            target=Path(path)
            backup=backups/target.name
            if backup.exists():
                fail("BACKUP_NAME_COLLISION")
            shutil.copy2(target, backup)
            backup.chmod(0o600)
        staged=[]
        try:
            for path in FILES:
                target=Path(path)
                stage=target.with_name(target.name+".named-screening-staged")
                if stage.exists():
                    fail("STAGING_PATH_EXISTS_" + target.name)
                stage.write_text(revisions[path])
                os.chmod(stage, target.stat().st_mode & 0o777)
                staged.append((stage, target))
            for stage,target in staged:
                os.replace(stage,target)
        finally:
            for stage,_ in staged:
                stage.unlink(missing_ok=True)
    print("WILSY_NAMED_SCREENING_SOURCE_MERGED")
    print("LOCAL_MODIFICATIONS_PRESERVED_BY_THREE_WAY_MERGE")
    print("BACKUP_DIRECTORY="+str(backups))
    print("GIT_HEAD_UNCHANGED")
    print("EOS_PROCESS_NOT_RESTARTED")
    print("EOS_NEW_IDENTITY_ROUTE_REQUIRES_SAFE_KEY_CONTINUITY_CERTIFICATION")
    print("DO_NOT_RESTART_THE_ORIGINAL_APPLICANT_ENCRYPTION_PROCESS")


if __name__ == "__main__":
    run()

# ARTIFACT: scripts/hr_safe_eos_named_screening_sync.py
# VERSION: v1.0.0-THREE-WAY-NONDESTRUCTIVE
# AUTHORITY BOUNDARY: Local source integration, never runtime authority or profile key migration.
# TENANT POSTURE: Existing source isolation and exact IAM unchanged.
# FAIL-CLOSED POSTURE: Any conflict, unavailable source or invalid Python stops before changes.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
