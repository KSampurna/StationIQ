"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV = [
  { href: "/account/profile", label: "Profile" },
  { href: "/account/addresses", label: "Saved Addresses" },
  { href: "/account/orders", label: "Order History" },
  { href: "/account/wishlist", label: "Wishlist" },
];

export default function AccountLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();

  return (
    <div className="mx-auto max-w-6xl px-4 py-6 sm:px-6">
      <h1 className="font-display mb-5 text-2xl">My Account</h1>
      <div className="grid gap-6 md:grid-cols-[200px_1fr]">
        <nav className="flex gap-2 overflow-x-auto md:flex-col">
          {NAV.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className={`whitespace-nowrap rounded-[8px] px-3 py-2 text-sm ${
                pathname === item.href
                  ? "bg-[var(--surface-2)] font-semibold text-[var(--accent)]"
                  : "text-[var(--ink-soft)]"
              }`}
            >
              {item.label}
            </Link>
          ))}
        </nav>
        <div>{children}</div>
      </div>
    </div>
  );
}
