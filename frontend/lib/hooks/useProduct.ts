"use client";

import { useEffect, useState } from "react";
import { getProduct, getRelatedProducts } from "@/lib/api/products";
import { ApiError } from "@/lib/api/client";
import type { Product } from "@/lib/types";

export function useProduct(id: string | undefined) {
  const [product, setProduct] = useState<Product | null>(null);
  const [related, setRelated] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<ApiError | null>(null);

  useEffect(() => {
    if (!id) return;
    let cancelled = false;
    setLoading(true);
    setError(null);

    getProduct(id)
      .then((p) => {
        if (cancelled) return;
        setProduct(p);
        return getRelatedProducts(id).catch(() => []);
      })
      .then((rel) => {
        if (!cancelled && rel) setRelated(rel);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err instanceof ApiError ? err : new ApiError({ code: "UNKNOWN", message: String(err) }));
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [id]);

  return { product, related, loading, error };
}
