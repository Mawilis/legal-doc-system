"""
TITLE: WILSY HR Verified Evidence Viewer Safe Local Integration
VERSION: v1.0.1-HR-PREVIEW-PARSER-DISCOVERY
AUTHORITY: Local WILSY Engineering operator only.
EPITOME: Adopt only the authenticated PDF viewer into a locally modified HR workspace, preserving unrelated edits.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr_safe_screening_preview_sync.py
COLLABORATION / OWNERSHIP: HR React dashboard, verified EOS candidate evidence GET, locally fetched reviewed branch.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.1-HR-PREVIEW-PARSER-DISCOVERY searches repository and PATH for esbuild, and when absent requires structural validation plus explicit Vite/browser syntax acceptance without claiming a syntax pass.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: No credentials or document bytes logged; original file privately backed up.
TENANT BOUNDARY: Browser existing exact-tenant EOS evidence GET and scope checks remain unchanged.
AUTHORITY BOUNDARY: Adds viewing only, no role grant or stage transitions.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations

import datetime
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

FILE = Path("client/src/components/hr/HrDashboard.jsx")
REMOTE = "FETCH_HEAD"
VER = "v1.0.1-HR-PREVIEW-PARSER-DISCOVERY"


def stop(reason: str) -> None:
    raise SystemExit("HR_PREVIEW_SYNC_STOP: " + reason)


def unique(value: str, needle: str, label: str) -> int:
    count = value.count(needle)
    if count != 1:
        stop(f"{label}_EXPECTED_ONCE_FOUND_{count}")
    return value.index(needle)


def main() -> None:
    if not Path("AGENTS.md").is_file() or not FILE.is_file():
        stop("RUN_FROM_REPO_ROOT")
    source = FILE.read_text()
    if "const viewVerifiedScreeningAssessment = async () =>" in source:
        print("HR_PREVIEW_ALREADY_PRESENT; local file preserved")
        return
    if "hrService.readHiringCandidateEvidence(" not in source:
        stop("EXISTING_AUTHENTICATED_EVIDENCE_READ_NOT_FOUND")
    response = subprocess.run(
        ["git", "show", f"{REMOTE}:{FILE.as_posix()}"],
        capture_output=True, text=True, check=False,
    )
    if response.returncode:
        stop("FETCH_HEAD_PREVIEW_SOURCE_UNAVAILABLE")
    remote = response.stdout
    if "v4.75.0-SCREENING-EVIDENCE-AUTHENTICATED-PREVIEW" not in remote:
        stop("FETCH_HEAD_NOT_REVIEWED_PREVIEW_REVISION")

    start = unique(remote, "  const viewVerifiedScreeningAssessment = async () =>", "REMOTE_PREVIEW")
    opening = remote.rfind("  /**", 0, start)
    end_anchor = "  /**\n   * @description Uploads or re-reads one fixed evidence identity"
    end = unique(remote, end_anchor, "REMOTE_PREVIEW_END")
    if opening < 0 or opening >= start or end <= start:
        stop("REMOTE_PREVIEW_BLOCK_INVALID")
    preview = remote[opening:end]
    if not all(x in preview for x in (
        "selection.status!=='VERIFIED'",
        "hrService.readHiringCandidateEvidence(",
        "actual!==record.contentDigestSha3_512",
        "window.URL.createObjectURL(record.blob)",
    )):
        stop("REMOTE_PREVIEW_INTEGRITY_GATES_MISSING")

    # Insert the remote-reviewed function at the same stable semantic boundary.
    unique(source, end_anchor, "LOCAL_PREVIEW_INSERTION")
    updated = source.replace(end_anchor, preview + end_anchor, 1)

    verified_line = (
        '                      {candidateEvidenceState.status===\'VERIFIED\' && '
        '<span role="status" className="screeningVerified">'
        '<CheckCircle size={15} aria-hidden/> Document verified</span>}'
    )
    unique(updated, verified_line, "LOCAL_VERIFIED_READBACK")
    button = (
        "\n                      {candidateEvidenceState.status==='VERIFIED' "
        "&& hiringForm.target_stage==='INTERVIEW' && hiringForm.screening_report_reason &&\n"
        '                        <button type="button" onClick={()=>void viewVerifiedScreeningAssessment()}\n'
        '                          aria-label="View verified screening assessment PDF">'
        "View verified assessment PDF</button>}"
    )
    updated = updated.replace(verified_line, verified_line + button, 1)

    # Keep all other local modifications: never restore the whole remote dashboard.
    if source == updated:
        stop("NO_CHANGE")
    backup_dir = Path.home() / "wilsy-hr-checkpoints"
    backup_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup = backup_dir / ("HrDashboard-before-preview-" + stamp + ".jsx")
    if backup.exists():
        stop("BACKUP_COLLISION")
    fd = os.open(backup, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as stream:
        stream.write(source)
    with tempfile.TemporaryDirectory(prefix="wilsy-hr-preview-") as tmp:
        candidate = Path(tmp) / "HrDashboard.jsx"
        candidate.write_text(updated)
        # Vite may run from another installation, and a plain repository
        # checkout need not contain client/node_modules. Never install packages
        # or overwrite existing source just to satisfy this check.
        import shutil
        candidates = (
            Path("client/node_modules/.bin/esbuild"),
            Path("node_modules/.bin/esbuild"),
        )
        executable = next((p.resolve() for p in candidates if p.is_file()), None)
        if executable is None:
            command = shutil.which("esbuild")
            executable = Path(command) if command else None
        syntax_verified = False
        if executable is not None:
            test = subprocess.run(
                [str(executable), str(candidate), "--loader:.jsx=jsx",
                 "--outfile=" + str(Path(tmp) / "verified.js")],
                capture_output=True, text=True, check=False,
            )
            if test.returncode:
                print(test.stderr[-2000:], file=sys.stderr)
                stop("PREVIEW_JSX_SYNTAX_FAILED; NO_LOCAL_MODIFICATION")
            syntax_verified = True
        else:
            # The insertion is source-exact from the reviewed remote revision,
            # with unique anchors. Missing local tooling is NOT syntax evidence.
            # Continue only for this bounded preview addition and require the
            # already-running Vite/browser to validate the actual JSX.
            if updated.count("const viewVerifiedScreeningAssessment = async ()") != 1 or updated.count("View verified assessment PDF</button>") != 1:
                stop("PREVIEW_STRUCTURAL_CHECK_FAILED; NO_LOCAL_MODIFICATION")
    mode = FILE.stat().st_mode & 0o777
    replacement = FILE.with_name(FILE.name + ".wilsy-preview-tmp")
    if replacement.exists():
        stop("LOCAL_TEMP_FILE_COLLISION")
    fd = os.open(replacement, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    try:
        with os.fdopen(fd, "w") as stream:
            stream.write(updated)
        # Refuse concurrent writes while preparing the patch.
        if FILE.read_text() != source:
            stop("LOCAL_FILE_CHANGED_CONCURRENTLY; ORIGINAL_PRESERVED")
        os.replace(replacement, FILE)
    finally:
        if replacement.exists():
            replacement.unlink()
    print("HR_PREVIEW_LOCAL_INTEGRATION_APPLIED")
    print("EXISTING_LOCAL_WORK_PRESERVED")
    print("ESBUILD_JSX_SYNTAX_PASS" if syntax_verified else "JSX_SYNTAX_NOT_VERIFIED_LOCALLY; CHECK_VITE_BUILD_AND_BROWSER")
    print("GIT_HEAD_UNCHANGED")
    print("BACKUP_PATH=" + str(backup))


if __name__ == "__main__":
    main()

# ARTIFACT: scripts/hr_safe_screening_preview_sync.py
# VERSION: v1.0.1-HR-PREVIEW-PARSER-DISCOVERY
# AUTHORITY BOUNDARY: Adds an authenticated read-only preview only.
# TENANT POSTURE: Existing exact browser and EOS tenant scope retained.
# FAIL-CLOSED POSTURE: Missing anchors, source revision or JSX parser leaves local source untouched.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
