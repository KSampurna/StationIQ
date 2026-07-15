const GUEST_CART_KEY = "stationiq_guest_cart_id";

/**
 * Returns the persisted guest cart id, creating and persisting a new UUID on first call.
 * Client-only (reads/writes localStorage) — safe to call from "use client" components/hooks.
 * Returns null during SSR/build (no window) so callers must guard before using it in fetches.
 */
export function getOrCreateGuestCartId(): string | null {
  if (typeof window === "undefined") return null;

  try {
    const existing = window.localStorage.getItem(GUEST_CART_KEY);
    if (existing) return existing;

    const id =
      typeof crypto !== "undefined" && "randomUUID" in crypto
        ? crypto.randomUUID()
        : `guest-${Date.now()}-${Math.random().toString(16).slice(2)}`;

    window.localStorage.setItem(GUEST_CART_KEY, id);
    return id;
  } catch {
    // localStorage unavailable (private browsing, etc.) — fall back to a per-call id.
    return `guest-${Date.now()}-${Math.random().toString(16).slice(2)}`;
  }
}
