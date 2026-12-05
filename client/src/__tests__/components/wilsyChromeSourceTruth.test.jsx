/**
 * TITLE: WILSY OS Global Chrome Source Truth and Multi-Tenant Cockpit Certificate
 * VERSION: v1.1.3-READABLE-UNVERIFIED-KPI-CERT
 * AUTHORITY: Client-only presentation; Python EOS owns authorization and evidence.
 * EPITOME: Every tenant receives no invented user, verified status, metric or audit.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/wilsyChromeSourceTruth.test.jsx
 * COLLABORATION / OWNERSHIP: Shared Chrome, Headquarters, CRM, Legal, HR, Finance and Security.
 * CERTIFICATION / UPDATE DATE: 2026-12-05
 * CHANGELOG: v1.1.3-READABLE-UNVERIFIED-KPI-CERT requires readable mixed-case unverified KPI statuses while guarding zero as real source data.
 * HISTORICAL CHANGELOG: v1.1.2-SOURCE-BOUND-KPI-TRUTH-CERT denied fabricated ACTIVE metrics.
 * HISTORICAL CHANGELOG: v1.1.1-EXPLICIT-MODULE-ROUTE-VERIFY-CERT rejected cosmetic ready route labels without source verification.
 * HISTORICAL CHANGELOG: v1.1.0-SOURCE-BOUND-COMMAND-RAIL-CERT added source sync, controlled search and actual action callback tests.
 * HISTORICAL CHANGELOG: v1.0.1-TENANT-SCOPE-KEYBOARD-CERT verified no fake tenant switching and accessible keyboard action.
 * HISTORICAL CHANGELOG: v1.0.0-NO-FABRICATED-ENTERPRISE-STATUS verifies no invented identities, statistics or browser audit.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Synthetic tenant data; no provider credentials.
 * TENANT BOUNDARY: Tests two distinct tenants and verifies identity labels are source-bound.
 * AUTHORITY BOUNDARY: No test changes IAM or records business commands.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; no settlement inference.
 */
import React from 'react';
import {fireEvent,render,screen,within} from '@testing-library/react';
import {describe,it,expect,vi} from 'vitest';
import {WilsyIdentityPlate,WilsyTenantScopeControl,WilsyCommandIdentityCockpit,WilsyCommandTopRail,WilsyMetricTile} from '../../components/chrome/WilsyChromePrimitives.jsx';

