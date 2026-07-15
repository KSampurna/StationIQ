"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCart } from "@/lib/hooks/useCart";
import { CartLineItem } from "@/components/cart/CartLineItem";
import { CartSummary } from "@/components/cart/CartSummary";
import { Spinner } from "@/components/ui/Spinner";
import { ErrorState } from "@/components/ui/ErrorState";
import { EmptyState } from "@/components/ui/EmptyState";
import { Button } from "@/components/ui/Button";
import { formatCurrency } from "@/lib/utils/format";

export default function CartPage() {
  const router = useRouter();
  const { cart, loading, error, refresh, updateItem, removeItem } = useCart();

  return (
    <div className="mx-auto max-w-6xl px-4 py-6 sm:px-6">
      <h1 className="font-display mb-5 text-2xl">Shopping Cart</h1>

      {loading && <Spinner label="Loading your cart…" />}

      {!loading && error && <ErrorState error={error} onRetry={refresh} />}

      {!loading && !error && cart && cart.items.length === 0 && (
        <EmptyState
          icon="🛒"
          title="Your cart is empty"
          description="Browse our catalog to find notebooks, pens, and more."
          action={
            <Link href="/products">
              <Button>Browse Products</Button>
            </Link>
          }
        />
      )}

      {!loading && !error && cart && cart.items.length > 0 && (
        <div className="grid gap-6 lg:grid-cols-[1fr_320px]">
          <div className="flex flex-col gap-4">
            {cart.items.map((item) => (
              <CartLineItem
                key={item.productId}
                item={item}
                onQuantityChange={(qty) => updateItem(item.productId, qty)}
                onRemove={() => removeItem(item.productId)}
              />
            ))}
          </div>

          <div className="lg:sticky lg:top-20 lg:self-start">
            <CartSummary cart={cart} onCartChange={refresh} onCheckout={() => router.push("/checkout")} />
          </div>

          {/* Mobile sticky checkout bar */}
          <div className="fixed inset-x-0 bottom-0 z-30 flex items-center justify-between border-t border-[var(--border)] bg-[var(--surface)] px-4 py-3 lg:hidden">
            <div>
              <div className="text-xs text-[var(--ink-soft)]">Total</div>
              <div className="price text-base font-bold">{formatCurrency(cart.totalAmount)}</div>
            </div>
            <Button onClick={() => router.push("/checkout")}>Checkout</Button>
          </div>
        </div>
      )}
    </div>
  );
}
