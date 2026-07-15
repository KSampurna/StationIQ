"use client";

import { useEffect, useState } from "react";
import { listBrands, listCategories } from "@/lib/api/categories";
import type { Brand, Category } from "@/lib/types";

// Fallback demo taxonomy (matches docs/06-ui-ux-wireframes.md examples) so the filter
// sidebar isn't empty while the backend is down/unseeded — replaced by live data as
// soon as GET /categories and /brands succeed.
const FALLBACK_CATEGORIES: Category[] = [
  { id: 1, name: "Notebooks", slug: "notebooks", parentId: null },
  { id: 2, name: "Pens & Pencils", slug: "pens-pencils", parentId: null },
  { id: 3, name: "Geometry Boxes", slug: "geometry-boxes", parentId: null },
  { id: 4, name: "Art Supplies", slug: "art-supplies", parentId: null },
  { id: 5, name: "Files & Folders", slug: "files-folders", parentId: null },
  { id: 6, name: "Office Supplies", slug: "office-supplies", parentId: null },
];

const FALLBACK_BRANDS: Brand[] = [
  { id: 1, name: "Camlin", slug: "camlin" },
  { id: 2, name: "Classmate", slug: "classmate" },
  { id: 3, name: "Natraj", slug: "natraj" },
  { id: 4, name: "Faber-Castell", slug: "faber-castell" },
  { id: 5, name: "Apsara", slug: "apsara" },
];

export function useCategoriesAndBrands() {
  const [categories, setCategories] = useState<Category[]>(FALLBACK_CATEGORIES);
  const [brands, setBrands] = useState<Brand[]>(FALLBACK_BRANDS);
  const [isFallback, setIsFallback] = useState(true);

  useEffect(() => {
    let cancelled = false;
    Promise.all([listCategories(), listBrands()])
      .then(([cats, brs]) => {
        if (cancelled) return;
        if (cats.length > 0) setCategories(cats);
        if (brs.length > 0) setBrands(brs);
        setIsFallback(false);
      })
      .catch(() => {
        // Keep fallback taxonomy; backend likely unreachable.
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return { categories, brands, isFallback };
}
