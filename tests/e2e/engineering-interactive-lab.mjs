/**
 * TITLE: WILSY OS Engineering Interactive Isolated Browser Lab
 * VERSION: v1.5.0-BLOCKED-ROUTE-EVIDENCE
 * AUTHORITY: WILSY OS Core Governance.
 * EPITOME: Let an operator physically inspect real WILSY UI against a disposable
 *   authenticated tenant, never the user's live Hiring or paying-tenant database.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/tests/e2e/engineering-interactive-lab.mjs
 * COLLABORATION / OWNERSHIP: run-browser-cert.mjs, isolated Engineering browser runner.
 * CERTIFICATION / UPDATE DATE: 2026-12-08.
 * CHANGELOG: v1.5.0-BLOCKED-ROUTE-EVIDENCE permits a strictly nonpassing BLOCKED screenshot when an unavailable module redirects to another local route, while preventing wrong-route OBSERVED_PASS and capturing expected/actual routes.
 * CHANGELOG: v1.4.0-EXACT-HEAD-SUITE-EVIDENCE admits only recent complete local source-test manifests matching current clean Git HEAD and all required suites, and marks stale/missing evidence explicitly without inferring release authorization.
 * CHANGELOG: v1.3.0-OPERATOR-ROUTE-AND-DOM-CERT rejects misleading observations on another HQ section and independently verifies live operator console headings/controls before advertising manual readiness.
 * CHANGELOG: v1.2.1-EVIDENCE-JSON-NEWLINE-CORRECTION restores valid JSON newline handling in atomic operator receipts and terminal prompts.
 * CHANGELOG: v1.2.0-OPERATOR-REVIEW-CONSOLE adds isolated operator-side multi-module browser review, source-revision-bound manual evidence and screenshots, without granting the synthetic tenant platform authority or permitting release.
 * CHANGELOG: v1.1.0-KERNEL-PROXY-DIAGNOSTICS certifies the exact isolated /api/kernel transport before showing the lab, then records bounded browser request failures, route and HTTP errors without exposing token, headers or response contents.
 * CHANGELOG: v1.0.1-ISOLATED-CHROME-AND-EVIDENCE prefers configured Chrome, confines browser requests to the isolated origin and preserves receipt when the operator closes the browser.
 * CHANGELOG: v1.0.0-MANUAL-UI-ACCEPTANCE opens real Engineering UI, navigable
 *   modules, keeps synthetic session alive for manual inspection, and records
 *   a bounded diagnostic receipt without tokens or request/response bodies.
 * SECURITY / PRIVACY: Never print token, identity material, request body or cookies.
 * TENANT: Only runner-generated disposable UUID fixture in loopback EOS/Vite.
 * AUTHORITY: Manual inspection is not certified production or employment admission.
 */
import fs from 'node:fs';
import path from 'node:path';
import { tmpdir } from 'node:os';
import { execFileSync } from 'node:child_process';
import { chromium } from '@playwright/test';

