import { AdminShell } from "@/components/admin/AdminShell";
import { ComingSoonPanel } from "@/components/admin/ComingSoonPanel";

export default function AdminOrdersPage() {
  return (
    <AdminShell title="Orders">
      <ComingSoonPanel
        title="Order management coming soon"
        description="Filterable order table, status transitions, and invoice generation will appear here once the orders backend endpoints are live."
        milestone="M2 — Cart, Checkout & Orders"
      />
    </AdminShell>
  );
}
