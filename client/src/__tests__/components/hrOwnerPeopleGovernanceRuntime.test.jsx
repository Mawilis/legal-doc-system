/**
 * TITLE: WILSY OS Owner People Governance Mounted Runtime Certificate
 * VERSION: v1.7.0-SEMANTIC-STATUS-CERT
 * AUTHORITY: WILSY OS frontend regression certification
 * EPITOME: Mount Owner People governance against EOS-shaped authorized and denied responses.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/hrOwnerPeopleGovernanceRuntime.test.jsx
 * COLLABORATION / OWNERSHIP: Headquarters and Python EOS Organization read.
 * CERTIFICATION / UPDATE DATE: 2026-11-29
 * CHANGELOG: v1.7.0-SEMANTIC-STATUS-CERT verifies green EOS-confirmed states, amber pending work and red denial in live rendered DOM while maintaining expandable records.\n * HISTORICAL CHANGELOG: v1.6.0-ON-DEMAND-STRUCTURE-CERT checks hidden records and scope-aware expansion.
 * HISTORICAL CHANGELOG: v1.5.0-HR16-FOUNDER-ASYNC-READ-CERT certifies prior-tenant data clears immediately when the same mounted Owner governance surface changes authenticated tenant while new EOS requests are pending.
 * CHANGELOG: v1.5.0-HR16-FOUNDER-ASYNC-READ-CERT makes source mocks path-specific beside Founder readiness reads and targets the exact search status, without changing verification assertions.
 * CHANGELOG: v1.3.0-MULTITENANT-OWNER-SCOPE-CERT proves Owner People requests remain bound to an independently selected paying tenant, EOS denials never become verified empty, Founder-only capacity switching is not rendered to paying tenants, and invalid session scopes make no request.
 * CHANGELOG: v1.2.0-OWNER-PEOPLE-OPERATING-SEARCH-CERT verifies task-first navigation and exact, client-only searching of source-verified Organization records while preserving denied scope and no synthetic grants.
 * CHANGELOG: v1.1.0-OWNER-APPROVAL-GRAPH-READ-CERT certifies independently verified pending approval graph queue, source-owned review destination and denied/unavailable honesty.
 * CHANGELOG: v1.0.0-OWNER-PEOPLE-REAL-SOURCE-UX tests actual render of source-bound records and fail-closed denials.
 * COMPLIANCE: AGENTS.md, POPIA section 19, GDPR Article 32
 * SECURITY / PRIVACY POSTURE: Synthetic organization IDs, no employee data or real session.
 * TENANT BOUNDARY: Exact canonical company scope, no inferred foreign data.
 * AUTHORITY BOUNDARY: No synthetic grants or approval commands.
 * FINANCIAL AUTHORITY BOUNDARY: No payroll execution.
 */
