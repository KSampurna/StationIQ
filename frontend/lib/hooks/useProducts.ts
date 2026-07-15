"use client";

import { useEffect, useState } from "react";
import { listProducts } from "@/lib/api/products";
import { ApiError } from "@/lib/api/client";
import type { PaginatedResponse, Product, ProductListParams } from "@/lib/types";

interface UseProductsResult {
  data: PaginatedResponse<Product> | null;
  loading: boolean;
  error: ApiError | null;
}

/**
 * Client-side data hook so pages never SSR-fetch from the backend (which is not
 * guaranteed to be running) — this keeps `next build` and static rendering safe.
 */
export function useProducts(params: ProductListParams): UseProductsResult {
  const [data, setData] = useState<PaginatedResponse<Product> | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);
  const key = JSON.stringify(params);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);

    listProducts(params)
      .then((res) => {
        if (!cancelled) setData(res);
      })
      .catch((err) => {
        if (!cancelled) setError(err instanceof ApiError ? err : new ApiError({ code: "UNKNOWN", message: String(err) }));
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);

  return { data, loading, error };
}
