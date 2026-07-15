"use client";

import { useState } from "react";
import Link from "next/link";
import { FormField, TextInput } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";

interface Errors {
  email?: string;
  password?: string;
}

function validateEmail(value: string) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
}

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [errors, setErrors] = useState<Errors>({});
  const [toast, setToast] = useState<string | null>(null);

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const next: Errors = {};
    if (!email) next.email = "Email is required.";
    else if (!validateEmail(email)) next.email = "Enter a valid email address.";
    if (!password) next.password = "Password is required.";
    setErrors(next);
    if (Object.keys(next).length === 0) {
      // TODO(auth): wire to POST /auth/login once the identity module is live.
      setToast("Sign-in isn't available in this demo build yet.");
    }
  }

  return (
    <div className="mx-auto flex min-h-[70vh] max-w-[420px] flex-col justify-center px-4 py-10 sm:px-6">
      <div className="card p-6">
        <h1 className="font-display mb-1 text-xl">Sign in</h1>
        <p className="mb-5 text-sm text-[var(--ink-soft)]">Welcome back to StationIQ.</p>

        <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-4">
          <FormField label="Email" htmlFor="email" error={errors.email}>
            <TextInput id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} autoComplete="email" />
          </FormField>
          <FormField label="Password" htmlFor="password" error={errors.password}>
            <TextInput
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
            />
          </FormField>

          <div className="flex justify-end">
            <Link href="#" className="text-xs text-[var(--accent)]">
              Forgot password?
            </Link>
          </div>

          <Button type="submit" className="w-full">
            Sign in
          </Button>
        </form>

        {toast && (
          <p role="status" className="mt-4 rounded-[8px] bg-[var(--warning-bg)] px-3 py-2 text-xs text-[var(--warning)]">
            {toast}
          </p>
        )}

        <p className="mt-5 text-center text-xs text-[var(--ink-soft)]">
          New to StationIQ?{" "}
          <Link href="/register" className="font-semibold text-[var(--accent)]">
            Create an account
          </Link>
        </p>
      </div>
    </div>
  );
}
