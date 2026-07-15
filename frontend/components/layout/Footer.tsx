import Link from "next/link";

export function Footer() {
  return (
    <footer className="mt-16 border-t border-[var(--border)] bg-[var(--surface-2)]">
      <div className="mx-auto grid max-w-6xl gap-8 px-4 py-10 text-sm text-[var(--ink-soft)] sm:grid-cols-2 md:grid-cols-4 md:px-6">
        <div>
          <div className="font-display text-base font-bold text-[var(--ink)]">
            Station<em className="not-italic text-[var(--accent)]">IQ</em>
          </div>
          <p className="mt-2 max-w-xs">
            Everything on your stationery list — notebooks, pens, geometry boxes, and art
            supplies — priced and in stock today.
          </p>
        </div>
        <div>
          <div className="mb-2 font-semibold text-[var(--ink)]">Shop</div>
          <ul className="flex flex-col gap-1.5">
            <li><Link href="/products">All products</Link></li>
            <li><Link href="/products?category=notebooks">Notebooks</Link></li>
            <li><Link href="/products?category=pens-pencils">Pens &amp; Pencils</Link></li>
          </ul>
        </div>
        <div>
          <div className="mb-2 font-semibold text-[var(--ink)]">Account</div>
          <ul className="flex flex-col gap-1.5">
            <li><Link href="/account/orders">Order history</Link></li>
            <li><Link href="/account/wishlist">Wishlist</Link></li>
            <li><Link href="/login">Sign in</Link></li>
          </ul>
        </div>
        <div>
          <div className="mb-2 font-semibold text-[var(--ink)]">Store info</div>
          <ul className="flex flex-col gap-1.5">
            <li>Mon–Sat, 9am–8pm</li>
            <li>support@stationiq.app</li>
          </ul>
        </div>
      </div>
      <div className="border-t border-[var(--border)] px-4 py-4 text-center text-xs text-[var(--ink-soft)]">
        © {new Date().getFullYear()} StationIQ. Phase 1 demo build.
      </div>
    </footer>
  );
}
