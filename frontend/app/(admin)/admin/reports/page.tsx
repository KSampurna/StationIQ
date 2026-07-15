import { AdminShell } from "@/components/admin/AdminShell";
import { ComingSoonPanel } from "@/components/admin/ComingSoonPanel";

export default function AdminReportsPage() {
  return (
    <AdminShell title="Reports">
      <ComingSoonPanel
        title="Reports coming soon"
        description="Sales, inventory, revenue, customer, and order reports with CSV export will appear here once the reports backend endpoints are live."
        milestone="M5 — Dashboard, Reports & Hardening"
      />
    </AdminShell>
  );
}