describe('source-owned WILSY enterprise cockpit',()=>{
  it('does not invent identity, verification, count or module readiness when sources are absent',()=>{
    const {container}=render(<WilsyCommandIdentityCockpit/>);
    expect(screen.getByText('Identity not verified')).toBeInTheDocument();
    expect(screen.getByText('Verification unavailable')).toBeInTheDocument();
    expect(screen.getByText('No authorized application routes verified for this session.')).toBeInTheDocument();
    expect(screen.getByText('Operational metrics not verified by a source.')).toBeInTheDocument();
    expect(container.textContent).not.toContain('Wilson Khanyezi');
    expect(container.textContent).not.toContain('CID-WILSYROOT');
    expect(container.textContent).not.toContain('Contracts verified');
    expect(container.textContent).not.toContain('Receipts logged');
    expect(screen.getByRole('button',{name:'Authenticate session'})).toBeDisabled();
  });

  it('renders supplied tenant identity independently for unrelated tenants',()=>{
    const first=render(<WilsyIdentityPlate name="Acme Operations" tenantName="Acme Ltd"
      tenantId="tenant-acme" statusLabel="Session not verified" />);
    expect(within(first.container).getByText('Acme Operations')).toBeInTheDocument();
    expect(within(first.container).getByText('Acme Ltd')).toBeInTheDocument();
    expect(first.container.textContent).not.toContain('Wilsy OS Root');
    const second=render(<WilsyIdentityPlate name="Boreal Manager" tenantName="Boreal Group"
      tenantId="tenant-boreal" statusLabel="Verified by EOS" statusVerified/>);
    expect(within(second.container).getByText('Boreal Manager')).toBeInTheDocument();
    expect(within(second.container).getByText('Boreal Group')).toBeInTheDocument();
    expect(second.container.textContent).not.toContain('tenant-acme');
    first.unmount();second.unmount();
  });

  it('disables unbound actions and does not manufacture persistent audit receipts',()=>{
    const onRouteLaunch=vi.fn();
    const onReceiptLog=vi.fn();
    render(<WilsyCommandIdentityCockpit identity={{tenantId:'tenant-a',name:'Tenant A'}}
      routes={[{id:'hr',label:'People',description:'EOS HR',status:'unverified'},
               {id:'crm',label:'CRM',description:'EOS CRM',status:'ready',sourceVerified:true}]}
      telemetry={[{id:'revenue',label:'Verified revenue',value:3500}]}
      onRouteLaunch={onRouteLaunch} onReceiptLog={onReceiptLog}/>);
    expect(screen.getByRole('button',{name:/Not verified People/})).toBeDisabled();
    const crm=screen.getByRole('button',{name:/ready CRM/});
    fireEvent.click(crm);
    expect(onRouteLaunch).toHaveBeenCalledTimes(1);
    expect(screen.getByText('Not verified')).toBeInTheDocument();
    expect(onReceiptLog).not.toHaveBeenCalled();
  });

  it('does not invent success for generic KPIs and preserves verified zero',()=>{
    const stale=render(<WilsyMetricTile label="Revenue" value={750000}
      status="ACTIVE" evidence="Unverified ledger"/>);
    expect(within(stale.container).getByText('Not verified')).toBeInTheDocument();
    expect(within(stale.container).getAllByText('Not verified').length).toBeGreaterThanOrEqual(1);
    expect(stale.container.textContent).not.toContain('750000');
    stale.unmount();

    const genuineZero=render(<WilsyMetricTile label="Incidents" value={0}
      sourceVerified status="CURRENT" evidence="EOS incident source"/>);
    expect(within(genuineZero.container).getByText('0')).toBeInTheDocument();
    expect(within(genuineZero.container).getByText('CURRENT')).toBeInTheDocument();
    genuineZero.unmount();
  });
  it('does not present Founder authority, live sync or a decorative search as operational truth',()=>{
    const {container}=render(<WilsyCommandTopRail primaryAction="Approve" syncLabel="Live sync"/>);
    expect(container.textContent).not.toContain('Founder Command');
    expect(screen.getByText('Source not verified')).toBeInTheDocument();
    expect(screen.getByRole('searchbox',{name:'Search authorized workspace'})).toBeDisabled();
    expect(screen.getByRole('button',{name:'Approve'})).toBeDisabled();
  });
  it('provides a real accessible controlled search only when source callbacks are supplied',()=>{
    const onSearchChange=vi.fn(),onSearchSubmit=vi.fn();
    const {container}=render(<WilsyCommandTopRail searchValue="finance"
      onSearchChange={onSearchChange} onSearchSubmit={onSearchSubmit}
      syncLabel="EOS synchronized" syncVerified primaryAction="Open work"
      onPrimaryAction={()=>{}}/>);
    const search=screen.getByRole('searchbox',{name:'Search authorized workspace'});
    expect(search).not.toBeDisabled();
    fireEvent.change(search,{target:{value:'finance approvals'}});
    expect(onSearchChange).toHaveBeenCalledWith('finance approvals');
    fireEvent.submit(within(container).getByRole('search'));
    expect(onSearchSubmit).toHaveBeenCalledWith('finance');
    expect(screen.getByText('EOS synchronized')).toBeInTheDocument();
    expect(screen.getByRole('button',{name:'Open work'})).toBeEnabled();
  });
  it('does not pretend a tenant scope can switch without a verified action and is keyboard operable when bound',()=>{
    const inert=render(<WilsyTenantScopeControl tenantName="Acme" tenantId="tenant-a"
      tenantOptions={[{tenantId:'tenant-a',label:'Acme'},{tenantId:'tenant-b',label:'Boreal'}]}/>);
    expect(within(inert.container).queryByRole('combobox')).not.toBeInTheDocument();
    expect(within(inert.container).queryByRole('button')).not.toBeInTheDocument();
    inert.unmount();

    const open=vi.fn();
    const bound=render(<WilsyTenantScopeControl tenantName="Acme" tenantId="tenant-a"
      onClick={open}/>);
    const control=within(bound.container).getByRole('button',{name:'Tenant Scope'});
    fireEvent.keyDown(control,{key:'Enter'});
    fireEvent.keyDown(control,{key:' '});
    expect(open).toHaveBeenCalledTimes(2);
    bound.unmount();

    const changed=vi.fn();
    const switching=render(<WilsyTenantScopeControl tenantName="Acme" tenantId="tenant-a"
      tenantOptions={[{tenantId:'tenant-a',label:'Acme'},{tenantId:'tenant-b',label:'Boreal'}]}
      onTenantChange={changed}/>);
    fireEvent.change(within(switching.container).getByRole('combobox',{name:'Tenant Scope'}),
      {target:{value:'tenant-b'}});
    expect(changed).toHaveBeenCalledTimes(1);
    switching.unmount();
  });

  it('refuses a cosmetically ready module without its source verification flag',()=>{
    const onRouteLaunch=vi.fn();
    render(<WilsyCommandIdentityCockpit
      routes={[{id:'finance',label:'Finance',description:'Payment operations',status:'ready'}]}
      onRouteLaunch={onRouteLaunch}/>);
    const finance=screen.getByRole('button',{name:/Not verified Finance/});
    expect(finance).toBeDisabled();
    fireEvent.click(finance);
    expect(onRouteLaunch).not.toHaveBeenCalled();
  });
  it('requires exact source verification for a metric and emits only UI intent with an actual correlation ID',()=>{
    const onReceiptLog=vi.fn();
    render(<WilsyCommandIdentityCockpit identity={{tenantId:'tenant-b',correlationId:'CID-X'}}
      routes={[{id:'work',label:'Work',description:'Authorized tasks',status:'ready',sourceVerified:true}]}
      telemetry={[{id:'tasks',label:'Completed tasks',value:8,verified:true}]}
      onRouteLaunch={()=>{}} onReceiptLog={onReceiptLog}/>);
    expect(screen.getByText('8')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:/ready Work/}));
    expect(onReceiptLog).toHaveBeenCalledWith(expect.objectContaining({
      kind:'UI_INTENT_ONLY',tenantId:'tenant-b',seal:'CID-X',type:'route_launch_intent'
    }));
  });
});

/* ARTIFACT: client/src/__tests__/components/wilsyChromeSourceTruth.test.jsx
 * VERSION: v1.1.3-READABLE-UNVERIFIED-KPI-CERT
 * AUTHORITY BOUNDARY: Assertions only; no IAM role or EOS event mutations.
 * TENANT POSTURE: Synthetic independent tenants; no WILSY owner fallbacks.
 * FAIL-CLOSED POSTURE: Missing identity, readiness and metrics are explicitly unverified.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS only.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
