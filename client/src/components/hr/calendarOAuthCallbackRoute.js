/**
 * Resolve the authenticated Google Calendar callback without losing its query.
 * A missing or changed WILSY session is not resumed from OAuth state; consent
 * must be restarted after the user re-authenticates.
 */
export const calendarOAuthCallbackTarget = ({
  isAuthenticated, user, systemServicesSession = false, search = '',
}) => {
  const capacity = user?.businessRole || user?.role;
  if (!isAuthenticated || !user || systemServicesSession
      || !['tenant_hr_manager', 'tenant_hr_director'].includes(capacity)) {
    return { pathname: '/login', search: '' };
  }
  return {
    pathname: '/people/overview',
    search: typeof search === 'string' && search.startsWith('?') ? search : '',
  };
};
