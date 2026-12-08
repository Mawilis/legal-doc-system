/**
 * TITLE: WILSY OS Milestone Acceptance Source Contract Tests
 * VERSION: v1.4.0-ACCEPTANCE-SOURCE-ERROR-UX-CERT
 * AUTHORITY: Exact-project EOS child task readback, not local acceptance state.
 * EPITOME: Assert source coverage, empty/denied states, and actionable authorized creation.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/ProjectMilestoneAcceptanceWork.test.jsx
 * COLLABORATION / OWNERSHIP: Projects router, ProjectMilestoneAcceptanceWork.
 * CERTIFICATION / UPDATE DATE: 2026-12-07
 * CHANGELOG: v1.4.0-ACCEPTANCE-SOURCE-ERROR-UX-CERT certifies visible, safe diagnosis for absent running EOS route, permission denial and stale source revisions without leaking provider details or granting checkbox authority.
 * HISTORICAL CHANGELOG: v1.3.0-EXACT-PARENT-PAGING-CERT covers an actual 26-criterion two-page source read without local total or completion inference.
 * HISTORICAL CHANGELOG: v1.2.0-INDEPENDENT-CRITERION-EVIDENCE-HANDOFF certifies usable progress/evidence actions for source-read children outside the current project table page, with no invented open-task command.
 * HISTORICAL CHANGELOG: v1.1.0-STRICT-ACCEPTANCE-EVIDENCE-CERT adds exact participant route and contradictory source-status/page coverage denial tests.
 * HISTORICAL CHANGELOG: v1.0.0-PRODUCTION-MILESTONE-SOURCE-CERT tests bounded verified pagination, cross-tenant denial, source errors, real child lifecycle and creation callbacks.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Only synthetic fixtures, no real principals or credentials.
 * TENANT BOUNDARY: Strict source binding to exact tenant/project/milestone/principal.
 * AUTHORITY BOUNDARY: Client actions must never create source status or permissions.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution.
 */
import React from 'react';
import {beforeEach,describe,expect,it,vi} from 'vitest';
import {fireEvent,render,screen,waitFor} from '@testing-library/react';
import api from '../../services/api.js';
import ProjectMilestoneAcceptanceWork, {
  validMilestoneAcceptance,
} from '../../components/workspaces/ProjectMilestoneAcceptanceWork.jsx';

vi.mock('../../services/api.js', () => ({default:{get:vi.fn()}}));
const tenantId='tenant-a',principalId='person-a',projectId='prj-'+'a'.repeat(48);
const milestoneId='ptk-'+'b'.repeat(48);
const milestone={task_id:milestoneId,kind:'MILESTONE',status:'IN_PROGRESS',revision:3};
const props={milestone,tenantId,principalId,projectId,headers:{Authorization:'Bearer fixture'}};
const context={tenantId,principalId,projectId,milestoneId,revision:3,offset:0};
const empty=()=>({
  schema:'WILSY-PROJECT-MILESTONE-ACCEPTANCE/V1',
  tenant_id:tenantId,principal_id:principalId,project_id:projectId,milestone_id:milestoneId,
  milestone_revision:3,items:[],status_counts:{todo:0,in_progress:0,blocked:0,done:0,cancelled:0},
  limit:25,offset:0,has_more:false,next_offset:null,
});
const child=(n,status)=>({
  schema:'wilsy.project.task.v1',tenant_id:tenantId,project_id:projectId,
  task_id:'ptk-'+n.repeat(48),parent_task_id:milestoneId,kind:'TASK',
  title:'Verify independent criterion',status,revision:1,due_date:null,
});

