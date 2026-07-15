// (admin) route group root layout. // TODO(auth): guard this layout so only
// Employee/Manager/Administrator roles can reach /admin/* once the identity
// module and useSession() are live (docs/07-folder-structures.md §2: "admin auth
// guard (role >= employee)"). Unguarded in this Phase 1 frontend slice since the
// backend has no auth to check against yet.
export default function AdminRootLayout({ children }: { children: React.ReactNode }) {
  return children;
}
