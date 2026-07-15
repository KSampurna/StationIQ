import { describe, expect, it, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ProductCard } from "@/components/product/ProductCard";
import type { Product } from "@/lib/types";

const BASE_PRODUCT: Product = {
  id: "p1",
  sku: "CAM-NB-A4-200",
  name: "Camlin A4 Notebook 200pg",
  brand: "Camlin",
  category: "Notebooks",
  price: 95.0,
  discountPercent: 10,
  effectivePrice: 85.5,
  rating: 4.3,
  reviewCount: 22,
  availableQuantity: 48,
  availabilityStatus: "in_stock",
  primaryImageUrl: null,
};

describe("ProductCard", () => {
  it("renders the discounted price alongside the strikethrough original price", () => {
    render(<ProductCard product={BASE_PRODUCT} />);

    expect(screen.getByText("₹85.50")).toBeInTheDocument();
    expect(screen.getByText("₹95.00")).toBeInTheDocument();
    expect(screen.getByText("In stock")).toBeInTheDocument();
  });

  it("does not render a strikethrough price when there is no discount", () => {
    render(<ProductCard product={{ ...BASE_PRODUCT, discountPercent: 0, effectivePrice: 95.0 }} />);

    expect(screen.getByText("₹95.00")).toBeInTheDocument();
    expect(screen.queryByText("₹85.50")).not.toBeInTheDocument();
  });

  it("renders the out-of-stock state and disables Add to Cart", () => {
    render(<ProductCard product={{ ...BASE_PRODUCT, availabilityStatus: "out_of_stock", availableQuantity: 0 }} />);

    expect(screen.getAllByText("Out of stock").length).toBeGreaterThan(0);
    const button = screen.getByRole("button", { name: /out of stock/i });
    expect(button).toBeDisabled();
  });

  it("calls onAddToCart with the product when Add to Cart is clicked", async () => {
    const user = userEvent.setup();
    const onAddToCart = vi.fn();
    render(<ProductCard product={BASE_PRODUCT} onAddToCart={onAddToCart} />);

    await user.click(screen.getByRole("button", { name: /add to cart/i }));

    expect(onAddToCart).toHaveBeenCalledWith(BASE_PRODUCT);
  });
});
