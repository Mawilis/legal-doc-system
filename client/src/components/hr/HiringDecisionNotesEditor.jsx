/**
 * TITLE: WILSY OS Hiring Decision Notes Editor
 * VERSION: v1.0.0-HR-DECISION-NOTES-FORMATTING
 * AUTHORITY: Wilsy OS Core Governance
 * EPITOME: Provides accessible Markdown formatting and a safe live preview for hiring decision notes.
 * ABSOLUTE CANONICAL PATH: /Users/wilsonkhanyezi/legal-doc-system/client/src/components/hr/HiringDecisionNotesEditor.jsx
 * COLLABORATION / OWNERSHIP: People Hiring frontend; Python EOS remains the source of decision authorization and persistence.
 * CERTIFICATION / UPDATE DATE: 2026-12-24
 * CHANGELOG: v1.0.0-HR-DECISION-NOTES-FORMATTING adds bold, italic, underline, lists, paragraphs and a safe formatted preview while retaining Markdown as the EOS reason value.
 * COMPLIANCE: POPIA section 19; GDPR Article 32; WCAG 2.2 AA interaction and contrast principles.
 * SECURITY / PRIVACY POSTURE: Renders text nodes only; never evaluates or injects user-authored HTML.
 * TENANT BOUNDARY / POSTURE: Editor carries no tenant data authority; current authenticated tenant scope remains owned by EOS.
 * AUTHORITY BOUNDARY: No hiring permission, candidate selection, approval or lifecycle transition is granted by this component.
 * FINANCIAL AUTHORITY BOUNDARY: No financial execution or employment commitment.
 */
import React, { useRef } from 'react';

const INLINE_TOKEN = /(\*\*[^*]+\*\*|__[^_]+__|\*[^*\n]+\*|_[^_\n]+_|\x60[^\x60]+\x60)/g;

function renderInline(source, keyPrefix = 'inline') {
  return String(source || '').split(INLINE_TOKEN).filter(Boolean).map((part, index) => {
    const key = keyPrefix + '-' + index;
    if (part.startsWith('**') && part.endsWith('**')) return <strong key={key}>{part.slice(2, -2)}</strong>;
    if (part.startsWith('__') && part.endsWith('__')) return <u key={key}>{part.slice(2, -2)}</u>;
    if (part.startsWith('*') && part.endsWith('*')) return <em key={key}>{part.slice(1, -1)}</em>;
    if (part.startsWith('_') && part.endsWith('_')) return <em key={key}>{part.slice(1, -1)}</em>;
    if (part.startsWith('\x60') && part.endsWith('\x60')) return <code key={key}>{part.slice(1, -1)}</code>;
    return part;
  });
}

export function renderDecisionMarkdown(markdown) {
  const lines = String(markdown || '').replace(/\r\n?/g, '\n').split('\n');
  const blocks = [];
  let paragraph = [];
  let list = [];

  const flushParagraph = () => {
    if (!paragraph.length) return;
    blocks.push(<p key={'p-' + blocks.length}>{paragraph.map((line, index) => <React.Fragment key={index}>{index > 0 && <br />}{renderInline(line, 'p-' + blocks.length + '-' + index)}</React.Fragment>)}</p>);
    paragraph = [];
  };
  const flushList = () => {
    if (!list.length) return;
    blocks.push(<ul key={'ul-' + blocks.length} style={{ margin: '4px 0', paddingLeft: 22 }}>{list.map((item, index) => <li key={index}>{renderInline(item, 'li-' + blocks.length + '-' + index)}</li>)}</ul>);
    list = [];
  };

  lines.forEach((line) => {
    const trimmed = line.trim();
    const item = trimmed.match(/^(?:[-*+]\s+|\d+[.)]\s+)(.+)$/);
    if (!trimmed) {
      flushParagraph();
      flushList();
    } else if (item) {
      flushParagraph();
      list.push(item[1]);
    } else {
      flushList();
      paragraph.push(line);
    }
  });
  flushParagraph();
  flushList();
  return blocks.length ? blocks : <p className="text-slate-500">Your formatted decision will appear here.</p>;
}

export default function HiringDecisionNotesEditor({
  value = '',
  onChange,
  maxLength = 2000,
  rows = 5,
  placeholder = 'Document what was reviewed and why the application can progress',
  label = 'Decision notes',
}) {
  const textareaRef = useRef(null);

  const applyFormat = (prefix, suffix = prefix) => {
    const field = textareaRef.current;
    if (!field) return;
    const start = field.selectionStart ?? value.length;
    const end = field.selectionEnd ?? value.length;
    const selected = value.slice(start, end);
    const replacement = prefix + (selected || 'text') + suffix;
    const next = value.slice(0, start) + replacement + value.slice(end);
    onChange(next);
    requestAnimationFrame(() => {
      field.focus();
      const selectionStart = start + prefix.length;
      const selectionEnd = selectionStart + (selected || 'text').length;
      field.setSelectionRange(selectionStart, selectionEnd);
    });
  };

  const toolbar = [
    { label: 'Bold', title: 'Bold', prefix: '**', suffix: '**', glyph: 'B', style: { fontWeight: 800 } },
    { label: 'Italic', title: 'Italic', prefix: '*', suffix: '*', glyph: 'I', style: { fontStyle: 'italic' } },
    { label: 'Underline', title: 'Underline', prefix: '__', suffix: '__', glyph: 'U', style: { textDecoration: 'underline' } },
    { label: 'Bullet list', title: 'Bullet list', prefix: '\n- ', suffix: '', glyph: '• List' },
  ];

  return (
    <div className="wilsyDecisionNotesEditor" data-testid="hiring-decision-notes-editor" style={{ display: 'grid', gap: 8, minWidth: 0 }}>
      <div role="toolbar" aria-label={label + ' formatting'} style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 6 }}>
        {toolbar.map((item) => (
          <button key={item.label} type="button" aria-label={item.label} title={item.title}
            onClick={() => applyFormat(item.prefix, item.suffix)}
            style={{ minWidth: 34, minHeight: 32, padding: '5px 9px', border: '1px solid #9eb3ca', borderRadius: 6, background: '#fff', color: '#173451', fontSize: 13, ...item.style }}>
            {item.glyph}
          </button>
        ))}
        <span style={{ color: '#526781', fontSize: 12 }}>Formatting is saved with your decision.</span>
      </div>
      <textarea
        ref={textareaRef}
        aria-label={label}
        required
        maxLength={maxLength}
        rows={rows}
        value={value}
        placeholder={placeholder}
        onChange={(event) => onChange(event.target.value)}
        style={{ width: '100%', boxSizing: 'border-box', padding: '10px 12px', border: '1px solid #9eb3ca', borderRadius: 8, color: '#173451', background: '#fff', fontSize: 13, lineHeight: 1.55, resize: 'vertical' }}
      />
      <section aria-label="Formatted decision preview" data-testid="hiring-decision-notes-preview"
        style={{ display: 'grid', gap: 5, padding: '10px 12px', border: '1px solid #d5e0ec', borderRadius: 8, background: '#f8fafc', color: '#173451', fontSize: 13, lineHeight: 1.55 }}>
        <strong style={{ fontSize: 12, color: '#526781' }}>FORMATTED PREVIEW</strong>
        <div style={{ overflowWrap: 'anywhere' }}>{renderDecisionMarkdown(value)}</div>
      </section>
    </div>
  );
}
