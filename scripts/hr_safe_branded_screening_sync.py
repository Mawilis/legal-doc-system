"""
TITLE: WILSY OS Branded Screening Safe Mac Adoption
VERSION: v1.0.0-BRANDED-HR-LOCAL-RECONCILIATION
AUTHORITY: Explicit Engineering operator invocation in active synthetic HR tenant.
EPITOME: Adopt the official branded PDF composer and screening action polish without discarding local HR changes.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr_safe_branded_screening_sync.py
COLLABORATION / OWNERSHIP: Exact reviewed branch, client HR dashboard, shared PDF composer, original EOS candidate evidence transport.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.0-BRANDED-HR-LOCAL-RECONCILIATION selectively merges branded screening generator and document controls with private backups, no Git reset or service restart.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: No authentication secrets, applicant profile bytes or Mongo changes. Exact source anchor checks; no automatic dependency installation.
TENANT BOUNDARY: Existing scoped client + EOS read/authorization unchanged.
AUTHORITY BOUNDARY: Only document formatting and preview UI; no applicant transitions.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from __future__ import annotations
from datetime import datetime
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

DASH = Path("client/src/components/hr/HrDashboard.jsx")
COMPOSER = Path("client/src/services/artifacts/wilsyBrandedPdfComposer.js")
REV = "FETCH_HEAD"
FUNCTION_START = "  const generateScreeningReport = "
NEXT_FUNCTION = "  /**\n   * @description Opens only the authenticated"
ALT_NEXT_FUNCTION = "  /**\n   * @description Uploads or re-reads one fixed evidence identity"


def deny(code):
    raise SystemExit("HR_BRANDED_SYNC_STOP: " + code)


def once(text, marker, label):
    if text.count(marker) != 1:
        deny(label + "_EXPECTED_ONCE_FOUND_" + str(text.count(marker)))
    return text.index(marker)


def github(path):
    proc = subprocess.run(["git", "show", REV + ":" + str(path)],
                          capture_output=True, text=True)
    if proc.returncode:
        deny("REVIEWED_REMOTE_SOURCE_MISSING_" + path.name)
    return proc.stdout


def end_of_generator(text):
    begin = once(text, FUNCTION_START, "GENERATOR_START")
    options = [text.find(m, begin + len(FUNCTION_START)) for m in
               (NEXT_FUNCTION, ALT_NEXT_FUNCTION)]
    ends = [p for p in options if p > begin]
    if not ends:
        deny("GENERATOR_END_ANCHOR_MISSING")
    return begin, min(ends)


def run():
    if not Path("AGENTS.md").is_file() or not DASH.is_file():
        deny("REPOSITORY_ROOT_OR_DASHBOARD_MISSING")
    current = DASH.read_text()
    remote = github(DASH)
    composer = github(COMPOSER)
    if "v4.76.1-SCREENING-DOCUMENT-ACTIONS" not in remote or (
        "v1.0.1-METADATA-PAGE-INTEGRITY" not in composer):
        deny("UNREVIEWED_FETCH_HEAD")
    if "const viewVerifiedScreeningAssessment = async ()" not in current:
        deny("VERIFIED_VIEWER_NOT_IN_LOCAL_DASHBOARD; PRESERVE_LOCAL_WORK")
    if "function" not in current or "generateScreeningReport" not in current:
        deny("LOCAL_GENERATOR_MISSING")
    rb, re = end_of_generator(remote)
    lb, le = end_of_generator(current)
    updated = current[:lb] + remote[rb:re] + current[le:]
    imp = "import { composeWilsyBrandedPdf } from '../../services/artifacts/wilsyBrandedPdfComposer';"
    if imp not in updated:
        anchor = "import { jsPDF } from 'jspdf';"
        once(updated, anchor, "LOCAL_JSPDF_IMPORT")
        updated = updated.replace(anchor, anchor + "\n" + imp, 1)

    # Update the preview to the documented compact, accessible design.
    older = ('<button type="button" onClick={()=>void viewVerifiedScreeningAssessment()}\n'
             '                          aria-label="View verified screening assessment PDF">'
             'View verified assessment PDF</button>')
    newer = ('<button type="button" onClick={()=>void viewVerifiedScreeningAssessment()}\n'
             '                          className="screeningDocumentView" aria-label="View verified screening assessment PDF">'
             '<FileText size={16} aria-hidden="true"/> View assessment</button>')
    if older in updated:
        once(updated, older, "LOCAL_OLD_PREVIEW_BUTTON")
        updated = updated.replace(older, newer, 1)
    elif newer not in updated:
        deny("LOCAL_PREVIEW_BUTTON_UNRECOGNIZED")
    css = '.wilsyScreeningDecision .screeningEvidenceActions button:disabled{background:#e7edf4!important;color:#4c6078!important;-webkit-text-fill-color:#4c6078!important;border-color:#c1cfdf!important}'
    rule = '.wilsyScreeningDecision .screeningEvidenceActions .screeningDocumentView{display:inline-flex!important;align-items:center!important;justify-content:center!important;gap:7px!important;min-height:38px!important;padding:7px 13px!important;background:#edf4fc!important;color:#15395f!important;-webkit-text-fill-color:#15395f!important;border:1px solid #8eabc9!important;border-radius:7px!important;font-size:13px!important;font-weight:700!important;box-shadow:none!important}'
    if rule not in updated:
        once(updated, css, "LOCAL_EVIDENCE_BUTTON_CSS")
        updated = updated.replace(css, css + "\n          " + rule, 1)
    if "import { jsPDF }" not in updated or updated.count("const generateScreeningReport = async () =>") != 1:
        deny("INTEGRATION_SOURCE_CONTRACT_INVALID")

    # Existing composer files cannot be silently overwritten.
    if COMPOSER.exists() and COMPOSER.read_text() != composer:
        deny("LOCAL_COMPOSER_CONFLICT; NO_MODIFICATION")
    if DASH.read_text() != current:
        deny("LOCAL_DASHBOARD_CHANGED_CONCURRENTLY")
    backups = Path.home() / "wilsy-hr-checkpoints"
    backups.mkdir(parents=True, exist_ok=True, mode=0o700)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup = backups / ("HrDashboard-before-branding-" + stamp + ".jsx")
    shutil.copy2(DASH, backup)
    backup.chmod(0o600)
    if not COMPOSER.exists():
        COMPOSER.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="wilsy-branded-screening-") as temp:
        root = Path(temp)
        draft = root / DASH.name
        draft.write_text(updated)
        parser_candidates = [Path("client/node_modules/.bin/esbuild"),
                             Path("node_modules/.bin/esbuild")]
        executable = next((str(p.resolve()) for p in parser_candidates if p.is_file()), shutil.which("esbuild"))
        if executable:
            test = subprocess.run([executable, str(draft), "--loader:.jsx=jsx",
                                   "--outfile=" + str(root / "parsed.js")],
                                  capture_output=True, text=True)
            if test.returncode:
                print(test.stderr[-1600:], file=sys.stderr)
                deny("JSX_SYNTAX_CHECK_FAILED; LOCAL_SOURCE_UNTOUCHED")
            print("HR_BRANDED_JSX_SYNTAX_PASS")
        else:
            print("HR_BRANDED_JSX_SYNTAX_NOT_RUN; VITE_BROWSER_ACCEPTANCE_REQUIRED")
        if DASH.read_text() != current:
            deny("LOCAL_DASHBOARD_CHANGED_CONCURRENTLY")
        # Prepare both files before replacing either and preserve local code.
        tmp_dash = DASH.with_name(DASH.name + ".branded-atomic")
        tmp_composer = COMPOSER.with_name(COMPOSER.name + ".branded-atomic")
        if tmp_dash.exists() or tmp_composer.exists():
            deny("LOCAL_ATOMIC_TEMP_COLLISION")
        try:
            tmp_dash.write_text(updated)
            tmp_composer.write_text(composer)
            os.chmod(tmp_dash, DASH.stat().st_mode & 0o777)
            os.replace(tmp_composer, COMPOSER)
            os.replace(tmp_dash, DASH)
        finally:
            tmp_dash.unlink(missing_ok=True)
            tmp_composer.unlink(missing_ok=True)
    print("HR_BRANDED_SCREENING_INTEGRATED")
    print("HR_LOCAL_DASHBOARD_CHANGES_PRESERVED")
    print("ORIGINAL_EOS_AND_MONGO_UNTOUCHED")
    print("GIT_HEAD_UNCHANGED")
    print("BACKUP_PATH=" + str(backup))


if __name__ == "__main__":
    run()

# ARTIFACT: scripts/hr_safe_branded_screening_sync.py
# VERSION: v1.0.0-BRANDED-HR-LOCAL-RECONCILIATION
# AUTHORITY BOUNDARY: Selective local document and UX composition only.
# TENANT POSTURE: Exact existing EOS scope preserved.
# FAIL-CLOSED POSTURE: Unfamiliar source stops without dashboard overwrite.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
