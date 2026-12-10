"""
TITLE: WILSY HR Screening Contrast and EOS Identity UX Safe Hotfix
VERSION: v1.0.2-EXISTING-VERIFIED-EVIDENCE-GUIDANCE
AUTHORITY: Local engineering operator; presentation-only reconciliation.
EPITOME: Apply readable screening heading and actionable EOS identity states to modified frontend.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr_screening_readability_hotfix.py
COLLABORATION / OWNERSHIP: HR canonical React workspace.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.0.2-EXISTING-VERIFIED-EVIDENCE-GUIDANCE restores accessible heading, humane case and route-specific name status without touching EOS or applicant custody.
COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
SECURITY / PRIVACY POSTURE: Candidate and reviewer names remain EOS-only; no local identity substitutions.
TENANT BOUNDARY: Existing authorized current exact-tenant request retained.
AUTHORITY BOUNDARY: Frontend guidance only, no IAM or stage transition changes.
FINANCIAL AUTHORITY BOUNDARY: None.
"""
from pathlib import Path
from datetime import datetime
import os
import re
import shutil
import subprocess
import tempfile

TARGET = Path("client/src/components/hr/HrDashboard.jsx")
REF = "FETCH_HEAD"
NEW_VERSION = "v4.80.2-EVIDENCE-DECISION-SEPARATION"

def stop(code):
    raise SystemExit("WILSY_SCREENING_UX_STOP: " + code)

def one(source, text, code):
    if source.count(text) != 1:
        stop(code + "_COUNT_" + str(source.count(text)))
    return source.index(text)

def remote_source():
    p = subprocess.run(["git", "show", REF + ":" + str(TARGET)],
                       capture_output=True, text=True)
    if p.returncode or NEW_VERSION not in p.stdout:
        stop("REVIEWED_REMOTE_REVISION_UNAVAILABLE")
    return p.stdout

def exact_range(source, begin, end, label):
    a = one(source, begin, label + "_START")
    b = source.find(end, a + len(begin))
    if b < 0:
        stop(label + "_END_MISSING")
    return a, b

def replace_range(local, remote, begin, end, label):
    a,b = exact_range(local, begin, end, "LOCAL_" + label)
    c,d = exact_range(remote, begin, end, "REMOTE_" + label)
    return local[:a] + remote[c:d] + local[b:]

