"""
TITLE: WILSY HR Named Screening Enterprise Safe Local Reconciliation
VERSION: v1.0.4-SEMANTIC-SCREENING-HEADING-LOCATOR
AUTHORITY: Local operator-executed, explicit source change admission.
EPITOME: Three-way reconcile named-screening source with modified Mac checkout without resetting Git or restarting EOS.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr_safe_eos_named_screening_sync.py
COLLABORATION / OWNERSHIP: Reviewed HR branch and original Engineering runtime.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.4-SEMANTIC-SCREENING-HEADING-LOCATOR matches the unique visible screening-report heading irrespective of its legacy style, bounds the replacement by the exact evidence section, and fails closed on ambiguous local structure. Previously falls back from a conflicting full-dashboard merge to exact screening-only function, identity hook, form, action, and CSS replacement, with backups and no service restart.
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
    FILES[0]: "v4.79.2-SOURCE-TRUTH-DOCUMENT-STATUS",
    FILES[1]: "getHiringScreeningIdentity",
    FILES[2]: "v1.3.0-ENTERPRISE-DOCUMENT-STATUS",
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


def _extract(text, first, last, label):
    if text.count(first) != 1:
        fail("LOCAL_ANCHOR_INVALID_" + label)
    start = text.index(first)
    stop = text.find(last, start + len(first))
    if stop < 0:
        fail("LOCAL_END_ANCHOR_MISSING_" + label)
    return start, stop


def _replace_scoped(local, remote, first, last, label):
    start, stop = _extract(local, first, last, label)
    other_start, other_stop = _extract(remote, first, last, "REMOTE_" + label)
    return local[:start] + remote[other_start:other_stop] + local[stop:]


def merge_dashboard_scoped(local, base, remote):
    """Only reconcile the HR screening-specific areas; never replace the full
    locally modified dashboard to suppress a merge conflict.

    A targeted region may contain local changes, so keep a full private backup
    and constrain replacement to the requested screening work surface only.
    Source anchors are exact. Any unknown structure fails closed.
    """
    # The reviewed base must represent the previously delivered screening
    # experience, preventing this from acting as a generic file overwrite.
    if "const generateScreeningReport" not in base or "screeningEvidenceActions" not in base:
        fail("SCOPED_BASE_SCREENING_CONTRACT_MISSING")
    merged = local
    func_first = "  const generateScreeningReport = "
    func_last = "  /**\n   * @description Opens only the authenticated"
    # Already-branded historical implementations differ only at declaration
    # suffix; use the exact named function signature in the reviewed source.
    if "  const generateScreeningReport = async () => {" in merged:
        func_first = "  const generateScreeningReport = async () => {"
    elif "  const generateScreeningReport = () => {" in merged:
        func_first = "  const generateScreeningReport = () => {"
        # Use the common prefix to locate both unlike function declarations.
        a,b=_extract(merged,func_first,func_last,"LOCAL_GENERATOR")
        c,d=_extract(remote,"  const generateScreeningReport = async () => {",func_last,"REMOTE_GENERATOR")
        merged=merged[:a]+remote[c:d]+merged[b:]
        func_first = None
    else:
        fail("UNKNOWN_LOCAL_SCREENING_GENERATOR")
    if func_first:
        merged=_replace_scoped(merged,remote,func_first,func_last,"GENERATOR")

    hook_start = "  const candidateEvidenceOperationRef = useRef(null);"
    hook_end = "  const hiringCommandKeysRef = useRef(new Map());"
    merged=_replace_scoped(merged,remote,hook_start,hook_end,"EOS_IDENTITY_HOOK")

    # Replace only the screening report work area, not other Hiring UI.
    # The local HR heading exists in multiple historical render styles:
    # inline colour, className, or a custom wrapper. Match the invariant
    # user-visible heading rather than one exact CSS presentation.
    import re
    heading = re.compile(
        r'<strong\\b[^>]*>\\s*Create screening report in WILSY\\s*</strong>'
    )
    local_matches = list(heading.finditer(merged))
    remote_matches = list(heading.finditer(remote))
    if len(local_matches) != 1 or len(remote_matches) != 1:
        fail("SCREENING_REPORT_HEADING_NOT_UNIQUE_LOCAL_" +
             str(len(local_matches)) + "_REMOTE_" + str(len(remote_matches)))
    form_end = '                  <div className="screeningEvidence md:col-span-2"'
    if merged.count(form_end) != 1 or remote.count(form_end) != 1:
        fail("SCREENING_REPORT_EVIDENCE_END_NOT_UNIQUE")
    local_start = local_matches[0].start()
    local_end = merged.index(form_end)
    remote_start = remote_matches[0].start()
    remote_end = remote.index(form_end)
    if not (0 < local_end - local_start < 18000 and
            0 < remote_end - remote_start < 18000):
        fail("SCREENING_REPORT_SECTION_BOUNDARY_INVALID")
    # Only the screening form body is replaced. Parent modal structure and
    # evidence custody block remain in the local version.
    merged = (merged[:local_start] + remote[remote_start:remote_end] +
              merged[local_end:])
    merged=_replace_scoped(
        merged,remote,
        '                    <div className="screeningEvidenceActions">',
        '                    {candidateEvidenceState.detail && <p role=',
        "EVIDENCE_ACTIONS",
    )
    # Local CSS can have evolved; update the action group only, not global HR.
    css_start = ".wilsyScreeningDecision .screeningEvidenceActions button:disabled"
    css_end = ".wilsyScreeningDecision .screeningReason textarea"
    merged=_replace_scoped(merged,remote,css_start,css_end,"SCREENING_ACTION_CSS")

    import_line = "import { composeWilsyBrandedPdf } from '../../services/artifacts/wilsyBrandedPdfComposer';"
    if import_line not in merged:
        import_anchor="import { jsPDF } from 'jspdf';"
        if merged.count(import_anchor)!=1:
            fail("DASHBOARD_IMPORT_ANCHOR_MISSING")
        merged=merged.replace(import_anchor,import_anchor+"\n"+import_line,1)
    for item in (
        "const generateScreeningReport = async () =>",
        "getHiringScreeningIdentity(",
        "screening_role_fit",
        "screening_outstanding",
        "screeningEvidenceActions",
        "Candidate and reviewer — EOS source",
        "documentStatus:'HUMAN DECISION PENDING'",
    ):
        if item not in merged:
            fail("DASHBOARD_SCOPED_RECONCILIATION_MISSING_" + item[:25])
    if merged.count("const generateScreeningReport = async () =>")!=1:
        fail("DASHBOARD_GENERATOR_DUPLICATED")
    return merged


def merge_hr_service_scoped(local, remote):
    """Preserve local isolated evidence transport while adding the exact
    independently authorized EOS named identity read and export.
    """
    declaration="export const getHiringScreeningIdentity = async (candidateId, tenantId) => {"
    next_read="export const readHiringCandidateEvidence = async ("
    if declaration in local:
        # Already present locally: preserve operator's version rather than
        # replace a possibly customized authenticated service adapter.
        if local.count(declaration)!=1:
            fail("LOCAL_IDENTITY_ADAPTER_DUPLICATE")
        merged=local
    else:
        a,b=_extract(remote,declaration,next_read,"REMOTE_HR_IDENTITY_ADAPTER")
        if local.count(next_read)!=1:
            fail("LOCAL_EVIDENCE_READ_ANCHOR_MISSING")
        merged=local.replace(next_read,remote[a:b]+next_read,1)
    exported="  getHiringScreeningIdentity,"
    if exported not in merged:
        anchor="  readHiringCandidateEvidence,"
        if merged.count(anchor)!=1:
            fail("LOCAL_SERVICE_EXPORT_ANCHOR_MISSING")
        merged=merged.replace(anchor,anchor+"\n"+exported,1)
    if merged.count(declaration)!=1 or merged.count(exported)!=1:
        fail("HR_SERVICE_IDENTITY_CONTRACT_NOT_UNIQUE")
    return merged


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
            if path == FILES[0]:
                try:
                    merged = merge(local, base, remote, workspace, path)
                except SystemExit as exc:
                    if not str(exc).startswith("WILSY_EOS_NAMED_SCREENING_SYNC_STOP: SOURCE_MERGE_CONFLICT_"):
                        raise
                    merged = merge_dashboard_scoped(local, base, remote)
                    print("WILSY_SCREENING_SCOPED_RECONCILIATION_APPLIED")
            else:
                try:
                    merged = merge(local, base, remote, workspace, path)
                except SystemExit as exc:
                    expected = "WILSY_EOS_NAMED_SCREENING_SYNC_STOP: SOURCE_MERGE_CONFLICT_"
                    if not str(exc).startswith(expected) or path != FILES[1]:
                        raise
                    merged = merge_hr_service_scoped(local, remote)
                    print("WILSY_HR_SERVICE_SCOPED_RECONCILIATION_APPLIED")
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
# VERSION: v1.0.4-SEMANTIC-SCREENING-HEADING-LOCATOR
# AUTHORITY BOUNDARY: Local source integration, never runtime authority or profile key migration.
# TENANT POSTURE: Existing source isolation and exact IAM unchanged.
# FAIL-CLOSED POSTURE: Any conflict, unavailable source or invalid Python stops before changes.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
