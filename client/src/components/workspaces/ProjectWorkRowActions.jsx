/**
 * TITLE: WILSY OS Project Work Row Actions
 * VERSION: v1.9.0-WORK-OVER-PREMATURE-COMPLETION
 * AUTHORITY: UI-only projection of existing exact-project task commands.
 * EPITOME: One next lifecycle action, a keyboard-complete desktop overflow
 *          menu, and a mobile action sheet with guarded destructive cancel.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/workspaces/ProjectWorkRowActions.jsx
 * COLLABORATION / OWNERSHIP: ProjectTasksPanel owns EOS commands, permissions,
 *          selection, immutable readback and completion attestation.
 * CERTIFICATION / UPDATE DATE: 2026-12-07
 * CHANGELOG: v1.8.0-COMPLETE-SOURCE-OWNED-MENU adds
 *          Open work, inspect existing dependencies and authorized Add
 *          subtask to the established menu. Uses caller-owned, existing
 *          EOS task detail/create flows; never invents move-milestone,
 *          copy-link, graph mutations or independent backend grants.
 * CHANGELOG: v1.8.1-COMPACT-ROW-COMMAND-AFFORDANCES separates action buttons from status indicators with restrained blue-on-light task controls, preserving mobile touch targets and existing EOS capability-gated commands.
 * CHANGELOG: v1.8.2-STATE-ALIGNED-ACTION-PALETTE maps Start/Resume to the active blue target and Complete to the green completed target with theme-resistant, accessible white text; commands remain governed until EOS readback.
 * CHANGELOG: v1.9.0-WORK-OVER-PREMATURE-COMPLETION makes in-progress primary action Continue work (source detail) rather than Complete, leaving completion in the admitted contextual menu with existing evidence attestation and EOS authority. No permission expansion.
 * HISTORICAL CHANGELOG: v1.8.3-DISTINCT-COMMAND-STATUS-PALETTE restores compact gold Start/Resume commands with dark text, keeps green Complete, and reserves blue for the IN_PROGRESS status indicator without changing EOS authorization or readback.
 * CHANGELOG: v1.7.0-COMPACT-ACTION-HIT-TARGETS keeps
 *          primary/overflow controls within a compact 44px row without
 *          reducing the comfortable-mode or mobile-sheet hit targets.
 * CHANGELOG: v1.6.0-VIEWPORT-AWARE-MENU-PLACEMENT positions the
 *          desktop menu below or above its trigger using available
 *          viewport space rather than a fixed 345px estimate, with
 *          bounded scroll and Alt+ArrowDown support.
 * CHANGELOG: v1.5.0-ISOLATED-DESTRUCTIVE-CONFIRMATION dismisses
 *          action menus before opening a separate modal cancel confirmation;
 *          Escape/backdrop/Keep never issue a command, and focus is returned
 *          to its original work-row trigger.
 * CHANGELOG: v1.4.1-EXPLICIT-ASSIGN-CALLBACK requires a separate
 *          assignment handler instead of silently routing Assign to Edit;
 *          unauthorised or unimplemented command paths remain hidden.
 * CHANGELOG: v1.4.0-DENY-BY-DEFAULT-ACTION-PRESENTER makes omitted
 *          callback capabilities deny by default and prevents an untrusted
 *          reuse caller from displaying action buttons before EOS admission.
 * CHANGELOG: v1.3.0-ACTION-CAPABILITY-CONTRACT accepts per-action
 *          presentation capability flags, separates Assign from Edit and
 *          uses desktop menu semantics plus mobile modal sheet semantics.
 *          Server EOS authorization remains authoritative for every write.
 * CHANGELOG: v1.2.0-MOBILE-SHEET-SWIPE-DISMISS supports an intentional
 *          downward grabber gesture on the mobile actions sheet; dismissal
 *          never invokes an EOS command or interprets document scrolling.
 * CHANGELOG: v1.1.0-KEYBOARD-OVERFLOW-AND-MOBILE-SCROLL-GUARD adds Arrow/Home/End navigation
 *          among permitted actions, closes desktop flyouts on surrounding
 *          scroll and keeps mobile background scroll locked until dismissal.
 *          Keyboard focus returns to the invoking work-row control.
 * CHANGELOG: v1.1.0-KEYBOARD-OVERFLOW-AND-MOBILE-SCROLL-GUARD focuses first action without
 *          requiring animation-frame shims and supports touch scrim dismissal.
 * CHANGELOG: v1.0.0-RESPONSIVE-ONE-PRIMARY-ACTION separates core action from
 *          secondary actions and never claims success before EOS readback.
 * COMPLIANCE: AGENTS.md; POPIA section 19; GDPR Article 32; WCAG 2.2 AA.
 * SECURITY / PRIVACY POSTURE: No browser storage or analytic identity leaks.
 * TENANT BOUNDARY: Caller passes only current exact-project verified work.
 * AUTHORITY BOUNDARY: No new action, role, grant, write or bypass is created.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution or approval authority.
 */
