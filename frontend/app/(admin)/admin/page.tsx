import { AdminShell } from "@/components/admin/AdminShell";
import { ComingSoonPanel } from "@/components/admin/ComingSoonPanel";

export default function AdminDashboardPage() {
  return (
    <AdminShell title="Dashboard">
      <ComingSoonPanel
        title="Admin dashboard coming soon"
        description="Sales stat tiles, revenue trend chart, recent orders, and popular products will appear here once the dashboard/reports backend endpoints are live."
        milestone="M5 — Dashboard, Reports & Hardening"
      />
    </AdminShell>
  );
}
