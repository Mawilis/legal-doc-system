/**
 * TITLE: Founder source-verified execution desk certification.
 * VERSION: v1.0.2-HR21-FOUNDER-DESK-END-SEAL
 * AUTHORITY: WILSY OS Core Governance.
 * EPITOME: Verify evidence-based Founder decisions and register toggle,
 * without creating synthetic work or invoking source commands.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/__tests__/components/FounderWorkDesk.test.jsx
 * COLLABORATION / OWNERSHIP: FounderWorkDesk and MyWorkWorkspace.
 * CERTIFICATION / UPDATE DATE: 2026-12-02.
 * CHANGELOG: v1.0.2-HR21-FOUNDER-DESK-END-SEAL aligns sovereign end-seal metadata with Repository Integrity.
 * HISTORICAL CHANGELOG: v1.0.1-HR21-FOUNDER-DESK-INTEGRITY certifies complete source/test sovereignty metadata and preserves bounded authorized-only work.
 * HISTORICAL CHANGELOG: v1.0.0-HR21-FOUNDER-DESK-CERT covers source counts, action
 * routing, empty-source truth, and accessible register reveal.
 * COMPLIANCE: WCAG 2.2 AA; POPIA s19.
 * SECURITY / PRIVACY POSTURE: Synthetic tenant work only; no secrets, customer data, or provider credentials.
 * TENANT BOUNDARY: Rendered only under the parent exact WILSY Owner session guard.
 * AUTHORITY BOUNDARY: No self-grant; EOS source owns decisions.
 * FINANCIAL AUTHORITY BOUNDARY: No spend authority, financial commitments or payment execution.
 */
import React from 'react';
import {describe, expect, it, vi} from 'vitest';
import {render,screen,fireEvent} from '@testing-library/react';
import FounderWorkDesk,{selectFounderWork} from '../../components/workspaces/FounderWorkDesk.jsx';

const req='REQ-'+'B'.repeat(24);
const plan='IAP-'+'A'.repeat(32);
const decision={
  source:'HR',source_key:'HR:FOUNDER_PLAN:'+plan+':'+req,
  work_item_id:'FOUNDER_PLAN:'+plan+':'+req,
  kind:'HR_FOUNDER_INTERVIEW_PLAN_DECISION',
  title:'Founder interview standard · '+req, status:'OPEN',priority:'HIGH',
  is_overdue:false,
};
const projects={
  source:'PROJECTS',source_key:'PROJECTS:MW-M03',
  work_item_id:'MW-M03',title:'Complete HR engineering certification',
  status:'IN_PROGRESS',priority:'NORMAL',is_overdue:false,
};
const crm={
  source:'CRM',source_key:'CRM:late-task',
  work_item_id:'late-task',title:'Investor follow-up',
  status:'OPEN',priority:'CRITICAL',is_overdue:true,
};

describe('Founder execution desk',()=>{
  it('organizes verified work into decisions, deadline exceptions and delivery priorities',()=>{
    expect(selectFounderWork([decision,projects,crm])).toMatchObject({
      total:3,overdue:1,critical:1,
    });
    const open=vi.fn(),view=vi.fn();
    render(<FounderWorkDesk items={[decision,projects,crm]}
      onOpen={open} onViewRegister={view} registerOpen={false}
      verifiedAt="2 Dec 2026, 10:59"/>);
    expect(screen.getByRole('region',{name:'Founder execution desk'})).toBeTruthy();
    expect(screen.getByRole('region',{name:'Founder decisions requiring action'}))
      .toHaveTextContent('Founder interview standard');
    expect(screen.getByRole('region',{name:'Work risks requiring attention'}))
      .toHaveTextContent('Investor follow-up');
    expect(screen.getByRole('region',{name:'Founder delivery priorities'}))
      .toHaveTextContent('Complete HR engineering certification');
    fireEvent.click(screen.getByRole('button',{name:/Founder interview standard/}));
    expect(open).toHaveBeenCalledWith(decision);
    fireEvent.click(screen.getByRole('button',{name:'View all 3 work items'}));
    expect(view).toHaveBeenCalledTimes(1);
  });
  it('does not manufacture executive decisions when verified sources are empty',()=>{
    render(<FounderWorkDesk items={[]} onOpen={vi.fn()}
      onViewRegister={vi.fn()} registerOpen={false} verifiedAt="verified"/>);
    expect(screen.getByRole('region',{name:'Founder decisions requiring action'}))
      .toHaveTextContent('No Founder interview decisions');
    expect(screen.getByRole('button',{name:'View all 0 work items'})).toBeTruthy();
  });
  it('uses the current data to exclude completed Founder decisions',()=>{
    expect(selectFounderWork([{...decision,status:'COMPLETED'}]).decisions).toHaveLength(0);
  });
});

/*
 * ARTIFACT: FounderWorkDesk.test.jsx
 * VERSION: v1.0.2-HR21-FOUNDER-DESK-END-SEAL
 * AUTHORITY BOUNDARY: No business command execution.
 * TENANT POSTURE: Tests use strictly synthetic tenant/principal work.
 * FAIL-CLOSED POSTURE: Missing source cannot imply a business decision.
 * FINANCIAL EXECUTION AUTHORITY: Kennel EOS exclusively.
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
