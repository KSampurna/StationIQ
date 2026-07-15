"use client";

import { useParams } from "next/navigation";
import { Button } from "@/components/ui/Button";

const STEPS = ["Pending", "Confirmed", "Packed", "Shipped", "Delivered"];

/**
 * Order tracking shell matching docs/06-ui-ux-wireframes.md §6. Static/placeholder —
 * the `orders` backend module is stubbed in this slice, so this renders demo state
 * for the order id in the URL rather than calling GET /orders/{id}.
 */
export default function OrderTrackingPage() {
  const params = useParams<{ id: string }>();
  const currentStep = 2; // demo: "Packed"

  return (
    <div className="mx-auto max-w-3xl px-4 py-6 sm:px-6">
      <h1 className="font-display text-2xl">Order SIQ-2026-{params.id?.toString().toUpperCase()}</h1>
      <p className="mt-1 text-sm text-[var(--ink-soft)]">
        Demo tracking view — the orders backend module isn&apos;t wired yet in this slice.
      </p>

      <div className="card mt-5 p-5">
        <ol className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          {STEPS.map((label, idx) => (
            <li key={label} className="flex items-center gap-2 sm:flex-col sm:text-center">
              <span
                className={`flex h-6 w-6 items-center justify-center rounded-full text-[11px] font-bold ${
                  idx <= currentStep
                    ? "bg-[var(--accent)] text-[var(--accent-ink)]"
                    : "bg-[var(--surface-2)] text-[var(--ink-soft)]"
                }`}
              >
                {idx + 1}
              </span>
              <span className={`text-xs ${idx <= currentStep ? "font-semibold" : "text-[var(--ink-soft)]"}`}>
                {label}
              </span>
            </li>
          ))}
        </ol>
      </div>

      <div className="card mt-5 p-5">
        <h2 className="mb-2 font-display text-base">Order Items</h2>
        <div className="flex justify-between border-b border-[var(--border)] py-2 text-sm">
          <span>Camlin A4 Notebook, 200pg × 2</span>
          <span className="price">₹171.00</span>
        </div>
        <div className="flex justify-between py-2 text-sm">
          <span>Faber-Castell Sketch Pens, Set of 12 × 1</span>
          <span className="price">₹110.00</span>
        </div>
      </div>

      <div className="mt-5 flex gap-3">
        <Button variant="ghost">Download Invoice</Button>
        <Button variant="danger">Cancel Order</Button>
      </div>
    </div>
  );
}
