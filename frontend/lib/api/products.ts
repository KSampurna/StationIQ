import { apiFetch } from "@/lib/api/client";
import type { PaginatedResponse, Product, ProductListParams, Review } from "@/lib/types";

export function listProducts(
  params: ProductListParams = {},
): Promise<PaginatedResponse<Product>> {
  return apiFetch<PaginatedResponse<Product>>("/products", { query: { ...params } });
}

export function getProduct(id: string): Promise<Product> {
  return apiFetch<Product>(`/products/${id}`);
}

export function getRelatedProducts(id: string): Promise<Product[]> {
  return apiFetch<Product[]>(`/products/${id}/related`);
}

export function getProductReviews(id: string): Promise<Review[]> {
  return apiFetch<Review[]>(`/products/${id}/reviews`);
}
