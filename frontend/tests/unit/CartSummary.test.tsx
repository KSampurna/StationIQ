import { afterEach, describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { CartSummary } from "@/components/cart/CartSummary";
import type { Cart } from "@/lib/types";

function jsonResponse(body: unknown) {
  return Promise.resolve({
    ok: true,
    status: 200,
    headers: { get: (key: string) => (key.toLowerCase() === "content-type" ? "application/json" : null) },
    json: async () => body,
  } as Response);
}

const BASE_CART: Cart = {
  id: "cart-1",
  items: [
    {
      productId: "p1",
      name: "Camlin A4 Notebook, 200pg",
      sku: "CAM-NB-A4-200",
      unitPrice: 85.5,
      quantity: 2,
      lineTotal: 171.0,
    },
  ],
  subtotal: 346.0,
  discountAmount: 0,
  couponCode: null,
  taxAmount: 17.3,
  shippingFee: 0,
  totalAmount: 363.3,
};

const CART_WITH_COUPON: Cart = {
  ...BASE_CART,
  discountAmount: 17.1,
  couponCode: "WELCOME10",
  taxAmount: 16.44,
  totalAmount: 345.34,
};

describe("CartSummary", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("recalculates the total when a coupon is applied", async () => {
    const fetchMock = vi.fn().mockReturnValueOnce(jsonResponse(CART_WITH_COUPON));
    vi.stubGlobal("fetch", fetchMock);

    const user = userEvent.setup();
    const onCartChange = vi.fn();
    render(<CartSummary cart={BASE_CART} onCartChange={onCartChange} />);

    expect(screen.getByTestId("cart-total")).toHaveTextContent("₹363.30");

    await user.type(screen.getByLabelText(/coupon code/i), "WELCOME10");
    await user.click(screen.getByRole("button", { name: /apply/i }));

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/cart/coupon"),
      expect.objectContaining({ method: "POST" }),
    );
    expect(onCartChange).toHaveBeenCalledWith(CART_WITH_COUPON);
  });

  it("recalculates the total when a coupon is removed", async () => {
    const fetchMock = vi.fn().mockReturnValueOnce(jsonResponse(BASE_CART));
    vi.stubGlobal("fetch", fetchMock);

    const user = userEvent.setup();
    const onCartChange = vi.fn();
    render(<CartSummary cart={CART_WITH_COUPON} onCartChange={onCartChange} />);

    expect(screen.getByTestId("cart-total")).toHaveTextContent("₹345.34");

    await user.click(screen.getByRole("button", { name: /remove/i }));

    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/cart/coupon"),
      expect.objectContaining({ method: "DELETE" }),
    );
    expect(onCartChange).toHaveBeenCalledWith(BASE_CART);
  });
});
