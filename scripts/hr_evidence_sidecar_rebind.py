# TITLE: Live isolated evidence bridge rebind
# VERSION: v1.0.0-EXACT-COMPANY-EVIDENCE-REBIND
# AUTHORITY: Local synthetic HR engineering only.
# EPITOME: Bind existing evidence sidecar to current verified company.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr_evidence_sidecar_rebind.py
# COLLABORATION / OWNERSHIP: EOS HR evidence engineering.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.0-EXACT-COMPANY-EVIDENCE-REBIND preserves applicant process and uses database-specific evidence key.
# COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
# SECURITY / PRIVACY POSTURE: Owner-only key; no credentials logged.
# TENANT BOUNDARY: Exact synthetic company.
# AUTHORITY BOUNDARY: Existing EOS IAM only.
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
        existing=db['wilsy_hr_isolated_candidate_evidence_ciphertexts'].count_documents({})
        require(db['wilsy_hr_protected_applicant_profiles'].count_documents({'tenant_id':tenant})>0,'APPLICANT_CUSTODY_REQUIRED')
    require(origin.startswith('http://127.0.0.1:'),'EXACT_VITE_ORIGIN_REQUIRED')
    directory=Path.home().resolve()/'.wilsy-isolated-applicant-keys'
    require(directory.is_dir() and not directory.is_symlink() and directory.stat().st_uid==os.getuid() and stat.S_IMODE(directory.stat().st_mode)==0o700,'KEY_DIRECTORY_DENIED')
    key=directory/(dbname+'.evidence.key')
    if not key.exists():
        require(existing==0,'EXISTING_EVIDENCE_REQUIRES_ORIGINAL_KEY')
        fd=os.open(key,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'wb') as f: f.write(secrets.token_bytes(32)); f.flush(); os.fsync(f.fileno())
    require(not key.is_symlink() and key.stat().st_uid==os.getuid() and stat.S_IMODE(key.stat().st_mode)==0o600 and key.stat().st_size==32,'KEY_CUSTODY_DENIED')
    source=Path(tempfile.mkdtemp(prefix='wilsy-evidence-rebind-'))/'src'
    subprocess.run(['git','worktree','add','--detach',str(source),'b44757859ac5fa285f41ead1a62d8d760ffecd02'],check=True)
    manifest=repo/'client/public/wilsy-isolated-candidate-evidence-bridge.json'
    require(not manifest.is_symlink(),'BRIDGE_SYMLINK_DENIED')
    if manifest.exists():
        require(manifest.is_file() and manifest.stat().st_uid==os.getuid(),'BRIDGE_OWNER_DENIED')
        previous=json.loads(manifest.read_text())
        require(previous.get('schema')=='WILSY-ISOLATED-HR-EVIDENCE-BRIDGE/V1','UNKNOWN_BRIDGE_SCHEMA')
        shutil.copy2(manifest,source.parent/'previous-evidence-bridge.json')
    with socket.socket() as s:
        s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    newenv={k:v for k,v in env.items() if not k.startswith('AWS_')}
    newenv.update(PYTHONPATH=str(source),AWS_EC2_METADATA_DISABLED='true',AWS_SHARED_CREDENTIALS_FILE=os.devnull,AWS_CONFIG_FILE=os.devnull,WILSY_HR_APPLICANT_KMS_PROVIDER='ISOLATED_AESGCM',WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER='ISOLATED_AESGCM_MONGO',WILSY_HR_ENGINEERING_MODE='isolated',WILSY_ENGINEERING_HR_EVIDENCE_SIDECAR='1',WILSY_HR_EVIDENCE_TENANT=tenant,WILSY_HR_EVIDENCE_ORIGIN=origin,WILSY_HR_EVIDENCE_KEY_FILE=str(key))
    base=f'http://127.0.0.1:{port}'
    log=source.parent/'sidecar.log'
    with log.open('ab') as f:
        child=subprocess.Popen([sys.executable,'-m','uvicorn','tools.eos.engineering.isolated_candidate_evidence_sidecar:app','--host','127.0.0.1','--port',str(port),'--no-access-log'],cwd=source,env=newenv,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
    try:
        for _ in range(100):
            require(child.poll() is None,'EVIDENCE_SIDECAR_EXITED: '+str(log))
            try:
                with urlopen(Request(base+'/api/hr/hiring/candidates/CND-CHECK/evidence/EVD-CHECK/V1',headers={'Authorization':'Bearer '+token,'X-Tenant-ID':tenant,'Origin':origin}),timeout=2): pass
            except HTTPError as e:
                if e.code==404 and b'CANDIDATE_EVIDENCE_NOT_FOUND' in e.read(4096): break
            except (URLError,TimeoutError): pass
            time.sleep(.3)
        else: raise RuntimeError('EVIDENCE_AUTHENTICATED_READ_PREFLIGHT_FAILED')
        tmp=manifest.with_suffix('.tmp')
        require(not tmp.exists() and not tmp.is_symlink(),'BRIDGE_TEMP_EXISTS')
        fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'w') as f: json.dump({'schema':'WILSY-ISOLATED-HR-EVIDENCE-BRIDGE/V1','tenant_id':tenant,'origin':base,'vite_origin':origin},f)
        tmp.replace(manifest)
        print('EVIDENCE_SIDECAR_AUTHORIZED_READ_VERIFIED')
        print('EVIDENCE_BRIDGE_REBOUND; APPLICANT_SIDECAR_AND_MONGO_UNTOUCHED')
    except BaseException:
        child.terminate()
        raise

if __name__=='__main__':
    try: main()
    except Exception as e:
        print('SYNC_STOPPED: '+(str(e) if isinstance(e,RuntimeError) else type(e).__name__),file=sys.stderr)
        sys.exit(1)
# ARTIFACT: scripts/hr_evidence_sidecar_rebind.py
# VERSION: v1.0.0-EXACT-COMPANY-EVIDENCE-REBIND
# AUTHORITY BOUNDARY: Existing EOS IAM.
# TENANT POSTURE: Exact synthetic only.
# FAIL-CLOSED POSTURE: Scope and authenticated read required.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
