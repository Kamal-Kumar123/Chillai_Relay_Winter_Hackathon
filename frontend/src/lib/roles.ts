/** Nav paths each role can open — aligned with backend require_role. */
export const ROLE_NAV: Record<string, string[]> = {
  coordinator: [
    '/dashboard',
    '/inventory',
    '/requests',
    '/planner',
    '/assignments',
    '/volunteer',
    '/weather',
    '/replanning',
    '/knowledge',
    '/kits',
    '/analytics',
    '/notifications',
    '/settings',
  ],
  ngo: ['/dashboard', '/requests', '/assignments', '/knowledge', '/kits', '/notifications', '/settings'],
  // requests + assignments: read-only browse (View all from dashboard); create/confirm still role-gated in UI/API
  collection_centre: [
    '/dashboard',
    '/inventory',
    '/requests',
    '/assignments',
    '/kits',
    '/notifications',
    '/settings',
  ],
  volunteer: ['/dashboard', '/volunteer', '/notifications', '/settings'],
};

export const canAddInventory = (role?: string) =>
  role === 'collection_centre' || role === 'coordinator';

export const canCreateRequest = (role?: string) =>
  role === 'ngo' || role === 'coordinator';

export const canConfirmDelivery = (role?: string) =>
  role === 'ngo' || role === 'coordinator';

export function navForRole(role?: string): string[] {
  if (!role) return ROLE_NAV.coordinator;
  return ROLE_NAV[role] ?? ['/dashboard', '/settings'];
}

/** True if this pathname is allowed for the role (prefix match on nav roots). */
export function canAccessPath(pathname: string, role?: string): boolean {
  const allowed = navForRole(role);
  if (pathname === '/inventory/new') return canAddInventory(role);
  if (pathname === '/requests/new') return canCreateRequest(role);
  return allowed.some((p) => pathname === p || pathname.startsWith(`${p}/`));
}
