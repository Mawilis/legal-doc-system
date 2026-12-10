import {describe,it,expect} from 'vitest';
import {isCalendarOAuthCallback} from '../../components/hr/calendarOAuthCallback.js';

describe('Google calendar OAuth callback mounting',()=>{
  it('mounts the callback handler when a state and authorization code return',()=>{
    expect(isCalendarOAuthCallback('?state=opaque-state&code=synthetic-code&scope=calendar')).toBe(true);
  });
  it('mounts the callback handler for provider denial so the error is consumed safely',()=>{
    expect(isCalendarOAuthCallback('?state=opaque-state&error=access_denied')).toBe(true);
  });
  it('does not expand settings for state-only or unrelated dashboard queries',()=>{
    expect(isCalendarOAuthCallback('?state=opaque-state')).toBe(false);
    expect(isCalendarOAuthCallback('?tab=overview')).toBe(false);
    expect(isCalendarOAuthCallback('?code=synthetic-code')).toBe(false);
  });
  it('rejects malformed or oversized search input',()=>{
    expect(isCalendarOAuthCallback(null)).toBe(false);
    expect(isCalendarOAuthCallback('x'.repeat(8193))).toBe(false);
  });
});
