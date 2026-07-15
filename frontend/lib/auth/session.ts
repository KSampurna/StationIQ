/**
 * Auth module stub (docs/07-folder-structures.md §2: `lib/auth/` — token storage,
 * useSession(), route guards). The `identity` backend module is stubbed in this
 * Phase 1 slice (see docs/11-roadmap.md M1), so there is no real session to manage
 * yet. `/login`, `/register`, and `/account/*` render form shells with client-side
 * validation only — see app/(storefront)/login/page.tsx.
 *
 * TODO(auth): once /auth/login is live, implement:
 *  - token storage (httpOnly cookie preferred over localStorage for the refresh token)
 *  - useSession() hook exposing { user, role, isAuthenticated }
 *  - a route guard for (admin) layout.tsx that redirects non E/M/A roles
 *  - guest-cart -> server-cart merge on login (docs/02-architecture.md §4.2)
 */

export type Role = "customer" | "employee" | "manager" | "administrator";

export interface SessionUser {
  id: string;
  email: string;
  role: Role;
}

export function getSession(): SessionUser | null {
  return null;
}
