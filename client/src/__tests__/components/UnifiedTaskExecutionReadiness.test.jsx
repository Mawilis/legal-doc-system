/**
 * TITLE: WILSY OS Source-Authorized Execution-First Task Readiness
 * VERSION: v1.0.0-EXECUTION-PRIORITY-CLIENT-CERT
 * AUTHORITY: EOS task source; this suite is presentation-only.
 * EPITOME: Certify compact task focus, explicit authority-denial, accessible facts and actual action callback.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/UnifiedTaskExecutionReadiness.test.jsx
 * COLLABORATION / OWNERSHIP: UnifiedTaskReadiness and Projects task execution.
 * CERTIFICATION / UPDATE DATE: 2026-12-07
 * CHANGELOG: v1.0.0-EXECUTION-PRIORITY-CLIENT-CERT tests next-action placement, progressive disclosure and absent source authority.
 * COMPLIANCE: AGENTS.md; WCAG 2.2 AA; POPIA section 19.
 * SECURITY / PRIVACY POSTURE: Synthetic fixtures; no real credentials.
 * TENANT BOUNDARY: No tenant inference or cross-principal actions.
 * AUTHORITY BOUNDARY: Display never grants Start/Complete/Approve rights.
 * FINANCIAL EXECUTION AUTHORITY: None.
 */
import React from 'react';
import {describe,it,expect,vi} from 'vitest';
import {render,screen,fireEvent} from '@testing-library/react';
import UnifiedTaskReadiness from '../../components/workspaces/UnifiedTaskReadiness.jsx';

describe('EOS-backed execution-first readiness', () => {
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
 * VERSION: v1.0.0-EXECUTION-PRIORITY-CLIENT-CERT
 * AUTHORITY BOUNDARY: No synthetic UI action becomes EOS authority.
 * TENANT POSTURE: Exact source fields only.
 * FAIL-CLOSED POSTURE: Missing authority does not enable commands.
 * FINANCIAL EXECUTION AUTHORITY: None.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
