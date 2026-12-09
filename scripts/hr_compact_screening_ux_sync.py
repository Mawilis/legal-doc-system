"""
TITLE: WILSY HR Compact Screening UX Protected Local Adoption
VERSION: v1.0.2-SCREENING-INTRINSIC-LAYOUT-ADOPTION
AUTHORITY: Local operator-executed, reviewed GitHub HR UX branch.
EPITOME: Apply only compact screening modal styles and reviewer custody copy without overwriting local work.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr_compact_screening_ux_sync.py
COLLABORATION / OWNERSHIP: Canonical HR dashboard, exact reviewed Git source.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.2-SCREENING-INTRINSIC-LAYOUT-ADOPTION requires reviewed intrinsic form sizing and minimum-height context guards; retains declared Babel parser, scoped atomic reconciliation, protected backup and mandatory syntax verification.
COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
SECURITY / PRIVACY POSTURE: Local source-only patch; no private records or passwords read.
TENANT BOUNDARY: EOS authorization and tenant routes untouched.
AUTHORITY BOUNDARY: No backend, database, evidence or candidate state changes.
FINANCIAL AUTHORITY BOUNDARY: No financial execution.
"""
from __future__ import annotations

from datetime import datetime
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


TARGET = Path("client/src/components/hr/HrDashboard.jsx")
REVIEWED_VERSION = "v4.81.1-SCREENING-INTRINSIC-LAYOUT"
MARKER = "/* HR screening work-first contract:"
STYLE_END = "\n        `}</style>}"
LEGACY_COPY = ("<small style={{color:'#405a73'}}>Reviewer-authored record only. "
               "EOS still verifies document custody, authorization and the stage decision separately.</small>")
REVISED_COPY = ('<small className="screeningCustodyGuidance">Reviewer-authored record only. '
                'EOS verifies document custody, authorization and the stage decision separately.</small>')


def fail(reason: str) -> None:
    """Stop with a structured local integration error before replacement."""
    raise SystemExit("WILSY_COMPACT_SCREENING_STOP: " + reason)


def get_reviewed_source() -> str:
    """Read the fetched reviewed dashboard; never change Git or EOS state."""
    process = subprocess.run(
        ["git", "show", "FETCH_HEAD:" + TARGET.as_posix()],
        capture_output=True, text=True,
    )
    if process.returncode or REVIEWED_VERSION not in process.stdout:
        fail("REVIEWED_SOURCE_NOT_FETCHED_OR_WRONG_BRANCH")
    return process.stdout


def verify_jsx(source: str) -> None:
    """Parse candidate source locally before any write; no EOS or tenant access.

    Uses the explicitly declared client Babel Core dependency. No package
    installation, application import, Babel configuration or plugin execution
    is permitted by this syntax gate. Missing tooling and invalid syntax
    both stop before source replacement.
    """
    node = shutil.which("node")
    if node is None:
        fail("NODE_RUNTIME_MISSING; NO_FILES_CHANGED")
    client = Path("client").resolve()
    babel = client / "node_modules" / "@babel" / "core"
    if not (babel / "package.json").is_file():
        fail("DECLARED_BABEL_CORE_MISSING; NO_FILES_CHANGED")
    parser_program = """
const fs = require('node:fs');
let babel;
try {
  babel = require(process.argv[1]);
  if (typeof babel.parseSync !== 'function') process.exit(2);
} catch {
  process.exit(2);
}
try {
  const ast = babel.parseSync(fs.readFileSync(process.argv[2], 'utf8'), {
    filename: 'HrDashboard.jsx',
    babelrc: false,
    configFile: false,
    sourceType: 'module',
    parserOpts: { plugins: ['jsx'] }
  });
  if (!ast || ast.type !== 'File') process.exit(3);
} catch {
  process.exit(3);
}
"""
    with tempfile.TemporaryDirectory(prefix="wilsy-screening-compact-") as tmpdir:
        scratch = Path(tmpdir) / TARGET.name
        scratch.write_text(source, encoding="utf-8")
        try:
            check = subprocess.run(
                [node, "-e", parser_program, str(babel), str(scratch)],
                cwd=client, capture_output=True, text=True, timeout=60,
            )
        except (OSError, subprocess.TimeoutExpired):
            fail("JSX_PARSER_EXECUTION_FAILED; NO_FILES_CHANGED")
        if check.returncode == 2:
            fail("DECLARED_BABEL_CORE_UNAVAILABLE; NO_FILES_CHANGED")
        if check.returncode == 3:
            fail("JSX_PARSE_REJECTED; NO_FILES_CHANGED")
        if check.returncode:
            fail("JSX_PARSER_EXECUTION_FAILED; NO_FILES_CHANGED")


