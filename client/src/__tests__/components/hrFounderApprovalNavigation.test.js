/**
 * HR03 Owner approval entry — source-contract regression tests.
 * These are static wiring checks; live authenticated EOS readback remains
 * a separate certification gate.
 */
import {describe,it,expect} from 'vitest';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';

const src=(file)=>readFileSync(resolve(process.cwd(),'src',file),'utf8');
const app=src('App.jsx');
const headquarters=src('components/workspaces/WilsyHeadquartersWorkspace.jsx');
const approvals=src('components/workspaces/FounderOrganizationApprovals.jsx');

describe('Founder organization approval route',()=>{
  it('is reachable as a direct signed-in Owner path and not redirected to Headquarters',()=>{
    expect(app).toContain('<Route path="/headquarters/organization-approvals"');
    expect(app).toContain("user.role === 'tenant_owner' && user.tenantId === 'WILSYTENANT-4CD2FZ4O'");
    expect(app).toContain('<FounderOrganizationApprovals />');
    expect(app).toContain("'/headquarters/organization-approvals'].includes(location.pathname)");
    expect(headquarters).toContain('Organization approvals</button>');
    expect(headquarters).toContain("navigate('/headquarters/organization-approvals')");
    expect(headquarters).toContain("platformOwnerWorkspace && operatingCapacity === 'tenant_owner'");
  });
  it('reads and verifies both source-owned pending queues',()=>{
    expect(approvals).toContain("api.get('/hr/workforce/structure',{headers})");
    expect(approvals).toContain("api.get('/hr/workforce/structure/context',{headers})");
    expect(approvals).toContain("WILSY-HR-ORGANIZATION-REGISTRY/V1");
    expect(approvals).toContain("WILSY-HR-BUSINESS-ACTIVITY-CONTEXT/V1");
    expect(approvals).toContain('SOURCE_UNAVAILABLE');
    expect(approvals).toContain('PERMISSION_DENIED');
  });
  it('requires acknowledgement and EOS approval plus source readback',()=>{
    expect(approvals).toContain("founder_override_acknowledged:true");
    expect(approvals).toContain("if(!permitted || command.status === 'PENDING'");
    expect(approvals).toContain("readback=await api.get");
    expect(approvals).toContain("returned?.status!=='APPROVED'");
    expect(approvals).toContain('no approval occurred.');
  });
});