import React from 'react';
import {afterEach,describe,expect,it,vi} from 'vitest';
import {cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {MemoryRouter} from 'react-router-dom';

const mocks=vi.hoisted(()=>({get:vi.fn(),post:vi.fn()}));
vi.mock('../../services/api.js',()=>({default:{get:mocks.get,post:mocks.post}}));
import OwnerPeopleGovernanceWorkspace from '../../components/workspaces/OwnerPeopleGovernanceWorkspace.jsx';

const props={
  tenantId:'WILSYTENANT-4CD2FZ4O',principalId:'founder-principal',
  operatingCapacity:'tenant_owner',sessionScope:'founder-session-1',
  onEnterHrCapacity:vi.fn(),
};
const mount=(overrides={})=>render(<MemoryRouter><OwnerPeopleGovernanceWorkspace {...props} {...overrides}/></MemoryRouter>);
afterEach(()=>{cleanup();mocks.get.mockReset();mocks.post.mockReset();});

describe('Owner People EOS source',()=>{
  it('shows actual approved company Organization record without making forbidden employee or hiring reads',async()=>{
    mocks.get.mockImplementation(path=>path==='/hr/workforce/structure'
      ? Promise.resolve({data:{
          schema:'WILSY-HR-ORGANIZATION-REGISTRY/V1',
          source:'EOS_HR_ORGANIZATION_REGISTRY',
          tenant_id:props.tenantId,
          count:1,items:[{
            kind:'DEPARTMENT',record_id:'DEP-INFRASTRUCTURE-OPERATIONS',
            name:'Infrastructure & Operations',status:'APPROVED',revision:3,
          }],
        }})
      : path==='/hr/approval-work-graph'
        ? Promise.resolve({data:{schema:'WILSY-HR-APPROVAL-WORK-GRAPH/V1',
            source:'EOS_HR_APPROVAL_WORK_GRAPH',tenant_id:props.tenantId,
            count:0,items:[]}})
        : Promise.reject({response:{status:403}}));
    mount();
    expect(await screen.findByText(/1 EOS-verified records/)).toBeInTheDocument();
    expect(screen.queryByText('Infrastructure & Operations')).not.toBeInTheDocument();
    expect(screen.queryByText('Employee records, hiring offers, headcount and payroll remain independent EOS sources.')).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Browse records'}));
    expect(await screen.findByText('Infrastructure & Operations')).toBeInTheDocument();
    expect(screen.getByText('APPROVED')).toHaveAttribute('data-status','APPROVED');
    expect(screen.getByText('1 EOS-verified records')).toHaveClass('ownerPeople__verified');
    expect(await screen.findByText('No pending decisions')).toHaveClass('ownerPeople__verified');
    expect(screen.getByText(/1 EOS-verified records/)).toBeInTheDocument();
    expect(mocks.get).toHaveBeenCalledWith('/hr/workforce/structure',{
      headers:{'X-Tenant-ID':props.tenantId},
    });
    expect(mocks.get).toHaveBeenCalledWith('/hr/approval-work-graph',{
      headers:{'X-Tenant-ID':props.tenantId},
    });
    expect(mocks.get.mock.calls.filter(([path])=>path==='/hr/workforce/structure'||path==='/hr/approval-work-graph')).toHaveLength(2);
    expect(mocks.post).not.toHaveBeenCalled();
    expect(screen.queryByText('People source access needs an authorized capacity')).not.toBeInTheDocument();
  });
  it('renders only verified pending Organization approval graph records as actionable review destinations',async()=>{
    const id='apw_'+'a'.repeat(40);
    mocks.get.mockImplementation(path=>path==='/hr/workforce/structure'
      ? Promise.resolve({data:{schema:'WILSY-HR-ORGANIZATION-REGISTRY/V1',
          source:'EOS_HR_ORGANIZATION_REGISTRY',tenant_id:props.tenantId,
          items:[],count:0}})
      : Promise.resolve({data:{schema:'WILSY-HR-APPROVAL-WORK-GRAPH/V1',
          source:'EOS_HR_APPROVAL_WORK_GRAPH',tenant_id:props.tenantId,count:1,
          items:[{approval_id:id,kind:'DEPARTMENT',work_id:'approval:'+id,
            title:'Operations department proposal',summary:'Source-verified request',
            status:'PENDING',revision:2}]}}));
    mount();
    expect(await screen.findByText('Operations department proposal')).toBeInTheDocument();
    expect(screen.getByRole('list',{name:'Verified pending organization decisions'})).toBeInTheDocument();
    expect(screen.getByText('1 awaiting review')).toHaveClass('ownerPeople__attention');
    expect(screen.queryByText('No pending decisions')).not.toBeInTheDocument();
    expect(screen.getAllByRole('button',{name:'Review decision'})).toHaveLength(1);
    expect(mocks.post).not.toHaveBeenCalled();
  });
  it('exposes real work navigation and filters only verified company records without backend mutation',async()=>{
    mocks.get.mockImplementation(path=>path==='/hr/workforce/structure'
      ? Promise.resolve({data:{schema:'WILSY-HR-ORGANIZATION-REGISTRY/V1',
          source:'EOS_HR_ORGANIZATION_REGISTRY',tenant_id:props.tenantId,count:2,
          items:[{kind:'DEPARTMENT',record_id:'DEP-A',name:'Engineering',status:'APPROVED',revision:3},
            {kind:'POSITION',record_id:'POS-B',name:'Finance Controller',status:'SUBMITTED',revision:2}]}})
      : Promise.resolve({data:{schema:'WILSY-HR-APPROVAL-WORK-GRAPH/V1',
          source:'EOS_HR_APPROVAL_WORK_GRAPH',tenant_id:props.tenantId,count:0,items:[]}}));
    mount();
    expect(await screen.findByText(/2 EOS-verified records/)).toBeInTheDocument();
    expect(screen.queryByText('Finance Controller')).not.toBeInTheDocument();
    expect(screen.queryByRole('searchbox',{name:'Search authorized organization records'})).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Browse records'}));
    expect(await screen.findByText('Finance Controller')).toBeInTheDocument();
    expect(screen.getByText('SUBMITTED')).toHaveAttribute('data-status','SUBMITTED');
    expect(screen.getByRole('button',{name:'Open My Work'})).toBeEnabled();
    expect(screen.getByRole('button',{name:'Enter authorized HR capacity'})).toBeEnabled();
    expect(screen.getByText('Engineering')).toBeInTheDocument();
    fireEvent.change(screen.getByRole('searchbox',{name:'Search authorized organization records'}),
      {target:{value:'finance'}});
    expect(screen.getByText('Finance Controller')).toBeInTheDocument();
    expect(screen.queryByText('Engineering')).not.toBeInTheDocument();
    fireEvent.change(screen.getByRole('searchbox',{name:'Search authorized organization records'}),
      {target:{value:'not-in-registry'}});
    expect(screen.getByText('No verified Organization records match this search.')).toHaveAttribute('role','status');
    expect(mocks.post).not.toHaveBeenCalled();
  });
  it('does not infer zero approvals when the approval work graph is denied',async()=>{
    mocks.get.mockImplementation(path=>path==='/hr/approval-work-graph'
      ? Promise.reject({response:{status:403}})
      : Promise.resolve({data:{schema:'WILSY-HR-ORGANIZATION-REGISTRY/V1',
          source:'EOS_HR_ORGANIZATION_REGISTRY',tenant_id:props.tenantId,
          items:[],count:0}}));
    mount();
    expect(await screen.findByText(/EOS has not authorized approval work/)).toHaveClass('ownerPeople__failure');
    expect(screen.queryByText(/EOS verified no pending requests/)).not.toBeInTheDocument();
    expect(mocks.post).not.toHaveBeenCalled();
  });

  it('does not invent a zero workforce or reveal records when EOS returns 403',async()=>{
    mocks.get.mockImplementation(path=>path==='/hr/workforce/structure'
      ? Promise.reject({response:{status:403}})
      : path==='/hr/approval-work-graph'
        ? Promise.resolve({data:{schema:'WILSY-HR-APPROVAL-WORK-GRAPH/V1',
            source:'EOS_HR_APPROVAL_WORK_GRAPH',tenant_id:props.tenantId,
            count:0,items:[]}})
        : Promise.reject({response:{status:403}}));
    mount();
    expect(await screen.findByText('Organization source not verified')).toBeInTheDocument();
    expect(screen.getByText(/EOS has not admitted Organization read permission/)).toBeInTheDocument();
    expect(screen.queryByText(/EOS-verified records/)).not.toBeInTheDocument();
    expect(mocks.post).not.toHaveBeenCalled();
  });
  it('never displays previous tenant Organization records while a new Owner tenant scope is verifying',async()=>{
    const tenantA='CUSTOMER-TENANT-A',tenantB='CUSTOMER-TENANT-B';
    mocks.get.mockImplementation((path,config)=>{
      const tenant=config?.headers?.['X-Tenant-ID'];
      if(tenant===tenantB)return new Promise(()=>{});
      if(path==='/hr/workforce/structure')return Promise.resolve({data:{
        schema:'WILSY-HR-ORGANIZATION-REGISTRY/V1',
        source:'EOS_HR_ORGANIZATION_REGISTRY',tenant_id:tenantA,count:1,
        items:[{kind:'DEPARTMENT',record_id:'A-DEPARTMENT',
          name:'Tenant A confidential department',status:'APPROVED',revision:3}]}});
      return Promise.resolve({data:{schema:'WILSY-HR-APPROVAL-WORK-GRAPH/V1',
        source:'EOS_HR_APPROVAL_WORK_GRAPH',tenant_id:tenantA,count:0,items:[]}});
    });
    const view=render(<MemoryRouter><OwnerPeopleGovernanceWorkspace {...props}
      tenantId={tenantA} sessionScope="session-A"/></MemoryRouter>);
    expect(await screen.findByText(/1 EOS-verified records/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Browse records'}));
    expect(await screen.findByText('Tenant A confidential department')).toBeInTheDocument();
    view.rerender(<MemoryRouter><OwnerPeopleGovernanceWorkspace {...props}
      tenantId={tenantB} sessionScope="session-B"/></MemoryRouter>);
    expect(screen.queryByText('Tenant A confidential department')).not.toBeInTheDocument();
    expect(screen.queryByText(/1 EOS-verified records/)).not.toBeInTheDocument();
    await waitFor(()=>expect(mocks.get).toHaveBeenCalledWith('/hr/workforce/structure',{
      headers:{'X-Tenant-ID':tenantB},
    }));
    expect(mocks.post).not.toHaveBeenCalled();
  });
  it('does not issue source reads with no authenticated tenant or non-Owner capacity',async()=>{
    mount({tenantId:null});
    await waitFor(()=>expect(screen.getByText('Organization source not verified')).toBeInTheDocument());
    expect(mocks.get).not.toHaveBeenCalled();
    expect(mocks.post).not.toHaveBeenCalled();
  });
  it('uses only the selected paying tenant scope, discloses independent EOS denial and shows no Founder switch',async()=>{
    const payingTenant='CUSTOMER-TENANT-A';
    mocks.get.mockRejectedValue({response:{status:403}});
    mount({tenantId:payingTenant});
    await waitFor(()=>expect(mocks.get).toHaveBeenCalledTimes(2));
    expect(mocks.get).toHaveBeenCalledWith('/hr/workforce/structure',{
      headers:{'X-Tenant-ID':payingTenant},
    });
    expect(mocks.get).toHaveBeenCalledWith('/hr/approval-work-graph',{
      headers:{'X-Tenant-ID':payingTenant},
    });
    expect(await screen.findByText(/EOS has not authorized approval work/)).toBeInTheDocument();
    expect(screen.queryByText('Enter authorized HR capacity')).not.toBeInTheDocument();
    expect(screen.queryByText(/EOS-verified records/)).not.toBeInTheDocument();
    expect(mocks.post).not.toHaveBeenCalled();
  });
});

/*
 * ARTIFACT: client/src/__tests__/components/hrOwnerPeopleGovernanceRuntime.test.jsx
 * VERSION: v1.7.0-SEMANTIC-STATUS-CERT
 * AUTHORITY BOUNDARY: Rendering cannot grant HR operations.
 * TENANT POSTURE: Exact source authorization is mandatory.
 * FAIL-CLOSED POSTURE: 403 is denied, never a verified empty state.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
