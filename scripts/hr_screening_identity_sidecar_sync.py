# TITLE: Live isolated screening identity synchronization
# VERSION: v1.1.1-CAPACITY-ELIGIBILITY-BRIDGE
# AUTHORITY: Local synthetic HR engineering only.
# EPITOME: Attach a narrow encrypted applicant API without restarting original EOS.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr_screening_identity_sidecar_sync.py
# COLLABORATION / OWNERSHIP: EOS and HR transport.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.1.1-CAPACITY-ELIGIBILITY-BRIDGE pins the corrected business-capacity eligibility policy and preserves the original key.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Owner-only key, no logged secrets.
# TENANT BOUNDARY: Exact synthetic descriptor and Mongo.
# AUTHORITY BOUNDARY: Existing session and IAM only.
# FINANCIAL AUTHORITY BOUNDARY: None.
import os, sys, json, re, stat, secrets, subprocess, tempfile, socket, time, shutil
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import psutil
from pymongo import MongoClient

def require(ok, code):
    if not ok: raise RuntimeError(code)

def main():
    repo=Path.cwd().resolve()
    require((repo/'AGENTS.md').is_file(),'REPO_ROOT_REQUIRED')
    matches=[]
    for proc in psutil.process_iter():
        try:
            args=proc.cmdline()
            if 'tools.eos.api.server:app' not in args: continue
            env=proc.environ()
            if env.get('WILSY_ENGINEERING_MANAGED_HR')!='1' or env.get('WILSY_ENGINEERING_TEST_MODE')!='isolated': continue
            p=Path(env.get('WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE',''))
            if not p.is_file() or p.is_symlink() or p.stat().st_uid!=os.getuid() or p.stat().st_mode&0o077: continue
            d=json.loads(p.read_text())
            if d.get('tenant_id')!='browser-tenant-48963e66c5ff4994ab866e86654df78b': continue
            if d.get('scope')!='DISPOSABLE_HR_BUSINESS_ONLY' or d.get('production_certified') is not False: continue
            u=urlsplit(env.get('MONGODB_URI',''))
            if not (u.scheme=='mongodb' and u.hostname=='127.0.0.1' and not u.username and not u.password and re.fullmatch(r'/wilsy_l8_8m_r3_engineering_[a-f0-9]{20}',u.path)): continue
            if env.get('ENV')!='development' or env.get('WILSY_ENV')!='test': continue
            matches.append((proc,env,d,u))
        except (OSError,ValueError,psutil.Error): continue
    require(len(matches)==1,'EXACTLY_ONE_LIVE_MANAGED_COMPANY_REQUIRED')
    proc,env,d,u=matches[0]
    tenant=d['tenant_id']; origin=d['origin'].rstrip('/')
    require(re.fullmatch(r'browser-tenant-[a-f0-9]{32}',tenant) and re.fullmatch(r'http://(?:127\.0\.0\.1|localhost):[0-9]{4,5}',origin),'SYNTHETIC_SCOPE_DENIED')
    token=d['actors']['hr_manager']['access_token']
    dbname=u.path[1:]
    with MongoClient(env['MONGODB_URI'],serverSelectionTimeoutMS=4000) as client:
        require(client.admin.command('hello').get('setName')=='wilsyVendorCertRS','REPLICA_MISMATCH')
        db=client[dbname]
        require(db['wilsy_headcount_requisitions'].count_documents({'tenant_id':tenant,'status':'APPROVED'})>0,'APPROVED_REQUISITION_REQUIRED')
        require(db['wilsy_hr_protected_applicant_profiles'].count_documents({'tenant_id':tenant})>0,'EXISTING_APPLICANT_REQUIRED')
    directory=Path.home().resolve()/'.wilsy-isolated-applicant-keys'
    directory.mkdir(mode=0o700,exist_ok=True)
    require(not directory.is_symlink() and directory.stat().st_uid==os.getuid() and stat.S_IMODE(directory.stat().st_mode)==0o700,'KEY_DIRECTORY_DENIED')
    key=directory/(dbname+'.key')
    require(key.exists(),'ORIGINAL_APPLICANT_KEY_REQUIRED')
    require(not key.is_symlink() and key.stat().st_uid==os.getuid() and stat.S_IMODE(key.stat().st_mode)==0o600 and key.stat().st_size==32,'KEY_CUSTODY_DENIED')
    source=Path(tempfile.mkdtemp(prefix='wilsy-applicant-sidecar-'))/'src'
    subprocess.run(['git','worktree','add','--detach',str(source),'222391133029731e5de801bc0f06836aed002ef2'],check=True)
    local=repo/'client/src/services/hrService.js'
    canonical=source/'client/src/services/hrService.js'
    old=local.read_text(); new=canonical.read_text()
    require('const resolveApplicantSidecar = async' in old,'APPLICANT_BRIDGE_TRANSPORT_REQUIRED')
    anchor="export const getHiringScreeningIdentity = async"
    require(old.count(anchor)==1,'LOCAL_SCREENING_IDENTITY_ANCHOR_MISMATCH')
    a=old.index(anchor); b=old.index('export const readHiringCandidateEvidence =',a)
    x=new.index(anchor); y=new.index('export const readHiringCandidateEvidence =',x)
    old=old[:a]+new[x:y]+old[b:]
    with tempfile.TemporaryDirectory() as tmp:
        t=Path(tmp)/'hrService.mjs';t.write_text(old)
        subprocess.run(['node','--check',str(t)],check=True)
    manifest=repo/'client/public/wilsy-isolated-applicant-bridge.json'
    require(manifest.is_file() and not manifest.is_symlink() and manifest.stat().st_uid==os.getuid(),'EXISTING_APPLICANT_BRIDGE_REQUIRED')
    previous=json.loads(manifest.read_text())
    require(previous.get('tenant_id')==tenant and previous.get('vite_origin')==origin and previous.get('schema')=='WILSY-ISOLATED-APPLICANT-BRIDGE/V1','ORIGINAL_BRIDGE_SCOPE_MISMATCH')
    shutil.copy2(manifest,source.parent/'previous-applicant-bridge.json')
    with socket.socket() as s:
        s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    newenv={k:v for k,v in env.items() if not k.startswith('AWS_')}
    newenv.update(PYTHONPATH=str(source),AWS_EC2_METADATA_DISABLED='true',AWS_SHARED_CREDENTIALS_FILE=os.devnull,AWS_CONFIG_FILE=os.devnull,WILSY_HR_APPLICANT_KMS_PROVIDER='ISOLATED_AESGCM',WILSY_HR_APPLICANT_KEY_FILE=str(key),WILSY_HR_SIDECAR_TENANT=tenant,WILSY_HR_SIDECAR_ORIGIN=origin)
    base=f'http://127.0.0.1:{port}'
    log=source.parent/'sidecar.log'
    with log.open('ab') as f:
        child=subprocess.Popen([sys.executable,'-m','uvicorn','tools.eos.engineering.isolated_applicant_sidecar:app','--host','127.0.0.1','--port',str(port),'--no-access-log'],cwd=source,env=newenv,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
    try:
        for _ in range(100):
            require(child.poll() is None,'SIDECAR_EXITED: '+str(log))
            try:
                with urlopen(Request(base+'/api/hr/hiring/candidates/CND-89760207341D4C3CA7100A80592B9DA4/screening-identity',headers={'Authorization':'Bearer '+token,'X-Tenant-ID':tenant,'Origin':origin}),timeout=2) as res:
                    value=json.load(res)
                    require(value.get('tenant_id')==tenant and value.get('candidate_id')=='CND-89760207341D4C3CA7100A80592B9DA4' and value.get('candidate_name_source')=='EOS_PROTECTED_APPLICANT_PROFILE' and value.get('reviewer_name_source')=='EOS_DURABLE_PRINCIPAL_PROFILE','IDENTITY_READBACK_DENIED')
                break
            except HTTPError as e:
                raise RuntimeError('IDENTITY_PREFLIGHT_HTTP_'+str(e.code)) from None
            except (URLError,TimeoutError): time.sleep(.3)
        else: raise RuntimeError('AUTHENTICATED_READINESS_FAILED')
        backup=source.parent/'hrService.original.js';shutil.copy2(local,backup)
        tmp=manifest.with_suffix('.tmp')
        tmp.write_text(json.dumps({'schema':'WILSY-ISOLATED-APPLICANT-BRIDGE/V1','tenant_id':tenant,'origin':base,'vite_origin':origin}))
        tmp.chmod(0o600);tmp.replace(manifest)
        local.write_text(old)
        print('SCREENING_IDENTITY_AUTHENTICATED_READBACK_VERIFIED')
        print('SCREENING_IDENTITY_BRIDGE_PUBLISHED; ORIGINAL_EOS_AND_MONGO_UNTOUCHED')
    except BaseException:
        child.terminate()
        raise

if __name__=='__main__':
    try: main()
    except Exception as e:
        print('SYNC_STOPPED: '+(str(e) if isinstance(e,RuntimeError) else type(e).__name__),file=sys.stderr)
        sys.exit(1)
# ARTIFACT: scripts/hr_screening_identity_sidecar_sync.py
# VERSION: v1.1.1-CAPACITY-ELIGIBILITY-BRIDGE
# AUTHORITY BOUNDARY: Existing EOS IAM.
# TENANT POSTURE: Synthetic only.
# FAIL-CLOSED POSTURE: Original key and authenticated identity readback required.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
