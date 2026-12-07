/**
 * TITLE: WILSY OS Source-Authorized Execution-First Task Readiness
 * VERSION: v1.4.0-COMPACT-WORKLIST-ENTRY-CERT
 * AUTHORITY: EOS task source; this suite is presentation-only.
 * EPITOME: Certify compact task focus, explicit authority-denial, accessible facts and actual action callback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/UnifiedTaskExecutionReadiness.test.jsx
 * COLLABORATION / OWNERSHIP: UnifiedTaskReadiness and Projects task execution.
 * CERTIFICATION / UPDATE DATE: 2026-12-07
 * CHANGELOG: v1.4.0-COMPACT-WORKLIST-ENTRY-CERT verifies the worklist is preceded by a compact genuine EOS recent-work entry without duplicate history prose, preserving source activity and task callback controls.
 * HISTORICAL CHANGELOG: v1.3.0-SOURCE-ACCEPTANCE-CHILD-HANDOFF guards milestone source acceptance readback and creation via existing CAS task commands, with no local checkbox or duplicate activity button.
 * HISTORICAL CHANGELOG: v1.2.2-NO-DUPLICATE-ACTION-BARS-CERT asserts active work does not repeat the header activity/evidence action row while completed source work retains it.
 * HISTORICAL CHANGELOG: v1.2.1-COMPACT-WORK-DETAILS-CERT checks compact task description behavior, collapsed relationships, real child-task routing and retained source-only readiness.
 * HISTORICAL CHANGELOG: v1.2.0-COMPACT-EXECUTION-DETAIL-CERT verifies compact source-dependent task panels, accessibility of collapsed facts, preserved work commands and no empty milestone deliverable panel.
 * HISTORICAL CHANGELOG: v1.1.0-PROJECT-WORKLIST-VISIBILITY-CERT verifies source-backed Continue task and work-update rail, preserving authorized callbacks and fail-closed readiness.
 * HISTORICAL CHANGELOG: v1.0.0-EXECUTION-PRIORITY-CLIENT-CERT tests next-action placement, progressive disclosure and absent source authority.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Synthetic fixtures; no real credentials.
 * TENANT BOUNDARY: No tenant inference or cross-principal actions.
 * AUTHORITY BOUNDARY: Display never grants Start/Complete/Approve rights.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution or approval authority.
 */
import React from 'react';
import {describe,it,expect,vi} from 'vitest';
import {render,screen,fireEvent} from '@testing-library/react';
import UnifiedTaskReadiness from '../../components/workspaces/UnifiedTaskReadiness.jsx';
import projectsPanelSource from '../../components/workspaces/ProjectTasksPanel.jsx?raw';