const statePath = process.env.BROWSER_CERT_STATE;
const url = process.env.BROWSER_CERT_BASE_URL;
const evidence = process.env.WILSY_HEADQUARTERS_EVIDENCE_DIR;
if (process.env.WILSY_ENGINEERING_TEST_MODE !== 'isolated'
  || process.env.WILSY_ENV === 'production'
  || process.env.ENV === 'production'
  || !process.stdin.isTTY || !process.stdout.isTTY
  || !statePath || !evidence
  || !/^http:\/\/127\.0\.0\.1:\d+$/.test(url || '')) {
  throw new Error('ENGINEERING_INTERACTIVE_ISOLATION_REQUIRED');
}
const state = JSON.parse(fs.readFileSync(statePath, 'utf8'));
if (!/^wilsy_l8_8m_r3_[a-zA-Z0-9_-]+$/.test(state.database_name || '')
  || !state.actors?.tenant_owner?.access_token) {
  throw new Error('ENGINEERING_DISPOSABLE_AUTHENTICATED_FIXTURE_REQUIRED');
}
const executablePath = process.env.WILSY_BROWSER_EXECUTABLE;
// Check actual Vite -> isolated EOS transport, not merely Vite's HTML readiness.
const kernelUrl = url + '/api/kernel';
const kernelController = new AbortController();
const kernelTimeout = setTimeout(() => kernelController.abort(), 6000);
let kernelStatus = 'UNVERIFIED';
try {
  const response = await fetch(kernelUrl, {
    headers: { Accept: 'application/json' },
    signal: kernelController.signal,
    redirect: 'error',
  });
  kernelStatus = response.status;
  if (!response.ok) throw new Error('ENGINEERING_KERNEL_PROXY_HTTP_' + response.status);
  const responseBody = await response.json();
  if (!responseBody || typeof responseBody !== 'object' || Array.isArray(responseBody)) {
    throw new Error('ENGINEERING_KERNEL_PROXY_INVALID_PAYLOAD');
  }
} catch (error) {
  const code = String(error?.message || error?.name || 'UNKNOWN')
    .replace(/[^A-Z0-9_]/gi, '_').slice(0,80);
  throw new Error('ENGINEERING_KERNEL_PROXY_UNREACHABLE_' + code);
} finally {
  clearTimeout(kernelTimeout);
}
process.stdout.write('Verified isolated Vite -> EOS kernel HTTP ' + kernelStatus + '.\n');
const browser = await chromium.launch({
  headless: false,
  ...(executablePath && fs.existsSync(executablePath) ? { executablePath } : {}),
});
const context = await browser.newContext({
  viewport: { width: 1440, height: 900 }, timezoneId: 'Africa/Johannesburg',
  baseURL: url,
});
await context.route('**/*', async route => {
  const destination = route.request().url();
  if (destination.startsWith(url + '/') || destination.startsWith('data:')
    || destination.startsWith('blob:')) await route.continue();
  else await route.abort('blockedbyclient');
});
const page = await context.newPage();
const pageErrors = [];
const failures = [];
const requestFailures = [];
page.on('requestfailed', request => {
  if (requestFailures.length >= 30) return;
  const address = new URL(request.url());
  requestFailures.push({
    path: address.origin === url ? address.pathname : '[OFF_ORIGIN]',
    method: request.method(),
    failure: String(request.failure()?.errorText || 'UNKNOWN').slice(0,100),
  });
});
page.on('pageerror', error => { if (pageErrors.length < 30) pageErrors.push(error.name); });
page.on('response', response => {
  if (response.status() >= 500 && failures.length < 30) {
    const endpoint = new URL(response.url());
    failures.push({ path: endpoint.pathname, status: response.status() });
  }
});
const INSPECTION_ROUTES = Object.freeze([
  ['engineering','Engineering delivery','/headquarters?section=engineering'],
  ['hiring','People · Hiring and interviews','/people/hiring'],
  ['people-overview','People · Overview','/people/overview'],
  ['hr-workspace','People · HR work','/headquarters?section=hr-workspace'],
  ['onboarding','People · Onboarding','/people/onboarding'],
  ['offers','People · Offers','/people/offers'],
  ['my-work','My Work','/my-work'],
  ['projects','Projects','/headquarters?section=projects'],
  ['operations','Operations','/headquarters?section=operations'],
  ['diagnostics','System diagnostics','/headquarters?section=diagnostics'],
  ['finance','Finance','/headquarters?section=finance'],
  ['sales','Sales','/headquarters?section=sales'],
  ['crm','CRM','/headquarters?section=crm'],
  ['customer-success','Customer Success','/headquarters?section=customer-success'],
  ['pos','Point of Sale','/headquarters?section=pos'],
  ['security','Security','/headquarters?section=security'],
  ['analytics','Analytics','/headquarters?section=reports'],
  ['ai','AI & Intelligence','/headquarters?section=intelligence'],
  ['candidate','Candidate portal','/candidate-portal/interviews'],
]);
const repoRoot = path.resolve(new URL('../..', import.meta.url).pathname);
const sourceRevision = (() => {
  try {
    const value = execFileSync('git', ['rev-parse', 'HEAD'], {
      cwd: repoRoot, encoding: 'utf8', timeout: 3000,
      stdio: ['ignore','pipe','ignore'],
    }).trim();
    return /^[0-9a-f]{40}$/.test(value) ? value : 'UNVERIFIED';
  } catch { return 'UNVERIFIED'; }
})();
const localSuiteEvidence = (() => {
  const root = path.join(tmpdir(), 'wilsy-engineering-acceptance');
  const missing = {status:'NO_CURRENT_SOURCE_EVIDENCE', passed:0, required:0};
  if (sourceRevision === 'UNVERIFIED' || !fs.existsSync(root)) return missing;
  try {
    const candidates = fs.readdirSync(root)
      .filter(name => /^run-[0-9a-f]{32}$/.test(name))
      .map(name => ({name, filename:path.join(root,name,'manifest.json')}))
      .filter(entry => fs.existsSync(entry.filename))
      .sort((a,b) => fs.statSync(b.filename).mtimeMs - fs.statSync(a.filename).mtimeMs)
      .slice(0,30);
    for (const entry of candidates) {
      const stats = fs.lstatSync(entry.filename);
      if (!stats.isFile() || stats.size > 100000) continue;
      const manifest = JSON.parse(fs.readFileSync(entry.filename,'utf8'));
      const finished = Date.parse(manifest.finished_at);
      const required = manifest.required_suites;
      const results = manifest.suite_results;
      if (manifest.schema !== 'WILSY-ENGINEERING-ACCEPTANCE/V1' ||
          manifest.source_revision !== sourceRevision ||
          manifest.tracked_tree_clean !== true ||
          manifest.result !== 'PASSED' ||
          manifest.scope !== 'LOCAL_SYNTHETIC_SOURCE_TESTS_ONLY' ||
          manifest.production_certified !== false ||
          manifest.mongo_included !== true ||
          !Array.isArray(required) || required.length < 18 ||
          !required.includes('hiring-client') ||
          !required.includes('engineering-ui') ||
          !required.includes('interview-mongo') ||
          !Array.isArray(manifest.failed_suites) ||
          manifest.failed_suites.length !== 0 ||
          !results || typeof results !== 'object' ||
          !required.every(name => results[name] === 'PASSED') ||
          !/^[0-9a-f]{128}$/.test(manifest.evidence_sha3_512 || '') ||
          !Number.isFinite(finished) ||
          finished > Date.now() + 300000 ||
          Date.now() - finished > 86400000) continue;
      return {
        status:'LOCAL_SOURCE_SUITES_PASSED', passed:required.length,
        required:required.length, source_revision:sourceRevision,
        evidence_sha3_512:manifest.evidence_sha3_512,
        production_certified:false,
      };
    }
  } catch { return missing; }
  return missing;
})();
const manualReviews = [];
fs.mkdirSync(evidence, { recursive: true, mode: 0o700 });
const writeReceipt = () => {
  const receipt = {
    schema:'WILSY-ENGINEERING-MANUAL-UI/V2',
    scope:'ISOLATED_SYNTHETIC_BROWSER_ONLY',
    source_revision:sourceRevision,
    browser_automated_scope:'ENGINEERING_TENANT_ISOLATION_ONLY',
    operator_review_completed:false,
    production_certified:false, release_approved:false, deployed_verified:false,
    kernel_proxy_status:kernelStatus,
    local_source_suite_evidence:localSuiteEvidence,
    manual_reviews:manualReviews,
    page_error_types:pageErrors, server_failures:failures, request_failures:requestFailures,
    current_path:page.isClosed()?'BROWSER_CLOSED':new URL(page.url()).pathname,
  };
  const output = path.join(evidence,'engineering-manual-receipt.json');
  fs.writeFileSync(output+'.pending',JSON.stringify(receipt,null,2)+'\n',{mode:0o600});
  fs.renameSync(output+'.pending',output);
};

