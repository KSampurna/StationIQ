"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { ThemeToggle } from "@/components/layout/ThemeToggle";

const NAV = [
  { href: "/admin", label: "Dashboard", exact: true },
  { href: "/admin/products", label: "Products" },
  { href: "/admin/inventory", label: "Inventory" },
  { href: "/admin/orders", label: "Orders" },
  { href: "/admin/customers", label: "Customers" },
  { href: "/admin/reports", label: "Reports" },
  { href: "/admin/settings", label: "Settings" },
];

export function AdminShell({ title, children }: { title: string; children: React.ReactNode }) {
  const pathname = usePathname();

  return (
    <div className="grid min-h-screen grid-cols-1 md:grid-cols-[200px_1fr]">
      <aside className="hidden border-r border-[var(--border)] bg-[var(--surface-2)] py-4 md:block">
        <div className="mb-4 px-4 font-display text-base font-bold">
          Station<em className="not-italic text-[var(--accent)]">IQ</em>{" "}
          <span className="text-xs font-normal text-[var(--ink-soft)]">Admin</span>
        </div>
        <nav className="flex flex-col">
          {NAV.map((item) => {
            const active = item.exact ? pathname === item.href : pathname?.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`border-l-2 px-4 py-2.5 text-sm ${
                  active
                    ? "border-[var(--accent)] bg-[var(--surface)] font-semibold text-[var(--accent)]"
                    : "border-transparent text-[var(--ink-soft)] hover:text-[var(--ink)]"
                }`}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>
      </aside>

      <div className="flex flex-col">
        <header className="flex items-center gap-3 border-b border-[var(--border)] bg-[var(--surface)] px-4 py-3 md:px-6">
          <span className="font-display text-base font-semibold md:hidden">
            Station<em className="not-italic text-[var(--accent)]">IQ</em> Admin
          </span>
          <div className="hidden max-w-sm flex-1 items-center gap-2 rounded-full border border-[var(--border)] bg-[var(--surface-2)] px-3 py-1.5 text-sm text-[var(--ink-soft)] md:flex">
            <span aria-hidden="true">🔍</span>
            <input
              placeholder="Search admin…"
              className="w-full bg-transparent outline-none"
              aria-label="Search admin"
              disabled
            />
          </div>
          <div className="ml-auto flex items-center gap-3 text-sm text-[var(--ink-soft)]">
            <span aria-hidden="true">🔔</span>
            <ThemeToggle />
            <span className="hidden rounded-full bg-[var(--surface-2)] px-3 py-1.5 sm:inline">👤 Admin User</span>
          </div>
        </header>

        <nav className="flex gap-1 overflow-x-auto border-b border-[var(--border)] bg-[var(--surface-2)] px-3 py-2 text-xs md:hidden">
          {NAV.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className="whitespace-nowrap rounded-full border border-[var(--border)] bg-[var(--surface)] px-3 py-1.5"
            >
              {item.label}
            </Link>
          ))}
        </nav>

        <main className="flex-1 px-4 py-5 md:px-6 md:py-6">
          <div className="mb-5 flex items-center justify-between">
            <h1 className="font-display text-xl font-semibold">{title}</h1>
            <span className="eyebrow">
              {new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", year: "numeric" }).format(new Date())}
            </span>
          </div>
          {children}
        </main>
      </div>
    </div>
  );
}