describe('EOS-backed execution-first readiness', () => {
  it('retains source-owned Projects actions and keeps assignment out of the primary header', () => {
    expect(projectsPanelSource).toContain("nextAction={<div");
    expect(projectsPanelSource).toContain("actionCapabilities?.canStart");
    expect(projectsPanelSource).toContain('Start unavailable: current EOS task-start authority is not verified');

    expect(projectsPanelSource).toContain("transition(item, 'IN_PROGRESS')");
    expect(projectsPanelSource).toContain("setDiscussionTaskId(id)");
    expect(projectsPanelSource).toContain("setAttachmentTaskId(item.task_id)");
    expect(projectsPanelSource).toContain("openTaskEditor(item, !actionCapabilities?.canEdit)");
    expect(projectsPanelSource).not.toContain(" ? 'Assign & schedule' : 'Assign contributor'");
    expect(projectsPanelSource).toContain("EOS records the authoritative task state");
    expect(projectsPanelSource).toContain('Continue recently opened source work');
    expect(projectsPanelSource).toContain('Continue recent work · EOS verified');
    expect(projectsPanelSource).toContain('bg-blue-50 px-3 py-2');
    expect(projectsPanelSource).not.toContain('Often opened this session:');

    expect(projectsPanelSource).toContain('Continue task');
    expect(projectsPanelSource).toContain("setDiscussionTaskId(visibleRecentWork[0].task_id)");
    expect(projectsPanelSource).toContain('aria-label="Source work dependencies"');
    expect(projectsPanelSource).toContain('<details className="mt-3 rounded-lg border border-slate-200 bg-white px-3 py-2" aria-label="Source work dependencies">');
    expect(projectsPanelSource).toContain('<UnifiedTaskHeader compact');
    expect(projectsPanelSource).toContain("actions={['DONE', 'CANCELLED'].includes(drawerTask.status) ? <>");

    expect(projectsPanelSource).toContain("drawerTask.description?.length > 220");
    expect(projectsPanelSource).toContain('Full task description');
    expect(projectsPanelSource).toContain('Description · ');

    expect(projectsPanelSource).not.toContain('No directly linked child tasks appear on this verified page.');
    expect(projectsPanelSource).toContain('<ProjectMilestoneAcceptanceWork');
    expect(projectsPanelSource).toContain("setWorkType('SUBTASK')");
    expect(projectsPanelSource).toContain("parent_task_id:sourceParent.task_id");
    expect(projectsPanelSource).not.toContain("Record activity\n                </button>");
    expect(projectsPanelSource).toContain('setDrawerTaskId(item.task_id)');

  });

  it('puts the admitted work action before collapsed source metadata and routes the actual callback', () => {
    const perform = vi.fn();
    const {container} = render(<UnifiedTaskReadiness revision={2}
      description="Source-backed task action"
      facts={[{label:'Accountable contributor',value:'Authorized principal'},
        {label:'Predecessor gate',value:'Some predecessors outside verified page'}]}
      nextAction={<button type="button" onClick={perform}>Record work update</button>}
      actions={<button type="button">Review supporting evidence</button>}/>);
    const next = screen.getByRole('region',{name:'Next authorized work action'});
    const disclosure = screen.getByText('Source facts and dependencies (2)');
    expect(next.compareDocumentPosition(disclosure) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(screen.getByText('EOS revision 2')).toBeTruthy();
    expect(disclosure.closest('details')?.open).toBe(false);
    expect(screen.getByRole('button',{name:'Review supporting evidence'})).toBeTruthy();
    fireEvent.click(screen.getByRole('button',{name:'Record work update'}));
    expect(perform).toHaveBeenCalledTimes(1);
    expect(container.textContent).not.toContain('Certified production ready');
  });

  it('hides repetitive readiness description and caveat while keeping verified action visible', () => {
    render(<UnifiedTaskReadiness revision={3} description="Repeated static explanation"
      facts={[{label:'Source lifecycle',value:'In progress'}]}
      nextAction={<button type="button">Record work update</button>}
      footnote="This is not a production completion certificate."/>);
    expect(screen.getByRole('button',{name:'Record work update'})).toBeVisible();
    expect(screen.queryByText('Repeated static explanation')).not.toBeInTheDocument();
    expect(screen.queryByText('This is not a production completion certificate.')).not.toBeVisible();
    const facts = screen.getByText('Source facts and dependencies (1)').closest('details');
    expect(facts).not.toHaveAttribute('open');
    fireEvent.click(screen.getByText('Source facts and dependencies (1)'));
    expect(screen.getByText('Source lifecycle')).toBeVisible();
    expect(screen.getByText('This is not a production completion certificate.')).toBeVisible();
  });

  it('does not render an action or invent readiness when EOS supplies none', () => {
    render(<UnifiedTaskReadiness revision={4}
      facts={[{label:'Authority',value:null}]} />);
    expect(screen.queryByRole('region',{name:'Next authorized work action'})).toBeNull();
    fireEvent.click(screen.getByText('Source facts and dependencies (1)'));
    expect(screen.getByText('Not verified by this source')).toBeTruthy();
    expect(screen.queryByRole('button',{name:'Start authorized work'})).toBeNull();
  });
});

/*
 * ARTIFACT: UnifiedTaskExecutionReadiness.test.jsx
 * VERSION: v1.4.0-COMPACT-WORKLIST-ENTRY-CERT
 * AUTHORITY BOUNDARY: No synthetic UI action becomes EOS authority.
 * TENANT POSTURE: Exact source fields only.
 * FAIL-CLOSED POSTURE: Missing authority does not enable commands.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
