"use client";

import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useProduct } from "@/lib/hooks/useProduct";
import { ProductGallery } from "@/components/product/ProductGallery";
import { SpecTable } from "@/components/product/SpecTable";
import { QuantityStepper } from "@/components/product/QuantityStepper";
import { AvailabilityBadge } from "@/components/ui/Badge";
import { StarRating } from "@/components/ui/StarRating";
import { ProductGrid } from "@/components/product/ProductGrid";
import { Spinner } from "@/components/ui/Spinner";
import { ErrorState } from "@/components/ui/ErrorState";
import { formatCurrency } from "@/lib/utils/format";
import { addCartItem } from "@/lib/api/cart";
import { ApiError } from "@/lib/api/client";

const TABS = ["Description", "Specifications", "Reviews"] as const;

export default function ProductDetailPage() {
  const params = useParams<{ slug: string }>();
  const router = useRouter();
  const { product, related, loading, error } = useProduct(params.slug);
  const [quantity, setQuantity] = useState(1);
  const [activeTab, setActiveTab] = useState<(typeof TABS)[number]>("Description");
  const [addState, setAddState] = useState<"idle" | "adding" | "added" | "error">("idle");
  const [addError, setAddError] = useState<string | null>(null);

  if (loading) return <Spinner label="Loading product…" />;
  if (error) {
    return (
      <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6">
        <ErrorState error={error} title="Couldn't load this product" />
      </div>
    );
  }
  if (!product) return null;

  async function handleAddToCart() {
    setAddState("adding");
    setAddError(null);
    try {
      await addCartItem(product!.id, quantity);
      setAddState("added");
    } catch (err) {
      setAddState("error");
      setAddError(err instanceof ApiError ? err.message : "Couldn't add to cart.");
    }
  }

  async function handleBuyNow() {
    await handleAddToCart();
    router.push("/cart");
  }

  const images = product.images ?? (product.primaryImageUrl ? [product.primaryImageUrl] : []);

  return (
    <div className="mx-auto max-w-6xl px-4 py-6 sm:px-6">
      <div className="grid gap-8 lg:grid-cols-2">
        <ProductGallery images={images} name={product.name} />

        <div>
          <div className="text-xs text-[var(--ink-soft)]">{product.brand}</div>
          <h1 className="font-display mt-1 text-2xl">{product.name}</h1>
          <div className="mt-2">
            <StarRating rating={product.rating} reviewCount={product.reviewCount} />
          </div>

          <div className="mt-4 flex items-baseline gap-3">
            <span className="price text-2xl font-bold">{formatCurrency(product.effectivePrice)}</span>
            {product.discountPercent > 0 && (
              <>
                <span className="price text-base text-[var(--ink-soft)] line-through">
                  {formatCurrency(product.price)}
                </span>
                <span className="text-sm font-semibold text-[var(--success)]">
                  {product.discountPercent}% off
                </span>
              </>
            )}
          </div>

          <div className="mt-3">
            <AvailabilityBadge status={product.availabilityStatus} />
            <span className="ml-2 text-xs text-[var(--ink-soft)]">
              {product.availableQuantity} units available
            </span>
          </div>

          <div className="mt-5 flex items-center gap-3">
            <QuantityStepper quantity={quantity} onChange={setQuantity} max={product.availableQuantity || 1} />
            <button
              type="button"
              className="btn primary flex-1"
              disabled={product.availabilityStatus === "out_of_stock" || addState === "adding"}
              onClick={handleAddToCart}
            >
              {addState === "adding" ? "Adding…" : addState === "added" ? "Added ✓" : "Add to Cart"}
            </button>
            <button
              type="button"
              className="btn ghost flex-1"
              disabled={product.availabilityStatus === "out_of_stock"}
              onClick={handleBuyNow}
            >
              Buy Now
            </button>
          </div>
          {addError && <p className="mt-2 text-xs text-[var(--danger)]">{addError}</p>}

          {product.description && <p className="mt-5 text-sm text-[var(--ink-soft)]">{product.description}</p>}

          <p className="mt-5 text-xs text-[var(--ink-soft)]">
            Estimated delivery: 2–4 business days
          </p>
        </div>
      </div>

      <div className="mt-10">
        <div className="flex gap-1 border-b border-[var(--border)]">
          {TABS.map((tab) => (
            <button
              key={tab}
              type="button"
              onClick={() => setActiveTab(tab)}
              className={`border-b-2 px-3.5 py-2.5 text-sm font-semibold ${
                activeTab === tab
                  ? "border-[var(--accent)] text-[var(--accent)]"
                  : "border-transparent text-[var(--ink-soft)]"
              }`}
            >
              {tab}
            </button>
          ))}
        </div>
        <div className="py-5">
          {activeTab === "Description" && (
            <p className="text-sm text-[var(--ink-soft)]">
              {product.description ?? "No description available yet for this product."}
            </p>
          )}
          {activeTab === "Specifications" && (
            product.specifications ? (
              <SpecTable specifications={product.specifications} />
            ) : (
              <p className="text-sm text-[var(--ink-soft)]">No specifications listed.</p>
            )
          )}
          {activeTab === "Reviews" && (
            <p className="text-sm text-[var(--ink-soft)]">
              {product.reviewCount > 0
                ? `${product.reviewCount} customer reviews, average rating ${product.rating.toFixed(1)}.`
                : "No reviews yet — be the first to review this product."}
            </p>
          )}
        </div>
      </div>

      {related.length > 0 && (
        <div className="mt-8">
          <h3 className="font-display mb-3 text-lg">Related Products</h3>
          <ProductGrid products={related} />
        </div>
      )}
    </div>
  );
}
