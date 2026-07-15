import { AdminShell } from "@/components/admin/AdminShell";
import { ComingSoonPanel } from "@/components/admin/ComingSoonPanel";

export default function AdminInventoryPage() {
  return (
    <AdminShell title="Inventory">
      <ComingSoonPanel
        title="Inventory management coming soon"
        description="Stock levels, adjustment history, purchase entries, and low-stock alerts will appear here once the inventory backend endpoints are live."
        milestone="M3 — Inventory & Admin Ops"
      />
    </AdminShell>
  );
}
