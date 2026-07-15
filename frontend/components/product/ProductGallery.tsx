"use client";

import Image from "next/image";
import { useState } from "react";

export function ProductGallery({ images, name }: { images: string[]; name: string }) {
  const gallery = images.length > 0 ? images : [];
  const [active, setActive] = useState(0);

  if (gallery.length === 0) {
    return (
      <div className="card flex h-72 items-center justify-center text-sm text-[var(--ink-soft)] sm:h-96">
        Product photo
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-3">
      <div className="card relative h-72 overflow-hidden sm:h-96">
        <Image src={gallery[active] as string} alt={name} fill sizes="(max-width: 768px) 100vw, 50vw" className="object-cover" />
      </div>
      {gallery.length > 1 && (
        <div className="flex gap-2 overflow-x-auto">
          {gallery.map((src, idx) => (
            <button
              key={src}
              type="button"
              onClick={() => setActive(idx)}
              className={`relative h-16 w-16 shrink-0 overflow-hidden rounded-[8px] border ${
                idx === active ? "border-[var(--accent)]" : "border-[var(--border)]"
              }`}
              aria-label={`View image ${idx + 1}`}
            >
              <Image src={src} alt="" fill sizes="64px" className="object-cover" />
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
