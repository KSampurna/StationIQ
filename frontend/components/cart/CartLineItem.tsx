"use client";

import Image from "next/image";
import { QuantityStepper } from "@/components/product/QuantityStepper";
import { formatCurrency } from "@/lib/utils/format";
import type { CartItem } from "@/lib/types";

export function CartLineItem({
  item,
  onQuantityChange,
  onRemove,
}: {
  item: CartItem;
  onQuantityChange: (quantity: number) => void;
  onRemove: () => void;
}) {
  return (
    <div className="grid grid-cols-[56px_1fr] items-center gap-3 border-b border-[var(--border)] pb-3.5 sm:grid-cols-[56px_1fr_auto_auto] sm:gap-3.5">
      <div className="relative h-14 w-14 overflow-hidden rounded-[8px] bg-[var(--surface-2)]">
        {item.primaryImageUrl && (
          <Image src={item.primaryImageUrl} alt={item.name} fill sizes="56px" className="object-cover" />
        )}
      </div>
      <div>
        <div className="text-sm font-semibold">{item.name}</div>
        <div className="price text-xs text-[var(--ink-soft)]">SKU {item.sku}</div>
        <div className="mt-1.5 sm:hidden">
          <QuantityStepper quantity={item.quantity} onChange={onQuantityChange} max={item.availableQuantity ?? 99} />
        </div>
      </div>
      <div className="hidden sm:block">
        <QuantityStepper quantity={item.quantity} onChange={onQuantityChange} max={item.availableQuantity ?? 99} />
      </div>
      <div className="col-span-2 flex items-center justify-between gap-3 sm:col-span-1 sm:flex-col sm:items-end sm:justify-center">
        <span className="price text-sm font-semibold">{formatCurrency(item.lineTotal)}</span>
        <button type="button" onClick={onRemove} className="text-xs text-[var(--danger)] underline">
          Remove
        </button>
      </div>
    </div>
  );
}
