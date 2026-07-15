import { AdminShell } from "@/components/admin/AdminShell";
import { ComingSoonPanel } from "@/components/admin/ComingSoonPanel";

export default function AdminSettingsPage() {
  return (
    <AdminShell title="Settings">
      <ComingSoonPanel
        title="Store settings coming soon"
        description="Store info, hours, contact, and accepted payment methods will be editable here once the settings admin endpoint is live."
        milestone="M3 — Inventory & Admin Ops"
      />
    </AdminShell>
  );
}
