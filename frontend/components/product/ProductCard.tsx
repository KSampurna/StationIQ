"use client";

import Link from "next/link";
import Image from "next/image";
import { AvailabilityBadge } from "@/components/ui/Badge";
import { StarRating } from "@/components/ui/StarRating";
import { formatCurrency } from "@/lib/utils/format";
import type { Product } from "@/lib/types";

export function ProductCard({
  product,
  onAddToCart,
}: {
  product: Product;
  onAddToCart?: (product: Product) => void;
}) {
  const hasDiscount = product.discountPercent > 0 && product.effectivePrice < product.price;

  return (
    <div className="card group flex flex-col overflow-hidden" data-testid="product-card">
      <Link href={`/products/${product.id}`} className="relative block">
        <div className="relative flex h-32 items-center justify-center bg-[var(--surface-2)] text-xs text-[var(--ink-soft)] sm:h-40">
          {product.primaryImageUrl ? (
            <Image
              src={product.primaryImageUrl}
              alt={product.name}
              fill
              sizes="(max-width: 640px) 50vw, 25vw"
              className="object-cover"
            />
          ) : (
            <span>Product photo</span>
          )}
          <div className="absolute left-2 top-2">
            <AvailabilityBadge status={product.availabilityStatus} />
          </div>
          <button
            type="button"
            aria-label="Add to wishlist"
            className="absolute right-2 top-2 flex h-7 w-7 items-center justify-center rounded-full bg-[var(--surface)]/90 text-sm shadow-token"
            onClick={(e) => e.preventDefault()}
          >
            ♡
          </button>
        </div>
      </Link>

      <div className="flex flex-1 flex-col gap-1 p-3">
        <div className="text-xs text-[var(--ink-soft)]">{product.brand}</div>
        <Link href={`/products/${product.id}`} className="line-clamp-2 text-sm font-semibold leading-snug">
          {product.name}
        </Link>
        <StarRating rating={product.rating} reviewCount={product.reviewCount} />
        <div className="mt-auto flex items-baseline gap-2 pt-1">
          <span className="price text-sm font-bold">{formatCurrency(product.effectivePrice)}</span>
          {hasDiscount && (
            <span className="price text-xs text-[var(--ink-soft)] line-through">
              {formatCurrency(product.price)}
            </span>
          )}
        </div>
        <button
          type="button"
          className="btn primary mt-2 w-full text-xs"
          disabled={product.availabilityStatus === "out_of_stock"}
          onClick={() => onAddToCart?.(product)}
        >
          {product.availabilityStatus === "out_of_stock" ? "Out of stock" : "Add to Cart"}
        </button>
      </div>
    </div>
  );
}
