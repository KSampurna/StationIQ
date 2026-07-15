"use client";

import { useTheme } from "@/components/layout/ThemeProvider";

export function ThemeToggle() {
  const { theme, toggle } = useTheme();
  return (
    <button
      type="button"
      onClick={toggle}
      className="inline-flex items-center gap-2 rounded-full border border-[var(--border)] bg-[var(--surface)] px-3 py-1.5 text-xs font-semibold text-[var(--ink)] shadow-token"
      aria-label="Toggle dark mode"
    >
      <span aria-hidden="true">{theme === "dark" ? "☾" : "☼"}</span>
      {theme === "dark" ? "Dark" : "Light"}
    </button>
  );
}
