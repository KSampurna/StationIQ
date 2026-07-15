"use client";

import { useCategoriesAndBrands } from "@/lib/hooks/useCategoriesAndBrands";

export interface FilterState {
  category?: string;
  brand?: string;
  min_price?: number;
  max_price?: number;
  in_stock?: boolean;
}

export function ProductFilters({
  value,
  onChange,
}: {
  value: FilterState;
  onChange: (next: FilterState) => void;
}) {
  const { categories, brands } = useCategoriesAndBrands();

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h4 className="mb-2 text-xs font-semibold uppercase tracking-wide text-[var(--ink-soft)]">
          Category
        </h4>
        <div className="flex flex-col gap-1.5">
          {categories.map((cat) => (
            <label key={cat.id} className="flex items-center gap-2 text-sm">
              <input
                type="radio"
                name="category"
                checked={value.category === cat.slug}
                onChange={() => onChange({ ...value, category: cat.slug })}
              />
              {cat.name}
            </label>
          ))}
          {value.category && (
            <button
              type="button"
              className="mt-1 self-start text-xs text-[var(--accent)] underline"
              onClick={() => onChange({ ...value, category: undefined })}
            >
              Clear category
            </button>
          )}
        </div>
      </div>

      <div>
        <h4 className="mb-2 text-xs font-semibold uppercase tracking-wide text-[var(--ink-soft)]">
          Brand
        </h4>
        <div className="flex flex-col gap-1.5">
          {brands.map((brand) => (
            <label key={brand.id} className="flex items-center gap-2 text-sm">
              <input
                type="radio"
                name="brand"
                checked={value.brand === brand.slug}
                onChange={() => onChange({ ...value, brand: brand.slug })}
              />
              {brand.name}
            </label>
          ))}
          {value.brand && (
            <button
              type="button"
              className="mt-1 self-start text-xs text-[var(--accent)] underline"
              onClick={() => onChange({ ...value, brand: undefined })}
            >
              Clear brand
            </button>
          )}
        </div>
      </div>

      <div>
        <h4 className="mb-2 text-xs font-semibold uppercase tracking-wide text-[var(--ink-soft)]">
          Price range
        </h4>
        <input
          type="range"
          min={0}
          max={2000}
          step={10}
          value={value.max_price ?? 2000}
          onChange={(e) => onChange({ ...value, max_price: Number(e.target.value) })}
          className="w-full accent-[var(--accent)]"
          aria-label="Maximum price"
        />
        <div className="eyebrow mt-1">₹0 — ₹{value.max_price ?? 2000}</div>
      </div>

      <div>
        <h4 className="mb-2 text-xs font-semibold uppercase tracking-wide text-[var(--ink-soft)]">
          Availability
        </h4>
        <label className="flex items-center gap-2 text-sm">
          <input
            type="checkbox"
            checked={Boolean(value.in_stock)}
            onChange={(e) => onChange({ ...value, in_stock: e.target.checked || undefined })}
          />
          In stock only
        </label>
      </div>

      <button
        type="button"
        className="btn ghost text-xs"
        onClick={() => onChange({})}
      >
        Clear all filters
      </button>
    </div>
  );
}
