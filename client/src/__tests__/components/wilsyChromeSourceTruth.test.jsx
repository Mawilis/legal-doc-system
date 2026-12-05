/**
 * TITLE: WILSY OS Global Chrome Source Truth and Multi-Tenant Cockpit Certificate
 * VERSION: v1.0.0-NO-FABRICATED-ENTERPRISE-STATUS
 * AUTHORITY: Client-only presentation; Python EOS owns authorization and evidence.
 * EPITOME: Every tenant receives no invented user, verified status, metric or audit.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/wilsyChromeSourceTruth.test.jsx
 * COLLABORATION / OWNERSHIP: Shared Chrome, Headquarters, CRM, Legal, HR, Finance and Security.
 * CERTIFICATION / UPDATE DATE: 2026-12-05
 * CHANGELOG: v1.0.0-NO-FABRICATED-ENTERPRISE-STATUS verifies no hardcoded Founder, fabricated statistics or browser-authored audit; caller-bound actions only.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19; GDPR Article 32.
 * SECURITY / PRIVACY POSTURE: Synthetic tenant data; no provider credentials.
 * TENANT BOUNDARY: Tests two distinct tenants and verifies identity labels are source-bound.
 * AUTHORITY BOUNDARY: No test changes IAM or records business commands.
 * FINANCIAL AUTHORITY BOUNDARY: Kennel EOS exclusively; no settlement inference.
 */
import React from 'react';
import {fireEvent,render,screen,within} from '@testing-library/react';
import {describe,it,expect,vi} from 'vitest';
import {WilsyIdentityPlate,WilsyCommandIdentityCockpit} from '../../components/chrome/WilsyChromePrimitives.jsx';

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
               {id:'crm',label:'CRM',description:'EOS CRM',status:'ready'}]}
      telemetry={[{id:'revenue',label:'Verified revenue',value:3500}]}
      onRouteLaunch={onRouteLaunch} onReceiptLog={onReceiptLog}/>);
    expect(screen.getByRole('button',{name:/unverified People/})).toBeDisabled();
    const crm=screen.getByRole('button',{name:/ready CRM/});
    fireEvent.click(crm);
    expect(onRouteLaunch).toHaveBeenCalledTimes(1);
    expect(screen.getByText('Not verified')).toBeInTheDocument();
    expect(onReceiptLog).not.toHaveBeenCalled();
  });

  it('requires exact source verification for a metric and emits only UI intent with an actual correlation ID',()=>{
    const onReceiptLog=vi.fn();
    render(<WilsyCommandIdentityCockpit identity={{tenantId:'tenant-b',correlationId:'CID-X'}}
      routes={[{id:'work',label:'Work',description:'Authorized tasks',status:'ready'}]}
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
 * VERSION: v1.0.0-NO-FABRICATED-ENTERPRISE-STATUS
 * AUTHORITY BOUNDARY: Assertions only; no IAM role or EOS event mutations.
 * TENANT POSTURE: Synthetic independent tenants; no WILSY owner fallbacks.
 * FAIL-CLOSED POSTURE: Missing identity, readiness and metrics are explicitly unverified.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS only.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
