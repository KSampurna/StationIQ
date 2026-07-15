import { AdminShell } from "@/components/admin/AdminShell";
import { ComingSoonPanel } from "@/components/admin/ComingSoonPanel";

export default function AdminCustomersPage() {
  return (
    <AdminShell title="Customers">
      <ComingSoonPanel
        title="Customer management coming soon"
        description="Customer search, purchase history, and deactivate/reactivate controls will appear here once the customers backend endpoints are live."
        milestone="M3 — Inventory & Admin Ops"
      />
    </AdminShell>
  );
}
