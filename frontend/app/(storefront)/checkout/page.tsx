"use client";

import { useState } from "react";
import Link from "next/link";
import { Button } from "@/components/ui/Button";

const STEPS = ["Contact & Address", "Delivery Option", "Payment Method", "Review & Place Order"];

/**
 * Checkout shell matching docs/06-ui-ux-wireframes.md §5. Static/placeholder —
 * the `orders`/`payments` backend modules are stubbed in this Phase 1 slice, so
 * this doesn't call a real API; "Place Order" shows a demo notice instead.
 */
export default function CheckoutPage() {
  const [step, setStep] = useState(0);
  const [placed, setPlaced] = useState(false);

  if (placed) {
    return (
      <div className="mx-auto max-w-xl px-4 py-16 text-center sm:px-6">
        <div className="text-3xl">✅</div>
        <h1 className="font-display mt-3 text-2xl">Order placed (demo)</h1>
        <p className="mt-2 text-sm text-[var(--ink-soft)]">
          Order SIQ-2026-DEMO001 has been recorded. This is a demo checkout — no real order or
          payment was processed since the orders/payments backend modules aren&apos;t wired yet.
        </p>
        <Link href="/orders/demo" className="btn primary mt-5 inline-flex">
          Track this order
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-2xl px-4 py-6 sm:px-6">
      <h1 className="font-display mb-5 text-2xl">Checkout</h1>

      <ol className="mb-6 flex flex-wrap gap-2 text-xs">
        {STEPS.map((label, idx) => (
          <li
            key={label}
            className={`rounded-full border px-3 py-1.5 font-semibold ${
              idx === step
                ? "border-[var(--accent)] bg-[var(--accent)] text-[var(--accent-ink)]"
                : "border-[var(--border)] bg-[var(--surface)] text-[var(--ink-soft)]"
            }`}
          >
            {idx + 1}. {label}
          </li>
        ))}
      </ol>

      <div className="card p-5">
        {step === 0 && (
          <div className="flex flex-col gap-3 text-sm">
            <p className="text-[var(--ink-soft)]">Select a saved address or add a new one.</p>
            <label className="flex items-center gap-2">
              <input type="radio" name="address" defaultChecked /> Home — 12 MG Road, Bengaluru 560001
            </label>
            <label className="flex items-center gap-2">
              <input type="checkbox" defaultChecked /> Billing address same as shipping
            </label>
          </div>
        )}
        {step === 1 && (
          <div className="flex flex-col gap-3 text-sm">
            <label className="card flex items-center gap-2 p-3">
              <input type="radio" name="delivery" defaultChecked /> Standard delivery — Free, 2–4 days
            </label>
            <label className="card flex items-center gap-2 p-3">
              <input type="radio" name="delivery" /> Express delivery — ₹49, next day
            </label>
          </div>
        )}
        {step === 2 && (
          <div className="flex flex-col gap-3 text-sm">
            {["UPI", "Credit Card", "Debit Card", "Cash on Delivery"].map((method) => (
              <label key={method} className="card flex items-center gap-2 p-3">
                <input type="radio" name="payment" defaultChecked={method === "UPI"} /> {method}
              </label>
            ))}
          </div>
        )}
        {step === 3 && (
          <div className="flex flex-col gap-2 text-sm text-[var(--ink-soft)]">
            <p>Address: Home — 12 MG Road, Bengaluru 560001</p>
            <p>Delivery: Standard (Free, 2–4 days)</p>
            <p>Payment: UPI</p>
            <p className="mt-2 text-base font-bold text-[var(--ink)]">Estimated total: ₹345.34</p>
          </div>
        )}
      </div>

      <div className="mt-5 flex justify-between">
        <Button variant="ghost" onClick={() => setStep((s) => Math.max(0, s - 1))} disabled={step === 0}>
          Back
        </Button>
        {step < STEPS.length - 1 ? (
          <Button onClick={() => setStep((s) => Math.min(STEPS.length - 1, s + 1))}>Continue</Button>
        ) : (
          <Button onClick={() => setPlaced(true)}>Place Order</Button>
        )}
      </div>
    </div>
  );
}