try {
  await page.addInitScript(({ token }) => {
    localStorage.setItem('wilsy_auth_token', token);
    localStorage.setItem('token', token);
  }, { token: state.actors.tenant_owner.access_token });
  await page.goto('/headquarters?section=engineering', { waitUntil: 'domcontentloaded' });

  // Operator controls are deliberately separate from the authenticated
  // synthetic tenant app. This preserves platform-owner IAM isolation.
  const inspector = await context.newPage();
  await inspector.exposeFunction('openTestRoute', async moduleId => {
    const item = INSPECTION_ROUTES.find(entry => entry[0] === moduleId);
    if (!item || page.isClosed()) throw new Error('ENGINEERING_UNKNOWN_OR_CLOSED_ROUTE');
    await page.goto(item[2], { waitUntil:'domcontentloaded' });
    await page.bringToFront();
    return item[2];
  });
  await inspector.exposeFunction('recordTestReview', async ({moduleId,status,note}) => {
    const item = INSPECTION_ROUTES.find(entry => entry[0] === moduleId);
    if (!item || !['OBSERVED_PASS','ISSUE_FOUND','BLOCKED'].includes(status)
        || manualReviews.length >= 100 || page.isClosed()) {
      throw new Error('ENGINEERING_REVIEW_INVALID');
    }
    const detail=String(note||'').trim().slice(0,500);
    if (detail.length < 6) throw new Error('ENGINEERING_REVIEW_NOTE_REQUIRED');
    const actual=new URL(page.url());
    const expected=new URL(item[2],url);
    const mismatched = actual.pathname !== expected.pathname ||
      (expected.searchParams.has('section') &&
       actual.searchParams.get('section') !== expected.searchParams.get('section'));
    // When a module is not mounted or authorized, the real app may redirect.
    // Document that as BLOCKED, never as successful source coverage.
    if (actual.origin !== url || (mismatched && status !== 'BLOCKED')) {
      throw new Error('ENGINEERING_REVIEW_ROUTE_MISMATCH');
    }
    const imageName='engineering-review-'+String(manualReviews.length+1).padStart(3,'0')+'.png';
    await page.screenshot({path:path.join(evidence,imageName),fullPage:false});
    manualReviews.push({
      module:moduleId, route:actual.pathname,
      expected_route:expected.pathname + expected.search,
      actual_route:actual.pathname + actual.search,
      status, note:detail, screenshot:imageName,
      source_revision:sourceRevision, captured_at:new Date().toISOString(),
      production_certified:false,
    });
    writeReceipt();
    return {count:manualReviews.length, screenshot:imageName};
  });
  const html=`<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>WILSY Engineering inspection</title>
<style>
*{box-sizing:border-box}body{margin:0;font:14px system-ui,sans-serif;color:#172b46;background:#f3f6fb}
header{background:#102744;color:white;padding:18px 24px}header h1{margin:0;font-size:19px}header p{font-size:12px;color:#dce6f4}
main{max-width:960px;padding:16px;margin:auto;display:grid;gap:14px}
section{padding:16px;background:white;border:1px solid #cbd5e1;border-radius:9px}
h2{font-size:15px;margin:0 0 10px}p{line-height:1.5}
label{display:block;font-weight:650;margin:9px 0 5px}select,textarea,button{font:inherit;border-radius:7px}
select,textarea{width:100%;padding:8px;border:1px solid #94a3b8;background:white;color:#172b46}
textarea{min-height:65px}button{border:1px solid #173f75;background:#173f75;color:white;padding:9px 12px;cursor:pointer}
button:focus-visible,select:focus-visible,textarea:focus-visible{outline:3px solid #2563eb;outline-offset:2px}
small{color:#4b5f7a}.warning{color:#884915;font-weight:700}.ok{color:#19673a;font-weight:700}
</style></head><body>
<header><h1>WILSY Engineering · UI certification workbench</h1>
<p>Operator-only inspector · separate from the synthetic tenant's authority</p></header>
<main><section><h2>Release verification state</h2>
<p><span class="ok">Isolated engineering browser passed</span> ·
<span class="warning">Full module acceptance outstanding</span> ·
<span class="warning">Production deployment not certified</span></p>
<p><small>Source revision: ${sourceRevision} · Isolated EOS proxy: HTTP ${kernelStatus}.
Local suites: ${localSuiteEvidence.status === 'LOCAL_SOURCE_SUITES_PASSED' ? localSuiteEvidence.passed + '/' + localSuiteEvidence.required + ' passed for this source revision' : 'no complete current-revision evidence'}.
This tool records observations, not CI, release approval or production state.</small></p></section>
<section><h2>1. Open actual module UI</h2>
<label for="module">Module</label><select id="module"></select>
<p><button type="button" id="open">Open in isolated WILSY app tab</button></p>
<small>Use the real app tab to interact. Return to this console tab to record your evidence.
Unavailable fixture permissions are BLOCKED, not passed.</small></section>
<section><h2>2. Record physical inspection</h2>
<label for="result">Observed outcome</label><select id="result">
<option value="ISSUE_FOUND">Issue found</option>
<option value="BLOCKED">Blocked by fixture, source or authorization</option>
<option value="OBSERVED_PASS">Observed behavior passed (not production certified)</option></select>
<label for="note">Observed actions and result</label>
<textarea id="note" maxlength="500" placeholder="Expected behavior and actual result (at least 6 characters)"></textarea>
<p><button type="button" id="capture">Capture screenshot and save evidence</button></p>
<p id="feedback" role="status" aria-live="polite"></p></section>
<section><h2>3. Governing release chain</h2>
<p>Manual UI → source-owned EOS readback → independent security and tenant gates →
exact-head CI → authorized release approval → deployed runtime verification.</p>
<p class="warning">No automatic merge, production status promotion, invented delivery or employee enrollment.</p>
<small>End the browser session by pressing Enter in Terminal. Screenshots and a source-linked JSON report remain in the evidence directory.</small>
</section></main>
<script>
const routes=${JSON.stringify(INSPECTION_ROUTES)};
const select=document.getElementById('module');
for(const entry of routes){const opt=document.createElement('option');opt.value=entry[0];opt.textContent=entry[1];select.append(opt);}
const feedback=document.getElementById('feedback');
document.getElementById('open').onclick=async()=>{
try{await window.openTestRoute(select.value);feedback.textContent='Opened the isolated app tab.';}
catch(error){feedback.textContent=String(error.message||error);}
};
document.getElementById('capture').onclick=async()=>{
try{const saved=await window.recordTestReview({
moduleId:select.value,status:document.getElementById('result').value,
note:document.getElementById('note').value});
feedback.textContent='Evidence '+saved.count+' saved: '+saved.screenshot;
document.getElementById('note').value='';
}catch(error){feedback.textContent='NOT RECORDED: '+String(error.message||error);}
};
</script></body></html>`;
  await inspector.setContent(html);
  if (!await inspector.getByRole('heading', {
      name: 'WILSY Engineering · UI certification workbench',
    }).isVisible() ||
    await inspector.locator('#module option').count() !== INSPECTION_ROUTES.length ||
    !await inspector.getByRole('button', {
      name: 'Capture screenshot and save evidence',
    }).isEnabled()) {
    throw new Error('ENGINEERING_OPERATOR_CONSOLE_DOM_UNVERIFIED');
  }
  await inspector.bringToFront();
  writeReceipt();
  process.stdout.write(
    '\nWILSY ENGINEERING · OPERATOR CERTIFICATION REVIEW\n'
    + 'Two tabs are open: the operator inspection console and the isolated tenant app.\n'
    + 'Use the console to open modules and capture observations.\n'
    + 'Press ENTER to finish; no manual result authorizes production.\n\n'
  );
  await new Promise(resolve => process.stdin.once('data',resolve));
  if (!page.isClosed()) {
    await page.screenshot({path:path.join(evidence,'engineering-manual-final.png'),fullPage:false});
  }
  writeReceipt();
  process.stdout.write('Engineering manual evidence saved; production_certified=false.\n');
} finally {
  await context.close();
  await browser.close();
}

/* ARTIFACT: tests/e2e/engineering-interactive-lab.mjs
 * VERSION: v1.5.0-BLOCKED-ROUTE-EVIDENCE
 * AUTHORITY BOUNDARY: UI inspection only, no production acceptance.
 * TENANT POSTURE: Disposable isolated fixture.
 * FAIL-CLOSED POSTURE: No TTY, unexpected host or production env is denied.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
