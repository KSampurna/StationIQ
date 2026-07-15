import { AdminShell } from "@/components/admin/AdminShell";
import { ComingSoonPanel } from "@/components/admin/ComingSoonPanel";

export default function AdminProductsPage() {
  return (
    <AdminShell title="Products">
      <ComingSoonPanel
        title="Product management coming soon"
        description="Create, edit, and soft-delete products, manage images, and adjust pricing here once the catalog admin endpoints are live."
        milestone="M1 — Identity & Catalog"
      />
    </AdminShell>
  );
}
