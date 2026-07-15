"use client";

import { useEffect, useState } from "react";
import { applyCoupon, removeCoupon } from "@/lib/api/cart";
import { ApiError } from "@/lib/api/client";
import { formatCurrency } from "@/lib/utils/format";
import type { Cart } from "@/lib/types";

/**
 * Order summary card: subtotal / discount / coupon / tax / shipping / total.
 * Owns coupon apply/remove itself (calls lib/api/cart.ts directly) so the total
 * recalculates from whatever the API returns, and notifies the parent (cart page)
 * via onCartChange so line items stay in sync with the same cart object.
 */
export function CartSummary({
  cart,
  onCartChange,
  onCheckout,
}: {
  cart: Cart;
  onCartChange?: (cart: Cart) => void;
  onCheckout?: () => void;
}) {
  const [couponInput, setCouponInput] = useState(cart.couponCode ?? "");
  const [applying, setApplying] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setCouponInput(cart.couponCode ?? "");
  }, [cart.couponCode]);

  async function handleApply() {
    if (!couponInput.trim()) return;
    setApplying(true);
    setError(null);
    try {
      const updated = await applyCoupon(couponInput.trim());
      onCartChange?.(updated);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Couldn't apply coupon.");
    } finally {
      setApplying(false);
    }
  }

  async function handleRemove() {
    setApplying(true);
    setError(null);
    try {
      const updated = await removeCoupon();
      onCartChange?.(updated);
      setCouponInput("");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Couldn't remove coupon.");
    } finally {
      setApplying(false);
    }
  }

  return (
    <div className="card bg-[var(--surface-2)] p-5" data-testid="cart-summary">
      <h4 className="mb-3.5 font-display text-base">Order Summary</h4>

      <div className="mb-2 flex justify-between text-sm text-[var(--ink-soft)]">
        <span>Subtotal</span>
        <span className="price">{formatCurrency(cart.subtotal)}</span>
      </div>
      <div className="mb-2 flex justify-between text-sm text-[var(--ink-soft)]">
        <span>Discount</span>
        <span className="price" data-testid="discount-amount">
          {cart.discountAmount > 0 ? `−${formatCurrency(cart.discountAmount)}` : formatCurrency(0)}
        </span>
      </div>

      <div className="my-3 flex gap-1.5">
        <input
          value={couponInput}
          onChange={(e) => setCouponInput(e.target.value)}
          placeholder="Coupon code"
          className="flex-1 rounded-[7px] border border-[var(--border)] bg-[var(--surface)] px-2.5 py-1.5 text-xs text-[var(--ink)]"
          aria-label="Coupon code"
        />
        {cart.couponCode ? (
          <button type="button" className="btn ghost text-xs" onClick={handleRemove} disabled={applying}>
            Remove
          </button>
        ) : (
          <button type="button" className="btn ghost text-xs" onClick={handleApply} disabled={applying}>
            Apply
          </button>
        )}
      </div>
      {error && <p className="mb-3 text-xs text-[var(--danger)]">{error}</p>}

      <div className="mb-2 flex justify-between text-sm text-[var(--ink-soft)]">
        <span>Tax</span>
        <span className="price">{formatCurrency(cart.taxAmount)}</span>
      </div>
      <div className="mb-2 flex justify-between text-sm text-[var(--ink-soft)]">
        <span>Shipping</span>
        <span className="price">{cart.shippingFee > 0 ? formatCurrency(cart.shippingFee) : "Free"}</span>
      </div>
      <div className="mt-2 flex justify-between border-t border-[var(--border)] pt-2.5 text-base font-bold">
        <span>Total</span>
        <span className="price" data-testid="cart-total">
          {formatCurrency(cart.totalAmount)}
        </span>
      </div>

      <button type="button" className="btn primary mt-3.5 w-full" onClick={onCheckout} disabled={cart.items.length === 0}>
        Proceed to Checkout
      </button>
    </div>
  );
}
