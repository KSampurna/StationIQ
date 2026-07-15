"use client";

import { useState } from "react";
import { Button } from "@/components/ui/Button";

const DEMO_ADDRESSES = [
  { id: "1", label: "Home", line: "12 MG Road, Bengaluru 560001" },
  { id: "2", label: "Office", line: "44 Residency Rd, Bengaluru 560025" },
];

export default function AddressesPage() {
  const [toast, setToast] = useState<string | null>(null);

  return (
    <div className="flex flex-col gap-3">
      {DEMO_ADDRESSES.map((addr) => (
        <div key={addr.id} className="card flex items-center justify-between p-4">
          <div>
            <div className="text-sm font-semibold">{addr.label}</div>
            <div className="text-xs text-[var(--ink-soft)]">{addr.line}</div>
          </div>
          <Button variant="ghost" onClick={() => setToast("Editing addresses isn't available in this demo build yet.")}>
            Edit
          </Button>
        </div>
      ))}
      <Button
        variant="ghost"
        className="w-fit"
        onClick={() => setToast("Adding addresses isn't available in this demo build yet.")}
      >
        + Add new address
      </Button>
      {toast && (
        <p role="status" className="rounded-[8px] bg-[var(--warning-bg)] px-3 py-2 text-xs text-[var(--warning)]">
          {toast}
        </p>
      )}
    </div>
  );
}
