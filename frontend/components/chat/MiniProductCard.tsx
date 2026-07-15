import Link from "next/link";
import Image from "next/image";
import { formatCurrency } from "@/lib/utils/format";
import type { ChatProductResult } from "@/lib/types";

const STATUS_LABEL: Record<string, string> = {
  in_stock: "In stock",
  low_stock: "Low stock",
  out_of_stock: "Out of stock",
};

export function MiniProductCard({ product }: { product: ChatProductResult }) {
  return (
    <Link
      href={`/products/${product.id}`}
      className="flex w-[84%] items-center gap-2 self-start rounded-[10px] border border-[var(--border)] bg-[var(--surface)] p-2"
    >
      <div className="relative h-8 w-8 shrink-0 overflow-hidden rounded-[6px] bg-[var(--surface-2)]">
        {product.primaryImageUrl && (
          <Image src={product.primaryImageUrl} alt="" fill sizes="32px" className="object-cover" />
        )}
      </div>
      <div className="min-w-0">
        <div className="truncate text-[11.5px] font-semibold">{product.name}</div>
        <div className="price text-[11.5px] text-[var(--ink-soft)]">
          {formatCurrency(product.effectivePrice)} · {STATUS_LABEL[product.availabilityStatus] ?? product.availabilityStatus}
        </div>
      </div>
    </Link>
  );
}
