import { cn } from "@/lib/utils/format";
import type { InputHTMLAttributes, LabelHTMLAttributes, ReactNode } from "react";

export function FormField({
  label,
  htmlFor,
  error,
  children,
  ...rest
}: { label: string; htmlFor: string; error?: string; children: ReactNode } & LabelHTMLAttributes<HTMLLabelElement>) {
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={htmlFor} className="text-xs font-semibold text-[var(--ink-soft)]" {...rest}>
        {label}
      </label>
      {children}
      {error && <p className="text-xs text-[var(--danger)]">{error}</p>}
    </div>
  );
}

export function TextInput({ className, ...props }: InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      className={cn(
        "w-full rounded-[8px] border border-[var(--border)] bg-[var(--surface)] px-3 py-2 text-sm text-[var(--ink)] outline-none focus:border-[var(--accent)]",
        className,
      )}
      {...props}
    />
  );
}
