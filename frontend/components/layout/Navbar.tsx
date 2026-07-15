"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { ThemeToggle } from "@/components/layout/ThemeToggle";
import { useCart } from "@/lib/hooks/useCart";

const NAV_LINKS = [
  { href: "/products", label: "Shop" },
  { href: "/products?category=notebooks", label: "Notebooks" },
  { href: "/products?category=pens-pencils", label: "Pens & Pencils" },
];

export function Navbar() {
  const router = useRouter();
  const [query, setQuery] = useState("");
  const [mobileOpen, setMobileOpen] = useState(false);
  const { cart } = useCart();
  const itemCount = cart?.items?.reduce((sum, item) => sum + item.quantity, 0) ?? 0;

  function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    router.push(query.trim() ? `/products?q=${encodeURIComponent(query.trim())}` : "/products");
    setMobileOpen(false);
  }

  return (
    <header className="sticky top-0 z-40 border-b border-[var(--border)] bg-[var(--surface)]">
      <div className="mx-auto flex max-w-6xl items-center gap-4 px-4 py-3 md:px-6">
        <button
          className="text-xl md:hidden"
          aria-label="Toggle menu"
          onClick={() => setMobileOpen((v) => !v)}
        >
          ☰
        </button>

        <Link href="/" className="font-display text-lg font-bold shrink-0">
          Station<em className="not-italic text-[var(--accent)]">IQ</em>
        </Link>

        <nav className="hidden gap-5 text-sm font-medium text-[var(--ink-soft)] md:flex">
          {NAV_LINKS.map((link) => (
            <Link key={link.href} href={link.href} className="hover:text-[var(--ink)]">
              {link.label}
            </Link>
          ))}
        </nav>

        <form onSubmit={handleSearch} className="hidden max-w-md flex-1 items-center gap-2 rounded-full border border-[var(--border)] bg-[var(--surface-2)] px-3.5 py-2 text-sm text-[var(--ink-soft)] md:flex">
          <span aria-hidden="true">🔍</span>
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search notebooks, pens, brands…"
            className="w-full bg-transparent text-[var(--ink)] outline-none placeholder:text-[var(--ink-soft)]"
            aria-label="Search products"
          />
        </form>

        <div className="ml-auto flex items-center gap-3 text-lg text-[var(--ink-soft)]">
          <ThemeToggle />
          <Link href="/account/wishlist" aria-label="Wishlist" className="hidden sm:inline">
            ♡
          </Link>
          <Link href="/cart" aria-label="Cart" className="relative">
            🛒
            {itemCount > 0 && (
              <span className="absolute -right-2 -top-2 flex h-4 w-4 items-center justify-center rounded-full bg-[var(--accent)] text-[10px] font-bold text-[var(--accent-ink)]">
                {itemCount > 9 ? "9+" : itemCount}
              </span>
            )}
          </Link>
          <Link href="/login" aria-label="Account">
            👤
          </Link>
        </div>
      </div>

      {mobileOpen && (
        <div className="border-t border-[var(--border)] px-4 py-3 md:hidden">
          <form onSubmit={handleSearch} className="mb-3 flex items-center gap-2 rounded-full border border-[var(--border)] bg-[var(--surface-2)] px-3.5 py-2 text-sm">
            <span aria-hidden="true">🔍</span>
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search products…"
              className="w-full bg-transparent outline-none"
              aria-label="Search products"
            />
          </form>
          <nav className="flex flex-col gap-2 text-sm font-medium text-[var(--ink-soft)]">
            {NAV_LINKS.map((link) => (
              <Link key={link.href} href={link.href} onClick={() => setMobileOpen(false)}>
                {link.label}
              </Link>
            ))}
          </nav>
        </div>
      )}
    </header>
  );
}
