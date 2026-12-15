/**
 * TITLE: WILSY OS candidate activation
 * VERSION: v1.0.0-CANDIDATE-SELF-SERVICE
 * AUTHORITY: EOS candidate activation and global MFA services.
 * EPITOME: Redeem a single candidate-scoped challenge outside workforce sessions.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/CandidateActivation.jsx
 * COLLABORATION / OWNERSHIP: App, candidate principal router and global authentication.
 * CERTIFICATION / UPDATE DATE: 2026-12-15
 * CHANGELOG: v1.0.0-CANDIDATE-SELF-SERVICE adds isolated password and authenticator enrollment.
 * COMPLIANCE: POPIA section 19, GDPR article 32, WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No browser persistence, analytics or workforce cookies.
 * TENANT BOUNDARY: Secret-bound tenant and subject resolved in EOS.
 * AUTHORITY BOUNDARY: Activation does not issue sessions or grant consent.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively.
 */
import React,{useLayoutEffect,useRef,useState} from 'react';

const ink={color:'#173451',WebkitTextFillColor:'#173451'};
const input={...ink,width:'100%',boxSizing:'border-box',background:'white',border:'1px solid #64748b',
  borderRadius:6,padding:9,minHeight:42,marginTop:6};

/** @description Candidate-only activation. Login and consent always require new explicit actions.
 * @collaboration App and the same-origin candidate activation router.
 * @institutional Keep one-use tokens out of requests for application assets, history and logs. */
export default function CandidateActivation(){
  const token=useRef('');
  const [setup,setSetup]=useState(null);
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState('');
  const [done,setDone]=useState(false);
  const id=window.location.pathname.match(/^\/candidate-activation\/([A-Za-z0-9._:-]{1,180})$/)?.[1];
  useLayoutEffect(()=>{
    if(!token.current){
      const fragment=new URLSearchParams(window.location.hash.slice(1));
      window.history.replaceState(null,'',window.location.pathname);
      if(id&&fragment.getAll('token').length===1&&/^[A-Za-z0-9_-]{40,128}$/.test(fragment.get('token')))
        token.current=fragment.get('token');
      else setError('Invalid activation link. Request a new link from the hiring team.');
    }
  },[id]);
  async function submit(event){
    event.preventDefault();
    if(!token.current||busy)return;
    const values=new FormData(event.currentTarget);
    event.currentTarget.reset();
    setBusy(true);setError('');
    try{
      const result=await fetch('/api/hr/candidate-principal-activation/candidates/'+encodeURIComponent(id)
        +(setup?'/mfa-confirm':'/mfa-setup'),{method:'POST',credentials:'omit',cache:'no-store',
        referrerPolicy:'no-referrer',redirect:'error',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({activation_token:token.current,...(setup
          ?{mfa_challenge_token:setup.mfa_challenge_token,code:values.get('code')}
          :{password:values.get('password')})})});
      const row=await result.json();
      if(!result.ok){
        setError(row.detail==='CANDIDATE_MFA_CODE_REJECTED'?'Code rejected. Enter a new authenticator code.'
          :result.status===404?'Link expired or already used. Sign in or request a new link.'
          :result.status===422?'Check your password or code and try again.'
          :'Activation unavailable. Contact the hiring team for help.');
      }else if(!setup&&row.mfa_challenge_token&&row.secret&&row.principal_id)setSetup(row);
      else if(setup&&row.candidate_id===id&&row.principal_id===setup.principal_id
        &&row.tenant_id&&row.principal_status==='ACTIVE'&&row.membership_status==='ACTIVE'){
        token.current='';setSetup(null);setDone(row.tenant_id);
      }else throw new Error('Unverified activation');
    }catch{setError('Activation outcome unknown. Check access before retrying.');}
    finally{setBusy(false);}
  }
  return <main style={{...ink,background:'white',maxWidth:440,margin:'5vh auto',padding:24,
    borderRadius:14,fontSize:16,overflowWrap:'anywhere'}}>
    <h1 style={{...ink,fontSize:23,textTransform:'none'}}>Activate candidate access</h1>
    {done?<p role="status" style={{color:'#166534',WebkitTextFillColor:'#166534'}}>Account activated. <a style={ink}
      href={'/login?capacity=candidate&workspace='+encodeURIComponent(done)}>Sign in to manage interview consent</a></p>:
      <form onSubmit={submit} style={{display:'grid',gap:16}}>
        {setup?<><p style={ink}>Add this setup key to your authenticator app. Keep it private.</p>
          <code style={ink}>{setup.secret}</code>
          <label style={ink}>Authenticator code<input name="code" required inputMode="numeric"
            autoComplete="one-time-code" pattern="[0-9]{6}" style={input}/></label></>
          :<label style={ink}>Choose a password (15–64 characters)<input name="password" type="password" autoComplete="new-password"
            minLength={15} maxLength={64} required style={input}/></label>}
        <button disabled={busy||Boolean(error&&!token.current)} style={{...input,background:'#173c70',color:'white',
          WebkitTextFillColor:'white'}}>{busy?'Checking…':setup?'Activate account':'Set up authenticator'}</button>
      </form>}
    {error&&<p role="alert" style={{color:'#991b1b',WebkitTextFillColor:'#991b1b'}}>{error}</p>}
  </main>;
}
/* ARTIFACT: CandidateActivation.jsx
 * VERSION: v1.0.0-CANDIDATE-SELF-SERVICE
 * AUTHORITY BOUNDARY: Candidate challenge and authenticator verification in EOS.
 * TENANT POSTURE: Challenge-derived tenant only.
 * FAIL-CLOSED POSTURE: Missing or mismatched activation receipts deny completion.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
