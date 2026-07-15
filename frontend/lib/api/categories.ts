import { apiFetch } from "@/lib/api/client";
import type { Brand, Category } from "@/lib/types";

export function listCategories(): Promise<Category[]> {
  return apiFetch<Category[]>("/categories");
}

export function listBrands(): Promise<Brand[]> {
  return apiFetch<Brand[]>("/brands");
}
