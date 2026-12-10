"""
TITLE: WILSY HR Named Assessment and Compact Evidence UX Safe Adoption
VERSION: v1.0.0-NAMED-SCREENING-FRONTEND-ONLY
AUTHORITY: Explicit local Engineering operator, existing authorized synthetic tenant.
EPITOME: Merge narrow source-reviewed screening changes while preserving local HR files and EOS.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr_safe_named_screening_sync.py
COLLABORATION / OWNERSHIP: HR dashboard, branded PDF composer, existing test Vite runtime.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.0-NAMED-SCREENING-FRONTEND-ONLY selectively integrates candidate document name, verified evidence controls and compact institutional PDF pagination with private backups.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
SECURITY / PRIVACY POSTURE: No secrets, profile reads, database writes, new IAM or backend changes.
TENANT BOUNDARY: Existing scoped candidate evidence custody remains authoritative.
AUTHORITY BOUNDARY: Reviewer-entered document label does not prove identity or grant hiring authority.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from pathlib import Path
from datetime import datetime
import os
import shutil
import subprocess
import tempfile

DASH = Path("client/src/components/hr/HrDashboard.jsx")
PDF = Path("client/src/services/artifacts/wilsyBrandedPdfComposer.js")


def deny(code):
    raise SystemExit("HR_NAMED_SYNC_STOP: " + code)


def remote(path):
    result = subprocess.run(["git", "show", "FETCH_HEAD:" + str(path)],
                            capture_output=True, text=True)
    if result.returncode:
        deny("REMOTE_MISSING_" + path.name)
    return result.stdout


def exact_slice(text, begin, end):
    if text.count(begin) != 1:
        deny("BEGIN_ANCHOR_MISMATCH")
    at = text.index(begin)
    finish = text.find(end, at + len(begin))
    if finish < 0:
        deny("END_ANCHOR_MISMATCH")
    return at, finish


def substitute_region(original, new, begin, end):
    a,b = exact_slice(original,begin,end)
    c,d = exact_slice(new,begin,end)
    return original[:a] + new[c:d] + original[b:]


def main():
    if not Path("AGENTS.md").is_file() or not DASH.is_file() or not PDF.is_file():
        deny("RUN_AT_REPOSITORY_ROOT")
    local = DASH.read_text()
    source = remote(DASH)
    local_pdf = PDF.read_text()
    source_pdf = remote(PDF)
    if ("v4.77.0-NAMED-SCREENING-AND-EVIDENCE-ACTION-ALIGNMENT" not in source or
        "v1.1.0-COMPACT-INSTITUTIONAL-REPORT-LAYOUT" not in source_pdf):
        deny("REVIEWED_REMOTE_HEAD_MISMATCH")
    if ("composeWilsyBrandedPdf" not in local or
        "const viewVerifiedScreeningAssessment = async" not in local):
        deny("LOCAL_BRANDED_VIEWER_REQUIRED")
    if "screening_candidate_name" in local:
        deny("LOCAL_NAMED_SCREENING_ALREADY_PRESENT; NO_OVERWRITE")

    updated = substitute_region(
        local, source,
        "  const generateScreeningReport = async () => {",
        "  /**\n   * @description Opens only the authenticated"
    )
    # The authored candidate-name field is source-exact but no adjacent HR inputs
    # or unrelated behavior are replaced.
    start = "                      <label style={{fontSize:13,color:'#183451',display:'grid',gap:5}}>\n                        Candidate full name"
    end = "                      <label style={{fontSize:13,color:'#183451',display:'grid',gap:5}}>Material reviewed"
    a,b = exact_slice(source,start,end)
    if updated.count(end) != 1:
        deny("LOCAL_MATERIAL_SOURCE_ANCHOR_MISMATCH")
    updated = updated.replace(end,source[a:b]+end,1)

    old_disabled = "disabled={!hiringForm.screening_source || String(hiringForm.reason||'').trim().length<60 || candidateEvidenceState.status==='VERIFIED'"
    new_disabled = "disabled={!hiringForm.screening_source || String(hiringForm.screening_candidate_name||'').trim().length<3 || String(hiringForm.reason||'').trim().length<60 || candidateEvidenceState.status==='VERIFIED'"
    if updated.count(old_disabled)!=1:
        deny("LOCAL_GENERATOR_BUTTON_ANCHOR_MISMATCH")
    updated = updated.replace(old_disabled,new_disabled,1)
    updated = substitute_region(updated,source,
        '                    <div className="screeningEvidenceActions">',
        '                    {candidateEvidenceState.detail && <p role=')
    css_anchor = ".wilsyScreeningDecision .screeningEvidenceActions .screeningDocumentView{display:inline-flex"
    css_finish = ".wilsyScreeningDecision .screeningReason textarea"
    if updated.count(css_anchor)!=1:
        deny("LOCAL_DOCUMENT_VIEW_STYLE_MISSING")
    # Replace the complete evidence action styling, not the modal's other styles.
    updated = substitute_region(updated,source,
        ".wilsyScreeningDecision .screeningEvidenceActions button:disabled",
        css_finish)
    # Existing composer must be the exact previously adopted institutional version.
    if "v1.0.1-METADATA-PAGE-INTEGRITY" not in local_pdf:
        deny("LOCAL_PDF_COMPOSER_CHANGED; MANUAL_MERGE_REQUIRED")
    old_pdf = subprocess.run(["git","show",
        "0a64a2547354e4272469ad12dd53dfe04f23642d:"+str(PDF)],
        capture_output=True,text=True)
    if old_pdf.returncode or old_pdf.stdout!=local_pdf:
        deny("LOCAL_PDF_DIFFERS_FROM_REVIEWED_PREVIOUS_VERSION")
    if updated==local:
        deny("NO_CHANGE")
    backup_dir=Path.home()/"wilsy-hr-checkpoints"
    backup_dir.mkdir(mode=0o700,parents=True,exist_ok=True)
    stamp=datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup_dash=backup_dir/("HrDashboard-before-named-screening-"+stamp+".jsx")
    backup_pdf=backup_dir/("WilsyBrandedPdf-before-compact-"+stamp+".js")
    shutil.copy2(DASH,backup_dash); backup_dash.chmod(0o600)
    shutil.copy2(PDF,backup_pdf); backup_pdf.chmod(0o600)
    with tempfile.TemporaryDirectory(prefix="wilsy-named-screening-") as temp:
        file=Path(temp)/"HrDashboard.jsx"
        file.write_text(updated)
        parser=Path("client/node_modules/.bin/esbuild")
        if parser.is_file():
            test=subprocess.run([str(parser.resolve()),str(file),
              "--loader:.jsx=jsx","--outfile="+str(Path(temp)/"check.js")],
              capture_output=True,text=True)
            if test.returncode:
                print(test.stderr[-2000:])
                deny("JSX_PARSER_REJECTED; NO_LOCAL_CHANGE")
            print("HR_NAMED_JSX_PARSE_PASS")
        else:
            print("HR_NAMED_JSX_PARSE_NOT_RUN; VERIFY_WITH_VITE")
        if DASH.read_text()!=local or PDF.read_text()!=local_pdf:
            deny("CONCURRENT_LOCAL_EDIT; NO_LOCAL_CHANGE")
        tmp_d=DASH.with_name(DASH.name+".named-stage")
        tmp_p=PDF.with_name(PDF.name+".named-stage")
        if tmp_d.exists() or tmp_p.exists():
            deny("TEMP_FILE_COLLISION")
        try:
            tmp_d.write_text(updated); tmp_p.write_text(source_pdf)
            os.chmod(tmp_d,DASH.stat().st_mode & 0o777)
            os.chmod(tmp_p,PDF.stat().st_mode & 0o777)
            os.replace(tmp_p,PDF)
            os.replace(tmp_d,DASH)
        finally:
            tmp_d.unlink(missing_ok=True)
            tmp_p.unlink(missing_ok=True)
    print("HR_NAMED_SCREENING_FRONTEND_INSTALLED")
    print("HR_EVIDENCE_ACTIONS_ALIGNED")
    print("HR_COMPACT_PDF_COMPOSER_INSTALLED")
    print("ORIGINAL_EOS_MONGO_GIT_HEAD_UNTOUCHED")
    print("BACKUP_DASHBOARD="+str(backup_dash))
    print("BACKUP_PDF="+str(backup_pdf))


if __name__=="__main__":
    main()

# ARTIFACT: scripts/hr_safe_named_screening_sync.py
# VERSION: v1.0.0-NAMED-SCREENING-FRONTEND-ONLY
# AUTHORITY BOUNDARY: Local frontend reconciliation only.
# TENANT POSTURE: Existing authorized HR tenant preserved.
# FAIL-CLOSED POSTURE: Unknown source revisions or local edits block replacement.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
