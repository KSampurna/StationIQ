"use client";

import { ProductCard } from "@/components/product/ProductCard";
import { EmptyState } from "@/components/ui/EmptyState";
import type { Product } from "@/lib/types";

export function ProductGrid({
  products,
  onAddToCart,
  columns = 4,
}: {
  products: Product[];
  onAddToCart?: (product: Product) => void;
  columns?: 2 | 3 | 4;
}) {
  if (products.length === 0) {
    return <EmptyState icon="🔍" title="No products found" description="Try adjusting your filters or search terms." />;
  }

  const colsClass = columns === 2 ? "grid-cols-2" : columns === 3 ? "grid-cols-2 sm:grid-cols-3" : "grid-cols-2 sm:grid-cols-3 lg:grid-cols-4";

  return (
    <div className={`grid gap-3 sm:gap-4 ${colsClass}`}>
      {products.map((product) => (
        <ProductCard key={product.id} product={product} onAddToCart={onAddToCart} />
      ))}
    </div>
  );
}
