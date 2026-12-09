"""
TITLE: WILSY Live HR Evidence Sidecar Non-Destructive Launcher
VERSION: v1.1.0-MANAGED-SIDECAR-LIFETIME
AUTHORITY: Local authenticated WILSY Engineering synthetic HR operator only.
EPITOME: Start a sidecar limited to evidence transport using the existing test company IAM while retaining its original applicant key process.
ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/scripts/hr_isolated_evidence_sidecar_launch.py
COLLABORATION / OWNERSHIP: Existing isolated HR runner, corrected evidence source, EOS test auth, protected synthetic Mongo and Vite public bridge.
CERTIFICATION / UPDATE DATE: 2026-12-09
CHANGELOG: v1.1.0-MANAGED-SIDECAR-LIFETIME adds a process-identity-bound lifetime guard that stops the evidence API on original EOS termination and removes only its own bridge file, keeping encrypted storage and key intact.\nHISTORICAL CHANGELOG: v1.0.0-EXACT-OWNED-NONDESTRUCTIVE-SIDECAR checks exact source company, token issuer, Mongo, Vite and backup before launching a narrow second process and publishing only its loopback port.
COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32.
SECURITY / PRIVACY POSTURE: Never prints credentials, candidate details, JWT or crypto key; key is 32 random bytes in a mode-0600 owner file.
TENANT BOUNDARY: Exact recovered browser tenant and localhost replica set only.
AUTHORITY BOUNDARY: Existing authorized HR session used solely for fail-closed evidence route probe; no roles minted.
FINANCIAL AUTHORITY BOUNDARY: No finance actions.
TRANSACTION BOUNDARY: Original API, database content, Git HEAD, Vite and Docker untouched; new key and config file are the only persistent preparation.
FAIL-CLOSED POSTURE: Any missing provenance, unexpected process, absent backup or failed independent IAM preflight withholds publication.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import secrets
import socket
import stat
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

import psutil
from pymongo import MongoClient

EXPECTED_TENANT = "browser-tenant-4a0dd5530e8f485594164053e534c0df"
EXPECTED_DATABASE = "wilsy_l8_8m_r3_engineering_c46322e9ce964db7829a"
EXPECTED_MONGO_PORT = 65418
EXPECTED_REQUISITION = "REQ-B2738F6B017A122E2C6E1273"
SOURCE_BRANCH = "eos/hr-live-evidence-sidecar-no-restart-20261209"
BRIDGE_NAME = "wilsy-isolated-candidate-evidence-bridge.json"
KEYFILE = Path.home() / "wilsy-hr-checkpoints" / "synthetic-candidate-evidence-v1.key"
CHECKPOINT = Path.home() / "wilsy-hr-checkpoints" / "talent-acquisition-recovery-v2.enc"


def deny(code: str):
    raise RuntimeError(code)


def safe_host(origin: str):
    o=urlsplit(origin)
    if (o.scheme!="http" or o.hostname!="127.0.0.1" or not o.port
        or o.username or o.password or o.path not in ("","/")
        or o.query or o.fragment):
        deny("SIDECAR_ORIGINAL_VITE_ORIGIN_DENIED")
    return o


def original_practice():
    matches=[]
    for path in Path(tempfile.gettempdir()).glob("wilsy-hr-practice-*.json"):
        try:
            if path.is_symlink() or path.stat().st_uid != os.getuid() or path.stat().st_mode & 0o077:
                continue
            obj=json.loads(path.read_text())
            if obj.get("tenant_id")==EXPECTED_TENANT:
                safe_host(obj.get("origin",""))
                if (obj.get("scope")!="DISPOSABLE_HR_BUSINESS_ONLY"
                    or obj.get("production_certified") is not False
                    or set(obj.get("actors",{})) != {"hr_manager","hr_director"}):
                    deny("SIDECAR_DESCRIPTOR_AUTHORITY_DENIED")
                matches.append((path,obj))
        except (ValueError,OSError,TypeError):
            continue
    if len(matches)!=1:
        deny("SIDECAR_UNIQUE_ORIGINAL_SESSION_REQUIRED")
    return matches[0]


def running_eos(path: Path):
    matched=[]
    for proc in psutil.process_iter():
        try:
            a=proc.cmdline()
            if "tools.eos.api.server:app" not in a or "uvicorn" not in a:
                continue
            env=proc.environ()
            if env.get("WILSY_ENGINEERING_HR_PRACTICE_STATE_FILE") != str(path):
                continue
            mongo=urlsplit(env.get("MONGODB_URI",""))
            if (mongo.scheme!="mongodb" or mongo.hostname!="127.0.0.1"
                or mongo.port!=EXPECTED_MONGO_PORT
                or mongo.path!="/"+EXPECTED_DATABASE or mongo.username or mongo.password
                or env.get("WILSY_ENGINEERING_MANAGED_HR")!="1"
                or env.get("WILSY_ENGINEERING_TEST_MODE")!="isolated"
                or env.get("WILSY_HR_APPLICANT_KMS_PROVIDER")!="ISOLATED_AESGCM"
                or not env.get("WILSY_JWT_SECRET")
                or env.get("WILSY_ENV")!="test" or env.get("ENV")!="development"):
                deny("SIDECAR_ORIGINAL_EOS_SCOPE_DENIED")
            matched.append((proc,env))
        except (psutil.NoSuchProcess,psutil.AccessDenied,ValueError,IndexError):
            continue
    if len(matched)!=1:
        deny("SIDECAR_ONE_LIVE_ORIGINAL_EOS_REQUIRED")
    return matched[0]


def readback() -> None:
    uri=(f"mongodb://127.0.0.1:{EXPECTED_MONGO_PORT}/{EXPECTED_DATABASE}"
         "?replicaSet=wilsyVendorCertRS&directConnection=true")
    client=MongoClient(uri,serverSelectionTimeoutMS=4000)
    try:
        hello=client.admin.command("hello")
        if hello.get("setName")!="wilsyVendorCertRS":
            deny("SIDECAR_MONGO_REPLICA_MISMATCH")
        row=client[EXPECTED_DATABASE]["wilsy_headcount_requisitions"].find_one({
            "tenant_id":EXPECTED_TENANT,"requisition_id":EXPECTED_REQUISITION,
        })
        if not row or row.get("status")!="APPROVED" or row.get("revision")!=3:
            deny("SIDECAR_ORIGINAL_REQUISITION_UNVERIFIED")
    finally:
        client.close()


def _read(url: str, token: str, *, origin: str = "", tenant: str=EXPECTED_TENANT):
    headers={"X-Tenant-ID":tenant,"Authorization":"Bearer "+token}
    if origin:
        headers["Origin"]=origin
    req=Request(url,headers=headers)
    try:
        with urlopen(req,timeout=3) as response:
            return response.status, response.read(4096)
    except HTTPError as exc:
        return exc.code,exc.read(4096)
    except (URLError,OSError):
        return 0,b""


def available_port()->int:
    sock=socket.socket()
    try:
        sock.bind(("127.0.0.1",0))
        return int(sock.getsockname()[1])
    finally:
        sock.close()


def keyfile():
    KEYFILE.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    if KEYFILE.parent.stat().st_mode & 0o077:
        deny("SIDECAR_KEY_DIRECTORY_NOT_PRIVATE")
    if not KEYFILE.exists():
        fd=os.open(KEYFILE,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,"wb") as f:
            f.write(secrets.token_bytes(32))
    if (KEYFILE.is_symlink() or KEYFILE.stat().st_uid!=os.getuid()
        or stat.S_IMODE(KEYFILE.stat().st_mode)!=0o600
        or KEYFILE.stat().st_size!=32):
        deny("SIDECAR_KEYFILE_CUSTODY_DENIED")


def main():
    repo=Path.cwd().resolve()
    try:
        if not (repo/"AGENTS.md").is_file():
            deny("SIDECAR_REPO_ROOT_REQUIRED")
        if not CHECKPOINT.is_file() or CHECKPOINT.stat().st_size < 100:
            deny("SIDECAR_ORIGINAL_CHECKPOINT_REQUIRED")
        readback()
        path,desc=original_practice()
        proc,env=running_eos(path)
        origin=desc["origin"].rstrip("/")
        with urlopen(origin,timeout=4) as response:
            if response.status!=200:
                deny("SIDECAR_ORIGINAL_VITE_UNREACHABLE")
        token=desc["actors"]["hr_manager"]["access_token"]
        if not isinstance(token,str) or len(token)<50:
            deny("SIDECAR_MANAGER_TOKEN_UNAVAILABLE")
        # No applicant key or EOS/Python process is touched.
        keyfile()
        fetch=subprocess.run(
            ["git","fetch","--no-tags","origin",SOURCE_BRANCH],
            cwd=repo,timeout=30,check=False,capture_output=True,text=True)
        if fetch.returncode:
            deny("SIDECAR_SOURCE_FETCH_FAILED")
        commit=subprocess.run(["git","rev-parse","FETCH_HEAD"],cwd=repo,
                              check=True,capture_output=True,text=True).stdout.strip()
        source=Path(tempfile.mkdtemp(prefix="wilsy-evidence-sidecar-"))/"src"
        result=subprocess.run(["git","worktree","add","--detach",str(source),commit],
                              cwd=repo,check=False,capture_output=True,text=True)
        if result.returncode:
            deny("SIDECAR_SOURCE_ISOLATION_FAILED")
        exe=proc.cmdline()[0]
        if not Path(exe).is_file():
            exe=proc.exe()
        if not Path(exe).is_file():
            deny("SIDECAR_ORIGINAL_PYTHON_UNAVAILABLE")
        # Secret values stay in process environment, not arguments or logs.
        newenv=dict(env)
        newenv.update({
            "PYTHONPATH":str(source),
            "WILSY_HR_CANDIDATE_EVIDENCE_PROVIDER":"ISOLATED_AESGCM_MONGO",
            "WILSY_HR_ENGINEERING_MODE":"isolated",
            "WILSY_ENGINEERING_HR_EVIDENCE_SIDECAR":"1",
            "WILSY_HR_EVIDENCE_TENANT":EXPECTED_TENANT,
            "WILSY_HR_EVIDENCE_ORIGIN":origin,
            "WILSY_HR_EVIDENCE_KEY_FILE":str(KEYFILE),
        })
        port=available_port()
        log=source.parent/"evidence.log"
        with log.open("ab") as output:
            child=subprocess.Popen(
                [exe,"-m","uvicorn",
                 "tools.eos.engineering.isolated_candidate_evidence_sidecar:app",
                 "--host","127.0.0.1","--port",str(port)],
                env=newenv,cwd=source,stdin=subprocess.DEVNULL,
                stdout=output,stderr=subprocess.STDOUT,start_new_session=True,
            )
        try:
            code=0
            base=f"http://127.0.0.1:{port}"
            for _ in range(45):
                if child.poll() is not None:
                    deny("SIDECAR_PROCESS_EXITED")
                code,payload=_read(
                    base+"/api/hr/hiring/candidates/CND-CHECK/evidence/EVD-CHECK/V1",
                    token,origin=origin)
                if code==404 and b"CANDIDATE_EVIDENCE_NOT_FOUND" in payload:
                    break
                time.sleep(.3)
            else:
                deny("SIDECAR_AUTHORIZED_READ_PREFLIGHT_FAILED")
            bridge=repo/"client"/"public"/BRIDGE_NAME
            if bridge.is_symlink() or (bridge.exists() and bridge.is_file()):
                deny("SIDECAR_BRIDGE_FILE_ALREADY_EXISTS")
            bridge.write_text(json.dumps({
                "schema":"WILSY-ISOLATED-HR-EVIDENCE-BRIDGE/V1",
                "tenant_id":EXPECTED_TENANT,"origin":base,
                "vite_origin":origin,
            },separators=(",",":")))
            bridge.chmod(0o600)
            # The original managed EOS owns this disposable test company's
            # lifetime. Stop the evidence service if that exact source exits;
            # encrypted records and their owner-only key remain recoverable.
            guardian = """
