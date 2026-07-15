import type { Config } from "tailwindcss";

// Tailwind utilities are paired with the token-based CSS in styles/tokens.css.
// Every color/radius/shadow/font here is a passthrough to a CSS custom property so the
// rendered result always matches the token system (light/dark) instead of Tailwind's
// default palette. See docs/06-ui-ux-wireframes.md §12 and styles/tokens.css.
const config: Config = {
  darkMode: ["class", '[data-theme="dark"]'],
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: "var(--bg)",
        surface: "var(--surface)",
        "surface-2": "var(--surface-2)",
        ink: "var(--ink)",
        "ink-soft": "var(--ink-soft)",
        border: "var(--border)",
        accent: "var(--accent)",
        "accent-ink": "var(--accent-ink)",
        "accent-2": "var(--accent-2)",
        success: "var(--success)",
        "success-bg": "var(--success-bg)",
        warning: "var(--warning)",
        "warning-bg": "var(--warning-bg)",
        danger: "var(--danger)",
        "danger-bg": "var(--danger-bg)",
      },
      borderRadius: {
        DEFAULT: "var(--radius)",
        card: "var(--radius)",
        lg: "14px",
      },
      boxShadow: {
        token: "var(--shadow)",
      },
      fontFamily: {
        display: "var(--font-display)",
        body: "var(--font-body)",
        mono: "var(--font-mono)",
      },
    },
  },
  plugins: [],
};

export default config;
