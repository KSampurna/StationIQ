"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useProducts } from "@/lib/hooks/useProducts";
import { ProductGrid } from "@/components/product/ProductGrid";
import { ErrorState } from "@/components/ui/ErrorState";
import { Spinner } from "@/components/ui/Spinner";
import { addCartItem } from "@/lib/api/cart";
import { useCategoriesAndBrands } from "@/lib/hooks/useCategoriesAndBrands";
import type { Product } from "@/lib/types";

function ProductSection({
  title,
  params,
  columns = 4,
}: {
  title: string;
  params: Parameters<typeof useProducts>[0];
  columns?: 2 | 3 | 4;
}) {
  const { data, loading, error } = useProducts(params);
  const router = useRouter();

  async function handleAddToCart(product: Product) {
    try {
      await addCartItem(product.id, 1);
      router.refresh();
    } catch {
      // Cart mutation failures are surfaced inline on the cart/product pages; the
      // home page grid stays silent to avoid interrupting browsing.
    }
  }

  return (
    <section className="px-4 py-5 sm:px-6">
      <h3 className="mb-3 font-display text-lg">{title}</h3>
      {loading && <Spinner label={`Loading ${title.toLowerCase()}…`} />}
      {!loading && error && <ErrorState error={error} title={`Couldn't load ${title.toLowerCase()}`} />}
      {!loading && !error && data && (
        <ProductGrid products={data.items} onAddToCart={handleAddToCart} columns={columns} />
      )}
    </section>
  );
}

export default function HomePage() {
  const { categories } = useCategoriesAndBrands();

  return (
    <div>
      <div className="mx-4 mt-5 rounded-xl bg-gradient-to-br from-[var(--accent)] to-[#24399e] px-6 py-9 text-white sm:mx-6">
        <div className="eyebrow mb-1 text-white/80">Back to school</div>
        <h2 className="font-display max-w-[24ch] text-2xl sm:text-3xl">
          Everything on your school list, in one cart.
        </h2>
        <p className="mt-2 max-w-[42ch] text-sm opacity-90">
          Notebooks, geometry boxes, and sketch pens from Camlin, Classmate &amp; Natraj — in
          stock, priced today.
        </p>
        <Link href="/products" className="btn primary mt-4 inline-flex bg-white text-[var(--accent)]">
          Shop the list
        </Link>
      </div>

      <section className="px-4 py-5 sm:px-6">
        <h3 className="mb-3 font-display text-lg">Categories</h3>
        <div className="grid grid-flow-col auto-cols-[108px] gap-3 overflow-x-auto pb-1">
          {categories.map((cat) => (
            <Link
              key={cat.id}
              href={`/products?category=${encodeURIComponent(cat.slug)}`}
              className="flex flex-col items-center gap-2 rounded-[10px] border border-[var(--border)] bg-[var(--surface-2)] p-3.5 text-center text-xs"
            >
              <div className="h-8 w-8 rounded-[8px] bg-[var(--accent)] opacity-20" />
              {cat.name}
            </Link>
          ))}
        </div>
      </section>

      <ProductSection title="Featured Products" params={{ sort: "rating", page_size: 8 }} />
      <ProductSection title="Best Sellers" params={{ sort: "rating", page_size: 4 }} columns={4} />
      <ProductSection title="New Arrivals" params={{ sort: "newest", page_size: 4 }} columns={4} />

      <div className="mx-4 my-5 flex items-center justify-between rounded-[10px] bg-[var(--accent-2)] px-4.5 py-3 text-sm font-semibold text-[#2a1a06] sm:mx-6">
        <span>Today&apos;s offer — 10% off all Camlin notebooks</span>
        <Link href="/products?brand=camlin">Ends tonight →</Link>
      </div>
    </div>
  );
}