def main() -> None:
    """Adopt only reviewed screening styles and guidance; no business mutations."""
    if not Path("AGENTS.md").is_file() or not TARGET.is_file():
        fail("EXECUTE_FROM_REPOSITORY_ROOT")
    original = TARGET.read_text()
    reviewed = get_reviewed_source()
    if MARKER not in reviewed or reviewed.count(MARKER) != 1:
        fail("UNIQUE_REVIEWED_UX_MARKER_MISSING")
    remote_start = reviewed.index(MARKER)
    remote_end = reviewed.find(STYLE_END, remote_start)
    if remote_end < 0:
        fail("REVIEWED_STYLE_END_NOT_FOUND")
    reviewed_styles = reviewed[remote_start:remote_end]
    if len(reviewed_styles) < 2000 or len(reviewed_styles) > 12000:
        fail("REVIEWED_STYLE_SCOPE_INVALID")
    required = (
        ".wilsyScreeningDecision>header h2{font-size:18px!important",
        ".wilsyScreeningDecision .screeningChoices label{display:flex!important;flex-direction:row!important",
        ".wilsyScreeningDecision .screeningCustodyGuidance{",
        ".wilsyScreeningDecision>form{display:flex!important;flex-direction:column!important",
        ".wilsyScreeningDecision>form>*{flex:0 0 auto!important",
        "height:auto!important;min-height:34px!important;max-height:none!important",
        "min-height:16px!important;min-width:16px!important",
        "@media(max-width:640px)",
    )
    if not all(marker in reviewed_styles for marker in required):
        fail("REVIEWED_UX_INVARIANT_MISSING")

    # Identify only the CSS block directly before the HR command modal, not
    # an unrelated component-level style tag elsewhere in the large dashboard.
    modal_open = "{showHiringCommand && hiringCommand.scopeKey === tenantScopeKey && ("
    if original.count(modal_open) != 1:
        fail("LOCAL_HR_COMMAND_NOT_UNIQUE")
    modal_at = original.index(modal_open)
    style_end = original.rfind(STYLE_END, 0, modal_at)
    if style_end < 0 or modal_at - style_end > 500:
        fail("LOCAL_HR_STYLE_BOUNDARY_UNKNOWN")
    if ".wilsyScreeningDecision" not in original[max(0, style_end - 11000):style_end]:
        fail("LOCAL_SCREENING_STYLES_NOT_FOUND")
    updated = original
    if MARKER in updated:
        if updated.count(MARKER) != 1:
            fail("LOCAL_UX_MARKER_NOT_UNIQUE")
        local_start = updated.index(MARKER)
        if local_start > style_end:
            fail("LOCAL_UX_SCOPE_INVALID")
        updated = updated[:local_start] + reviewed_styles + updated[style_end:]
    else:
        updated = updated[:style_end] + reviewed_styles + updated[style_end:]

    if LEGACY_COPY in updated:
        if updated.count(LEGACY_COPY) != 1:
            fail("LEGACY_COPY_NOT_UNIQUE")
        updated = updated.replace(LEGACY_COPY, REVISED_COPY, 1)
    elif REVISED_COPY not in updated:
        fail("LOCAL_REVIEWER_GUIDANCE_MARKUP_UNKNOWN")

    if updated.count(MARKER) != 1 or updated.count('className="screeningCustodyGuidance"') != 1:
        fail("SCOPED_RECONCILIATION_INVARIANT_FAILED")
    if TARGET.read_text() != original:
        fail("CONCURRENT_LOCAL_CHANGE")

    verify_jsx(updated)
    if TARGET.read_text() != original:
        fail("CONCURRENT_LOCAL_CHANGE")
    if updated == original:
        print("WILSY_SCREENING_COMPACT_UX_ALREADY_APPLIED")
        print("WILSY_SCREENING_JSX_SYNTAX_PASS")
        print("EOS_PROCESS_NOT_RESTARTED")
        print("GIT_HEAD_UNCHANGED")
        return
    backup_dir = Path.home() / "wilsy-hr-checkpoints"
    backup_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    backup = backup_dir / ("HrDashboard-before-compact-ux-" +
                           datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".jsx")
    shutil.copy2(TARGET, backup)
    backup.chmod(0o600)
    stage = TARGET.with_name(TARGET.name + ".compact-ux-stage")
    if stage.exists():
        fail("STAGING_FILE_ALREADY_EXISTS")
    try:
        stage.write_text(updated)
        stage.chmod(TARGET.stat().st_mode & 0o777)
        if TARGET.read_text() != original:
            fail("CONCURRENT_LOCAL_CHANGE")
        os.replace(stage, TARGET)
    finally:
        stage.unlink(missing_ok=True)
    print("WILSY_SCREENING_COMPACT_UX_APPLIED")
    print("WILSY_SCREENING_JSX_SYNTAX_PASS")
    print("LOCAL_HR_EDITS_OUTSIDE_SCREENING_STYLE_AND_GUIDANCE_PRESERVED")
    print("EOS_PROCESS_NOT_RESTARTED")
    print("GIT_HEAD_UNCHANGED")
    print("BACKUP_PATH=" + str(backup))


if __name__ == "__main__":
    main()

# ARTIFACT: scripts/hr_compact_screening_ux_sync.py
# VERSION: v1.0.2-SCREENING-INTRINSIC-LAYOUT-ADOPTION
# AUTHORITY BOUNDARY: UX-only; no EOS mutation or IAM side effect.
# TENANT POSTURE: Existing HR authorization preserved.
# FAIL-CLOSED POSTURE: Unknown local markup and invalid JSX stop before replacement.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
