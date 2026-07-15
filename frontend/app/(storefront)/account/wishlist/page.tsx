"use client";

import { EmptyState } from "@/components/ui/EmptyState";
import { useState } from "react";
import { Button } from "@/components/ui/Button";

export default function WishlistPage() {
  const [toast, setToast] = useState<string | null>(null);

  return (
    <div>
      <EmptyState
        icon="♡"
        title="Your wishlist is empty"
        description="Save products you love to find them here later."
        action={
          <Button variant="ghost" onClick={() => setToast("Wishlist isn't available in this demo build yet.")}>
            Browse products
          </Button>
        }
      />
      {toast && (
        <p role="status" className="mt-3 rounded-[8px] bg-[var(--warning-bg)] px-3 py-2 text-xs text-[var(--warning)]">
          {toast}
        </p>
      )}
    </div>
  );
}
