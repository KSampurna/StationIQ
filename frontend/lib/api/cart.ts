import { apiFetch } from "@/lib/api/client";
import type { Cart } from "@/lib/types";

export function getCart(): Promise<Cart> {
  return apiFetch<Cart>("/cart", { withGuestCart: true });
}

export function addCartItem(productId: string, quantity: number): Promise<Cart> {
  return apiFetch<Cart>("/cart/items", {
    method: "POST",
    withGuestCart: true,
    body: JSON.stringify({ productId, quantity }),
  });
}

export function updateCartItem(productId: string, quantity: number): Promise<Cart> {
  return apiFetch<Cart>(`/cart/items/${productId}`, {
    method: "PUT",
    withGuestCart: true,
    body: JSON.stringify({ quantity }),
  });
}

export function removeCartItem(productId: string): Promise<Cart> {
  return apiFetch<Cart>(`/cart/items/${productId}`, {
    method: "DELETE",
    withGuestCart: true,
  });
}

export function applyCoupon(code: string): Promise<Cart> {
  return apiFetch<Cart>("/cart/coupon", {
    method: "POST",
    withGuestCart: true,
    body: JSON.stringify({ code }),
  });
}

export function removeCoupon(): Promise<Cart> {
  return apiFetch<Cart>("/cart/coupon", {
    method: "DELETE",
    withGuestCart: true,
  });
}