import React, { useEffect, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { MoreHorizontal } from 'lucide-react';

const nextAction = {
  TODO: ['Start', 'IN_PROGRESS'],
  IN_PROGRESS: ['Continue work', 'OPEN'],
  BLOCKED: ['Resume', 'IN_PROGRESS'],
};

export default function ProjectWorkRowActions({
  item, busy, dense = false, onTransition, onComplete, onEdit, onAssign,
  onOpen, onCreateSubtask,
  onAttachments, onApprovals, onActivity,
  canStart = false, canComplete = false, canBlock = false, canCancel = false,
  canAssign = false, canEdit = false, canAttachments = false,
  canActivity = false, canApprovals = false,
}) {
  const [open, setOpen] = useState(false);
  const [confirmCancel, setConfirmCancel] = useState(false);
  const [anchor, setAnchor] = useState({ top: 100, left: 0 });
  const trigger = useRef(null);
  const panel = useRef(null);
  const cancelDialog = useRef(null);
  const dragStartY = useRef(null);
  const suggested = nextAction[item.status];
  const primary = suggested && (suggested[1] === 'OPEN'
    ? typeof onOpen === 'function'
    : canStart === true && typeof onTransition === 'function') ? suggested : null;
  const canChange = ['TODO', 'IN_PROGRESS', 'BLOCKED'].includes(item.status);
  // Commands are intentionally distinct from source-verified lifecycle badges.
  // Blue identifies IN_PROGRESS status only; amber/gold identifies Start/Resume
  // commands and green identifies the Complete command's intended transition.
  // These colors never imply that EOS has accepted a mutation.
  const completionCommand = false;
  const primaryBackground = primary?.[1] === 'OPEN' ? '#173c70' : '#e9b949';
  const primaryStyle = {
    backgroundColor: primaryBackground,
    borderColor: primary?.[1] === 'OPEN' ? '#173c70' : '#a47713',
    color: primary?.[1] === 'OPEN' ? '#ffffff' : '#14243d',
  };
  const close = () => {
    setOpen(false);
    setConfirmCancel(false);
    trigger.current?.focus();
  };
  const act = callback => {
    close();
    callback();
  };
  useEffect(() => {
    if (!confirmCancel) return undefined;
    const onKeyDown = event => {
      if (event.key === 'Escape') {
        event.preventDefault();
        close();
      }
    };
    window.addEventListener('keydown', onKeyDown);
    cancelDialog.current?.querySelector('[data-keep-work]')?.focus();
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [confirmCancel]);

  useEffect(() => {
    if (!open) return undefined;
    const onKeyDown = event => {
      if (event.key === 'Escape') {
        event.preventDefault();
        close();
      }
    };
    const mobile = window.innerWidth < 768;
    const previousOverflow = document.body.style.overflow;
    if (mobile) document.body.style.overflow = 'hidden';
    const onOutsideScroll = event => {
      if (!mobile && !panel.current?.contains(event.target)) close();
    };
    window.addEventListener('keydown', onKeyDown);
    window.addEventListener('scroll', onOutsideScroll, true);
    panel.current?.querySelector('button')?.focus();
    return () => {
      window.removeEventListener('keydown', onKeyDown);
      window.removeEventListener('scroll', onOutsideScroll, true);
      if (mobile) document.body.style.overflow = previousOverflow;
    };
  }, [open]);

  const actions = [
    ...(item.status === 'IN_PROGRESS' && canComplete === true && typeof onComplete === 'function'
      ? [{ id: 'complete', name: 'Review completion evidence', onClick: () => onComplete(item) }] : []),
    ...(typeof onOpen === 'function'
      ? [{ id: 'open', name: 'Open work', onClick: () => onOpen(item, trigger.current) }] : []),
    ...(typeof onOpen === 'function' && item.depends_on?.length > 0
      ? [{ id: 'dependencies', name: 'Inspect dependencies',
        onClick: () => onOpen(item, trigger.current) }] : []),
    ...(canEdit && canChange && item.kind === 'TASK' && !item.parent_task_id
      && typeof onCreateSubtask === 'function'
      ? [{ id: 'subtask', name: 'Add subtask', onClick: () => onCreateSubtask(item) }] : []),
    ...(canChange && item.status !== 'BLOCKED' && canBlock && typeof onTransition === 'function'
      ? [{ id: 'block', name: 'Mark blocked', onClick: () => onTransition(item, 'BLOCKED') }] : []),
    ...(canChange && canAssign && typeof onAssign === 'function'
      ? [{ id: 'assign', name: item.assignee_principal_id ? 'Reassign' : 'Assign',
        onClick: () => onAssign(item, true) }] : []),
    ...(canChange && canEdit && typeof onEdit === 'function'
      ? [{ id: 'edit', name: 'Edit', onClick: () => onEdit(item) }] : []),
    ...(canAttachments && typeof onAttachments === 'function' ? [{ id: 'attachments', name: 'Attachments', onClick: () => onAttachments(item) }] : []),
    ...(canActivity && typeof onActivity === 'function' ? [{ id: 'activity', name: 'Activity & discussion', onClick: () => onActivity(item) }] : []),
    ...(canApprovals && typeof onApprovals === 'function' ? [{ id: 'approvals', name: 'Approvals', onClick: () => onApprovals(item) }] : []),
    ...(canChange && canCancel && typeof onTransition === 'function' ? [{ id: 'cancel', name: 'Cancel work', danger: true,
      onClick: () => { setOpen(false); setConfirmCancel(true); } }] : []),
  ];

  return <>
    <div className="flex flex-wrap items-center gap-1.5">
      {primary && <button type="button" disabled={busy}
        aria-label={primary[0] + ': ' + item.title}
        data-project-next-action={primary[1]}
        style={primaryStyle}
        className={'inline-flex min-h-11 items-center justify-center whitespace-nowrap rounded-lg border text-xs font-semibold shadow-none transition-[filter] hover:brightness-90 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700 disabled:cursor-wait disabled:opacity-60 md:min-h-9 ' + (dense ? 'px-2.5' : 'px-3')}
        onClick={() => primary[1] === 'OPEN' ? onOpen(item, trigger.current) : onTransition(item, primary[1])}>
        {primary[0]}
      </button>}
      <button type="button" ref={trigger} disabled={busy || actions.length === 0}
        aria-haspopup={typeof window !== 'undefined' && window.innerWidth < 768 ? 'dialog' : 'menu'} aria-expanded={open}
        aria-label={'More actions for ' + item.title}
        className={'inline-flex min-h-11 min-w-11 items-center justify-center rounded-lg border border-slate-300 bg-white text-slate-700 shadow-none hover:border-slate-400 hover:bg-slate-100 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-700 disabled:opacity-50 md:min-h-9 md:min-w-9 ' + (dense ? 'md:size-9' : 'md:size-10')}
        onClick={event => {
          const bounds = event.currentTarget.getBoundingClientRect();
          const height = Math.min(320, Math.max(112, 96 + 48 * actions.length));
          const below = bounds.bottom + 5;
          const above = bounds.top - height - 5;
          setAnchor({
            top: below + height <= window.innerHeight - 8
              ? below : Math.max(8, above),
            left: Math.max(8, Math.min(window.innerWidth - 248, bounds.right - 240)),
          });
          setOpen(old => !old);
        }}
        onKeyDown={event => {
          if (event.key !== 'ArrowDown') return;
          event.preventDefault();
          setOpen(true);
        }}>
        <MoreHorizontal size={18} aria-hidden="true"/>
      </button>
    </div>
    {open && createPortal(
      <div className="fixed inset-0 z-[100] bg-slate-950/40 md:bg-transparent"
        onClick={event => { if (event.target === event.currentTarget) close(); }}>
        <div role={typeof window !== 'undefined' && window.innerWidth < 768 ? 'dialog' : 'menu'}
          aria-modal={typeof window !== 'undefined' && window.innerWidth < 768 ? 'true' : undefined} ref={panel}
          aria-label={'Actions for ' + item.title}
          className="absolute inset-x-0 bottom-0 max-h-[80vh] overflow-y-auto rounded-t-2xl bg-white p-3 pb-[max(16px,env(safe-area-inset-bottom))] shadow-2xl md:inset-x-auto md:bottom-auto md:max-h-80 md:w-60 md:rounded-xl md:border md:border-slate-200"
          style={typeof window === 'undefined' || window.innerWidth < 768
            ? undefined : { top: Math.max(8, anchor.top), left: anchor.left }}
          onKeyDown={event => {
            const buttons = [...event.currentTarget.querySelectorAll('button:not([disabled])')];
            if (['ArrowDown', 'ArrowUp', 'Home', 'End'].includes(event.key)) {
              event.preventDefault();
              if (!buttons.length) return;
              const current = buttons.indexOf(document.activeElement);
              const next = event.key === 'Home' ? 0
                : event.key === 'End' ? buttons.length - 1
                  : event.key === 'ArrowDown' ? (current + 1) % buttons.length
                    : (current <= 0 ? buttons.length - 1 : current - 1);
              buttons[next]?.focus();
              return;
            }
            if (event.key !== 'Tab') return;
            if (event.shiftKey && document.activeElement === buttons[0]) {
              event.preventDefault(); buttons[buttons.length - 1]?.focus();
            } else if (!event.shiftKey && document.activeElement === buttons[buttons.length - 1]) {
              event.preventDefault(); buttons[0]?.focus();
            }
          }}>
          <div className="mb-2 flex h-9 w-full touch-pan-y items-center justify-center md:hidden"
            aria-hidden="true" onTouchStart={event => {
              dragStartY.current = event.touches[0]?.clientY ?? null;
            }} onTouchCancel={() => { dragStartY.current = null; }}
            onTouchEnd={event => {
              const start = dragStartY.current;
              dragStartY.current = null;
              if (start !== null && event.changedTouches[0]?.clientY - start > 80) close();
            }}>
            <span className="h-1 w-10 rounded-full bg-slate-300"/>
          </div>
          <p className="truncate px-3 pb-2 text-sm font-semibold text-slate-950">{item.title}</p>
          {actions.map(action => <button key={action.id} type="button"
              role={typeof window !== 'undefined' && window.innerWidth < 768 ? undefined : 'menuitem'}
              className={'block min-h-12 w-full rounded-md px-3 text-left text-sm font-medium hover:bg-slate-100 '
                + (action.danger ? 'text-rose-800' : 'text-slate-900')}
              onClick={() => action.danger ? action.onClick() : act(action.onClick)}>
              {action.name}
            </button>)}
          <button type="button" className="mt-2 min-h-12 w-full rounded-lg bg-slate-100 text-sm font-semibold text-slate-800"
            onClick={close}>Close actions</button>
        </div>
      </div>, document.body)}
    {confirmCancel && createPortal(
      <div className="fixed inset-0 z-[110] flex items-center justify-center bg-slate-950/50 p-4"
        onClick={event => { if (event.target === event.currentTarget) close(); }}>
        <div ref={cancelDialog} role="dialog" aria-modal="true"
          aria-label={'Confirm cancellation for ' + item.title}
          onKeyDown={event => {
            if (event.key !== 'Tab') return;
            const buttons = [...event.currentTarget.querySelectorAll('button:not([disabled])')];
            if (!buttons.length) return;
            const first = buttons[0];
            const last = buttons[buttons.length - 1];
            if (event.shiftKey && document.activeElement === first) {
              event.preventDefault(); last.focus();
            } else if (!event.shiftKey && document.activeElement === last) {
              event.preventDefault(); first.focus();
            }
          }}
          className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-5 shadow-2xl">
          <h3 className="text-base font-bold text-slate-950">Cancel {item.title}?</h3>
          <p className="mt-2 text-sm text-slate-700">EOS retains the immutable work history. Confirm to request cancellation.</p>
          <div className="mt-4 flex flex-wrap justify-end gap-2">
            <button type="button" data-keep-work className="wp-button"
              onClick={close}>Keep work</button>
            <button type="button" disabled={busy}
              className="min-h-11 rounded-lg bg-rose-700 px-4 text-sm font-semibold text-white hover:bg-rose-800"
              onClick={() => act(() => onTransition(item, 'CANCELLED'))}>Confirm cancellation</button>
          </div>
        </div>
      </div>, document.body)}
  </>;
}

// ARTIFACT: ProjectWorkRowActions.jsx
// VERSION: v1.9.0-WORK-OVER-PREMATURE-COMPLETION
// AUTHORITY BOUNDARY: all commands delegated to already-authorized EOS owner panel
// TENANT POSTURE: no project or principal authority inferred by this surface
// FAIL-CLOSED POSTURE: status gates and source callbacks preserve EOS readback
// FINANCIAL EXECUTION AUTHORITY: Kennel EOS only
// END OF WILSY OS SOVEREIGN ARTIFACT
