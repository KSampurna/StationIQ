"use client";

import { useCallback, useEffect, useState } from "react";
import * as cartApi from "@/lib/api/cart";
import { ApiError } from "@/lib/api/client";
import type { Cart } from "@/lib/types";

/**
 * useCart() — thin client-side wrapper around the /cart endpoints, using the
 * guest cart id header. // TODO(auth): on login, merge the guest cart into the
 * authenticated customer's server cart per docs/02-architecture.md §4.2.
 */
export function useCart() {
  const [cart, setCart] = useState<Cart | null>(null);
  const [loading, setLoading] = useState(true);
  const [mutating, setMutating] = useState(false);
  const [error, setError] = useState<ApiError | null>(null);

  const refresh = useCallback(() => {
    setLoading(true);
    setError(null);
    return cartApi
      .getCart()
      .then(setCart)
      .catch((err) => setError(err instanceof ApiError ? err : new ApiError({ code: "UNKNOWN", message: String(err) })))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  async function runMutation<T>(fn: () => Promise<Cart>) {
    setMutating(true);
    setError(null);
    try {
      const updated = await fn();
      setCart(updated);
      return updated;
    } catch (err) {
      const apiErr = err instanceof ApiError ? err : new ApiError({ code: "UNKNOWN", message: String(err) });
      setError(apiErr);
      throw apiErr;
    } finally {
      setMutating(false);
    }
  }

  const addItem = useCallback((productId: string, quantity = 1) => runMutation(() => cartApi.addCartItem(productId, quantity)), []);
  const updateItem = useCallback((productId: string, quantity: number) => runMutation(() => cartApi.updateCartItem(productId, quantity)), []);
  const removeItem = useCallback((productId: string) => runMutation(() => cartApi.removeCartItem(productId)), []);
  const applyCoupon = useCallback((code: string) => runMutation(() => cartApi.applyCoupon(code)), []);
  const removeCoupon = useCallback(() => runMutation(() => cartApi.removeCoupon()), []);

  return { cart, loading, mutating, error, refresh, addItem, updateItem, removeItem, applyCoupon, removeCoupon };
}
