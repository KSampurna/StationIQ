"use client";

import { useState } from "react";
import Link from "next/link";
import { FormField, TextInput } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";

interface FormValues {
  name: string;
  email: string;
  phone: string;
  password: string;
  confirmPassword: string;
  terms: boolean;
}

type Errors = Partial<Record<keyof FormValues, string>>;

const INITIAL: FormValues = { name: "", email: "", phone: "", password: "", confirmPassword: "", terms: false };

export default function RegisterPage() {
  const [values, setValues] = useState<FormValues>(INITIAL);
  const [errors, setErrors] = useState<Errors>({});
  const [toast, setToast] = useState<string | null>(null);

  function set<K extends keyof FormValues>(key: K, value: FormValues[K]) {
    setValues((v) => ({ ...v, [key]: value }));
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const next: Errors = {};
    if (!values.name.trim()) next.name = "Full name is required.";
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(values.email)) next.email = "Enter a valid email address.";
    if (!/^\+?[0-9]{10,15}$/.test(values.phone.replace(/\s/g, ""))) next.phone = "Enter a valid phone number.";
    if (values.password.length < 8) next.password = "Password must be at least 8 characters.";
    if (values.confirmPassword !== values.password) next.confirmPassword = "Passwords don't match.";
    if (!values.terms) next.terms = "You must accept the terms to continue.";
    setErrors(next);
    if (Object.keys(next).length === 0) {
      // TODO(auth): wire to POST /auth/register once the identity module is live.
      setToast("Registration isn't available in this demo build yet.");
    }
  }

  return (
    <div className="mx-auto flex min-h-[70vh] max-w-[420px] flex-col justify-center px-4 py-10 sm:px-6">
      <div className="card p-6">
        <h1 className="font-display mb-1 text-xl">Create an account</h1>
        <p className="mb-5 text-sm text-[var(--ink-soft)]">Join StationIQ for faster checkout.</p>

        <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-4">
          <FormField label="Full name" htmlFor="name" error={errors.name}>
            <TextInput id="name" value={values.name} onChange={(e) => set("name", e.target.value)} autoComplete="name" />
          </FormField>
          <FormField label="Email" htmlFor="email" error={errors.email}>
            <TextInput id="email" type="email" value={values.email} onChange={(e) => set("email", e.target.value)} autoComplete="email" />
          </FormField>
          <FormField label="Phone" htmlFor="phone" error={errors.phone}>
            <TextInput id="phone" type="tel" value={values.phone} onChange={(e) => set("phone", e.target.value)} autoComplete="tel" />
          </FormField>
          <FormField label="Password" htmlFor="password" error={errors.password}>
            <TextInput
              id="password"
              type="password"
              value={values.password}
              onChange={(e) => set("password", e.target.value)}
              autoComplete="new-password"
            />
          </FormField>
          <FormField label="Confirm password" htmlFor="confirmPassword" error={errors.confirmPassword}>
            <TextInput
              id="confirmPassword"
              type="password"
              value={values.confirmPassword}
              onChange={(e) => set("confirmPassword", e.target.value)}
              autoComplete="new-password"
            />
          </FormField>

          <label className="flex items-start gap-2 text-xs text-[var(--ink-soft)]">
            <input type="checkbox" checked={values.terms} onChange={(e) => set("terms", e.target.checked)} className="mt-0.5" />
            I agree to the Terms of Service and Privacy Policy.
          </label>
          {errors.terms && <p className="-mt-2 text-xs text-[var(--danger)]">{errors.terms}</p>}

          <Button type="submit" className="w-full">
            Create account
          </Button>
        </form>

        {toast && (
          <p role="status" className="mt-4 rounded-[8px] bg-[var(--warning-bg)] px-3 py-2 text-xs text-[var(--warning)]">
            {toast}
          </p>
        )}

        <p className="mt-5 text-center text-xs text-[var(--ink-soft)]">
          Already have an account?{" "}
          <Link href="/login" className="font-semibold text-[var(--accent)]">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}