def main():
    if not Path("AGENTS.md").is_file() or not TARGET.is_file():
        stop("RUN_FROM_REPOSITORY_ROOT")
    original = TARGET.read_text()
    remote = remote_source()
    if "getHiringScreeningIdentity(" not in original or "screeningIdentity" not in original:
        stop("EOS_IDENTITY_CLIENT_NOT_PRESENT")
    title = re.compile(r'<strong\b[^>]*>\s*Create screening report in WILSY\s*</strong>')
    local_titles=list(title.finditer(original))
    remote_titles=list(title.finditer(remote))
    if len(local_titles)!=1 or len(remote_titles)!=1:
        stop("SCREENING_TITLE_NOT_UNIQUE")
    updated=(original[:local_titles[0].start()] +
             remote[remote_titles[0].start():remote_titles[0].end()] +
             original[local_titles[0].end():])
    # Replace just the identity UI; no unrelated applicant form, evidence
    # delivery or modal controls are modified.
    start='                      <div role="status" aria-live="polite" style={{display:\'grid\',gap:5'
    end='                      <label style={{fontSize:13,color:\'#183451\',display:\'grid\',gap:5}}>Material reviewed'
    updated=replace_range(updated,remote,start,end,"IDENTITY_PRESENTATION")

    # Match the scoped CSS rule, not a generic application stylesheet.
    # The stronger selector enforces contrast even when legacy typography has
    # important white/gold text-fill declarations.
    css_anchor=".wilsyScreeningDecision .screeningEvidenceHeading strong{color:#173451!important;-webkit-text-fill-color:#173451!important}"
    css_start=".wilsyScreeningDecision strong.screeningReportTitle{"
    if css_start not in updated:
        idx=one(updated,css_anchor,"SCREENING_EVIDENCE_CSS")
        remote_begin=one(remote,css_start,"REMOTE_TITLE_STYLE")
        remote_end=one(remote,css_anchor,"REMOTE_EVIDENCE_STYLE")
        if remote_begin>=remote_end:
            stop("REMOTE_STYLE_BOUNDARIES_INVALID")
        updated=updated[:idx]+remote[remote_begin:remote_end]+updated[idx:]

    state="  const [screeningIdentity,setScreeningIdentity] = useState({status:'IDLE',record:null});"
    retry="  const [screeningIdentityRefresh,setScreeningIdentityRefresh] = useState(0);"
    if retry not in updated:
        one(updated,state,"STATE_HOOK")
        updated=updated.replace(state,state+"\n"+retry,1)
    fetch_start="    hrService.getHiringScreeningIdentity(candidate.candidate_id,tenantId)"
    fetch_end="    return ()=>{active=false;};"
    updated=replace_range(updated,remote,fetch_start,fetch_end,"IDENTITY_READ_HANDLER")

    old_deps="     hiringCommand.item?.stage,hiringCommand.scopeKey,tenantId,tenantScopeKey]);"
    new_deps="     hiringCommand.item?.stage,hiringCommand.scopeKey,tenantId,tenantScopeKey,screeningIdentityRefresh]);"
    if new_deps not in updated:
        one(updated,old_deps,"IDENTITY_EFFECT_DEPENDENCIES")
        updated=updated.replace(old_deps,new_deps,1)
    if updated.count("const [screeningIdentityRefresh")!=1:
        stop("IDENTITY_RETRY_HOOK_DUPLICATE")
    if not all(x in updated for x in
        ("WebkitTextFillColor:'#173451'",
         "Retry identity check",
         "ROUTE_UNAVAILABLE",
         "screeningIdentityRefresh")):
        stop("EXPECTED_UI_INVARIANTS_MISSING")
    if TARGET.read_text()!=original:
        stop("CONCURRENT_LOCAL_EDIT")
    backup_dir=Path.home()/"wilsy-hr-checkpoints"
    backup_dir.mkdir(mode=0o700,parents=True,exist_ok=True)
    backup=backup_dir/("HrDashboard-before-screening-ux-"+
        datetime.now().strftime("%Y%m%d-%H%M%S-%f")+".jsx")
    shutil.copy2(TARGET,backup)
    backup.chmod(0o600)
    with tempfile.TemporaryDirectory(prefix="wilsy-screening-ux-") as tmp:
        scratch=Path(tmp)/"HrDashboard.jsx"
        scratch.write_text(updated)
        parsers=[Path("client/node_modules/.bin/esbuild"),
                 Path("node_modules/.bin/esbuild")]
        parser=next((p.resolve() for p in parsers if p.is_file()),None)
        if parser:
            check=subprocess.run([str(parser),str(scratch),"--loader:.jsx=jsx",
                                 "--outfile="+str(Path(tmp)/"parsed.js")],
                                 capture_output=True,text=True)
            if check.returncode:
                print(check.stderr[-1600:])
                stop("JSX_PARSER_FAILED; ORIGINAL_UNTOUCHED")
            print("WILSY_SCREENING_JSX_SYNTAX_PASS")
        else:
            print("WILSY_SCREENING_JSX_NOT_VERIFIED; VITE_CHECK_REQUIRED")
    staged=TARGET.with_name(TARGET.name+".screening-ux-stage")
    if staged.exists():
        stop("STAGING_COLLISION")
    try:
        staged.write_text(updated)
        os.chmod(staged,TARGET.stat().st_mode & 0o777)
        if TARGET.read_text()!=original:
            stop("CONCURRENT_LOCAL_EDIT")
        os.replace(staged,TARGET)
    finally:
        staged.unlink(missing_ok=True)
    print("WILSY_SCREENING_CONTRAST_RESTORED")
    print("WILSY_SCREENING_IDENTITY_GUIDANCE_READABLE")
    print("WILSY_EOS_AND_MONGO_UNTOUCHED")
    print("GIT_HEAD_UNCHANGED")
    print("BACKUP_PATH="+str(backup))

if __name__ == "__main__":
    main()

# ARTIFACT: scripts/hr_screening_readability_hotfix.py
# VERSION: v1.0.2-EXISTING-VERIFIED-EVIDENCE-GUIDANCE
# AUTHORITY BOUNDARY: Local presentation-only integration.
# TENANT POSTURE: Existing exact tenant identity read unchanged.
# FAIL-CLOSED POSTURE: Unknown markup or invalid parser blocks file mutation.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
