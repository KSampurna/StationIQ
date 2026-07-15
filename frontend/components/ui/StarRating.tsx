export function StarRating({ rating, reviewCount }: { rating: number; reviewCount?: number }) {
  const rounded = Math.round(rating);
  return (
    <div className="flex items-center gap-1 text-xs text-[var(--ink-soft)]" aria-label={`Rated ${rating} out of 5`}>
      <span aria-hidden="true" style={{ color: "var(--accent-2)" }}>
        {"★".repeat(rounded)}
        {"☆".repeat(Math.max(0, 5 - rounded))}
      </span>
      {typeof reviewCount === "number" && <span>({reviewCount})</span>}
    </div>
  );
}
