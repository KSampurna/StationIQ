export function StatTile({
  label,
  value,
  delta,
  tone = "up",
}: {
  label: string;
  value: string;
  delta?: string;
  tone?: "up" | "warn";
}) {
  return (
    <div className="card px-4 py-3">
      <div className="eyebrow">{label}</div>
      <div className="price mt-1 text-xl font-bold">{value}</div>
      {delta && (
        <div className={`mt-1 text-xs ${tone === "up" ? "text-[var(--success)]" : "text-[var(--warning)]"}`}>
          {delta}
        </div>
      )}
    </div>
  );
}
