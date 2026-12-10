/** Detect only a real provider callback so the authenticated shell mounts its handler. */
export const isCalendarOAuthCallback = (search = '') => {
  if (typeof search !== 'string' || search.length > 8192) return false;
  const params = new URLSearchParams(search.startsWith('?') ? search.slice(1) : search);
  return params.has('state') && (params.has('code') || params.has('error'));
};
