import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import HiringDecisionNotesEditor, { renderDecisionMarkdown } from '../../components/hr/HiringDecisionNotesEditor.jsx';

describe('HiringDecisionNotesEditor', () => {
  it('renders bold, italic, underline, paragraphs and lists as safe formatted preview', () => {
    render(<div>{renderDecisionMarkdown('**Recommendation:** Select candidate.\n\n*Evidence reviewed*\n- Interview scorecard\n- **Verified** assessment\n__Conflict disclosed__')}</div>);
    expect(screen.getByText('Recommendation:').tagName).toBe('STRONG');
    expect(screen.getByText('Evidence reviewed').tagName).toBe('EM');
    expect(screen.getByText('Verified').tagName).toBe('STRONG');
    expect(screen.getByText('Conflict disclosed').tagName).toBe('U');
    expect(screen.getByText('Interview scorecard').closest('ul')).not.toBeNull();
  });

  it('keeps Markdown as the persisted value while showing formatted preview', () => {
    const onChange = vi.fn();
    const { rerender } = render(<HiringDecisionNotesEditor value="" onChange={onChange} />);
    const editor = screen.getByRole('textbox', { name: 'Decision notes' });
    fireEvent.change(editor, { target: { value: '**Recommendation:** Select candidate.' } });
    expect(onChange).toHaveBeenCalledWith('**Recommendation:** Select candidate.');
    rerender(<HiringDecisionNotesEditor value="**Recommendation:** Select candidate." onChange={onChange} />);
    expect(screen.getByTestId('hiring-decision-notes-preview').querySelector('strong')?.textContent).toBe('Recommendation:');
    expect(screen.getByRole('textbox', { name: 'Decision notes' })).toHaveValue('**Recommendation:** Select candidate.');
  });

  it('provides accessible formatting controls and inserts bold Markdown', () => {
    const onChange = vi.fn();
    render(<HiringDecisionNotesEditor value="Select candidate" onChange={onChange} />);
    const editor = screen.getByRole('textbox', { name: 'Decision notes' });
    editor.setSelectionRange(0, 16);
    fireEvent.click(screen.getByRole('button', { name: 'Bold' }));
    expect(onChange).toHaveBeenCalledWith('**Select candidate**');
  });
});
