"use client";

import { Suspense, useCallback, useMemo, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { useProducts } from "@/lib/hooks/useProducts";
import { ProductGrid } from "@/components/product/ProductGrid";
import { ProductFilters, type FilterState } from "@/components/product/ProductFilters";
import { SortDropdown } from "@/components/product/SortDropdown";
import { Pagination } from "@/components/product/Pagination";
import { Spinner } from "@/components/ui/Spinner";
import { ErrorState } from "@/components/ui/ErrorState";
import { addCartItem } from "@/lib/api/cart";
import { useCategoriesAndBrands } from "@/lib/hooks/useCategoriesAndBrands";
import type { Product, ProductListParams } from "@/lib/types";

export default function ProductListingPage() {
  return (
    <Suspense fallback={<Spinner label="Loading products…" />}>
      <ProductListingContent />
    </Suspense>
  );
}

function ProductListingContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const [filtersOpen, setFiltersOpen] = useState(false);

  const params: ProductListParams = useMemo(
    () => ({
      q: searchParams.get("q") ?? undefined,
      category: searchParams.get("category") ?? undefined,
      brand: searchParams.get("brand") ?? undefined,
      min_price: searchParams.get("min_price") ? Number(searchParams.get("min_price")) : undefined,
      max_price: searchParams.get("max_price") ? Number(searchParams.get("max_price")) : undefined,
      in_stock: searchParams.get("in_stock") === "true" ? true : undefined,
      sort: (searchParams.get("sort") as ProductListParams["sort"]) ?? undefined,
      page: searchParams.get("page") ? Number(searchParams.get("page")) : 1,
      page_size: 20,
    }),
    [searchParams],
  );

  const { data, loading, error } = useProducts(params);

  const updateParams = useCallback(
    (patch: Record<string, string | number | boolean | undefined>) => {
      const next = new URLSearchParams(searchParams.toString());
      for (const [key, value] of Object.entries(patch)) {
        if (value === undefined || value === "" || value === false) {
          next.delete(key);
        } else {
          next.set(key, String(value));
        }
      }
      if (!("page" in patch)) next.delete("page");
      router.push(`/products?${next.toString()}`);
    },
    [router, searchParams],
  );

  const filterValue: FilterState = {
    category: params.category,
    brand: params.brand,
    max_price: params.max_price,
    in_stock: params.in_stock,
  };

  function handleFilterChange(next: FilterState) {
    updateParams({
      category: next.category,
      brand: next.brand,
      max_price: next.max_price,
      in_stock: next.in_stock,
    });
    setFiltersOpen(false);
  }

  async function handleAddToCart(product: Product) {
    try {
      await addCartItem(product.id, 1);
    } catch {
      // Surfaced on the cart page; listing stays silent so browsing isn't interrupted.
    }
  }

  const { categories } = useCategoriesAndBrands();
  const heading = params.q
    ? `Results for "${params.q}"`
    : params.category
      ? (categories.find((c) => c.slug === params.category)?.name ?? params.category)
      : "All Products";

  return (
    <div className="mx-auto max-w-6xl px-4 py-5 sm:px-6">
      <div className="grid gap-6 md:grid-cols-[200px_1fr]">
        <aside className="hidden md:block">
          <ProductFilters value={filterValue} onChange={handleFilterChange} />
        </aside>

        <div>
          <div className="mb-3.5 flex items-center justify-between gap-3">
            <div>
              <h2 className="font-display text-lg">{heading}</h2>
              {data && <p className="text-xs text-[var(--ink-soft)]">{data.total} results</p>}
            </div>
            <div className="flex items-center gap-2">
              <button type="button" className="btn ghost text-xs md:hidden" onClick={() => setFiltersOpen(true)}>
                Filters
              </button>
              <SortDropdown value={params.sort ?? ""} onChange={(sort) => updateParams({ sort: sort || undefined })} />
            </div>
          </div>

          {loading && <Spinner label="Loading products…" />}
          {!loading && error && <ErrorState error={error} title="Couldn't load products" />}
          {!loading && !error && data && (
            <>
              <ProductGrid products={data.items} onAddToCart={handleAddToCart} />
              <Pagination page={data.page} totalPages={data.total_pages} onChange={(page) => updateParams({ page })} />
            </>
          )}
        </div>
      </div>

      {filtersOpen && (
        <div className="fixed inset-0 z-50 flex items-end bg-black/40 md:hidden" onClick={() => setFiltersOpen(false)}>
          <div
            className="max-h-[80vh] w-full overflow-y-auto rounded-t-2xl bg-[var(--surface)] p-5"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="mb-3 flex items-center justify-between">
              <h4 className="font-display text-base">Filters</h4>
              <button type="button" onClick={() => setFiltersOpen(false)} aria-label="Close filters" className="text-lg">
                ×
              </button>
            </div>
            <ProductFilters value={filterValue} onChange={handleFilterChange} />
          </div>
        </div>
      )}
    </div>
  );
}
