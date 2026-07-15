/**
 * Stub panel for admin routes not wired to a live backend in this Phase 1
 * frontend slice (docs/11-roadmap.md M3/M5). No API calls — static content only.
 */
export function ComingSoonPanel({
  title,
  description,
  milestone,
}: {
  title: string;
  description: string;
  milestone: string;
}) {
  return (
    <div className="card flex flex-col items-center gap-3 px-6 py-16 text-center">
      <div className="text-3xl" aria-hidden="true">
        🚧
      </div>
      <p className="font-display text-lg">{title}</p>
      <p className="max-w-md text-sm text-[var(--ink-soft)]">{description}</p>
      <p className="eyebrow">Roadmap: {milestone} — see docs/11-roadmap.md</p>
    </div>
  );
}