import json, os, pathlib, psutil, signal, sys, time
parent_pid, parent_birth, child_pid, child_birth = int(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4])
bridge = pathlib.Path(sys.argv[5])
while True:
    try:
        parent=psutil.Process(parent_pid)
        child=psutil.Process(child_pid)
        if (abs(parent.create_time()-parent_birth)>0.5 or
            not parent.is_running() or parent.status()==psutil.STATUS_ZOMBIE):
            break
        if abs(child.create_time()-child_birth)>0.5 or not child.is_running():
            sys.exit(0)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        break
    time.sleep(2)
try:
    child=psutil.Process(child_pid)
    if abs(child.create_time()-child_birth)<0.5:
        child.terminate()
except (psutil.NoSuchProcess, psutil.AccessDenied):
    pass
try:
    obj=json.loads(bridge.read_text())
    if obj.get("origin")=="http://127.0.0.1:"+sys.argv[6]:
        bridge.unlink()
except (OSError,ValueError):
    pass
"""
            watchdog_env={key:os.environ[key] for key in ("PATH","HOME","VIRTUAL_ENV")
                          if key in os.environ}
            with log.open("ab") as output:
                watcher=subprocess.Popen(
                    [sys.executable,"-c",guardian,str(proc.pid),
                     repr(proc.create_time()),str(child.pid),
                     repr(psutil.Process(child.pid).create_time()),
                     str(bridge),str(port)],
                    stdin=subprocess.DEVNULL,stdout=output,stderr=subprocess.STDOUT,
                    env=watchdog_env,cwd=repo,start_new_session=True,
                )
            if watcher.poll() is not None:
                bridge.unlink(missing_ok=True)
                deny("SIDECAR_LIFETIME_GUARD_FAILED")
            print("EVIDENCE_SIDECAR_AUTHORIZED_READ_VERIFIED")
            print("EVIDENCE_SIDECAR_RUNNING_PORT="+str(port))
            print("EVIDENCE_BRIDGE_PUBLISHED")
            print("ORIGINAL_APPLICANT_ENCRYPTION_PROCESS_UNTOUCHED")
            print("Keep your original Engineering test company running.")
        except Exception:
            if child.poll() is None:
                child.terminate()
            raise
    except (RuntimeError,subprocess.SubprocessError,OSError,ValueError) as error:
        print("SIDECAR_DENIED: "+(str(error) if isinstance(error,RuntimeError)
                              else type(error).__name__),file=sys.stderr)
        raise SystemExit(1) from None


if __name__=="__main__":
    main()

# ARTIFACT: scripts/hr_isolated_evidence_sidecar_launch.py
# VERSION: v1.1.0-MANAGED-SIDECAR-LIFETIME
# AUTHORITY BOUNDARY: Local guarded process launcher; existing exact source IAM required.
# TENANT POSTURE: Original synthetic tenant and old issuer process preserved.
# FAIL-CLOSED POSTURE: No working candidate evidence endpoint or key = no published bridge.
# FINANCIAL EXECUTION AUTHORITY: None.
# END OF WILSY OS SOVEREIGN ARTIFACT
