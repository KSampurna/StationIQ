"use client";

import { useState } from "react";
import { FormField, TextInput } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";

export default function ProfilePage() {
  const [toast, setToast] = useState<string | null>(null);

  return (
    <form
      className="card flex max-w-lg flex-col gap-4 p-5"
      onSubmit={(e) => {
        e.preventDefault();
        setToast("Profile updates aren't available in this demo build yet.");
      }}
    >
      <FormField label="Full name" htmlFor="p-name">
        <TextInput id="p-name" defaultValue="Demo Customer" />
      </FormField>
      <FormField label="Email" htmlFor="p-email">
        <TextInput id="p-email" type="email" defaultValue="demo@stationiq.app" />
      </FormField>
      <FormField label="Phone" htmlFor="p-phone">
        <TextInput id="p-phone" type="tel" defaultValue="+91 98765 43210" />
      </FormField>
      <Button type="submit" className="w-fit">
        Save changes
      </Button>
      {toast && (
        <p role="status" className="rounded-[8px] bg-[var(--warning-bg)] px-3 py-2 text-xs text-[var(--warning)]">
          {toast}
        </p>
      )}
    </form>
  );
}
