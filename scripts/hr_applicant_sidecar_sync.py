# TITLE: Live isolated applicant sidecar synchronization
# VERSION: v1.0.0-LIVE-APPLICANT-BRIDGE
# AUTHORITY: Local synthetic HR engineering only.
# EPITOME: Attach a narrow encrypted applicant API without restarting original EOS.
# ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr_applicant_sidecar_sync.py
# COLLABORATION / OWNERSHIP: EOS and HR transport.
# CERTIFICATION / UPDATE DATE: 2026-12-11
# CHANGELOG: v1.0.0-LIVE-APPLICANT-BRIDGE guards existing database and publishes verified local bridge.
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
        require(db['wilsy_hr_protected_applicant_profiles'].count_documents({})==0 and db['wilsy_hr_protected_applicant_profile_events'].count_documents({})==0,'EXISTING_CIPHERTEXT_REQUIRES_ORIGINAL_KEY_RECOVERY')
    directory=Path.home().resolve()/'.wilsy-isolated-applicant-keys'
    directory.mkdir(mode=0o700,exist_ok=True)
    require(not directory.is_symlink() and directory.stat().st_uid==os.getuid() and stat.S_IMODE(directory.stat().st_mode)==0o700,'KEY_DIRECTORY_DENIED')
    key=directory/(dbname+'.key')
    if not key.exists():
        fd=os.open(key,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'wb') as f: f.write(secrets.token_bytes(32)); f.flush(); os.fsync(f.fileno())
    require(not key.is_symlink() and key.stat().st_uid==os.getuid() and stat.S_IMODE(key.stat().st_mode)==0o600 and key.stat().st_size==32,'KEY_CUSTODY_DENIED')
    source=Path(tempfile.mkdtemp(prefix='wilsy-applicant-sidecar-'))/'src'
    subprocess.run(['git','worktree','add','--detach',str(source),'f88b18efd9d1ec2b96bade8fcfcdef645dd5596f'],check=True)
    local=repo/'client/src/services/hrService.js'
    canonical=source/'client/src/services/hrService.js'
    old=local.read_text(); new=canonical.read_text()
    if 'const resolveApplicantSidecar = async' not in old:
        helper=new[new.index('const resolveApplicantSidecar = async'):new.index('const postHiringCommand = async')]
        pairs=[('const postHiringCommand = async (',helper+'const postHiringCommand = async ('),('const response = await api.post(endpoint, sanitizePayload(payload || {}), {\n      headers: {',"const sidecar = ['/hr/hiring/profiles','/hr/hiring/candidates/intake'].includes(endpoint) ? await resolveApplicantSidecar(scopedTenantId) : {};\n    const response = await api.post(endpoint, sanitizePayload(payload || {}), {\n      ...sidecar,\n      headers: {"),("const response = await api.get('/hr/hiring/profiles/readiness', {\n    headers:","const response = await api.get('/hr/hiring/profiles/readiness', {\n    ...await resolveApplicantSidecar(requireTenantScope(tenantId)),\n    headers:")]
        for a,b in pairs:
            require(old.count(a)==1,'LOCAL_TRANSPORT_ANCHOR_MISMATCH')
            old=old.replace(a,b,1)
    with tempfile.TemporaryDirectory() as tmp:
        t=Path(tmp)/'hrService.mjs';t.write_text(old)
        subprocess.run(['node','--check',str(t)],check=True)
    manifest=repo/'client/public/wilsy-isolated-applicant-bridge.json'
    require(not manifest.exists() and not manifest.is_symlink(),'EXISTING_BRIDGE_REQUIRES_REVIEW')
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
                with urlopen(Request(base+'/api/hr/hiring/profiles/readiness',headers={'Authorization':'Bearer '+token,'X-Tenant-ID':tenant,'Origin':origin}),timeout=2) as res:
                    require(json.load(res).get('state')=='CONFIGURED_UNVERIFIED','READINESS_DENIED')
                break
            except (HTTPError,URLError,TimeoutError): time.sleep(.3)
        else: raise RuntimeError('AUTHENTICATED_READINESS_FAILED')
        backup=source.parent/'hrService.original.js';shutil.copy2(local,backup)
        tmp=manifest.with_suffix('.tmp')
        tmp.write_text(json.dumps({'schema':'WILSY-ISOLATED-APPLICANT-BRIDGE/V1','tenant_id':tenant,'origin':base,'vite_origin':origin}))
        tmp.chmod(0o600);tmp.replace(manifest)
        local.write_text(old)
        print('APPLICANT_SIDECAR_AUTHENTICATED_READINESS_VERIFIED')
        print('APPLICANT_BRIDGE_PUBLISHED; ORIGINAL_EOS_AND_MONGO_UNTOUCHED')
    except BaseException:
        child.terminate()
        raise

if __name__=='__main__':
    try: main()
    except Exception as e:
        print('SYNC_STOPPED: '+(str(e) if isinstance(e,RuntimeError) else type(e).__name__),file=sys.stderr)
        sys.exit(1)
# ARTIFACT: scripts/hr_applicant_sidecar_sync.py
# VERSION: v1.0.0-LIVE-APPLICANT-BRIDGE
# AUTHORITY BOUNDARY: Existing EOS IAM.
# TENANT POSTURE: Synthetic only.
# FAIL-CLOSED POSTURE: No existing ciphertext or ambiguous process accepted.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
