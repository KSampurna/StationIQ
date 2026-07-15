import type { AvailabilityStatus } from "@/lib/types";

const LABELS: Record<AvailabilityStatus, string> = {
  in_stock: "In stock",
  low_stock: "Low stock",
  out_of_stock: "Out of stock",
};

const CLASS: Record<AvailabilityStatus, string> = {
  in_stock: "in-stock",
  low_stock: "low-stock",
  out_of_stock: "out-of-stock",
};

export function AvailabilityBadge({ status }: { status: AvailabilityStatus }) {
  return <span className={`badge ${CLASS[status]}`}>{LABELS[status]}</span>;
}