beforeEach(()=>vi.clearAllMocks());
describe('Canonical EOS milestone acceptance work',()=>{
  it('shows recorded absence rather than fabricated verified criteria',async()=>{
    api.get.mockResolvedValue({data:empty()});
    const onCreate=vi.fn();
    render(<ProjectMilestoneAcceptanceWork {...props} canCreate onCreate={onCreate}/>);
    expect(await screen.findByText(/No delivery criteria have been recorded/)).toBeVisible();
    expect(screen.getByText(/0 recorded · 0 active · 0 Done/)).toBeVisible();
    fireEvent.click(screen.getByRole('button',{name:'Add acceptance task'}));
    expect(onCreate).toHaveBeenCalledTimes(1);
    expect(api.get).toHaveBeenCalledWith(expect.stringContaining('/acceptance-work?limit=25&offset=0'),
      expect.objectContaining({headers:props.headers,signal:expect.anything()}));
  });
  it('denies cross-tenant and malformed counts, never revealing local status',async()=>{
    const bad={...empty(),tenant_id:'other-tenant'};
    expect(validMilestoneAcceptance(bad,context)).toBe(false);
    expect(validMilestoneAcceptance({...empty(),milestone_revision:2},context)).toBe(false);
    expect(validMilestoneAcceptance({...empty(),status_counts:{...empty().status_counts,done:-1}},context)).toBe(false);
    expect(validMilestoneAcceptance({...empty(),items:[child('e','IN_PROGRESS')],
      status_counts:{todo:1,in_progress:0,blocked:0,done:0,cancelled:0}},context)).toBe(false);
    expect(validMilestoneAcceptance({...empty(),items:[],
      status_counts:{todo:1,in_progress:0,blocked:0,done:0,cancelled:0}},context)).toBe(false);

    api.get.mockResolvedValue({data:bad});
    render(<ProjectMilestoneAcceptanceWork {...props} canCreate onCreate={vi.fn()}/>);
    expect(await screen.findByText(/Acceptance work source unverified/)).toBeVisible();
    expect(screen.queryByRole('button',{name:'Add acceptance task'})).not.toBeInTheDocument();
  });
  it('shows source lifecycle, opens only current verified child and never claims certification',async()=>{
    const item=child('c','IN_PROGRESS');
    api.get.mockResolvedValue({data:{...empty(),items:[item],
      status_counts:{todo:0,in_progress:1,blocked:0,done:0,cancelled:0}}});
    const onOpen=vi.fn();
    render(<ProjectMilestoneAcceptanceWork {...props} onOpen={onOpen}
      canOpen={task=>task.task_id===item.task_id}/>);
    expect(await screen.findByText('Verify independent criterion')).toBeVisible();
    expect(screen.getByText(/1 recorded · 1 active · 0 Done/)).toBeVisible();
    fireEvent.click(screen.getByRole('button',{name:'Open work'}));
    expect(onOpen).toHaveBeenCalledWith(item);
    expect(screen.getByText(/not independent acceptance of its evidence/)).toBeVisible();
  });
  it('does not offer impossible off-page task navigation',async()=>{
    api.get.mockResolvedValue({data:{...empty(),items:[child('d','DONE')],
      status_counts:{todo:0,in_progress:0,blocked:0,done:1,cancelled:0}}});
    const onEvidence=vi.fn(), onActivity=vi.fn();
    render(<ProjectMilestoneAcceptanceWork {...props} onOpen={vi.fn()}
      canOpen={()=>false} onEvidence={onEvidence} onActivity={onActivity}/>);
    expect(await screen.findByText(/Done · lifecycle only/)).toBeVisible();
    expect(screen.queryByRole('button',{name:'Open work'})).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Inspect evidence'}));
    fireEvent.click(screen.getByRole('button',{name:'Record progress'}));
    expect(onEvidence).toHaveBeenCalledTimes(1);
    expect(onActivity).toHaveBeenCalledTimes(1);
  });
  it('reads the second EOS page instead of claiming 25 tasks are the whole milestone',async()=>{
    const rows=Array.from({length:25},(_,i)=>({
      ...child('a','TODO'),task_id:'ptk-'+(i+1).toString(16).padStart(48,'0'),
      title:'Criterion '+(i+1),
    }));
    const final={...child('b','DONE'),task_id:'ptk-'+(26).toString(16).padStart(48,'0'),title:'Criterion 26'};
    const status_counts={todo:25,in_progress:0,blocked:0,done:1,cancelled:0};
    api.get.mockImplementation(url=>Promise.resolve({data: url.includes('offset=25')
      ? {...empty(),items:[final],status_counts,offset:25,has_more:false,next_offset:null}
      : {...empty(),items:rows,status_counts,has_more:true,next_offset:25}}));
    render(<ProjectMilestoneAcceptanceWork {...props}/>);
    expect(await screen.findByText('Criterion 1')).toBeVisible();
    expect(screen.getByText(/26 recorded · 25 active · 1 Done/)).toBeVisible();
    fireEvent.click(screen.getByRole('button',{name:'Next'}));
    expect(await screen.findByText('Criterion 26')).toBeVisible();
    expect(screen.queryByText('Criterion 1')).not.toBeInTheDocument();
    expect(screen.getByText(/26–26 of 26 source tasks/)).toBeVisible();
    expect(screen.getByRole('button',{name:'Next'})).toBeDisabled();
  });
  it('uses the participant route only with explicit participant view',async()=>{
    api.get.mockResolvedValue({data:empty()});
    render(<ProjectMilestoneAcceptanceWork {...props} participantView/>);
    await screen.findByText(/No delivery criteria have been recorded/);
    expect(api.get).toHaveBeenCalledWith(
      expect.stringContaining('/my-project/tasks/'+milestoneId+'/acceptance-work'),
      expect.anything());
  });
  it('identifies a missing EOS route without displaying or accepting unverified work',async()=>{
    api.get.mockRejectedValue({response:{status:404,data:{detail:'private'}}});
    render(<ProjectMilestoneAcceptanceWork {...props} canCreate onCreate={vi.fn()}/>);
    expect(await screen.findByText(/acceptance-work route is missing from the running EOS server/)).toBeVisible();
    expect(screen.queryByText(/private/)).not.toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Add acceptance task'})).not.toBeInTheDocument();
  });
  it('identifies a live capacity denial without leaking source response data',async()=>{
    api.get.mockRejectedValue({response:{status:403,data:{detail:'principal secret'}}});
    render(<ProjectMilestoneAcceptanceWork {...props} canCreate onCreate={vi.fn()}/>);
    expect(await screen.findByText(/EOS denied acceptance-work read permission/)).toBeVisible();
    expect(screen.queryByText(/principal secret/)).not.toBeInTheDocument();
    expect(screen.queryByRole('button',{name:'Add acceptance task'})).not.toBeInTheDocument();
  });
  it('requires refreshed source revision before exposing acceptance work',async()=>{
    api.get.mockResolvedValue({data:{...empty(),milestone_revision:4}});
    render(<ProjectMilestoneAcceptanceWork {...props} canCreate onCreate={vi.fn()}/>);
    expect(await screen.findByText(/milestone revision changed/)).toBeVisible();
    expect(screen.queryByRole('button',{name:'Add acceptance task'})).not.toBeInTheDocument();
  });
  it('fails closed when source transport is unavailable',async()=>{
    api.get.mockRejectedValue(new Error('unavailable'));
    render(<ProjectMilestoneAcceptanceWork {...props} canCreate onCreate={vi.fn()}/>);
    expect(await screen.findByText(/Acceptance work source unverified/)).toBeVisible();
    expect(screen.queryByRole('button',{name:'Add acceptance task'})).not.toBeInTheDocument();
  });
});

/*
 * ARTIFACT: ProjectMilestoneAcceptanceWork.test.jsx
 * VERSION: v1.4.0-ACCEPTANCE-SOURCE-ERROR-UX-CERT
 * AUTHORITY BOUNDARY: No synthetic acceptance/tenant authority.
 * TENANT POSTURE: Fail closed on cross-source data.
 * FAIL-CLOSED POSTURE: Source absence, errors and contradictions deny completion.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
