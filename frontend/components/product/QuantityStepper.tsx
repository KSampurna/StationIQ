export function QuantityStepper({
  quantity,
  onChange,
  min = 1,
  max = 99,
}: {
  quantity: number;
  onChange: (next: number) => void;
  min?: number;
  max?: number;
}) {
  return (
    <div className="qty-stepper inline-flex items-center overflow-hidden rounded-[7px] border border-[var(--border)]">
      <button
        type="button"
        aria-label="Decrease quantity"
        className="h-7 w-7 bg-[var(--surface-2)] text-[var(--ink)]"
        onClick={() => onChange(Math.max(min, quantity - 1))}
        disabled={quantity <= min}
      >
        −
      </button>
      <span className="price w-8 text-center text-xs">{quantity}</span>
      <button
        type="button"
        aria-label="Increase quantity"
        className="h-7 w-7 bg-[var(--surface-2)] text-[var(--ink)]"
        onClick={() => onChange(Math.min(max, quantity + 1))}
        disabled={quantity >= max}
      >
        +
      </button>
    </div>
  );
}
