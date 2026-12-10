import {describe,it,expect} from 'vitest';
import {isCalendarOAuthCallback} from '../../components/hr/calendarOAuthCallback.js';
import {calendarOAuthCallbackTarget} from '../../components/hr/calendarOAuthCallbackRoute.js';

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
  it('preserves the exact HTTPS callback query through an authenticated HR Manager redirect',()=>{
    expect(calendarOAuthCallbackTarget({
      isAuthenticated:true,user:{id:'hr-manager-A',businessRole:'tenant_hr_manager'},
      search:'?state=opaque-state&code=synthetic-code&scope=calendar',
    })).toEqual({
      pathname:'/people/overview',
      search:'?state=opaque-state&code=synthetic-code&scope=calendar',
    });
  });
  it('preserves callback query for authenticated HR Director capacity',()=>{
    expect(calendarOAuthCallbackTarget({
      isAuthenticated:true,user:{id:'hr-director-A',role:'tenant_hr_director'},
      search:'?state=opaque-state&error=access_denied',
    })).toEqual({pathname:'/people/overview',search:'?state=opaque-state&error=access_denied'});
  });
  it('does not resume a callback without the same authenticated HR session',()=>{
    expect(calendarOAuthCallbackTarget({
      isAuthenticated:false,user:null,search:'?state=opaque-state&code=synthetic-code',
    })).toEqual({pathname:'/login',search:''});
    expect(calendarOAuthCallbackTarget({
      isAuthenticated:true,user:{id:'owner-A',role:'tenant_owner'},
      search:'?state=opaque-state&code=synthetic-code',
    })).toEqual({pathname:'/login',search:''});
    expect(calendarOAuthCallbackTarget({
      isAuthenticated:true,user:{id:'hr-manager-A',role:'tenant_hr_manager'},
      systemServicesSession:true,search:'?state=opaque-state&code=synthetic-code',
    })).toEqual({pathname:'/login',search:''});
  });
  it('rejects malformed or oversized search input',()=>{
    expect(isCalendarOAuthCallback(null)).toBe(false);
    expect(isCalendarOAuthCallback('x'.repeat(8193))).toBe(false);
  });
});
